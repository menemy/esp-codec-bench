# H.264 High on Mosaico (ESP32-S31): factored vertical luma filter

Kept: the next study in the series builds on this configuration. Factoring the six-tap coefficients in the eight-wide vertical luma put filter raised native 480×480 shown FPS by **0.151–0.192%** over the original image of the preceding configuration, in both install orders on two boards. The candidate won all 40 paired presentation passes across five fixtures, and the filter and permanent decoder memory both shrank.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board ran both install orders.
- Candidate: the eight-wide, eight-bit vertical luma put filter adds three symmetric sample pairs. For center, neighboring and outer pair sums C, N and O, it computes `5 × (4 × C − N) + O` (run 223). This gives the same six-tap result as `20 × C − 5 × N + O` before rounding and clipping.
- Control: the original image of the preceding configuration, [two full-pixel luma rows per iteration](h264-fullpel-row-pair.md) (run 197).
- Code size and memory: the linked filter shrank from 592 to 540 bytes. Permanent internal decoder memory fell from 19,021 to 18,969 bytes.
- Fixtures: five Big Buck Bunny High streams. Only the 480×480 fixture fills the display.
- Boots: four paired comparisons. Each install ran eight timed decode passes per fixture. Every measured boot passed all 300 ordered frame CRCs.
- Measurement: shown FPS pools the elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | First install | Candidate shown FPS | Control shown FPS | Gain | UART extracts in install order |
|---|---|---:|---:|---:|---|
| run 223 | Candidate | 19.7008 | 19.6712 | +0.151% | [candidate](../evidence/s31/h264-high/vertical-luma-six-tap/run223-arm1-run223.log) · [control](../evidence/s31/h264-high/vertical-luma-six-tap/run223-arm2-run197.log) |
| run 224 | Candidate | 19.7023 | 19.6691 | +0.169% | [candidate](../evidence/s31/h264-high/vertical-luma-six-tap/run224-arm1-run223.log) · [control](../evidence/s31/h264-high/vertical-luma-six-tap/run224-arm2-run197.log) |
| run 225 | Control | 19.7019 | 19.6662 | +0.181% | [control](../evidence/s31/h264-high/vertical-luma-six-tap/run225-arm1-run197.log) · [candidate](../evidence/s31/h264-high/vertical-luma-six-tap/run225-arm2-run223.log) |
| run 226 | Control | 19.7033 | 19.6656 | +0.192% | [control](../evidence/s31/h264-high/vertical-luma-six-tap/run226-arm1-run197.log) · [candidate](../evidence/s31/h264-high/vertical-luma-six-tap/run226-arm2-run223.log) |

## Reading the result

The four candidate boots measured 19.7008 to 19.7033 native shown FPS and the four control boots 19.6656 to 19.6712. The distance between the two groups is several times the variation inside either group, so the gain is outside the boot-to-boot spread.

The control varied more than the candidate, and the gain was larger in the two comparisons that installed the control first. With two pairs per install order, the table cannot separate an order effect from ordinary variation between boots.

The factored form produces the same filter output and needs less code, so the change costs no memory.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [factored horizontal and vertical luma filter study](h264-combined-luma-filters.md).

## Evidence

The memory records identify the measured firmware by ELF digest. [Candidate memory](../evidence/s31/h264-high/vertical-luma-six-tap/run223-memory.json) · [Control memory](../evidence/s31/h264-high/vertical-luma-six-tap/run197-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
