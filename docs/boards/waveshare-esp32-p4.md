# Waveshare ESP32-P4 WiFi6 Touch LCD 3.5

- **Native-sized landscape playback.** Two frame slots with eight-row windows showed 480×320 Big Buck Bunny H.264 High at 21.588 native shown FPS. The 25.369 FPS configuration also draws one window per frame with 16-row transfers (two frame slots, one window per frame and 16-row transfers). The same log reports a failed decoder kernel probe (the vertical six-tap filter failed 141 of 192 cases, every other kernel passed 192 of 192). With that kernel in portable C the serial rate on the same clip is 12.252 FPS. The corrected two-slot rate was not measured.
- **H.264 High decode.** On that 480×320 clip, Kawakami h264_dec with a row worker reached 37.721 decode FPS in the window-test firmware with all pixel kernels using the processor’s vector instructions (PIE). In a separate serial-replay comparison, the all-PIE control reached 37.465 and the build with the vertical six-tap filter in portable C reached 36.602.
- **Main limit:** LCD transfer. The serial PPA presenter spent 40.452 ms/frame in LCD transfer and completion wait against 32.497 in decode and dispatch. The landscape presenter is outside this repository. The standalone firmware opens a 320×480 portrait canvas, so a 480×320 input does not fill it.

Decode FPS, native shown FPS, shown FPS and stage timings are defined in [the method page](../method.md).

## Hardware as measured

| Item | Value | Stated by |
|---|---|---|
| Chip | ESP32-P4, chip revision ≥3.0. The result pages name core 0 (decode and copy) and core 1 (row worker, two-slot presentation). | [Board preset](../../firmware/boards/sdkconfig.waveshare-p4-35) · [README](../../README.md) |
| CPU clock | 400 MHz | [Board preset](../../firmware/boards/sdkconfig.waveshare-p4-35) |
| PSRAM | Enabled at 200 MHz. Capacity unrecorded. | [Board preset](../../firmware/boards/sdkconfig.waveshare-p4-35) |
| Flash | 16 MB, DIO mode | [Board preset](../../firmware/boards/sdkconfig.waveshare-p4-35) |
| Panel | ST7796. 320×480 portrait canvas in the standalone firmware through the Waveshare board support package, 480×320 in the archived landscape firmware. Bus clock unrecorded. | [README](../../README.md) · [Build script](../../scripts/build.py) |
| Accelerators | Pixel-processing accelerator (PPA) for colour conversion, hardware JPEG decoder | [H.264 on public video](../../results/p4/h264-real-video.md) |
| ESP-IDF | v6.1.1 in the standalone build. The archived playback studies used v6.1.1 with the branch predictor disabled. Some archived board-table rows record v6.0.3 (see the notes under the decode table). | [Build script](../../scripts/build.py) · [FFmpeg native playback](../../results/p4/ffmpeg-native.md) · [Board table](../../results/board.csv) |
| Kawakami h264_dec | Revision `ff39716a38d238397ec997e4a3437f5976a9f10c`, PIE kernels, row worker on the second core, scratch buffers in internal memory and reference pictures in PSRAM | [Board table](../../results/board.csv) · [Decoder tuning](../../results/p4/h264-decoder-tuning.md) |

## Decode throughput by codec

Decode FPS measures decoder output in memory. Synthetic inputs use testsrc2 and film inputs use Big Buck Bunny. Hardware JPEG also includes the input copy and uses an RGB error tolerance. The other checks compare frame CRCs. The build combining the DC-only 8×8 shortcut (DC8) with syntax renormalization in the entropy decoder (CABAC) was timed before the read-bounds checks were added. The checked-in patch has not been re-timed. [Decoder tuning](../../results/p4/h264-decoder-tuning.md)

