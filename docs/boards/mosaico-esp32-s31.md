# Mosaico (ESP32-S31)

- **H.264 High at native 480×480.** Big Buck Bunny ran at 19.8111 to 19.8139 native shown FPS across four installs on two Mosaico boards. Each install checked 60 frame CRCs on each of five fixtures and timed two 60-frame presentation passes per fixture.
- **Native H.264 and paced VP9.** The High study used FFmpeg 9.1 with two threads and the entropy decoder (CABAC) in instruction RAM (IRAM) at native size. On one boot, esp_h264 decoded and displayed single-slice Baseline (40.986 decode FPS and 19.515 native shown FPS at 480×480). With audio, VP9 at 384×216 scaled to the full panel showed 9,000 of 9,000 frames at 15.00 FPS over media time, excluding startup.
- **Main limit:** decode time at native size (36.679 ms/frame for High during presentation) plus the panel transfer, which depends on the panel clock. The four-slice Baseline fixture failed on the tested esp_h264 revision.

The FFmpeg display pipeline and the paced VP9 player used companion firmware outside this repository. Decode FPS, native shown FPS, shown FPS and stage timings are defined in [the method page](../method.md).

## Hardware as measured

| Item | Value | Stated by |
|---|---|---|
| Chip | ESP32-S31, built with the ESP-IDF experimental-features option. The result pages name core 0 and core 1 (row worker and display worker on core 1). | [Board preset](../../firmware/boards/sdkconfig.mosaico) · [Matched decoders](../../results/s31/h264-matched-decoders.md) |
| CPU clock | 320 MHz | [Board preset](../../firmware/boards/sdkconfig.mosaico) |
| PSRAM | Octal PSRAM at 250 MHz. Capacity unrecorded. | [Board preset](../../firmware/boards/sdkconfig.mosaico) · [HEVC clocks](../../results/s31/hevc-cpu-and-psram-clocks.md) |
| Flash | 16 MB, QIO mode | [Board preset](../../firmware/boards/sdkconfig.mosaico) |
| Panel | 480×480 CO5300 over QSPI, RGB565 | [README](../../README.md) · [Panel bring-up](../../firmware/main/status_lcd.c) |
| Panel clock | 40, 48 and 80 MHz in the studies. Standalone preset uses the CO5300 driver's QSPI default, clock unrecorded. | [Panel table](../../results/panel.csv) |
| Accelerators | Pixel-processing accelerator (PPA) for conversion and scaling in the VP9 player, and a hardware JPEG decoder | [Paced VP9](../../results/s31/vp9-paced-playback-with-audio.md) · [Hardware JPEG](../../results/s31/hardware-jpeg-to-full-range-rgb565.md) |
| ESP-IDF | v6.1.1 for the standalone build. The archived board rows record IDF revision `7b9cc1ac`. | [Build script](../../scripts/build.py) · [Board table](../../results/board.csv) |
| esp_h264 | 1.5.1 with the S31 assembly and IRAM preset (`--esp-tuned`) | [Build script](../../scripts/build.py) |

Two Mosaico boards were measured. The tables identify them as repeat 1 and repeat 2. The archived records name the board model and carry no board identifier. Which of the two boards produced a capture was noted when the capture was taken and cannot be checked from the files.

## Decode throughput by codec

Decode FPS measures decoder output before presentation. The checks below count distinct frame CRCs per clip unless a row gives a total across fixtures.

