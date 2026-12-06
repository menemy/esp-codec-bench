# Decoder hot code in instruction RAM (IRAM) for esp_h264 Baseline on ESP32-S3

On TriviaPOD (ESP32-S3), with the instruction cache fixed at 32 KiB, placing esp_h264 decoder hot code in IRAM raised decode from 15.371 to 17.450 FPS (+13.52%) and full-panel shown FPS from 5.843 to 6.140 (+5.07%) on the 466×466 Baseline fixture. The change was kept. On the 320×192 fixture, decode gained 21.45% while centered playback remained near 15 FPS.

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 1 (one of two boards of this model) |
| Decoder | esp_h264, single-task decode |
| Fixtures | H.264 Baseline at 466×466 (fills the panel) and at 320×192 (shown centered at source size) |
| Clocks and cache | 240 MHz CPU, 80 MHz PSRAM, 32 KiB instruction cache |
| Boots | Four flashes: IRAM off, on, on, off |
| Checks | Each clip decoded 600/600 timed frames with zero drops, matched 30/30 CRCs and showed 30/30 replay frames |

## Results

| Baseline input and display area | Decode FPS, IRAM off → on | Shown FPS, IRAM off → on | Minimum largest free internal block, bytes |
| --- | ---: | ---: | ---: |
| 466×466, full panel | 15.371 → **17.450** (+13.52%) | 5.843 → **6.140** (+5.07%) | 180,224 → 159,744 |
| 320×192, centered | 36.699 → **44.570** (+21.45%) | **15.087** → 15.015 (−0.48%) | 200,704 → 180,224 |

## Reading the result

The IRAM build used 800 more application bytes and reduced the largest available contiguous internal block at its low point by 20 KiB on both fixtures. Full-panel upscaling of the 320×192 input was not measured, so its shown FPS is not a native shown FPS. Separate CSC, scale and LCD wait times were not measured.

## Evidence

- [Per-flash board counters](../evidence/s3/esp-h264-baseline-iram.log)
- [Verdict](../../docs/tested-changes.md#triviapod-esp32-s3)
