#!/usr/bin/env python3
"""Tạo lại các tiếng hiệu ứng «tự tạo» của bộ (am-thanh/sfx/tu-tao/*.wav), chỉ dùng thư viện chuẩn của Python.

Mọi file trong am-thanh/sfx/tu-tao/ do chính script này sinh ra từ công thức toán (nhiễu lọc, sóng sin), không lấy
từ đâu khác; phát hành theo CC0 1.0. Chạy lại cho ra đúng từng byte (hạt giống ngẫu nhiên cố định):

    python3 tools/tao-sfx.py            # ghi đè am-thanh/sfx/tu-tao/
    python3 tools/tao-sfx.py --kiem     # chỉ so với file đang có
"""
import hashlib
import math
import random
import struct
import sys
import tempfile
import wave
from pathlib import Path

SR = 48000
REAL_OUT = Path(__file__).resolve().parent.parent / "am-thanh" / "sfx" / "tu-tao"


def env_ar(n, attack, shape=2.2):
    out = []
    for i in range(n):
        if i < attack:
            out.append(i / max(1, attack))
        else:
            out.append((1 - (i - attack) / max(1, n - attack)) ** shape)
    return out


def bandpass_sweep(noise, f0, f1, q=1.4, curve=1.0):
    """State-variable band-pass whose centre moves from f0 to f1 on a log scale."""
    n = len(noise)
    low = band = 0.0
    out = []
    lf0, lf1 = math.log(f0), math.log(f1)
    for i, x in enumerate(noise):
        fc = math.exp(lf0 + (lf1 - lf0) * (i / n) ** curve)
        f = 2 * math.sin(math.pi * min(fc, SR / 6) / SR)
        low += f * band
        high = x - low - band / q
        band += f * high
        out.append(band)
    return out


def normalize(sig, peak=0.89):
    m = max(abs(s) for s in sig) or 1.0
    return [s * peak / m for s in sig]


def pan(sig, p0, p1):
    n = len(sig)
    L, R = [], []
    for i, s in enumerate(sig):
        a = (p0 + (p1 - p0) * i / max(1, n - 1) + 1) * math.pi / 4
        L.append(s * math.cos(a))
        R.append(s * math.sin(a))
    return L, R


def whoosh(seed, dur, f0, f1, attack_frac, p=(-0.6, 0.6), q=1.4, curve=1.0):
    rnd = random.Random(seed)
    n = int(SR * dur)
    sig = bandpass_sweep([rnd.uniform(-1, 1) for _ in range(n)], f0, f1, q=q, curve=curve)
    e = env_ar(n, int(n * attack_frac))
    return pan(normalize([s * k for s, k in zip(sig, e)]), *p)


def tone(freqs, dur, decay, amps, vibrato=0.0, attack=0.004):
    out = []
    for i in range(int(SR * dur)):
        t = i / SR
        a = min(1.0, t / attack) * math.exp(-t / decay)
        v = 1 + vibrato * math.sin(2 * math.pi * 5 * t)
        out.append(a * sum(am * math.sin(2 * math.pi * f * v * t) for f, am in zip(freqs, amps)))
    return normalize(out, 0.8)


def pop(f_start, f_end, dur):
    n = int(SR * dur)
    out, ph = [], 0.0
    for i in range(n):
        t = i / n
        ph += 2 * math.pi * f_start * (f_end / f_start) ** t / SR
        out.append(math.sin(ph) * (1 - t) ** 3 * min(1.0, i / 60))
    return normalize(out, 0.85)


def shutter(seed):
    rnd = random.Random(seed)
    out = []
    for at, ln, g in ((0.0, 0.012, 1.0), (0.055, 0.02, 0.7)):
        out += [0.0] * max(0, int(SR * at) - len(out))
        n = int(SR * ln)
        out += [rnd.uniform(-1, 1) * g * (1 - i / n) ** 2 for i in range(n)]
    out += [0.0] * int(SR * 0.05)
    hp, prev = [], 0.0
    for s in out:
        hp.append(s - prev * 0.6)
        prev = s
    return normalize(hp, 0.8)


def sparkle(seed, dur=1.1, pings=11):
    rnd = random.Random(seed)
    n = int(SR * dur)
    out = [0.0] * n
    for _ in range(pings):
        st = int(rnd.uniform(0, dur * 0.7) * SR)
        f = rnd.choice([2093, 2349, 2637, 3136, 3520, 4186])
        g = rnd.uniform(0.5, 1.0) * 0.4
        for i in range(int(SR * 0.35)):
            if st + i >= n:
                break
            t = i / SR
            out[st + i] += math.sin(2 * math.pi * f * t) * math.exp(-t / 0.07) * g
    return normalize(out, 0.75)


def build():
    f = {
        "vut-nhanh-1.wav": whoosh(11, 0.45, 300, 3200, 0.55),
        "vut-nhanh-2.wav": whoosh(12, 0.40, 500, 4200, 0.6, p=(0.6, -0.6)),
        "vut-nhanh-3.wav": whoosh(13, 0.50, 250, 2600, 0.5, q=1.8),
        "vut-dai-1.wav": whoosh(21, 0.95, 180, 2400, 0.62, curve=1.4),
        "vut-dai-2.wav": whoosh(22, 1.10, 220, 3000, 0.7, p=(0.7, -0.7), curve=1.2),
        "vut-len.wav": whoosh(31, 0.80, 200, 6000, 0.85, p=(0, 0), curve=1.6),
        "vut-xuong.wav": whoosh(32, 0.70, 5000, 220, 0.15, p=(0, 0)),
        "vut-ngan.wav": whoosh(33, 0.24, 700, 3800, 0.5, p=(-0.3, 0.3)),
    }
    for name, sig in (
        ("bup-tron.wav", pop(900, 180, 0.12)),
        ("bup-cao.wav", pop(1600, 500, 0.09)),
        ("ting-sach.wav", tone([1318.5, 2637, 3955.5], 1.2, 0.35, [1, 0.35, 0.12])),
        ("ting-doi.wav", tone([1046.5, 1568, 2093], 0.9, 0.25, [1, 0.6, 0.2])),
        ("chuong-nho.wav", tone([880, 1760, 2640, 3520], 1.8, 0.6, [1, 0.5, 0.25, 0.12], vibrato=0.002)),
        ("chup-anh.wav", shutter(41)),
        ("lap-lanh-1.wav", sparkle(51)),
        ("lap-lanh-2.wav", sparkle(52, 1.4, 15)),
    ):
        f[name] = (sig, sig)
    return f


def write(out_dir, name, L, R):
    out_dir.mkdir(parents=True, exist_ok=True)
    frames = bytearray()
    for l, r in zip(L, R):
        frames += struct.pack("<hh", int(max(-1, min(1, l)) * 32767), int(max(-1, min(1, r)) * 32767))
    p = out_dir / name
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    return p


def main():
    files = build()
    if "--kiem" in sys.argv:
        bad = 0
        with tempfile.TemporaryDirectory() as td:
            for name, (L, R) in files.items():
                a = write(Path(td), name, L, R).read_bytes()
                b = (REAL_OUT / name).read_bytes() if (REAL_OUT / name).exists() else b""
                if hashlib.sha256(a).digest() != hashlib.sha256(b).digest():
                    print("KHAC:", name)
                    bad += 1
        print("KHOP HET" if not bad else f"{bad} file khac")
        sys.exit(1 if bad else 0)
    for name, (L, R) in files.items():
        print(write(REAL_OUT, name, L, R).name)


if __name__ == "__main__":
    main()
