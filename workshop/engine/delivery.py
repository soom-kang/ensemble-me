"""Ensemble audio 1의 전편 PCM, AAC 인코딩과 재생 구간 대조."""
import hashlib
import math
import struct
import subprocess as sp
from pathlib import Path

import numpy as np
import soundfile as sf

from . import audio_io, sound
from .song import FFMPEG, probe


# MP4의 기본 movie timescale(1000)은 마지막 유효 샘플을 반올림한다.
TIMING = ["-movie_timescale", "48000", "-use_editlist", "1"]
COPY = ["-c:a", "copy", *TIMING]


def encoder(mode):
    if mode not in ("original", "balanced", "control", "studio"):
        raise SystemExit("AAC를 인코딩할 음향 모드가 없다")
    return ["-c:a", "aac", "-profile:a", "aac_low", "-b:a", "320k" if mode == "original" else "384k",
            "-ar", "48000", "-ac", "2", *TIMING]


def _boxes(f, start, end, name):
    """mdat를 읽지 않고 지정한 MP4 box의 본문 범위만 찾는다."""
    while start < end:
        f.seek(start)
        size, kind = struct.unpack(">I4s", f.read(8))
        if size == 1:
            size, = struct.unpack(">Q", f.read(8))
        stop = start + size if size else end
        if not f.tell() <= stop <= end:
            raise SystemExit("손상된 MP4 box다")
        if kind == name:
            yield f.tell(), stop
        start = stop


def _edit_list(path):
    """엔진이 쓰는 48 kHz, 1배속, 단일 유효 구간만 허용한다."""
    with path.open("rb") as f:
        def one(parent, kind):
            boxes = list(_boxes(f, *parent, kind))
            if len(boxes) != 1:
                raise SystemExit(f"{path.name}: MP4 {kind!r} box를 하나로 확인할 수 없다")
            return boxes[0]

        def header(parent, kind):
            start, end = one(parent, kind)
            f.seek(start)
            return f.read(min(32, end - start))

        def timescale(parent, kind):
            raw = header(parent, kind)
            return struct.unpack_from(">I", raw, 20 if raw[0] == 1 else 12)[0]

        movie = one((0, path.stat().st_size), b"moov")
        for track in _boxes(f, *movie, b"trak"):
            media = one(track, b"mdia")
            if header(media, b"hdlr")[8:12] != b"soun":
                continue
            elst = header(one(track, b"edts"), b"elst")
            if (timescale(movie, b"mvhd") != sound.RATE or timescale(media, b"mdhd") != sound.RATE
                    or elst[0] not in (0, 1) or elst[4:8] != b"\0\0\0\1"):
                raise SystemExit(f"{path.name}: AAC time base 또는 edit list가 다르다")
            length, offset, rate = struct.unpack_from(">Qqi" if elst[0] else ">Iii", elst, 8)
            if length < 1 or offset < 0 or rate != 65536:
                raise SystemExit(f"{path.name}: AAC 재생 구간이나 속도가 다르다")
            return {"mediaTime": offset, "duration": length, "rate": 1, "timescale": sound.RATE}
    raise SystemExit(f"{path.name}: MP4에 소리가 없다")


def fingerprint(path: Path) -> dict:
    """위치와 트랙 번호를 제외하고 순서대로 모든 패킷과 재생 시각을 묶는다."""
    try:
        return _fingerprint(Path(path))
    except (IndexError, KeyError, OSError, TypeError, ValueError, struct.error, sp.CalledProcessError) as error:
        raise SystemExit(f"{Path(path).name}: AAC 패킷·재생 정보를 확인하지 못했다. {error}") from error


