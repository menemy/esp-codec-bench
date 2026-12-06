# Motion JPEG and fixed-size VP9 playback on the 466×466 panel of ESP32-S3

On TriviaPOD (ESP32-S3), two configurations sustained 15 shown FPS with audio on the full 466×466 panel. Motion JPEG at quality 75, decoded by `esp_new_jpeg`, showed 900/900 pictures at 15.00 FPS. VP9 at a fixed 234×234 source size, scaled with nearest-neighbor filtering by a two-core player, showed 5,400/5,400 frames at 15.000 FPS over audio time across six one-minute boots. That size and filter is the one to keep for full-panel VP9 with AAC. VP9 sources of 248×248 and 260×260 missed A/V sync or dropped frames, and VP9 decoded at the native 466×466 size reached at most 5.480 FPS.

## Setup

| Item | Value |
| --- | --- |
| Boards | TriviaPOD (ESP32-S3) with a 466×466 CO5300 QSPI panel. "repeat 1" and "repeat 2" are two boards of this model. Each study names its board where the records do. |
| Decoders | `esp_new_jpeg` and FFmpeg 9.1 for Motion JPEG, libvpx for VP9 |
| Motion JPEG media | One minute at 466×466 and JPEG quality 75 (Q75), 900 pictures, with audio. An eight-frame Q75 diagnostic re-encoded from the VP9 excerpt. |
| VP9 media | One-minute clips at fixed 156×156, 234×234, 248×248 and 260×260 with AAC, a 16-frame excerpt of each of the three larger sizes, and a 32-frame excerpt at the native 466×466 size |
| Paced playback | Playback with audio. A boot passes when it shows every frame, has no audio underrun and keeps the A/V offset at LCD completion within ±67 ms. |
| Unpaced playback | Audio idle |

Decode FPS, native shown FPS, paced playback and stage timings are defined in [the method notes](../../docs/method.md). **Shown at source size** means a centered picture at the encoded size on the 466×466 panel. It is not a native shown FPS. For the S3 320×192 MJPEG and MPEG controls, a centered 320×192 picture was shown, and native shown FPS for those controls has not been measured.

## Motion JPEG at 466×466

### Media and paced playback with audio

At 466×466 and JPEG quality 75, the 900-picture minute with audio occupied 25,160,472 bytes, leaving 5,352 bytes in the 24 MiB movie partition. Video averaged 3.098 Mbit/s and peaked at 3.822 Mbit/s over one second.

On repeat 1, `esp_new_jpeg` produced RGB565 directly in 36.76 ms/frame (27.20 FPS) and sustained 15.00 shown FPS on the full 466×466 panel with audio. All 900 pictures were shown with zero drops and zero audio underruns. A/V offset at panel completion ranged from −10 to +6 ms. Panel work averaged 28.05 ms/frame, with no scaling. This decode rate includes RGB565 conversion. The separate FFmpeg native-size Motion JPEG fixture measured 17.01 FPS, decode only. [S3 media and player results](player.csv) · [Board records](../board.csv) · [Paced player counters](../evidence/s3/mjpeg-q75-esp-player.log)

### FFmpeg column IDCT, colour conversion and two-core presentation

Espressif’s vector instruction extensions (EE) provide single instruction, multiple data (SIMD) operations for the IDCT and colour conversion. FFmpeg showed the same Q75 minute at 20.520 FPS unpaced with audio idle. It decoded to YUV on core 0 at 20.566 FPS while core 1 converted frames to RGB565 and drove the native panel. [FFmpeg pipeline capture](../evidence/s3/mjpeg-q75-minute-pipeline.log)

