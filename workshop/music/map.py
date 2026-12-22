"""음악 지도. prepare는 듣기용 MP3를, measure는 박자·타격·악기별 세기를 만든다.

곡의 구간, 곡명, 주고받는 순간은 귀 담당이 직접 듣고 채운다. measure를 다시 해도 그 내용은 지우지 않는다.
결과: <작품 폴더>/music/S001.json. 시간은 모두 곡 시작부터의 초다.
"""
import concurrent.futures as cf
import json
import re
import runpy
import subprocess as sp
import tempfile
from pathlib import Path

import numpy as np

from ..engine import sound
from ..engine.song import CACHE, FFMPEG, PROJECT, RATE, digest

GRID = PROJECT / ".agents/skills/music-to-video/scripts/analyze-beatgrid.py"
SR, HOP = 22050, 220          # 약 10ms 간격
CHUNK, LAP = 120, 5           # 듣기용 조각의 길이와 겹침(초)


def song_list(root):
    path = root / "songs.json"
    if not path.exists():
        raise SystemExit(f"곡 목록이 없다: {path}\n예: [{{\"song\": \"S001\", \"parts\": [{{\"file\": \"input/01.MP4\", \"firstFrame\": 0, \"lastFrame\": 1000}}]}}]")
    return json.loads(path.read_text())


def wav_for(song):
    parts = [{**p, "path": str(PROJECT / p["file"])} for p in song["parts"]]
    dest = CACHE / "sound" / f"raw-{song['song']}-{digest([[p['file'], p['firstFrame'], p['lastFrame']] for p in parts])[:12]}.wav"
    if not dest.exists():
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".tmp.wav")
        sound.song_sound(FFMPEG, parts, {"in": 0, "out": 0}, tmp)
        tmp.rename(dest)
    return dest


