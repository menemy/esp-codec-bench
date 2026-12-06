# Contributing to the ESP codec benchmark

A result should let another contributor rebuild the firmware, identify the exact compressed input, check every decoded frame and repeat the measurement on the same board. The [P4 quick start](README.md#quick-start-on-a-waveshare-p4) goes from an empty output directory to a checked JSON result and its raw UART log.

## Rules

The [measurement method](docs/method.md) defines the quantities and the checks. A new submission is accepted when it follows these rules:

1. **Exact output.** Every visible frame matches the host reference CRC (for Motion JPEG, the reference table of the decoder under test). A run with a mismatch is a decoder bug report, not a result.
2. **Identified input.** The compressed stream is named by its SHA-256 and comes with a generator recipe or a redistributable source and its licence.
3. **Identified firmware.** Submit the JSON receipt that `scripts/records.py` writes, the raw UART log, and the resolved sdkconfig and `dependencies.lock` as files beside the receipt.

   - **Top-level fields.** `kind`, `idf`, `supplied_elf_sha256` and `rows`. The receipt includes `running_elf_sha256` when the UART begin record contains `elf_sha256`. When saving a raw log, `scripts/board.py` also adds `raw_boot_offset`.
   - **Each row.** `clip`, `sha256`, `target`, `backend`, `version`, `tuning`, `fps`, `shown_fps`, `panel_status`, `passes`, `decoded`, `shown`, `crc_checked` and `crc_mismatches`.
   - **Display pacing.** The collector copies `shown_pacing` from the UART clip record into the receipt row when present. The value `source` means the runner uses the clip's frame rate for display pacing. Rows from older records omit the field.
   - **Conditional display fields.** A display row with reported geometry includes `panel_w`, `panel_h`, `draw_x`, `draw_y`, `draw_w` and `draw_h`. It also includes `native_shown_fps` when the output rectangle fills the target’s native panel.

   The UART clip line carries `expected`, `dropped`, `failed` and `unattempted`. The collector checks those four and does not copy them into the receipt. The sdkconfig is not a receipt field. When the firmware Git commit was recorded, it is the CSV cell `source_revision`.

4. **Complete replay.** At least 20 timed passes, every picture decoded, none dropped, failed or unattempted.
5. **Native means full panel.** Native shown FPS is reported only when the picture fills the native panel. A centred smaller picture is "shown at source size".
6. **Speed claims are paired.** Control and candidate run in the order A, B, B, A in four boots on one board, with exact output in both arms. Report every boot and the spread between boots. A gain measured only on `testsrc2` is labelled synthetic.
7. **Failures are results.** A rejected change or a failed configuration is recorded with its numbers.
8. **Raw evidence travels with the row.** Captures go under `results/evidence/` or `results/examples/`, and their hashes into `results/receipt-sha256.txt`.
9. **No private data in evidence.** Name the board by model and hardware revision only. Remove host names, user names, home paths, network names and addresses, serial numbers, MAC addresses and wall-clock timestamps from captures before you submit them, and say that the capture is an extract. Do not submit streams you cannot describe publicly.
10. **Signed, focused commits.**

These rules are the bar for a new submission. Archived rows record their own pass counts, frame-check counts and boot orders. A row already in the tables is not a claim that it ran 20 passes, checked every frame or used an ABBA order.

## Run your board and submit a result

On a clean Linux host with Git and Docker, clone the release and build the host encoder once. Use the [P4 quick start](README.md#quick-start-on-a-waveshare-p4) for Waveshare. For S3 or S31 start here, then follow the block for your board. These recipes create fresh fixtures with the native Docker architecture. Exact historical replays use the [amd64 encoder and pinned-hash checks](results/how-to-reproduce-a-row.md#p4-matched-high-s3-scalar-high-and-s31-baseline). Each build needs a fresh project directory. The three native recipes use the checked-in ESP-IDF v6.1.1 component locks for P4 display with Kawakami h264_dec, S3 display with esp_h264 and S31 display with esp_h264. Other target, mode and decoder combinations resolve dependencies from their own manifests. [Preset locks](firmware/locks)

```sh
git clone https://github.com/menemy/esp-codec-bench.git
cd esp-codec-bench
docker build -t esp-codec-encoder:9.0.2 -f docker/encoder.Dockerfile docker
```

**TriviaPOD (S3).** Set `PORT` to the USB Serial/JTAG persistent by-id path of the dedicated board on the Linux USB host. Flashing writes its partition table and app. Press reset after the collector prints **Listening**.

```sh
PORT=/dev/serial/by-id/your-board
scripts/encoder.sh python3 fixtures/generate.py --target esp32s3 --size 466x466 --profile baseline --fps 15 --output out/s3-native
scripts/encoder.sh python3 host/check.py out/s3-native/manifest.json out/s3-native/baseline_466x466_15.h264
scripts/docker-build.sh esp32s3 display esp out/s3-native out/s3-native-project
docker run --rm --device "$PORT:/dev/ttyBENCH" -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 idf.py -C out/s3-native-project -p /dev/ttyBENCH flash
python3 -m venv out/serial-env
out/serial-env/bin/python3 -m pip install pyserial==3.5
out/serial-env/bin/python3 scripts/board.py out/s3-native-project out/s3-native/manifest.json "$PORT" --require-native --raw-log out/s3-run1.log > out/s3-run1.json
```

**Mosaico (S31).** The packaging example targets the 16 MiB partition layout of the measured board ([partition table](firmware/partitions_mosaico.csv)). Build the 480×480 single-slice Baseline workload:

```sh
scripts/encoder.sh python3 fixtures/generate.py --target esp32s31 --size 480x480 --profile baseline --fps 15 --output out/s31-native
scripts/encoder.sh python3 host/check.py out/s31-native/manifest.json out/s31-native/baseline_480x480_15.h264
scripts/docker-build.sh esp32s31 display esp out/s31-native out/s31-native-project --esp-tuned
```

Install Python 3.10+ with venv support on the USB host. Use the release of the vendor CLI pinned below. Its utilities submodule at `be151ae047014e79a9c7ae0092dd203844499003` supplies the system-update packager and locked Python requirements. The package uses the built app and the matching partition table. [Vendor CLI and device setup](https://github.com/esp-mosaico/esp-mosaico-vibe/tree/3f64baac7ccab2c39a7d1ddc2312eda2e9135e77)

```sh
git clone https://github.com/esp-mosaico/esp-mosaico-vibe.git out/mosaico-vibe
VIBE="$PWD/out/mosaico-vibe"
git -C "$VIBE" checkout --detach 3f64baac7ccab2c39a7d1ddc2312eda2e9135e77
git -C "$VIBE" submodule update --init submodule/esp-mosaico-utils
python3 -m venv out/iris-env
PY="$PWD/out/iris-env/bin/python"
"$PY" -m pip install -r "$VIBE/submodule/esp-mosaico-utils/ESP-Iris/components/esp_iris/tools/requirements.lock"
"$PY" scripts/package-mosaico.py out/s31-native-project "$VIBE" out/s31-native.irisfw
```

The standalone benchmark does not implement the Mosaico product’s ESP-Iris startup and update-health hooks. The bundle above is a packaging artifact. A retained-Vibe installation requires those hooks and a verified recovery and acceptance run. In recovery mode, check that the live device inventory reports partition-sector SHA-256 `7acbfa5a30ef1c4b063d2b21ef5b6466397624d71d3cc76949c629abc27b002c` for this layout. For an integrated application, supply its verified .irisfw path as the argument to the vendor CLI’s --bundle option. The pinned CLI accepts the project argument for discovery and rejects it for a prebuilt bundle. [Vendor update implementation](https://github.com/esp-mosaico/esp-mosaico-utils/blob/be151ae047014e79a9c7ae0092dd203844499003/mosaico-tools/tools/mosaico_cli/commands.py) · [Platform health implementation](https://github.com/esp-mosaico/esp-mosaico-utils/blob/be151ae047014e79a9c7ae0092dd203844499003/ESP-Iris/components/esp_iris/src/esp_iris_platform.c)

For a board already running a compatible benchmark image, connect to the benchmark’s UART. The recovery transport and application UART can enumerate as different devices. Set `PORT` to the application UART and press reset at **Listening**.

```sh
PORT=/dev/ttyUSB0
docker run --rm --entrypoint /bin/bash --device "$PORT:/dev/ttyBENCH" -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 -c 'source "$IDF_PATH/export.sh" >&2 && exec python3 "$@"' capture scripts/board.py out/s31-native-project out/s31-native/manifest.json /dev/ttyBENCH --require-native --raw-log out/s31-run1.log > out/s31-run1.json
```

1. **Check the receipt.** Check that `running_elf_sha256` matches the submitted ELF. Live capture requires the running digest. Archived mode re-reads an existing capture. It accepts a record without a running ELF digest and a record with fewer than 20 timed passes, and it keeps every frame-count and CRC check. A new result needs a live run with at least 20 timed passes. Use `Run(..., archived=True)` for archived replay. Archive-only receipts contain `supplied_elf_sha256`. For a raw capture taken across USB resets, seek to the receipt’s `raw_boot_offset` byte before replaying the accepted connection. The UART clip line is where `passes`, `expected`, `decoded`, `dropped`, `failed` and `unattempted` are printed. With the default pass count and a fixture of N frames, expect `passes=20`, `expected=decoded=20 × N`, and zero dropped, failed and unattempted pictures. The receipt copies `passes`, `decoded`, `crc_checked` and `crc_mismatches`. It does not copy `expected`, `dropped`, `failed` or `unattempted`. The separate verification pass must check all N visible I420 CRCs in order with zero mismatches. In the display pass expect `panel_status=ok`, N completed presentations and positive decode and shown FPS. Confirm the actual output fills the named native panel. The stock presenter centers smaller inputs. Record such a run as “shown at source size” and add a full-panel run before reporting native shown FPS. [Firmware passes](firmware/main/bench.c) · [Collector checks](scripts/records.py)

2. **Submit the row and its evidence.** Open a **New benchmark result** issue with the receipts below, or submit a PR with a standalone hardware row in [results/board.csv](results/board.csv). Copy its header verbatim into the submission’s `result.csv`, then append the same data row to the central CSV. Use a path relative to `results/` for `capture` and the full firmware Git commit for `source_revision`. Use the dedicated codec CSV for a companion-firmware experiment. Place each new submission’s recipe, manifest, resolved sdkconfig, generated ESP-IDF `dependencies.lock`, UART and JSON together under `results/examples/<board>-<workload>/` and link them from the row or result guide. For a new focused comparison, store per-boot logs under `results/evidence/<comparison>/`. [Archived landscape UART and fixture](results/examples/p4-bbb/README.md). Match the existing column names, numeric units and missing-value convention. One row per capture and clip. `(capture, clip)` identifies a row; rows that share clip, build and output mode are repeated boots. A `decode_failed` row leaves its rate and time cells blank. `NA` occurs only in `shown_fps` of `results/board.csv`. [Result column guide](results/README.md)

| Include with each result | What to record |
|---|---|
| Board and clocks | Board model and hardware revision, ESP chip and silicon revision, CPU MHz, PSRAM type and MHz, flash mode and MHz, LCD bus and MHz. Identify clock readback versus configured values. |
| Firmware | Repository commit in the CSV cell `source_revision` (the receipt has no commit field), exact ESP-IDF version or revision, decoder name and revision, compiler flags, patches, number of decode threads and row workers, presenter configuration, and the resolved sdkconfig file. Include the full SHA-256 of the flashed ELF. The collector stores that digest as `supplied_elf_sha256` and, when the UART begin line printed it, `running_elf_sha256`. The `dependencies.lock` is a file beside the receipt, not a key inside it. Flash and collect from the same build directory. |
| Fixture | Manifest, exact generator command, compressed file SHA-256, source and license, codec/profile, dimensions, cadence, frame count and encoder version. Identify synthetic testsrc2, Big Buck Bunny (BBB) or captured content. |
| Correctness and throughput | On the UART clip line, for a new submission: expected and completed frames across 20 timed passes, and dropped, failed and unattempted. On the receipt: `passes`, `decoded`, checked CRC count out of N, and mismatches. Also decode FPS, native shown FPS, panel size and output rectangle, shown count, drops, pacing and audio state. Archived rows record their own counts. |
| Presentation costs | Measured ms/frame for decode during presentation, CSC, scale, LCD submission and wait through completion. Identify overlap, buffers and accelerator. Label combined timers and bypassed stages. The standalone presenter reports aggregate shown FPS without individual stage timers. Mark those fields unmeasured unless your instrumented replay supplies them. |
| Raw evidence | Attach the boot-through-summary UART log, validated JSON and commands used. Preserve original per-boot counts and digests. A failed CRC or incomplete run belongs in a **Decoder bug** issue with the first failure. |

## Add a board

Start with the nearest [board preset](firmware/boards). Add a named `sdkconfig.<board>` for target, chip revision, PSRAM, flash, console, clocks, board label and partition layout. For a new chip, register its fixture workloads in `MATRIX` (and suite sizes as applicable) in [fixtures/generate.py](fixtures/generate.py). Register native canvas geometry in [the collector](scripts/records.py). Wire the preset into [the build script](scripts/build.py), including pinned panel dependencies. The current selector maps one preset to each chip. For a second board on an existing chip, add a board selector with the existing preset as its default. Carry the board identity through sdkconfig, the presenter and UART validation. Key the expected native rectangle and dependency lock by board as well as target, mode and backend. Generate the new lock with IDF v6.1.1 and verify both presets still build and validate their own geometry.

Implement the panel initialization, pin mapping and physical geometry in the [presenter](firmware/main/presenter.c) or its [LCD driver](firmware/main/status_lcd.c). Follow [presenter.h](firmware/main/presenter.h). Copy decoder-owned pixels before returning, count a picture after the final LCD transfer completes, and drain in-flight work before returning elapsed time. Describe scaling, rotation, RGB565 order and pacing. Document the installation path, especially on boards with recovery partitions. Submit a CRC-checked decode and a native display run, stage timings where measured, and the visible output dimensions.

## Add a decoder backend

Implement [bench_decoder.h](firmware/main/bench_decoder.h) in a backend source file alongside [backend_kawakami.c](firmware/main/backend_kawakami.c) and [backend_esp.c](firmware/main/backend_esp.c).

- Export the decoder name, pinned version and profile capability. The current `decoder_high` flag gates both Main and High. A backend that supports just one of them needs a more specific capability check. Open one context per pass at the requested dimensions. Release partially allocated resources on failure and release the context in `decoder_close`.
- `decoder_frame` receives one writable Annex-B access unit. A null input with length zero asks for one delayed output. Return `BENCH_PICTURE`, `BENCH_NO_PICTURE`, `BENCH_NOMEM` or `BENCH_ERROR` as appropriate. Validate output geometry before reporting a picture.
- For verification and presentation, return the visible I420 Y/U/V plane pointers and byte strides. Keep them valid until the caller has consumed the picture. Handle cropping and padding. The Kawakami h264_dec decode-only path can receive a null output descriptor and skip I420 conversion while still counting pictures.
- Register the backend in [Kconfig](firmware/main/Kconfig.projbuild), the [component build](firmware/main/CMakeLists.txt), [build options and pinned dependencies](scripts/build.py), [firmware reporting](firmware/main/bench.c) and the [receipt validator](scripts/records.py). The validator currently checks the backend against the resolved sdkconfig. Add its identity and capability checks alongside the existing ones.
- Exercise accepted and unsupported profiles, delayed output where applicable, and validation failures. Supply a host-oracle comparison and a hardware result. A codec with different packetization or pixel format also needs a fixture reader and reference suitable for that codec. [Companion-codec fixture generator](fixtures/codecs.py)

## Add a fixture

A fixture directory contains build code. The build includes its `clips.cmake` and compiles its `clips.inc`. Build only directories generated locally with the current scripts in `fixtures/`. Regenerate older directories before building because their indexes lack the embedded stream bounds.

`invalid_fixture` means the runner rejected the index or picture geometry before running any pass. Check the regenerated index and the dimensions supported by the selected decoder.

Use [fixtures/generate.py](fixtures/generate.py) for standalone H.264 inputs. It writes an Annex-B stream, manifest, access-unit index and CMake include files. The manifest records the compressed SHA-256 and each visible I420 frame’s reference CRC32. Start with a generated test pattern or a redistributable clip. For example, to create a BBB fixture and verify it with host FFmpeg:

```sh
scripts/encoder.sh python3 fixtures/generate.py --source bbb --target esp32p4 --row high_480x320_15 --output out/contrib-bbb
scripts/encoder.sh python3 host/check.py out/contrib-bbb/manifest.json out/contrib-bbb/high_480x320_15.h264
```

For a local excerpt, these commands extract the bundled public stream, remux it to a seekable MP4 and generate a fresh portrait fixture. The generator also accepts the elementary `.h264` file directly.

```sh
mkdir -p out/example
gzip -dc results/examples/p4-bbb/bbb_480x320.h264.gz > out/example/bbb_480x320.h264
scripts/encoder.sh ffmpeg -nostdin -v error -r 30 -i out/example/bbb_480x320.h264 -c:v copy out/example/bbb.mp4
scripts/encoder.sh python3 fixtures/generate.py --input out/example/bbb.mp4 --label bunny --start 0.5 --seconds 1 --size 320x480 --profile high --fps 15 --output out/bunny
scripts/encoder.sh python3 host/check.py out/bunny/manifest.json out/bunny/high_320x480_15.h264
```

With `--size`, choose `--profile baseline` or `--profile high`. With `--row`, the row selects the profile. To replay archived Main, run `python3 fixtures/pair.py out/main --group main` with the archived FFmpeg 6.1.1-3ubuntu5 encoder. The recipe checks the pinned compressed bytes and reference CRCs. [Encoder pins](fixtures/pair.json)

The BBB generator checks the source digest and retains Blender Foundation’s CC BY 3.0 credit. For another clip, use the generator’s `--input`, `--label`, `--start` and size or matrix-row options. Include the source URL, author, redistribution license, source hash, excerpt and transformations with the recipe. Preserve any required credit in [NOTICE.md](NOTICE.md). For private footage, provide a shareable reproducer or instructions for a public equivalent.

Submit the reproducible recipe and manifest. Keep generated images, builds and large media under `out/`. A changed encoded hash identifies a new fixture even when its dimensions and name match an old row. The [pinned fixture generator](fixtures/pair.py) verifies exact historical inputs.

## Contribute a fix or optimization

Record the upstream revision, affected board/backend/profile and what changes in the decoding or display path. For an upstream decoder change, put the patch in [patches/](patches), preserve its license headers and credit, and wire its selection into the build. The current Kawakami h264_dec patch options apply to a hash-verified source archive. Link the upstream PR or issue if one exists, and say when the change is local only. Changes to the harness itself can be made directly in its tracked sources.

Dry-check the three optional Kawakami h264_dec patches against their pinned upstream tree from the repository root on Linux. Each command checks an unmodified source tree.

```sh
pin=ff39716a38d238397ec997e4a3437f5976a9f10c
mkdir -p out/kawakami-check
curl -fL "https://codeload.github.com/Hiroki-Kawakami/Tab5-Media-Player/tar.gz/$pin" -o out/kawakami-check/source.tar.gz
echo 'a44899fd972d519ef86588f98f6a4134c3bed7ac39e2f7d865a9f457edd1274f  out/kawakami-check/source.tar.gz' | sha256sum -c -
tar -xzf out/kawakami-check/source.tar.gz -C out/kawakami-check
for patch in cabac-residual-cache idct4-pie dc8-syntax-renorm; do
    patch --dry-run -d "out/kawakami-check/Tab5-Media-Player-$pin" -p1 < "patches/$patch.patch" || exit 1
done
patch --dry-run -d firmware -p1 < patches/esp-h264-s31.patch
```

The S31 patch selects assembly and instruction RAM (IRAM) in the standalone firmware defaults. A decode-only profile can establish decoder cost when its CRCs pass. Leave native shown FPS unmeasured until a full-panel run. A failing control UART documents a correctness bug. Include the corrected run before claiming a fix.

Use a physical board and run **A, B, B, A** in four separate boots. A is the unchanged control and B is the proposed change. Keep the fixture hash, board, clocks, toolchain, thread count, display mode, pacing and audio fixed unless one is the variable under test. Record the distinct ELF hash for each build. For example, after generating the P4 quick-start fixture, build a matched pair:

```sh
scripts/docker-build.sh esp32p4 display kawakami out/quick-fixture out/abba-control
scripts/docker-build.sh esp32p4 display kawakami out/quick-fixture out/abba-cache --patch cabac-residual-cache
```

Flash and collect in ABBA order with a new UART log and JSON name per boot. Include all four rows, 20 timed passes per boot, 100% frame CRC parity for each arm, decode and native shown FPS, stage splits and the spread between repeats. Report size, memory or latency changes when relevant. If the change fixes incorrect pixels, attach the failing control’s raw UART in place of validated JSON and preserve its first mismatch and report the corrected build’s full CRC pass. A speed claim requires correct output from both timed arms. Label gains confined to `testsrc2` **synthetic only**. Claims about BBB or live content need a separate run on that fixture. [Example of synthetic, public-film and captured-video results](results/h264-high-decoder-comparisons.md)

## Code and commits

Keep board-specific settings in the board preset and codec-specific behavior in the backend. Follow the existing C or Python style, preserve license headers and keep unrelated formatting out of the diff. Add a focused regression test when changing the validator, frame checks or behavior a contributor relies on. For each new capture, UART log or source report referenced by a CSV, add its SHA-256 and results-relative path to `results/receipt-sha256.txt`. Run the offline checks from the repository root:

```sh
python3 -m unittest discover -s tests -v
git diff --check
```

The `python3` line above is a host command, for a machine that has Python. `scripts/smoke.sh` does not call host `python3`. It runs the same unittest and builds the three native display images in the pinned ESP-IDF container, compares their `dependencies.lock` files with `firmware/locks/`, and generates fixtures with the encoder image `esp-codec-encoder:9.0.2`. With that encoder image built, run `scripts/smoke.sh` for the full board-free check. It uses fresh output directories.

Use focused commits with a short subject and a cryptographic Git signature (`git commit -S`). A sign-off (`-s`) adds a textual trailer and does not create a signature. Keep a hardware result traceable to its firmware commit. In the PR describe how to reproduce it, link the raw receipts and any upstream work, and state which hardware and output modes you exercised.
