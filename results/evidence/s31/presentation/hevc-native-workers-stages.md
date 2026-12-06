# HEVC presentation stages by boot on Mosaico (ESP32-S31): one and two wavefront threads

These are the per-boot stage timings behind the [comparison of one and two wavefront threads with uncapped native presentation](../../../s31/hevc-workers-and-transform.md#wavefront-threads-with-uncapped-native-presentation). At 480×480 input, two threads raised decode by +40.85% and shown throughput by +20.92%. The decode stage carries the difference. The presentation stages are nearly the same in all four boots.

## Setup

- Decoder: FFmpeg HEVC Main with wavefront parallel processing and stock code placement. The control uses one thread. The candidate uses two.
- Output: every clip is shown on the full 480×480 panel. The 256×256 and 320×192 clips are scaled.
- Boots: four boots in ABBA order (control, candidate, candidate, control).
- Units: stage costs are milliseconds per shown frame.

## Results

Mean of the two boots of each arm:

| HEVC clip | Control decode | Candidate decode | Change | Control shown | Candidate shown | Change |
|---|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15_wpp | 20.820 | 22.855 | +9.78% | 9.565 | 9.917 | +3.68% |
| bbb_hevc_320x192_15_wpp | 25.956 | 28.681 | +10.50% | 10.605 | 11.017 | +3.89% |
| bbb_hevc_480x480_15_wpp | 8.501 | 11.974 | +40.85% | 4.931 | 5.962 | +20.92% |

### Boot 1: control, one thread

Boot id 9576424610353114714 · ELF 01330d192f78

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15_wpp / ffmpeg | 20.820 | 9.566 | 300 / 0 | 48.074 | 11.384 | 4.770 | 10.578 | 5.982 | 23.417 | 0.336 | 1 |
| bbb_hevc_320x192_15_wpp / ffmpeg | 25.957 | 10.606 | 300 / 0 | 38.541 | 10.657 | 4.778 | 10.578 | 5.980 | 23.419 | 0.334 | 1 |
| bbb_hevc_480x480_15_wpp / ffmpeg | 8.501 | 4.931 | 300 / 0 | 117.388 | 39.916 | 5.173 | 10.577 | 5.986 | 23.419 | 0.338 | 1 |

### Boot 2: candidate, two threads

Boot id 2681672988618319703 · ELF d73d1fcab926

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15_wpp / ffmpeg | 22.856 | 9.917 | 300 / 0 | 44.389 | 11.387 | 4.761 | 10.576 | 5.979 | 23.414 | 0.332 | 1 |
| bbb_hevc_320x192_15_wpp / ffmpeg | 28.680 | 11.017 | 300 / 0 | 35.076 | 10.619 | 4.770 | 10.577 | 5.980 | 23.414 | 0.331 | 1 |
| bbb_hevc_480x480_15_wpp / ffmpeg | 11.974 | 5.962 | 300 / 0 | 82.279 | 39.969 | 5.172 | 10.577 | 5.984 | 23.412 | 0.330 | 1 |

### Boot 3: candidate, two threads

Boot id 2951482500875914656 · ELF d73d1fcab926

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15_wpp / ffmpeg | 22.855 | 9.917 | 300 / 0 | 44.388 | 11.386 | 4.761 | 10.576 | 5.980 | 23.414 | 0.332 | 1 |
| bbb_hevc_320x192_15_wpp / ffmpeg | 28.683 | 11.017 | 300 / 0 | 35.078 | 10.619 | 4.770 | 10.577 | 5.980 | 23.416 | 0.331 | 1 |
| bbb_hevc_480x480_15_wpp / ffmpeg | 11.974 | 5.962 | 300 / 0 | 82.279 | 39.970 | 5.172 | 10.576 | 5.984 | 23.414 | 0.330 | 1 |

### Boot 4: control, one thread

Boot id 17923975112122487539 · ELF 01330d192f78

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15_wpp / ffmpeg | 20.820 | 9.564 | 300 / 0 | 48.071 | 11.384 | 4.769 | 10.578 | 6.003 | 23.420 | 0.337 | 1 |
| bbb_hevc_320x192_15_wpp / ffmpeg | 25.956 | 10.603 | 300 / 0 | 38.540 | 10.657 | 4.778 | 10.577 | 6.003 | 23.421 | 0.334 | 1 |
| bbb_hevc_480x480_15_wpp / ffmpeg | 8.501 | 4.931 | 300 / 0 | 117.383 | 39.916 | 5.173 | 10.578 | 6.008 | 23.419 | 0.338 | 1 |

## Evidence

[Board records of the four boots](hevc-native-workers.log)
