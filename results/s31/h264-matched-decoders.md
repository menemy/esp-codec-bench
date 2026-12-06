# H.264 High on Mosaico (ESP32-S31): FFmpeg and Kawakami h264_dec with one native presenter

This benchmark includes Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

With the same display code, two-thread FFmpeg decoded and showed more frames than Kawakami h264_dec with row reconstruction on both clips: on native 480×480 testsrc2 it gained 66.72% decode and 49.89% shown throughput. Within Kawakami h264_dec, moving row reconstruction to the second core was kept, and running the qualified [PIE](../../docs/method.md#glossary) kernels on that worker was rejected. For FFmpeg, the two-slot display worker was Rejected (both arms in one boot). Serial display showed 11.071 FPS against 9.579 FPS.

## Setup

- Board and panel: Mosaico (ESP32-S31) with a 320 MHz CPU, a 250 MHz PSRAM configuration and a 40 MHz 480×480 LCD.
- Fixtures: H.264 High. The 300×300 fixture is public Big Buck Bunny scaled to fill the panel. The 480×480 fixture is native testsrc2.
- Presenter: in the first three comparisons the decoders used the same two-slot display code. The scalar CSC and display worker overlap decoder work.
- Boots: each of the first three comparisons used four boots in ABBA order (control, candidate, candidate, control). Every clip on every boot matched all 60 visible I420 CRCs, decoded 480/480 timed pictures and showed 60/60 in its display pass.
- Quantities: decode FPS, shown FPS and stage timings are defined in the [method notes](../../docs/method.md). The tables give the mean of the two boots of each arm. The linked stage notes give every boot.

## Two-thread FFmpeg and Kawakami h264_dec with row reconstruction

Informational. The control was Kawakami h264_dec with the core-1 row worker, which used PIE for pack and unpack on each clip. The candidate was two-thread FFmpeg.

| Source | Kawakami h264_dec decode FPS | FFmpeg decode FPS | Kawakami h264_dec shown FPS | FFmpeg shown FPS |
|---|---:|---:|---:|---:|
| BBB 300×300, scaled to 480×480 | 31.514 | 48.647 | 12.271 | 17.465 |
| 480×480 testsrc2, native | 12.483 | 20.812 | 6.106 | 9.152 |

On native 480×480 testsrc2, FFmpeg gained 66.72% decode and 49.89% shown throughput over Kawakami h264_dec. On 300×300 BBB the gains were 54.36% and 42.33%. Shown throughput gained less than decode. In the FFmpeg panel pass on native input, decode took 38.07 ms/frame and scalar CSC took 70.05 ms/frame, so colour conversion was the larger cost. [ABBA UARTs](../evidence/s31/presentation/kawakami-ffmpeg-matched.log) · [Per-boot decode, CSC, scale and LCD costs](../evidence/s31/presentation/kawakami-ffmpeg-matched-stages.md)

## Kawakami h264_dec scalar reconstruction on one and two cores

Kept. The control used only the decode caller, with scalar kernels on one core. The candidate moved row reconstruction to core 1 and retained scalar kernels.

| High source | Single-core decode FPS | Row-worker decode FPS | Single-core shown FPS | Row-worker shown FPS |
|---|---:|---:|---:|---:|
| 300×300 BBB, scaled to 480×480 | 24.279 | 31.507 | 11.290 | 12.274 |
| 480×480 testsrc2, native | 8.925 | 12.674 | 5.081 | 6.111 |

The row worker completed 1,140 row jobs on BBB and 1,800 on testsrc2 per verification pass. On 480×480, timed core-1 utilization rose from 0% to 57.8%, and decode p95 fell from 124.9 to 88.0 ms. [Worker counters](../evidence/s31/presentation/kawakami-row-worker.log) · [Stage splits](../evidence/s31/presentation/kawakami-row-worker-stages.md)

## Kawakami h264_dec kernel qualification on the row worker

Rejected. The control was the row worker with scalar kernels. The candidate qualified the PIE pixel kernels on the board and dispatched the ones that passed.

| H.264 High source | Rows, decode FPS | Rows + qualified PIE, decode FPS | Rows, shown FPS | Rows + qualified PIE, shown FPS |
|---|---:|---:|---:|---:|
| 300×300 BBB, scaled to 480×480 | 31.509 | 31.516 | 12.275 | 12.263 |
| 480×480 testsrc2, native | 12.674 | 12.483 | 6.111 | 6.107 |

Nine of eleven core-1 pixel kernels passed qualification. The vertical signed six-tap matched C on 2/64 cases and bilinear on 0/64. Both fell back to C. The eight-bit six-tap passed 64/64 but had no calls on these clips. Only pack and unpack ran as PIE pixel kernels. On 480×480, this reduced decode by 1.50% with nearly unchanged shown throughput. [Qualification and dispatch counters](../evidence/s31/presentation/kawakami-qualified-pie.log) · [Stage splits](../evidence/s31/presentation/kawakami-qualified-pie-stages.md)

## FFmpeg display worker with muse_yuv colour conversion

Rejected (both arms in one boot). The `muse_yuv` routines from the public [muse-gadget-sdk](../../NOTICE.md) converted YUV to RGB565. A separate two-thread FFmpeg build decoded native 480×480 testsrc2 High at 13.699 FPS. Serial display showed 11.071 FPS and a two-slot display worker showed 9.579 FPS. The four 60-frame rounds ran in one boot in the order serial, two slots, two slots, serial, and all four reached the panel. Both RGB audit passes matched.

| Display path | Shown FPS by round | Wall ms/frame | RGB preparation | Stripe fill | LCD submit | LCD completion wait | Decode overlapping LCD |
|---|---|---:|---:|---:|---:|---:|---:|
| Serial, rounds 1 and 4 | 11.0703 / 11.0708 | 90.33 | Integrated in fill | 7.19 | 2.84 | 16.30 | Unmeasured |
| Two slots, rounds 2 and 3 | 9.5805 / 9.5782 | 104.39 | 15.91 | 10.86 | 2.74 | 64.87 | 44.95 |

The two rounds of each path agree to the second decimal place, so the difference between the paths is far outside the round-to-round spread. With two slots the LCD completion wait grew from 16.30 to 64.87 ms/frame. The LCD semaphore wait includes scheduling time. The serial two-thread preset of the [decode stages study](h264-decode-stages.md) recorded 11.494–11.495 shown FPS on this fixture. [Display rounds and RGB checks](../evidence/s31/presentation/h264-display-worker.log) · [Per-boot values of the serial preset](h264-decode-stages.csv)

## Evidence

Each study links its UART record and per-boot stage notes above. The verdicts are recorded in [Tested optimizations](../../docs/tested-changes.md).
