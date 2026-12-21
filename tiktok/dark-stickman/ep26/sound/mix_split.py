"""ep26 The Juice - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

# ---- ep26 The Juice ----
import math
place("room", 0.0, -9, fo=0.5, length=24)
for t in [0.15, 0.43, 0.72, 1.0, 1.29]: place("kstep", t, -22, at_onset=True, pan=-0.3)        # kid walks in
place("grab", 1.42, -16, at_onset=True, pan=-0.2); place("thud", 1.75, -16, at_onset=True, pan=-0.2)   # trips, lands
place("cupdrop", 1.93, -14, at_onset=True); place("splash", 1.95, -8, at_onset=True)               # the juice
# top: storms over, yells, walks off
for i in range(4): place("stomp", 3.35 + i * 0.24, -12, at_onset=True, pan=0.25)
place("hit", 4.3, -6, at_onset=True); place("hit", 6.3, -7, at_onset=True)
for i in range(7): place("stomp", 8.15 + i * 0.26, -14 - 2 * i, at_onset=True, pan=0.3 + 0.08 * i)
# bottom: three breaths, the counter
for k, t0 in enumerate([3.5, 4.8, 6.1]): place("breath", t0, -12, length=1.35, fo=0.3); place("tick", t0 + 0.65, -14, at_onset=True)
for i in range(4): place("kstep", 7.6 + i * 0.39, -18, at_onset=True, pan=0.1)
place("grab", 9.05, -17, at_onset=True)
t = 12.6
while t < 16.4: place("wipe", t, -21, length=0.5, fo=0.1); t += 0.52
for i in range(3): place("kstep", 16.7 + i * 0.27, -20, at_onset=True)
place("grab", 17.4, -15, at_onset=True); place("swell", 17.3, -11, length=3.0, fo=1.0)
for i in range(18): place("type", 19.0 + i / 14, -24, length=0.12, fo=0.03)       # IT WAS JUST JUICE.
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
