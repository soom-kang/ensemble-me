"""Bounded phrase edits on a 48 kHz performance. Song fades and distribution gain live downstream."""

import hashlib
import math
import time
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d

from .audio_io import measure
from .separation import (MODEL_RATE, STEMS, alignment, attack_windows, db_change, from_model_rate,
                         identity, mono_like, prepare, read_pcm, rms, write_pcm)
from .sound import RATE, samples

__all__ = ["identity", "prepare", "mix"]

# Matchering 2.0.6 centers its 4096-tap FIR at 2048. scipy's "same"
# convolution crops 2047 leading samples. Reserve the final sample before
# processing and remove the fixed delay at 44.1 kHz, before resampling.
MATCH_DELAY = 1


def _number(value, low, high, name):
    if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
        raise ValueError(f"{name} must be between {low} and {high}")


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _span(item, length):
    if not isinstance(item, dict):
        raise ValueError("Expected a frame range")
    a, b = item.get("startFrame"), item.get("endFrame")
    if type(a) != int or type(b) != int or not 0 <= a < b or samples(b) > length:
        raise ValueError("Frame range outside song")
    return a, b


def _check_move(m, mode, mono):
    base = {"use", "stem", "role", "startFrame", "endFrame", "fadeFrames", "why"}
    if not base <= m.keys() or not _text(m["role"]) or not _text(m["why"]):
        raise ValueError("Every move needs a role, a reason and a transition")
    if m["use"] not in ("control", "stem") or m["stem"] not in STEMS:
        raise ValueError("Expected use=control or stem and a known Demucs group")
    fade = m["fadeFrames"]
    if type(fade) != int or fade < 1 or 2 * fade > m["endFrame"] - m["startFrame"]:
        raise ValueError("fadeFrames must fit twice inside the phrase")
    control = m["use"] == "control"
    studio = mode == "studio"
    if mode == "control" and not control:
        raise ValueError("control mode cannot add any separated waveform")
    allowed = base | {"eq"}
    if not control and m["role"] not in ("mask", "noise"):
        allowed.add("gainDb")
        if studio:
            allowed.update(("panDb", "compressor", "reflection"))
    if extra := m.keys() - allowed:
        raise ValueError(f"Unsupported move fields for {mode}/{m['use']}: {sorted(extra)}")

    eq = m.get("eq", [])
    if not isinstance(eq, list) or len(eq) > 3:
        raise ValueError("eq must be a list of at most three filters")
    cap = 1 if control else 3 if studio else 2
    if m["role"] == "mask":
        cap = 2 if studio and not control else 1
    if m["role"] == "noise":
        cap = 2
    if (control or m["role"] in ("mask", "noise")) and len(eq) != 1:
        raise ValueError("control, mask and noise moves require one filter")
    for band in eq:
        if not isinstance(band, dict) or set(band) != {"type", "hz", "q", "db"}:
            raise ValueError("Every EQ band needs type, hz, q and db")
        kind = band["type"]
        if kind not in ("peak", "highShelf", "lowShelf", "notch") or control and kind != "peak":
            raise ValueError("Unsupported EQ type. control accepts only a peak filter")
        if (kind == "notch") != (m["role"] == "noise"):
            raise ValueError("Narrow cuts require role=noise and type=notch")
        _number(band["hz"], 20, 20000, "hz")
        if kind == "notch":
            _number(band["q"], 8, 40, "q")
        else:
            _number(band["q"], .3, 1.4 if kind == "peak" else .70711, "q")
        _number(band["db"], -cap, 0 if m["role"] in ("mask", "noise") else cap, "db")
    if sum(abs(b["db"]) for b in eq) > cap:
        raise ValueError(f"Combined EQ exceeds {cap} dB")

    _number(m.get("gainDb", 0), -2 if studio else -1, 2 if studio else 1, "gainDb")
    _number(m.get("panDb", 0), -1, 1, "panDb")
    if mono and m.get("panDb"):
        raise ValueError("Pan disabled for a mono or near-mono source")
    if "compressor" in m:
        c = m["compressor"]
        if not isinstance(c, dict) or set(c) != {"thresholdDb", "ratio", "attackMs", "releaseMs"}:
            raise ValueError("Invalid compressor settings")
        _number(c["thresholdDb"], -80, 0, "thresholdDb")
        _number(c["ratio"], 1, 2, "ratio")
        _number(c["attackMs"], 20, 1000, "attackMs")
        _number(c["releaseMs"], 20, 3000, "releaseMs")
    if "reflection" in m:
        r = m["reflection"]
        if (not isinstance(r, dict) or set(r) != {"delayMs", "db", "dryConfirmed", "quote"}
                or r["dryConfirmed"] is not True or not _text(r["quote"])):
            raise ValueError("A short reflection requires a user request and confirmed dry source")
        _number(r["delayMs"], 5, 30, "delayMs")
        _number(r["db"], -60, -18, "reflection.db")
    if not (m.get("gainDb") or m.get("panDb") or "compressor" in m or "reflection" in m
            or any(b["db"] for b in eq)):
        raise ValueError("Use holds for unchanged phrases")


