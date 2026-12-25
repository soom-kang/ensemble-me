"""Ensemble audio 1. 원음 지도, 음향 결정, 감독 승계와 실제 렌더 입력을 연결한다."""
from importlib.metadata import version
import math
import os
from pathlib import Path
import re
import resource
import shutil
import sys
from tempfile import TemporaryDirectory
import time

import soundfile as sf

from ..music import map as music_map, performance
from . import audio_io, delivery, listening, sound
from .audio_io import content, exclusive, local, pcm_hash, read, require, sha, write
from .song import PROJECT, RATE, Song, check_video, digest, probe

MODES = ("original", "balanced", "control", "studio")
MODEL = "htdemucs_ft"
DEFAULT_FADE = {"in": .036, "out": .18}


def _text(s):
    return isinstance(s, str) and bool(s.strip())


def _id(name):
    require(isinstance(name, str) and re.fullmatch(r"S[0-9]{3,}", name), "곡 ID는 S001 형식으로 쓴다")
    return name


def _revision(root, rev):
    require(isinstance(rev, str) and re.fullmatch(r"r[0-9]{2,}", rev), "동결 번호는 r01 형식으로 쓴다")
    return local(root / "audio/compare" / rev)


def _song(root, name):
    items = [x for x in music_map.song_list(root) if x["song"] == _id(name)]
    require(len(items) == 1 and items[0].get("format") == 2, f"{name}의 format 2 항목이 하나여야 한다")
    return items[0]


def _frames(item):
    parts = item["parts"]
    require(parts and all(type(p[k]) is int for p in parts for k in ("firstFrame", "lastFrame"))
            and all(0 <= p["firstFrame"] < p["lastFrame"] for p in parts), "곡 구간이 잘못됐다")
    return sum(p["lastFrame"] - p["firstFrame"] for p in parts)


def _range(span, frames):
    a, b = span["startFrame"], span["endFrame"]
    require(type(a) is int and type(b) is int and 0 <= a < b <= frames, "악구 범위가 잘못됐다")
    return a, b


def _common(root, s):
    rev = s.get("commonRevision")
    folder = _revision(root, rev)
    common = read(folder / "common.json")
    require(common["song"] == s["firstSong"] and common["revision"] == rev
            and common["mode"] in MODES and content(local(folder / "common.m4a")) == common["hash"],
            "첫 곡 공통 음원 또는 번호가 다르다")
    item = _song(root, s["firstSong"])
    require(common["frames"] == _frames(item) and common["sourceKey"] == music_map.source_key(root, item)
            and common["fade"] == s.get("fade", DEFAULT_FADE),
            "첫 곡 원본·구간·페이드가 달라졌다. 기존 기록을 보존하고 selected와 commonRevision을 비운 뒤 ①을 다시 연다")
    return folder, common


