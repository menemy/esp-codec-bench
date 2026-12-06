# Kawakami h264_dec across ESP-IDF versions and compiler flags on ESP32-S3

This benchmark includes Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

On TriviaPOD (ESP32-S3), every tested alternative to `-O2` on ESP-IDF 6.1.1 slowed Kawakami h264_dec (scalar, one core) on a 320×192 H.264 High fixture. The control decoded 14.887 FPS. Decode changed by −3.21% with codec LTO, −8.45% with `-Os`, −32.94% with `-O3` and −5.99% with ESP-IDF 6.0.3. All four were rejected. `-Os` produced the smallest image. All rows are decode only.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 2 (one of two boards of this model) |
| Decoder | Kawakami h264_dec, scalar, one core |
| Fixture | Synthetic 320×192 H.264 High, 600 timed frames per flash, 30 reference CRCs |
| Clocks | 240 MHz CPU, 80 MHz octal PSRAM |
| Boots | Four trials of four flashes each. The two control flashes bracketed the two variant flashes (control, variant, variant, control). |
| Display | None. Decode only: no native shown FPS and no stage timings were measured. |

All 16 flashes decoded 600/600 timed frames with zero drops and matched all 30 reference CRCs. Every matched `-O2` control pooled to 14.887 FPS and used a 354,496-byte application.

## Results

| ESP-IDF and Kawakami h264_dec configuration | Compiler setting | App bytes | Change in app bytes | Decode FPS | Change in decode FPS |
| --- | --- | ---: | ---: | ---: | ---: |
| 6.1.1 · scalar, one core | `-O2` control | 354,496 | 0 | **14.887** | Reference |
| 6.1.1 · scalar, one core | `-O2` + codec LTO | 356,096 | +1,600 | 14.409 | −3.21% |
| 6.1.1 · scalar, one core | `-Os` | 326,528 | −27,968 | 13.629 | −8.45% |
| 6.1.1 · scalar, one core | `-O3` | 391,120 | +36,624 | 9.983 | −32.94% |
| 6.0.3 · scalar, one core | `-O2` | 348,848 | −5,648 | 13.996 | −5.99% |

## Reading the result

For workloads with tighter flash limits, `-Os` produced the smallest Kawakami h264_dec image, with the decode change shown above (−8.45%). The same flag had the opposite effect on other decoders: it improved FFmpeg H.264 throughput by 3.18% and libvpx VP9 throughput by 1.57 to 1.63% on their respective S3 fixtures.

## Evidence

- [Per-flash timings and image sizes](kawakami-idf.csv)
- [FFmpeg compiler trials](ffmpeg-compiler-optimization.md) · [All backends](decoder-and-display-trials.md#decoder-compiler-and-idf-trials)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
