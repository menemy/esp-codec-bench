# SIMD DC reconstruction in libvpx VP8 and VP9 on ESP32-S3

On TriviaPOD (ESP32-S3), [SIMD](../../docs/method.md#glossary) DC reconstruction raised whole-frame libvpx VP8 decode throughput from **43.991 to 45.993 FPS (+4.55%)** on both boards and was Kept for VP8. The VP9 differences (−0.47% and −0.49%) were Inconclusive. Each comparison timed both arms in one boot on each board. All rows are decode only.

## Setup

| Item | Value |
| --- | --- |
| Boards | TriviaPOD (ESP32-S3), repeat 1 and repeat 2 (two boards of the same model) |
| Decoder | libvpx VP8 and VP9, scalar DC reconstruction against SIMD DC reconstruction in one firmware image |
| Fixtures | 24-frame 320×192 clips, one VP8 and one VP9 |
| Clocks | 240 MHz CPU, 80 MHz PSRAM (stated for the VP8 runs) |
| Passes | Each rate pools four timed 24-frame passes per arm on one board. CRC checks ran in separate verification passes. |
| Display | None. Decode only: native 466×466 shown FPS and presentation-stage timings were not measured. |

## Results

### VP8

| Board | Scalar decode FPS | SIMD decode FPS | Change |
| --- | ---: | ---: | ---: |
| repeat 1 and repeat 2, same values | 43.991 | **45.993** | +4.55% |

Each arm matched all 24 I420 frame CRCs, and the SIMD path handled 27,820 of 27,824 calls on each board.

### VP9

| Board | Scalar decode FPS | SIMD decode FPS | Change |
| --- | ---: | ---: | ---: |
| repeat 1 | **15.348** | 15.276 | −0.47% |
| repeat 2 | **15.331** | 15.256 | −0.49% |

Both arms matched 24/24 I420 frame CRCs on each board, and SIMD handled 937 of 938 calls on each.

## Reading the result

The VP8 clip calls DC reconstruction far more often than the VP9 clip (27,824 calls against 938), which fits the larger VP8 effect. The VP9 difference on each board fell below the TriviaPOD decode threshold.

## Evidence

- [VP8 timing and CRC counters for both boards](../evidence/s3/libvpx-vp8-dc.log)
- [VP9 timing and CRC counters for both boards](../evidence/s3/libvpx-vp9-dc.log)
- [DC reconstruction in the other decoders](decoder-and-display-trials.md#decoder-kernels-on-repeat-2)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
