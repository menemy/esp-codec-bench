#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Board-free newcomer check from the root of a Git checkout.
set -eu
idf_image=espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91
mkdir -p out
run=$(mktemp -d out/smoke-XXXXXX)
docker run --rm -v "$PWD:/bench" -w /bench "$idf_image" python3 -m unittest discover -s tests -v
for target in esp32p4 esp32s3 esp32s31; do
    set --
    case "$target" in
        esp32p4) size=320x480; profile=high; decoder=kawakami ;;
        esp32s3) size=466x466; profile=baseline; decoder=esp ;;
        esp32s31) size=480x480; profile=baseline; decoder=esp; set -- --esp-tuned ;;
    esac
    fixture="$run/$target-fixture"
    project="$run/$target-project"
    scripts/encoder.sh python3 fixtures/generate.py --target "$target" --size "$size" \
        --profile "$profile" --fps 15 --output "$fixture"
    scripts/encoder.sh python3 host/check.py "$fixture/manifest.json" "$fixture/${profile}_${size}_15.h264"
    scripts/docker-build.sh "$target" display "$decoder" "$fixture" "$project" "$@"
    cmp "firmware/locks/$target-display-$decoder.lock" "$project/dependencies.lock"
    test -s "$project/build/h264_bench.elf"
done
scripts/encoder.sh python3 fixtures/generate.py --input "$run/esp32p4-fixture/high_320x480_15.h264" \
    --label raw --start 0.25 --seconds 1 --size 320x480 --profile high --fps 15 --output "$run/raw"
scripts/encoder.sh python3 host/check.py "$run/raw/manifest.json" "$run/raw/high_320x480_15.h264"
scripts/encoder.sh python3 fixtures/codecs.py "$run/common" vp8 vp9 hevc av1 mpeg4 mpeg2 mpeg1 mjpeg \
    --size 320x192 --frames 8
printf 'Smoke test passed. Outputs in %s\n' "$run"
