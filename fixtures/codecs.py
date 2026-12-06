#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate matched-content packet fixtures for the companion ports."""
import argparse
import subprocess
import tempfile
from pathlib import Path

import generate
import packet_index

ENCODERS = {'hevc': 'libx265', 'vp9': 'libvpx-vp9', 'vp8': 'libvpx',
            'av1': 'libaom-av1', 'mpeg4': 'mpeg4', 'mpeg2': 'mpeg2video',
            'mpeg1': 'mpeg1video', 'mjpeg': 'mjpeg'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('codecs', nargs='+', choices=ENCODERS)
    parser.add_argument('--source', choices=('bbb', 'testsrc2'), default='testsrc2')
    parser.add_argument('--size', choices=('320x192', '466x466', '480x320', '480x480'), default='480x320')
    parser.add_argument('--frames', type=int, default=48)
    args = parser.parse_args()
    if args.frames < 1 or args.out.exists():
        parser.error('select a positive frame count and a new output directory')
    w, h = args.size.split('x')
    provenance = {'source': args.source, 'ffmpeg': subprocess.check_output(
        ['ffmpeg', '-version'], text=True).splitlines()[0], 'input_fps': 24}
    if args.source == 'bbb':
        film = generate.film_source(generate.ROOT / 'downloads')
        source = ['-ss', '120', '-i', str(film), '-vf',
                  f'fps=24,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1']
        provenance.update(credit='Big Buck Bunny © 2008 Blender Foundation. Rescaled and cropped excerpt.',
                          url=generate.BBB_URL, source_sha256=generate.BBB_SHA, start_seconds=120,
                          license='https://creativecommons.org/licenses/by/3.0/')
    else:
        source = ['-f', 'lavfi', '-i', f'testsrc2=size={args.size}:rate=24']
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        stage = Path(tmp) / 'set'
        stage.mkdir()
        clips = []
        for codec in dict.fromkeys(args.codecs):
            name = f'{args.source}_{codec}_{args.size}_24'
            # AVI retains MPEG-4/MJPEG headers; Matroska carries modern codec extradata.
            path = Path(tmp) / (name + ('.avi' if codec in ('mpeg4', 'mpeg1', 'mpeg2', 'mjpeg') else '.mkv'))
            pix = 'yuvj420p' if codec == 'mjpeg' else 'yuv420p'
            cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-filter_threads', '1', *source,
                   '-an', '-frames:v', str(args.frames), '-pix_fmt', pix, '-c:v', ENCODERS[codec],
                   '-threads', '1', '-b:v', '800k', str(path)]
            subprocess.run(cmd, check=True)
            row = packet_index.build_clip(stage, name, 'old', path, 24, 'comparison')
            if row['frames'] != args.frames:
                raise ValueError(f'{name}: wrong output count')
            clips.append(row)
        packet_index.write_index(stage, clips, provenance)
        stage.rename(args.out)


if __name__ == '__main__':
    main()
