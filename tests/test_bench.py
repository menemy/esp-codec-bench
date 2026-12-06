# SPDX-License-Identifier: Apache-2.0
"""Offline tests for missing frames, wrong inputs and incomplete LCD transfers."""
from contextlib import redirect_stderr, redirect_stdout
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import zlib

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'results/evidence'
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT / 'host'), str(ROOT / 'fixtures')]
import board
import c3_mjpeg
import generate
import packet_index
from build import stage_firmware
from check import compare
from records import Run

spec = importlib.util.spec_from_file_location('package_mosaico', ROOT / 'scripts/package-mosaico.py')
package_mosaico = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package_mosaico)


class FrameTests(unittest.TestCase):
    def test_full_visible_frame(self):
        frame = bytes(range(6))
        row = dict(width=2, height=2, frames=1, i420_crc32=[zlib.crc32(frame)])
        compare(io.BytesIO(frame), row)
        for wrong in [frame[:-1], frame + frame, frame[::-1]]:
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                compare(io.BytesIO(wrong), row)

    @unittest.skipUnless(shutil.which('cc'), 'host C compiler required')
    def test_fixture_validation(self):
        # Compile the production C declarations and pure checks without the IDF task and driver headers.
        bench = (ROOT / 'firmware/main/bench.c').read_text()
        checks = bench[bench.index('typedef struct { uint32_t offset, size, crc;'):bench.index('#include "clips.inc"')]
        backend = (ROOT / 'firmware/main/backend_esp.c').read_text()
        esp_check = backend[backend.index('bool esp_valid_geometry('):backend.index('void *decoder_open(')]
        program = r'''
#include <assert.h>
#include <limits.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
''' + esp_check + checks + r'''
int main(void)
{
    uint8_t data[6];
    uint32_t offsets[] = {0, 4, 6}, crcs[2] = {0};
    param_span_t span = {4, 2, 0};
    clip_t clip = {.width = 160, .height = 160, .frames = 2, .fps = 24, .max_au = 4,
                   .data = data, .data_end = data + sizeof(data), .offset = offsets, .offset_count = 3,
                   .crc = crcs, .crc_count = 2, .params = &span, .param_count = 1, .param_capacity = 1};
    assert(valid_fixture(&clip));
    clip_t bad;
#define REJECT(member, value) do { bad = clip; bad.member = value; assert(!valid_fixture(&bad)); } while (0)
    REJECT(data_end, NULL);
    REJECT(data_end, data + 5);
    REJECT(frames, 0);
    REJECT(frames, UINT_MAX);
    REJECT(fps, 0);
    REJECT(offset_count, 2);
    REJECT(crc_count, 1);
    REJECT(param_capacity, 0);
    REJECT(params, NULL);
    REJECT(max_au, 3);
    REJECT(width, 0);
    REJECT(height, 159);
    REJECT(width, UINT_MAX - 1);
    offsets[2] = 4;
    assert(!valid_fixture(&clip));
    offsets[2] = 3;
    assert(!valid_fixture(&clip));
    offsets[2] = 6;
    span.size = UINT32_MAX;
    assert(!valid_fixture(&clip));
    span.size = 2;
    span.offset = UINT32_MAX;
    assert(!valid_fixture(&clip));
#if CONFIG_H264_BENCH_ESP
    assert(valid_geometry(466, 466));
    assert(!valid_geometry(8, 16));
    assert(!valid_geometry(65534, 65534));
#elif CONFIG_H264_BENCH_KAWAKAMI
    assert(valid_geometry(1280, 720));
    assert(!valid_geometry(1282, 320));
    assert(!valid_geometry(1280, 736));
#else
    assert(valid_geometry(320, 240));
    assert(!valid_geometry(320, 242));
    assert(!valid_geometry(318, 240));
#endif
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'validate'
            for flags in (['-DCONFIG_H264_BENCH_ESP=1'], ['-DCONFIG_H264_BENCH_TJPGD=1'],
                          ['-DCONFIG_H264_BENCH_KAWAKAMI=1', '-DCONFIG_IDF_TARGET_ESP32P4=1']):
                with self.subTest(flags=flags):
                    subprocess.run(['cc', '-std=c11', '-Wall', '-Wextra', '-Werror', *flags,
                                    '-x', 'c', '-', '-o', exe], input=program, text=True, check=True)
                    subprocess.run([exe], check=True)


class BuildTests(unittest.TestCase):
    def assert_stream_end(self, directory, name, ext):
        index = (directory / 'clips.inc').read_text()
        self.assertIn(f'{name}_end[] asm("_binary_{name}_{ext}_end")', index)
        self.assertIn(f'.data_end = {name}_end,', index)

    def test_h264_and_packet_index_stream_end(self):
        clip = json.loads((ROOT / 'fixtures/pair.json').read_text())['clips'][0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            generate.write_index(root, [clip], 'testsrc2', 'ffmpeg', None)
            self.assert_stream_end(root, clip['name'], 'h264')
            packet_index.write_index(root, [dict(clip, ext='pkt')], {})
            self.assert_stream_end(root, clip['name'], 'pkt')

    def write_film_index(self, root, *source_args):
        clip = json.loads((ROOT / 'fixtures/pair.json').read_text())['clips'][0]

        def encode(directory, *args, **kwargs):
            (directory / (clip['name'] + '.h264')).touch()
            return clip

        out = root / 'output'
        argv = ['generate.py', '--output', str(out), '--target', 'esp32p4', '--row', clip['name'], *source_args]
        with patch.object(sys, 'argv', argv), patch.object(generate, 'ROOT', root), \
                patch.object(generate, 'generate', encode), redirect_stdout(io.StringIO()), \
                patch.object(generate.subprocess, 'check_output', return_value='ffmpeg\n'):
            generate.main()
        return json.loads((out / 'manifest.json').read_text())

    def test_local_input_labelled_bbb(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            movie = root / 'local.mp4'
            movie.write_bytes(b'local input')
            index = self.write_film_index(root, '--input', str(movie), '--label', 'bbb')
            self.assertEqual(index['source'], 'bbb')
            self.assertEqual(index['source_sha256'], hashlib.sha256(movie.read_bytes()).hexdigest())
            for key in ('url', 'license', 'credit'):
                self.assertNotIn(key, index)

    def test_verified_builtin_film_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cache = root / 'downloads'
            cache.mkdir()
            (cache / 'bbb.mp4').write_bytes(b'cached movie')
            with patch.object(generate, 'urlopen', return_value=io.BytesIO(b'wrong movie')), \
                    self.assertRaisesRegex(ValueError, 'differs from the pinned film source'):
                self.write_film_index(root, '--source', 'bbb')
            self.assertFalse((root / 'output/manifest.json').exists())
            digest = hashlib.sha256(b'cached movie').hexdigest()
            with patch.object(generate, 'BBB_SHA', digest):
                index = self.write_film_index(root, '--source', 'bbb')
            self.assertEqual(index['source_sha256'], digest)
            self.assertEqual(index['url'], generate.BBB_URL)
            self.assertEqual(index['license'], 'https://creativecommons.org/licenses/by/3.0/')
            self.assertEqual(index['credit'], 'Big Buck Bunny © 2008 Blender Foundation, www.bigbuckbunny.org, '
                             'CC BY 3.0. Cropped/rescaled excerpt 02:00–02:20.')

    def test_c3_decoders_share_packets_and_select_their_own_crc_tables(self):
        refs = json.loads((c3_mjpeg.SOURCE / 'reference.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            for decoder, key, wire in [('newjpeg', 'esp_new_jpeg_i420_crc32', 'esp_new_jpeg'),
                                       ('tjpgd', 'tjpgd_i420_crc32', 'tjpgd')]:
                project = Path(tmp) / decoder
                c3_mjpeg.stage(project, decoder)
                manifest = project / 'manifest.json'
                metadata = json.loads(manifest.read_text())
                self.assertEqual(metadata['credit'], 'Big Buck Bunny © 2008 Blender Foundation, '
                                 'www.bigbuckbunny.org, CC BY 3.0. Cropped and scaled excerpt 02:00–02:02.')
                rows = metadata['clips']
                self.assertEqual(len(rows), 2)
                for row, ref in zip(rows, refs):
                    self.assert_stream_end(project, row['name'], 'pkt')
                    packet = (project / (row['name'] + '.pkt')).read_bytes()
                    self.assertEqual(hashlib.sha256(packet).hexdigest(), ref['sha256'])
                    self.assertEqual(row['i420_crc32'], ref[key])
                (project / 'build').mkdir()
                (project / 'build/h264_bench.elf').write_bytes(b'elf')
                (project / 'sdkconfig').write_text(f'CONFIG_IDF_TARGET="esp32c3"\nCONFIG_H264_BENCH_{decoder.upper()}=y\n')
                self.assertEqual(Run(project, manifest, 'board').wire_backend, wire)

    def test_stage_excludes_resolved_idf_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'firmware'
            src.mkdir()
            for name in ('sdkconfig', 'sdkconfig.old', 'dependencies.lock', 'sdkconfig.defaults'):
                (src / name).touch()
            for name in ('build', 'build-stale', 'managed_components'):
                (src / name).mkdir()
            dst = Path(tmp) / 'project'
            stage_firmware(src, dst)
            self.assertEqual([p.name for p in dst.iterdir()], ['sdkconfig.defaults'])


class PackagingTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.csv = self.root / 'partitions_mosaico.csv'
        self.csv.write_text('# name,type,subtype,offset,size,flags\n'
                            'vibe_mode, app, test, 0x20000, 1792K,\n'
                            'main_app, app, ota_0, 0x220000, 6144K,\n')
        pack = struct.Struct('<HBBII16sI').pack
        self.table = (pack(0x50aa, 0, 0x20, 0x20000, 0x1c0000, b'vibe_mode', 0) +
                      pack(0x50aa, 0, 0x10, 0x220000, 0x600000, b'main_app', 0) +
                      b'\xeb\xeb' + b'\xff' * 14 + b'\0' * 16 + b'\xff' * 32)

    def test_binary_partition_and_csv(self):
        self.assertEqual(package_mosaico.main_app_offset(self.table, self.csv), 0x220000)
        original = self.csv.read_text()
        for old, new, message in [('0x220000', '0x20000', 'main_app offset mismatch'),
                                  ('6144K', '6145K', 'main_app size mismatch'),
                                  ('ota_0', 'test', 'CSV main_app')]:
            with self.subTest(new=new), self.assertRaisesRegex(ValueError, message):
                self.csv.write_text(original.replace(old, new))
                package_mosaico.main_app_offset(self.table, self.csv)
        self.csv.write_text(original)
        for payload, message in [(self.table[64:], 'main_app missing'), (self.table[:-1], 'truncated'),
                                 (self.table[32:64] + self.table, 'one binary main_app'),
                                 (self.table.replace(b'\xaa\x50\x00\x10', b'\xaa\x50\x01\x10'), 'application')]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                package_mosaico.main_app_offset(payload, self.csv)

    def test_staged_application_offset(self):
        manifest = self.root / 'manifest.json'
        app = dict(kind='application', target_offset=0x220000)
        table = dict(kind='partition_table', target_offset=0x8000)
        manifest.write_text(json.dumps(dict(components=[app, table])))
        package_mosaico.verify_manifest(manifest, 0x220000)
        for components, message in [([table], 'one application'), ([app, table, app], 'one application'),
                                    ([table, dict(kind='application')], 'target_offset'),
                                    ([table, dict(app, target_offset=0x20000)], 'target_offset')]:
            with self.subTest(components=components), self.assertRaisesRegex(ValueError, message):
                manifest.write_text(json.dumps(dict(components=components)))
                package_mosaico.verify_manifest(manifest, 0x220000)

    def test_packaging_stops_before_bundle(self):
        table = self.root / 'build/partition_table/partition-table.bin'
        table.parent.mkdir(parents=True)
        table.write_bytes(self.table)
        digest = hashlib.sha256(self.table.ljust(4096, b'\xff')).hexdigest()

        def stage(command, *, check):
            stage_dir = command[command.index('--stage-dir') + 1]
            (stage_dir / 'manifest.json').write_text(json.dumps({
                'components': [dict(kind='application', target_offset=0x20000)]}))

        argv = ['package-mosaico.py', str(self.root), str(self.root), str(self.root / 'bundle')]
        with patch.object(sys, 'argv', argv), patch.object(package_mosaico, 'LAYOUT', digest), \
                patch.object(package_mosaico, 'verify_checkout'), patch.object(subprocess, 'run', side_effect=stage) as run:
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()) as error:
                package_mosaico.main()
            self.assertIn('staged application target_offset', error.getvalue())
            self.assertEqual(run.call_count, 1)
            run.reset_mock()
            self.csv.write_text(self.csv.read_text().replace('6144K', '6145K'))
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()) as error:
                package_mosaico.main()
            self.assertIn('main_app size mismatch', error.getvalue())
            run.assert_not_called()

    def test_clean_vendor_checkout(self):
        def git(path, *args):
            return subprocess.check_output(['git', '-C', path, '-c', 'user.name=test', '-c', 'user.email=test@local',
                                            '-c', 'protocol.file.allow=always', *args], text=True).strip()

        vendor, nested = self.root / 'vendor', self.root / 'dependency'
        for path in (vendor, nested):
            path.mkdir()
            git(path, 'init', '-q')
            (path / 'tool.py').write_text('pass\n')
            (path / '.gitignore').write_text('build/\n__pycache__/\n')
            git(path, 'add', 'tool.py', '.gitignore')
            git(path, 'commit', '-qm', 'tool')
        first = git(nested, 'rev-parse', 'HEAD')
        git(nested, 'commit', '-q', '--allow-empty', '-m', 'revision')
        git(vendor, 'submodule', 'add', '-q', str(nested), 'sub')
        git(vendor, 'commit', '-qm', 'pin')
        revision = git(vendor, 'rev-parse', 'HEAD')
        package_mosaico.verify_checkout(vendor, revision)
        for path in (vendor, vendor / 'sub'):
            with self.subTest(path=path):
                for name in ('build', '__pycache__'):
                    (path / name).mkdir()
                    (path / name / 'generated').touch()
                package_mosaico.verify_checkout(vendor, revision)
                (path / 'tool.py').write_text('updated\n')
                with self.assertRaisesRegex(ValueError, ' M tool.py'):
                    package_mosaico.verify_checkout(vendor, revision)
                git(path, 'restore', 'tool.py')
                extra = path / 'extra.py'
                extra.touch()
                with self.assertRaisesRegex(ValueError, r'\?\? extra.py'):
                    package_mosaico.verify_checkout(vendor, revision)
                extra.unlink()
        git(vendor / 'sub', 'checkout', '-q', '--detach', first)
        with self.assertRaisesRegex(ValueError, 'sub: .*expected recorded commit'):
            package_mosaico.verify_checkout(vendor, revision)

    def test_vendor_git_failure_is_a_cli_error(self):
        vendor = self.root / 'submodule/esp-mosaico-utils'
        vendor.mkdir(parents=True)
        subprocess.run(['git', 'init', '-q', vendor], check=True)
        result = subprocess.run([sys.executable, package_mosaico.__file__, self.root, self.root, self.root / 'bundle'],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('error: cannot verify vendor checkout:', result.stderr)
        self.assertIn(str(vendor), result.stderr)
        self.assertIn('rev-parse HEAD exited with status', result.stderr)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        project = Path(tmp.name)
        (project / 'build').mkdir()
        (project / 'build/h264_bench.elf').write_bytes(b'elf fixture')
        (project / 'sdkconfig').write_text('CONFIG_IDF_TARGET="esp32p4"\nCONFIG_H264_BENCH_KAWAKAMI=y\n'
                                           'CONFIG_H264_BENCH_PRESENTER=y\n')
        manifest = project / 'manifest.json'
        sha = hashlib.sha256(b'compressed fixture').hexdigest()
        manifest.write_text(json.dumps(dict(clips=[dict(name='clip', frames=2, sha256=sha)])))
        self.run_record = Run(project, manifest, 'board')
        self.run_record.feed('H264BENCH,1,begin,clips=1,idf=v6.1.1,elf_sha256=' + self.run_record.elf)
        self.record = ('H264BENCH,1,clip,clip=clip,sha256=' + sha +
                       ',target=esp32p4,backend=kawakami-h264,version=abc,tuning=scalar,status=ok,'
                       'crc_checked=2,crc_mismatches=0,passes=20,expected=40,decoded=40,dropped=0,'
                       'failed=0,unattempted=0,fps=12,shown_fps=10,panel_status=ok,shown=2')
        self.summary = 'H264BENCH,1,summary,clips=1,ok=1,errors=0,unsupported=0'

    def test_invalid_uart_records(self):
        with self.assertRaisesRegex(ValueError, 'firmware error: kawakami_task_no_memory'):
            self.run_record.feed('H264BENCH,1,error,status=kawakami_task_no_memory')
        for line, message in [
            (self.record.replace('clip=clip', 'clip=unknown'), 'unknown fixture'),
            (self.record + ',crc_mismatches=0', 'duplicate'),
            (self.record.replace(',crc_checked=2', ''), 'missing'),
            ('H264BENCH,1,clpi', 'unexpected benchmark event'),
        ]:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                self.run_record.feed(line)

    def test_running_elf_identity(self):
        project = self.run_record.project
        run = Run(project, project / 'manifest.json', 'board')
        prefix = 'H264BENCH,1,begin,clips=1,idf=v6.1.1,elf_sha256='
        with self.assertRaisesRegex(ValueError, 'missing running ELF'):
            run.feed(prefix.rsplit(',', 1)[0])
        with self.assertRaisesRegex(ValueError, 'running firmware'):
            run.feed(prefix + '0' * 64)
        run.feed(prefix + run.elf)
        run.feed(self.record)
        self.assertEqual(run.feed(self.summary)['running_elf_sha256'], run.elf)

    def test_interrupted_begin(self):
        directory = EVIDENCE / 'p4/bbb-paired'
        first, rest = (directory / 'control-1.log').read_text().splitlines()[:2]
        joined = first.split('I (1866)', 1)[0] + rest
        digest = joined.split('elf_sha256=')[1]
        for archived in (False, True):
            with self.subTest(archived=archived):
                run = Run(self.run_record.project, directory / 'fixtures.json', 'board', archived=archived)
                run.elf = digest
                run.feed(joined)
                split = Run(self.run_record.project, directory / 'fixtures.json', 'board', archived=archived)
                split.elf = digest[:-1] + 'f'
                split.feed(first)
                with self.assertRaisesRegex(ValueError, 'running firmware differs from the supplied ELF'):
                    split.feed(rest)
                split.elf = digest
                with self.assertRaises(ValueError):
                    split.feed(first + rest)
                split.feed(first + '\r\n')
                self.assertIsNone(split.start)
                split.feed(rest + '\r\n')
                self.assertEqual(split.start, run.start)

                split = Run(self.run_record.project, directory / 'fixtures.json', 'board', archived=archived)
                split.elf = digest
                split.feed(first)
                with self.assertRaisesRegex(ValueError, 'missing continuation'):
                    split.feed(self.summary)

    def test_archived_interrupted_begins(self):
        matched = 0
        for log in EVIDENCE.rglob('*.log'):
            lines = log.read_text(errors='replace').splitlines()
            for i, line in enumerate(lines):
                if not (line.startswith('H264BENCH,1,begin,') and 'main_task: Returned from app_main' in line):
                    continue
                with self.subTest(log=log.relative_to(EVIDENCE)):
                    manifest, = log.parent.glob('fixture*.json')
                    run = Run(self.run_record.project, manifest, 'board', archived=True)
                    with (log.parent / 'boots.csv').open() as stream:
                        digest, = {r['elf_sha256'] for r in csv.DictReader(stream) if r['uart'] == log.name}
                    run.elf = digest
                    # These companion backends have no standalone build configuration.
                    if log.parent.name.startswith('ffmpeg-'):
                        run.wire_backend = 'ffmpeg'
                    elif log.parent.name.startswith('vp9-'):
                        run.wire_backend = 'libvpx'
                    for record in lines[i:]:
                        receipt = run.feed(record)
                    self.assertEqual(receipt['running_elf_sha256'], digest)
                    matched += 1
        self.assertEqual(matched, 34)

    def test_archived_decoder_id_matches_only_its_original_build(self):
        project = self.run_record.project
        config = project / 'sdkconfig'
        config.write_text(config.read_text().replace('H264_BENCH_KAWAKAMI', 'H264_BENCH_TAB5'))
        archived = Run(project, project / 'manifest.json', 'board', archived=True)
        archived.feed('H264BENCH,1,begin,clips=1,idf=v6.1.1')
        old_record = self.record.replace('kawakami-h264', 'tab5-h264')
        with self.assertRaisesRegex(ValueError, 'decoder differs'):
            self.run_record.feed(old_record)
        with self.assertRaisesRegex(ValueError, 'decoder differs'):
            archived.feed(self.record)
        archived.feed(old_record)
        self.assertEqual(archived.feed(self.summary)['rows'][0]['backend'], 'kawakami-h264')

    def test_raw_log_preserves_the_same_boot_on_success_and_failure(self):
        project = self.run_record.project
        for valid in (True, False):
            with self.subTest(valid=valid):
                log = project / f'{valid}.log'
                record = self.record if valid else self.record.replace('crc_mismatches=0', 'crc_mismatches=1')
                chunks = [b'boot \xff', b' diagnostics\r\n', f'H264BENCH,1,begin,clips=1,idf=v6.1.1,elf_sha256={self.run_record.elf}\r\n'.encode(),
                          record.encode() + b'\r\n']
                if valid:
                    chunks.append(self.summary.encode() + b'\r\n')
                serial = MagicMock()
                uart = serial.Serial.return_value.__enter__.return_value
                uart.read.side_effect = [bytes([b]) for b in b''.join(chunks)]
                args = ['board.py', str(project), str(project / 'manifest.json'), 'test-port', '--raw-log', str(log)]
                with patch.dict(sys.modules, serial=serial), patch.object(sys, 'argv', args), \
                        redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()) as output:
                    if valid:
                        board.main()
                        self.assertEqual(json.loads(output.getvalue())['rows'][0]['decoded'], '40')
                    else:
                        with self.assertRaisesRegex(ValueError, 'incorrect frame checks'):
                            board.main()
                    with self.assertRaises(FileExistsError):
                        board.main()
                self.assertEqual(log.read_bytes(), b''.join(chunks))

    def test_disconnect_keeps_diagnostic_and_replay_offset(self):
        project = self.run_record.project
        begin = f'H264BENCH,1,begin,clips=1,idf=v6.1.1,elf_sha256={self.run_record.elf}\n'.encode()
        accepted = begin + (self.record + '\n' + self.summary + '\n').encode()
        interrupted = begin[:-33] + b'I (1866) main_task: Returned from app_main()\n'
        for prefix in (b'', begin, interrupted):
            with self.subTest(prefix=prefix):
                log = project / f'reset-{len(prefix)}.log'
                previous = prefix + b'partial diagnostic'
                serial = MagicMock()
                serial.SerialException = OSError
                uart = serial.Serial.return_value.__enter__.return_value
                uart.is_open = False
                uart.open.side_effect = lambda: setattr(uart, 'is_open', True)
                uart.close.side_effect = lambda: setattr(uart, 'is_open', False)
                stream = [bytes([b]) for b in previous] + [OSError('disconnected')]
                uart.read.side_effect = stream + [bytes([b]) for b in accepted]
                args = ['board.py', str(project), str(project/'manifest.json'), 'test-port', '--raw-log', str(log)]
                with patch.dict(sys.modules, serial=serial), patch.object(sys, 'argv', args), \
                        patch.object(board.time, 'sleep'), redirect_stdout(io.StringIO()) as output, \
                        redirect_stderr(io.StringIO()):
                    if prefix:
                        with self.assertRaisesRegex(ValueError, 'lost during'):
                            board.main()
                        self.assertEqual(log.read_bytes(), previous)
                    else:
                        board.main()
                        self.assertEqual(uart.open.call_count, 2)
                        receipt = json.loads(output.getvalue())
                        self.assertEqual(log.read_bytes(), previous + accepted)
                        self.assertEqual(log.read_bytes()[receipt['raw_boot_offset']:], accepted)

    def test_native_receipt_requires_full_physical_canvas(self):
        self.run_record.require_native = True
        panel = ',panel_w=320,panel_h=480'
        for rectangle in ['', panel, panel + ',draw_x=0,draw_y=134,draw_w=320,draw_h=212',
                          panel + ',draw_x=1,draw_y=0,draw_w=320,draw_h=480',
                          ',panel_w=1,panel_h=1,draw_x=0,draw_y=0,draw_w=1,draw_h=1']:
            with self.subTest(rectangle=rectangle), self.assertRaises(ValueError):
                self.run_record.feed(self.record + rectangle)
        self.run_record.feed(self.record + panel + ',draw_x=0,draw_y=0,draw_w=320,draw_h=480')
        result = self.run_record.feed(self.summary)
        self.assertEqual(result['rows'][0]['native_shown_fps'], '10')

    def test_complete(self):
        self.assertIsNone(self.run_record.feed('boot diagnostics'))
        self.run_record.feed(self.record)
        result = self.run_record.feed(self.summary)
        self.assertEqual(result['kind'], 'board')
        self.assertEqual(result['rows'][0]['shown'], '2')

    def test_shown_pacing(self):
        with self.assertRaisesRegex(ValueError, 'invalid shown_pacing'):
            self.run_record.feed(self.record + ',shown_pacing=unpaced')
        self.run_record.feed(self.record + ',shown_pacing=source')
        self.assertEqual(self.run_record.feed(self.summary)['rows'][0]['shown_pacing'], 'source')

    def test_incomplete_and_duplicate(self):
        with self.assertRaises(ValueError):
            self.run_record.feed(self.summary)
        self.run_record.feed(self.record)
        with self.assertRaises(ValueError):
            self.run_record.feed(self.record)

    def test_short_consistent_runs(self):
        for passes in (3, 19):
            with self.subTest(passes=passes), self.assertRaisesRegex(ValueError, '20 timed passes'):
                self.run_record.feed(self.record.replace('passes=20,expected=40,decoded=40',
                                                          f'passes={passes},expected={2*passes},decoded={2*passes}'))

    def test_archived_short_sweep(self):
        project = self.run_record.project
        manifest = project / 'manifest.json'
        manifest.write_text(json.dumps(dict(clips=[
            dict(name='baseline_320x320_30', frames=60,
                 sha256='537a6ca1bba540e11f42fb2d12e07e7f86f258b77761f4cdae2fb6a7e149e72d'),
            dict(name='baseline_480x480_30', frames=60,
                 sha256='01ec8ec294ca7e852f7fe9f290fcbd7edf821dfdde04c51de784d8310556d08d'),
        ])))
        (project / 'sdkconfig').write_text('CONFIG_IDF_TARGET="esp32s31"\nCONFIG_H264_BENCH_PRESENTER=y\n')
        run = Run(project, manifest, 'board', archived=True)
        log = EVIDENCE / 's31/sweep/run-1-s31-esp151-asm-iram-panel30-e9e086f6a3.log'
        for line in log.read_text().splitlines():
            receipt = run.feed(line)
        self.assertEqual([r['passes'] for r in receipt['rows']], ['8', '8'])

    def test_archived_short_replay_checks(self):
        project = self.run_record.project
        run = Run(project, project / 'manifest.json', 'board', archived=True)
        run.feed('H264BENCH,1,begin,clips=1,idf=v6.1.1')
        short = self.record.replace('passes=20,expected=40,decoded=40', 'passes=1,expected=2,decoded=2')
        for invalid in [
            short.replace('passes=1,expected=2,decoded=2', 'passes=0,expected=0,decoded=0'),
            short.replace('decoded=2', 'decoded=1'),
            short.replace('crc_checked=2', 'crc_checked=1'),
            short.replace('crc_mismatches=0', 'crc_mismatches=1'),
        ]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                run.feed(invalid)
        run.feed(short)
        row = run.feed(self.summary)['rows'][0]
        self.assertEqual(row['passes'], '1')
        self.assertNotIn('shown_pacing', row)

    def test_bad_measurement(self):
        for original, replacement in [('shown=2', 'shown=1'), ('crc_mismatches=0', 'crc_mismatches=1'),
                                      ('decoded=40', 'decoded=39'), ('fps=12', 'fps=nan'),
                                      ('sha256=', 'sha256=0'), ('panel_status=ok', 'panel_status=failed')]:
            with self.subTest(original=original), self.assertRaises(ValueError):
                self.run_record.feed(self.record.replace(original, replacement))


if __name__ == '__main__':
    unittest.main()
