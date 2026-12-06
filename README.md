# Video decoding on ESP32-C3, ESP32-S3, ESP32-S31 and ESP32-P4

The benchmark reports in-memory decode rates on four ESP32 boards and completed frames per second on boards with a display. It covers H.264, HEVC, VP9, AV1, MPEG and Motion JPEG. The archive includes serial (UART) log extracts and per-boot records from standalone and companion firmware. Some panel measurements and emulator trials survive only as summaries. [Evidence coverage](docs/method.md#evidence)

The benchmark includes Hiroki Kawakami's h264_dec from Tab5-Media-Player. [Source and license](NOTICE.md)

The standalone firmware builds Kawakami h264_dec, esp_h264 and the ESP32-C3 Motion JPEG adapters. The panel measurements below used companion presenters. The reproduction guide pins the FFmpeg and libvpx decoder sources. The dav1d, OpenH264 and hardware JPEG rows have archived evidence only. [Rebuild scope](docs/method.md#what-can-be-rebuilt-from-this-repository)

## What is here

| Part | Start at |
|---|---|
| Device research: what each board decodes and shows, and what limits it | [ESP32-C3](docs/boards/esp32-c3.md) · [TriviaPOD (ESP32-S3)](docs/boards/triviapod-esp32-s3.md) · [Mosaico (ESP32-S31)](docs/boards/mosaico-esp32-s31.md) · [Waveshare ESP32-P4 WiFi6 Touch LCD 3.5](docs/boards/waveshare-esp32-p4.md) |
| Results: study pages, tables and raw captures | [results/](results/README.md) |
| Test framework: firmware runner, fixture generator, host reference, collector | [How the measurements are made](docs/method.md) · [firmware/](firmware) · [scripts/](scripts) · [fixtures/](fixtures) · [host/](host) · [tests/](tests) |
| Tuning comparisons | [Recipes](docs/recipes.md) · [Tested changes](docs/tested-changes.md) · [patches/](patches) |
| Contribution rules | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Boards

| Board | Chip | Panel | Measured |
|---|---|---|---|
| ESP32-C3 at 160 MHz, internal RAM | ESP32-C3 | none | Motion JPEG decode |
| TriviaPOD | ESP32-S3 | 466×466 CO5300 | Decode, native display, paced playback with audio |
| Mosaico | ESP32-S31 | 480×480 CO5300 | Decode, native display, paced playback with audio |
| Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 | ESP32-P4 | 320×480 ST7796, landscape 480×320 in the archived presenter | Decode, native display |

## H.264 High on the panel

Shown FPS counts completed RGB565 pictures, including decode, colour conversion, scaling and LCD transfer. A picture that fills the panel counts toward native shown FPS, including when the player scales it up.

| Board and decoder | Input and panel geometry | Native shown FPS | Timing and frame checks | Study |
|---|---|---:|---|---|
| TriviaPOD (ESP32-S3), FFmpeg | 360×360 at 24 fps with audio, scaled to 466×466 | 20.179 pooled, excluding start-up (CRCs sampled on the first 12 of 1,440 frames per boot) | 4,843 of 5,760 shown across four boots, below the 24 fps target | [Paced playback](results/s3/h264-paced-cabac-iram.md#explicit-cabac-lps-branch) |
| TriviaPOD (ESP32-S3), FFmpeg, vector colour conversion ([SIMD](docs/method.md#glossary)) | 466×466 limited range, native size | 7.346 serial, 10.676 on two cores | Unpaced, two timed passes per mode per boot. All 30 frame CRCs matched for both decoded and panel output | [Pipeline comparison](results/s3/decoder-and-display-trials.md#h264-serial-and-two-core-presentation-on-repeat-1) |
| Mosaico (ESP32-S31), FFmpeg | 480×480 Big Buck Bunny, native size | 19.8111 to 19.8139 across four installs | Two 60-frame display passes per fixture. All 60 frame CRCs matched on each of five fixtures per install | [Luma filter study](results/s31/h264-four-pixel-filters.md) |
| Waveshare P4, Kawakami h264_dec | 480×320 Big Buck Bunny, native landscape | **Corrected vertical filter**<br>12.252 serial, corrected two-slot rate not measured<br>**Earlier build** (failed kernel probe in the same log)<br>13.446 serial with eight-row windows<br>21.588 with two frame slots and eight-row windows<br>25.369 with two frame slots, one window per frame and 16-row transfers | Median of 20 passes per mode on one boot. 1,800 transfers per mode, 90/90 YUV CRCs in each guard pass | [Presenter comparison](results/p4/h264-real-video.md#single-window-presentation-at-480320) |

The P4 vertical six-tap filter failed 141 of 192 probe cases. Every other kernel passed 192 of 192. The corrected serial replay used portable C for the vertical filter on the same clip. [Window timings](results/evidence/p4/presentation/window-timings.log) · [Corrected replay](results/p4/h264-real-video.md#timed-replay-with-the-corrected-vertical-filter)

The same four Mosaico installs also showed smaller pictures centred on the 480×480 panel.

| Board and decoder | Big Buck Bunny input and output | Shown FPS at source size | Frame checks | Evidence |
|---|---|---:|---|---|
| Mosaico (ESP32-S31), FFmpeg | 400×400, centred | 25.6115 to 25.6236 | 60 frame CRCs per install | [Panel records](results/panel.csv) |
| Mosaico (ESP32-S31), FFmpeg | 320×320, centred | 33.7188 to 33.7442 | 60 frame CRCs per install | [Panel records](results/panel.csv) |

## Decode throughput by codec

Decode FPS measures pictures decoded in memory without presentation. Input sizes vary between boards and, on Mosaico, between codecs. The full sweep covers 14 codec names in 16 codec/profile rows. Coverage varies by board. [Codecs by board](results/codecs-by-board.md)

The H.264 inputs used the synthetic `testsrc2` pattern except where Big Buck Bunny is named. Waveshare P4 used Kawakami h264_dec with a shortcut for DC-only 8×8 blocks (DC8) and syntax renormalisation for context-adaptive binary arithmetic coding (CABAC). Its rates are means of three boots on `testsrc2` and two on Big Buck Bunny. [Tuning runs](results/p4/h264-tuning.csv) · [Film runs](results/evidence/p4/bbb-paired/boots.csv)

Mosaico repeat 1 and repeat 2 are two boards of the same model. The archived records name the board model and carry no board identifier. Which of the two boards produced a capture was noted when the capture was taken and cannot be checked from the files.

| Codec | TriviaPOD (ESP32-S3), 320×192 | Mosaico (ESP32-S31), 480×480 | Waveshare P4, 480×320. Timed before read-bounds checks were added. The [checked-in patch](patches/dc8-syntax-renorm.patch) has not been re-timed. |
|---|---|---|---|
| H.264 Baseline | 39.15 esp_h264 | esp_h264, 27.61 on repeat 2 and 27.86 on repeat 1 (summary only, raw log not archived) | 55.64 on `testsrc2` · 47.27 on Big Buck Bunny |
| H.264 Main | 16.22 Kawakami h264_dec, scalar, one core | 15.096 and 15.275 FFmpeg | 51.99 on `testsrc2` · 36.08 on Big Buck Bunny |
| H.264 High | 29.63 FFmpeg | FFmpeg, 14.317 on repeat 2 and 14.376 on repeat 1 (summary only, raw log not archived) | 41.24 on `testsrc2` · 33.82 on Big Buck Bunny |

In a separate Mosaico slice test, esp_h264 passed the single-slice Baseline fixture and failed to decode the four-slice fixture. [Slice records](results/s31/h264-cache-slices.csv)

The other codecs used Big Buck Bunny excerpts. Each build in the sweep below ran 8 timed passes.

| Codec | TriviaPOD (ESP32-S3), 320×192 | Mosaico (ESP32-S31), 480×320 unless specified | Waveshare P4, 480×320 |
|---|---|---|---|
| HEVC Main | 11.05 FFmpeg | 7.547 FFmpeg split pipeline at `-O2` (`1-s31-hevc-o2`) | 15.26 FFmpeg |
| HEVC Main, decoder code in instruction RAM (IRAM) | | 10.821 FFmpeg split pipeline (`4-s31-hevc-move-iram`) | |
| VP9 | 18.26 libvpx | 9.924 and 10.491 FFmpeg | 24.89 libvpx (source label `bbb+youtube`) |
| AV1 | 9.68 dav1d | dav1d, 5.017 on repeat 1 (tuning unrecorded) and 5.267 on repeat 2 (`malloc+pin1`) | 14.72 dav1d |
| MPEG-2 | 64.34 FFmpeg | 45.776 and 45.821 FFmpeg, 720×576 | 68.60 FFmpeg |
| Motion JPEG | 56.05 FFmpeg | 58.974 and 59.307 FFmpeg | 65.60 FFmpeg |

Of the 24 board/profile combinations above, 18 include an 8-pass measurement. The Mosaico H.264 captures ran 8 passes where recorded. TriviaPOD and Waveshare P4 H.264 runs used 20. [Board records](results/board.csv) · [Mosaico decode records](results/s31/decode.csv)

Separate Waveshare P4 playback studies measured both decode and full-panel rates. [Board sheet](docs/boards/waveshare-esp32-p4.md) · [HEVC](results/p4/hevc-stages.md) · [VP9, 45 frames](results/p4/vp9-real-video.md) · [VP9, 300 frames](results/p4/vp9-300.md) · [AV1](results/p4/av1-300.md) · [MPEG-2 and Motion JPEG](results/p4/ffmpeg-native.md)

On ESP32-C3, the timed Motion JPEG decoders produced limited-range I420. At 160×160 and 240×240, esp_new_jpeg reached 75.937 and 36.050 FPS, respectively. TJpgDec reached 53.093 and 26.680 FPS on the same clips. The two boot records per decoder are byte-identical and count as one boot. [ESP32-C3 sheet](docs/boards/esp32-c3.md) · [Boot records](results/evidence/c3/mjpeg/boots.csv)

## Paced playback with audio

A paced player follows the audio clock, so its rate is bounded by the source. The frame counts show whether the board kept up. Each row gives the rate over audio or media time, which excludes start-up, and the startup-inclusive rate from first decode to final LCD completion where the records hold it.

| Board | Input, scaled to the full panel | Shown FPS, start-up excluded / included | Shown / scheduled | Evidence |
|---|---|---|---:|---|
| TriviaPOD (ESP32-S3) | VP9 and AAC, 234×234 to 466×466, 15 fps | 15.000 over audio / 14.849 incl. start-up | 5,400 / 5,400 | [Playback log](results/evidence/s3/vp9-234-paced-full-panel.log) · [Tier study](results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| TriviaPOD (ESP32-S3) | VP9 and AAC, 260×260 to 466×466, nearest-neighbour, 15 fps | 14.933 over audio / 14.730 incl. start-up | 4,480 / 4,500, failed audio sync on all five boots | [Playback log](results/evidence/s3/vp9-full-panel-tier-comparison.log) · [Tier study](results/s3/native-motion-jpeg-and-fixed-vp9-tiers.md) |
| Mosaico (ESP32-S31) | VP9 and AAC, 384×216 to 480×480, hardware scaling, 15 fps (`384x216-80b`) | 15.00 over source duration / 14.93 incl. start-up | 9,000 / 9,000 | [Per-loop counters](results/s31/vp9-playback.csv) · [Playback study](results/s31/vp9-paced-playback-with-audio.md) |

## Reading the numbers

- **Decode FPS** is an isolated decode pass. **Native shown FPS** is the whole path to a full-panel picture. On the ESP32-P4 the 480×320 Big Buck Bunny clip decoded at 37.450 FPS and showed 12.275 FPS through a serial presenter with hardware colour conversion: LCD transfer and wait alone took 40.45 ms per shown frame. [P4 stage timings](results/p4/h264-real-video.md)
- New submissions identify the compressed input by SHA-256 and check every visible frame against its reference CRC. Host FFmpeg supplies the reference except for ESP32-C3 Motion JPEG, which uses a table per decoder. Some archived studies sampled CRCs or used an RGB565 tolerance for hardware JPEG.
- New speed comparisons require exact output from both builds and four boots on one board in control, candidate, candidate, control order. If the arm means differ by no more than the larger within-arm spread, the speed comparison is Inconclusive. Archived comparisons with only one boot or one pooled rate per arm use a threshold of five times the largest recorded boot-to-boot spread for that board and metric. Smaller speed differences are Inconclusive. ESP32-C3 borrows the largest decode spread from the other boards. [Comparison protocol](docs/method.md#comparing-two-builds) · [Thresholds](docs/tested-changes.md)
- When comparing rows, match the chip, input hash, profile, decoder threads, panel and pacing. "Decode only" means native shown FPS was not measured.

Definitions, checks and the comparison protocol: [How the measurements are made](docs/method.md). Columns of the tables: [results/README.md](results/README.md).

## Quick start on a Waveshare P4

Start on Linux or macOS with Git, Docker and a dedicated Waveshare P4 connected by USB UART. Use a local Docker context for the builds. The quick start creates a fresh synthetic fixture on the host’s native architecture (amd64 or arm64). Keep its manifest with the measurement.

```sh
git clone https://github.com/menemy/esp-codec-bench.git
cd esp-codec-bench
docker build -t esp-codec-encoder:9.0.2 -f docker/encoder.Dockerfile docker
scripts/encoder.sh python3 fixtures/generate.py --target esp32p4 --size 320x480 --profile high --fps 15 --output out/quick-fixture
scripts/encoder.sh python3 host/check.py out/quick-fixture/manifest.json out/quick-fixture/high_320x480_15.h264
scripts/docker-build.sh esp32p4 display kawakami out/quick-fixture out/quick-p4
```

For a board-free check, run `scripts/smoke.sh` after building the encoder image. It runs the unit tests, checks host CRCs, builds the three native display presets, compares their dependency locks and generates eight companion-codec fixtures.

Expect **30 visible I420 frames matched** from the P4 host check. The Waveshare BSP opens a **320×480 portrait canvas**. This synthetic High fixture fills it at (0,0). A 480×320 landscape input on this presenter draws just 320×212 at (0,134). The archived P4 landscape measurements used different firmware.

On Linux, run `ls -l /dev/serial/by-id/` and set `PORT` to the persistent path for the board’s UART. Flashing writes the bootloader, partition table and application. Keep the build and flash mount at `/bench`. The default 20 timed passes and separate paced display pass run in the same boot.

```sh
: "${PORT:?set PORT to the serial device of the board}"
docker run --rm --device "$PORT:/dev/ttyBENCH" -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 idf.py -C out/quick-p4 -p /dev/ttyBENCH flash
docker run --rm --entrypoint /bin/bash --device "$PORT:/dev/ttyBENCH" -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 -c 'source "$IDF_PATH/export.sh" >&2 && exec python3 "$@"' capture scripts/board.py out/quick-p4 out/quick-fixture/manifest.json /dev/ttyBENCH --require-native --raw-log out/quick-uart.log > out/quick-board.json
```

On macOS, build in the container as above. Docker Desktop keeps the USB serial port on the host, so activate the ESP-IDF Python environment there, set `PORT` to the board’s serial device and run these commands from the repository root.

```sh
(cd out/quick-p4/build && esptool --chip esp32p4 -p "$PORT" --baud 460800 write-flash @flash_args)
python3 scripts/board.py out/quick-p4 out/quick-fixture/manifest.json "$PORT" --require-native --raw-log out/quick-uart.log > out/quick-board.json
```

Press reset once the collector prints **Listening**. Expect 600 decoded pictures, 30 checked CRCs, zero mismatches, 30 shown pictures and a positive `native_shown_fps`. Inspect `panel_w/h`, `draw_x/y` and `draw_w/h` in the receipt. [P4 firmware control](results/p4/firmware-control.md)

The build uses the checked-in ESP-IDF dependency lock for this preset and checks it after building. Save `out/quick-p4/dependencies.lock` and `sdkconfig` with the result. Use fresh build and capture paths on a repeat. [Board preset locks](firmware/locks)

With ESP-IDF v6.1.1 activated on the host and pyserial installed, the same fixture also works without container access to USB:

```sh
python3 scripts/build.py esp32p4 display kawakami out/quick-fixture out/local-p4
idf.py -C out/local-p4 -p "$PORT" flash
python3 scripts/board.py out/local-p4 out/quick-fixture/manifest.json "$PORT" --require-native --raw-log out/local-uart.log > out/local-board.json
```

For the other boards, follow the [TriviaPOD installation and Mosaico build instructions](CONTRIBUTING.md#run-your-board-and-submit-a-result). An [archived landscape P4 result](results/examples/p4-bbb/README.md) includes the CSV, manifest, configuration, UART, JSON and a host check for all 90 frames.

## How to reproduce a result

| Build target | Board preset | Native presentation |
|---|---|---|
| `esp32p4` | Waveshare ESP32-P4 WiFi6 Touch LCD 3.5, chip revision ≥3.0 | 320×480 ST7796 in the standalone BSP, 480×320 in archived landscape firmware |
| `esp32s3` | TriviaPOD | 466×466 CO5300 |
| `esp32s31` | Mosaico | 480×480 CO5300 |

For the ESP32-C3 decode target, stage the included MJPEG packets with the CRC table for the selected decoder and build with the same decoder name. Use `newjpeg` or `tjpgd`. With the board connected and `PORT` set to its serial device, flash from an activated ESP-IDF v6.1.1 shell and press Reset when the collector prints “Listening.”

```sh
decoder=newjpeg
python3 fixtures/c3_mjpeg.py "$decoder" "out/c3-$decoder-input"
scripts/docker-build.sh esp32c3 decode "$decoder" "out/c3-$decoder-input" "out/c3-$decoder"
(cd "out/c3-$decoder/build" && python3 -m esptool --chip esp32c3 --port "$PORT" write-flash @flash_args)
python3 scripts/board.py "out/c3-$decoder" "out/c3-$decoder-input/manifest.json" "$PORT"
```

The standalone firmware builds two software H.264 backends. `kawakami` selects Kawakami h264_dec (Baseline, Main and High) with vector instructions for pixel processing (PIE) and a second-core row worker on P4. The S3 and S31 builds use the scalar decoder on one core. `esp` selects Espressif `esp_h264` for Baseline. Use single-slice Baseline on Mosaico. The comparative tables also contain FFmpeg, libvpx, dav1d, OpenH264 and hardware JPEG measurements from separate firmware. The reproduction guide pins the FFmpeg and libvpx companion sources. The dav1d, OpenH264 and hardware JPEG rows have archive evidence only: complete standalone rebuild recipes for those firmware variants are not available. [Board presets](firmware/boards) · [Build options](scripts/build.py) · [Sources and licenses](NOTICE.md)

An exact replay needs the same compressed fixture SHA-256, board preset, decoder revision and presenter. The reproduction guide identifies rows with pinned fixtures and build instructions. For archive-only rows, consult the available measurements. A different input hash identifies a new fixture. Submit its manifest with the new result. [Reproduce a row](results/how-to-reproduce-a-row.md) · [Submission rules](CONTRIBUTING.md#rules)

## Known limitations

- **Fixture directories.** Generate fixture directories locally with the current scripts in `fixtures/`. Older indexes lack the stream bounds the runner needs and must be regenerated.
- **TJpgDec.** The bundled decoder does not guard the dequantization product against overflow or check the minimum length of some JPEG segments. Use the Motion JPEG path with the [bundled fixtures](fixtures/c3-mjpeg).
- **Standalone display timing.** The [paced display pass](#quick-start-on-a-waveshare-p4) includes the wait for each source-frame deadline, including the last, so the source frame rate caps shown FPS up to tick rounding. [Quantity guide](docs/method.md#quantities)
- **Smoke builds.** The [quick-start smoke script](#quick-start-on-a-waveshare-p4) compiles Kawakami display on Waveshare P4 and esp_h264 display on TriviaPOD and Mosaico. It skips all decode-only builds (including both ESP32-C3 Motion JPEG decoders), esp_h264 display on Waveshare P4 and scalar Kawakami display on TriviaPOD and Mosaico.
- **Measurements.** The Waveshare P4 tables identify missing timings for the [DC8 patch with its read-bounds checks](#decode-throughput-by-codec) and the [two-slot presenter with the corrected vertical filter](#h264-high-on-the-panel). Some studies survive only as summaries, and their figures are marked “summary only, raw log not archived”. [Evidence coverage](docs/method.md#evidence)
