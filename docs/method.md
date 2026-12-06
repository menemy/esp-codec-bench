# How the measurements are made

This page defines the quantities in the result tables, the checks a run must pass, the protocol for comparing two builds, and how the archived evidence is organised. The [contribution rules](../CONTRIBUTING.md) build on it.

## Quantities

| Quantity | Definition |
|---|---|
| Decode FPS | Completed decoder pictures per elapsed second, to the decoder's native output format, with no display attached. The standalone runner's timed-pass count defaults to 20 and may be set from 1 to 20. Archived rows record the count they ran. |
| Native shown FPS | Completed RGB565 pictures per elapsed second with the board driving its panel. It includes decode, colour conversion, scaling where needed and LCD transfer through completion. The picture must fill the native panel, including a smaller picture scaled up to that panel. |
| Shown FPS | The same measurement when the picture does not fill the panel (a centred, smaller rectangle) or when the output geometry of an archived run is not recorded. Where a table has both columns and `panel_status` is `native`, `shown_fps` and `native_shown_fps` are the same number. `panel_status` tells the cases apart. |
| Stage timings | Milliseconds per frame for decode, colour conversion, scaling and LCD wait during presentation. Stages that run on different cores or in DMA overlap, so they do not have to add up to the frame time. Zero means a measured zero or an explicitly bypassed stage. |
| Paced playback | A player that follows an audio or video clock. Its shown FPS is bounded by the source cadence, so the frame counts (shown out of scheduled) say whether the board kept up. |

In a standalone clip record, `shown_pacing=source` means the display pass follows the clip's source frame rate. After each frame transfer, the presenter waits for any time left until that frame's deadline. The elapsed time used for `shown_fps` includes those waits, including the one after the final frame. A rate at the source frame rate, within tick rounding, shows that the presenter kept up. Older records omit `shown_pacing`.

Decode FPS is frames over the elapsed time of the timed pass, which includes opening and closing the decoder, copying each access unit and draining. `decode_mean_ms` averages per-access-unit samples that start after the copy and exclude the drain calls, so `1000 / decode_mean_ms` is higher than decode FPS.

In [results/s3/fixed-vp9-exact-csc.csv](../results/s3/fixed-vp9-exact-csc.csv) the decode rate is 1000 divided by the decode time per frame during paced playback (a decode service rate), not an isolated decode pass.

Decode FPS and decode time during presentation are different measurements: the first is an isolated pass, the second competes with conversion and LCD work for cores, cache and memory bandwidth.

"Native output format" matters when decoders are compared. In the standalone firmware the timed pass of Kawakami h264_dec leaves the picture in the decoder's packed format and converts to I420 only in the verification and display passes, while esp_h264 and the Motion JPEG backends produce their planar output inside the timed pass. [Runner](../firmware/main/bench.c)

## Exact output

For a decode rate, the output must pass the study’s verification test. This is a reference CRC for every frame in a full check or for each specified frame in a sampled check. Hardware JPEG studies that use an RGB error tolerance report that limit with the result.

- The host reference is FFmpeg. For each visible frame, in display order, it produces a CRC32 over the visible Y, U and V samples, excluding stride padding. [Host check](../host/check.py)
- The fixture manifest records the SHA-256 of the compressed stream and the reference CRC of every frame. Result tables that have an input-digest column (`sha256`, `fixture_sha256` or `packet_sha256`) identify the input by that digest. These tables do not: `results/s31/h264-cache-slices.csv` (clip name and `input_size`), `results/p4/captured-high-frame-crc.csv` (frame index and CRC32), `results/p4/h264-tuning.csv` (`input_size`, `input_fps` and `fixture_scope`), `results/s3/fixed-vp9-exact-csc.csv`, `results/s3/qspi-vp9-stages.csv` and `results/s31/vp9-playback.csv` (size and capture path), `results/s3/player.csv` (codec and sizes), `results/evidence/p4/presentation/serial-modes.csv` and `corrected-serial-modes.csv` (clip name), and `results/evidence/p4/libvpx-dsp/host-scalar.csv` and `host-main-scalar.csv` (a probe id and a CRC, not a stream digest).
- The firmware decodes the clip in a separate verification pass and compares every frame with the manifest. A run with one mismatch is a decoder bug report, not a result.
- Some archived studies checked a sample of frames instead of all of them. Their pages say how many (for example 12 of 1,440 in the paced H.264 study on ESP32-S3).
- Motion JPEG on the ESP32-C3 is checked differently. The fixture keeps three reference tables per clip, one for each decoder and one computed independently, and they share no frame CRC: the decoders are not bit-exact with each other. Each run is compared with the table of its own decoder, so a match shows that the board reproduced that decoder's recorded output, not agreement with another decoder. [Reference tables](../fixtures/c3-mjpeg/reference.json)

