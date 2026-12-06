// SPDX-License-Identifier: Apache-2.0
#include <inttypes.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include "sdkconfig.h"
#include "bench_decoder.h"
#include "status_lcd.h"
#include "esp_heap_caps.h"
#include "esp_app_desc.h"
#include "esp_rom_crc.h"
#if CONFIG_H264_BENCH_PRESENTER
#include "presenter.h"
#endif
#include "esp_ipc.h"
#include "esp_system.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#if !CONFIG_FREERTOS_GENERATE_RUN_TIME_STATS || !CONFIG_FREERTOS_RUN_TIME_STATS_USING_ESP_TIMER
#error "The benchmark requires FreeRTOS runtime stats with the esp_timer clock."
#endif
#if CONFIG_ESP_H264_S31_USE_ASM && CONFIG_ESP_H264_DUAL_TASK
#error "The esp_h264 S31 assembly library cannot run the dual-task decoder."
#endif

typedef struct { uint32_t offset, size, crc; } param_span_t;
typedef struct {
    const char *name, *sha256, *source, *stage;
    unsigned width, height;
    bool high;
    unsigned frames, max_au, fps, level, actual_bps;
    const uint8_t *data;
    const uint32_t *offset, *crc;
    const param_span_t *params;
    unsigned param_count;
    bool bt709, full_range, unsupported_matrix;
    const uint8_t *data_end;
    size_t offset_count, crc_count, param_capacity;
} clip_t;

#if CONFIG_H264_BENCH_ESP
extern bool esp_valid_geometry(unsigned w, unsigned h);
#endif

static bool valid_geometry(unsigned w, unsigned h)
{
#if CONFIG_H264_BENCH_ESP
    return esp_valid_geometry(w, h);
#elif CONFIG_H264_BENCH_KAWAKAMI
    if (!w || !h || w > 1280 || h > 1280 || ((w | h) & 1)) return false;
#if CONFIG_IDF_TARGET_ESP32P4
    if (((w + 15) / 16) * ((h + 15) / 16) > 3600) return false;
#endif
    return true;
#else
    return w && h && w <= 320 && h <= 240 && !(w % 16) && !(h % 16);
#endif
}

static bool valid_fixture(const clip_t *clip)
{
    if (!valid_geometry(clip->width, clip->height) || !clip->frames || !clip->fps) return false;
    if (!clip->data || !clip->data_end || (uintptr_t)clip->data_end <= (uintptr_t)clip->data) return false;
    if (!clip->offset || clip->offset_count != (uint64_t)clip->frames + 1 ||
        !clip->crc || clip->crc_count != clip->frames) return false;
    if (clip->param_count > clip->param_capacity || (clip->param_count && !clip->params)) return false;
    size_t length = (uintptr_t)clip->data_end - (uintptr_t)clip->data;
    if (clip->offset[clip->frames] > length) return false;
    for (unsigned i = 0; i < clip->frames; ++i) {
        uint32_t start = clip->offset[i], end = clip->offset[i + 1];
        if (end <= start || end - start > clip->max_au) return false;
    }
    for (unsigned i = 0; i < clip->param_count; ++i) {
        const param_span_t *p = &clip->params[i];
        if (p->offset > length || p->size > length - p->offset) return false;
    }
    return true;
}

#include "clips.inc"

typedef struct { size_t free, minimum, largest; } pool_t;
typedef struct { pool_t internal, psram; } memory_t;
typedef struct { configRUN_TIME_COUNTER_TYPE idle; int64_t wall; } core_sample_t;
typedef struct {
    uint32_t *times;
    uint32_t minimum, mean, median, p95, maximum;
    int64_t cold_us, warm_idr_us, shown_elapsed;
    unsigned checked, mismatches, first_bad, shown;
    uint32_t bad_actual;
    size_t smallest_internal, smallest_psram;
    const char *phase, *panel_status;
    unsigned samples, pictures, dropped, failed;
    int64_t elapsed;
    core_sample_t start[CONFIG_FREERTOS_NUMBER_OF_CORES], end[CONFIG_FREERTOS_NUMBER_OF_CORES];
} measurements_t;

static pool_t sample_pool(uint32_t caps)
{
    return (pool_t){heap_caps_get_free_size(caps), heap_caps_get_minimum_free_size(caps), heap_caps_get_largest_free_block(caps)};
}

static memory_t sample_memory(void)
{
    return (memory_t){sample_pool(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT),
                      sample_pool(MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT)};
}