def _decision(root, s):
    d = s["decision"]
    require(_text(d["quote"]) and (d["video"] == "single" or
            type(d["video"]) is int and d["video"] in (1, 2)), "①의 영상 결정과 사용자 원문이 필요하다")
    require(isinstance(d["exceptions"], list), "①의 exceptions 목록이 필요하다")
    for span in d["exceptions"]:
        require(_text(span["quote"]), "원음 구간 예외에 사용자 발언이 없다")
        _range(span, _frames(_song(root, span["song"])))
    require(s["selected"] != "original" or not d["exceptions"], "전체 원음에 국소 보정은 적용할 수 없다")
    _, common = _common(root, s)
    require(d["sourceHash"] == common["sourceHash"], "①의 원음과 첫 곡 원음이 다르다")
    if d["revision"] is None:
        require(d["choice"] is d["candidateHash"] is None and s["selected"] == common["mode"] == "original"
                and _offered(s) == "original", "비교를 생략하려면 원음 제안과 ①의 원음 결정이 필요하다")
        return
    folder = _revision(root, d["revision"])
    frozen = read(folder / "common.json")
    key = read(folder / "key.json")
    require(sha(folder / "key.json") == frozen["keyHash"] and key["revision"] == d["revision"]
            and key["song"] == s["firstSong"] and key["mode"] == _offered(s)
            and all(key[k] == common[k] for k in ("sourceKey", "frames", "fade"))
            and key["sourceHash"] == d["sourceHash"] and key["candidateHash"] == d["candidateHash"]
            and key["original"] in ("X", "Y") and d["choice"] in ("X", "Y"),
            "①에서 선택한 비교 번호나 원음·후보 근거가 다르다")
    for label in ("X", "Y"):
        require(content(local(folder / f"{label}.wav")) == key["files"][label], "제시한 X/Y가 바뀌었다")
    selected = "original" if d["choice"] == key["original"] else key["mode"]
    require(s["selected"] == selected, "선택 문자와 음향 모드가 일치하지 않는다")
    if selected != "original":
        from . import separation
        chosen = _chosen_report(root, key)
        require(chosen["engine"] == separation.identity(MODEL)
                and _runtime(_reference(s)) == {k: chosen["binding"][k] for k in ("dependencies", "engine")},
                "①에서 고른 분리·믹스 엔진과 현재 설치본이 다르다. 기존 실행 환경을 복원한다")


def _chosen_report(root, key):
    """영상의 공통 음원과 별개로 실제 선택한 X/Y의 불변 버전을 읽는다."""
    require(re.fullmatch("[0-9a-f]{64}", key["mixVersion"]), "①의 믹스 버전이 잘못됐다")
    path = local(root / "audio" / _id(key["song"]) / "versions" / key["mixVersion"] / "report.json")
    report = read(path)
    require(content(path) == key["reportHash"] and report["version"] == key["mixVersion"]
            and report["mode"] == key["mode"] and report["mixHash"] == key["candidateHash"]
            and report["sourceHash"] == key["sourceHash"], "①의 믹스 기록이 달라졌다")
    return report


def _offered(s):
    return s.get("offeredMode", s["requested"])


def session(root):
    """선언이 없는 옛 Run만 None. 새 Run은 첫 곡을 정하기 전에는 지도 작업만 한다."""
    root = Path(root).resolve()
    if not audio_io.declared(root):
        return None
    s = read(root / "audio/session.json")
    name = _id(s["firstSong"])
    pin = local(root / "audio/request.json")
    if pin.exists():
        require(read(pin) == {"firstSong": name, "requested": s["requested"]},
                "최초 요청과 첫 곡을 바꾸지 않는다. 필요하면 offeredMode와 사용자 발언을 기록한다")
    else:
        require(not s.get("commonRevision") and not s.get("selected")
                and not (root / "audio/compare").exists() and not (root / "audio" / name / "prepared.json").exists(),
                "최초 요청 기록이 사라졌다. audio/request.json을 원래대로 복원한다")
    lines = (root / "brief.md").read_text().splitlines()
    require([x for x in lines if x.startswith("First song:")] == [f"First song: {name}"],
            "brief.md의 첫 곡과 session이 다르다")
    require(type(s["audioVersion"]) is int and s["audioVersion"] == 1 and s["requested"] in MODES
            and _offered(s) in MODES and s["selected"] in (*MODES, None), "지원하지 않는 음향 버전 또는 모드다")
    require(s["reference"] is None or (_offered(s) == "studio" and _text(s["reference"])),
            "로컬 레퍼런스는 studio 제안에만 사용한다")
    if s.get("commonRevision") is not None:
        _common(root, s)
    if s["selected"] is not None:
        _decision(root, s)
    else:
        require(s.get("decision") is None, "①을 다시 열 때 이전 decision은 별도 이력으로 보존한다")
    return s