## One boot of the standalone runner

For each clip that passes the initial checks, the firmware runs warm-up passes, the timed passes, one verification pass and, in display builds, one presentation pass. It prints one line per event on the UART:

```text
H264BENCH,1,begin,board=...,idf=...,backend=...,clips=...,elf_sha256=...
H264BENCH,1,clip,clip=...,sha256=...,backend=...,version=...,status=ok,passes=20,expected=...,decoded=...,crc_checked=...,crc_mismatches=0,fps=...,shown_fps=...,shown_pacing=source,panel_status=ok,...
H264BENCH,1,summary,clips=...,ok=...,unsupported=0,errors=0
```

If either check below fails, the runner prints the status in the clip record and runs no pass for that clip.

- `invalid_fixture` means the fixture index or picture geometry failed validation. The runner checks the frame count against the offset and CRC tables, verifies that access-unit offsets increase and stay within the stream, and checks access-unit sizes and parameter spans. The frame rate must be positive and the decoder must support the picture dimensions.
- `sample_overflow` means the number of timing samples (frames × timed passes) exceeds the counter's range, or the buffer size in bytes exceeds the range of `size_t`. The runner checks both limits before allocating the sample buffer.

The collector ([board.py](../scripts/board.py), [records.py](../scripts/records.py)) turns a capture into a JSON receipt only when all of the following hold:

- in a live run, the SHA-256 of the running ELF, printed by the firmware, equals the ELF in the build directory;
- every clip of the manifest is present once, with the manifest's SHA-256 and the expected backend;
- all frames were CRC-checked with zero mismatches;
- in a live run, at least 20 timed passes ran. The decoded count equals frames times passes, and nothing was dropped, failed or left unattempted;
- in a display build the panel reported success and showed every frame;
- `native_shown_fps` is written only when the output rectangle equals the full native panel of the target (466×466 on the ESP32-S3 preset, 480×480 on the ESP32-S31 preset, 320×480 on the standalone ESP32-P4 preset).

`H264_BENCH_PASSES` in [Kconfig.projbuild](../firmware/main/Kconfig.projbuild) is how many timed passes the firmware measures in one boot. The range is 1 to 20 and the default is 20. Warm-up, the verification pass and the presentation pass are extra and are not included in `passes` ([bench.c](../firmware/main/bench.c)). Archived mode re-reads an existing capture. It accepts a record without a running ELF digest and a record with fewer than 20 timed passes, and it keeps every frame-count and CRC check. A new result needs a live run with at least 20 timed passes. The Kconfig range stops at 20, so a live receipt from this tree is 20.

That 20-pass minimum is the collector's rule for a new result. Archived sweep rows keep the count they ran, in `passes`. Of the 270 rows in `results/board.csv`, 145 have 20, 123 have 8 and 2 have 1 (both Waveshare ESP32-P4). `results/evidence/c3/mjpeg/boots.csv` has 8 rows at 20. `results/evidence/p4/vp9-bbb/boots.csv` has 4 rows at 20. `results/evidence/p4/av1-300/boots.csv` and `results/evidence/p4/vp9-300/boots.csv` have 4 rows each at 8. `results/examples/p4-bbb/result.csv` has one row at 20. No other results table has a `passes` column.

`scripts/smoke.sh` is the board-free check. It runs `python3 -m unittest discover -s tests -v` inside the `espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91` container, builds the three native display images with that image, compares their dependency locks with `firmware/locks/`, and generates fixtures through the encoder image `esp-codec-encoder:9.0.2` (`scripts/encoder.sh`). It does not call host `python3`. A host that has Python can run the same unittest command itself; that is a separate step from the script.

