#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Run on the Linux Docker build host from the repository root.
set -eu
idf_image=espressif/idf:v6.1.1@sha256:2b4f966c37eaedc19542b0637a5f850b2eff9478d8e858192aa0073d92c2dc91
exec docker run --rm -v "$PWD:/bench" -w /bench "$idf_image" python3 scripts/build.py "$@"
