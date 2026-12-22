"""곡들을 이어 전편 미리보기와 최종본을 만들고, 사용자가 승인한 내용을 기록한다."""
import concurrent.futures as cf
import json
import os
import shutil
import subprocess as sp
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from . import sound
from .song import FFMPEG, FFPROBE, PROJECT, RATE, Song, check_video

DEV = PROJECT / "work" / "workshop-dev"
RATE_OF = {1080: 20e6, 720: 6e6, 360: 1.8e6}


def is_dev(root):
    return root == DEV or DEV in root.parents


def read(path):
    return json.loads(path.read_text()) if path.exists() else None


def write(path, data):
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    tmp.replace(path)


def stamp():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def songs(root):
    """film.json의 songs 순서. 없으면 songs.json의 모든 곡을 그 순서로 쓴다."""
    order = (read(root / "film.json") or {}).get("songs") or [s["song"] for s in read(root / "songs.json") or []]
    if not order:
        raise SystemExit(f"곡 목록이 없다: {root / 'songs.json'}")
    missing = [s for s in order if not (root / "film" / s / "plan.json").exists()]
    if missing:
        raise SystemExit("계획이 없는 곡: " + ", ".join(missing) + "\n일부 곡만 이으려면 film.json에 {\"songs\": [...]}를 적는다")
    return [Song(root / "film" / s) for s in order]


def titles(root):
    return {s["song"]: s.get("title", s["song"]) for s in read(root / "songs.json") or []}


def contents(list_):
    """곡마다 지금의 내용 값. 크기와 관계없는 값이라 이미 만든 720p 그래픽을 쓴다."""
    with cf.ThreadPoolExecutor(3) as pool:
        return list(pool.map(lambda s: {"song": s.id, "content": s.content(s.layers(720)[1])}, list_))


def differences(approved, now):
    """승인한 곡 목록, 순서, 내용과 다른 점."""
    a, b = [x["song"] for x in approved], [x["song"] for x in now]
    if a != b:
        return [f"곡 목록이나 순서가 다르다\n  승인: {' '.join(a)}\n  현재: {' '.join(b)}"]
    return [f"{y['song']}의 내용이 승인한 미리보기와 다르다" for x, y in zip(approved, now) if y["content"] not in [x["content"], *x.get("fixed", [])]]


def space(folder, seconds, size, copies):
    need, free = seconds * RATE_OF[size] / 8 * copies + 4e9, shutil.disk_usage(folder).free
    if free < need:
        raise SystemExit(f"디스크가 부족하다. {need / 1e9:.0f}GB가 필요한데 {free / 1e9:.0f}GB가 남았다. "
                         f"정리 후보: {PROJECT / 'work/workshop-cache'}, 이전 previews, 휴지통")


def render_all(list_, size, jobs, sounded):
    """바뀐 곡만 렌더한다. 중단하면 끝난 곡은 남고, 다시 실행하면 나머지부터 이어진다."""
    done, t0 = {}, time.time()
    with cf.ThreadPoolExecutor(jobs) as pool:
        work = {pool.submit(s.render, size, quiet=True, sounded=sounded): s for s in list_}
        try:
            for f in cf.as_completed(work):
                r = done[work[f].id] = f.result()
                print(f"[{len(done)}/{len(list_)}] {work[f].id} " + ("그대로 사용" if r["reused"] else f"{r['seconds']}초") + f" (지금까지 {time.time() - t0:.0f}초)", flush=True)
        except BaseException:
            pool.shutdown(cancel_futures=True)
            raise
    return [done[s.id] for s in list_]


