"""ep31 The Quicksand - SFX mix."""
# SFX mix (mixlib inlined)
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 24.0; N = int(DUR * SR)
A, out = sys.argv[1:3]
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_cache = {}
def get(n):
    if n not in _cache: _cache[n] = dec(os.path.join(A, n + ".wav"))
    return _cache[n]
mix = np.zeros((N, 2))
def onset(x):
    e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False, pan=0.0):
    x = get(n)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    if length:
        k = int(np.ceil(length * SR / len(x))); x = np.tile(x, (k, 1))[: int(length * SR)]
    if at_onset: t0 = max(0.0, t0 - onset(x))
    x = x.copy(); n_ = len(x)
    if fi: k = min(n_, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n_, int(fo * SR)); x[n_ - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(N, i + n_)
    pg = np.array([min(1.0, 1 - pan), min(1.0, 1 + pan)])
    mix[i:j] += x[: j - i] * 10 ** (gain / 20) * pg

# ---- ep31 The Quicksand ----
place("room", 0.0, -10, fo=0.5, length=24)
# DISCIPLINE: slow steady steps through the sand, then firm ground
t = 0.6
while t < 17.2: place("mud", t, -21, at_onset=True, pan=0.15); t += 1.0
for t in (17.5, 18.0, 18.5, 19.0): place("stone", t, -15, at_onset=True, pan=0.25)
# EGO: full sprint, slowing down, then stuck
t = 0.35
while t < 8.3:
    place("mud", t, -17, at_onset=True, pan=-0.1)
    t += 0.24 if t < 5.5 else 0.24 + 0.22 * (t - 5.5)
# TALENT: sprints, then sinking
for a, b in [(1, 2), (6, 6.8), (11.6, 12.1)]:
    t = a
    while t < b: place("mud", t, -18, at_onset=True); t += 0.25
place("snore", 14.0, -22, length=9.5, fi=0.4, fo=1.0)
# MOTIVATION: thrashing, then gone
for t in (0.3, 0.8, 1.3, 1.8, 2.4, 3.1, 3.9):
    place("splash", t, -17, at_onset=True, pan=-0.2)
place("bigsplash", 9.0, -14, at_onset=True, pan=-0.2)
for t in (9.6, 10.2, 10.9): place("splash", t, -16, at_onset=True, pan=-0.2)
place("bubble", 12.0, -16, at_onset=True, pan=-0.2)
# EGO goes under slowly
place("bubble", 17.6, -18, at_onset=True)
# bubbles
for t in (1.0, 5.4, 6.8, 7.4, 9.0, 9.2, 10.6, 15.0): place("pop", t, -14, at_onset=True)
# OUT. — lamp lights
place("swell", 16.6, -12, length=3.0, fo=1.0)
place("ding", 17.3, -12, at_onset=True)
place("thud", 19.0, -10, at_onset=True); place("thud", 20.0, -8, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
