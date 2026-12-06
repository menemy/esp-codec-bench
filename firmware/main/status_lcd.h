// SPDX-License-Identifier: Apache-2.0
#pragma once
#include <stdbool.h>
#include <stdint.h>

bool status_lcd_init(void);
uint16_t *status_lcd_video_buffer(void);
bool status_lcd_send_video(int x, int y, int width, int rows);
