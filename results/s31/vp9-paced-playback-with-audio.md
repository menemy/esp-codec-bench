# Paced VP9 playback with audio on Mosaico (ESP32-S31)

Use 384×216 VP9 with the PPA scaling its center crop to the full 480×480 Mosaico panel. In the paired ten-loop run, all 9,000 frames reached the panel at 15.00 FPS over ten minutes with audio and zero underruns. A 256×256 encode also held 15.00 FPS on the full panel. The 288×288 encode has the same pixel count as 384×216. In the separate full-panel PPA loop set (`288x288-s5`), it showed 8,677/9,000 frames at 14.46 FPS over media time.

## Setup

- Board and panel: Mosaico (ESP32-S31) with its 480×480 panel.
- Source: a one-minute, 15 FPS VP9 stream with AAC audio, encoded at several sizes. Each loop played 960,000 audio samples and scheduled 900 pictures.
- Output: a source-size rectangle, the full width, or the full square. Where the picture is scaled, the pixel-processing accelerator (PPA) does the conversion and scaling unless a row says CPU fallback.
- Counting: frame counts are LCD presentations. Shown FPS over source duration uses the media time. Native shown FPS including startup counts from first decode to final LCD completion in each loop.
- Decode FPS in these tables is the decoder service rate during paced playback, not an isolated decode pass. The quantities are defined in the [method notes](../../docs/method.md).

## Playback by encoded and displayed size

The evidence key is the capture prefix in the per-loop CSV. Stages are decode / CSC / scale / LCD wait in ms/frame.

| Encoded picture | Displayed picture | Evidence key | Shown / scheduled | Shown FPS over source duration | Audio underruns | Sampled video offset | Decode FPS | Native shown FPS | Stages (ms/frame) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 352×198 | 352×198 | `352x198-s2` | 9,000 / 9,000 | 15.00 | 0 | -26 to +13 ms | Not measured | Partial panel | Not measured |
| 384×216 | 384×216 | `384x216-s1` | 900 / 900 | 15.00 | 0 | -6 to +3 ms | Not measured | Partial panel | Not measured |
| 426×240 | 426×240 | `426x240-s4` | 900 / 900 | 15.00 | 0 | -26 to +13 ms | Not measured | Partial panel | Not measured |
| 384×216 | 480×270, full width | `384x216-s3` | 9,000 / 9,000 | 15.00 | 0 | +3 ms | Not measured | Partial panel | Not measured |
| 320×192 | 480×480, full square | `320x192-80c` | 8,997 / 9,000 | 14.995 | 0 | -146 to +13 ms | 21.80 | 14.943 incl. startup | 45.87 / combined / combined / 23.75 |
| 384×216 | 480×480, full square | `384x216-80b` | 9,000 / 9,000 | 15.00 | 0 | -16 to +3 ms | 22.60 | 14.93 incl. startup | 44.25 / combined / combined / 23.76 |
| 256×256 | 480×480, full square | `256x256-73` | 9,000 / 9,000 | 15.00 | 0 | -83 to +3 ms | 20.71 | 15.00 | 48.28 / not measured / not measured / not measured |
| 288×288 | 480×480, PPA | `288x288-s5` | 8,677 / 9,000 | 14.46 | 0 | -500 to +6 ms | Not measured | 14.46 | Not measured |
| 288×288 | 480×480, CPU fallback | `288x288-81a` | 8,664 / 9,000 | 14.44 | 0 | -463 to +13 ms | 16.37 | 14.35 incl. startup | 61.10 / 16.94 / 8.81 / 23.90 |
| 288×288 | 480×480, PPA, audio buffers reserved at boot | `288x288-81c` | 8,432 / 9,000 | 14.05 | 0 | -493 to +13 ms | 15.20 | 13.96 incl. startup | 65.79 / combined / combined / 23.79 |

### Source-size and full-width output

