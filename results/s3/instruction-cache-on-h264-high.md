# Instruction cache size for FFmpeg H.264 High on ESP32-S3

On TriviaPOD (ESP32-S3), doubling the instruction cache from 16 to 32 KiB increased FFmpeg 9.1 decode throughput by **81.03%** on the 320×192 High fixture. Playback in a centered 320×192 viewport improved by **49.14%**. The larger cache was kept.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | FFmpeg 9.1 |
| Fixture | 320×192 H.264 High, 600 timed pictures, 30 reference CRCs, 30 replay frames shown centered at source size |
| Boots | Four flashes in the order 16, 32, 32, 16 KiB. Each rate pools the two flashes of its setting. |
| Checks | Each flash matched its expected firmware, decoded 600/600 timed pictures, passed all 30 reference CRCs and displayed all 30 replay frames |

## Results

| Instruction cache | Decode FPS | Shown FPS at source size (320×192) | Cold IDR (ms) |
| --- | ---: | ---: | ---: |
| 16 KiB | 11.571 | 8.520 | 82.950 to 82.981 |
| 32 KiB | **20.947** | **12.707** | 65.615 to 65.629 |

## Reading the result

The picture was shown centered at source size, so these are not native shown FPS values: native 466×466 shown FPS was not measured. Separate stage timings were not available. The minimum largest free blocks were 7,680 bytes of internal RAM and 7.00 MiB of PSRAM in every run, so the larger cache did not change them on this fixture.

## Evidence

- [Per-flash timings and firmware hashes](h264-icache.csv)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
