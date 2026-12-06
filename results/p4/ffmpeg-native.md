# FFmpeg decode and native presentation of ten codecs on ESP32-P4

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), FFmpeg 9.1 decoded ten codecs from Big Buck Bunny excerpts at 23.237 to 90.388 FPS. The nine 480×320 codecs filled the full panel at 7.239 to 9.447 native shown FPS, while H.263 (352×288) showed at 10.508 (`-O2`) and 10.672 (`-O3`) shown FPS pillarboxed to 390×320. Compiling the decoder at `-O3` instead of `-O2` raised decode FPS for nine of the ten codecs. Theora decoded at 30.474 FPS with `-O3` and 30.483 FPS with `-O2`. Every boot passed all frame checks.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4, 400 MHz CPU, 200 MHz PSRAM |
| Decoder | FFmpeg 9.1 adapter from development revision `30edaabe4503209f22ebd5d2e34eaf30af59b30a` (not a public revision), one decoder thread |
| Builds compared | decoder compiled at `-O2` and at `-O3` |
| Toolchain | ESP-IDF v6.1.1 with the branch predictor disabled |
| Fixtures | Big Buck Bunny excerpts, 480×320 (H.263: 352×288), 150 frames (MPEG-1: 250 frames) |
| Presentation | CPU presenter, eight rows at a time, 480×320 panel |
| Boots | two per build |

Decode FPS covers eight timed passes. Shown FPS covers a separate paced pass through the CPU presenter: native shown FPS for the nine 480×320 codecs, and pillarboxed 390×320 shown FPS for H.263. Frame checks compare visible I420 pixels with the host reference. Rates below are arithmetic means of the two boots of each build. Both terms are defined in [the method notes](../../docs/method.md).

The codec sweep in [`results/board.csv`](../board.csv) holds decode-only rows for the same codecs. The packet hashes show which streams on this page are the same as in that sweep: each section says so. Big Buck Bunny is © 2008 Blender Foundation, CC BY 3.0.

## Motion JPEG

The compressed packets are the same as in the decode-only sweep row. The `-O3` build was Kept. Each build ran on two boots, and each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 52.349 | 8.779 |
| O3 | 57.879 | 8.982 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-mjpeg-vp8/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-mjpeg-vp8/fixtures.json)

## VP8

The compressed packets are the same as in the decode-only sweep row. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 23.237 | 7.239 |
| O3 | 23.338 | 7.281 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-mjpeg-vp8/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-mjpeg-vp8/fixtures.json)

## MPEG-2

The compressed packets are the same as in the decode-only sweep row. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 66.684 | 9.110 |
| O3 | 71.671 | 9.261 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-mpeg2video-mpeg1video/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-mpeg2video-mpeg1video/fixtures.json)

## MPEG-1

The compressed packets are the same as in the decode-only sweep row. Each boot checked all 250 frames at 480×320 and showed all 250 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 79.888 | 9.327 |
| O3 | 84.227 | 9.447 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-mpeg2video-mpeg1video/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-mpeg2video-mpeg1video/fixtures.json)

## H.263

The compressed packets are the same as in the decode-only sweep row. Each boot checked all 150 frames at 352×288 and showed all 150 on the panel. The 352×288 picture occupied 390×320 pixels, with black columns on both sides, so the rate is shown FPS and not native shown FPS.

| Decoder build | Decode FPS | Shown FPS, pillarboxed |
|---|---:|---:|
| O2 | 83.868 | 10.508 |
| O3 | 90.388 | 10.672 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-h263-mpeg4/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-h263-mpeg4/fixtures.json)

## MPEG-4 Part 2

The stream was regenerated and has a different packet hash from the decode-only sweep row. Both rates below use the regenerated stream. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 63.544 | 9.039 |
| O3 | 63.832 | 9.105 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-h263-mpeg4/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-h263-mpeg4/fixtures.json)

## MS MPEG-4 v3

The stream was regenerated and has a different packet hash from the decode-only sweep row. Both rates below use the regenerated stream. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 62.273 | 9.016 |
| O3 | 67.074 | 9.170 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-msmpeg4v3-theora/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-msmpeg4v3-theora/fixtures.json)

## Theora

The stream was regenerated and has a different packet hash from the decode-only sweep row. Both rates below use the regenerated stream. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 30.483 | 7.843 |
| O3 | 30.474 | 7.889 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-msmpeg4v3-theora/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-msmpeg4v3-theora/fixtures.json)

## WMV1

The stream was regenerated and has a different packet hash from the decode-only sweep row. Both rates below use the regenerated stream. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 64.928 | 9.133 |
| O3 | 68.429 | 9.130 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-wmv1/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-wmv1/fixtures.json)

## WMV2

The stream was regenerated and has a different packet hash from the decode-only sweep row. Both rates below use the regenerated stream. Each boot checked all 150 frames at 480×320 and showed all 150 on the native panel.

| Decoder build | Decode FPS | Native shown FPS |
|---|---:|---:|
| O2 | 53.056 | 8.851 |
| O3 | 53.625 | 8.805 |

Evidence: [per-boot rates, ELF hashes and UART log names](../evidence/p4/ffmpeg-wmv2/boots.csv) · [fixture hashes and host frame CRCs](../evidence/p4/ffmpeg-wmv2/fixtures.json)

## Reading the result

Across the nine 480×320 codecs, native shown FPS stayed between 7.239 and 9.447 while decode FPS ranged from 23.237 to 84.227; H.263 (pillarboxed 390×320) reached 90.388 decode FPS and 10.672 shown FPS. Across all ten codecs, the shown rate varied much less across codecs and builds than the decode rate. With `-O3`, WMV1 and WMV2 showed slightly fewer frames per second than with `-O2` although they decoded faster.
