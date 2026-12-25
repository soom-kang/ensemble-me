"""같은 악구에서 듣는 원음·고정 EQ·보정본과 첫 곡의 익명 X/Y."""
import secrets
import subprocess as sp

import numpy as np
import soundfile as sf

from . import delivery, sound
from .audio_io import local, measure, read, require, sha, write
from .song import FFMPEG


def _clip(path, start, stop):
    data, rate = sf.read(path, start=start, stop=stop, dtype="float32", always_2d=True)
    require(rate == sound.RATE and data.shape == (stop - start, 2), "청취 범위가 곡을 벗어났다")
    # 비교 구간을 연결하는 경계만 처리한다. 이 파일은 영상 입력으로 쓰지 않는다.
    sound.taper(data, .012)
    sound.taper(data[::-1], .012)
    return data


def _balanced(clips):
    levels = {name: measure(data) for name, data in clips.items()}
    gains = dict.fromkeys(clips, 0.)
    for _ in range(4):
        require(all(v["lufs"] is not None and v["peak"] is not None for v in levels.values()),
                "비교 구간의 LUFS-I 또는 dBTP를 잴 수 없다. 다른 악구를 고른다")
        low = min(v["lufs"] for v in levels.values())
        high = max(v["lufs"] for v in levels.values())
        peak = max(v["peak"] for v in levels.values())
        if high - low <= .2 + 1e-9 and peak <= -1:
            return {k: {"gainDb": gains[k], **levels[k]} for k in clips}
        # 청취용 파일에서만 공통 여유를 둔다. 원음과 후보의 상대 레벨은 유지한다.
        target = low - max(0., peak + 1.1)
        for name, stats in levels.items():
            change = target - stats["lufs"]
            if change < 0:
                gains[name] += change
                clips[name] *= 10 ** (change / 20)
                levels[name] = measure(clips[name])
    raise SystemExit("비교 구간을 0.2 LU 이내로 맞출 수 없다. 구간을 다시 고른다")


def excerpts(folder, raw, candidate, ranges, *, original=None, baseline=None):
    """실제 곡에서만 추출한다. 내부 청취 파일에는 대응 문자를 넣지 않는다."""
    names = (original, "Y" if original == "X" else "X") if original else ("source", "candidate")
    streams = {k: [] for k in names}
    eq = None
    if baseline is not None and not original:
        from pedalboard import PeakFilter
        hz, gain = baseline["hz"], baseline["db"]
        require(40 <= hz <= 15000 and 0 < abs(gain) <= 1, "내부 대조 EQ 범위를 확인한다")
        eq = PeakFilter(cutoff_frequency_hz=hz, gain_db=gain, q=.7)
        streams["baseline"] = []
    rows, at = [], 0
    for span in ranges:
        start, end = (sound.samples(span[k]) for k in ("startFrame", "endFrame"))
        require(sound.RATE <= end-start <= 60*sound.RATE, "비교 구간은 악구마다 1~60초로 고른다")
        clips = {name: _clip(path, start, end) for name, path in zip(names, (raw, candidate))}
        if eq is not None:
            clips["baseline"] = eq(clips["source"].T.copy(), sound.RATE, reset=True).T
        row = _balanced(clips)
        for name, data in clips.items():
            streams[name].append(data)
        rows.append({**span, "offsetSamples": at, "levels": row})
        at += end - start
    for name, data in sorted(streams.items()):
        sf.write(folder / f"{name}.wav", np.concatenate(data), sound.RATE, subtype="FLOAT")
    return rows


def common_pcm(folder, wav, frames, mode):
    samples = sound.samples(frames)
    before = measure(wav)
    gain = 0.
    if mode != "original":
        require(before["peak"] is not None, "공통 음원의 피크를 측정할 수 없다")
        gain = min(0., -2 - before["peak"])
    path = folder / "common.m4a"
    for _ in range(2):
        filters = f"atrim=end_sample={samples},asetpts=PTS-STARTPTS"
        if gain:
            filters += f",volume={gain}dB:precision=float"
        sp.run([FFMPEG, "-nostdin", "-v", "error", "-y", "-i", str(wav), "-map", "0:a:0",
                "-map_metadata", "-1", "-af", filters, *delivery.encoder(mode), str(path)], check=True)
        after = measure(path)
        if mode != "original":
            require(after["peak"] is not None, "공통 AAC 피크를 측정할 수 없다")
            if after["peak"] > -1:
                gain -= after["peak"] + 1.2
                continue
        fp = delivery.fingerprint(path)
        require(fp["samples"] == samples, "공통 소리의 유효 길이가 맞지 않는다")
        return {"fingerprint": fp, "gainDb": gain, "hash": sha(path), "before": before, "after": after}
    raise SystemExit("공통 AAC가 디코딩 후 -1 dBTP를 넘었다")


def freeze(stage, earlier, song, source, wav, track, mix, config):
    rev = f"r{1 + max((int(p.name[1:]) for p in earlier), default=0):02d}"
    common = {"revision": rev, "song": song, "sourceHash": track["sourceHash"],
              "candidateHash": track.get("mixHash"), "frames": track["frames"],
              "fade": track["fade"], "mode": track["mode"], "sourceKey": track["sourceKey"]}
    if mix:
        common["mixVersion"] = track["mixVersion"]
        common["reportHash"] = track["reportHash"]
        keys = [read(p / "key.json") for p in earlier if local(p / "key.json").exists()]
        original = keys[0]["original"] if keys else secrets.choice(("X", "Y"))
        require(original in ("X", "Y") and all(k["original"] == original and k["song"] == song for k in keys),
                "기존 X/Y 대응 기록이 맞지 않는다")
        require(track["sourceHash"] != track["mixHash"], "원음과 같은 후보는 제시할 수 없다")
        rows = excerpts(stage, source, mix, config["compare"], original=original)
        write(stage / "key.json", {**common, "original": original, "ranges": rows,
                                   "files": {c: sha(stage / f"{c}.wav") for c in ("X", "Y")}})
        common["keyHash"] = sha(stage / "key.json")
    common.update(common_pcm(stage, wav, track["frames"], track["mode"]))
    write(stage / "common.json", common)
    return rev
