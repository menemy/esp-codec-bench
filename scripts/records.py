# SPDX-License-Identifier: Apache-2.0
"""Validate a complete benchmark run against the expected inputs."""
import hashlib
import json
import math
import re
from pathlib import Path


class Run:
    def __init__(self, project, manifest, kind, require_native=False, *, archived=False):
        self.project = Path(project)
        self.kind = kind
        self.archived = archived
        self.require_native = require_native
        rows = json.loads(Path(manifest).read_text())['clips']
        self.clips = {row['name']: row for row in rows}
        if any(not re.fullmatch(r'[a-zA-Z0-9_+-]+', name) for name in self.clips):
            raise ValueError('invalid fixture name')
        if not rows or len(rows) != len(self.clips):
            raise ValueError('expected a nonempty manifest with unique clip names')
        cfg = (self.project / 'sdkconfig').read_text()
        self.display = 'CONFIG_H264_BENCH_PRESENTER=y' in cfg.splitlines()
        if 'CONFIG_H264_BENCH_KAWAKAMI=y' in cfg.splitlines():
            self.wire_backend = 'kawakami-h264'
        elif 'CONFIG_H264_BENCH_NEWJPEG=y' in cfg.splitlines():
            self.wire_backend = 'esp_new_jpeg'
        elif 'CONFIG_H264_BENCH_TJPGD=y' in cfg.splitlines():
            self.wire_backend = 'tjpgd'
        elif 'CONFIG_H264_BENCH_TAB5=y' in cfg.splitlines():
            self.wire_backend = 'tab5-h264'  # Archived firmware uses its original UART identifier.
        else:
            self.wire_backend = 'esp_h264-sw'
        self.target = re.search(r'^CONFIG_IDF_TARGET="(\w+)"$', cfg, re.M)[1]
        self.elf = hashlib.sha256((self.project / 'build/h264_bench.elf').read_bytes()).hexdigest()
        self.start = None
        self.pending_begin = None
        self.rows = {}

    def feed(self, line):
        if self.pending_begin is not None:
            if line.startswith('H264BENCH,'):
                raise ValueError('missing continuation of interrupted begin record')
            line = self.pending_begin + line
            self.pending_begin = None
        elif line.startswith('H264BENCH,1,begin,'):
            line = line.rstrip('\r\n')
            message = re.search(r'I \([0-9]+\) main_task: Returned from app_main\(\)', line)
            if message:
                if message.end() != len(line):
                    raise ValueError('unexpected text after main_task message in begin record')
                line = line[:message.start()]
                # Some captures have the complete digest before the message.
                if not re.search(r',elf_sha256=[0-9a-f]{64}\Z', line):
                    self.pending_begin = line
                    return None
        if not line.startswith('H264BENCH,1,'):
            return None
        _, _, event, *items = line.strip().split(',')
        fields = {}
        for item in items:
            key, separator, value = item.partition('=')
            if not separator or not key or key in fields:
                raise ValueError(f'invalid or duplicate {event} field: {key}')
            fields[key] = value
        required = {
            'begin': ('clips', 'idf'),
            'clip': ('clip', 'target', 'version', 'tuning', 'backend', 'sha256', 'status',
                     'crc_checked', 'crc_mismatches', 'passes', 'expected', 'decoded', 'dropped',
                     'failed', 'unattempted', 'fps', 'shown_fps', 'panel_status', 'shown'),
            'summary': ('clips', 'ok', 'errors', 'unsupported'),
        }
        if event == 'error':
            raise ValueError(f"firmware error: {fields.get('status', 'unknown')}")
        if event not in required:
            raise ValueError(f'unexpected benchmark event: {event}')
        for key in required[event]:
            if key not in fields:
                raise ValueError(f'missing {event} field: {key}')
        if event == 'begin':
            if self.start or int(fields['clips']) != len(self.clips):
                raise ValueError('unexpected boot or fixture count')
            if not re.fullmatch(r'[a-zA-Z0-9.+_-]{1,64}', fields['idf']):
                raise ValueError('invalid IDF revision')
            if "elf_sha256" not in fields and not self.archived:
                raise ValueError("missing running ELF digest")
            if "elf_sha256" in fields and fields["elf_sha256"] != self.elf:
                raise ValueError("running firmware differs from the supplied ELF")
            self.start = fields
        elif event == 'clip':
            name = fields['clip']
            if name not in self.clips:
                raise ValueError(f'unknown fixture: {name}')
            row = self.clips[name]
            frames = row['frames']
            if not self.start or name in self.rows or fields['target'] != self.target:
                raise ValueError('unexpected or duplicate clip')
            if any(not re.fullmatch(r'[a-zA-Z0-9+_.-]{1,128}', fields[k]) for k in ('version', 'tuning')):
                raise ValueError('invalid decoder identity')
            if fields['backend'] != self.wire_backend:
                raise ValueError('decoder differs from the supplied build')
            if fields['sha256'] != row['sha256'] or fields['status'] != 'ok':
                raise ValueError(f'{name}: wrong input or incomplete decode')
            if int(fields['crc_checked']) != frames or int(fields['crc_mismatches']) != 0:
                raise ValueError(f'{name}: incomplete or incorrect frame checks')
            passes = int(fields['passes'])
            if not self.archived and passes < 20:
                raise ValueError(f'{name}: at least 20 timed passes required')
            total = frames * passes
            if passes <= 0 or total <= 0 or any(int(fields[k]) != total for k in ('expected', 'decoded')):
                raise ValueError(f'{name}: incomplete timed replay')
            if any(int(fields[k]) for k in ('dropped', 'failed', 'unattempted')):
                raise ValueError(f'{name}: lost pictures')
            def positive(key):
                n = float(fields[key])
                return math.isfinite(n) and n > 0
            if not positive('fps'):
                raise ValueError(f'{name}: missing decode timing')
            if self.display and (fields['panel_status'] != 'ok' or int(fields['shown']) != frames or not positive('shown_fps')):
                raise ValueError(f'{name}: incomplete panel replay')
            keys = ('clip', 'sha256', 'target', 'backend', 'version', 'tuning', 'fps', 'shown_fps',
                    'panel_status', 'passes', 'decoded', 'shown', 'crc_checked', 'crc_mismatches')
            record = {k: fields[k] for k in keys}
            if 'shown_pacing' in fields:
                if fields['shown_pacing'] != 'source':
                    raise ValueError(f'{name}: invalid shown_pacing')
                record['shown_pacing'] = fields['shown_pacing']
            if self.wire_backend == 'tab5-h264':
                record['backend'] = 'kawakami-h264'
            geometry = ('panel_w', 'panel_h', 'draw_x', 'draw_y', 'draw_w', 'draw_h')
            if any(k in fields for k in geometry):
                if not self.display or not all(k in fields for k in geometry):
                    raise ValueError(f'{name}: incomplete or unexpected panel geometry')
                pw, ph, x, y, w, h = (int(fields[k]) for k in geometry)
                if min(pw, ph, w, h) <= 0 or min(x, y) < 0 or x + w > pw or y + h > ph:
                    raise ValueError(f'{name}: output rectangle outside panel')
                record.update({k: int(fields[k]) for k in geometry})
                panels = {'esp32p4': (320, 480), 'esp32s3': (466, 466), 'esp32s31': (480, 480)}
                if (pw, ph) == panels.get(self.target) and (x, y, w, h) == (0, 0, pw, ph):
                    record['native_shown_fps'] = fields['shown_fps']
            if self.require_native and 'native_shown_fps' not in record:
                raise ValueError(f'{name}: full native panel rectangle required')
            self.rows[name] = record
        elif event == 'summary':
            if (not self.start or self.rows.keys() != self.clips.keys() or
                    int(fields['clips']) != len(self.clips) or int(fields['ok']) != len(self.clips)):
                raise ValueError('partial capture')
            if int(fields['errors']) or int(fields['unsupported']):
                raise ValueError('firmware reported a failed or unsupported clip')
            identity = {'running_elf_sha256': self.elf} if 'elf_sha256' in self.start else {}
            return dict(kind=self.kind, idf=self.start['idf'], supplied_elf_sha256=self.elf, **identity,
                        rows=list(self.rows.values()))
        return None
