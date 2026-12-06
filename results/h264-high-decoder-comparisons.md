# H.264 High decoder comparisons on ESP32-S3, ESP32-S31 and ESP32-P4

Kawakami h264_dec and FFmpeg decoded the same synthetic testsrc2 High stream on each board. On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4) at 480×320, Kawakami h264_dec with a row worker decoded 35.35 FPS and one-thread FFmpeg 30.62 FPS. On the Mosaico (ESP32-S31) at 480×480, the one-thread decoders were effectively tied in decode (0.055 FPS apart), and two-thread FFmpeg led Kawakami h264_dec with a row worker. On the TriviaPOD (ESP32-S3) at 320×192, tuned one-thread FFmpeg decoded 29.629 FPS and scalar Kawakami h264_dec 14.243 FPS.

## Setup

Each group of rows uses one synthetic testsrc2 High bitstream on one board. Decode FPS and shown FPS are defined in [the method notes](../docs/method.md). Kawakami h264_dec is Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

## Results

### One stream per board

The groups are not a like-for-like ranking of the boards: each board decoded a different input size. Compare rows only within one board. Bold marks the highest decode FPS within a board where the rows are not tied.

| Board | Input | Decoder and thread configuration | Decode FPS | Native shown FPS |
| --- | --- | --- | ---: | ---: |
| Waveshare P4 | 480×320 testsrc2 High | Kawakami h264_dec, one decode caller plus a reconstruction row worker | **35.35** | Decode only |
| Waveshare P4 | 480×320 testsrc2 High | FFmpeg, one thread, stock `-O2` | 30.62 | Decode only |
| Mosaico (ESP32-S31) | 480×480 testsrc2 High | Kawakami h264_dec (scalar, one core), [CABAC](../docs/method.md#glossary) table cache | 8.377 | 6.349 |
| Mosaico (ESP32-S31) | 480×480 testsrc2 High | FFmpeg, one thread, `-O2` | 8.322 | 6.799 |
| TriviaPOD (ESP32-S3) | 320×192 testsrc2 High | Kawakami h264_dec (scalar, one core), `-O2` | 14.243 | Decode only |
| TriviaPOD (ESP32-S3) | 320×192 testsrc2 High | FFmpeg, one thread, stock `-O2` | 11.597 | Decode only |
| TriviaPOD (ESP32-S3) | 320×192 testsrc2 High | FFmpeg, one thread, `malloc+small-Os+pin0` (`z64`) | **29.629** | Decode only |

On ESP32-P4, the Kawakami h264_dec decode result includes a row worker on core 1. On ESP32-S31, the one-thread decoders were effectively tied in decode (0.055 FPS apart), while one-thread FFmpeg showed 0.450 more frames per second. On ESP32-S3, Kawakami h264_dec (scalar, one core) decoded more frames per second than stock single-thread FFmpeg. Tuning single-thread FFmpeg reversed the order.

### Two-thread FFmpeg and Kawakami h264_dec with a row worker on ESP32-S31

On the Mosaico, two-thread FFmpeg led Kawakami h264_dec with its core-1 reconstruction worker on both matched H.264 High fixtures. Both decoders used the same two-slot presenter and passed every frame CRC. Kawakami h264_dec used [PIE](../docs/method.md#glossary) for pack and unpack, with the vertical filter and bilinear in C.

| Fixture | Decoder | Decode FPS | Shown FPS |
| --- | --- | ---: | ---: |
| 480×480 testsrc2, native | FFmpeg, two threads | 20.812 | 9.152 |
| 480×480 testsrc2, native | Kawakami h264_dec, core-1 reconstruction worker | 12.483 | 6.106 |
| 300×300 Big Buck Bunny scaled to 480×480 | FFmpeg, two threads | 48.647 | 17.465 |
| 300×300 Big Buck Bunny scaled to 480×480 | Kawakami h264_dec, core-1 reconstruction worker | 31.514 | 12.271 |

The 8.377 FPS Kawakami h264_dec row of the first table used scalar kernels on one core. A different two-thread FFmpeg build with a serial presenter reached 14.290–14.295 decode and 11.494–11.495 shown FPS on the native testsrc2 fixture.

### Kawakami h264_dec on real video on ESP32-P4

On the 480×320 Big Buck Bunny High clip, the Kawakami h264_dec build with the CABAC residual routine in instruction RAM (IRAM) decoded at 37.450 FPS and showed 12.275 FPS with PPA conversion. On the same clip, a two-slot PPA presenter with one LCD window per frame decoded at 37.721 FPS and showed 25.369 FPS. The same log records 141 failures in 192 vertical-filter probe cases, and the corrected filter was timed only in serial playback on this clip (12.252 FPS, corrected two-slot rate unmeasured). The eight-row serial presenter of that comparison showed 13.446 FPS. All 90 frame CRCs matched.

On the captured 480×480 High stream (not redistributed), the build with every PIE kernel matched 40/90 reference frames. Switching only the vertical six-tap filter on signed 16-bit intermediates to portable C restored 90/90 with the row worker and the other PIE kernels enabled. Kept (correctness fix), one boot per arm. The corrected build decoded the captured High stream at 37.358 FPS and showed 10.187 FPS with serial PPA on the full 480×320 panel.

## Evidence

- [ESP32-P4 and ESP32-S3 board records](board.csv)
- [Mosaico Kawakami h264_dec runs](s31/h264-cache-slices.csv)
- [Mosaico one-thread FFmpeg runs and serial preset timings](s31/h264-decode-stages.csv)
- [Mosaico matched stage timings, row-worker and kernel controls](s31/h264-matched-decoders.md)
- [ESP32-P4 frame checks and presentation timings](p4/h264-real-video.md)
