// SPDX-License-Identifier: Apache-2.0
// Board power sequencing, LCD tables and pin maps follow the corresponding
// board drivers distributed under Apache-2.0.
#include "status_lcd.h"
#include <ctype.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#include "sdkconfig.h"
#include "esp_check.h"
#include "esp_heap_caps.h"
#include "esp_lcd_panel_io.h"
#include "esp_lcd_panel_ops.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

static const char tag[] = "h264-lcd";
enum { STRIPE = 8 };
static esp_lcd_panel_handle_t panel;
static esp_lcd_panel_io_handle_t io;
static SemaphoreHandle_t done;
static uint16_t *stripe;
static bool active;

#if CONFIG_IDF_TARGET_ESP32P4
#include "bsp/display.h"
enum { WIDTH = BSP_LCD_H_RES, HEIGHT = BSP_LCD_V_RES };
static esp_err_t open_panel(void)
{
    bsp_display_config_t cfg = {.max_transfer_sz = WIDTH * STRIPE * 2};
    ESP_RETURN_ON_ERROR(bsp_display_new(&cfg, &panel, &io), tag, "LCD");
    ESP_RETURN_ON_ERROR(bsp_display_brightness_init(), tag, "backlight init");
    return bsp_display_backlight_on();
}
#else
#include "driver/gpio.h"
#include "driver/spi_master.h"
#include "esp_lcd_co5300.h"
#if CONFIG_IDF_TARGET_ESP32S3
#include "driver/i2c_master.h"
enum { WIDTH=466, HEIGHT=466, CS=39, D0=41, D1=42, D2=46, D3=45 };
static const co5300_lcd_init_cmd_t commands[] = {
    {0x11, NULL, 0, 150}, {0xc4, (uint8_t[]){0x80}, 1, 0}, {0x53, (uint8_t[]){0x20}, 1, 0},
};

static esp_err_t set_expander(i2c_master_dev_handle_t dev, uint8_t reg, uint16_t mask, uint16_t bits)
{
    esp_err_t err = ESP_FAIL;
    for (unsigned attempt = 0; attempt < 3; ++attempt) {
        uint8_t data[2];
        err = i2c_master_transmit_receive(dev, &reg, 1, data, sizeof(data), 50);
        if (err == ESP_OK) {
            uint16_t value = ((data[0] | (data[1] << 8)) & ~mask) | bits;
            uint8_t cmd[] = {reg, (uint8_t)value, (uint8_t)(value >> 8)};
            err = i2c_master_transmit(dev, cmd, sizeof(cmd), 50);
            if (err == ESP_OK) return err;
        }
        vTaskDelay(pdMS_TO_TICKS(10));
    }
    return err;
}

static esp_err_t power_panel(int *clock_pin, int *reset_pin)
{
    const i2c_master_bus_config_t cfg = {.i2c_port=I2C_NUM_0, .sda_io_num=47, .scl_io_num=48,
        .clk_source=I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt=7, .flags.enable_internal_pullup=true};
    i2c_master_bus_handle_t bus;
    i2c_master_dev_handle_t dev;
    const i2c_device_config_t expander = {.dev_addr_length=I2C_ADDR_BIT_LEN_7, .device_address=0x4f, .scl_speed_hz=100000};
    ESP_RETURN_ON_ERROR(i2c_new_master_bus(&cfg, &bus), tag, "I2C");
    ESP_RETURN_ON_ERROR(i2c_master_bus_add_device(bus, &expander, &dev), tag, "expander");
    const uint16_t reset = 1u << 4, rail = 1u << 7, both = reset | rail;
    ESP_RETURN_ON_ERROR(set_expander(dev, 0x13, both, 0), tag, "push-pull");
    ESP_RETURN_ON_ERROR(set_expander(dev, 0x05, both, rail), tag, "rail up, reset low");
    ESP_RETURN_ON_ERROR(set_expander(dev, 0x03, both, both), tag, "outputs");
    vTaskDelay(pdMS_TO_TICKS(20));
    ESP_RETURN_ON_ERROR(set_expander(dev, 0x05, reset, reset), tag, "release reset");
    vTaskDelay(pdMS_TO_TICKS(120));
    *clock_pin = 40;
    *reset_pin = GPIO_NUM_NC;
    ESP_RETURN_ON_ERROR(i2c_master_bus_rm_device(dev), tag, "release expander");
    return i2c_del_master_bus(bus);
}
#else
#include "esp_efuse.h"
#include "esp_efuse_table.h"
enum { WIDTH=480, HEIGHT=480, CS=50, D0=36, D1=51, D2=35, D3=9 };
/* From components/esp-mosaico-bsp/onboard/display.c at d9774e591d0d. Sleep-out delay reduced from 600 to 120 ms and display-on from 600 to 20 ms. SPDX-FileCopyrightText: 2026 Espressif Systems (Shanghai) CO LTD */
static const co5300_lcd_init_cmd_t commands[] = {
    {0x11, NULL, 0, 120},
    {0xFE, (uint8_t[]){0x20}, 1, 0},
    {0x19, (uint8_t[]){0x10}, 1, 0},
    {0x1C, (uint8_t[]){0xA0}, 1, 0},
    {0xFE, (uint8_t[]){0x00}, 1, 0},
    {0xC4, (uint8_t[]){0x80}, 1, 0},
    {0x3A, (uint8_t[]){0x55}, 1, 0},
    {0x35, (uint8_t[]){0x00}, 1, 0},   /* tearing effect on (V-blank), GPIO43 */
    {0x53, (uint8_t[]){0x20}, 1, 0},
    {0x51, (uint8_t[]){0xFF}, 1, 0},
    {0x63, (uint8_t[]){0xFF}, 1, 0},
    {0x2A, (uint8_t[]){0x00, 0x00, 0x01, 0xDF}, 4, 0},
    {0x2B, (uint8_t[]){0x00, 0x00, 0x01, 0xDF}, 4, 0},
    {0x29, NULL, 0, 20},
};
static esp_err_t power_panel(int *clock_pin, int *reset_pin)
{
    uint16_t revision = 0;
    ESP_RETURN_ON_ERROR(esp_efuse_read_field_blob(ESP_EFUSE_USER_DATA, &revision, 16), tag, "board revision");
    ESP_RETURN_ON_FALSE(revision == 0x100 || revision == 0x101 || revision == 0x102,
                        ESP_ERR_NOT_SUPPORTED, tag, "unknown board revision %04x", revision);
    *clock_pin = revision == 0x100 ? 44 : 42;
    *reset_pin = revision == 0x100 ? 42 : 44;
    const gpio_config_t rail = {.pin_bit_mask=1ULL << 60, .mode=GPIO_MODE_OUTPUT};
    ESP_RETURN_ON_ERROR(gpio_set_level(60, 0), tag, "rail level");
    ESP_RETURN_ON_ERROR(gpio_config(&rail), tag, "rail enable");
    ESP_RETURN_ON_ERROR(gpio_hold_dis(60), tag, "rail hold");
    vTaskDelay(pdMS_TO_TICKS(10));
    return ESP_OK;
}
#endif

