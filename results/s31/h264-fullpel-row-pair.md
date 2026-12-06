# H.264 High on Mosaico (ESP32-S31): two full-pixel luma rows per iteration

Kept. The two-row copy stayed in the series. Copying two 16-byte rows per loop iteration in 16×16 full-pixel luma prediction raised native 480×480 shown FPS by **0.042–0.051%** over the original image of the preceding configuration, in both install orders on two boards. Against a matched rebuild, native gains ranged from 0.022% to 0.062%. Against the original control image, the difference between the native means exceeded the boot-to-boot spread of either arm.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board ran both install orders against the original image.
- Candidate: for eight-bit 16×16 full-pixel luma prediction, two 16-byte rows are copied per loop iteration (run 197).
- Controls: a matched rebuild of the preceding configuration, [16-byte full-pixel luma row copies](h264-fullpel-row-copy.md), which copies one row per iteration, and its original image (run 187).
- Code size and memory: the linked function grew from 32 to 76 bytes in internal instruction RAM. Permanent internal decoder memory increased from 18,977 to 19,021 bytes.
- Fixtures: five Big Buck Bunny High streams. Only the 480×480 fixture fills the display.
- Boots: eight paired comparisons. Each install ran eight timed decode passes per fixture. Each measured boot passed 300 ordered frame CRCs across all five fixtures.
- Measurement: shown FPS pools the elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | Control | First install | Candidate shown FPS | Control shown FPS | Gain | Panel and CRC extracts in install order |
| --- | --- | --- | ---: | ---: | ---: | --- |
| run 197 | Matched rebuild | Candidate | 19.6641 | 19.6598 | +0.022% | [candidate](../evidence/s31/h264-high/fullpel-row-pair/run197-arm1-run197.log) · [matched rebuild](../evidence/s31/h264-high/fullpel-row-pair/run197-arm2-matched-control.log) |
| run 198 | Matched rebuild | Candidate | 19.6637 | 19.6574 | +0.032% | [candidate](../evidence/s31/h264-high/fullpel-row-pair/run198-arm1-run197.log) · [matched rebuild](../evidence/s31/h264-high/fullpel-row-pair/run198-arm2-matched-control.log) |
| run 199 | Matched rebuild | Control | 19.6680 | 19.6611 | +0.035% | [matched rebuild](../evidence/s31/h264-high/fullpel-row-pair/run199-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/fullpel-row-pair/run199-arm2-run197.log) |
| run 200 | Matched rebuild | Control | 19.6698 | 19.6576 | +0.062% | [matched rebuild](../evidence/s31/h264-high/fullpel-row-pair/run200-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/fullpel-row-pair/run200-arm2-run197.log) |
| run 201 | Original image | Control | 19.6666 | 19.6565 | +0.051% | [original image](../evidence/s31/h264-high/fullpel-row-pair/run201-arm1-run187.log) · [candidate](../evidence/s31/h264-high/fullpel-row-pair/run201-arm2-run197.log) |
| run 202 | Original image | Control | 19.6696 | 19.6600 | +0.049% | [original image](../evidence/s31/h264-high/fullpel-row-pair/run202-arm1-run187.log) · [candidate](../evidence/s31/h264-high/fullpel-row-pair/run202-arm2-run197.log) |
| run 203 | Original image | Candidate | 19.6668 | 19.6585 | +0.042% | [candidate](../evidence/s31/h264-high/fullpel-row-pair/run203-arm1-run197.log) · [original image](../evidence/s31/h264-high/fullpel-row-pair/run203-arm2-run187.log) |
| run 204 | Original image | Candidate | 19.6668 | 19.6570 | +0.050% | [candidate](../evidence/s31/h264-high/fullpel-row-pair/run204-arm1-run197.log) · [original image](../evidence/s31/h264-high/fullpel-row-pair/run204-arm2-run187.log) |

Against the original image, all eight native presentation passes favored the candidate. Across all five fixtures, the candidate won 19 of the 20 direct comparisons on pooled shown FPS. The exception was the 320×320 fixture in the `_b2` clip group in one comparison (run 201), which fell 0.021%.

## Reading the result

This is the smallest effect in the series, and the table shows how close it is to the boot-to-boot spread. The eight candidate boots measured 19.6637 to 19.6698 native shown FPS and the eight control boots 19.6565 to 19.6611. The two ranges do not overlap, but the variation inside each range is as large as the smaller paired differences. A single pair would not resolve the effect.

The comparison with the original image uses only the boots of that control and their paired candidate boots. Its mean gain exceeded both arm spreads across the two install orders. The cost is a larger function and more permanent internal decoder memory, as listed in the setup.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [factored vertical luma filter study](h264-vertical-luma-filter.md).

## Evidence

The UART extracts contain frame CRCs, presentation timings and decoder counters. The memory records identify the measured ELFs. [Candidate memory](../evidence/s31/h264-high/fullpel-row-pair/run197-memory.json) · [Matched rebuild memory](../evidence/s31/h264-high/fullpel-row-pair/matched-control-memory.json) · [Original image memory](../evidence/s31/h264-high/fullpel-row-pair/run187-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
