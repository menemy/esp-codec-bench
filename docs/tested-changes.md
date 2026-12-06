# Tested changes

The ledger records tuning comparisons and their controls on each board, decoder and input. The ledger is not a complete inventory of controlled comparisons. Controlled comparisons without a ledger row are on the study pages for [FFmpeg at `-O2` and `-O3` on the Waveshare P4](../results/p4/ffmpeg-native.md) (the codecs other than Motion JPEG), [AV1 with scalar and PIE kernels](../results/p4/av1-300.md) and [VP9 with one and two decoder threads on the 300-frame stream](../results/p4/vp9-300.md). See the [measurement definitions](method.md), [glossary](method.md#glossary) and the [recipes](recipes.md).

For each arm, use one rate per boot of the same image, clip and configuration. The boot-to-boot spread is (maximum − minimum) / mean of those rates, expressed as a percentage. With repeated boots in both arms, compare the percentage difference between their means, relative to the control, with the larger arm spread. If the magnitude of the difference exceeds that spread, a faster candidate with exact output on the checked frames is **Kept** and a slower candidate is **Rejected**. Otherwise the rate difference is **Inconclusive**.

For comparisons without repeated boots in both arms, state which case applies: one boot per arm, both arms in one boot, or one pooled rate per arm without per-boot values. If only one arm was repeated, give both boot counts. The threshold is five times the largest spread for that metric recorded on that board. ESP32-C3 borrows the largest decode spread recorded on the other boards, giving it a threshold of 11.246%. At or above the threshold, the direction of the change determines the rate verdict, but its magnitude has no boot-to-boot error bar. Below the threshold, the verdict is **Inconclusive**. Timed passes and playback loops within a boot cannot establish replication. If their spread covers the difference, the verdict is **Inconclusive**.

Wrong output, failed sync, dropped frames or a stated cost that outweighed a gain can also make a change **Rejected**. An **Inconclusive** row says if the change stayed in later builds. **Kept (correctness fix)** means a change repaired wrong output and stayed in later builds regardless of rate. The row reports the rate cost and does not count it as a speed gain. **Informational** means a measurement with no control arm.

## One-boot and pooled-rate thresholds

| Board | Metric | Largest boot-to-boot spread | Five-times threshold | Source study and lines for the lowest and highest boots |
|---|---|---:|---:|---|
| ESP32-C3 | Decode FPS | not recorded | 11.246% | No repeated boots are archived: the two receipts per decoder are byte-identical. The borrowed decode threshold comes from Mosaico HEVC |
| TriviaPOD ESP32-S3 | Decode FPS | 0.369% | 1.845% | libvpx VP9 compiler comparison, `-O2` control, [13](../results/s3/vp9-idf.csv#L13) and [10](../results/s3/vp9-idf.csv#L10) |
| TriviaPOD ESP32-S3 | Shown FPS | 0.749% | 3.747% | Paced H.264, shared CABAC, [78](../results/s3/h264-paced-cabac-iram.csv#L78) and [74](../results/s3/h264-paced-cabac-iram.csv#L74) |
| Mosaico ESP32-S31 | Decode FPS | 2.249% | 11.246% | HEVC WPP, one-thread control, [4](../results/evidence/s31/presentation/hevc-wpp.log#L4) and [19](../results/evidence/s31/presentation/hevc-wpp.log#L19) |
| Mosaico ESP32-S31 | Shown FPS | 0.113% | 0.563% | H.264 full-pel row copy, original control, [run192 arm1, line 62](../results/evidence/s31/h264-high/fullpel-row-copy/run192-arm1-run152.log#L62) and [run194 arm2, line 62](../results/evidence/s31/h264-high/fullpel-row-copy/run194-arm2-run152.log#L62) |
| Waveshare ESP32-P4 | Decode FPS | 0.078% | 0.388% | AV1, scalar control, [2](../results/evidence/p4/av1-300/boots.csv#L2) and [3](../results/evidence/p4/av1-300/boots.csv#L3) |
| Waveshare ESP32-P4 | Shown FPS | 0.267% | 1.334% | AV1, scalar control, [3](../results/evidence/p4/av1-300/boots.csv#L3) and [2](../results/evidence/p4/av1-300/boots.csv#L2) |

Thresholds use unrounded spreads. Decode FPS uses the isolated decode pass. Decoder service time during playback is a separate measurement. ESP32-C3 has no panel measurement.

The S3 DC reconstruction results give a second scalar timing without per-boot image identifiers for the pair. Those rates describe the comparison but cannot establish a same-image spread. [DC reconstruction measurements](../results/s3/decoder-and-display-trials.md#decoder-kernels-on-repeat-2)

Mosaico tuning series reuse short firmware labels. The spread calculation uses matched images within a series or checks the ELF hash across series. The Mosaico row-copy captures name the board model and do not say which of the two boards ran them. Each boot rate pools both timed presentation passes. The P4 decoder sweep labels two runs of one image without identifying separate boots, so only the explicitly booted comparisons set its threshold. [Mosaico boot table](../results/s31/h264-fullpel-row-copy.md#results) · [P4 sweep records](../results/board.csv#L63)

## ESP32-C3

### MJPEG · esp_new_jpeg 1.0.2

The integrated whole-frame build reached **75.937 fps at 160×160** and **36.050 fps at 240×240**. TJpgDec reached 53.093 and 26.680 fps on the same clips. Each decoder timed 960 frames per size and verified 48 frame CRCs. Its two archived receipts are byte-identical and count as one boot. [Board receipts](../results/evidence/c3/mjpeg/boots.csv)

These prototype trials changed one setting at a time on the 160 MHz ESP32-C3. The 16-row UYVY strip control ran once and each candidate ran twice. The raw logs for these trials are not archived. [Prototype results](boards/esp32-c3.md#tuning-that-mattered)

| Setting | 160×160 decode FPS | 240×240 decode FPS | Verdict | Evidence |
|---|---:|---:|---|---|
| Control · strips, UYVY, adapter `-O2` | 75.453 | 35.840 | Informational · a single strip-control run. Minimum free internal heap at 240×240 was 182,592 bytes. | summary only, raw log not archived |
| Whole-frame UYVY | 75.698 | **35.980** | Inconclusive · stayed in the series. One strip-control run and two candidate runs, and the difference is below the one-boot threshold. The rates were 0.245 and 0.140 FPS higher, at a cost of 107,520 additional bytes of internal heap at 240×240. | summary only, raw log not archived |
| Four decoder functions in IRAM | **75.700** | 35.816 | Inconclusive · disposition unrecorded. One strip-control run and two candidate runs. The direction depended on size. Highest 160×160 rate, 0.002 FPS above whole-frame, but slower than strips at 240×240. The Huffman decoder, 8×8 IDCT, 4:2:0 block loop and UYVY conversion ran from IRAM. | summary only, raw log not archived |
| Compile the adapter with `-O3` | 75.453 | 35.840 | Inconclusive · disposition unrecorded. One strip-control run and two candidate runs. Both rates tied the strip control. The vendor library is precompiled, so the flag affected only the adapter. | summary only, raw log not archived |
| RGB888 strips converted to I420 | 45.766 | 21.161 | Rejected · one strip-control run and two candidate runs. RGB888 was slower at both sizes. Peak error against the original I420 reference rose to 13 and 17, exceeding the limit of 8. | summary only, raw log not archived |

Whole-frame and strip UYVY produced identical I420 CRCs. Compared sample by sample with independent FFmpeg output, their peak error was 2 at both sizes and their worst frame mean absolute errors were 0.4103 and 0.3896. RGB888 passed its own RGB round-trip check with a peak error of 3 at both sizes. These error figures come from the same prototype trials (raw log not archived).

## TriviaPOD (ESP32-S3)

### AV1 · dav1d

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Compile with `-Os` in place of `-O2`, 320×192 | +7.55% decode (4.777 → 5.138 FPS) | Kept | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -0.12% decode (4.792 → 4.787 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot. The scalar rate varied more between measurements than the difference between kernels. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use ESP-IDF 6.0.3 in place of 6.1.1 at `-O2`, 320×192 | -1.24% decode (4.777 → 4.718 FPS) | Rejected | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Enable link-time optimization at `-O2`, 320×192 | -1.45% decode (4.777 → 4.708 FPS) | Rejected | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Compile with `-O3` in place of `-O2`, 320×192 | -6.70% decode (4.777 → 4.457 FPS) | Rejected | [Measurements](../results/s3/decoder-and-display-trials.md) |

### H.264 Baseline · esp_h264

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Double instruction cache to 32 KiB, native 466×466 | +31.26% shown (4.452 → 5.843 FPS) | Kept · centered 320×192 also gained 36.71% | [Measurements](../results/s3/instruction-cache-on-esph264-baseline.md) |
| Place decoder hot code in IRAM with a 32 KiB instruction cache, native 466×466 | +5.07% shown (5.843 → 6.140 FPS) | Kept · centered 320×192 lost 0.48% shown | [Measurements](../results/s3/decoder-iram-on-esph264-baseline.md) |

### H.264 High · FFmpeg

| Tested change | Effect against control (paced rates exclude start-up, CRCs sampled on 12 of 1,440 frames per boot) | Verdict | Evidence |
|---|---:|---|---|
| Use ESP32-S3 vector instructions (EE SIMD) for colour conversion in the serial 466×466 limited-range presenter | +58.01% native shown (4.649 → 7.346 FPS) | Kept · both arms in one boot, repeated on a second boot. Each boot timed two passes per presenter. The gain exceeded either presenter’s boot-to-boot spread. | [Measurements](../results/s3/decoder-and-display-trials.md) · [Boot records](../results/evidence/s3/presentation/h264-native-pipeline.log#L8) |
| Double instruction cache to 32 KiB, 320×192 centered | +49.14% shown (8.520 → 12.707 FPS) | Kept · decode also gained 81.03% | [Measurements](../results/s3/instruction-cache-on-h264-high.md) |
| Overlap EE conversion and decode across two cores, 466×466 limited range | +45.33% native shown (7.346 → 10.676 FPS) | Kept · both arms in one boot, repeated on a second boot. Each boot timed two passes per presenter. The gain exceeded either presenter’s boot-to-boot spread. | [Measurements](../results/s3/decoder-and-display-trials.md) · [Boot records](../results/evidence/s3/presentation/h264-native-pipeline.log#L8) |
| Place the CABAC macroblock decoder in IRAM, 360×360 High scaled to 466×466 with paced audio | +19.42% shown (13.733 → 16.400 FPS pooled, start-up excluded) | Kept · the comparison used one flash-control boot and three candidate boots. Two other boots of the flash image reproduced its frame count. The gain exceeded the spread of either image. CRCs covered the first 12 of 1,440 frames per boot. | [Measurements](../results/s3/h264-paced-cabac-iram.md#360-pixel-square-input) · [Additional control boots](../results/evidence/s3/paced-h264-vp9/h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) · [Repeat](../results/evidence/s3/paced-h264-vp9/h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
| Place the CABAC macroblock decoder in IRAM, 352×352 High scaled to 466×466 with paced audio | +18.86% shown (14.850 → **17.650** FPS pooled, start-up excluded) | Kept · the comparison used one flash-control boot and two candidate boots. Two other boots of the flash image confirm that the gain exceeded the spread of either image. CRCs covered the first 12 of 1,440 frames per boot. | [Measurements](../results/s3/h264-paced-cabac-iram.md) · [Additional control boots](../results/evidence/s3/paced-h264-vp9/h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) · [Repeat](../results/evidence/s3/paced-h264-vp9/h264-352-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
| Execute instructions and read-only data from PSRAM, 320×192 | +7.39% decode (29.994 → 32.210 FPS) | Kept · one boot per arm. The decode gain clears the TriviaPOD threshold. The largest free PSRAM block fell by 0.75 MiB. | [Measurements](../results/s3/cpu-clocks-psram-speed-and-xip.md) |
| Compile with `-Os` in place of `-O2`, 320×192 | +3.18% decode (29.051 → 29.976 FPS) | Kept · also saved 226,192 app bytes | [Measurements](../results/s3/ffmpeg-compiler-optimization.md) |
| Move the DC and non-DC residual routines into IRAM alongside the CABAC macroblock decoder, paced 360×360 High | +2.74% shown (16.400 → 16.850 FPS pooled) | Kept · the control varied by three frames across three boots and the candidate by two across two boots. The mean gain exceeded both spreads. | [Measurements](../results/s3/h264-paced-cabac-iram.md#360-pixel-square-input) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L6) |
| Move `ff_h264_filter_mb` into IRAM alongside the CABAC routines, paced 360×360 High | +5.29% shown (16.850 → 17.742 FPS pooled) | Kept · both deblocking boots showed more frames than either residual-only boot. The mean gain exceeded either arm’s spread. | [Measurements](../results/s3/h264-paced-cabac-iram.md#macroblock-deblocking-in-iram) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L9) |
| Move the CABAC lookup table to internal DRAM with macroblock deblocking in IRAM, paced 360×360 High | +1.32% shown (17.742 → 17.975 FPS pooled) | Kept · the two deblocking boots differed by one frame. The table-placement boots varied by three. The mean gain exceeded both spreads. | [Measurements](../results/s3/h264-paced-cabac-iram.md#cabac-lookup-table-in-dram) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L11) |
| Move 8-bit macroblock reconstruction to IRAM, paced 360×360 High | +0.74% shown (17.975 → 18.108 FPS pooled) | Kept · the control and reconstruction boots each spanned three frames. The mean gain exceeded both spreads, including the confirmation boots. | [Measurements](../results/s3/h264-paced-cabac-iram.md#8-bit-macroblock-reconstruction-in-iram) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L13) |
| Add motion-compensation, chroma and inverse-transform placements, then a direct copy for whole-pixel chroma, paced 360×360 High | +6.58% shown (18.108 → 19.300 FPS pooled) | Kept · the endpoint gain over the reconstruction boots exceeded the spread of either image. The endpoints are two-boot means. With all boots counted, the 4-pixel chroma interpolation step gain is inside the arm spread. | [Six measured steps](../results/s3/h264-paced-cabac-iram.md#motion-compensation-and-chroma-prediction) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L16) |
| Scale both chroma planes in one loop and move the panel line scaler into IRAM, paced 360×360 High | +2.25% shown (19.300 → 19.733 FPS pooled) | Kept · the three scaler boots showed the same frame count. The mean gain exceeded the spread across the direct-copy control boots, including the adjacent control. The endpoints are two-boot means. With all boots counted, the one-loop chroma scaling step gain is inside the arm spread. | [Measurements](../results/s3/h264-paced-cabac-iram.md#panel-scaling-in-iram) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L34) |
| Use a four-byte alignment check for eight-pixel chroma copies, paced 360×360 High | +0.51% shown (19.733 → 19.833 FPS pooled) | Kept · the scaler boots all showed the same frame count, as did the aligned-copy boots. Each candidate boot showed six more frames. | [Measurements](../results/s3/h264-paced-cabac-iram.md#aligned-eight-pixel-chroma-copy) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L41) |
| Move six 16×16 luma intra predictors into IRAM, paced 360×360 High | +0.17% shown (19.833 → 19.867 FPS pooled) | Kept · all three control boots showed 1,190 frames. The predictor boots showed 1,192, 1,192 and 1,193. The mean gain exceeded either image’s spread. The predictors stayed in the series. | [Measurements](../results/s3/h264-paced-cabac-iram.md#16x16-luma-intra-prediction-in-iram) · [Boot records](../results/s3/h264-paced-cabac-iram.csv#L44) |
| Check 16-byte alignment first in the full-pixel luma copy, paced 360×360 High | +0.17% shown (19.867 → 19.900 FPS pooled) | Inconclusive · stayed in the series. The per-boot frame-count ranges overlapped on further boots. | [Measurements](../results/s3/h264-paced-cabac-iram.md#wide-copy-dispatch-first) |
| Three presentation frame slots, paced 360×360 High | +0.15% shown (19.883 → 19.912 FPS pooled across four boots each) | Inconclusive · stayed in the series. The four-boot frame counts overlapped. | [Measurements](../results/s3/h264-paced-cabac-iram.md#three-frame-slots) |
| Five presentation frame slots, paced 360×360 High | +0.33% shown (19.917 → 19.983 FPS, two boots per arm, control booted first and last) | Inconclusive · stayed in the series. Across all boots, the frame-count ranges overlapped. | [Measurements](../results/s3/h264-paced-cabac-iram.md#five-frame-slots) |
| Seven presentation frame slots, paced 360×360 High | +0.17% shown (19.958 → 19.992 FPS, two boots per arm, control booted first and last) | Inconclusive · stayed in the series. Across all boots, the frame-count ranges overlapped. | [Measurements](../results/s3/h264-paced-cabac-iram.md#seven-frame-slots) |
| Share the CABAC decision routine in IRAM, with a separate refill in flash, paced 360×360 High | +0.08% shown (20.025 → 20.042 FPS, two boots per arm, control booted first and last) | Inconclusive · stayed in the series. The two-frame gain was within the spread of the paired boots. | [Measurements](../results/s3/h264-paced-cabac-iram.md#shared-cabac-decision-in-iram) |
| Branch on the less probable symbol in the shared CABAC decision routine, paced 360×360 High | +1.09% shown (19.967 → 20.183 FPS in the matched subset, two boots per arm, control first and last) | Kept · **20.179 shown FPS** pooled over all four candidate boots, excluding start-up. Each boot dropped 229 or 230 of 1,440 frames. CRCs covered the first 12 frames of each boot. | [Measurements](../results/s3/h264-paced-cabac-iram.md#explicit-cabac-lps-branch) |
| Use SIMD DC-add at 240 MHz CPU and 80 MHz PSRAM, 320×192 | +1.28% decode (29.579 → 29.958 FPS) | Inconclusive · one boot per arm. The decode gain is below the TriviaPOD threshold. SIMD DC-add stayed in the series for the clock sweep. | [Measurements](../results/s3/cpu-clocks-psram-speed-and-xip.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | +0.52% decode (11.501 → 11.561 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot. The change in the scalar rate between measurements exceeded the SIMD gain. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use full-pel copy/average at native 466×466 | +0.21% shown (5.363 → 5.374 FPS) | Inconclusive · removed. The 0.011 FPS gain was within the 0.012 FPS control spread. | [Measurements](../results/s3/h264-full-pel-motion-compensation.md) |
| Cache the reference window in internal RAM, native 466×466 | +0.02% shown (5.357 → 5.358 FPS) | Rejected · decode slowed at both sizes and the image grew | [Measurements](../results/s3/h264-reference-window-cache.md) |
| Use ESP-IDF 6.0.3 in place of 6.1.1 at `-O2`, 320×192 | -0.11% decode (29.035 → 29.003 FPS) | Inconclusive · disposition unrecorded. The difference equalled the spread between the two control boots. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Move reconstruction and deblocking from IRAM to flash, native 466×466 | -0.48% shown (5.363 → 5.337 FPS) | Rejected · freed 15 KiB of contiguous internal RAM | [Measurements](../results/s3/h264-reconstruction-and-deblocking-in-iram.md) |
| Halve PSRAM speed to 40 MHz, 320×192 | -11.37% decode (29.994 → 26.585 FPS) | Rejected · one boot per arm. The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/cpu-clocks-psram-speed-and-xip.md) |
| Compile with `-O3` in place of `-O2`, 320×192 | -11.56% decode (29.019 → 25.663 FPS) | Rejected | [Measurements](../results/s3/ffmpeg-compiler-optimization.md) |
| Enable link-time optimization at `-O2`, 320×192 | -26.55% decode (29.035 → 21.327 FPS) | Rejected | [Measurements](../results/s3/ffmpeg-compiler-optimization.md) |
| Lower CPU from 240 to 160 MHz with PSRAM at 80 MHz, 320×192 | -28.04% decode (29.990 → 21.582 FPS) | Rejected · both arms in one boot. The decode loss clears the TriviaPOD threshold. The firmware switched frequency and returned to the control clock. | [Measurements](../results/s3/cpu-clocks-psram-speed-and-xip.md) |
| Lower CPU from 240 to 80 MHz with PSRAM at 80 MHz, 320×192 | -61.04% decode (29.990 → 11.684 FPS) | Rejected · both arms in one boot. The decode loss clears the TriviaPOD threshold. The firmware switched frequency and returned to the control clock. | [Measurements](../results/s3/cpu-clocks-psram-speed-and-xip.md) |

### H.264 High · Kawakami h264_dec

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD reference packing and unpacking, one core, 320×192 | +2.59% decode (14.492 → 14.868 FPS) | Kept · one boot per arm (one pooled rate reported for each setting). The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Enable codec LTO at `-O2`, 320×192 | -3.21% decode (14.887 → 14.409 FPS) | Rejected | [Measurements](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |
| Use ESP-IDF 6.0.3 in place of 6.1.1 at `-O2`, 320×192 | -5.99% decode (14.887 → 13.996 FPS) | Rejected | [Measurements](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |
| Compile with `-Os` in place of `-O2`, 320×192 | -8.45% decode (14.887 → 13.629 FPS) | Rejected · smallest image when flash capacity takes priority | [Measurements](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |
| Compile with `-O3` in place of `-O2`, 320×192 | -32.94% decode (14.887 → 9.983 FPS) | Rejected | [Measurements](../results/s3/kawakami-h264-decoder-across-esp-idf-versions-and-compiler-flags.md) |

### MPEG-1 · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD 8-column IDCT on the 320×192 fixture | +16.07% decode (76.970 → 89.337 FPS) | Kept · both arms in one boot (four timed passes per setting). The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -1.14% decode (76.914 → 76.037 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot (four timed passes per setting). The decode loss is below the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### MPEG-2 · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD 8-column IDCT on the 320×192 fixture | +17.63% decode (70.799 → 83.282 FPS) | Kept · both arms in one boot, four timed passes per setting. The comparison also ran on the other TriviaPOD board. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -5.21% decode (71.182 → 67.471 FPS) | Rejected · both arms in one boot (four timed passes per setting). The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### MPEG-4 · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD 8-column IDCT on the 320×192 fixture | +12.90% decode (67.561 → 76.274 FPS) | Kept · both arms in one boot (four timed passes per setting). The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -2.77% decode (66.904 → 65.052 FPS) | Rejected · both arms in one boot (four timed passes per setting). The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### Motion JPEG · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use EE SIMD RGB565 conversion with scalar IDCT on the native Q75 minute | +41.57% shown (6.165 → 8.728 FPS) | Kept · one boot per arm. The shown gain clears the TriviaPOD threshold. | [Measurements](../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Use SIMD 8-column IDCT on the 320×192 fixture | +40.13% decode (50.785 → 71.165 FPS) | Kept · both arms in one boot (four timed passes per setting). The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use EE column IDCT with EE colour conversion on the native Q75 minute | +20.11% shown (8.728 → 10.483 FPS) | Kept · both arms in one boot. The shown gain clears the TriviaPOD threshold. | [Measurements](../results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -2.20% decode (50.734 → 49.617 FPS) | Rejected · both arms in one boot (four timed passes per setting). The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### VP8 · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD DC reconstruction on the 320×192 fixture | +0.92% decode (44.141 → 44.547 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot. The difference was below the TriviaPOD decode threshold. The second measurement lacks the image identifier needed to establish a repeat boot. Summary only, raw log not archived. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### VP8 · libvpx

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD DC reconstruction on the 320×192 fixture | +4.55% decode (43.991 → 45.993 FPS) | Kept · both arms in one boot on each board. The decode gain exceeded the TriviaPOD threshold. | [Measurements](../results/s3/libvpx-vp8-and-vp9-dc-reconstruction.md) |

### VP9 · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use SIMD uniform-edge loop filter on the 320×192 fixture | +9.33% decode (10.936 → 11.956 FPS) | Kept · both arms in one boot (four timed passes per setting). The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use SIMD DC reconstruction on the 320×192 fixture | -0.32% decode (11.024 → 10.989 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot (four timed passes per setting). The decode loss is below the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |

### VP9 · libvpx

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use two row threads in place of one, native 466×466 | +42.63% decode (3.652 → 5.209 FPS) | Kept · both arms in one boot. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Batch motion compensation by row on one thread, 466×466 | +26.39% decode (3.846 → 4.861 FPS) | Kept · one pooled rate per arm. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use EE SIMD colour conversion inline, full 466×466 panel | +19.45% shown (3.011 → 3.597 FPS) | Kept · both arms in one boot. The shown gain clears the TriviaPOD threshold. | [Measurements](../results/s3/native-vp9-with-the-co5300-panel.md) |
| Use an 8/16-wide uniform-edge loop filter, 320×192 | +12.47% decode (15.821 → 17.794 FPS) | Kept · one pooled rate per arm. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Raise QSPI from 40 to 80 MHz with direct nearest-neighbour stripes, 234×234 to 466×466 | +10.77% shown (9.686 → 10.729 FPS) | Rejected · transfers passed, but experimental panel output lacked visual confirmation | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use a weighted loop filter, 320×192 | +10.61% decode (15.179 → 16.789 FPS) | Kept · one pooled rate per arm. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use a 16-wide uniform-edge loop filter, 320×192 | +10.15% decode (15.404 → 16.968 FPS) | Kept · one pooled rate per arm. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Batch motion compensation by row on two threads, 466×466 | +8.21% decode (5.064 → 5.480 FPS) | Kept · both arms in one boot. The decode gain clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Compile with codec LTO in place of plain `-O2` | +5.90% decode (5.412 → 5.732 FPS) | Kept · confirmed with reversed flash order | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Compile with `-Os` in place of `-O2` | +1.57% decode (5.423 → 5.509 FPS) | Kept · two boots per arm in reverse flash order. Both size-optimized boots had the same decode rate. The mean gain exceeded the control spread, and the image was smaller. | [Measurements](../results/s3/decoder-and-display-trials.md) · [Boot records](../results/s3/vp9-idf.csv#L22) |
| Move display onto the second core with two decoder row threads and SIMD motion compensation, native 466×466 | +1.31% shown (3.210 → 3.252 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot. The shown gain is below the TriviaPOD threshold. | [Measurements](../results/s3/native-vp9-with-the-co5300-panel.md) |
| Use SIMD DC reconstruction, 320×192 | -0.49% decode (15.331 → 15.256 FPS) | Inconclusive · disposition unrecorded. Both arms in one boot on each board. The loss on each board was below the TriviaPOD decode threshold. | [Measurements](../results/s3/libvpx-vp8-and-vp9-dc-reconstruction.md) · [Boot records](../results/evidence/s3/libvpx-vp9-dc.log#L14) |
| Use ESP-IDF 6.0.3 in place of 6.1.1 at `-O2` | -0.71% decode (5.416 → 5.377 FPS) | Rejected | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use an 8/16-wide uniform-edge loop filter, 466×466 | -1.41% decode (3.696 → 3.644 FPS) | Inconclusive · disposition unrecorded. One pooled rate per arm. The decode loss is below the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Batch motion compensation by row on one thread, 320×192 | -2.71% decode (14.856 → 14.453 FPS) | Rejected · one pooled rate per arm. The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use standalone SIMD motion compensation, 320×192 | -3.39% decode (14.954 → 14.447 FPS) | Rejected · one pooled rate per arm. The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use a weighted loop filter, 466×466 | -3.49% decode (3.752 → 3.621 FPS) | Rejected · both arms in one boot. The decode loss clears the TriviaPOD threshold. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use full and sparse SIMD inverse transforms, 320×192 | -7.44% decode (14.873 → 13.767 FPS) | Rejected · one pooled rate per arm. The decode loss clears the TriviaPOD threshold. Decode was also slower at 466×466. | [Measurements](../results/s3/decoder-and-display-trials.md) |
| Use bilinear scaling in place of nearest-neighbour, 234×234 to 466×466 with audio and serial display | -7.83% shown (15.000 → 13.826 FPS) | Rejected · nearest met sync on all 12 boots | [Measurements](../results/s3/vp9-fixed-comparisons.md#serial-scaling-with-audio-on-repeat-2) |
| Compile with `-O3` in place of `-O2` | -25.28% decode (5.416 → 4.047 FPS) | Rejected | [Measurements](../results/s3/decoder-and-display-trials.md) |

## Mosaico (ESP32-S31)

### H.264 High · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use the two-thread preset with entropy-code placement and decoder optimizations, native 480×480 | +69.07% shown (6.799 → 11.495 FPS) | Kept · the gain applies to the complete preset | [Measurements](../results/s31/h264-decode-stages.md) |
| Enable per-stage cycle counters on the single-thread preset, native 480×480 | -1.32% decode (8.322 → 8.212 FPS) | Inconclusive · disposition unrecorded. Two uninstrumented control boots and one instrumented boot with a recorded rate. An earlier profile boot failed before display. The loss was below the Mosaico decode threshold. | [Measurements](../results/s31/h264-decode-stages.md) · [Boot records](../results/s31/h264-decode-stages.csv#L3) |
| Overlap decode and YUV-to-RGB565 conversion by `muse_yuv` from [muse-gadget-sdk](../NOTICE.md) with a two-slot display worker, native 480×480 | -13.48% shown (11.071 → 9.579 FPS) | Rejected · both arms in one boot. The shown loss clears the Mosaico threshold. The worker shared the decoder cores. Both serial rounds were faster. | [Measurements](../results/s31/h264-matched-decoders.md) |

### H.264 High · FFmpeg, native 480×480 Big Buck Bunny

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Raise the panel clock from 48 to 80 MHz | +10.96% shown (16.0466 → 17.8048 FPS) | Kept · one boot per arm. The shown gain clears the Mosaico threshold. The 80 MHz clock stayed in the series. | [Control](../results/evidence/s31/h264-high/run-14-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-14-pass-1-arm1.log) |
| Move the paired quarter-pixel prediction kernels to IRAM | +3.87% shown (18.1210 → 18.8223 FPS) | Kept | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Move CABAC residual decoding to IRAM | +1.18% shown (17.9381 → 18.1501 FPS) | Kept | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Place the horizontal quarter-pixel filter in IRAM | +0.80% shown (18.8429 → 18.9936 FPS) | Kept | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Skip redundant reference waits in the single-reference path | +0.69% shown (18.9602 → 19.0905 FPS) | Kept | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Average four neighboring chroma samples at diagonal half-pixel positions | +0.65% shown (19.3035 → 19.4288 FPS) | Kept · +0.63% in reverse order with the same permanent internal and external table sizes | [Measurements](../results/s31/h264-diagonal-half.md) |
| Compile `h264_mb.o` (macroblock reconstruction) at `-O3`, on top of diagonal half-pixel chroma averaging | +0.82% shown (19.4272 → **19.5866** FPS) | Kept · +0.82% with matched control first, 18,999 permanent internal decoder bytes in both images | [Measurements](../results/s31/h264-macroblock-o3.md) |
| Skip zero-adjustment writes in horizontal chroma deblocking | +0.45% shown (19.0860 → 19.1723 FPS) | Kept · the mean gain exceeded both arm spreads in the forward and reverse installations. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Share the CABAC normalization exit with the most-probable-bin path | +0.32% shown (19.1704 → 19.2325 FPS) | Kept · the common-exit boots had a higher mean rate. The difference exceeded the spread of either arm. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Align the eight-wide chroma prediction function to 64 bytes | +0.28% shown (19.2317 → 19.2857 FPS) | Kept · +0.25% in reverse order with the same RAM | [Measurements](../results/s31/h264-chroma8-alignment.md) |
| Compile filter kernels with `-O3` | +0.22% shown (17.8077 → 17.8464 FPS) | Rejected · the filter build was faster at native 480×480 in both install orders, but slower on both clips in the B2 fixture group. The archived series retained the control. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Factor the inner coefficients of the four-pixel vertical luma put filter, on top of the factored four-pixel horizontal filter | +0.096–0.108% native shown FPS | Kept · the native mean gain exceeded the spread of the control boots, the more variable arm. All five fixtures ran faster in both install orders on both boards. | [Measurements](../results/s31/h264-four-pixel-filters.md) |
| Factor the six-tap sum in the four-pixel horizontal luma put filter, on top of both factored eight-wide filters | +0.288–0.303% native shown FPS | Kept · at native 480×480 the mean gain exceeded the spread of the candidate boots, the more variable arm. Both B2 fixtures slowed by 0.103–0.164%. | [Measurements](../results/s31/h264-four-pixel-horizontal.md) |
| Factor the eight-wide horizontal luma put filter, on top of the factored eight-wide vertical filter | +0.170–0.197% native shown FPS | Kept · the native mean gain exceeded the spread of the vertical-only control boots, the more variable arm. The candidate used 50 fewer internal decoder bytes. | [Measurements](../results/s31/h264-combined-luma-filters.md) |
| Factor the six-tap coefficients in the eight-wide vertical luma put filter, on top of the two-row full-pixel luma copy | +0.151–0.192% native shown FPS | Kept · the native mean gain exceeded the spread of the two-row control boots, the more variable arm. The candidate used 52 fewer internal decoder bytes. | [Measurements](../results/s31/h264-vertical-luma-filter.md) |
| Copy two 16-byte rows per iteration for 8-bit 16×16 full-pixel luma prediction, in place of one row per iteration | +0.042–0.051% native shown FPS | Kept · against the original control image, the mean gain exceeded the boot spread of either arm across both install orders. The change stayed in the series and cost 44 internal decoder bytes. | [Measurements](../results/s31/h264-fullpel-row-pair.md) |
| Copy 16-byte rows for 8-bit 16×16 full-pixel luma prediction, on top of the reused chroma column sums | +0.080–0.182% native shown FPS | Inconclusive · stayed in the series. All five fixtures improved in both install orders, with 22 fewer internal decoder bytes. The native mean gain exceeded the boot spread but fell within the spread of two timed passes on an original-control boot. | [Measurements](../results/s31/h264-fullpel-row-copy.md) · [Boot records](../results/evidence/s31/h264-high/fullpel-row-copy/run192-arm1-run152.log#L62) |
| Reuse the preceding column sum in diagonal half-pixel chroma prediction, on top of eight-wide chroma prediction at `-O3` | +0.100–0.152% native shown FPS | Kept · at native 480×480 the mean gain exceeded both arm spreads. The 480×270 B2 clip lost 0.064–0.094% | [Measurements](../results/s31/h264-column-sum.md) |
| Compile eight-wide chroma prediction at `-O3`, on top of `h264_mb.o` at `-O3` | +0.084–0.144% native shown FPS | Kept · the native mean gain exceeded either arm’s boot spread in the comparison with the original image. Both builds used 18,999 permanent internal bytes | [Measurements](../results/s31/h264-chroma8-o3.md) |
| Move the CABAC LPS range table to internal DRAM | +0.02% shown (19.0923 → 19.0961 FPS) | Inconclusive · removed. One boot per arm. The shown gain is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-51-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-51-pass-1-arm1.log) |
| Move the CABAC LPS state-transition table to internal DRAM | +0.02% shown (19.0887 → 19.0918 FPS) | Inconclusive · removed. One boot per arm. The shown gain is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-52-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-52-pass-1-arm1.log) |
| Look up the CABAC most-probable state instead of computing it | -0.21% shown (19.1707 → 19.1309 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-65-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-65-pass-1-arm1.log) |
| Disable prefetch | -0.25% shown (18.9908 → 18.9434 FPS) | Rejected · the mean loss exceeded either arm’s spread across the two install orders. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Prefetch destinations with single-reference waiting enabled | -0.31% shown (19.0837 → 19.0245 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. A second matched comparison also measured a small loss. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Test the alpha threshold first in horizontal chroma deblocking | -0.31% shown (19.1701 → 19.1104 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-69-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-69-pass-1-arm1.log) |
| Use a CABAC normalization table in place of count-leading-zeros | -0.49% shown (19.1706 → 19.0773 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-66-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-66-pass-1-arm1.log) |
| Move the four-wide chroma interpolation function to IRAM | -0.53% shown (19.1677 → 19.0668 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-58-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-58-pass-1-arm1.log) |
| Move the vertical luma filter to IRAM | -0.54% shown (18.9537 → 18.8509 FPS) | Inconclusive · removed. One boot per arm. The shown loss is below the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-31-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-31-pass-1-arm1.log) |
| Use packed lanes for eight-wide, single-axis chroma interpolation | -0.64% shown (19.1705 → 19.0477 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-64-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-64-pass-1-arm1.log) |
| Move the horizontal chroma filter to IRAM | -0.79% shown (18.9905 → 18.8405 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-32-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-32-pass-1-arm1.log) |
| Use single-axis averaging for half-pixel chroma interpolation | -1.05% shown (19.0493 → 18.8502 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. A second matched comparison also favored the control. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Skip zero-AC columns in the scalar 8×8 IDCT | -1.16% shown (19.1723 → 18.9506 FPS) | Rejected · the candidate lost shown FPS in both install orders. The difference between arm means exceeded the spread of either image. | [Control](../results/evidence/s31/h264-high/run-60-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-60-pass-1-arm1.log) · [Reverse order](../results/evidence/s31/h264-high/run-61-pass-1-arm2.log) |
| Skip zero-adjustment writes in vertical chroma deblocking | -1.19% shown (19.1721 → 18.9435 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-56-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-56-pass-1-arm1.log) |
| Use a PIE horizontal eight-wide quarter-pixel filter | -1.22% shown (18.8173 → 18.5884 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-26-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-26-pass-1-arm1.log) |
| Move chroma IDCT dispatch to IRAM | -1.40% shown (19.1716 → 18.9032 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-59-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-59-pass-1-arm1.log) |
| Skip unchanged normal horizontal luma pixels | -1.44% shown (19.0912 → 18.8163 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-50-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-50-pass-1-arm1.log) |
| Reuse horizontal rows in eight-wide chroma interpolation | -1.58% shown (19.0850 → 18.7833 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. A second matched comparison also showed a loss. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Prefetch motion-compensation data | -1.76% shown (18.9581 → 18.6250 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. A second matched comparison also showed a loss. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |
| Use a zero-or-one shift to normalize most-probable CABAC bins | -1.87% shown (19.1730 → 18.8144 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-67-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-67-pass-1-arm1.log) |
| Move the horizontal luma filter to IRAM with single-reference waiting enabled | -2.06% shown (19.0853 → 18.6924 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-45-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-45-pass-1-arm1.log) |
| Move the 4×4 inverse transform to IRAM with single-reference waiting enabled | -2.19% shown (19.0882 → 18.6700 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-46-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-46-pass-1-arm1.log) |
| Use packed 16-bit lanes for eight-wide, two-axis chroma interpolation | -2.46% shown (19.1738 → 18.7015 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-63-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-63-pass-1-arm1.log) |
| Move the eight-wide chroma interpolation kernel to IRAM | -2.62% shown (18.8444 → 18.3507 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-28-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-28-pass-1-arm1.log) |
| Move the 8×8 inverse transform to IRAM | -4.24% shown (18.9891 → 18.1844 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-33-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-33-pass-1-arm1.log) |
| Compile motion kernels with `-O3` | -4.37% shown (17.8084 → 17.0308 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. | [Control](../results/evidence/s31/h264-high/run-15-pass-1-arm2.log) · [Candidate](../results/evidence/s31/h264-high/run-15-pass-1-arm1.log) |
| Move the combined horizontal/vertical quarter-pixel filter to IRAM | -5.36% shown (18.9957 → 17.9781 FPS) | Rejected · one boot per arm. The shown loss clears the Mosaico threshold. A second matched comparison also showed a loss. | [Measurements](../results/evidence/s31/h264-high/README.md#tuning-rows) |

### H.264 Main and High · Kawakami h264_dec

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Move scalar row reconstruction onto the second core, High at native 480×480 | +20.28% shown (5.081 → 6.111 FPS) | Kept · 300×300 scaled playback also improved | [Measurements](../results/s31/h264-matched-decoders.md) |
| Cache the residual CABAC tables on one core, single-slice Main at 320×320 scaled to 480×480 | +3.14% shown (14.756 → 15.220 FPS) | Kept · all four Main and High fixtures improved | [Measurements](../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| Use qualified PIE packing and unpacking on the row worker, High at 480×480 | -1.50% decode (12.674 → 12.483 FPS) | Rejected · native shown FPS also fell slightly | [Measurements](../results/s31/h264-matched-decoders.md) |

### HEVC Main · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Use two wavefront threads in place of one, native 480×480 | +20.92% shown (4.931 → 5.962 FPS) | Kept · decode also gained 40.85% | [Measurements](../results/s31/hevc-workers-and-transform.md) |
| Execute instructions and read-only data from PSRAM, 320×192 | +8.90% decode (25.163 → 27.402 FPS) | Inconclusive · disposition unrecorded. One boot per arm. The decode gain is below the Mosaico threshold. The 256×256 run measured +8.36%, also below threshold. | [Measurements](../results/s31/hevc-cpu-and-psram-clocks.md) |
| Use the PIE 32-point inverse transform on one thread, 256×256 scaled to 480×480 | +3.34% shown (9.420 → 9.735 FPS) | Kept · 320×192 also gained 1.96% shown | [Measurements](../results/s31/hevc-workers-and-transform.md) |
| Lower CPU from 320 to 240 MHz with 250 MHz PSRAM, 320×192 | -21.85% decode (25.163 → 19.664 FPS) | Rejected · one boot per arm. The decode loss clears the Mosaico threshold. | [Measurements](../results/s31/hevc-cpu-and-psram-clocks.md) |
| Lower PSRAM from 250 to 40 MHz with a 320 MHz CPU, 320×192 | -22.99% decode (25.163 → 19.379 FPS) | Rejected · one boot per arm. The decode loss clears the Mosaico threshold. | [Measurements](../results/s31/hevc-cpu-and-psram-clocks.md) |

### VP9 · paced playback with audio

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Move the PPA input buffer from PSRAM to internal SRAM, 288×288 scaled to 480×480 | +0.64% shown (14.11 → 14.20 FPS) | Inconclusive · disposition unrecorded. One boot per arm. The two five-loop means include start-up. Their difference was within the loop-to-loop spread. Both placements reached 14.94 FPS at 384×216. | [Measurements](../results/s31/vp9-paced-playback-with-audio.md) |

## Waveshare ESP32-P4 3.5

### H.264 · Kawakami h264_dec

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Overlap decode and presentation using two slots with eight-row LCD windows, 480×320 Big Buck Bunny | +60.55% shown (13.446 → 21.588 FPS) | Kept · both arms in one boot. The shown gain clears the Waveshare threshold. | [Measurements](../results/p4/h264-real-video.md) |
| Use the PPA for colour conversion in the serial residual-IRAM build, 480×320 Big Buck Bunny | +19.48% shown (10.274 → 12.275 FPS) | Kept · both arms in one boot. The shown gain clears the Waveshare threshold. | [Measurements](../results/p4/h264-decoder-tuning.md) |
| Use two frame slots with one window per frame and 16-row transfers, in place of two slots with eight-row windows, 480×320 Big Buck Bunny | +17.51% shown (21.588 → 25.369 FPS). The same log reports that the vertical six-tap filter failed 141 of 192 kernel probe cases. With the portable C filter, serial playback reached 12.252 FPS. Corrected two-slot playback was not measured. | Kept · both arms in one boot. The shown gain clears the Waveshare threshold. A separate boot checked outgoing RGB565 CRCs. | [Measurements](../results/p4/h264-real-video.md) · [Kernel probe](../results/evidence/p4/presentation/window-timings.log#L5) · [Corrected serial rate](../results/evidence/p4/presentation/corrected-serial-modes.csv#L3) |
| Execute instructions from PSRAM at 400/200 MHz CPU/PSRAM, 480×320 Big Buck Bunny | +7.71% decode (37.316 → 40.192 FPS, summary only, raw log not archived) | Kept · one boot per arm. The decode gain clears the Waveshare threshold. The flash control ran separately. | [Measurements](../results/p4/h264-real-video.md) |
| Add a DC-only 8×8 reconstruction path to the CABAC-cache and PIE IDCT4 control, synthetic High at 480×320 | +3.48% decode (39.703 → 41.084 FPS) | Kept | [Measurements](../results/p4/h264-decoder-tuning.md) |
| Batch CABAC syntax renormalization, synthetic Main at 480×320 | +0.97% decode (51.457 → 51.955 FPS) | Kept | [Measurements](../results/p4/h264-decoder-tuning.md) |
| Add syntax renormalization on top of DC8, synthetic High at 480×320 | +0.38% decode (41.083 → 41.239 FPS) | Rejected · the separate step reduced Baseline throughput (-0.18%). The gain on High repeated, with +0.67% on Main. The timed Big Buck Bunny build combined both changes before the CABAC read-bounds checks were added. The checked-in patch was not re-timed. | [Measurements](../results/p4/h264-decoder-tuning.md) |
| Move CABAC residual decode from flash to IRAM, 480×320 Big Buck Bunny | +0.36% decode (37.316 → 37.450 FPS) | Inconclusive · stayed in the series. One boot per arm. The decode gain is below the Waveshare threshold. Both builds showed 12.275 FPS with PPA conversion. | [Measurements](../results/p4/h264-real-video.md) |
| Replace the signed vertical six-tap PIE filter with portable C on the captured 480×480 High stream (not redistributed) | -1.58% decode (37.956 → 37.358 FPS) | Kept (correctness fix) · one boot per arm. The faster control produced incorrect pixels. The portable filter restored exact output from 40/90 to 90/90 frames. | [Measurements](../results/p4/h264-real-video.md) |
| Halve CPU to 200 MHz at 200 MHz PSRAM, 480×320 Big Buck Bunny | -45.16% decode (37.316 → 20.463 FPS) | Rejected · one boot per arm. The decode loss clears the Waveshare threshold. The flash control ran separately. The candidate timing is summary only, raw log not archived. | [Measurements](../results/p4/h264-real-video.md) |

### Motion JPEG · FFmpeg

| Tested change | Effect against control | Verdict | Evidence |
|---|---:|---|---|
| Compile FFmpeg 9.1 with `-O3` in place of `-O2`, 480×320 Big Buck Bunny | 52.349 → 57.879 decode FPS and 8.779 → 8.982 native shown FPS | Kept · two boots per build, all 150 frame CRCs matched on each boot | [Measurements](../results/p4/ffmpeg-native.md#motion-jpeg) · [Per-boot CSV](../results/evidence/p4/ffmpeg-mjpeg-vp8/boots.csv) |
