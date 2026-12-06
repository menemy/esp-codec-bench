# Standalone firmware control on Waveshare P4

This run used the firmware of this repository after fixture validation was added. The runner built with the README quick-start commands for the `esp32p4 display kawakami` preset. On the Waveshare ESP32-P4 WiFi6 Touch LCD 3.5 it decoded the synthetic 320×480 H.264 High fixture from `fixtures/generate.py`. [Quick start](../../README.md#quick-start-on-a-waveshare-p4) · [Build configuration](../evidence/p4/firmware-control/sdkconfig) · [Dependency lock](../evidence/p4/firmware-control/dependencies.lock)

The runner decoded 600 pictures in 20 timed passes at 40.205 decode FPS. The verification pass checked all 30 frame CRCs against the reference and found zero mismatches. The UART recorded `status=ok`. The `main_task: Returned from app_main()` message appeared on its own line, followed by one unbroken `begin` record. The collector matched the running ELF SHA-256 in that record to the supplied ELF. [UART log](../evidence/p4/firmware-control/quick-uart.log) · [Collector receipt](../evidence/p4/firmware-control/quick-board.json)

The separate display pass showed all 30 pictures across the full panel at 8.228 native shown FPS, below the 15 fps source rate. The runner reported `panel_status=ok` and `shown_pacing=source`. Elapsed time includes any wait for each source-frame deadline, including the last. Unpaced display throughput was not measured. [Measurement method](../../docs/method.md#quantities)

This control covered one boot on one board. There was no paired comparison with the earlier firmware.