def _handoff(root, s):
    director = local(root / "director.txt").read_text().strip()
    require(director in ("astra", "opus") and local(root / "film" / s["firstSong"] / "plan.json").is_file(),
            "①의 감독과 첫 곡 영상 승계가 끝나지 않았다")
    trial = root / "first-song"
    if s["decision"]["video"] == "single":
        require(not (trial / "choice.json").exists() and not (trial / "order.txt").exists(), "단일 영상과 익명 승계가 섞였다")
    else:
        choice = read(trial / "choice.json")
        require(choice["director"] == director and choice["song"] == s["firstSong"]
                and choice["video"] == s["decision"]["video"], "감독 승계 결과가 ①과 다르다")


def _listened(root, item):
    name = _id(item["song"])
    performance.load(root, name)
    music = read(root / "music" / f"{name}.json")
    require(all(k in music for k in music_map.MEASURED), f"{name} 측정을 먼저 끝낸다")
    end = 0.
    for a, b in sorted(music["listened"]):
        require(0 <= a < b and math.isfinite(b) and a <= end + .01, f"{name}에 듣지 않은 구간이 있다")
        end = max(end, b)
    require(end >= _frames(item) / RATE - .01, f"{name}의 전곡 청취를 마친다")
    return music


def _source(root, name, s):
    if s["selected"] is None:
        require(name == s["firstSong"], "① 결정 전에는 첫 곡만 작업한다")
    else:
        _handoff(root, s)
    item = _song(root, name)
    music = _listened(root, item)
    frames = _frames(item)
    raw = music_map.wav_for(root, item)
    parts = [{k: p[k] for k in ("file", "firstFrame", "lastFrame")} for p in item["parts"]]
    roster = read(root / "players.json")
    lineup = [[player, roster[player]["label"], roster[player]["instruments"]] for player in item["players"]]
    data = {"song": name, "parts": parts, "frames": frames, "sourceKey": music["sourceKey"],
            "sourceHash": pcm_hash(raw, frames), "mapHash": digest(music, lineup)}
    if s["selected"] is not None and name == s["firstSong"]:
        _, common = _common(root, s)
        require(all(data[k] == common[k] for k in ("sourceHash", "sourceKey", "frames")),
                "첫 곡 원본·구간이 달라졌다. 원음 지도 갱신 후 ①을 다시 연다")
    return raw, data


def _reference(s):
    if s["reference"] is None or (s["selected"] or _offered(s)) != "studio":
        return None
    rel = Path(s["reference"])
    require(not rel.is_absolute() and ".." not in rel.parts and "://" not in s["reference"],
            "사용자가 허가한 프로젝트 안의 레퍼런스 상대 경로만 지정한다")
    ref = local(PROJECT / rel)
    require(ref.is_file(), "로컬 레퍼런스 파일이 없다")
    return ref


def _prepared(folder, data, identity):
    from .separation import STEMS
    meta = read(folder / "prepare.json")
    require(meta["sourceHash"] == data["sourceHash"] and meta["sourceKey"] == data["sourceKey"]
            and meta["engine"] == identity, "분리 입력이 다르다. audio prepare를 다시 실행한다")
    for stem in STEMS:
        require(content(local(folder / f"{stem}.wav")) == meta["files"][stem], f"{stem} 분리 캐시가 다르다")
    return meta


def _usage(folder):
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"peakRssBytes": peak if sys.platform == "darwin" else peak * 1024,
            "outputBytes": sum(p.stat().st_size for p in folder.iterdir() if p.is_file())}


