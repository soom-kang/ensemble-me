"""Offline separation of one bridged, unfaded song. All public times are at 48 kHz."""

import hashlib
import math
import os
import time
from fractions import Fraction
from importlib.metadata import version
from itertools import combinations
from pathlib import Path
from pickle import UnpicklingError

import numpy as np
import soundfile as sf
from scipy import signal

from .audio_io import content
from .sound import RATE

STEMS = ("drums", "bass", "other", "vocals")
MODEL_RATE = 44100
WEIGHTS = {
    "htdemucs_ft.yaml": "69470b8c1bbd674437b51bc9fb491327a10ab0396b702c93389b9cf750016346",
    "f7e0c4bc-ba3fe64a.th": "ba3fe64ae8ef66ac9a4857222ce48efbdc5eb3ad375cb79dd13debee5aaa4066",
    "d12395a8-e57c48e6.th": "e57c48e6b0e38af4f7118d7bd08c49f0a0c0edf7d09143bdd902ea0d237303e6",
    "92cfc3b6-ef3bcb9c.th": "ef3bcb9c8b40d14ae5d51b6db2587339cc12c6b77c0be151ce6d69002e087bf2",
    "04573f0d-f3cf25b2.th": "f3cf25b222c4eed7cd49dd8b2c9597d50c18bd154090f7b919cfa5f93cf22c49",
}
SETTINGS = {"device": "cpu", "shifts": 0, "overlap": .25, "split": True,
            "transition_power": 1., "num_workers": 0}


def _repo():
    default = Path(__file__).resolve().parents[2] / "work/models/demucs"
    path = Path(os.environ.get("ENSEMBLE_DEMUCS_REPO", default)).expanduser()
    if not path.is_dir():
        raise ValueError("Missing local htdemucs_ft repository. Set ENSEMBLE_DEMUCS_REPO before production.")
    return path.resolve()


