## Change

What changed, on which boards or decoders, and why? Link the issue and any upstream patch or PR.

## Reproduce

Give the base and candidate commits, fixture generation and build commands, decoder settings, and flash/capture procedure. For docs-only changes, list the instructions or examples you checked.

## Hardware evidence

For a result, attach the [required receipts](../CONTRIBUTING.md#run-your-board-and-submit-a-result), including the manifest, resolved configuration, raw UART and validated JSON. Identify the chip, board and silicon revisions, clocks, IDF, threads, fixture source/profile/hash, input dimensions and panel output rectangle.

For an optimization, provide one row per physical boot in A/B/B/A order. State whether each run was paced and whether audio was active. Label synthetic-only gains. For a correctness fix, identify the first failing frame before the fix and the passing CRC count after it.

| Boot / arm | ELF SHA-256 | Timed passes / decoded | CRC matches / expected | Decode FPS | Native shown FPS | Shown / scheduled | Log |
|---|---|---|---|---|---|---|---|
| enter value | enter value | enter value | enter value | enter value | enter value | enter value | enter value |

Give presentation-stage milliseconds per frame for decode, CSC, scale, LCD submission and wait. Mark combined or unmeasured intervals. Report repeat-to-repeat variation and any memory, binary size or latency consequences.

## Verification

List host checks, board tests and any remaining measurements.
