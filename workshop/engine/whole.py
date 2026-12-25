"""곡들을 이어 전편 미리보기와 최종본을 만들고, 사용자가 승인한 내용을 기록한다."""
import concurrent.futures as cf
import json
import math
import os
import re
import shutil
import subprocess as sp
import tempfile
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from . import sound
from .song import FFMPEG, FFPROBE, PROJECT, RATE, Song, check_video, digest, frame_at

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
    from . import audio
    session = audio.session(root)
    order = (read(root / "film.json") or {}).get("songs") or [s["song"] for s in read(root / "songs.json") or []]
    if not order:
        raise SystemExit(f"곡 목록이 없다: {root / 'songs.json'}")
    if session is not None:
        if session["selected"] is None:
            raise SystemExit("첫 곡의 영상과 소리 선택 및 감독 승계를 마친 뒤 전편을 만든다")
        if (not isinstance(order, list) or not all(isinstance(s, str) and re.fullmatch(r"S[0-9]{3,}", s) for s in order)
                or len(set(order)) != len(order) or any((root / "film" / s).resolve() != root / "film" / s for s in order)):
            raise SystemExit("곡 목록에는 중복 없이 film 안의 곡 ID만 적는다")
    missing = [s for s in order if not (root / "film" / s / "plan.json").exists()]
    if missing:
        raise SystemExit("계획이 없는 곡: " + ", ".join(missing) + "\n일부 곡만 이으려면 film.json에 {\"songs\": [...]}를 적는다")
    rows = [Song(root / "film" / s) for s in order]
    if any(s.session != session or (session is not None and s.root != root) for s in rows):
        raise SystemExit("곡의 Run 또는 음향 선택이 전편과 다르다")
    return rows


def titles(root):
    return {s["song"]: s.get("title", s["song"]) for s in read(root / "songs.json") or []}


def contents(list_):
    """곡마다 지금의 내용 값. 크기와 관계없는 값이라 이미 만든 720p 그래픽을 쓴다."""
    with cf.ThreadPoolExecutor(3) as pool:
        return list(pool.map(lambda s: {"song": s.id, "content": s.content(s.layers(720)[1])}, list_))


def differences(approved, now, fix=None):
    """승인한 곡 목록, 순서, 내용과 다른 점."""
    a, b = [x["song"] for x in approved], [x["song"] for x in now]
    if a != b:
        return [f"곡 목록이나 순서가 다르다\n  승인: {' '.join(a)}\n  현재: {' '.join(b)}"]
    return [f"{y['song']}의 내용이 승인한 미리보기와 다르다" for x, y in zip(approved, now)
            if y["song"] != fix and y["content"] not in [x["content"], *x.get("fixed", [])]]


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


