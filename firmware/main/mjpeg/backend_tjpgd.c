// SPDX-License-Identifier: Apache-2.0
#include <stdlib.h>
#include <string.h>
#include "bench_decoder.h"
#include "tjpgd.h"

const char *const decoder_name = "tjpgd";
const char *const decoder_version = "R0.03";
const bool decoder_high = true;

typedef struct {
    JDEC jd;
    uint32_t pool[1536];
    const uint8_t *src;
    size_t left;
    unsigned w, h;
    uint8_t pixels[];
} decoder_t;

void *decoder_open(int w, int h)
{
    if (w <= 0 || h <= 0 || w > 320 || h > 240 || w % 16 || h % 16) return NULL;
    decoder_t *d = calloc(1, sizeof(*d) + w * h * 3 / 2);
    if (d) { d->w = w; d->h = h; }
    return d;
}

void decoder_close(void *ctx) { free(ctx); }

static int clamp8(int n) { return n < 0 ? 0 : n > 255 ? 255 : n; }

static size_t jpeg_read(JDEC *jd, uint8_t *buf, size_t n)
{
    decoder_t *d = jd->device;
    if (n > d->left) n = d->left;
    if (buf) memcpy(buf, d->src, n);
    d->src += n;
    d->left -= n;
    return n;
}

static int jpeg_mcu(JDEC *jd, void *blocks, JRECT *rect)
{
    decoder_t *d = jd->device;
    const jd_yuv_t *src = blocks;
    unsigned n = d->w * d->h;
    for (unsigned b = 0; b < 6; b++) {
        unsigned stride = b < 4 ? d->w : d->w / 2;
        unsigned x = b < 4 ? rect->left + (b % 2) * 8 : rect->left / 2;
        unsigned y = b < 4 ? rect->top + (b / 2) * 8 : rect->top / 2;
        unsigned plane = b < 4 ? 0 : n + (b - 4) * (n / 4);
        uint8_t *dst = d->pixels + plane + y * stride + x;
        int range = b < 4 ? 219 : 224;
        for (unsigned row = 0; row < 8; row++, dst += stride) {
            for (unsigned col = 0; col < 8; col++)
                dst[col] = 16 + (clamp8(*src++) * range + 127) / 255;
        }
    }
    return 1;
}

static bool jpeg_frame(decoder_t *d, const uint8_t *p, size_t size)
{
    JDEC *jd = &d->jd;
    d->src = p;
    d->left = size;
    if (jd_prepare(jd, jpeg_read, d->pool, sizeof(d->pool), d) != JDR_OK)
        return false;
    if (jd->width != d->w || jd->height != d->h || jd->msx != 2 || jd->msy != 2 || jd->ncomp != 3)
        return false;
    return jd_decomp(jd, jpeg_mcu, 0) == JDR_OK;
}

decode_result_t decoder_frame(void *ctx, uint8_t *packet, uint32_t len, int w, int h, bench_picture_t *out)
{
    if (!packet) return BENCH_NO_PICTURE;
    decoder_t *d = ctx;
    if (w != d->w || h != d->h || !jpeg_frame(d, packet, len)) return BENCH_ERROR;
    if (out) *out = bench_packed_i420(d->pixels, w, h);
    return BENCH_PICTURE;
}
