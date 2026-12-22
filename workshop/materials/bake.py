"""그래픽 층을 준비한다. 바뀐 그래픽만 다시 만든다.

src는 다음 중 하나다.
  gfx/title.tsx 또는 gfx/title   React 그림. "name"을 쓰면 내보낸 이름을 고른다
  @workshop/retro               제작실의 재료를 그대로 쓴다("name" 필요)
  gfx/sequence/                 cels.json([[프레임, 파일], ...]) 또는 번호가 붙은 PNG·SVG
  gfx/art.png, gfx/art.svg      한 장
"""
import concurrent.futures as cf
import json
import os
import subprocess as sp
from functools import cache as memo
from pathlib import Path

from ..engine.song import CACHE, HOME, PROJECT, RATE, big_file, cadence, digest, file_digest, frame_at

HERE = Path(__file__).resolve().parent
IMAGES = (".png", ".svg")


def chrome():
    for d in (Path("/Applications"), Path.home() / "Applications"):
        p = d / "Google Chrome.app/Contents/MacOS/Google Chrome"
        if p.exists():
            return str(p)
    raise SystemExit("Google Chrome이 필요하다: https://www.google.com/chrome/")


@memo
def installed():
    """글꼴 이름과 파일. 같은 이름의 글꼴이 바뀌면 그래픽도 다시 확인해야 한다."""
    rows = sp.run(["fc-list", "--format", "%{family}|%{fullname}|%{postscriptname}|%{file}\n"], capture_output=True, text=True).stdout.splitlines()
    out = {}
    for r in rows:
        *names, path = r.split("|")
        for n in ",".join(names).split(","):
            out.setdefault(n, path)
    return out


def glyphs(song):
    """글자 외곽선 파일. 곡이나 작품 폴더의 fonts.json으로 글꼴을 더할 수 있다."""
    names = json.loads((HERE / "fonts.json").read_text())
    for p in (song.root / "fonts.json", song.dir / "fonts.json"):
        if p.exists():
            names.update(json.loads(p.read_text()))
    files = {n: big_file(installed()[ps]) for n, ps in names.items() if ps in installed()}
    key = digest(names, files, file_digest(HERE / "glyphs.swift"))[:16]
    out = CACHE / "glyphs" / f"{key}.json"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tool, spec, tmp = (out.with_suffix(f".{x}{os.getpid()}") for x in ("tool", "fonts", "tmp"))
        spec.write_text(json.dumps(names))
        sp.run(["swiftc", "-O", "-suppress-warnings", str(HERE / "glyphs.swift"), "-o", str(tool)], check=True)
        sp.run([str(tool), str(spec), str(tmp)], check=True)
        tmp.rename(out)
        tool.unlink(), spec.unlink()
    return out


def exposures(a, b, fps):
    """곡 전체의 24fps 격자에 맞춘 그림 교체 시각. 영상과 그래픽이 같은 프레임에서 바뀐다."""
    return [n for n in range(a, b) if n == a or cadence(n, fps) == n]


def module(song, src):
    if src.startswith("@workshop/"):
        base = HERE / src.split("/", 1)[1]
    else:
        base = song.dir / src
    for p in (base, base.with_name(base.name + ".tsx"), base.with_name(base.name + ".jsx")):
        if p.is_file() or p.is_dir():
            return p.resolve()
    raise SystemExit(f"그래픽을 찾을 수 없다: {src}")


def ready_made(path, a, b, fps):
    if path.is_file():
        return [[a, str(path)]]
    if (path / "cels.json").exists():
        return [[a + n, str(path / f) if f else ""] for n, f in json.loads((path / "cels.json").read_text())]
    files = sorted((p for p in path.iterdir() if p.suffix in IMAGES), key=lambda p: (int("".join(filter(str.isdigit, p.stem)) or 0), p.name))
    if not files:
        raise SystemExit(f"그림이 없다: {path}")
    return [[n, str(files[min(i, len(files) - 1)])] for i, n in enumerate(exposures(a, b, fps))]


def run(jobs, letters, size):
    if not jobs:
        return []
    spec = {"glyphs": str(letters), "cache": str(CACHE / "gfx"), "jobs": jobs, "size": size, "chrome": chrome() if any(j["engine"] == "chrome" for j in jobs) else ""}
    r = sp.run(["node", str(HERE / "bake.mjs")], input=json.dumps(spec), capture_output=True, text=True, cwd=PROJECT)
    if r.returncode:
        text = r.stderr.split("Error: ", 1)[-1]
        raise SystemExit("그래픽을 만들지 못했다: " + "\n".join(text.splitlines()[:14]))
    return json.loads(r.stdout[r.stdout.index("["):])