| Codec and profile | Decoder and configuration | Input | Decode FPS | Output check | Source |
|---|---|---|---:|---|---|
| H.264 Baseline | Kawakami h264_dec with CABAC residual cache, PIE 4×4 inverse transform and DC-only 8×8 path plus syntax renormalization (DC-only 8×8 control: 55.737) | 480×320, testsrc2 | 55.635, mean of three boots | 600/600 decoded per boot, 30 frame CRCs per fixture on each boot (1,080 matches across six fixtures and six boots) | [Tuning table](../../results/p4/h264-tuning.csv) |
| H.264 Baseline | Kawakami h264_dec, PIE and row worker, no patches | 480×320, testsrc2 | 52.002 and 52.006 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | FFmpeg 9.1, one thread, `-O2` | 480×320, testsrc2 | 36.671 and 36.694 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | esp_h264 1.5.0 | 480×320, testsrc2, 20 fps encode | 62.628 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Baseline | Kawakami h264_dec, portable-C vertical filter, DC-only 8×8 and syntax renormalization (control without the two: 42.349 / 42.350) | 480×320, Big Buck Bunny, 90 frames | 47.270 (boot 1) and 47.271 (boot 2) | 1,800 decoded, 90/90 CRCs per boot | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 Main | Kawakami h264_dec with DC-only 8×8 and syntax renormalization (DC-only 8×8 alone: 51.639) | 480×320, testsrc2 | 51.986, mean of three boots | 600/600 decoded per boot, 30 frame CRCs per fixture on each boot (1,080 matches across six fixtures and six boots) | [Tuning table](../../results/p4/h264-tuning.csv) |
| H.264 Main | Kawakami h264_dec, PIE and row worker, no patches | 480×320, testsrc2 | 45.374 and 45.376 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Main | FFmpeg 9.1, one thread, `-O2` | 480×320, testsrc2 | 32.422 and 32.427 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 Main | Kawakami h264_dec, portable-C vertical filter, DC-only 8×8 and syntax renormalization (control: 29.949 / 29.949) | 480×320, Big Buck Bunny, 90 frames | 36.081 (boot 1) and 36.080 (boot 2) | 1,800 decoded, 90/90 CRCs per boot | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High | Kawakami h264_dec with DC-only 8×8 and syntax renormalization (DC-only 8×8 alone: 41.083) | 480×320, testsrc2 | 41.239, mean of three boots | 600/600 decoded per boot, 30 frame CRCs per fixture on each boot (1,080 matches across six fixtures and six boots) | [Tuning table](../../results/p4/h264-tuning.csv) |
| H.264 High | Kawakami h264_dec, PIE and row worker, no patches | 480×320, testsrc2 | 35.351 and 35.354 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | FFmpeg 9.1, one thread, `-O2` | 480×320, testsrc2 | 30.620 and 30.621 | 600/600 decoded, 30 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | OpenH264 2.6.0-esp2 | 480×320, testsrc2, 20 fps encode | 18.436 | 800/800 decoded, 40 CRCs checked | [Board table](../../results/board.csv) |
| H.264 High | Kawakami h264_dec, PIE build, code executed from PSRAM | 480×320, Big Buck Bunny, 90 frames | 40.192 (summary only, raw log not archived) | 20 passes of 90 pictures, CRC checks before and after | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High | Kawakami h264_dec, all-PIE window-test firmware, code in flash | 480×320, Big Buck Bunny, 90 frames | 37.721, median in one boot | 1,800 frames per arm, 90/90 CRCs | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High | Kawakami h264_dec in the serial-replay firmware, vertical six-tap filter in portable C (all-PIE serial control 37.465) | 480×320, Big Buck Bunny, 90 frames | 36.602 | 1,800 timed decodes, 90/90 CRCs | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High | Kawakami h264_dec, portable-C vertical filter, DC-only 8×8 and syntax renormalization (control: 28.917 / 28.916) | 480×320, Big Buck Bunny, 90 frames | 33.817 (boot 1) and 33.816 (boot 2) | 1,800 decoded, 90/90 CRCs per boot | [H.264 on public video](../../results/p4/h264-real-video.md) |
| HEVC Main | FFmpeg 9.1, archived row | 480×320, Big Buck Bunny, archived stream | 15.255 | 8 timed passes. 2400/2400 decoded, 300 CRCs checked | [Board table](../../results/board.csv) |
| HEVC Main | FFmpeg, one thread, arithmetic RGB conversion | 480×320, Big Buck Bunny, regenerated 300-frame stream | 14.500 | 8 timed passes per boot. 300 distinct frame CRCs per boot, 1,200 matches across the four boots of the two builds | [HEVC stages](../../results/p4/hevc-stages.md) |
| HEVC Main | FFmpeg, one thread, lookup-table RGB conversion | 480×320, Big Buck Bunny, regenerated 300-frame stream | 14.508 | 8 timed passes per boot. 300 distinct frame CRCs per boot, 1,200 matches across the four boots of the two builds | [HEVC stages](../../results/p4/hevc-stages.md) |
| VP9 | libvpx, two threads | 480×320, Big Buck Bunny, 45 frames | 26.773 and 26.776 on two boots | 20 timed passes and 45 frame CRCs matched per boot | [Short VP9 clip](../../results/p4/vp9-real-video.md) |
| VP9 | libvpx, two threads (one thread: 20.568) | 480×320, Big Buck Bunny, 300 frames | 27.971, mean of two boots | 8 timed passes per boot. 2,400 decoded and 300 CRCs per boot, 1,200 matches across four boots | [VP9, 300 frames](../../results/p4/vp9-300.md) |
| VP9 | libvpx v1.17.0, two row threads, archived row on the same packets | 480×320, 300 frames. The board record labels the source `bbb+youtube`. The [fixture manifest](../../results/evidence/p4/vp9-300/fixture.json) gives `bbb_excerpt` for the same packet hash. | 24.890 | 8 timed passes per boot. 2400/2400 decoded, 300 CRCs checked | [Board table](../../results/board.csv) |
| AV1 | dav1d 1.5.5, PIE kernels, two threads (scalar: 14.186) | 480×320, Big Buck Bunny, 300 frames | 16.271, mean of two boots | 8 timed passes per boot. 2,400 decoded and 300 CRCs per boot, 1,200 matches across four boots | [AV1, 300 frames](../../results/p4/av1-300.md) |
| AV1 | dav1d 1.5.5, archived row on the same packets | 480×320, Big Buck Bunny, 300 frames | 14.717 | 8 timed passes per boot. 2400/2400 decoded, 300 CRCs checked | [Board table](../../results/board.csv) |
| VP8 | FFmpeg 9.1, `-O3` (`-O2`: 23.237) | 480×320, Big Buck Bunny | 23.338 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| VP8 | FFmpeg 9.1, `-O2`, archived row on the same packets | 480×320, Big Buck Bunny | 23.840 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-4 Part 2 | FFmpeg 9.1, `-O3` (`-O2`: 63.544) | 480×320, Big Buck Bunny, regenerated stream | 63.832 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-4 Part 2 | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 63.998 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-2 | FFmpeg 9.1, `-O3` (`-O2`: 66.684) | 480×320, Big Buck Bunny | 71.671 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-2 | FFmpeg 9.1, `-O2`, archived row on the same packets | 480×320, Big Buck Bunny | 68.602 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| MPEG-1 | FFmpeg 9.1, `-O3` (`-O2`: 79.888) | 480×320, Big Buck Bunny | 84.227 | 8 timed passes per boot. 250 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-1 | FFmpeg 9.1, `-O2`, archived row on the same packets | 480×320, Big Buck Bunny | 81.353 | 8 timed passes per boot. 2000/2000 decoded, 250 CRCs checked | [Board table](../../results/board.csv) |
| Motion JPEG | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 65.596 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| Motion JPEG | FFmpeg 9.1, `-O3` (`-O2`: 52.349), same packets as the archived row | 480×320, Big Buck Bunny | 57.879 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| Motion JPEG | Hardware JPEG decoder (8-row transfer build, input copy and hardware decode) | 256×160, Big Buck Bunny | 907.780, two-boot mean | 320 timed decodes, 16 distinct frames per boot compared with full-range host JPEG output, peak RGB565 channel difference 9. Not a CRC match. | [H.264 on public video](../../results/p4/h264-real-video.md) |
| Motion JPEG | Hardware JPEG decoder (32-row transfer build, input copy and hardware decode) | 256×160, Big Buck Bunny | 906.086, two-boot mean | 320 timed decodes, 16 distinct frames per boot compared with full-range host JPEG output, peak RGB565 channel difference 9. Not a CRC match. | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.263 | FFmpeg 9.1, `-O3` (`-O2`: 83.868) | 352×288, Big Buck Bunny | 90.388 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| H.263 | FFmpeg 9.1, `-O2`, archived row on the same packets | 352×288, Big Buck Bunny | 90.186 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| MS MPEG-4 v3 | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 68.804 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| MS MPEG-4 v3 | FFmpeg 9.1, `-O3` (`-O2`: 62.273) | 480×320, Big Buck Bunny, regenerated stream | 67.074 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| Theora | FFmpeg 9.1, `-O2` (`-O3`: 30.474) | 480×320, Big Buck Bunny, regenerated stream | 30.483 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| Theora | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 28.987 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| WMV1 | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 69.900 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| WMV1 | FFmpeg 9.1, `-O3` (`-O2`: 64.928) | 480×320, Big Buck Bunny, regenerated stream | 68.429 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| WMV2 | FFmpeg 9.1, `-O2`, archived row | 480×320, Big Buck Bunny | 57.078 | 8 timed passes per boot. 1200/1200 decoded, 150 CRCs checked | [Board table](../../results/board.csv) |
| WMV2 | FFmpeg 9.1, `-O3` (`-O2`: 53.056) | 480×320, Big Buck Bunny, regenerated stream | 53.625 | 8 timed passes per boot. 150 frames checked per boot | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |

