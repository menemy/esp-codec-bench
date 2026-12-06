# SPDX-License-Identifier: Apache-2.0
"""Check that public result receipts resolve and the worked example agrees with its UART."""
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
import unittest


RESULTS = Path(__file__).resolve().parents[1] / 'results'


class ResultEvidenceTests(unittest.TestCase):
    def test_capture_paths_and_extract_hashes(self):
        tables = sorted([*RESULTS.glob('*.csv'), *RESULTS.glob('*/*.csv')])
        self.assertTrue(tables, 'no result tables')
        expected = {}
        for line in (RESULTS / 'receipt-sha256.txt').read_text().splitlines():
            digest, name = line.split('  ', 1)
            self.assertNotIn(name, expected, f'duplicate manifest entry for {name}')
            expected[name] = digest
        observed = set()
        for table in tables:
            with table.open() as stream:
                for row in csv.DictReader(stream):
                    for key in ('capture', 'uart', 'source_report'):
                        if not row.get(key):
                            continue
                        with self.subTest(table=table.name, receipt=row[key]):
                            path = (RESULTS / row[key]).resolve()
                            self.assertTrue(path.is_relative_to(RESULTS) and path.is_file())
                            observed.add(row[key])
                            if key == 'capture' and row.get('extract_sha256'):
                                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                                                 row['extract_sha256'])

        self.assertTrue(observed)
        for doc in RESULTS.rglob('*.md'):
            for target in re.findall(r'\]\(([^)]+)\)', doc.read_text()):
                url = urlsplit(target)
                if url.scheme or url.netloc or not url.path:
                    continue
                path = (doc.parent / unquote(url.path)).resolve()
                if path.is_relative_to(RESULTS):
                    with self.subTest(report=doc.relative_to(RESULTS), target=target):
                        self.assertTrue(path.is_file(), f'missing linked evidence: {path}')
                    observed.add(path.relative_to(RESULTS).as_posix())
        observed.update(path.relative_to(RESULTS).as_posix()
                        for path in (RESULTS / 'evidence').rglob('*') if path.is_file())
        for name in observed:
            with self.subTest(receipt=name):
                path = (RESULTS / name).resolve()
                self.assertTrue(path.is_relative_to(RESULTS) and path.is_file())
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected[name])
        self.assertEqual(observed, set(expected))

    def test_example_counts_and_rates(self):
        example = RESULTS / 'examples/p4-bbb'
        receipt = json.loads((example / 'result.json').read_text())
        with (example / 'result.csv').open() as stream:
            example_rows = csv.DictReader(stream)
            fields = example_rows.fieldnames
            row, = example_rows
        with (RESULTS / 'board.csv').open() as stream:
            published = csv.DictReader(stream)
            self.assertEqual(fields, published.fieldnames)
            self.assertIn(row, published)
        for key, source in [('sha256', 'fixture_sha256'), ('fps', 'decode_fps'),
                            ('native_shown_fps', 'native_shown_fps'), ('elf_sha256', 'elf_sha256'),
                            ('passes', 'passes'), ('decoded', 'decoded'), ('crc_checked', 'crc_checked')]:
            self.assertEqual(row[key], str(receipt[source]))
        stream = gzip.decompress((example / 'bbb_480x320.h264.gz').read_bytes())
        self.assertEqual(hashlib.sha256(stream).hexdigest(), receipt['fixture_sha256'])
        with (example / 'uart.log').open() as uart:
            lines = list(csv.reader(uart))
        self.assertEqual(lines[0], ['BENCH_BOOT', '480', '320', '302'])
        self.assertEqual(lines[-1], ['BENCH_END', 'ok'])
        passes = [r for r in lines if r[0] == 'BENCH_PASS']
        self.assertEqual(passes[0][9:12], ['90', '0', '1'])
        for mode, count, frames, fps in [('0', 20, 'decoded', 'decode_fps'),
                                          ('2', 4, 'shown', 'native_shown_fps')]:
            arm = [r for r in passes if r[3] == mode and int(r[5]) > 0]
            self.assertEqual(len(arm), count)
            completed = sum(int(r[7 if mode == '0' else 8]) for r in arm)
            self.assertEqual(completed, receipt[frames])
            self.assertEqual(round(completed * 1e6 / sum(int(r[12]) for r in arm), 3),
                             float(receipt[fps]))
