# Decode FPS on ESP32-S3, ESP32-S31 and ESP32-P4: fourteen codecs in sixteen codec/profile rows

Fourteen codecs (sixteen codec and profile rows, with H.264 Baseline, Main and High listed separately) were decoded on the TriviaPOD (ESP32-S3), the Mosaico (ESP32-S31) and the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4). Each board decoded its own fixture: 320×192 on ESP32-S3, 480×320 on ESP32-P4, and 480×480, 480×320, 720×576 or 320×192 on ESP32-S31, depending on the codec. Every cell below names its input.

## Setup

| Board | Inputs |
|---|---|
| TriviaPOD (ESP32-S3) | 320×192. H.264 rows use synthetic testsrc2, the other rows Big Buck Bunny |
| Mosaico (ESP32-S31) | H.264 480×480 testsrc2, MPEG-2 720×576, MPEG-4 Part 2 320×192, the other codecs 480×320 Big Buck Bunny. Two boards of the same model were measured: repeat 1 and repeat 2. The archived records name the board model and carry no board identifier. Which of the two boards produced a capture was noted when the capture was taken and cannot be checked from the files. |
| Waveshare P4 | 480×320, except H.263 at 352×288. H.264 rows give a synthetic testsrc2 value and a Big Buck Bunny value |

The three board columns give decode FPS. Most cells are decode only: no native shown FPS was measured. The cells that also have a native shown FPS are listed in the second table, measured with the same fixture and firmware as the decode value. Decode FPS, native shown FPS and stage timings are defined in [the method notes](../docs/method.md). The decoder Kawakami h264_dec is Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

## Results

The columns are not a like-for-like ranking: the boards decoded different input sizes and, for H.264, different clips.

