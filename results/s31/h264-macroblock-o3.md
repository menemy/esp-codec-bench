# H.264 High on Mosaico (ESP32-S31): macroblock reconstruction compiled at `-O3`

Kept. Compiling FFmpeg’s `libavcodec/h264_mb.o` at `-O3` raised native 480×480 shown FPS by **0.820%** with the candidate installed first and by 0.818% with the matched control installed first. Against the original image of the preceding configuration the gain was +0.790%. The candidate was faster on all five fixtures in all three comparisons, and decoder memory did not change.

## Setup

- Board and panel: Mosaico (ESP32-S31) with its 480×480 panel on an 80 MHz display clock.
- Candidate: FFmpeg H.264 with `libavcodec/h264_mb.o` compiled at `-O3` (run 137). The other 181 compiled objects kept their optimization levels.
- Controls: a matched control build, and the original image of the preceding configuration, which added [diagonal half-pixel chroma prediction](h264-diagonal-half.md) (run 103).
- Memory: the candidate and the matched control each used 18,999 permanent internal decoder bytes and 111,264 bytes of decoder tables in external RAM.
- Fixtures: five Big Buck Bunny High streams. The 480×480 fixture fills the display. The other four use centered rectangles at source size.
- Boots: three paired comparisons, with a fresh boot for each installation. Two pairs used the matched control, one in each install order. The third installed the original image first.
- Measurement: each shown FPS value pools two 60-frame presentations. Shown FPS and native shown FPS are defined in the [method notes](../../docs/method.md).

## Results

Each cell gives candidate / control in shown FPS.

| Fixture | Candidate first, matched control (run 137) | Matched control first (run 138) | Original image first (run 139) |
|---|---:|---:|---:|
| bbb_480x480_b0 | 19.5866 / 19.4272 | 19.5893 / 19.4305 | 19.5861 / 19.4326 |
| bbb_340x340_b0 | 15.9351 / 15.8848 | 15.9344 / 15.8865 | 15.9346 / 15.8864 |
| bbb_400x400_b0 | 25.4054 / 24.5106 | 25.4052 / 24.5203 | 25.4061 / 24.5120 |
| bbb_320x320_b2 | 33.4308 / 32.6361 | 33.4273 / 32.6604 | 33.4308 / 32.6487 |
| bbb_480x270_b2 | 28.2161 / 27.5969 | 28.2157 / 27.6041 | 28.2133 / 27.6014 |

All 1,800 ordered frame CRCs passed in these comparisons.

## Reading the result

On the native 480×480 fixture the three candidate boots measured 19.5861 to 19.5893 shown FPS and the three control boots 19.4272 to 19.4326. The distance between the two groups is far larger than the variation inside either group, so the gain is well outside the boot-to-boot spread. The four centered fixtures show the same separation, with the largest differences on 400×400, 320×320 and 480×270.

The original image measured close to the matched control on every fixture, so the rebuild did not shift the control.

This configuration is the control of the [eight-wide chroma prediction study](h264-chroma8-o3.md).

## Evidence

The RAM records identify the flashed ELFs, and the hashes identify the installed firmware bundles. [Panel measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)

| Evidence key | Install | Firmware | Bundle SHA-256 | Records |
|---|---:|---|---|---|
| run 137 | 1 | Candidate, `h264_mb.o` at `-O3` | `882509f64ee6fecf0e51f251e3c08a512a553e47e9ed0e7d6c68bd2fd9e2c9f8` | [UART](../evidence/s31/h264-high/macroblock-o3/run137-arm1-macroblock-o3.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/macroblock-o3-memory.json) |
| run 137 | 2 | Matched control | `32193addaed0a741642fe9fec87cfe7278e1f817cda30b45ae3252e65e05a8cb` | [UART](../evidence/s31/h264-high/macroblock-o3/run137-arm2-matched-control.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/matched-control-memory.json) |
| run 138 | 1 | Matched control | `32193addaed0a741642fe9fec87cfe7278e1f817cda30b45ae3252e65e05a8cb` | [UART](../evidence/s31/h264-high/macroblock-o3/run138-arm1-matched-control.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/matched-control-memory.json) |
| run 138 | 2 | Candidate, `h264_mb.o` at `-O3` | `882509f64ee6fecf0e51f251e3c08a512a553e47e9ed0e7d6c68bd2fd9e2c9f8` | [UART](../evidence/s31/h264-high/macroblock-o3/run138-arm2-macroblock-o3.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/macroblock-o3-memory.json) |
| run 139 | 1 | Original image of the preceding configuration | `47b7a4bf539784a5d9bbe66950a4f2f3fecf3cfe08cf683945b43867cb6c8032` | [UART](../evidence/s31/h264-high/macroblock-o3/run139-arm1-original-run103.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/original-run103-memory.json) |
| run 139 | 2 | Candidate, `h264_mb.o` at `-O3` | `882509f64ee6fecf0e51f251e3c08a512a553e47e9ed0e7d6c68bd2fd9e2c9f8` | [UART](../evidence/s31/h264-high/macroblock-o3/run139-arm2-macroblock-o3.log) · [RAM](../evidence/s31/h264-high/macroblock-o3/macroblock-o3-memory.json) |