def _moves(config, length, mono):
    mode = config["mode"]
    if mode not in ("balanced", "control", "studio"):
        raise ValueError("Only corrected modes use the mixing engine")
    moves, holds = config["moves"], config["holds"]
    if not isinstance(moves, list) or not isinstance(holds, list):
        raise ValueError("moves and holds must be lists")
    reserved = [(*_span(h, length), None) for h in holds]
    if not all(_text(h.get("why")) for h in holds):
        raise ValueError("Every hold needs a reason")
    for m in moves:
        a, b = _span(m, length)
        _check_move(m, mode, mono)
        # A control move changes the stereo original, so it reserves every stem.
        group = m["stem"] if m["use"] == "stem" else None
        if any(a < end and b > start and (not group or not other or group == other)
               for start, end, other in reserved):
            raise ValueError(f"Move [{a}, {b}) overlaps the same stem, a control move or a hold")
        reserved.append((a, b, group))
    return sorted(moves, key=lambda item: item["startFrame"])


def _process(plugins, x):
    """One fresh processor per phrase, contiguous channels-first blocks, bounded drain."""
    from pedalboard import Pedalboard

    board = Pedalboard(plugins)
    block = 65536
    out = np.empty_like(x)
    written = 0
    for i in range(0, len(x) + 2 * block, block):
        data = x[i:i + block]
        if len(data) < 3:  # avoid ambiguous channel layout on a short last block
            data = np.pad(data, ((0, block - len(data)), (0, 0)))
        result = board.process(np.ascontiguousarray(data.T), RATE, reset=False)
        if result.ndim == 1 and x.shape[1] == 1:
            result = result[None]
        if result.ndim != 2 or len(result) != x.shape[1] or not np.isfinite(result).all():
            raise ValueError("Invalid Pedalboard output")
        count = min(len(x) - written, result.shape[1])
        out[written:written + count] = result[:, :count].T
        written += count
        if written == len(x):
            return out
    raise ValueError("Pedalboard did not return the complete phrase")


def _filter(band):
    from pedalboard import HighShelfFilter, LowShelfFilter, PeakFilter

    plugin = {"lowShelf": LowShelfFilter, "highShelf": HighShelfFilter,
              "notch": PeakFilter, "peak": PeakFilter}[band["type"]]
    return plugin(cutoff_frequency_hz=band["hz"], gain_db=band["db"], q=band["q"])


def _envelope(stem, band):
    """The only information a control move takes from a stem is one smooth scalar per sample."""
    # At high centers with a low Q the nominal upper edge can exceed Nyquist.
    half = .5 / band["q"]
    factor = math.hypot(1., half) + half
    edges = (band["hz"] / factor, min(RATE / 2 - 1, band["hz"] * factor))
    sos = signal.butter(2, edges, btype="bandpass", fs=RATE, output="sos")
    energy = np.square(signal.sosfilt(sos, stem, axis=0)).mean(axis=1)
    env = np.sqrt(np.maximum(0, uniform_filter1d(energy, size=int(.15 * RATE))))
    high = float(np.percentile(env, 95))
    if high < 1e-7:
        raise ValueError("No reliable energy for control. Hold this phrase instead.")
    return np.clip(env / high, 0, 1).astype(np.float32)[:, None]


