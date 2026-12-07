# SFX for the 22 s split-screen loop (coffee vs invest) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 18.6; N = int(DUR * SR)
A, B, music, out = sys.argv[1:5]; C = os.environ.get("SFX3", "")
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def get(n):
    for d in (A, B, C):
        p = os.path.join(d, n + ".wav")
        if os.path.exists(p): return dec(p)
    raise SystemExit("missing " + n)
mix = np.zeros((N, 2))
def onset(x):
    e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False):
    x = get(n)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    if length:
        k = int(np.ceil(length * SR / len(x))); x = np.tile(x, (k, 1))[: int(length * SR)]
    if at_onset: t0 = max(0.0, t0 - onset(x))
    x = x.copy(); n_ = len(x)
    if fi: k = min(n_, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n_, int(fo * SR)); x[n_ - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(N, i + n_)
    mix[i:j] += x[: j - i] * 10 ** (gain / 20)
import math
Y0, YD = 0.3, 0.4
def tY(y): return Y0 + y * YD
def dur(n): return len(get(n)) / SR
MON, RM = 5 * 365 / 12, 0.08 / 12
def worth(y): return MON * ((1 + RM) ** (12 * y) - 1) / RM
tEnd = tY(40)
# a soft tick every new year
for y in range(1, 40): place("tick", tY(y), -28 + (y > 30) * 2, at_onset=True)
# the daily rhythm (one gesture every 0.8 s): top sips and tosses, bottom lays down a bill
t, k = -0.04, 0
while t < tEnd - 0.2:
    if t > 0.0:
        place("register", t + 0.02, -27, at_onset=True) if k % 3 == 0 else None
        place("crumple", t + 0.58, -24, cut=(0.0, 0.35), fo=0.1, at_onset=True)
        place("page", t + 0.3, -24, cut=(0.0, 0.4), fo=0.12, at_onset=True)
    t += 0.8; k += 1
# frame 0: the first coffee, the first $5
place("pour", 0.0, -22, cut=(0.6, 1.5), fo=0.3)
place("register", 0.02, -18, at_onset=True)
place("coin", 0.05, -19, at_onset=True)
# bundles landing on the money pile, denser as it grows
prev = 0
for i in range(1, 400):
    tt = i * 0.04
    if tt >= tEnd: break
    y = (tt - Y0) / YD
    if y <= 0: continue
    n = math.ceil(worth(y) / 1000)
    if n > prev and (tt - getattr(place, "last", -1)) > 0.16:
        place("bag", tt + 0.15, -25 + min(8, 0.25 * y), at_onset=True); place.last = tt
    prev = n
# milestones
for y in (13.7, 27.4): place("bad", tY(y), -19, at_onset=True)
for y in (21.11, 31.12):
    place("widehit", tY(y), -17, at_onset=True); place("good", tY(y) + 0.08, -19, at_onset=True)
# the end: up the mountains
place("rise", tEnd - dur("rise"), -22, fi=0.2, fo=0.02)
place("widehit", tEnd + 0.1, -13, at_onset=True)
place("glow", tEnd + 0.12, -15, at_onset=True)
place("coins", tEnd + 0.15, -16, at_onset=True)
place("good", tEnd + 0.3, -17, at_onset=True)
place("crowd", tEnd + 0.25, -23, cut=(0.0, 2.3), fi=0.05, fo=0.7)
place("sad", tEnd + 0.75, -22, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
