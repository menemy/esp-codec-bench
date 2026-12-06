#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Stage an isolated IDF project and build one decoder, target and output mode."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BOARDS = {'esp32c3': 'esp32c3', 'esp32p4': 'waveshare-p4-35', 'esp32s3': 'triviapod', 'esp32s31': 'mosaico'}


def stage_firmware(source, destination):
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns(
        'build', 'build-*', 'sdkconfig', 'sdkconfig.old', 'dependencies.lock',
        'managed_components', '__pycache__'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('target', choices=BOARDS)
    parser.add_argument('mode', choices=('decode', 'display'))
    parser.add_argument('decoder', choices=('kawakami', 'esp', 'newjpeg', 'tjpgd'))
    parser.add_argument('fixtures', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--patch', action='append', choices=('cabac-residual-cache', 'idct4-pie', 'dc8-syntax-renorm'), default=[])
    parser.add_argument('--esp-tuned', action='store_true', help='S31 ASM and IRAM preset')
    args = parser.parse_args()
    if (args.target == 'esp32c3') != (args.decoder in ('newjpeg', 'tjpgd')):
        parser.error('esp32c3 uses the newjpeg or tjpgd MJPEG decoder')
    if args.target == 'esp32c3' and args.mode != 'decode':
        parser.error('the ESP32-C3 benchmark supports decode mode')
    if args.patch and (args.decoder != 'kawakami' or ({'idct4-pie', 'dc8-syntax-renorm'} & set(args.patch) and args.target != 'esp32p4')):
        parser.error('CABAC requires Kawakami h264_dec, PIE IDCT and DC8 require Kawakami h264_dec on P4')
    if 'dc8-syntax-renorm' in args.patch and len(args.patch) > 1:
        parser.error('dc8-syntax-renorm already contains cabac-residual-cache and idct4-pie; pass it alone')
    if args.esp_tuned and (args.decoder, args.target) != ('esp', 'esp32s31'):
        parser.error('esp tuning preset requires esp on esp32s31')
    fixtures = args.fixtures.resolve()
    if not (fixtures / 'clips.cmake').is_file():
        parser.error('generate the fixture directory first')
    version = subprocess.check_output(['idf.py', '--version'], text=True).strip()
    if not version.endswith('v6.1.1'):
        parser.error(f'build requires ESP-IDF v6.1.1, got {version}')
    project = args.output.resolve()
    if project.exists():
        parser.error('use a fresh output path for each build')
    stage_firmware(ROOT / 'firmware', project)
    esp_version = '1.5.1' if args.target == 'esp32s31' else '1.5.0'
    deps = ['dependencies:', '  idf: "==6.1.1"']
    if args.decoder == 'newjpeg':
        deps.append('  espressif/esp_new_jpeg: "==1.0.2"')
    if args.decoder == 'esp':
        deps.append(f'  espressif/esp_h264: "=={esp_version}"')
    if args.mode == 'display':
        if args.target == 'esp32p4':
            deps += ['  waveshare/esp32_p4_wifi6_touch_lcd_3_5: "==2.0.2"',
                     '  lvgl/lvgl: "==9.5.0"', '  espressif/esp_lvgl_adapter: "==0.6.4"']
        else:
            deps.append('  espressif/esp_lcd_co5300: "==2.2.0"')
    (project / 'main/idf_component.yml').write_text('\n'.join(deps) + '\n')
    preset_lock = ROOT / 'firmware/locks' / f'{args.target}-{args.mode}-{args.decoder}.lock'
    project_lock = project / 'dependencies.lock'
    if preset_lock.is_file():
        shutil.copyfile(preset_lock, project_lock)
    defaults = project / 'sdkconfig.defaults'
    if args.esp_tuned:
        subprocess.run(['patch', '-p1', '-i', str(ROOT / 'patches/esp-h264-s31.patch')], cwd=project, check=True)
    with defaults.open('a') as fp:
        fp.write((project / 'boards' / ('sdkconfig.' + BOARDS[args.target])).read_text())
        fp.write(f'CONFIG_H264_BENCH_{args.decoder.upper()}=y\n')
        if args.mode == 'display':
            fp.write('CONFIG_H264_BENCH_PRESENTER=y\n')
            if args.target == 'esp32p4':
                fp.write('CONFIG_LV_OS_FREERTOS=y\n')
    cmake_args = [f'-DBENCH_FIXTURES={fixtures}', f'-DBENCH_ESP_VERSION={esp_version}']
    if args.patch:
        from urllib.request import urlopen
        import hashlib
        import tarfile
        pin = 'ff39716a38d238397ec997e4a3437f5976a9f10c'
        url = f'https://codeload.github.com/Hiroki-Kawakami/Tab5-Media-Player/tar.gz/{pin}'
        archive = project / 'components/bench_kawakami/upstream.tar.gz'
        if not archive.is_file():
            with urlopen(url, timeout=90) as remote, archive.open('wb') as out:
                shutil.copyfileobj(remote, out)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != 'a44899fd972d519ef86588f98f6a4134c3bed7ac39e2f7d865a9f457edd1274f':
            raise ValueError('Kawakami h264_dec archive hash mismatch')
        with tarfile.open(archive) as tf:
            prefix = f'Tab5-Media-Player-{pin}/components/'
            members = [m for m in tf if m.name.startswith((prefix+'h264_dec/', prefix+'vdec_common/')) and m.isfile()]
            for member in members:
                path = project / member.name
                if not path.resolve().is_relative_to(project):
                    raise ValueError('invalid source archive path')
                path.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(member) as source, path.open('wb') as output:
                    shutil.copyfileobj(source, output)
        src = project / f'Tab5-Media-Player-{pin}'
        for name in args.patch:
            subprocess.run(['patch', '-p1', '-i', ROOT / 'patches' / (name+'.patch')], cwd=src, check=True)
        cmake_args.append(f'-DFETCHCONTENT_SOURCE_DIR_KAWAKAMI_UPSTREAM={src}')
    subprocess.run(['idf.py', *cmake_args, 'build'], cwd=project, check=True,
                   env={**os.environ, 'IDF_TARGET': args.target})
    if preset_lock.is_file() and project_lock.read_bytes() != preset_lock.read_bytes():
        raise SystemExit(f'ESP-IDF changed the pinned dependency lock: compare {project_lock} with {preset_lock}')


if __name__ == '__main__':
    main()