def _control_delta(x, band, envelope):
    return (_process([_filter(band)], x) - x) * envelope


def _stem_delta(stem, move, stats):
    from pedalboard import Compressor, Gain

    plugins = []
    if move.get("gainDb"):
        plugins.append(Gain(gain_db=move["gainDb"]))
    plugins.extend(_filter(band) for band in move.get("eq", []))
    processed = _process(plugins, stem) if plugins else stem.copy()
    if c := move.get("compressor"):
        # Feed one peak detector. Applying a single gain to both channels preserves balance.
        detector = np.max(np.abs(processed), axis=1, keepdims=True)
        plugin = Compressor(threshold_db=c["thresholdDb"], ratio=c["ratio"],
                            attack_ms=c["attackMs"], release_ms=c["releaseMs"])
        level = _process([plugin], detector)
        gain = np.divide(level, detector, out=np.ones_like(level), where=detector > 1e-10)
        stats["maxReductionDb"] = db_change(float(gain.min()), 1)
        if stats["maxReductionDb"] > 2 or gain.max() > 1.00001:
            raise ValueError("Compressor gain outside 0 to -2 dB. Use a gentler setting.")
        processed *= gain
    if pan := move.get("panDb"):
        processed[:, 0 if pan > 0 else 1] *= 10 ** (-abs(pan) / 20)
    if r := move.get("reflection"):
        lag = round(r["delayMs"] * RATE / 1000)
        # One copy of this phrase only. No feedback, pre-roll or tail beyond its boundaries.
        processed[lag:] += processed[:-lag] * (10 ** (r["db"] / 20))
    stats["stemChangeDb"] = db_change(rms(stem), rms(processed))
    return processed - stem


def _change(x, y):
    mono = db_change(rms(x.mean(axis=1)), rms(y.mean(axis=1)))
    stereo = db_change(rms(x), rms(y))
    if abs(mono - stereo) > 1:
        raise ValueError("Mono balance changed by more than 1 dB")
    before, after = _phase(x), _phase(y)
    if before is not None and after is not None and abs(after - before) > .15:
        raise ValueError("Stereo correlation changed by more than 0.15")
    return {"changeDb": stereo, "monoChangeDb": mono, "peak": float(np.max(np.abs(y))),
            "lrBefore": before, "lrAfter": after, "deltaRms": rms(y - x)}


def _phase(x):
    left, right = x.T
    power = rms(left) * rms(right)
    if power < 1e-14:
        return None
    return float(np.einsum("i,i->", left, right, dtype=np.float64) / (len(x) * power))


def _apply(x, stems, move, mono):
    a, b, fade = move["startFrame"], move["endFrame"], move["fadeFrames"]
    start, stop = samples(a), samples(b)
    original = x[start:stop]
    if move.get("panDb") and mono_like(original):
        raise ValueError("Pan disabled for a mono or near-mono phrase")
    stats = {"startFrame": a, "endFrame": b, "use": move["use"], "stem": move["stem"]}
    stem = read_pcm(stems / f"{move['stem']}.wav", len(x), start, stop)
    if move["use"] == "control":
        band = move["eq"][0]
        delta = _control_delta(original, band, _envelope(stem, band))
    else:
        delta = _stem_delta(stem, move, stats)
        if mono:
            delta[:] = delta.mean(axis=1, keepdims=True)
    for edge, size in ((delta, samples(a + fade) - start), (delta[::-1], stop - samples(b - fade))):
        edge[:size] *= np.sin(np.linspace(0, np.pi / 2, size, dtype=np.float32))[:, None] ** 2
    changed = original + delta
    if not np.isfinite(changed).all():
        raise ValueError("Non-finite phrase")
    stats.update(_change(original, changed))
    if not stats["deltaRms"]:
        raise ValueError("Move had no effect. Hold this phrase instead.")
    label, first, last = max(attack_windows(original), key=lambda p: rms(original[p[1]:p[2]]))
    stats["alignment"] = alignment(original[first:last], changed[first:last], label)
    return start, stop, delta, stats


