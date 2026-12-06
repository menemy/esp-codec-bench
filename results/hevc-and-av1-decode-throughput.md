# HEVC and AV1 decode throughput on ESP32-S3, ESP32-S31 and ESP32-P4

HEVC Main and AV1 reached a 15 FPS decode rate only at small frame sizes. The Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4) holds about 15 FPS up to 480×320. The Mosaico (ESP32-S31) sustains 15 decode FPS with HEVC Main up to 320×192, and passed 15 FPS with AV1 at 320×192 only with two dav1d threads. The TriviaPOD (ESP32-S3) falls short of 15 FPS even at 320×192.

## Setup

HEVC Main was decoded with FFmpeg and AV1 with dav1d, on Big Buck Bunny clips. Each ESP32-S31 Big Buck Bunny run decoded 2,400 timed frames with zero drops and matched all 300 reference CRCs. Decode FPS, shown FPS and native shown FPS are defined in [the method notes](../docs/method.md).

## Results

### Decode FPS by board and input

The rows are not a like-for-like ranking of the boards: the input size differs from row to row. Compare rows only where board and input match.

| Board | Codec and decoder | Input | Decode FPS |
| --- | --- | --- | ---: |
| Waveshare P4 | HEVC Main, FFmpeg | 480×320 Big Buck Bunny | 15.26 |
| Waveshare P4 | AV1, dav1d | 480×320 Big Buck Bunny | 14.72 |
| Waveshare P4 | AV1, dav1d | 426×240 Big Buck Bunny | 24.83 |
| TriviaPOD (ESP32-S3) | HEVC Main, FFmpeg | 320×192 Big Buck Bunny | 11.05 |
| TriviaPOD (ESP32-S3) | AV1, dav1d | 320×192 Big Buck Bunny | 9.68 |
| TriviaPOD (ESP32-S3) | AV1, dav1d | 232×232 Big Buck Bunny | 10.08 |
| Mosaico (ESP32-S31) | HEVC Main, FFmpeg | 256×256 Big Buck Bunny | 20.263 |
| Mosaico (ESP32-S31) | HEVC Main, FFmpeg | 320×192 Big Buck Bunny | 25.163 |
| Mosaico (ESP32-S31) | AV1, dav1d, one thread | 256×256 Big Buck Bunny | 11.286 |
| Mosaico (ESP32-S31) | AV1, dav1d, one thread | 320×192 Big Buck Bunny | 14.354 |

All rows are decode only: no native shown FPS was measured in these runs. Sources: [board records](board.csv) for ESP32-P4 and ESP32-S3, [ESP32-S31 decode records](s31/decode.csv).

### HEVC Main on ESP32-S31: decoder code in IRAM

On the Mosaico, HEVC Main is a small-frame option. Placing decoder code in instruction RAM (IRAM) was compared with the `-O2` build on two small inputs across four boots in ABBA order (control, candidate, candidate, control: O2, IRAM, IRAM, O2; evidence key 96a). With IRAM, both clips averaged the 15 FPS source pace, though their 95th-percentile decode times exceeded the 66.7 ms frame interval.

| HEVC source | Decode FPS, O2 → IRAM | Gain | Paced shown FPS, O2 → IRAM | Decode p95, ms, O2 → IRAM |
| --- | ---: | ---: | ---: | ---: |
| 256×256 | 15.069 → 20.297 | +34.7% | 14.777 → 15.004 | 126.5 → 85.3 |
| 320×192 | 18.543 → 25.149 | +35.6% | 15.002 → 15.006 | 131.9 → 85.4 |

Each clip completed all 2,400 timed frames and matched 300/300 CRCs. [Per-boot HEVC and AV1 counters](evidence/s31/hevc-iram-av1-control.log)

### HEVC Main on ESP32-S31: wavefront threads and the PIE inverse transform

With a native 480×480 Big Buck Bunny input, one and two FFmpeg WPP threads reached 8.501 and 11.974 decode FPS and 4.931 and 5.962 shown FPS. Two wavefront threads were Kept. The 11.017 full-panel shown result used a 320×192 input. [Uncapped full-panel measurements](s31/hevc-workers-and-transform.md#wavefront-threads-with-uncapped-native-presentation)

On separate Big Buck Bunny HEVC Main WPP streams, two FFmpeg threads raised decode from 20.592 to 22.687 FPS at 256×256 and from 25.653 to 28.728 at 320×192. Both sustained the 15 FPS source cadence. In a single-thread test, the 32-point [PIE](../docs/method.md#glossary) inverse transform raised full 480×480 shown throughput from 9.420 to 9.735 FPS and from 10.451 to 10.655 FPS on those respective input sizes. The transform was Kept. [Thread comparison, transform profile and panel stages](s31/hevc-workers-and-transform.md)

A separate HEVC profile (evidence key 89) put inverse transform/add at 28–32% of decode wall time, motion compensation at 21–22%, and loop filtering at 12–14%.

### AV1 on ESP32-S31: one and two dav1d threads

With frame delay fixed at one, the two-thread dav1d build was paired with the one-thread build over four boots (evidence key 95ar). Two threads decoded 320×192 at 15.414 and 15.415 FPS across two boots, above the 15 FPS source pace.

| Input | Decode FPS, one thread | Decode FPS, two threads | Paced shown FPS, one → two threads |
| --- | ---: | ---: | ---: |
| 320×192 | 14.570–14.571 | 15.414 and 15.415 | 3.258 → 3.297 |
| 256×256 | 11.410–11.411 | 12.606 | 2.465 → 2.513 |

These panel rates have unverified output geometry. [Four dav1d boots](evidence/s31/av1-workers.log)

A separate one-thread dav1d control (evidence key 95a) decoded AV1 at 11.411 FPS (256×256) and 14.571 FPS (320×192). Its panel path showed 2.466 and 3.258 FPS respectively. Each clip completed all 2,400 timed frames and matched 300/300 CRCs. These logs leave full 480×480 shown FPS and the CSC, scaling and LCD timing split unverified. [Per-boot HEVC and AV1 counters](evidence/s31/hevc-iram-av1-control.log)

### AV1 on ESP32-S3: scalar and SIMD reconstruction

On a separate 24-frame 320×192 AV1 fixture, dav1d decoded at 4.792 FPS with scalar reconstruction on both TriviaPOD boards. [SIMD](../docs/method.md#glossary) reached 4.786 FPS on repeat 1 and 4.787 FPS on repeat 2. The 0.12% difference was Inconclusive (both arms in one boot on each board). Both kernels fell below the 15 FPS decode target. Rates pool four timed passes per kernel. Each kernel matched 24/24 I420 frame CRCs on each board, and the SIMD path handled 568 of 572 calls. This comparison is decode only: native shown FPS and presentation-stage timings were not measured. [AV1 timing and CRC counters for both boards](evidence/s3/dav1d-av1-dc.log)

## Evidence

- [Board records](board.csv)
- [ESP32-S31 decode records](s31/decode.csv)
- [ESP32-S31 HEVC threads, transform profile and panel stages](s31/hevc-workers-and-transform.md)
- [Per-boot HEVC and AV1 counters on ESP32-S31](evidence/s31/hevc-iram-av1-control.log)
- [Four dav1d boots on ESP32-S31](evidence/s31/av1-workers.log)
- [AV1 timing and CRC counters on ESP32-S3](evidence/s3/dav1d-av1-dc.log)
