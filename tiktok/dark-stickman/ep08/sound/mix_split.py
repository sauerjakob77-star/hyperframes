# SFX for Dark Stickman 08 "The Bridge" (split screen) (24 s loop: 1 s cold open + 3 acts) -> 48 kHz stereo wav
# usage: python3 mix_split.py <sfx dir> <out.wav>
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
PL, PR = -0.6, 0.6
import math
A1 = lambda T: max(0.0, (T - 1.3) * 8.0 / (8.0 - 1.3)) if T < 8.0 else T
def hit(t, g=-24, pan=0.0): place("hammer", t, g, cut=(0.0, 0.32), fo=0.08, at_onset=True, pan=pan)
def plank(t0, d, pan, g=0):
    place("plank", t0 + 0.05 * d, -33 + g, at_onset=True, pan=pan)
    hit(t0 + 0.45 * d, -25 + g, pan); hit(t0 + 0.8 * d, -27 + g, pan)
# ---- act 1 (0-8 s, story clock 1.3-8 stretched by A1): left, two run, jump and fall, then people gather; right, YOU builds ----
for k in range(11): plank(A1(1.2 + 0.62 * k), 0.62 * 8.0 / 6.7, PR)
for (t0, ft) in [(1.1, 2.1), (2.5, 4.0), (11.0, 12.0)]:
    for k in range(4): place("step", A1(t0 + 0.13 * k), -30, cut=(0.0, 0.25), at_onset=True, pan=PL)
    place("fall", A1(ft), -18, at_onset=True, pan=PL * 0.6)
    place("sad", A1(ft + 0.3), -29, at_onset=True, pan=PL)
ARR = [4.3, 4.9, 5.5, 6.1, 6.7] + [8.3 + 0.72 * i for i in range(10)]
for a in ARR:
    for k in range(3): place("step", A1(a + 0.25 * k), -36, cut=(0.0, 0.25), at_onset=True, pan=PL)
place("good", A1(6.3), -18, at_onset=True)
# ---- act 2 (8-16 s): time-lapse to day 90 on the right; the crowd grows on the left ----
place("swish", 8.0, -20, at_onset=True)
prev = 10
for k in range(int(7.6 * 1000)):
    T = 8.0 + k / 1000; u = (T - 8.0) / 7.6; q = 10.97 + 79.03 * (0.6 * u + 0.4 * u * u)
    if math.floor(q) > prev:
        prev = math.floor(q); hit(T, -29 - (prev % 3) * 1.5, PR)
for t in [9.0, 10.2, 12.9, 14.0, 16.4, 17.7, 19.0]: place("tick", t, -26, at_onset=True, pan=PL)
place("good", 14.2, -18, at_onset=True)
# ---- act 3 (16-24 s): days 91-96, the sag, 97-99, plank 100 connects ----
place("swish", 16.0, -20, at_onset=True)
for i, t0 in enumerate([16.0, 16.45, 16.9, 17.35, 17.8, 18.25, 19.6, 19.95, 20.3]): plank(t0, 0.45 if i < 6 else 0.35, PR, 2)
place("sad", 18.7, -22, at_onset=True, pan=PR)
plank(20.75, 0.3, PR, 4)
place("timp", 21.0, -15, at_onset=True, fo=0.6)
place("gong", 21.0, -26, cut=(0.0, 2.6), fo=1.0)
place("chime", 21.05, -17, at_onset=True)
for k in range(4): place("step", 21.5 + 0.2 * k, -26, cut=(0.0, 0.3), at_onset=True, pan=PR)
place("cheer", 22.25, -29, cut=(0.0, 1.75), fo=0.6, at_onset=True)
place("good", 22.3, -17, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
