# SFX for Dark Stickman 16 (stacked split, 24 s, no music) -> 48 kHz stereo wav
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
PL, PR = -0.6, 0.6
# ---- ep16 The Domino: top = overthinker (left), bottom = doer (right) ----
ST = []; t = 0.6
for k in range(20): ST.append(t); t += (0.25 + 0.04 * k if k < 19 else 2.0)
CRASH = t
place("domino", 0.55, -26, pan=PR)                      # the flick
for k in range(1, 20):                                   # each domino knocks the next, heavier as they grow
    if k < 8: place("domino", ST[k], -27 + k * 0.6, pan=PR)
    elif k < 14: place("thud", ST[k], -24 + (k - 8) * 0.7, pan=PR)
    else: place("thudbig", ST[k], -20 + (k - 14) * 0.8, pan=PR)
place("swish", CRASH - 0.75, -24, pan=PR)               # the giant falls through the air
place("crash", CRASH, -12)
place("rumble", CRASH, -18, fo=1.5, length=2.5)
# top: he strains at the giant, gives up, sits
place("sigh", 10.0, -22, pan=PL)
place("sit", 11.0 - 0.87, -24, pan=PL)
# reveal and lesson
place("zoom", 16.3, -22)
for k in range(16): place("tick", 17.0 + k / 22, -32, at_onset=True)
place("gong", 19.8, -26, fo=2.0)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
