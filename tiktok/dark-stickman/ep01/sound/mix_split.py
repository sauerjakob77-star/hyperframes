# SFX for the 15.2 s split-screen loop (dark stickman 01) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 24.0; N = int(DUR * SR)
A, B, music, out = sys.argv[1:5]; C = os.environ.get("SFX3", "")
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_cache = {}
def get(n):
    if n in _cache: return _cache[n]
    for d in (A, B, C):
        p = os.path.join(d, n + ".wav")
        if os.path.exists(p): _cache[n] = dec(p); return _cache[n]
    raise SystemExit("missing " + n)
mix = np.zeros((N, 2))
def onset(x):
    e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False, pan=0.0):
    x = get(n) if isinstance(n, str) else n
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
import math
def dur(n): return len(get(n)) / SR
def clamp(v, a, b): return min(b, max(a, v))
def prog(t, a, d): return clamp((t - a) / d, 0, 1)
def lerp(a, b, u): return a + (b - a) * u
# a water drop: a short rising sine "plink"
_n = int(0.09 * SR); _t = np.arange(_n) / SR
_f = 900 + 1500 * (_t / 0.09) ** 0.6
DRIP = np.sin(2 * np.pi * np.cumsum(_f) / SR) * np.exp(-_t * 45); DRIP = np.stack([DRIP, DRIP], 1)
PL, PR = -0.6, 0.6
# ---- segment 1: complainer vs fixer ----
t = 0.0
while t < 8.0:
    land = t + 0.5
    if land < 8.0: place(DRIP, land, -20 + 4 * prog(land, 0, 7), pan=PL)
    t += 1 / lerp(5, 11, prog(t, 0, 7))
t = 0.0
while t < 1.6:
    place(DRIP, t + 0.5, -20, pan=PR); t += 0.2
for i in range(8): place("pop", 0.05 + i * 0.92, -25, at_onset=True, pan=PL)
place("tape", 1.2, -18, cut=(0.0, 0.55), fo=0.1, pan=PR)
t = 1.75 + math.pi / 14
while t < 4.4: place("mopsw", t, -27, cut=(0.0, 0.4), fo=0.1, at_onset=True, pan=PR); t += math.pi / 7
place("good", 6.1, -21, at_onset=True)
# ---- segment 2: talker vs walker ----
place("swish", 8.0, -20, at_onset=True)
t = 8.0 + math.pi / 9
while t < 14.4: place("stepc", t, -21, at_onset=True, pan=PR); t += math.pi / 9
for i in range(9):
    t0 = 8.1 + i * 0.72; place("pop", t0, -24, at_onset=True, pan=PL); place("stepc", t0 + 1.05, -30, at_onset=True, pan=PL)
place("good", 14.4, -16, at_onset=True)
place("widehit", 14.45, -20, at_onset=True)
# ---- segment 3: scroller vs reader ----
place("swish", 16.0, -20, at_onset=True)
t = 16.0 + math.pi / 14
while t < 24: place("tapph", t, -24, at_onset=True, pan=PL); t += math.pi / 7
t = 16.0
while t < 22.5: place("pageturn", t + 0.1, -25, cut=(0.0, 0.5), fo=0.15, pan=PR); t += 0.625
for b in range(4, 53, 4): place("book", 16.2 + 6.0 * b / 52, -31, at_onset=True, pan=PR)
place("good", 22.5, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