def identity(model: str) -> dict:
    """Resolve exactly the official bag and its four checkpoints, without loading torch."""
    if model != "htdemucs_ft":
        raise ValueError("Only local htdemucs_ft is supported")
    repo = _repo()
    if any(p.name not in WEIGHTS for p in repo.glob("*.th")):
        raise ValueError(f"Expected exactly {', '.join(WEIGHTS)} in {repo}")
    for name, expected in WEIGHTS.items():
        path = repo / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing regular local model file: {name}")
        if content(path) != expected:
            raise ValueError(f"Invalid Demucs SHA-256: {name}")
    return {"model": model, "weights": dict(WEIGHTS), "settings": dict(SETTINGS),
            "sampleRate": MODEL_RATE, "resampler": "resample_poly",
            "versions": {p: version(p) for p in ("demucs", "torch", "torchaudio", "openunmix", "einops",
                                                  "numpy", "scipy", "soundfile")},
            "engineHash": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def read_pcm(path: Path, length=None, start=0, stop=None):
    """Remove only the two reserved samples. Read just the requested range of a stem."""
    with sf.SoundFile(path) as f:
        n = len(f) - 2
        if ((f.format, f.subtype, f.samplerate, f.channels) != ("WAV", "FLOAT", RATE, 2)
                or n <= 0 or length is not None and n != length):
            raise ValueError(f"Unexpected PCM format or length: {path.name}")
        f.seek(n)
        guard = f.read(2, dtype="float32")
        if guard.shape != (2, 2) or guard.any():
            raise ValueError(f"Missing zero guard samples: {path.name}")
        f.seek(start)
        count = (n if stop is None else stop) - start
        data = f.read(count, dtype="float32")
    if data.shape != (count, 2) or not np.isfinite(data).all():
        raise ValueError(f"Invalid samples: {path.name}")
    return data


def write_pcm(path: Path, data):
    """Write to a fresh path in the caller's staging directory."""
    if data.ndim != 2 or data.shape[1] != 2 or not np.isfinite(data).all():
        raise ValueError(f"Invalid output samples: {path.name}")
    with sf.SoundFile(path, "x", RATE, 2, subtype="FLOAT", format="WAV") as f:
        f.write(data)
        f.write(np.zeros((2, 2), dtype=np.float32))


def from_model_rate(data, length):
    """The two zero-phase FIR conversions round up, adding at most two samples at the end."""
    if data.shape != (math.ceil(length * MODEL_RATE / RATE), 2) or not np.isfinite(data).all():
        raise ValueError("Unexpected model output length, channel count or non-finite samples")
    result = signal.resample_poly(data, RATE, MODEL_RATE, axis=0)
    if not length <= len(result) <= length + 2:
        raise ValueError("Unexpected 48 kHz resampling length")
    return np.ascontiguousarray(result[:length], dtype=np.float32)


def rms(x):
    # A full-song float64 copy can be larger than all four model checkpoints.
    pattern = "i,i->" if x.ndim == 1 else "ij,ij->"
    energy = float(np.einsum(pattern, x, x, dtype=np.float64))
    if not math.isfinite(energy) or not x.size:
        raise ValueError("Empty or non-finite audio")
    return math.sqrt(energy / x.size)


def db_change(before, after):
    return 20 * math.log10(max(after, 1e-10) / max(before, 1e-10))


def mono_like(x):
    return rms(x[:, 0] - x[:, 1]) <= .01 * rms(x)


def _source(x):
    # Level jumps and line peaks are listening cues, not diagnoses of AGC or mains noise.
    blocks = [rms(x[i:i + RATE]) for i in range(0, len(x), RATE)]
    jumps = [i for i in range(1, len(blocks)) if min(blocks[i - 1:i + 1]) > 1e-4
             and abs(db_change(blocks[i - 1], blocks[i])) > 9]
    hum = {50: 0, 60: 0}
    window = np.hanning(RATE)
    for i in range(len(x) // RATE):
        spectrum = np.abs(np.fft.rfft(window * x[i * RATE:(i + 1) * RATE].mean(axis=1)))
        for hz in hum:
            if spectrum[hz] > max(.01, 5 * np.median(spectrum[hz - 6:hz + 7])):
                hum[hz] += 1
    return {"monoLike": mono_like(x), "lrDifferenceRms": rms(x[:, 0] - x[:, 1]),
            "peak": float(np.max(np.abs(x))), "fullScaleSamples": int(np.count_nonzero(np.abs(x) >= 1)),
            "quietSeconds": [i for i, level in enumerate(blocks) if level < 1e-4],
            "levelJumpSeconds": jumps, "linePeakSeconds": {str(hz): n for hz, n in hum.items()}}


def attack_windows(x, joins=()):
    """Find active onsets independently in each third and on both sides of camera joins."""
    n = len(x)
    edges = [0, n // 3, 2 * n // 3, n]
    spans = list(zip(("first", "middle", "last"), edges, edges[1:]))
    for at in joins:
        if not 0 < at < n:
            raise ValueError("Camera join outside the song")
        spans.extend([(f"before-{at}", max(0, at - 3 * RATE), at),
                      (f"after-{at}", at, min(n, at + 3 * RATE))])
    for label, start, stop in spans:
        if stop - start < 3:
            raise ValueError(f"Insufficient samples for alignment at {label}")
        # Pick the strongest 20 ms transient. Keep its context on the same side of a join.
        width = min(RATE // 50, stop - start)
        count = (stop - start) // width
        blocks = x[start:start + count * width].reshape(count, width, 2)
        energy = np.sum(np.diff(blocks, axis=1)**2, axis=(1, 2))
        peak = start + int(np.argmax(energy)) * width
        yield label, max(start, peak - RATE // 4), min(stop, peak + RATE // 4)


def alignment(x, y, label):
    """Per-channel timing of the reconstruction, never an auto-alignment of a single stem."""
    channels = []
    for left, right in zip(x.T, y.T):
        a, b = left.astype(float), right.astype(float)
        a -= a.mean()
        b -= b.mean()
        if min(rms(a), rms(b)) < 1e-7:
            raise ValueError(f"Insufficient signal for alignment at {label}")
        # Differentiate to keep the bass period from obscuring a shifted attack.
        diff = signal.correlate(np.diff(b), np.diff(a), mode="full", method="fft")
        lag = int(np.argmax(diff)) - (len(a) - 2)
        corr = float(np.mean(a * b) / (rms(a) * rms(b)))
        gain = db_change(rms(a), rms(b))
        if lag or corr < .6 or abs(gain) > 6:
            raise ValueError(f"Uncertain alignment at {label}: {lag} samples, r={corr:.3f}, {gain:.2f} dB")
        channels.append({"lagSamples": lag, "correlation": corr, "gainDb": gain})
    return {"window": label, "channels": channels}


def _inspect(x, dest, joins):
    checks, leakage = [], []
    for label, start, stop in attack_windows(x, joins):
        stems = [read_pcm(dest / f"{name}.wav", len(x), start, stop) for name in STEMS]
        check = alignment(x[start:stop], np.sum(stems, axis=0), label)
        checks.append({**check, "startSample": start, "endSample": stop})
        # Correlation is a cue for solo listening. Shared room sound can also explain it.
        for i, j in combinations(range(len(stems)), 2):
            a, b = stems[i], stems[j]
            if min(rms(a), rms(b)) > 1e-7:
                cross = np.einsum("ij,ij->", a, b, dtype=np.float64) / a.size
                leakage.append({"window": label, "pair": [STEMS[i], STEMS[j]],
                                "correlation": float(cross / (rms(a) * rms(b)))})
    return checks, sorted(leakage, key=lambda p: -abs(p["correlation"]))


def prepare(raw: Path, dest: Path, model: str = "htdemucs_ft", *, joins=()) -> dict:
    """Run deterministic local inference. The caller publishes this directory after success."""
    started = time.monotonic()
    engine = identity(model)
    import torch
    from demucs.apply import apply_model
    from demucs.htdemucs import HTDemucs
    from demucs.pretrained import get_model
    from demucs.repo import ModelLoadingError

    x = read_pcm(raw)
    source = _source(x)
    wav = torch.from_numpy(signal.resample_poly(x, MODEL_RATE, RATE, axis=0).T.copy())
    mono = wav.mean(0)
    mean, std = mono.mean(), mono.std()
    if not math.isfinite(float(std)) or std < 1e-7:
        raise ValueError("Insufficient mono signal for separation")
    wav.sub_(mean).div_(std)
    del mono
    # Demucs 4.0.1 uses torch.load's default weights-only reader on current torch.
    # Checkpoints include a fractional segment duration and NumPy 1.x float64 metrics.
    allowed = [HTDemucs, Fraction, np.dtype, type(np.dtype("float64")),
               (np._core.multiarray.scalar, "numpy.core.multiarray.scalar")]
    try:
        with torch.serialization.safe_globals(allowed):
            bag = get_model(model, repo=_repo())
    except (ModelLoadingError, UnpicklingError) as exc:
        raise ValueError("Cannot load local htdemucs_ft with the locked packages and approved types") from exc
    if (tuple(bag.sources) != STEMS or bag.samplerate != MODEL_RATE or bag.audio_channels != 2
            or not np.array_equal(bag.weights, np.eye(len(STEMS))) or len(bag.models) != len(STEMS)):
        raise ValueError("Unexpected htdemucs_ft model layout")

    dest.mkdir(parents=True, exist_ok=True)
    # The official bag has diagonal weights. Keep only one output from each network
    # so we never hold two complete four-source tensors for a long rehearsal.
    with torch.inference_mode():
        for i, (name, network) in enumerate(zip(STEMS, bag.models)):
            estimates = apply_model(network, wav[None], **SETTINGS)
            if estimates.shape != (1, len(STEMS), 2, wav.shape[-1]):
                raise ValueError(f"Unexpected separation dimensions for {name}")
            stem = estimates[0, i].mul_(std).add_(mean).T.contiguous().numpy()
            del estimates
            write_pcm(dest / f"{name}.wav", from_model_rate(stem, len(x)))
            del stem
    checks, leakage = _inspect(x, dest, joins)
    return {"engine": engine, "samples": len(x), "source": source, "alignment": checks,
            "leakage": leakage, "seconds": time.monotonic() - started}
