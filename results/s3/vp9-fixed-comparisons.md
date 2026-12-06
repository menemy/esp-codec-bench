# Fixed-size VP9 playback with AAC on ESP32-S3: source sizes, filters and SIMD kernels

On TriviaPOD (ESP32-S3), 234×234 VP9 scaled to the full 466×466 panel with nearest-neighbor filtering was the only fixed size and filter that passed the frame, audio and ±67 ms sync checks on every boot of both boards: twelve one-minute boots, 5,400/5,400 frames per board at 15.000 FPS over audio time. Bilinear scaling with a serial presenter was rejected: it showed 9,955/10,800 frames (13.826 FPS). At 248×248 in a centered viewport, [SIMD](../../docs/method.md#glossary) motion compensation raised shown FPS from 13.725 to 14.196 on repeat 1 (summary only, raw log not archived) and from 13.717 to 14.208 on repeat 2 and was kept. Adding the SIMD loop filter lost eight and nine frames of 3,600 and was not kept.

## Setup

| Item | Value |
| --- | --- |
| Boards | TriviaPOD (ESP32-S3) with a 466×466 CO5300 QSPI panel. "repeat 1" and "repeat 2" are two boards of this model. |
| Decoder and player | libvpx VP9 with AAC audio. Two presenters appear: a serial presenter and a two-core pipeline. In the stage rows below, the serial presenter waits 22.543 ms per shown frame on the LCD and the pipeline 0.863 ms (234×234, nearest). |
| Media | One-minute clips of 900 frames at fixed 234×234, 248×248 and 260×260 |
| Boots | A boot here is one complete one-minute playback. Each complete one-minute boot played 960,000 audio samples without underruns. |
| Pass criteria | Every frame shown, no audio underrun, and A/V offset at LCD completion within ±67 ms |
| Order | Crossovers ran in ABBA order: control, candidate, candidate, control. The records label the four legs `A1`, `B1`, `B2` and `A2`. |

All rates are paced with audio. Paced playback, shown FPS and native shown FPS are defined in [the method notes](../../docs/method.md). The centered studies show the picture at source size: native 466×466 shown throughput and separate scaling and LCD wait times were not measured for them.

## Centered 234×234 and 260×260 controls

These two controls bracket the 248×248 comparisons from below and above. The same firmware ran on both boards.

### 234×234 fixed MC control

| Same fixed-234 firmware, three audio minutes per board | repeat 1 | repeat 2 |
|---|---:|---:|
| Frames decoded / shown, out of 2,700 | 2,700 / 2,697 | 2,699 / 2,697 |
| Decoder throughput | 16.184 fps | 16.147 fps |
| Shown fps over audio time | 14.983 | 14.983 |
| Skipped before decode / dropped at display | 0 / 3 | 1 / 2 |
| Completed-panel A/V range | −170 to 0 ms | −253 to 0 ms |
| Audio underruns | 0 | 0 |

Summary only, raw log not archived in this repository.

### 260×260 fixed MC control

| Same fixed-260 firmware, three minutes per board | repeat 1 | repeat 2 |
|---|---:|---:|
| Frames shown in each 900-frame pass | 813, 812, 814 | 815, 813, 815 |
| Decoder throughput | 14.429 fps | 14.452 fps |
| Shown fps over audio time | 13.550 | 13.572 |
| Skipped before decode / dropped at display | 258 / 3 | 254 / 3 |
| Worst video lag | 5,923 ms | 5,856 ms |
| Audio underruns | 0 | 0 |

Summary only, raw log not archived in this repository.

The two boards agree: 14.983 shown FPS on both at 234×234, and 13.550 and 13.572 at 260×260.

## Centered 248×248 motion compensation comparison

SIMD motion compensation (MC) raised decode and shown throughput on both boards, and neither kernel reached 15 shown FPS at this size.

### 248×248 completed scalar/MC crossover

| Board and kernel, four minutes each | Decoder fps | Shown fps | Shown / 3,600 | Skipped before decode | Dropped at display | Worst panel lag |
|---|---:|---:|---:|---:|---:|---:|
| repeat 1 scalar | 14.535 | 13.725 | 3,294 | 300 | 6 | 5.133 s |
| repeat 1 MC SIMD | 15.135 | **14.196** | 3,407 | 181 | 12 | 3.206 s |
| repeat 2 scalar | 14.523 | 13.717 | 3,292 | 302 | 6 | 5.256 s |
| repeat 2 MC SIMD | 15.141 | **14.208** | 3,410 | 179 | 11 | 3.140 s |

Bold marks the better kernel on each board. In the per-boot counters of repeat 2, the four scalar minutes showed 822, 823, 823 and 824 of 900 frames and the four SIMD minutes 852, 852, 852 and 854, so the boots agree. Each repeat 2 capture contains `J6_CRC` records for `side=248` and `side=234`, and the rates use the 248×248 playback counters with the `side=248` CRC check. [Repeat 2 per-boot counters](../evidence/s3/vp9-248-paced-mc.log). Repeat 1 crossover: summary only, raw log not archived.

### Legs of the crossover

The crossover is also recorded leg by leg. Each leg is two complete one-minute boots (1,800 scheduled frames). The pooled row sums the two SIMD legs of repeat 1.

| Board | Kernel | Leg (evidence key) | Complete minutes | Decoded | Shown / scheduled | Decoder fps | Shown fps | Skipped before decode | Dropped at display | Worst video lag |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| repeat 1 | Scalar | `A1` | 2 | 1,650 | 1,646 / 1,800 | 14.535 | 13.717 | 150 | 4 | 5.133 s |
| repeat 1 | MC SIMD | `B1` | 2 | Not listed | 1,703 / 1,800 | 15.129 | 14.192 | 91 | 6 | 3.206 s |
| repeat 1 | MC SIMD | `B2` | 2 | Not listed | 1,704 / 1,800 | 15.141 | 14.200 | 90 | 6 | 3.200 s |
| repeat 1 | MC SIMD | `B1` + `B2` | 4 | Not listed | 3,407 / 3,600 | 15.135 | 14.196 | 181 | 12 | 3.206 s |
| repeat 2 | Scalar | `A1` | 2 | 1,649 | 1,645 / 1,800 | 14.524 | 13.708 | 151 | 4 | 5.256 s |
| repeat 2 | MC SIMD | `B1` | 2 | Not listed | 1,704 / 1,800 | 15.135 | 14.200 | 90 | 6 | 3.140 s |

Repeat 1 legs (`A1`, `B1`, `B2`): summary only, raw log not archived.

## Centered 248×248 loop-filter comparison

All rates below are paced with audio on a centered source-size viewport. Each board completed an ABBA crossover with four minutes per setting. Both CRC banks matched, with zero audio underruns. Adding loop-filter SIMD to MC lost eight frames on repeat 1 and nine on repeat 2. Native shown throughput was not measured in these boots. In the repeat 2 log, each capture has `J6_CRC` records for `side=248` and `side=234`, and the rates use the 248×248 playback counters and the matching `side=248` check. [Repeat 1 crossover](../evidence/s3/presentation/vp9-248-centered-abba.log) · [Repeat 2 crossover](../evidence/s3/vp9-248-paced-loop-filter.log)

| Board and kernel, four complete minutes per row | Decoder fps | Shown fps | Shown / 3,600 | Skipped before decode | Dropped at display | Worst panel lag |
|---|---:|---:|---:|---:|---:|---:|
| repeat 1 MC only | 15.114 | 14.179 | 3,403 | 184 | 13 | 3.246 s |
| repeat 1 MC + loop-filter SIMD | 15.040 | 14.146 | 3,395 | 199 | 6 | 3.503 s |
| repeat 2 MC only | 15.125 | 14.192 | 3,406 | 182 | 12 | 3.200 s |
| repeat 2 MC + loop-filter SIMD | 15.048 | 14.154 | 3,397 | 197 | 6 | 3.550 s |

The first MC-only leg (`A1`) of this comparison, two complete minutes per board, showed 1,701/1,800 frames (14.175 FPS) on both repeat 1 and repeat 2. Decode was 15.115 and 15.113 FPS respectively. Worst panel lag was 3.246 and 3.200 s. Each skipped 92 frames before decode and dropped seven at display.

The loss is small, and no value is bold. In the per-boot counters, repeat 1 showed 851, 850, 851 and 851 of 900 frames with MC only and 849, 849, 849 and 848 with the loop filter. Repeat 2 showed 851, 850, 853 and 852 with MC only and 848, 850, 849 and 850 with the loop filter, so its two sets meet at 850. Both boards point the same way, and the decoder rate fell on both.

## Full-panel pipeline

On repeat 2, the two-core player scaled the fixed 234×234 VP9 input to the full 466×466 panel with nearest-neighbor filtering. All six one-minute boots met the ±67 ms A/V sync threshold. No other size or filter passed every boot.

| Source and filter to 466×466 | Boots passing / complete | Shown frames / expected | Decoder fps | Shown fps over audio time | Shown fps including startup | Worst video lag | Seconds below 15 fps |
|---|---:|---:|---:|---:|---:|---:|---:|
| 234 nearest | 6/6 | 5,400/5,400 | 16.575 | 15.000 | 14.849 | 26 ms | 0/360 |
| 234 bilinear | 5/6 | 5,400/5,400 | 15.632 | 15.000 | 14.846 | 70 ms | 25/360 |
| 248 nearest | 0/3 | 2,700/2,700 | 15.690 | 15.000 (failed sync) | 14.836 | 123 ms | 21/180 |
| 248 bilinear | 0/3 | 2,700/2,700 | 15.675 | 15.000 (failed sync) | 14.820 | 153 ms | 24/180 |
| 260 nearest | 0/5 | 4,480/4,500 | 15.658 | 14.933 | 14.730 | 370 ms | 99/300 |
| 260 bilinear (summary only, raw log not archived) | 0/5 | 4,473/4,500 | 15.643 | 14.910 | 14.711 | 446 ms | 107/300 |

The summary covers 28 boots. Logs cover 23, and the five 260×260 bilinear boots are summary only, raw log not archived. Each 248×248 tier-log section contains `J6_CRC` records for `side=248` and `side=234`, and its rates use the section’s playback counters with the `side=248` CRC check. Startup-inclusive FPS runs from first decode through the final LCD completion. [234×234 nearest boot counters](../evidence/s3/vp9-234-paced-full-panel.log) · [248×248 nearest](../evidence/s3/vp9-248-paced-full-panel.log) · [Bilinear and 260×260 nearest boot counters](../evidence/s3/vp9-full-panel-tier-comparison.log)

## Full-panel replication on TriviaPOD

The two-core VP9 player ran the same fixed clips and AAC to the 466×466 panel on both boards. At 234×234, nearest passed frame, audio and ±67 ms sync checks on all twelve one-minute boots across the two boards. Each board showed 5,400/5,400 at 15.000 FPS. Bilinear showed every frame on both boards, but one repeat 2 boot reached 70 ms lag. All completed boots had zero audio underruns. [Repeat 1 full-panel captures](../evidence/s3/presentation/vp9-replication-pipeline.log) · [Repeat 2 filter and sync controls](../evidence/s3/vp9-full-panel-tier-comparison.log)

**234×234 nearest**

| Same firmware and media, six complete minutes per board | repeat 1 | repeat 2 |
|---|---:|---:|
| Decoder throughput, fps | 16.546 | 16.575 |
| Shown fps over audio time | 15.000 | 15.000 |
| Shown fps from first decode to final LCD completion | 14.848 | 14.849 |
| Decode / copy, ms per frame | 60.438 / 3.175 | 60.332 / 3.179 |
| Scale / color conversion, ms per frame | 10.137 / 15.374 | 10.144 / 15.374 |
| LCD submit / wait, ms per frame | 3.428 / 0.863 | 3.428 / 0.863 |

**234×234 bilinear**

| Same bilinear firmware, six boots per board | repeat 1 | repeat 2 |
|---|---:|---:|
| Boots passing frame, sync and audio checks | 6/6 | 5/6 |
| Completed-frame A/V range, ms | −66 to +10 | −70 to +10 |
| Decoder throughput, fps | 15.630 | 15.632 |
| Shown fps over audio time | 15.000 | 15.000 |
| Shown fps from first decode to last LCD completion | 14.846 | 14.846 |
| Active one-second intervals below 15 shown fps | 23/360 | 25/360 |
| Decode / copy, ms per frame | 63.979 / 3.210 | 63.969 / 3.216 |
| Scale / color conversion, ms per frame | 17.813 / 15.486 | 17.824 / 15.487 |
| LCD submit / wait, ms per frame | 3.670 / 0.892 | 3.671 / 0.893 |

The bilinear pass count differs between the boards on worst lags of 66 and 70 ms against the 67 ms limit. The other bilinear rows are nearly equal on the two boards.

**248×248 nearest.** Both boards missed sync on every boot despite showing every frame.

| Same firmware, three one-minute boots per board | repeat 1 | repeat 2 |
|---|---:|---:|
| Shown / expected frames | 2,700 / 2,700 | 2,700 / 2,700 |
| Decoder throughput, fps | 15.689 | 15.690 |
| Shown fps over audio time | 15.000 (failed sync) | 15.000 (failed sync) |
| Shown fps from first decode to final LCD | 14.837 | 14.836 |
| Active one-second intervals below 15 shown fps | 20 / 180 | 21 / 180 |
| Completed-panel A/V range | −133 to +6 ms | −123 to +6 ms |
| Decode / copy, ms per frame | 63.739 / 3.499 | 63.735 / 3.507 |
| Scale / color conversion, ms per frame | 15.414 / 15.527 | 15.423 / 15.528 |
| LCD submit / wait, ms per frame | 3.630 / 0.865 | 3.631 / 0.865 |

**260×260 nearest.** Every minute ended four frames short on each board.

| Five complete boots per board, same firmware | repeat 1 | repeat 2 |
|---|---:|---:|
| Panel frames shown / expected | 4,480 / 4,500 | 4,480 / 4,500 |
| Decoder throughput, fps | 15.659 | 15.658 |
| Shown fps over audio time | 14.933 | 14.933 |
| Shown fps from first decode to last LCD completion | 14.733 | 14.730 |
| Completed-frame A/V range, ms | −366 to +6 | −370 to +6 |
| Played audio samples / underruns | 4,800,000 / 0 | 4,800,000 / 0 |
| Decode / copy, ms per decoded frame | 63.861 / 3.872 | 63.867 / 3.878 |
| Scale / color conversion, ms per displayed frame | 17.124 / 15.644 | 17.133 / 15.643 |
| LCD submit / wait, ms per displayed frame | 3.869 / 0.891 | 3.869 / 0.891 |

## Serial scaling with audio on repeat-2

With a serial presenter, nearest-neighbor scaling held 15.000 shown FPS and bilinear scaling did not. Bilinear in place of nearest was rejected.

The two-worker VP9 player scaled the 234×234 source to the full 466×466 panel on repeat 2. Each filter ran for twelve complete 900-frame boots in nearest/bilinear/bilinear/nearest order (six boots per leg). Both played all 11,520,000 AAC samples per filter without underruns. Nearest met the frame-count and ±67 ms sync targets on all twelve boots. Bilinear showed 845 fewer pictures. Stages are measured on this paced minute. [Serial frame, stage and sync counters](../evidence/s3/presentation/vp9-234-serial-abba.log)

| Pooled across the nearest/bilinear/bilinear/nearest order | Nearest | Bilinear |
|---|---:|---:|
| Complete one-minute boots passing playback checks | 12/12 | 0/12 |
| Shown / expected | 10,800 / 10,800 | 9,955 / 10,800 |
| Skipped before decode / dropped at display | 0 / 0 | 689 / 156 |
| Decoder throughput, fps | 16.288 | 14.566 |
| Shown fps over audio time | **15.000** | 13.826 |
| Shown fps from first decode to final LCD | 14.844 | 13.663 |
| Decode / copy, ms per decoded frame | 61.394 / 3.358 | 68.654 / 3.294 |
| Scale / color conversion, ms per shown frame | 11.564 / 15.693 | 18.788 / 15.732 |
| LCD submit / wait, ms per shown frame | 3.978 / 22.543 | 4.047 / 22.554 |

The two serial bilinear legs showed 4,975 and 4,980 of 5,400 frames (13.819 and 13.833 FPS), so the legs agree. Worst video lag reached 4.026 s.

The table below sets the first serial legs beside six boots of the two-core pipeline. With nearest, both players reached 15.000 shown FPS. The pipeline reduced time blocked on the LCD by 21.68 ms/frame. With bilinear, the pipeline raised the first serial leg's 13.819 to 15.000 shown FPS, with one boot 3 ms beyond the sync limit. [Two-core controls](../evidence/s3/vp9-full-panel-tier-comparison.log) · [Nearest pipeline stages](../evidence/s3/vp9-234-paced-full-panel.log)

| Six one-minute boots per setting | Serial bilinear, first leg (`B1`) | Serial nearest, first leg (`A1`) | Two-core bilinear |
|---|---:|---:|---:|
| Boots passing frame, sync and audio checks | 0/6 | 6/6 | 5/6 |
| Panel frames shown / expected | 4,975 / 5,400 | 5,400 / 5,400 | 5,400 / 5,400 |
| Skipped before decode / dropped at display | 345 / 80 | 0 / 0 | 0 / 0 |
| Decoder throughput, fps | 14.566 | 16.288 | 15.632 |
| Shown fps over audio time | 13.819 | 15.000 | 15.000 |
| Shown fps from first decode to final LCD completion | 13.658 | 14.844 | 14.846 |
| Completed-panel A/V range, ms | −4,006 to 0 | −16 to +3 | −70 to +10 |
| Decode / copy, ms per decoded frame | 68.651 / 3.293 | 61.395 / 3.358 | 63.969 / 3.216 |
| Scale / color conversion, ms per shown frame | 18.784 / 15.734 | 11.563 / 15.690 | 17.824 / 15.487 |
| LCD submit / wait, ms per shown frame | 4.046 / 22.554 | 3.977 / 22.546 | 3.671 / 0.893 |

## Serial filters at 248×248 on repeat 2

With a serial presenter at 248×248, neither filter passed sync on any boot. A three-boot leg ran for each position in nearest/bilinear/bilinear/nearest order. The four legs showed 2,460, 2,368, 2,365 and 2,462 of 2,700 frames respectively. Compared with the first serial nearest leg, two-core nearest recovered all 240 missing frames and reduced worst lag from 4.600 s to 123 ms. Two-core bilinear also showed 2,700/2,700, at 15.675 decode and 15.000 shown FPS, with up to 153 ms lag. [Serial frame and stage records](../evidence/s3/presentation/vp9-248-serial-filter.log) · [Two-core controls](../evidence/s3/vp9-full-panel-tier-comparison.log)

| Pooled serial playback on repeat 2 | Nearest, both legs (`A1` + `A2`) | Bilinear, both legs (`B1` + `B2`) |
|---|---:|---:|
| Shown / expected frames | 4,922 / 5,400 | 4,733 / 5,400 |
| Decoder throughput, fps | 14.441 | 13.882 |
| Shown fps over audio time | **13.672** | 13.147 |
| Shown fps from first decode to final LCD completion | 13.507 | 12.982 |
| Skipped before decode / dropped at display | 402 / 76 | 586 / 81 |
| Completed-frame A/V range, ms | −4,600 to +6 | −6,743 to 0 |
| AAC samples played / underruns | 5,760,000 / 0 | 5,760,000 / 0 |
| Decode / copy, ms per decoded frame | 69.246 / 3.551 | 72.038 / 3.562 |
| Scale / color conversion, ms per shown frame | 16.352 / 15.823 | 19.701 / 15.831 |
| LCD submit / wait, ms per shown frame | 4.142 / 22.585 | 4.114 / 22.581 |

The two legs of each filter agree (2,460 and 2,462 for nearest, 2,368 and 2,365 for bilinear), and the filters differ by far more.

## Fixed-234 CPU sampling

On repeat 1, the instrumentation sampled two VP9 decoder workers over 60.719 s. Display on core 0 accounted for 31.7% of non-idle CPU. The largest decoder costs were loop filtering (19.8%) and motion compensation (15.6%). Core 0 was 89.9% busy and core 1 was 61.6% busy. The board reported a concurrent draw span of 50.90 ms including wait. The baseline used 240 MHz CPU and 80 MHz PSRAM. Player rates at 160 MHz CPU or 40 MHz PSRAM were not measured. [Baseline, sampler and playback counters](../evidence/s3/presentation/vp9-234-sampling.log)

| Stage | Core 0 busy ms per decoded frame | Core 1 busy ms per decoded frame | Share of non-idle CPU |
|---|---:|---:|---:|
| Display | 32.51 | 0.00 | 31.7% |
| Loop filter | 9.09 | 11.20 | 19.8% |
| Motion compensation | 6.56 | 9.43 | 15.6% |
| Entropy decode | 5.55 | 5.82 | 11.1% |
| Inverse transforms | 2.28 | 2.93 | 5.1% |
| Other decoder work | 0.00 | 4.83 | 4.7% |
| Color conversion | 0.00 | 4.67 | 4.6% |
| Parsing | 1.85 | 2.76 | 4.5% |
| Other tasks | 3.00 | 0.11 | 3.0% |

Sampling itself costs frames, so the profile describes shares and not playback rates:

| Same repeat 1 fixed-234 clip, first complete boot | Uninstrumented | Profile enabled |
|---|---:|---:|
| Frames decoded / shown | 900 / 900 | 896 / 895 |
| Shown fps over the audio minute | 15.000 | 14.917 |
| Mean decode / color conversion / concurrent draw, ms | 60.29 / 4.48 / 50.56 | 62.51 / 4.69 / 50.90 |
| Sampled A/V range | −6 to +3 ms | −380 to −6 ms |
| Audio samples / underruns | 960,000 / 0 | 960,000 / 0 |

The separate VP9 profile on Mosaico (ESP32-S31) showed 828/900 (13.80 FPS), decoded 844 frames and recorded zero underruns. Core 1 was 91.4% busy and core 0 was 34.3% busy. Entropy decode used 17.69 ms per decoded frame on core 1, motion compensation 14.33 ms and loop filtering 12.30 ms. [Mosaico sampling window and stage counters](../evidence/s31/presentation/vp9-profile.md)

## Player rebuilds on repeat 1

Four player builds were rebuilt with a 32 KiB instruction cache and 64-byte data-cache lines. The audio players also changed playback code, so these measurements compare complete builds and do not isolate the cache setting. The counters give paced rates. Independent decode throughput and LCD-completion stage timings were not measured. [Player UARTs before and after the rebuild](../evidence/s3/presentation/vp9-cache-rebuilds.log)

The four builds are named by what they show. The names in backticks are the section labels of the UART file.

| Rebuilt player, 32 KiB instruction cache (evidence key) | Displayed viewport on 466×466 panel | Complete minutes | Frames shown / expected | Shown fps | Sampled A/V range |
|---|---|---:|---:|---:|---:|
| Full panel from the small source (`fill`) | Full panel, 156×156 source | 3 | 3,240 / 3,240 | 18.000 | −5 to −5 ms |
| Full panel from the larger source (`sharp`) | Full panel, 234×234 source | 3 | 2,859 / 2,880 | 15.883 | −815 to −2 ms |
| Centered with audio (`sound`) | Centered 256×144 | 3 | 2,700 / 2,700 | 15.000 | +3 to +3 ms |
| Centered without audio (`silent`) | Centered 256×144 | 4 | 3,596 / 3,600 | 14.983 | Audio disabled |

The rebuilt full-panel player on the 156×156 source played every frame at 18 FPS with a 5 ms sampled lag. On the 234×234 source it dropped 21 frames and reached 815 ms lag.

Before the rebuild, the same four players showed 1,067/1,080 (17.78 FPS) for `fill`, 8/960 for `sharp`, 2,694/2,700 (14.967 FPS) for `sound` and 891/900 (14.850 FPS) for `silent`. The rebuilt `silent` player ran four consecutive loops on one boot. Each loop lost one frame by its first interval report.

## Evidence

- UART extracts are linked in each section. The centered 234×234 and 260×260 controls and the repeat 1 motion-compensation crossover and legs are summary only, raw log not archived.
- [Source sizes, Motion JPEG and native VP9 on the same board](native-motion-jpeg-and-fixed-vp9-tiers.md)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
