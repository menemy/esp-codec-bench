# Reconstruction and deblocking in IRAM or flash for FFmpeg H.264 High on ESP32-S3

On TriviaPOD (ESP32-S3), moving the FFmpeg reconstruction and deblocking routines from instruction RAM (IRAM) to flash on the native 466×466 H.264 High fixture increased the minimum largest free internal block by 15,360 bytes and cost 1.22% in decode throughput and 0.48% in shown throughput. The move was rejected: the routines stay in IRAM.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | FFmpeg. Entropy decoding stayed in IRAM for both builds. |
| Fixtures | H.264 High at 320×192 (shown centered at source size) and at 466×466 (fills the panel) |
| Boots | Four flashes in the order IRAM, flash, flash, IRAM |
| Checks | Each clip decoded 600/600 timed frames, matched 30/30 CRCs and showed 30/30 replay frames |

## Results

| H.264 High input and displayed area | Decode FPS, IRAM → flash | Shown FPS, IRAM → flash | Minimum largest free internal block, bytes |
| --- | ---: | ---: | ---: |
| 320×192, centered at source size | **29.963** → 29.309 (−2.18%) | 15.016 → 15.025 (+0.06%) | 7,680 → 7,680 |
| 466×466, full panel | **12.383** → 12.232 (−1.22%) | **5.363** → 5.337 (−0.48%) | 16,384 → 31,744 |

## Reading the result

The flash build saved 400 firmware bytes and freed contiguous internal RAM only on the 466×466 fixture. The +0.06% change in centered 320×192 playback is smaller than the difference between the two flashes of either build in the per-flash counters, so neither value is bold. Full-panel shown FPS for the 320×192 input was not measured. Separate CSC, scale and LCD wait timings were not measured.

## Evidence

- [Per-flash board counters](../evidence/s3/h264-iram-placement.log)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
