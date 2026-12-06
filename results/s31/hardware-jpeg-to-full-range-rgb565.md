# Hardware JPEG to full-range RGB565 on Mosaico (ESP32-S31)

Informational. Producing full-range RGB565 frames in PSRAM from Motion JPEG, the hardware JPEG decoder with CPU conversion was 1.530× as fast as FFmpeg 9.1 MJPEG at 480×320 and 1.605× at 320×192. In uncapped aspect-fit playback, a second frame slot with presentation on a worker core raised shown FPS from 2.369 to 15.456 at 480×320 input and from 2.749 to 23.724 at 320×192. Native full-panel shown FPS was not measured in either study.

## Hardware JPEG against FFmpeg MJPEG, to RGB565 in memory

### Setup

- Board: Mosaico (ESP32-S31).
- Paths: the hardware JPEG decoder with CPU conversion to RGB565, and FFmpeg 9.1 MJPEG with conversion to RGB565. Both paths produced full-range RGB565 frames in PSRAM from the same Motion JPEG inputs.
- Timed span: the hardware timing includes input staging, JPEG decode to YUV420, DMA completion and CPU conversion to RGB565. Timing ended before LCD transfer on both paths. The timers combine decoding and conversion.
- Not measured: decode FPS to the native decoder output format, individual stage times and native full-panel throughput. These rows are RGB565-in-memory rates, not decode FPS as defined in the [method notes](../../docs/method.md).

### Results

| Input size | Timed frames per path | Hardware JPEG + RGB565 (FPS) | FFmpeg 9.1 MJPEG + RGB565 (FPS) | Speedup |
| --- | --- | --- | --- | --- |
| 480×320 | 1,200 | **29.806** | 19.483 | 1.530× |
| 320×192 | 384 | **72.551** | 45.210 | 1.605× |

All 198 distinct hardware-decoded frames met the RGB565 error tolerance. Peak channel error was 9/255 at both sizes.

## One and two hardware JPEG frame slots in aspect-fit playback

### Setup

- Control: one frame slot. The build decoded, converted, scaled, packed and waited for the LCD serially.
- Candidate: a second hardware JPEG frame slot, with presentation moved to a worker on the other core. The hardware decoder produced YUV420. The worker converted to RGB565, scaled and packed LCD stripes, and waited for their transfers.
- Output: aspect-fit on the 480×480 panel, so the picture does not fill the panel. Native full-panel throughput was not established for these rows.
- Passes: four uncapped passes in one/two/two/one-slot order with audio idle. Every pass showed all 150 or 48 pictures in its fixture.
- Timers: decode service FPS uses the time inside the hardware decode call. Submission and wait share one LCD timer.

### Results

| Input | Picture on 480×480 panel | Frame slots | Decode service FPS | Aspect-fit shown FPS | Decode (ms/frame) | CSC | Scale + pack | LCD submit + wait |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 480×320 | 480×320 | 1 | 320.64 | 2.369 | 3.12 | 30.53 | 14.03 | 374.50 |
| 480×320 | 480×320 | 2 | 325.72 | **15.456** | 3.07 | 30.38 | 14.04 | 20.24 |
| 320×192 | 480×288 | 1 | 615.80 | 2.749 | 1.62 | 12.24 | 11.69 | 338.17 |
| 320×192 | 480×288 | 2 | 632.96 | **23.724** | 1.58 | 12.18 | 11.70 | 18.22 |

All 198 hardware-decoded RGB565 pictures met the reference tolerance, with a peak channel error of 9/255.

### Reading the result

Decode, colour conversion and scaling cost the same with one and two slots. The difference is in the LCD column: with one slot the combined submit and wait time was 374.50 and 338.17 ms/frame, with two slots 20.24 and 18.22. The hardware decoder itself is not the limit in either configuration: its service rate is far above the shown rate.

In [the archived frame-slot log](../evidence/s31/jpeg-aspect-fit.log), one boot ran two passes per configuration in one/two/two/one-slot order: at 480×320, the one-slot passes took 63,329,672 and 63,329,679 µs (spread 7 µs) and the two-slot passes took 9,704,795 and 9,705,089 µs (spread 294 µs); at 320×192, the one-slot passes took 17,459,669 and 17,459,681 µs (spread 12 µs) and the two-slot passes took 2,023,199 and 2,023,267 µs (spread 68 µs). Across both sizes, the pass-to-pass spread on this single boot is at most 294 µs while the separation between one and two slots exceeds 15,436,402 µs; multi-boot variance was not measured. Full 480×480 shown FPS was not measured.

## Evidence

[Timing and pixel-error counters for the in-memory comparison](../evidence/s31/jpeg-rgb565.log) · [Paired board timings and RGB565 checks for the frame-slot comparison](../evidence/s31/jpeg-aspect-fit.log)
