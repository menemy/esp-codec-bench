// SPDX-License-Identifier: Apache-2.0
#include "sdkconfig.h"
#if CONFIG_H264_BENCH_PRESENTER
#include <stdlib.h>
#include <string.h>
#include "presenter.h"
#if !CONFIG_IDF_TARGET_ESP32P4
#include "status_lcd.h"
#if CONFIG_IDF_TARGET_ESP32S3
enum { PANEL_WIDTH = 466, PANEL_HEIGHT = 466 };
#else
enum { PANEL_WIDTH = 480, PANEL_HEIGHT = 480 };
#endif
#else
#include "bsp/display.h"
enum { PANEL_WIDTH = BSP_LCD_H_RES, PANEL_HEIGHT = BSP_LCD_V_RES };
#endif
#include "esp_heap_caps.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

enum { STRIPE_ROWS = 8 };
#if CONFIG_IDF_TARGET_ESP32P4
static esp_lcd_panel_handle_t panel;
static SemaphoreHandle_t transfer_done;
#endif
static uint16_t *stripe;
static bool initialized, panel_ok;
static unsigned width, height, fps, shown, draw_w, draw_h;
static int64_t started;
static uint8_t *slot;

#if CONFIG_IDF_TARGET_ESP32P4
static bool transfer_callback(esp_lcd_panel_io_handle_t io, esp_lcd_panel_io_event_data_t *event, void *arg)
{
    BaseType_t wake = pdFALSE;
    xSemaphoreGiveFromISR(transfer_done, &wake);
    return wake == pdTRUE;
}

#endif

static unsigned clamp8(int value)
{
    return value < 0 ? 0 : value > 255 ? 255 : (unsigned)value;
}

struct yuv_matrix { int scale, offset, red_v, green_u, green_v, blue_u; };
static const struct yuv_matrix matrices[2][2] = {
    {{298, 16, 409, 100, 208, 516}, {256, 0, 359, 88, 183, 454}},  // BT.601 limited/full
    {{298, 16, 459, 55, 136, 541}, {256, 0, 403, 48, 120, 475}},   // BT.709 limited/full
};
static const struct yuv_matrix *matrix;

static uint16_t rgb565(int y, int u, int v)
{
    int luma = matrix->scale * (y - matrix->offset) + 128;
    int cb = u - 128, cr = v - 128;
    unsigned r = clamp8((luma + matrix->red_v * cr) >> 8);
    unsigned g = clamp8((luma - matrix->green_u * cb - matrix->green_v * cr) >> 8);
    unsigned b = clamp8((luma + matrix->blue_u * cb) >> 8);
    return __builtin_bswap16((r >> 3) << 11 | (g >> 2) << 5 | b >> 3);
}

presenter_rect_t presenter_rect(void)
{
    return (presenter_rect_t){
        .panel_w = PANEL_WIDTH, .panel_h = PANEL_HEIGHT,
        .x = ((PANEL_WIDTH - draw_w) / 2) & ~1u, .y = ((PANEL_HEIGHT - draw_h) / 2) & ~1u,
        .w = draw_w, .h = draw_h,
    };
}

static void draw(void)
{
    int64_t deadline = started + (int64_t)(shown + 1) * 1000000 / fps;
    presenter_rect_t rect = presenter_rect();
    int x0 = rect.x, y0 = rect.y;
    const uint8_t *u = slot + width * height, *v = u + width * height / 4;
    for (unsigned y = 0; y < draw_h; y += STRIPE_ROWS) {
        unsigned n = draw_h - y < STRIPE_ROWS ? draw_h - y : STRIPE_ROWS;
        for (unsigned line = 0; line < n; line++) {
            unsigned sy = (y + line) * height / draw_h;
            for (unsigned x = 0; x < draw_w; x++) {
                unsigned sx = x * width / draw_w;
                unsigned chroma = (sy / 2) * (width / 2) + sx / 2;
                stripe[line * draw_w + x] = rgb565(slot[sy * width + sx], u[chroma], v[chroma]);
            }
        }
#if !CONFIG_IDF_TARGET_ESP32P4
        bool sent = status_lcd_send_video(x0, y0 + y, draw_w, n);
#else
        bool sent = esp_lcd_panel_draw_bitmap(panel, x0, y0 + y, x0 + draw_w, y0 + y + n, stripe) == ESP_OK &&
                    xSemaphoreTake(transfer_done, pdMS_TO_TICKS(1000)) == pdTRUE;
#endif
        if (!sent) {
            // An unacknowledged DMA can still own the persistent stripe.
            panel_ok = false;
            return;
        }
    }
    shown++;
    int64_t remaining = deadline - esp_timer_get_time();
    if (remaining > 0) vTaskDelay(pdMS_TO_TICKS((remaining + 999) / 1000));
}


static bool init_panel(void)
{
#if !CONFIG_IDF_TARGET_ESP32P4
    if (!status_lcd_init()) return false;
    stripe = status_lcd_video_buffer();
    if (!stripe) return false;
#else
    esp_lcd_panel_io_handle_t io;
    bsp_display_config_t cfg = {.max_transfer_sz = PANEL_WIDTH * STRIPE_ROWS * sizeof(*stripe)};
    const esp_lcd_panel_io_callbacks_t callbacks = {.on_color_trans_done = transfer_callback};
    transfer_done = xSemaphoreCreateBinary();
    stripe = heap_caps_malloc(cfg.max_transfer_sz, MALLOC_CAP_DMA | MALLOC_CAP_INTERNAL);
    if (!transfer_done || !stripe || bsp_display_new(&cfg, &panel, &io) != ESP_OK ||
        bsp_display_brightness_init() != ESP_OK || bsp_display_backlight_on() != ESP_OK ||
        esp_lcd_panel_io_register_event_callbacks(io, &callbacks, NULL) != ESP_OK) return false;
#endif
    return true;
}

bool presenter_begin(unsigned w, unsigned h, unsigned rate, bool bt709, bool full_range)
{
    if (!initialized) {
        panel_ok = init_panel();
        initialized = true;
    }
    if (!panel_ok) return false;
    slot = malloc((size_t)w * h * 3 / 2);
    if (!slot) return false;
    matrix = &matrices[bt709][full_range];
    width = draw_w = w;
    height = draw_h = h;
    if (draw_w > PANEL_WIDTH) {
        draw_w = PANEL_WIDTH;
        draw_h = draw_w * h / w;
    }
    if (draw_h > PANEL_HEIGHT) {
        draw_h = PANEL_HEIGHT;
        draw_w = draw_h * w / h;
    }
    draw_w = draw_w < 2 ? 2 : draw_w & ~1u;
    draw_h = draw_h < 2 ? 2 : draw_h & ~1u;
    fps = rate;
    shown = 0;
    started = esp_timer_get_time();
    return true;
}

bool presenter_frame(const bench_picture_t *picture)
{
    uint8_t *dst = slot;
    for (unsigned i = 0; i < 3; i++) {
        unsigned w = i ? width / 2 : width, h = i ? height / 2 : height;
        for (unsigned y = 0; y < h; y++, dst += w)
            memcpy(dst, picture->plane[i] + y * picture->stride[i], w);
    }
    draw();
    return panel_ok;
}

bool presenter_finish(unsigned *count, int64_t *elapsed)
{
    *elapsed = esp_timer_get_time() - started;
    *count = shown;
    free(slot);
    slot = NULL;
    return panel_ok;
}
#endif
