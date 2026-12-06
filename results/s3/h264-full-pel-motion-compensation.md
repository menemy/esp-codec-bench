# Full-pel copy and average fast path for FFmpeg H.264 High on ESP32-S3

On TriviaPOD (ESP32-S3), the native shown-rate comparison for the FFmpeg 9.1 full-pel copy/average fast path was Inconclusive. At native 466×466 its shown gain of 0.011 FPS (5.363 → 5.374) was smaller than the 0.012 FPS spread between the two control flashes. At 320×192, centered playback slowed slightly. The fast path added 1,488 application bytes, and the benchmark retained the control build.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | FFmpeg 9.1. Control: the tuned build (evidence key `z64`). Candidate: the same build with the full-pel copy/average fast path. |
| Fixtures | H.264 High at 320×192 (shown centered at source size) and at 466×466 (fills the panel) |
| Clocks | 240 MHz CPU, 80 MHz PSRAM |
| Boots | Four flashes in the order control, candidate, candidate, control |
| Checks | Each flash decoded 600/600 timed frames, matched 30/30 reference CRCs and showed 30/30 replay frames per clip |

## Results

| H.264 High input | Decode FPS, control → full-pel | Shown FPS at source size, control → full-pel | Native shown FPS, control → full-pel |
| --- | ---: | ---: | ---: |
| 320×192 | 29.963 → **30.107** (+0.48%) | **15.016** → 14.982 (−0.22%) | Not measured |
| 466×466 | 12.383 → **12.465** (+0.66%) | Source size is the full panel | 5.363 → 5.374 (+0.21%) |

## Reading the result

The native shown FPS values are not bold because their difference is within the spread between the two control flashes. Decode improved at both sizes, but the gain did not reach the panel. The panel timer covered the full presentation. Separate CSC, scale and LCD wait timings were not available.

## Evidence

- [Per-flash board counters](../evidence/s3/h264-full-pel.log)
- [A repeat of the 320×192 comparison on one stream](decoder-and-display-trials.md#single-clip-ffmpeg-high-repeat-and-paced-mjpeg)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