| Codec | TriviaPOD (ESP32-S3) | Mosaico (ESP32-S31) | Waveshare P4 |
| --- | --- | --- | --- |
| H.264 Baseline | 39.151 esp_h264 (320×192 testsrc2) | repeat 2: 27.611 esp_h264<br>repeat 1: 27.861 esp_h264 (summary only, raw log not archived)<br>(480×480 testsrc2, single-slice Baseline) | [55.741](p4/h264-tuning.csv#L5) Kawakami h264_dec, DC8 alone (480×320 testsrc2)<br>47.270–47.271 Kawakami h264_dec, DC8 + syntax-renorm (480×320 Big Buck Bunny) |
| H.264 Main | 16.216 Kawakami h264_dec, scalar, one core (320×192 testsrc2) | repeat 2: 15.096 FFmpeg (`malloc+O2`, UART)<br>repeat 1: 15.275 FFmpeg (receipt, tuning unrecorded)<br>(480×480 testsrc2) | [51.955](p4/h264-tuning.csv#L3) Kawakami h264_dec, syntax-renorm alone (480×320 testsrc2)<br>36.080–36.081 Kawakami h264_dec, DC8 + syntax-renorm (480×320 Big Buck Bunny) |
| H.264 High | 29.629 FFmpeg (320×192 testsrc2) | repeat 2: 14.317 FFmpeg<br>repeat 1: 14.376 FFmpeg (summary only, raw log not archived)<br>(480×480 testsrc2) | [41.084](p4/h264-tuning.csv#L5) Kawakami h264_dec, DC8 alone (480×320 testsrc2)<br>33.816–33.817 Kawakami h264_dec, DC8 + syntax-renorm (480×320 Big Buck Bunny) |
| HEVC Main | 11.046 FFmpeg (320×192 Big Buck Bunny) | 7.547 FFmpeg split pipeline at `-O2`<br>10.821 FFmpeg split pipeline with decoder code in instruction RAM<br>(480×320 Big Buck Bunny) | 15.255 FFmpeg (480×320 Big Buck Bunny)<br>[14.508 decode, 12.448 native shown on the regenerated stream](p4/hevc-stages.md) |
| VP9 | 18.260 libvpx (320×192 Big Buck Bunny) | repeat 2: 9.924 FFmpeg (`malloc+O2+panel`, UART)<br>repeat 1: 10.491 FFmpeg (receipt, tuning unrecorded)<br>(480×320 Big Buck Bunny) | 24.890 libvpx (480×320 Big Buck Bunny, 300 frames, capture source label `bbb+youtube`)<br>[26.773–26.776 decode, 7.547–7.549 native shown on 45 frames](p4/vp9-real-video.md)<br>[27.971 decode, 7.615 native shown on 300 frames](p4/vp9-300.md) |
| AV1 | 9.682 dav1d (320×192 Big Buck Bunny) | repeat 1: 5.017 dav1d (receipt, tuning unrecorded)<br>repeat 2: 5.267 dav1d (`malloc+pin1`, UART)<br>(480×320 Big Buck Bunny) | 14.717 dav1d (480×320 Big Buck Bunny)<br>[16.271 decode, 6.561 native shown on 300 frames](p4/av1-300.md) |
| VP8 | 34.072 FFmpeg (320×192 Big Buck Bunny) | repeat 2: 18.712 FFmpeg (`malloc+O2`, UART)<br>repeat 1: 19.139 FFmpeg (receipt, tuning unrecorded)<br>(480×320 Big Buck Bunny) | 23.840 FFmpeg (480×320 Big Buck Bunny)<br>[23.338 decode, 7.281 native shown on the same packets](p4/ffmpeg-native.md#vp8) |
| MPEG-4 Part 2 | 66.044 FFmpeg (320×192 Big Buck Bunny) | repeat 2: 9.037 FFmpeg (`malloc+O2`, UART)<br>(320×192 Big Buck Bunny) | 63.998 FFmpeg (480×320 Big Buck Bunny)<br>[63.832 decode, 9.105 native shown on a regenerated stream](p4/ffmpeg-native.md#mpeg-4-part-2) |
| MPEG-2 | 64.339 FFmpeg (320×192 Big Buck Bunny) | repeat 2: 45.776 FFmpeg (`malloc+O2+panel`, UART)<br>repeat 1: 45.821 FFmpeg (receipt, tuning unrecorded)<br>(720×576 Big Buck Bunny) | 68.602 FFmpeg (480×320 Big Buck Bunny)<br>[71.671 decode, 9.261 native shown on the same packets](p4/ffmpeg-native.md#mpeg-2) |
| MPEG-1 | 70.897 FFmpeg (320×192 Big Buck Bunny) | repeat 2: 75.566 FFmpeg<br>(480×320 Big Buck Bunny) | 81.353 FFmpeg (480×320 Big Buck Bunny)<br>[84.227 decode, 9.447 native shown on the same packets](p4/ffmpeg-native.md#mpeg-1) |
| Motion JPEG | 56.052 FFmpeg (320×192 Big Buck Bunny) | repeat 2: 58.974 FFmpeg (`malloc+O2`, UART)<br>repeat 1: 59.307 FFmpeg (receipt, tuning unrecorded)<br>(480×320 Big Buck Bunny) | 65.596 FFmpeg (480×320 Big Buck Bunny)<br>[57.879 decode, 8.982 native shown on the same packets](p4/ffmpeg-native.md#motion-jpeg) |
| H.263 | 82.297 FFmpeg (320×192 Big Buck Bunny) | Not measured | 90.186 FFmpeg (352×288 Big Buck Bunny)<br>[90.388 decode, 10.672 shown on the same packets (pillarboxed 390×320)](p4/ffmpeg-native.md#h263) |
| MS MPEG-4 v3 | 77.990 FFmpeg (320×192 Big Buck Bunny) | Not measured | 68.804 FFmpeg (480×320 Big Buck Bunny)<br>[67.074 decode, 9.170 native shown on a regenerated stream](p4/ffmpeg-native.md#ms-mpeg-4-v3) |
| Theora | 59.809 FFmpeg (320×192 Big Buck Bunny) | Not measured | 28.987 FFmpeg (480×320 Big Buck Bunny)<br>[30.474 decode, 7.889 native shown on a regenerated stream](p4/ffmpeg-native.md#theora) |
| WMV1 | 78.261 FFmpeg (320×192 Big Buck Bunny) | Not measured | 69.900 FFmpeg (480×320 Big Buck Bunny)<br>[68.429 decode, 9.130 native shown on a regenerated stream](p4/ffmpeg-native.md#wmv1) |
| WMV2 | 68.117 FFmpeg (320×192 Big Buck Bunny) | Not measured | 57.078 FFmpeg (480×320 Big Buck Bunny)<br>[53.625 decode, 8.805 native shown on a regenerated stream](p4/ffmpeg-native.md#wmv2) |

The P4 Big Buck Bunny H.264 rates were timed before read-bounds checks for context-adaptive binary arithmetic coding (CABAC) were added. The [checked-in combined patch](../patches/dc8-syntax-renorm.patch) has not been re-timed. The synthetic values in this table are single-change arm means. On the same testsrc2 fixtures, the [combined arm used in the README](p4/h264-tuning.csv#L13) measured 55.635 FPS on Baseline, 51.986 on Main and 41.239 on High, also before the checks.

For the 90-frame Big Buck Bunny excerpt, the P4 ranges give both boots. The means rounded to two decimals were 47.27 FPS for Baseline, 36.08 for Main and 33.82 for High. [Decode and native shown FPS by boot](p4/h264-real-video.md#big-buck-bunny-baseline-main-and-high-on-the-native-landscape-panel).

The non-H.264 sweep rates used eight timed decode passes. Mosaico H.264 captures also used eight where recorded. The TriviaPOD and Waveshare P4 H.264 captures used 20. The linked non-H.264 P4 presentation comparisons also used eight decode passes per boot, except for 20 on the 45-frame VP9 clip.

On Mosaico, the repeat 1 rows for H.264 Main, VP9, AV1, VP8, MPEG-2 and Motion JPEG come from JSON receipts (`evidence/s31/decode/receipt-01.json` through `receipt-06.json`) that omit tuning metadata and record different internal-heap headroom than the corresponding repeat 2 UART logs (`capture-02.log`, `capture-04.log` and `capture-05.log` with `malloc+O2`, `capture-06.log` with `malloc+pin1` and 77,824 vs 53,248 bytes largest free block for AV1, and the `malloc+O2+panel` sweep captures for VP9 and MPEG-2). Those differences reflect capture metadata and build settings as well as run differences, so they should not be read as variation between boards.

### Cells with a native shown FPS

Stages are decode / CSC / scale / LCD wait in ms/frame.

| Codec | Board | Native shown FPS | Stages (ms/frame) |
| --- | --- | ---: | --- |
| H.264 Baseline | Mosaico, repeat 2 | 14.631 | not measured / not measured / 0 / not measured |
| H.264 Baseline | Mosaico, repeat 1 (summary only, raw log not archived) | 15.949 | not measured / not measured / 0 / not measured |
| H.264 High | Mosaico, repeat 2 | 10.879 | not measured / 8.952 / 0 / 14.579 |
| H.264 High | Mosaico, repeat 1 (summary only, raw log not archived) | 11.564 | not measured / not measured / 0 / not measured |
| HEVC Main | Waveshare P4 | 14.322 | not measured / not measured / 0 / not measured (26.597 ms combined draw). [Decode, conversion and LCD time on the regenerated stream](p4/hevc-stages.md) |

## Reading the result

The H.264 sweep uses synthetic testsrc2 frames. Most other rows use Big Buck Bunny. Input size changes the rate on one board: at 320×192, Motion JPEG on the Mosaico reached 118.145 FPS on repeat 1 and 118.593 FPS on repeat 2. Input cadence also matters. The synthetic ESP32-P4 H.264 Baseline row uses the 15 FPS encode. A different 20 FPS encode reached 62.628 decode FPS with esp_h264.

## Evidence

- [Board records](board.csv)
- [ESP32-S31 decode records](s31/decode.csv)
- [ESP32-S31 panel records](panel.csv)
- [ESP32-P4 tuning runs](p4/h264-tuning.csv)
