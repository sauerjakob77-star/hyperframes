# SFX + Mixkit music for the 13 s split-screen loop -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 9.4; N = int(DUR * SR)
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
H, tS, tTop, tOver = 8.0, 7.45, 7.6, 8.15
tH = -10.0
cl = lambda v: min(1.0, max(0.0, v))
ropeY = lambda s: 5.5 * (1 - (1 - cl(s / tS)) ** 1.9)
import math
ROUTE = [(0, 0), (0.8, 0.9), (1.4, 1.5), (0.1, 2.1), (-1.0, 2.7), (-1.5, 3.7), (-1.4, 4.6), (-0.4, 5.0), (0.9, 5.15), (1.5, 5.7), (1.1, 6.5), (0.3, 6.9), (0, H - 1.0)]
RLEN = sum(math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]) for i in range(1, len(ROUTE)))
wallY = lambda s: RLEN * cl(s / tTop) ** 1.12   # distance along the winding route
def crossings(f, t1, step):
    out, k, t = [], 1, 0.0
    while t < t1:
        t += 0.004
        if f(t) >= k * step: out.append(t); k += 1
    return out
# hand over hand up the rope (soft), hold by hold up the wall (clicks)
for t0 in crossings(ropeY, tS, 0.275): place("tap", t0, -27)
for t0 in crossings(wallY, tTop, 0.36): place("click", t0, -24)
# the rope rubbing on the edge, then the snap, the fall, the landing
for i, t0 in enumerate((5.3, 6.0, 6.6, 7.05)): place("pebbles", t0, -30 + 3 * i, cut=(0.4, 0.75), fo=0.1)
place("slam", tS, -12, at_onset=True)
place("swoosh", tS + 0.08, -16, at_onset=True)
place("thud", tS + 1.04, -11, at_onset=True)
place("rise", tOver - 1.5, -16, fo=0.02)
place("widehit", tOver, -12, at_onset=True)
place("glow", tOver + 0.05, -14, at_onset=True)
place("bad", tS + 0.75, -19, at_onset=True)
place("good", tOver + 0.2, -16, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
