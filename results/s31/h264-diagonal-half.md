# H.264 High on Mosaico (ESP32-S31): diagonal half-pixel chroma prediction

Kept. FFmpeg’s eight-wide chroma predictor averages four neighboring samples when both coordinates are half a pixel. On the 480×480 Big Buck Bunny stream in the `_b0` fixture group this path reached **19.4312 shown FPS** against 19.3057 for its matched control. Against the original image of the preceding integer-copy configuration it reached 19.4288 versus 19.3035 (+0.649%) with the original image installed first and 19.4299 versus 19.3077 (+0.633%) with the candidate installed first. All three firmware images used 18,999 bytes of permanent internal decoder RAM.

## Setup

- Board and panel: Mosaico (ESP32-S31) with its 480×480 panel on an 80 MHz display clock. The 480×480 input was shown at full size. The four smaller inputs used centered, source-size rectangles.
- Candidate: FFmpeg H.264 with the four-sample average for diagonal half-pixel positions in the eight-wide chroma predictor (run 103).
- Controls: a matched control in two comparisons, and the original image of the preceding integer-copy configuration (run 96) in two.
- Fixtures: five Big Buck Bunny High streams, listed with their hashes in the second table.
- Boots: four paired comparisons, eight boots, covering both install orders for each control. Each boot checked 60 ordered decoded frames per fixture.
- Measurement: shown FPS pools completed frames and elapsed microseconds from two 60-frame presentation passes. Decode FPS and native shown FPS are defined in the [method notes](../../docs/method.md).

## Results

### Native 480×480 by boot

Install order runs from top to bottom within each comparison. Bold marks the higher native shown FPS in each comparison.

| Evidence key | Install | Firmware | Decode FPS | Native shown FPS | Ordered frame CRCs matched | Permanent internal decoder RAM (bytes) | Evidence |
|---|---:|---|---:|---:|---:|---:|---|
| run 103 | 1 | Candidate | 22.630 | **19.4312** | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/diagonal-half-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run103-arm1-diagonal-half.log) |
| run 103 | 2 | Matched control | 22.465 | 19.3057 | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/matched-control-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run103-arm2-matched-control.log) |
| run 106 | 1 | Matched control | 22.468 | 19.3028 | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/matched-control-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run106-arm1-matched-control.log) |
| run 106 | 2 | Candidate | 22.629 | **19.4271** | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/diagonal-half-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run106-arm2-diagonal-half.log) |
| run 107 | 1 | Original image | 22.464 | 19.3035 | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/original-integer-copy-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run107-arm1-original-integer-copy.log) |
| run 107 | 2 | Candidate | 22.629 | **19.4288** | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/diagonal-half-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run107-arm2-diagonal-half.log) |
| run 108 | 1 | Candidate | 22.628 | **19.4299** | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/diagonal-half-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run108-arm1-diagonal-half.log) |
| run 108 | 2 | Original image | 22.462 | 19.3077 | 60/60 | [18,999](../evidence/s31/h264-high/diagonal-half/original-integer-copy-memory.json) | [UART](../evidence/s31/h264-high/diagonal-half/run108-arm2-original-integer-copy.log) |

### Shown FPS by fixture

Each cell gives candidate / control, with the faster measurement in bold.

| Fixture | Source SHA-256 | Candidate first, matched control (run 103) | Matched control first (run 106) | Original image first (run 107) | Candidate first, original image (run 108) |
|---|---|---:|---:|---:|---:|
| bbb_480x480_b0 | `45bdb1a279262eb40a19908cca98fe15e780ff8b7ebafda102a5f5ede57167f5` | **19.4312** / 19.3057 | **19.4271** / 19.3028 | **19.4288** / 19.3035 | **19.4299** / 19.3077 |
| bbb_340x340_b0 | `4ffaf9686724981b2c9bb8bc17da426db7ab7592ccb2dc2b2aa811f4b748165e` | **15.8841** / 15.8509 | **15.8857** / 15.8517 | **15.8862** / 15.8508 | **15.8865** / 15.8514 |
| bbb_400x400_b0 | `36c11f144edfe91cac64fbe0284cb4a618772bfb7e0f669ed7089f8bb5a3079e` | **24.5113** / 24.3656 | **24.5117** / 24.3733 | **24.5144** / 24.3634 | **24.5162** / 24.3650 |
| bbb_320x320_b2 | `d14be9916bfaa1604951654f684e78963805bae1bc7de52ac7536a6e1d954ec2` | **32.6459** / 32.4090 | **32.6446** / 32.3993 | **32.6496** / 32.3972 | **32.6539** / 32.4048 |
| bbb_480x270_b2 | `25c0412a9a61c545535aabe5c4c6df4b0161f63a334b0616a61d1fad6c214d03` | **27.6027** / 27.3357 | **27.5980** / 27.3325 | **27.6055** / 27.3354 | **27.6104** / 27.3365 |

The eight boots passed all 600 frame CRC checks per comparison, for 2,400 checks overall.

## Reading the result

On the native fixture the four candidate boots measured 19.4271 to 19.4312 shown FPS and the four control boots 19.3028 to 19.3077. The two ranges are separated by much more than the variation inside either, so the gain is outside the boot-to-boot spread. The candidate was also faster on each of the four centered fixtures in every comparison.

The matched control and the original image measured alike, and decode FPS moved with shown FPS: 22.628 to 22.630 for the candidate against 22.462 to 22.468 for the controls. Memory use did not change.

This configuration is the base of the [macroblock reconstruction at `-O3` study](h264-macroblock-o3.md).

## Evidence

Each row of the per-boot table links its UART extract and memory record. [Panel measurements](../panel.csv) · [Tuning records](../tuning.csv) · [Tested optimizations](../../docs/tested-changes.md)
