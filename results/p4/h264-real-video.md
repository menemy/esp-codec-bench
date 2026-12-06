# H.264 decode, correctness and native presentation on ESP32-P4

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), Kawakami h264_dec decoded the 90-frame, 480×320 Big Buck Bunny High clip at 37.450 FPS. Serial presentation to the full 480×320 panel showed 12.275 FPS with PPA colour conversion and 10.274 FPS with CPU conversion. A two-slot presenter with one LCD window per frame showed 25.369 FPS on Big Buck Bunny. The same log records 141 failures in 192 vertical-filter probe cases, and the corrected filter was timed only in serial playback on this clip (12.252 FPS, corrected two-slot rate unmeasured). One [PIE](../../docs/method.md#glossary) kernel, the vertical six-tap filter, produced wrong pixels on the captured 480×480 High stream (not redistributed). Replacing it with portable C restored 90/90 exact frames and retained 98.42% of the decode rate on that stream. Kept (correctness fix), one boot per arm.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4, 480×320 landscape panel |
| Decoder | Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player), with a row worker on the second core and PIE kernels |
| Second decoder | OpenH264, in the serial timing tables only |
| Big Buck Bunny clips | 480×320 High, 90 frames ([source, license and attribution](../examples/p4-bbb/README.md)), and a 332×720 portrait clip |
| Captured High stream | 480×480, 90 frames, not redistributed |
| Hardware JPEG clips | 256×160, a Big Buck Bunny excerpt and a synthetic moving rectangle |

Clocks, presenter and number of boots differ between the studies and are given in each section. Decode FPS, shown FPS, native shown FPS and stage timings are defined in [the method notes](../../docs/method.md). Verdicts quoted below come from the [tested changes](../../docs/tested-changes.md) ledger.

## Captured High stream frame checks

With its PIE kernels, the tuned decoder matched 40/90 reference frame CRCs on the captured High stream, with and without the row worker. Selecting portable C for the six H.264 kernels restored every reference CRC with the row worker and the shared PIE kernels still enabled. Selecting portable C for shared kernels only left the result at 40/90.

These rows are a correctness record. They cannot be reproduced from this repository because the stream is not included.

| Kernel selection, full stream | CRC matches | CRC of AU 6 |
|---|---:|---|
| PIE, worker enabled | 40/90 | `66be7259` |
| Portable C, worker enabled | 90/90 | `81ae6eb6` |
| Portable C, serial | 90/90 | `81ae6eb6` |
| PIE, serial | 40/90 | `66be7259` |
| H.264 kernels in C, other kernels PIE | 90/90 | `81ae6eb6` |
| Shared copy, average and bilinear in C | 40/90 | `66be7259` |
| Shared pack and unpack in C | 40/90 | `66be7259` |
| Shared bilinear alone in C | 40/90 | `66be7259` |

