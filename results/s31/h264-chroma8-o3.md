# H.264 High on Mosaico (ESP32-S31): eight-wide chroma prediction compiled at `-O3`

Kept. Compiling only the eight-wide chroma put function at `-O3` raised native 480×480 shown FPS by **0.084–0.144%** over the original image of the preceding configuration, across four direct comparisons on two boards. The candidate led on all five Big Buck Bunny fixtures in each direct comparison. Decoder memory did not change.

## Setup

- Boards and panel: two Mosaico (ESP32-S31) boards, each with a 480×480 panel on an 80 MHz display clock. Each board ran both install orders against the original image.
- Candidate: the [macroblock reconstruction at `-O3`](h264-macroblock-o3.md) configuration, plus FFmpeg 9.1’s eight-wide, eight-bit chroma put function, `put_h264_chroma_mc8_8_c`, compiled with GCC’s function attribute `__attribute__((optimize("O3")))` (run 143). The measured result stays; GCC’s manual ("Common Function Attributes") qualifies that the `optimize` function attribute is meant for debugging and is not suited to production code, where the production form is a separate translation unit with per-file flags.
- Controls: a matched rebuild that omits the attribute, and the original image of the preceding configuration (run 137).
- Memory: all three images use 18,999 permanent internal decoder bytes and 111,264 bytes of decoder tables in external RAM.
- Fixtures: five Big Buck Bunny High streams. The 480×480 fixture fills the display. The remaining fixtures are centered at source size.
- Boots: six paired comparisons, 12 boots. Each arm booted the indicated image, timed eight decode passes per fixture and presented two 60-frame passes. Each boot verified 300 ordered frame CRCs.
- Measurement: shown FPS is 120 divided by the combined elapsed seconds from the two panel passes. See the [method notes](../../docs/method.md) for the definitions.

## Results

Native 480×480 shown FPS for each paired comparison.

| Evidence key | Control | First install | Candidate shown FPS | Control shown FPS | Gain | Panel and CRC extracts in install order |
| --- | --- | --- | ---: | ---: | ---: | --- |
| run 143 | Matched rebuild | Candidate | 19.6101 | 19.5900 | +0.103% | [candidate](../evidence/s31/h264-high/chroma8-o3/run143-arm1-run143.log) · [matched rebuild](../evidence/s31/h264-high/chroma8-o3/run143-arm2-matched-control.log) |
| run 144 | Matched rebuild | Control | 19.6120 | 19.5852 | +0.137% | [matched rebuild](../evidence/s31/h264-high/chroma8-o3/run144-arm1-matched-control.log) · [candidate](../evidence/s31/h264-high/chroma8-o3/run144-arm2-run143.log) |
| run 146 | Original image | Candidate | 19.6119 | 19.5955 | +0.084% | [candidate](../evidence/s31/h264-high/chroma8-o3/run146-arm1-run143.log) · [original image](../evidence/s31/h264-high/chroma8-o3/run146-arm2-run137.log) |
| run 147 | Original image | Control | 19.6142 | 19.5878 | +0.135% | [original image](../evidence/s31/h264-high/chroma8-o3/run147-arm1-run137.log) · [candidate](../evidence/s31/h264-high/chroma8-o3/run147-arm2-run143.log) |
| run 149 | Original image | Candidate | 19.6135 | 19.5853 | +0.144% | [candidate](../evidence/s31/h264-high/chroma8-o3/run149-arm1-run143.log) · [original image](../evidence/s31/h264-high/chroma8-o3/run149-arm2-run137.log) |
| run 150 | Original image | Control | 19.6134 | 19.5896 | +0.122% | [original image](../evidence/s31/h264-high/chroma8-o3/run150-arm1-run137.log) · [candidate](../evidence/s31/h264-high/chroma8-o3/run150-arm2-run143.log) |

## Reading the result

The gain is small, so it has to be read against the boot-to-boot spread. The six candidate boots measured 19.6101 to 19.6142 shown FPS. The six control boots measured 19.5852 to 19.5955. The lowest candidate boot is above the highest control boot, so the direction of the effect is outside the spread. The size is less certain: the control boots varied more than the candidate boots, and that variation accounts for much of the distance between the smallest and the largest gain.

The gain against the matched rebuild (+0.103% and +0.137%) falls inside the range measured against the original image, so the rebuild did not shift the control.

The extracts record the board model. The repeat for each comparison is unrecorded.

This configuration is the control of the [diagonal chroma column-sum study](h264-column-sum.md).

## Evidence

The linked UART extracts retain panel timing, per-frame CRCs and decoder counters, with the board field normalized to the model. The RAM records identify the measured ELF for each build. [Candidate RAM](../evidence/s31/h264-high/chroma8-o3/run143-memory.json) · [Matched rebuild RAM](../evidence/s31/h264-high/chroma8-o3/matched-control-memory.json) · [Original image RAM](../evidence/s31/h264-high/chroma8-o3/run137-memory.json) · [Per-fixture panel results](../panel.csv) · [CRC records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
