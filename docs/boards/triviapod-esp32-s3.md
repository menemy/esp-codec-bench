# TriviaPOD (ESP32-S3)

- **Playback at native 466×466.** Motion JPEG at quality 75 held 15.00 native shown FPS over audio time, excluding startup, with 900 of 900 pictures shown. H.264 High reached 12.216 native shown FPS unpaced.
- **Paced H.264 High.** With hot decoder code in instruction RAM (IRAM), FFmpeg 9.1 scaled 360×360 to 466×466 and showed 4,843 of 5,760 frames from a 24 fps source with audio. Across four boots, playback averaged 20.179 native shown FPS excluding startup, with CRCs sampled on the first 12 of 1,440 frames per boot.
- **Decode and panel wait.** At 466×466 and a 40 MHz panel clock, the two-core testsrc2 pipeline spent 80.376 ms/frame decoding H.264 High and 0.530 waiting for the LCD. The serial limited-range pipeline spent 86.478 ms/frame decoding and 23.190 waiting for the LCD.

The paced player and the FFmpeg panel pipelines used companion firmware outside this repository. Decode FPS, native shown FPS, shown FPS and stage timings are defined in [the method page](../method.md).

## Hardware as measured

| Item | Value | Stated by |
|---|---|---|
| Chip | ESP32-S3. In the two-core panel pipeline, core 0 decoded and core 1 converted the pictures and drove the LCD. | [Board preset](../../firmware/boards/sdkconfig.triviapod) · [Trials](../../results/s3/decoder-and-display-trials.md) |
| CPU clock | 240 MHz | [Board preset](../../firmware/boards/sdkconfig.triviapod) |
| PSRAM | 8 MB, octal mode at 80 MHz. | [Boot log](../../results/evidence/s3/paced-h264-vp9/vp9-234-control-rows-repeat-1-repeat1.log) · [Board preset](../../firmware/boards/sdkconfig.triviapod) |
| Flash | 32 MB. The companion player kept its media in a 24 MiB movie partition. | [Board preset](../../firmware/boards/sdkconfig.triviapod) · [Motion JPEG page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Panel | 466×466 CO5300 over QSPI, RGB565 | [README](../../README.md) · [Panel bring-up](../../firmware/main/status_lcd.c) |
| Panel clock | 40 MHz for playback, 80 MHz in the clock comparison. Standalone preset uses the CO5300 driver's QSPI default, clock unrecorded. | [Trials](../../results/s3/decoder-and-display-trials.md) |
| Caches | 32 KiB instruction and 64 KiB data caches in the paced H.264 builds. The cache studies compared 16 and 32 KiB instruction caches. | [Paced H.264 page](../../results/s3/h264-paced-cabac-iram.md) |
| ESP-IDF | v6.1.1 for the standalone firmware and most rows. The esp_h264 sweep rows record v6.0.3. | [Board table](../../results/board.csv) |

Repeat 1 and repeat 2 identify the two TriviaPOD boards.

## Decode throughput by codec

Every row is decode only. In rows sourced from the board table, the exact-output column gives the number of frame CRCs checked: the collector accepts a capture only with zero mismatches. Rows labelled testsrc2 use the synthetic test pattern. Rows labelled "kernel trial" come from paired kernel comparisons on separate 320×192 fixtures with their own control, so they are not comparable with the Big Buck Bunny sweep rows.

| Codec and profile | Decoder and configuration | Input | Decode FPS | Exact-output check | Source |
|---|---|---|---:|---|---|
| H.264 Baseline | esp_h264 1.5.0, hot code in IRAM, 32 KiB instruction cache | 320×192 | 44.570 | 600/600 decoded, 30/30 CRCs | [IRAM study](../../results/s3/decoder-iram-on-esph264-baseline.md) |
| H.264 Baseline | esp_h264 1.5.0, sweep build on ESP-IDF v6.0.3 | 320×192, testsrc2 | 39.151 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | FFmpeg 9.1, one thread, tuned `-Os` build | 320×192, testsrc2 | 36.653 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | FFmpeg 9.1, one thread, stock `-O2` | 320×192, testsrc2 | 15.060 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | esp_h264 1.5.0, sweep build on ESP-IDF v6.0.3 | 466×466, testsrc2 | 19.000 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Main | Kawakami h264_dec, scalar, one core | 320×192, testsrc2 | 16.216 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Main | FFmpeg 9.1, one thread, stock `-O2` | 320×192, testsrc2 | 14.669 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | FFmpeg 9.1, tuned `-Os` build, code and read-only data executed from PSRAM | 320×192 | 32.210 (one boot per arm in the clock comparison) | 600/600 decoded, 30/30 CRCs | [Clocks and XIP](../../results/s3/cpu-clocks-psram-speed-and-xip.md) |
| H.264 High | FFmpeg 9.1, one thread, tuned `-Os` build | 320×192, testsrc2 | 29.629 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | Kawakami h264_dec, scalar, one core | 320×192, testsrc2 | 14.243 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | FFmpeg 9.1, one thread, stock `-O2` | 320×192, testsrc2 | 11.597 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | FFmpeg 9.1, one thread, tuned `-Os` build | 466×466, testsrc2 | 14.151 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | OpenH264 2.6.0-esp2 | 466×466, testsrc2 | 7.653 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| HEVC Main | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 11.046 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| HEVC Main | FFmpeg 9.1, `-O2` | 466×466, Big Buck Bunny | 2.717 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| VP9 | libvpx v1.17.0, two row threads | 320×192, Big Buck Bunny | 18.260 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| VP9 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 11.527 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| VP9 | libvpx v1.17.0, two row threads | 466×466, Big Buck Bunny | 5.125 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| AV1 | dav1d 1.5.5, one thread | 320×192, Big Buck Bunny | 9.682 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| AV1 | dav1d 1.5.5, one thread | 466×466, Big Buck Bunny | 2.624 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| VP8 | libvpx with single-instruction, multiple-data (SIMD) DC reconstruction (control 43.991) | 320×192, kernel trial | 45.993 on both repeats | Four timed passes per arm, 24/24 frame CRCs | [Trials](../../results/s3/decoder-and-display-trials.md) |
| VP8 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 34.072 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-4 Part 2 | FFmpeg with SIMD 8-column IDCT (control 67.561) | 320×192, kernel trial | 76.274 | Four timed passes per arm, 24/24 frame CRCs | [Trials](../../results/s3/decoder-and-display-trials.md) |
| MPEG-4 Part 2 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 66.044 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-2 | FFmpeg with SIMD 8-column IDCT (control 70.799) | 320×192, kernel trial | 83.282 | Four timed passes per arm, 24/24 frame CRCs | [Trials](../../results/s3/decoder-and-display-trials.md) |
| MPEG-2 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 64.339 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-1 | FFmpeg with SIMD 8-column IDCT (control 76.970) | 320×192, kernel trial | 89.337 | Four timed passes per arm, 24/24 frame CRCs | [Trials](../../results/s3/decoder-and-display-trials.md) |
| MPEG-1 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 70.897 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| Motion JPEG | FFmpeg with SIMD 8-column IDCT (control 50.785) | 320×192, kernel trial | 71.165 | Four timed passes per arm, 24/24 frame CRCs | [Trials](../../results/s3/decoder-and-display-trials.md) |
| Motion JPEG | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 56.052 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| Motion JPEG | FFmpeg 9.1, `-O2` | 466×466, Big Buck Bunny | 17.009 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| H.263 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 82.297 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| MS MPEG-4 v3 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 77.990 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| Theora | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 59.809 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| WMV1 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 78.261 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |
| WMV2 | FFmpeg 9.1, `-O2` | 320×192, Big Buck Bunny | 68.117 | 8 timed passes, 384/384 decoded, 48 CRCs checked | [Board table](../../results/board.csv) |

The board table also holds 232×232 rows for the sweep codecs and an esp_h264 Baseline size ladder from 128×128 to 466×466.

## Shown on the panel

These measurements used the full 466×466 panel at 40 MHz. Decode and display work can overlap on separate cores. The result tables use the evidence key `EE` for the ESP32-S3 SIMD kernels.

| Input | Output | Presenter or pipeline | Pacing | Native shown FPS | Frames | Stages, ms/frame | Source |
|---|---|---|---|---:|---|---|---|
| Motion JPEG 466×466, quality 75 | 466×466, no scaling | esp_new_jpeg direct to RGB565 | With audio | 15.00 over audio time, excluding startup | 900 of 900 shown, zero audio underruns | Decode including conversion 36.76, scale 0, panel work 28.05. LCD wait was not timed separately. | [Motion JPEG page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Motion JPEG 466×466, quality 75 | 466×466, no scaling | FFmpeg with SIMD column IDCT, decode on core 0, SIMD conversion and LCD on core 1 | Unpaced | 20.520 | Two timed passes, 900 of 900 per pass, 900 YUV and RGB565 CRCs | Decode 48.623, conversion 23.418, scale 0<br>LCD submit + wait 10.114 | [Motion JPEG page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Motion JPEG 466×466, quality 75 | 466×466, no scaling | FFmpeg with SIMD column IDCT and SIMD conversion, serial on one core | Unpaced | 10.483 | Two timed passes, 900 of 900 per pass, 900 YUV and RGB565 CRCs | Decode 47.296, conversion 18.354, scale 0<br>LCD submit + wait 29.559 | [Motion JPEG page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Motion JPEG 466×466, quality 75 | 466×466, no scaling | FFmpeg with SIMD column IDCT | With audio | 10.600 over the source minute, excluding startup | 636 of 900 shown | Not recorded per stage | [Trials](../../results/s3/decoder-and-display-trials.md) |
| H.264 Baseline 466×466, testsrc2 | 466×466, no scaling | FFmpeg tuned build, decode on core 0, conversion and LCD on core 1 | Unpaced | 13.746 | 40 of 40 shown, 40 CRCs checked | Decode 71.264, conversion 36.134, scale 0, LCD wait 0.528 | [Board table](../../results/board.csv) |
| H.264 High 466×466, testsrc2 | 466×466, no scaling | FFmpeg tuned build, decode on core 0, conversion and LCD on core 1 | Unpaced | 12.216 | 40 of 40 shown, 40 CRCs checked | Decode 80.376, conversion 36.336, scale 0, LCD wait 0.530 | [Board table](../../results/board.csv) |
| H.264 High 466×466, limited range | 466×466, no scaling | FFmpeg, SIMD conversion, two cores | Unpaced | 10.676 | Two timed passes per arm per boot, 30/30 I420 and RGB565 CRCs | Decode 91.867, conversion 24.204, scale 0, LCD wait 0.683 | [Trials](../../results/s3/decoder-and-display-trials.md) |
| H.264 High 466×466, limited range | 466×466, no scaling | FFmpeg, SIMD conversion, serial | Unpaced | 7.346 | Two timed passes per arm per boot, 30/30 I420 and RGB565 CRCs | Decode 86.478, conversion 19.331, scale 0, LCD wait 23.190 | [Trials](../../results/s3/decoder-and-display-trials.md) |
| H.264 Baseline 466×466 | 466×466, no scaling | esp_h264 1.5.0, SIMD conversion, two cores | Unpaced | 12.852 | 60 pipeline frames completed in two timed passes on one boot | Decode 61.003, conversion 21.750, scale 0, LCD wait 1.955 | [Trials](../../results/s3/decoder-and-display-trials.md) |
| H.264 Baseline 466×466 | 466×466, no scaling | esp_h264 1.5.0, single-task decode, hot code in IRAM, 32 KiB instruction cache | Unpaced | 6.140 | 30/30 replay frames, 30/30 CRCs | Not measured | [IRAM study](../../results/s3/decoder-iram-on-esph264-baseline.md) |
| H.264 High 240×240, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, full-pixel copy and vertical six-tap filter, with reconstruction and luma deblocking in IRAM | 24 fps source with audio, startup excluded | 23.250 on both boots, CRCs sampled on the first 12 of 1,440 frames per boot | 45 dropped on each of two boots | Not recorded | [Panel table](../../results/panel.csv) |
| H.264 High 336×336, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, same copy, filter and IRAM placements as the 240×240 row | 24 fps source with audio, startup excluded | 15.767 on both boots, CRCs sampled on the first 12 of 1,440 frames per boot | 494 dropped on each of two boots | Not recorded | [Panel table](../../results/panel.csv) |
| H.264 High 352×352, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, entropy decoder (CABAC) macroblock routine in IRAM | 24 fps source with audio, startup excluded | 17.633 and 17.667, CRCs sampled on the first 12 of 1,440 frames per boot | 1,058 / 1,440 and 1,060 / 1,440 shown | Not recorded | [Paced H.264 page](../../results/s3/h264-paced-cabac-iram.md) |
| H.264 High 352×352, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, control with the routine in flash | 24 fps source with audio, startup excluded | 14.850, CRCs sampled on the first 12 of 1,440 frames per boot | 891 / 1,440 shown | Not recorded | [Paced H.264 page](../../results/s3/h264-paced-cabac-iram.md) |
| H.264 High 360×360, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, full IRAM placement set, seven frame slots, explicit branch for the less probable CABAC symbol | 24 fps source with audio, startup excluded | 20.179 pooled over four boots, CRCs sampled on the first 12 of 1,440 frames per boot | 4,843 of 5,760 shown in four minutes (1,210, 1,211, 1,211 and 1,211 of 1,440 per boot) | Not recorded | [Paced H.264 page](../../results/s3/h264-paced-cabac-iram.md) |
| H.264 High 360×360, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, control with CABAC code in flash | 24 fps source with audio, startup excluded | 13.733, CRCs sampled on the first 12 of 1,440 frames per boot | 824 / 1,440 shown | Not recorded | [Paced H.264 page](../../results/s3/h264-paced-cabac-iram.md) |
| VP9 234×234 with AAC | Scaled to 466×466, nearest | Two-core player: decode on core 0, scaling, conversion and LCD on core 1 | 15 fps source with audio | 15.000 over audio, 14.849 including startup | 5,400/5,400 shown over six boots | Decode 60.332, conversion 15.374, scale 10.144, LCD wait 0.863 | [Motion JPEG and VP9 page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| VP9 248×248 with AAC | Scaled to 466×466, nearest | Same two-core player | 15 fps source with audio | 15.000 over audio (failed sync on all three boots), 14.836 including startup. Rejected. | 2,700/2,700 shown | Decode 63.735, conversion 15.528, scale 15.423, LCD wait 0.865 | [Motion JPEG and VP9 page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| VP9 260×260 with AAC | Scaled to 466×466, nearest | Same two-core player | 15 fps source with audio | 14.933 over audio, 14.730 including startup | 4,480/4,500 shown, failed audio sync on all five boots | Decode 63.867, conversion 15.643, scale 17.133, LCD wait 0.891 | [Motion JPEG and VP9 page](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| VP9 234×234, Big Buck Bunny | Scaled to 466×466 | FFmpeg 9.1, control player (evidence key `Paced audio, 466x466 RGB565, control`) | 24 fps source with audio, startup excluded | 18.067 and 18.100, CRCs sampled on the first 12 of 1,440 frames per boot | 356 and 354 dropped | Not recorded | [Panel table](../../results/panel.csv) |
| VP9 466×466 | 466×466, no scaling | libvpx, two row threads, SIMD motion compensation, SIMD conversion on a core 1 display worker | Unpaced | 3.634, pooled on one boot | 32/32 I420 and RGB565 CRCs, 64 timed transfers in two passes | Decode not measured, conversion 83.43, scale 0, LCD wait not measured | [Native VP9 page](../../results/s3/native-vp9-with-the-co5300-panel.md) |

In the paced H.264 rows the CRC sample covered both decoded and panel output. Each boot played 960,000 audio samples with zero underruns.

## Choosing an input

- **About 15 shown FPS with audio at full panel.** Over audio time, two options showed every frame of a 15 fps source: Motion JPEG at native 466×466 and quality 75 through esp_new_jpeg, and VP9 with AAC at 234×234 with nearest-neighbour scaling. Motion JPEG is the only one that is not upscaled. H.264 High at 336×336 also showed about 15 FPS, but of a 24 fps source and with drops.
- **About 20 shown FPS.** H.264 High at 360×360 with the full IRAM placement set. A 24 fps source still dropped frames at this size, so the result is a rate of about 20, not a clean 24.
- **About 24 shown FPS.** H.264 High at 240×240 is the only measured input near the source cadence, with drops in every minute.
- **VP9 above 234×234 at 15 FPS with AAC does not fit.** At 248×248 every frame was shown but audio sync failed. At 260×260 frames were dropped.
- **Native 466×466 with an inter-frame codec does not reach 15 FPS.** H.264 Baseline and High stayed below it in every presenter in the table. Native VP9 stayed below 4 shown FPS. HEVC and AV1 decoded below 3 FPS at 466×466 before any display work.
- Without the FFmpeg port, the standalone firmware offers esp_h264 (Baseline) and scalar Kawakami h264_dec. Their 320×192 decode rates are in the first table. Full-panel shown FPS for a scaled 320×192 input was not measured with them.

## Limits and failures

- **80 MHz QSPI was not accepted.** Raising the panel clock from 40 to 80 MHz gave +10.77% shown (9.686 → 10.729 FPS) on 234×234 VP9 scaled to the panel with direct nearest-neighbour stripes. Outgoing pixels passed CRC and all transfers completed. Both read-back (RAMRD) attempts failed calibration at 40 MHz and the 80 MHz output had no visual confirmation, so the change is recorded as Rejected. The accepted configuration used 40 MHz.
- **Missed 15 FPS deadlines at native size.** In the two-core H.264 study, all 120 timed FFmpeg High pipeline frames and all 60 esp_h264 Baseline pipeline frames missed their 15 FPS deadlines.
- **Audio sync at 248×248 VP9.** Video lagged audio by up to 123 ms against a 67 ms limit on all three boots, although every frame was shown.
- **Paced Motion JPEG through FFmpeg.** With audio, the FFmpeg column-IDCT path showed 636 of 900 pictures. The esp_new_jpeg path showed 900 of 900.
- **Incomplete capture.** In the paced 360×360 study, the first capture with both residual routines in IRAM lost its serial connection before the final counters. Two later boots have complete counters.
- **Sampled CRC check.** The paced H.264 boots verified 12 frame and panel CRC pairs, not all 1,440 frames.
- **Kawakami h264_dec runs scalar on one core here.** Pixel instructions (PIE) and the row worker are disabled in the S3 builds.
- **Rebuild scope.** The FFmpeg, libvpx, dav1d and OpenH264 rows come from companion ports and player builds that are not part of the standalone firmware. The method page lists what can be rebuilt.
- **Compiler flags that slowed FFmpeg H.264 High at 320×192:** `-O3` (29.019 → 25.663 decode FPS) and link-time optimization (29.035 → 21.327).
- **Lower clocks.** In a single-boot CPU sweep, the CPU at 160 MHz gave 21.582 decode FPS and 80 MHz gave 11.684, against 29.990 at 240 MHz. Lowering the CPU to 160 or 80 MHz was Rejected, both arms in one boot. PSRAM at 40 MHz gave 26.585 against 29.994 at 80 MHz (Rejected, one boot per arm).

## Tuning that mattered

Paired comparisons used the order control, candidate, candidate, control (ABBA) where the pages say so.

- **Instruction cache from 16 to 32 KiB.** FFmpeg H.264 High at 320×192: 11.571 → 20.947 decode FPS and +49.14% shown at source size (8.520 → 12.707, centred 320×192 picture). [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Hot decoder code in IRAM for paced H.264 High.** Excluding startup and sampling decoded and panel CRCs on the first 12 of 1,440 frames per boot, moving the CABAC macroblock decoder alone gave +19.42% shown at 360×360 (13.733 → 16.400 pooled). With the same timing and CRC sample, the final configuration showed 4,843 of 5,760 frames at 20.179 FPS across four boots. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Conversion and LCD work on the second core.** H.264 High at 466×466: +45.33% shown (7.346 → 10.676). [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **SIMD colour conversion.** Serial 466×466 limited-range presenter: +58.01% shown (4.649 → 7.346). On the Motion JPEG minute, conversion time fell from 66.037 to 18.354 ms/frame. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **`-Os` in place of `-O2` for FFmpeg.** +3.18% decode (29.051 → 29.976) and 226,192 fewer application bytes. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Two libvpx row threads at native 466×466.** +42.63% decode (3.652 → 5.209). [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)

## Tables and evidence

Tables:

- [Board table](../../results/board.csv): decode and display records.
- [Panel table](../../results/panel.csv): paced and presentation rows.
- [Paced H.264 boots](../../results/s3/h264-paced-cabac-iram.csv) · [Player results](../../results/s3/player.csv) · [Fixed VP9 passes](../../results/s3/fixed-vp9-exact-csc.csv)
- [H.264 clocks](../../results/s3/h264-clocks.csv) · [Instruction cache](../../results/s3/h264-icache.csv) · [FFmpeg compiler flags](../../results/s3/ffmpeg-compiler.csv)
- [QSPI and VP9 stages](../../results/s3/qspi-vp9-stages.csv) · [VP9 panel stages](../../results/s3/vp9-panel-stages.csv) · [VP9 across ESP-IDF versions](../../results/s3/vp9-idf.csv) · [Kawakami across ESP-IDF versions](../../results/s3/kawakami-idf.csv)

Result pages:

- [Decoder and display trials](../../results/s3/decoder-and-display-trials.md)
- [Paced H.264 High playback with CABAC in IRAM](../../results/s3/h264-paced-cabac-iram.md)
- [Native Motion JPEG and fixed VP9 tiers](../../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md)
- [Fixed-tier VP9 playback with AAC](../../results/s3/vp9-fixed-comparisons.md)
- [Native VP9 with the CO5300 panel](../../results/s3/native-vp9-with-the-co5300-panel.md)
- [Instruction cache on esp_h264 Baseline](../../results/s3/instruction-cache-on-esph264-baseline.md) · [Decoder IRAM on esp_h264 Baseline](../../results/s3/decoder-iram-on-esph264-baseline.md)
- [Instruction cache on H.264 High](../../results/s3/instruction-cache-on-h264-high.md)
- [CPU clocks, PSRAM speed and XIP](../../results/s3/cpu-clocks-psram-speed-and-xip.md)
- [FFmpeg compiler optimization](../../results/s3/ffmpeg-compiler-optimization.md)
- [H.264 full-pel motion compensation](../../results/s3/h264-full-pel-motion-compensation.md) · [Reference window cache](../../results/s3/h264-reference-window-cache.md) · [Reconstruction and deblocking in IRAM](../../results/s3/h264-reconstruction-and-deblocking-in-iram.md)
- [Kawakami h264_dec across ESP-IDF versions and compiler flags](../../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md)
- [libvpx VP8 and VP9 DC reconstruction](../../results/s3/libvpx-vp8-and-vp9-dc-reconstruction.md)
- [SIMD decode and display measurements](../../results/s3/simd-decode-and-display-measurements.md)
- [Codecs by board](../../results/codecs-by-board.md) · [Tested changes](../tested-changes.md) · [Method](../method.md)
