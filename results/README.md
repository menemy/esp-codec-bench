# Results

Study pages, tables and raw captures. Quantities, checks and the comparison protocol are defined in [How the measurements are made](../docs/method.md). The per-board summaries are in [docs/boards](../docs/boards).

## Cross-board pages

- [Decode FPS on ESP32-S3, ESP32-S31 and ESP32-P4: fourteen codecs in sixteen codec/profile rows](codecs-by-board.md)
- [H.264 High decoder comparisons on ESP32-S3, ESP32-S31 and ESP32-P4](h264-high-decoder-comparisons.md)
- [H.264 High at native panel size](h264-high-at-native-panel-size.md)
- [HEVC and AV1 decode throughput on ESP32-S3, ESP32-S31 and ESP32-P4](hevc-and-av1-decode-throughput.md)
- [How to reproduce a row](how-to-reproduce-a-row.md)

## TriviaPOD (ESP32-S3)

Summary: [board sheet](../docs/boards/triviapod-esp32-s3.md).

- [Compiler optimization level for FFmpeg H.264 High decode on ESP32-S3](s3/ffmpeg-compiler-optimization.md)
- [CPU clock, PSRAM speed and XIP for FFmpeg H.264 High decode on ESP32-S3](s3/cpu-clocks-psram-speed-and-xip.md)
- [Decoder hot code in instruction RAM (IRAM) for esp_h264 Baseline on ESP32-S3](s3/decoder-iram-on-esph264-baseline.md)
- [Decoder kernels, compiler settings and display paths on ESP32-S3](s3/decoder-and-display-trials.md)
- [Fixed-size VP9 playback with AAC on ESP32-S3: source sizes, filters and SIMD kernels](s3/vp9-fixed-comparisons.md)
- [Full-pel copy and average fast path for FFmpeg H.264 High on ESP32-S3](s3/h264-full-pel-motion-compensation.md)
- [Instruction cache size for esp_h264 Baseline on ESP32-S3](s3/instruction-cache-on-esph264-baseline.md)
- [Instruction cache size for FFmpeg H.264 High on ESP32-S3](s3/instruction-cache-on-h264-high.md)
- [Kawakami h264_dec across ESP-IDF versions and compiler flags on ESP32-S3](s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md)
- [Motion JPEG and fixed-size VP9 playback on the 466×466 panel of ESP32-S3](s3/native-motion-jpeg-and-fixed-vp9-tiers.md)
- [Native 466×466 VP9 on the CO5300 panel of ESP32-S3: threads, SIMD and colour conversion](s3/native-vp9-with-the-co5300-panel.md)
- [Paced H.264 High playback on ESP32-S3: CABAC and decoder routines in IRAM, frame slots](s3/h264-paced-cabac-iram.md)
- [Reconstruction and deblocking in IRAM or flash for FFmpeg H.264 High on ESP32-S3](s3/h264-reconstruction-and-deblocking-in-iram.md)
- [Reference-window cache in internal RAM for FFmpeg H.264 High on ESP32-S3](s3/h264-reference-window-cache.md)
- [SIMD DC reconstruction in libvpx VP8 and VP9 on ESP32-S3](s3/libvpx-vp8-and-vp9-dc-reconstruction.md)
- [SIMD kernels for decode and display on ESP32-S3: summary](s3/simd-decode-and-display-measurements.md)

## Mosaico (ESP32-S31)

Summary: [board sheet](../docs/boards/mosaico-esp32-s31.md).

- [H.264 decode stages and the two-thread FFmpeg preset on Mosaico (ESP32-S31)](s31/h264-decode-stages.md)
- [H.264 High on Mosaico (ESP32-S31): FFmpeg and Kawakami h264_dec with one native presenter](s31/h264-matched-decoders.md)
- [H.264 on Mosaico (ESP32-S31): residual CABAC table cache and Baseline slice support](s31/residual-cabac-cache-and-baseline-slices.md)
- [Hardware JPEG to full-range RGB565 on Mosaico (ESP32-S31)](s31/hardware-jpeg-to-full-range-rgb565.md)
- [HEVC Main decode on Mosaico (ESP32-S31): CPU clock, PSRAM clock and XIP](s31/hevc-cpu-and-psram-clocks.md)
- [HEVC Main on Mosaico (ESP32-S31): wavefront threads and the 32-point PIE inverse transform](s31/hevc-workers-and-transform.md)
- [Paced VP9 playback with audio on Mosaico (ESP32-S31)](s31/vp9-paced-playback-with-audio.md)