At 426×240, eight of 60 active one-second intervals fell to 14 FPS. At full width the PPA scaled every frame and maintained 15 FPS in all 600 active intervals. These rows do not fill the panel, so they have no native shown FPS.

### 256×256 scaled to the full panel

With 256×256 input, the PPA scaled all 9,000 pictures to 480×480 across ten one-minute loops. Decode service averaged 48.28 ms/frame (20.71 FPS) during paced playback. Colour conversion, scaling and LCD presentation shared one timer and averaged 49.14 ms/frame together. All frames reached the panel with zero audio underruns. The longest gap between panel completions was 253.23 ms. Per-frame A/V offset ranged from −83 to +10 ms, with the minimum in loop ten.

A separate ten-loop capture of the same configuration (run 70) agrees. All ten loops averaged 15.00 shown FPS with 9,000/9,000 pictures, zero CPU fallbacks and zero audio underruns. Sampled A/V ranged from −16 to +3 ms. Of 600 active seconds, 515 measured 15.00 FPS, 48 measured 15.01 and 37 measured 14.99. Decode FPS and a display-stage split were unmeasured in that capture.

### 384×216 and 320×192 scaled to the full panel

With 384×216 input, the PPA scaled the picture to the full 480×480 panel. All 9,000 frames reached the LCD across ten loops, with zero drops and zero underruns. The player showed 15.00 FPS over the source minutes and 14.93 FPS counting from first decode to final LCD completion in each loop. Per-frame A/V ranged from −23 to +10 ms. Per frame, input packing took 4.56 ms, combined PPA conversion and scaling 7.95 ms, LCD submission 2.86 ms and LCD wait 23.76 ms.

With 320×192 input, the first nine loops showed all 900 pictures each. Loop ten decoded all 900 and showed 897, with a worst A/V offset of −303 ms. Across the ten loops, A/V ranged from −303 to +13 ms with zero audio underruns. Decode averaged 45.87 ms per decoded frame. Per displayed frame, packing took 4.81 ms, combined PPA conversion and scaling 7.72 ms, LCD submission 2.87 ms and LCD wait 23.75 ms.

### 288×288 scaled to the full panel

None of the three 288×288 captures showed every picture.

- PPA: the player skipped 227 compressed frames and dropped another 96 decoded pictures.
- CPU fallback: the statistics task used a PSRAM stack. PPA setup returned `ESP_ERR_NO_MEM`, so the CPU converted and scaled all 8,664 displayed pictures. Of the 336 missing pictures, 235 were skipped before decode and 101 were dropped after decode. Completed-frame A/V offset ranged from −606 to +13 ms with zero audio underruns. LCD submission averaged 2.56 ms per displayed frame.
- PPA with audio buffers reserved at boot: the PPA handled every displayed frame. Across ten minutes, the player skipped 440 frames before decode and dropped 128 after decode. It played all 9,600,000 audio samples with zero underruns. Completed-frame A/V offset ranged from −626 to +13 ms. Per displayed frame, input packing took 9.19 ms, combined PPA conversion and scaling 7.68 ms, LCD submission 2.82 ms and LCD wait 23.79 ms. The 288×288 decoder averaged 15.20 FPS during playback, compared with 22.60 FPS at 384×216.

Two further boots stopped during statistics-task startup. Both needed a 4,096-byte stack and had a largest free internal block of 2,432 bytes. One 288×288 attempt (80a in the startup log) drew its first full-panel picture and primed audio before allocation failed. Neither boot yielded a complete minute or throughput measurement.

## 384×216 against 288×288 with two PPA input placements

This paired run played both encodes for ten loops each and alternated the PPA input buffer between PSRAM and internal SRAM, five loops per placement. With 384×216, all 9,000 frames reached the panel at 15.00 FPS over ten minutes with audio, and completed-frame A/V offset ranged from −13 to +6 ms. The 288×288 encode showed 8,552/9,000 frames at 14.25 FPS and fell up to 616 ms behind audio. Both encodes had zero underruns.

