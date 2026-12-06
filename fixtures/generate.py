#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate board-specific Annex-B fixtures and a reference for visible I420 output."""

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.request import urlopen
import zlib


ROOT = Path(__file__).resolve().parents[1] / "out/fixtures"
PROFILES = {"baseline": "Constrained Baseline", "high": "High"}
BBB_URL = "https://archive.org/download/BigBuckBunny_124/Content/big_buck_bunny_720p_surround.mp4"
BBB_SHA = "46f62396c755e1ed0ab856a1521378d54196e125ef1a1643a199af087a15046b"
BBB_ATTRIBUTION = "Big Buck Bunny © 2008 Blender Foundation, www.bigbuckbunny.org, CC BY 3.0."
BBB_CREDIT = BBB_ATTRIBUTION + " Cropped/rescaled excerpt 02:00–02:20."


@dataclass(frozen=True)
class Workload:
    width: int
    height: int
    fps: int
    profile: str
    kbps: int
    stage: str
    scene: str = "testsrc2"

    @property
    def name(self):
        prefix = "" if self.scene == "testsrc2" else self.scene + "_"
        return f"{prefix}{self.profile}_{self.width}x{self.height}_{self.fps}"


def rows(w, h, fps, kbps, stage, profiles=PROFILES):
    return [Workload(w, h, fps, p, kbps, stage) for p in profiles]


COMMON = rows(320, 192, 15, 600, "common")
MATRIX = {
    "esp32s31": rows(320, 320, 15, 600, "first") + rows(480, 480, 20, 1000, "tuned") + COMMON,
    "esp32p4": rows(480, 320, 15, 800, "first") + rows(640, 480, 30, 1200, "tuned", ["baseline"])
               + rows(480, 320, 20, 800, "tuned", ["high"]) + rows(1280, 720, 15, 1200, "offline") + COMMON,
    "esp32s3": rows(232, 232, 24, 1000, "first", ["baseline"]) + rows(232, 232, 10, 600, "first", ["high"])
               + rows(232, 232, 30, 1000, "tuned", ["baseline"]) + COMMON,
    "esp32c5": rows(160, 96, 5, 96, "first") + rows(320, 192, 10, 400, "allocation_probe") + COMMON,
    "esp32c6": rows(96, 64, 5, 48, "first", ["baseline"]),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def film_source(cache):
    cache.mkdir(parents=True, exist_ok=True)
    movie = cache / "bbb.mp4"
    if movie.exists() and sha(movie.read_bytes()) == BBB_SHA:
        return movie
    with tempfile.NamedTemporaryFile(dir=cache) as tmp:
        with urlopen(BBB_URL, timeout=90) as response:
            shutil.copyfileobj(response, tmp)
        tmp.flush()
        if sha(Path(tmp.name).read_bytes()) != BBB_SHA:
            raise ValueError("film download differs from the pinned film source")
        # Publish only the verified file. link/replace also works with parallel generators.
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as dest:
            tmp.seek(0)
            shutil.copyfileobj(tmp, dest)
        os.replace(dest.name, movie)
    return movie


def film_provenance(credit):
    return dict(url=BBB_URL, source_sha256=BBB_SHA, credit=credit, license="https://creativecommons.org/licenses/by/3.0/")


def reference_crc(path, size, frames, full_range=False):
    # FFmpeg outputs densely packed visible Y, U and V, without stride or macroblock padding.
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-threads", "1", "-i", str(path),
               "-map", "0:v:0", "-pix_fmt", "yuvj420p" if full_range else "yuv420p", "-c:v", "rawvideo", "-threads", "1", "-f", "rawvideo", "-"]
    with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
        try:
            values = []
            for _ in range(frames):
                frame = proc.stdout.read(size)
                if len(frame) != size:
                    raise ValueError(f"{path.name}: short reference frame")
                values.append(zlib.crc32(frame))
            if proc.stdout.read(1) or proc.wait():
                raise ValueError(f"{path.name}: reference decode failed or produced extra pictures")
        finally:
            proc.stdout.close()
            if proc.poll() is None:
                proc.kill()
    return values


