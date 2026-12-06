# Tuning recipes

These twelve recipes cover measured decoder and display changes on ESP32-C3, ESP32-S3, ESP32-S31 and ESP32-P4, including steps whose speed effect was not resolved. Recipe 10 includes a correctness fix that cost 1.58% in decode speed. Recipe 11 distinguishes a comparison of two decoders from the strip-versus-whole-frame trial within one decoder. See the [ledger verdicts](tested-changes.md), the [method notes](method.md) and [glossary](method.md#glossary).

The boards are TriviaPOD (ESP32-S3) with a 466×466 panel, Mosaico (ESP32-S31) with a 480×480 panel, Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), measured in 480×320 landscape, and an ESP32-C3 without a panel. Board notes: [ESP32-C3](boards/esp32-c3.md) · [TriviaPOD](boards/triviapod-esp32-s3.md) · [Mosaico](boards/mosaico-esp32-s31.md) · [Waveshare P4](boards/waveshare-esp32-p4.md).

## Contents

| Recipe | Chips | Example measurement on the named board and input | Cost |
|---|---|---|---|
| [1. 32 KiB instruction cache](#1-32-kib-instruction-cache-on-esp32-s3) | ESP32-S3 | TriviaPOD, FFmpeg H.264 High 320×192 centered: +49.14% shown (8.520 → 12.707 FPS) | 16 KiB of contiguous internal RAM |
| [2. SIMD colour conversion and presentation on the second core](#2-simd-colour-conversion-and-presentation-on-the-second-core) | ESP32-S3 | TriviaPOD, FFmpeg H.264 High 466×466: +58.01% shown (4.649 → 7.346 FPS) for the converter and +45.33% (7.346 → 10.676 FPS) for the second core. All three presenters ran on each of two boots. The VP9 display-worker effect with two row threads was not resolved | The second core, two stripe buffers, a frame copy for decoders that own their output |
| [3. Hot decoder routines in IRAM](#3-hot-decoder-routines-in-iram) | ESP32-S3, ESP32-S31, ESP32-P4 | TriviaPOD, FFmpeg H.264 High 360×360 with paced audio: +19.42% shown (13.733 → 16.400 FPS pooled, start-up excluded). Decoded and panel CRCs matched for the first 12 of 1,440 frames per boot. A start-up-inclusive rate was not recorded. The wide-copy alignment check, extra frame slots and shared CABAC decision routine on TriviaPOD were not resolved. Neither was the residual-IRAM step on the Waveshare P4 | Internal RAM. Some placements slowed playback |
| [4. SIMD inverse transform kernels](#4-simd-inverse-transform-kernels) | ESP32-S3, ESP32-S31, ESP32-P4 | TriviaPOD, FFmpeg Motion JPEG 320×192: +40.13% decode (50.785 → 71.165 FPS) with both arms in one boot, four timed passes each. The separate MPEG-1 DC reconstruction effect was not resolved | One kernel per transform, each checked against the scalar output |
| [5. A second decoder thread](#5-a-second-decoder-thread) | ESP32-S3, ESP32-S31, ESP32-P4 | TriviaPOD, libvpx VP9 466×466: +42.63% decode (3.652 → 5.209 FPS) with both arms in one boot | The second core is no longer free for presentation |
| [6. Optimization level per component](#6-optimization-level-per-component) | ESP32-S3, ESP32-S31, ESP32-P4 | TriviaPOD, dav1d AV1 320×192, `-O2` → `-Os`: +7.55% decode (4.777 → 5.138 FPS) | Flag choice depends on the decoder and input |
| [7. Bus and memory clocks and code in PSRAM](#7-bus-and-memory-clocks-and-code-in-psram) | ESP32-S3, ESP32-S31, ESP32-P4 | Mosaico, FFmpeg H.264 High 480×480, panel clock 48 → 80 MHz: +10.96% shown (16.0466 → 17.8048 FPS) from one boot per arm. The Mosaico HEVC speed effect of running code from PSRAM was not resolved | On TriviaPOD, code in PSRAM reduced the largest free PSRAM block by 0.75 MiB |
| [8. Two frame slots and one LCD window per frame](#8-two-frame-slots-and-one-lcd-window-per-frame) | ESP32-S31, ESP32-P4 | Waveshare P4, Kawakami h264_dec High 480×320: +60.55% shown for two slots with eight-row windows (13.446 → 21.588 FPS) and +17.51% for one window per frame with 16-row transfers (21.588 → 25.369 FPS) on one shared boot. The vertical six-tap kernel failed its probe in the same log. With the portable C filter, serial playback reached 12.252 FPS. Corrected two-slot playback was not measured. On TriviaPOD the effect of adding more slots to the two-slot player was not resolved | A second frame buffer and a presenter task |
| [9. PPA colour conversion](#9-ppa-colour-conversion) | ESP32-P4, ESP32-S31 | Waveshare P4, Kawakami h264_dec High 480×320: +19.48% shown (10.274 → 12.275 FPS) with both arms in one boot. On Mosaico the PPA input-buffer placement effect was not resolved | A packing stage and a CPU fallback path |
| [10. CABAC residual reader and DC-only path in the Kawakami H.264 decoder](#10-cabac-residual-reader-and-dc-only-path-in-the-kawakami-h264-decoder) | ESP32-S31, ESP32-P4 | Mosaico, single-slice Main 320×320, residual CABAC table cache: +3.14% shown (14.756 → 15.220 FPS). Waveshare P4, synthetic High 480×320, DC-only path: +3.48% decode (39.703 → 41.084 FPS) | A patch on the decoder source |
| [11. Whole-frame Motion JPEG output](#11-whole-frame-motion-jpeg-output-on-esp32-c3) | ESP32-C3 | ESP32-C3, Motion JPEG 160×160: strips 75.453 → whole frame 75.698 decode FPS in prototype trials with one control run (not resolved, summary only, raw log not archived) | Internal heap: 107,520 additional bytes at 240×240 against strip output |
| [12. A smaller input scaled to the panel](#12-a-smaller-input-scaled-to-the-panel) | ESP32-S3, ESP32-S31 | TriviaPOD, VP9 with audio scaled to 466×466: 234×234 showed 15.000 FPS over audio time and 14.849 including start-up, with 6/6 boots passing. At 260×260 the rates were 14.933 and 14.730, with 0/5 boots meeting the sync criterion. Decoded and panel CRCs covered all 900 reference frames per boot | Picture detail, and a scaling stage |

## How to use a recipe

Use stage timings or a sampling profile to identify what limits playback. For example, when LCD transfers take longer than decoding, a faster decoder can leave shown FPS nearly unchanged.

To test a change on another build, use the following checks.

1. Verify output against the reference for the same stream and decoder. Check the displayed pixels when the change affects conversion or scaling. A timing that includes incorrect pictures cannot establish a speed gain. [Host check](../host/check.py)
2. Boot the same board four times in control, candidate, candidate, control order (ABBA).
3. Compare the percentage difference between the boot means with the larger arm spread. With one boot per arm, both arms in one boot, or one pooled rate per arm without per-boot values, apply the five-times threshold for that board and metric. A difference below the threshold or within the spread of passes on one boot is not resolved. [Thresholds and boot records](tested-changes.md#one-boot-and-pooled-rate-thresholds)

The full protocol is in [the method notes](method.md) and [the contribution rules](../CONTRIBUTING.md).

The implementations have different build requirements.

- This repository builds Kawakami h264_dec, esp_h264 and two Motion JPEG decoders from [firmware/](../firmware), with optional decoder changes in [patches/](../patches) applied by [the build script](../scripts/build.py).
- FFmpeg and libvpx recipes refer to the companion ports described in [the reproduction guide](../results/how-to-reproduce-a-row.md). The archived measurements identify the players used for shown FPS.
- dav1d, OpenH264 and hardware JPEG rows have archived evidence only.

## 1. 32 KiB instruction cache on ESP32-S3

**Problem.** With a 16 KiB instruction cache, FFmpeg 9.1 decoded a 320×192 H.264 High clip at 11.571 FPS and took 82.950–82.981 ms for a cold IDR frame.

**Change.** Select a 32 KiB instruction cache in the ESP32-S3 build. Build option unrecorded. The first paced H.264 comparisons in recipe 3 used a 32 KiB instruction cache and a 64 KiB data cache.

**Applies.** TriviaPOD, FFmpeg 9.1 H.264 High (companion port) and esp_h264 1.5.0 Baseline. The [TriviaPOD preset](../firmware/boards/sdkconfig.triviapod) leaves cache size at its default.

**Measured effect.** TriviaPOD, repeat 1, four flashes in 16/32/32/16 KiB order.

| Decoder and input | Decode FPS, 16 → 32 KiB | Shown FPS, 16 → 32 KiB |
|---|---:|---:|
| FFmpeg 9.1 High, 320×192, shown centered at source size | 11.571 → 20.947 (+81.03%) | 8.520 → 12.707 (+49.14%) |
| esp_h264 Baseline, 466×466, full panel | 8.397 → 15.371 (+83.05%) | 4.452 → 5.843 |
| esp_h264 Baseline, 320×192, shown centered | 16.778 → 36.700 (+118.74%) | 11.034 → 15.085 (+36.71%) |

The cold IDR time of the FFmpeg clip fell to 65.615–65.629 ms. [FFmpeg H.264 High](../results/s3/instruction-cache-on-h264-high.md) · [esp_h264 Baseline](../results/s3/instruction-cache-on-esph264-baseline.md).

**Verify.** ABBA with the cache size as the only difference. Each flash on these pages decoded 600/600 timed frames and matched 30/30 frame CRCs. Record the minimum largest free internal block next to the rates.

**Does not help when.**

- Internal RAM is the limit. The larger cache reduced the minimum largest free internal block by 16 KiB on both esp_h264 fixtures (196,608 → 180,224 and 217,088 → 200,704 bytes). The FFmpeg build had 7,680 bytes in its largest free internal block in every run.
- Display work limits shown FPS. On the 466×466 Baseline clip decode rose by 83.05% while full-panel shown FPS rose from 4.452 to 5.843. Recipes 2 and 8 address that part.

## 2. SIMD colour conversion and presentation on the second core

**Problem.** Scalar conversion from YUV to RGB565 costs as much as decoding. With FFmpeg H.264 High at 466×466 the serial presenter spent 86.458 ms in decode, 98.315 ms in colour conversion and 23.190 ms waiting for the LCD per frame. It showed 4.649 FPS against 11.494 decode-only FPS. With Motion JPEG at 466×466, conversion took 66.037 ms/frame next to a decode stage of 66.442 ms.

**Change.** Two steps, measured separately:

1. Replace the scalar converter with the ESP32-S3 vector (EE SIMD) I420 to RGB565 converter.
2. Keep the decode caller on core 0 and move conversion and LCD submission to core 1, with two alternating RGB565 DMA stripe buffers (466×8 in the Motion JPEG study), so that decode overlaps conversion and transfer.

**Applies.** TriviaPOD, FFmpeg, esp_h264 and libvpx in the archived companion players. The [standalone presenter](../firmware/main/presenter.c) uses scalar conversion, one frame slot and eight-row stripes.

**Measured effect.** TriviaPOD, repeat 1, full 466×466 panel, audio idle. Shown FPS:

| Decoder and input | Scalar, serial | EE SIMD, serial | EE SIMD, two cores |
|---|---:|---:|---:|
| FFmpeg H.264 High, 466×466, limited range | 4.649 | 7.346 (+58.01%) | 10.676 (+45.33%) |
| esp_h264 Baseline, 466×466 | 6.979 | 9.381 | 12.852 |
| FFmpeg Motion JPEG, quality 75, 466×466, 900 frames, SIMD column IDCT | 6.992 | 10.483 (+49.93%) | 20.520 (+95.55% over a serial control at 10.493) |

Both FFmpeg High boots ran all three presenter configurations. The esp_h264 boot also ran all presenter modes. Motion JPEG used one boot per converter. For FFmpeg High the conversion stage fell from 98.315 to 19.331 ms/frame with the SIMD converter, and the LCD wait fell from 23.190 to 0.683 ms/frame with the second core. For Motion JPEG the conversion stage fell from 66.037 to 18.354 ms/frame. [H.264 serial and two-core presentation](../results/s3/decoder-and-display-trials.md) · [Motion JPEG at 466×466](../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md).

**Verify.** ABBA on the presenter build. Check the converter as well as the decoder: the pages matched I420 and RGB565 frame CRCs in each arm, 30/30 on the H.264 clips and all 900 on the Motion JPEG minute.

**Does not help when.**

- The second core already runs a decoder thread. With two libvpx VP9 row threads at 466×466, moving display to core 1 gave 3.210 → 3.252 shown FPS (+1.31%). The worker shared the core with the row thread. The shown difference was not resolved. Inline SIMD conversion, with both arms in one boot, took 21.13 ms/frame against 75.13 for scalar and showed 3.597 FPS against 3.011. [VP9 at 466×466](../results/s3/native-vp9-with-the-co5300-panel.md)
- Both cores already decode. On Mosaico with two-thread FFmpeg H.264, four rounds with both arms in one boot gave 11.071 shown FPS with serial display and 9.579 with the two-slot worker (-13.48%). The LCD completion wait grew from 16.30 to 64.87 ms/frame. [Display worker study](../results/s31/h264-matched-decoders.md)
- The decoder owns its output buffer. The two-core path of esp_h264 copied each I420 frame before the next decode, at 15.112 ms/frame.
- Running both stages together took longer per stage. In the two-core FFmpeg run decode took 91.867 ms/frame against 86.478 in the serial run, and conversion 24.204 against 19.331.

## 3. Hot decoder routines in IRAM

**Problem.** Entropy decoding and reconstruction run from flash through the instruction cache, and a profile shows them at the top. On ESP32-S3, 169 of 768 samples of FFmpeg H.264 fell in macroblock CABAC decode and 60 in `get_cabac`. On Mosaico, entropy decoding took 30.49% of the counted decoder cycles of a 480×480 High clip. On the Waveshare P4, 20.8% of the core 0 samples of Kawakami h264_dec fell in `h264_cabac_residual` (summary only, raw log not archived). [ESP32-S3](../results/s3/decoder-and-display-trials.md) · [Mosaico](../results/s31/h264-decode-stages.md) · [Waveshare P4](../results/p4/h264-real-video.md).

**Change.** Move a profiled routine into IRAM, check its address in the linked image, then measure against the flash build.

- FFmpeg H.264: `ff_h264_decode_mb_cabac`, the DC and non-DC residual routines, `ff_h264_filter_mb`, `hl_decode_mb_simple_8` and the panel line scaler `scale565_line` to IRAM, and the 1,343-byte table `ff_h264_cabac_tables` to internal DRAM. The linked image placed `ff_h264_decode_mb_cabac` at `0x4037c078`. FFmpeg placement option unrecorded.
- esp_h264: the option `CONFIG_ESP_H264_DECODER_IRAM`. It is off in [sdkconfig.defaults](../firmware/sdkconfig.defaults). [esp-h264-s31.patch](../patches/esp-h264-s31.patch) turns it on together with `CONFIG_ESP_H264_S31_USE_ASM` when the build script runs with `--esp-tuned` for an ESP32-S31 esp_h264 build. Timed ESP32-S3 build option unrecorded.
- Kawakami h264_dec on the Waveshare P4: the linked image placed the 2,102-byte `h264_cabac_residual` routine in IRAM. Placement option unrecorded.

**Applies.** TriviaPOD and Mosaico with companion FFmpeg builds, TriviaPOD with esp_h264, and Waveshare P4 with the archived Kawakami h264_dec build. The esp_h264 IRAM setting is available in this repository.

**Measured effect.**

| Board, decoder and input | Moved to IRAM | Control → candidate | Effect |
|---|---|---:|---:|
| TriviaPOD, FFmpeg 9.1 High 360×360 scaled to 466×466, paced with audio | CABAC macroblock decoder | 13.733 → 16.400 shown FPS pooled over playback time, excluding start-up. Decoded and panel CRCs matched on the first 12 of 1,440 frames per boot | +19.42% |
| Same clip | DC and non-DC residual routines | 16.400 → 16.850 | +2.74% |
| Same clip | `ff_h264_filter_mb` (macroblock deblocking) | 16.850 → 17.742 | +5.29% |
| Same clip | CABAC lookup table, to internal DRAM | 17.742 → 17.975 | +1.32% |
| Same clip | Motion-compensation, chroma and inverse-transform routines, with a direct copy for whole-pixel chroma (six steps) | 18.108 → 19.300 | +6.58% |
| Same clip | Panel line scaler, with both chroma planes scaled in one loop | 19.300 → 19.733 | +2.25% |
| TriviaPOD, FFmpeg 9.1 High 352×352 scaled to 466×466, paced with audio | CABAC macroblock decoder | 14.850 → 17.650 shown FPS, pooled | +18.86% |
| TriviaPOD, esp_h264 Baseline 466×466, 32 KiB instruction cache | Decoder hot code | 15.371 → 17.450 decode FPS, 5.843 → 6.140 shown FPS | +13.52% decode |
| Mosaico, FFmpeg H.264 High, Big Buck Bunny 480×480 | Paired quarter-pixel prediction kernels | 18.1210 → 18.8223 shown FPS | +3.87% |
| Same clip | CABAC residual decoding | 17.9381 → 18.1501 shown FPS | +1.18% |
| Mosaico, FFmpeg HEVC Main 256×256 | Decoder code | 15.069 → 20.297 decode FPS | +34.7% |
| Waveshare P4, Kawakami h264_dec, Big Buck Bunny High 480×320 | `h264_cabac_residual` | 37.316 → 37.450 decode FPS, one boot per arm | +0.36%, not resolved |

The paced TriviaPOD H.264 rates in the table exclude start-up. Decoded and panel CRCs covered the first 12 of 1,440 frames per boot. On the 360×360 clip the full series went from 13.733 shown FPS on the flash control to 20.179 shown FPS pooled over four final boots. It still dropped 229 or 230 of 1,440 scheduled frames per boot, 917 drops across the four boots. Of the six small steps that stayed in the series, the 16×16 luma intra predictors are Kept. Their mean gain exceeded the boot spread of the two images in that comparison. The other five effects were not resolved across boots: the wide-copy alignment check, three slots, five slots, seven slots and the shared CABAC decision routine. [Paced H.264 High](../results/s3/h264-paced-cabac-iram.md#360-pixel-square-input) · [Per-boot counts and CRC checks](../results/s3/h264-paced-cabac-iram.csv) · [esp_h264 hot code](../results/s3/decoder-iram-on-esph264-baseline.md) · [Mosaico tuning rows](../results/evidence/s31/h264-high/README.md) · [HEVC placement](../results/hevc-and-av1-decode-throughput.md) · [P4 CABAC placement](../results/p4/h264-real-video.md#cabac-residual-routine-in-iram)

**Verify.** Run ABBA for each placement and record free internal memory. The paced S3 series checked decoded-frame and panel CRCs for the first 12 of 1,440 frames per boot.

**Does not help when.**

- On Mosaico with FFmpeg H.264 High at 480×480, shown FPS fell when these routines moved to IRAM: the combined horizontal/vertical quarter-pixel filter (18.9957 → 17.9781, -5.36%), the 8×8 inverse transform (18.9891 → 18.1844, -4.24%), the eight-wide chroma interpolation kernel (18.8444 → 18.3507, -2.62%), the 4×4 inverse transform (-2.19%) and the horizontal luma filter (-2.06%). The quoted losses were measured from one boot per arm. A second matched pair also favored the control for the combined quarter-pixel filter.
- Internal RAM is short. Moving `ff_h264_filter_mb` lowered free internal memory at playback start from 74,583 to 65,367 bytes. For esp_h264 the largest free internal block fell by 20 KiB. Moving FFmpeg reconstruction and deblocking back to flash freed 15,360 bytes and cost 1.22% decode and 0.48% shown (5.363 → 5.337 FPS). [IRAM or flash at 466×466](../results/s3/h264-reconstruction-and-deblocking-in-iram.md)
- Shown FPS can change little even when decode speeds up. For esp_h264 at 320×192 decode gained 21.45% and the centered shown rate went from 15.087 to 15.015 FPS.
- The measured gain falls within the variation between boots. Sharing one CABAC decision routine in IRAM measured +0.08% (20.025 → 20.042 shown FPS), a two-frame gain with overlapping per-boot frame counts.
- On the Waveshare P4 the instrumented Kawakami h264_dec pair measured +1.44% decode (33.380 → 33.859 FPS) from one pooled rate per arm (summary only, raw log not archived), and the pair without instrumentation measured +0.36%. The latter difference was not resolved from one boot per arm.

## 4. SIMD inverse transform kernels

**Problem.** The inverse transform is a large part of decode. With FFmpeg Motion JPEG at 466×466 the decode stage took 66.442 ms/frame with the scalar IDCT and 47.257 with the SIMD column pass. With FFmpeg HEVC on Mosaico, transform and add was the largest timed decode stage: 16.28 of 49.59 ms/frame at 256×256.

**Change.**

- ESP32-S3, FFmpeg: replace the column pass of FFmpeg 9.1's simple IDCT with an EE SIMD 8-column kernel. The row transform stays scalar. The same column kernel was measured with Motion JPEG, MPEG-1, MPEG-2 and MPEG-4.
- ESP32-S31, FFmpeg HEVC: enable the PIE 32-point inverse transform.
- ESP32-P4, Kawakami h264_dec: the PIE 4×4 inverse transform of [idct4-pie.patch](../patches/idct4-pie.patch), applied with `--patch idct4-pie` (ESP32-P4 builds only).

**Applies.** TriviaPOD and Mosaico with the companion FFmpeg port. On the Waveshare P4 the Kawakami h264_dec build accepts the PIE IDCT patch in this repository.

**Measured effect.**

| Board, decoder and input | Control → candidate | Effect |
|---|---:|---:|
| TriviaPOD, repeat 2, FFmpeg Motion JPEG 320×192 | 50.785 → 71.165 decode FPS | +40.13% |
| TriviaPOD, repeat 2, FFmpeg MPEG-2 320×192 | 70.799 → 83.282 decode FPS | +17.63% |
| TriviaPOD, repeat 2, FFmpeg MPEG-1 320×192 | 76.970 → 89.337 decode FPS | +16.07% |
| TriviaPOD, repeat 2, FFmpeg MPEG-4 320×192 | 67.561 → 76.274 decode FPS | +12.90% |
| TriviaPOD, repeat 1, FFmpeg Motion JPEG, quality 75, 466×466, with SIMD colour conversion | 8.728 → 10.483 native shown FPS | +20.11% |
| Mosaico, FFmpeg HEVC Main 256×256, one thread | 20.165 → 21.632 decode FPS, 9.420 → 9.735 shown FPS | +7.27% decode, +3.34% shown |
| Mosaico, FFmpeg HEVC Main 320×192, one thread | 25.169 → 26.413 decode FPS, 10.451 → 10.655 shown FPS | +4.94% decode, +1.96% shown |

The TriviaPOD MPEG-2 column-IDCT result repeated on a second board. The MJPEG, MPEG-1 and MPEG-4 column-IDCT effects and the MJPEG shown gain each compared both arms in one boot. The MJPEG decode comparison timed four passes per arm. The HEVC transform-and-add stage fell from 16.28 to 10.05 ms/frame at 256×256 and from 11.52 to 7.37 at 320×192. [decoder kernels on ESP32-S3](../results/s3/decoder-and-display-trials.md) · [Motion JPEG at 466×466](../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) · [HEVC 32-point transform](../results/s31/hevc-workers-and-transform.md).

The PIE 4×4 transform of Kawakami h264_dec has no board comparison of its own: on the Waveshare P4 it is part of the tuned control of recipe 10. On the P4 emulator a 30-frame High fixture took 242,151,181 guest cycles with the stock decoder and 230,207,151 with the PIE 4×4 IDCT. [Reproduction guide](../results/how-to-reproduce-a-row.md)

**Verify.** ABBA, with every frame CRC matching in both arms. Count kernel hits as well: the ESP32-S3 table reports hits per call, which shows that the kernel ran (34560 of 34560 for the Motion JPEG column IDCT).

**Does not help when.**

- Few blocks take the fast path. SIMD DC-only reconstruction slowed FFmpeg Motion JPEG (-2.20%), MPEG-4 (-2.77%) and MPEG-2 (-5.21%, 71.182 → 67.471 FPS) with both arms in one boot. Only 278 of 9464 MPEG-2 calls hit the kernel. The MPEG-1 difference (-1.14%) was not resolved. The kernel gained on libvpx VP8 (+4.55%, 43.991 → 45.993 FPS), where 27820 of 27824 calls hit.
- The decoder is libvpx VP9. Full and sparse SIMD inverse transforms gave one pooled rate per arm at the smaller size and a shared-boot comparison at panel size. Rates were 14.873 → 13.767 FPS (-7.44%) at 320×192 and 3.694 → 3.444 FPS at 466×466.
- Colour conversion is still scalar. On an eight-frame 466×466 Motion JPEG diagnostic the column IDCT raised decode by 40.07% and native shown FPS by 13.16%.
- On Mosaico, skipping zero-AC columns in the scalar 8×8 IDCT of FFmpeg H.264 lowered shown FPS from 19.1723 to 18.9506 (-1.16%). The candidate was slower in both install orders. [Mosaico tuning rows](../results/evidence/s31/h264-high/README.md)

## 5. A second decoder thread

**Problem.** One core decodes and the other idles. On Mosaico with single-core Kawakami h264_dec at 480×480, timed core-1 utilization was 0% and decode p95 was 124.9 ms.

**Change.** Run the row or wavefront work of the decoder on the second core:

- libvpx: two decoder threads with row multithreading. In the ESP-IDF port of libvpx, `CONFIG_LIBVPX_VP9_THREADS=2` sets `cfg.threads = 2` and enables `VP9D_SET_ROW_MT` in `libvpx_vp9_init()`. In upstream libvpx these are two separate controls, and row multithreading is off by default.
- FFmpeg HEVC: two threads on a stream encoded with wavefront parallel processing.
- FFmpeg H.264 on Mosaico: the two-thread preset.
- Kawakami h264_dec: row reconstruction on a worker on core 1. In this repository the ESP32-P4 platform layer creates that worker ([platform.c](../firmware/components/bench_kawakami/platform.c)). The ESP32-S3 and ESP32-S31 builds of the standalone firmware run scalar kernels on one core.
- dav1d: two threads.

**Applies.** Dual-core TriviaPOD, Mosaico and Waveshare P4. FFmpeg and libvpx use companion ports, the P4 Kawakami h264_dec row worker builds here, and the Mosaico dav1d comparison has archived measurements.

**Measured effect.**

| Board, decoder and input | One thread → two threads or two-thread preset | Effect |
|---|---:|---:|
| TriviaPOD, repeat 2, libvpx VP9 466×466 | 3.652 → 5.209 decode FPS | +42.63% decode with both arms in one boot |
| Mosaico, FFmpeg HEVC Main 480×480 | 8.501 → 11.974 decode FPS, 4.931 → 5.962 shown FPS | +40.85% decode |
| Mosaico, Kawakami h264_dec High 480×480, row worker | 8.925 → 12.674 decode FPS, 5.081 → 6.111 shown FPS | +20.28% shown |
| Mosaico, FFmpeg H.264 High 480×480, two-thread preset | 8.322 → 14.295 decode FPS, 6.799 → 11.495 shown FPS | +69.07% shown for the complete preset, which also changed entropy-code placement and decoder optimizations |
| Waveshare P4, libvpx VP9, Big Buck Bunny 480×320 | 18.584 → 26.776 and 26.773 decode FPS, 6.698 → 7.549 and 7.547 native shown FPS | Decode and native shown rates rose on both boots |
| Mosaico, dav1d AV1 320×192 | 14.570–14.571 → 15.414 and 15.415 decode FPS | Both two-thread boots decoded above the 15 FPS source rate |

With the Kawakami h264_dec row worker, core-1 utilization rose to 57.8% and decode p95 fell to 88.0 ms. [libvpx VP9 kernels on ESP32-S3](../results/s3/decoder-and-display-trials.md) · [HEVC wavefront threads](../results/s31/hevc-workers-and-transform.md) · [Kawakami h264_dec row worker](../results/s31/h264-matched-decoders.md) · [two-thread FFmpeg preset](../results/s31/h264-decode-stages.md) · [VP9 on the Waveshare P4](../results/p4/vp9-real-video.md) · [dav1d threads](../results/hevc-and-av1-decode-throughput.md).

**Verify.** ABBA with the thread count as the only difference and every frame CRC matching in both arms. For HEVC both arms decode the same wavefront-encoded stream.

**Does not help when.**

- The frame is small. HEVC wavefront threads gained 10.2% decode at 256×256 and 12.0% at 320×192, against 40.85% at 480×480.
- Display work limits shown FPS. On the Waveshare P4 the second VP9 thread raised decode from 18.584 to 26.776 FPS and native shown FPS from 6.698 to 7.549.
- The second core is needed for presentation. See the one-boot display-worker comparisons in recipe 2 (3.210 → 3.252 and 11.071 → 9.579 shown FPS).
- The rate stays under the target. dav1d on Mosaico at 256×256 went from 11.410–11.411 to 12.606 decode FPS, below the 15 FPS source rate.
- A related change is carried to another frame size. Batching libvpx motion compensation by row on one thread gained at 466×466 (3.846 → 4.861 FPS, +26.39%) with one pooled rate per arm. The same change at 320×192 lowered decode with one pooled rate per arm (14.856 → 14.453 FPS, -2.71%).

## 6. Optimization level per component

**Problem.** A project-wide optimization level can speed up one decoder and slow another on the same chip. Measure each decoder on the input it will play.

**Change.** Try optimization levels per component, file or function. The following settings were measured on the inputs below.

- ESP32-S3: `-Os` for FFmpeg and dav1d, link-time optimization for libvpx, `-O2` for Kawakami h264_dec.
- ESP32-P4: compare `-O2` and `-O3` for FFmpeg.
- ESP32-S31, FFmpeg H.264: `-O3` for one object, `libavcodec/h264_mb.o`, and for one function, `put_h264_chroma_mc8_8_c`, through `__attribute__((optimize("O3")))`.

GCC's manual limits the function-level `optimize` attribute to debugging and does not suit it to production code (GCC manual, "Common Function Attributes"). For production, the function is compiled in a separate translation unit with per-file flags.

This repository pins `-O2` for Kawakami h264_dec with `target_compile_options(${COMPONENT_LIB} PRIVATE -O2)` in [its component file](../firmware/components/bench_kawakami/CMakeLists.txt) and for the Motion JPEG adapters with `set_source_files_properties` in [the main component file](../firmware/main/CMakeLists.txt).

**Applies.** TriviaPOD, Mosaico and Waveshare P4. Kawakami h264_dec and the Motion JPEG adapters have local build files. FFmpeg and libvpx use companion ports. The dav1d measurements are archived.

**Measured effect.**

| Board, decoder and input | Flag | Control → candidate | Effect |
|---|---|---:|---:|
| TriviaPOD, dav1d AV1 320×192 | `-O2` → `-Os` | 4.777 → 5.138 decode FPS | +7.55% |
| TriviaPOD, libvpx VP9 466×466 | `-O2` → link-time optimization | 5.412 → 5.732 decode FPS | +5.90%, confirmed with reversed flash order |
| TriviaPOD, FFmpeg 9.1 H.264 High 320×192 | `-O2` → `-Os` | 29.051 → 29.976 decode FPS | +3.18%, and 226,192 fewer application bytes |
| TriviaPOD, libvpx VP9 466×466 | `-O2` → `-Os` | 5.423 → 5.509 decode FPS | +1.57% |
| Waveshare P4, FFmpeg 9.1 Motion JPEG 480×320 | `-O2` → `-O3` | 52.349 → 57.879 decode FPS, 8.779 → 8.982 native shown FPS | Both rates rose on both boots |
| Mosaico, FFmpeg H.264 High, Big Buck Bunny 480×480 | `h264_mb.o` at `-O3` | 19.4272 → 19.5866 shown FPS | +0.82% |

On the Waveshare P4, `-O3` raised decode FPS for nine of the ten FFmpeg codecs. [dav1d, libvpx and ESP-IDF trials](../results/s3/decoder-and-display-trials.md) · [FFmpeg flags on ESP32-S3](../results/s3/ffmpeg-compiler-optimization.md) · [FFmpeg at `-O2` and `-O3` on the Waveshare P4](../results/p4/ffmpeg-native.md) · [`h264_mb.o` at `-O3`](../results/s31/h264-macroblock-o3.md).

**Verify.** ABBA for each flag, with the two control flashes around the two variant flashes. Record the application size and the largest free internal block with the rates: the `-Os` FFmpeg build raised the smallest observed largest free internal block from 400 to 7,680 bytes.

**Does not help when.**

| Flag | Board and decoder | Control → candidate, decode FPS | Effect |
|---|---|---:|---:|
| `-O3` | TriviaPOD, Kawakami h264_dec High 320×192 | 14.887 → 9.983 | -32.94% |
| Link-time optimization | TriviaPOD, FFmpeg H.264 High 320×192 | 29.035 → 21.327 | -26.55% |
| `-O3` | TriviaPOD, libvpx VP9 466×466 | 5.416 → 4.047 | -25.28% |
| `-O3` | TriviaPOD, FFmpeg H.264 High 320×192 | 29.019 → 25.663 | -11.56%, and 589,728 more application bytes |
| `-Os` | TriviaPOD, Kawakami h264_dec High 320×192 | 14.887 → 13.629 | -8.45% |
| `-O3` | TriviaPOD, dav1d AV1 320×192 | 4.777 → 4.457 | -6.70% |
| Link-time optimization | TriviaPOD, Kawakami h264_dec High 320×192 | 14.887 → 14.409 | -3.21% |

On Mosaico, `-O3` for the motion kernels of FFmpeg H.264 lowered shown FPS from 17.8084 to 17.0308 (-4.37%) from one boot per arm ([tuning rows](../results/evidence/s31/h264-high/README.md)). On the Waveshare P4, Theora decoded at 30.483 FPS with `-O2` and 30.474 with `-O3`, and WMV1 and WMV2 showed slightly fewer frames per second with `-O3` (9.133 → 9.130 and 8.851 → 8.805 native shown FPS) although they decoded faster. [Kawakami h264_dec flags on ESP32-S3](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md)

## 7. Bus and memory clocks and code in PSRAM

**Problem.** Two symptoms. The LCD wait is the longest stage: 36.24 ms/frame with direct stripes at a 40 MHz QSPI clock on ESP32-S3, and 40.454 ms/frame of LCD transfer and completion wait on the Waveshare P4. Or decode follows the memory clock: on the Waveshare P4, decode FPS rose with the PSRAM clock while code stayed in flash.

**Change.**

- Set the panel bus clock in the player and verify the displayed picture at that frequency. Panel-clock option unrecorded.
- Keep PSRAM and CPU at the clocks of the board presets in [firmware/boards](../firmware/boards): `CONFIG_SPIRAM_SPEED_80M` with `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240` on TriviaPOD, `CONFIG_SPIRAM_SPEED_250M` with `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_320` on Mosaico, `CONFIG_SPIRAM_SPEED_200M` with `CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_400` on the Waveshare P4.
- For execution from PSRAM the P4 example records `CONFIG_SPIRAM_XIP_FROM_PSRAM` disabled in its [flash configuration](../results/examples/p4-bbb/sdkconfig). S3 and S31 build options unrecorded.

**Applies.** TriviaPOD, Mosaico and Waveshare P4. CPU and PSRAM clocks are ESP-IDF project settings. The panel clock belongs to the board’s display driver.

**Measured effect.**

| Board, decoder and input | Change | Control → candidate | Effect |
|---|---|---:|---:|
| Mosaico, FFmpeg H.264 High, Big Buck Bunny 480×480 | Panel clock 48 → 80 MHz | 16.0466 → 17.8048 shown FPS | +10.96% from one boot per arm |
| Mosaico, FFmpeg HEVC Main 320×192 | Code and read-only data in PSRAM | 25.163 → 27.402 decode FPS | +8.90%, one boot per arm, not resolved |
| Waveshare P4, Kawakami h264_dec, Big Buck Bunny High 480×320 | Code in PSRAM at 400 MHz CPU and 200 MHz PSRAM | 37.316 → 40.192 decode FPS (summary only, raw log not archived) | +7.71% from one boot per arm, with a separate flash control |
| TriviaPOD, repeat 2, FFmpeg 9.1 H.264 High 320×192 | Code and read-only data in PSRAM | 29.994 → 32.210 decode FPS | +7.39% from one boot per arm |
| Waveshare P4, Kawakami h264_dec, Big Buck Bunny High 480×320, code in flash | PSRAM 80 → 250 MHz | 35.536 → 37.613 decode FPS | +5.84% from one boot per arm (summary only, raw log not archived) |

[Mosaico tuning rows](../results/evidence/s31/h264-high/README.md) · [HEVC clocks on Mosaico](../results/s31/hevc-cpu-and-psram-clocks.md) · [clock sweep on the Waveshare P4](../results/p4/h264-real-video.md#clock-sweep) · [clocks on ESP32-S3](../results/s3/cpu-clocks-psram-speed-and-xip.md).

**Verify.** ABBA with the clock or the placement as the only difference. Confirm the picture on the panel at a new bus clock: outgoing pixel CRCs and completed transfers do not show what the panel displays. In the ESP32-S3 CPU sweep the board confirmed the requested CPU frequency at the start and the end of each run.

**Does not help when.**

- The panel output is not confirmed. On ESP32-S3, raising QSPI from 40 to 80 MHz with direct stripes measured +10.77% shown (9.686 → 10.729 FPS) and an LCD wait of 36.24 → 18.99 ms/frame. The ledger records it as Rejected: transfers passed, and the 80 MHz panel output had no visual confirmation. [QSPI clock and RGB buffering](../results/s3/decoder-and-display-trials.md)
- LCD transfer already overlaps decode. With two overlapping full frames the same clock change measured +1.23% (9.974 → 10.097 FPS).
- With eight-row CPU presentation on the Waveshare P4, code in PSRAM moved decode from 33.802 to 34.981 FPS and native shown FPS from 7.521 to 7.591. These timings predate the CABAC read-bounds checks. The checked-in combined patch was not re-timed. [Native CPU presentation across clocks](../results/p4/h264-real-video.md#native-cpu-presentation-across-clocks)
- PSRAM is short. On ESP32-S3 the largest free PSRAM block fell from 7.00 to 6.25 MiB with code in PSRAM.
- Lowering PSRAM from 80 to 40 MHz on ESP32-S3 reduced decode FPS (-11.37%, 29.994 → 26.585), with one boot per arm. On Mosaico, also with one boot per arm, PSRAM at 250 → 40 MHz measured -22.99% (25.163 → 19.379 FPS) and CPU at 320 → 240 MHz measured -21.85% (25.163 → 19.664 FPS). Both arms ran in one boot for the ESP32-S3 CPU change from 240 to 160 MHz (-28.04%, 29.990 → 21.582 FPS). On the Waveshare P4, CPU at 400 → 200 MHz measured -45.16% (37.316 → 20.463 FPS), with one boot per arm. The 200 MHz value is summary only, raw log not archived.

The TriviaPOD and Mosaico code-placement tests had one run per configuration. The Waveshare P4 decode-only sweep used a separate flash control. The decode gain cleared the threshold on TriviaPOD and Waveshare P4. On Mosaico the effect was not resolved. The separate P4 study with eight-row CPU presentation booted each configuration twice.

## 8. Two frame slots and one LCD window per frame

**Problem.** A serial presenter makes the decoder wait for every LCD transfer. On the Waveshare P4 with eight-row windows, LCD service took 39.976 ms/frame next to 27.139 ms of decode, and the board showed 13.446 FPS against 37.721 decode-only FPS. On Mosaico with hardware JPEG and one frame slot, LCD submission and wait took 374.50 ms/frame.

**Change.**

1. Two frame slots. The decoder fills one slot while a presenter task on the other core converts and transfers the other.
2. One LCD window per frame, sent in 16-row transfers, in place of one window per eight-row stripe.
3. More rows per transfer where the bus allows it.

**Applies.** Mosaico and Waveshare P4 companion presenters, and the TriviaPOD player with `PLAY_FRAME_SLOTS`. The local [presenter](../firmware/main/presenter.c) uses one slot and `STRIPE_ROWS = 8`.

**Measured effect.**

| Board, decoder and input | Change | Control → candidate | Effect |
|---|---|---:|---:|
| Waveshare P4, Kawakami h264_dec, Big Buck Bunny High 480×320, PPA conversion | Serial with 8-row windows → two slots with 8-row windows | 13.446 → 21.588 shown FPS | +60.55%, both arms in one boot |
| Same clip and decoder | Two slots: 8-row windows → one window per frame with 16-row transfers | 21.588 → 25.369 shown FPS. The same log reports that the vertical six-tap filter failed 141 of 192 kernel probe cases. With the portable C filter, serial playback reached 12.252 FPS. Corrected two-slot playback was not measured. | +17.51%, both arms in one boot |
| Mosaico, hardware JPEG 480×320, aspect-fit | One → two frame slots | 2.369 → 15.456 aspect-fit shown FPS | LCD submission and wait 374.50 → 20.24 ms/frame |
| Mosaico, hardware JPEG 320×192, aspect-fit | One → two frame slots | 2.749 → 23.724 aspect-fit shown FPS | LCD submission and wait 338.17 → 18.22 ms/frame |
| Waveshare P4, hardware JPEG 256×160, Big Buck Bunny | 8 → 32 rows per transfer | 11.097 → 11.432 shown FPS, letterboxed | 480×300 picture with ten black rows above and below on the 480×320 panel |

The Waveshare P4 H.264 rates are medians of 20 timed passes per mode on the same boot. One window per frame lowered LCD service from 41.673 to 32.813 ms/frame. The Mosaico hardware JPEG rates pool four passes alternating between one and two slots. [Single-window presentation on the Waveshare P4](../results/p4/h264-real-video.md#single-window-presentation-at-480320) · [hardware JPEG frame slots on Mosaico](../results/s31/hardware-jpeg-to-full-range-rgb565.md) · [hardware JPEG rows per transfer](../results/p4/h264-real-video.md#native-hardware-jpeg-presentation).

**Verify.** ABBA with the presenter as the only difference, and every frame shown in every pass. The Waveshare P4 panel is write-only. A separate boot compared outgoing RGB565 CRCs and the full-window path matched the eight-row control on all 90 frames.

**Does not help when.**

- Both cores decode. On Mosaico with two-thread FFmpeg H.264 the two-slot display worker lowered shown FPS from 11.071 to 9.579 (-13.48%) with both arms in one boot. [Display worker study](../results/s31/h264-matched-decoders.md)
- The player already has two slots. In the paced ESP32-S3 player, three, five and seven slots measured +0.15%, +0.33% and +0.17% shown. Each changed the count by a few frames per boot of 1,440, and the effects were not resolved. [Three frame slots](../results/s3/h264-paced-cabac-iram.md#three-frame-slots)
- Full frames replace stripes on a fast bus. On ESP32-S3 at 80 MHz QSPI, two overlapping full frames showed 10.097 FPS against 10.729 for direct stripes. At 40 MHz they showed 9.974 against 9.686. [QSPI clock and RGB buffering](../results/s3/decoder-and-display-trials.md)

## 9. PPA colour conversion

**Problem.** CPU colour conversion is the largest software stage after decode. On the Waveshare P4 at 480×320 it took 24.359 ms/frame next to 32.498 ms of decode. On Mosaico, the CPU path for 288×288 VP9 scaled to 480×480 took 16.94 ms for conversion and 8.81 ms for scaling per frame.

**Change.** Pack decoder output into the pixel-processing accelerator (PPA) input format and use the PPA for conversion and, on Mosaico, scaling. Compare internal SRAM and PSRAM for the input buffer. Keep CPU conversion available when setup returns `ESP_ERR_NO_MEM`.

**Applies.** Waveshare P4 with Kawakami h264_dec and Mosaico with VP9 in the archived companion players. The standalone presenter uses the CPU.

**Measured effect.**

| Board, decoder and input | Change | Control → candidate | Effect |
|---|---|---:|---:|
| Waveshare P4, Kawakami h264_dec, Big Buck Bunny High 480×320, serial presenter | CPU → PPA colour conversion | 10.274 → 12.275 shown FPS | +19.48% with both arms in one boot |
| Mosaico, VP9 288×288 scaled to 480×480, paced with audio | PPA input buffer from PSRAM to internal SRAM | 14.11 → 14.20 shown FPS including startup | +0.64%, one boot per arm. The placement effect was not resolved within the loop spread |

On the single P4 boot the PPA reduced colour conversion from 24.359 to 3.216 ms/frame and added 5.276 ms of packing. [Big Buck Bunny H.264 High at 480×320](../results/p4/h264-real-video.md#big-buck-bunny-h264-high-at-480320) · [paced VP9 on Mosaico](../results/s31/vp9-paced-playback-with-audio.md).

**Verify.** ABBA with the converter as the only difference. Check the decoder frame CRCs as usual and compare the RGB565 output of the two converters, exactly or within a stated tolerance. The P4 boot matched 90/90 decoder frame CRCs and completed 360/360 LCD transfers per presenter.

**Does not help when.**

- The LCD wait dominates. On the Waveshare P4 LCD transfer and completion wait took 40.454 ms/frame with the CPU presenter and 40.452 with the PPA presenter, the longest stage in both. Recipe 8 addresses it.
- Decode is the limit. On Mosaico at 288×288 the CPU fallback showed 14.44 FPS and the ten-loop PPA series in the playback CSV showed 14.46 and the run with audio buffers reserved at boot showed 14.05. Decode ran at 16.37 FPS during the CPU run and at 15.20 during the second PPA run.
- Tuning the CPU converter also changes its cost. On the Waveshare P4 with FFmpeg HEVC, lookup-table conversion lowered conversion time from 24.563 to 23.175 ms/frame and moved native shown FPS from 12.380 to 12.448, with LCD submission and wait at 35.558 and 35.518 ms/frame. [HEVC stages](../results/p4/hevc-stages.md)
- Individual playback loops vary. At 288×288 each PSRAM loop showed 840–861 frames and each internal SRAM loop showed 841–863. The 14.11 → 14.20 shown FPS difference falls within this spread. Both placements reached 14.94 FPS at 384×216.
- PPA setup fails. With the statistics task on a PSRAM stack, setup returned `ESP_ERR_NO_MEM` and the CPU converted and scaled all 8,664 displayed pictures.

## 10. CABAC residual reader and DC-only path in the Kawakami H.264 decoder

**Problem.** CABAC residual decoding is one of the largest decode stages of Kawakami h264_dec. On the Waveshare P4 it was the largest attributed stage: 6.393 ms of 29.958 ms decode wall time per frame, with 20.8% of the core 0 samples in `h264_cabac_residual` (summary only, raw log not archived). In the scalar one-core profile on ESP32-S3, the median cycle shares were 14.69% for luma motion compensation and 14.03% for residual decode. [Waveshare P4](../results/p4/h264-real-video.md) · [ESP32-S3](../results/s3/decoder-and-display-trials.md).

**Change.**

- [cabac-residual-cache.patch](../patches/cabac-residual-cache.patch) adds a `residual_reader_t` that keeps the arithmetic state (range and offset) and the prefetched input bits in local variables, which the compiler can hold in registers, for the whole bin loop of `h264_cabac_residual`. The state is written back once per residual block. The Mosaico study calls its setting the residual CABAC table cache. The archived comparison does not identify the source patch.
- [dc8-syntax-renorm.patch](../patches/dc8-syntax-renorm.patch) contains the residual reader and the PIE 4×4 inverse transform, and adds two changes: a DC-only path that adds a constant to the predicted 8×8 block when only the DC coefficient is present, and batched CABAC syntax renormalization. Pass this patch on its own.
- [portable-vertical.patch](../firmware/components/bench_kawakami/portable-vertical.patch) is applied to every ESP32-P4 build of Kawakami h264_dec in this repository. It selects portable C for the vertical six-tap filter `h264_k_tap6v_s16`, whose PIE version produced wrong pixels.

Build with `--patch cabac-residual-cache` or `--patch dc8-syntax-renorm` ([build script](../scripts/build.py)). The second is accepted for ESP32-P4 builds only.

**Applies.** Kawakami h264_dec at the [pinned revision](../firmware/components/bench_kawakami/CMakeLists.txt). The local build accepts the residual-reader patch. The archived Mosaico runs used a scalar decoder, and the P4 DC-only and combined builds used the row worker.

**Measured effect.** The P4 timings for the combined patch come from binaries built before the CABAC read-bounds checks. The checked-in combined patch has no timing measurement. [Timed build and patch history](../results/p4/h264-decoder-tuning.md)

| Board and input | Change | Decode FPS, control → candidate | Native shown FPS, control → candidate |
|---|---|---:|---:|
| Mosaico, scalar on one core, Main 320×320 with one slice, scaled to 480×480 | Residual CABAC cache off → on | 27.805 → 29.534 | 14.756 → 15.220 (+3.14%) |
| Mosaico, scalar on one core, High 480×480 | Residual CABAC cache off → on | 8.229 → 8.377 | 6.265 → 6.349 |
| Waveshare P4, synthetic High 480×320 | DC-only 8×8 path added to a control with the residual cache and the PIE 4×4 transform | 39.703 → 41.084 (+3.48%) | Decode only |
| Waveshare P4, Big Buck Bunny Baseline 480×320, boots 1 / 2 | Combined patch against the pinned decoder with the portable vertical filter | 42.349 / 42.350 → 47.270 / 47.271 | 7.867 / 7.868 → 8.026 / 8.026 |
| Waveshare P4, Big Buck Bunny Main 480×320, boots 1 / 2 | Same | 29.949 / 29.949 → 36.081 / 36.080 | 7.336 / 7.336 → 7.655 / 7.655 |
| Waveshare P4, Big Buck Bunny High 480×320, boots 1 / 2 | Same | 28.917 / 28.916 → 33.817 / 33.816 | 7.272 / 7.272 → 7.546 / 7.545 |

Across the four Mosaico clips the cache gained 1.79–6.22% decode and 1.35–3.37% shown. On the P4 emulator the 30-frame High fixture took 242,151,181 guest cycles with the stock decoder and 212,134,260 with the residual CABAC cache. [residual CABAC cache on Mosaico](../results/s31/residual-cabac-cache-and-baseline-slices.md) · [decoder tuning on the Waveshare P4](../results/p4/h264-decoder-tuning.md) · [Big Buck Bunny Baseline, Main and High](../results/p4/h264-real-video.md#big-buck-bunny-baseline-main-and-high-on-the-native-landscape-panel) · [reproduction guide](../results/how-to-reproduce-a-row.md).

**Verify.** ABBA, with every frame CRC checked against the host on more than one stream. The Waveshare P4 build with every PIE kernel matched 90/90 frames of Big Buck Bunny and 40/90 frames of the captured 480×480 High stream (not redistributed). A replay with eight kernel selections isolated the fault to the vertical six-tap filter, whose PIE version also failed 141/192 kernel probe cases. [Vertical filter study](../results/p4/h264-real-video.md#vertical-filter-on-captured-high-video)

**Does not help when.**

- Renormalization is added to the DC-only path. On the synthetic 480×320 clips it measured +0.38% on High (41.083 → 41.239 FPS), +0.67% on Main (51.639 → 51.986) and -0.18% on Baseline (55.737 → 55.635). The separate step was rejected across profiles even though the small High gain repeated. The Big Buck Bunny rows measure both changes together.
- Kept (correctness fix), one boot per arm on the captured 480×480 High stream (not redistributed). The portable C vertical six-tap filter cost 1.58% in decode speed (37.956 → 37.358 FPS) and restored exact output from 40/90 to 90/90 frames.
- PIE packing runs on the Mosaico row worker. Qualified PIE packing and unpacking lowered decode from 12.674 to 12.483 FPS (-1.50%). [Kernel qualification](../results/s31/h264-matched-decoders.md)
- With eight-row CPU presentation, the timed patch on Big Buck Bunny High moved decode from 28.917 to 33.817 FPS and native shown FPS from 7.272 to 7.546.

## 11. Whole-frame Motion JPEG output on ESP32-C3

**Problem.** TJpgDec delivered one block at a time and decoded 240×240 Motion JPEG at 26.680 FPS on the ESP32-C3. This board measured decode only.

**Change.** Decode with esp_new_jpeg 1.0.2 and request one whole UYVY frame per call (`cfg.output_type = JPEG_PIXEL_FORMAT_CbYCrY`, one `jpeg_dec_process` per frame), then unpack it to I420. TJpgDec delivers its output through a callback per MCU (`jd_decomp` with an output function). [backend_newjpeg.c](../firmware/main/mjpeg/backend_newjpeg.c) · [backend_tjpgd.c](../firmware/main/mjpeg/backend_tjpgd.c).

**Applies.** The local esp_new_jpeg and TJpgDec backends on ESP32-C3 at 160 MHz, using internal RAM in decode-only mode. [Board preset](../firmware/boards/sdkconfig.esp32c3)

**Measured effect.** The table compares two decoders on 48-frame Big Buck Bunny clips. Each listed boot timed 960 frames per size and checked 48 of 48 frame CRCs.

| Input | TJpgDec | esp_new_jpeg 1.0.2, whole-frame UYVY |
|---|---:|---:|
| 160×160 | 53.093 | 75.937 |
| 240×240 | 26.680 | 36.050 |

The CSV lists two boot labels per decoder. The receipts under those labels are byte-identical and count as one boot per decoder. [Per-boot table](../results/evidence/c3/mjpeg/boots.csv) · [Board notes](boards/esp32-c3.md)

The strip comparison used prototype builds of esp_new_jpeg alone. Changing 16-row UYVY strips to whole-frame UYVY gave 75.453 → 75.698 FPS at 160×160 and 35.840 → 35.980 at 240×240. The strip control ran once, each candidate ran twice and the raw logs are not archived. Both differences are below the one-boot threshold of the [ledger](tested-changes.md), so the speed effect is not resolved. Whole-frame output stayed in the series. [Ledger rows](tested-changes.md#esp32-c3)

**Verify.** The CRC table is specific to the decoder: the limited-range I420 output of one decoder does not verify the other. Against independent FFmpeg output the UYVY path had a peak sample error of 2 at both sizes and worst frame mean absolute errors of 0.4103 and 0.3896 (prototype trials, raw log not archived). The whole-frame prototype comparison used a single strip-control run.

**Does not help when.**

- Heap is short. Whole-frame output cost 107,520 additional bytes of internal heap at 240×240 against strips, whose minimum free internal heap was 182,592 bytes. In the archived boots the minimum free heap at 240×240 was 79144 bytes with esp_new_jpeg and 203532 bytes with TJpgDec.
- The prototype difference was 0.245 and 0.140 FPS, with one strip-control run. The speed effect was not resolved (summary only, raw log not archived).
- Decoder functions move to IRAM. Four functions in IRAM measured 75.700 and 35.816 FPS: 0.002 fps above whole-frame output at 160×160 and below it at 240×240. An improvement across sizes was not resolved.
- The adapter is compiled with `-O3`. It tied the control at both sizes (75.453 and 35.840 FPS). A speed difference was not resolved. The vendor library is precompiled.
- The decoder emits RGB888. RGB888 strips converted to I420 measured 45.766 and 21.161 FPS, and the peak error against the I420 reference rose to 13 and 17, above the limit of 8.

## 12. A smaller input scaled to the panel

**Problem.** Decode time per frame exceeds the frame period at panel size. With VP9 on ESP32-S3, decoding alone took 68.30–68.45 ms/frame at 260×260 against a 66.67 ms budget, and a 466×466 clip showed 3.252 FPS ([VP9 at 466×466](../results/s3/native-vp9-with-the-co5300-panel.md)).

**Change.** Encode below the panel size and scale on the device: nearest-neighbour scaling on ESP32-S3, PPA scaling on Mosaico. Choose the encode by its measured decode time per frame, not by its pixel count.

**Applies.** The archived TriviaPOD VP9 player and the Mosaico VP9 and HEVC players that scale decoded frames to fill the panel.

**Measured effect.** TriviaPOD, repeat 2, VP9 with AAC audio on the full 466×466 panel, two-core player, nearest-neighbour scaling:

| Source | Boots that passed the playback checks | Decode FPS | Shown FPS over audio time | Shown FPS including startup |
|---|---:|---:|---:|---:|
| 234×234 | 6/6 | 16.575 | 15.000 | 14.849 |
| 248×248 | 0/3 | 15.690 | 15.000, failed sync | 14.836 |
| 260×260 | 0/5 | 15.658 | 14.933 | 14.730 |

On Mosaico, each VP9 encode played ten loops with audio on the full 480×480 panel. With five loops per PPA input placement, 384×216 showed 9,000 of 9,000 frames at 15.00 FPS and 288×288 showed 8,552 of 9,000 at 14.25 FPS. A separate ten-loop 288×288 PPA run showed 8,677 of 9,000 at 14.46 FPS. [Paired run](../results/evidence/s31/vp9-82ab.log) · [Separate run, per-loop counts](../results/s31/vp9-playback.csv)

The 384×216 and 288×288 encodes each have 82,944 pixels per frame. With display and audio idle they decoded at 28.61 and 15.47 FPS. Inter-frame decode time was 31.73 against 62.69 ms, and the square encode made 2.01× as many luma prediction calls.

Mosaico, FFmpeg HEVC Main with two wavefront threads: a 320×192 source scaled to the panel showed 11.017 FPS and the native 480×480 source showed 5.962 FPS. These two rows are not a paired comparison of one change.

[fixed VP9 tiers on ESP32-S3](../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) · [paced VP9 on Mosaico](../results/s31/vp9-paced-playback-with-audio.md) · [HEVC at native and scaled sizes](../results/s31/hevc-workers-and-transform.md).

**Verify.** Paced playback over several boots: frames shown of frames scheduled, audio underruns and the A/V offset of each boot, with I420 and full-panel RGB565 CRCs for each source and filter. A full frame count is not enough: 248×248 showed every frame and missed sync on every boot, with a lag of up to 123 ms against a 67 ms limit.

**Does not help when.**

- The scaling filter is too expensive. At 234×234 with serial display and audio, bilinear scaling in place of nearest-neighbour lowered shown FPS from 15.000 to 13.826 (-7.83%, 9,955 of 10,800 frames), and nearest-neighbour met sync on all 12 boots. [Serial scaling with audio](../results/s3/vp9-fixed-comparisons.md)
- Equal pixel counts can have different decode costs. At 288×288, inter frames took nearly twice as long to decode as at 384×216.
- A faster kernel can still miss the frame deadline. At 248×248, SIMD motion compensation raised decode by 4.25% and centered shown FPS by 3.58% (13.72 → 14.21), and both kernels missed 15 shown FPS.
- A smaller encode can still drop frames. On Mosaico, 320×192 scaled to 480×480 showed 8,997 / 9,000 frames, and 384×216 showed 9,000 / 9,000.

## Other tuning comparisons

These trials include slower candidates, a panel clock with unverified output, and changes with too little evidence to establish a gain. The [ledger](tested-changes.md) gives the verdict for each.

| Change | Board, decoder and input | Measured | Reason | Page |
|---|---|---|---|---|
| `-O3` in place of `-O2` | TriviaPOD, Kawakami h264_dec High 320×192 | -32.94% decode (14.887 → 9.983 FPS) | The largest loss from a compiler flag | [Flags](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |
| Link-time optimization at `-O2` | TriviaPOD, FFmpeg H.264 High 320×192 | -26.55% decode (29.035 → 21.327 FPS) | The same flag gained 5.90% with libvpx VP9 at 466×466 | [Flags](../results/s3/ffmpeg-compiler-optimization.md) |
| Two-slot display worker with two decoder threads | Mosaico, FFmpeg H.264 High 480×480 | -13.48% shown (11.071 → 9.579 FPS) | Both arms ran in one boot. Both cores were decoding during all four rounds | [Display worker](../results/s31/h264-matched-decoders.md) |
| Bilinear in place of nearest-neighbour scaling | TriviaPOD, libvpx VP9 234×234 to 466×466 with audio | -7.83% shown (15.000 → 13.826 FPS) | The cheaper filter kept sync on all 12 boots | [Scaling](../results/s3/vp9-fixed-comparisons.md) |
| Full and sparse SIMD inverse transforms | TriviaPOD, libvpx VP9 320×192 | -7.44% decode (14.873 → 13.767 FPS) | One pooled rate per arm at 320×192. Both arms ran in one boot at panel size | [Kernels](../results/s3/decoder-and-display-trials.md) |
| ESP-IDF 6.0.3 in place of 6.1.1 | TriviaPOD, Kawakami h264_dec High 320×192 | -5.99% decode (14.887 → 13.996 FPS) | The older toolchain was slower on both candidate boots | [Flags](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |
| Combined quarter-pixel filter in IRAM | Mosaico, FFmpeg H.264 High 480×480 | -5.36% shown (18.9957 → 17.9781 FPS) | The loss was measured from one boot per arm and repeated in a second matched pair | [Tuning rows](../results/evidence/s31/h264-high/README.md) |
| SIMD DC reconstruction | TriviaPOD, FFmpeg MPEG-2 320×192 | -5.21% decode (71.182 → 67.471 FPS) | Both arms ran in one boot. Only 278 of 9464 calls hit the kernel | [Kernels](../results/s3/decoder-and-display-trials.md) |
| Zero-or-one shift to normalize most-probable CABAC bins | Mosaico, FFmpeg H.264 High 480×480 | -1.87% shown (19.1730 → 18.8144 FPS) | Loss measured from one boot per arm | [Tuning rows](../results/evidence/s31/h264-high/README.md) |
| Prefetch of motion-compensation data | Mosaico, FFmpeg H.264 High 480×480 | -1.76% shown (18.9581 → 18.6250 FPS) | Loss measured from one boot per arm. Disabling prefetch altogether also lost (-0.25%) | [Tuning rows](../results/evidence/s31/h264-high/README.md) |
| PIE packing and unpacking on the row worker | Mosaico, Kawakami h264_dec High 480×480 | -1.50% decode (12.674 → 12.483 FPS) | Two of eleven kernels failed qualification and fell back to C | [Kernel qualification](../results/s31/h264-matched-decoders.md) |
| Per-stage cycle counters left enabled | Mosaico, FFmpeg H.264 High 480×480 | -1.32% decode (8.322 → 8.212 FPS) | The loss was not resolved from the single instrumented boot | [Decode stages](../results/s31/h264-decode-stages.md) |
| Full-pel copy and average | TriviaPOD, FFmpeg H.264 High 466×466 | +0.21% shown (5.363 → 5.374 FPS) | The difference was not resolved. The 0.011 FPS gain was within the 0.012 FPS control spread | [Full-pel study](../results/s3/h264-full-pel-motion-compensation.md) |
| Reference window cached in internal RAM | TriviaPOD, FFmpeg H.264 High 466×466 | +0.02% shown (5.357 → 5.358 FPS) | Decode slowed at both sizes and the image grew | [Window cache](../results/s3/h264-reference-window-cache.md) |
| QSPI clock 40 → 80 MHz | TriviaPOD, libvpx VP9 234×234 to 466×466 | +10.77% shown (9.686 → 10.729 FPS) | The 80 MHz panel output lacked visual confirmation | [QSPI clock](../results/s3/decoder-and-display-trials.md) |
| Syntax renormalization on top of the DC-only path | Waveshare P4, Kawakami h264_dec, synthetic High 480×320 | +0.38% decode (41.083 → 41.239 FPS) | High and Main gained slightly and Baseline slowed in repeated boots | [Decoder tuning](../results/p4/h264-decoder-tuning.md) |

### Small differences on the native Mosaico panel

On Mosaico, each of the following FFmpeg H.264 changes was compared with the preceding build on the native 480×480 Big Buck Bunny clip, in both install orders on two boards.

- 16-byte row copies for full-pixel luma prediction: +0.080–0.182%, not resolved. The spread of two presentation passes on a control boot covered the difference between the arm means. [Row copy](../results/s31/h264-fullpel-row-copy.md)
- Two 16-byte rows per iteration: +0.042–0.051%, with 44 more internal decoder bytes. This step stayed in the series. The difference between the arm means exceeded the spread within either arm. [Row pair](../results/s31/h264-fullpel-row-pair.md)
- Factored six-tap coefficients in the eight-wide vertical luma filter: +0.151–0.192%. [Vertical filter](../results/s31/h264-vertical-luma-filter.md)
- Factored six-tap sum in the four-pixel horizontal luma filter: +0.288–0.303%, while both fixtures in the B2 clip group slowed by 0.103–0.164%. [Four-pixel horizontal filter](../results/s31/h264-four-pixel-horizontal.md)

The four changes above were timed against their individual controls. Their combined effect against the build before the first change was not measured. A separate comparison of the build with 64-byte chroma alignment against an earlier image gave +0.593% (19.1710 → 19.2847 shown FPS). [Chroma alignment](../results/s31/h264-chroma8-alignment.md)
