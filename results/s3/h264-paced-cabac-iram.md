# Paced H.264 High playback on ESP32-S3: CABAC and decoder routines in IRAM, frame slots

On TriviaPOD (ESP32-S3), changes to instruction RAM (IRAM) placement, copying, scaling and frame slots around FFmpeg 9.1 raised paced playback of a 360×360 H.264 High clip, scaled to the 466×466 panel with audio, from 13.733 shown fps (824 of 1,440 scheduled frames) to **20.179 shown fps** excluding start-up, pooled across four boots (4,843 frames shown, 4 × 1,440 scheduled; CRC checked on 12 of 1,440 frames per boot). The source runs at 24 fps, so the player did not keep up with it in any configuration: the final configuration still dropped 229 or 230 of 1,440 frames on each boot. At 352×352, placing the [CABAC](../../docs/method.md#glossary) macroblock decoder in IRAM raised the rate from 14.850 shown fps (891 of 1,440) to 17.667 and 17.633 (1,060 and 1,058 of 1,440). The [ledger](../../docs/tested-changes.md) records the steps through 16×16 luma intra prediction and the final less probable symbol (LPS) branch as Kept. Wide-copy dispatch, the three frame-slot changes and the shared CABAC decision stayed in the series. Their individual effects were Inconclusive.

## Setup

| Item | Value |
|---|---|
| Board | TriviaPOD (ESP32-S3), 466×466 CO5300 panel ([board notes](../../docs/boards/triviapod-esp32-s3.md)) |
| Decoder | FFmpeg 9.1, H.264 High |
| Fixture | 60-second Big Buck Bunny excerpt at 24 source fps: 1,440 scheduled frames and 960,000 audio samples. One encode at 352×352 and one at 360×360. |
| Presentation | Video scaled to the full 466×466 RGB565 panel, paced by audio |
| Caches | 32 KiB instruction cache and 64 KiB data cache, stated for the 352×352 comparison and the first 360×360 comparison |
| Starting point | Eight reconstruction and luma deblocking routines already in IRAM, in control and candidate alike |
| Boots | One boot plays the clip once. Each step compares a candidate with the configuration of the step before it. The number of boots and their order differ by step and are given in each section. |

Shown fps is frames shown divided by the timed playback interval, excluding start-up. A pooled rate divides the total frames shown by the total elapsed time of the boots it covers. [Definitions](../../docs/method.md)

**CRC coverage is 12 of 1,440 frames per boot.** Before timed playback the firmware checks the first 12 decoded frames and their panel output against reference CRCs. The other frames of the clip are not checked. All 80 boots in the [per-boot table](h264-paced-cabac-iram.csv) passed these 12 pairs, played 960,000 audio samples with zero underruns, and matched two kernel self-tests against their scalar references (a 192-case 16-pixel copy probe and a 144-case vertical-filter probe).

Boot labels such as `boot-1`, `repeat1`, `soak1`, `confirm`, `control` and `boot-431` come from the evidence file names. They name separate boots of one firmware image on the same board. `boot-1`, `boot-2`, `repeat1` and `repeat2` are the first boots of a configuration. `confirm`, `soak` and numbered labels are later boots of the same image, taken as a confirmation or as the control of the next step. Four boots in the order control, candidate, candidate, control are called ABBA below.

## Summary of the steps

Each row compares one change with the configuration above it. Rates exclude start-up. Frame counts are frames shown of 1,440 scheduled, with CRCs checked on the first 12 frames per boot. Except for the first row, all rows use the 360×360 clip.

| Step | Control, frames per boot | Candidate, frames per boot | Pooled shown fps, control → candidate | Change | Verdict |
|---|---:|---:|---:|---:|---|
| [CABAC macroblock decoder in IRAM, 352×352](#352352-input) | 891 | 1,060 · 1,058 | 14.850 → 17.667 and 17.633 (per boot) | +18.86% | Kept (one flash-control boot and two candidate boots) |
| [CABAC macroblock decoder in IRAM](#360-pixel-square-input) | 824 | 985 · 982 · 985 | 13.733 → 16.400 | +19.42% | Kept (one flash-control boot and three candidate boots) |
| [CABAC residual routines in IRAM](#360-pixel-square-input) | 985 · 982 · 985 | 1,012 · 1,010 | 16.400 → 16.850 | +2.74% | Kept |
| [Macroblock deblocking in IRAM](#macroblock-deblocking-in-iram) | 1,012 · 1,010 | 1,065 · 1,064 | 16.850 → 17.742 | +5.29% | Kept |
| [CABAC lookup table in DRAM](#cabac-lookup-table-in-dram) | 1,065 · 1,064 | 1,077 · 1,080 | 17.742 → 17.975 | +1.32% | Kept |
| [8-bit macroblock reconstruction in IRAM](#8-bit-macroblock-reconstruction-in-iram) | 1,077 · 1,080 | 1,085 · 1,088 | 17.975 → 18.108 | +0.74% | Kept |
| [Motion compensation and chroma prediction, six changes](#motion-compensation-and-chroma-prediction) | 1,085 · 1,088 | 1,158 · 1,158 | 18.108 → 19.300 | +6.58% | Kept |
| [Chroma scaling in one loop and line scaler in IRAM](#panel-scaling-in-iram) | 1,158 · 1,158 | 1,184 · 1,184 | 19.300 → 19.733 | +2.25% | Kept |
| [Aligned eight-pixel chroma copy](#aligned-eight-pixel-chroma-copy) | 1,184 · 1,184 | 1,190 · 1,190 | 19.733 → 19.833 | +0.51% | Kept |
| [16×16 luma intra prediction in IRAM](#16x16-luma-intra-prediction-in-iram) | 1,190 · 1,190 | 1,192 · 1,192 | 19.833 → 19.867 | +0.17% | Kept |
| [Wide-copy dispatch first](#wide-copy-dispatch-first) | 1,192 · 1,192 | 1,194 · 1,194 | 19.867 → 19.900 | +0.17% | Inconclusive |
| [Three frame slots](#three-frame-slots) | 1,194 · 1,194 · 1,194 · 1,190 | 1,197 · 1,193 · 1,194 · 1,195 | 19.883 → 19.912 | +0.15% | Inconclusive |
| [Five frame slots](#five-frame-slots) | 1,193 · 1,197 | 1,199 · 1,199 | 19.917 → 19.983 | +0.33% | Inconclusive |
| [Seven frame slots](#seven-frame-slots) | 1,197 · 1,198 | 1,199 · 1,200 | 19.958 → 19.992 | +0.17% | Inconclusive |
| [Shared CABAC decision in IRAM](#shared-cabac-decision-in-iram) | 1,200 · 1,203 | 1,200 · 1,205 | 20.025 → 20.042 | +0.08% | Inconclusive |
| [Explicit CABAC LPS branch](#explicit-cabac-lps-branch) | 1,196 · 1,200 | 1,211 · 1,211 | 19.967 → 20.183 (matched two-boot subset) | +1.09% | Kept |

The steps through the 16×16 luma predictors were Kept. The next five changes stayed in the series and were Inconclusive. For example, the wide-copy image showed 1,194, 1,194, 1,194 and 1,190 frames across four boots. The shared CABAC image showed 1,196 to 1,205 frames across six boots. The explicit LPS branch was Kept. Its four boots showed 1,210 to 1,211 frames.

## 352×352 input

Placing the FFmpeg 9.1 CABAC macroblock decoder (`ff_h264_decode_mb_cabac`) in instruction RAM raised paced playback from 14.850 shown fps (891 of 1,440 frames) with the routine in flash to **17.667** and 17.633 shown fps (1,060 and 1,058 of 1,440) on two boots. Pooled across the two IRAM boots, throughput rose 18.86%. Kept. This comparison used one flash-control boot and two candidate boots. Two additional boots of the flash image confirmed the gain exceeded its spread. [First additional boot](../evidence/s3/paced-h264-vp9/h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) · [Second](../evidence/s3/paced-h264-vp9/h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat2.log)

| CABAC macroblock decoder | Boot | Shown fps | Shown / scheduled | Dropped | Wall time (s) | UART extract |
|---|---|---:|---:|---:|---:|---|
| Flash | `control` | 14.849994 | 891 / 1,440 | 549 | 60.000024 | [Counters](../evidence/s3/paced-h264-vp9/h264-352-cabac-iram-control.log) |
| IRAM | `boot-1` | **17.666660** | 1,060 / 1,440 | 380 | 60.000021 | [Counters](../evidence/s3/paced-h264-vp9/h264-352-cabac-iram-boot-1.log) |
| IRAM | `boot-2` | 17.633327 | 1,058 / 1,440 | 382 | 60.000020 | [Counters](../evidence/s3/paced-h264-vp9/h264-352-cabac-iram-boot-2.log) |

The candidate linked `ff_h264_decode_mb_cabac` at `0x4037c078`. The UART extracts retain the firmware hash prefix and the playback counters. [Per-boot data and full firmware and fixture hashes](h264-paced-cabac-iram.csv)

## 360-pixel square input

With the CABAC macroblock decoder and its DC and non-DC residual routines in IRAM, the 360×360 clip reached **16.850 shown fps** pooled across two boots (1,012 and 1,010 of 1,440 frames). This was 2.74% faster than macroblock-only placement (16.400 fps across three boots) and 22.69% faster than the flash control (13.733 fps, 824 of 1,440 frames on one boot). Both placements were Kept. The macroblock comparison used one flash-control boot and three candidate boots. Two additional boots of the flash image reproduced the control frame count. [First additional boot](../evidence/s3/paced-h264-vp9/h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) · [Second](../evidence/s3/paced-h264-vp9/h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat2.log)

| CABAC code in IRAM | Boot | Shown fps | Shown / scheduled | Dropped | Wall time (s) | UART extract |
|---|---|---:|---:|---:|---:|---|
| None (control) | `control` | 13.733329 | 824 / 1,440 | 616 | 60.000021 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-iram-control.log) |
| Macroblock only | `boot-1` | 16.416663 | 985 / 1,440 | 455 | 60.000013 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-iram-boot-1.log) |
| Macroblock only | `boot-2` | 16.366663 | 982 / 1,440 | 458 | 60.000014 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-iram-boot-2.log) |
| Macroblock only | `boot-3` | 16.416663 | 985 / 1,440 | 455 | 60.000014 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-iram-boot-3.log) |
| Macroblock and residuals | `boot-2` | **16.866664** | 1,012 / 1,440 | 428 | 60.000010 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-residuals-iram-boot-2.log) |
| Macroblock and residuals | `boot-3` | 16.833328 | 1,010 / 1,440 | 430 | 60.000019 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-residuals-iram-boot-3.log) |

All six boots used the same fixture, full-panel scaling, paced audio, caches, and eight reconstruction and deblocking routines in IRAM. The first capture with both residual routines in IRAM lost its serial connection before the final counters, so boots 2 and 3 supply the two complete measurements. [Per-boot counters and hashes](h264-paced-cabac-iram.csv)

### Macroblock deblocking in IRAM

Placing `ff_h264_filter_mb` in IRAM alongside the CABAC routines raised the pooled rate from 16.850 to **17.742 shown fps** (+5.29%): 1,065 and 1,064 of 1,440 frames, against 1,012 and 1,010 on the control. The function linked at `0x4038012c`. Free internal memory at playback start fell from 74,583 to 65,367 bytes. The largest free block was 31,744 bytes in both configurations. Verdict: Kept.

| Boot | Shown fps | Shown / scheduled | Dropped | Wall time (s) | UART extract |
|---|---:|---:|---:|---:|---|
| `boot-1` | 17.749993 | 1,065 / 1,440 | 375 | 60.000022 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-deblocking-iram-boot-1.log) |
| `boot-2` | 17.733327 | 1,064 / 1,440 | 376 | 60.000023 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-deblocking-iram-boot-2.log) |

[Per-boot data and firmware hashes](h264-paced-cabac-iram.csv)

### CABAC lookup table in DRAM

With CABAC and macroblock deblocking code in IRAM, moving the 1,343-byte `ff_h264_cabac_tables` lookup table to internal DRAM raised the two-boot pooled rate from 17.742 to **17.975 shown fps** (+1.32%): 1,077 and 1,080 of 1,440 frames, against 1,065 and 1,064. Both configurations used the same video, SDK configuration and full-panel presentation. The table linked at `0x3fca07d6`. Free internal memory at playback start fell from 65,367 to 64,023 bytes. The largest free block measured 31,744 bytes on each boot. Verdict: Kept.

| Boot | Shown fps | Shown / scheduled | Dropped | Wall time (s) | UART extract |
|---|---:|---:|---:|---:|---|
| `boot-1` | 17.949991 | 1,077 / 1,440 | 363 | 60.000029 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-table-dram-boot-1.log) |
| `boot-2` | 17.999995 | 1,080 / 1,440 | 360 | 60.000017 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-table-dram-boot-2.log) |

[Per-boot data and firmware hashes](h264-paced-cabac-iram.csv)

### 8-bit macroblock reconstruction in IRAM

Moving `hl_decode_mb_simple_8` to IRAM raised two-boot pooled throughput from 17.975 to **18.108 shown fps** (+0.74%). Both images kept CABAC and deblocking code in IRAM and the CABAC lookup table in DRAM. The reconstruction routine linked at `0x4037b64c`.

| Image and boot | Frames shown / scheduled | Shown fps | Wall time (s) | UART extract |
|---|---:|---:|---:|---|
| Control, `control` | 1,079 / 1,440 | 17.983328 | 60.000018 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-cabac-table-dram-control.log) |
| Reconstruction in IRAM, `boot-1` | 1,085 / 1,440 | 18.083332 | 60.000003 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-recon-mb8-iram-boot-1.log) |
| Reconstruction in IRAM, `boot-2` | 1,088 / 1,440 | 18.133332 | 60.000003 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-recon-mb8-iram-boot-2.log) |
| Reconstruction in IRAM, `confirm` | 1,088 / 1,440 | 18.133331 | 60.000007 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-recon-mb8-iram-confirm.log) |

The pooled rates use the first two boots of each image. The control showed 1,077 and 1,080 frames on those boots and 1,079 on the matched control boot in the table. The three candidate boots showed 1,085, 1,088 and 1,088: each is above every control boot. Verdict: Kept. [Per-boot data and firmware hashes](h264-paced-cabac-iram.csv)

### Motion compensation and chroma prediction

Six cumulative changes raised two-boot throughput (using boots 1 and 2, recorded as `repeat1` and `repeat2` in the CSV) from 18.108 to **19.300 shown fps** (+6.58%), from 1,085 and 1,088 to 1,158 and 1,158 of 1,440 frames. Each row adds one change to the image of the row above. The last change copies eight bytes per row when chroma motion has no fractional component.

| Change | Frames shown of 1,440, boot 1 | Frames shown of 1,440, boot 2 | Pooled shown fps, boots 1 and 2 | Frames shown of 1,440, confirmation boot |
|---|---:|---:|---:|---:|
| 4:2:0 motion compensation in IRAM | [1,102](../evidence/s3/paced-h264-vp9/h264-360-mc420-boot-1.log) | [1,103](../evidence/s3/paced-h264-vp9/h264-360-mc420-boot-2.log) | 18.375 | [1,103](../evidence/s3/paced-h264-vp9/h264-360-mc420-confirm.log) |
| 8-pixel chroma interpolation in IRAM | [1,127](../evidence/s3/paced-h264-vp9/h264-360-uv8-boot-1.log) | [1,125](../evidence/s3/paced-h264-vp9/h264-360-uv8-boot-2.log) | 18.767 | [1,127](../evidence/s3/paced-h264-vp9/h264-360-uv8-confirm.log) |
| Chroma deblocking in IRAM | [1,135](../evidence/s3/paced-h264-vp9/h264-360-uvlf-boot-1.log) | [1,133](../evidence/s3/paced-h264-vp9/h264-360-uvlf-boot-2.log) | 18.900 | [1,135](../evidence/s3/paced-h264-vp9/h264-360-uvlf-confirm.log) |
| 4-pixel chroma interpolation in IRAM | [1,142](../evidence/s3/paced-h264-vp9/h264-360-uv4-boot-1.log) | [1,143](../evidence/s3/paced-h264-vp9/h264-360-uv4-boot-2.log) | 19.042 | [1,136](../evidence/s3/paced-h264-vp9/h264-360-uv4-confirm.log) |
| Four inverse-transform wrappers in IRAM | [1,149](../evidence/s3/paced-h264-vp9/h264-360-idctbatch-boot-1.log) | [1,150](../evidence/s3/paced-h264-vp9/h264-360-idctbatch-boot-2.log) | 19.158 | [1,150](../evidence/s3/paced-h264-vp9/h264-360-idctbatch-confirm.log) |
| Direct copy for whole-pixel 8-wide chroma prediction | [1,158](../evidence/s3/paced-h264-vp9/h264-360-uvcopy-boot-1.log) | [1,158](../evidence/s3/paced-h264-vp9/h264-360-uvcopy-boot-2.log) | 19.300 | [1,157](../evidence/s3/paced-h264-vp9/h264-360-uvcopy-confirm.log) |

The table covers 18 boots. In every row, boots 1 and 2 showed more frames than any boot of the row above. One confirmation boot is weaker: with 4-pixel chroma interpolation in IRAM it showed 1,136 frames, against 1,142 and 1,143 on boots 1 and 2 of the same image and 1,135 on the highest-count boot of the row above. Across all three boots of each step, chroma deblocking (`uvlf`, 3,403 frames in 180.000072 s) averaged 18.906 shown fps (spread 0.176%), and 4-pixel chroma interpolation (`uv4`, 3,421 frames in 180.000050 s) averaged 19.006 shown fps (spread 0.614%); the +0.529% gain falls inside the 0.614% candidate arm spread, so 4-pixel chroma interpolation is Inconclusive when all boots are counted. Counting all three control boots (3,261 frames in 180.000013 s, 18.117 shown fps, spread 0.276%) and all four final-image boots (4,627 frames in 240.000019 s, 19.279 shown fps, spread 0.346%), the cumulative endpoint rose 6.42%, exceeding both spreads. Verdict: Kept. [Per-boot counters, firmware and fixture hashes](h264-paced-cabac-iram.csv)

### Panel scaling in IRAM

Using boots 1 and 2 (`repeat1` and `repeat2` in the CSV) of each image, scaling both chroma planes in one loop and moving the line scaler into IRAM raised two-boot throughput from 19.300 to **19.733 shown fps** (+2.25%). All three boots of the final image showed 1,184 of 1,440 frames. The fixture, the 466×466 RGB565 output, the decoder and the paced audio match the control.

| Cumulative panel change | Frames shown of 1,440, boot 1 | Frames shown of 1,440, boot 2 | Pooled shown fps, boots 1 and 2 | Frames shown of 1,440, confirmation boot |
|---|---:|---:|---:|---:|
| Scale U and V in one loop | [1,159](../evidence/s3/paced-h264-vp9/h264-360-uvrows-boot-1.log) | [1,165](../evidence/s3/paced-h264-vp9/h264-360-uvrows-boot-2.log) | 19.367 | [1,162](../evidence/s3/paced-h264-vp9/h264-360-uvrows-confirm.log) |
| Move `scale565_line` into IRAM at `0x4037b688` | [1,184](../evidence/s3/paced-h264-vp9/h264-360-scaleriram-boot-1.log) | [1,184](../evidence/s3/paced-h264-vp9/h264-360-scaleriram-boot-2.log) | **19.733** | [1,184](../evidence/s3/paced-h264-vp9/h264-360-scaleriram-confirm.log) |

The one-loop chroma scaling is the weaker half of this step. Its three boots showed 1,159, 1,165 and 1,162 frames, and the control showed 1,158 on both of its first boots. Its confirmation boot showed eight more frames than a control boot taken next to it ([1,154](../evidence/s3/paced-h264-vp9/h264-360-uvcopy-adjacent-control.log)). Counting all four control boots (`uvcopy`, 4,627 frames in 240.000019 s, 19.279 shown fps, spread 0.346%) and all three one-loop boots (`uvrows`, 3,486 frames in 179.999997 s, 19.367 shown fps, spread 0.516%), the +0.454% gain falls inside the 0.516% candidate arm spread, so one-loop chroma scaling is Inconclusive when all boots are counted. The scaler in IRAM is clear: both of its first boots showed 22 more frames than the one-loop confirmation boot, and across all three boots (`scaleriram`, 3,552 frames in 180.000034 s, 19.733 shown fps, spread 0.000%) the cumulative endpoint rose 2.36% over the four-boot control, exceeding the 0.346% control spread. The table and the adjacent control cover seven boots. Verdict: Kept. [Per-boot counters and hashes](h264-paced-cabac-iram.csv)

### Aligned eight-pixel chroma copy

An alignment check in `put_h264_chroma_mc8_8_c` raised two-boot throughput from 19.733 to **19.833 shown fps** (+0.51%): 1,190 of 1,440 frames on both boots, against 1,184 on all three control boots. For whole-pixel chroma prediction, the routine tells the compiler when the source, destination and stride are all four-byte aligned. Other alignments use the existing eight-byte row copy. The fixture, SDK configuration and panel scaler match the control.

| Boot | Frames shown / scheduled | Wall time (s) | Shown fps | UART extract |
|---|---:|---:|---:|---|
| `boot-1` | 1,190 / 1,440 | 60.000016 | 19.833328 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-aligned-chroma-copy-boot-1.log) |
| `boot-2` | 1,190 / 1,440 | 60.000008 | 19.833331 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-aligned-chroma-copy-boot-2.log) |

Each boot showed six more frames than the [matched control boot](../evidence/s3/paced-h264-vp9/h264-360-scaleriram-confirm.log). Verdict: Kept. [Per-boot counters and hashes](h264-paced-cabac-iram.csv)

### 16x16 luma intra prediction in IRAM

Moving six 8-bit luma prediction routines for 16×16 blocks into IRAM showed a two-boot pooled rate of **19.867 shown fps** (1,192 of 1,440 frames on both boots) against 19.833 (1,190) on the control (+0.17%). The routines handle vertical, horizontal, DC, left DC, top DC and plane prediction. The encoded fixture and SDK configuration match the control (evidence key `pred16luma`, build 131; control `aligned-chroma-copy`, build 126).

| Configuration and boot | Frames shown / scheduled | Wall time (s) | Shown fps | UART extract |
|---|---:|---:|---:|---|
| Control, `confirm` | 1,190 / 1,440 | 60.000017 | 19.833328 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-aligned-chroma-copy-confirm.log) |
| Luma predictors in IRAM, `boot-1` | 1,192 / 1,440 | 60.000021 | 19.866660 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-pred16luma-boot-1.log) |
| Luma predictors in IRAM, `boot-2` | 1,192 / 1,440 | 60.000005 | 19.866665 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-pred16luma-boot-2.log) |

