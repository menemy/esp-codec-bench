#!/bin/sh
# SPDX-License-Identifier: Apache-2.0
# Run fixture tools from the checkout using the locally built encoder image.
set -eu
exec docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/bench" -w /bench "${ENCODER_IMAGE:-esp-codec-encoder:9.0.2}" "$@"
