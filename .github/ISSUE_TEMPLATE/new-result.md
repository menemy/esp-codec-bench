---
name: New benchmark result
about: Submit a reproducible decode and native-panel measurement from a physical board.
title: "[Result] "
---

## Board and firmware

- Chip, silicon revision, board model and hardware revision
- CPU, flash, PSRAM and LCD clocks, memory modes and panel dimensions
- Repository commit, ESP-IDF version/revision, decoder revision, threads, compiler flags and patches
- ESP-IDF container image reference with its digest, or, for a build outside the container, the output of `idf.py --version` and the compiler’s `--version`
- Full flashed ELF SHA-256 and resolved sdkconfig

## Input and replay

- Fixture source, license, profile, compressed SHA-256 and manifest
- Input dimensions, source FPS, frame count and generator command
- Build, flash and capture commands, output rectangle, pacing and audio state

## Measurements

| Timed passes (20) | Expected / decoded | CRC matches / reference frames (100%) | Decode FPS | Native shown FPS | Scheduled / shown / dropped |
|---|---|---|---|---|---|
| enter value | enter value | enter value | enter value | enter value | enter value |

Give decode, CSC, scale, LCD submission and completion-wait ms/frame, including which stages overlap. Identify combined or unmeasured stages. Label centered source-size presentation separately.

## Receipts

Attach the raw boot-through-summary UART log, validated JSON, fixture manifest and build configuration. For a comparative claim, attach each boot and identify its arm. See [Contributing](../../CONTRIBUTING.md#run-your-board-and-submit-a-result).