- The FFmpeg native-playback rates are means of two boots per build. The archived board-table rows come from a separate sweep. Where the streams were regenerated, the packet hashes differ from the archived rows.
- The synthetic Kawakami rows with patches use the paired trial of the tuning table. Its separate single-change trials gave 55.741 (Baseline) and 41.084 (High) with DC-only 8×8 against a control of 39.703 on High, and 51.955 (Main) with syntax renormalization alone against 51.457.
- The esp_h264 and OpenH264 rows use a 20 fps encode of the test pattern, a different stream from the 15 fps encode in the other synthetic rows.
- The archived board-table rows for esp_h264, OpenH264, dav1d and FFmpeg Motion JPEG, VP8, MPEG-1, MPEG-2, MPEG-4 Part 2, MS MPEG-4 v3, Theora, WMV1 and WMV2 record ESP-IDF v6.0.3. The other board-table rows cited here record v6.1.1.
- The board table holds further sizes and codecs for this board, among them MPEG-2 at 720×576 and 1280×720.

Larger inputs, decode only, all from the [board table](../../results/board.csv) on ESP-IDF v6.1.1 unless noted:

| Codec and profile | Input | Kawakami h264_dec, PIE and row worker | FFmpeg 9.1 `-O2` | Other decoder | Exact-output check |
|---|---|---:|---:|---|---|
| H.264 High | 640×360, testsrc2 | 36.533 | 23.511 | | 1200/1200 decoded, 60 CRCs checked |
| H.264 Baseline | 640×480, testsrc2 | 44.328 | 28.250 | | 1200/1200 decoded, 60 CRCs checked |
| H.264 Baseline | 1280×720, testsrc2 | 14.086 | 10.134 | | 600/600 decoded, 30 CRCs checked |
| H.264 High | 1280×720, testsrc2 | 11.329 | 9.076 | | 600/600 decoded, 30 CRCs checked |
| VP9 | 1280×720, Big Buck Bunny, two clips | | 4.896 and 4.963 | libvpx v1.17.0, two row threads: 6.047 and 6.131 | 384/384 decoded in 8 timed passes, 48 CRCs checked |
| AV1 | 1280×720, Big Buck Bunny, two clips | | | dav1d 1.5.5: 2.849 and 2.575 | 384/384 decoded in 8 timed passes, 48 CRCs checked |
| HEVC Main | 1280×720, Big Buck Bunny | | 3.569 (ESP-IDF v6.0.3) | | 2400/2400 decoded in 8 timed passes, 300 CRCs checked |

