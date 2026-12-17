# SFX for the 15.2 s split-screen loop (domino effect) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 15.2; N = int(DUR * SR)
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
def dur(n): return len(get(n)) / SR
NDOM = 29
TS = [0, 0.0]; DS = [0]
for i in range(1, NDOM + 1):
    DS.append(0.2 + 0.013 * i if i < NDOM else 1.7); TS.append(TS[i] + DS[i])
tLand = TS[NDOM] + DS[NDOM]; tBig = tLand + 0.12; tTags = tLand + 0.72
RAM = [6.8, 8.4]
# bottom: every domino strikes the next one; the click grows into a thud
for i in range(1, NDOM):
    t = TS[i + 1]
    if i <= 8: n, g = "tickw", -27 + i * 0.8
    elif i <= 14: n, g = "gavel", -24 + (i - 9) * 0.6
    elif i <= 19: n, g = "book", -22 + (i - 15) * 0.6
    elif i <= 23: n, g = "dumb", -20 + (i - 20) * 0.8
    elif i <= 26: n, g = "slam", -19 + (i - 24) * 0.8
    else: n, g = "boom", -17 + (i - 27) * 1.5
    place(n, t, g, at_onset=True, fo=0.15)
place("tickw", 0.0, -24, at_onset=True)
# the last one falls: a riser into the landing, then the ground shakes
place("rise", tLand - dur("rise"), -22, fi=0.4)
place("explfar", tLand, -12, at_onset=True)
place("bass", tLand, -14, at_onset=True)
place("boom", tLand, -14, at_onset=True)
# size stamps
for i in (16, 20, 23, 26): place("pop", TS[i], -24, at_onset=True)
# top: strain while pushing, a whoosh out and back in for the reveal
for t in (0.0, 1.3, 2.6, 4.0, 5.4): place("puff", t + 0.05, -27, at_onset=True)
place("whoosh", 2.9, -21, at_onset=True)
place("whoosh", 5.0, -23, at_onset=True)
for a in RAM:
    for k in range(4): place("step", a + 0.47 + k * 0.085, -24, cut=(0.0, 0.25), fo=0.08, at_onset=True)
    place("land", a + 0.8, -15, at_onset=True)
    place("dumb", a + 0.8, -17, at_onset=True)
    place("bad", a + 0.85, -24, at_onset=True)
# payoff
place("widehit", tBig, -16, at_onset=True)
place("glow", tBig + 0.05, -22)
place("good", tTags, -20, at_onset=True)
place("sad", tTags + 0.05, -24, at_onset=True)
place("cheer", tTags + 0.1, -26, at_onset=True, fo=0.6)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