def inspect(path, row, frames):
    data = path.read_bytes()
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-f", "h264", "-show_packets", "-show_entries",
        "stream=profile,width,height,level,pix_fmt,has_b_frames,color_space,color_range:packet=pos,size,flags", "-of", "json", str(path)]))
    streams = probe.get("streams", [])
    if len(streams) != 1 or not probe.get("packets"):
        raise ValueError(f"{path.name}: no encoded pictures; check the source duration and --start")
    stream = streams[0]
    if stream.get("pix_fmt") == "yuvj420p" and stream.get("color_range") == "pc":
        stream["pix_fmt"] = "yuv420p"  # Identical planar layout.
    if tuple(stream.get(k) for k in ("profile", "width", "height", "pix_fmt", "has_b_frames")) != (
            PROFILES[row.profile], row.width, row.height, "yuv420p", 0):
        raise ValueError(f"{path.name}: unexpected stream parameters {stream}")
    matrix = stream.get("color_space", "unknown")
    offsets, spans, sets = [0], [], {"sps": set(), "pps": set()}
    for i, packet in enumerate(probe["packets"]):
        pos, size = int(packet["pos"]), int(packet["size"])
        if pos != offsets[-1] or size <= 0:
            raise ValueError(f"{path.name}: non-contiguous packet {i}")
        offsets.append(pos + size)
        au = data[pos:pos + size]
        prefixes = list(re.finditer(b"\x00\x00(?:\x00)?\x01", au))
        kinds = []
        for j, prefix in enumerate(prefixes):
            start = prefix.end()
            end = prefixes[j + 1].start() if j + 1 < len(prefixes) else len(au)
            nal = au[start:end]
            kind = nal[0] & 31
            kinds.append(kind)
            if kind in (7, 8):
                sets["sps" if kind == 7 else "pps"].add(nal.hex())
                spans.append((pos + start, len(nal), zlib.crc32(nal)))
        idr = i % row.fps == 0
        if (not kinds or kinds[-1] not in (1, 5) or sum(k in (1, 5) for k in kinds) != 1 or (5 in kinds) != idr
                or ("K" in packet["flags"]) != idr or (idr and not {7, 8}.issubset(kinds))):
            raise ValueError(f"{path.name}: invalid GOP, parameter sets or slice count at AU {i}")
    if len(offsets) != frames + 1 or offsets[-1] != len(data) or any(len(v) != 1 for v in sets.values()):
        raise ValueError(f"{path.name}: unexpected frame count or changing parameter sets")
    # Independently read the actual syntax produced by x264, including every slice header.
    trace = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info", "-i", str(path),
                            "-c:v", "copy", "-bsf:v", "trace_headers", "-f", "null", "-"],
                           check=True, stderr=subprocess.PIPE, text=True).stderr
    for field, expected in (("max_num_ref_frames", 1), ("entropy_coding_mode_flag", int(row.profile == "high")),
                            ("disable_deblocking_filter_idc", 0), ("transform_8x8_mode_flag", int(row.profile == "high"))):
        actual = {int(x) for x in re.findall(rf"\b{field}\s+[01]+ = (\d+)", trace)}
        if field == "transform_8x8_mode_flag" and row.profile == "baseline" and not actual:
            continue  # Absent means zero in Constrained Baseline.
        if actual != {expected}:
            raise ValueError(f"{path.name}: {field}={actual}, expected {expected}")
    encoder = re.search(rb"x264 - core [a-zA-Z0-9 .]+", data)
    if not encoder:
        raise ValueError(f"{path.name}: missing x264 build version")
    return {**asdict(row), "encoder": encoder.group().decode().strip(), "name": row.name, "sha256": sha(data), "frames": frames, "gop": row.fps,
            "color_space": matrix, "color_range": stream.get("color_range", "tv"),
            "level_idc": stream["level"], "actual_bps": round(len(data) * 8 * row.fps / frames),
            "sps": sets["sps"].pop(), "pps": sets["pps"].pop(), "parameter_spans": spans, "offsets": offsets,
            "i420_crc32": reference_crc(path, row.width * row.height * 3 // 2, frames, stream.get("color_range") == "pc")}


SCENES = ("ui", "pan", "action", "cuts")
SUITE_SIZES = {
    "esp32s3": ((160, 96), (232, 232), (320, 192)),
    "esp32s31": ((320, 192), (320, 320), (480, 480)),
    "esp32p4": ((320, 192), (480, 320), (640, 480), (1280, 720)),
    "esp32c5": ((160, 96), (320, 192)),
    "esp32c6": ((96, 64),),
}


def scene_filter(scene, w, h, fps):
    fmt = f"size={w}x{h}:rate={fps}"
    if scene == "ui":
        # Crisp stationary edges with a small moving indicator.
        dot = max(4, w // 16 // 2 * 2)
        return (f"color=c=0x20334a:{fmt},drawgrid=w=32:h=24:t=1:c=white@0.55[bg];"
                f"color=c=0xfdb848:size={dot}x{dot}:rate={fps}[dot];"
                f"[bg][dot]overlay=x='mod(t*{w//3},W-w)':y='H/2'")
    if scene == "pan":
        return (f"nullsrc={fmt},geq=lum='48+120*mod(floor((X+3*N)/7)+floor(Y/11),2)"
                "+35*sin((X+3*N)/5+Y/9)':cb='128+36*sin((X+3*N)/15)':cr='128+36*cos(Y/17)'")
    if scene == "action":
        return (f"testsrc2=size={w}x{h}:rate={3*fps},framestep=3,"
                "noise=alls=18:allf=t+u:all_seed=314159")
    if scene == "cuts":
        return (f"smptebars={fmt}[a];testsrc2={fmt}[b];"
                "[a][b]blend=all_expr='if(lt(mod(T+0.1,1),0.5),A,B)'")
    return f"testsrc2={fmt},noise=alls=5:allf=t+u:all_seed=314159"


def generate(directory, row, movie, seconds, qp, start=120, seekable=False):
    w, h, fps = row.width, row.height, row.fps
    if movie:
        filters = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
        # Local files can be raw Annex B without a seek index. Decode to the
        # excerpt start and rebase timestamps for both encode and source hash.
        seek = []
        if start and seekable:
            seek = ["-ss", str(start)]
        elif start:
            filters = f"trim=start={start},setpts=PTS-STARTPTS,{filters}"
        source = [*seek, "-i", str(movie), "-vf", filters]
    else:
        source = ["-f", "lavfi", "-i", scene_filter(row.scene, w, h, fps)]
    high = int(row.profile == "high")
    params = (f"keyint={fps}:min-keyint={fps}:scenecut=0:bframes=0:ref=1:slices=1:aud=1:repeat-headers=1:"
              f"threads=1:asm=0:open-gop=0:cabac={high}:8x8dct={high}:deblock=0,0:qpmin=18")
    rate = ["-qp", str(qp)] if qp is not None else [
        "-b:v", f"{row.kbps}k", "-maxrate", f"{row.kbps}k", "-bufsize", f"{2 * row.kbps}k"]
    path = directory / f"{row.name}.h264"
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-filter_threads", "1",
                    *source, "-frames:v", str(fps * seconds), "-an", "-c:v", "libx264", "-profile:v", row.profile,
                    "-pix_fmt", "yuv420p", "-preset", "medium", *rate, "-x264-params", params, "-f", "h264",
                    str(path)], check=True)
    result = inspect(path, row, fps * seconds)
    if row.stage == "suite" or movie:
        digest = subprocess.check_output([
            "ffmpeg", "-nostdin", "-loglevel", "error", "-filter_threads", "1", *source,
            "-frames:v", str(fps * seconds), "-map", "0:v:0", "-an", "-pix_fmt", "yuv420p",
            "-c:v", "rawvideo", "-threads", "1", "-f", "hash", "-hash", "sha256", "-"], text=True)
        result["source_frames_sha256"] = digest.strip().split("=", 1)[1].lower()
    return result


def index_bounds(name, has_params):
    params = f"sizeof({name}_params) / sizeof(*{name}_params)" if has_params else "0"
    return (f".data_end = {name}_end, .offset_count = sizeof({name}_offsets) / sizeof(*{name}_offsets), "
            f".crc_count = sizeof({name}_crc) / sizeof(*{name}_crc), .param_capacity = {params}")


def write_index(directory, clips, source, ffmpeg, qp, provenance=None, *, extension="h264"):
    lines, rows_c = ["/* Generated by fixtures/generate.py. */"], []
    for clip in clips:
        name = clip["name"]
        offsets = clip["offsets"]
        lines.append(f'extern const uint8_t {name}[] asm("_binary_{name}_{extension}_start");')
        lines.append(f'extern const uint8_t {name}_end[] asm("_binary_{name}_{extension}_end");')
        for key, suffix in (("offsets", "offsets"), ("i420_crc32", "crc")):
            values = ", ".join(str(v) + "u" for v in clip[key])
            lines.append(f"static const uint32_t {name}_{suffix}[] = {{{values}}};")
        spans = ", ".join(f"{{{pos}, {size}, {crc}u}}" for pos, size, crc in clip["parameter_spans"])
        lines.append(f"static const param_span_t {name}_params[] = {{{spans}}};")
        max_au = max(b - a for a, b in zip(offsets, offsets[1:]))
        rows_c.append(f'    {{"{name}", "{clip["sha256"]}", "{clip["scene"] if source == "suite" else source}", "{clip["stage"]}", '
                      f'{clip["width"]}, {clip["height"]}, {str(clip["profile"] != "baseline").lower()}, '
                      f'{clip["frames"]}, {max_au}, {clip["fps"]}, {clip["level_idc"]}, {clip["actual_bps"]}, '
                      f'{name}, {name}_offsets, {name}_crc, {name}_params, {len(clip["parameter_spans"])}, '
                      f'{str(clip.get("color_space") == "bt709").lower()}, {str(clip.get("color_range") == "pc").lower()}, '
                      f'{str(clip.get("color_space", "unknown") not in ("unknown", "bt709", "smpte170m", "bt470bg")).lower()}, '
                      f'{index_bounds(name, clip["parameter_spans"])} }},')
    index = ("\n".join([*lines, "static const clip_t clips[] = {", *rows_c, "};"]) + "\n").encode()
    (directory / "clips.inc").write_bytes(index)
    cmake = ["set(clip_names", *(f"    {c['name']}" for c in clips), ")", f"set(clip_index_sha256 {sha(index)})"]
    cmake.extend(f"set({c['name']}_sha256 {c['sha256']})" for c in clips)
    (directory / "clips.cmake").write_text("\n".join(cmake) + "\n")
    meta = {"source": source, "ffmpeg": ffmpeg, "qp": qp, "pixel_format": "yuv420p", "clips": clips}
    if provenance:
        meta.update(provenance)
    (directory / "manifest.json").write_text(json.dumps(meta, indent=2) + "\n")


def generate_suite(args, version):
    if not args.target or args.source != "testsrc2" or args.size or args.row or args.qp is not None or args.profile:
        raise ValueError("--suite requires --target; optional controls are --output, --seconds, --fps and --kbps")
    target = args.target
    sources = {}
    for item in args.scene_file:
        label, sep, value = item.partition("=")
        if not sep or not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", label) or label in sources:
            raise ValueError("--scene-file expects unique lowercase LABEL=FILE arguments")
        file = Path(value)
        if not file.is_file():
            raise ValueError(f"missing scene source {file}")
        sources[label] = file
    profiles = ["baseline"] if target == "esp32c6" else PROFILES
    if sources and not args.output:
        raise ValueError("choose --output for a local-file suite")
    root = args.output or ROOT / "suite" / target
    fps = args.fps or (5 if target in ("esp32c5", "esp32c6") else 15)
    for w, h in SUITE_SIZES[target]:
        # One flash image per size. Both profiles see the same source timeline and rate.
        dest = root / f"{w}x{h}"
        dest.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            stage = Path(tmp)
            clips = []
            for scene in sources or SCENES:
                for profile in profiles:
                    row = Workload(w, h, fps, profile, args.kbps or (96 if target == "esp32c6" else 600), "suite", scene)
                    clips.append(generate(stage, row, sources.get(scene), args.seconds, None, start=0))
            for scene in sources or SCENES:
                hashes = {c["source_frames_sha256"] for c in clips if c["scene"] == scene}
                if len(hashes) != 1:
                    raise ValueError(f"{scene}: profiles have different input frames")
            write_index(stage, clips, "suite", version, None,
                        {"input_files": {k: file_sha(v) for k, v in sources.items()}} if sources else None)
            for file in sorted(stage.iterdir(), key=lambda f: f.name == "clips.cmake"):
                file.replace(dest / file.name)
        print(f"{target} {w}x{h}: {len(clips)} verified clips in {dest}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scene-file", action="append", default=[], metavar="LABEL=FILE",
                        help="replace synthetic suite with local sources, one entry per content type")
    parser.add_argument("--input", type=Path, help="optional local video for a held-out scene")
    parser.add_argument("--label", help="short lowercase content label for --input")
    parser.add_argument("--start", type=float, default=0, help="start seconds for --input")
    parser.add_argument("--suite", action="store_true", help="generate matched UI, pan, action and cut clips per resolution")
    parser.add_argument("--target", choices=MATRIX, help="default: generate each target's synthetic matrix")
    parser.add_argument("--row", help="one matrix row, e.g. high_480x320_15")
    parser.add_argument("--source", choices=("testsrc2", "bbb"), default="testsrc2")
    parser.add_argument("--output", type=Path, help="output directory (one target, or one subdir per target)")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--size", action="append", help="custom WIDTHxHEIGHT, repeatable")
    parser.add_argument("--profile", action="append", choices=PROFILES)
    parser.add_argument("--fps", type=int, help="custom row frame rate")
    parser.add_argument("--gop", type=int, help="must match custom fps")
    parser.add_argument("--seconds", type=int, default=2, help="synthetic duration")
    rate = parser.add_mutually_exclusive_group()
    rate.add_argument("--qp", type=int)
    rate.add_argument("--kbps", type=int, help="custom row target and maximum bitrate")
    args = parser.parse_args()
    if args.list:
        for chip in ([args.target] if args.target else MATRIX):
            print(chip, *(r.name for r in MATRIX[chip]))
        return
    if args.scene_file and not args.suite:
        parser.error("--scene-file requires --suite")
    if args.input:
        if (args.suite or args.source != "testsrc2" or not args.output or not args.label
                or not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", args.label)
                or not args.start >= 0 or (not args.size and not args.row)):
            parser.error("--input requires --output, --label and --size or --target/--row")
    elif args.label or args.start:
        parser.error("--start and --label require --input")
    if args.source == "bbb" and (not args.target or not args.row):
        parser.error("select --target and --row for each 20-second film image")
    if args.seconds < 1 or (args.fps is not None and args.fps < 1) or (args.gop is not None and args.gop != (args.fps or 30)):
        parser.error("duration and fps must be positive and GOP must equal fps")
    if (args.qp is not None and not 18 <= args.qp <= 51) or (args.kbps is not None and args.kbps < 1):
        parser.error("use QP 18–51 (deblocking enabled) or a positive bitrate")
    version = subprocess.check_output(["ffmpeg", "-version"], text=True).splitlines()[0]
    if args.suite:
        try:
            generate_suite(args, version)
        except ValueError as error:
            parser.error(str(error))
        return
    if args.fps is None:
        args.fps = 30
    if args.size and args.row:
        parser.error("select a matrix row or custom dimensions")
    if not args.size and (args.kbps is not None or args.qp is not None or args.profile):
        parser.error("rate and profile overrides require custom --size")
    selected = {}
    for target in ([args.target] if args.target else (["custom"] if args.size else MATRIX)):
        workloads = MATRIX.get(target, ())
        if args.size:
            workloads = []
            for value in dict.fromkeys(args.size):
                if not re.fullmatch(r"[1-9]\d*x[1-9]\d*", value):
                    parser.error("use WIDTHxHEIGHT")
                w, h = map(int, value.split("x"))
                if w % 2 or h % 2:
                    parser.error("4:2:0 needs even dimensions")
                workloads += rows(w, h, args.fps, args.kbps or 600, "custom", dict.fromkeys(args.profile or PROFILES))
        if args.row:
            workloads = [r for r in workloads if r.name == args.row]
        if not workloads:
            parser.error(f"no matching row for {target}, see --list")
        selected[target] = workloads

    movie = args.input
    seconds = args.seconds
    provenance = None
    if args.source == "bbb":
        movie = film_source(ROOT / "downloads")
        seconds = 20
        provenance = film_provenance(BBB_CREDIT)
    elif args.input:
        provenance = {"source_sha256": file_sha(args.input), "start_seconds": args.start}
    cache_root = args.output or ROOT
    cache_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache_root) as tmp:
        stage, generated = Path(tmp), {}
        for target, workloads in selected.items():
            dest = args.output or ROOT / args.source / target
            if args.output and len(selected) > 1:
                dest /= target
            if args.row and not args.output:
                dest /= args.row
            dest.mkdir(parents=True, exist_ok=True)
            clips = []
            for row in workloads:
                if row not in generated:
                    generated[row] = generate(stage, row, movie, seconds, args.qp, args.start if args.input else 120,
                                              seekable=args.source == "bbb")
                clips.append(generated[row])
            write_index(stage, clips, args.label or args.source, version, args.qp, provenance)
            for name in [*(c["name"] + ".h264" for c in clips), "manifest.json", "clips.inc", "clips.cmake"]:
                with tempfile.NamedTemporaryFile(dir=dest, delete=False) as out:
                    with (stage / name).open("rb") as src:
                        shutil.copyfileobj(src, out)
                os.replace(out.name, dest / name)
            print(f"{target}: {len(clips)} verified clips in {dest}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from None