All three control boots showed 1,190 frames. The first two predictor boots showed 1,192 each, and the confirmation boot showed 1,193. The difference between means exceeded the spread of either image. The 16×16 predictors were Kept and stayed in the series. [Per-boot counters and hashes](h264-paced-cabac-iram.csv)

### Wide-copy dispatch first

Checking 16-byte alignment first when dispatching eligible 16-pixel luma copies in PSRAM showed a two-boot pooled rate of **19.900 shown fps** against 19.867 on the control (+0.17%), with the same encoded fixture and SDK configuration (evidence key `widefirst`, build 156). Both boots showed 1,194 of 1,440 frames, against 1,192 on boots 1 and 2 of the control and 1,193 on its confirmation boot.

| Configuration and boot | Frames shown / scheduled | Wall time (s) | Shown fps | UART extract |
|---|---:|---:|---:|---|
| Control, `confirm` | 1,193 / 1,440 | 60.000030 | 19.883323 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-pred16luma-confirm.log) |
| Wide copy checked first, `boot-1` | 1,194 / 1,440 | 60.000024 | 19.899992 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-widefirst-boot-1.log) |
| Wide copy checked first, `boot-2` | 1,194 / 1,440 | 60.000026 | 19.899991 | [Counters](../evidence/s3/paced-h264-vp9/h264-360-widefirst-boot-2.log) |

