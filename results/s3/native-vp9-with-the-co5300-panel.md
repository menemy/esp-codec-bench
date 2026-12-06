# Native 466×466 VP9 on the CO5300 panel of ESP32-S3: threads, SIMD and colour conversion

On TriviaPOD (ESP32-S3), VP9 at the native 466×466 panel size reached at most **3.634** native shown FPS, with two row threads, [SIMD](../../docs/method.md#glossary) motion compensation, colour conversion using Espressif’s vector instruction extensions (EE) and a display worker on CPU1. The EE SIMD I420-to-RGB565 converter was the largest step: it cut inline conversion from 75.13 to 21.13 ms/frame and raised shown FPS by 19.45% (3.011 → 3.597). Inline EE conversion was Kept (both arms in one boot). The 1.31% difference from moving presentation to CPU1 was Inconclusive (both arms in one boot).

## Setup

| Item | Value |
| --- | --- |
| Board | TriviaPOD (ESP32-S3), repeat 2 (one of two boards of this model) |
| Fixture | 466×466 VP9 excerpt, 32 frames, filling the entire 466×466 CO5300 panel |
| What was timed | Decoding, RGB565 conversion and physical LCD transfer through completion |
| Runs | Two separate matched boots (one for decoder threads and presentation, one for the colour converter, alternating configurations across passes on each boot) |
| Checks | Every configuration matched all 32 I420 and RGB565 frame CRCs |

Decode FPS was not measured separately in either run. The scale stage was bypassed (0 ms) because the input fills the panel. The LCD wait alone was not measured: the LCD column spans submission through completion.

## Results

### Decoder threads and presentation

Every configuration completed all 32 transfers in each timed pass.

| Decoder | Presentation | Native shown FPS | CSC (ms/frame) | LCD submit + wait (ms/frame) |
| --- | --- | ---: | ---: | ---: |
| One scalar thread | Inline | 2.426 | 61.54 | 29.57 |
| Two scalar row threads | Inline | 3.103 | 61.54 | 29.54 |
| Two row threads + SIMD motion compensation | Inline | 3.210 | 61.54 | 29.54 |
| Two row threads + SIMD motion compensation | CPU1 display worker | **3.252** | 205.22 | 72.15 |

With two row threads and SIMD motion compensation, inline RGB565 conversion took 61.54 ms/frame. The 1.31% difference from moving presentation to CPU1 fell below the TriviaPOD shown-rate threshold.

### Colour converter

All four configurations used two VP9 row threads and SIMD motion compensation. Each completed 64/64 timed LCD transfers.

| Presentation | Converter | Native shown FPS | CSC (ms/frame) | LCD submit + wait (ms/frame) | Shown FPS gain |
| --- | --- | ---: | ---: | ---: | ---: |
| Inline | Scalar | 3.011 | 75.13 | 29.54 | Reference |
| Inline | EE SIMD | 3.597 | 21.13 | 29.54 | +19.45% |
| CPU1 display worker | Scalar | 3.044 | 266.29 | 32.19 | Reference |
| CPU1 display worker | EE SIMD | **3.634** | 83.43 | 158.74 | +19.40% |

## Reading the result

The converter gain is the same with either presentation path (+19.45% and +19.40%). The effect of the CPU1 display worker was unresolved: 3.210 → 3.252 in the threads run and 3.597 → 3.634 in the converter run. The worker shares CPU1 with the decoder's row thread, and the panel counters include elapsed time while the worker is preempted, so its CSC and LCD spans are longer than the inline spans although throughput is slightly higher. CPU0 ran inline presentation.

Each configuration has one pooled value on this page, so there is no boot-to-boot spread to set the 1.31% worker gain against.

## Evidence

- [Panel timings and CRC counters for threads and presentation](../evidence/s3/native-vp9-panel.log)
- [Conversion timings and panel counters](../evidence/s3/native-vp9-panel-csc.log)
- [Per-arm stage timings and core assignments](vp9-panel-stages.csv)
- [Verdicts](../../docs/tested-changes.md#triviapod-esp32-s3)