| Codec and profile | Decoder and configuration | Input | Decode FPS | Exact-output check | Source |
|---|---|---|---:|---|---|
| H.264 Baseline | esp_h264 | 480×480, single-slice stream | 40.986, one boot | 8 timed passes, 480 decoded, 60 CRCs matched | [Baseline slices](../../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| H.264 Baseline | esp_h264 1.5.1, S31 assembly and IRAM | 480×480, testsrc2 | 27.611 (repeat 2) and 27.861 (repeat 1, summary only, raw log not archived) | repeat 2: 8 timed passes, 480/480 decoded, 60 CRCs checked | [Panel table](../../results/panel.csv) · [Board table](../../results/board.csv) |
| H.264 Baseline | esp_h264 1.5.1, S31 assembly and IRAM | 320×192, testsrc2 | 78.594 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Main | FFmpeg, two-thread preset | 480×480, testsrc2 | 24.077 and 24.078 on two boots | 60 CRCs checked, 0 mismatches | [Serial preset table](../../results/s31/h264-decode-stages.csv) |
| H.264 Main | FFmpeg 9.1 | 480×480, testsrc2 | 15.096 (repeat 2) and 15.275 (repeat 1) | 8 timed passes, 480 decoded, 60 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| H.264 Main | Kawakami h264_dec, scalar, one core, CABAC table cache | 480×480, testsrc2 | 14.831 | 8 timed passes, 480/480 decoded per clip, 60 frame CRCs on each of four clips (240 per boot) | [CABAC cache](../../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| H.264 High | FFmpeg 9.1, two threads, CABAC in IRAM, four-pixel luma filter build | 480×480, Big Buck Bunny | 22.946 to 22.949 over four installs on the two boards | 8 timed passes, 60 ordered frame CRCs on each of five fixtures (300 per install) | [Panel table](../../results/panel.csv) · [Filter study](../../results/s31/h264-four-pixel-filters.md) |
| H.264 High | FFmpeg, two threads, matched two-slot presenter build | 480×480, testsrc2 | 20.812 | 8 timed passes, 480/480 decoded, 60/60 CRCs per boot | [Matched decoders](../../results/s31/h264-matched-decoders.md) |
| H.264 High | FFmpeg, two-thread serial preset | 480×480, testsrc2 | 14.290 and 14.295 on two boots | 60 CRCs checked, 0 mismatches | [Serial preset table](../../results/s31/h264-decode-stages.csv) |
| H.264 High | FFmpeg 9.1, `-O2` | 480×480, testsrc2 | 14.317 (repeat 2) and 14.376 (repeat 1, summary only, raw log not archived) | repeat 2: 8 timed passes, 480/480 decoded, 60 CRCs checked | [Panel table](../../results/panel.csv) · [Board table](../../results/board.csv) |
| H.264 High | FFmpeg, one thread, `-O2` | 480×480, testsrc2 | 8.322 | 60 CRCs checked, 0 mismatches | [Serial preset table](../../results/s31/h264-decode-stages.csv) |
| H.264 High | Kawakami h264_dec, scalar kernels, row reconstruction on core 1 | 480×480, testsrc2 | 12.674 | 8 timed passes, 480/480 decoded, 60/60 CRCs per boot | [Matched decoders](../../results/s31/h264-matched-decoders.md) |
| H.264 High | Kawakami h264_dec, scalar, one core, CABAC table cache | 480×480, testsrc2 | 8.377 | 8 timed passes, 480/480 decoded per clip, 60 frame CRCs on each of four clips (240 per boot) | [CABAC cache](../../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| H.264 High | OpenH264 2.6.0-esp2 | 480×480, testsrc2, stock sweep | 7.384 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | OpenH264 2.6.0-esp2 | 480×480, testsrc2, separate input hash and firmware | 11.619 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| HEVC Main | FFmpeg, two wavefront threads | 320×192, Big Buck Bunny | 28.728 (one thread 25.653) | 8 timed passes, 300 CRCs per clip per boot | [HEVC workers](../../results/s31/hevc-workers-and-transform.md) |
| HEVC Main | FFmpeg, two wavefront threads | 480×480, Big Buck Bunny | 11.974 (one thread 8.501) | 8 timed passes, 2,400 decoded, 300/300 CRCs | [HEVC workers](../../results/s31/hevc-workers-and-transform.md) |
| HEVC Main | FFmpeg 9.1, split pipeline at `-O2` (build label `1-s31-hevc-o2`) | 480×320, Big Buck Bunny | 7.547 | 8 timed passes, 2400/2400 decoded, 300 CRCs checked | [Board table](../../results/board.csv) |
| HEVC Main | FFmpeg 9.1, split pipeline with IRAM placement (build label `4-s31-hevc-move-iram`) | 480×320, Big Buck Bunny | 10.821 | 8 timed passes, 2400/2400 decoded, 300 CRCs checked | [Board table](../../results/board.csv) |
| VP9 | FFmpeg 9.1 | 480×320, Big Buck Bunny | 9.924 (repeat 2; tuning `malloc+O2+panel`) and 10.491 (repeat 1; the receipt records no tuning string) | 8 timed passes, 300 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) · [Board table](../../results/board.csv) |
| AV1 | dav1d, two threads | 320×192, Big Buck Bunny | 15.414 and 15.415 on two boots (one thread 14.570 to 14.571) | 8 timed passes, 300 distinct frame CRCs checked per boot, 0 mismatches | [Boot log](../../results/evidence/s31/av1-workers.log) · [HEVC and AV1](../../results/hevc-and-av1-decode-throughput.md) |
| AV1 | dav1d | 480×320, Big Buck Bunny | 5.017 (repeat 1; the receipt records no tuning string) and 5.267 (repeat 2; tuning `malloc+pin1`) | 8 timed passes, 2400 decoded, 300 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) · [capture-06.log](../../results/evidence/s31/decode/capture-06.log) |
| VP8 | FFmpeg | 480×320, Big Buck Bunny | 18.712 (repeat 2) and 19.139 (repeat 1) | 8 timed passes, 1200 decoded, 150 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| MPEG-4 Part 2 | FFmpeg | 320×192, Big Buck Bunny | repeat 2: 9.037 | 8 timed passes, 384 decoded, 48 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| MPEG-2 | FFmpeg | 720×576, Big Buck Bunny | 45.776 (repeat 2; tuning `malloc+O2+panel`) and 45.821 (repeat 1; the receipt records backend `ffmpeg-mpeg2` and no tuning string) | 8 timed passes, 2000 decoded, 250 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) · [Board table](../../results/board.csv) |
| MPEG-1 | FFmpeg | 480×320, Big Buck Bunny | repeat 2: 75.566 | 8 timed passes, 2000 decoded, 250 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| Motion JPEG | FFmpeg | 480×320, Big Buck Bunny | 58.974 (repeat 2) and 59.307 (repeat 1) | 8 timed passes, 1200 decoded, 150 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| Motion JPEG | FFmpeg | 320×192, Big Buck Bunny | 118.145 and 118.593 in two runs | 8 timed passes, 384 decoded, 48 CRCs checked, 0 errors | [Decode table](../../results/s31/decode.csv) |
| H.263, MS MPEG-4 v3, Theora, WMV1, WMV2 | | | Not measured | | [Codecs by board](../../results/codecs-by-board.md) |

