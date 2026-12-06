# H.264 High on Mosaico (ESP32-S31): reused column sums in diagonal chroma prediction

Kept for native 480×480. Reusing the preceding column sum in diagonal half-pixel chroma prediction raised native 480×480 shown FPS by **0.100–0.152%** against the original image of the preceding configuration, in both install orders on each of two boards. The centered 340×340 and 400×400 fixtures in the `_b0` clip group also gained in all four direct comparisons. In the `_b2` clip group, 480×270 lost 0.064–0.094%, and 320×320 ranged from −0.011% to +0.015%.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board completed both install orders against the original image.
- Candidate: the eight-wide, eight-bit chroma put at diagonal half-pixel positions keeps a running column sum (run 152). For each output row it sums the two source pixels in the first column. Each iteration computes the next column sum, averages the four pixels as `(left + right + 2) >> 2`, and retains the right sum for the next output.
- Controls: a matched rebuild of the preceding configuration in the first four comparisons, and its original published image (run 143) in the last four. The preceding configuration is [eight-wide chroma prediction at `-O3`](h264-chroma8-o3.md).
- Code size and memory: on the measured build the function shrank from 1,218 to 1,154 bytes. Each build used 18,999 permanent internal decoder bytes.
- Fixtures: five Big Buck Bunny High streams. Only the 480×480 fixture fills the display.
- Boots: eight paired comparisons. Each fresh install ran eight timed decode passes per fixture and verified 300 ordered frame CRCs across all five fixtures.
- Measurement: shown FPS pools the elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | Control | First install | Candidate shown FPS | Control shown FPS | Gain | Panel and CRC extracts in install order |
| --- | --- | --- | ---: | ---: | ---: | --- |
| run 152 | Matched rebuild | Candidate | 19.6361 | 19.6156 | +0.105% | [candidate](../evidence/s31/h264-high/column-sum/run152-arm1-run152.log) · [matched rebuild](../evidence/s31/h264-high/column-sum/run152-arm2-matched-control.log) |
| run 154 | Matched rebuild | Candidate | 19.6386 | 19.6102 | +0.145% | [candidate](../evidence/s31/h264-high/column-sum/run154-arm1-run152.log) · [matched rebuild](../evidence/s31/h264-high/column-sum/run154-arm2-matched-control.log) |
| run 156 | Matched rebuild | Control | 19.6401 | 19.6108 | +0.149% | [matched rebuild](../evidence/s31/h264-high/column-sum/run156-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/column-sum/run156-arm2-run152.log) |
| run 159 | Matched rebuild | Control | 19.6345 | 19.6068 | +0.141% | [matched rebuild](../evidence/s31/h264-high/column-sum/run159-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/column-sum/run159-arm2-run152.log) |
| run 160 | Original image | Candidate | 19.6392 | 19.6162 | +0.117% | [candidate](../evidence/s31/h264-high/column-sum/run160-arm1-run152.log) · [original image](../evidence/s31/h264-high/column-sum/run160-arm2-run143.log) |
| run 161 | Original image | Candidate | 19.6409 | 19.6111 | +0.152% | [candidate](../evidence/s31/h264-high/column-sum/run161-arm1-run152.log) · [original image](../evidence/s31/h264-high/column-sum/run161-arm2-run143.log) |
| run 162 | Original image | Control | 19.6330 | 19.6134 | +0.100% | [original image](../evidence/s31/h264-high/column-sum/run162-arm1-run143.log) · [candidate](../evidence/s31/h264-high/column-sum/run162-arm2-run152.log) |
| run 163 | Original image | Control | 19.6356 | 19.6125 | +0.118% | [original image](../evidence/s31/h264-high/column-sum/run163-arm1-run143.log) · [candidate](../evidence/s31/h264-high/column-sum/run163-arm2-run152.log) |

## Reading the result

The gain is small, so it has to be read against the boot-to-boot spread. The eight candidate boots measured 19.6330 to 19.6409 native shown FPS and the eight control boots 19.6068 to 19.6162. The lowest candidate boot is above the highest control boot, so the direction is outside the spread on the native fixture. The matched rebuild and the original image gave the same picture.

The benefit depends on content. The B0 fixtures gained, 480×270 B2 lost in every direct comparison, and the 320×320 B2 result changed sign between comparisons, which places it inside the spread. The verdict therefore applies to native 480×480 output.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [full-pixel luma row copy study](h264-fullpel-row-copy.md).

## Evidence

The linked UART extracts retain frame CRCs, panel timings and decoder counters. The memory records identify the measured ELFs. [Candidate RAM](../evidence/s31/h264-high/column-sum/run152-memory.json) · [Matched rebuild RAM](../evidence/s31/h264-high/column-sum/matched-control-memory.json) · [Original image RAM](../evidence/s31/h264-high/column-sum/run143-memory.json) · [Per-fixture panel results](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
