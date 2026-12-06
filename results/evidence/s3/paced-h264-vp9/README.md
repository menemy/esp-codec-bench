# Paced H.264 High and VP9 playback on ESP32-S3: UART evidence

This folder holds the UART extracts for paced playback with audio on TriviaPOD (ESP32-S3) and its 466×466 RGB565 panel. It covers the H.264 High inputs from 240×240 to 360×360 and the VP9 inputs from 234×234 to 260×260. The largest H.264 input verified at 15 shown fps in this series is **360×360 High**, and the largest qualifying VP9 input is **256×256** (16.416667 and 16.483331 shown fps). The highest 360×360 rate is 20.179 shown fps across four boots: 4,843 frames shown of 4 × 1,440 scheduled, so the player stayed below the 24 fps source. The measurements are described in [Paced H.264 High playback with CABAC and decoder routines in IRAM](../../../s3/h264-paced-cabac-iram.md).

## Setup

- Each row records one boot on the 466×466 RGB565 display.
- The public Big Buck Bunny excerpt starts at 02:00 and contains 1,440 scheduled pictures at 24 fps plus 960,000 mono audio samples at 16 kHz.
- H.264 uses High profile at CRF 24 and a 12-frame GOP. VP9 uses CRF 33 and a 24-frame GOP.
- Shown fps is completed full-panel presentations × 1,000,000 / measured wall microseconds. Native drops count scheduled frames missing from presentation.
- All boots had zero audio underruns and passed the first 12 decoded-frame and panel CRC pairs. The firmware checks these 12 reference pictures before timed playback. The other frames of the 1,440 are not checked.
- The runs provide no independent decode-throughput or stage-duration measurement, so those CSV columns are empty.
- The tables list the designated measurement boots for each configuration. Other boots are omitted.
- The firmware field of the CSV is the ELF SHA-256, whose prefix appears in the UART. The clip hash identifies the encoded video packet stream from the fixture manifest.

In file names, `repeat-1` and `repeat-2` name two TriviaPOD boards of the same model (repeat 1 and repeat 2). A trailing `repeat1`, `repeat2`, `repeat3`, `soak1`, `boot-1`, `confirm`, `control` or `boot-431` is a boot label: it names one boot of that firmware image on one board. `boot-1`, `boot-2`, `repeat1` and `repeat2` are the first boots of a configuration. `confirm`, `soak` and numbered labels are later boots of the same image.

## H.264 High steps

Each row adds its change to the row above. Pooled rates divide total frames shown by total elapsed time. Frame counts for every boot are in the [per-boot table](../../../s3/h264-paced-cabac-iram.csv). The results page also lists five intermediate motion-compensation steps and the one-loop chroma scaling step, whose extracts are in this folder.

