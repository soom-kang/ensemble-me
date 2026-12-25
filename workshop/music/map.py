"""음악 지도. prepare는 듣기용 MP3를, measure는 박자·타격·대역별 세기를 만든다.

측정값은 모두 섞인 소리에서 잰 것이라 누가 어떤 악기로 낸 소리인지는 알려 주지 않는다.
곡의 구간, 곡명, 역할, 주고받는 순간은 귀 담당이 직접 듣고 채운다. measure를 다시 해도 그 내용은 지우지 않는다.
원본이나 구간이 바뀐 곡은 들은 내용을 stale로 옮기고 listened를 비운다. 다시 들어야 한다는 뜻이다.
결과: <작품 폴더>/music/S001.json. 시간은 모두 곡 시작부터의 초다.
"""
import concurrent.futures as cf
import json
import os
import re
import runpy
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np

from ..engine import audio_io, sound
from ..engine.song import CACHE, FFMPEG, PROJECT, RATE, big_file, digest, file_digest

GRID = PROJECT / ".agents/skills/music-to-video/scripts/analyze-beatgrid.py"
SR, HOP = 22050, 220          # 약 10ms 간격
CHUNK, LAP = 120, 5           # 듣기용 조각의 길이와 겹침(초)
VERSION = 2                   # 분석용 WAV나 듣기용 MP3를 만드는 방법을 바꾸면 올린다
MEASURED = ("beats", "downbeats", "bpm", "hits", "energy")
BANDS = {"broad": "전체", "low": "저역", "mid": "중역", "high": "고역"}


def song_list(root):
    path = root / "songs.json"
    if not path.exists():
        raise SystemExit(f"곡 목록이 없다: {path}\n예: [{{\"song\": \"S001\", \"format\": 2, \"players\": [\"P01\"], \"lineupStatus\": \"confirmed\", \"parts\": [{{\"file\": \"input/01.MP4\", \"firstFrame\": 0, \"lastFrame\": 1000}}]}}]")
    songs = json.loads(path.read_text())
    kinds = {s.get("format") for s in songs}
    if kinds - {None, 2} or len(kinds) > 1:
        raise SystemExit(f"{path}: format이 섞였거나 모르는 값이다. 새 Run은 모든 곡에 \"format\": 2를 적는다\n  " + ", ".join(f"{s['song']}={s.get('format', '없음')}" for s in songs))
    return songs


def source_key(root, song):
    """곡의 입력을 나타내는 값. Run, 원본의 경로·크기·수정시각, 순서 있는 구간이 같을 때만 같다. song은 songs.json의 항목이다."""
    parts = [[p["file"], *big_file(PROJECT / p["file"]), p["firstFrame"], p["lastFrame"]] for p in song["parts"]]
    if audio_io.declared(root):
        for item in parts:
            item.append(audio_io.content(PROJECT / item[0]))
    return digest(os.path.relpath(Path(root).resolve(), PROJECT), parts)


def take(root, song):
    """소리 파일 이름에 넣을 값. 만드는 방법이 바뀌면 파일은 새로 만들지만 들은 내용은 그대로 유효하다."""
    return digest(source_key(root, song), VERSION, file_digest(sound.__file__))[:12]


def refresh(root, song):
    """곡의 음악 지도. 원본이나 구간이 바뀌었으면 측정값을 비우고 들은 내용은 참고용 stale로 옮긴다."""
    path, key = root / "music" / f"{song['song']}.json", source_key(root, song)
    old = json.loads(path.read_text()) if path.exists() else {}
    if old and "sourceKey" not in old:
        raise SystemExit(f"{path}: sourceKey가 없는 옛 형식의 음악 지도다. 새 형식과 섞지 않는다. 새 Run에서 measure부터 시작한다")
    if old.get("sourceKey") == key:
        return old
    data = {"song": song["song"], "sourceKey": key, "title": {"text": song.get("title", ""), "basis": song.get("titleBasis", "given")},
            "form": [], "moments": [], "roles": [], "meter": [], "listened": []}
    stale = {k: v for k, v in old.items() if v and k not in (*MEASURED, "sourceKey", "stale") and v != data.get(k)} or old.get("stale")
    if stale:
        data["stale"] = stale
    if old:
        path.write_text(dump(data))
        print(f"{song['song']}: 원본이나 구간이 바뀌었다. measure로 다시 재고, 새 MP3를 다시 들은 뒤 연출 시점을 맞춘다" + (". 전에 들은 내용은 stale에 있다" if stale else ""))
    return data


