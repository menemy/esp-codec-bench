# SPDX-License-Identifier: Apache-2.0
"""Build a benchmark fixture directory for the FFmpeg backend from IVF, Annex-B or legacy video containers.

Each clip is written as one file of concatenated packets (IVF payloads without their
frame headers, or Annex-B access units) plus the same clips.inc / clips.cmake / manifest.json
index that fixtures/generate.py writes. The frame CRCs come from an independent decode with
the ffmpeg command line.

  python3 fixtures/packet_index.py OUT_DIR [--provenance FILE.json] NAME=KIND:PATH:FPS:STAGE ...

KIND is vp9 (IVF), h264 (Annex-B) or old (a container with one selected legacy video stream).
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import zlib

if __package__:
    from .generate import index_bounds
else:
    from generate import index_bounds


def sha(data):
    return hashlib.sha256(data).hexdigest()


def ivf_packets(data):
    if len(data) < 32 or data[:4] != b"DKIF" or data[8:12] != b"VP90":
        raise ValueError("not a VP9 IVF file")
    header_len, = struct.unpack_from("<H", data, 6)
    width, height = struct.unpack_from("<HH", data, 12)
    den, num = struct.unpack_from("<II", data, 16)
    if not (32 <= header_len <= len(data)) or not (num and den and width and height):
        raise ValueError("invalid IVF header")
    pos, packets = header_len, []
    while pos < len(data):
        if len(data) - pos < 12:
            raise ValueError("truncated IVF packet header")
        size, = struct.unpack_from("<I", data, pos)
        packets.append(data[pos + 12:pos + 12 + size])
        pos += 12 + size
    if pos != len(data) or not packets or not all(packets):
        raise ValueError("truncated IVF file")
    return width, height, den / num, packets


def annexb_packets(path):
    """Access units as split by FFmpeg's H.264 parser: (pos, size) from ffprobe."""
    out = subprocess.check_output(["ffprobe", "-v", "error", "-f", "h264", "-select_streams", "v:0",
                                   "-show_entries", "packet=pos,size", "-of", "json", str(path)], text=True)
    spans = [(int(p["pos"]), int(p["size"])) for p in json.loads(out)["packets"]]
    return spans


def nal_units(data):
    """Yield (payload offset, length) of every NAL unit after its start code."""
    starts = [m.end() for m in re.finditer(rb"\x00\x00\x01", data)]
    for i, begin in enumerate(starts):
        end = starts[i + 1] - 3 if i + 1 < len(starts) else len(data)
        while end > begin and data[end - 1] == 0:
            end -= 1
        yield begin, end - begin


def container_packets(path):
    # Packet.pos addresses container chunks or pages in some formats. Use the
    # demuxer to copy the payloads, and ffprobe for the sizes and codec headers.
    fields = "stream=codec_name,codec_tag,width,height,pix_fmt,extradata,extradata_size:packet=size"
    probe = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_data",
             "-show_entries", fields, "-of", "json", str(path)]
    index = json.loads(subprocess.check_output(probe))
    stream, = index["streams"]
    extra = bytearray()
    for line in stream.get("extradata", "").splitlines():
        if line:
            hex_column = line.split(": ", 1)[1].split("  ", 1)[0]
            extra.extend(bytes.fromhex(hex_column))
    if len(extra) != stream.get("extradata_size", 0):
        raise ValueError(f"{path}: invalid codec extradata")
    payload = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path),
                                       "-map", "0:v:0", "-c", "copy", "-f", "data", "-"])
    sizes = [int(p["size"]) for p in index["packets"]]
    if not sizes or min(sizes) <= 0 or sum(sizes) != len(payload):
        raise ValueError(f"{path}: invalid packet sizes or empty packets")
    return stream, extra, payload, sizes


