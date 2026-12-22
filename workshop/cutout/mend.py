"""인물 마스크에서 사라진 가는 부분을 살리고 잘못 붙은 배경을 지운다. 계획의 mend를 읽는다.

    "mend": [{
      "who": "trumpet", "at": 2.9, "end": 8.8, "ref": 2.9,
      "track": {"horn": {"line": [[219, 600], [225, 583], [238, 569]], "width": 5, "reach": 25},
                "tip":  {"line": [[154, 562], [179, 567]], "width": 4, "reach": 6, "after": "horn"}},
      "erase": [{"area": [[180, 510], [180, 620], [300, 640], [500, 500]]}],
      "add":   [{"line": [[154, 563], [211, 577]], "width": 6}, {"area": [[399, 588], [452, 584], [440, 650]], "with": "horn"}]
    }]

who는 players.json의 키다. 새 형식에서는 P01 같은 사람 ID를 적는다.
좌표는 원본 1920×1080이고 ref 시각의 화면에서 잰다. 카메라가 움직이거나 확대돼도 그대로 맞는다.
  track   따라갈 무늬. 악기의 테두리처럼 움직이지 않는 배경과 구분되는 선을 고른다. reach는 찾을 거리(픽셀),
          after는 먼저 찾은 무늬의 이동에서 이어서 찾으라는 뜻이다
  erase   지울 곳. add보다 먼저 적용한다
  add     더할 곳. line은 점을 부드럽게 잇는 선, area는 다각형. 화면에는 늘 그 순간의 원본이 보인다
  with    따라갈 무늬 이름. 적지 않으면 가까운 무늬일수록 많이 따르고, null이면 움직이지 않는다
"""
import json
import os
import subprocess as sp
from functools import cache as memo
from pathlib import Path

import cv2 as cv
import numpy as np

from ..engine.song import CACHE, FFMPEG, RATE, big_file, digest, file_digest, frame_at

FINE = 4                  # 이 배수로 크게 그린 뒤 줄여 경계를 매끄럽게 한다
SURE = .5                 # 무늬가 이보다 덜 맞으면 확인할 시각으로 알린다


def specs(song, who):
    return [m for m in song.plan.get("mend", []) if m["who"] == who]


def key(song, who):
    """마스크 폴더 이름에 넣을 값. 고친 내용이나 원본이 바뀌면 새로 만든다."""
    return [specs(song, who), [[big_file(p["path"]), p["firstFrame"], p["lastFrame"]] for p in song.parts], file_digest(__file__)]


def source(song, shown):
    """곡의 프레임 번호가 가리키는 원본 파일과 프레임."""
    for p in song.parts:
        size = p["lastFrame"] - p["firstFrame"]
        if shown < size:
            return p, p["firstFrame"] + shown
        shown -= size
    raise SystemExit("곡 길이를 넘은 시각이다")


def frames(path, first, count, box=(0, 0, 1920, 1080), pix="gray"):
    """원본의 연속 프레임을 한 장씩 읽는다."""
    x, y, w, h = box
    depth = 3 if pix == "bgr24" else 1
    cmd = [FFMPEG, "-nostdin", "-v", "error", "-ss", f"{max(0, (first - .5) / RATE):.6f}", "-i", str(path), "-frames:v", str(count),
           "-vf", f"crop={w}:{h}:{x}:{y}:exact=1", "-fps_mode", "passthrough", "-pix_fmt", pix, "-f", "rawvideo", "-"]
    with sp.Popen(cmd, stdout=sp.PIPE) as p:
        for _ in range(count):
            b = p.stdout.read(w * h * depth)
            if len(b) < w * h * depth:
                raise SystemExit(f"원본을 읽지 못했다: {path}")
            yield np.frombuffer(b, np.uint8).reshape((h, w, 3) if depth == 3 else (h, w))


