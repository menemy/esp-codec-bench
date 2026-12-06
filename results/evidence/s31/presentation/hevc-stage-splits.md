# HEVC presentation stages by boot on Mosaico (ESP32-S31): scalar and PIE 32-point inverse transform

These are the per-boot stage timings behind the [single-thread comparison of the scalar and the PIE 32-point inverse transform](../../../s31/hevc-workers-and-transform.md#single-thread-ffmpeg-with-the-32-point-pie-inverse-transform). The PIE transform raised decode by +7.27% and +4.94% and shown throughput at 480×480 by +3.34% and +1.96%. Only the decode stage differs between the arms. The presentation stages are nearly the same in all four boots.

## Setup

- Decoder: single-thread FFmpeg HEVC, the profiled build. The control uses the scalar 32-point inverse transform. The candidate uses the PIE transform.
- Output: every clip is scaled to the full 480×480 panel.
- Boots: four boots in ABBA order (control, candidate, candidate, control).
- Units: all stage timings are milliseconds per shown frame.

## Results

Mean of the two boots of each arm:

| HEVC clip | Control decode | Candidate decode | Change | Control shown | Candidate shown | Change |
|---|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15 | 20.165 | 21.632 | +7.27% | 9.420 | 9.735 | +3.34% |
| bbb_hevc_320x192_15 | 25.169 | 26.413 | +4.94% | 10.451 | 10.655 | +1.96% |

### Boot 1: control, scalar transform

Boot id 11188246438927078787 · ELF 7303b840c2e2

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15 / ffmpeg | 20.165 | 9.421 | 300 / 0 | 49.707 | 11.374 | 4.767 | 10.582 | 5.970 | 23.414 | 0.335 | 1 |
| bbb_hevc_320x192_15 / ffmpeg | 25.170 | 10.451 | 300 / 0 | 39.951 | 10.663 | 4.773 | 10.581 | 5.968 | 23.416 | 0.334 | 1 |

### Boot 2: candidate, PIE transform

Boot id 8554016138555166769 · ELF b6ab5a440f4c

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15 / ffmpeg | 21.632 | 9.735 | 300 / 0 | 46.241 | 11.373 | 4.775 | 10.583 | 5.994 | 23.418 | 0.337 | 1 |
| bbb_hevc_320x192_15 / ffmpeg | 26.412 | 10.655 | 300 / 0 | 38.080 | 10.662 | 4.781 | 10.583 | 5.994 | 23.416 | 0.337 | 1 |

### Boot 3: candidate, PIE transform

Boot id 11365496085598009408 · ELF b6ab5a440f4c

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15 / ffmpeg | 21.631 | 9.735 | 300 / 0 | 46.242 | 11.373 | 4.775 | 10.581 | 5.995 | 23.417 | 0.337 | 1 |
| bbb_hevc_320x192_15 / ffmpeg | 26.413 | 10.656 | 300 / 0 | 38.079 | 10.662 | 4.780 | 10.582 | 5.994 | 23.416 | 0.334 | 1 |

### Boot 4: control, scalar transform

Boot id 12392089719277870115 · ELF 7303b840c2e2

| Clip / path | Decode fps | Shown fps at 480×480 | Shown / drops | Decode | CSC | PPA scale | Stripe resample + pack | LCD submit | LCD wait | Other | Caller core |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bbb_hevc_256x256_15 / ffmpeg | 20.165 | 9.420 | 300 / 0 | 49.711 | 11.375 | 4.768 | 10.582 | 5.971 | 23.415 | 0.338 | 1 |
| bbb_hevc_320x192_15 / ffmpeg | 25.169 | 10.451 | 300 / 0 | 39.951 | 10.663 | 4.773 | 10.581 | 5.969 | 23.414 | 0.337 | 1 |

## Evidence

[UART records of the four boots](hevc-itx32.log)
