---
name: Decoder bug
about: Report a reproducible frame mismatch, decode failure or missing presentation.
title: "[Decoder bug] "
---

## Expected and observed behavior

What should the decoder or panel have produced? What happened instead? Give the first failing phase, access unit or output-frame index, expected and actual CRC32 if available, and the decoded and shown counts.

## Affected build and fixture

- Board, chip and revisions, CPU/PSRAM/flash/LCD clocks, native panel and output dimensions
- Repository commit, ESP-IDF and decoder versions, thread count, flags, patches and full ELF SHA-256
- Source, license, codec/profile, input dimensions, fixture SHA-256 and frame count

## Reproduce

For a suspected vulnerability, follow [SECURITY.md](../../SECURITY.md) and do not open an issue.

Give the smallest redistributable fixture or its generation recipe, the host-oracle result, and the exact build, flash and replay commands. Note whether the fault repeats after reset or also occurs on the unchanged/upstream decoder.

## Evidence

Attach the raw UART from boot through the failure, manifest and resolved sdkconfig. Include a validated JSON receipt if the run completed. For a display bug, identify the last completed LCD transfer and whether the decoded I420 frame matched. Link related upstream issues or PRs.