def _match(own, reference, folder, mg):
    """Give Matchering decoded local PCM only. No FFmpeg fallback on the reference path."""
    config = mg.Config(internal_sample_rate=MODEL_RATE, temp_folder=str(folder))
    with sf.SoundFile(reference) as f:
        if max(len(own) / RATE, len(f) / f.samplerate) > config.max_length:
            raise ValueError("Matchering input over 15 minutes")
        if not len(f) or f.channels != 2 or mono_like(own):
            raise ValueError("Reference matching requires stereo on both sides")
        ref = f.read(dtype="float32")
        if len(ref) != len(f) or not np.isfinite(ref).all() or mono_like(ref):
            raise ValueError("Invalid, mono or near-mono reference")
        sf.write(folder / "source.wav", ref, f.samplerate, subtype="FLOAT")
    del ref
    target, output = folder / "target.wav", folder / "matched.wav"
    with sf.SoundFile(target, "x", MODEL_RATE, 2, subtype="FLOAT") as f:
        f.write(signal.resample_poly(own, MODEL_RATE, RATE, axis=0))
        f.write(np.zeros((MATCH_DELAY, 2), dtype=np.float32))
    result = mg.Result(str(output), "FLOAT", use_limiter=False, normalize=False)
    mg.process(target=str(target), reference=str(folder / "source.wav"), results=[result], config=config)
    with sf.SoundFile(output) as f:
        if (f.samplerate, f.subtype, f.channels) != (MODEL_RATE, "FLOAT", 2):
            raise ValueError("Unexpected Matchering output format")
        f.seek(MATCH_DELAY)
        return from_model_rate(f.read(dtype="float32"), len(own))


def _band_rms(x, low, high):
    sos = signal.butter(2, (low, high), btype="bandpass", fs=RATE, output="sos")
    state = np.zeros((len(sos), 2, 2))
    total = 0.
    for i in range(0, len(x), RATE):
        block, state = signal.sosfilt(sos, x[i:i + RATE], axis=0, zi=state)
        total += float(np.sum(block ** 2))
    return math.sqrt(total / x.size)


def _reference_limits(own, candidate, moves):
    """Loudness-match first, then measure additional changes against the self mix."""
    base, before = measure(own), measure(candidate)
    if None in (*base.values(), *before.values()):
        raise ValueError("Reference loudness unavailable")
    gain = base["lufs"] - before["lufs"]
    candidate *= 10 ** (gain / 20)
    if not np.isfinite(candidate).all():
        raise ValueError("Non-finite reference candidate")
    after = measure(candidate)
    if None in after.values() or abs(base["lufs"] - after["lufs"]) > .2:
        raise ValueError("Reference loudness mismatch")
    stats = _change(own, candidate)
    side = db_change(rms(own[:, 0] - own[:, 1]), rms(candidate[:, 0] - candidate[:, 1]))
    bands = {f"{a}-{b}": db_change(_band_rms(own, a, b), _band_rms(candidate, a, b))
             for a, b in ((20, 250), (250, 4000), (4000, 20000))}
    if max(abs(v) for v in (*bands.values(), side, stats["monoChangeDb"],
                            base["lra"] - after["lra"], base["peak"] - after["peak"])) > 1:
        raise ValueError("Reference band, stereo, mono, dynamics or attack change exceeds 1 dB")

    # Check every edited phrase, plus the intervening music in short windows.
    ranges = [(samples(m["startFrame"]), samples(m["endFrame"])) for m in moves]
    ranges.extend((i, min(i + 3 * RATE, len(own))) for i in range(0, len(own), 3 * RATE))
    largest = 0.
    for a, b in ranges:
        original, change = own[a:b], candidate[a:b]
        if max(rms(original), rms(change)) < 1e-6:
            continue
        delta = _change(original, change)
        largest = max(largest, abs(delta["changeDb"]), abs(delta["monoChangeDb"]))
        if largest > 1:
            raise ValueError(f"Reference phrase change exceeds 1 dB at sample {a}")
    checks = [alignment(own[a:b], candidate[a:b], label) for label, a, b in attack_windows(own)]
    return {"gainDb": gain, "self": base, "matched": after, "bandChangeDb": bands,
            "sideChangeDb": side, "maxPhraseChangeDb": largest, "alignment": checks}