## Comparing two builds

Use the following boot order for a new speed comparison on one physical board.

1. Build the control (A) and the candidate (B) from the same fixture, toolchain and board preset. Record both ELF hashes.
2. Flash and measure in the order A, B, B, A, each in its own boot. The order cancels a linear drift such as temperature.
3. Keep the fixture hash, clocks, thread count, display mode, pacing and audio fixed unless one of them is the variable under test.
4. For a speed comparison, verify both arms with the same output check.
5. Report all four boot values and the difference between the arm means.

For each arm, use one rate per boot of the same image, clip and configuration. The boot-to-boot spread is (maximum − minimum) / mean of those rates, expressed as a percentage. With repeated boots in both arms, compare the percentage difference between their means, relative to the control, with the larger arm spread. If the magnitude of the difference exceeds that spread, a faster candidate with exact output on the checked frames is **Kept** and a slower candidate is **Rejected**. Otherwise the rate difference is **Inconclusive**.

For comparisons without repeated boots in both arms, state which case applies: one boot per arm, both arms in one boot, or one pooled rate per arm without per-boot values. If only one arm was repeated, give both boot counts. The threshold is five times the largest spread for that metric recorded on that board. ESP32-C3 borrows the largest decode spread recorded on the other boards, giving it a threshold of 11.246%. At or above the threshold, the direction of the change determines the rate verdict, but its magnitude has no boot-to-boot error bar. Below the threshold, the verdict is **Inconclusive**. Timed passes and playback loops within a boot cannot establish replication. If their spread covers the difference, the verdict is **Inconclusive**.

Wrong output, failed sync, dropped frames or a stated cost that outweighed a gain can also make a change **Rejected**. An **Inconclusive** row says if the change stayed in later builds. **Kept (correctness fix)** means a change repaired wrong output and stayed in later builds regardless of rate. The row reports the rate cost and does not count it as a speed gain. **Informational** means a measurement with no control arm.

