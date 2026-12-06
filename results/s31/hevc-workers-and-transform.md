# HEVC Main on Mosaico (ESP32-S31): wavefront threads and the 32-point PIE inverse transform

Two changes to FFmpeg HEVC Main decoding were kept. With uncapped full-panel output, two wavefront threads raised decode by 40.85% and shown throughput by 20.92% at 480×480 input, reaching 11.974 decode and 5.962 shown FPS. On one thread, the 32-point [PIE](../../docs/method.md#glossary) inverse transform improved decode by 7.27% at 256×256 and 4.94% at 320×192, and full 480×480 shown throughput by 3.34% and 1.96%. A single-thread profile shows where the decode time goes.

## Setup

- Board and panel: Mosaico (ESP32-S31) with its 480×480 panel.
- Decoder and fixtures: FFmpeg HEVC Main on public Big Buck Bunny clips at 256×256, 320×192 and 480×480. Each source ran at 15 FPS.
- Boots: each of the three comparisons ran four boots in ABBA order (control, candidate, candidate, control) and checked every one of the 300 CRCs per clip per boot. Each decode measurement counted 2,400 timed frames. The profile used one boot.
- Presentation: the first thread comparison used paced presentation. The transform comparison and the second thread comparison measured full 480×480 completion.
- Quantities: decode FPS, shown FPS and stage timings are defined in the [method notes](../../docs/method.md). The tables give the mean of the two boots of each arm unless a cell lists both.

## FFmpeg wavefront parallel processing

Two threads improved decode by 10.2% at 256×256 and 12.0% at 320×192. Presentation was paced, so the shown rates cover the paced viewport and do not separate the arms. Maximum full-panel throughput and stage splits were unmeasured in this comparison. The uncapped comparison below carries the verdict.

| BBB WPP source | 1-thread decode fps | 2-thread decode fps | 1-thread shown fps | 2-thread shown fps | 1-thread decode p95 ms | 2-thread decode p95 ms |
|---|---:|---:|---:|---:|---:|---:|
| 256×256 | 20.592 | 22.687 | 15.002 | 15.003 | 87.144 / 85.675 | 74.009 / 74.587 |
| 320×192 | 25.653 | 28.728 | 15.002 | 15.000 | 85.111 / 83.406 | 68.294 / 68.216 |

The p95 cells give both boots. The two boots of an arm differ by much less than the two arms do, so the decode gain is outside the boot-to-boot spread. Shown FPS sits at the source cadence in both arms and does not measure the change. [Per-boot decode and paced presentation](../evidence/s31/presentation/hevc-wpp.log)

## Single-thread FFmpeg with the 32-point PIE inverse transform

Kept. On the profiled decoder, enabling the 32-point PIE inverse transform (ITX32) improved decode by 7.27% and 4.94% respectively. The corresponding gains in full 480×480 shown throughput were 3.34% and 1.96%. Each panel pass completed all 300 transfers, including PPA scaling. The 480×480 dimensions describe the output.

| BBB input | Scalar decode fps | PIE decode fps | Scalar shown fps | PIE shown fps |
|---|---:|---:|---:|---:|
| 256×256 | 20.165 | 21.632 | 9.420 | 9.735 |
| 320×192 | 25.169 | 26.413 | 10.451 | 10.655 |

Decode stages below are ms/frame.

| Input / transform | Parse | Entropy and residual | Motion compensation | Transform and add | Loop filter | Decode wall |
|---|---:|---:|---:|---:|---:|---:|
| 256×256 scalar | 0.19 | 6.36 | 10.49 | 16.28 | 7.05 | 49.59 |
| 256×256 PIE | 0.19 | 6.51 | 11.43 | 10.05 | 7.07 | 46.23 |
| 320×192 scalar | 0.19 | 6.07 | 8.92 | 11.52 | 4.96 | 39.73 |
| 320×192 PIE | 0.19 | 6.12 | 9.69 | 7.37 | 4.96 | 37.86 |

The gain comes from the transform-and-add stage, which fell from 16.28 to 10.05 ms/frame at 256×256 and from 11.52 to 7.37 at 320×192. Motion compensation became the largest timed decode stage for both PIE runs. Shown throughput gained less than decode: in the stage notes the presentation stages are the same in both arms. The stage notes list every boot: the two boots of each arm differ by at most one unit in the third decimal place, so both gains are outside the boot-to-boot spread. [UART records](../evidence/s31/presentation/hevc-itx32.log) · [Per-boot decode, CSC, scale, packing and LCD stages](../evidence/s31/presentation/hevc-stage-splits.md)

## Wavefront threads with uncapped native presentation

Kept. This stock-placement FFmpeg comparison used BBB HEVC Main WPP with one and two threads and full 480×480 output. Every boot and clip matched 300/300 CRCs, decoded 2,400 timed pictures and displayed 300/300 frames.

| HEVC Main source | Decode FPS, 1 thread | Decode FPS, 2 threads | Shown FPS, 1 thread | Shown FPS, 2 threads |
|---|---:|---:|---:|---:|
| 256×256 | 20.820 | 22.855 | 9.565 | 9.917 |
| 320×192 | 25.956 | 28.681 | 10.605 | 11.017 |
| 480×480 | 8.501 | 11.974 | 4.931 | 5.962 |

At 480×480 input, two threads raised decode by 40.85% and shown by 20.92%, reaching 11.974 decode and 5.962 shown FPS. The 11.017 shown FPS result used the smaller 320×192 source scaled to the panel, so it is not comparable with the native-input row.

On native input with two threads, presentation averaged 82.279 ms/frame in decode, 39.970 in CSC, 5.172 in PPA, 10.577 in resampling and packing, 5.984 in LCD submission and 23.413 in LCD wait. Decode remains the largest stage, and colour conversion is the second. The stage notes list every boot: the two boots of each arm agree to the second decimal place. [Board records](../evidence/s31/presentation/hevc-native-workers.log) · [Presentation stages by boot and source size](../evidence/s31/presentation/hevc-native-workers-stages.md)

## Single-thread HEVC decode profile

Informational. The shares are percentages of decode wall time over eight passes on one 320 MHz boot. Each clip passed all 300 picture CRCs and completed all 300 panel frames.

| BBB HEVC source | Decode FPS | Native 480×480 shown FPS | Transform + add | Motion compensation | Loop filters | Entropy + residual | Parse |
|---|---:|---:|---:|---:|---:|---:|---:|
| 256×256 | 20.358 | 9.457 | 32.32% | 21.51% | 14.13% | 12.73% | 0.45% |
| 320×192 | 25.332 | 10.499 | 28.26% | 23.02% | 12.50% | 15.19% | 0.56% |
| 480×480 | 8.375 | 4.890 | 29.90% | 28.36% | 19.18% | 5.61% | 0.19% |

At native input size transform/add and motion compensation accounted for 58.26% together. The core-1 sampler attributed 222 of 1,024 samples to the 32×32 inverse transform. The profile comes from one boot, so it has no boot-to-boot spread to compare against. [Stage counters and native display timers](../evidence/s31/presentation/hevc-native-profile.log)

## Evidence

Each study links its UART record and per-boot stage notes above. The verdicts are recorded in [Tested optimizations](../../docs/tested-changes.md).
