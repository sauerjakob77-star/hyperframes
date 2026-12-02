"""Opening hit (whoosh + impact) and a quiet music bed, generated in code.

Writes assets/sfx/bed.wav, the same length as the film. Deterministic (seeded noise).
Usage: python3 sound/make_sfx.py <duration_seconds>
"""
import sys, os
import numpy as np, soundfile as sf

SR = 48000
dur = float(sys.argv[1])
n = int(dur * SR)
t = np.arange(n) / SR
rng = np.random.default_rng(7)
out = np.zeros(n)

# whoosh: noise swept upward over 0.0-0.35 s, then the impact at 0.30 s
w = int(0.35 * SR)
noise = rng.standard_normal(w)
env = np.sin(np.linspace(0, np.pi, w)) ** 2
# crude rising band-pass: difference of two moving averages that shorten over time
whoosh = np.zeros(w)
for i in range(w):
    k = int(40 - 35 * i / w) + 2
    a = noise[max(0, i - k):i + 1].mean()
    b = noise[max(0, i - 2 * k):i + 1].mean()
    whoosh[i] = a - b
whoosh = whoosh / (np.abs(whoosh).max() + 1e-9) * env * 0.55
out[:w] += whoosh

i0 = int(0.30 * SR)
L = int(0.9 * SR)
tt = np.arange(L) / SR
boom = np.sin(2 * np.pi * (55 + 60 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 5.5) * 0.9
click = rng.standard_normal(L) * np.exp(-tt * 60) * 0.25
out[i0:i0 + L] += (boom + click)[: n - i0]

# music bed: soft minor pad (A2 E3 A3 C4) with slow swell and a gentle 100 bpm pulse
pad = np.zeros(n)
for f, g in [(110, 1.0), (164.81, 0.7), (220, 0.6), (261.63, 0.45)]:
    pad += g * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 0.5))
pad *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * t))
beat = 60 / 100
ph = (t % beat) / beat
pulse = np.sin(2 * np.pi * 70 * t) * np.exp(-ph * 9) * 0.6
bed = (pad / 4 + pulse) * 0.055
fade_in = np.clip((t - 0.25) / 1.2, 0, 1)
fade_out = np.clip((dur - t) / 1.5, 0, 1)
out += bed * fade_in * fade_out

# optional knuckle cracks: python3 sound/make_sfx.py <dur> <t1,t2,...>
if len(sys.argv) > 2:
    for tc in [float(x) for x in sys.argv[2].split(",") if x]:
        j = int(tc * SR)
        Lc = int(0.12 * SR)
        tt = np.arange(Lc) / SR
        snap = rng.standard_normal(Lc) * np.exp(-tt * 140)
        snap = np.diff(np.concatenate([[0], snap]))  # brighter
        thump = np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 45)
        crack = (snap * 0.9 + thump * 0.5)
        for k, dt in enumerate([0.0, 0.018, 0.041]):  # a tiny triple pop
            jj = j + int(dt * SR)
            seg = crack[: max(0, min(Lc, n - jj))] * (1.0 - 0.3 * k)
            out[jj:jj + len(seg)] += seg

out = np.clip(out, -0.98, 0.98)
os.makedirs("assets/sfx", exist_ok=True)
sf.write("assets/sfx/bed.wav", np.stack([out, out], axis=1).astype(np.float32), SR)
print("wrote assets/sfx/bed.wav", round(dur, 2), "s")