| Step | Input | Shown fps | Boots | UART extracts |
|---|---|---|---:|---|
| Eight reconstruction and luma deblocking routines in IRAM | 352×352 | 14.833327 and 14.833329 | 2 | [repeat1](h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) · [repeat2](h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
| CABAC macroblock decoder in IRAM | 352×352 | **17.666660** and 17.633327 | 2 | [boot-1](h264-352-cabac-iram-boot-1.log) · [boot-2](h264-352-cabac-iram-boot-2.log) |
| CABAC macroblock decoder in IRAM | 360×360 | 16.399996 averaged | 3 | [boot-1](h264-360-cabac-iram-boot-1.log) · [boot-2](h264-360-cabac-iram-boot-2.log) · [boot-3](h264-360-cabac-iram-boot-3.log) |
| CABAC macroblock decoder and both residual routines in IRAM | 360×360 | 16.866664 and 16.833328 | 2 completed | [boot-2](h264-360-cabac-residuals-iram-boot-2.log) · [boot-3](h264-360-cabac-residuals-iram-boot-3.log) |
| Macroblock deblocking in IRAM | 360×360 | 17.741660 pooled (17.749993 and 17.733327) | 2 | [boot-1](h264-360-deblocking-iram-boot-1.log) · [boot-2](h264-360-deblocking-iram-boot-2.log) |
| CABAC table in DRAM | 360×360 | 17.974993 pooled (17.949991 and 17.999995) | 2 | [boot-1](h264-360-cabac-table-dram-boot-1.log) · [boot-2](h264-360-cabac-table-dram-boot-2.log) |
| 8-bit macroblock reconstruction in IRAM | 360×360 | 18.108332 pooled over two boots, 18.133331 on the confirmation boot | 3 | [boot-1](h264-360-recon-mb8-iram-boot-1.log) · [boot-2](h264-360-recon-mb8-iram-boot-2.log) · [confirm](h264-360-recon-mb8-iram-confirm.log) |
| Direct whole-pixel chroma copy | 360×360 | 19.300000 pooled over two boots, 19.283333 on the confirmation boot | 3 | [boot-1](h264-360-uvcopy-boot-1.log) · [boot-2](h264-360-uvcopy-boot-2.log) · [confirm](h264-360-uvcopy-confirm.log) |
| Paired chroma scaling with the panel line scaler in IRAM | 360×360 | 19.733329, with 1,184 frames on all three boots | 3 | [boot-1](h264-360-scaleriram-boot-1.log) · [boot-2](h264-360-scaleriram-boot-2.log) · [confirm](h264-360-scaleriram-confirm.log) |
| Aligned eight-pixel chroma copy | 360×360 | 19.833329, with 1,190 frames on both boots | 2 | [boot-1](h264-360-aligned-chroma-copy-boot-1.log) · [boot-2](h264-360-aligned-chroma-copy-boot-2.log) |
| 16×16 luma intra predictors in IRAM | 360×360 | 19.866662, with 1,192 frames on each boot | 2 | [boot-1](h264-360-pred16luma-boot-1.log) · [boot-2](h264-360-pred16luma-boot-2.log) |
| Wide luma copy checked first | 360×360 | 19.899992, with 1,194 frames on each boot | 2 | [boot-1](h264-360-widefirst-boot-1.log) · [boot-2](h264-360-widefirst-boot-2.log) |
| The same image as the two-slot control | 360×360 | 19.883326 | 4 | [boot-1](h264-360-widefirst-boot-1.log) · [boot-2](h264-360-widefirst-boot-2.log) · [soak1](h264-360-widefirst-soak1.log) · [soak2](h264-360-widefirst-soak2.log) |
| Three frame slots | 360×360 | 19.912496 | 4 | [repeat1](h264-360-widefirst-slots3-repeat1.log) · [repeat2](h264-360-widefirst-slots3-repeat2.log) · [soak1](h264-360-widefirst-slots3-soak1.log) · [soak2](h264-360-widefirst-slots3-soak2.log) |
| Five frame slots | 360×360 | 19.970830 | 4 | [repeat1](h264-360-widefirst-slots5-repeat1.log) · [repeat2](h264-360-widefirst-slots5-repeat2.log) · [soak1](h264-360-widefirst-slots5-soak1.log) · [soak2](h264-360-widefirst-slots5-soak2.log) |
| Seven frame slots | 360×360 | 20.004162 | 4 | [repeat1](h264-360-widefirst-slots7-repeat1.log) · [repeat2](h264-360-widefirst-slots7-repeat2.log) · [soak1](h264-360-widefirst-slots7-soak1.log) · [soak2](h264-360-widefirst-slots7-soak2.log) |
| Shared CABAC decision routine in IRAM, separate refill in flash | 360×360 | 20.037496 | 4 | [repeat1](h264-360-widefirst-slots7-shared-cabac-iram-repeat1.log) · [repeat2](h264-360-widefirst-slots7-shared-cabac-iram-repeat2.log) · [boot-432](h264-360-widefirst-slots7-shared-cabac-iram-boot-432.log) · [boot-433](h264-360-widefirst-slots7-shared-cabac-iram-boot-433.log) |
| Explicit branch for the less probable symbol in the shared decision routine | 360×360 | **20.179**, with 4,843 frames shown of 4 × 1,440 scheduled | 4 | [repeat1](h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-repeat1.log) · [repeat2](h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-repeat2.log) · [boot-480](h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-boot-480.log) · [boot-481](h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-boot-481.log) |

The rates from the wide-copy row to the shared-decision row differ by a few frames per boot, and their boot ranges overlap. The results page gives the control boots for each step. The two five-slot soak boots (`soak1` and `soak2`) produced equal counters and elapsed time; the extracts differ in the boot-log timestamp of the first line, and the full transcripts are not archived.

## UART source by CSV row

Line numbers are lines of [`results/panel.csv`](../../../panel.csv) and [`results/tuning.csv`](../../../tuning.csv), counting the header as line 1. The CSV firmware field matches the ELF SHA-256 prefix printed in each UART extract. Each link points to the UART extract in this folder.

### Panel rows

| `panel.csv` line | Input | Configuration | Board | UART extract |
|---:|---|---|---|---|
| 52 | H.264 High 320×320 | Control | repeat 1 | [h264-320-gop-cache-rows-repeat-1-idrcontrol.log](h264-320-gop-cache-rows-repeat-1-idrcontrol.log) |
| 53 | H.264 High 320×320 | Control | repeat 2 | [h264-320-gop-cache-rows-repeat-2-idrcontrol.log](h264-320-gop-cache-rows-repeat-2-idrcontrol.log) |
| 54 | H.264 High 328×328 | Put16 + vertical six-tap | repeat 1 | [h264-328-put16-vtap-rows-repeat-1-repeat1.log](h264-328-put16-vtap-rows-repeat-1-repeat1.log) |
| 55 | H.264 High 328×328 | Put16 + vertical six-tap | repeat 1 | [h264-328-put16-vtap-rows-repeat-1-repeat2.log](h264-328-put16-vtap-rows-repeat-1-repeat2.log) |
| 56 | H.264 High 328×328 | Put16 + vertical six-tap | repeat 1 | [h264-328-put16-vtap-rows-repeat-1-repeat3.log](h264-328-put16-vtap-rows-repeat-1-repeat3.log) |
| 57 | H.264 High 336×336 | Put16 | repeat 1 | [h264-336-put16-once-rows-repeat-1.log](h264-336-put16-once-rows-repeat-1.log) |
| 58 | H.264 High 336×336 | Put16 + vertical six-tap | repeat 1 | [h264-336-put16-vtap-rows-repeat-1-repeat1.log](h264-336-put16-vtap-rows-repeat-1-repeat1.log) |
| 59 | H.264 High 336×336 | Put16 + vertical six-tap | repeat 1 | [h264-336-put16-vtap-rows-repeat-1-repeat2.log](h264-336-put16-vtap-rows-repeat-1-repeat2.log) |
| 60 | H.264 High 336×336 | Put16 + vertical six-tap + chroma motion compensation | repeat 1 | [h264-336-put16-vtap-chroma-rows-repeat-1-repeat1.log](h264-336-put16-vtap-chroma-rows-repeat-1-repeat1.log) |
| 61 | H.264 High 336×336 | Put16 + vertical six-tap + chroma motion compensation | repeat 1 | [h264-336-put16-vtap-chroma-rows-repeat-1-repeat2.log](h264-336-put16-vtap-chroma-rows-repeat-1-repeat2.log) |
| 62 | H.264 High 336×336 | Put16 + vertical six-tap + weak deblocking shortcut | repeat 1 | [h264-336-put16-vtap-weak-edge-rows-repeat-1-repeat1.log](h264-336-put16-vtap-weak-edge-rows-repeat-1-repeat1.log) |
| 63 | H.264 High 336×336 | Put16 + vertical six-tap + weak deblocking shortcut | repeat 1 | [h264-336-put16-vtap-weak-edge-rows-repeat-1-repeat2.log](h264-336-put16-vtap-weak-edge-rows-repeat-1-repeat2.log) |
| 64 | H.264 High 336×336 | Put16 + vertical six-tap + word-wide 4×4 reconstruction | repeat 1 | [h264-336-put16-vtap-recon4-rows-repeat-1-repeat1.log](h264-336-put16-vtap-recon4-rows-repeat-1-repeat1.log) |
| 65 | H.264 High 336×336 | Put16 + vertical six-tap + word-wide 4×4 reconstruction | repeat 1 | [h264-336-put16-vtap-recon4-rows-repeat-1-repeat2.log](h264-336-put16-vtap-recon4-rows-repeat-1-repeat2.log) |
| 66 | H.264 High 336×336 | Put16 + vertical six-tap + IRAM reconstruction and luma deblocking | repeat 1 | [h264-336-put16-vtap-recon-iram-rows-repeat-1-repeat1.log](h264-336-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) |
| 67 | H.264 High 336×336 | Put16 + vertical six-tap + IRAM reconstruction and luma deblocking | repeat 1 | [h264-336-put16-vtap-recon-iram-rows-repeat-1-repeat2.log](h264-336-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
| 68 | H.264 High 352×352 | Put16 | repeat 1 | [h264-352-put16-once-rows-repeat-1.log](h264-352-put16-once-rows-repeat-1.log) |
| 69 | H.264 High 352×352 | Put16 + vertical six-tap + IRAM reconstruction and luma deblocking | repeat 1 | [h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat1.log](h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) |
| 70 | H.264 High 352×352 | Put16 + vertical six-tap + IRAM reconstruction and luma deblocking | repeat 1 | [h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat2.log](h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
| 71 | H.264 High 360×360 | Control | repeat 1 | [h264-360-control-rows-repeat-1.log](h264-360-control-rows-repeat-1.log) |
| 72 | H.264 High 360×360 | Control | repeat 1 | [h264-360-control-rows-repeat-1-repeat1.log](h264-360-control-rows-repeat-1-repeat1.log) |
| 73 | H.264 High 360×360 | Control | repeat 2 | [h264-360-gop-cache-rows-repeat-2.log](h264-360-gop-cache-rows-repeat-2.log) |
| 74 | H.264 High 360×360 | Put16 | repeat 1 | [h264-360-put16-once-rows-repeat-1.log](h264-360-put16-once-rows-repeat-1.log) |
| 75 | H.264 High 360×360 | Put16 | repeat 1 | [h264-360-put16-once-rows-repeat-1-repeat1.log](h264-360-put16-once-rows-repeat-1-repeat1.log) |
| 76 | VP9 234×234 | Control | repeat 1 | [vp9-234-control-rows-repeat-1-repeat1.log](vp9-234-control-rows-repeat-1-repeat1.log) |
| 77 | VP9 234×234 | Control | repeat 1 | [vp9-234-control-rows-repeat-1-repeat2.log](vp9-234-control-rows-repeat-1-repeat2.log) |
| 78 | VP9 248×248 | Control | repeat 1 | [vp9-248-control-rows-repeat-1-repeat1.log](vp9-248-control-rows-repeat-1-repeat1.log) |
| 79 | VP9 248×248 | Control | repeat 1 | [vp9-248-control-rows-repeat-1-repeat2.log](vp9-248-control-rows-repeat-1-repeat2.log) |
| 80 | VP9 256×256 | Control | repeat 1 | [vp9-256-control-rows-repeat-1-repeat1.log](vp9-256-control-rows-repeat-1-repeat1.log) |
| 81 | VP9 256×256 | Control | repeat 1 | [vp9-256-control-rows-repeat-1-repeat2.log](vp9-256-control-rows-repeat-1-repeat2.log) |
| 82 | VP9 258×258 | Control | repeat 1 | [vp9-258-control-rows-repeat-1-repeat1.log](vp9-258-control-rows-repeat-1-repeat1.log) |
| 83 | VP9 258×258 | Control | repeat 1 | [vp9-258-control-rows-repeat-1-repeat2.log](vp9-258-control-rows-repeat-1-repeat2.log) |
| 84 | VP9 260×260 | Control | repeat 1 | [vp9-260-control-rows-repeat-1-repeat1.log](vp9-260-control-rows-repeat-1-repeat1.log) |
| 85 | VP9 260×260 | Control | repeat 1 | [vp9-260-control-rows-repeat-1-repeat2.log](vp9-260-control-rows-repeat-1-repeat2.log) |
| 86 | VP9 234×234 | VP9 uniform-edge loop filter | repeat 1 | [vp9-234-lpf-rows-repeat-1-repeat1.log](vp9-234-lpf-rows-repeat-1-repeat1.log) |
| 87 | VP9 234×234 | VP9 uniform-edge loop filter | repeat 1 | [vp9-234-lpf-rows-repeat-1-repeat2.log](vp9-234-lpf-rows-repeat-1-repeat2.log) |

"Put16" is the 16-pixel luma copy kernel and "vertical six-tap" is the vertical six-tap luma filter kernel. Lines 88 to 91 are covered by two short pages: [360×360 with reconstruction and luma deblocking in IRAM](h264-high-360x360-iram-playback.md) and [240×240 with the same configuration](h264-high-240x240-flash-controls.md).

### Tuning rows

The two tuning rows report instrumented H.264 High 360×360 runs on repeat 1. Cycles are the UART's PLAY PROFILE total across decoder send and receive calls. Frames are the paced run's decoded pictures. The CRC mismatch field of these rows is empty because the firmware checks 12 reference pictures before timed playback. The uninstrumented kernel comparisons are in the panel CSV.

| `tuning.csv` line | Profile | Board | UART extract |
|---:|---|---|---|
| 806 | Decoder region profile | repeat 1 | [h264-360-profile-repeat-1.log](h264-360-profile-repeat-1.log) |
| 807 | Decoder region and luma quarter-pixel profile | repeat 1 | [h264-360-qpel-profile-repeat-1.log](h264-360-qpel-profile-repeat-1.log) |
