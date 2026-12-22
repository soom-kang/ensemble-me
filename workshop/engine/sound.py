"""곡의 원음을 48kHz로 추출한다. 음량과 속도는 바꾸지 않는다.

촬영 파일이 나뉜 곳은 영상 시각을 기준으로 잇는다. 첫 파일의 소리가 영상보다 조금 길게 남아 있으므로
그 여분을 새 파일의 소리와 맞춰 겹친다. 단순히 이어 붙이면 뒤쪽 싱크가 밀린다.
"""
import subprocess as sp

import numpy as np
import soundfile as sf

RATE = 48000


def samples(frame):
    """59.94fps 프레임 번호를 소리 위치로 바꾼다. 한 프레임은 800.8샘플이다."""
    return (frame * 4004 + 2) // 5


def extract(ffmpeg, path, first, length, extra):
    raw = sp.check_output([ffmpeg, "-nostdin", "-v", "error", "-ss", f"{first * 1001 / 60000:.10f}", "-i", str(path), "-map", "0:a:0",
                           "-t", str((length + extra) / RATE + .005), "-ar", str(RATE), "-ac", "2", "-f", "f32le", "-"])
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    if len(a) < length:  # 파일 끝의 소리가 영상보다 짧은 경우
        a = np.concatenate([a, np.zeros((length - len(a), 2), np.float32)])
    return a[:length].copy(), a[length:]


def bridge(tail, new):
    """앞 파일의 남은 소리 tail을 새 파일의 시작에 맞춰 겹친다."""
    width = 1152

    def match(pos, shift):
        a, b = tail[pos + shift:pos + width + shift], new[pos:pos + width]
        return float(np.sum(a * b) / np.sqrt(np.sum(a * a) * np.sum(b * b) + 1e-20))

    top = len(tail) - width - 60
    found = max(((match(p, k) - abs(k) * .0008, p, k) for p in range(1440, min(4160, top), 96) for k in range(-56, 57)), default=None)
    if not found or match(*found[1:]) < .6:
        raise SystemExit("촬영 파일이 나뉜 곳의 소리가 이어지지 않는다. parts의 프레임 번호를 확인한다.")
    _, pos, k = found
    corr, at = match(pos, k), np.arange(pos + width)
    w = np.clip(at / pos, 0, 1)
    moved = np.column_stack([np.interp(at + k * w * w * (3 - 2 * w), np.arange(len(tail)), z) for z in tail.T])
    alpha = np.sin(np.pi * .5 * np.clip((at - pos) / (width - 1), 0, 1))[:, None] ** 2
    new[:len(moved)] = ((1 - alpha) * moved + alpha * new[:len(moved)]) / np.sqrt(1 - 2 * (1 - corr) * alpha * (1 - alpha))


def taper(x, seconds):
    n = min(len(x), int(seconds * RATE))
    if n > 0:
        x[:n] *= np.sin(np.linspace(0, np.pi / 2, n))[:, None] ** 2


def song_sound(ffmpeg, parts, fade, dest):
    """곡 전체를 WAV로 쓴다. 전편에서 위치에 따라 길이가 1샘플 달라질 수 있어 뒤에 2샘플을 더 둔다."""
    out, prev, at = [], None, 0
    total = sum(p["lastFrame"] - p["firstFrame"] for p in parts)
    for i, p in enumerate(parts):
        n = p["lastFrame"] - p["firstFrame"]
        last = i + 1 == len(parts)
        length = samples(at + n) - samples(at) + (2 if last else 0)
        x, tail = extract(ffmpeg, p["path"], p["firstFrame"], length, 0 if last else int(.12 * RATE))
        if i:
            bridge(prev, x)
        out.append(x)
        prev, at = tail, at + n
    y = np.concatenate(out)
    taper(y, fade.get("in", .036))
    taper(y[:samples(total)][::-1], fade.get("out", .18))
    y[samples(total):] = 0
    sf.write(dest, y, RATE, subtype="FLOAT")