def _prepare(folder, raw, data):
    from . import separation
    identity = separation.identity(MODEL)
    key = digest(identity, data["sourceKey"], data["sourceHash"])
    stems = local(folder / "stems" / key)
    reused = stems.exists()
    if not reused:
        import numpy as np
        lengths = [p["lastFrame"] - p["firstFrame"] for p in data["parts"]]
        joins = [sound.samples(int(x)) for x in np.cumsum(lengths)[:-1]]
        stems.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=folder) as tmp:
            result = Path(tmp) / "data"
            streams = [probe(PROJECT / p["file"], "-select_streams", "a:0", "-show_entries",
                             "stream=channels,channel_layout,sample_rate,codec_name")["streams"][0]
                       for p in data["parts"]]
            meta = separation.prepare(raw, result, MODEL, joins=joins)
            meta.update(sourceHash=data["sourceHash"], sourceKey=data["sourceKey"],
                        sourceStreams=streams, usage=_usage(result),
                        files={name: sha(result / f"{name}.wav") for name in separation.STEMS})
            write(result / "prepare.json", meta)
            result.rename(stems)
    _prepared(stems, data, identity)
    write(folder / "prepared.json", {"key": key, "hash": sha(stems / "prepare.json")})
    return {"stems": str(stems), "diagnosis": str(stems / "prepare.json"), "source": str(raw),
            "sourceHash": data["sourceHash"], "prepareHash": sha(stems / "prepare.json"), "reused": reused}


def _recipe(s, folder, data):
    config = read(folder / "mix.json")
    mode = s["selected"] or _offered(s)
    require(mode != "original" and config["mode"] == mode and type(config["mixVersion"]) is int and config["mixVersion"] == 1
            and config["song"] == data["song"], "mix.json의 버전·곡·모드가 음향 결정과 다르다")
    require(isinstance(config["moves"], list) and isinstance(config["holds"], list), "moves와 holds 목록이 필요하다")
    spans = config.get("compare", [])
    require(isinstance(spans, list) and len(spans) <= 3, "대표 악구는 최대 세 곳이다")
    for span in spans:
        _range(span, data["frames"])
    if s["selected"] is None:
        require(spans, "첫 곡의 X/Y 청취 구간을 지정한다")
    exceptions = [e for e in (s.get("decision") or {}).get("exceptions", []) if e["song"] == data["song"]]
    for e in exceptions:
        config["holds"].append({"startFrame": e["startFrame"], "endFrame": e["endFrame"], "why": e["quote"]})
    ref = _reference(s)
    binding = {"config": digest(config), "source": data, "reference": content(ref) if ref else None,
               **_runtime(ref)}
    return config, ref, binding


def _runtime(ref):
    packages = ["pedalboard", "numpy", "scipy", "soundfile"]
    if ref:
        packages.extend(("matchering", "resampy", "statsmodels"))
    return {"dependencies": {name: version(name) for name in packages},
            "engine": digest(*(content(Path(__file__).with_name(name)) for name in
                               ("audio.py", "mixing.py", "separation.py", "listening.py", "audio_io.py")))}


def _publish(version, folder):
    """완성한 사본을 교체하고 report를 마지막에 공개한다. 사본은 원본 버전과 inode를 공유하지 않는다."""
    with TemporaryDirectory(dir=folder) as tmp:
        for path in version.iterdir():
            if path.name not in ("report.json", "mix.json"):
                shutil.copyfile(path, Path(tmp) / path.name)
        for path in Path(tmp).iterdir():
            os.replace(path, folder / path.name)
    write(folder / "report.json", read(version / "report.json"))


