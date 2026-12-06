// SPDX-License-Identifier: Apache-2.0
#pragma once
#include "bench_decoder.h"

// A separate paced replay. Present accepts a decoder-owned surface and
// completes its copy before returning. Finish waits for the last LCD transfer.
typedef struct { unsigned panel_w, panel_h, x, y, w, h; } presenter_rect_t;
presenter_rect_t presenter_rect(void);
bool presenter_begin(unsigned width, unsigned height, unsigned fps, bool bt709, bool full_range);
bool presenter_frame(const bench_picture_t *picture);
bool presenter_finish(unsigned *shown, int64_t *elapsed_us);
