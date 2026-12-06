# VP9 player profile on Mosaico (ESP32-S31): busy time by core and stage

One profiled loop of the paced VP9 player. The decoder core was the limit: core 1 was 91.4% busy and core 0 was 34.3% busy, and the player showed 828/900 pictures (13.80 fps). Entropy decoding, motion compensation and loop filtering were the largest decode stages on core 1.

## Setup

- Firmware: ELF a65bb933bfb6.
- Loop: 844 decoded, 828/900 shown (13.80 fps), 0 underruns, sampled A/V -626 to +3 ms.
- Measured window: 61.359 s including priming.
- Busy time comes from the scheduler idle counters. The tick estimate is a second, coarser measure of the same quantity.

## Results

| Core | Busy time | Busy share | Tick estimate |
|---|---:|---:|---:|
| Core 0 | 21.063 s | 34.3% | 32.8% |
| Core 1 | 56.058 s | 91.4% | 91.4% |

Stage names are the counter names of the profile: `mc` is motion compensation, `lpf` the loop filter, `itx` the inverse transform, `csc` colour conversion and `ppa` the pixel-processing accelerator call.

| Stage | Core 0 busy ms/frame | Core 1 busy ms/frame | Share of non-idle CPU | Elapsed Mcycles/frame |
|---|---:|---:|---:|---:|
| entropy | 0.00 | 17.69 | 19.6% | 5.675 |
| display | 14.34 | 0.00 | 15.9% | 12.012 |
| mc | 0.00 | 14.33 | 15.9% | 4.551 |
| decode_other | 0.00 | 13.91 | 15.4% | 4.459 |
| lpf | 0.00 | 12.30 | 13.6% | 3.952 |
| csc | 6.89 | 0.00 | 7.6% | 2.223 |
| itx | 0.00 | 4.12 | 4.6% | 1.339 |
| parse | 0.00 | 3.64 | 4.0% | 1.202 |
| ppa | 2.47 | 0.00 | 2.7% | 2.582 |
| other | 0.17 | 0.41 | 0.6% | Not recorded |

Program-counter samples taken on busy ticks, 96 per core. The core 1 list is partial and does not cover all 96 samples.

| Core 0 function | Samples |
|---|---:|
| `s31_ppa_draw` | 73 |
| `vPortExitCriticalMultiCore` | 13 |
| `spi_hal_setup_trans` | 4 |
| `panel_io_spi_tx_param` | 1 |
| `spi_hal_hw_prepare_tx` | 1 |
| `setup_priv_desc` | 1 |
| `xPortInIsrContext` | 1 |
| `check_trans_valid` | 1 |
| `dma2d_set_transfer_ability` | 1 |

| Core 1 function | Samples |
|---|---:|
| `ff_vp9_decode_block` | 15 |
| `decode_coeffs_b_8bpp` | 10 |
| `put_8tap_2d_hv_c` | 10 |
| `ff_vp9_fill_mv` | 7 |
| `loop_filter_v_8_8_c` | 7 |
| `decode_mode` | 6 |
| `put_8tap_1d_v_c` | 4 |
| `loop_filter_v_4_8_c` | 3 |
| `loop_filter_h_16_8_c` | 3 |
| `idct_idct_8x8_add_c` | 3 |

## Reading the result

All decode stages ran on core 1 and all display stages on core 0. Core 1 had almost no idle time, so decoding set the frame rate in this loop, while core 0 was busy for 34.3% of the window. The profile covers one loop, so it shows where the time goes and not how much it varies between loops.

The paced playback results for this player are on the [VP9 playback page](../../../s31/vp9-paced-playback-with-audio.md).