def credit(song, value, where):
    """층의 credit이 가리킨 사람과 악기를 명단의 표기로 바꾼다. 화면에서 보호할 who, 따를 소리인 follow와는 별개다."""
    who, name = (value.get("who"), value.get("instrument")) if isinstance(value, dict) else (value, None)
    if not isinstance(value, dict) or who not in song.music.credits:
        raise SystemExit(f'{where}: 이 곡에서 표기할 수 있는 사람이 아니다: {who}. {{"who": "P01", "instrument": "Guitar"}}처럼 적고 songs.json의 players와 plan.credits를 확인한다')
    person = song.players[who]
    if name and name not in person["instruments"]:
        raise SystemExit(f"{where}: {who}의 instruments에 없는 표기다: {name}")
    return {"who": who, "name": person["label"], **({"role": name} if name else {})}


def prepare(song, size, span=None):
    (CACHE / "gfx").mkdir(parents=True, exist_ok=True)
    out, keys, jobs = [], [], []
    m = song.map
    for i, l in enumerate(song.plan.get("layers", [])):
        a, b, fps = max(0, frame_at(l["at"])), min(song.frames, frame_at(l["end"])), l.get("fps", 24)
        if a >= b:
            raise SystemExit(f"layers[{i}] {l['src']}: 곡 범위를 벗어났다")
        named = credit(song, l["credit"], f"{song.id} plan.layers[{i}] {l['src']} credit") if song.format == 2 and l.get("credit") is not None else None
        path = module(song, l["src"])
        row = {**l, "atFrame": a, "endFrame": b, "cels": []}
        out.append(row)
        if path.is_dir() or path.suffix in IMAGES:
            row["cels"] = ready_made(path, a, b, fps)
            keys.append(digest([[n - a, file_digest(f) if f else ""] for n, f in row["cels"]]))
            continue
        t0, t1 = a / RATE, b / RATE
        if song.format == 2:            # follow가 고른 사건과 귀가 확인한 박만 넘긴다. 시각은 엔진과 어긋나지 않게 반올림하지 않는다
            seconds = lambda n: n / RATE
            cue = {"format": 2, "dur": seconds(b - a), "at": t0, **song.music.cue(l.get("follow"), t0, t1), "props": l.get("props", {}), **({"credit": named} if named else {})}
        else:                           # 옛 형식은 자릿수와 항목 순서까지 그대로 두어 이미 만든 그림을 다시 쓴다
            seconds = lambda n: round(n / RATE, 5)
            near = lambda xs: [round(t - t0, 4) for t in xs if t0 - .6 <= t <= t1 + .1]
            cue = {"dur": round(t1 - t0, 4), "at": round(t0, 4), "hits": [{**{k: v for k, v in h.items() if k in ("who", "strength")}, "t": round(h["t"] - t0, 4)} for h in m.get("hits", []) if t0 - .6 <= h["t"] <= t1 + .1],
                   "beats": near(m.get("beats", [])), "downbeats": near(m.get("downbeats", [])), "props": l.get("props", {})}
        all_frames = exposures(a, b, fps)
        frames = [[k, seconds(n - a), n] for k, n in enumerate(all_frames) if not span or (k + 1 == len(all_frames) or all_frames[k + 1] > span[0]) and n < span[1]]
        keys.append(None)
        jobs.append({"id": i, "src": str(path), "name": l.get("name"), "engine": l.get("engine", "svg"), "fps": fps, "cue": cue, "frames": frames})
    groups = [[j for j in jobs if j["engine"] == "chrome"]] + [g for k in range(6) if (g := [j for j in jobs if j["engine"] != "chrome"][k::6])]
    letters = glyphs(song) if jobs else None
    with cf.ThreadPoolExecutor(7) as pool:
        for group in pool.map(lambda g: run(g, letters, size), groups):
            for r in group:
                fonts = sorted({installed()[s] for s in r["strings"] if s in installed()})
                keys[r["id"]] = digest(r["key"], [big_file(f) for f in fonts])
                out[r["id"]]["cels"] = r["cels"]
    return out, keys
