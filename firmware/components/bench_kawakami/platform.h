// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <stddef.h>
#include "vdec_threads.h"

void *kawakami_frame_alloc(void *unused, size_t bytes);
void kawakami_free(void *unused, void *ptr);
void *kawakami_work_alloc(size_t bytes);
// The spawn callback sets *started only after it has created the worker.
vdec_threads_t kawakami_threads(bool *started);