def prepare(root, only=None):
    out = root / "music" / "listen"
    out.mkdir(parents=True, exist_ok=True)
    index = []
    for s in song_list(root):
        if only and s["song"] not in only:
            continue
        wav = wav_for(s)
        total = sum(p["lastFrame"] - p["firstFrame"] for p in s["parts"]) / RATE
        t = 0.0
        while t < total - .01:
            end = min(total, t + CHUNK + LAP)
            if total - end < 20:
                end = total
            name = f"{s['song']}_{int(t):04d}-{int(end):04d}.mp3"
            if not (out / name).exists():
                sp.run([FFMPEG, "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(wav), "-t", f"{end - t:.3f}", "-c:a", "libmp3lame", "-b:a", "128k", str(out / name)], check=True)
            index.append({"song": s["song"], "file": name, "from": round(t, 2), "to": round(end, 2)})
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


def measure_song(song):
    import librosa
    wav = wav_for(song)
    with tempfile.TemporaryDirectory() as d:
        mono = Path(d) / "mono.wav"
        sp.run([FFMPEG, "-nostdin", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", str(SR), str(mono)], check=True)
        grid = runpy.run_path(str(GRID))["analyze"](str(mono))
        y, _ = librosa.load(mono, sr=SR, mono=True)
    mag = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    tone, noise = librosa.decompose.hpss(mag, kernel_size=(31, 31), margin=(1.0, 1.0))
    freq = librosa.fft_frequencies(sr=SR, n_fft=2048)
    # 드럼은 고역의 짧은 소리, 베이스는 저역, 관악기는 중역의 이어지는 소리에서 찾는다.
    parts = {"drums": noise[(freq > 3000) & (freq < 10500)], "bass": mag[(freq > 38) & (freq < 210)], "trumpet": tone[(freq > 330) & (freq < 2600)]}
    names, flux = song.get("players") or ["trumpet", "bass", "drums"], {}
    for k, m in parts.items():
        db = librosa.power_to_db(m ** 2, ref=np.max, top_db=70)
        f = np.maximum(0, np.diff(db, axis=1, prepend=db[:, :1])).mean(0)
        f = np.convolve(f, [.25, .5, .25], "same")
        f = np.maximum(0, f - librosa.util.frame(np.pad(f, 25, mode="edge"), frame_length=51, hop_length=1).mean(0)[:len(f)])
        flux[k] = f / (np.percentile(f, 99.3) + 1e-9)
    total = librosa.power_to_db((mag ** 2).sum(0), ref=np.max, top_db=60)
    level = {k: librosa.power_to_db((m ** 2).sum(0), ref=np.max, top_db=60) for k, m in parts.items()}
    loud = {k: scale(v) for k, v in level.items()}
    peaks = []
    for k, f in flux.items():
        gap = {"drums": 7, "bass": 11, "trumpet": 10}[k]
        for i in librosa.util.peak_pick(f, pre_max=3, post_max=4, pre_avg=12, post_avg=13, delta=.16, wait=gap):
            # 겹침 판단은 가까운 40ms 안에서 다른 악기도 함께 튀는지로 한다.
            peaks.append((int(i), k, float(f[i]), float(loud[k][min(len(f) - 1, i + 2)])))
    hits = []
    for i, k, v, l in sorted(peaks):
        near = {q: float(flux[q][max(0, i - 3):i + 4].max()) for q in flux}
        others = max(x for q, x in near.items() if q != k)
        if hits and i - hits[-1]["i"] <= 4:
            h = hits[-1]
            if h["who"] != k:
                h["who"] = ""
            h["strength"] = max(h["strength"], min(1, .65 * v + .35 * l))
            continue
        # 관악기가 쉬는 동안 중역에 잡히는 소리는 베이스 배음이나 드럼이므로 이름을 붙이지 않는다.
        sure = v > 1.35 * others and (k != "trumpet" or l > .42)
        hits.append({"i": i, "who": k if sure else "", "strength": min(1, .65 * v + .35 * l)})
    # STFT의 최대 지점보다 소리의 시작이 조금 앞선다. 원음의 짧은 세기 변화로 맞춘다.
    env = np.sqrt(np.convolve(y ** 2, np.ones(64) / 64, "same"))
    rows = []
    for h in hits:
        c = h["i"] * HOP
        a, b = max(64, c - 900), min(len(env) - 65, c + 450)
        if b > a:
            d = env[a + 64:b + 64:8] - env[a - 64:b - 64:8]
            c = a + int(np.argmax(d)) * 8
        row = {"t": round(c / SR, 3), "strength": round(h["strength"], 2), "basis": "measured"}
        if h["who"] in names:
            row["who"] = h["who"]
        if row["strength"] >= .12 and (not rows or row["t"] - rows[-1]["t"] > .03):
            rows.append(row)
    step = round(.1 * SR / HOP)
    pool = lambda v: [round(float(x), 2) for x in np.array([v[i:i + step].mean() for i in range(0, len(v), step)])]
    energy = {"step": round(step * HOP / SR, 6), "all": pool(scale(total)), **{k: pool(v) for k, v in loud.items()}}
    return {"beats": grid["grid"]["beats_sec"], "downbeats": grid["grid"]["downbeats_sec"], "bpm": grid["tempo"]["bpm"], "hits": rows, "energy": energy}


def dump(data):
    """긴 숫자 목록은 한 줄로 두어 사람이 읽기 쉽게 쓴다."""
    text = json.dumps(data, ensure_ascii=False, indent=1)
    text = re.sub(r"\[[\s\d.,\-e]+\]", lambda m: "[" + ", ".join(x.strip() for x in m.group(0)[1:-1].split(",") if x.strip()) + "]", text)
    return re.sub(r"\{\s*(\"t\"[^{}]*?)\s*\}", lambda m: "{" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "}", text) + "\n"


def measure(root, only=None):
    songs = [s for s in song_list(root) if not only or s["song"] in only]
    (root / "music").mkdir(exist_ok=True)
    with cf.ProcessPoolExecutor(4) as pool:
        for song, new in zip(songs, pool.map(measure_song, songs)):
            path = root / "music" / f"{song['song']}.json"
            old = json.loads(path.read_text()) if path.exists() else {}
            title = old.get("title") or {"text": song.get("title", ""), "basis": song.get("titleBasis", "given")}
            data = {"song": song["song"], "title": title, "form": old.get("form", []), "moments": old.get("moments", []), **{k: v for k, v in old.items() if k not in ("song", "title", "form", "moments")}, **new}
            path.write_text(dump(data))
            named = {w: sum(h.get("who") == w for h in new["hits"]) for w in ("trumpet", "bass", "drums")}
            print(f"{song['song']}: {new['bpm']:g}BPM 박자 {len(new['beats'])} 타격 {len(new['hits'])} {named}")