def _reference(own, reference, config, moves, dest):
    choice = config.get("referenceChoice", "self")
    review = config.get("referenceReview")
    if choice not in ("self", "reference") or (review is not None and choice != "reference"):
        raise ValueError("Invalid referenceChoice or referenceReview")
    if reference is None:
        if choice != "self":
            raise ValueError("Reference selection requires a reference")
        return own, {"status": "absent"}
    if config["mode"] != "studio" or reference.resolve() != reference.absolute() or not reference.is_file():
        raise ValueError("Reference must be a local Studio file without links")
    if config["holds"]:
        if choice == "reference":
            raise ValueError("A reference cannot override holds or original-sound exceptions")
        return own, {"status": "excluded", "why": "holds or original-sound exceptions"}

    import matchering as mg
    from matchering.log import ModuleError

    info = {"version": version("matchering"), "internalSampleRate": MODEL_RATE,
            "delayCompensationSamples": MATCH_DELAY, "limiter": False, "normalize": False}
    if info["version"] != "2.0.6":
        raise ValueError("Matchering delay compensation requires version 2.0.6")
    try:
        with TemporaryDirectory(dir=dest.parent) as tmp:
            candidate = _match(own, reference, Path(tmp), mg)
        info.update(_reference_limits(own, candidate, moves))
    except (ModuleError, ValueError, sf.LibsndfileError, FloatingPointError) as exc:
        if choice == "reference":
            raise ValueError(f"Selected reference candidate is ineligible: {exc}") from exc
        return own, {**info, "status": "excluded", "why": str(exc)}

    digest = hashlib.sha256(candidate.astype("<f4", copy=False)).hexdigest()
    if choice == "reference":
        if not isinstance(review, dict) or review.get("pcmHash") != digest or not _text(review.get("why")):
            raise ValueError("Listen to this exact reference candidate before selecting it")
        write_pcm(dest.with_name("self.wav"), own)
        info["selfFile"] = "self.wav"
    write_pcm(dest.with_name("reference.wav"), candidate)
    info.update(status="selected" if choice == "reference" else "candidate",
                file="reference.wav", pcmHash=digest)
    return (candidate if choice == "reference" else own), info


def mix(raw: Path, stems: Path, config: dict, dest: Path, reference: Path | None = None) -> dict:
    """Render into fresh staging files. Only a reviewed Studio candidate can replace the self mix."""
    started = time.monotonic()
    x = read_pcm(raw)
    mono = mono_like(x)
    moves = _moves(config, len(x), mono)
    versions = {p: version(p) for p in ("pedalboard", "numpy", "scipy", "soundfile")}
    own, report = x.copy(), []
    for move in moves:
        a, b, delta, stats = _apply(x, stems, move, mono)
        own[a:b] += delta
        report.append(stats)
    for move, stats in zip(moves, report):
        a, b = samples(move["startFrame"]), samples(move["endFrame"])
        stats["combined"] = _change(x[a:b], own[a:b])
    dest.parent.mkdir(parents=True, exist_ok=True)
    result, ref = _reference(own, reference, config, moves, dest)
    change = _change(x, result)
    write_pcm(dest, result)
    holds = [{k: h[k] for k in ("startFrame", "endFrame", "why")} for h in config["holds"]]
    return {"versions": versions, "samples": len(x), "monoLike": mono, "moves": report,
            "holds": holds, "reference": ref, "overall": change,
            "seconds": time.monotonic() - started}
