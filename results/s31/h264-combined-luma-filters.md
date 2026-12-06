# H.264 High on Mosaico (ESP32-S31): factored horizontal and vertical luma filters

Kept: the next study in the series builds on this configuration. Extending the coefficient factoring from the vertical to the horizontal eight-wide luma put filter raised native 480×480 shown FPS by **0.170–0.197%** over the original image of the preceding configuration, in both install orders on two boards. The candidate won all 40 paired presentation passes across the five fixtures, and the filter and permanent decoder memory both shrank.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board ran both install orders.
- Candidate: the coefficient factoring of the vertical filter is extended to the eight-wide, eight-bit horizontal luma put filter (run 231). For center, neighboring and outer pair sums C, N and O, the filter evaluates `5 × (4 × C − N) + O` before rounding and clipping.
- Control: the original image of the preceding configuration, the [factored vertical luma filter](h264-vertical-luma-filter.md) alone (run 223).
- Code size and memory: the linked horizontal filter shrank from 410 to 360 bytes. Permanent internal decoder memory fell from 18,969 to 18,919 bytes.
- Fixtures: five Big Buck Bunny High streams. Only the 480×480 fixture fills the display.
- Boots: four paired comparisons. Each install ran eight timed decode passes per fixture. Every measured boot passed all 300 ordered frame CRCs.
- Measurement: shown FPS pools the elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | First install | Candidate native shown FPS | Control native shown FPS | Gain | UART extracts in install order |
|---|---|---:|---:|---:|---|
| run 231 | Candidate | 19.7344 | 19.7006 | +0.172% | [candidate](../evidence/s31/h264-high/combined-luma-six-tap/run231-arm1-run231.log) · [control](../evidence/s31/h264-high/combined-luma-six-tap/run231-arm2-run223.log) |
| run 232 | Candidate | 19.7364 | 19.7029 | +0.170% | [candidate](../evidence/s31/h264-high/combined-luma-six-tap/run232-arm1-run231.log) · [control](../evidence/s31/h264-high/combined-luma-six-tap/run232-arm2-run223.log) |
| run 233 | Control | 19.7349 | 19.7001 | +0.177% | [control](../evidence/s31/h264-high/combined-luma-six-tap/run233-arm1-run223.log) · [candidate](../evidence/s31/h264-high/combined-luma-six-tap/run233-arm2-run231.log) |
| run 234 | Control | 19.7363 | 19.6975 | +0.197% | [control](../evidence/s31/h264-high/combined-luma-six-tap/run234-arm1-run223.log) · [candidate](../evidence/s31/h264-high/combined-luma-six-tap/run234-arm2-run231.log) |

## Reading the result

The four candidate boots measured 19.7344 to 19.7364 native shown FPS and the four control boots 19.6975 to 19.7029. The distance between the two groups is several times the variation inside either group, so the gain is outside the boot-to-boot spread. The control varied more than the candidate, which accounts for most of the difference between the smallest and the largest gain.

The gain comes with a smaller filter and less permanent internal decoder memory, so the change costs nothing in size.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [four-pixel horizontal luma filter study](h264-four-pixel-horizontal.md).

## Evidence

The memory records identify both measured ELFs. [Candidate memory](../evidence/s31/h264-high/combined-luma-six-tap/run231-memory.json) · [Control memory](../evidence/s31/h264-high/vertical-luma-six-tap/run223-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
