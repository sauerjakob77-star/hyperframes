# SFX for Dark Stickman 17 (stacked split, 24 s, no music) -> 48 kHz stereo wav
# usage: python3 mix_split.py <sfx dir> <out.wav>   (sounds made with earshot, see the episode notes)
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
import math
PL, PR = -0.6, 0.6
# ---- ep17 The Wave: top = overthinker on the sand (left), bottom = doer in the surf (right) ----
place("shore", 0.0, -2, fi=0.02, fo=2.0)                 # the sea, both worlds
place("crickets", 15.4, -6, length=8.6, fi=1.5, fo=1.5, pan=PL)   # night falls on the waiting one
tr = lambda u: u if u < 5.6 else 5.6 + (u - 5.6) / 8
for i in range(19):                                      # every wipeout
    t = tr(-1.3 + 2.3 * i + 550 / 400)
    if t < 5.6: place("crashwave", t, -12, pan=PR)
    else: place("splash", t, -24 - (i % 3), fo=0.2, cut=(0, 0.5), pan=PR)
place("rumble", 10.3, -12, length=2.3, fi=1.8, fo=0.3, pan=PR)    # the monster builds
place("swish", 12.5 - 0.30, -20, pan=PR)                 # pop-up
PHI = math.acos(35 / 75); K = 4 * math.pi - PHI
for arg in (math.pi, 3 * math.pi):                       # bottom turns
    place("swish", 12.5 + 3.5 * (arg - PHI) * 0.75 / K - 0.3, -24, pan=PR)
place("spray", 12.5 + 3.5 * (2 * math.pi - PHI) * 0.75 / K, -16, pan=PR)   # top turn, spray off the lip
place("spray", 15.12, -15, pan=PR)                       # launch
place("swoosh", 15.18, -18, pan=PR)                      # the 360
place("splash", 15.63, -16, pan=PR)                      # landing
for i, t in enumerate([16.05, 16.3, 16.55]): place("sandstep", t, -22 - i, pan=PR)
for k in range(10): place("tick", 16.9 + k / 22, -32, at_onset=True, pan=PL)
for k in range(15): place("tick", 17.7 + k / 22, -32, at_onset=True, pan=PR)
place("gong", 19.8, -26, fo=2.0)
place("power", 20.1, -26, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
