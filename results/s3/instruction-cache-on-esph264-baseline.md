# Instruction cache size for esp_h264 Baseline on ESP32-S3

On TriviaPOD (ESP32-S3), increasing the instruction cache from 16 to 32 KiB took esp_h264 Baseline decode at 466×466 from 8.397 to 15.371 FPS (+83.05%), above 15 FPS. Full-panel presentation rose from 4.452 to 5.843 FPS (+31.26%). At 320×192, the centered source-size replay reached 15.085 shown FPS. The larger cache was kept.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | esp_h264 1.5.0, ESP-IDF 6.1.1 |
| Fixtures | H.264 Baseline at 466×466 (fills the panel) and at 320×192 (shown centered at source size) |
| Clocks | 240 MHz CPU, 80 MHz PSRAM |
| Boots | Four flashes in the order 16, 32, 32, 16 KiB |
| Checks | Each clip on every boot decoded 600/600 timed frames, matched 30/30 CRCs and displayed 30/30 replay frames |

## Results

| Baseline input and display area | Decode FPS, 16 → 32 KiB | Shown FPS, 16 → 32 KiB | Minimum largest free internal block, bytes |
| --- | ---: | ---: | ---: |
| 466×466, full panel | 8.397 → **15.371** (+83.05%) | 4.452 → **5.843** (+31.26%) | 196,608 → 180,224 |
| 320×192, centered | 16.778 → **36.700** (+118.74%) | 11.034 → **15.085** (+36.71%) | 217,088 → 200,704 |

## Reading the result

The larger cache reduced the largest contiguous internal allocation at its low point by 16 KiB on both fixtures. Full-panel shown FPS for the 320×192 input was not measured, so its shown FPS is not a native shown FPS. Separate CSC, scale and LCD wait timings were not measured.

## Evidence

- [Per-flash board counters](../evidence/s3/esp-h264-baseline-icache.log)
- [Decoder hot code in instruction RAM (IRAM) on the same decoder and cache size](decoder-iram-on-esph264-baseline.md)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