def _fingerprint(path):
    data = probe(path, "-select_streams", "a", "-show_packets", "-show_streams", "-show_data_hash", "sha256",
                 "-show_entries", "stream=codec_name,profile,sample_rate,channels,channel_layout,time_base,"
                 "start_pts,duration_ts,extradata_hash:packet=pts,dts,duration,size,data_hash:"
                 "packet_side_data=side_data_type,skip_samples,discard_padding")
    stream = data["streams"][0] if len(data["streams"]) == 1 else {}
    expected = {"codec_name": "aac", "profile": "LC", "sample_rate": "48000", "channels": 2,
                "channel_layout": "stereo", "time_base": "1/48000", "start_pts": 0}
    if any(stream.get(k) != v for k, v in expected.items()) or not stream.get("extradata_hash"):
        raise SystemExit(f"{path.name}: AAC-LC 48 kHz stereo 한 트랙과 초기화 정보가 필요하다")
    edit = _edit_list(path)
    packets = data.get("packets", [])
    count, samples, priming = len(packets), edit["duration"], edit["mediaTime"]
    padding = count * 1024 - priming - samples
    if not count or samples != stream.get("duration_ts") or not 0 <= padding < 1024:
        raise SystemExit(f"{path.name}: AAC 패킷 수와 유효 길이가 일치하지 않는다")
    payload, timing = hashlib.sha256(), hashlib.sha256()
    for i, packet in enumerate(packets):
        pts, dts, length = (int(packet[k]) for k in ("pts", "dts", "duration"))
        skip = discard = 0
        for side in packet.get("side_data_list", []):
            if side["side_data_type"] == "Skip Samples":
                skip, discard = int(side["skip_samples"]), int(side["discard_padding"])
        if (pts != dts or pts != i * 1024 - priming or skip != (priming if i == 0 else 0)
                or length not in ((1024, 1024 - padding) if i == count - 1 else (1024,))
                or discard not in ((0, padding) if i == count - 1 else (0,))):
            raise SystemExit(f"{path.name}: AAC 패킷 {i}의 재생 시각이나 길이가 다르다")
        payload.update(struct.pack(">I", int(packet["size"])))
        payload.update(bytes.fromhex(packet["data_hash"].split(":")[1]))
        timing.update(struct.pack(">qqqII", pts, dts, length, skip, discard))
    return {"stream": {k: stream[k] for k in (*expected, "extradata_hash")},
            "sha256": payload.hexdigest(), "timing": timing.hexdigest(), "packets": count,
            "samples": samples, "firstSample": 0, "endSample": samples,
            "priming": priming, "padding": padding, "editList": edit}


def verify(path, frozen, samples):
    actual = fingerprint(path)
    if actual != frozen or actual["samples"] != samples:
        raise SystemExit(f"{path.name}: 동결한 AAC 패킷 또는 재생 시각과 다르다. 재인코딩하지 않는다")
    return actual


def _pcm(path, tracks):
    """각 곡 끝의 여유 두 샘플 중 누적 반올림에 필요한 양만 읽는다."""
    at = 0
    with sf.SoundFile(path, "w", sound.RATE, 2, subtype="FLOAT", format="RF64") as dest:
        for wav, track in tracks:
            n = sound.samples(at + track["frames"]) - sound.samples(at)
            with sf.SoundFile(wav) as src:
                if (src.samplerate != sound.RATE or src.channels != 2 or src.subtype != "FLOAT"
                        or len(src) != sound.samples(track["frames"]) + 2):
                    raise SystemExit(f"{wav.name}: 소리 형식 또는 길이가 다르다")
                for block in src.blocks(blocksize=65536, frames=n, dtype="float32"):
                    if not np.isfinite(block).all():
                        raise SystemExit(f"{wav.name}: 유한하지 않은 샘플이 있다")
                    dest.write(block)
            at += track["frames"]
            if dest.tell() != sound.samples(at) or audio_io.pcm_hash(wav, track["frames"]) != track["hash"]:
                raise SystemExit(f"{wav.name}: 소리가 짧거나 조립 중 바뀌었다")
    return sound.samples(at)


def master(folder, tracks, mode):
    """전편에 공통 게인 하나만 적용한다. 부호화 후 피크가 높으면 원 PCM에서 한 번 더 만든다."""
    pcm, aac = folder / "film.wav", folder / "film.m4a"
    samples = _pcm(pcm, tracks)
    before = audio_io.measure(pcm)
    gain = 0.

    def measured(values):
        if any(values[k] is None or not math.isfinite(values[k]) for k in ("lufs", "peak", "lra")):
            raise SystemExit("전편 음량을 측정하지 못했다")

    if mode != "original":
        measured(before)
        gain = min(-16 - before["lufs"], -2 - before["peak"])
    for attempt in range(2):
        options = [] if mode == "original" else ["-af", f"volume={gain}dB:precision=float"]
        sp.run([FFMPEG, "-nostdin", "-v", "error", "-y", "-i", str(pcm), "-map", "0:a:0",
                *options, *encoder(mode), str(aac)], check=True)
        after = audio_io.measure(aac)
        if mode != "original":
            measured(after)
            if after["peak"] > -1:
                gain -= after["peak"] + 1.2
                continue
        frozen = fingerprint(aac)
        if frozen["samples"] != samples:
            raise SystemExit("AAC 인코딩 후 전편 길이가 다르다")
        print(f"전편 PCM {before} → AAC {after} (공통 게인 {gain:+.2f} dB)")
        return aac, {"gainDb": gain, "before": before, "after": after, "attempts": attempt + 1,
                     "encoder": encoder(mode), "aac": frozen}
    raise SystemExit("재시도 후에도 전편 AAC가 -1 dBTP를 넘었다")
