#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Capture validated rows from an installed benchmark over its serial console."""
import argparse
from contextlib import nullcontext
import json
from pathlib import Path
import time
from records import Run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('port')
    parser.add_argument('--baud', type=int, default=115200)
    parser.add_argument('--timeout', type=int, default=600)
    parser.add_argument('--raw-log', type=Path, help='write received UART bytes to a new file')
    parser.add_argument('--require-native', action='store_true', help='require the verified full panel rectangle')
    args = parser.parse_args()
    import serial
    from sys import stderr
    run = Run(args.project, args.manifest, 'board', require_native=args.require_native)
    raw_capture = args.raw_log.open('xb') if args.raw_log else nullcontext()
    with raw_capture as raw, serial.Serial(port=None, baudrate=args.baud, timeout=1) as uart:
        uart.dtr = uart.rts = False
        uart.port = args.port
        uart.open()
        print('Listening. Start or reset the installed benchmark now.', file=stderr)
        end = time.monotonic() + args.timeout
        boot_offset = 0
        buf = bytearray()
        while time.monotonic() < end:
            try:
                if not uart.is_open:
                    uart.open()
                chunk = uart.read(1)
            except (serial.SerialException, OSError):
                uart.close()
                if run.start or run.pending_begin is not None:
                    raise ValueError('serial connection lost during the benchmark')
                if raw is not None:
                    boot_offset = raw.tell()
                buf.clear()
                time.sleep(0.25)
                continue
            if not chunk:
                continue
            if raw is not None:
                raw.write(chunk)
                raw.flush()
            buf.extend(chunk)
            if len(buf) > 65536:
                raise ValueError('serial record too long')
            if not buf.endswith(b'\n'):
                continue
            result = run.feed(buf.decode('ascii', errors='replace'))
            buf.clear()
            if result:
                if raw is not None:
                    result["raw_boot_offset"] = boot_offset
                print(json.dumps(result, indent=2))
                return
    raise SystemExit('timed out before a valid summary')


if __name__ == '__main__':
    main()
