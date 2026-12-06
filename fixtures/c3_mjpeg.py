#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Stage the two measured ESP32-C3 MJPEG clips with the selected decoder's CRCs."""
import argparse
import json
from pathlib import Path
import tempfile

import generate

SOURCE = Path(__file__).with_name('c3-mjpeg')


def stage(output, decoder):
    refs = json.loads((SOURCE / 'reference.json').read_text())
    key = {'newjpeg': 'esp_new_jpeg_i420_crc32', 'tjpgd': 'tjpgd_i420_crc32'}[decoder]
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise ValueError('choose a fresh output directory')
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        dest = Path(tmp) / 'fixtures'
        dest.mkdir()
        clips = []
        for ref in refs:
            name = ref['name']
            payload = (SOURCE / (name + '.pkt')).read_bytes()
            offsets, crcs = ref['offsets'], ref[key]
            if (generate.sha(payload) != ref['sha256'] or offsets[0] != 0 or offsets[-1] != len(payload)
                    or len(crcs) != 48 or len(offsets) != 49 or any(a >= b for a, b in zip(offsets, offsets[1:]))):
                raise ValueError(f'{name}: packet bytes or frame index differ from the certified fixture')
            (dest / (name + '.pkt')).write_bytes(payload)
            clips.append(dict(name=name, sha256=ref['sha256'], width=ref['width'], height=ref['height'],
                              offsets=offsets, i420_crc32=crcs, independent_i420_crc32=ref['independent_i420_crc32'],
                              codec='mjpeg', profile='mjpeg', stage='comparison', frames=48, fps=24, level_idc=0,
                              actual_bps=round(len(payload)*8*24/48), parameter_spans=[]))
        credit = generate.BBB_ATTRIBUTION + ' Cropped and scaled excerpt 02:00–02:02.'
        provenance = dict(crc_decoder=decoder, start_seconds=120, **generate.film_provenance(credit))
        generate.write_index(dest, clips, 'bbb', 'FFmpeg 9.0.2', 6, provenance, extension='pkt')
        with (dest / 'clips.cmake').open('a') as cmake:
            cmake.write(f'set(c3_mjpeg_decoder {decoder})\n')
        dest.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('decoder', choices=('newjpeg', 'tjpgd'))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    stage(args.output, args.decoder)