def _mix(root, s, folder, raw, data):
    from . import mixing
    config, ref, binding = _recipe(s, folder, data)
    identity = mixing.identity(MODEL)
    pointer = read(folder / "prepared.json")
    require(pointer["key"] == digest(identity, data["sourceKey"], data["sourceHash"]),
            "지금의 곡으로 audio prepare를 먼저 실행한다")
    stems = local(folder / "stems" / pointer["key"])
    meta = _prepared(stems, data, identity)
    require(pointer["hash"] == sha(stems / "prepare.json"), "분리 기록이 달라졌다")
    key = digest(binding, pointer)
    version = local(folder / "versions" / key)
    reused = version.exists()
    if not reused:
        version.parent.mkdir(exist_ok=True)
        start = time.monotonic()
        with TemporaryDirectory(dir=folder) as temp:
            stage = Path(temp) / "mix"
            stage.mkdir()
            out = stage / "mix.wav"
            details = mixing.mix(raw, stems, config, out, ref)
            result = pcm_hash(out, data["frames"])
            rows = []
            if config.get("compare"):
                rows = listening.excerpts(stage, raw, out, config["compare"], baseline=config.get("baseline"))
            write(stage / "mix.json", config)
            report = {"version": key, "binding": binding, "prepared": pointer, "engine": meta["engine"],
                      "preparation": {k: meta[k] for k in ("sourceStreams", "source", "alignment", "leakage", "seconds", "usage")},
                      "mixHash": result, "mode": config["mode"], "sourceHash": data["sourceHash"],
                      "before": audio_io.measure(raw), "after": audio_io.measure(out), "mix": details,
                      "monitor": rows, "seconds": time.monotonic() - start, "usage": _usage(stage),
                      "files": {p.name: sha(p) for p in stage.iterdir()}}
            require(_recipe(s, folder, data)[2] == binding and s == session(root), "믹스 중 설정이 달라졌다")
            write(stage / "report.json", report)
            stage.rename(version)
    report = read(version / "report.json")
    require(set(report["files"]) <= {"mix.json", "mix.wav", "source.wav", "candidate.wav",
                                    "baseline.wav", "reference.wav", "self.wav"}
            and report["version"] == key and report["binding"] == binding and report["prepared"] == pointer
            and {p.name: content(local(p)) for p in version.iterdir() if p.name != "report.json"} == report["files"]
            and pcm_hash(version / "mix.wav", data["frames"]) == report["mixHash"], "믹스 버전의 내용이 다르다")
    _publish(version, folder)
    return {"report": str(folder / "report.json"), "mixHash": report["mixHash"], "files": list(report["files"]),
            "reused": reused}


def _active(root, s, folder, data):
    config, _, binding = _recipe(s, folder, data)
    report = read(folder / "report.json")
    heard = read(folder / "heard.json")
    path = folder / "mix.wav"
    key = digest(binding, report["prepared"])
    saved = local(folder / "versions" / key)
    require(report["binding"] == binding and report["version"] == key and report == read(saved / "report.json")
            and report["mode"] == config["mode"] and report["sourceHash"] == data["sourceHash"]
            and report["mixHash"] == pcm_hash(path, data["frames"]), "현재 설정, 원음, 믹스 파일이 다르다. 다시 믹스한다")
    require(heard["mixHash"] == report["mixHash"] and _text(heard["dispatch"]) and _text(heard["quote"]),
            "이 버전의 실제 믹스 청취 기록이 필요하다")
    if report["mixHash"] == data["sourceHash"]:
        exceptions = (s.get("decision") or {}).get("exceptions", [])
        require(any(e["song"] == data["song"] and _range(e, data["frames"]) == (0, data["frames"])
                    for e in exceptions), "한 곡 전체 무보정은 사용자 동의가 필요하다")
    if s["selected"] is not None and data["song"] == s["firstSong"] and report["mixHash"] != s["decision"]["candidateHash"]:
        require(heard.get("revisionOf") == s["decision"]["candidateHash"],
                "① 후보를 수정했다면 새 청취 기록의 revisionOf에 선택 당시 candidateHash를 적는다")
    data.update(mixHash=report["mixHash"], mixVersion=key, reportHash=sha(folder / "report.json"),
                heard=heard, engine=report["engine"], dsp=report["mix"]["versions"])
    return path, config


def _taper(folder, source, frames, fade, pcm):
    require(set(fade) == {"in", "out"} and all(type(t) in (float, int) and 0 <= t <= 6 for t in fade.values()),
            "시작과 끝 페이드는 각각 0~6초 안에서 고른다")
    cache = local(folder / "faded" / digest(pcm, fade, frames, content(sound.__file__)))
    path = cache / "song.wav"
    if not path.exists():
        cache.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=folder) as tmp:
            stage = Path(tmp) / "track"
            stage.mkdir()
            data, rate = sf.read(source, dtype="float32", always_2d=True)
            n = sound.samples(frames)
            require(len(data) == n + 2 and rate == sound.RATE, "소리의 원본 길이가 다르다")
            sound.taper(data[:n], fade["in"])
            sound.taper(data[:n][::-1], fade["out"])
            sf.write(stage / path.name, data, rate, subtype="FLOAT")
            write(stage / "input.json", {"hash": pcm_hash(stage / path.name, frames)})
            stage.rename(cache)
    actual = pcm_hash(path, frames)
    require(actual == read(cache / "input.json")["hash"], "곡 페이드 캐시가 변경됐다")
    return path, actual


