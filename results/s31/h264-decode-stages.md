# H.264 decode stages and the two-thread FFmpeg preset on Mosaico (ESP32-S31)

At 480×480, context-adaptive binary arithmetic coding (CABAC) took the largest share of FFmpeg’s counted frame cycles on High (30.49%), followed by deblocking (27.51%) and inter prediction (25.97%). On Main, inter prediction led at 37.37%. On the same 480×480 High fixture the two-thread FFmpeg preset reached about 14.3 decode FPS and 11.5 native shown FPS and was kept. The 1.32% lower decode rate with stage counters was Inconclusive. Two control boots and one instrumented boot recorded rates.

## Stage shares of decoder cycles

### Setup

- Board: Mosaico (ESP32-S31).
- Decoder: FFmpeg H.264 built with per-stage cycle counters. The esp_h264 Baseline backend provides no internal stage breakdown.
- Fixtures: five FFmpeg clips (High and Main, 320×320 and 480×480) and two esp_h264 Baseline clips without stage counters.
- Boots: two profile boots, a first profile and a repeat with the instrumented build (91r).
- Measurement: each percentage is a share of decoder cycles counted during the 60-frame reference-check pass of a clip.

### Results

Bold marks the largest share of counted cycles for each clip.

First profile:

| FFmpeg clip | Entropy | Inter | Deblock | Residual | Intra | Other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `high_320x320_30` | **33.92**% | 22.58% | 26.02% | 6.01% | 1.80% | 9.68% |
| `high_480x480_30` | **30.49**% | 25.97% | 27.51% | 5.86% | 2.01% | 8.16% |
| `main_480x480_30` | 35.29% | **37.37**% | 13.81% | 3.58% | 2.56% | 7.39% |
| `main_320x320_30_s1_b0` | **39.68**% | 20.76% | 20.32% | 4.52% | 3.14% | 11.58% |
| `high_320x320_30_s4_b2` | **35.30**% | 25.02% | 20.28% | 4.52% | 2.61% | 12.27% |

All seven clips, including the two esp_h264 Baseline clips, decoded 480/480 timed frames and matched 60/60 reference CRCs each. The display failed before the first frame, so this boot reports both decode FPS and native shown FPS as unavailable. The LCD clock check was corrected before the repeat.

Repeat profile:

| FFmpeg clip | Entropy | Inter | Deblock | Residual | Intra | Other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `high_320x320_30` | **33.98**% | 21.58% | 24.66% | 5.75% | 1.73% | 12.29% |
| `high_480x480_30` | **31.20**% | 23.99% | 26.26% | 5.59% | 1.95% | 11.01% |
| `main_480x480_30` | 34.94% | **36.54**% | 12.55% | 3.55% | 2.31% | 10.12% |
| `main_320x320_30_s1_b0` | **39.43**% | 19.54% | 18.97% | 4.44% | 2.99% | 14.63% |
| `high_320x320_30_s4_b2` | **34.75**% | 24.15% | 19.26% | 4.19% | 2.44% | 15.21% |

### Reading the result

The two profile boots give the same order of stages for every clip. Entropy decoding leads on four of the five clips, and inter prediction leads on Main at 480×480. The shares themselves moved between the boots, most visibly in Other, which was larger in the repeat on every clip. The shares are therefore a guide to where the cycles go, not a measurement to the second decimal place.

## Two-thread preset against the one-thread control

### Setup

- Board and panel: Mosaico (ESP32-S31), native 480×480 output on a 40 MHz LCD clock.
- Candidate: the two-thread FFmpeg preset. It also changed entropy-code placement and decoder optimizations.
- Control: one thread at `-O2`.
- Fixture: the synthetic testsrc2 H.264 High fixture at 480×480. All five boots used the same High bitstream.
- Boots: four boots in ABBA order (control, candidate, candidate, control), plus the instrumented one-thread profile boot from the repeat above. The evidence keys in the table match the `run` column of the per-boot CSV.
- Measurement: shown rates and LCD timings cover the two middle 60-frame passes with paired-row reuse. Decode FPS, native shown FPS and stage timings are defined in the [method notes](../../docs/method.md).

### Results

| Boot and preset | Evidence key | Decode FPS | Native shown FPS | Mean decode ms | RGB fill ms | LCD submit ms | LCD wait ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Instrumented one-thread profile | 91r profile (summary only for rates and timings, raw log not archived) | 8.212 | 6.713 | 121.380 | 6.376 | 2.897 | 17.100 |
| One thread `-O2`, opening | 92r O2 opening (summary only, raw log not archived) | 8.322 | 6.799 | 119.780 | 6.262 | 2.941 | 17.342 |
| Two-thread preset, first | 92r worker first (summary only, raw log not archived) | 14.295 | 11.495 | 69.419 | 7.154 | 2.838 | 16.343 |
| Two-thread preset, second | 92r worker second (summary only, raw log not archived) | 14.290 | 11.494 | 69.442 | 7.148 | 2.841 | 16.348 |
| One thread `-O2`, closing | 92r O2 closing (summary only, raw log not archived) | 8.322 | 6.799 | 119.777 | 6.261 | 2.940 | 17.342 |

Each of the four ABBA boots decoded all 3,360 timed frames and matched all 420 reference CRCs across seven fixtures.

### Reading the result

The opening and closing one-thread `-O2` boots both measured 8.322 decode and 6.799 shown FPS, and the two boots of the two-thread preset differ only in the third decimal place. The difference between the arms is far outside the boot-to-boot spread. Across the two candidate boots, the preset improved decode by 71.7% and native shown throughput by 69.1%. Because the preset also changed entropy-code placement and decoder optimizations, these gains apply to the complete preset and not to the second thread alone.

The instrumented boot decoded 1.32% slower than the two uninstrumented control boots. The difference was below the Mosaico decode threshold.

## Evidence

[First-profile stage counters and per-clip results](../evidence/s31/h264-stage-profile.log) · [Repeat-profile stage counters](../evidence/s31/h264-91r-stage-cycles.log) · [Native Baseline, Main and High results by boot](h264-decode-stages.csv) · [Tested optimizations](../../docs/tested-changes.md)
