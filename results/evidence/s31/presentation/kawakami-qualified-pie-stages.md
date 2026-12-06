# Kawakami h264_dec presentation stages by boot on Mosaico (ESP32-S31): row worker with and without qualified PIE kernels

These are the per-boot stage timings and kernel qualification records behind the kernel qualification study on the [matched decoders page](../../../s31/h264-matched-decoders.md). Running the qualified PIE kernels on the row worker changed decode by +0.02% on the 300×300 clip and -1.50% on the native 480×480 clip, and shown throughput by -0.10% and -0.07%. `h264_k_tap6v_s16` matched C on 2/64 cases and `vdec_k_bilinear` on 0/64, and the other kernels matched on 64/64. Only `vdec_k_pack` and `vdec_k_unpack` ran as PIE kernels on these clips.

## Setup

- Decoder: Kawakami h264_dec with row reconstruction on a core-1 worker. The control uses scalar kernels. The candidate qualifies each PIE kernel against C on the board and dispatches the ones that pass.
- Output: native 480×480 presentation. The 300×300 clip is scaled to fill the panel.
- Boots: four boots in ABBA order (control, candidate, candidate, control).
- Units: stage costs are milliseconds per shown frame. The stage columns follow the `TAB5PANEL` counters of the UART record: `decode`, `slot_wait`, `csc`, `endian`, `ppa`, `pack`, `submit` (LCD submission) and `wait` (LCD wait).

## Results

Mean of the two boots of each arm:

| Source | Row worker, scalar kernels, decode fps | Row worker, qualified PIE, decode fps | Change | Row worker, scalar kernels, shown fps | Row worker, qualified PIE, shown fps | Change |
|---|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | 31.509 | 31.516 | +0.02% | 12.275 | 12.263 | -0.10% |
| high_480x480_30 | 12.674 | 12.483 | -1.50% | 6.111 | 6.107 | -0.07% |

### Boot 1: control, row worker with scalar kernels

Boot id 11298763670852263520 · ELF 0c08354e0ce2

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, scalar kernels | 31.507 | 12.274 | 41.946 | 0.003 | 26.707 | 6.680 | 5.512 | 13.452 | 1.922 | 11.242 |
| high_480x480_30 | Row worker, scalar kernels | 12.673 | 6.110 | 93.071 | 0.003 | 69.881 | 0.000 | 0.000 | 4.528 | 1.916 | 20.051 |

### Boot 2: candidate, row worker with qualified PIE kernels

Boot id 10263017412474714978 · ELF 21238f1969a5

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, qualified PIE | 31.513 | 12.263 | 41.429 | 0.004 | 26.993 | 6.974 | 5.519 | 13.450 | 1.880 | 11.141 |
| high_480x480_30 | Row worker, qualified PIE | 12.482 | 6.106 | 92.454 | 0.004 | 70.596 | 0.000 | 0.000 | 4.506 | 1.882 | 19.961 |

### Boot 3: candidate, row worker with qualified PIE kernels

Boot id 9874946500178920128 · ELF 21238f1969a5

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, qualified PIE | 31.518 | 12.263 | 41.442 | 0.004 | 26.984 | 6.968 | 5.522 | 13.454 | 1.883 | 11.137 |
| high_480x480_30 | Row worker, qualified PIE | 12.485 | 6.107 | 92.419 | 0.004 | 70.593 | 0.000 | 0.000 | 4.496 | 1.883 | 19.969 |

### Boot 4: control, row worker with scalar kernels

Boot id 4647673618184256048 · ELF 0c08354e0ce2

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker, scalar kernels | 31.510 | 12.276 | 41.933 | 0.003 | 26.708 | 6.674 | 5.511 | 13.452 | 1.922 | 11.240 |
| high_480x480_30 | Row worker, scalar kernels | 12.675 | 6.112 | 93.040 | 0.003 | 69.863 | 0.000 | 0.000 | 4.527 | 1.916 | 20.054 |

## Kernel qualification on core 1

The qualification, dispatch and execution records below are identical in boots 2 and 3.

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

[Qualification and dispatch counters and UART records of the four boots](kawakami-qualified-pie.log)
