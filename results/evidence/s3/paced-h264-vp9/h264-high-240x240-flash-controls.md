# Paced H.264 High playback at 240×240 on ESP32-S3

On TriviaPOD (ESP32-S3), each of two boots showed 1,395 of 1,440 pictures (23.25 shown fps) of a 240×240 H.264 High clip on the 466×466 panel, against a 24 fps source.

## Setup

Both boots used the same configuration as the 336×336 rows in the [folder index](README.md#panel-rows): the 16-pixel luma copy kernel (put16), the vertical six-tap luma filter kernel, and reconstruction and luma deblocking in IRAM. Each boot played 960,000 audio samples with zero underruns and passed 12 decoded-frame and panel CRC pairs before timed playback. The other frames of the 1,440 are not checked.

## Evidence

Line numbers are lines of [`results/panel.csv`](../../../panel.csv), counting the header as line 1. `repeat-1` in the file names is the board (repeat 1, one of two TriviaPOD boards). The trailing `repeat1` and `repeat2` are boot labels: two boots of the same firmware image on that board.

| `panel.csv` line | Board | Boot | UART extract |
|---:|---|---|---|
| 90 | repeat 1 | `repeat1` | [h264-240-put16-vtap-recon-iram-rows-repeat-1-repeat1.log](h264-240-put16-vtap-recon-iram-rows-repeat-1-repeat1.log) |
| 91 | repeat 1 | `repeat2` | [h264-240-put16-vtap-recon-iram-rows-repeat-1-repeat2.log](h264-240-put16-vtap-recon-iram-rows-repeat-1-repeat2.log) |
