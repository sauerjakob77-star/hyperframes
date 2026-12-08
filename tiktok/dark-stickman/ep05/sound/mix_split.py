# SFX for the 24 s split-screen loop (dark stickman 05) -> 48 kHz stereo wav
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
PL, PR = -0.6, 0.6
# ---- segment 1: spender vs saver ($10 a day) ----
DROP = 0.55; k = 0
while k * DROP + 0.75 * DROP < 7.9:
    t = k * DROP + 0.75 * DROP
    place("pop", t, -24 - (k % 2) * 2, at_onset=True, pan=PL)
    place("clink", t + 0.02, -23 - (k % 2) * 2, at_onset=True, pan=PR)
    k += 1
place("register", 0.45, -26, cut=(0.0, 1.2), fo=0.4, at_onset=True, pan=PL)
place("good", 6.3, -18, at_onset=True)
# ---- segment 2: lottery vs habit ($5 a day) ----
place("swish", 8.0, -20, at_onset=True)
TIX, PIG = 0.9, 0.45; k = 0
while k * TIX < 7.6:
    place("scratch", 8.0 + k * TIX + 0.08, -27, cut=(2.3, 2.75), fi=0.03, fo=0.1, pan=PL); k += 1
for t in (8.6, 11.3, 14.0): place("sad", t, -29, at_onset=True, pan=PL)
k = 0
while k * PIG + 0.5 * PIG < 7.9:
    place("pigcoin", 8.0 + k * PIG + 0.5 * PIG, -25 - (k % 2) * 2, at_onset=True, pan=PR); k += 1
place("good", 14.3, -18, at_onset=True)
# ---- segment 3: show-off vs investor ($10,000 over 30 years) ----
place("swish", 16.0, -20, at_onset=True)
place("creak", 17.6, -27, cut=(0.6, 2.4), fi=0.1, fo=0.4, pan=PL)
place("creak", 19.6, -28, cut=(0.6, 2.4), fi=0.1, fo=0.4, pan=PL)
place("sad", 18.9, -27, at_onset=True, pan=PL)
for t in (16.6, 18.6, 20.4): place("rise", t, -25 + (t - 16.6) * 1.2, fo=0.3, pan=PR)
place("coins", 22.2, -20, at_onset=True, pan=PR)
place("cheer", 22.25, -27, cut=(0.0, 1.6), fo=0.5, at_onset=True, pan=PR)
place("good", 22.3, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
