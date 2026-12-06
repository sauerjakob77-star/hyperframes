# SFX for the 15.2 s split-screen loop (the lever) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 13.0; N = int(DUR * SR)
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
def clamp(v, a, b): return min(b, max(a, v))
def eio(x): return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
def walkS(t): u = clamp(t / 9.3, 0, 1); return 0.6 + 9.0 * (0.2 * eio(u) + 0.8 * u)
S_TIP = 1500 * 0.5 / 80
tTip = 0.0
while walkS(tTip) < S_TIP: tTip += 0.005
tBig = tTip + 0.75; tTags = tBig + 0.6
# bottom: footsteps on the plank, one per half stride; the wood creaks more as he nears the end
k0 = 0; t = 0.0
while t < tTip:
    k = int(walkS(t) * 3.4 / math.pi)
    if k != k0: place("stepw", t, -15, cut=(0.0, 0.3), fo=0.08, at_onset=True); k0 = k
    t += 0.005
place("stepw", 0.02, -14, cut=(0.0, 0.3), fo=0.08, at_onset=True)
for t, g in ((4.6, -24), (6.8, -21), (8.4, -18)): place("creak", t, g, fo=0.3)
# the tip: the plank slams down, the car goes up and bounces on its springs
place("whoosh", tTip, -22, at_onset=True)
place("land", tTip + 0.42, -12, at_onset=True)
place("slam", tTip + 0.42, -15, at_onset=True)
place("trunk", tTip + 0.45, -16, at_onset=True)
place("pop", tTip + 0.4, -21, at_onset=True)
# top: three strained lifts that go nowhere, then he drops on his backside
for a, d in ((0, 2.6), (2.8, 2.6), (5.6, 2.4)):
    place("puff", a + 0.25, -17, at_onset=True); place("puff", a + d * 0.6, -15, at_onset=True)
    place("bad", a + d * 0.8, -21, at_onset=True)
place("dumb", 8.25, -19, at_onset=True)
# payoff
place("widehit", tBig, -13, at_onset=True)
place("glow", tBig + 0.05, -19)
place("good", tTags, -17, at_onset=True)
place("sad", tTags + 0.05, -22, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1), "tTip", round(tTip, 3))