The failing kernel is isolated in [Vertical filter on captured High video](#vertical-filter-on-captured-high-video). The build with that one kernel in portable C reached 37.358 decode FPS on this stream: see [Timed replay with the corrected vertical filter](#timed-replay-with-the-corrected-vertical-filter).

Evidence: [reference and decoder CRC for each frame of the failing build](captured-high-frame-crc.csv).

## Big Buck Bunny H.264 High at 480×320

At 400 MHz CPU and 200 MHz PSRAM, the build with the [CABAC](../../docs/method.md#glossary) residual routine in instruction RAM (IRAM) and no profiling instrumentation decoded 37.450 FPS. The CPU presenter showed 10.274 FPS and the PPA presenter showed 12.275 FPS on the full panel. The board matched 90/90 reference CRCs and completed 360/360 timed LCD transfers per presenter. PPA colour conversion was Kept (both arms in one boot).

| Time per shown frame | CPU presenter | PPA presenter |
|---|---:|---:|
| Decode, output preparation and dispatch | 32.498 ms | 32.497 ms |
| Pack for conversion | 0.000 ms | 5.276 ms |
| Colour conversion | 24.359 ms | 3.216 ms |
| Identity-scale stage | 0.018 ms | 0.025 ms |
| LCD transfer and completion wait | 40.454 ms | 40.452 ms |

LCD transfer and completion wait was the longest stage in both presenters. The PPA moved colour conversion from 24.359 ms to 3.216 ms and added 5.276 ms of packing.

Evidence: [UART log of this boot](../examples/p4-bbb/uart.log) · [How to read the log, with the CSV row and flat JSON record](../examples/p4-bbb/README.md).

## CABAC residual routine in IRAM

### Instrumented build

The instrumented comparison reported one pooled rate per arm, 33.380 FPS with the 2,102-byte routine in flash and 33.859 FPS in IRAM (+1.44%, summary only, raw log not archived). The measured routine saved 0.091 ms out of a 0.424 ms reduction per frame. Each build completed 1,800 timed pictures and matched 90/90 CRCs before and after timing.

| Decode measurement | Flash control | IRAM |
|---|---:|---:|
| Wall time per frame | 29.958 ms | 29.534 ms |
| Unattributed time in decode_packet | 9.040 ms | 8.807 ms |
| CABAC residual | 6.393 ms | 6.302 ms |
| Inverse transform | 3.559 ms | 3.560 ms |
| Luma motion compensation | 2.343 ms | 2.273 ms |
| Chroma motion compensation | 1.540 ms | 1.438 ms |
| Core 0 samples in h264_cabac_residual | 20.8% | 20.0% |
| Non-idle time, core 0 / core 1 | 98.6% / 29.6% | 98.6% / 29.9% |

### Build without instrumentation

In a separate pair at 400 MHz CPU and 200 MHz PSRAM on 480×320 Big Buck Bunny, decode measured 37.316 FPS with CABAC residual decode in flash and 37.450 FPS with it in IRAM (+0.36%). PPA shown held at 12.275 FPS and CPU shown changed from 10.275 to 10.274. Each build matched 90/90 frame CRCs. The rate difference was Inconclusive (one boot per arm).

Evidence: [flash control, last section of the pass counters](../evidence/p4/presentation/serial-passes.log) · [IRAM build](../examples/p4-bbb/uart.log).

## Clock sweep

With code in flash and the CPU at 400 MHz, the 480×320 Big Buck Bunny High clip decoded at 35.536 FPS with 80 MHz PSRAM and 37.613 FPS with 250 MHz PSRAM (+5.84%). Each measured configuration completed 20 passes of 90 pictures and passed the CRC checks before and after timing.

The 400/200 MHz flash row is a separate control boot. It reached 37.316 decode FPS and 12.275 PPA shown FPS. Native PPA presentation was recorded only at 400/200 MHz: the other rows of this table are decode only. Executing from PSRAM at 400/200 MHz was Kept and halving the CPU clock to 200 MHz was Rejected, each with one boot per arm.

| CPU MHz | PSRAM MHz | Instruction source | Decode FPS | Median / p95 input-to-ready, ms |
|---:|---:|---|---:|---:|
| 400 | 200 | Flash | 37.316 (separate native control) | Unmeasured |
| 400 | 250 | Flash | 37.613 | 25.317 / 47.933 |
| 400 | 80 | Flash | 35.536 | 26.716 / 49.207 |
| 400 | 200 | PSRAM XIP | 40.192 (summary only, raw log not archived) | 23.855 / 45.933 |
| 200 | 200 | Flash | 20.463 | 46.783 / 91.294 |

Summary only for the four swept rows, raw log not archived in the repository. The control row is the last section of the [pass counters](../evidence/p4/presentation/serial-passes.log).

### Native CPU presentation across clocks

This sweep used the 90-frame 480×320 High clip, Kawakami h264_dec with DC8 and CABAC syntax renormalization, and eight-row CPU presentation. The CPU ran at the fixed frequency reported by the firmware. PSRAM frequencies are the resolved build settings. All five applications used predictor-disabled ESP-IDF v6.1.1. Each configuration booted twice, once in each traversal of the sweep. Each boot decoded 1,800 pictures, checked 90 frame CRCs against the host, and showed 90 frames on the 480×320 panel.

| CPU MHz | PSRAM MHz | Instruction source | Decode FPS | Native shown FPS |
|---:|---:|---|---:|---:|
| 400 | 200 | Flash | 33.802 | 7.521 |
| 400 | 80 | Flash | 32.370 | 7.228 |
| 400 | 250 | Flash | 33.985 | 7.565 |
| 400 | 200 | PSRAM XIP | 34.981 | 7.591 |
| 200 | 200 | Flash | 18.066 | 4.515 |

These rates predate the CABAC read-bounds checks. The [checked-in patch](h264-decoder-tuning.md) has not been re-timed.

Evidence: [per-boot rates, timings and running ELF hashes](../evidence/p4/h264-clock-native/boots.csv) · [packet hash and host frame CRCs](../evidence/p4/h264-clock-native/fixture.json).

## Hardware JPEG at 256×160

### Centered rectangle with stage timings

Both fixtures used a centered rectangle, single buffering and CPU colour conversion. Each completed 64 timed transfers and 16 RGB tolerance checks. LCD transfer accounted for 69.5% of wall time on Big Buck Bunny and 73.3% on the moving rectangle. Decode FPS and native 480×320 shown FPS were not measured in this configuration.

| Fixture | Input copy + JPEG decode | CPU colour conversion | Direct-path overhead | LCD transfer | Peak RGB error | Worst frame MAE |
|---|---:|---:|---:|---:|---:|---:|
| Big Buck Bunny | 1.799 ms | 3.103 ms | 0.007 ms | 11.271 ms | 9 | 0.044 |
| Rectangle | 1.125 ms | 2.932 ms | 0.007 ms | 11.258 ms | 9 | 0.013 |

Summary only, raw log not archived in the repository.

### Native hardware JPEG presentation

The standalone ESP-IDF hardware JPEG decoder processed two 256×160 clips, a Big Buck Bunny excerpt and a synthetic moving rectangle. The two applications used eight-row or 32-row LCD transfers and each booted twice. Both ran on predictor-disabled ESP-IDF v6.1.1. Each boot checked 16 frames per clip against full-range host JPEG output.

| Clip | Rows per transfer | Decode FPS | Shown FPS, letterboxed | Peak RGB error | Worst frame MAE |
|---|---:|---:|---:|---:|---:|
| Big Buck Bunny | 8 | 907.780 | 11.097 | 9 | 0.046 |
| Big Buck Bunny | 32 | 906.086 | 11.432 | 9 | 0.046 |
| Moving rectangle | 8 | 1595.262 | 11.166 | 9 | 0.004 |
| Moving rectangle | 32 | 1589.024 | 11.509 | 9 | 0.004 |

Decode timing covers copying the compressed data and completing hardware decode for 320 frames per clip and boot. The separate unpaced display pass showed 64 frames per clip and boot, including unpacking, CPU conversion and LCD transfer. The 480×300 picture was centered on the 480×320 panel with ten black rows above and below. The archived table reports this letterboxed rate in `shown_fps`. The error columns give the largest expanded RGB565 channel difference and the worst single-frame mean absolute error across the two boots. These fixtures have different packet hashes from the fixtures of the centered-rectangle table above. Big Buck Bunny is © 2008 Blender Foundation, CC BY 3.0.

Evidence: [boot timings, error bounds and running ELF hashes](../evidence/p4/hardware-jpeg-native/boots.csv) · [fixture and reference hashes](../evidence/p4/hardware-jpeg-native/fixtures.json).

## Single-window presentation at 480×320

With two frame slots, a single LCD window per frame and sixteen-row transfers, the Waveshare P4 showed the 90-frame Big Buck Bunny High clip at 25.369 FPS (median of 20 passes, range 25.364–25.379). The same log records 141 failures in 192 vertical-filter probe cases, and the corrected filter was timed only in serial playback on this clip (12.252 FPS, corrected two-slot rate unmeasured). The serial presenter with eight-row windows showed 13.446 FPS and the two-slot presenter with eight-row windows showed 21.588 FPS. Two slots with eight-row windows and one LCD window per frame with 16-row transfers were both Kept. Each comparison timed both arms in one boot.

The decoder was Kawakami h264_dec with every PIE kernel enabled, without the vertical filter correction. It decoded this clip at 37.721 FPS and matched 90/90 YUV CRCs in the guard passes at both ends. Each display configuration completed 1,800 frames. Decode and copy ran on core 0. Two-slot presentation ran on core 1. Input and panel dimensions matched. Wire preparation overlaps DMA and is included in LCD service.

| Presenter | Median FPS | Decode ms/frame | Frame copy | Free-slot wait | PPA CSC | Wire preparation | LCD service incl. preparation |
|---|---:|---:|---:|---:|---:|---:|---:|
| Decode only | 37.721 | 26.510 | No display stage | No display stage | No display stage | No display stage | No display stage |
| Serial, 8-row windows | 13.446 | 27.139 | 4.012 | 0.003 | 3.186 | 4.751 | 39.976 |
| Two slots, 8-row windows | 21.588 | 29.415 | 6.238 | 9.758 | 3.548 | 5.508 | 41.673 |
| Two slots, full window with 16-row transfers | **25.369** (failed vertical-filter probe in the same log, corrected serial rate 12.252 FPS, corrected two-slot rate not measured) | 29.501 | 5.470 | 3.878 | 3.533 | 5.497 | **32.813** |

Caveat: these single-window rows ran with every PIE kernel active, before moving `h264_k_tap6v_s16` to portable C. Although the 480×320 Big Buck Bunny clip passed 90/90 YUV CRCs, `h264_k_tap6v_s16` failed 141/192 kernel probe cases in [the window-timings log](../evidence/p4/presentation/window-timings.log) and produced 50 wrong frames out of 90 on the captured High stream. With the corrected vertical filter, serial PPA on 480×320 Big Buck Bunny measured 12.252 FPS (down from 12.353); corrected two-slot single-window throughput was not measured.

The serial PPA presenter with planar output showed 12.353 FPS on the same clip in the [serial timing tables](../evidence/p4/presentation/serial-modes.csv). On a separate boot, the full-window path matched the eight-row control on all 90 outgoing RGB565 CRCs. Each frame transferred 307,200 bytes in 20 ordered stripes through the final SPI fence. The write-only panel supplies no optical or display-memory readback.

Evidence: [per-pass timings and kernel probes](../evidence/p4/presentation/window-timings.log) · [transfer bounds, stripe order and RGB CRCs](../evidence/p4/presentation/window-check.log).

## Vertical filter on captured High video

Switching only `h264_k_tap6v_s16`, the vertical six-tap filter on signed 16-bit intermediates, to portable C restored all 50 failing frames out of 90 on the captured High stream. The row worker, the shared PIE kernels and the other five H.264 kernels stayed enabled. The kernel probe independently failed 141/192 cases for this function and passed 192/192 for each other kernel.

| H.264 kernels selected in C | Exact frames | Outputs changed from PIE control |
|---|---:|---:|
| None | 40/90 | 0 |
| All six | 90/90 | 50 |
| Eight-bit output tap filter alone | 40/90 | 0 |
| Horizontal signed intermediate filter alone | 40/90 | 0 |
| **Vertical signed intermediate filter alone** | **90/90** | **50** |
| IDCT4 alone | 40/90 | 0 |
| Both weighting functions | 40/90 | 0 |
| All three tap filters | 90/90 | 50 |

An eight-bit output clamp left the captured High stream at 40/90. Both Big Buck Bunny clips still matched 90/90.

Evidence: [per-frame CRCs for all eight selections](../evidence/p4/presentation/vertical-filter-crcs.log) · [kernel probe counts](../evidence/p4/presentation/window-timings.log).

### Serial timing tables

Two complete timing tables of 16 rows each, one with every PIE kernel and one with the eight-bit output clamp, cover Kawakami h264_dec and OpenH264, rotation, and CPU and PPA presentation on the full 480×320 panel. Rows with any CRC mismatch timed incorrect pixels. Each row used 20 decode passes and four display passes of 90 frames. [Both serial timing tables and stage splits](../evidence/p4/presentation/serial-modes.csv) · [Pass counters](../evidence/p4/presentation/serial-passes.log)

With all six H.264 kernels in portable C, the run completed the following 480×320 Big Buck Bunny rows. It stopped during the 332×720 portrait clip and did not reach the captured High stream. The raw counters are the third section of the pass counters.

| Decoder | Presenter | CRC | Decode FPS | Shown FPS | Decode + dispatch ms | Pack ms | CSC ms | Scale ms | LCD ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Kawakami h264_dec | CPU | 90/90 | 29.123 | 9.579 | 40.110 | 0.000 | 24.354 | 0.018 | 39.915 |
| Kawakami h264_dec | PPA | 90/90 | 29.123 | 11.296 | 40.097 | 5.271 | 3.226 | 0.027 | 39.909 |
| OpenH264 | CPU | 4/90 | 22.988 | 9.248 | 44.033 | 0.000 | 24.174 | 0.018 | 39.903 |
| OpenH264 | PPA | 4/90 | 22.988 | 10.786 | 44.044 | 5.553 | 3.180 | 0.027 | 39.913 |

## Timed replay with the corrected vertical filter

With the vertical filter in portable C, Kawakami h264_dec retained its reconstruction row worker and all other PIE kernels. It reproduced all 90 reference frames on the captured High stream, decoded at 37.358 FPS, and showed 10.187 FPS using serial PPA presentation to the full 480×320 LCD. This retained 98.42% of the decode rate with every PIE kernel. Kept (correctness fix), one boot per arm.

The timing with every PIE kernel on the captured High stream includes 50 incorrect pictures. The corrected decoder also matched 90/90 on each Big Buck Bunny clip. Each row used 1,800 timed decodes and a separate 90-frame CRC pass. Each display configuration completed 360/360 frames.

| Clip | CRC matches, all PIE → corrected | Decode FPS, all PIE → corrected | PPA shown FPS, all PIE → corrected |
|---|---:|---:|---:|
| Big Buck Bunny 480×320 | 90/90 → 90/90 | 37.465 → 36.602 | 12.353 → 12.252 |
| Big Buck Bunny 332×720 | 90/90 → 90/90 | 27.617 → 27.064 | 9.059 → 8.996 |
| Captured High stream 480×480 | 40/90 → 90/90 | 37.956 → 37.358 | 10.231 → 10.187 |

On the captured High stream, the corrected PPA path spent 34.949 ms/frame in decode and dispatch, 7.932 packing, 4.394 in CSC, 10.934 scaling and 39.958 in LCD service. The CPU presenter showed 8.558 FPS. On 480×320 Big Buck Bunny, the build with only the vertical filter in portable C decoded 36.602 FPS, against 29.123 FPS with all six H.264 kernels in portable C. The 25.369 FPS single-window result on Big Buck Bunny used every PIE kernel (failed vertical-filter probe in the same log, corrected serial rate 12.252 FPS, corrected two-slot rate not measured).

Evidence: [raw pass counters](../evidence/p4/presentation/corrected-serial-passes.log) · [CPU and PPA timings for all clips and rotations](../evidence/p4/presentation/corrected-serial-modes.csv).

## Big Buck Bunny Baseline, Main and High on the native landscape panel

The combined DC-only 8×8 and CABAC syntax-renormalization patch raised decode FPS on all three profiles of the 480×320 Big Buck Bunny excerpt and raised native shown FPS by less.

The control used Kawakami h264_dec at `ff39716a` with the portable vertical filter, PIE and the row worker. The candidate added the combined patch. Both used the same 480×320 CPU presenter with eight-row LCD transfers, a 400 MHz CPU, 200 MHz PSRAM and predictor-disabled ESP-IDF v6.1.1. Each build booted twice.

| Profile | Control decode FPS, boots 1 / 2 | Candidate decode FPS, boots 1 / 2 | Control native shown FPS, boots 1 / 2 | Candidate native shown FPS, boots 1 / 2 |
|---|---:|---:|---:|---:|
| Baseline | 42.349 / 42.350 | 47.270 / 47.271 | 7.867 / 7.868 | 8.026 / 8.026 |
| Main | 29.949 / 29.949 | 36.081 / 36.080 | 7.336 / 7.336 | 7.655 / 7.655 |
| High | 28.917 / 28.916 | 33.817 / 33.816 | 7.272 / 7.272 | 7.546 / 7.545 |

These rates predate the CABAC read-bounds checks. The [checked-in patch](h264-decoder-tuning.md) has not been re-timed.

On each boot and profile, the board decoded 1,800 pictures across 20 passes, matched all 90 visible I420 frame CRCs against host FFmpeg, and completed 90/90 full-panel transfers in a separate paced replay. The source cadence was 30 fps. High uses the Big Buck Bunny bitstream included in this repository. Baseline and Main transcode its decoded frames with no B-frames. The excerpt is licensed by the Blender Foundation under CC BY 3.0. The UART logs preserve an IDF startup message where it interrupts an ELF hash. The two surrounding hexadecimal fragments identify that running ELF.

Evidence: [per-boot counters and hashes](../evidence/p4/bbb-paired/boots.csv) · [fixture hashes and reference CRCs](../evidence/p4/bbb-paired/fixtures.json) · [High input and attribution](../examples/p4-bbb/README.md).

To reproduce Baseline and Main from the High input with FFmpeg 9.1 and libx264, run from the repository root and check both output hashes against the fixture manifest.

```sh
mkdir -p out/p4-bbb
gzip -dc results/examples/p4-bbb/bbb_480x320.h264.gz > out/p4-bbb/high_bbb.h264
for profile in baseline main; do
    ffmpeg -nostdin -v error -r 30 -i out/p4-bbb/high_bbb.h264 -frames:v 90 -an \
        -c:v libx264 -preset medium -pix_fmt yuv420p -threads 1 -profile:v "$profile" -level:v 3.0 \
        -b:v 2M -minrate 2M -maxrate 2M -bufsize 1000k \
        -x264-params 'keyint=30:min-keyint=30:scenecut=0:bframes=0:ref=1:slices=1:aud=1:repeat-headers=1:nal-hrd=cbr' \
        -f h264 "out/p4-bbb/${profile}_bbb.h264"
    python3 host/check.py results/evidence/p4/bbb-paired/fixtures.json "out/p4-bbb/${profile}_bbb.h264"
done
```
