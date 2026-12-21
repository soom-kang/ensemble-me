"""Silent lossless CFR preview for even-sized BT.709 limited yuv420p clips.

.venv/bin/python style/presets/blue_jazz.py input/01.MP4 blue.mp4 --start 10 --duration 1
For mixed rates call validate(stream) and BlueJazz.apply before graphics,
retaining timestamps and audio in the calling pipeline.
"""
import argparse
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

import numpy as np


def validate(stream):
    required = dict(pix_fmt="yuv420p", color_range="tv", color_space="bt709",
                    color_transfer="bt709", color_primaries="bt709")
    for key, expected in required.items():
        if stream.get(key) != expected:
            raise ValueError(f"{key}={stream.get(key)!r}, expected {expected}")
    for key in ("width", "height"):
        if stream.get(key, 0) <= 0 or stream[key] % 2:
            raise ValueError(f"{key} must be positive and even")


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class BlueJazz:
    """Emulsion base color only. Blend in sample space after reference rounding."""

    def __init__(self, strength=1.0):
        if not 0 <= strength <= 1:
            raise ValueError("strength must be in [0, 1]")
        self.strength = strength
        if strength == 0:
            return

        def blend(source, target):
            return np.floor(source + strength * (target - source) + .5).astype(np.uint8)

        y = np.arange(256, dtype=float)
        t = np.clip((y - 16) / 219, 0, 1)
        lum = (25 + 195 * t**1.23 - 9 * np.sin(t * 6.283) * np.sin(t * 3.14159)
               + 5 * smooth((t - .72) / .28))
        self.lum = blend(y, np.floor(lum + .5))

        def chroma(source, delta):
            rounded = np.copysign(np.floor(np.abs(delta) + .5), delta)
            return blend(source, np.clip(128 + rounded, 16, 240))

        u, v = y[:, None], y[None, :]
        sky_weight = smooth((u - 122) / 15)
        warm_weight = smooth((v - 131) / 16) * smooth((132 - u) / 17)
        self.uv = np.empty((2, 64, 256, 256), dtype=np.uint8)
        for j in range(64):
            t = (4 * j + 1.5 - 16) / 219
            warmth = warm_weight * smooth((t - .08) / .24)
            sky = sky_weight * (1 - warmth)
            light = smooth((t - .46) / .44)
            cool = (1 - .97 * warmth) * (1 - light * .94)
            blue = (16 + 8 * math.sin(3.14159 * np.clip(t * 1.6, 0, 1))) * cool
            sat = .86 + .22 * warmth + .10 * sky
            self.uv[0, j] = chroma(u, (u - 128) * sat + blue - 8 * light - 3 * warmth)
            self.uv[1, j] = chroma(v, (v - 128) * sat - (12 + 4 * sky) * cool + 6 * light + 3 * warmth)

    def apply(self, frame: bytes, width: int, height: int) -> bytes:
        size = width * height
        if min(width, height) <= 0 or width % 2 or height % 2 or len(frame) != size * 3 // 2:
            raise ValueError("invalid packed yuv420p frame")
        if self.strength == 0:
            return frame
        samples = np.frombuffer(frame, dtype=np.uint8)
        y = samples[:size].reshape(height, width)
        u, v = samples[size:].reshape(2, height // 2, width // 2)
        # Each chroma pair uses the original 2x2 luma sum in 16-level bins.
        rows = y[::2].astype(np.uint16) + y[1::2]
        j = (rows[:, ::2] + rows[:, 1::2]) >> 4
        return self.lum[y].tobytes() + self.uv[:, j, u, v].tobytes()


def preview(args):
    if not math.isfinite(args.start) or args.start < 0 or not math.isfinite(args.duration) or args.duration <= 0:
        raise ValueError("start must be nonnegative and duration positive in seconds")
    if args.output.suffix.lower() != ".mp4" or args.output.exists():
        raise ValueError("choose a new .mp4 output path")
    source = args.source.resolve(strict=True)
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                     "-show_streams", "-of", "json", source])
    streams = json.loads(probe)["streams"]
    if not streams:
        raise ValueError("no video stream")
    stream = streams[0]
    validate(stream)
    rate = Fraction(stream["avg_frame_rate"])
    if rate <= 0 or rate != Fraction(stream["r_frame_rate"]):
        raise ValueError("preview requires matching positive average and nominal rates")
    grade = BlueJazz(args.strength)
    w, h = stream["width"], stream["height"]
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    decode = ffmpeg + ["-ss", str(args.start), "-noautorotate", "-i", source,
                       "-t", str(args.duration), "-map", "0:v:0", "-fps_mode", "passthrough",
                       "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"]
    with tempfile.TemporaryDirectory(dir=args.output.parent) as directory:
        temp = Path(directory) / "preview.mp4"
        encode = ffmpeg + ["-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}",
                           "-color_range", "tv", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                           "-framerate", str(rate), "-i", "-", "-c:v", "libx264",
                           "-preset", "ultrafast", "-qp", "0", "-color_range", "tv",
                           "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", temp]
        frames = 0
        with subprocess.Popen(decode, stdout=subprocess.PIPE) as reader, \
                subprocess.Popen(encode, stdin=subprocess.PIPE) as writer:
            while frame := reader.stdout.read(w * h * 3 // 2):
                writer.stdin.write(grade.apply(frame, w, h))
                frames += 1
        if reader.returncode or writer.returncode or not frames:
            raise ValueError(f"preview failed: decode={reader.returncode}, encode={writer.returncode}, frames={frames}")
        os.link(temp, args.output)
        print(f"{args.output}: {frames} frames at {rate} fps, strength={args.strength}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=float, default=0)
    parser.add_argument("--duration", type=float, default=1)
    parser.add_argument("--strength", type=float, default=1)
    try:
        preview(parser.parse_args())
    except (ValueError, ZeroDivisionError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
