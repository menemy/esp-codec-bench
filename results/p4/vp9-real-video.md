# VP9 with one and two decoder threads on ESP32-P4, 45-frame stream

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), the ESP-IDF port of libvpx with two decoder threads decoded a 45-frame, 480×320 Big Buck Bunny stream at 26.773–26.776 FPS and showed 7.547–7.549 FPS on the full panel. One thread decoded at 18.584 FPS and showed 6.698 FPS on both boots. Every boot matched all 45 visible I420 frame CRCs from host FFmpeg.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4, 400 MHz CPU, 200 MHz PSRAM |
| Decoder | Development revision `cc642a630` (the id printed in the captures), [PIE](../../docs/method.md#glossary) enabled in both builds. That revision is not public. The public code of the port is under review in upstream libvpx as [change 8900038](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900038) (ESP-IDF component) and [change 8900039](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900039) (P4 kernels); it was rewritten for review and was not re-measured. Once the changes are merged upstream, these rows will be re-measured on the merged code and this link updated. |
| Builds compared | one decoder thread and two decoder threads (with two threads, `CONFIG_LIBVPX_VP9_THREADS=2` also enables `VP9D_SET_ROW_MT`) |
| Toolchain | predictor-disabled ESP-IDF v6.1.1 |
| Fixture | Big Buck Bunny, VP9, 480×320, 45 frames at 15 fps |
| Packet SHA-256 | `6078410506e71ba32098304bec97c24b56e314ac2073a733134b5748bfb9ffb7` |
| Presentation | CPU presenter, eight-row LCD transfers, full 480×320 panel |
| Boots | two per build |

Each boot timed 20 decode passes and completed all 45 native RGB565 transfers in a separate paced replay. Decode FPS and native shown FPS are defined in [the method notes](../../docs/method.md).

## Results

| Decoder threads | Boot | Decode FPS | Native shown FPS |
|---:|---:|---:|---:|
| 1 | 1 | 18.584 | 6.698 |
| 1 | 2 | 18.584 | 6.698 |
| 2 | 1 | 26.776 | 7.549 |
| 2 | 2 | 26.773 | 7.547 |

## Reading the result

The second decoder thread changed decode FPS more than native shown FPS. The 24.890 decode FPS VP9 row of the [codec sweep](../board.csv) came from a different, 300-frame input. That input was measured with one and two decoder threads in [VP9 on the 300-frame stream](vp9-300.md).

## Fixture

The fixture derives from the 480×320 High excerpt of Big Buck Bunny in this repository, licensed by the Blender Foundation under CC BY 3.0. With FFmpeg 9.1 and libvpx-vp9, the following command produced IVF SHA-256 `3f14008d52aedb2b73782b690a406776a524c6a3b8514173e139594e8814e77b`. The benchmark hashes the concatenated VP9 packet payloads after removing the IVF headers.

```sh
mkdir -p out/p4-vp9
gzip -dc results/examples/p4-bbb/bbb_480x320.h264.gz > out/p4-vp9/source.h264
ffmpeg -nostdin -v error -r 30 -i out/p4-vp9/source.h264 -vf fps=15 -frames:v 45 -an \
    -pix_fmt yuv420p -c:v libvpx-vp9 -threads 1 -b:v 800k -g 15 -lag-in-frames 0 \
    -auto-alt-ref 0 -f ivf out/p4-vp9/bbb_vp9_480x320_15.ivf
```

## Evidence

- [Per-boot counts, hashes and UART log names](../evidence/p4/vp9-bbb/boots.csv)
- [Packet offsets and host CRCs](../evidence/p4/vp9-bbb/fixture.json)
- [Source excerpt, license and attribution](../examples/p4-bbb/README.md)
