#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Package an ESP-IDF Mosaico project for the measured 16 MiB recovery layout."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import tempfile

LAYOUT = '7acbfa5a30ef1c4b063d2b21ef5b6466397624d71d3cc76949c629abc27b002c'
UTILS = 'be151ae047014e79a9c7ae0092dd203844499003'


def verify_checkout(path, revision):
    if not (path / '.git').exists():
        raise ValueError(f'missing or uninitialized vendor checkout: {path}')
    git = ['git', '-C', path]
    actual = subprocess.check_output([*git, 'rev-parse', 'HEAD'], text=True).strip()
    if actual != revision:
        raise ValueError(f'{path}: checked out {actual}, expected recorded commit {revision}')
    index = subprocess.check_output([*git, 'ls-files', '--stage', '-z'], text=True)
    for entry in index.split('\0'):
        if entry.startswith('160000 '):
            fields, name = entry.split('\t', 1)
            verify_checkout(path / name, fields.split()[1])
    changes = subprocess.check_output([*git, 'status', '--porcelain', '--untracked-files=all',
                                       '--ignore-submodules=none'], text=True)
    if changes:
        raise ValueError(f'dirty vendor checkout {path}:\n{changes.rstrip()}')


def partition_number(field):
    field = field.strip()
    if field.upper().endswith('K'):
        return int(field[:-1], 0) * 1024
    return int(field, 0)


def main_app_offset(payload, csv_path):
    entry = struct.Struct('<HBBII16sI')
    if len(payload) % entry.size:
        raise ValueError('truncated binary partition entry')
    binary = None
    for magic, kind, subtype, offset, size, label, flags in entry.iter_unpack(payload):
        if magic in (0xebeb, 0xffff):  # MD5 record or erased padding
            break
        if magic != 0x50aa:
            raise ValueError(f'invalid partition entry magic {magic:#x}')
        if label.rstrip(b'\0') == b'main_app':
            if binary is not None or (kind, subtype) != (0, 0x10):
                raise ValueError('expected one binary main_app application (ota_0) partition')
            binary = offset, size
    if binary is None:
        raise ValueError('main_app missing from binary partition table')
    with csv_path.open(newline='') as stream:
        rows = [row for row in csv.reader(line for line in stream if not line.lstrip().startswith('#'))
                if row and row[0].strip() == 'main_app']
    if len(rows) != 1 or len(rows[0]) < 5 or [f.strip().lower() for f in rows[0][1:3]] != ['app', 'ota_0']:
        raise ValueError('expected one CSV main_app application (ota_0) partition')
    for field, actual, value in zip(('offset', 'size'), binary, rows[0][3:5]):
        try:
            declared = partition_number(value)
        except ValueError as exc:
            raise ValueError(f'invalid main_app CSV {field}: {value!r}') from exc
        if actual != declared:
            raise ValueError(f'main_app {field} mismatch: binary {actual:#x}, CSV {declared:#x}')
    return binary[0]


def verify_manifest(path, offset):
    manifest = json.loads(path.read_text())
    components = manifest.get('components') if isinstance(manifest, dict) else None
    if not isinstance(components, list) or not all(isinstance(c, dict) for c in components):
        raise ValueError('invalid staged manifest components')
    apps = [c for c in components if c.get('kind') == 'application']
    if len(apps) != 1:
        raise ValueError('expected one application component in staged manifest')
    target = apps[0].get('target_offset')
    if type(target) is not int or target != offset:
        raise ValueError(f'staged application target_offset {target!r}, expected binary main_app offset {offset:#x}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('workspace', type=Path, help='ESP-Mosaico Vibe workspace')
    parser.add_argument('bundle', type=Path)
    args = parser.parse_args()
    project = args.project.resolve()
    utils = args.workspace.resolve() / 'submodule/esp-mosaico-utils'
    try:
        verify_checkout(utils, UTILS)
    except subprocess.CalledProcessError as exc:
        parser.error(f'cannot verify vendor checkout: {shlex.join(map(str, exc.cmd))} exited with status {exc.returncode}')
    except ValueError as exc:
        parser.error(str(exc))
    table = project / 'build/partition_table/partition-table.bin'
    payload = table.read_bytes()
    if len(payload) > 4096 or hashlib.sha256(payload.ljust(4096, b'\xff')).hexdigest() != LAYOUT:
        parser.error('incompatible partition table')
    csv_path = project / 'partitions_mosaico.csv'
    try:
        offset = main_app_offset(payload, csv_path)
    except ValueError as exc:
        parser.error(str(exc))
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        subprocess.run([sys.executable, '-B', utils / 'mosaico-tools/tools/prepare_system_update.py',
                        '--partition-csv', csv_path, '--partition-table', table,
                        '--application', project / 'build/h264_bench.bin', '--stage-dir', stage,
                        '--release', '1.0.0'], check=True)
        try:
            verify_manifest(stage / 'manifest.json', offset)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        subprocess.run([sys.executable, '-B', utils / 'ESP-Iris/components/esp_iris/tools/esp_iris.py',
                        'bundle', 'build', stage / 'manifest.json', '--component-root', stage,
                        '--output', args.bundle.resolve()], check=True)


if __name__ == '__main__':
    main()
