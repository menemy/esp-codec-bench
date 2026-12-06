# H.264 High at native panel size

H.264 High at the native panel size showed up to 12.216 FPS on the TriviaPOD (ESP32-S3) at 466×466, 19.8111 to 19.8139 FPS on the Mosaico (ESP32-S31) at 480×480 and 25.369 FPS with the two-slot Big Buck Bunny presenter on the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4) at 480×320. The same log records 141 failures in 192 vertical-filter probe cases, and the corrected filter was timed only in serial playback on this clip (12.252 FPS, corrected two-slot rate unmeasured). The rows differ in input size, clip, decoder and presenter, so this page is an index of native-size results, not a ranking.

## Setup

Each row is one measured workload: board, input size and clip, decoder and presentation path. Stages are decode / CSC / scale / LCD wait in ms/frame unless the cell says otherwise. Decode FPS, native shown FPS and stage timings are defined in [the method notes](../docs/method.md). "Decode only" means no native shown FPS was measured. Kawakami h264_dec is Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

## Results

The tables are not a like-for-like ranking: panel size, input and clip differ between boards and between rows.

### TriviaPOD (ESP32-S3), 466×466 panel

| Workload | Decode FPS | Native shown FPS | Stages (ms/frame) | Notes |
| --- | --- | --- | --- | --- |
| Repeat 1 · 466×466 High, FFmpeg, limited range, colour conversion using the ESP32-S3 vector instructions (EE) | 11.494 | 10.676 two-core · 7.346 serial | Two-core 91.867 / 24.204 / 0 / 0.683 | Both arms in one boot, repeated on a second boot, with two timed passes per presenter per boot. 30/30 I420 and RGB565 CRCs per verification. LCD submit 7.663 ms/frame. [Matched pipelines and Baseline](s3/decoder-and-display-trials.md#h264-serial-and-two-core-presentation-on-repeat-1) |
| 466×466 testsrc2 High, FFmpeg | 13.244 | 12.216 | 80.376 / 36.336 / 0 / 0.530 | 40/40 shown. CPU0 decoded, CPU1 converted and waited on QSPI DMA. |

### Mosaico (ESP32-S31), 480×480 panel

| Workload | Decode FPS | Native shown FPS | Stages (ms/frame) | Notes |
| --- | --- | --- | --- | --- |
| Repeat 2 · 480×480 testsrc2 High, FFmpeg | 14.317 | 10.879 | not measured / 8.952 / 0 / 14.579 | [Decode records](board.csv) · [Panel records](panel.csv) |
| Repeat 1 · 480×480 testsrc2 High, FFmpeg | 14.376 | 11.564 | not measured / not measured / 0 / not measured | Direct path (summary only, raw log not archived). A 320×320 input scaled to 480×480 reached 18.612 shown FPS on the paired path. |
| 480×480 testsrc2 High, FFmpeg, 48 MHz paired direct path | 13.921 | 11.604 | not measured / 7.39 / 0 / 12.28 | Its 320×320 input scaled to 480×480 reached 19.820 shown FPS. |
| 480×480 testsrc2 High, two-thread FFmpeg, two-slot presenter | 20.812 | 9.152 | Decode 38.07 / scalar CSC 70.05, overlapping display | Kawakami h264_dec with core-1 row worker and [PIE](../docs/method.md#glossary) pack/unpack measured 12.483 / 6.106 in the same ABBA sequence (control, candidate, candidate, control across four boots). [Both stage splits](s31/h264-matched-decoders.md) |
| 480×480 Big Buck Bunny High, FFmpeg with two frame workers, 80 MHz panel bus, 16-row presenter | 22.946 to 22.949 | 19.8111 to 19.8139 | 36.679 to 36.685 decode / LCD wait 4.936 to 4.939 / LCD submit 1.521 to 1.524 | Four installs in both orders, 60 frame CRCs on each of five fixtures (300 per install). [Luma filter study](s31/h264-four-pixel-filters.md) · [Panel records](panel.csv) |
| 480×480 High, FFmpeg with the tuned worker (evidence key 92r) | 14.295 / 14.290 | 11.495 / 11.494 | [Per-boot timings](s31/h264-decode-stages.csv) | Two worker boots at 40 MHz LCD. |

### Waveshare P4, 480×320 panel

| Workload | Decode FPS | Native shown FPS | Stages (ms/frame) | Notes |
| --- | --- | --- | --- | --- |
| 480×320 Big Buck Bunny High, Kawakami h264_dec, two-slot single-window presenter | 37.721 | 25.369 (failed vertical-filter probe in the same log, corrected serial rate 12.252 FPS, corrected two-slot rate not measured) | 29.501 / 3.533 / 0 / 32.813 | LCD service includes wire preparation. All 1,800 timed frames shown. [Serial and two-slot presenters](p4/h264-real-video.md#single-window-presentation-at-480320) |
| 480×320 Big Buck Bunny High, Kawakami h264_dec, residual routine in instruction RAM (IRAM), serial presenter | 37.450 | 12.275 PPA · 10.274 CPU | PPA 32.497 / 3.216 / 0.025 / 40.452 | PPA path also spent 5.276 ms/frame packing. [Both presenter splits](p4/h264-real-video.md) |
| 480×320 testsrc2 High, Kawakami h264_dec and FFmpeg | 35.35 Kawakami h264_dec · 30.62 FFmpeg | Decode only | Not measured | Two runs each. Kawakami h264_dec used one decode caller and a row worker. FFmpeg used one thread. |
| Captured 480×480 High stream (not redistributed), Kawakami h264_dec with the corrected vertical filter, serial PPA to the full 480×320 panel | 37.358 | 10.187 | 34.949 / 4.394 / 10.934 / 39.958 | 7.932 ms/frame pack, 90/90 CRC, 360/360 shown. [Timings](p4/h264-real-video.md#timed-replay-with-the-corrected-vertical-filter) |

## Evidence

- [Board records](board.csv)
- [ESP32-S31 panel modes](panel.csv)
- [H.264 High decoder comparison](h264-high-decoder-comparisons.md), which identifies the ESP32-S3 scalar and tuned firmware used on the same testsrc2 stream