| Q75 input | Column IDCT (FFmpeg unless named) | RGB565 CSC | Decode FPS | Native shown FPS | Decode / CSC / scale / LCD wait (ms/frame) | LCD submit + wait (ms/frame) |
| --- | --- | --- | ---: | ---: | --- | ---: |
| Minute, paced with audio | esp_new_jpeg | Direct RGB565 | 27.20 to RGB565 | 15.00 (900/900 shown) | 36.76 incl. CSC / integrated / 0 / not measured | not measured (28.05 ms panel work) |
| Minute (900 frames), unpaced, serial | Scalar | Scalar | 15.051 | 6.165 | 66.442 / 66.037 / 0 / not measured | 29.548 |
| Minute (900 frames), unpaced, serial | Scalar | EE SIMD | 15.043 | 8.728 | 66.478 / 18.354 / 0 / not measured | 29.559 |
| Minute (900 frames), unpaced, serial | EE SIMD | Scalar | 21.161 | 6.992 | 47.257 / 66.037 / 0 / not measured | 29.548 |
| Minute (900 frames), unpaced, serial | EE SIMD | EE SIMD | 21.144 | 10.483 | 47.296 / 18.354 / 0 / not measured | 29.559 |
| Minute, unpaced, serial control of the pipeline comparison | EE SIMD | EE SIMD | 21.148 | 10.493 | 47.286 / 18.333 / 0 / not measured | 29.416 (6.333 + 23.083) |
| Minute, unpaced, two-core pipeline | EE SIMD | EE SIMD | 20.566 | **20.520** | 48.623 / 23.418 / 0 / not measured | 10.114 (7.824 + 2.290) |
| Diagnostic (8 frames), unpaced, serial | Scalar | Scalar | 14.899 | 6.058 | 67.12 / 67.95 / 0 / not measured | 29.55 |
| Diagnostic (8 frames), unpaced, serial | EE SIMD | Scalar | 20.868 | **6.855** | 47.92 / 67.96 / 0 / not measured | 29.55 |

Bold marks the best unpaced native shown FPS for each input. The paced row is limited to the 15 FPS schedule of the media.

**Column IDCT, decode only.** On a separate 320×192 MJPEG fixture, replacing the column pass of FFmpeg 9.1's simple IDCT with S3 EE SIMD raised decode throughput from 50.785 to 71.165 FPS (+40.13%) on repeat 2. The column IDCT was Kept (both arms in one boot). The row transform stayed scalar. Each configuration matched all 24 reference frame CRCs, and the SIMD kernel handled all 34,560 blocks in the verification pass. [MJPEG decode timings and CRC counters](../evidence/s3/mjpeg-column-idct.log)

**Colour conversion.** On repeat 1, full-range EE SIMD colour conversion reduced RGB565 conversion time from 66.037 to 18.354 ms/frame on the 900-frame Q75 minute. With SIMD column IDCT, native shown throughput rose from 6.992 to 10.483 FPS (+49.93%). With scalar IDCT, it rose from 6.165 to 8.728 FPS (Kept, one boot per arm). With EE colour conversion enabled, the column IDCT was Kept (both arms in one boot). Each converter ran in a separate firmware flash using the same JPEG packets. Both flashes alternated scalar/SIMD/SIMD/scalar IDCT in four unpaced passes with audio idle. Each IDCT arm matched all 900 YUV and RGB565 frame CRCs, and every timed pass showed 900/900 pictures. [Scalar CSC capture](../evidence/s3/mjpeg-q75-minute-panel.log) · [EE CSC capture](../evidence/s3/mjpeg-q75-minute-ee-csc.log)

**Eight-frame diagnostic.** On the same board, an eight-frame Q75 MJPEG diagnostic filled the 466×466 CO5300 panel. The FFmpeg SIMD column IDCT increased decode throughput by 40.07% and native shown throughput by 13.16%. Each arm passed all eight YUV and RGB565 frame CRCs and showed 32/32 pictures across four unpaced timing passes. [Per-pass board counters](../evidence/s3/mjpeg-q75-panel.log)

**Serial and two-core presentation.** The serial FFmpeg presenter used CPU0 to decode, convert to RGB565 and submit LCD stripes. With both EE kernels enabled, decode was the longest measured stage at 47.296 ms/frame. The LCD timer covered submission through DMA completion.

On repeat 1 the paired comparison ran in the order serial, pipeline, pipeline, serial and used one firmware image with EE column IDCT and full-range EE CSC. Moving CSC and LCD work to core 1 with two alternating 466×8 RGB565 DMA buffers raised native shown throughput by 95.55%. The LCD wait figure counts time the presenter spent blocked. Each timing pass showed all 900 frames through the last DMA completion. Each pipeline pass missed three cumulative 15 FPS deadlines at cold start, versus 900 in each serial pass. Both arms matched all 900 YUV and RGB565 reference CRCs. [Paired board counters](../evidence/s3/mjpeg-q75-minute-pipeline.log)

