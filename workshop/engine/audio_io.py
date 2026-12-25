"""Ensemble audio 1의 원본 식별, 작업 파일, 오디오 측정."""
import fcntl
import functools
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess as sp
from contextlib import contextmanager
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

from . import sound

MARKER = "Ensemble audio 1"


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def declared(root):
    root = Path(root)
    brief = root / "brief.md"
    lines = brief.read_text().splitlines() if brief.exists() else []
    tags = [s for s in lines if re.match(r"^Ensemble audio\b", s)]
    if tags:
        require(tags == [MARKER], "Ensemble audio 1 선언이나 버전을 확인한다")
        return True
    if (any((root / "audio" / p).exists() for p in ("session.json", "request.json", "compare"))
            or any(s.startswith("Flow: 2.2.") for s in lines)):
        raise SystemExit("음향 제작 기록에 맞는 brief.md 선언이 없다. 옛 방식으로 재개하지 않는다")
    return False


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@functools.lru_cache(maxsize=128)
def _content(path, stat_key):
    result = sha(path)
    require(_stat(path) == stat_key, f"읽는 동안 원본이 변경됐다. {path.name}")
    return result


def _stat(path):
    s = path.stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def content(path):
    """큰 촬영 파일은 같은 프로세스에서 변경되지 않은 동안만 다시 읽지 않는다."""
    path = Path(path)
    return _content(path, _stat(path))


def local(path):
    path = Path(path)
    require(path.absolute() == path.resolve() and not path.is_symlink(), f"연결 경로는 사용할 수 없다. {path}")
    return path


def read(path):
    data = json.loads(local(path).read_text(encoding="utf-8"))
    require(isinstance(data, dict), f"JSON 객체가 필요하다. {path}")
    return data


def write(path, data):
    local(path)
    with TemporaryDirectory(dir=path.parent) as tmp:
        new = Path(tmp) / path.name
        new.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")
        os.replace(new, path)


@contextmanager
def exclusive(folder):
    local(folder).mkdir(parents=True, exist_ok=True)
    with local(folder / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SystemExit(f"같은 음향 작업이 진행 중이다. {folder}")
        yield


def pcm_hash(path, frames):
    """FLOAT WAV의 생성 시각 등 헤더를 제외하고 실제 음악 샘플만 식별한다."""
    h = hashlib.sha256()
    with sf.SoundFile(local(path)) as f:
        n = sound.samples(frames)
        require((f.samplerate, f.channels, f.subtype, len(f)) == (sound.RATE, 2, "FLOAT", n + 2),
                f"PCM 형식 또는 길이가 다르다. {path}")
        for block in f.blocks(blocksize=65536, frames=n, dtype="float32"):
            require(np.isfinite(block).all(), f"유효하지 않은 PCM 값이 있다. {path}")
            h.update(block.astype("<f4", copy=False).tobytes())
        require(f.tell() == n and not f.read(2).any(), f"PCM 끝 여유가 다르다. {path}")
    return h.hexdigest()


def measure(source):
    """FFmpeg의 R128 입력 측정만 읽는다. 필터 출력은 파일로 내보내지 않는다."""
    from .song import FFMPEG
    if isinstance(source, np.ndarray):
        inputs = ["-f", "f32le", "-ar", str(sound.RATE), "-ac", "2", "-i", "pipe:0"]
        payload = source.astype("<f4", copy=False).tobytes()
    else:
        inputs = ["-i", str(source)]
        payload = None
    result = sp.run([FFMPEG, "-nostdin", "-hide_banner", "-nostats", "-v", "info", *inputs,
                     "-map", "0:a:0", "-af", "loudnorm=I=-16:TP=-2:LRA=11:print_format=json",
                     "-f", "null", "-"], input=payload, stderr=sp.PIPE)
    log = result.stderr.decode(errors="replace")
    fields = re.search(r'\{\s*"input_i"\s*:.*?\}', log, re.S)
    require(result.returncode == 0 and fields, "FFmpeg 음량 측정 실패\n" + log[-400:])
    values = json.loads(fields.group())
    def level(key):
        x = float(values[key])
        return x if math.isfinite(x) else None
    return {"lufs": level("input_i"), "peak": level("input_tp"), "lra": level("input_lra")}
