"""Dark Stickman 28 "The Rocks" (stacked split screen: CLEARS EVERY ROCK above, LETS HIM FALL below), 24 s.
AGE counts 5 -> 18 while parent and kid walk. Above, the parent sweeps every rock out of the way: FALLS 00.
Below, the parent lets the kid trip and get up again and again (FALLS 01 -> 12), the kid glows gold.
At 18 both parents stop at the sign. The top kid trips over the first rock, stays down: "I CAN'T GET UP."
The bottom kid falls (13), gets straight up and walks on. End: "HE NEVER FELL." / "SO HE NEVER LEARNED TO GET UP."
"""
# SFX mix (mixlib inlined). Usage: python3 mix_split.py <sfx dir> <out.wav>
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

# ---- ep28 The Rocks ----
import math
def h(k): s = math.sin(k * 127.1 + 311.7) * 43758.5453; return s - math.floor(s)
place("room", 0.0, -10, fo=0.5, length=24)
# AGE ticks 5 -> 18
for k in range(1, 14): place("tick", 0.3 + k / 13 * 13.2, -22, at_onset=True)
# top: the broom never stops, every rock flicked away
t = 0.1
while t < 13.4: place("sweep", t, -24, length=1.3, fi=0.05, fo=0.2, pan=0.1); t += 1.25
for i in range(40):
    wx = 640 + 92 * i + 30 * h(i)
    if wx < 2025 + 652 - 10:
        ts = (wx - 652) / 150
        if 0 < ts < 13.5: place("flick", ts + 0.15, -24, at_onset=True, pan=0.3)
# bottom: falls and gets up
for i in range(6):
    t0 = 1.0 + 2.18 * i; k = i / 5; lie = 0.4 + (0.15 - 0.4) * k
    place("fall", t0 + 0.28, -14, at_onset=True, pan=-0.1)
    place("tick", t0 + 0.25, -16, at_onset=True)
    place("grab", t0 + 0.3 + lie + 0.05, -20, at_onset=True)
# 18: the sign
place("hit", 13.5, -7, at_onset=True)
# alone: steps
for i in range(6): place("kstep", 13.75 + i * 0.28, -22, at_onset=True, pan=0.2)
# bottom kid falls (13), gets right up, walks on
place("fall", 14.64 + 0.28, -13, at_onset=True); place("tick", 14.64 + 0.25, -15, at_onset=True)
place("grab", 15.3, -18, at_onset=True); place("swell", 15.5, -11, length=2.6, fo=1.0); place("ding", 15.74, -13, at_onset=True)
for i in range(9): place("kstep", 15.9 + i * 0.3, -20 - 1.2 * i, at_onset=True, pan=0.2 + 0.07 * i)
# top kid trips, stays down
place("fall", 15.40 + 0.3, -11, at_onset=True, pan=0.2); place("hit", 15.7, -10, at_onset=True)
place("grab", 16.65, -22, at_onset=True); place("thud", 17.45, -18, at_onset=True)
place("pop", 17.6, -12, at_onset=True)
# the ending
place("thud", 19.0, -11, at_onset=True); place("thud", 20.0, -10, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
