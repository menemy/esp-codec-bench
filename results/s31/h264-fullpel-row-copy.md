# H.264 High on Mosaico (ESP32-S31): 16-byte full-pixel luma row copies

Inconclusive. The single-row copy stayed in the series. Copying sixteen bytes per row in 16×16 full-pixel luma prediction measured **0.080–0.182%** higher native 480×480 shown FPS than the original image of the preceding configuration, in both install orders on two boards. Against a matched rebuild of that configuration the gain was 0.060–0.104%. The candidate was faster on both presentation passes of every fixture in all four direct comparisons. The native mean difference was within the variation between passes on an original-control boot.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. The two boards ran both install orders against the original image.
- Candidate: for eight-bit 16×16 full-pixel luma prediction, the H.264 decoder copies sixteen bytes per row (run 187).
- Controls: a matched rebuild of the preceding configuration, [reused column sums in diagonal chroma prediction](h264-column-sum.md), and its original image (run 152).
- Code size and memory: the linked function occupied 32 bytes of internal instruction RAM in the candidate and 54 bytes in the control. Its address also changed. Permanent internal decoder memory fell from 18,999 to 18,977 bytes.
- Fixtures: five Big Buck Bunny High streams. Only the 480×480 fixture fills the display.
- Boots: eight paired comparisons. Each install ran eight timed decode passes per fixture. Each measured boot passed 300 ordered frame CRCs across the five fixtures.
- Measurement: shown FPS uses the total elapsed time of two 60-frame RGB565 presentation passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | Control | First install | Candidate shown FPS | Control shown FPS | Gain | Panel and CRC extracts in install order |
| --- | --- | --- | ---: | ---: | ---: | --- |
| run 187 | Matched rebuild | Candidate | 19.6521 | 19.6403 | +0.060% | [candidate](../evidence/s31/h264-high/fullpel-row-copy/run187-arm1-run187.log) · [matched rebuild](../evidence/s31/h264-high/fullpel-row-copy/run187-arm2-matched-control.log) |
| run 188 | Matched rebuild | Candidate | 19.6595 | 19.6391 | +0.104% | [candidate](../evidence/s31/h264-high/fullpel-row-copy/run188-arm1-run187.log) · [matched rebuild](../evidence/s31/h264-high/fullpel-row-copy/run188-arm2-matched-control.log) |
| run 189 | Matched rebuild | Control | 19.6583 | 19.6421 | +0.083% | [matched rebuild](../evidence/s31/h264-high/fullpel-row-copy/run189-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/fullpel-row-copy/run189-arm2-run187.log) |
| run 190 | Matched rebuild | Control | 19.6585 | 19.6396 | +0.096% | [matched rebuild](../evidence/s31/h264-high/fullpel-row-copy/run190-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/fullpel-row-copy/run190-arm2-run187.log) |
| run 191 | Original image | Control | 19.6573 | 19.6366 | +0.106% | [original image](../evidence/s31/h264-high/fullpel-row-copy/run191-arm1-run152.log) · [candidate](../evidence/s31/h264-high/fullpel-row-copy/run191-arm2-run187.log) |
| run 192 | Original image | Control | 19.6549 | 19.6191 | +0.182% | [original image](../evidence/s31/h264-high/fullpel-row-copy/run192-arm1-run152.log) · [candidate](../evidence/s31/h264-high/fullpel-row-copy/run192-arm2-run187.log) |
| run 193 | Original image | Candidate | 19.6546 | 19.6370 | +0.090% | [candidate](../evidence/s31/h264-high/fullpel-row-copy/run193-arm1-run187.log) · [original image](../evidence/s31/h264-high/fullpel-row-copy/run193-arm2-run152.log) |
| run 194 | Original image | Candidate | 19.6569 | 19.6413 | +0.080% | [candidate](../evidence/s31/h264-high/fullpel-row-copy/run194-arm1-run187.log) · [original image](../evidence/s31/h264-high/fullpel-row-copy/run194-arm2-run152.log) |

## Reading the result

The eight candidate boots measured 19.6521 to 19.6595 native shown FPS. Against the original control image, the difference between arm means exceeded the boot-to-boot spread, but it was within the spread of the two timed passes on the [original control boot](../evidence/s31/h264-high/fullpel-row-copy/run192-arm1-run152.log#L62).

The upper end of the headline range is less certain. One original-image boot measured 19.6191, well below the other seven control boots (19.6366 to 19.6421), and that pair gives the +0.182% figure. The other three direct comparisons gave +0.080% to +0.106%, which agrees with the range against the matched rebuild.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [two rows per iteration study](h264-fullpel-row-pair.md).

## Evidence

The UART extracts contain the per-frame CRCs and presentation timings. The memory records identify the measured ELFs. [Candidate memory](../evidence/s31/h264-high/fullpel-row-copy/run187-memory.json) · [Matched rebuild memory](../evidence/s31/h264-high/fullpel-row-copy/matched-control-memory.json) · [Original image memory](../evidence/s31/h264-high/fullpel-row-copy/run152-memory.json) · [Per-fixture measurements](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