On the H.264 Main, VP8 and Motion JPEG repeat pairs, the capture records tuning `malloc+O2` and the receipt records no tuning string.

**Motion JPEG to RGB565 in memory (Informational).** At 480×320, the hardware JPEG path produced 29.806 FPS including DMA and CPU colour conversion. FFmpeg 9.1 with conversion produced 19.483 FPS. Each path timed 1,200 outputs in 8 passes. The hardware path met the RGB565 tolerance for all 150 distinct pictures at 480×320 and all 48 at 320×192 (198 in total, peak channel error 9/255). [Capture](../../results/evidence/s31/jpeg-rgb565.log) · [Hardware JPEG study](../../results/s31/hardware-jpeg-to-full-range-rgb565.md)

## Shown on the panel

Native shown FPS counts pictures that fill the 480×480 panel. Stage times can overlap. In the luma filter study, the Big Buck Bunny clip names end in `_b0` or `_b2`. These suffixes identify fixture groups. The archive gives no encoder settings for either group.

| Input | Output | Presenter or pipeline | Pacing | Native shown FPS | Frames | Stages, ms/frame | Source |
|---|---|---|---|---:|---|---|---|
| H.264 High 480×480, Big Buck Bunny | Native 480×480 | FFmpeg 9.1, CABAC in IRAM, four-pixel horizontal and vertical luma filter build, 80 MHz, 16-row stripes | Unpaced | 19.8111, 19.8111, 19.8126 and 19.8139 native, four installs on the two boards | Two 60-frame passes per install, 0 drops. Checked 60 frame CRCs per fixture. | At 19.8139 FPS, decode 36.679, RGB fill 6.980, scale 0, LCD submit 1.524, LCD wait 4.937. RGB fill includes conversion. | [Pass counters](../../results/evidence/s31/h264-high/four-pixel-filters/run256-arm2-run249.log) · [Panel table](../../results/panel.csv) |
| H.264 High 480×480, testsrc2 | Native 480×480 | FFmpeg, 40 MHz, 16-row stripes | Unpaced | 15.3171 native | Two 60-frame timed presentation passes | Decode 39.917, scale 0, LCD wait 17.060. Conversion was not timed separately. | [Pass counters](../../results/evidence/s31/h264-high/run-90-pass-1-arm1.log) · [Panel table](../../results/panel.csv) |
| H.264 High 480×480, testsrc2 | Native 480×480 | FFmpeg two-thread serial preset, 40 MHz (evidence key `92r`) | Unpaced | 11.494 and 11.495 native on two boots | 60 CRCs checked, 0 mismatches | Decode 69.419, RGB fill 7.154, scale 0, LCD wait 16.343 at 11.495 FPS | [Serial preset table](../../results/s31/h264-decode-stages.csv) |
| H.264 High 480×480, testsrc2 | Native 480×480 | FFmpeg 9.1 `-O2`, direct path | Unpaced | 10.879 (repeat 2) and 11.564 (repeat 1, summary only, raw log not archived) | repeat 2: 60 CRCs checked | Not recorded | [Codecs by board](../../results/codecs-by-board.md) |
| H.264 High 320×320, testsrc2 | Scaled to 480×480 | FFmpeg 9.1, paired direct path, 48 MHz | Unpaced | 19.820 (summary only, raw log not archived) | Not recorded in the row | Not recorded per stage | [Panel table](../../results/panel.csv) |
| H.264 High 300×300, Big Buck Bunny | Scaled to 480×480 | FFmpeg two threads, two-slot presenter, 40 MHz | Unpaced | 17.465 | 60/60 shown, 60/60 CRCs | Not recorded on the page | [Matched decoders](../../results/s31/h264-matched-decoders.md) |
| H.264 Baseline 480×480, single-slice stream | Native 480×480 | esp_h264 | Unpaced | 19.515, one boot | 480 decoded, 60 CRCs matched | Decode 24.191, RGB fill 5.609, scale unrecorded, LCD submit 2.897, LCD wait 17.984 | [Slice table](../../results/s31/h264-cache-slices.csv) |
| H.264 Baseline 480×480, testsrc2 | Native 480×480 | esp_h264, pipelined presenter with stage timers | Unpaced | 20.500 (summary only, raw log not archived) | Not recorded in the row | See panel table | [Panel table](../../results/panel.csv) |
| H.264 Baseline 480×480, testsrc2 | Native 480×480 | esp_h264, separate pipelined build | Unpaced | 20.502 (summary only, raw log not archived) | Not recorded in the row | Not recorded | [Panel table](../../results/panel.csv) |
| H.264 Baseline 480×480, testsrc2 | Native 480×480 | esp_h264, direct path | Unpaced | 14.631 (repeat 2) and 15.949 (repeat 1, summary only, raw log not archived) | repeat 2: 60 CRCs checked | Not recorded | [Codecs by board](../../results/codecs-by-board.md) |
| H.264 Baseline 320×320, testsrc2 | Scaled to 480×480 | esp_h264, pipelined presenter | Unpaced | 26.456 (summary only, raw log not archived) | Not recorded in the row | Not recorded | [Panel table](../../results/panel.csv) |
| H.264 Main 320×320, one slice, testsrc2 | Scaled to 480×480 | Kawakami h264_dec, scalar, one core, CABAC table cache, 40 MHz | Unpaced | 15.220 native | Four 60-frame display rounds per clip | In the per-boot table | [CABAC cache](../../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| H.264 High 480×480, testsrc2 | Native 480×480 | Kawakami h264_dec, row reconstruction on core 1, two-slot presenter, 40 MHz | Unpaced | 6.111 native | 60/60 shown, 60/60 CRCs | In the stage split file | [Matched decoders](../../results/s31/h264-matched-decoders.md) |
| HEVC Main 320×192, Big Buck Bunny | Scaled to 480×480 | FFmpeg, two wavefront threads | Unpaced | 11.017 | 300/300 displayed, 300/300 CRCs | In the stage split file | [HEVC workers](../../results/s31/hevc-workers-and-transform.md) |
| HEVC Main 480×480, Big Buck Bunny | Native 480×480 | FFmpeg, two wavefront threads | Unpaced | 5.962 | 300/300 displayed, 300/300 CRCs | In the stage split file | [HEVC workers](../../results/s31/hevc-workers-and-transform.md) |
| VP9 384×216 with AAC | Scaled to 480×480 by the PPA | VP9 player | 15 fps source with audio | 15.00 over the source duration, 14.93 including startup | 9,000 / 9,000 shown, 0 audio underruns | Decode 44.25, pack 4.56<br>PPA conversion + scale 7.95<br>LCD submit 2.86, wait 23.76 | [Paced VP9](../../results/s31/vp9-paced-playback-with-audio.md) |
| VP9 256×256 with AAC | Scaled to 480×480 by the PPA | VP9 player | 15 fps source with audio | 15.00 over source duration, excluding startup | 9,000 / 9,000 shown, 0 audio underruns | Decode 48.28 (conversion, scale and LCD wait unmeasured separately) | [Paced VP9](../../results/s31/vp9-paced-playback-with-audio.md) |
| VP9 320×192 with AAC | PPA conversion and scaling to 480×480 | VP9 player | 15 fps source with audio | 14.995 over the source duration, excluding startup | 8,997 / 9,000 shown, 0 audio underruns | Decode 45.87, LCD wait 23.75 | [Paced VP9](../../results/s31/vp9-paced-playback-with-audio.md) |
| VP9 288×288 with AAC | Scaled to 480×480 by the PPA | Ten-loop PPA playback set (evidence key `288x288-s5`) | 15 fps source with audio | 14.46 over source duration, excluding startup | 8,677 / 9,000 shown, 0 audio underruns | Not measured | [Per-loop counts](../../results/s31/vp9-playback.csv) · [Paced VP9](../../results/s31/vp9-paced-playback-with-audio.md) |
| VP9 288×288 with AAC | Scaled to 480×480 by the PPA | Paired input-buffer study, five loops each in PSRAM and internal SRAM (evidence key `82b`) | 15 fps source with audio | 14.25 over source duration, excluding startup | 8,552 / 9,000 shown, 0 audio underruns | Timed separately for each buffer placement | [Paired loops](../../results/evidence/s31/vp9-82ab.log) |

**Pictures smaller than the panel**

| Input | Output | Presenter or pipeline | Pacing | Shown FPS | Frames | Stages, ms/frame | Source |
|---|---|---|---|---:|---|---|---|
| H.264 High 400×400, Big Buck Bunny | Centered 400×400 | FFmpeg four-pixel luma filters, 80 MHz, 16-row stripes | Unpaced | 25.6115 to 25.6236 | Two 60-frame passes and 60 distinct CRCs per install | Decode 29.080, scale 0, LCD wait 3.442. Conversion was not timed separately. | [Panel table](../../results/panel.csv) |
| H.264 High 480×270, Big Buck Bunny (`_b2`) | Centered 480×270 | FFmpeg four-pixel luma filters, 80 MHz, 16-row stripes | Unpaced | 28.4973 to 28.5099 | Two 60-frame passes and 60 distinct CRCs per install | Decode 27.058, scale 0, LCD wait 2.862. Conversion was not timed separately. | [Panel table](../../results/panel.csv) |
| H.264 High 320×320, Big Buck Bunny (`_b2`) | Centered 320×320 | FFmpeg four-pixel luma filters, 80 MHz, 16-row stripes | Unpaced | 33.7188 to 33.7442 | Two 60-frame passes and 60 distinct CRCs per install | Decode 22.893, scale 0, LCD wait 2.224. Conversion was not timed separately. | [Panel table](../../results/panel.csv) |
| H.264 High 340×340, Big Buck Bunny | Centered 340×340 | FFmpeg four-pixel luma filters, 80 MHz, 16-row stripes | Unpaced | 15.9938 to 15.9949 | Two 60-frame passes and 60 distinct CRCs per install | Decode 18.985, scale 0, LCD wait 0.113. Conversion was not timed separately. | [Panel table](../../results/panel.csv) |
| Motion JPEG 480×320 | 480×320 aspect fit, not full panel | Hardware JPEG decoder, two frame slots, presentation worker on the other core | Unpaced | 15.456 | All 150 pictures per pass, two timed presentation passes | Decode 3.07, conversion 30.38, scale and pack 14.04, LCD submit and wait 20.24 | [Hardware JPEG](../../results/s31/hardware-jpeg-to-full-range-rgb565.md) |
| Motion JPEG 320×192 | 480×288 aspect fit, not full panel | Hardware JPEG decoder, two frame slots, presentation worker on the other core | Unpaced | 23.724 | All 48 pictures per pass, two timed presentation passes | Decode 1.58, conversion 12.18, scale and pack 11.70, LCD submit and wait 18.22 | [Hardware JPEG](../../results/s31/hardware-jpeg-to-full-range-rgb565.md) |

Both boards ran both H.264 filter builds in both install orders. The captures do not identify the board for each install. The centred rows give the range across four installs and the stage times for the upper endpoint.

The centred 340×340 fixture decoded faster than 400×400, but preparing its RGB stripes took longer. On the same boot, RGB fill took 38.62 ms/frame at 340×340 and 4.89 at 400×400 in the first pass. The timer includes conversion and other fill work. The capture does not isolate the cause. [Stage counters](../../results/evidence/s31/h264-high/four-pixel-filters/run255-arm2-run249.log)

## Choosing an input

- **About 15 shown FPS with audio at full panel.** VP9 with AAC at 384×216 or 256×256, scaled by the PPA, showed every scheduled frame. 320×192 lost three frames in ten minutes. In the ten-loop PPA playback set, 288×288 showed 8,677 of 9,000 frames at 14.46 FPS over media time, below 15.
- **About 20 shown FPS at native 480×480.** Two measured options: H.264 High through FFmpeg with the IRAM placement at an 80 MHz panel clock, and single-slice H.264 Baseline through esp_h264. Both were measured unpaced, slightly below 20.
- **About 24 shown FPS at full panel.** With 320×320 H.264 Baseline scaled to 480×480, the 48 MHz direct presenter reached 24.075 native shown FPS in the paired configuration and 24.077 in the stock configuration. The pipelined presenter also exceeded 24. These rows are summary only, raw log not archived. H.264 High exceeded 24 only in centred 400×400, 480×270 and 320×320 pictures. [Panel records](../../results/panel.csv)
- **Does not fit at native size:** HEVC Main at 480×480 stayed below 6 shown FPS with two threads. Kawakami h264_dec High at 480×480 stayed below 7.
- **Decode alone is below 15 FPS** for VP9 at 480×320 through FFmpeg, AV1 at 480×320 through dav1d and High at 480×480 through OpenH264, so these inputs cannot reach 15 shown FPS.
- With the standalone firmware alone, the decoder options are esp_h264 (tested on single-slice Baseline) and scalar Kawakami h264_dec. The FFmpeg rows need the companion port.

## Limits and failures

- **esp_h264 passed the single-slice Baseline fixture.** A four-slice 480×480 stream failed on its first IDR with macroblock error 220 and a slice-data error (tinyh264 revision `ad84ebc`). The board reached neither CRC verification nor timing for that stream.
- **A display failure cost one profiling study its rates.** In the decode-stage study the display failed before the first frame, so that study reports decode FPS and native shown FPS as unavailable. The page records that the LCD clock check was corrected.
- **VP9 player start-up failures.** Two boots stopped during statistics-task start-up: the task needed a 4,096-byte stack and the largest free internal block was 2,432 bytes. With the statistics task on a PSRAM stack, PPA setup returned `ESP_ERR_NO_MEM` and the CPU converted and scaled every picture: 8,664 / 9,000 shown.
- **Kawakami h264_dec kernels using the processor’s pixel instructions (PIE).** Nine of eleven core-1 pixel kernels passed qualification. The vertical signed six-tap filter matched C on 2/64 cases and bilinear on 0/64, and both fell back to C.
- **Two-slot display worker with FFmpeg High at native size:** 11.071 → 9.579 shown FPS. Rejected, both arms in one boot.
- **Centered rows are not full panel.** The 400×400, 480×270, 320×320 and 340×340 rows have no native shown FPS.
- **Hardware JPEG** was shown as an aspect-fit picture only. Its RGB565 output met an error tolerance and is not a CRC match.
- **Lower clocks, HEVC at 320×192:** CPU at 240 MHz gave 19.664 decode FPS and PSRAM at 40 MHz gave 19.379, against 25.163 at the stock clocks (one boot per arm).
- **Not measured:** H.263, MS MPEG-4 v3, Theora, WMV1 and WMV2. MPEG-4 Part 2 and MPEG-1 have a repeat 2 value only.
- **Rebuild scope.** FFmpeg rows come from a companion port. dav1d, OpenH264 and hardware JPEG rows have archived evidence only.

## Tuning that mattered

Several of these studies used the order control, candidate, candidate, control (ABBA). Each page gives the order it used.

- **Panel clock from 48 to 80 MHz.** +10.96% shown on native 480×480 Big Buck Bunny High (16.0466 → 17.8048), one boot per arm. The later builds kept the 80 MHz clock. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Two-thread FFmpeg preset with entropy-code placement.** +69.07% shown on native 480×480 testsrc2 High (6.799 → 11.495). The gain applies to the complete preset. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Quarter-pixel prediction kernels in IRAM.** +3.87% shown (18.1210 → 18.8223). CABAC residual decoding in IRAM added +1.18% (17.9381 → 18.1501). [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **`h264_mb.o` compiled at `-O3`.** +0.82% shown (19.4272 → 19.5866). Compiling the motion kernels at `-O3` gave −4.37% shown (17.8084 → 17.0308). Rejected, one boot per arm. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Two wavefront threads for HEVC at native 480×480.** +20.92% shown (4.931 → 5.962), with decode up 40.85%. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Row reconstruction on the second core for Kawakami h264_dec.** +20.28% shown on High at native 480×480 (5.081 → 6.111). [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)

## Tables and evidence

Tables:

- [Board table](../../results/board.csv) · [Panel table](../../results/panel.csv) · [Tuning table](../../results/tuning.csv)
- [Decode table](../../results/s31/decode.csv) · [Serial preset table](../../results/s31/h264-decode-stages.csv) · [CABAC cache and slices](../../results/s31/h264-cache-slices.csv)
- [HEVC clocks](../../results/s31/hevc-clocks.csv) · [VP9 playback loops](../../results/s31/vp9-playback.csv)

Result pages:

- [H.264 High with a matched native presenter](../../results/s31/h264-matched-decoders.md) · [H.264 decode stages](../../results/s31/h264-decode-stages.md)
- [Residual CABAC cache and Baseline slices](../../results/s31/residual-cabac-cache-and-baseline-slices.md)
- 80 MHz H.264 High series: [four-pixel filters](../../results/s31/h264-four-pixel-filters.md) · [four-pixel horizontal](../../results/s31/h264-four-pixel-horizontal.md) · [combined luma filters](../../results/s31/h264-combined-luma-filters.md) · [vertical luma filter](../../results/s31/h264-vertical-luma-filter.md) · [row pair](../../results/s31/h264-fullpel-row-pair.md) · [row copy](../../results/s31/h264-fullpel-row-copy.md) · [column sum](../../results/s31/h264-column-sum.md) · [chroma `-O3`](../../results/s31/h264-chroma8-o3.md) · [macroblock `-O3`](../../results/s31/h264-macroblock-o3.md) · [diagonal half-pixel](../../results/s31/h264-diagonal-half.md) · [chroma alignment](../../results/s31/h264-chroma8-alignment.md)
- [Evidence index for the H.264 High series](../../results/evidence/s31/h264-high/README.md)
- [HEVC workers and transform](../../results/s31/hevc-workers-and-transform.md) · [HEVC CPU and PSRAM clocks](../../results/s31/hevc-cpu-and-psram-clocks.md) · [HEVC and AV1 decode throughput](../../results/hevc-and-av1-decode-throughput.md)
- [Paced VP9 playback with audio](../../results/s31/vp9-paced-playback-with-audio.md)
- [Hardware JPEG to full-range RGB565](../../results/s31/hardware-jpeg-to-full-range-rgb565.md)
- [Codecs by board](../../results/codecs-by-board.md) · [Tested changes](../tested-changes.md) · [Method](../method.md)