The FFmpeg H.264 High tuning series on the native 480×480 panel, in the order the changes were applied. Steps without a page of their own are in the [tuning rows of the evidence index](evidence/s31/h264-high/README.md#tuning-rows):

1. [H.264 High on Mosaico (ESP32-S31): 64-byte alignment of eight-wide chroma prediction](s31/h264-chroma8-alignment.md)
2. [H.264 High on Mosaico (ESP32-S31): diagonal half-pixel chroma prediction](s31/h264-diagonal-half.md)
3. [H.264 High on Mosaico (ESP32-S31): macroblock reconstruction compiled at `-O3`](s31/h264-macroblock-o3.md)
4. [H.264 High on Mosaico (ESP32-S31): eight-wide chroma prediction compiled at `-O3`](s31/h264-chroma8-o3.md)
5. [H.264 High on Mosaico (ESP32-S31): reused column sums in diagonal chroma prediction](s31/h264-column-sum.md)
6. [H.264 High on Mosaico (ESP32-S31): 16-byte full-pixel luma row copies](s31/h264-fullpel-row-copy.md)
7. [H.264 High on Mosaico (ESP32-S31): two full-pixel luma rows per iteration](s31/h264-fullpel-row-pair.md)
8. [H.264 High on Mosaico (ESP32-S31): factored vertical luma filter](s31/h264-vertical-luma-filter.md)
9. [H.264 High on Mosaico (ESP32-S31): factored horizontal and vertical luma filters](s31/h264-combined-luma-filters.md)
10. [H.264 High on Mosaico (ESP32-S31): factored four-pixel horizontal luma filter](s31/h264-four-pixel-horizontal.md)
11. [H.264 High on Mosaico (ESP32-S31): factored four-pixel horizontal and vertical luma filters](s31/h264-four-pixel-filters.md)

## Waveshare ESP32-P4

Summary: [board sheet](../docs/boards/waveshare-esp32-p4.md).

- [AV1 with scalar and PIE kernels on ESP32-P4](p4/av1-300.md)
- [FFmpeg decode and native presentation of ten codecs on ESP32-P4](p4/ffmpeg-native.md)
- [H.264 decode, correctness and native presentation on ESP32-P4](p4/h264-real-video.md)
- [H.264 decoder tuning on ESP32-P4](p4/h264-decoder-tuning.md)
- [HEVC decode, colour conversion and LCD time on ESP32-P4](p4/hevc-stages.md)
- [PIE rounding mode in libvpx convolution, loop filter and inverse transforms on ESP32-P4](p4/libvpx-dsp.md)
- [Standalone firmware control on Waveshare P4](p4/firmware-control.md)
- [VP9 with one and two decoder threads on ESP32-P4, 300-frame stream](p4/vp9-300.md)
- [VP9 with one and two decoder threads on ESP32-P4, 45-frame stream](p4/vp9-real-video.md)

## ESP32-C3

Summary: [board sheet](../docs/boards/esp32-c3.md). Records by boot: [evidence/c3/mjpeg/boots.csv](evidence/c3/mjpeg/boots.csv).

## Tables

| Table | Content |
|---|---|
| [board.csv](board.csv) | Decode and display records for ESP32-S3, ESP32-S31 and ESP32-P4, one row per capture and clip. |
| [panel.csv](panel.csv) | Presentation records: Mosaico panel modes and the TriviaPOD paced player. |
| [tuning.csv](tuning.csv) | Per-clip CRC and cycle records behind the tuning studies. |
| [host.csv](host.csv) | Host reference checks of the fixtures. |
| [s3/ffmpeg-compiler.csv](s3/ffmpeg-compiler.csv) | FFmpeg H.264 on ESP32-S3 by compiler optimisation level. |
| [s3/kawakami-idf.csv](s3/kawakami-idf.csv) | Kawakami h264_dec on ESP32-S3 by ESP-IDF version and compiler flag. |
| [s3/vp9-idf.csv](s3/vp9-idf.csv) | libvpx VP9 on ESP32-S3 by ESP-IDF version and compiler flag. |
| [s3/h264-clocks.csv](s3/h264-clocks.csv) | H.264 High on ESP32-S3 by CPU and PSRAM clock. |
| [s3/h264-icache.csv](s3/h264-icache.csv) | H.264 High on ESP32-S3 by instruction cache size. |
| [s3/h264-paced-cabac-iram.csv](s3/h264-paced-cabac-iram.csv) | Paced H.264 High playback on ESP32-S3, one row per boot. |
| [s3/player.csv](s3/player.csv) | ESP32-S3 player settings and measurements by codec. |
| [s3/qspi-vp9-stages.csv](s3/qspi-vp9-stages.csv) | VP9 presentation stages on ESP32-S3 by panel clock and buffering. |
| [s3/vp9-panel-stages.csv](s3/vp9-panel-stages.csv) | VP9 stage timings on the ESP32-S3 panel. |
| [s3/fixed-vp9-exact-csc.csv](s3/fixed-vp9-exact-csc.csv) | Fixed-quality VP9 passes on ESP32-S3 with exact colour conversion. |
| [s31/decode.csv](s31/decode.csv) | Decode records for the Mosaico codec sweep. |
| [s31/h264-decode-stages.csv](s31/h264-decode-stages.csv) | Mosaico H.264 stage timings and core load. |
| [s31/h264-cache-slices.csv](s31/h264-cache-slices.csv) | Mosaico H.264 residual cache and Baseline slice trials. |
| [s31/hevc-clocks.csv](s31/hevc-clocks.csv) | HEVC on Mosaico by CPU and PSRAM clock. |
| [s31/vp9-playback.csv](s31/vp9-playback.csv) | Paced VP9 playback on Mosaico, one row per loop. |
| [p4/h264-tuning.csv](p4/h264-tuning.csv) | Kawakami h264_dec tuning arms on ESP32-P4 by profile. |
| [p4/captured-high-frame-crc.csv](p4/captured-high-frame-crc.csv) | Per-frame CRCs of the captured High stream before the vertical-filter fix. |

## Evidence and the worked example

`board.csv` has 270 rows: TriviaPOD (ESP32-S3) 101, Mosaico (ESP32-S31) 55 and Waveshare ESP32-P4 3.5 114. One row per capture and clip. `(capture, clip)` identifies a row; rows that share clip, build and output mode are repeated boots. It has no ESP32-C3 rows. The C3 table has eight rows in [evidence/c3/mjpeg/boots.csv](evidence/c3/mjpeg/boots.csv), one boot per decoder. The two boot records per decoder are byte-identical files.

In `board.csv` and the study tables, a `capture` path is relative to this directory. None of those cells is empty. `panel.csv` and `tuning.csv` have no capture column: their rows are traced through the study pages, and 28 panel rows and the three emulator rows of the tuning table have no archived capture. A study without a raw log says "raw log not archived" on its page, for example the ESP32-C3 prototype rows in [the tested-changes ledger](../docs/tested-changes.md). Eight rows of [s31/decode.csv](s31/decode.csv) point `capture` at a JSON board result, `evidence/s31/decode/receipt-01.json` through `receipt-06.json`, rather than a UART log. The other capture files are extracts: transport setup, unrelated diagnostics, host timestamps and build-time lines were removed, and internal labels were normalised. Numeric fields on measurement lines are unchanged. Comment headers, the stage labels `owner-high300` and `mosaico-checklist`, and file names were edited. In the per-study `boots.csv` files under `evidence/p4/`, `uart` is the sibling log name in that directory. The `evidence` cells of [s3/player.csv](s3/player.csv) are labels (`media packing report`, `60-second board playback report`, `pixel-count estimate from adaptive frames`, and timed-picture counts), not paths. `source_report` in that table is a path relative to this directory. `receipt-sha256.txt` lists the SHA-256 of every `capture`, `uart` and `source_report` path in the CSV files in this directory and one directory down, every file under `results/` linked from a page under `results/`, and every file under `evidence/`. The worked example names `bbb_480x320.h264.gz` in a table cell without a link, so that file is not in the list. The example test checks its decompressed payload against `result.json`.

The `firmware` column is the label of the flashed image, recorded with the capture. Labels tell builds apart and are not descriptions: a substring such as `-og`, `-o2`, `-o3` or `o2idf` is not a recorded compiler setting. Where a table has a `flag` column ([s3/ffmpeg-compiler.csv](s3/ffmpeg-compiler.csv), [s3/kawakami-idf.csv](s3/kawakami-idf.csv), [s3/vp9-idf.csv](s3/vp9-idf.csv)), that column is the compiler flag (`-O2`, `-O3`, `-Os`, `LTO`, `-O2 + LTO`).

The [worked example](examples/p4-bbb/README.md) is a worked archival result: the bitstream, manifest, resolved sdkconfig, UART capture, table row and a JSON file for one ESP32-P4 run. It lacks the firmware commit (`source_revision` is empty) and the dependency lock. The UART log uses the earlier `BENCH_BOOT` / `BENCH_PASS` record format, and the JSON file is not the receipt `scripts/records.py` writes.

## Columns

- The native-format decoder rate is recorded in `decode_fps`, in the older `fps` field of the board and Mosaico decode records, and by profile in the ESP32-P4 tuning table. The Mosaico JPEG comparison ends at RGB565 in memory instead: its native-format decode and panel rates were not measured. `decode_service_fps`: 1000 divided by the decode time per frame during paced playback, not an isolated decode pass ([fixed VP9 passes](s3/fixed-vp9-exact-csc.csv)).
- `native_shown_fps` is native shown FPS from [the method notes](../docs/method.md): the picture fills the panel, including a smaller picture scaled up to that panel. `shown_fps` is the same measurement for a centred, letterboxed or pillarboxed picture, and when the output geometry of an archived run is not recorded. Where a row has both columns and `panel_status` is `native`, `shown_fps` and `native_shown_fps` are the same number (190 rows in `panel.csv`, 13 in `board.csv`, and the worked example). A table can still record a full-panel rate under `shown_fps` alone: [evidence/p4/bbb-paired/boots.csv](evidence/p4/bbb-paired/boots.csv) does, for 480×320 playback that fills the panel. The standalone display pass of the firmware in this repository is paced: each frame is presented no earlier than its deadline at the clip's source frame rate, and the timed interval includes that wait, the wait after the last frame included. Its rate therefore stays at or below the source frame rate (up to tick rounding). A rate at the source frame rate shows that the presenter kept up, not how fast it can run. The `panel_status` values that occur are `native`, `centered`, `partial panel`, `partial panel (shown at source size)`, `decode only`, `decode only (panel extent unverified)`, `panel extent unverified`, `media metadata` and `estimate`. In `panel.csv`, `centered` (440 rows) keeps `shown_fps` and leaves `native_shown_fps` blank. Of its 190 `native` rows, 54 name a source smaller than the panel (14 Mosaico 320×320 rows and 40 TriviaPOD rows from 234×234 to 360×360) and leave `scale_ms` blank; the other 136 are Mosaico 480×480 and record `scale_ms` 0. In [s31/vp9-playback.csv](s31/vp9-playback.csv), `native` is the 60 rows whose `output_size` is `480x480` (the input is smaller on every one of them), and `partial panel` is an output that is not `480x480`, such as `480x270`. A blank numeric field means the measurement was not recorded; a `decode_failed` row leaves its rate and time cells blank. `NA` occurs only in `shown_fps` of `board.csv` (on its `decode only` rows).
- `decode_ms`, `csc_ms`, `scale_ms` and `lcd_wait_ms` are milliseconds per frame during panel replay. Zero `scale_ms` is a measured zero or an explicitly bypassed scale stage. It does not by itself mean the picture fills the panel: native shown FPS includes a smaller picture scaled up to the panel, and a centred, letterboxed or pillarboxed picture is shown FPS. `stage_execution` identifies the CPU or hardware block where recorded. Overlapping tasks and DMA can run concurrently. A reciprocal decode rate is a different measurement from the decode span during playback.
- `native_drops` counts scheduled pictures missing from the full-panel presentation. Empty means unknown. Zero requires completion evidence. For Mosaico VP9, the archived `dropped` counter includes predecode skips. The earlier PPA-backed 288×288 to 480×480 loops missed 323 pictures in all, including 227 predecode skips and 96 decoded pictures. The 256×256 to 480×480 loops completed every picture. Each loop used 60 seconds of audio. For the 256×256, 288×288, 320×192 and 384×216 full-panel players, `decode_fps` is the service rate from the decoder timer during playback and `display_ms` combines colour conversion, scaling and LCD presentation. For the captures with keys 80b, 80c, 81a and 81c, `native_shown_fps` uses `end_to_end_us` from first decode through last LCD completion, and `source_minute_shown_fps` uses the 60-second media duration. The PPA timer covers conversion and scaling together in `csc_scale_ms`. The capture with key 81a records the CPU fallback in separate `csc_ms` and `scale_ms` fields. Per-frame A/V extrema and maximum panel gap have separate columns from sampled A/V offsets. [Mosaico playback counters](s31/vp9-playback.csv)
- Where a single timer covers two stages, its scope has a separate column. Mosaico's `csc_scale_ms` is the RGB stripe fill with upscaling. `csc_ms` is populated only where colour conversion was timed separately: five rows of `board.csv` (two Mosaico 480×480 rows, two TriviaPOD 466×466 rows and the Waveshare P4 worked example), eight Mosaico 480×480 rows in `panel.csv` (`1-s31-h264-overlap` and `1-s31-h264-clock48`), and the study tables [s3/fixed-vp9-exact-csc.csv](s3/fixed-vp9-exact-csc.csv), [s3/vp9-panel-stages.csv](s3/vp9-panel-stages.csv), [s31/vp9-playback.csv](s31/vp9-playback.csv) (the 288×288 CPU-fallback rows), `examples/p4-bbb/result.csv`, `evidence/p4/presentation/serial-modes.csv` and `evidence/p4/presentation/corrected-serial-modes.csv`. Other native-input Mosaico runs in `panel.csv` leave `csc_ms` blank and record combined RGB fill time (including conversion, status overlay or copies) in `WINPASS.fill_us` in their linked capture (for example `run 90` in [the H.264 High evidence index](evidence/s31/h264-high/README.md)). `rgb_stage_ms` and `lcd_submit_ms` are separate staging and submission spans. The ESP32-P4 HEVC `panel_draw_ms` timer covers the draw operation. [Mosaico panel comparisons](panel.csv) · [Board captures](board.csv)
- In the ESP32-S3 VP9 profiles, `lcd_submit_wait_ms` spans LCD submission through completion. Each arm ran two 32-picture passes at 240 MHz. Divide the sum of its elapsed cycle counts by 240,000 and by 64 for milliseconds per picture. Worker spans include time preempted by the row decoder. The matched H.264 replay instead recorded CPU wait separately from DMA service, with one sample for every completed picture. [VP9 stage records](s3/vp9-panel-stages.csv) · [H.264 frame trace](evidence/s3/h264-panel-trace.log)
- `source_revision` and `elf_sha256` are blank in rows that predate those columns. See [what can be rebuilt](../docs/method.md#what-can-be-rebuilt-from-this-repository).
- `passes` is how many timed decode passes the row ran. `board.csv` and the worked example record 1, 8 or 20, and no row leaves the field blank.
- `kind` says which class of record the row is. The values are `board` (`board.csv`, `panel.csv`, the worked example, and the board rows of `tuning.csv`), `emulator` (the three guest rows of `tuning.csv`) and `host` (`host.csv`). No row in those tables leaves it blank.
- `platform` is the board model recorded on the row: `TriviaPOD (ESP32-S3)`, `Mosaico (ESP32-S31)` or `Waveshare ESP32-P4 3.5`. The column is in `board.csv`, `panel.csv` and the worked example, and every row there has a value.
- `backend` names the decoder implementation. The values in `board.csv`, the worked example, [s31/h264-decode-stages.csv](s31/h264-decode-stages.csv) and [s31/h264-cache-slices.csv](s31/h264-cache-slices.csv) are `dav1d`, `esp_h264-sw`, `ffmpeg`, `ffmpeg-mpeg2`, `kawakami-h264`, `libvpx`, `openh264`, `tab5-mpeg2` and `vdec`. Every row in those tables records one.
- `WINPASS` lines in the Mosaico H.264 High captures pool shown frames and elapsed time. `fill_us` on that line is the RGB fill time, which includes conversion, status overlay or copies. [Evidence index](evidence/s31/h264-high/README.md)

Host CRC results and emulator cycle counts use their own units. Physical decode and display rates come from the board captures.
