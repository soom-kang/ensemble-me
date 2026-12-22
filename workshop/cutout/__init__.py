"""그래픽이나 효과가 연주자 뒤로 들어가는 구간의 마스크를 만든다. 이미 만든 프레임은 다시 쓴다."""
import json
import os
import subprocess as sp
import tempfile
from collections import defaultdict
from pathlib import Path

from ..engine.song import CACHE, PROJECT, RATE, big_file, cadence, digest, file_digest, frame_at

SOURCE = Path(__file__).with_name("cutout.swift")


def tool():
    out = CACHE / "bin" / f"cutout-{file_digest(SOURCE)[:12]}"
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(f"{out.name}.{os.getpid()}")
        sp.run(["swiftc", "-O", "-suppress-warnings", str(SOURCE), "-o", str(tmp)], check=True)
        tmp.rename(out)
    return out


def seats(song, who):
    """자리가 바뀌는 곳마다 나눈 (시작, 끝, 상자 목록). 곡 프레임 번호이고 끝은 넣지 않는다. 상자는 [x, y, 너비, 높이]다.

    계획의 spans, 계획의 players, 작품의 players.json 순으로 앞선다. visible: false는 그보다 뒤에 있는 값을 모두 끈다.
    더 앞선 곳에 cut을 적은 구간은 다시 보이는 것으로 본다.
    보이지 않거나 cut을 비운 구간의 상자 목록은 비어 있고, cut을 적지 않은 구간은 None이다.
    """
    own = (song.plan.get("players") or {}).get(who, {})
    clip = lambda t: min(song.frames, max(0, frame_at(t)))
    moves = [(clip(s["from"]), clip(s["to"]), s) for s in own.get("spans", [])]
    edges = sorted({0, song.frames, *(n for a, b, _ in moves for n in (a, b))})
    out = []
    for a, b in zip(edges, edges[1:]):
        p = {}
        for row in (song.players.get(who, {}), own, next((s for lo, hi, s in moves if lo <= a < hi), {})):
            p = {"visible": False} if row.get("visible") is False else {**p, **row}
        cut = p.get("cut", [] if p.get("visible") is False else None)
        out.append((a, b, cut if cut is None else tuple(map(tuple, cut))))
    return out


def plain(song, who):
    """Run, 원본과 구간, 사람, 자리, 도구가 모두 같을 때만 같은 폴더를 쓴다. 안의 구성은 엔진의 mask.h와 같다."""
    parts = [[p["number"], p["file"], *big_file(p["path"]), p["firstFrame"], p["lastFrame"]] for p in song.parts]
    return CACHE / "masks" / f"{who}-{digest(os.path.relpath(song.root, PROJECT), parts, seats(song, who), file_digest(SOURCE))[:16]}"


def folder(song, who):
    """화면에 쓰는 마스크. 계획의 mend로 고친 연주자는 따로 둔다."""
    if not any(m["who"] == who for m in song.plan.get("mend", [])):
        return plain(song, who)
    from . import mend
    return CACHE / "masks" / f"{who}-{digest(plain(song, who).name, mend.key(song, who))[:16]}-mend"


def spans(song):
    """마스크가 필요한 구간: behind 그래픽과 계획의 cutout."""
    rows = [(l["at"], l["end"], l["who"]) for l in song.plan.get("layers", []) if l.get("depth") == "behind" and l.get("who")]
    rows += [(c["at"], c["end"], c["who"]) for c in song.plan.get("cutout", [])]
    return [(a, b, w) for a, b, who in rows for w in ([who] if isinstance(who, str) else who)]


def needed(song, span=None):
    """연주자, 원본 파일, 상자 목록마다 화면에 실제로 나오는 프레임. 마스크가 없는 자리는 뺀다."""
    shots = [(frame_at(s["at"]), s.get("fps", song.plan.get("fps", 24))) for s in song.plan["shots"]]
    want = defaultdict(set)
    for a, b, who in spans(song):
        places = seats(song, who)
        a, b = max(0, frame_at(a)), min(song.frames, frame_at(b))
        if span:
            a, b = max(a, span[0]), min(b, span[1])
        for n in range(a, b):
            at, fps = next(s for s in reversed(shots) if s[0] <= n)
            shown, start = max(at, cadence(n, fps)), 0
            cut = next(c for lo, hi, c in places if lo <= shown < hi)
            if cut is None:
                raise SystemExit(f"{song.id} {shown / RATE:.1f}초: {who}의 cut이 없다. players.json이나 계획의 players에 적는다. 예: \"cut\": [[0, 100, 600, 980]]. 오려 내지 않을 사람은 []로 비운다")
            if not cut:
                continue
            for p in song.parts:
                size = p["lastFrame"] - p["firstFrame"]
                if shown < start + size:
                    want[who, p["path"], p["number"], cut].add((p["firstFrame"] + shown - start, shown))
                    break
                start += size
    return want


def prepare(song, span=None, quiet=False):
    """없는 마스크만 만들고 확인이 필요한 시각을 돌려준다."""
    want = needed(song, span)
    odd = separate(song, want, quiet)
    for who in {w for w, *_ in want}:
        if folder(song, who) != plain(song, who):
            from . import mend
            mend.apply(song, who, plain(song, who), folder(song, who), sorted((number, n, shown) for (w, _, number, _), rows in want.items() if w == who for n, shown in rows), quiet)
    return odd


def separate(song, want, quiet):
    runs, clock = [], []        # 작업 번호는 두 목록의 순서다. 넓이도 이 번호로 돌려받는다
    for (who, path, number, cut), frames in want.items():
        out = plain(song, who) / f"{number:02d}"
        todo = {n: shown / RATE for n, shown in sorted(frames) if not (out / f"{n:06d}.png").exists()}
        if todo:
            runs.append({"id": len(runs), "file": path, "who": who, "out": str(out), "boxes": cut, "frames": list(todo)})
            clock.append(todo)
    if not runs:
        return []
    with tempfile.NamedTemporaryFile("w", suffix=".json", dir=CACHE) as f:
        json.dump({"runs": runs}, f)
        f.flush()
        r = sp.run([str(tool()), f.name], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr.strip() or "인물 분리에 실패했다")
    rows = [tuple(map(int, x.split())) for x in r.stdout.splitlines()]
    odd = []
    for run in runs:
        mine = [(n, area) for i, n, area in rows if i == run["id"]]
        usual = sorted(a for _, a in mine)[len(mine) // 2]
        odd += [(run["who"], clock[run["id"]][n], area / max(1, usual)) for n, area in mine if not .6 < area / max(1, usual) < 1.6]
    if not quiet:
        print(f"{song.id}: 마스크 {len(rows)}장")
        for who in {o[0] for o in odd}:
            print(f"  확인할 시각 {who}: " + ", ".join(sorted({f"{t:.1f}" for w, t, _ in odd if w == who}, key=float)))
    return odd