See the [threshold table and its source boots](tested-changes.md#one-boot-and-pooled-rate-thresholds) and the [recipes](recipes.md).

## Boards, repeats and boots

- Tables name the board model. Where two boards of one model were measured they are `repeat-1` and `repeat-2`. Values from different repeats are separate observations and are not pooled unless a page says so. The two boards do not always agree, and the tables show both values.
- A boot label (`boot-1`, `repeat1`, `soak1`, `confirm`) names one power-up of one board within a study. The study page explains the labels it uses.
- Cross-board tables are not rankings. The boards have different panels and were measured with different input sizes. Each cell names its input.

## Evidence

```text
results/
  README.md              index of pages and tables, column guide
  board.csv              decode and display records for ESP32-S3, ESP32-S31 and ESP32-P4
  panel.csv tuning.csv   presentation and tuning records
  host.csv               host reference checks
  s3/ s31/ p4/           study pages and tables per chip
  evidence/<chip>/...    UART captures, per-boot tables, memory maps
  examples/p4-bbb/       a worked archival result
  receipt-sha256.txt     SHA-256 manifest for the archived evidence
```

- In `board.csv` and the study tables, paths in the `capture`, `uart` and `source_report` columns are relative to `results/`. In the per-study `boots.csv` files under `results/evidence/p4/`, the `uart` cell is the sibling log name in that directory (for example `control-1.log` or `O2-boot1.log`), not a path from `results/`. No `capture` cell is empty. `results/panel.csv` and `results/tuning.csv` have no capture column: their rows are traced through the study pages, and 28 panel rows and the three emulator rows of the tuning table have no archived capture. Where a study has no raw log, its page says "raw log not archived".
- `receipt-sha256.txt` covers the files under `evidence/`, the local results files linked from results pages, and captures referenced by the indexed tables. The worked example’s compressed bitstream is checked separately against the SHA-256 of its decompressed payload.
- The captures are UART extracts. Host timestamps and firmware build-time lines were removed. Comment headers and two stage labels were edited. Numeric measurement fields, counters, CRCs and hashes retain their captured values.
- Evidence keys such as `run 204`, `pass 1` and `arm 2` identify a flashed package and a boot. They match file names and table cells and have no other meaning. Within one run, `arm1` is the image measured first and `arm2` the image measured second, so a pair of runs with the images swapped covers both orders.
- A ten-character hexadecimal suffix in a capture name is a capture id. Numbered names (`capture-01`, `receipt-03`, `s2-boot-4`) order the captures of one study.
- `results/examples/p4-bbb/` is a worked archival result. It has the bitstream, manifest, sdkconfig, UART log, CSV row and a JSON file. It has no firmware commit (`source_revision` is empty) and no dependency lock. The UART log uses the earlier `BENCH_BOOT`, `BENCH_CLOCK`, `BENCH_PASS` and `BENCH_END` records. The JSON file is not the receipt written by `scripts/records.py`.
- Archived captures come from several firmware builds. This repository's standalone runner prints `H264BENCH` with `variant=standalone` ([bench.c](../firmware/main/bench.c)), and [records.py](../scripts/records.py) parses that tag. Companion builds print `H264BENCH` as well. Of the `variant=` records in archived `.log` files, 2,008 are `experiment`, 196 are `stock`, 149 are `tuned` and 90 are `standalone`, including backends such as `ffmpeg`, `libvpx` and `dav1d` that this tree's firmware does not print. Some of those logs also print `H264LCD`. Other tags come from companion player builds that are not in this repository. The glossary says which of them have a documented field list.
- `idf=v6.1.1-dirty` in a capture means the build used ESP-IDF v6.1.1 with local changes to the tree.

### Glossary

The [comparison rules](#comparing-two-builds) define the verdicts and boot-to-boot spread.

| Label | Meaning | Where it is defined or printed |
|---|---|---|
| `H264BENCH` | One UART line per event (`begin`, `clip`, `summary`, `error`). This tree prints `variant=standalone`. Archived companion logs use the same tag with other `variant` and `backend` values. | [bench.c](../firmware/main/bench.c), [records.py](../scripts/records.py) |
| `BENCH_BOOT`, `BENCH_CLOCK`, `BENCH_PASS`, `BENCH_END` | Positional records of the landscape P4 example. `BENCH_BOOT` is canvas width, height and silicon revision in hundredths. `BENCH_CLOCK` has three payload fields: CPU frequency in Hz, PSRAM clock in MHz, and a third field whose meaning is unrecorded (`0` in the archived record). `BENCH_PASS` is clip, decoder, presenter (0 decode, 1 CPU, 2 PPA), rotation, repetition, scheduled, decoded, shown, checked, mismatches, CRC verdict, elapsed µs, packing, CSC, scaling, LCD fence, presenter core mask and decoder caller core. `BENCH_END` is `ok` on the final line. This tree's `firmware/` does not print them. | [p4-bbb README](../results/examples/p4-bbb/README.md) |
| `WINPASS` | Shown FPS for the Mosaico H.264 High series pools frames and elapsed microseconds from the two timed `WINPASS` records per mode. `fill_us` includes RGB conversion, status overlay or copies, depending on the mode. | [h264-high evidence index](../results/evidence/s31/h264-high/README.md) |
| `TAB5PANEL` | Stage counters in one Kawakami presentation note: `decode`, `slot_wait`, `csc`, `endian`, `ppa`, `pack`, `submit` (LCD submission), `wait` (LCD wait). | [qualified PIE stages](../results/evidence/s31/presentation/kawakami-qualified-pie-stages.md) |
| `H264LCD`, `WINCRC`, `VP9AV`, `J6_PANEL`, `J6_CRC`, `J6_STAGE`, `R9_CRC`, `J3`, `J3PIPE`, `R3`, `J12`, `DG_BISECT`, `PW_BOOT`, `PW_PASS`, `PAIR30_PATH`, `RGB2MODE`, `TAB5KERNEL`, and the other record prefixes in `results/evidence` (`PLAY`, `S3PIE`, `MJPEG`, `VP9`, `JPEG`, `H264LCDPATH`, `MATCHCRC` and similar) | Printed by the companion firmware. The number or prefix distinguishes record formats and has no other documented meaning. | `results/evidence`. Not printed by `firmware/` or parsed by `scripts/` |
| B0 and B2 (`_b0`, `_b2`) | Two groups of archived Big Buck Bunny clips, named by their suffixes. Their B-frame settings are unrecorded. The fixture generators in this repository use `bframes=0` ([generate.py](../fixtures/generate.py)) and `bframes=2` ([pair.py](../fixtures/pair.py)). | [Panel records](../results/panel.csv) |
| EE, SIMD, PIE | EE denotes Espressif’s vector instruction extensions for the ESP32-S3 Xtensa cores. SIMD means single instruction, multiple data. PIE denotes the processor instruction extensions used by the ESP32-S31 and ESP32-P4 kernels. | [SIMD measurements](../results/s3/simd-decode-and-display-measurements.md), [kernel qualification](../results/s31/h264-matched-decoders.md) |
| CABAC, LPS, IRAM | In context-adaptive binary arithmetic coding (CABAC), LPS denotes the least probable symbol, the less likely of the two binary values. IRAM is instruction RAM. | [Paced H.264 study](../results/s3/h264-paced-cabac-iram.md) |
| `_s1`, `_s4` | Not parameters of the fixture generators. For `baseline_480x480_30_s1_b0` and `baseline_480x480_30_s4_b0`, the slice study is one slice per picture and four slices per picture. | [slice study](../results/s31/residual-cabac-cache-and-baseline-slices.md) |
| `pin0`, `pin1`, `fd2`, `dual1prio17`, `state-int`, `stock-alloc`, `row-mt2`, `threads1`, `threads2` and the other `+`-separated pieces of a `tuning` cell | Configuration tokens of the companion builds, stored as recorded. The companion build settings behind individual tokens such as `dual1prio17` are unrecorded. Use the linked study for the configuration tested. | [P4 tuning string](../results/board.csv#L59) |
| Tuning strings of the standalone firmware | Built from Kconfig: `pie+row-worker+sram240k+psram-dpb+O2`, `frame+uyvy+i420+internal+wrapper-O2`, `scalar+internal+O2`, `scalar+psram+O2`, `esp-sw`, then `+s31asm`, `+iram` and `+panel` when those options are on. | [bench.c](../firmware/main/bench.c) |
| `scalar, one core`; `P4 PIE with second-core row worker` | The two values of `decoder_configuration`, both for Kawakami h264_dec: scalar code on one core, and PIE kernels with a row worker on the second core (the `pie+row-worker` build). | `results/board.csv`; [bench.c](../firmware/main/bench.c) |
| `flag` `-O2`, `-O3`, `-Os`, `LTO`, `-O2 + LTO` | Compiler flags in the `flag` column of the ESP32-S3 compiler trials. | `results/s3/ffmpeg-compiler.csv`, `results/s3/kawakami-idf.csv`, `results/s3/vp9-idf.csv` |
| Boot id | An integer that the companion firmware printed next to the ELF prefix. Two boots of one image show different values, so it tells boots apart and identifies neither a board nor a build. | `results/evidence/s31/presentation/*.md` |
| `sizeESP-ROM:esp32s3-20210327` | A capture artefact: in 39 logs the ROM banner follows the image-segment `size` field without a newline. The lines are kept as captured. | 39 logs under `results/evidence` |
| `main_task: Returned from app_main()` | The standalone runner emits the whole `begin` record in one write. On Waveshare P4 the Kawakami worker waits for the main task to exit first. In 34 archived `begin` lines the main-task message shared the UART line. In 30 it followed the complete record. In 4 it interrupted the ELF digest, whose remaining digits appeared on the next line. `scripts/records.py` strips the message in both cases and rejoins an interrupted digest before checking the record. | [Split ELF hash](../results/evidence/p4/bbb-paired/control-1.log) |
| `source=None` | One archived clip line of a companion build (`variant=experiment`) carries no source name. Kept as captured. | [capture-06.log](../results/evidence/s31/decode/capture-06.log) |
| `Project name: s3_codec`, `kawakami_guest` | `s3_codec` is the project name of a companion firmware build, printed in the boot banner of 42 evidence logs. `kawakami_guest IDF v6.1.1` is the `firmware` cell of the three emulator rows of `results/tuning.csv` (guest cycle counts). The firmware in this repository is `h264_bench`. | those logs; [emulator replay](../results/how-to-reproduce-a-row.md#emulator-replay); [CMakeLists.txt](../firmware/CMakeLists.txt) |
| `firmware` column | The label of the flashed image, recorded with the capture. Labels tell builds apart and are not descriptions: a substring such as `-og`, `-o2`, `-o3` or `o2idf` is not a recorded compiler setting. Compiler flags are in the `flag` column of the compiler trials. | `results/board.csv` |

## What can be rebuilt from this repository

| Rows | Source | Rebuild |
|---|---|---|
| Kawakami h264_dec and esp_h264 decode on ESP32-P4, ESP32-S3 and ESP32-S31; the portrait presenter; Motion JPEG on ESP32-C3 | [firmware/](../firmware), [patches/](../patches) | Yes. Decode replays: [quick start](../README.md#quick-start-on-a-waveshare-p4), [reproduce a row](../results/how-to-reproduce-a-row.md) |
| Landscape ESP32-P4 fixture | [fixtures/generate.py](../fixtures/generate.py), [example encode recipe](../results/examples/p4-bbb/encode.sh) | The landscape fixture can be regenerated |
| Landscape presenter for the full-panel native shown rate (12.275 FPS) | Not in this tree | No. That shown rate cannot be rebuilt. The current portrait presenter draws the 480×320 input at 320×212 |
| FFmpeg and libvpx rows | Companion ports pinned in the reproduction guide | Decoder sources yes, player firmware no |
| dav1d, OpenH264 and hardware JPEG rows | Archived evidence only | No |

Limits to keep in mind when reading the tables:

- Of the 270 rows in `board.csv`, 234 have no `source_revision` and 233 have no `elf_sha256`: they predate those columns. Where `source_revision` is filled in for an archived row, it names a development revision that is not part of this repository's history. The ELF hash and the capture are the identity of such a row.
- The standalone presenter reports aggregate shown FPS and has no per-stage timers. Stage splits come from instrumented companion builds.
- The landscape ESP32-P4 measurements used a presenter that is not in the standalone firmware, which opens a 320×480 portrait canvas. The landscape fixture can be regenerated. The landscape presenter that produced the full-panel native shown rate (12.275 FPS) is not in the tree, so that shown rate cannot be rebuilt. The current portrait presenter draws the 480×320 input at 320×212. The decode replays that the tree supports are the [quick start](../README.md#quick-start-on-a-waveshare-p4) and [how to reproduce a row](../results/how-to-reproduce-a-row.md).
- [fixtures/generate.py](../fixtures/generate.py) defines synthetic H.264 matrices for `esp32c5` and `esp32c6`. [scripts/build.py](../scripts/build.py) has no firmware target for those chips. Its targets are `esp32c3`, `esp32p4`, `esp32s3` and `esp32s31`, and the tree has no sdkconfig or dependency lock for C5 or C6.

## Inputs

| Label | Content | Redistributed |
|---|---|---|
| `testsrc2` | FFmpeg's synthetic test pattern, generated by [fixtures/generate.py](../fixtures/generate.py) | Generated locally |
| `bbb` | Excerpts of Big Buck Bunny, © Blender Foundation, CC BY 3.0, encoded by the fixture generator | Recipe and hashes; one excerpt in [the worked archival result](../results/examples/p4-bbb/README.md) |
| `bbb+youtube`, `yt_*` | Big Buck Bunny as encoded by YouTube (H.264, VP9 and AV1 renditions), used as streams from a production encoder | No: identified by SHA-256 only |
| Captured High stream | One privately captured 480×480 H.264 High stream, used on ESP32-P4 as a correctness test | No: frame CRCs and timings only |

A gain measured only on `testsrc2` is labelled synthetic. Claims about film content need a run on a film fixture.
