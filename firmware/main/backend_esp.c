// SPDX-License-Identifier: Apache-2.0
#include "bench_decoder.h"
#include "esp_h264_dec_sw.h"

const char *const decoder_name = "esp_h264-sw";
const char *const decoder_version = ESP_BENCH_DECODER_VERSION;
const bool decoder_high = false;

bool esp_valid_geometry(unsigned w, unsigned h)
{
    if (w < 16 || h < 16 || w > UINT16_MAX || h > UINT16_MAX || ((w | h) & 1)) return false;
    uint64_t padded_w = (w + 15u) & ~15u;
    uint64_t padded_h = (h + 15u) & ~15u;
    // Both native-size comparisons multiply by three before dividing by two.
    return padded_w * padded_h * 3 <= UINT32_MAX;
}

void *decoder_open(int width, int height)
{
    esp_h264_dec_handle_t d = NULL;
    esp_h264_dec_cfg_sw_t cfg = { .pic_type = ESP_H264_RAW_FMT_I420 };
    if (esp_h264_dec_sw_new(&cfg, &d) != ESP_H264_ERR_OK) return NULL;
    if (esp_h264_dec_open(d) != ESP_H264_ERR_OK) {
        esp_h264_dec_del(d);
        return NULL;
    }
    return d;
}

decode_result_t decoder_frame(void *ctx, uint8_t *au, uint32_t len, int width, int height, bench_picture_t *pic)
{
    if (!len) return BENCH_NO_PICTURE;
    esp_h264_dec_in_frame_t in = { .raw_data = { .buffer = au, .len = len } };
    unsigned pictures = 0;
    while (in.raw_data.len) {
        esp_h264_dec_out_frame_t out = {0};
        in.consume = 0;
        esp_h264_err_t rc = esp_h264_dec_process(ctx, &in, &out);
        if (rc == ESP_H264_ERR_MEM) return BENCH_NOMEM;
        if (rc != ESP_H264_ERR_OK || !in.consume || in.consume > in.raw_data.len) return BENCH_ERROR;
        if (out.out_size) {
            // No decoder call may invalidate this surface before the caller reads it.
            if (!out.outbuf || in.consume != in.raw_data.len) return BENCH_ERROR;
            unsigned w = width, h = height;
            if (out.out_size != w * h * 3 / 2) {
                w = (w + 15) & ~15u;
                h = (h + 15) & ~15u;
                if (out.out_size != w * h * 3 / 2) return BENCH_ERROR;
            }
            *pic = bench_packed_i420(out.outbuf, w, h);
            pictures++;
        }
        in.raw_data.buffer += in.consume;
        in.raw_data.len -= in.consume;
    }
    if (!pictures) return BENCH_NO_PICTURE;
    return pictures == 1 ? BENCH_PICTURE : BENCH_ERROR;
}

void decoder_close(void *ctx)
{
    esp_h264_dec_close(ctx);
    esp_h264_dec_del(ctx);
}
