"""곡 하나의 계획을 읽고 화면 한 장, 일부 구간, 완성 곡을 만든다."""
import hashlib
import json
import math
import os
import re
import shutil
import subprocess as sp
import time
from pathlib import Path

from ..music import performance
from . import sound

HOME = Path(__file__).resolve().parents[1]
PROJECT = HOME.parent
CACHE = PROJECT / "work" / "workshop-cache"
FULL = Path("/opt/homebrew/opt/ffmpeg-full")
FFMPEG = str(FULL / "bin/ffmpeg") if (FULL / "bin/ffmpeg").exists() else "ffmpeg"
FFPROBE = str(FULL / "bin/ffprobe") if (FULL / "bin/ffprobe").exists() else "ffprobe"
RATE = 60000 / 1001


def frame_at(t):
    return math.floor(t * RATE + .5)


def cadence(n, fps):
    """24fps이면 0, 2, 5, 7, 10번째 프레임에서만 화면이 바뀐다. 엔진의 plan.h와 같은 계산이다."""
    if fps >= 59 or fps <= 0:
        return n
    step = 60 / fps
    k = math.floor((n + 1e-6) / step)
    while math.floor((k + 1) * step + 1e-6) <= n:
        k += 1
    return math.floor(k * step + 1e-6)


def digest(*items):
    h = hashlib.sha256()
    for x in items:
        h.update(x if isinstance(x, bytes) else json.dumps(x, sort_keys=True, ensure_ascii=False).encode())
        h.update(b"\0")
    return h.hexdigest()


def file_digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def big_file(path):
    s = Path(path).stat()
    return [s.st_size, s.st_mtime_ns]


def probe(path, *what):
    return json.loads(sp.check_output([FFPROBE, "-v", "error", *what, "-of", "json", str(path)]))


def film_root(folder):
    """음악 지도와 players.json이 있는 작품 폴더를 찾는다."""
    for p in [folder, *folder.parents]:
        if (p / "music").is_dir() or (p / "players.json").exists() or (p / "brief.md").exists():
            return p
        if p == PROJECT:
            break
    return folder.parent


