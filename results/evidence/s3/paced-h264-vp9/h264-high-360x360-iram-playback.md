# Paced H.264 High playback at 360×360 with reconstruction and luma deblocking in IRAM on ESP32-S3

On TriviaPOD (ESP32-S3), each of two boots showed 824 of 1,440 scheduled frames of a 360×360 H.264 High clip and dropped 616 during the minute. Each finished 333 ms behind audio. The source runs at 24 fps, so this configuration did not keep up with it.

## Setup

Both boots used the 16-pixel luma copy kernel (put16), the vertical six-tap luma filter kernel, and reconstruction and luma deblocking in IRAM, with 24 fps source video and paced audio on the 466×466 panel. Each boot passed all 12 frame and panel CRC pairs checked before timed playback and played 960,000 audio samples with zero underruns. The other frames of the 1,440 are not checked. These playback runs did not collect decoder cycle totals.

The UART extracts carry the same ELF SHA-256 prefix as the flash control of the [CABAC placement study](../../../s3/h264-paced-cabac-iram.md#360-pixel-square-input), which also showed 824 frames.

## Evidence

Line numbers are lines of [`results/panel.csv`](../../../panel.csv), counting the header as line 1. `repeat-1` in the file names is the board (repeat 1, one of two TriviaPOD boards). The trailing `repeat1` and `repeat2` are boot labels: two boots of the same firmware image on that board.

| `panel.csv` line | Board | Boot | UART extract |
|---:|---|---|---|
| 88 | repeat 1 | `repeat1` | [h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat1.log](h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) |
| 89 | repeat 1 | `repeat2` | [h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat2.log](h264-360-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