## Shown on the panel

The archived landscape firmware drove the 480×320 panel. The first table gives native shown FPS for pictures that filled it. The paced rows completed every transfer below source cadence (30 fps for H.264, nominal 15 fps for VP9 and AV1). Audio playback was unmeasured. A blank pacing cell means the capture did not record the pacing mode.

| Input | Output | Presenter or pipeline | Pacing | Native shown FPS | Frames | Stages, ms/frame | Source |
|---|---|---|---|---:|---|---|---|
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Kawakami h264_dec PIE build. Two frame slots, one window per frame and 16-row transfers, PPA conversion on core 1. | | **25.369** (failed kernel probe in the same log; corrected serial rate 12.252; corrected two-slot rate not measured), median of 20 passes in one boot, range 25.364 to 25.379 | 1,800 frames per arm, 90/90 YUV CRCs before and after timing | Decode 29.501, copy 5.470, free-slot wait 3.878, PPA conversion 3.533, scaling bypassed, LCD service including wire preparation 32.813. | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Same build. Two frame slots with eight-row windows. | | 21.588 | 1,800 frames per arm | Decode 29.415, conversion 3.548, scaling bypassed, LCD service 41.673 | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Same build. Serial presenter with eight-row windows. | | 13.446 | 1,800 frames per arm | Decode 27.139, conversion 3.186, scaling bypassed, LCD service 39.976 | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Kawakami h264_dec with the CABAC residual routine in instruction RAM (IRAM). Serial PPA presenter. | | 12.275 | 360/360 timed LCD transfers across four display passes, 90/90 CRCs | Decode 32.497, conversion 3.216, scale 0.025, LCD transfer and wait 40.452, pack 5.276 | [H.264 on public video](../../results/p4/h264-real-video.md) · [Worked example](../../results/examples/p4-bbb/README.md) |
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Same build. Serial CPU presenter. | | 10.274 | 360/360 timed LCD transfers across four display passes, 90/90 CRCs | Decode 32.498, conversion 24.359, scale 0.018, LCD transfer and wait 40.454 | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 Baseline 480×320, Big Buck Bunny | 480×320, no scaling | Kawakami h264_dec with DC-only 8×8 and syntax renormalization. CPU presenter, 8-row transfers. | Paced replay, 30 fps source | 8.026 (boot 1) and 8.026 (boot 2) | 90/90 full-panel transfers per boot | Not recorded | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 Main 480×320, Big Buck Bunny | 480×320, no scaling | Same build and presenter | Paced replay, 30 fps source | 7.655 (boot 1) and 7.655 (boot 2) | 90/90 full-panel transfers per boot | Not recorded | [H.264 on public video](../../results/p4/h264-real-video.md) |
| H.264 High 480×320, Big Buck Bunny | 480×320, no scaling | Same build and presenter | Paced replay, 30 fps source | 7.546 (boot 1) and 7.545 (boot 2) | 90/90 full-panel transfers per boot | Not recorded | [H.264 on public video](../../results/p4/h264-real-video.md) |
| HEVC Main 480×320, Big Buck Bunny, archived stream | 480×320, no scaling | FFmpeg 9.1, archived draw control (build label `hevc-480-draw-control`) | | 14.322 | 2400/2400 decoded in 8 timed passes, 300 CRCs checked, 0 drops | Combined draw 26.597 | [Board table](../../results/board.csv) |
| HEVC Main 480×320, Big Buck Bunny, regenerated stream | 480×320, no scaling | FFmpeg, one decoder thread and a separate display task, lookup-table conversion (arithmetic conversion: 12.380) | | 12.448 | 300 of 300 shown, 300 distinct frame CRCs per boot (1,200 matches across four boots) | Decode 71.370, conversion 23.175, scaling bypassed, LCD submit and wait 35.518 | [HEVC stages](../../results/p4/hevc-stages.md) |
| VP9 480×320, Big Buck Bunny, 300 frames | 480×320, no scaling | libvpx, two threads, CPU presenter, 8-row transfers (one thread: 6.947) | Paced replay, nominal 15 fps | 7.615 | 300 of 300 transferred per boot | Not recorded | [VP9, 300 frames](../../results/p4/vp9-300.md) |
| AV1 480×320, Big Buck Bunny, 300 frames | 480×320, no scaling | dav1d 1.5.5 with PIE kernels, CPU presenter, 8-row transfers (scalar: 6.372) | Paced replay, nominal 15 fps | 6.561 | 300 of 300 transferred per boot | Not recorded | [AV1, 300 frames](../../results/p4/av1-300.md) |
| Motion JPEG 480×320, Big Buck Bunny | 480×320, no scaling | FFmpeg 9.1 `-O3`, CPU presenter, 8-row transfers | Paced pass | 8.982 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| VP8 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 7.281 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-2 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 9.261 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-1 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 9.447 | 250 of 250 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MPEG-4 Part 2 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 9.105 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| MS MPEG-4 v3 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 9.170 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| Theora 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter | Paced pass | 7.889 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| WMV1 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter (`-O2` build: 9.133) | Paced pass | 9.130 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| WMV2 480×320, Big Buck Bunny | 480×320, no scaling | Same presenter (`-O2` build: 8.851) | Paced pass | 8.805 | 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |

