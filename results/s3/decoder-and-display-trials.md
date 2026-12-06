# Decoder kernels, compiler settings and display paths on ESP32-S3

This benchmark includes Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

On TriviaPOD (ESP32-S3), an 8-column inverse discrete cosine transform (IDCT) using single instruction, multiple data (SIMD) instructions raised FFmpeg MJPEG, MPEG-1, MPEG-2 and MPEG-4 decode by 12.90% to 40.13% on 320×192 fixtures, while SIMD DC reconstruction changed decode by −5.21% to +4.55% depending on the decoder. Among compiler settings, `-Os` helped FFmpeg, libvpx and dav1d, and `-O3` slowed every backend. For 466×466 H.264 High, colour conversion using Espressif’s vector instruction extensions (EE) on a second core raised native shown FPS from 4.649 to 10.676, still below the 15 FPS target. Raising the QSPI panel clock from 40 to 80 MHz is recorded as a failed attempt: the panel output could not be verified.

## Setup

| Item | Value |
| --- | --- |
| Boards | TriviaPOD (ESP32-S3), 466×466 CO5300 QSPI panel. "repeat 1" and "repeat 2" are two boards of this model. Each section names its board. |
| Decoders | FFmpeg, libvpx, dav1d, esp_h264 1.5.0 and Kawakami h264_dec (scalar, one core, unless a row says otherwise) |
| Fixtures | 320×192 clips for the kernel trials, 466×466 clips for native panel work, a 234×234 VP9 excerpt for the panel clock trial |
| Verdicts | [Tested changes](../../docs/tested-changes.md#triviapod-esp32-s3) |

Decode FPS, native shown FPS and stage timings are defined in [the method notes](../../docs/method.md). A flash is one firmware flash followed by one boot. ABBA is the order control, candidate, candidate, control across four boots.

## Decoder kernels on repeat 2

The 8-column IDCT was Kept for four FFmpeg decoders. Decode improved by +12.90% to +40.13%, and the SIMD kernel handled every call. DC reconstruction was Kept for libvpx VP8 (+4.55%). Four FFmpeg decoders measured lower rates (−1.14% to −5.21%). The MPEG-1 difference was Inconclusive.

The rates are whole-frame decode FPS on the 320×192 fixtures. The arms used the same input within each comparison. The Kawakami h264_dec comparison used two single-core images: the control used scalar packing and the candidate used S3 SIMD only for reference pack/unpack (one boot per arm). Neither image enabled the P4 [PIE](../../docs/method.md#glossary) path or a row worker. The other comparisons timed both arms in one boot, with four timed passes per arm and CRC verification outside the timing interval. These trials are decode only: full-panel shown FPS and display-stage timings were not measured.

| Decoder | SIMD candidate | Scalar FPS | SIMD FPS | Change | Hits / calls | Frame CRCs per arm | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Kawakami h264_dec High (control, scalar, one core) | S3 SIMD reference pack/unpack, one core | 14.492 | 14.868 | +2.59% | Kernel calls not measured | 30/30 | Kept (summary only, raw log not archived) |
| FFmpeg MJPEG | 8-column IDCT | 50.785 | 71.165 | +40.13% | 34560/34560 | 24/24 | Kept |
| FFmpeg MPEG-1 | 8-column IDCT | 76.970 | 89.337 | +16.07% | 9479/9479 | 24/24 | Kept (summary only, raw log not archived) |
| FFmpeg MPEG-2 | 8-column IDCT | 70.799 | 83.282 | +17.63% | 9464/9464 | 24/24 | Kept (summary only, raw log not archived) |
| FFmpeg MPEG-4 | 8-column IDCT | 67.561 | 76.274 | +12.90% | 8929/8929 | 24/24 | Kept (summary only, raw log not archived) |
| FFmpeg VP9 | Uniform-edge loop filter | 10.936 | 11.956 | +9.33% | 7656/12698 | 24/24 | Kept (summary only, raw log not archived) |
| dav1d AV1 | DC reconstruction | 4.792 | 4.787 | -0.12% | 568/572 | 24/24 | Inconclusive |
| FFmpeg H.264 High | DC reconstruction | 11.501 | 11.561 | +0.52% | 13860/13902 | 30/30 | Inconclusive (summary only, raw log not archived) |
| FFmpeg MJPEG | DC reconstruction | 50.734 | 49.617 | -2.20% | 22699/34560 | 24/24 | Rejected (summary only, raw log not archived) |
| FFmpeg MPEG-1 | DC reconstruction | 76.914 | 76.037 | -1.14% | 2491/9479 | 24/24 | Inconclusive (summary only, raw log not archived) |
| FFmpeg MPEG-2 | DC reconstruction | 71.182 | 67.471 | -5.21% | 278/9464 | 24/24 | Rejected (summary only, raw log not archived) |
| FFmpeg MPEG-4 | DC reconstruction | 66.904 | 65.052 | -2.77% | 2517/8929 | 24/24 | Rejected (summary only, raw log not archived) |
| FFmpeg VP8 | DC reconstruction | 44.141 | 44.547 | +0.92% | 9748/9752 | 24/24 | Inconclusive (summary only, raw log not archived) |
| FFmpeg VP9 | DC reconstruction | 11.024 | 10.989 | -0.32% | 937/938 | 24/24 | Inconclusive (summary only, raw log not archived) |
| libvpx VP8 | DC reconstruction | 43.991 | 45.993 | +4.55% | 27820/27824 | 24/24 | Kept |
| libvpx VP9 | DC reconstruction | 15.331 | 15.256 | -0.49% | 937/938 | 24/24 | Inconclusive |

Repeat 1 reproduced the 17.63% MPEG-2 column-IDCT gain (summary only, raw log not archived). On repeat 2, a second DC reconstruction measurement without per-boot image identifiers gave 11.849 → 11.873 FPS for FFmpeg H.264, 4.741 → 4.736 for dav1d, 44.026 → 44.382 for FFmpeg VP8 and 44.050 → 46.063 for libvpx VP8 (summary only, raw logs not archived).

The small DC reconstruction effects should be read with those second measurements. For FFmpeg H.264 the two measurements agree in sign, but the scalar rate itself moved from 11.501 to 11.849 FPS between them, far more than the SIMD effect in either. For dav1d the two arms differed only in the third decimal place both times (4.792 → 4.787 and 4.741 → 4.736). [libvpx DC reconstruction on both boards](libvpx-vp8-and-vp9-dc-reconstruction.md)

### Scalar decoder profiles

The profiles show where each scalar decoder spends its time. They explain which kernels were tried.

| Decoder | Measured work |
|---|---|
| FFmpeg VP9 | Of 768 sampled PCs, 112 were in mode decoding, 108 in block decoding, 85 in coefficient decoding and 94 in the two wide loop filters. |
| FFmpeg H.264 | Of 768 samples, 169 were in macroblock [CABAC](../../docs/method.md#glossary) decode and 60 in `get_cabac`. |
| Kawakami h264_dec (scalar, one core) | Across 22 instrumented passes, median cycle shares were 14.69% luma motion compensation, 14.03% residual decode, 12.19% deblocking, 7.56% window fill, 6.31% chroma motion compensation, 5.54% packing and 5.21% IDCT. Some timers nest. |
| dav1d AV1 | Of 768 samples, 116 were in block decode, 106 in coefficient decode, 67 in adaptive symbol decode, 46 in eight-tap prediction preparation and 38 in CDEF. |
| FFmpeg VP8 | Of 768 samples, 257 were in macroblock-row decode, 168 in coefficient decode and 19 in the DC-only inverse transform. |
| libvpx VP8 | Of 768 samples, 153 were in the boolean entropy decoder, 79 in coefficient decode and 50 each in first-pass interpolation and the 4×4 inverse transform. |

## libvpx VP9 kernels on repeat 2

The effect of a libvpx VP9 kernel depends on the input size. The 8/16-wide SIMD loop filter was Kept at 320×192 (15.821 → 17.794 FPS). Its native 466×466 result was Inconclusive (3.696 → 3.644 FPS). Row-batched motion compensation did the opposite: 14.856 → 14.453 at 320×192 and 3.846 → 4.861 at 466×466. A second row thread helped at both sizes.

| Kernel or configuration | 320×192 decode FPS, control → candidate | 466×466 decode FPS, control → candidate |
|---|---:|---:|
| DC reconstruction | 15.331 → 15.256 (Inconclusive, both arms in one boot on each board) | Not measured |
| Motion compensation | 14.954 → 14.447 (Rejected, one pooled rate per arm; summary only, raw log not archived) | Not measured |
| Row-batched motion compensation, one thread | 14.856 → 14.453 (Rejected, one pooled rate per arm; summary only, raw log not archived) | 3.846 → 4.861 (Kept, one pooled rate per arm; summary only, raw log not archived) |
| Row-batched motion compensation, two threads | Not measured | 5.064 → 5.480 (Kept, both arms in one boot) |
| Uniform-edge loop filter, 16-wide | 15.404 → 16.968 (Kept, one pooled rate per arm; summary only, raw log not archived) | Not measured |
| Uniform-edge loop filter, 8/16-wide | 15.821 → 17.794 (Kept, one pooled rate per arm; summary only, raw log not archived) | 3.696 → 3.644 (Inconclusive, one pooled rate per arm; summary only, raw log not archived) |
| Weighted loop filter | 15.179 → 16.789 (Kept, one pooled rate per arm; summary only, raw log not archived) | 3.752 → 3.621 (Rejected, both arms in one boot) |
| Full and sparse inverse transforms | 14.873 → 13.767 (Rejected, one pooled rate per arm; summary only, raw log not archived) | 3.694 → 3.444 (Rejected, both arms in one boot) |
| Two row threads vs. one | 14.717 → 17.140 (second measurement 14.719 → 17.205; summary only, raw log not archived) | 3.652 → 5.209 (Kept, both arms in one boot) |
| Two row threads + loop filter vs. one scalar thread | Not measured | 3.660 → 4.983 |

All 320×192 pairs matched 24/24 CRCs and all 466×466 pairs matched 32/32. These rows are decode only.

The one-thread profile fits the size dependence. Loop filtering accounted for 172/768 sampled PCs at 320×192 and 164/768 at 466×466. Motion compensation (convolution and copy) accounted for 29/768 and 255/768 respectively, so it matters far more at the native size.

## Decoder compiler and IDF trials

`-Os` raised decode for FFmpeg (+3.18%), libvpx (+1.63%, and +1.57% with the flash order reversed) and dav1d (+7.55%), and lowered it for Kawakami h264_dec (-8.45%). `-O3` lowered decode for all four backends. LTO helped only libvpx (+5.86% and +5.90%). ESP-IDF 6.0.3 recorded lower rates than 6.1.1 for all four. The FFmpeg difference was Inconclusive.

Each row pools two flashes per arm on repeat 2, in the order control, variant, variant, control. The two confirmation trials for libvpx (`-Os` and LTO) reversed the order. FFmpeg and Kawakami h264_dec decoded the 320×192 H.264 High fixture, libvpx the 32-frame 466×466 VP9 excerpt of the [native panel study](native-vp9-with-the-co5300-panel.md) and dav1d a 320×192 AV1 fixture. The reference is the `-O2` build on ESP-IDF 6.1.1 of the same trial. These rows are decode only: native shown rates were not measured.

| Backend | Variant | Evidence key | `-O2` reference FPS | Variant FPS | Change | FPS in flash order | Verdict |
|---|---|---|---:|---:|---:|---|---|
| FFmpeg | ESP-IDF 6.0.3 | `idf603` | 29.035 | 29.003 | -0.11% | 29.051, 29.003, 29.003, 29.019 | Inconclusive |
| FFmpeg | `-O3` | `o3` | 29.019 | 25.663 | -11.56% | 29.019, 25.676, 25.650, 29.019 | Rejected |
| FFmpeg | `-Os` | `size` | 29.051 | 29.976 | +3.18% | 29.051, 29.958, 29.994, 29.051 | Kept |
| FFmpeg | LTO | `lto` | 29.035 | 21.327 | -26.55% | 29.019, 21.327, 21.327, 29.051 | Rejected |
| libvpx | ESP-IDF 6.0.3 | `idf603` | 5.416 | 5.377 | -0.71% | 5.417, 5.386, 5.368, 5.414 | Rejected |
| libvpx | `-O3` | `o3` | 5.416 | 4.047 | -25.28% | 5.414, 4.049, 4.044, 5.417 | Rejected |
| libvpx | `-Os` | `size` | 5.420 | 5.509 | +1.63% | 5.430, 5.509, 5.509, 5.410 | Kept |
| libvpx | LTO | `lto` | 5.419 | 5.736 | +5.86% | 5.427, 5.741, 5.732, 5.410 | Kept |
| Kawakami h264_dec (scalar, one core) | ESP-IDF 6.0.3 | `idf603` | 14.887 | 13.996 | -5.99% | 14.906, 14.013, 13.979, 14.868 | Rejected |
| Kawakami h264_dec (scalar, one core) | `-Os` | `size` | 14.887 | 13.629 | -8.45% | 14.868, 13.629, 13.629, 14.906 | Rejected |
| Kawakami h264_dec (scalar, one core) | LTO | `lto` | 14.887 | 14.409 | -3.21% | 14.906, 14.409, 14.409, 14.868 | Rejected |
| dav1d | ESP-IDF 6.0.3 | `idf603` | 4.777 | 4.718 | -1.24% | 4.777, 4.718, 4.718, 4.777 | Rejected (summary only, raw log not archived) |
| dav1d | `-O3` | `o3` | 4.777 | 4.457 | -6.70% | 4.777, 4.457, 4.457, 4.777 | Rejected (summary only, raw log not archived) |
| dav1d | `-Os` | `size` | 4.777 | 5.138 | +7.55% | 4.777, 5.138, 5.138, 4.777 | Kept (summary only, raw log not archived) |
| dav1d | LTO | `lto` | 4.777 | 4.708 | -1.45% | 4.777, 4.708, 4.708, 4.777 | Rejected (summary only, raw log not archived) |
| libvpx | `-Os`, order reversed | `size-rep` | 5.423 | 5.509 | +1.57% | 5.509, 5.430, 5.417, 5.509 | Kept |
| libvpx | LTO, order reversed | `lto-rep` | 5.412 | 5.732 | +5.90% | 5.732, 5.414, 5.410, 5.732 | Kept |
| Kawakami h264_dec (scalar, one core) | `-O3` | `o3-retry` | 14.887 | 9.983 | -32.94% | 14.868, 9.983, 9.983, 14.906 | Rejected |

The dav1d `-Os` build reached 5.138 FPS, gained 7.55% and saved 32,144 bytes (summary only, raw log not archived). Its cold first output fell from 142.735 to 126.421 ms. Each dav1d boot checked 24 frame CRCs and decoded 48 timed frames.

Image size and the smallest observed largest free blocks, control → variant:

| Backend | Variant | Evidence key | App bytes | Internal block bytes | PSRAM block bytes |
|---|---|---|---:|---:|---:|
| FFmpeg | ESP-IDF 6.0.3 | `idf603` | 1,139,808 → 1,133,088 | 400 → 768 | 7,340,032 → 7,340,032 |
| FFmpeg | `-O3` | `o3` | 1,139,808 → 1,729,536 | 400 → 7,680 | 7,340,032 → 7,340,032 |
| FFmpeg | `-Os` | `size` | 1,139,808 → 913,616 | 400 → 7,680 | 7,340,032 → 7,340,032 |
| FFmpeg | LTO | `lto` | 1,139,808 → 1,280,896 | 400 → 7,680 | 7,340,032 → 7,471,104 |
| libvpx | ESP-IDF 6.0.3 | `idf603` | 381,568 → 376,464 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| libvpx | `-O3` | `o3` | 381,568 → 450,560 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| libvpx | `-Os` | `size` | 381,568 → 357,472 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| libvpx | LTO | `lto` | 381,568 → 382,320 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| Kawakami h264_dec (scalar, one core) | ESP-IDF 6.0.3 | `idf603` | 354,496 → 348,848 | 262,144 → 262,144 | 7,471,104 → 7,471,104 |
| Kawakami h264_dec (scalar, one core) | `-Os` | `size` | 354,496 → 326,528 | 262,144 → 262,144 | 7,471,104 → 7,471,104 |
| Kawakami h264_dec (scalar, one core) | LTO | `lto` | 354,496 → 356,096 | 262,144 → 262,144 | 7,471,104 → 7,471,104 |
| dav1d | ESP-IDF 6.0.3 | `idf603` | 677,424 → 672,112 | 7,680 → 7,680 | 6,553,600 → 6,553,600 |
| dav1d | `-O3` | `o3` | 677,424 → 727,808 | 7,680 → 7,680 | 6,553,600 → 6,553,600 |
| dav1d | `-Os` | `size` | 677,424 → 645,280 | 7,680 → 7,680 | 6,553,600 → 6,553,600 |
| dav1d | LTO | `lto` | 677,424 → 679,264 | 7,680 → 7,680 | 6,553,600 → 6,553,600 |
| libvpx | `-Os`, order reversed | `size-rep` | 381,568 → 357,472 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| libvpx | LTO, order reversed | `lto-rep` | 381,568 → 382,320 | 167,936 → 167,936 | 3,932,160 → 3,932,160 |
| Kawakami h264_dec (scalar, one core) | `-O3` | `o3-retry` | 354,496 → 391,120 | 262,144 → 262,144 | 7,471,104 → 7,471,104 |

Per-flash records: [FFmpeg](ffmpeg-compiler.csv) · [Kawakami h264_dec](kawakami-idf.csv) · [libvpx](vp9-idf.csv). Pages for single backends: [FFmpeg](ffmpeg-compiler-optimization.md) · [Kawakami h264_dec](kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md).

## QSPI clock and RGB buffering on the 234×234 VP9 excerpt

Raising the CO5300 QSPI clock from 40 to 80 MHz is a failed attempt and was rejected. The transfers completed and the outgoing pixels passed CRC at both clocks, but what the panel displayed could not be verified: both attempts to read pixels back from the panel (RAMRD) failed calibration at 40 MHz, and there was no visual confirmation of the experimental 80 MHz output. The 80 MHz columns below therefore show transfer timing, not a verified picture.

The CO5300 received a full 466×466 RGB565 frame scaled from the 234×234 VP9 excerpt. Headless decode was 20.784 FPS at 40 MHz panel clock and 20.643 FPS at 80 MHz. Each displayed comparison pools 64 timed frames per clock, filter and buffering mode. The captures are from repeat 2.

| Filter | RGB buffering | 40 MHz shown FPS | 80 MHz shown FPS (unverified output) | Change | LCD wait, 40 → 80 MHz (ms/frame) |
|---|---|---:|---:|---:|---:|
| Nearest | Direct stripes | 9.686 | 10.729 | +10.77% | 36.24 → 18.99 |
| Nearest | Full frame, sequential | 8.473 | 9.294 | +9.68% | 23.27 → 12.41 |
| Nearest | Two full frames, overlapping | 9.974 | 10.097 | +1.23% | 54.31 → 43.77 |
| Bilinear | Direct stripes | 9.072 | 10.009 | +10.32% | 36.97 → 14.18 |
| Bilinear | Full frame, sequential | 8.032 | 8.747 | +8.89% | 23.27 → 12.41 |
| Bilinear | Two full frames, overlapping | 9.329 | 9.430 | +1.08% | 54.25 → 43.65 |

At the verified 40 MHz clock, two overlapping full frames were the fastest buffering mode with nearest-neighbor scaling: 9.974 shown FPS against 9.686 for direct stripes. The two-frame mode overlapped rendering and LCD transfers on all 60 eligible frame pairs per clock and filter. At 80 MHz the order reversed: direct stripes showed 10.729 FPS and two overlapping frames 10.097. [Per-flash decode, CSC, scaling and LCD timings](qspi-vp9-stages.csv)

## H.264 serial and two-core presentation on repeat-1

For 466×466 H.264, moving EE colour conversion and presentation to core 1 gave the highest native shown FPS: **10.676** for FFmpeg High in limited range and **12.852** for esp_h264 Baseline. Every timed frame still missed its 15 FPS deadline.

Both 466×466 H.264 fixtures filled the CO5300 at 40 MHz, with audio idle, CPU at 240 MHz and PSRAM at 80 MHz, on repeat 1. The decode caller ran on core 0. In the two-core path, core 1 converted to RGB565 and submitted alternating DMA buffers. Scaling was bypassed. Each display verification arm matched 30/30 I420 and RGB565 CRCs. Each timed pass completed all 1,770 stripe transfers. Stage times are milliseconds per frame and overlap in the two-core path. [Board timing and CRC records](../evidence/s3/presentation/h264-native-pipeline.log)

**FFmpeg High.** Two flashes, with two timed passes of 30 frames per arm and color range on each flash. The full-range variant changed the VUI flag and decoded to the same I420 samples. In limited range, serial EE conversion and then moving EE conversion and presentation to core 1 were both Kept. Each comparison timed both arms in one boot, repeated on a second boot. Moving presentation to core 1 raised shown throughput by 45.3%. All 120 timed pipeline frames missed their 15 FPS deadlines in each range.

| Color range | Presentation | Decode-only FPS | Shown FPS | Decode ms | CSC ms | Submit ms | LCD wait ms | Frame-slot wait ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Limited | Scalar serial | 11.494 | 4.649 | 86.458 | 98.315 | 6.328 | 23.190 | 0.000 |
| Limited | EE serial | 11.494 | 7.346 | 86.478 | 19.331 | 6.327 | 23.190 | 0.000 |
| Limited | EE two-core | 11.494 | **10.676** | 91.867 | 24.204 | 7.663 | 0.683 | 0.012 |
| Full | Scalar serial | 11.494 | 4.610 | 86.459 | 100.156 | 6.328 | 23.190 | 0.000 |
| Full | EE serial | 11.494 | 7.368 | 86.479 | 18.930 | 6.328 | 23.190 | 0.000 |
| Full | EE two-core | 11.494 | **10.677** | 91.859 | 23.708 | 7.670 | 0.779 | 0.012 |

Bold marks the best shown FPS within each color range.

**esp_h264 1.5.0 Baseline.** The single-task decoder reached 17.324 decode-only FPS. Two timed passes on one boot gave the native shown rates below. EE two-core presentation copies the decoder-owned I420 image before the next decode. All 60 pipeline frames completed and missed their 15 FPS deadlines.

| Presentation | Shown FPS | Decode ms/frame | I420 copy | CSC | LCD submit | LCD wait | Free-slot wait |
|---|---:|---:|---:|---:|---:|---:|---:|
| Scalar serial | 6.979 | 57.260 | 0.000 | 55.984 | 7.229 | 22.187 | 0.000 |
| EE serial | 9.381 | 57.269 | 0.000 | 19.288 | 7.229 | 22.189 | 0.000 |
| EE two-core | **12.852** | 61.003 | 15.112 | 21.750 | 6.303 | 1.955 | 0.006 |

In the serial path, colour conversion and the LCD wait add directly to the decode time. EE conversion cut the conversion stage from 98.315 to 19.331 ms for FFmpeg High in limited range. The two-core path removed most of the LCD wait (23.190 → 0.683 ms), at the cost of a longer decode span (86.478 → 91.867 ms).

## Single-clip FFmpeg High repeat and paced MJPEG

**Full-pixel copy/average, second measurement.** On repeat 1, the FFmpeg H.264 High 320×192 full-pixel copy/average comparison on one testsrc2 stream gave 29.941 → 30.118 decode FPS (+0.59%) and 15.024 → 14.986 shown FPS (−0.25%) centered at source size. The two builds ran in ABBA order, matched 30/30 I420 CRCs, decoded 600/600 pictures and presented 30/30 per boot. Native 466×466 shown throughput was not measured in this comparison. It agrees with the [first measurement](h264-full-pel-motion-compensation.md): a small decode gain and no shown gain. [Four-boot UARTs](../evidence/s3/presentation/h264-fullpel-repeat.log)

**Paced MJPEG with audio.** On the native 466×466 Q75 MJPEG minute, FFmpeg with EE column IDCT showed 636/900 frames (10.600 FPS) with audio pacing, decoded 637 pictures and played 960,000 samples with zero underruns. The player did not keep up with the 15 FPS source. This single arm verified all 900 YUV and outgoing RGB references in a separate pass. Mean decode-to-RGB time was 88.457 ms per decoded picture. Mean panel time was 32.703 ms per shown picture. Independent headless FPS was not measured on this boot. [Paced MJPEG and checksum counters](../evidence/s3/presentation/mjpeg-paced-column-idct.log)
