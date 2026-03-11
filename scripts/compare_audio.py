#!/usr/bin/env python3
import argparse
import math
import struct
import wave
from pathlib import Path


def _read_wav(path: Path):
    with wave.open(str(path), "rb") as wf:
        if wf.getsampwidth() != 2:
            raise ValueError(f"{path}: expected 16-bit PCM WAV")
        sr = wf.getframerate()
        channels = wf.getnchannels()
        frames = wf.readframes(wf.getnframes())
    count = len(frames) // 2
    data = struct.unpack("<" + "h" * count, frames)
    if channels == 1:
        return sr, [s / 32768.0 for s in data]
    out = []
    for i in range(0, len(data), channels):
        out.append(sum(data[i : i + channels]) / (channels * 32768.0))
    return sr, out


def _aiff_ext80_to_float(b: bytes) -> float:
    if len(b) != 10:
        raise ValueError("Invalid AIFF extended float length")
    expon = ((b[0] & 0x7F) << 8) | b[1]
    sign = -1.0 if (b[0] & 0x80) else 1.0
    mant = int.from_bytes(b[2:], byteorder="big", signed=False)
    if expon == 0 and mant == 0:
        return 0.0
    return sign * mant * (2.0 ** (expon - 16383 - 63))


def _read_aiff(path: Path):
    raw = path.read_bytes()
    if len(raw) < 12 or raw[0:4] != b"FORM" or raw[8:12] not in (b"AIFF", b"AIFC"):
        raise ValueError(f"{path}: not an AIFF/AIFC file")

    p = 12
    channels = None
    sample_size = None
    sr = None
    sample_bytes = None

    while p + 8 <= len(raw):
        ckid = raw[p : p + 4]
        cksz = int.from_bytes(raw[p + 4 : p + 8], "big")
        cstart = p + 8
        cend = cstart + cksz
        if cend > len(raw):
            break

        if ckid == b"COMM" and cksz >= 18:
            channels = int.from_bytes(raw[cstart : cstart + 2], "big")
            sample_size = int.from_bytes(raw[cstart + 6 : cstart + 8], "big")
            sr = int(round(_aiff_ext80_to_float(raw[cstart + 8 : cstart + 18])))
        elif ckid == b"SSND" and cksz >= 8:
            offset = int.from_bytes(raw[cstart : cstart + 4], "big")
            snd_data_start = cstart + 8 + offset
            sample_bytes = raw[snd_data_start:cend]

        p = cend + (cksz % 2)

    if channels is None or sample_size is None or sr is None or sample_bytes is None:
        raise ValueError(f"{path}: incomplete AIFF metadata")
    if sample_size != 16:
        raise ValueError(f"{path}: expected 16-bit AIFF, got {sample_size}-bit")

    count = len(sample_bytes) // 2
    data = struct.unpack(">" + "h" * count, sample_bytes[: count * 2])
    if channels == 1:
        return sr, [s / 32768.0 for s in data]
    out = []
    for i in range(0, len(data), channels):
        out.append(sum(data[i : i + channels]) / (channels * 32768.0))
    return sr, out


def read_audio(path: Path):
    header = path.read_bytes()[:12]
    if header.startswith(b"RIFF"):
        return _read_wav(path)
    if header.startswith(b"FORM") and header[8:12] in (b"AIFF", b"AIFC"):
        return _read_aiff(path)
    raise ValueError(f"{path}: unsupported format. Expected WAV or AIFF.")


def rms(vals):
    if not vals:
        return 0.0
    return math.sqrt(sum(v * v for v in vals) / len(vals))


def peak(vals):
    if not vals:
        return 0.0
    return max(abs(v) for v in vals)


def dbfs(x):
    if x <= 0:
        return -120.0
    return 20 * math.log10(x)


def resample_linear(samples, src_sr, dst_sr):
    if src_sr == dst_sr or not samples:
        return samples
    out_len = max(1, int(round(len(samples) * dst_sr / src_sr)))
    out = []
    max_i = len(samples) - 1
    for j in range(out_len):
        src_pos = j * (src_sr / dst_sr)
        i0 = int(src_pos)
        if i0 >= max_i:
            out.append(samples[max_i])
            continue
        frac = src_pos - i0
        v = samples[i0] * (1.0 - frac) + samples[i0 + 1] * frac
        out.append(v)
    return out


def main():
    parser = argparse.ArgumentParser(
        description="Compare your Audacity export against the reference demo output."
    )
    parser.add_argument("your_file", type=Path, help="Path to your cleaned mono WAV")
    parser.add_argument(
        "--ref",
        type=Path,
        default=Path(__file__).resolve().parents[1]
        / "assets"
        / "reference"
        / "voice_clean_reference.wav",
        help="Reference WAV path",
    )
    args = parser.parse_args()

    sr_ref, ref = read_audio(args.ref)
    sr_you, you = read_audio(args.your_file)

    if sr_ref != sr_you:
        print(
            f"Sample-rate mismatch detected (ref={sr_ref}, your={sr_you}); "
            f"resampling your file to {sr_ref} Hz for comparison."
        )
        you = resample_linear(you, sr_you, sr_ref)
        sr_you = sr_ref

    n = min(len(ref), len(you))
    ref = ref[:n]
    you = you[:n]

    diff = [a - b for a, b in zip(ref, you)]

    print(f"Compared {n} samples @ {sr_ref} Hz")
    print(f"Reference RMS: {dbfs(rms(ref)):.2f} dBFS")
    print(f"Your RMS:      {dbfs(rms(you)):.2f} dBFS")
    print(f"Reference Peak:{dbfs(peak(ref)):.2f} dBFS")
    print(f"Your Peak:     {dbfs(peak(you)):.2f} dBFS")
    print(f"Diff RMS:      {dbfs(rms(diff)):.2f} dBFS (lower is better)")

    # Rough pass/fail guideline. Different DAWs/settings may vary.
    if dbfs(rms(diff)) < -24:
        print("Result: PASS (close to reference)")
    else:
        print("Result: CHECK SETTINGS (difference is larger than expected)")


if __name__ == "__main__":
    main()
