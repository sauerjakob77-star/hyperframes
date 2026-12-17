"""ep19 SFX mix (self-contained). Run: python3 mix_split.py <sfx dir> <out.wav>"""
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
# ---- ep19 The Void, timed to the reference ----
place("hall", 0.0, 2, fi=0.4, fo=1.5)
for x0, tj, g in [(-697, 1.9, -20), (-400, 1.0, -24), (-548, 1.45, -24)]:      # walking: a step every 100 px
    k = 1
    while True:
        ts = (k * 100.5 - (x0 % 100.5)) / 330
        if ts >= tj: break
        place("step", ts, g, at_onset=True); k += 1
for tj in [1.0, 1.45, 2.2]: place("swish", tj, -20, at_onset=True)             # jumps
for tg in [1.3, 1.75]: place("clank", tg, -16, at_onset=True)
place("clank", 2.5, -12, at_onset=True)
def two(c0, t0, spd, cmax, g):                                                  # two-handed hand moves
    c = c0 + 0.5
    while c <= cmax + 1e-6:
        place("clank", t0 + (c - c0) / spd, g, at_onset=True); c += 0.5
two(2, 1.5, 1.4, 8.5, -27); two(1.5, 1.9, 0.571, 3.5, -26); two(0.5, 2.5, 2.5 / 4.8, 3.0, -20)
place("swish", 5.6, -22, at_onset=True); place("fall", 6.1, -10)               # Motivation slips
place("snap", 7.3, -8, at_onset=True); place("fall", 7.35, -18)                 # the arm goes
place("rumble", 7.3, -24, fo=0.8)
for r, c in [(12.0, 12.45), (14.3, 14.75), (16.3, 16.75)]:                      # one-arm lunges
    place("swoosh", r - 0.05, -14, at_onset=True); place("clank", c, -10, at_onset=True)
for ts in [9.0, 10.4, 11.3, 13.1, 13.7, 15.3, 15.8]: place("swish", ts, -30, at_onset=True)  # building the swing
place("swish", 16.5, -24, at_onset=True); place("fall", 16.9, -12)             # Talent lets go
place("swoosh", 17.45, -10, at_onset=True)                                      # the last lunge
place("thud", 18.0, -6, at_onset=True); place("rumble", 18.0, -22, fo=1.0)
place("swell", 17.4, -18)                                                       # the door lights up
for k in range(3): place("step", 19.3 + 0.6 + k * 1.0, -22, at_onset=True)
place("swell", 21.9 - 2.9 + 1.0, -12)                                           # into the light
place("hit", 22.4, -14, at_onset=True)
for t0, n in [(0.0, 15), (2.3, 13), (18.3, 18), (19.2, 18)]:
    for k in range(n): place("tick", t0 + k / 22, -32, at_onset=True)
place("gong", 19.2, -24, fo=2.0)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