The combined DC8 and syntax-renormalization rates were timed before CABAC read-bounds checks were added. The checked-in patch has not been re-timed. The native HEVC, VP9, AV1 and FFmpeg film captures timed eight decode passes per boot and measured presentation in a separate pass. [Decoder tuning](../../results/p4/h264-decoder-tuning.md) · [HEVC capture](../../results/evidence/p4/hevc-stages/table-boot1.log) · [VP9 counters](../../results/evidence/p4/vp9-300/boots.csv) · [FFmpeg capture](../../results/evidence/p4/ffmpeg-h263-mpeg4/O3-boot1.log)

**Pictures smaller than the panel**

| Input | Output | Presenter or pipeline | Pacing | Shown FPS | Frames | Stages, ms/frame | Source |
|---|---|---|---|---:|---|---|---|
| H.263 352×288, Big Buck Bunny | 390×320 picture with black columns on both sides | FFmpeg CPU presenter, 8-row transfers | Paced pass | 10.672 | Eight timed decode passes and a separate display pass with 150 of 150 shown per boot | Not recorded | [FFmpeg native playback](../../results/p4/ffmpeg-native.md) |
| Motion JPEG 256×160, Big Buck Bunny | 480×300 picture letterboxed on the 480×320 panel | Hardware JPEG decoder, CPU conversion, 8-row transfers | Unpaced | 11.097, two-boot mean | 16 distinct frames per clip. Per boot, 320 timed decodes and 64 timed presentations across four display passes | Not recorded for this run | [H.264 on public video](../../results/p4/h264-real-video.md) |
| Motion JPEG 256×160, Big Buck Bunny | 480×300 picture letterboxed on the 480×320 panel | Hardware JPEG decoder, CPU conversion, 32-row transfers | Unpaced | 11.432, two-boot mean | 16 distinct frames per clip. Per boot, 320 timed decodes and 64 timed presentations across four display passes | Not recorded for this run | [H.264 on public video](../../results/p4/h264-real-video.md) |

