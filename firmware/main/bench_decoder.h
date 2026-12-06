// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum { BENCH_ERROR, BENCH_NOMEM, BENCH_NO_PICTURE, BENCH_PICTURE } decode_result_t;
typedef struct {
    const uint8_t *plane[3];
    unsigned stride[3];
} bench_picture_t;

static inline bench_picture_t bench_packed_i420(const uint8_t *y, unsigned w, unsigned h)
{
    size_t pixels = (size_t)w * h;
    return (bench_picture_t){{y, y + pixels, y + pixels + pixels / 4}, {w, w / 2, w / 2}};
}

extern const char *const decoder_name;
extern const char *const decoder_version;
extern const bool decoder_high;
// One decoder per pass, one writable Annex-B access unit per call. Returned
// pictures are counted only after the backend validates the expected size.
// A NULL, zero-length AU drains one delayed output at the end of a pass.
void *decoder_open(int width, int height);
decode_result_t decoder_frame(void *ctx, uint8_t *au, uint32_t len, int width, int height, bench_picture_t *out);
void decoder_close(void *ctx);
