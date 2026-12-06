# How to reproduce a row

This page replays three decode rows from their pinned fixtures: one on the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), one on the TriviaPOD (ESP32-S3) and one on the Mosaico (ESP32-S31). It also shows how to generate a fresh fixture, how to build the optional Kawakami h264_dec patch variants, and how to generate one fixture set for several codecs. The benchmark includes Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player).

## Requirements

Run the commands from the repository root. Use Python 3.10+ for the host tools, FFmpeg with libx264 and ffprobe on the fixture host, and ESP-IDF **v6.1.1** for firmware. The Docker commands target a Linux build host. Generated clips, firmware and captures belong under the ignored `out/` directory.

The pinned Baseline and High fixtures were encoded with FFmpeg **9.0.2**, x264 core 165 r3222 b35605a. The two Main encodes used FFmpeg **6.1.1-3ubuntu5**. The paired generator exits on any difference in compressed SHA-256 or visible frame CRC. [Fixture pins](../fixtures/pair.json)

## P4 matched High, S3 scalar High and S31 Baseline

| Board | Decode FPS of the row | Fixture pin | Firmware of the measured row |
| --- | --- | --- | --- |
| Waveshare P4 | 35.354 and 35.351 | `high_480x320_15`, SHA starts `2a7d673ab696` | Kawakami h264_dec ff39716a, [PIE](../docs/method.md#glossary) and row worker, 20 passes, IDF v6.1.1 |
| TriviaPOD (ESP32-S3) | 14.243 | `high_320x192_15`, SHA starts `235c891fef85` | Kawakami h264_dec ff39716a (scalar, one core), PSRAM workspace, 20 passes, IDF v6.1.1 |
| Mosaico (ESP32-S31) | 78.594 | `baseline_320x192_15`, SHA starts `02bb6fbd25ca` | esp_h264 1.5.1, single-slice Baseline only, S31 assembly plus [IRAM](../docs/method.md#glossary), single task, IDF 7b9cc1ac |

The three rows use different inputs and decoders and are not a ranking of the boards. They are decode only: no native shown FPS and no stage timings were measured for these rows.

### Generate the pinned fixtures and build

Replaying the pinned Baseline and High fixtures requires an amd64 Linux host or working amd64 emulation. Build a separate amd64 image with FFmpeg 9.0.2 and x264 core 165 r3222 b35605a. A native arm64 build of those versions and Debian FFmpeg 5.1.9 both produced different compressed bytes. A successful replay must pass the compressed hash and every frame CRC in the pinned manifest. The native Kawakami h264_dec host check also needs a C compiler, pthreads, curl, tar and sha256sum, all supplied by the image. Generate one fixture per image, verify its pixels, then build. The P4 host command also checks the full output of the pinned Kawakami h264_dec. The separate host check accepts `--i420 candidate.yuv` for another decoder.

```sh
docker build --platform linux/amd64 -t esp-codec-encoder:9.0.2-amd64 -f docker/encoder.Dockerfile docker
export ENCODER_IMAGE=esp-codec-encoder:9.0.2-amd64
scripts/encoder.sh python3 fixtures/pair.py out/p4-high --group baseline-high --clip high_480x320_15
scripts/encoder.sh python3 fixtures/pair.py out/s3-high --group baseline-high --clip high_320x192_15
scripts/encoder.sh python3 fixtures/pair.py out/s31-base --group baseline-high --clip baseline_320x192_15
scripts/encoder.sh python3 host/check.py fixtures/pair.json out/p4-high/high_480x320_15.h264
scripts/encoder.sh host/kawakami.sh out/p4-high/high_480x320_15.h264 fixtures/pair.json
unset ENCODER_IMAGE

scripts/docker-build.sh esp32p4 decode kawakami out/p4-high out/p4
scripts/docker-build.sh esp32s3 decode kawakami out/s3-high out/s3
scripts/docker-build.sh esp32s31 decode esp out/s31-base out/s31 --esp-tuned
```

The build produces an isolated ESP-IDF project in each output directory.

### Flash and capture

For a dedicated Waveshare P4, use the Docker flash and capture commands in the [quick start](../README.md#quick-start-on-a-waveshare-p4) with the project and manifest from the chosen row. For decode-only images omit `--require-native`. For example, the first row uses `out/p4` and `out/p4-high/manifest.json`. Keep the Docker mount at `/bench` for both building and flashing. A host ESP-IDF build can be flashed and captured from the same activated host environment.

The capture script, `scripts/board.py`, verifies the compressed-input digest, nonzero decode throughput, exact picture and CRC counts and, in display mode, completion of every panel picture. The ELF digest identifies the supplied build directory.

For the TriviaPOD, set `PORT` to the dedicated board's persistent USB device path and prepare the host Python serial environment in the [ESP32-S3 instructions](../CONTRIBUTING.md#run-your-board-and-submit-a-result). Flash the decode project built above, then start the capture script on the USB host. Press reset when it prints **Listening**.

```sh
docker run --rm --device "$PORT:/dev/ttyBENCH" -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 idf.py -C out/s3 -p /dev/ttyBENCH flash
out/serial-env/bin/python scripts/board.py out/s3 out/s3-high/manifest.json "$PORT" --raw-log out/s3-decode.log > out/s3-decode.json
```

For the Mosaico, follow the [packaging and UART capture instructions](../CONTRIBUTING.md#run-your-board-and-submit-a-result). Pass the installed image's ESP-IDF project root to `board.py`, followed by its fixture manifest. The root contains `sdkconfig` and `build/h264_bench.elf`. The capture script compares the running ELF digest with that file. These smaller decode fixtures use decode mode, so omit `--require-native`. The ESP32-S31 row was measured on IDF 7b9cc1ac, so a replay on v6.1.1 is a cross-version comparison.

## Fresh fixtures and display workloads

For a fresh fixture on any encoder build, use the general generator. It writes the new input hash and independent frame checks. Record these as new measurements. A 20-second Big Buck Bunny fixture uses the verified source download and retains attribution. A native-size ESP32-S31 display workload can be built as follows.

```sh
python3 fixtures/generate.py --target esp32s31 --size 480x480 --fps 30 --profile baseline --kbps 1000 --output out/native
scripts/docker-build.sh esp32s31 display esp out/native out/s31-display --esp-tuned
python3 fixtures/generate.py --source bbb --target esp32p4 --row high_480x320_15 --output out/bbb
```

The display runner measures a separate paced replay, converts verified I420 geometry to RGB565, waits for each LCD transfer and counts completions. The standalone runner uses serial presentation and centers smaller pictures. Use a fixture matching the panel dimensions for a full-panel measurement with this runner. The tuned ESP32-S31 overlapped presenter and the tuned FFmpeg paths in the result tables use different firmware. Their table values describe those implementations, not this runner.

## Remote Docker builds and tuning patches

For a remote Docker context, the helper copies source and fixtures to the build host and returns the project under `out/p4-build/project`. Choose a fresh output name. The returned build contains the IDF flash arguments and images. For a dedicated Waveshare P4 or TriviaPOD, activate ESP-IDF v6.1.1 on the USB host and run `(cd out/p4-build/project/build && python3 -m esptool --port "$PORT" write-flash @flash_args)`. The returned CMake cache refers to paths inside the build container. The other three commands build optional Kawakami h264_dec patch variants with the local Docker Engine.

```sh
DOCKER_CONTEXT=my-build-host scripts/docker-context-build.sh p4-build esp32p4 decode kawakami out/p4-high
scripts/docker-build.sh esp32p4 decode kawakami out/p4-high out/p4-cache --patch cabac-residual-cache
scripts/docker-build.sh esp32p4 decode kawakami out/p4-high out/p4-idct --patch idct4-pie
scripts/docker-build.sh esp32p4 decode kawakami out/p4-high out/p4-dc8 --patch dc8-syntax-renorm
```

`dc8-syntax-renorm` contains the residual [CABAC](../docs/method.md#glossary) cache and the PIE 4×4 IDCT, adds a DC-only shortcut for 8×8 blocks and a faster CABAC renormalisation, and is passed alone. The timing build predated the CABAC read-bounds checks in the checked-in patch. On the synthetic 480×320 fixtures it decoded 41.239 FPS High, 51.986 FPS Main and 55.635 FPS Baseline, the mean of three boots, with all 1,080 frame CRCs matched. The DC-only shortcut alone raised High from 39.703 to 41.084 FPS (+3.48%). [Tuning comparisons by profile](p4/h264-decoder-tuning.md)

A separate Kawakami h264_dec timing on the 480×320 Big Buck Bunny clip gave 37.515 FPS and on the 332×720 clip (`bbb_332x720`, a 90-frame Big Buck Bunny portrait clip whose bitstream is not archived in this repository) it measured 27.640 FPS. Summary only, raw log not archived for these two values.

All of these values were measured with a separate tuning build. A rebuild through this script has not been measured. [Timing conditions for the checked-in patch](p4/h264-decoder-tuning.md).

## Emulator replay

A P4 emulator replay of the pinned `high_480x320_15` input with Kawakami h264_dec ff39716a and IDF v6.1.1 decoded 600 pictures at 48.027 decode FPS across 20 passes. All 30 visible-frame CRCs matched. The physical ESP32-P4 measured 35.354 and 35.351 decode FPS on the same input. The emulator run was headless. Its receipt records the complete compressed input and ELF SHA-256 values. [Emulator receipt](p4/high-emulator.json)

On the P4 emulator, the 30-frame High fixture took 242,151,181 guest cycles with stock Kawakami h264_dec, 212,134,260 with the residual CABAC cache and 230,207,151 with the PIE 4×4 IDCT. All three verified every frame. The lightweight guest counted decoder cycles. The standalone runner reports elapsed firmware time. Use the same configuration and runner for both sides of a new comparison. [Guest results](tuning.csv) · [Patch sources](../patches)

Kawakami h264_dec on ESP32-S3 and ESP32-S31 uses scalar kernels on one core. The esp_h264 ESP32-S31 preset selects the packaged assembly decoder and IRAM through a configuration patch.

## Companion decoder ports

The primary firmware builds Kawakami h264_dec or esp_h264. The companion FFmpeg source snapshot is [ffmpeg-esp](https://github.com/menemy/ffmpeg-esp/tree/55567836c64a2c4f890a1b6f3d54919f54667bc3). It provides build and correctness checks for the FFmpeg port. The FFmpeg rows were measured at an earlier ffmpeg-esp revision that is not in its public history; the public commit carries the same H.264 transform code, and its MPEG IDCT and VP9 loop filter kernels were rewritten after the measurements and were not re-measured.

The public code of the ESP-IDF port of libvpx is under review in upstream libvpx as [change 8900038](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900038) (ESP-IDF component) and [change 8900039](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900039) (P4 kernels); it was rewritten for review and was not re-measured.

Rows whose receipts lack an exact firmware revision or standalone build recipe remain measurements of the binaries that were run. The standalone build is independent of those ports. Source attribution and license texts accompany this report. [Notices](../NOTICE.md)

## One fixture set for several codecs

For a controlled comparison across codecs, generate a fresh set from the same frames. The encoder image includes libvpx for VP8/VP9, libx265 for HEVC and libaom for AV1. This command writes per-codec packet payloads, packet offsets, decoder headers and reference CRCs for the companion ports. The new 24 FPS streams have their own identities. The codec sweep in the result tables includes other source cadences and encoder options.

```sh
scripts/encoder.sh python3 fixtures/codecs.py out/common vp8 vp9 hevc av1 mpeg4 mpeg2 mpeg1 mjpeg --source bbb --size 480x320
docker run --rm -v "$PWD:/bench" -w /bench espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91 python3 -m unittest discover -s tests -v
```

## Evidence

The host evidence includes the pinned decoder, input SHA, fixture group and full-frame comparison counts. The offline tests exercise rejection of truncated, changed and excess pictures, missing clips, duplicate rows and incomplete LCD transfers. [Host frame checks](host.csv)