In the corrected serial replay, the captured 480×480 High stream (not redistributed) was scaled to the full 480×320 panel at 10.187 native shown FPS over four display passes. [Replay counters](../../results/evidence/p4/presentation/corrected-serial-modes.csv)

The standalone firmware uses a different presenter. The Waveshare board support package opens a 320×480 portrait canvas. The synthetic 320×480 High fixture of the quick start fills it at (0,0), and a 480×320 landscape input draws 320×212 at (0,134). The tree holds no archived shown FPS for the standalone presenter on this board.

## Choosing an input

- **25.369 native shown FPS** on 480×320 Big Buck Bunny High with two frame slots, one window per frame and 16-row transfers. The same log reports a failed decoder kernel probe (the vertical six-tap filter failed 141 of 192 cases, every other kernel passed 192 of 192). With that kernel in portable C the serial rate on the same clip is 12.252 FPS. The corrected two-slot rate was not measured.
- **About 20 shown FPS.** Two frame slots with eight-row windows reached 21.588 on the same uncorrected decoder.
- **About 15 shown FPS.** No measured configuration sits at 15. The serial PPA presenters for H.264 and the HEVC Main rows stayed between 12 and 15, and the two-slot presenters are above 20.
- **Decoder speed on the CPU presenter.** Every measured codec stayed below 12 shown FPS with 8-row transfers, even when decode exceeded 60 FPS. On Big Buck Bunny High, adding DC8 and syntax renormalization raised native shown FPS from 7.272 on both control boots to 7.545 and 7.546. The combined DC8 and syntax-renormalization rates were timed before CABAC read-bounds checks were added. The checked-in patch has not been re-timed. [Paired boots](../../results/evidence/p4/bbb-paired/boots.csv)
- **What does not fit:** serial presentation at 24 shown FPS. LCD transfer and wait took 39.976 to 40.454 ms/frame in the serial presenters, where the stages run one after another, so that rate at 480×320 needs decode and transfer to overlap. At 1280×720 no H.264, VP9, AV1 or HEVC row decoded above 15 FPS, before any display work.
- For the standalone firmware, encode at 320×480 portrait. A 480×320 landscape input is drawn smaller than the canvas.