def smooth_line(points, steps=10):
    """점을 모두 지나는 곡선."""
    p = np.array(points, float)
    if len(p) < 3:
        return p
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    k = np.linspace(0, 1, steps, endpoint=False)[:, None]
    rows = [.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k ** 2 + (3 * b - a - 3 * c + d) * k ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack([*rows, p[-1:]])


def paint(shapes, move, box):
    """도형을 0..1로 덮은 정도. move(도형, 점)은 옮긴 점을 돌려준다."""
    x, y, w, h = box
    big = np.zeros((h * FINE, w * FINE), np.uint8)
    for s in shapes:
        pts = move(s, np.array(s.get("line") or s["area"], float))
        pts = smooth_line(pts) if "line" in s else pts
        q = np.int32(np.round((pts - [x, y]) * FINE * 8))
        if "line" in s:
            cv.polylines(big, [q], False, 255, max(1, round(s.get("width", 4) * FINE)), cv.LINE_AA, 3)
        else:
            cv.fillPoly(big, [q], 255, cv.LINE_AA, 3)
    return cv.resize(big, (w, h), interpolation=cv.INTER_AREA).astype(np.float32) / 255


def around(points, pad):
    p = np.vstack(points)
    x0, y0 = np.maximum(0, np.floor(p.min(0) - pad)).astype(int)
    x1, y1 = np.minimum([1920, 1080], np.ceil(p.max(0) + pad)).astype(int)
    return int(x0), int(y0), int(x1 - x0), int(y1 - y0)


def order(track):
    done = []
    while len(done) < len(track):
        ready = [n for n, t in track.items() if n not in done and (not t.get("after") or t["after"] in done)]
        if not ready:
            raise SystemExit("mend.track의 after가 서로를 가리키거나 없는 이름이다")
        done += ready
    return done


def detail(image):
    f = image.astype(np.float32)
    return f - cv.GaussianBlur(f, (0, 0), 3.7)


@memo
def _follow(cache, spec_text, parts_text):
    """구간의 모든 원본 프레임에서 무늬가 움직인 거리. 일부만 볼 때와 전체를 만들 때 값이 같도록 늘 구간 전체를 잰다."""
    m, parts = json.loads(spec_text), json.loads(parts_text)
    out = Path(cache) / f"{digest(m['track'], m.get('ref', m['at']), parts, file_digest(__file__))[:16]}.json"
    if out.exists():
        d = json.loads(out.read_text())
        return d["names"], np.array(d["moves"]), np.array(d["scores"])
    track, names = m["track"], order(m["track"])
    far = sum(t.get("reach", 20) for t in track.values()) + 4
    box = around([np.array(t["line"], float) for t in track.values()], far + 14)
    ref = detail(next(frames(*parts["ref"], 1, box)))
    spots = {}
    for n in names:
        weight = paint([track[n]], lambda s, p: p, box)
        x, y, w, h = cv.boundingRect((weight > .02).astype(np.uint8))
        spots[n] = (x, y, w, h, weight[y:y + h, x:x + w], ref[y:y + h, x:x + w])

    def find(live, n, seed):
        x, y, w, h, weight, look = spots[n]
        r, (a, b) = int(track[n].get("reach", 20)), np.rint(seed).astype(int)
        x0, y0 = max(0, x + a - r), max(0, y + b - r)
        cut = live[y0:y + b + h + r, x0:x + a + w + r]
        if cut.shape[0] < h or cut.shape[1] < w:
            return seed, 0.
        c = cv.matchTemplate(cut, look, cv.TM_CCORR_NORMED, mask=weight)
        gy, gx = np.mgrid[:c.shape[0], :c.shape[1]]
        c = c - .15 * ((gx + x0 - x - seed[0]) ** 2 + (gy + y0 - y - seed[1]) ** 2) / (r + 1) ** 2    # 비슷하면 가까운 쪽
        v, u = np.unravel_index(c.argmax(), c.shape)

        def finer(z, i):
            if not 0 < i < len(z) - 1:
                return 0.
            low, mid, high = z[i - 1:i + 2]
            return float((low - high) / (2 * (low - 2 * mid + high) - 1e-7))
        return np.array([x0 - x + u + finer(c[v], u), y0 - y + v + finer(c[:, u], v)]), float(c[v, u])
    moves, scores = [], []
    for path, first, count in parts["runs"]:
        for image in frames(path, first, count, box):
            live, at, sure = detail(image), {}, []
            for n in names:
                at[n], score = find(live, n, at.get(track[n].get("after"), np.zeros(2)))
                sure.append(score)
            moves.append([at[n] for n in names])
            scores.append(sure)
    z = np.array(moves)
    for width in (np.median, lambda q, axis: (q[0] + 2 * q[1] + q[2]) / 4):        # 한 장만 튄 값을 없애고 잔떨림을 줄인다
        pad = np.pad(z, ((1, 1), (0, 0), (0, 0)), mode="edge")
        z = width(np.stack([pad[:-2], pad[1:-1], pad[2:]]), axis=0)
    z, scores = z.round(3), np.round(scores, 3)        # 저장한 값을 다시 읽을 때와 같게 한다
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(f"{out.name}.{os.getpid()}")
    tmp.write_text(json.dumps({"names": names, "moves": z.tolist(), "scores": scores.tolist()}))
    tmp.rename(out)
    return names, z, scores


def follow(song, m):
    a, b = max(0, frame_at(m["at"])), min(song.frames, frame_at(m["end"]))
    if a >= b:
        raise SystemExit(f"mend {m['who']}: end가 at보다 늦고 곡 안에 있어야 한다")
    if not m.get("track"):
        return a, b, [], np.zeros((b - a, 0, 2)), np.ones((b - a, 0))
    p, n = source(song, frame_at(m.get("ref", m["at"])))
    runs, at = [], a
    while at < b:
        q, first = source(song, at)
        count = min(b - at, q["lastFrame"] - first)
        runs.append([q["path"], first, count])
        at += count
    parts = {"ref": [p["path"], n], "runs": runs, "files": [big_file(q["path"]) for q in song.parts]}
    return a, b, *_follow(str(CACHE / "mend"), json.dumps(m), json.dumps(parts))


def mover(m, names, moves):
    """도형의 점을 가까운 무늬를 따라 옮긴다."""
    middle = np.array([np.mean(np.array(m["track"][n]["line"], float), 0) for n in names]).reshape(-1, 2)

    def move(shape, pts):
        if not len(names) or ("with" in shape and shape["with"] is None):
            return pts
        if shape.get("with"):
            if shape["with"] not in names:
                raise SystemExit(f"mend: with에 적은 무늬가 track에 없다: {shape['with']}")
            return pts + moves[names.index(shape["with"])]
        w = 1 / (((pts[:, None] - middle[None]) ** 2).sum(2) + 25)
        return pts + (w[:, :, None] * moves[None]).sum(1) / w.sum(1)[:, None]
    return move


def fix(mask, m, names, moves):
    move, mask = mover(m, names, moves), mask.copy()
    for kind in ("erase", "add"):
        shapes = m.get(kind, [])
        if not shapes:
            continue
        box = around([move(s, np.array(s.get("line") or s["area"], float)) for s in shapes], 4 + max(s.get("width", 4) for s in shapes))
        x, y, w, h = box
        if w <= 0 or h <= 0:
            continue
        k, part = paint(shapes, move, box), mask[y:y + h, x:x + w].astype(np.float32)
        mask[y:y + h, x:x + w] = np.round(part * (1 - k) if kind == "erase" else np.maximum(part, 255 * k))
    return mask


def apply(song, who, plain, out, wanted, quiet=False):
    """plain의 마스크를 고쳐 out에 놓는다. 고칠 구간 밖의 프레임은 그대로 연결한다. wanted: [(원본 번호, 원본 프레임, 곡 프레임)]"""
    todo = [w for w in wanted if not (out / f"{w[0]:02d}" / f"{w[1]:06d}.png").exists()]
    if not todo:
        return
    runs = [(m, *follow(song, m)) for m in specs(song, who)]
    for number, n, shown in todo:
        src, dest = (d / f"{number:02d}" / f"{n:06d}.png" for d in (plain, out))
        dest.parent.mkdir(parents=True, exist_ok=True)
        mine = [(m, names, moves[shown - a]) for m, a, b, names, moves, _ in runs if a <= shown < b]
        tmp = dest.with_name(f"{dest.stem}.{os.getpid()}.png")
        if mine:
            mask = cv.imread(str(src), cv.IMREAD_GRAYSCALE)
            for m, names, moves in mine:
                mask = fix(mask, m, names, moves)
            cv.imwrite(str(tmp), mask)
        else:
            os.link(src, tmp)
        tmp.replace(dest)
    if not quiet:
        for m, a, _, names, _, scores in runs:
            for i, name in enumerate(names):
                low = sorted({f"{(a + k) / RATE:.1f}" for k in np.flatnonzero(scores[:, i] < SURE)}, key=float)
                if low:
                    print(f"  mend에서 확인할 시각 {who}/{name}: " + ", ".join(low[:12]) + (f" 등 {len(low)}곳" if len(low) > 12 else ""))


def view(song, times, dest, who=None, box=None):
    """왼쪽은 원본과 mend의 도형, 오른쪽은 오려 낸 결과. 눈금은 원본 좌표라서 그대로 계획에 적을 수 있다."""
    from . import folder, prepare, spans
    from ..engine.song import cadence
    shots = [(frame_at(s["at"]), s.get("fps", song.plan.get("fps", 24))) for s in song.plan["shots"]]
    rows = []
    for t in times:
        f = min(song.frames - 1, max(0, frame_at(t)))
        at, fps = next(s for s in reversed(shots) if s[0] <= f)
        shown = max(at, cadence(f, fps))
        people = sorted({w for a, b, w in spans(song) if frame_at(a) <= f < frame_at(b) and who in (None, w)})
        if not people:
            print(f"{t:g}초: 오려 낸 {who or '인물'}을 쓰지 않는 시각이다")
        else:
            prepare(song, (f, f + 1), quiet=True)
        for w in people:
            p, n = source(song, shown)
            path = folder(song, w) / f"{p['number']:02d}" / f"{n:06d}.png"
            if not path.exists():
                print(f"{t:g}초: {w}의 마스크를 만들지 않는 시각이다. visible이 false이거나 cut이 비어 있다")
                continue
            mask = cv.imread(str(path), cv.IMREAD_GRAYSCALE)
            ys, xs = np.nonzero(mask > 40)
            near = box or (around([np.stack([xs, ys], 1)], 12) if len(xs) else (0, 0, 1920, 1080))
            x, y, width, height = (int(v) for v in near)
            x, y = max(0, x), max(0, y)
            width, height = min(1920 - x, width), min(1080 - y, height)
            k = 900 / width
            size = (900, round(height * k))
            image = next(frames(p["path"], n, 1, pix="bgr24"))[y:y + height, x:x + width]
            alpha = (mask[y:y + height, x:x + width] / 255.)[..., None]
            cut = np.uint8(image * alpha + np.array([200, 60, 230]) * (1 - alpha))
            a, b = (cv.resize(np.ascontiguousarray(i), size, interpolation=cv.INTER_CUBIC) for i in (image, cut))
            a = cv.convertScaleAbs(a, alpha=1.25, beta=12)
            for m in specs(song, w):
                lo, hi, names, moves, _ = follow(song, m)
                if not lo <= shown < hi:
                    continue
                move = mover(m, names, moves[shown - lo])
                for shapes, color in ((m.get("erase", []), (80, 80, 255)), (m.get("add", []), (60, 230, 255)), ([{**m["track"][n], "with": n} for n in names], (255, 220, 60))):
                    for s in shapes:
                        pts = move(s, np.array(s.get("line") or s["area"], float))
                        pts = smooth_line(pts) if "line" in s else pts
                        cv.polylines(a, [np.int32(np.round((pts - [x, y] + .5) * k * 8))], "area" in s and "line" not in s, color, 1, cv.LINE_AA, 3)
            step = next(s for s in (10, 20, 50, 100, 200) if width / s <= 14)
            for picture in (a, b):
                for v in range(-(-x // step) * step, x + width, step):
                    cv.line(picture, (round((v - x) * k), 0), (round((v - x) * k), 8), (255, 255, 255), 1)
                    cv.putText(picture, str(v), (round((v - x) * k) + 3, 12), cv.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1, cv.LINE_AA)
                for v in range(-(-y // step) * step, y + height, step):
                    cv.line(picture, (0, round((v - y) * k)), (8, round((v - y) * k)), (255, 255, 255), 1)
                    cv.putText(picture, str(v), (11, round((v - y) * k) + 4), cv.FONT_HERSHEY_SIMPLEX, .4, (255, 255, 255), 1, cv.LINE_AA)
            cv.putText(a, f"{w} {t:g}s", (60, size[1] - 14), cv.FONT_HERSHEY_SIMPLEX, .7, (255, 255, 255), 2, cv.LINE_AA)
            rows.append(np.hstack([a, np.full((size[1], 8, 3), 255, np.uint8), b]))
    if not rows:
        return None
    dest.parent.mkdir(parents=True, exist_ok=True)
    cv.imwrite(str(dest), np.vstack([r for q in rows for r in (q, np.full((8, q.shape[1], 3), 255, np.uint8))][:-1]), [cv.IMWRITE_JPEG_QUALITY, 92])
    return dest