The candidate is one or two frames above the control boots. This is within the boot-to-boot spread: two further boots of the same candidate image showed 1,194 and 1,190 frames (see [Three frame slots](#three-frame-slots)), and 1,190 is below every control boot. Mean lag was 164 and 165 ms, with a peak of 354 ms on both boots. Verdict: Inconclusive (stayed in the series). [Per-boot counters and hashes](h264-paced-cabac-iram.csv)

## Three frame slots

Setting `PLAY_FRAME_SLOTS=3` in place of two on the wide-copy-first firmware showed 4,779 frames across four boots at **19.912 shown fps**, against 4,772 frames at 19.883 with two slots (+0.15%). Each count is out of 4 × 1,440 scheduled frames. The frame-slot count sizes both the presentation queue and its reusable frame pool (evidence key `widefirst-slots3`, build 231).

The first pair of boots averaged 19.917 fps with three slots and 19.900 with two. The second pair (`soak1`, `soak2`) averaged 19.908 and 19.867 fps, with the two-slot control running first and last.

| Frame slots | Boot | Frames shown / scheduled | Elapsed seconds | Shown fps and UART extract |
|---:|---|---:|---:|---:|
| 2 | `boot-1` | 1,194 / 1,440 | 60.000024 | [19.899992](../evidence/s3/paced-h264-vp9/h264-360-widefirst-boot-1.log) |
| 2 | `boot-2` | 1,194 / 1,440 | 60.000026 | [19.899991](../evidence/s3/paced-h264-vp9/h264-360-widefirst-boot-2.log) |
| 2 | `soak1` | 1,194 / 1,440 | 60.000019 | [19.899994](../evidence/s3/paced-h264-vp9/h264-360-widefirst-soak1.log) |
| 2 | `soak2` | 1,190 / 1,440 | 60.000021 | [19.833326](../evidence/s3/paced-h264-vp9/h264-360-widefirst-soak2.log) |
| 3 | `repeat1` | 1,197 / 1,440 | 60.000011 | [19.949996](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-repeat1.log) |
| 3 | `repeat2` | 1,193 / 1,440 | 60.000007 | [19.883331](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-repeat2.log) |
| 3 | `soak1` | 1,194 / 1,440 | 60.000012 | [19.899996](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-soak1.log) |
| 3 | `soak2` | 1,195 / 1,440 | 60.000018 | [19.916661](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-soak2.log) |

The individual boot counts overlap: 1,190 to 1,194 with two slots, 1,193 to 1,197 with three. The difference between the totals is within the boot-to-boot spread. With three slots the last displayed frame was index 1,432 on all four boots, versus 1,435 with two slots, a difference of 125 ms at 24 fps. The three-slot maximum lag was 344 ms on every boot. Verdict: Inconclusive (stayed in the series).

## Five frame slots

Raising `PLAY_FRAME_SLOTS` from 3 to 5 showed 4,793 frames across four boots at **19.971 shown fps** (4 × 1,440 scheduled; evidence key `widefirst-slots5`, build 235). In the matched ABBA comparison, five slots showed 1,199 of 1,440 frames on both boots (19.983 fps pooled). The three-slot control ran first and last and showed 1,193 and 1,197 (19.917 fps pooled). Five slots showed eight more frames across that pair (+0.33%).

| Frame slots | Boot | Frames shown / scheduled | Elapsed seconds | Shown fps and UART extract |
|---:|---|---:|---:|---:|
| 3 | `repeat3` | 1,193 / 1,440 | 60.000016 | [19.883328](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-repeat3.log) |
| 3 | `soak3` | 1,197 / 1,440 | 60.000012 | [19.949996](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots3-soak3.log) |
| 5 | `repeat1` | 1,196 / 1,440 | 60.000007 | [19.933331](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-repeat1.log) |
| 5 | `repeat2` | 1,199 / 1,440 | 60.000001 | [19.983333](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-repeat2.log) |
| 5 | `soak1` | 1,199 / 1,440 | 60.000019 | [19.983327](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-soak1.log) |
| 5 | `soak2` | 1,199 / 1,440 | 60.000019 | [19.983327](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-soak2.log) |

In the ABBA comparison both five-slot boots (1,199) were above both control boots (1,193 and 1,197). Counting all boots, the ranges overlap: one five-slot boot showed 1,196 frames and two three-slot boots showed 1,197. Five slots reached frame index 1,435 on all four boots. Maximum lag was 374 ms on both five-slot boots of the ABBA comparison, compared with 344 and 364 ms for the controls. The two five-slot soak boots (`soak1` and `soak2`) produced equal counters and elapsed time; the extracts differ in the boot-log timestamp of the first line, and the full transcripts are not archived. Verdict: Inconclusive (stayed in the series).

## Seven frame slots

Raising `PLAY_FRAME_SLOTS` from 5 to 7 showed 4,801 frames across four boots at **20.004 shown fps** (4 × 1,440 scheduled; evidence key `widefirst-slots7`, build 241). In the matched ABBA comparison, seven slots showed 1,199 and 1,200 of 1,440 frames (19.992 fps pooled). The five-slot control ran first and last and showed 1,197 and 1,198 (19.958 fps pooled). Seven slots showed four more frames over that pair (+0.17%).

| Frame slots | Boot | Frames shown / scheduled | Elapsed seconds | Shown fps and UART extract |
|---:|---|---:|---:|---:|
| 5 | `repeat3` | 1,197 / 1,440 | 60.000007 | [19.949998](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-repeat3.log) |
| 5 | `soak3` | 1,198 / 1,440 | 60.000027 | [19.966658](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots5-soak3.log) |
| 7 | `repeat1` | 1,202 / 1,440 | 60.000005 | [20.033332](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-repeat1.log) |
| 7 | `repeat2` | 1,200 / 1,440 | 60.000022 | [19.999993](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-repeat2.log) |
| 7 | `soak1` | 1,199 / 1,440 | 60.000003 | [19.983332](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-soak1.log) |
| 7 | `soak2` | 1,200 / 1,440 | 60.000030 | [19.999990](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-soak2.log) |

In the ABBA comparison the seven-slot boots showed 1,199 and 1,200 frames and the controls 1,197 and 1,198. Over all boots the ranges overlap: three five-slot boots showed 1,199 frames, the same as one seven-slot boot. The difference is within the boot-to-boot spread. Peak lag ranged from 364 to 374 ms for both configurations in the ABBA comparison. Verdict: Inconclusive (stayed in the series).

## Shared CABAC decision in IRAM

Routing both CABAC decision paths through one 118-byte `get_cabac_noinline` routine in instruction RAM showed **4,809 frames in 240.000049 seconds (20.037 shown fps)** across four boots, out of 4 × 1,440 scheduled (evidence key `widefirst-slots7-shared-cabac-iram`, build 277). The control, with two decision routines in flash, showed 4,801 frames at 20.004 fps on its first four boots. The 62-byte `refill2` remains a separate call in flash. Both images use seven frame slots and the same 360×360 High fixture.

In the matched ABBA comparison the control ran first and last. The candidate showed 2,405 frames at 20.042 fps against the control's 2,403 at 20.025 fps, a two-frame difference (+0.08%).

| CABAC decision | Boot, in capture order | Frames shown / scheduled | Elapsed seconds | Shown fps and UART extract |
|---|---|---:|---:|---:|
| Shared routine in IRAM | `repeat1` | 1,203 / 1,440 | 60.000007 | [20.049998](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-repeat1.log) |
| Shared routine in IRAM | `repeat2` | 1,201 / 1,440 | 60.000005 | [20.016665](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-repeat2.log) |
| Two routines in flash (control) | `boot-431` | 1,200 / 1,440 | 60.000005 | [19.999998](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-boot-431.log) |
| Shared routine in IRAM | `boot-432` | 1,200 / 1,440 | 60.000004 | [19.999999](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-boot-432.log) |
| Shared routine in IRAM | `boot-433` | 1,205 / 1,440 | 60.000033 | [20.083322](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-boot-433.log) |
| Two routines in flash (control) | `boot-434` | 1,203 / 1,440 | 60.000004 | [20.049999](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-boot-434.log) |

The two-frame difference over two boots is within the boot-to-boot spread. The candidate's ABBA boots showed 1,200 and 1,205 frames and the control's 1,200 and 1,203, so the ranges overlap. Peak lag was 354 ms on both candidate boots of the ABBA comparison and 374 ms on both controls. Verdict: Inconclusive (stayed in the series).

## Explicit CABAC LPS branch

An explicit branch for the less probable symbol (LPS) in the shared decision routine showed **4,843 frames in 240.000068 seconds (20.179 shown fps)** across four boots, out of 4 × 1,440 scheduled (evidence key `widefirst-slots7-shared-cabac-iram-lps-branch`, build 287). This is the highest rate on this page and 34 frames above the control's first four boots. It is still below the 24 fps source: each boot dropped 229 or 230 of 1,440 frames.

The shared decision routine shrank from 118 to 107 bytes at the same instruction-RAM address. Control and candidate use identical instructions for the separate 62-byte flash refill, seven frame slots and the same 360×360 High fixture. In the matched ABBA comparison the candidate showed 2,422 frames in 120.000036 seconds (20.183 fps). The control ran first and last and showed 2,396 frames in 120.000027 seconds (19.967 fps). The gain was 26 frames (+1.09%).

| CABAC decision routine | Boot, in capture order | Frames shown / scheduled | Dropped | Elapsed seconds | Shown fps and UART extract |
|---|---|---:|---:|---:|---:|
| Explicit LPS branch | `repeat1` | 1,210 / 1,440 | 230 | 60.000012 | [20.166663](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-repeat1.log) |
| Explicit LPS branch | `repeat2` | 1,211 / 1,440 | 229 | 60.000020 | [20.183327](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-repeat2.log) |
| Shared routine (control) | `boot-479` | 1,196 / 1,440 | 244 | 60.000022 | [19.933326](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-boot-479.log) |
| Explicit LPS branch | `boot-480` | 1,211 / 1,440 | 229 | 60.000021 | [20.183326](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-boot-480.log) |
| Explicit LPS branch | `boot-481` | 1,211 / 1,440 | 229 | 60.000015 | [20.183328](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-lps-branch-boot-481.log) |
| Shared routine (control) | `boot-482` | 1,200 / 1,440 | 240 | 60.000005 | [19.999998](../evidence/s3/paced-h264-vp9/h264-360-widefirst-slots7-shared-cabac-iram-boot-482.log) |

The boots agree: the four candidate boots showed 1,210 to 1,211 frames, and the six control boots on this page showed 1,196 to 1,205. Peak lag in the ABBA comparison was 374 ms for the candidate and 354 ms for the control. Verdict: Kept.

## Evidence

- [Per-boot counters, firmware and fixture hashes for all 80 boots](h264-paced-cabac-iram.csv)
- [UART extracts and the other paced H.264 and VP9 rows](../evidence/s3/paced-h264-vp9/README.md)
- [Verdicts for each step](../../docs/tested-changes.md#triviapod-esp32-s3)