def join(list_, rows, size, dest, frozen=None):
    """무음 영상을 이어 동결 AAC를 붙인다. 구버전만 여기서 소리를 인코딩한다."""
    if (frozen is None) != (list_[0].session is None):
        raise SystemExit("음향 버전과 조립 방식이 다르다")
    kinds = {sp.check_output([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=extradata_hash", "-show_data_hash", "MD5", "-of", "csv=p=0", str(r["silent"])], text=True) for r in rows}
    if len(kinds) != 1:
        raise SystemExit("곡마다 영상 압축 설정이 다르다. 같은 엔진으로 다시 렌더한다")
    listing, tmp = dest.with_name(f".concat.{os.getpid()}.txt"), dest.with_name(f".{dest.stem}.{os.getpid()}.mp4")
    lines, at = ["ffconcat version 1.0"], 0
    for s, r in zip(list_, rows):
        src = str(r["silent"]).replace("'", "'\\''")
        if "\n" in src or "\r" in src:
            raise SystemExit("곡 경로에 줄바꿈이 있다")
        duration = s.frames * 1001 / 60000
        if frozen is not None:
            # concat은 마이크로초 단위다. 반올림 오차가 곡마다 쌓이지 않게 한다.
            end = at + s.frames
            duration = ((end * 50050 + 1) // 3 - (at * 50050 + 1) // 3) / 1_000_000
            at = end
        lines.append(f"file '{src}'\nduration {duration:.6f}")
    listing.write_text("\n".join(lines) + "\n")
    total = sum(s.frames for s in list_)
    if frozen is not None:
        from . import delivery
        source, binding = frozen
        try:
            sp.run([FFMPEG, "-nostdin", "-v", "error", "-n", "-f", "concat", "-safe", "0", "-i", str(listing),
                    "-i", str(source), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", *delivery.COPY,
                    "-video_track_timescale", "60000", "-movflags", "+faststart", str(tmp)], check=True)
            check_video(tmp, size, total, sound=True)
            actual = delivery.verify(tmp, binding["aac"], sound.samples(total))
            return tmp, actual
        finally:
            listing.unlink(missing_ok=True)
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


def _sources(list_):
    """첫 곡 결정과 실제 페이드 PCM 및 누적 경계. 감독의 plan은 소리를 고르지 않는다."""
    from . import audio, delivery
    session = list_[0].session
    if not any(s.id == session["firstSong"] for s in list_):
        # film.json으로 일부 곡만 이을 때도 ①의 원본·구간·페이드 대조를 건너뛰지 않는다.
        audio.track(list_[0].root, session["firstSong"])
    tracks, rows, at = [], [], 0
    for s in list_:
        if s.session != session:
            raise SystemExit("곡을 읽는 중 음향 선택이 바뀌었다")
        wav, track = s.bound_track()
        tracks.append((wav, track))
        rows.append({**track, "song": s.id, "startFrame": at, "startSample": sound.samples(at),
                     "endSample": sound.samples(at + s.frames)})
        at += s.frames
    return tracks, {"session": session, "songs": rows, "frames": at, "encoder": delivery.encoder(session["selected"])}


def _screen(s, content):
    """마스크 보수와 그림 구현 외에는 계획·명단·크레딧·원본과 연출을 그대로 둔다."""
    plan = {k: v for k, v in s.plan.items() if k != "mend"}
    fixed = digest(plan, s.music.record(), s.map, s.engine_digest())
    return {"song": s.id, "content": content, "frames": s.frames, "direction": fixed}


def _frozen(film, data, sources):
    from . import audio_io, delivery
    audio = data.get("audio")
    if (not audio or audio.get("sources") != sources or not film.is_file()
            or film.is_symlink() or audio_io.content(film) != data.get("filmHash")):
        raise SystemExit("현재 음향 입력 또는 미리보기가 동결본과 다르다. 같은 사본을 복원하거나 새 ②로 돌아간다")
    original = sources["session"]["selected"] == "original"
    gain, peak = audio.get("gainDb"), audio.get("after", {}).get("peak")
    if (audio.get("encoder") != sources["encoder"] or gain is None or not math.isfinite(gain)
            or (original and gain != 0)
            or (not original and (peak is None or not math.isfinite(peak) or peak > -1))):
        raise SystemExit("동결된 전편의 게인·피크 또는 인코더 기록이 맞지 않는다")
    delivery.verify(film, audio["aac"], sound.samples(sources["frames"]))
    return film, audio


def _prepare(root, temp, tracks, sources):
    """화면만 달라진 새 미리보기에는 이전의 동결 소리를 다시 쓴다."""
    from . import delivery
    for path in sorted((root / "previews").glob("p*/inputs.json"), reverse=True):
        if not re.fullmatch(r"p[0-9]{2,}", path.parent.name) or path.resolve() != path:
            continue
        try:
            data = read(path)
            if data.get("size") == 720 and data.get("audio", {}).get("sources") == sources:
                return _frozen(path.parent / "film.mp4", data, sources)
        except (SystemExit, OSError, ValueError, KeyError, AttributeError, TypeError) as error:
            print(f"{path.parent.name}: 이전 AAC를 쓸 수 없어 새 미리보기에서 인코딩한다. {error}")
            break
    aac, result = delivery.master(temp, tracks, sources["session"]["selected"])
    return aac, {"sources": sources, **result}


def _check(root, list_, record, fix=None):
    """② 기록, 실제 pNN과 현재 입력을 승인·화면 수정·최종 조립 전에 대조한다."""
    from . import audio_io
    name = record["preview"]
    if (not re.fullmatch(r"p[0-9]{2,}", name) or record["purpose"] != ("development" if is_dev(root) else "user")
            or (not is_dev(root) and not (record["quote"] or "").strip())):
        raise SystemExit("승인 종류 또는 미리보기 번호가 맞지 않는다")
    folder = root / "previews" / name
    path = folder / "inputs.json"
    if folder.resolve() != folder or path.is_symlink() or not path.is_file() or audio_io.sha(path) != record["inputsHash"]:
        raise SystemExit("승인한 미리보기의 입력 기록이 없거나 바뀌었다")
    data = read(path)
    if data["size"] != 720 or data["audio"] != record["audio"]:
        raise SystemExit("720p 전편의 화면과 소리를 함께 승인받아야 한다")
    recorded = [{k: v for k, v in s.items() if k != "fixed"} for s in record["songs"]]
    if recorded != data["songs"]:
        raise SystemExit("승인 기록과 미리보기의 곡 정보가 다르다")
    for row in record["songs"]:
        allowed = [item["content"] for item in record["fixes"] if item["song"] == row["song"]]
        if row.get("fixed", []) != allowed:
            raise SystemExit("화면 수정 근거와 승인한 곡이 다르다")
    now = contents(list_)
    found = differences(record["songs"], now, fix)
    if found:
        raise SystemExit("\n".join(found) + "\n새 미리보기를 만들어 다시 승인받는다")
    for s, old in zip(list_, recorded):
        if _screen(s, old["content"]) != old:
            raise SystemExit(f"{s.id}: 연출, 원본, 음악 지도나 명단이 달라 새 ②가 필요하다")
    if data["chapters"] != chapters(root, list_) or (folder / "chapters.txt").read_text() != data["chapters"]:
        raise SystemExit("곡 제목 또는 챕터가 달라 새 ②가 필요하다")
    tracks, sources = _sources(list_)
    frozen = _frozen(folder / "film.mp4", data, sources)
    check_video(frozen[0], 720, sources["frames"], sound=True)
    if fix:
        return _check_fix(root, list_, record, fix, now, tracks)
    return frozen


def _check_fix(root, list_, record, fix, now, tracks):
    from . import delivery
    previous = read(root / "final.json")
    if (not previous or previous["approval"].get("inputsHash") != record["inputsHash"]
            or previous.get("audio", {}).get("aac") != record["audio"]["aac"]):
        raise SystemExit("같은 ②에서 만든 1080p에만 드러난 결함을 고칠 때 --fix를 쓴다")
    for s, current, (_, track) in zip(list_, now, tracks):
        if s.id != fix:
            continue
        latest = s.latest("720")
        if (not latest or latest["frames"] != s.frames or latest["content"] != current["content"]
                or latest["audio"] != digest(track, None, delivery.encoder(track["mode"]))):
            raise SystemExit(f"{s.id}: 고친 곡 전체를 720p로 렌더하고 승인본과 다시 비교한다")
        check_video(latest["file"], 720, s.frames, sound=True)
        return current["content"]
    raise SystemExit(f"현재 목록에 없는 곡이다: {fix}")


def preview(root, size, jobs):
    root, t0 = Path(root).resolve(), time.time()
    list_ = songs(root)
    active = list_[0].session is not None
    space(root, sum(s.duration for s in list_), size, 4 if active else 3)
    if active:
        tracks, sources = _sources(list_)
    rows = render_all(list_, size, jobs, not active)
    folder = root / "previews"
    if active and folder.is_symlink():
        raise SystemExit("previews 링크를 사용하지 않는다")
    folder.mkdir(exist_ok=True)
    n = 1 + max((int(p.name[1:]) for p in folder.glob("p*") if p.name[1:].isdigit()), default=0)
    out = folder / f"p{n:02d}"
    out.mkdir()
    chapter_text = chapters(root, list_)
    if active:
        from . import audio_io
        with tempfile.TemporaryDirectory(dir=out) as work:
            frozen = _prepare(root, Path(work), tracks, sources)
            tmp, _ = join(list_, rows, size, Path(work) / "film.mp4", frozen)
            if _sources(songs(root))[1] != sources:
                raise SystemExit("조립 중 음향 입력이 바뀌었다. 새 미리보기를 만든다")
            data = {"songs": [_screen(s, r["content"]) for s, r in zip(list_, rows)], "audio": frozen[1],
                    "chapters": chapter_text, "filmHash": audio_io.sha(tmp)}
            tmp.rename(out / "film.mp4")
    else:
        join(list_, rows, size, out / "film.mp4").rename(out / "film.mp4")
        data = {"songs": [{"song": s.id, "content": r["content"], "frames": s.frames} for s, r in zip(list_, rows)]}
    (out / "chapters.txt").write_text(chapter_text)
    write(out / "inputs.json", {"size": size, "at": stamp(), **data})
    write(out / "timing.json", {"seconds": round(time.time() - t0, 1), "songs": {s.id: 0 if r["reused"] else r["seconds"] for s, r in zip(list_, rows)}, "jobs": jobs})
    print(f"{out / 'film.mp4'}: {sum(s.duration for s in list_) / 60:.1f}분, 만드는 데 {(time.time() - t0) / 60:.1f}분")
    return out


def approve(root, name=None, quote=None, dev=False, fix=None, reason=None, compared=None):
    from . import audio, audio_io
    root = Path(root).resolve()
    active = audio.session(root) is not None
    path, record = root / "approval.json", read(root / "approval.json")
    if record and active != ("audio" in record):
        raise SystemExit("승인 기록과 지금의 음향 버전이 다르다")
    if fix:
        if not record:
            raise SystemExit("승인 기록이 없다. 먼저 전편을 승인받는다")
        if not reason or len(compared or []) < 3:
            raise SystemExit("--reason과 비교한 시각 세 곳 이상(--compared 12.4,80.1,143)이 필요하다")
        entry = next((x for x in record["songs"] if x["song"] == fix), None)
        if not entry:
            raise SystemExit(f"승인한 곡이 아니다: {fix}")
        if active:
            if (name or quote or dev or not reason.strip()
                    or not all(math.isfinite(t) and 0 <= t < entry["frames"] / RATE
                               and frame_at(t) < entry["frames"] for t in compared)
                    or len({frame_at(t) for t in compared}) < 3):
                raise SystemExit("화면 수정 사유와 해당 곡 안에서 비교한 서로 다른 시각 세 곳 이상만 적는다")
            now = _check(root, songs(root), record, fix)
            if now in [entry["content"], *entry.get("fixed", [])]:
                raise SystemExit("이미 승인한 화면이다")
            write(root / f"approval.{time.time_ns()}.json", record)
        else:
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
    if active and not re.fullmatch(r"p[0-9]{2,}", name or ""):
        raise SystemExit("승인한 720p 전편 번호 pNN이 필요하다")
    source = root / "previews" / (name or "") / "inputs.json"
    inputs = read(source)
    if not inputs:
        raise SystemExit(f"미리보기가 없다: {name}")
    if active != ("audio" in inputs):
        raise SystemExit("미리보기와 지금의 음향 버전이 다르다")
    new = {"purpose": "development" if dev else "user", "preview": name, "quote": quote, "at": stamp(),
           "songs": [{"song": s["song"], "content": s["content"]} for s in inputs["songs"]], "fixes": []}
    if active:
        new.update(songs=inputs["songs"], audio=inputs["audio"], inputsHash=audio_io.sha(source))
        _check(root, songs(root), new)
    if record:
        version = time.time_ns() if active else time.strftime("%Y%m%d-%H%M%S")
        write(root / f"approval.{version}.json", record)
    write(path, new)
    print(f"{name} 승인을 기록했다: {path}")


def final(root, jobs):
    root, t0 = Path(root).resolve(), time.time()
    record = read(root / "approval.json")
    if not record or (record["purpose"] == "development") != is_dev(root):
        raise SystemExit("사용자의 승인 기록이 없다. 전편 미리보기를 승인받은 뒤 approve를 실행한다")
    list_ = songs(root)
    active = list_[0].session is not None
    if active != ("audio" in record):
        raise SystemExit("승인 기록과 지금의 음향 버전이 다르다")
    if active:
        frozen = _check(root, list_, record)
    else:
        found = differences(record["songs"], contents(list_))
        if found:
            raise SystemExit("최종 렌더를 시작하지 않는다.\n" + "\n".join(found) + "\n새 미리보기를 만들어 다시 승인받는다")
    space(root, sum(s.duration for s in list_), 1080, 2)
    rows = render_all(list_, 1080, jobs, False)
    out = root / "final" if is_dev(root) else PROJECT / "output" / "ensemble-flow" / root.name
    if active and out.resolve() != out:
        raise SystemExit("최종본 경로에 링크를 쓰지 않는다")
    out.mkdir(parents=True, exist_ok=True)
    evidence = {}
    if active:
        if differences(record["songs"], rows):
            raise SystemExit("렌더한 화면이 승인한 내용과 다르다")
        if (out / "master.mp4").exists() or (out / "chapters.txt").exists():
            n = max((int(p.name[1:]) for p in out.glob("r*") if p.name[1:].isdigit()), default=0) + 1
            out = out / f"r{n:02d}"
            out.mkdir()
        with tempfile.TemporaryDirectory(dir=out) as work:
            tmp, actual = join(list_, rows, 1080, Path(work) / "master.mp4", frozen)
            current = songs(root)
            _check(root, current, record)
            if read(root / "approval.json") != record:
                raise SystemExit("최종 렌더 중 승인이 바뀌었다")
            evidence["audio"] = {"source": str(frozen[0]), "aac": actual, "verified": True}
            with (out / "chapters.txt").open("x") as f:
                f.write(chapters(root, current))
            os.link(tmp, out / "master.mp4")
        if previous := read(root / "final.json"):
            write(root / f"final.{time.time_ns()}.json", previous)
    else:
        tmp = join(list_, rows, 1080, out / "master.mp4")
        if (out / "master.mp4").exists():
            (out / "master.mp4").rename(out / f"master.before-{time.strftime('%Y%m%d-%H%M%S')}.mp4")
        tmp.rename(out / "master.mp4")
        (out / "chapters.txt").write_text(chapters(root, list_))
    write(root / "final.json", {"file": str(out / "master.mp4"), "at": stamp(), "seconds": round(time.time() - t0, 1),
                                "approval": record, **evidence, "songs": {s.id: 0 if r["reused"] else r["seconds"] for s, r in zip(list_, rows)}})
    print(f"{out / 'master.mp4'}: 만드는 데 {(time.time() - t0) / 60:.1f}분")
