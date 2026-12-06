# SIMD kernels for decode and display on ESP32-S3: summary

On TriviaPOD (ESP32-S3), the single instruction, multiple data (SIMD) kernels with the largest measured effect were colour conversion to RGB565 (for example 98.315 → 19.331 ms/frame on 466×466 H.264 High) and the FFmpeg 8-column IDCT (+12.90% to +40.13% decode on 320×192 fixtures; the +12.90% end of that range is summary only, raw log not archived). Both were Kept. DC reconstruction was Kept for libvpx VP8, and the effect of the libvpx VP9 kernels depended on the input size. This page adds no measurement: every number is copied from the S3 page linked in its section.

## Setup

| Item | Value |
| --- | --- |
| Boards | TriviaPOD (ESP32-S3) with a 466×466 CO5300 QSPI panel. The linked pages name the board of each row ("repeat 1" and "repeat 2" are two boards of this model). |
| SIMD | Espressif’s vector instruction extensions (EE) for the ESP32-S3, written as "EE SIMD" on the other pages |
| Decode kernel rows | Whole-frame decode FPS, decode only: no native shown FPS was measured |
| Display rows | Native shown FPS on the full panel, with the colour conversion time per frame |
| Verdicts | Copied from [tested changes](../../docs/tested-changes.md#triviapod-esp32-s3) |

Decode FPS and native shown FPS are defined in [the method notes](../../docs/method.md).

## Results

### Decode kernels on 320×192 fixtures

Both arms of each comparison matched all frame CRCs (24/24, or 30/30 for H.264). Rows are ordered by change. Source: [decoder kernels](decoder-and-display-trials.md#decoder-kernels-on-repeat-2), and [clocks and DC-add](cpu-clocks-psram-speed-and-xip.md) for the DC-add row.

| Decoder | SIMD kernel | Decode FPS, scalar → SIMD | Change | Verdict |
| --- | --- | ---: | ---: | --- |
| FFmpeg MJPEG | 8-column IDCT | 50.785 → 71.165 | +40.13% | Kept · both arms in one boot |
| FFmpeg MPEG-2 | 8-column IDCT | 70.799 → 83.282 | +17.63% | Kept · both arms in one boot (summary only, raw log not archived) |
| FFmpeg MPEG-1 | 8-column IDCT | 76.970 → 89.337 | +16.07% | Kept · both arms in one boot (summary only, raw log not archived) |
| FFmpeg MPEG-4 | 8-column IDCT | 67.561 → 76.274 | +12.90% | Kept · both arms in one boot (summary only, raw log not archived) |
| FFmpeg VP9 | Uniform-edge loop filter | 10.936 → 11.956 | +9.33% | Kept · both arms in one boot (summary only, raw log not archived) |
| libvpx VP8 | DC reconstruction | 43.991 → 45.993 | +4.55% | Kept · both arms in one boot on each board |
| Kawakami h264_dec High | Reference pack/unpack | 14.492 → 14.868 | +2.59% | Kept · one boot per arm (summary only, raw log not archived) |
| FFmpeg H.264 High | DC-add | 29.579 → 29.958 | 1.3% | Inconclusive · one boot per arm (stayed in the clock sweep) |
| FFmpeg VP8 | DC reconstruction | 44.141 → 44.547 | +0.92% | Inconclusive · both arms in one boot (summary only, raw log not archived) |
| FFmpeg H.264 High | DC reconstruction | 11.501 → 11.561 | +0.52% | Inconclusive · both arms in one boot (summary only, raw log not archived) |
| dav1d AV1 | DC reconstruction | 4.792 → 4.787 | -0.12% | Inconclusive · both arms in one boot |
| FFmpeg VP9 | DC reconstruction | 11.024 → 10.989 | -0.32% | Inconclusive · both arms in one boot (summary only, raw log not archived) |
| libvpx VP9 | DC reconstruction | 15.331 → 15.256 | -0.49% | Inconclusive · both arms in one boot on each board |
| FFmpeg MPEG-1 | DC reconstruction | 76.914 → 76.037 | -1.14% | Inconclusive · both arms in one boot (summary only, raw log not archived) |
| FFmpeg MJPEG | DC reconstruction | 50.734 → 49.617 | -2.20% | Rejected · both arms in one boot (summary only, raw log not archived) |
| FFmpeg MPEG-4 | DC reconstruction | 66.904 → 65.052 | -2.77% | Rejected · both arms in one boot (summary only, raw log not archived) |
| FFmpeg MPEG-2 | DC reconstruction | 71.182 → 67.471 | -5.21% | Rejected · both arms in one boot (summary only, raw log not archived) |

### libvpx VP9 kernels by input size

Decode only. Source: [libvpx VP9 kernels](decoder-and-display-trials.md#libvpx-vp9-kernels-on-repeat-2).

| SIMD kernel | 320×192 decode FPS, control → candidate | Verdict at 320×192 | 466×466 decode FPS, control → candidate | Verdict at 466×466 |
| --- | ---: | --- | ---: | --- |
| Uniform-edge loop filter, 8/16-wide | 15.821 → 17.794 | Kept · one pooled rate per arm (summary only, raw log not archived) | 3.696 → 3.644 | Inconclusive · one pooled rate per arm (summary only, raw log not archived) |
| Uniform-edge loop filter, 16-wide | 15.404 → 16.968 | Kept · one pooled rate per arm (summary only, raw log not archived) | Not measured | |
| Weighted loop filter | 15.179 → 16.789 | Kept · one pooled rate per arm (summary only, raw log not archived) | 3.752 → 3.621 | Rejected · both arms in one boot |
| Row-batched motion compensation, one thread | 14.856 → 14.453 | Rejected · one pooled rate per arm (summary only, raw log not archived) | 3.846 → 4.861 | Kept · one pooled rate per arm (summary only, raw log not archived) |
| Row-batched motion compensation, two threads | Not measured | | 5.064 → 5.480 | Kept · both arms in one boot |
| Standalone motion compensation | 14.954 → 14.447 | Rejected · one pooled rate per arm (summary only, raw log not archived) | Not measured | |
| Full and sparse inverse transforms | 14.873 → 13.767 | Rejected · one pooled rate per arm (summary only, raw log not archived) | 3.694 → 3.444 | Rejected · both arms in one boot |

### Colour conversion to RGB565 on the full panel

All rows fill the 466×466 panel without scaling.

| Input and presenter | CSC, scalar → EE SIMD (ms/frame) | Native shown FPS, scalar → EE SIMD | Verdict | Source |
| --- | ---: | ---: | --- | --- |
| H.264 High, FFmpeg, limited range, serial | 98.315 → 19.331 | 4.649 → 7.346 | Kept · both arms in one boot, repeated on a second boot | [H.264 presentation](decoder-and-display-trials.md#h264-serial-and-two-core-presentation-on-repeat-1) |
| H.264 Baseline, esp_h264 1.5.0, serial | 55.984 → 19.288 | 6.979 → 9.381 | No verdict recorded | [H.264 presentation](decoder-and-display-trials.md#h264-serial-and-two-core-presentation-on-repeat-1) |
| Motion JPEG Q75 minute, FFmpeg with scalar IDCT, serial | 66.037 → 18.354 | 6.165 → 8.728 | Kept · one boot per arm | [Motion JPEG](native-motion-jpeg-and-fixed-vp9-tiers.md#motion-jpeg-at-466466) |
| Motion JPEG Q75 minute, FFmpeg with SIMD column IDCT, serial | 66.037 → 18.354 | 6.992 → 10.483 (+49.93%) | Kept · one boot per arm | [Motion JPEG](native-motion-jpeg-and-fixed-vp9-tiers.md#motion-jpeg-at-466466) |
| VP9, libvpx, two row threads and SIMD motion compensation, inline | 75.13 → 21.13 | 3.011 → 3.597 (+19.45%) | Kept · both arms in one boot | [Native VP9 panel](native-vp9-with-the-co5300-panel.md) |
| VP9, same decoder, CPU1 display worker | 266.29 → 83.43 | 3.044 → 3.634 (+19.40%) | No verdict recorded | [Native VP9 panel](native-vp9-with-the-co5300-panel.md) |

With EE colour conversion held fixed on the Motion JPEG minute, the column IDCT was Kept (8.728 → 10.483 FPS, both arms in one boot).

### SIMD motion compensation in paced VP9 playback

At fixed 248×248 with audio in a centered viewport, SIMD motion compensation raised centered shown FPS from 13.72 to 14.21 on repeat 2 (3,292 → 3,410 of 3,600 scheduled frames) and was kept. Neither kernel reached 15 shown FPS. Adding the SIMD loop filter showed fewer frames (3,406 → 3,397 of 3,600) and was not kept. Source: [fixed-size VP9 comparisons](vp9-fixed-comparisons.md#centered-248248-motion-compensation-comparison).

## Reading the result

The kernels that gained most replace work done for every block or pixel. In the MJPEG column IDCT comparison the SIMD kernel handled 34560/34560 calls. DC reconstruction covers only part of the calls in most decoders (for example 278/9464 in MPEG-2), and its effect ranges from -5.21% to +4.55% (the MPEG-2 counts and rate are summary only, raw log not archived).

The FFmpeg H.264 DC-add and FFmpeg VP8 and H.264 DC reconstruction differences were 1.3% or less. All three were Inconclusive. The kernel page records a second DC reconstruction measurement for FFmpeg H.264 (11.849 → 11.873 FPS, summary only, raw log not archived) in which the scalar rate itself differs from the first measurement by more than the SIMD effect.

For libvpx VP9, the loop filters were Kept at 320×192. At 466×466 the 8/16-wide result was Inconclusive and the weighted filter was Rejected. One-thread row batching was Rejected at 320×192 and Kept at 466×466.

## Evidence

- [Decoder kernels, compiler settings and display paths](decoder-and-display-trials.md)
- [Motion JPEG and fixed-size VP9 playback](native-motion-jpeg-and-fixed-vp9-tiers.md)
- [Native 466×466 VP9 on the panel](native-vp9-with-the-co5300-panel.md)
- [libvpx VP8 and VP9 DC reconstruction on both boards](libvpx-vp8-and-vp9-dc-reconstruction.md)
- Compiler settings are a separate set of trials on the same fixtures. For example, on the 320×192 dav1d AV1 fixture `-Os` improved decode from 4.777 to 5.138 FPS (+7.55%, summary only, raw log not archived). [Compiler and IDF trials](decoder-and-display-trials.md#decoder-compiler-and-idf-trials)
