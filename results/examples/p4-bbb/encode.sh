#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Rebuild the public three-second example. Run from the repository root.
set -eu
movie=${1:?usage: encode.sh path/to/big_buck_bunny_720p_surround.mp4}
echo "46f62396c755e1ed0ab856a1521378d54196e125ef1a1643a199af087a15046b  $movie" | sha256sum -c -
mkdir -p out/example
ffmpeg -nostdin -loglevel error -ss 250 -i "$movie" -an \
    -vf 'fps=30,scale=480:320:force_original_aspect_ratio=increase,crop=480:320,setsar=1' \
    -frames:v 90 -c:v libx264 -preset medium -profile:v high -level:v 3.0 -pix_fmt yuv420p \
    -b:v 2M -minrate 2M -maxrate 2M -bufsize 1000k \
    -x264-params 'keyint=30:min-keyint=30:scenecut=0:bframes=0:cabac=1:ref=1:slices=1:aud=1:repeat-headers=1:nal-hrd=cbr' \
    -f h264 out/example/bbb_480x320.h264
python3 host/check.py results/examples/p4-bbb/manifest.json out/example/bbb_480x320.h264