def wav_for(root, song):
    parts = [{**p, "path": str(PROJECT / p["file"])} for p in song["parts"]]
    dest = CACHE / "sound" / f"raw-{song['song']}-{take(root, song)}.wav"
    if audio_io.declared(root):
        frames = sum(p["lastFrame"] - p["firstFrame"] for p in parts)
        record = dest.with_suffix(".json")
        with audio_io.exclusive(dest.with_suffix(".cache")):
            if dest.exists() and record.exists():
                if audio_io.read(record) == {"sourceKey": source_key(root, song), "hash": audio_io.content(dest)}:
                    return dest
            key = source_key(root, song)
            with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
                tmp = Path(stage) / dest.name
                sound.song_sound(FFMPEG, parts, {"in": 0, "out": 0}, tmp)
                audio_io.pcm_hash(tmp, frames)
                audio_io.require(source_key(root, song) == key, "원본이 변경됐다. 다시 측정한다")
                tmp.replace(dest)
                audio_io.write(record, {"sourceKey": key, "hash": audio_io.content(dest)})
            return dest
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(f".{os.getpid()}.wav")
        sound.song_sound(FFMPEG, parts, {"in": 0, "out": 0}, tmp)
        tmp.rename(dest)
    return dest


def prepare(root, only=None):
    songs = [s for s in song_list(root) if not only or s["song"] in only]
    for s in songs:
        if s.get("format") == 2:
            refresh(root, s)
    out = root / "music" / "listen"
    out.mkdir(parents=True, exist_ok=True)
    index = []
    for s in songs:
        key, mark, wav = source_key(root, s), take(root, s), wav_for(root, s)
        total = sum(p["lastFrame"] - p["firstFrame"] for p in s["parts"]) / RATE
        t = 0.0
        while t < total - .01:
            end = min(total, t + CHUNK + LAP)
            if total - end < 20:
                end = total
            name = f"{s['song']}_{mark}_{int(t):04d}-{int(end):04d}.mp3"
            if not (out / name).exists():
                tmp = (out / name).with_suffix(f".{os.getpid()}.mp3")
                sp.run([FFMPEG, "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(wav), "-t", f"{end - t:.3f}", "-c:a", "libmp3lame", "-b:a", "128k", str(tmp)], check=True)
                tmp.rename(out / name)
            index.append({"song": s["song"], "file": name, "from": round(t, 2), "to": round(end, 2), "sourceKey": key})
            if end >= total:
                break
            t += CHUNK
    old = json.loads((out / "index.json").read_text()) if (out / "index.json").exists() else []
    done = {x["song"] for x in index}
    index = sorted([x for x in old if x["song"] not in done] + index, key=lambda x: (x["song"], x["from"]))
    (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n")
    return out, index


def scale(db, lo=8, hi=99.5):
    a, b = np.percentile(db, [lo, hi])
    return np.clip((db - a) / max(b - a, 1e-6), 0, 1)


def measure_song(root, song):
    import librosa
    wav = wav_for(root, song)
    with tempfile.TemporaryDirectory() as d:
        mono = Path(d) / "mono.wav"
        sp.run([FFMPEG, "-nostdin", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", str(SR), str(mono)], check=True)
        grid = runpy.run_path(str(GRID))["analyze"](str(mono))
        y, _ = librosa.load(mono, sr=SR, mono=True)
    power = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP)) ** 2
    freq = librosa.fft_frequencies(sr=SR, n_fft=2048)
    # 대역은 소리의 높낮이일 뿐 악기나 사람을 뜻하지 않는다. broad는 세 대역 밖의 소리까지 고르게 본다.
    parts = {"broad": librosa.feature.melspectrogram(S=power, sr=SR, n_mels=64, norm=None), "low": power[(freq > 38) & (freq < 210)],
             "mid": power[(freq > 330) & (freq < 2600)], "high": power[(freq > 3000) & (freq < 10500)]}
    level = {k: librosa.power_to_db((power if k == "broad" else m).sum(0), ref=np.max, top_db=60) for k, m in parts.items()}
    loud, flux = {k: scale(v) for k, v in level.items()}, {}
    for k, m in parts.items():
        # 편성에 없는 대역의 잡음이 타격으로 커지지 않게 곡에서 가장 큰 소리를 공통 기준으로 삼고, 작은 변화는 늘려 맞추지 않는다.
        db = np.maximum(librosa.power_to_db(m, ref=power.max(), top_db=None), -70)
        f = np.maximum(0, np.diff(db, axis=1, prepend=db[:, :1])).mean(0)
        f = np.convolve(f, [.25, .5, .25], "same")
        f = np.maximum(0, f - librosa.util.frame(np.pad(f, 25, mode="edge"), frame_length=51, hop_length=1).mean(0)[:len(f)])
        flux[k] = f / max(np.percentile(f, 99.3), 1)
    peaks = []
    for k, f in flux.items():
        for i in librosa.util.peak_pick(f, pre_max=3, post_max=4, pre_avg=12, post_avg=13, delta=.16, wait=7):
            peaks.append((int(i), k, min(1, .65 * float(f[i]) + .35 * float(loud[k][min(len(f) - 1, i + 2)]))))
    hits = []
    for i, k, v in sorted(peaks):
        if hits and i - hits[-1]["i"] <= 4:        # 40ms 안에서 함께 튄 대역은 한 타격이다
            hits[-1]["bands"].append(k)
            hits[-1]["strength"] = max(hits[-1]["strength"], v)
        else:
            hits.append({"i": i, "bands": [k], "strength": v})
    # STFT의 최대 지점보다 소리의 시작이 조금 앞선다. 원음의 짧은 세기 변화로 맞춘다.
    env = np.sqrt(np.convolve(y ** 2, np.ones(64) / 64, "same"))
    rows = []
    for h in hits:
        c = h["i"] * HOP
        a, b = max(64, c - 900), min(len(env) - 65, c + 450)
        if b > a:
            d = env[a + 64:b + 64:8] - env[a - 64:b - 64:8]
            c = a + int(np.argmax(d)) * 8
        row = {"t": round(c / SR, 3), "strength": round(h["strength"], 2), "bands": h["bands"], "basis": "measured"}
        if row["strength"] >= .12 and (not rows or row["t"] - rows[-1]["t"] > .03):
            rows.append(row)
    step = round(.1 * SR / HOP)
    pool = lambda v: [round(float(x), 2) for x in np.array([v[i:i + step].mean() for i in range(0, len(v), step)])]
    energy = {"step": round(step * HOP / SR, 6), **{"all" if k == "broad" else k: pool(v) for k, v in loud.items()}}
    return {"beats": grid["grid"]["beats_sec"], "downbeats": grid["grid"]["downbeats_sec"], "bpm": grid["tempo"]["bpm"], "hits": rows, "energy": energy}


def dump(data):
    """긴 숫자 목록은 한 줄로 두어 사람이 읽기 쉽게 쓴다."""
    text = json.dumps(data, ensure_ascii=False, indent=1)
    text = re.sub(r"\[[\s\d.,\-e]+\]", lambda m: "[" + ", ".join(x.strip() for x in m.group(0)[1:-1].split(",") if x.strip()) + "]", text)
    return re.sub(r"\{\s*(\"t\"[^{}]*?)\s*\}", lambda m: "{" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "}", text) + "\n"


def measure(root, only=None):
    songs = [s for s in song_list(root) if not only or s["song"] in only]
    if any(s.get("format") != 2 for s in songs):
        raise SystemExit("format이 없는 옛 Run은 다시 측정하지 않는다. 시작할 때 쓴 도구 버전으로 마치거나 새 Run을 만든다")
    prepare(root, only)        # 듣기용 MP3와 목록, 지도가 늘 같은 원본을 가리키게 한다
    with cf.ProcessPoolExecutor(4) as pool:
        for song, new in zip(songs, pool.map(measure_song, [root] * len(songs), songs)):
            data = {**refresh(root, song), **new}
            (root / "music" / f"{song['song']}.json").write_text(dump(data))
            count = " ".join(f"{name} {sum(k in h['bands'] for h in new['hits'])}" for k, name in BANDS.items())
            heard = ", ".join(f"{a:g}~{b:g}초" for a, b in data.get("listened") or []) or "아직 없음"
            print(f"{song['song']}: 측정 {new['bpm']:g}BPM 박자 {len(new['beats'])} 타격 {len(new['hits'])} ({count}) / 청취 {heard}")
