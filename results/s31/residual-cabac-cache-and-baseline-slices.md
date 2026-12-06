# H.264 on Mosaico (ESP32-S31): residual CABAC table cache and Baseline slice support

This benchmark includes Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

Kept. Enabling the residual [CABAC](../../docs/method.md#glossary) table cache in Kawakami h264_dec (scalar, one core) improved decode by 1.79–6.22% and full-panel presentation by 1.35–3.37% across four synthetic testsrc2 clips. Main at 320×320 crossed 15 shown FPS when scaled to 480×480. A separate check found that the esp_h264 software decoder on this board decodes single-slice Baseline and fails on a four-slice stream.

## Residual CABAC table cache in Kawakami h264_dec

### Setup

- Board and panel: Mosaico (ESP32-S31), full 480×480 output on a 40 MHz LCD clock.
- Decoder: Kawakami h264_dec, scalar, one core. The candidate enables the residual CABAC table cache. The control leaves it off.
- Fixtures: four synthetic testsrc2 clips, High and Main at 320×320 and 480×480. The 320×320 clips are scaled to 480×480.
- Boots: four boots in off/on/on/off order, which is ABBA (control, candidate, candidate, control). Each boot decoded 480/480 timed frames per clip, matched all 240 CRCs and completed four 60-frame display rounds per clip.
- Measurement: rates average two boots per setting. Decode FPS and native shown FPS are defined in the [method notes](../../docs/method.md).

### Results

| Fixture and Kawakami h264_dec configuration | Decode FPS, cache off → on | Native 480×480 shown FPS, off → on | Record |
| --- | ---: | ---: | --- |
| High 320×320 · scalar, one core | 18.742 → **19.373** | 11.732 → **11.959** | summary only, raw log not archived |
| High 480×480 · scalar, one core | 8.229 → **8.377** | 6.265 → **6.349** | summary only, raw log not archived |
| Main 480×480 · scalar, one core | 14.082 → **14.831** | 9.167 → **9.476** | summary only, raw log not archived |
| Main 320×320, one slice · scalar, one core | 27.805 → **29.534** | 14.756 → **15.220** | summary only, raw log not archived |

### Reading the result

The cache helped on all four clips, in decode and in shown FPS. The table gives the mean of two boots per setting, so it does not show the boot-to-boot spread. The per-boot CSV does (rows 93r): the two boots of each setting agree far more closely than the settings differ, so the gains are outside the spread.

Shown FPS gained less than decode on every clip. In the CSV the fill and LCD timings are nearly the same with the cache on and off, so only the decode part of each shown frame became shorter.

## Single-slice and four-slice Baseline on esp_h264

### Setup

- Decoder: Mosaico’s esp_h264 software decoder (tinyh264 core), revision `ad84ebc`.
- Fixtures: two 480×480 streams embedded in the board image, one with one slice per picture and one with four. Both used Constrained Baseline, CAVLC and one slice group. In the four-slice stream, every picture had slice starts at macroblocks 0, 240, 450 and 690.
- Host check: strict host FFmpeg decode matched 60/60 reference I420 CRCs for each of the two streams.

### Results

- One slice: the 480×480 stream decoded at 40.986 FPS and showed at 19.515 FPS on the native panel (summary only, raw log not archived). All 480 timed pictures decoded and all 60 board CRCs matched.
- Four slices: tinyh264 failed on its first IDR with macroblock error 220, a slice-data error and the wrapper failure corresponding to `H264BSD_ERROR` (summary only, raw log not archived). The board reached neither CRC verification nor timing for that stream.

### Reading the result

Use single-slice Baseline only with Mosaico’s esp_h264 software decoder. The four-slice stream is valid, because the host decoder reproduces its reference CRCs, so the failure is a limit of this decoder revision on the board and not a defect of the fixture. The result comes from one boot (rows 94r in the CSV; summary only, raw log not archived). The linked log (`h264-94r-host.log`) is a host check of the two streams, not a board log.

## Evidence

[Per-boot rates, panel stage timings and the slice comparison](h264-cache-slices.csv) · [Host fixture checks](../evidence/s31/h264-94r-host.log) · [Tested optimizations](../../docs/tested-changes.md)
