// SPDX-License-Identifier: Apache-2.0
#include "bench_decoder.h"
#include "platform.h"
#include <stdlib.h>
#ifdef ESP_PLATFORM
#include "sdkconfig.h"
#endif

#include "h264_dec.h"
#define DEC(name) h264_dec_##name
#define RESULT(name) H264_DEC_##name
const char *const decoder_name = "kawakami-h264";
const char *const decoder_version = KAWAKAMI_REVISION;
const bool decoder_high = true;

typedef struct {
    DEC(t) *codec;
    uint8_t *work, *i420;
    vdec_threads_t threads;
    bool worker_started;
    int width, height;
} decoder_t;

void decoder_close(void *ctx)
{
    decoder_t *d = ctx;
    if (d->codec) DEC(destroy)(d->codec);
    kawakami_free(NULL, d->i420);
    kawakami_free(NULL, d->work);
    free(d);
}

void *decoder_open(int width, int height)
{
    if (width <= 0 || height <= 0 || width > 1280 || height > 1280 || ((width | height) & 1))
        return NULL;
    decoder_t *d = calloc(1, sizeof(*d));
    if (!d) return NULL;
    d->width = width;
    d->height = height;
    const size_t work_bytes = 240 * 1024;
#if CONFIG_IDF_TARGET_ESP32P4
    d->work = kawakami_work_alloc(work_bytes);
    d->threads = kawakami_threads(&d->worker_started);
    DEC(config_t) cfg = {
        .alloc = kawakami_frame_alloc, .free = kawakami_free, .work = d->work, .work_bytes = work_bytes,
        .max_mbs = 3600, .max_side = 1280, .held_pictures = 2, .threads = &d->threads,
    };
    if (d->work) d->codec = DEC(create)(&cfg);
    if (d->codec && d->worker_started) return d;
#else
    d->work = kawakami_frame_alloc(NULL, work_bytes);
    DEC(config_t) cfg = {
        .alloc = kawakami_frame_alloc, .free = kawakami_free, .work = d->work, .work_bytes = work_bytes,
        .max_mbs = ((width + 15) / 16) * ((height + 15) / 16), .max_side = ((width > height ? width : height) + 15) & ~15, .held_pictures = 2, .threads = NULL,
    };
    if (d->work) d->codec = DEC(create)(&cfg);
    if (d->codec) return d;
#endif
    decoder_close(d);
    return NULL;
}

static decode_result_t picture(decoder_t *d, const DEC(picture_t) *p, int w, int h,
                               bench_picture_t *out)
{
    const int cw = p->info.coded_width, ch = p->info.coded_height;
    int left = 0, top = 0;
    left = p->info.crop_left;
    top = p->info.crop_top;
    if (p->concealed || !p->packed || w != p->info.width || h != p->info.height ||
        ((left | top) & 1) || left + w > cw || top + h > ch ||
        p->packed_bytes < (size_t)cw * ch * 3 / 2) return BENCH_ERROR;
    if (!out) return BENCH_PICTURE;
    size_t luma = (size_t)w * h;
    if (!d->i420) d->i420 = kawakami_frame_alloc(NULL, luma * 3 / 2);
    if (!d->i420) return BENCH_NOMEM;
    const size_t stride = (size_t)cw * 3 / 2;
    const uint8_t *row = p->packed + top * stride + 3 * (left / 2);
    for (int y = 0; y < h; ++y, row += stride) {
        uint8_t *py = d->i420 + (size_t)y * w;
        uint8_t *pc = d->i420 + luma + (y & 1) * (luma / 4) + (size_t)(y / 2) * (w / 2);
        for (int x = 0; x < w / 2; ++x) {
            pc[x] = row[3*x];
            py[2*x] = row[3*x+1];
            py[2*x+1] = row[3*x+2];
        }
    }
    *out = bench_packed_i420(d->i420, w, h);
    return BENCH_PICTURE;
}

decode_result_t decoder_frame(void *ctx, uint8_t *au, uint32_t len, int w, int h, bench_picture_t *out)
{
    decoder_t *d = ctx;
    if (w != d->width || h != d->height) return BENCH_ERROR;
    if (len) {
        if (!au) return BENCH_ERROR;
        DEC(result_t) rc = DEC(decode)(d->codec, au, len, 0, 0);
        if (rc == RESULT(NO_MEMORY)) return BENCH_NOMEM;
        if (rc != RESULT(OK) && rc != RESULT(NO_PICTURE)) return BENCH_ERROR;
    } else {
        DEC(drain)(d->codec);
    }
    DEC(picture_t) p;
    if (!DEC(output)(d->codec, &p)) return BENCH_NO_PICTURE;
    decode_result_t rc = picture(d, &p, w, h, out);
    DEC(release)(d->codec, p.id);
    return rc;
}
