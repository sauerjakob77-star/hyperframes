# SFX for the 24 s split-screen loop (dark stickman 02) -> 48 kHz stereo wav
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
def clamp(v, a, b): return min(b, max(a, v))
def prog(t, a, d): return clamp((t - a) / d, 0, 1)
PL, PR = -0.6, 0.6
# ---- segment 1: waiter vs jumper ----
for a, b in ((0.0, 0.9), (1.5, 1.85), (3.2, 3.9), (4.3, 4.65)):
    t = a + math.pi / 20
    while t < b: place("stepc", t, -29, at_onset=True, pan=PL); t += math.pi / 10
for i in range(6): place("pop", 0.3 + i * 0.95, -26, at_onset=True, pan=PL)
place("puff", 5.2, -30, at_onset=True, pan=PL)
tk = [(x + 40) / 240 for x in (190, 610, 1090)]; ld = [(x + 40) / 240 for x in (350, 810, 1330)]
t = math.pi / 30
while t < 6.0:
    if not any(a - 0.05 < t < b for a, b in zip(tk, ld)): place("stepc", t, -24, at_onset=True, pan=PR)
    t += math.pi / 15
for a in tk: place("whoosh", a, -24, at_onset=True, pan=PR)
for b in ld: place("land", b, -20, at_onset=True, pan=PR)
place("good", 6.3, -18, at_onset=True)
# ---- segment 2: safe vs curious ----
place("swish", 8.0, -20, at_onset=True)
t = 8.0 + math.pi / 18
while t < 14.2: place("stepc", t, -25, at_onset=True, pan=PR); t += math.pi / 9
for d in (200, 390, 580, 770, 960, 1150, 1340):
    t0 = 8.0 + (d - 70) / 230
    place("creak", t0, -27, cut=(0.0, 0.6), fo=0.2, at_onset=True, pan=PR)
    place("glow", t0 + 0.15, -27, at_onset=True, pan=PR)
place("puff", 13.8, -30, at_onset=True, pan=PL)
place("good", 14.3, -18, at_onset=True)
# ---- segment 3: excuses vs reps ----
place("swish", 16.0, -20, at_onset=True)
for k in range(10): place("page", 16.0 + k * 0.8, -27, cut=(0.0, 0.35), fo=0.1, at_onset=True, pan=PL)
for k in range(12): place("puff", 16.0 + 0.5 * k + 0.35, -27, at_onset=True, pan=PR)
place("cheer", 22.1, -28, cut=(0.0, 1.9), fo=0.6, at_onset=True, pan=PR)
place("good", 22.3, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
