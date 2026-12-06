#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Run on the build host. Keep the upstream checkout and artifacts outside the repository index.
set -eu
clip=${1:?usage: host/kawakami.sh clip.h264 manifest.json}
manifest=${2:?missing manifest}
pin=ff39716a38d238397ec997e4a3437f5976a9f10c
python3 "$(dirname "$0")/check.py" "$manifest" "$clip" --input-only
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
curl -fsSL "https://codeload.github.com/Hiroki-Kawakami/Tab5-Media-Player/tar.gz/$pin" -o "$root/src.tgz"
echo "a44899fd972d519ef86588f98f6a4134c3bed7ac39e2f7d865a9f457edd1274f  $root/src.tgz" | sha256sum -c -
tar -xzf "$root/src.tgz" -C "$root" --strip-components=1
decoder="$root/components/h264_dec"
common="$root/components/vdec_common"
cc -std=gnu11 -O2 -pthread -I"$decoder/include" -I"$decoder/src" -I"$common/include" \
    "$decoder/test/h264_dec_test.c" "$decoder"/src/*.c "$common"/src/*.c -o "$root/kawakami-test"
H264_THREADS=1 "$root/kawakami-test" "$clip" "$root/candidate.i420"
python3 "$(dirname "$0")/check.py" "$manifest" "$clip" --i420 "$root/candidate.i420"
