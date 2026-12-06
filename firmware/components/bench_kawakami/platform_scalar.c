// SPDX-License-Identifier: Apache-2.0
#include "platform.h"
#include "esp_heap_caps.h"
void *kawakami_frame_alloc(void *unused, size_t n) { return heap_caps_aligned_alloc(64, n, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT); }
void kawakami_free(void *unused, void *p) { heap_caps_free(p); }
