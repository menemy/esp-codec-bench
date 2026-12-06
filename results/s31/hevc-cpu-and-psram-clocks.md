# HEVC Main decode on Mosaico (ESP32-S31): CPU clock, PSRAM clock and XIP

Three settings were changed one at a time against the same control (320 MHz CPU, 250 MHz octal PSRAM, XIP off). Lowering the CPU to 240 MHz reduced FFmpeg HEVC Main decode throughput by about 22% at both sizes (Rejected, one boot per arm). Lowering octal PSRAM to 40 MHz cut it by 22–23% (Rejected, one boot per arm). With instructions and read-only data in PSRAM, the measured differences were +8.36% at 256×256 and +8.90% at 320×192 (Inconclusive, one boot per arm). All rows are decode only: native shown FPS was not measured.

## Setup

- Board: Mosaico (ESP32-S31).
- Decoder and fixtures: FFmpeg HEVC Main on the Big Buck Bunny fixtures at 256×256 and 320×192.
- Control: 320 MHz CPU, octal PSRAM configured at 250 MHz, XIP off.
- Boots: each setting had one physical run per clip, with 2,400 timed frames, zero drops and all 300 reference CRCs matched.
- Presentation: the 40 MHz PSRAM and XIP runs include a separate paced pass. Its UART recorded presentation cadence but omitted output dimensions and stage timings, so the paced shown FPS is not a native shown FPS. Native full-panel throughput was not established for any row, and separate stage timings were unavailable. Decode FPS is defined in the [method notes](../../docs/method.md).

## Results

### CPU at 320 and 240 MHz

Octal PSRAM stayed configured at 250 MHz.

| HEVC input | 320 MHz CPU (FPS) | 240 MHz CPU (FPS) | Change |
| --- | --- | --- | --- |
| 256×256 | **20.263** | 15.776 | −22.1% |
| 320×192 | **25.163** | 19.664 | −21.9% |

### Octal PSRAM at 250 and 40 MHz

The CPU stayed at 320 MHz. Each 40 MHz run decoded 2,400/2,400 frames and matched 300/300 reference CRCs. The separate paced pass showed all 300 pictures per clip.

| HEVC input | Decode FPS at 250 MHz PSRAM | Decode FPS at 40 MHz PSRAM | Change | Paced shown FPS at 40 MHz |
| --- | ---: | ---: | ---: | ---: |
| 256×256 | **20.263** | 15.748 | −22.28% | 14.997 |
| 320×192 | **25.163** | 19.379 | −22.99% | 15.001 |

### Execute-in-place from PSRAM

With the CPU at 320 MHz and octal PSRAM at 250 MHz, enabling execute-in-place (XIP) from PSRAM placed instructions and read-only data in PSRAM. The XIP build decoded 21.956 FPS at 256×256 and 27.402 FPS at 320×192. It decoded 2,400/2,400 timed pictures per clip with zero drops and matched all 300 reference CRCs. The paced pass showed 300/300 pictures per clip.

| HEVC input | Decode FPS, XIP off | Decode FPS, XIP on | Change | Paced shown FPS, XIP on |
| --- | ---: | ---: | ---: | ---: |
| 256×256 | 20.263 | **21.956** | +8.36% | 15.007 |
| 320×192 | 25.163 | **27.402** | +8.90% | 15.005 |

## Reading the result

Decode throughput followed both clocks. The drop from the 40 MHz PSRAM clock was as large as the drop from the 240 MHz CPU clock. The XIP boot recorded a higher rate at each size.

Each configuration ran once per clip, so the tables do not show a boot-to-boot spread. The two clock effects are large enough that this does not change the verdicts. Both XIP differences fell below the Mosaico decode threshold.

The paced shown FPS is close to 15 in every row where it was recorded, including the 40 MHz PSRAM runs, so it does not distinguish the settings. Full 480×480 playback and stage timings were not measured.

## Evidence

[Clock, panel and XIP records](hevc-clocks.csv) · [Tested optimizations](../../docs/tested-changes.md)
