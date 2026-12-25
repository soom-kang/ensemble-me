#!/usr/bin/env python3
"""합주 제작실의 명령. 사용법은 workshop/README.md를 본다."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "workshop"

from . import cutout  # noqa: E402
from .engine import whole  # noqa: E402
from .engine.song import Song  # noqa: E402


def still(a):
    s = Song(a.song)
    if a.layers is not None:
        rows, per = s.moments(a.layers, a.start or 0, a.stop), 24
        if not rows:
            raise SystemExit("조건에 맞는 그래픽이 없다")
        print(f"{s.id}: 그래픽이 나오는 순간 {len(rows)}장")
        for i in range(0, len(rows), per):
            part = rows[i:i + per]
            name = s.dir / "stills" / f"layers_{part[0][0]:.1f}-{part[-1][0]:.1f}.jpg"
            print(s.still([t for t, _ in part], a.size or 360, name, a.columns or 4, [f"{t:.2f}  {x}" for t, x in part]))
        return
    if a.strip:
        lo, hi, n = a.strip.split(":")
        n = int(n)
        times = [float(lo) + (float(hi) - float(lo)) * i / max(1, n - 1) for i in range(n)]
    else:
        times = a.at
    size = a.size or (720 if len(times) == 1 else 360)
    name = a.out or s.dir / "stills" / ("_".join(f"{t:g}" for t in times[:1] + times[-1:] * (len(times) > 1)) + f"_{size}.jpg")
    print(s.still(times, size, Path(name).resolve(), a.columns))


def render(a):
    s = Song(a.song)
    if a.size == 1080 and not whole.is_dev(s.dir):
        raise SystemExit("1080p 영상은 전편 승인 뒤 assemble --final로 만든다. 화면 확인은 still --size 1080을 쓴다")
    s.render(a.size, a.start, a.stop, a.force)


def bake(a):
    s = Song(a.song)
    layers, _ = s.layers(a.size)
    print(f"{s.id}: 그래픽 {len(layers)}개, 그림 {sum(len(l['cels']) for l in layers)}장")


def cut(a):
    t, s = time.time(), Song(a.song)
    if a.at:
        from .cutout import mend
        name = Path(a.out) if a.out else s.dir / "stills" / f"cutout_{a.at[0]:g}{f'-{a.at[-1]:g}' if len(a.at) > 1 else ''}.jpg"
        print(mend.view(s, a.at, name.resolve(), a.who, a.box) or "")
        return
    cutout.prepare(s)
    print(f"{time.time() - t:.1f}초")


def make_map(a):
    from .music import map as m
    root = Path(a.root).resolve()
    if a.step == "prepare":
        out, index = m.prepare(root, a.songs)
        print(f"{len(index)}개 → {out}")
    else:
        m.measure(root, a.songs)


def assemble(a):
    if a.final:
        whole.final(a.root, a.jobs)
    else:
        whole.preview(a.root, a.size, a.jobs)


def approve(a):
    whole.approve(a.root, a.preview, a.quote, a.dev, a.fix, a.reason, [float(t) for t in a.compared.split(",")] if a.compared else None)


def audio_command(a):
    from .engine import audio
    try:
        result = json.dumps({"status": "ready", **audio.execute(a)}, ensure_ascii=False, allow_nan=False)
    except (SystemExit, OSError, RuntimeError, ValueError, ImportError, KeyError, TypeError,
            AttributeError, ArithmeticError, IndexError, subprocess.CalledProcessError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False))
        raise SystemExit(1) from exc
    print(result)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    q = sub.add_parser("still", help="지정한 시각의 완성 화면")
    q.add_argument("song"); q.add_argument("--at", type=float, nargs="+"); q.add_argument("--strip", help="시작:끝:장수")
    q.add_argument("--layers", nargs="?", const="", metavar="이름", help="그래픽이 나오고 사라지는 순간과 그 사이 컷. 이름을 쓰면 그 그래픽만"); q.add_argument("--from", dest="start", type=float); q.add_argument("--to", dest="stop", type=float)
    q.add_argument("--size", type=int, choices=(360, 720, 1080)); q.add_argument("--columns", type=int); q.add_argument("--out"); q.set_defaults(run=still)
    q = sub.add_parser("render", help="한 곡 또는 일부 구간")
    q.add_argument("song"); q.add_argument("--size", type=int, choices=(360, 720, 1080), default=720)
    q.add_argument("--from", dest="start", type=float); q.add_argument("--to", dest="stop", type=float); q.add_argument("--force", action="store_true"); q.set_defaults(run=render)
    q = sub.add_parser("bake", help="그래픽만 미리 만든다")
    q.add_argument("song"); q.add_argument("--size", type=int, choices=(360, 720, 1080), default=720); q.set_defaults(run=bake)
    q = sub.add_parser("cutout", help="인물 마스크만 미리 만든다. --at은 원본과 오려 낸 결과를 나란히 본다")
    q.add_argument("song"); q.add_argument("--at", type=float, nargs="+"); q.add_argument("--who"); q.add_argument("--box", type=int, nargs=4, metavar=("X", "Y", "W", "H"), help="확대할 원본 영역"); q.add_argument("--out"); q.set_defaults(run=cut)
    q = sub.add_parser("map", help="음악 지도. prepare: 듣기용 MP3, measure: 박자와 타격")
    q.add_argument("step", choices=("prepare", "measure")); q.add_argument("root", help="작품 폴더"); q.add_argument("--songs", nargs="+"); q.set_defaults(run=make_map)
    q = sub.add_parser("audio", help="Ensemble audio 1", description="Ensemble audio 1 · 원음 보존, 악구 믹싱과 첫 곡 선택")
    steps = q.add_subparsers(dest="step", required=True)
    for step, label in [("status", "현재 인계 단계"), ("prepare", "원음 진단과 로컬 분리"),
                        ("mix", "믹스와 청취용 구간"), ("compare", "첫 곡 공통 AAC와 X/Y"),
                        ("trial", "제시할 720p와 동결 AAC 대조")]:
        task = steps.add_parser(step, help=label)
        task.add_argument("root", help="작품 폴더")
        if step != "status":
            task.add_argument("--song", required=True)
        if step == "trial":
            task.add_argument("--video", action="append", required=True)
        task.set_defaults(run=audio_command)
    q = sub.add_parser("assemble", help="전편 미리보기. --final은 승인한 내용 그대로 1080p 최종본")
    q.add_argument("root", help="작품 폴더"); q.add_argument("--size", type=int, choices=(360, 720), default=720); q.add_argument("--final", action="store_true"); q.add_argument("--jobs", type=int, default=2); q.set_defaults(run=assemble)
    q = sub.add_parser("approve", help="사용자가 전편을 승인했을 때만 기록한다")
    q.add_argument("root"); q.add_argument("preview", nargs="?", help="p01"); q.add_argument("--quote", help="사용자가 승인한 말"); q.add_argument("--dev", action="store_true")
    q.add_argument("--fix", help="해상도 결함을 고친 곡"); q.add_argument("--reason"); q.add_argument("--compared", help="비교한 시각 12.4,80.1,143"); q.set_defaults(run=approve)
    a = p.parse_args()
    if a.command == "still" and not (a.at or a.strip or a.layers is not None):
        p.error("--at, --strip, --layers 가운데 하나가 필요하다")
    a.run(a)


if __name__ == "__main__":
    main()
