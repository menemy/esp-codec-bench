# Kawakami h264_dec presentation stages by boot on Mosaico (ESP32-S31): one core and a core-1 row worker

These are the per-boot stage timings behind the comparison of scalar reconstruction on one and two cores on the [matched decoders page](../../../s31/h264-matched-decoders.md). Moving row reconstruction to core 1 raised decode by +29.77% on the 300×300 clip and +42.01% on the native 480×480 clip, and shown throughput by +8.71% and +20.28%. The decode stage carries the difference. Colour conversion and the LCD stages are nearly the same in all four boots.

## Setup

- Decoder: Kawakami h264_dec with scalar kernels. The control decodes on one core. The candidate moves row reconstruction to a worker on core 1.
- Output: native 480×480 presentation. The 300×300 clip is scaled to fill the panel.
- Boots: four boots in ABBA order (control, candidate, candidate, control).
- Units: stage costs are milliseconds per shown frame. The stage columns follow the `TAB5PANEL` counters of the UART record: `decode`, `slot_wait`, `csc`, `endian`, `ppa`, `pack`, `submit` (LCD submission) and `wait` (LCD wait).

## Results

Mean of the two boots of each arm:

| Source | One-core decode fps | Row-worker decode fps | Change | One-core shown fps | Row-worker shown fps | Change |
|---|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | 24.279 | 31.507 | +29.77% | 11.290 | 12.274 | +8.71% |
| high_480x480_30 | 8.925 | 12.674 | +42.01% | 5.081 | 6.111 | +20.28% |

### Boot 1: control, one core

Boot id 16106955413715475520 · ELF 404dad06231c

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | One core | 24.278 | 11.290 | 49.013 | 0.004 | 26.731 | 6.676 | 5.521 | 13.720 | 1.866 | 10.927 |
| high_480x480_30 | One core | 8.924 | 5.081 | 126.218 | 0.004 | 69.876 | 0.000 | 0.000 | 4.712 | 1.869 | 19.801 |

### Boot 2: candidate, row worker

Boot id 15242934678076955405 · ELF 0c08354e0ce2

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker | 31.504 | 12.271 | 41.962 | 0.003 | 26.704 | 6.683 | 5.510 | 13.454 | 1.923 | 11.241 |
| high_480x480_30 | Row worker | 12.673 | 6.112 | 93.023 | 0.003 | 69.880 | 0.000 | 0.000 | 4.528 | 1.916 | 20.052 |

### Boot 3: candidate, row worker

Boot id 13606389832930043785 · ELF 0c08354e0ce2

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | Row worker | 31.509 | 12.276 | 41.935 | 0.003 | 26.706 | 6.674 | 5.511 | 13.456 | 1.916 | 11.236 |
| high_480x480_30 | Row worker | 12.674 | 6.111 | 93.049 | 0.003 | 69.880 | 0.000 | 0.000 | 4.530 | 1.909 | 20.048 |

### Boot 4: control, one core

Boot id 1588453938841105358 · ELF 404dad06231c

| Clip | Decoder | Decode fps | 480×480 shown fps | decode | slot_wait | csc | endian | ppa | pack | submit | wait |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_high_300x300_30 | One core | 24.280 | 11.291 | 49.004 | 0.004 | 26.731 | 6.679 | 5.515 | 13.718 | 1.855 | 10.929 |
| high_480x480_30 | One core | 8.925 | 5.081 | 126.197 | 0.004 | 69.885 | 0.000 | 0.000 | 4.702 | 1.862 | 19.810 |

## Evidence

[Worker counters and UART records of the four boots](kawakami-row-worker.log)