class Song:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        self.root = film_root(self.dir)
        path = self.dir / "plan.json"
        if not path.exists():
            raise SystemExit(f"계획 파일이 없다: {path}")
        self.plan = json.loads(path.read_text())
        self.id = self.plan.get("song", self.dir.name)
        self.format, items = performance.listing(self.root)
        self.parts = []
        for i, p in enumerate(self.plan["parts"]):
            src = PROJECT / p["file"]
            if not src.exists():
                raise SystemExit(f"원본이 없다: {p['file']}")
            if not 0 <= p["firstFrame"] < p["lastFrame"]:
                raise SystemExit(f"{p['file']}의 firstFrame과 lastFrame 순서가 잘못됐다")
            # 형식 2는 곡 안의 순서를 번호로 쓴다. 파일 이름의 숫자가 같은 원본끼리 마스크가 섞이지 않는다
            self.parts.append({**p, "path": str(src), "number": i + 1 if self.format == 2 else int(re.sub(r"\D", "", src.stem) or 0)})
        self.frames = sum(p["lastFrame"] - p["firstFrame"] for p in self.parts)
        self.duration = self.frames / RATE
        self.players = self._json(self.root / "players.json") or {}
        self.map = self._json(self.root / "music" / f"{self.id}.json") or {}
        if self.format == 1 and self.map.get("sourceKey"):
            raise SystemExit(f"{self.id}: 음악 지도는 형식 2인데 songs.json에 format이 없다. 두 형식을 섞어 쓸 수 없다")
        # map은 파일에 적힌 그대로, music은 명단과 계획의 cues까지 반영한 해석 결과다
        self.music = performance.Performance(self.root, items, self.id, self.players, self.map, self.plan) if self.format == 2 else None
        self._check()

    @staticmethod
    def _json(path):
        return json.loads(path.read_text()) if path.exists() else None

    def _check(self):
        """결과를 만들 수 없는 입력만 막는다. 모르는 항목은 look.h로 그대로 넘긴다."""
        shots = self.plan.get("shots") or [{"at": 0}]
        self.plan["shots"] = shots
        if frame_at(shots[0]["at"]) != 0:
            raise SystemExit("첫 샷의 at은 0이어야 한다")

        def rising(keys, where):
            for a, b in zip(keys, keys[1:]):
                if b["t"] < a["t"]:
                    raise SystemExit(f"{where}: 시간이 거꾸로 간다 ({a['t']} → {b['t']})")
        for i, s in enumerate(shots):
            if i and frame_at(s["at"]) <= frame_at(shots[i - 1]["at"]):
                raise SystemExit(f"shots[{i}]: 앞 샷보다 늦게 시작해야 한다 (at {s['at']})")
            if frame_at(s["at"]) >= self.frames:
                raise SystemExit(f"shots[{i}]: 곡 길이 {self.duration:.2f}초를 넘었다 (at {s['at']})")
            rising(s.get("view", []), f"shots[{i}].view")
            for j, p in enumerate(s.get("panels", [])):
                rising(p.get("view", []), f"shots[{i}].panels[{j}].view")
                if p.get("shape") and isinstance(p["shape"][0], dict):
                    rising(p["shape"], f"shots[{i}].panels[{j}].shape")
        for i, l in enumerate(self.plan.get("layers", [])):
            if not l["at"] < l["end"]:
                raise SystemExit(f"layers[{i}] {l.get('src')}: end가 at보다 늦어야 한다")

    # 엔진 -----------------------------------------------------------------
    def look(self):
        name = (self.plan.get("look") or {}).get("file", "look.h")
        own = self.dir / name
        if own.exists():
            return own
        if "file" in (self.plan.get("look") or {}):
            raise SystemExit(f"look 파일이 없다: {own}")
        return HOME / "engine" / "look.h"

    def _look_sources(self):
        """look.h와 그 안에서 불러오는 프로젝트 파일."""
        seen, todo = [], [self.look()]
        while todo:
            p = todo.pop()
            if p in seen or not p.exists():
                continue
            seen.append(p)
            for inc in re.findall(r'^\s*#\s*include\s*"([^"]+)"', p.read_text(), re.M):
                todo += [q.resolve() for q in (p.parent / inc, HOME / "engine" / inc, HOME / "materials" / inc, HOME / inc) if q.exists()][:1]
        return sorted(seen)

    def engine_digest(self):
        files = sorted((HOME / "engine").glob("*.h")) + sorted((HOME / "engine").glob("*.cpp")) + [HOME / "engine" / "sound.py"]
        return digest([[p.name, file_digest(p)] for p in files], [[p.name, file_digest(p)] for p in self._look_sources()])

    def build(self):
        out = CACHE / "bin" / f"film-{self.engine_digest()[:16]}"
        if out.exists():
            return out
        out.parent.mkdir(parents=True, exist_ok=True)
        env = {**os.environ, "PKG_CONFIG_PATH": f"{FULL}/lib/pkgconfig:" + os.environ.get("PKG_CONFIG_PATH", "")}
        flags = sp.check_output(["pkg-config", "--cflags", "--libs", "libavcodec", "libavformat", "libavutil", "librsvg-2.0", "cairo"], env=env, text=True).split()
        tmp = out.with_name(f"{out.name}.{os.getpid()}")
        r = sp.run(["clang++", "-O3", "-std=c++20", "-mcpu=native", "-Wall", "-Wextra", "-Wno-unused-parameter", f'-DLOOK="{self.look()}"',
                    f"-I{HOME / 'engine'}", f"-I{HOME / 'materials'}", f"-I{HOME}", str(HOME / "engine" / "film.cpp"), "-o", str(tmp), *flags], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("look.h 또는 엔진을 컴파일하지 못했다:\n" + "\n".join(r.stderr.splitlines()[:40]))
        tmp.rename(out)
        return out

    # 계획 → 엔진 입력 --------------------------------------------------------
    def layers(self, size, span=None):
        """그래픽을 준비하고 화면이 바뀌는 프레임마다 쓸 파일을 정한다."""
        from ..materials import bake
        return bake.prepare(self, size, span)

    def resolve(self, size, span=None):
        from .. import cutout
        layers, keys = self.layers(size, span)
        cutout.prepare(self, span)
        out = {**self.plan, "parts": self.parts, "layers": layers, "masks": [[w, str(cutout.folder(self, w))] for w in sorted({w for _, _, w in cutout.spans(self)})]}
        if self.format == 2:
            out |= {"format": 2, "shots": self.music.shots(self.plan["shots"]), "hits": self.music.hits, "energy": self.music.energy, "beats": self.music.beats, "downbeats": self.music.downbeats}
        else:
            hits = [[h["t"], h.get("who", ""), h.get("strength", 1)] for h in self.map.get("hits", [])]
            out |= {"hits": [{"t": t, "who": w, "strength": s} for t, w, s in sorted(hits)], "energy": self.map.get("energy", {}), "beats": self.map.get("beats", [])}
        path = self.dir / ".build" / f"{size}{'' if not span else f'_{span[0]}-{span[1]}'}.json"
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(out, ensure_ascii=False))
        return path, keys

    def content(self, layer_keys):
        """승인 비교에 쓰는 값. 출력 크기와 구간은 넣지 않는다."""
        from .. import cutout
        lineup = [self.music.record(), file_digest(performance.__file__)] if self.format == 2 else []
        return digest(self.plan, layer_keys, self.engine_digest(), self.map, sorted({cutout.folder(self, w).name for _, _, w in cutout.spans(self)}),
                      [[p["file"], big_file(p["path"])] for p in self.parts], *lineup)

    # 결과 ------------------------------------------------------------------
    def moments(self, name=None, start=0, stop=None):
        """그래픽마다 나타난 직후, 한가운데, 사라지기 직전과 그 사이에 바뀐 컷 직후의 (시각, 그래픽 이름)."""
        shots, rows = self.plan["shots"], []
        for l in self.plan.get("layers", []):
            title = "/".join(x for x in (Path(l["src"]).stem, l.get("name") or (l.get("props") or {}).get("mode") or (l.get("props") or {}).get("text")) if isinstance(x, str) and x)
            if name and name.lower() not in title.lower():
                continue
            a, b = l["at"], min(l["end"], self.duration)
            times = [a + min(.4, .3 * (b - a)), (a + b) / 2, b - min(.12, .2 * (b - a))]
            times += [t for s in shots if a < s["at"] < b and (t := s["at"] + (s.get("transition") or {}).get("dur", 0) + .1) < b]
            rows += [(t, title) for t in times if t >= start and (stop is None or t <= stop)]
        out = []
        for t, title in sorted(rows):
            if out and t - out[-1][0] < .3 and not any(out[-1][0] < s["at"] <= t for s in shots):
                out[-1][1].add(title)
            else:
                out.append((t, {title}))
        return [(t, " ".join(sorted(names))) for t, names in out]

    def still(self, times, size, dest, columns=None, labels=None):
        frames = [min(self.frames - 1, max(0, frame_at(t))) for t in times]
        lo, hi = min(frames), max(frames) + 1
        plan, _ = self.resolve(size, (lo, hi))
        w, h, n = size * 16 // 9, size, len(frames)
        columns = columns or (1 if n == 1 else 4 if n > 6 else 3 if n > 4 else 2)
        dest.parent.mkdir(parents=True, exist_ok=True)
        rows = math.ceil(n / columns)
        engine = sp.Popen([str(self.build()), str(plan), "--size", str(size), "--frames", ",".join(map(str, frames))], stdout=sp.PIPE)
        chain = f"tile={columns}x{rows}:padding=6:color=white," if n > 1 else ""
        if labels:
            clean = [re.sub(r"[^\w ./-]", "", x)[:44] for x in labels]
            chain = "".join(f"drawtext=text='{x}':x=6:y=6:fontsize={size // 20}:fontcolor=white:box=1:boxborderw=4:boxcolor=black@0.7:enable='eq(n,{i})'," for i, x in enumerate(clean)) + chain
        r = sp.run([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{w}x{h}", "-color_range", "tv", "-colorspace", "bt709", "-i", "-",
                    "-vf", chain + "scale=out_range=pc:in_color_matrix=bt709:out_color_matrix=bt601", "-frames:v", "1", "-q:v", "2", str(dest)], stdin=engine.stdout)
        if engine.wait() or r.returncode:
            raise SystemExit("화면을 만들지 못했다")
        return dest

    def sound_file(self):
        fade = {"in": .036, "out": (self.plan.get("fade") or {}).get("out", .18), **(self.plan.get("sound") or {})}
        fade = {k: min(float(v), 6) for k, v in fade.items() if k in ("in", "out")}
        key = digest(fade, [[p["file"], p["firstFrame"], p["lastFrame"], big_file(p["path"])] for p in self.parts], file_digest(HOME / "engine" / "sound.py"))[:16]
        dest = CACHE / "sound" / f"{self.id}-{key}.wav"
        if not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_name(f"{dest.stem}.{os.getpid()}.wav")
            sound.song_sound(FFMPEG, self.parts, fade, tmp)
            tmp.rename(dest)
        return dest

    def render(self, size, start=None, stop=None, force=False, quiet=False, sounded=True):
        """완성 곡이면 renders/<크기>.mp4, 일부 구간이면 renders/<크기>_<시작>-<끝>.mp4를 만든다."""
        a = 0 if start is None else max(0, frame_at(start))
        b = self.frames if stop is None else min(self.frames, frame_at(stop))
        if a >= b:
            raise SystemExit(f"구간이 곡 길이 {self.duration:.2f}초를 벗어났다")
        whole = (a, b) == (0, self.frames)
        span = None if whole else (a, b)
        t0 = time.time()
        plan, keys = self.resolve(size, span)
        content = self.content(keys)
        value = digest(content, size, [a, b])
        name = str(size) if whole else f"{size}_{start or 0:g}-{stop if stop is not None else self.duration:g}"
        out = self.dir / "renders"
        out.mkdir(exist_ok=True)
        final, silent, note = out / f"{name}.mp4", out / f"{name}.silent.mp4", out / f"{name}.json"
        old = self._json(note)
        if not force and old and old["render"] == value and silent.exists() and (final.exists() or not sounded):
            if not quiet:
                print(f"{self.id} {name}: 바뀐 내용이 없어 기존 파일을 쓴다")
            return {**old, "file": final, "silent": silent, "reused": True}
        engine = self.build()
        need = (b - a) / RATE * {1080: 20e6, 720: 6e6}.get(size, 2e6) / 8 * 2.4
        if shutil.disk_usage(out).free < need + 3e9:
            raise SystemExit(f"디스크가 부족하다. 약 {(need + 3e9) / 1e9:.1f}GB가 필요하다")
        ready = time.time()
        tmp, tmp2 = out / f".{name}.{os.getpid()}.silent.mp4", out / f".{name}.{os.getpid()}.mp4"
        try:
            r = sp.run([str(engine), str(plan), "--size", str(size), "--from", str(a), "--to", str(b), "--out", str(tmp)], stderr=sp.PIPE if quiet else None, text=True)
            if r.returncode:
                raise SystemExit(f"{self.id} 렌더 실패\n{r.stderr or ''}")
            check_video(tmp, size, b - a)
            if sounded:
                wav = self.sound_file()
                s0, s1 = sound.samples(a), sound.samples(b)
                sp.run([FFMPEG, "-nostdin", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-filter_complex", f"[1:a]atrim=start_sample={s0}:end_sample={s1},asetpts=PTS-STARTPTS[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-video_track_timescale", "60000", "-movflags", "+faststart", str(tmp2)], check=True)
                check_video(tmp2, size, b - a, sound=True)
        except BaseException:
            for p in (tmp, tmp2):
                p.unlink(missing_ok=True)
            raise
        note.unlink(missing_ok=True)
        tmp.replace(silent)
        if sounded:
            tmp2.replace(final)
        else:
            final.unlink(missing_ok=True)
        info = {"song": self.id, "content": content, "render": value, "size": size, "frames": b - a, "prepare": round(ready - t0, 1), "seconds": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%d %H:%M:%S")}
        note.write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n")
        if not quiet:
            print(f"{self.id} {name}: {info['seconds']}초 (그래픽 준비 {info['prepare']}초) → {final}")
        return {**info, "file": final, "silent": silent, "reused": False}


def check_video(path, size, frames, sound=False):
    """렌더에 내장된 확인. 프레임 수, 시각 간격, 색 정보, 영상과 소리 길이를 본다."""
    d = probe(path, "-show_streams")["streams"]
    v = next(s for s in d if s["codec_type"] == "video")
    want = {"codec_name": "h264", "pix_fmt": "yuv420p", "width": size * 16 // 9, "height": size, "color_space": "bt709", "color_transfer": "bt709", "color_primaries": "bt709", "color_range": "tv", "time_base": "1/60000"}
    bad = {k: v.get(k) for k, x in want.items() if v.get(k) != x}
    if bad or int(v["nb_frames"]) != frames:
        raise SystemExit(f"{path.name}: 영상 정보가 다르다 {bad} 프레임 {v['nb_frames']}/{frames}")
    if int(v.get("start_pts", 0)) or abs(int(v["duration_ts"]) - frames * 1001) > 1:
        raise SystemExit(f"{path.name}: 영상 시각이 다르다")
    pts = [int(x) for x in sp.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts", "-of", "csv=p=0", str(path)], text=True).replace(",", "").split()]
    if any(q - p != 1001 for p, q in zip(pts, pts[1:])):
        raise SystemExit(f"{path.name}: 프레임 간격이 고르지 않다")
    if sound:
        a = next(s for s in d if s["codec_type"] == "audio")
        if abs(float(a["duration"]) - float(v["duration"])) > .03:
            raise SystemExit(f"{path.name}: 영상 {v['duration']}초와 소리 {a['duration']}초의 길이가 다르다")
