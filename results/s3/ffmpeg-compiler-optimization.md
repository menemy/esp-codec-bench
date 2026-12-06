# Compiler optimization level for FFmpeg H.264 High decode on ESP32-S3

On TriviaPOD (ESP32-S3), compiling single-thread FFmpeg 9.1 with `-Os` in place of the tuned `-O2` raised decode of the synthetic 320×192 H.264 High fixture from 29.051 to 29.976 FPS (+3.18%) and reduced the application by 226,192 bytes. `-Os` was kept. `-O3` reduced decode throughput by 11.56% and added 589,728 bytes. Link-time optimization (LTO) reduced it by 26.55% and added 141,088 bytes. Both were rejected. All rows are decode only.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 2 (one of two boards of this model) |
| Decoder | FFmpeg 9.1, single thread |
| Fixture | Synthetic 320×192 H.264 High, 600 timed frames per flash, 30 reference CRCs |
| Clocks | 240 MHz CPU, 80 MHz octal PSRAM |
| Boots | Three trials of four flashes each. In each trial the two `-O2` control flashes bracketed the two variant flashes (control, variant, variant, control). |
| Display | None. Decode only: no native shown FPS and no stage timings were measured. |

Every flash decoded 600/600 timed frames and matched all 30 reference CRCs. Each percentage compares a variant with the `-O2` control of its own trial.

## Results

| Trial | Compiler flag | App bytes | Largest free internal block at low point (bytes) | Decode FPS |
| --- | --- | ---: | ---: | ---: |
| `-Os` | `-O2` control | 1,139,808 | 400 | 29.051 |
| `-Os` | `-Os` | 913,616 | 7,680 | **29.976** |
| `-O3` | `-O2` control | 1,139,808 | 400 | **29.019** |
| `-O3` | `-O3` | 1,729,536 | 7,680 | 25.663 |
| LTO | `-O2` control | 1,139,808 | 400 | **29.035** |
| LTO | LTO | 1,280,896 | 7,680 | 21.327 |

Bold marks the faster arm of each trial.

## Reading the result

The size build is both smaller and faster on this fixture. It also raised the smallest observed value of the largest free internal RAM block from 400 to 7,680 bytes. The same figure appears for the `-O3` and LTO builds, which are larger and slower. The three `-O2` controls gave 29.051, 29.019 and 29.035 FPS, so the `-Os` gain is well outside the spread between controls.

## Evidence

- [Per-flash timings, image sizes and heap measurements](ffmpeg-compiler.csv)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
