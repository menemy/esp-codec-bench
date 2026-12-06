# H.264 High on Mosaico (ESP32-S31): factored four-pixel horizontal luma filter

Kept: the next study in the series builds on this configuration. Factoring the six-tap sum in the four-pixel horizontal luma put filter raised native 480×480 shown FPS by **0.288–0.303%** over the original image of the preceding configuration, in both install orders on two boards. The result depends on content: the three clips in the `_b0` fixture group ran faster in all 24 paired presentation passes, and the two clips in the `_b2` group ran slower in all 16.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board ran both install orders.
- Candidate: the six-tap sum in the 8-bit, four-pixel horizontal luma put filter is factored (run 243). For the center, neighboring and outer pixel-pair sums C, N and O, it evaluates `5 × (4 × C − N) + O` before rounding and clipping.
- Control: the original image of the preceding configuration, [factored horizontal and vertical eight-wide luma filters](h264-combined-luma-filters.md) (run 231).
- Code size and memory: the linked filter shrank from 252 to 224 flash bytes. Both images used 18,919 permanent internal decoder bytes and the same [CABAC](../../docs/method.md#glossary) instruction RAM layout.
- Fixtures: five Big Buck Bunny High streams named with `_b0` and `_b2` suffixes in [the panel records](../panel.csv) (`bbb_480x480_b0`, `bbb_340x340_b0`, `bbb_400x400_b0`, `bbb_320x320_b2` and `bbb_480x270_b2`; these suffixes label two clip groups, and no encoder-setting difference between them is recorded in this tree). Only the 480×480 fixture fills the display.
- Boots: four paired comparisons. Each install ran eight timed decode passes per fixture and matched 60 ordered frame CRCs on each of the five fixtures (300 CRCs per install).
- Measurement: shown FPS pools the elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | First install | Candidate native shown FPS | Control native shown FPS | Gain | UART extracts in install order |
|---|---|---:|---:|---:|---|
| run 243 | Candidate | 19.7918 | 19.7350 | +0.288% | [candidate](../evidence/s31/h264-high/four-pixel-horizontal/run243-arm1-run243.log) · [control](../evidence/s31/h264-high/four-pixel-horizontal/run243-arm2-run231.log) |
| run 244 | Candidate | 19.7927 | 19.7329 | +0.303% | [candidate](../evidence/s31/h264-high/four-pixel-horizontal/run244-arm1-run243.log) · [control](../evidence/s31/h264-high/four-pixel-horizontal/run244-arm2-run231.log) |
| run 245 | Control | 19.7939 | 19.7350 | +0.298% | [control](../evidence/s31/h264-high/four-pixel-horizontal/run245-arm1-run231.log) · [candidate](../evidence/s31/h264-high/four-pixel-horizontal/run245-arm2-run243.log) |
| run 246 | Control | 19.7950 | 19.7359 | +0.299% | [control](../evidence/s31/h264-high/four-pixel-horizontal/run246-arm1-run231.log) · [candidate](../evidence/s31/h264-high/four-pixel-horizontal/run246-arm2-run243.log) |

Shown FPS change by fixture, as the range across the four comparisons.

| Fixture | Candidate shown FPS change across four comparisons |
|---|---:|
| 480×480 B0 | +0.288% to +0.303% |
| 340×340 B0 | +0.042% to +0.061% |
| 400×400 B0 | +0.133% to +0.188% |
| 320×320 B2 | -0.117% to -0.103% |
| 480×270 B2 | -0.164% to -0.124% |

## Reading the result

On the native fixture the four candidate boots measured 19.7918 to 19.7950 shown FPS and the four control boots 19.7329 to 19.7359 in [the panel records](../panel.csv) (percentages above come from the linked UART pass timings). The distance between the two groups is many times the variation inside either group, so the native gain is outside the boot-to-boot spread.

The change is not a gain everywhere. Both B2 fixtures lost in every pass, and each range in the per-fixture table stays on one side of zero. The table gives ranges and not per-boot values for the centered fixtures, so their spread cannot be read from this page. The per-boot values are in the per-fixture measurements linked below.

The filter became smaller and permanent internal decoder memory did not change.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [four-pixel horizontal and vertical luma filter study](h264-four-pixel-filters.md), which measured the B2 fixtures again.

## Evidence

The memory records identify both measured ELFs. [Candidate memory](../evidence/s31/h264-high/four-pixel-horizontal/run243-memory.json) · [Control memory](../evidence/s31/h264-high/combined-luma-six-tap/run231-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
