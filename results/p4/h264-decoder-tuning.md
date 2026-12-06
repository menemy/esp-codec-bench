# H.264 decoder tuning on ESP32-P4

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), a DC-only 8×8 shortcut (DC8) raised Kawakami h264_dec High decode from 39.703 to 41.084 FPS on synthetic 480×320 testsrc2 clips. Batched [CABAC](../../docs/method.md#glossary) syntax renormalization raised Main from 51.457 to 51.955 FPS. Adding syntax renormalization to DC8 was Rejected as a separate step. Decode changed by +0.38% on High, +0.67% on Main and −0.18% on Baseline at 480×320. All of these comparisons are decode only: no native shown FPS and no stage timings were measured for these builds.

**The checked-in [`dc8-syntax-renorm.patch`](../../patches/dc8-syntax-renorm.patch) is not the code that was timed.** The combined patch now checks CABAC read bounds. The checks were added after the timing runs, so the rates on this page belong to the earlier binaries without them. The current patch has not been timed. This qualifies every rate measured with the combined DC8 and syntax-renormalization patch.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4 |
| Decoder | Hiroki Kawakami's h264_dec from [Tab5-Media-Player](https://github.com/Hiroki-Kawakami/Tab5-Media-Player) |
| P4 build | row worker on the second core, scratch buffers in internal [SIMD](../../docs/method.md#glossary)-capable memory, reference pictures in PSRAM, [PIE](../../docs/method.md#glossary) kernels for reconstruction |
| Tuned control | adds a CABAC residual cache and a PIE 4×4 inverse transform |
| DC8 shortcut | adds a constant to the predicted 8×8 block when only the DC coefficient is present |
| Syntax renormalization | batches CABAC syntax renormalization |
| Fixtures | six synthetic testsrc2 clips: Baseline, Main and High at two input sizes. This page reports 480×320 |
| Measurement | decode only |
| Boots | three per build, interleaved in the DC8 comparison |

Each valid boot decoded 600/600 timed frames on each of six fixtures. All 1,080 reference CRCs matched across the two input sizes and six boots of the combined comparison. Decode FPS is defined in [the method notes](../../docs/method.md).

## Results

### Each change against the tuned control

Means of three boots per build. Verdicts are those of the [tested changes](../../docs/tested-changes.md) ledger.

| Change | Profile | Tuned control decode FPS | With the change, decode FPS | Verdict |
|---|---|---:|---:|---|
| DC8 shortcut | High | 39.703 | 41.084 | Kept |
| CABAC syntax renormalization | Main | 51.457 | 51.955 | Kept |

### Syntax renormalization added to DC8

The three-boot means below predate the CABAC read-bounds checks. The checked-in patch has not been re-timed. Adding syntax renormalization to DC8 was Rejected as a separate step (at 480×320 the per-profile differences are −0.18% on Baseline, +0.67% on Main and +0.38% on High).

| Profile | DC8 alone, decode FPS | DC8 and syntax renormalization, decode FPS | Change |
|---|---:|---:|---:|
| Baseline | 55.737 | 55.635 | −0.18% |
| Main | 51.639 | 51.986 | +0.67% |
| High | 41.083 | 41.239 | +0.38% |

## Reading the result

The DC8 shortcut reduced work on the High fixture. With both changes High remains about 41 decode FPS on the synthetic fixture. The per-boot rows of the [tuning table](h264-tuning.csv) differ by a few thousandths of an FPS within a build, so the three changes in the second table are repeatable, but each is below 1%.

The roughly 41 FPS High result and the DC8 and syntax-renormalization comparisons use synthetic testsrc2 clips. The sections below summarise the checks on the captured 480×480 High stream (not redistributed) and on Big Buck Bunny.

## Vertical filter correctness on the captured High stream

The decoder with every PIE kernel enabled failed the CRC check on the captured High stream: only 40/90 output frames matched the reference CRC. The mismatches span frames 6–44 and 48–58 inclusive, counting from zero. The first mismatch was at input access unit (AU) 6, a P slice with 95 macroblocks using 8×8 transforms. Frame 4 passed with 100 such macroblocks.

A replay with eight kernel selections isolated the error to `h264_k_tap6v_s16`. Switching that one function to portable C restored 90/90 while retaining the row worker and the other PIE kernels. AU 6 then matched the reference CRC `81ae6eb6`. The PIE version of that kernel also failed 141/192 kernel probe cases.

The corrected build decoded the captured High stream at 37.358 FPS and showed 10.187 FPS with serial PPA presentation. It retained 98.42% of the 37.956 decode FPS measured with every PIE kernel on this stream. Kept (correctness fix), one boot per arm. OpenH264 was timed on the same clips: its rows are in the serial timing tables linked from the single-kernel replay.

- [Frame-by-frame CRCs of the failing decoder](captured-high-frame-crc.csv)
- [Single-kernel replay](h264-real-video.md#vertical-filter-on-captured-high-video)
- [Timed replay with the corrected filter](h264-real-video.md#timed-replay-with-the-corrected-vertical-filter)

## Decode and presentation on Big Buck Bunny

On the 480×320 Big Buck Bunny High clip, the build with the CABAC residual routine in instruction RAM (IRAM) and no profiling instrumentation passed 90/90 CRCs and decoded at 37.450 FPS. It showed 12.275 FPS with PPA colour conversion and 10.274 FPS with CPU conversion. PPA conversion was Kept (both arms in one boot). Both presenters completed all 360 timed panel transfers. LCD transfer and wait averaged 40.45 ms/frame and was the longest stage in both paths. [Correctness matrix, native presentation stages, clock sweep and JPEG results](h264-real-video.md)

## Evidence

- [Tuning results by build and boot](h264-tuning.csv)
- [Residual-cache, IDCT4 and combined DC8 and syntax-renormalization patches](../../patches)
- [P4 platform implementation](../../firmware/components/bench_kawakami/platform.c)
