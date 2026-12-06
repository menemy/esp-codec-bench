# H.264 High presentation stages by boot on Mosaico (ESP32-S31): Kawakami h264_dec and two-thread FFmpeg

These are the per-boot stage timings behind the comparison of two-thread FFmpeg with Kawakami h264_dec on the [matched decoders page](../../../s31/h264-matched-decoders.md). FFmpeg gained +54.36% decode and +42.33% shown throughput on the 300×300 clip, and +66.72% and +49.89% on the native 480×480 clip. Both decoders used the same presenter, so the stage columns are directly comparable.

## Setup

- Control: Kawakami h264_dec with row reconstruction on a core-1 worker and qualified PIE kernels.
- Candidate: two-thread FFmpeg.
- Output: native 480×480 presentation. The 300×300 clip is scaled to fill the panel.
- Boots: four boots in ABBA order (control, candidate, candidate, control).
- Units: stage costs are milliseconds per shown frame. The stage columns follow the `TAB5PANEL` counters of the UART record: `decode`, `slot_wait`, `csc`, `endian`, `ppa`, `pack`, `submit` (LCD submission) and `wait` (LCD wait).

## Results

Mean of the two boots of each arm:

| Source | Row worker, qualified PIE, decode fps | FFmpeg, two threads, decode fps | Change | Row worker, qualified PIE, shown fps | FFmpeg, two threads, shown fps | Change |
|---|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | 31.514 | 48.647 | +54.36% | 12.271 | 17.465 | +42.33% |
| high_480x480_30 | 12.483 | 20.812 | +66.72% | 6.106 | 9.152 | +49.89% |

### Boot 1: control, row worker with qualified PIE kernels

Boot id 13562898923870095997 · ELF 21238f1969a5

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, qualified PIE | 31.510 | 12.266 | 41.408 | 0.004 | 26.990 | 6.969 | 5.522 | 13.452 | 1.880 | 11.139 |
| high_480x480_30 | Row worker, qualified PIE | 12.482 | 6.105 | 92.476 | 0.004 | 70.588 | 0.000 | 0.000 | 4.505 | 1.881 | 19.962 |

### Boot 2: candidate, two-thread FFmpeg

Boot id 715744251018954938 · ELF 21f48102330a

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | FFmpeg, two threads | 48.646 | 17.466 | 16.138 | 0.720 | 27.407 | 6.876 | 5.497 | 25.891 | 1.887 | 10.737 |
| high_480x480_30 | FFmpeg, two threads | 20.857 | 9.153 | 38.065 | 0.435 | 70.045 | 0.000 | 0.000 | 5.427 | 3.137 | 52.047 |

### Boot 3: candidate, two-thread FFmpeg

Boot id 2360415761456730388 · ELF 21f48102330a

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | FFmpeg, two threads | 48.647 | 17.465 | 16.142 | 0.719 | 27.405 | 6.877 | 5.496 | 25.893 | 1.886 | 10.731 |
| high_480x480_30 | FFmpeg, two threads | 20.767 | 9.152 | 38.067 | 0.435 | 70.054 | 0.000 | 0.000 | 6.687 | 3.169 | 50.755 |

### Boot 4: control, row worker with qualified PIE kernels

Boot id 3513767896218876952 · ELF 21238f1969a5

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, qualified PIE | 31.518 | 12.277 | 41.351 | 0.004 | 26.982 | 6.971 | 5.519 | 13.456 | 1.882 | 11.136 |
| high_480x480_30 | Row worker, qualified PIE | 12.484 | 6.107 | 92.438 | 0.004 | 70.583 | 0.000 | 0.000 | 4.501 | 1.884 | 19.964 |

## Kernel qualification on core 1

The qualification, dispatch and execution records below are identical in boots 1 and 4.

| Kernel | Built | Cases where PIE matched C | C CRC | PIE CRC |
|---|---:|---:|---|---|
| `h264_k_tap6_u8` | 1 | 64/64 | `45246f3f` | `45246f3f` |
| `h264_k_tap6_s16` | 1 | 64/64 | `68bb3b8f` | `68bb3b8f` |
| `h264_k_tap6v_s16` | 1 | 2/64 | `5ca749ba` | `ad5f0625` |
| `h264_k_weight_u8` | 1 | 64/64 | `94af9726` | `94af9726` |
| `h264_k_weight_bi_u8` | 1 | 64/64 | `eb5a6dea` | `eb5a6dea` |
| `vdec_k_avg_u8` | 1 | 64/64 | `d724a52e` | `d724a52e` |
| `vdec_k_bilinear` | 1 | 0/64 | `9ff01399` | `83ed162b` |
| `vdec_k_copy` | 1 | 64/64 | `d457d5ef` | `d457d5ef` |
| `vdec_k_pack` | 1 | 64/64 | `03ebaf95` | `03ebaf95` |
| `vdec_k_unpack` | 1 | 64/64 | `47665a96` | `47665a96` |
| `vdec_k_unpack_rows` | 1 | 64/64 | `92c11903` | `92c11903` |

Per-clip dispatch records for the two six-tap kernels:

| Clip | Kernel | Dispatch | Cases matched | C CRC | PIE CRC | PIE calls |
|---|---|---|---:|---|---|---|
| bbb_high_300x300_30 | `h264_k_tap6v_s16` | Scalar fallback | 2/64 | `5ca749ba` | `ad5f0625` | None observed |
| high_480x480_30 | `h264_k_tap6v_s16` | Scalar fallback | 2/64 | `5ca749ba` | `ad5f0625` | None observed |
| bbb_high_300x300_30 | `h264_k_tap6_u8` | PIE qualified on core 1 | 64/64 | `45246f3f` | `45246f3f` | None observed |
| high_480x480_30 | `h264_k_tap6_u8` | PIE qualified on core 1 | 64/64 | `45246f3f` | `45246f3f` | None observed |

PIE kernels executed:

- bbb_high_300x300_30: `vdec_k_pack`, `vdec_k_unpack`
- high_480x480_30: `vdec_k_pack`, `vdec_k_unpack`

## Evidence

[UART records of the four boots](kawakami-ffmpeg-matched.log)