def _render_input(root, s, folder, raw, data, comparing=False):
    mode = s["selected"] or _offered(s)
    first = data["song"] == s["firstSong"]
    config = None
    source = raw
    common = None
    fade = s.get("fade", DEFAULT_FADE)
    if not comparing and s["selected"] is None:
        # A revised X/Y offer may exist alongside an earlier video. Keep the video's PCM and AAC together.
        rev, frozen = _common(root, s)
        require(all(frozen[k] == data[k] for k in ("frames", "sourceHash", "sourceKey")), "공통 소리의 원본이 바뀌었다")
        common = str(rev / "common.m4a")
        mode, fade = frozen["mode"], frozen["fade"]
        if mode != "original":
            key = frozen["mixVersion"]
            require(re.fullmatch("[0-9a-f]{64}", key), "잘못된 공통 믹스 버전이다")
            source = local(folder / "versions" / key / "mix.wav")
            data.update(mixHash=pcm_hash(source, data["frames"]), mixVersion=key)
            require(data["mixHash"] == frozen["candidateHash"], "공통 음원의 믹스가 바뀌었다")
    elif mode != "original":
        source, config = _active(root, s, folder, data)
        if s["selected"] is not None:
            key = read(_revision(root, s["decision"]["revision"]) / "key.json")
            primary = _chosen_report(root, key)
            require(data["engine"] == primary["engine"] and data["dsp"] == primary["mix"]["versions"],
                    "①에서 고른 후보와 분리·믹스 엔진 버전이 다르다")
    if first and s["selected"] is not None:
        _, frozen = _common(root, s)
        require(fade == frozen["fade"], "첫 곡 동결 페이드가 바뀌었다. ①을 다시 연다")
    wav, final_hash = _taper(folder, source, data["frames"], fade, data.get("mixHash", data["sourceHash"]))
    data.update(mode=mode, fade=fade, hash=final_hash, common=common)
    return wav, source, config


def track(root, song):
    """첫 곡 제작에는 공통 소리, ① 이후에는 선택한 원음 또는 들은 믹스를 제공한다."""
    s = session(root)
    require(s, "음향 세션이 없다")
    raw, data = _source(root, song, s)
    folder = root / "audio" / song
    with exclusive(folder):
        wav, _, _ = _render_input(root, s, folder, raw, data)
    return wav, data


def _compare(root, s, folder, raw, data):
    require(s["selected"] is None and s["firstSong"] == data["song"], "첫 곡의 ①에서만 비교한다")
    wav, source, config = _render_input(root, s, folder, raw, data, comparing=True)
    parent = local(root / "audio/compare")
    parent.mkdir(exist_ok=True)
    earlier = [local(p) for p in parent.iterdir() if re.fullmatch("r[0-9]{2,}", p.name)]
    with TemporaryDirectory(dir=parent) as tmp:
        stage = Path(tmp) / "comparison"
        stage.mkdir(mode=0o700)
        rev = listening.freeze(stage, earlier, data["song"], raw, wav, data, source if config else None, config)
        require(s == session(root), "작업 중 요청이 변경됐다")
        stage.rename(parent / rev)
    return {"revision": rev, "folder": str(parent / rev), "sourceHash": data["sourceHash"],
            "candidateHash": data.get("mixHash")}


