# H.264 High on Mosaico (ESP32-S31): 64-byte alignment of eight-wide chroma prediction

Kept. Aligning FFmpeg’s eight-wide chroma prediction function to 64 bytes raised native shown FPS on the 480×480 Big Buck Bunny stream in the `_b0` fixture group: **19.2857 shown FPS** against 19.2317 for the original control image (+0.281%), and 19.2805 against 19.2325 with the install order reversed (+0.249%). Both binaries used 18,999 bytes of permanent internal decoder RAM.

## Setup

- Board and panel: Mosaico (ESP32-S31), native 480×480 output on an 80 MHz display clock.
- Candidate: FFmpeg H.264 with the eight-wide chroma prediction function aligned to 64 bytes (run 85). The same aligned binary ran in all five comparisons.
- Controls: a rebuilt control in two comparisons, the original control image (run 68) in two, and an earlier original image (run 49) in one, which gives the cumulative gain over that image.
- Fixture: 480×480 Big Buck Bunny High B0, SHA-256 `45bdb1a279262eb40a19908cca98fe15e780ff8b7ebafda102a5f5ede57167f5`.
- Boots: five paired comparisons, ten boots. Each boot checked 60 decoded frames in display order and timed eight decode passes.
- Measurement: shown FPS pools the 120 completed native frames and elapsed microseconds from two 16-row presentation passes. Decode FPS and native shown FPS are defined in the [method notes](../../docs/method.md).

## Results

Install order runs from top to bottom within each pair. In each comparison, the higher shown FPS is bold.

| Evidence key | Install | Firmware | Decode FPS | Native shown FPS | Ordered frame CRCs matched | Permanent internal decoder RAM (bytes) | UART |
|---|---:|---|---:|---:|---:|---:|---|
| run 85 | 1 | Aligned | 22.454 | **19.2808** | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/aligned-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run85-arm1-aligned.log) |
| run 85 | 2 | Rebuilt control | 22.402 | 19.2332 | 60/60 | [19,009](../evidence/s31/h264-high/chroma8-alignment/rebuilt-control-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run85-arm2-rebuilt-control.log) |
| run 87 | 1 | Rebuilt control | 22.394 | 19.2392 | 60/60 | [19,009](../evidence/s31/h264-high/chroma8-alignment/rebuilt-control-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run87-arm1-rebuilt-control.log) |
| run 87 | 2 | Aligned | 22.454 | **19.2819** | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/aligned-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run87-arm2-aligned.log) |
| run 88 | 1 | Original control | 22.402 | 19.2317 | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/original-control-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run88-arm1-original-control.log) |
| run 88 | 2 | Aligned | 22.465 | **19.2857** | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/aligned-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run88-arm2-aligned.log) |
| run 89 | 1 | Aligned | 22.459 | **19.2805** | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/aligned-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run89-arm1-aligned.log) |
| run 89 | 2 | Original control | 22.400 | 19.2325 | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/original-control-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run89-arm2-original-control.log) |
| run 92 | 1 | Aligned | 22.462 | **19.2847** | 60/60 | [18,999](../evidence/s31/h264-high/chroma8-alignment/aligned-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run92-arm1-aligned.log) |
| run 92 | 2 | Earlier original image | 22.324 | 19.1710 | 60/60 | [19,083](../evidence/s31/h264-high/chroma8-alignment/original-run49-memory.json) | [Capture](../evidence/s31/h264-high/chroma8-alignment/run92-arm2-original-run49.log) |

All 600 frame CRCs for this stream matched across ten boots. The UARTs also contain four companion streams, bringing the total to 3,000 ordered frame CRCs.

## Reading the result

The five aligned boots measured 19.2805 to 19.2857 native shown FPS. The four boots of the rebuilt and original controls measured 19.2317 to 19.2392. The two ranges are separated by much more than the variation inside either, so the gain is outside the boot-to-boot spread in both install orders.

The rebuilt control measured slightly above the original control and used 19,009 bytes of permanent internal decoder RAM instead of 18,999. The headline figures use the original control.

The comparison with the earlier original image gives the cumulative improvement over that image: +0.593%.

## Evidence

Each row of the results table links its UART capture and memory record. [Panel measurements](../panel.csv) · [Tuning records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
