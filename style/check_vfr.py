"""Run .venv/bin/python style/check_vfr.py to exercise a synthetic three-second cut."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

RATES = (24, 30, 60)
CLOCK = 120
HZ = 48000
FFMPEG = ["ffmpeg", "-v", "error", "-nostdin"]


def render(path: Path, delay_ms: int) -> None:
    # A white flash and a PCM pulse coincide at each second on the source clock.
    # Select existing frames without changing their timestamps.
    subprocess.run([
        *FFMPEG,
        "-f", "lavfi", "-i",
        "color=black:s=64x64:r=120:d=3,drawbox=color=white:t=fill:enable='eq(mod(n,120),0)'",
        "-f", "lavfi", "-i", "aevalsrc='0.5*lt(mod(n,48000),480)':s=48000:d=3",
        "-vf", "select='eq(mod(n,if(lt(n,120),5,if(lt(n,240),4,2))),0)'",
        "-af", f"adelay={delay_ms},atrim=duration=3",
        "-c:v", "libx264", "-bf", "0", "-fps_mode", "passthrough",
        "-enc_time_base", "1:120", "-video_track_timescale", "120",
        "-bsf:v", "setts=duration='if(lt(PTS,120),5,if(lt(PTS,240),4,2))'",
        "-c:a", "pcm_s16le", str(path),
    ], check=True)


class SyncError(ValueError):
    pass


def check(path: Path) -> None:
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-of", "json", "-show_entries",
        "stream=codec_type,time_base,start_pts,duration_ts:frame=media_type,pts", str(path),
    ]))
    for stream in probe["streams"]:
        scale = CLOCK if stream["codec_type"] == "video" else HZ
        if (stream["time_base"], stream["start_pts"], stream["duration_ts"]) != (
            f"1/{scale}", 0, 3 * scale
        ):
            raise ValueError(f"Unexpected stream clock or duration: {stream}")

    pts = [f["pts"] for f in probe["frames"] if f["media_type"] == "video"]
    expected = [s * CLOCK + i * (CLOCK // rate)
                for s, rate in enumerate(RATES) for i in range(rate)]
    if pts != expected:
        raise ValueError(f"Unexpected presentation timestamps (1/120 s): {pts}")

    # Decode the markers too. Equal stream lengths can hide a shifted soundtrack.
    pixels = subprocess.check_output([
        *FFMPEG, "-i", str(path), "-vf", "scale=1:1", "-fps_mode", "passthrough",
        "-pix_fmt", "gray", "-f", "rawvideo", "-",
    ])
    flashes = [t for t, p in zip(pts, pixels, strict=True) if p > 128]
    pcm = subprocess.check_output([*FFMPEG, "-i", str(path), "-f", "s16le", "-"])
    samples = memoryview(pcm).cast("h")
    pulses = [i for i, x in enumerate(samples) if x and (i == 0 or not samples[i - 1])]
    if flashes != [0, CLOCK, 2 * CLOCK] or len(pulses) != len(flashes):
        raise ValueError(f"Unexpected markers: {flashes=}, {pulses=}")
    for tick, sample, rate in zip(flashes, pulses, RATES, strict=True):
        error = sample - tick * (HZ // CLOCK)
        if abs(error) > HZ // rate:
            raise SyncError(f"At {tick / CLOCK:g}s: {error / HZ * 1000:+g} ms exceeds one {rate} fps frame")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        good = Path(folder) / "mixed.mov"
        render(good, 0)
        check(good)
        print("PASS: 114 frames at 24/30/60 fps, 3 s, three synchronized markers")
        bad = Path(folder) / "delayed.mov"
        render(bad, 25)  # Within tolerance at 24 and 30 fps only.
        try:
            check(bad)
        except SyncError as exc:
            print(f"Expected rejection: {exc}")
        else:
            raise RuntimeError("A late 60 fps marker went undetected")
