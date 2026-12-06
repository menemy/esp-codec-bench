# ESP32-C3

- **Largest measured input.** Motion JPEG at 240×240 reached 36.050 decode FPS. The two archived records per decoder are byte-identical and count as one boot. No panel was attached.
- **Decoder output.** Both timed adapters produce limited-range I420. esp_new_jpeg 1.0.2 decodes a whole UYVY frame. Its timed adapter unpacks that frame into planes (`frame+uyvy+i420+internal+wrapper-O2` in the receipt). TJpgDec writes the planes one JPEG minimum coded unit at a time.
- **Main limit:** internal RAM only. The whole-frame path left 79144 bytes of minimum free heap at 240×240.

Decode FPS and the exact-output check are defined in [the method page](../method.md).

## Hardware as measured

| Item | Value | Stated by |
|---|---|---|
| Chip | ESP32-C3. The tree names the chip only, not a board model. | [Board preset](../../firmware/boards/sdkconfig.esp32c3) |
| CPU clock | 160 MHz | [Board preset](../../firmware/boards/sdkconfig.esp32c3) |
| RAM | Internal RAM. The boots table records `psram_before` as 0. | [Boots table](../../results/evidence/c3/mjpeg/boots.csv) |
| Flash | 4 MB | [Board preset](../../firmware/boards/sdkconfig.esp32c3) |
| Panel | None. The build script accepts decode mode only for this target. | [Build script](../../scripts/build.py) |
| ESP-IDF | v6.1.1 | [Receipt](../../results/evidence/c3/mjpeg/newjpeg-boot-1.json) |
| Build | Performance optimization level, 20 timed passes, UART console | [Board preset](../../firmware/boards/sdkconfig.esp32c3) |

## Decode throughput by codec

Motion JPEG is the only codec measured on this board. The comparison between decoders is Informational. Both ran the same 48-frame Big Buck Bunny clips, and decode FPS includes producing limited-range I420. The single documented boot per decoder timed 20 passes (960 decoded frames) per size.

| Codec | Decoder | Input | Decode FPS | CRC check against decoder-specific reference | Minimum free heap, bytes | Source |
|---|---|---|---:|---|---:|---|
| Motion JPEG | esp_new_jpeg 1.0.2, whole-frame UYVY to I420 | 160×160, Big Buck Bunny | **75.937** | 48 of 48 frame CRCs, 0 mismatches | 197928 | [Boots table](../../results/evidence/c3/mjpeg/boots.csv) |
| Motion JPEG | TJpgDec R0.03, planar MCU output | 160×160, Big Buck Bunny | 53.093 | 48 of 48 frame CRCs, 0 mismatches | 256268 | [Boots table](../../results/evidence/c3/mjpeg/boots.csv) |
| Motion JPEG | esp_new_jpeg 1.0.2, whole-frame UYVY to I420 | 240×240, Big Buck Bunny | **36.050** | 48 of 48 frame CRCs, 0 mismatches | 79144 | [Boots table](../../results/evidence/c3/mjpeg/boots.csv) |
| Motion JPEG | TJpgDec R0.03, planar MCU output | 240×240, Big Buck Bunny | 26.680 | 48 of 48 frame CRCs, 0 mismatches | 203532 | [Boots table](../../results/evidence/c3/mjpeg/boots.csv) |

The two receipt files per decoder are byte-identical, so these rates represent one boot per decoder. Boot-to-boot spread is unknown.

In the prototype comparison against independent FFmpeg output, the esp_new_jpeg UYVY path had a peak sample error of 2 at both sizes, with worst frame mean absolute errors of 0.4103 and 0.3896 (summary only, raw log not archived). [Tested changes](../tested-changes.md)

## Shown on the panel

Not measured. Every row above is decode only.

## Choosing an input

- Both measured sizes decoded above 24 FPS with esp_new_jpeg, and 160×160 decoded above 24 FPS with either decoder.
- TJpgDec at 240×240 also stayed above 24 FPS and left more free heap than esp_new_jpeg at the same size.
- These are decode rates. A display path adds conversion and transfer time that this board did not measure, so the shown rate of a product on this chip is unknown from this tree.
- Sizes above 240×240 and codecs other than Motion JPEG were not measured.

## Limits and failures

- Decode only. The standalone firmware builds this target without a presenter.
- Internal RAM bounds the frame size. The prototype whole-frame UYVY buffer cost 107,520 additional bytes of internal heap at 240×240 compared with 16-row strips, whose minimum free internal heap at that size was 182,592 bytes (summary only, raw log not archived).
- The output is limited-range I420, and the CRC table differs per decoder. A CRC from one decoder does not verify the other.
- RGB888 strips converted to I420 failed the accuracy limit: the peak error against the I420 reference rose to 13 and 17, above the limit of 8, and the path was slower at both sizes (summary only, raw log not archived).

## Tuning that mattered

These adapter prototypes changed one setting against the 16-row UYVY strip control (summary only, raw log not archived). The control ran once and each candidate ran twice. Each row gives 160×160 and 240×240 decode FPS.

- **Whole-frame UYVY intermediate instead of 16-row strips.** 75.453 → 75.698 and 35.840 → 35.980. Inconclusive. Later builds retained the whole-frame buffer at the heap cost above. [Tested changes](../tested-changes.md) · [Recipes](../recipes.md)
- **Four decoder functions in instruction RAM (IRAM)** (Huffman decoder, 8×8 IDCT, 4:2:0 block loop, UYVY conversion): 75.700 and 35.816, which is 0.002 FPS above whole-frame at 160×160 and below it at 240×240. Inconclusive. [Tested changes](../tested-changes.md)
- **Adapter compiled with `-O3`:** 75.453 and 35.840, a tie with the control. The vendor library is precompiled, so the flag reaches only the adapter. Inconclusive. [Tested changes](../tested-changes.md)
- **RGB888 strips converted to I420:** 45.766 and 21.161, slower and outside the accuracy limit. Rejected. [Tested changes](../tested-changes.md)

## Tables and evidence

- [Boots table](../../results/evidence/c3/mjpeg/boots.csv): one row per decoder, size and boot label.
- Receipts: [esp_new_jpeg boot 1](../../results/evidence/c3/mjpeg/newjpeg-boot-1.json) · [esp_new_jpeg boot 2](../../results/evidence/c3/mjpeg/newjpeg-boot-2.json) · [TJpgDec boot 1](../../results/evidence/c3/mjpeg/tjpgd-boot-1.json) · [TJpgDec boot 2](../../results/evidence/c3/mjpeg/tjpgd-boot-2.json)
- [Fixture reference](../../fixtures/c3-mjpeg/reference.json): the packets and reference data for both sizes.
- [Tested changes](../tested-changes.md): the prototype tuning trials.
- [Method](../method.md): definitions and the collector's acceptance rules.
- [README](../../README.md): build and flash commands for this target.
