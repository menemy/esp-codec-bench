#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Regenerate pinned paired-test inputs. Main used a different encoder build."""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import generate as gen


def encode_main(dest, clip):
    w, h = clip['width'], clip['height']
    rate = 450 if w == 320 else 800
    path = dest / (clip['name'] + '.h264')
    subprocess.run([
        'ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i',
        f'testsrc2=size={w}x{h}:rate=15', '-frames:v', '30', '-an', '-c:v', 'libx264',
        '-profile:v', 'main', '-pix_fmt', 'yuv420p', '-b:v', f'{rate}k', '-threads', '1',
        '-x264-params', 'aud=1:repeat-headers=1:scenecut=0:keyint=15:min-keyint=15:bframes=2:cabac=1',
        '-f', 'h264', path], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--group', choices=('baseline-high', 'main'), required=True)
    parser.add_argument('--clip', help='generate one named row within the selected group')
    args = parser.parse_args()
    pin = json.loads(Path(__file__).with_name('pair.json').read_text())
    selected = [c for c in pin['clips'] if (c['profile'] == 'main') == (args.group == 'main')
                and (not args.clip or c['name'] == args.clip)]
    if not selected:
        parser.error('empty fixture selection')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.out.exists():
        parser.error('use a new output directory')
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        stage = Path(tmp) / 'clips'
        stage.mkdir()
        rows = []
        for clip in selected:
            if clip['profile'] == 'main':
                encode_main(stage, clip)
                row = dict(clip, stage='comparison', scene='testsrc2')
                # Parameter offsets and stream metadata come from the pinned encode.
            else:
                workload = gen.Workload(clip['width'], clip['height'], clip['fps'],
                                        clip['profile'], clip['kbps'], clip['stage'])
                row = gen.generate(stage, workload, None, 2, None)
            path = stage / (clip['name'] + '.h264')
            if gen.file_sha(path) != clip['sha256']:
                raise SystemExit(f"{clip['name']}: compressed SHA-256 differs. See the encoder versions in pair.json.")
            crcs = gen.reference_crc(path, clip['width'] * clip['height'] * 3 // 2, clip['frames'])
            if crcs != clip['i420_crc32']:
                raise SystemExit(f"{clip['name']}: visible I420 differs")
            rows.append(row)
        version = subprocess.check_output(['ffmpeg', '-version'], text=True).splitlines()[0]
        gen.write_index(stage, rows, 'testsrc2', version, None)
        stage.rename(args.out)


if __name__ == '__main__':
    main()