def reference_crcs(path, fmt, width, height, pixel_format="yuv420p", scalar=False):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-threads", "1"]
    if scalar:
        cmd += ["-cpuflags", "0"]
    if fmt:
        cmd += ["-f", fmt]
    cmd += ["-i", str(path), "-map", "0:v:0", "-an", "-fps_mode", "passthrough", "-pix_fmt", pixel_format,
            "-f", "rawvideo", "-"]
    frame = width * height + 2 * ((width + 1) // 2) * ((height + 1) // 2)
    if width < 1 or height < 1:
        raise ValueError("invalid frame dimensions")
    crcs = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            while data := proc.stdout.read(frame):
                if len(data) != frame:
                    raise ValueError(f"{path}: truncated decoded frame")
                crcs.append(zlib.crc32(data))
        finally:
            proc.stdout.close()
        if proc.wait():
            raise ValueError(f"{path}: reference decode failed")
    return crcs


def probe_size(path, fmt):
    cmd = ["ffprobe", "-v", "error"]
    if fmt:
        cmd += ["-f", fmt]
    cmd += ["-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(path)]
    stream = json.loads(subprocess.check_output(cmd, text=True))["streams"][0]
    return stream["width"], stream["height"]


def build_clip(out, name, kind, path, fps, stage):
    raw = path.read_bytes()
    clip = {"name": name, "stage": stage, "scene": None, "kbps": None, "source_file_sha256": sha(raw)}
    spans = []
    pixel_format = "yuv420p"
    if kind == "old":
        stream, extra, payload, sizes = container_packets(path)
        width, height = stream["width"], stream["height"]
        pixel_format = stream["pix_fmt"]
        if pixel_format not in ("yuv420p", "yuvj420p"):
            raise ValueError(f"{path}: unsupported pixel format {pixel_format}")
        codec = stream["codec_name"]
        clip.update(ext="pkt", codec=codec, profile=codec, extradata=extra.hex(),
                    codec_tag=int(stream["codec_tag"], 16), pixel_format=pixel_format, level_idc=0)
        fmt = None
    elif kind == "vp9":
        width, height, ivf_fps, packets = ivf_packets(raw)
        cmd = ["ffprobe", "-v", "error", "-f", "ivf", "-select_streams", "v:0",
               "-show_frames", "-show_entries", "frame=width,height", "-of", "csv=p=0", str(path)]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as probe:
            with probe.stdout:
                for dims in probe.stdout:
                    if dims.strip() != f"{width},{height}":
                        raise ValueError(f"{path}: decoded frame differs from IVF header geometry")
            if probe.wait():
                raise ValueError(f"{path}: unable to verify IVF frame geometry")
        if not fps:
            fps = ivf_fps
        payload = b"".join(packets)
        sizes = [len(p) for p in packets]
        clip.update(ext="vp9", codec="vp9", profile="vp9", level_idc=0, encoder="unrecorded")
        fmt = "ivf"
    elif kind == "h264":
        width, height = probe_size(path, "h264")
        payload = raw
        sizes = [size for _, size in annexb_packets(path)]
        if sum(sizes) != len(raw):
            raise ValueError(f"{name}: AU sizes cover {sum(sizes)} of {len(raw)} bytes")
        sps = [(b, n) for b, n in nal_units(raw) if raw[b] & 0x1F == 7]
        pps = [(b, n) for b, n in nal_units(raw) if raw[b] & 0x1F == 8]
        if not sps or not pps:
            raise ValueError(f"{name}: no SPS/PPS")
        profile_idc, level_idc = raw[sps[0][0] + 1], raw[sps[0][0] + 3]
        names = {66: "baseline", 77: "main", 100: "high"}
        if profile_idc not in names:
            raise ValueError(f"{name}: profile_idc {profile_idc}")
        spans = sorted(sps + pps)
        clip.update(ext="h264", codec="h264", profile=names[profile_idc], level_idc=level_idc, encoder="unrecorded",
                    sps=raw[sps[0][0]:sps[0][0] + sps[0][1]].hex(), pps=raw[pps[0][0]:pps[0][0] + pps[0][1]].hex())
        fmt = "h264"
    else:
        raise ValueError(f"unknown kind {kind}")
    offsets = [0]
    for size in sizes:
        offsets.append(offsets[-1] + size)
    crcs = reference_crcs(path, fmt, width, height, pixel_format, scalar=(kind == "old"))
    if len(crcs) != len(sizes):
        raise ValueError(f"{name}: {len(sizes)} packets but {len(crcs)} decoded frames")
    (out / f"{name}.{clip['ext']}").write_bytes(payload)
    clip.update(width=width, height=height, fps=round(fps), frames=len(sizes),
                actual_bps=round(len(payload) * 8 * fps / len(sizes)), sha256=sha(payload),
                gop=None, offsets=offsets, i420_crc32=crcs,
                parameter_spans=[[b, n, zlib.crc32(payload[b:b + n])] for b, n in spans])
    return clip


def c_string(value):
    # Octal byte escapes work for UTF-8 and control characters in C source.
    data = str(value).encode("utf-8")
    return '"' + ''.join(chr(b) if 32 <= b < 127 and b not in (34, 63, 92)
                         else f'\\{b:03o}' for b in data) + '"'


def write_index(out, clips, provenance):
    lines, rows = ["/* Generated by fixtures/packet_index.py. */"], []
    for c in clips:
        n, ext = c["name"], c["ext"]
        lines.append(f'extern const uint8_t {n}[] asm("_binary_{n}_{ext}_start");')
        lines.append(f'extern const uint8_t {n}_end[] asm("_binary_{n}_{ext}_end");')
        for key, suffix in (("offsets", "offsets"), ("i420_crc32", "crc")):
            lines.append(f"static const uint32_t {n}_{suffix}[] = {{{', '.join(str(v) + 'u' for v in c[key])}}};")
        params, count = "NULL", 0
        if c["parameter_spans"]:
            body = ", ".join(f"{{{a}, {b}, {d}u}}" for a, b, d in c["parameter_spans"])
            lines.append(f"static const param_span_t {n}_params[] = {{{body}}};")
            params, count = f"{n}_params", len(c["parameter_spans"])
        max_au = max(b - a for a, b in zip(c["offsets"], c["offsets"][1:]))
        high = str(c["profile"] not in ("baseline", "vp9")).lower()
        codec_fields = ""
        if "extradata" in c:
            extra = bytes.fromhex(c["extradata"])
            symbol = "NULL"
            if extra:
                symbol = n + "_extra"
                lines.append(f"static const uint8_t {symbol}[] = {{{', '.join(map(str, extra))}}};")
            codec_fields = f', "{c["codec"]}", {symbol}, {len(extra)}, {c["codec_tag"]}u'
        rows.append(f'    {{"{n}", "{c["sha256"]}", {c_string(provenance.get("source", "external"))}, {c_string(c["stage"])}, '
                    f'{c["width"]}, {c["height"]}, {high}, {c["frames"]}, {max_au}, {c["fps"]}, {c["level_idc"]}, '
                    f'{c["actual_bps"]}, {n}, {n}_offsets, {n}_crc, {params}, {count}, "{c["profile"]}"{codec_fields}, '
                    f'{index_bounds(n, count)} }},')
    index = ("\n".join([*lines, "static const clip_t clips[] = {", *rows, "};"]) + "\n").encode()
    (out / "clips.inc").write_bytes(index)
    cmake = ["set(clip_names", *(f"    {c['name']}" for c in clips), ")", f"set(clip_index_sha256 {sha(index)})"]
    for c in clips:
        cmake.append(f"set({c['name']}_sha256 {c['sha256']})")
        cmake.append(f"set({c['name']}_ext {c['ext']})")
    (out / "clips.cmake").write_text("\n".join(cmake) + "\n")
    meta = {"source": provenance.get("source", "external"), "pixel_format": "yuv420p", "clips": clips}
    meta.update({k: v for k, v in provenance.items() if k != "source"})
    (out / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path)
    parser.add_argument("--provenance", type=Path)
    parser.add_argument("specs", nargs="+")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    provenance = json.loads(args.provenance.read_text()) if args.provenance else {}
    clips = []
    for spec in args.specs:
        name, rest = spec.split("=", 1)
        kind, path, fps, stage = rest.split(":")
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            sys.exit(f"bad clip name {name}")
        clips.append(build_clip(args.out, name, kind, Path(path), float(fps), stage))
        print(f"{name}: {clips[-1]['frames']} frames, {clips[-1]['actual_bps']} bps", flush=True)
    write_index(args.out, clips, provenance)


if __name__ == "__main__":
    main()
