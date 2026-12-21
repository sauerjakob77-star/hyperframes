"""Calm sound kit for Split Orbit videos (after the user's sound reference of 2026-12-21):
a warm synth pad bed, soft round sub pops for bursts, and gentle bell plinks on a pentatonic scale
for collisions. Everything is synthesized here, deterministic with a fixed seed.
"""
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(11)
# A minor pentatonic, two and a half octaves for plinks
PENTA = [440.0 * 2 ** (s / 12) for s in [0, 3, 5, 7, 10, 12, 15, 17, 19, 22, 24, 27, 29]]


def lowpass(x, hz, order=2):
    return sosfilt(butter(order, hz, "low", fs=SR, output="sos"), x)


def pad(dur, brightness, chord=(55.0, 82.41, 110.0, 130.81, 164.81, 196.0, 246.94)):
    """A warm detuned-saw pad. brightness(t) in 0..1 sets the filter, sampled every 50 ms."""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k, f in enumerate(chord):
        for det in (-0.35, 0.0, 0.35):
            ph = (f * 2 ** (det / 120) * t + rng.random()) % 1.0
            x += (2 * ph - 1) * (0.6 if k == 0 else 0.35)
    x *= 1 + 0.12 * np.sin(2 * np.pi * 0.11 * t)
    out = np.zeros(n); blk = int(0.05 * SR)
    zi_lp = None
    for i in range(0, n, blk):
        hz = 350 + 1700 * float(brightness(i / SR))
        sos = butter(2, hz, "low", fs=SR, output="sos")
        from scipy.signal import sosfilt_zi
        if zi_lp is None: zi_lp = sosfilt_zi(sos) * 0
        y, zi_lp = sosfilt(sos, x[i:i + blk], zi=zi_lp); out[i:i + blk] = y
    fade = np.clip(t / 1.2, 0, 1)
    return out * fade / (np.abs(out).max() + 1e-9)


def plink(freq, dur=0.45):
    """A soft glockenspiel-like bell."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2.76 * t) * np.exp(-t / 0.05) + 0.12 * np.sin(2 * np.pi * freq * 5.4 * t) * np.exp(-t / 0.02)
    return x * (1 - np.exp(-t / 0.003)) * np.exp(-t / (dur * 0.33))


def soft_pop(f0=150.0, f1=55.0, dur=0.6):
    """A round, dark sub pop with a breath of air - the burst."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.05); ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * (1 - np.exp(-t / 0.006)) * np.exp(-t / (dur * 0.35))
    air = lowpass(rng.standard_normal(n), 900) * np.exp(-t / 0.06) * 0.6
    return body + air


def bloop(f0=320.0, f1=120.0, dur=0.35):
    """A rounded bubble pop, softer and higher than the sub."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.04); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * (1 - np.exp(-t / 0.004)) * np.exp(-t / (dur * 0.3))


def swell(dur, f=110.0):
    """A soft filtered swell that grows into the next event."""
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    x = np.zeros(n)
    for m in (1, 1.5, 2, 3):
        x += np.sin(2 * np.pi * f * m * t + rng.random() * 6) / m
    return x * u ** 2 * (1 - np.exp(-(1 - u + 1e-3) / 0.02))