static void sample_local_core(void *arg)
{
    core_sample_t *s = arg;
    TaskStatus_t idle;
    vTaskGetInfo(xTaskGetIdleTaskHandle(), &idle, pdFALSE, eInvalid);
    s->idle = idle.ulRunTimeCounter;
    s->wall = esp_timer_get_time();
}

static void sample_cpu(core_sample_t *cores)
{
    for (int i = 0; i < CONFIG_FREERTOS_NUMBER_OF_CORES; ++i) {
#if CONFIG_FREERTOS_UNICORE
        sample_local_core(&cores[i]);
#else
        // Wake each core's IPC task so a continuously running idle task is
        // switched out and its FreeRTOS counter is up to date.
        if (esp_ipc_call_blocking(i, sample_local_core, &cores[i]) != ESP_OK) cores[i].wall = 0;
#endif
    }
}

static void *allocate_input(size_t bytes)
{
    return malloc(bytes);
}

typedef enum { COLD, WARM, WARM_IDR, TIMED, VERIFY, PRESENT } pass_mode_t;

static void sample_blocks(measurements_t *m)
{
    size_t internal = heap_caps_get_largest_free_block(MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT);
    size_t psram = heap_caps_get_largest_free_block(MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
    if (internal < m->smallest_internal) m->smallest_internal = internal;
    if (psram < m->smallest_psram) m->smallest_psram = psram;
}

static bool check_picture(const clip_t *clip, unsigned frame, const bench_picture_t *pic, measurements_t *m)
{
    uint32_t crc = 0;
    for (unsigned plane = 0; plane < 3; plane++) {
        unsigned w = plane ? clip->width / 2 : clip->width;
        unsigned h = plane ? clip->height / 2 : clip->height;
        if (pic->stride[plane] == w) {
            crc = esp_rom_crc32_le(crc, pic->plane[plane], (uint64_t)w * h);
        } else {
            for (unsigned y = 0; y < h; y++) {
                crc = esp_rom_crc32_le(crc, pic->plane[plane] + (uint64_t)y * pic->stride[plane], w);
            }
        }
    }
    m->checked++;
    if (crc == clip->crc[frame]) return true;
    if (!m->mismatches++) {
        m->first_bad = frame;
        m->bad_actual = crc;
    }
    return false;
}

static const char *decode_pass(const clip_t *clip, uint8_t *input, measurements_t *m, pass_mode_t mode)
{
    void *decoder = decoder_open(clip->width, clip->height);
    if (!decoder) { sample_blocks(m); return "open_failed"; }
    bool idr_only = mode == COLD || mode == WARM_IDR;
    unsigned count = idr_only ? 1 : mode == WARM ? clip->fps : clip->frames;
    int64_t idr_us = 0;
    unsigned accepted = 0, pictures = 0;
    const char *status = "ok";
    // Once the indexed AUs are exhausted, drain one buffered output per call.
    for (unsigned i = 0; i < count || pictures < accepted; i++) {
        bool drain = i >= count;
        uint32_t len = 0;
        if (!drain) {
            len = clip->offset[i + 1] - clip->offset[i];
            memcpy(input, clip->data + clip->offset[i], len);
        }
        bench_picture_t pic = {0};
        int64_t start = esp_timer_get_time();
        bench_picture_t *output = &pic;
#if CONFIG_H264_BENCH_KAWAKAMI
        // Kawakami h264_dec produces packed O_UYY_E_VYY. Materialize visible I420 only for consumers.
        if (mode != VERIFY && mode != PRESENT) output = NULL;
#endif
        decode_result_t rc = decoder_frame(decoder, drain ? NULL : input, len, clip->width, clip->height, output);
        uint32_t us = (uint32_t)(esp_timer_get_time() - start);
        if (idr_only) idr_us += us;
        if (rc == BENCH_NOMEM || rc == BENCH_ERROR) {
            if (mode == TIMED && !drain) m->failed++;
            status = rc == BENCH_NOMEM ? "no_memory" : "decode_failed";
            sample_blocks(m);
            break;
        }
        if (!drain) {
            accepted++;
            if (mode == TIMED) m->times[m->samples++] = us;
        }
        if (rc == BENCH_PICTURE) {
            if (pictures >= accepted) { status = "extra_output"; break; }
            if (mode == VERIFY) {
                check_picture(clip, pictures, &pic, m);
                sample_blocks(m);
            }
#if CONFIG_H264_BENCH_PRESENTER
            if (mode == PRESENT && !presenter_frame(&pic)) { status = "present_failed"; break; }
#endif
            pictures++;
        } else if (drain) {
            status = "missing_output";
            break;
        }
    }
    if (idr_only && pictures == 1) {
        if (mode == COLD) m->cold_us = idr_us;
        else m->warm_idr_us = idr_us;
    }
    if (mode == TIMED) {
        m->pictures += pictures;
        m->dropped += accepted - pictures;
    }
    decoder_close(decoder);
    return status;
}

static const char *run_pass(const clip_t *clip, uint8_t *input, measurements_t *m, pass_mode_t mode)
{
    return decode_pass(clip, input, m, mode);
}

#if CONFIG_H264_BENCH_PRESENTER
static const char *panel_pass(const clip_t *clip, uint8_t *input, measurements_t *m)
{
    return run_pass(clip, input, m, PRESENT);
}
#endif

static int compare_time(const void *a, const void *b)
{
    uint32_t x = *(const uint32_t *)a, y = *(const uint32_t *)b;
    return (x > y) - (x < y);
}

// Print fixed-point values without floating-point instructions on the worker.
static void print_milli(const char *key, uint64_t value)
{
    printf(",%s=%" PRIu64 ".%03u", key, value / 1000, (unsigned)(value % 1000));
}

static void print_cpu(const char *key, const core_sample_t *start, const core_sample_t *end)
{
    if (!start->wall || end->wall <= start->wall) {
        printf(",%s=NA", key);
        return;
    }
    uint64_t wall = end->wall - start->wall;
    configRUN_TIME_COUNTER_TYPE idle = end->idle - start->idle;
    uint64_t busy = idle < wall ? wall - idle : 0;
    print_milli(key, busy * 100000 / wall);
}

static void finish_timings(measurements_t *m)
{
    unsigned n = m->samples;
    if (n) {
        qsort(m->times, n, sizeof(*m->times), compare_time);
        uint64_t sum = 0;
        for (unsigned i = 0; i < n; i++) sum += m->times[i];
        m->mean = (sum + n / 2) / n;
        m->minimum = m->times[0];
        m->median = ((uint64_t)m->times[(n - 1) / 2] + m->times[n / 2]) / 2;
        m->p95 = m->times[(95ULL * n + 99) / 100 - 1];
        m->maximum = m->times[n - 1];
    }
    free(m->times);
}

static void print_timings(const measurements_t *m, bool complete)
{
    if (complete && m->elapsed > 0) print_milli("fps", 1000000000ULL * m->pictures / m->elapsed);
    else printf(",fps=NA");
    if (m->samples) {
        print_milli("mean_ms", m->mean);
        print_milli("min_ms", m->minimum);
        print_milli("median_ms", m->median);
        print_milli("p95_ms", m->p95);
        print_milli("max_ms", m->maximum);
    } else {
        printf(",mean_ms=NA,min_ms=NA,median_ms=NA,p95_ms=NA,max_ms=NA");
    }
    if (m->cold_us >= 0) print_milli("cold_idr_ms", m->cold_us);
    else printf(",cold_idr_ms=NA");
    if (m->warm_idr_us >= 0) print_milli("warm_idr_ms", m->warm_idr_us);
    else printf(",warm_idr_ms=NA");
    print_cpu("cpu0_pct", &m->start[0], &m->end[0]);
#if !CONFIG_FREERTOS_UNICORE
    print_cpu("cpu1_pct", &m->start[1], &m->end[1]);
#else
    printf(",cpu1_pct=NA");
#endif
}

static void print_tuning(void)
{
#if CONFIG_H264_BENCH_KAWAKAMI && CONFIG_IDF_TARGET_ESP32P4
    printf("tuning=pie+row-worker+sram240k+psram-dpb+O2");
#elif CONFIG_H264_BENCH_NEWJPEG
    printf("tuning=frame+uyvy+i420+internal+wrapper-O2");
#elif CONFIG_H264_BENCH_TJPGD
    printf("tuning=scalar+internal+O2");
#elif CONFIG_H264_BENCH_KAWAKAMI
    printf("tuning=scalar+psram+O2");
#else
    printf("tuning=esp-sw");
#if CONFIG_ESP_H264_S31_USE_ASM
    printf("+s31asm");
#endif
#if CONFIG_ESP_H264_DECODER_IRAM
    printf("+iram");
#endif
#endif
#if CONFIG_H264_BENCH_PRESENTER
    printf("+panel");
#endif
}

static const char *measure(const clip_t *clip, measurements_t *m, uint64_t expected)
{
    m->phase = "validate";
    if (!valid_fixture(clip)) return "invalid_fixture";
    m->phase = "capability";
    if (clip->high && !decoder_high) return "unsupported";
    m->phase = "allocate";
    if (expected > UINT_MAX || expected > SIZE_MAX / sizeof(*m->times)) return "sample_overflow";
    m->times = malloc((size_t)expected * sizeof(*m->times));
    uint8_t *input = NULL;
    bool ready = m->times != NULL;
    input = allocate_input(clip->max_au);
    ready = ready && input;
    const char *status = "no_memory";
    if (ready) {
        m->phase = "cold";
        status = run_pass(clip, input, m, COLD);
        if (!strcmp(status, "ok")) {
            m->phase = "warm";
            clip_t warm_clip = *clip;
            if (warm_clip.fps > warm_clip.frames) warm_clip.fps = warm_clip.frames;
            status = run_pass(&warm_clip, input, m, WARM);
            if (!strcmp(status, "ok")) status = run_pass(clip, input, m, WARM_IDR);
        }
        if (!strcmp(status, "ok")) {
            m->phase = "timed";
            sample_cpu(m->start);
            int64_t begin = esp_timer_get_time();
            for (unsigned pass = 0; pass < CONFIG_H264_BENCH_PASSES; pass++) {
                status = run_pass(clip, input, m, TIMED);
                if (strcmp(status, "ok")) break;
            }
            m->elapsed = esp_timer_get_time() - begin;
            sample_cpu(m->end);
        }
        if (!strcmp(status, "ok")) {
            m->phase = "verify";
            for (unsigned i = 0; i < clip->param_count; i++) {
                const param_span_t *p = &clip->params[i];
                if (esp_rom_crc32_le(0, clip->data + p->offset, p->size) != p->crc) {
                    status = "parameter_crc";
                    break;
                }
            }
            if (!strcmp(status, "ok")) status = run_pass(clip, input, m, VERIFY);
            if (m->mismatches) status = "picture_crc";
        }
#if CONFIG_H264_BENCH_PRESENTER
        if (!strcmp(status, "ok")) {
            if (clip->unsupported_matrix) m->panel_status = "unsupported_color_matrix";
            else if (presenter_begin(clip->width, clip->height, clip->fps, clip->bt709, clip->full_range)) {
                m->panel_status = panel_pass(clip, input, m);
                if (!presenter_finish(&m->shown, &m->shown_elapsed)) m->panel_status = "present_failed";
            } else m->panel_status = "present_failed";
        }
#endif
        if (!strcmp(status, "ok")) m->phase = "complete";
    }
    sample_blocks(m);
    free(input);
    return status;
}

static const char *run_clip(const clip_t *clip)
{
    uint64_t expected = (uint64_t)clip->frames * CONFIG_H264_BENCH_PASSES;
    memory_t before = sample_memory();
    measurements_t m = {
        .panel_status = "not_run", .cold_us = -1, .warm_idr_us = -1, .smallest_internal = before.internal.largest, .smallest_psram = before.psram.largest};
    const char *status = measure(clip, &m, expected);
    finish_timings(&m);
    memory_t after = sample_memory();
    printf("H264BENCH,1,clip,board=%s,target=%s,clip=%s,sha256=%s,backend=%s,version=%s,",
           CONFIG_H264_BENCH_BOARD, CONFIG_IDF_TARGET, clip->name, clip->sha256, decoder_name, decoder_version);
    print_tuning();
#if CONFIG_H264_BENCH_PRESENTER
    if (m.shown) {
        presenter_rect_t rect = presenter_rect();
        printf(",panel_w=%u,panel_h=%u,draw_x=%u,draw_y=%u,draw_w=%u,draw_h=%u",
               rect.panel_w, rect.panel_h, rect.x, rect.y, rect.w, rect.h);
    }
#endif
    printf(",status=%s,passes=%d,expected=%" PRIu64 ",decoded=%u,dropped=%u,failed=%u,unattempted=%" PRIu64,
           status, CONFIG_H264_BENCH_PASSES, expected, m.pictures, m.dropped, m.failed,
           expected - m.pictures - m.dropped - m.failed);
#if CONFIG_H264_BENCH_NEWJPEG || CONFIG_H264_BENCH_TJPGD
    const char *profile = "mjpeg";
#else
    const char *profile = strncmp(clip->name, "main_", 5) == 0 ? "main" : (clip->high ? "high" : "baseline");
#endif
    printf(",variant=%s,profile=%s,width=%u,height=%u,source=%s,stage=%s,input_fps=%u,actual_bps=%u,level_idc=%u,phase=%s,crc_checked=%u,crc_mismatches=%u",
           "standalone", profile, clip->width, clip->height, clip->source, clip->stage, clip->fps, clip->actual_bps, clip->level, m.phase, m.checked, m.mismatches);
    if (m.mismatches)
        printf(",first_bad_frame=%u,expected_crc=%08" PRIx32 ",actual_crc=%08" PRIx32,
               m.first_bad, clip->crc[m.first_bad], m.bad_actual);
    if (m.shown_elapsed > 0) print_milli("shown_fps", 1000000000ULL * m.shown / m.shown_elapsed);
    else printf(",shown_fps=NA");
    printf(",shown_pacing=source,panel_status=%s,shown=%u,heap_largest_before=%zu,heap_largest_low=%zu,heap_largest_after=%zu",
           m.panel_status, m.shown, before.internal.largest, m.smallest_internal, after.internal.largest);
    printf(",psram_largest_before=%zu,psram_largest_low=%zu,psram_largest_after=%zu",
           before.psram.largest, m.smallest_psram, after.psram.largest);
    print_timings(&m, !strcmp(status, "ok"));
    printf(",heap_before=%zu,heap_min_before=%zu,heap_after=%zu,heap_min_after=%zu",
           before.internal.free, before.internal.minimum, after.internal.free, after.internal.minimum);
    printf(",psram_before=%zu,psram_min_before=%zu,psram_after=%zu,psram_min_after=%zu",
           before.psram.free, before.psram.minimum, after.psram.free, after.psram.minimum);
    printf("\n");
    return status;
}

static void print_summary(unsigned count, unsigned ok, unsigned unsupported)
{
    printf("H264BENCH,1,summary,board=%s,clips=%u,ok=%u,unsupported=%u,errors=%u\n",
           CONFIG_H264_BENCH_BOARD, count, ok, unsupported, count - ok - unsupported);
}

static void run_suite(void)
{
    unsigned count = sizeof(clips) / sizeof(clips[0]), ok = 0, unsupported = 0;
    const esp_app_desc_t *app = esp_app_get_description();
    static const char hex[] = "0123456789abcdef";
    char digest[2 * sizeof(app->app_elf_sha256) + 1];
    for (size_t i = 0; i < sizeof(app->app_elf_sha256); ++i) {
        digest[2 * i] = hex[app->app_elf_sha256[i] >> 4];
        digest[2 * i + 1] = hex[app->app_elf_sha256[i] & 15];
    }
    digest[sizeof(digest) - 1] = '\0';
    char record[sizeof(CONFIG_H264_BENCH_BOARD) + sizeof(digest) + 160];
    int length = snprintf(record, sizeof(record), "H264BENCH,1,begin,board=%s,idf=%s,backend=%s,clips=%u,elf_sha256=%s\n",
                          CONFIG_H264_BENCH_BOARD, esp_get_idf_version(), decoder_name, count, digest);
    if (length < 0 || (size_t)length >= sizeof(record)) abort();
    fflush(stdout);
    write(STDOUT_FILENO, record, length);
    for (unsigned i = 0; i < count; ++i) {
        const char *status = run_clip(&clips[i]);
        ok += !strcmp(status, "ok");
        unsupported += !strcmp(status, "unsupported");
    }
    print_summary(count, ok, unsupported);
}


#if CONFIG_H264_BENCH_KAWAKAMI && CONFIG_IDF_TARGET_ESP32P4
#include "freertos/idf_additions.h"
static void kawakami_suite(void *arg)
{
    (void)arg;
    // IDF logs the app_main return before the "main" task deletes itself.
    while (xTaskGetHandle("main") != NULL) vTaskDelay(1);
    run_suite();
    vTaskDeleteWithCaps(NULL);
}
#endif

void app_main(void)
{
#if CONFIG_H264_BENCH_KAWAKAMI && CONFIG_IDF_TARGET_ESP32P4
    if (xTaskCreatePinnedToCoreWithCaps(kawakami_suite, "kawakami-decode", 16384, NULL, 2, NULL, 0,
                                        MALLOC_CAP_SIMD) != pdPASS) {
        printf("H264BENCH,1,error,status=kawakami_task_no_memory\n");
        print_summary(sizeof(clips) / sizeof(clips[0]), 0, 0);
    }
#else
    run_suite();
#endif
}