static esp_err_t open_panel(void)
{
    int clk, rst;
    ESP_RETURN_ON_ERROR(power_panel(&clk, &rst), tag, "power");
    const spi_bus_config_t bus = CO5300_PANEL_BUS_QSPI_CONFIG(clk, D0, D1, D2, D3, WIDTH * STRIPE * 2);
    ESP_RETURN_ON_ERROR(spi_bus_initialize(SPI2_HOST, &bus, SPI_DMA_CH_AUTO), tag, "QSPI");
    const esp_lcd_panel_io_spi_config_t config = CO5300_PANEL_IO_QSPI_CONFIG(CS, NULL, NULL);
    ESP_RETURN_ON_ERROR(esp_lcd_new_panel_io_spi(SPI2_HOST, &config, &io), tag, "panel IO");
    co5300_vendor_config_t vendor = {.init_cmds=commands, .init_cmds_size=sizeof(commands)/sizeof(commands[0]),
                                            .flags.use_qspi_interface=1};
    const esp_lcd_panel_dev_config_t cfg = {.reset_gpio_num=rst, .rgb_ele_order=LCD_RGB_ELEMENT_ORDER_RGB,
                                            .bits_per_pixel=16, .vendor_config=&vendor};
    ESP_RETURN_ON_ERROR(esp_lcd_new_panel_co5300(io, &cfg, &panel), tag, "CO5300");
    ESP_RETURN_ON_ERROR(esp_lcd_panel_reset(panel), tag, "reset");
    ESP_RETURN_ON_ERROR(esp_lcd_panel_init(panel), tag, "init");
#if CONFIG_IDF_TARGET_ESP32S3
    ESP_RETURN_ON_ERROR(esp_lcd_panel_set_gap(panel, 6, 0), tag, "column offset");
#endif
    const uint8_t level = 0xa0;
    ESP_RETURN_ON_ERROR(esp_lcd_panel_io_tx_param(io, 0x02005100, &level, 1), tag, "brightness");
    return esp_lcd_panel_disp_on_off(panel, true);
}
#endif

static bool transfer_done(esp_lcd_panel_io_handle_t unused_io, esp_lcd_panel_io_event_data_t *event, void *arg)
{
    BaseType_t wake = pdFALSE;
    xSemaphoreGiveFromISR(done, &wake);
    return wake == pdTRUE;
}

static bool send_stripe(int y, int rows)
{
    active = esp_lcd_panel_draw_bitmap(panel, 0, y, WIDTH, y + rows, stripe) == ESP_OK &&
             xSemaphoreTake(done, pdMS_TO_TICKS(1000)) == pdTRUE;
    return active;
}

#if !CONFIG_IDF_TARGET_ESP32P4 && CONFIG_H264_BENCH_PRESENTER
uint16_t *status_lcd_video_buffer(void)
{
    return active ? stripe : NULL;
}

bool status_lcd_send_video(int x, int y, int width, int rows)
{
    if (!active || x < 0 || y < 0 || width <= 0 || rows <= 0 ||
        rows > STRIPE || width > WIDTH - x || rows > HEIGHT - y) return false;
    active = esp_lcd_panel_draw_bitmap(panel, x, y, x + width, y + rows, stripe) == ESP_OK &&
             xSemaphoreTake(done, pdMS_TO_TICKS(1000)) == pdTRUE;
    return active;
}
#endif

bool status_lcd_init(void)
{
    done = xSemaphoreCreateBinary();
    stripe = heap_caps_calloc(WIDTH * STRIPE, sizeof(*stripe), MALLOC_CAP_INTERNAL | MALLOC_CAP_DMA);
    esp_lcd_panel_io_callbacks_t callbacks = {.on_color_trans_done = transfer_done};
    if (!done || !stripe || open_panel() != ESP_OK ||
        esp_lcd_panel_io_register_event_callbacks(io, &callbacks, NULL) != ESP_OK) return false;
    for (int y = 0; y < HEIGHT; y += STRIPE) {
        if (!send_stripe(y, HEIGHT-y < STRIPE ? HEIGHT-y : STRIPE)) return false;
    }
    return true;
}