def _status(root):
    require(audio_io.declared(root), "Ensemble audio 1 선언이 없다")
    if not local(root / "audio/session.json").exists():
        lines = (root / "brief.md").read_text().splitlines()
        require(not any(x.startswith("First song:") for x in lines) and not (root / "audio").exists(),
                "첫 곡이 있는데 음향 설정이 없다")
        return {"stage": "map"}
    s = session(root)
    if s.get("commonRevision"):
        folder, common = _common(root, s)
        delivery.verify(folder / "common.m4a", common["fingerprint"], sound.samples(common["frames"]))
    return {"stage": "decision" if s["selected"] else "offer", "firstSong": s["firstSong"],
            "selected": s["selected"], "commonRevision": s.get("commonRevision")}


def _trial(root, name, videos):
    s = session(root)
    require(s and s["firstSong"] == name and 1 <= len(videos) <= 2, "선정한 첫 곡 영상 한두 편만 허용한다")
    folder, common = _common(root, s)
    item = _song(root, name)
    frames = _frames(item)
    require(frames == common["frames"] and common["sourceKey"] == music_map.source_key(root, item)
            and common["sourceHash"] == pcm_hash(music_map.wav_for(root, item), frames)
            and common["fade"] == s.get("fade", DEFAULT_FADE), "영상과 첫 곡 원음 또는 페이드가 다르다")
    delivery.verify(folder / "common.m4a", common["fingerprint"], sound.samples(frames))
    for path in videos:
        video = local(Path(path).absolute())
        require(video.is_relative_to(root) and video.is_file(), "현재 Run의 영상만 제시한다")
        trial = root / "first-song"
        if video.name in ("1.mp4", "2.mp4") and video.is_relative_to(trial):
            # Flow가 공개본의 번호·해시와 두 원본 렌더의 연결을 기록한다.
            require(re.fullmatch(r"\.|\.original|r[0-9]{2,}|tmp[^/]+/pair", str(video.parent.relative_to(trial)))
                    and len(videos) == 2 and {Path(p).name for p in videos} == {"1.mp4", "2.mp4"}
                    and all(Path(p).absolute().parent == video.parent for p in videos), "같이 공개한 두 영상이 필요하다")
        else:
            owners = [work / name for work in (root / "film", trial / "a", trial / "b")
                      if video.is_relative_to(work / name / "renders")]
            require(len(owners) == 1, "첫 곡 감독이 렌더한 파일만 대조한다")
            song = Song(owners[0])
            latest = song.latest("720")
            require(song.root == root and song.id == name and latest and latest["file"] == video
                    and latest["common"] == common["hash"] and latest["frames"] == frames
                    and latest["content"] == song.content(song.layers(720)[1]),
                    "현재 연출과 제시할 영상이 다르다. 첫 곡 전체를 다시 렌더한다")
        check_video(video, 720, frames, sound=True)
        delivery.verify(video, common["fingerprint"], sound.samples(frames))
    return {"revision": common["revision"], "hash": common["hash"], "videos": len(videos)}


def execute(args):
    root = local(Path(args.root).absolute())
    require(root.is_dir() and root.parent == PROJECT / "work/ensemble-flow", "현재 프로젝트의 Run 폴더가 필요하다")
    if args.step == "status":
        return _status(root)
    name = _id(args.song)
    if args.step == "trial":
        return _trial(root, name, args.video)
    s = session(root)
    require(s is not None, "Ensemble audio 1 선언과 session이 필요하다")
    if not s["selected"]:
        for item in music_map.song_list(root):
            _listened(root, item)
    pin = local(root / "audio/request.json")
    if not pin.exists():
        with exclusive(root / "audio"):
            require(s == session(root), "요청이 바뀌었다")
            write(pin, {"firstSong": s["firstSong"], "requested": s["requested"]})
    raw, data = _source(root, name, s)
    folder = root / "audio" / name
    with exclusive(folder):
        if args.step == "compare":
            return _compare(root, s, folder, raw, data)
        require((s["selected"] or _offered(s)) != "original", "원음 경로는 분리와 믹스를 건너뛴다")
        if args.step == "prepare":
            return _prepare(folder, raw, data)
        return _mix(root, s, folder, raw, data)
