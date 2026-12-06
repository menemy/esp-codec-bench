# CPU clock, PSRAM speed and XIP for FFmpeg H.264 High decode on ESP32-S3

On TriviaPOD (ESP32-S3), executing instructions and read-only data from PSRAM (XIP) raised FFmpeg 9.1 decode of a 320×192 H.264 High clip from 29.994 to 32.210 FPS (+7.39%). XIP was Kept (one boot per arm). The 1.3% difference for [SIMD](../../docs/method.md#glossary) DC-add was Inconclusive (one boot per arm). DC-add stayed in the clock sweep. Halving the octal PSRAM clock to 40 MHz cost 11.37%, and lowering the CPU clock from 240 MHz to 160 or 80 MHz cut decode to 21.582 and 11.684 FPS. The lower PSRAM clock was Rejected (one boot per arm). Both lower CPU clocks were Rejected (both arms in one boot). All rows are decode only.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 2 (one of two boards of this model) |
| Decoder | FFmpeg 9.1, the tuned control build (evidence key `z64`) |
| Fixture | 320×192 H.264 High clip, 600 timed pictures per run, 30 reference CRCs |
| Clocks | 240 MHz CPU and 80 MHz octal PSRAM, unless a row says otherwise |
| Runs | One run per configuration. The CPU sweep is four runs of one firmware image. |
| Display | None. Decode only: no native shown FPS and no stage timings were measured. |

Each run decoded 600/600 timed pictures and matched all 30 reference CRCs.

## Results

### SIMD DC-add

| DC-add | Octal PSRAM | Decode FPS |
| --- | --- | ---: |
| Scalar | 80 MHz | 29.579 |
| SIMD | 80 MHz | **29.958** |

At 80 MHz PSRAM, the 1.3% difference was below the TriviaPOD decode threshold.

### PSRAM clock

| DC-add | Octal PSRAM | Decode FPS | Decode p95 (ms) |
| --- | --- | ---: | ---: |
| SIMD | 80 MHz | **29.994** | 55.676 |
| SIMD | 40 MHz | 26.585 | 62.913 |

The only change in the resolved build configuration was the PSRAM speed. Halving it reduced decode throughput by 11.37%, from 29.994 to 26.585 FPS.

### Code and read-only data in PSRAM (XIP)

| Placement | Decode FPS | Decode p95 (ms) | Smallest observed largest free PSRAM block |
| --- | ---: | ---: | ---: |
| Flash (stock) | 29.994 | 55.676 | 7.00 MiB |
| PSRAM (XIP) | **32.210** | 53.578 | 6.25 MiB |

Both builds ran at the stock clocks (240 MHz CPU, 80 MHz octal PSRAM). XIP raised throughput by 7.39%.

### CPU clock

One SIMD firmware image switched the CPU clock at runtime and kept octal PSRAM at 80 MHz. The board confirmed the requested CPU frequency at the start and end of each run.

| Run, in order | CPU (MHz) | Decode FPS |
| ---: | ---: | ---: |
| 1 | 240 | **29.990** |
| 2 | 160 | 21.582 |
| 3 | 80 | 11.684 |
| 4 | 240 | 29.989 |

## Reading the result

The two 240 MHz runs bracket the slower runs of the CPU sweep and agree (29.990 and 29.989 FPS), so the sweep did not drift. The DC-add, PSRAM and XIP comparisons each rest on one run per configuration, so they carry no boot-to-boot spread. XIP costs PSRAM: the smallest observed value of the largest free PSRAM block fell from 7.00 to 6.25 MiB.

## Evidence

- [Clock, XIP and CPU sweep records, with capture paths](h264-clocks.csv)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
