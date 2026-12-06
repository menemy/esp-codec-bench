# Worked example: H.264 High with PPA presentation on ESP32-P4

This archived result covers one boot of the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (silicon 3.02) on a 480×320 Big Buck Bunny High clip. The fixture can be regenerated with the [encoder recipe](encode.sh) and checked against the bundled manifest. The board decoded 1,800 pictures across 20 timed passes at 37.450 FPS. In four separate display passes it presented 360/360 pictures at 12.275 FPS to its native 480×320 landscape canvas. All 90 visible-frame CRCs matched. The landscape presenter is absent from this tree, so the build that produced the native shown rate cannot be reproduced.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare ESP32-P4 WiFi6 Touch LCD 3.5, silicon 3.02, 400 MHz CPU, 200 MHz PSRAM |
| Decoder | Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player), [CABAC](../../../docs/method.md#glossary) residual routine in instruction RAM (IRAM), row worker on the second core |
| Presenter | PPA colour conversion, serial presentation to the 480×320 landscape canvas |
| Fixture | Big Buck Bunny, H.264 High, 480×320, 90 frames |
| Passes | 20 timed decode passes, four PPA display passes, one verification pass |

The standalone portrait presenter draws this 480×320 input at 320×212. The reproduction guide lists the [supported decode-only replays](../../how-to-reproduce-a-row.md#p4-matched-high-s3-scalar-high-and-s31-baseline).

The CSV row uses the board table header. The archive lacks the firmware commit (`source_revision` is empty), the ESP-IDF `dependencies.lock` and the `scripts/records.py` receipt required for a [new submission](../../../CONTRIBUTING.md#rules).

## Files

| File | Content |
|---|---|
| [uart.log](uart.log) | Board UART (`BENCH_BOOT`/`BENCH_CLOCK`/`BENCH_PASS`/`BENCH_END` records of an earlier runner format, not `H264BENCH,1`) |
| [result.csv](result.csv) | CSV row |
| [result.json](result.json) | Flat JSON record (archival summary, not a `scripts/records.py` submission receipt) |
| [sdkconfig](sdkconfig) | Resolved configuration |
| [manifest.json](manifest.json) | Input manifest and frame oracle |
| [encode.sh](encode.sh) | Encoder recipe |
| `bbb_480x320.h264.gz` | The compressed input |

## Check the input

From the repository root, use Python 3 and FFmpeg to check the compressed input hash and the decoded frame CRCs. The checker calls `ffmpeg` on the host path.

```sh
mkdir -p out/example
gzip -dc results/examples/p4-bbb/bbb_480x320.h264.gz > out/example/bbb_480x320.h264
python3 host/check.py results/examples/p4-bbb/manifest.json out/example/bbb_480x320.h264
```

## Read the UART log

This log uses `BENCH_BOOT`, `BENCH_CLOCK`, `BENCH_PASS` and `BENCH_END` records of an earlier landscape runner format, rather than the `H264BENCH,1` records emitted by the portrait standalone firmware in this repository.

| Record | Fields |
|---|---|
| `BENCH_BOOT` | canvas width, canvas height, silicon revision in hundredths |
| `BENCH_CLOCK` | Three payload fields: CPU frequency in Hz, PSRAM clock in MHz, and a third field whose meaning is unrecorded (`0` in the archived record). |
| `BENCH_PASS` | clip, decoder, presenter (0 decode, 1 CPU, 2 PPA), rotation, repetition, scheduled, decoded, shown, checked, mismatches, CRC verdict, elapsed µs, packing µs, CSC µs, scaling µs, LCD fence µs, presenter core mask, decoder caller core |
| `BENCH_END` | `ok` on the final line |

Repetition zero verifies pixels. To recompute the two rates, pool elapsed microseconds across the 20 decode repetitions and separately across the four PPA presentation passes. Divide each total picture count by its corresponding elapsed seconds. The log also holds four CPU presenter passes: they are reported with the stage timings in [H.264 decode, correctness and native presentation on ESP32-P4](../../p4/h264-real-video.md#big-buck-bunny-h264-high-at-480320).

## Source and license

Big Buck Bunny © 2008 Blender Foundation, www.bigbuckbunny.org, CC BY 3.0. The included three-second derivative starts at 04:10, scales and crops to 480×320 and encodes 90 frames as H.264 High. The recipe records the original settings. An encoder build can produce different bytes. The bundled bitstream and manifest fix the input for this result. [Source film](https://archive.org/download/BigBuckBunny_124/Content/big_buck_bunny_720p_surround.mp4) · [License](../../../licenses/CC-BY-3.0.txt)
