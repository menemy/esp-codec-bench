#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Build on a Docker context and copy the ESP-IDF project back to this machine.
set -eu
idf_image=espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91
if [ "$#" -lt 5 ]; then
    echo 'usage: docker-context-build.sh JOB TARGET MODE DECODER FIXTURES [build options]' >&2
    exit 2
fi
job=$1 target=$2 mode=$3 decoder=$4 fixtures=$5
shift 5
case $job in
    ''|.|..|*[!a-zA-Z0-9._-]*) echo 'use a simple job name' >&2; exit 2 ;;
esac
docker_host() {
    docker --context "${DOCKER_CONTEXT:-default}" "$@"
}

mkdir -p out
output=out/$job
mkdir "$output"  # Reserve a fresh destination, including for concurrent builds.
stage=$output/.stage
container=
cleanup() {
    if [ -n "$container" ]; then docker_host rm -f -v "$container" >/dev/null; fi
    rm -rf "$stage"
    if [ ! -d "$output/project" ]; then rmdir "$output"; fi
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
mkdir -p "$stage/src/input"
cp -R patches scripts "$stage/src/"
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts python3 -c 'from build import stage_firmware; import sys; stage_firmware("firmware", sys.argv[1])' "$stage/src/firmware"
ext=h264
if [ "$target" = esp32c3 ]; then ext=pkt; fi
cp "$fixtures"/clips.inc "$fixtures"/clips.cmake "$fixtures"/manifest.json "$fixtures"/*."$ext" "$stage/src/input/"

set -- "$idf_image" python3 /tmp/bench/scripts/build.py "$target" "$mode" "$decoder" /tmp/bench/input /tmp/project "$@"
container=$(docker_host create "$@")
docker_host cp "$stage/src" "$container:/tmp/bench"
docker_host start -a "$container"
docker_host cp "$container:/tmp/project" "$stage/project"
mv "$stage/project" "$output/project"
