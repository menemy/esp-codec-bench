# Reference-window cache in internal RAM for FFmpeg H.264 High on ESP32-S3

On TriviaPOD (ESP32-S3), caching the H.264 reference window in internal RAM was rejected. It reduced decode throughput at both sizes and changed native 466×466 presentation by 0.001 FPS (5.357 → 5.358). The cache added 800 firmware bytes, so the benchmark retained the control build. The control reached **15.004 shown FPS** on the 30-frame H.264 High replay centered at 320×192.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | FFmpeg H.264 High. Control: the tuned build (evidence key `z64`). Candidate: the same build with the reference-window cache. |
| Fixtures | H.264 High at 320×192 (shown centered at source size) and at 466×466 (fills the panel) |
| Boots | Four flashes in the order control, window, window, control |
| Checks | Each flash completed 600/600 timed decodes, matched 30/30 CRCs and presented all 30 replay frames per clip |

## Results

| H.264 High input | Decode FPS, control → window | Centered shown FPS, control → window | Native 466×466 shown FPS, control → window |
| --- | ---: | ---: | ---: |
| 320×192 | **29.946** → 29.853 | **15.004** → 14.981 | Not measured |
| 466×466 | **12.369** → 12.339 | Not measured | 5.357 → **5.358** |

## Reading the result

In the per-flash counters both control flashes gave the same native shown FPS and both window flashes gave the same value, so the 0.001 FPS difference repeats but is negligible. The captures report aggregate panel throughput. Separate CSC, scale and LCD wait timings are not available.

## Evidence

- [Per-flash board counters](../evidence/s3/h264-reference-window.log)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