| VP9 input | Evidence key | PPA input buffer | Decode FPS | Shown / scheduled | Shown FPS over media time | Native shown FPS incl. startup | Decode / pack / PPA CSC + scale / LCD submit / LCD wait (ms/frame) |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| 384×216 | 82a | PSRAM | 26.83 | 4,500 / 4,500 | 15.00 | 14.94 | 37.27 / 2.14 / 8.11 / 2.76 / 23.69 |
| 384×216 | 82a | Internal SRAM | 27.03 | 4,500 / 4,500 | 15.00 | 14.94 | 36.99 / 1.98 / 7.64 / 2.75 / 23.70 |
| 288×288 | 82b | PSRAM | 15.63 | 4,265 / 4,500 | 14.22 | 14.11 | 63.98 / 8.84 / 7.58 / 2.75 / 23.78 |
| 288×288 | 82b | Internal SRAM | 15.81 | 4,287 / 4,500 | 14.29 | 14.20 | 63.26 / 7.74 / 6.80 / 2.75 / 23.78 |

Both encodes have 82,944 pixels per frame. With the display and audio feeder idle, 384×216 decoded at 28.61 FPS and 288×288 at 15.47 FPS. Across 840 inter frames, decode time rose from 31.73 to 62.69 ms/frame, accounting for 97.3% of the extra decode time. The other 60 frames were keyframes.

The 288×288 buffer-placement comparison was Inconclusive (one boot per arm). At 384×216 both placements showed every picture, and moving the PPA input from PSRAM to internal SRAM improved decode during playback by only 0.76%. At 288×288 the internal SRAM placement showed 4,287 pictures against 4,265. The table pools five loops per placement and does not show the spread between loops. In the linked log the 288×288 loops showed 840 to 861 pictures with the buffer in PSRAM and 841 to 863 with it in internal SRAM, so the two placements overlap almost completely and the difference is within the loop-to-loop spread.

## Prediction work in the two encodes

Re-encoding 288×288 with the same encoder options used for 384×216 reproduced the flashed square stream byte for byte. Across the 840 inter frames, the square encode used finer prediction blocks and made 2.01× as many luma prediction calls. The extra 8×8 calls accounted for 87.6% of the increase. This matches the pattern of the 1.98× inter-frame time measured on the board. The operation counts show where the workloads differ, while the board timing covers each whole inter frame.

| VP9 encode | Luma prediction calls | 8×8 calls | Calls with fractional motion on either axis | Idle inter-frame time on the board |
| --- | ---: | ---: | ---: | ---: |
| 288×288 | 365,780 | 237,871 | 151,262 | 62.69 ms |
| 384×216 | 181,808 | 76,784 | 68,337 | 31.73 ms |

## Reading the result

The player holds the 15 FPS cadence when the decoder has headroom over it. The 384×216 and 256×256 encodes showed every picture on the full panel and decoded at 22.60 and 20.71 FPS during playback. The 320×192 encode decoded at 21.80 FPS and missed three pictures, all in the last of ten loops. The 288×288 encode decoded at 15.20 to 16.37 FPS, too close to the cadence, so the player skipped and dropped pictures and drifted behind audio. Audio itself never underran in any capture.

Pixel count does not predict the decode cost: 384×216 and 288×288 have the same number of pixels, and the square encode needed about twice the inter-frame time because of the prediction blocks its encoder chose.

## Evidence

[Per-loop board counters, timings and A/V offsets](vp9-playback.csv) · [Loop counters of the separate 256×256 capture](../evidence/s31/vp9-256-run70.log) · [Startup diagnostics](../evidence/s31/presentation/vp9-startup.log) · [Idle counters and all 20 playback loops of the paired run](../evidence/s31/vp9-82ab.log) · [Prediction counts, stream hashes and ordered CRCs](vp9-prediction-counts.json) · [Tested optimizations](../../docs/tested-changes.md)
