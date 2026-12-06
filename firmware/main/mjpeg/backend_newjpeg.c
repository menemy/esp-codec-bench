// SPDX-License-Identifier: Apache-2.0
#include <limits.h>
#include <stdlib.h>
#include "bench_decoder.h"
#include "esp_jpeg_dec.h"

const char *const decoder_name = "esp_new_jpeg";
const char *const decoder_version = "1.0.2";
const bool decoder_high = true;

typedef struct {
    jpeg_dec_handle_t handle;
    uint8_t *uyvy, *i420;
    unsigned w, h;
} decoder_t;

void decoder_close(void *ctx)
{
    decoder_t *d = ctx;
    if (!d) return;
    if (d->uyvy) jpeg_free_align(d->uyvy);
    if (d->handle) jpeg_dec_close(d->handle);
    free(d->i420);
    free(d);
}

void *decoder_open(int w, int h)
{
    if (w <= 0 || h <= 0 || w > 320 || h > 240 || w % 16 || h % 16) return NULL;
    decoder_t *d = calloc(1, sizeof(*d));
    if (!d) return NULL;
    jpeg_dec_config_t cfg = DEFAULT_JPEG_DEC_CONFIG();
    cfg.output_type = JPEG_PIXEL_FORMAT_CbYCrY;
    if (jpeg_dec_open(&cfg, &d->handle) != JPEG_ERR_OK) {
        free(d);
        return NULL;
    }
    // Allocate the largest buffer first on the C3's split internal heap.
    d->uyvy = jpeg_calloc_align(w * h * 2, 16);
    d->i420 = malloc(w * h * 3 / 2);
    if (!d->uyvy || !d->i420) {
        decoder_close(d);
        return NULL;
    }
    d->w = w;
    d->h = h;
    return d;
}

static uint8_t limited(unsigned value, unsigned range)
{
    return 16 + (value * range + 127) / 255;
}

static void unpack(const decoder_t *d)
{
    unsigned w = d->w, n = w * d->h;
    uint8_t *y = d->i420, *u = y + n, *v = u + n / 4;
    const uint8_t *src = d->uyvy;
    for (unsigned row = 0; row < d->h; row += 2, src += 4 * w, y += 2 * w) {
        const uint8_t *a = src, *b = src + 2 * w;
        for (unsigned x = 0; x < w; x += 2, a += 4, b += 4) {
            y[x] = limited(a[1], 219);
            y[x + 1] = limited(a[3], 219);
            y[w + x] = limited(b[1], 219);
            y[w + x + 1] = limited(b[3], 219);
            *u++ = limited((a[0] + b[0] + 1) / 2, 224);
            *v++ = limited((a[2] + b[2] + 1) / 2, 224);
        }
    }
}

decode_result_t decoder_frame(void *ctx, uint8_t *packet, uint32_t len, int w, int h, bench_picture_t *out)
{
    if (!packet) return BENCH_NO_PICTURE;
    decoder_t *d = ctx;
    if (len > INT_MAX || w != d->w || h != d->h) return BENCH_ERROR;
    jpeg_dec_io_t io = {.inbuf = packet, .inbuf_len = (int)len, .outbuf = d->uyvy};
    jpeg_dec_header_info_t header;
    int bytes;
    if (jpeg_dec_parse_header(d->handle, &io, &header) != JPEG_ERR_OK ||
        header.width != w || header.height != h ||
        jpeg_dec_get_outbuf_len(d->handle, &bytes) != JPEG_ERR_OK || bytes != w*h*2 ||
        jpeg_dec_process(d->handle, &io) != JPEG_ERR_OK || io.out_size != bytes) return BENCH_ERROR;
    unpack(d);
    if (out) *out = bench_packed_i420(d->i420, w, h);
    return BENCH_PICTURE;
}
