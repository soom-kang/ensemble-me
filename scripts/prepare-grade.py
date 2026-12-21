"""Prepare one silent, full-length Blue Jazz source for a new cut attempt."""

import argparse
from contextlib import contextmanager
from fractions import Fraction
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from style.presets.blue_jazz import BlueJazz, validate


def streams(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", path,
    ])
    return json.loads(raw)["streams"]


@contextmanager
def process(command, **pipes):
    with subprocess.Popen(command, **pipes) as child:
        try:
            yield child
            if child.wait():
                raise subprocess.CalledProcessError(child.returncode, command)
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


def clock(path, video):
    rate = Fraction(video["avg_frame_rate"])
    tick = Fraction(video["time_base"])
    if rate <= 0 or tick <= 0 or tick * rate > 1:
        raise ValueError("Unsupported frame clock")
    command = [
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_frames",
        "-show_entries", "frame=best_effort_timestamp", "-of", "default", path,
    ]
    first = previous = None
    count = 0
    with process(command, stdout=subprocess.PIPE, text=True) as probe:
        for line in probe.stdout:
            line = line.strip()
            if line == "[FRAME]":
                pts = None
            elif line.startswith("best_effort_timestamp="):
                pts = int(line.split("=", 1)[1])
            elif line == "[/FRAME]":
                if pts is None or (previous is not None and pts <= previous):
                    raise ValueError(f"Missing or nonmonotonic PTS at frame {count}")
                if first is None:
                    first = pts
                if abs((pts - first) * tick - count / rate) > tick:
                    raise ValueError(f"Variable or uncertain cadence at frame {count}")
                previous = pts
                count += 1
    if first is None:
        raise ValueError("No timed frames")
    return rate, count, first * tick


def transcode(source, dest, video, rate, grade):
    w, h = video["width"], video["height"]
    size = w * h * 3 // 2
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    decode = ffmpeg + [
        "-noautorotate", "-i", source, "-map", "0:v:0", "-fps_mode", "passthrough",
        "-pix_fmt", "yuv420p", "-f", "rawvideo", "-",
    ]
    encode = ffmpeg + [
        "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
        "-framerate", str(rate), "-i", "-", "-an", "-c:v", "libx264",
        "-crf", "16", "-maxrate", "80M", "-bufsize", "160M", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709", "-color_trc", "bt709",
        "-color_primaries", "bt709", dest,
    ]
    count = 0
    with process(decode, stdout=subprocess.PIPE) as decoder:
        with process(encode, stdin=subprocess.PIPE) as encoder:
            while frame := decoder.stdout.read(size):
                if len(frame) != size:
                    raise ValueError("Truncated YUV frame")
                encoder.stdin.write(grade.apply(frame, w, h))
                count += 1
            encoder.stdin.close()
    return count


def project_path(path, directory):
    # Accept aliases above the project, never resolve through linked Run folders.
    path = path.absolute()
    for parent in path.parents:
        if parent.name == directory and parent.parent.resolve(strict=True) == ROOT:
            return ROOT / path.relative_to(parent.parent)
    raise ValueError(f"Expected a project path under {directory}/")


def prepare(source, output, strength):
    source = project_path(source, "input")
    output = project_path(output, "work")
    if (source.parent != ROOT / "input" or source.resolve(strict=True) != source
            or not re.fullmatch(r"[0-9]+\.[Mm][Pp]4", source.name) or not source.is_file()):
        raise ValueError("Select an original numbered MP4 in input/")
    relative = output.relative_to(ROOT / "work/ensemble-flow")
    if (not re.fullmatch(r"[\w-]+/cut/v0[1-3]/attempts/a(?!0+/)[0-9]{2,}/media/[^/]+",
                         relative.as_posix()) or output.name != source.name
            or output.parent.resolve(strict=True) != output.parent or os.path.lexists(output)):
        raise ValueError("Use a fresh matching filename in the attempt media directory")
    run = ROOT / "work/ensemble-flow" / relative.parts[0]
    cut = run / "cut" / relative.parts[2]
    if os.path.lexists(cut / "selected-attempt.txt"):
        raise ValueError("Locked cut. Use the next revision for changes.")
    if (run / "run.json").is_symlink() or not (run / "run.json").is_file():
        raise ValueError("Missing Run")
    grade = BlueJazz(strength)
    info = streams(source)
    video = next((s for s in info if s["codec_type"] == "video"), None)
    audio = next((s for s in info if s["codec_type"] == "audio"), None)
    if not video or not audio or "start_pts" not in audio:
        raise ValueError("Missing video or timed original audio")
    validate(video)
    if (float(video.get("tags", {}).get("rotate", 0)) != 0
            or any(side.get("rotation", 0) for side in video.get("side_data_list", []))):
        raise ValueError("Rotated sources require a separate framing decision")
    rate, frames, start = clock(source, video)
    delta = start - int(audio["start_pts"]) * Fraction(audio["time_base"])
    print(f"{source.name} strength={strength} fps={rate} frames={frames} "
          f"videoStartSec={start} videoMinusAudioSec={delta}", flush=True)
    estimate = int(frames / rate * 12_000_000)
    if shutil.disk_usage(output.parent).free < estimate:
        raise ValueError(f"Reserve at least {estimate} bytes at {output.parent}")
    with tempfile.TemporaryDirectory(dir=output.parent.parent) as temp:
        partial = Path(temp) / "grade.mp4"
        count = transcode(source, partial, video, rate, grade)
        result = streams(partial)[0]
        validate(result)
        if (count != frames or clock(partial, result) != (rate, frames, 0)
                or any(result[k] != video[k] for k in ("width", "height"))):
            raise ValueError("Output geometry or timing mismatch")
        os.link(partial, output)
    print(f"Prepared {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--strength", type=float, required=True)
    args = parser.parse_args()
    try:
        prepare(args.source, args.output, args.strength)
    except (OSError, ValueError, KeyError, ArithmeticError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Grade stopped: {exc}\n")