def join(list_, rows, size, dest):
    """무음 영상은 다시 압축하지 않고 잇는다. 소리는 전편을 한 번에 AAC로 압축해 곡 사이의 틈을 없앤다."""
    kinds = {sp.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=extradata_hash", "-show_data_hash", "MD5", "-of", "csv=p=0", str(r["silent"])], text=True) for r in rows}
    if len(kinds) != 1:
        raise SystemExit("곡마다 영상 압축 설정이 다르다. 같은 엔진으로 다시 렌더한다")
    listing, tmp = dest.with_name(".concat.txt"), dest.with_name(f".{dest.stem}.{os.getpid()}.mp4")
    listing.write_text("ffconcat version 1.0\n" + "".join("file '%s'\nduration %.6f\n" % (str(r["silent"]).replace("'", "'\\''"), s.frames * 1001 / 60000) for s, r in zip(list_, rows)))
    total = sum(s.frames for s in list_)
    p = sp.Popen([FFMPEG, "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "pipe:0",
                  "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-video_track_timescale", "60000", "-movflags", "+faststart", str(tmp)], stdin=sp.PIPE)
    at = 0
    try:
        for s in list_:
            n = sound.samples(at + s.frames) - sound.samples(at)
            x, _ = sf.read(s.sound_file(), dtype="float32", frames=n, always_2d=True)
            if len(x) != n:
                raise SystemExit(f"{s.id}: 소리가 영상보다 짧다")
            p.stdin.write(x.astype(np.float32).tobytes())
            at += s.frames
    finally:
        p.stdin.close()
        code = p.wait()
        listing.unlink(missing_ok=True)
    if code:
        raise SystemExit("전편을 잇지 못했다")
    check_video(tmp, size, total, sound=True)
    return tmp


def chapters(root, list_):
    names, at, out = titles(root), 0, []
    long = sum(s.frames for s in list_) / RATE >= 3600
    for s in list_:
        t = int(at / RATE)
        out.append((f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}" if long and t >= 3600 else f"{t // 60:02d}:{t % 60:02d}") + " " + s.plan.get("title", names.get(s.id, s.id)))
        at += s.frames
    return "\n".join(out) + "\n"


def preview(root, size, jobs):
    root, t0 = Path(root).resolve(), time.time()
    list_ = songs(root)
    space(root, sum(s.duration for s in list_), size, 3)
    rows = render_all(list_, size, jobs, True)
    folder = root / "previews"
    folder.mkdir(exist_ok=True)
    n = 1 + max([int(p.name[1:]) for p in folder.glob("p[0-9][0-9]")], default=0)
    out = folder / f"p{n:02d}"
    out.mkdir()
    join(list_, rows, size, out / "film.mp4").rename(out / "film.mp4")
    (out / "chapters.txt").write_text(chapters(root, list_))
    write(out / "inputs.json", {"size": size, "at": stamp(), "songs": [{"song": s.id, "content": r["content"], "frames": s.frames} for s, r in zip(list_, rows)]})
    write(out / "timing.json", {"seconds": round(time.time() - t0, 1), "songs": {s.id: 0 if r["reused"] else r["seconds"] for s, r in zip(list_, rows)}, "jobs": jobs})
    print(f"{out / 'film.mp4'}: {sum(s.duration for s in list_) / 60:.1f}분, 만드는 데 {(time.time() - t0) / 60:.1f}분")
    return out


def approve(root, name=None, quote=None, dev=False, fix=None, reason=None, compared=None):
    root = Path(root).resolve()
    path, record = root / "approval.json", read(root / "approval.json")
    if fix:
        if not record:
            raise SystemExit("승인 기록이 없다. 먼저 전편을 승인받는다")
        if not reason or len(compared or []) < 3:
            raise SystemExit("--reason과 비교한 시각 세 곳 이상(--compared 12.4,80.1,143)이 필요하다")
        entry = next((x for x in record["songs"] if x["song"] == fix), None)
        if not entry:
            raise SystemExit(f"승인한 곡이 아니다: {fix}")
        now = contents([s for s in songs(root) if s.id == fix])[0]["content"]
        entry.setdefault("fixed", []).append(now)
        record.setdefault("fixes", []).append({"song": fix, "content": now, "reason": reason, "compared": compared, "at": stamp()})
        write(path, record)
        print(f"{fix}: 해상도 결함 수정을 기록했다. 최종본을 전달할 때 사용자에게 알린다")
        return
    if dev != is_dev(root):
        raise SystemExit("--dev는 work/workshop-dev/ 안에서만 쓴다" if dev else "개발 폴더의 결과에는 --dev를 쓴다")
    if not dev and not (quote or "").strip():
        raise SystemExit("--quote에 사용자가 승인한 말을 그대로 넣는다")
    inputs = read(root / "previews" / (name or "") / "inputs.json")
    if not inputs:
        raise SystemExit(f"미리보기가 없다: {name}")
    if record:
        write(root / f"approval.{time.strftime('%Y%m%d-%H%M%S')}.json", record)
    write(path, {"purpose": "development" if dev else "user", "preview": name, "quote": quote, "at": stamp(), "songs": [{"song": s["song"], "content": s["content"]} for s in inputs["songs"]], "fixes": []})
    print(f"{name} 승인을 기록했다: {path}")


def final(root, jobs):
    root, t0 = Path(root).resolve(), time.time()
    record = read(root / "approval.json")
    if not record or (record["purpose"] == "development") != is_dev(root):
        raise SystemExit("사용자의 승인 기록이 없다. 전편 미리보기를 승인받은 뒤 approve를 실행한다")
    list_ = songs(root)
    found = differences(record["songs"], contents(list_))
    if found:
        raise SystemExit("최종 렌더를 시작하지 않는다.\n" + "\n".join(found) + "\n새 미리보기를 만들어 다시 승인받는다")
    space(root, sum(s.duration for s in list_), 1080, 2)
    rows = render_all(list_, 1080, jobs, False)
    out = root / "final" if is_dev(root) else PROJECT / "output" / "ensemble-flow" / root.name
    out.mkdir(parents=True, exist_ok=True)
    tmp = join(list_, rows, 1080, out / "master.mp4")
    if (out / "master.mp4").exists():
        (out / "master.mp4").rename(out / f"master.before-{time.strftime('%Y%m%d-%H%M%S')}.mp4")
    tmp.rename(out / "master.mp4")
    (out / "chapters.txt").write_text(chapters(root, list_))
    write(root / "final.json", {"file": str(out / "master.mp4"), "at": stamp(), "seconds": round(time.time() - t0, 1), "approval": record, "songs": {s.id: 0 if r["reused"] else r["seconds"] for s, r in zip(list_, rows)}})
    print(f"{out / 'master.mp4'}: 만드는 데 {(time.time() - t0) / 60:.1f}분")