## Fixed-size VP9 scaled to the full panel, paced with audio

Of the fixed two-core configurations tested on repeat 2, **234×234 nearest was the only one to pass every boot**. It is the fixed VP9 size kept for 15 FPS with AAC on the full panel.

### Source sizes

| VP9 source on S3 | Target panel | Result | Decode FPS | Native shown FPS | Decode / CSC / scale / LCD wait (ms/frame) |
| --- | --- | --- | --- | --- | --- |
| Fixed 156×156 | 466×466 | 1,067/1,080 shown in one minute (17.78 FPS), 13 drops, zero audio underruns | Not measured | 17.78 | Not measured |
| Adaptive 156×156 and 234×234 | 466×466 | 1,080/1,080 shown, zero drops | Not measured | 18.00 | Not measured |
| Fixed 234×234, two-core player on repeat 2 | 466×466 | 5,400/5,400 with AAC, zero drops | 16.575 | 15.000 over audio · 14.849 incl. startup | 60.332 / 15.374 / 10.144 / 0.863 |
| Fixed 248×248, two-core player on repeat 2 | 466×466 | 2,700/2,700 with AAC, A/V lag up to 123 ms | 15.690 | 15.000 over audio (failed sync) · 14.836 incl. startup | 63.735 / 15.528 / 15.423 / 0.865 |
| Fixed 260×260, nearest on repeat 2 | 466×466 | 4,480/4,500 with AAC, worst lag 370 ms | 15.658 | 14.933 over audio · 14.730 incl. startup | 63.867 / 15.643 / 17.133 / 0.891 |

The rows use different inputs and frame rates, so no value is bold. The adaptive player completed a separate minute at 18.00 shown FPS, with 584 pictures at 234×234 and 496 at 156×156. [S3 player measurements and estimates](player.csv)

### 234×234 on repeat 2

Fixed 234×234 VP9 with AAC sustained 15 FPS on the full 466×466 panel. The two-core player completed six 900-frame minutes. All 360 active one-second intervals registered 15.00 to 15.01 shown FPS. At LCD completion, A/V offset ranged from −26 to +10 ms. All 5,760,000 audio samples played with zero underruns.

Core 0 decoded, and core 1 ran the row worker, nearest-neighbor scaling, RGB565 conversion and LCD transfers using two DMA buffers. Frame copying averaged 3.179 ms and LCD submission 3.428 ms per frame. Each boot completed 27,000 DMA bands and matched both ordered 900-frame I420 and full-panel RGB565 CRCs. [Six-boot panel counters](../evidence/s3/vp9-234-paced-full-panel.log)

