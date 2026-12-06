# PIE rounding mode in libvpx convolution, loop filter and inverse transforms on ESP32-P4

On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 (Waveshare P4), the [PIE](../../docs/method.md#glossary) kernels in the ESP-IDF port of libvpx produced correct pixels with PIE rounding mode 0 (floor) and wrong pixels with mode 1 (ceiling) in both convolution directions, the horizontal four-tap loop filter and every tested inverse transform. Averaging stayed correct. The fix selects floor inside the kernel and restores the caller's rounding mode on return. With the fix, all 156 kernel outputs of the native and vector builds matched an independent host build. These runs measured correctness only: no decode FPS was measured.

The failing build used development revision `cc642a630`. That revision is not public. The public code of the port is under review in upstream libvpx as [change 8900038](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900038) (ESP-IDF component) and [change 8900039](https://chromium-review.googlesource.com/c/webm/libvpx/+/8900039) (P4 kernels); it was rewritten for review and was not re-measured. Once the changes are merged upstream, these rows will be re-measured on the merged code and this link updated.

## Setup

| Item | Value |
|---|---|
| Board | Waveshare P4, ESP-IDF v6.1.1 with the P4 branch predictor disabled |
| Native build | 1-D transforms in C, PIE for the final rounded shift and pixel reconstruction |
| Vector build | PIE for the 1-D transforms as well |
| Rounding modes | 0 (floor) and 1 (ceiling). Both builds booted in mode 0 |
| Reference | scalar libvpx C on the board and an independent host build of libvpx C |
| Revisions | The failing tests ran at `cc642a630`. Development revision `27a0c1626` selected floor inside the kernel and restored the caller’s rounding mode on return. |

Both builds enabled PIE inverse-transform reconstruction. Only the vector build enabled vector 1-D transforms.

## Results

### Hardware checks before the fix

On the measured revision, both the native 1-D transform build and the vector 1-D transform build passed the averaging check. Each read back rounding modes 0 and 1 and produced CRC32 `8d71a233`, matching the scalar reference in both modes. Both builds failed the pixel comparisons in three other hardware tests.

| Hardware check | Native 1-D transforms | Vector 1-D transforms |
|---|---:|---:|
| Average rounding | 2/2 mode CRCs matched | 2/2 mode CRCs matched |
| Convolution rounding | 2 pixel comparisons failed | 2 pixel comparisons failed |
| Horizontal loop filter rounding | 1 pixel comparison failed | 1 pixel comparison failed |
| Full and sparse inverse transforms | 9 DCT and 24 hybrid pixel comparisons failed | 9 DCT and 24 hybrid pixel comparisons failed |

Each column represents one boot. The four tests emitted individual verdicts. The UART capture reached its 15-minute limit during the upstream convolution suite and ended before the overall dispatch count and suite summary.

The first line of each UART log identifies the running ELF. The failed assertions compare buffers byte for byte against libvpx C. The logs identify the assertion sites and counts. They do not include the individual failed mode and case labels.

### Failures by rounding mode

A focused run with labelled cases completed on both ELFs. All 148 board scalar CRCs matched the independent host build of libvpx C at the measured revision. Each board build produced the correct pixels in all 37 cases with PIE rounding mode 0 (floor). Switching to mode 1 (ceiling) changed the output of both convolution directions, the horizontal four-tap loop filter and every tested transform. Averaging stayed correct.

| Cases per build | Floor matched | Ceiling matched |
|---|---:|---:|
| Average | 1/1 | 1/1 |
| Horizontal and vertical convolution | 2/2 | 0/2 |
| Horizontal four-tap loop filter | 1/1 | 0/1 |
| Full and sparse DCT | 9/9 | 0/9 |
| Hybrid transforms | 24/24 | 0/24 |

Both builds reported eight dispatches on the averaging, convolution and loop-filter paths. The vector test separately asserted a positive vector-transform counter increment on every transform call.

The UART records label requested mode, readback, actual CRC and scalar reference. For convolution, `a=0` selects horizontal and `a=1` vertical. For DCT, `a` is the transform size and `b` is the number of populated coefficient rows. For hybrid transforms, `a` is the size, `b` the transform type and `offset` the destination byte offset.

### Verification of the rounding fix

The first version of the fix passed all four focused hardware tests in both builds. Each ELF ran 37 cases in floor and 37 in ceiling. All 74 pixel comparisons in each build matched the host oracle: across the native and vector builds, all 148 outputs matched the independent scalar oracle. The test also compared writable CFG bits before and after every call (mask `0x1f3`). All 148 calls preserved those bits. Four calls per ELF changed only read-only status bit 2. Each suite reported four passes, zero failures and eight averaging, convolution and loop-filter dispatches.

The fix `27a0c1626` passed all four focused tests in both the native and vector builds. Each ELF ran 39 cases in each rounding mode. The two additional cases cover the flat horizontal 7- and 15-tap filter paths. Their host CRC32 values were `5c71256a` and `f1d2ff9e`, respectively. All 156 kernel outputs and all 156 on-board scalar references matched an independent host build. All 156 calls preserved the writable configuration bits under mask `0x1f3`. Each ELF reported 12 averaging, convolution and filter dispatches.

## Reading the result

The affected PIE kernels add a rounding bias before shifting. With ceiling selected, the shift could round the biased value up again. The fix selects floor for the kernel and restores the caller’s rounding mode on return. The native 1-D transform build benefits because it shares PIE pixel reconstruction with the vector build.

## Evidence

| Round | Native build | Vector build | Host reference |
|---|---|---|---|
| Hardware checks before the fix | [UART log](../evidence/p4/libvpx-dsp/native-uart.log) | [UART log](../evidence/p4/libvpx-dsp/vector-uart.log) | |
| Failures by rounding mode | [Labelled cases](../evidence/p4/libvpx-dsp/native-labeled-uart.log) | [Labelled cases](../evidence/p4/libvpx-dsp/vector-labeled-uart.log) | [Scalar CRCs](../evidence/p4/libvpx-dsp/host-scalar.csv) · [oracle source](../evidence/p4/libvpx-dsp/host-scalar.c) |
| First version of the fix | [UART log](../evidence/p4/libvpx-dsp/native-fixed-uart.log) | [UART log](../evidence/p4/libvpx-dsp/vector-fixed-uart.log) | |
| Fix | [UART log](../evidence/p4/libvpx-dsp/native-main-uart.log) | [UART log](../evidence/p4/libvpx-dsp/vector-main-uart.log) | [Scalar CRCs](../evidence/p4/libvpx-dsp/host-main-scalar.csv) · [oracle source](../evidence/p4/libvpx-dsp/host-main-scalar.c) |
