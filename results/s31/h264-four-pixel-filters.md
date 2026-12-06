# H.264 High on Mosaico (ESP32-S31): factored four-pixel horizontal and vertical luma filters

Kept. Factoring the four-pixel vertical luma put filter, on top of the factored horizontal filter, raised native 480×480 shown FPS by **0.096–0.108%** in both install orders on two boards. Each of the five fixtures ran faster in both install orders on both boards, and all 40 paired presentation passes improved. This is the last configuration measured in the series, and no later study builds on it.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. The two boards ran both firmware images in both install orders.
- Candidate: the horizontal put filter of the control is retained, and the inner coefficients of the four-pixel vertical put filter are factored (run 249). For the center, neighboring and outer pixel-pair sums C, N and O, the filter computes `5 × (4 × C − N) + O` before rounding and clipping.
- Control: the preceding configuration, the [factored four-pixel horizontal luma filter](h264-four-pixel-horizontal.md) (run 243).
- Code size and memory: the vertical kernel shrank from 286 to 256 flash bytes. The horizontal kernel remained byte-identical, and both images used 18,919 permanent internal decoder bytes.
- Fixtures: five Big Buck Bunny High streams in the B0 and B2 fixture groups, named by their `_b0` and `_b2` suffixes in [the panel records](../panel.csv) (`bbb_480x480_b0`, `bbb_340x340_b0`, `bbb_400x400_b0`, `bbb_320x320_b2` and `bbb_480x270_b2`; these suffixes label two clip groups, and no encoder-setting difference between them is recorded in this tree). Only the 480×480 fixture fills the display.
- Boots: four paired comparisons, eight installs. Each install ran eight timed decode passes per fixture and matched 60 ordered frame CRCs on each of the five fixtures (300 CRCs per install).
- Measurement: shown FPS uses the combined elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | First install | Candidate native shown FPS | Control native shown FPS | Gain | UART extracts in install order |
|---|---|---:|---:|---:|---|
| run 249 | Candidate | 19.8111 | 19.7903 | +0.105% | [candidate](../evidence/s31/h264-high/four-pixel-filters/run249-arm1-run249.log) · [control](../evidence/s31/h264-high/four-pixel-filters/run249-arm2-run243.log) |
| run 250 | Candidate | 19.8111 | 19.7913 | +0.100% | [candidate](../evidence/s31/h264-high/four-pixel-filters/run250-arm1-run249.log) · [control](../evidence/s31/h264-high/four-pixel-filters/run250-arm2-run243.log) |
| run 255 | Control | 19.8126 | 19.7911 | +0.108% | [control](../evidence/s31/h264-high/four-pixel-filters/run255-arm1-run243.log) · [candidate](../evidence/s31/h264-high/four-pixel-filters/run255-arm2-run249.log) |
| run 256 | Control | 19.8139 | 19.7948 | +0.096% | [control](../evidence/s31/h264-high/four-pixel-filters/run256-arm1-run243.log) · [candidate](../evidence/s31/h264-high/four-pixel-filters/run256-arm2-run249.log) |

Shown FPS gain by fixture, as the range across the four comparisons.

| Fixture | Candidate shown FPS gain across four comparisons |
|---|---:|
| 480×480 B0 | +0.096% to +0.108% |
| 340×340 B0 | +0.036% to +0.054% |
| 400×400 B0 | +0.087% to +0.119% |
| 320×320 B2 | +0.233% to +0.278% |
| 480×270 B2 | +0.321% to +0.380% |

## Reading the result

The native gain is small, so it has to be read against the boot-to-boot spread. The four candidate boots measured 19.8111 to 19.8139 shown FPS and the four control boots 19.7903 to 19.7948 in [the panel records](../panel.csv) (percentages above come from the linked UART pass timings). The lowest candidate boot is above the highest control boot by more than the variation inside either group, so the gain is outside the spread.

The largest gains are on the two B2 fixtures, the same fixtures that slowed down when only the horizontal filter was factored. The per-fixture table gives ranges and not per-boot values, so the spread for the centered fixtures cannot be read from this page. The per-boot values are in the per-fixture measurements linked below.

The vertical kernel became smaller and permanent internal decoder memory did not change.

The extracts record the board model. The repeat for each comparison is unrecorded.

## Evidence

Each memory record identifies its measured ELF. [Candidate memory](../evidence/s31/h264-high/four-pixel-filters/run249-memory.json) · [Control memory](../evidence/s31/h264-high/four-pixel-horizontal/run243-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
