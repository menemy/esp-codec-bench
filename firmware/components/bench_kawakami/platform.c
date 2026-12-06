// SPDX-License-Identifier: Apache-2.0
#include "platform.h"
#include "esp_heap_caps.h"
#include "esp_memory_utils.h"
#include "freertos/FreeRTOS.h"
#include "freertos/idf_additions.h"
#include "freertos/semphr.h"
#include "freertos/task.h"
#include <stdlib.h>

void *kawakami_frame_alloc(void *unused, size_t bytes)
{
    (void)unused;
    return heap_caps_aligned_alloc(64, bytes, MALLOC_CAP_SPIRAM);
}
void kawakami_free(void *unused, void *ptr)
{
    (void)unused;
    heap_caps_free(ptr);
}
void *kawakami_work_alloc(size_t bytes)
{
    void *p = heap_caps_aligned_alloc(64, bytes, MALLOC_CAP_SIMD);
    if (p && !esp_ptr_in_dram(p)) {
        heap_caps_free(p);
        return NULL;
    }
    return p;
}

static void *create_sem(void *ctx, uint32_t max, uint32_t initial)
{
    (void)ctx;
    return xSemaphoreCreateCounting(max, initial);
}
static void delete_sem(void *ctx, void *sem) { (void)ctx; vSemaphoreDelete(sem); }
static void take_sem(void *ctx, void *sem) { (void)ctx; xSemaphoreTake(sem, portMAX_DELAY); }
static void give_sem(void *ctx, void *sem) { (void)ctx; xSemaphoreGive(sem); }

typedef struct { void (*entry)(void *); void *arg; } worker_t;
static void run_worker(void *arg)
{
    worker_t worker = *(worker_t *)arg;
    free(arg);
    worker.entry(worker.arg);
    vTaskDeleteWithCaps(NULL);
}

static bool spawn(void *ctx, void (*entry)(void *), void *arg)
{
    worker_t *worker = malloc(sizeof(*worker));
    if (!worker) return false;
    *worker = (worker_t){ entry, arg };
    if (xTaskCreatePinnedToCoreWithCaps(run_worker, "kawakami-rows", 6144, worker, 2, NULL, 1,
                                        MALLOC_CAP_SIMD) != pdPASS) {
        free(worker);
        return false;
    }
    *(bool *)ctx = true;
    return true;
}

vdec_threads_t kawakami_threads(bool *started)
{
    return (vdec_threads_t){create_sem, delete_sem, take_sem, give_sem, spawn, started};
}
