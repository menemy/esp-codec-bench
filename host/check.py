#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Verify a decoder's densely packed visible I420 output, one frame at a time."""
import argparse
import hashlib
import json
import subprocess
import sys
import zlib
from pathlib import Path


def compare(stream, row):
    w, h = row['width'], row['height']
    size = w * h * 3 // 2
    expected = row['i420_crc32']
    if not expected or len(expected) != row['frames']:
        raise ValueError('invalid reference frame count')
    for index, crc in enumerate(expected):
        frame = stream.read(size)
        if len(frame) != size:
            raise ValueError(f'truncated frame {index}')
        actual = zlib.crc32(frame)
        if actual != crc:
            raise ValueError(f'frame {index}: CRC {actual:08x}, expected {crc:08x}')
    if stream.read(1):
        raise ValueError('extra decoded data')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('clip', type=Path)
    parser.add_argument('--i420', type=Path, help='check this candidate output instead of FFmpeg output')
    parser.add_argument('--input-only', action='store_true', help='verify the compressed input before starting a decoder')
    args = parser.parse_args()
    rows = [r for r in json.loads(args.manifest.read_text())['clips'] if r['name'] == args.clip.stem]
    if len(rows) != 1:
        parser.error('expected one manifest entry for clip')
    row = rows[0]
    if hashlib.sha256(args.clip.read_bytes()).hexdigest() != row['sha256']:
        parser.error('compressed input differs from the reference')
    if args.input_only:
        return
    if args.i420:
        with args.i420.open('rb') as stream:
            compare(stream, row)
    else:
        cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '1', '-i', args.clip,
               '-map', '0:v:0', '-pix_fmt', 'yuvj420p' if row.get('color_range') == 'pc' else 'yuv420p', '-fps_mode', 'passthrough',
               '-threads', '1', '-f', 'rawvideo', '-']
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
            try:
                compare(proc.stdout, row)
            finally:
                proc.stdout.close()
            if proc.wait():
                sys.exit('reference decode failed')
    print(f"host: {row['name']}, {row['frames']} visible I420 frames matched")


if __name__ == '__main__':
    main()