## Limits and failures

- **Standalone canvas and archived landscape results differ.** The standalone firmware uses a 320×480 portrait canvas. The landscape measurements on this page used a presenter that is not part of the standalone firmware, so they cannot be rebuilt from this repository as they are.
- **Wrong frames from one PIE kernel.** On the captured 480×480 High stream (not redistributed), the PIE build of Kawakami h264_dec matched 40/90 reference frames. Replacing one kernel, the vertical six-tap filter on signed 16-bit intermediates (`h264_k_tap6v_s16`), with portable C restored 90/90 with the row worker and the other PIE kernels enabled. The public kernel probe failed 141/192 cases for that function and passed 192/192 for each other kernel. This check cannot be reproduced from this repository because the stream is not included. Both public Big Buck Bunny clips matched 90/90 before and after the change.
- **The 25.369 FPS row uses the PIE vertical filter.** That configuration is two frame slots, one window per frame and 16-row transfers. Two frame slots with eight-row windows reached 21.588. The same log reports a failed decoder kernel probe (the vertical six-tap filter failed 141 of 192 cases, every other kernel passed 192 of 192) even though the build matched 90/90 Big Buck Bunny frames. With that kernel in portable C the serial rate on the same clip is 12.252 FPS. The corrected two-slot rate was not measured. In the serial replay, decode with the portable-C filter on the same clip was 36.602 FPS against 37.465.
- **OpenH264 mismatches in one run.** In an interrupted presentation run, OpenH264 matched 4/90 frames on the public 480×320 clip. Its rates in that run timed incorrect pixels and are not used here. The run stopped before it finished.
- **libvpx PIE rounding.** At the libvpx port revision used for the 300-frame VP9 rows, the PIE kernels produced correct pixels in rounding mode 0 (floor). Mode 1 (ceiling) changed the output of both convolution directions, the horizontal four-tap loop filter and every tested transform. Averaging stayed correct. With the rounding fix, all 156 kernel outputs matched an independent host build. The VP9 rows above matched every frame CRC.
- **No display read-back.** The panel is write-only. The single-window path was checked through outgoing RGB565 CRCs (90 of 90 against the 8-row control), not through the panel.
- **Hardware JPEG** was measured at 256×160 only, drawn as a 480×300 picture, and checked against host JPEG output with an error bound instead of a CRC match.
- **Synthetic and film rates differ.** The 41 FPS class H.264 High results use the test pattern. The combined patch was timed before the read-bounds checks and has not been re-timed with them. On Big Buck Bunny High, one portable-C control boot reached 28.917 decode FPS. The PSRAM execution build reached 40.192 FPS (summary only, raw log not archived).
- **CPU at 200 MHz** gave 20.463 decode FPS (summary only, raw log not archived) against 37.316 at 400 MHz (−45.16%, one boot per arm). The PSRAM clock sweep with code in flash is also summary only, raw log not archived. [Clock sweep](../../results/p4/h264-real-video.md#clock-sweep)

## Tuning that mattered

- **Two frame slots with 8-row LCD windows, decode and presentation overlapped.** +60.55% shown (13.446 → 21.588). Kept, both arms in one boot. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **One LCD window per frame with 16-row transfers on the two-slot presenter.** +17.51% shown (21.588 → 25.369). The same log reports a failed decoder kernel probe (the vertical six-tap filter failed 141 of 192 cases, every other kernel passed 192 of 192). With that kernel in portable C the serial rate on the same clip is 12.252 FPS. The corrected two-slot rate was not measured. Kept, both arms in one boot. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **PPA for colour conversion in the serial presenter.** +19.48% shown (10.274 → 12.275). Conversion fell from 24.359 to 3.216 ms/frame. Kept, both arms in one boot. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Code executed from PSRAM.** +7.71% decode on Big Buck Bunny High (37.316 → 40.192). One boot per arm. The swept rate is summary only, raw log not archived. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **DC-only 8×8 reconstruction path.** +3.48% decode on synthetic High (39.703 → 41.084). Adding syntax renormalization on top gave +0.38% on High (41.083 → 41.239). The separate step was Rejected. The combined DC8 and syntax-renormalization rates were timed before CABAC read-bounds checks were added. The checked-in patch has not been re-timed. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Vertical six-tap filter in portable C.** Restored exact output on the captured 480×480 High stream (not redistributed) from 40/90 to 90/90 frames, at a decode cost on the public clip (37.465 → 36.602). Kept (correctness fix), one boot per arm. [Tested changes](../tested-changes.md)

## Tables and evidence

Tables:

- [Board table](../../results/board.csv): decode and display records.
- [H.264 tuning table](../../results/p4/h264-tuning.csv): synthetic decode runs per patch.

Result pages:

- [H.264 on captured and public video](../../results/p4/h264-real-video.md): presenters, clock sweep, hardware JPEG, the vertical filter check.
- [H.264 decoder tuning](../../results/p4/h264-decoder-tuning.md)
- [FFmpeg native playback](../../results/p4/ffmpeg-native.md)
- [HEVC stages](../../results/p4/hevc-stages.md)
- [VP9, 300 frames](../../results/p4/vp9-300.md) · [VP9, 45 frames](../../results/p4/vp9-real-video.md)
- [AV1, 300 frames](../../results/p4/av1-300.md)
- [libvpx rounding and inverse transforms](../../results/p4/libvpx-dsp.md)
- [Worked example with the archived Big Buck Bunny High input](../../results/examples/p4-bbb/README.md)
- [Codecs by board](../../results/codecs-by-board.md) · [HEVC and AV1 decode throughput](../../results/hevc-and-av1-decode-throughput.md)
- [Tested changes](../tested-changes.md) · [Method](../method.md) · [README quick start](../../README.md)