With a serial presenter on the matched 900-frame minute, nearest also showed 15.000 FPS over audio time: across 12 boots it showed 10,800/10,800. Serial bilinear was Rejected. It showed 9,955/10,800 at 13.826 FPS. [Matched serial controls](vp9-fixed-comparisons.md#serial-scaling-with-audio-on-repeat-2)

### 248×248 on repeat 2

At 248×248, the same two-core pipeline showed every frame over three one-minute boots, but video lagged audio at LCD completion by up to 113, 123 and 113 ms respectively. All three exceeded the 67 ms A/V limit. Of 180 active seconds, 21 showed 14 frames and 21 showed 16, yielding 15.00 FPS over audio time. Each boot matched both ordered 900-frame CRC banks, completed all 27,000 DMA bands and played 960,000 audio samples with zero underruns. Frame copy and LCD submission averaged 3.507 and 3.631 ms/frame respectively. [Three-boot 248×248 counters](../evidence/s3/vp9-248-paced-full-panel.log)

### Six configurations on repeat 2, and repeat 1

| Source and filter | Passing boots | Shown / scheduled | Active seconds below 15 shown FPS | Decode FPS | Full-panel shown FPS, over audio time / incl. startup | Decode / copy / scale / CSC / LCD submit / wait (ms/frame) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 234×234 nearest | 6/6 | 5,400/5,400 | 0/360 | 16.575 | 15.000 / **14.849** | 60.332 / 3.179 / 10.144 / 15.374 / 3.428 / 0.863 |
| 234×234 bilinear | 5/6 | 5,400/5,400 | 25/360 | 15.632 | 15.000 / 14.846 | 63.969 / 3.216 / 17.824 / 15.487 / 3.671 / 0.893 |
| 248×248 nearest | 0/3 | 2,700/2,700 | 21/180 | 15.690 | 15.000 (failed sync) / **14.836** | 63.735 / 3.507 / 15.423 / 15.528 / 3.631 / 0.865 |
| 248×248 bilinear | 0/3 | 2,700/2,700 | 24/180 | 15.675 | 15.000 (failed sync) / 14.820 | 63.797 / 3.501 / 18.958 / 15.583 / 3.762 / 0.897 |
| 260×260 nearest | 0/5 | 4,480/4,500 | 99/300 | 15.658 | 14.933 / **14.730** | 63.867 / 3.878 / 17.133 / 15.643 / 3.869 / 0.891 |
| 260×260 bilinear (summary only, raw log not archived) | 0/5 | 4,473/4,500 | 107/300 | 15.643 | 14.910 / 14.711 | 63.926 / 3.868 / 20.245 / 15.661 / 3.974 / 0.913 |

Bold marks the better filter for each source size, on the startup-inclusive rate.

Bilinear at 234×234 showed 5,400/5,400 frames, but the first boot reached 70 ms of lag against the 67 ms limit. At 248×248 both filters showed all frames and missed sync on every boot, with worst lag of 123 ms for nearest and 153 ms for bilinear. At 260×260 nearest, each of five boots showed 896/900 frames. At 260×260, bilinear presented 4,473/4,500 frames and reached 446 ms worst lag. The summary reports zero audio underruns across 28 complete boots. Logs cover 23 boots. The five 260×260 bilinear boots are summary only, raw log not archived.

Each archived boot matched the 900-frame I420 and full-panel RGB565 references for its source and filter. Each 248×248 tier-log section contains `J6_CRC` records for `side=248` and `side=234`, and its rates use the section’s playback counters with the `side=248` CRC check. [Bilinear and 260×260 nearest boot counters](../evidence/s3/vp9-full-panel-tier-comparison.log) · [234×234 nearest](../evidence/s3/vp9-234-paced-full-panel.log) · [248×248 nearest](../evidence/s3/vp9-248-paced-full-panel.log)

On repeat 1, 234×234 nearest and bilinear each showed 5,400/5,400 at 15.000 FPS over audio and passed the ±67 ms sync check on all six boots. Bilinear reached 66 ms lag on repeat 1 and 70 ms on repeat 2. Nearest passed all twelve boots across the two boards. [Both boards, including 248×248 and 260×260 controls](vp9-fixed-comparisons.md#full-panel-replication-on-triviapod)

The bilinear pass on repeat 1 and the failed boot on repeat 2 rest on worst lags of 66 and 70 ms against the 67 ms limit, so that difference between the boards is small. Nearest is the kept filter because it passed on both boards with margin (−26 to +10 ms on repeat 2).

## Fixed-size VP9 in a centered viewport, paced with audio

These rows show the picture centered at source size. Native 466×466 shown FPS and separate scale and LCD wait timings were not measured for them.

### 234×234 and 260×260 with exact EE RGB565 conversion on repeat 1

With fixed quality and exact EE RGB565 conversion, the 234×234 source held 15 FPS with audio on repeat 1. Both one-minute passes showed all 900 pictures and finished within 3 ms of audio. With 260×260 input, decoding alone took 68.30 to 68.45 ms/frame against a 66.67 ms budget. Across those two passes the player skipped 176 pictures before decode and missed presentation of two more. All four passes played 960,000 audio samples with zero underruns and matched the first 32 I420 and RGB565 frame checks. [Per-pass player counters](fixed-vp9-exact-csc.csv)

| VP9 input | Pass | Decode service FPS | Shown / 900 | Paced shown FPS | Decode / CSC / scale / LCD wait (ms/frame) | Final A/V offset |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| 234×234 | 1 | 16.83 | 900 | 15.00 | 59.43 / 5.50 / not measured / not measured | +3 ms |
| 234×234 | 2 | 16.86 | 900 | 15.00 | 59.32 / 5.50 / not measured / not measured | +3 ms |
| 260×260 | 1 | 14.61 | 810 | 13.50 | 68.45 / 6.46 / not measured / not measured | -6,066 ms |
| 260×260 | 2 | 14.64 | 812 | 13.53 | 68.30 / 6.46 / not measured / not measured | -5,933 ms |

The two rows of each input are passes of one configuration, so no value is bold. In the CSV, `decode_service_fps` is 1000 divided by the decode time per frame during paced playback, not an isolated decode pass. The player UART identifies a centered-square viewport and the encoded dimensions. It reports a combined draw time and omits the destination rectangle and separate scale and LCD wait timers.

### SIMD motion compensation at 248×248

At fixed 248×248 on repeat 2, SIMD motion compensation (MC) raised decode throughput by 4.25% and centered shown FPS by 3.58%. Each kernel ran for four paced minutes with audio in the order scalar, SIMD, SIMD, scalar. SIMD showed 118 more pictures, but both kernels missed the 15 shown FPS target. The measured fixed size for 15 FPS with audio remains 234×234.

| Motion compensation | Decode FPS | Centered shown FPS | Shown / scheduled | Worst panel lag (ms) | Decode / CSC / combined draw (ms/frame) |
| --- | ---: | ---: | ---: | ---: | --- |
| Scalar | 14.52 | 13.72 | 3,292 / 3,600 | 5,256 | 68.86 / 4.88 / 51.74 |
| SIMD | 15.14 | **14.21** | 3,410 / 3,600 | 3,140 | 66.05 / 4.88 / 51.83 |

Scalar skipped 302 pictures before decode and dropped six at display. SIMD skipped 179 and dropped 11. All eight complete passes matched both 900-frame CRC banks and played 960,000 samples each with zero underruns. Each repeat 2 capture contains `J6_CRC` records for `side=248` and `side=234`, and the rates use the 248×248 playback counters with the `side=248` CRC check. [Per-pass board counters](../evidence/s3/vp9-248-paced-mc.log)

Over four minutes per arm on repeat 1 (summary only, raw log not archived), scalar showed 3,294 frames at 13.725 FPS and MC SIMD showed 3,407 at 14.196 FPS (+3.43%). Worst lag fell from 5.133 to 3.206 s. [Both boards: bracket, crossover and full-panel results](vp9-fixed-comparisons.md)

### SIMD loop filter added to SIMD motion compensation at 248×248

MC SIMD alone is kept for fixed 248×248 VP9 on repeat 2. In a second paced comparison, in the order MC only, MC + loop filter, MC + loop filter, MC only, adding the SIMD loop filter reduced decode throughput by 0.51% and showed nine fewer frames. Each configuration ran for four minutes with audio.

| SIMD kernels | Decode FPS | Centered shown FPS | Shown / scheduled | Worst panel lag (s) | Decode / CSC / combined draw (ms/frame) |
| --- | ---: | ---: | ---: | ---: | --- |
| MC only | 15.125 | 14.192 | 3,406 / 3,600 | 3.20 | 66.11 / 4.88 / 51.83 |
| MC + loop filter | 15.048 | 14.154 | 3,397 / 3,600 | 3.55 | 66.45 / 4.87 / 51.82 |

MC alone skipped 182 frames before decode and dropped 12 at display. With the SIMD loop filter, those counts were 197 and six. All eight complete boots matched both 900-frame I420 and panel CRC banks, with zero audio underruns. Each repeat 2 capture contains `J6_CRC` records for `side=248` and `side=234`, and the rates use the 248×248 playback counters with the `side=248` CRC check. [Per-boot board counters](../evidence/s3/vp9-248-paced-loop-filter.log)

The difference is small. In the per-boot counters the four MC-only minutes showed 851, 850, 853 and 852 of 900 frames and the four minutes with the loop filter showed 848, 850, 849 and 850, so the two sets meet at 850. Neither value is bold. The direction agrees with the decode rate and with repeat 1, where the loop filter also showed fewer frames ([centered 248×248 loop-filter comparison](vp9-fixed-comparisons.md#centered-248248-loop-filter-comparison)).

## Unpaced full-panel VP9 with a serial presenter

This is the serial baseline for the two-buffer pipeline. Each of the three VP9 encodes decoded above 15 FPS headless. The 234×234 input reached 9.533 shown FPS with nearest-neighbor scaling and 8.955 with bilinear. All three used the same 16-frame excerpt, played unpaced with audio idle on the full 466×466 CO5300.

| Input | TriviaPOD | Filter | Headless decode FPS | Native shown FPS | Decode during display / CSC / scale / LCD wait (ms/frame) | LCD submit (ms/frame) |
| --- | --- | --- | ---: | ---: | --- | ---: |
| 234×234 | repeat 2 | Nearest | 19.978 | **9.533** | 52.09 / 21.20 / 17.57 / 39.34 | 11.28 |
| 234×234 | repeat 2 | Bilinear | 19.978 | 8.955 | 51.76 / 26.45 / 24.37 / 32.51 | 14.43 |
| 248×248 | repeat 1 | Nearest | 19.050 | **8.982** | 54.64 / 19.61 / 21.12 / 34.18 | 19.02 |
| 248×248 | repeat 1 | Bilinear | 19.050 | 8.710 | 54.32 / 25.29 / 22.22 / 33.14 | 16.58 |
| 260×260 | repeat 2 | Nearest | 17.112 | **8.369** | 60.06 / 27.28 / 23.61 / 38.26 | 13.91 |
| 260×260 | repeat 2 | Bilinear | 17.112 | 8.143 | 60.08 / 20.50 / 30.32 / 32.58 | 16.11 |

CPU0 ran the decoder. CPU1 ran its row worker, scaled and converted frames to RGB565, and submitted LCD transfers. Work overlapped across cores. Shown FPS includes final LCD completion. Every size and filter matched 16/16 I420 and full-panel RGB565 frame CRCs, and showed all 32 frames across two timed passes with zero drops. [234×234 board counters](../evidence/s3/vp9-234-full-panel.log) · [248×248 and 260×260 board counters](../evidence/s3/vp9-248-260-full-panel.log)

**Panel clock.** On the 234×234 VP9 excerpt scaled to 466×466, nearest-neighbor presentation at 40 MHz QSPI reached 9.974 FPS using two overlapping RGB buffers. Direct stripes at 80 MHz reached 10.729 FPS. Both clocks passed outgoing RGB checks and completed all transfers. The 80 MHz attempt failed verification: panel readback failed calibration at 40 MHz, and the 80 MHz screen output has no visual confirmation. [All six buffering and filter comparisons](decoder-and-display-trials.md#qspi-clock-and-rgb-buffering-on-the-234234-vp9-excerpt)

## VP9 decoded at the native 466×466 size

All rows in this study are decode only on the 32-frame 466×466 VP9 excerpt: no native shown FPS and no stage timings were measured. Shown rates for this input are on the [native VP9 panel page](native-vp9-with-the-co5300-panel.md).

### Row threads and SIMD motion compensation

On repeat 2, one firmware image decoded the excerpt in three configurations. Each configuration matched all 32 reference frame CRCs and decoded 128 timed pictures.

| libvpx configuration | Decode FPS |
| --- | --- |
| One scalar thread | 3.685 |
| Two row threads, scalar | 5.064 |
| Two row threads, SIMD motion compensation | **5.480** |

SIMD motion compensation raised throughput by 8.2% over the two-thread scalar configuration (Kept, both arms in one boot). Together, row threading and SIMD delivered 1.49× the single-thread rate. Decoding alone would need another 2.74× in throughput to reach 15 FPS. A separate firmware image, comparing row threading alone, measured 3.652 and 5.209 FPS for one and two threads (Kept, both arms in one boot). [Matched UART timings and CRC counts](../evidence/s3/native-vp9-mc2t.log) · [S3 measurements](player.csv)

### Compiler settings and ESP-IDF version

On repeat 2 with ESP-IDF 6.1.1, LTO increased libvpx decode throughput on the 466×466 VP9 excerpt by 5.86% in the first trial and 5.90% in the confirmation trial (+752 application bytes). With `-Os`, decode throughput rose by 1.63% in the first trial and 1.57% in the confirmation trial (24,096 bytes saved). Both were Kept, with two boots per arm in reverse order in the confirmation trials. `-O3` reduced throughput by 25.28% and added 68,992 bytes. Each percentage uses the `-O2` control from its own four-flash trial. The separate [FFmpeg H.264 High trial](ffmpeg-compiler-optimization.md) measured a 26.55% slowdown with LTO.

| Four-flash comparison | ESP-IDF, control / variant | Variant | Decode FPS, `-O2` control | Decode FPS, variant | Variant app bytes |
| --- | --- | --- | ---: | ---: | ---: |
| LTO | 6.1.1 / 6.1.1 | LTO | 5.419 | **5.736** | 382,320 |
| LTO confirmation | 6.1.1 / 6.1.1 | LTO | 5.412 | **5.732** | 382,320 |
| Size | 6.1.1 / 6.1.1 | `-Os` | 5.420 | **5.509** | 357,472 |
| Size confirmation | 6.1.1 / 6.1.1 | `-Os` | 5.423 | **5.509** | 357,472 |
| Speed | 6.1.1 / 6.1.1 | `-O3` | **5.416** | 4.047 | 450,560 |
| IDF version | 6.1.1 / 6.0.3 | `-O2` | **5.416** | 5.377 | 376,464 |

Bold marks the faster arm of each comparison. The four first trials ran the 381,568-byte `-O2` control before and after the variant pair. Both confirmations reversed the order, with the variant on the first and last flashes. All 24 flashes ran at 240 MHz CPU and 80 MHz octal PSRAM, decoded 64 timed frames and matched all 32 reference CRCs.

Some flashes repeat a timing record exactly. Each confirmation leg has a distinct UART and flash log. The third LTO confirmation flash reproduced a control timing record of another trial. Both `-Os` confirmation flashes reproduced the benchmark extracts of the first `-Os` trial on distinct boots. The per-flash records include extract hashes and reset program counters for auditing repeated timings. [Per-flash timings and UART audit fields](vp9-idf.csv)

### Stage profile and other SIMD kernels

In a headless profile of the same 466×466 clip, enabling SIMD on two row threads reduced motion-compensation time from 143.14 to 87.44 ms/frame. With SIMD motion compensation, deblocking had the largest measured span at 110.06 ms/frame. CPU0 was 99.4% busy and CPU1 was 96.8% busy. Stage spans sum time on both cores, whose work can overlap. [Headless stage timings and core counters](../evidence/s3/native-vp9-headless-profile.log)

| Change on the 466×466 excerpt | Decode FPS, control → candidate | Effect | Evidence |
| --- | ---: | ---: | --- |
| Two row threads and SIMD loop filtering, against one scalar thread (separate firmware image) | 3.660 → 4.983 | combined gain of 36.2% | [Loop-filter UART timings and CRC counts](../evidence/s3/native-vp9-row-lpf.log) |
| SIMD inverse DCT (IDCT), one thread | 3.694 → 3.444 | reduced by 6.75% | [IDCT UART timings and CRC counts](../evidence/s3/native-vp9-idct.log) |
| SIMD for uniform edges and weighted 7/15-tap filtering, one thread | 3.752 → 3.621 | reduced by 3.5% | [Weighted loop-filter UART](../evidence/s3/native-vp9-weighted-lpf.log) |

Both configurations of each comparison matched all 32 reference frame CRCs. The SIMD IDCT and the weighted loop filter were Rejected at this size. Each comparison timed both arms in one boot.

## Evidence

- [S3 media, player measurements and estimates](player.csv)
- [Exact-CSC player counters per pass](fixed-vp9-exact-csc.csv)
- [libvpx compiler and IDF trials per flash](vp9-idf.csv)
- [Fixed-size VP9 comparisons on both boards](vp9-fixed-comparisons.md)
- [Kernel, compiler and panel clock trials](decoder-and-display-trials.md)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
