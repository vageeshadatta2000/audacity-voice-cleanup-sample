#!/usr/bin/env python3
import math
import random
import struct
import wave
from pathlib import Path

SR = 16000
DURATION_S = 8
N = SR * DURATION_S

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "assets" / "raw" / "voice_noisy.wav"
REF_PATH = ROOT / "assets" / "reference" / "voice_clean_reference.wav"


def clamp(x: float) -> float:
    if x > 1.0:
        return 1.0
    if x < -1.0:
        return -1.0
    return x


def write_wav(path: Path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        data = bytearray()
        for s in samples:
            data.extend(struct.pack("<h", int(clamp(s) * 32767)))
        wf.writeframes(data)


def make_raw_samples():
    rng = random.Random(42)
    out = []
    for n in range(N):
        t = n / SR
        # Envelope that mimics short spoken phrases.
        phrase = (
            (0.0 <= t < 1.6)
            or (2.2 <= t < 3.9)
            or (4.5 <= t < 6.3)
            or (6.7 <= t < 7.7)
        )
        env = 0.55 if phrase else 0.0

        # Speech-like harmonic stack.
        f0 = 130 + 25 * math.sin(2 * math.pi * 0.9 * t)
        voice = (
            0.55 * math.sin(2 * math.pi * f0 * t)
            + 0.28 * math.sin(2 * math.pi * 2.1 * f0 * t)
            + 0.15 * math.sin(2 * math.pi * 3.2 * f0 * t)
        )
        voice *= env

        # Typical recording artifacts.
        hum = 0.035 * math.sin(2 * math.pi * 60 * t)
        hiss = 0.02 * (rng.random() * 2 - 1)
        dc = 0.008

        sample = voice + hum + hiss + dc
        out.append(clamp(sample))
    return out


def cleanup_chain(samples):
    # 1) Remove DC offset.
    mean = sum(samples) / len(samples)
    s = [x - mean for x in samples]

    # 2) One-pole high-pass to tame low-frequency hum/rumble.
    hp = []
    y_prev = 0.0
    x_prev = 0.0
    alpha = 0.985
    for x in s:
        y = alpha * (y_prev + x - x_prev)
        hp.append(y)
        y_prev = y
        x_prev = x

    # 3) Basic noise gate for non-speech regions.
    gated = []
    thr = 0.03
    for x in hp:
        if abs(x) < thr:
            gated.append(0.45 * x)
        else:
            gated.append(x)

    # 4) Simple compressor above threshold.
    comp = []
    comp_thr = 0.2
    ratio = 3.0
    for x in gated:
        ax = abs(x)
        if ax <= comp_thr:
            y = x
        else:
            extra = ax - comp_thr
            ax2 = comp_thr + extra / ratio
            y = math.copysign(ax2, x)
        comp.append(y)

    # 5) Normalize peak to -1 dBFS.
    peak = max(max(comp), -min(comp), 1e-9)
    target = 10 ** (-1.0 / 20.0)
    gain = target / peak
    out = [clamp(x * gain) for x in comp]
    return out


def main():
    raw = make_raw_samples()
    ref = cleanup_chain(raw)
    write_wav(RAW_PATH, raw)
    write_wav(REF_PATH, ref)
    print(f"Wrote {RAW_PATH}")
    print(f"Wrote {REF_PATH}")


if __name__ == "__main__":
    main()
