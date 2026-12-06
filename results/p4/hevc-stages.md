# HEVC decode, colour conversion and LCD time on ESP32-P4

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), FFmpeg decoded a 300-frame, 480×320 Big Buck Bunny HEVC Main stream at 14.500 FPS and showed 12.380 FPS with arithmetic RGB conversion. Lookup-table conversion lowered conversion time from 24.563 to 23.175 ms/frame and showed 12.448 FPS at 14.508 decode FPS. LCD submission and wait took 35.558 and 35.518 ms/frame. All 1,200 frame CRCs matched host FFmpeg.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4 |
| Decoder and presenter | FFmpeg decoder and presenter from `18e765fa`, one decoder thread, separate display task |
| Builds compared | arithmetic RGB conversion (control) and lookup-table RGB conversion (candidate) |
| Toolchain | predictor-disabled ESP-IDF v6.1.1 |
| Fixture | Big Buck Bunny, HEVC Main, 480×320, 300 frames, regenerated stream |
| Boots | two per build |

Each boot timed 2,400 decoded frames over eight passes. A separate pass showed all 300 frames at native resolution and accumulated the stage times. Decode FPS, native shown FPS and stage timings are defined in [the method notes](../../docs/method.md).

## Results

| Conversion | Decode FPS | Native shown FPS | Decode during presentation, ms/frame | Conversion, ms/frame | LCD submission and wait, ms/frame | Combined draw, ms/frame |
|---|---:|---:|---:|---:|---:|---:|
| Arithmetic | 14.500 | 12.380 | 70.906 | 24.563 | 35.558 | 60.181 |
| Lookup table | 14.508 | 12.448 | 71.370 | 23.175 | 35.518 | 58.749 |

## Reading the result

Decoder and display work can overlap, so adding the decoder time to the display times would double-count concurrent work. The combined draw timer includes conversion and LCD service. LCD submission and wait is the larger part of the combined draw time in both builds, and the lookup tables do not change it.

The regenerated stream has a different packet hash from the stream behind the 14.322 native shown FPS HEVC row of the [codec sweep](../board.csv). That sweep row recorded 26.597 ms/frame of combined draw time. The table above reports stage measurements for the regenerated stream only, so the two sets of values are not directly comparable.

## Evidence

- [Per-boot rates, timings and running ELF hashes](../evidence/p4/hevc-stages/boots.csv)
- [Packet hash and host frame CRCs](../evidence/p4/hevc-stages/fixture.json)

Big Buck Bunny is © 2008 Blender Foundation, CC BY 3.0.
