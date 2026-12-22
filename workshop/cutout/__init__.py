"""그래픽이나 효과가 연주자 뒤로 들어가는 구간의 마스크를 만든다. 이미 만든 프레임은 다시 쓴다."""
import json
import os
import subprocess as sp
import tempfile
from collections import defaultdict
from pathlib import Path

from ..engine.song import CACHE, HOME, RATE, cadence, digest, file_digest, frame_at

SOURCE = Path(__file__).with_name("cutout.swift")


def tool():
    out = CACHE / "bin" / f"cutout-{file_digest(SOURCE)[:12]}"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(f"{out.name}.{os.getpid()}")
        sp.run(["swiftc", "-O", "-suppress-warnings", str(SOURCE), "-o", str(tmp)], check=True)
        tmp.rename(out)
    return out


def boxes(song, who):
    """[x, y, 너비, 높이] 목록. 계획의 players가 작품의 players.json보다 먼저다."""
    p = {**song.players.get(who, {}), **(song.plan.get("players") or {}).get(who, {})}
    if not p.get("cut"):
        raise SystemExit(f"players.json의 {who}에 cut이 없다. 예: \"cut\": [[0, 100, 600, 980]]")
    return p["cut"]


def plain(song, who):
    return CACHE / "masks" / f"{who}-{digest(boxes(song, who), file_digest(SOURCE))[:10]}"


def folder(song, who):
    """화면에 쓰는 마스크. 계획의 mend로 고친 연주자는 따로 둔다."""
    if not any(m["who"] == who for m in song.plan.get("mend", [])):
        return plain(song, who)
    from . import mend
    return CACHE / "masks" / f"{who}-{digest(plain(song, who).name, mend.key(song, who))[:10]}-mend"


def spans(song):
    """마스크가 필요한 구간: behind 그래픽과 계획의 cutout."""
    rows = [(l["at"], l["end"], l["who"]) for l in song.plan.get("layers", []) if l.get("depth") == "behind" and l.get("who")]
    rows += [(c["at"], c["end"], c["who"]) for c in song.plan.get("cutout", [])]
    return [(a, b, w) for a, b, who in rows for w in ([who] if isinstance(who, str) else who)]


def needed(song, span=None):
    """연주자와 원본 파일마다 화면에 실제로 나오는 프레임."""
    shots = [(frame_at(s["at"]), s.get("fps", song.plan.get("fps", 24))) for s in song.plan["shots"]]
    want = defaultdict(set)
    for a, b, who in spans(song):
        a, b = max(0, frame_at(a)), min(song.frames, frame_at(b))
        if span:
            a, b = max(a, span[0]), min(b, span[1])
        for n in range(a, b):
            at, fps = next(s for s in reversed(shots) if s[0] <= n)
            shown, start = max(at, cadence(n, fps)), 0
            for p in song.parts:
                size = p["lastFrame"] - p["firstFrame"]
                if shown < start + size:
                    want[who, p["path"], p["number"]].add((p["firstFrame"] + shown - start, shown))
                    break
                start += size
    return want


def prepare(song, span=None, quiet=False):
    """없는 마스크만 만들고 확인이 필요한 시각을 돌려준다."""
    want = needed(song, span)
    odd = separate(song, want, quiet)
    for who in {w for w, _, _ in want}:
        if folder(song, who) != plain(song, who):
            from . import mend
            mend.apply(song, who, plain(song, who), folder(song, who), sorted((number, n, shown) for (w, _, number), rows in want.items() if w == who for n, shown in rows), quiet)
    return odd


def separate(song, want, quiet):
    runs, clock = [], {}
    for (who, path, number), frames in want.items():
        out = plain(song, who) / f"{number:02d}"
        todo = sorted(n for n, _ in frames if not (out / f"{n:06d}.png").exists())
        clock.update({(who, number, n): shown / RATE for n, shown in frames})
        if todo:
            runs.append({"file": path, "who": who, "out": str(out), "boxes": boxes(song, who), "frames": todo, "number": number})
    if not runs:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".json", dir=CACHE) as f:
        json.dump({"runs": runs}, f)
        f.flush()
        r = sp.run([str(tool()), f.name], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr.strip() or "인물 분리에 실패했다")
    rows = [(w, int(n), int(area)) for w, n, area in (x.split() for x in r.stdout.splitlines())]
    odd = []
    for run in runs:
        mine = [(n, area) for w, n, area in rows if w == run["who"] and n in set(run["frames"])]
        usual = sorted(a for _, a in mine)[len(mine) // 2]
        odd += [(run["who"], clock[run["who"], run["number"], n], area / max(1, usual)) for n, area in mine if not .6 < area / max(1, usual) < 1.6]
    if not quiet:
        print(f"{song.id}: 마스크 {len(rows)}장")
        for who in {o[0] for o in odd}:
            print(f"  확인할 시각 {who}: " + ", ".join(sorted({f"{t:.1f}" for w, t, _ in odd if w == who}, key=float)))
    return odd
