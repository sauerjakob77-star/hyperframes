# SFX for the 22 s split-screen loop ($1M vs 1 cent) -> 48 kHz stereo wav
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
D0, DD = 0.3, 0.55
def tD(d): return D0 + (d - 1) * DD
def dur(n): return len(get(n)) / SR
tOver, tEnd = tD(25), tD(30)
# ---- frame 0: the case pops open, the coin flips ----
place("whoosh", 0.0, -20)
place("register", 0.05, -17, at_onset=True)
place("coin", 0.02, -14, at_onset=True)
place("coincup", 0.62, -18, at_onset=True)
# a soft tick every new day
for d in range(2, 31): place("tick", tD(d), -27 + (d > 24) * 3, at_onset=True)
# ---- the cent grows: clinks, then paper, then heavy bundles ----
for d in range(2, 10): place("coincup" if d < 6 else "coins", tD(d) + 0.05, -22 + 0.8 * d, at_onset=True)
for d in (10, 20):
    place("pop", tD(d) - 0.05, -15, at_onset=True); place("whoosh", tD(d) - 0.12, -20)
for d in range(10, 20): place("page", tD(d) + 0.05, -23 + 0.6 * (d - 10), cut=(0.0, 0.5), fo=0.15, at_onset=True)
for d in range(20, 31):
    n = 1 if d < 24 else (2 if d < 27 else 4)
    for j in range(n): place("bag", tD(d) + 0.08 + j * DD / n, -21 + 0.9 * (d - 20), at_onset=True)
# ---- the million gets spent ----
place("engine", tD(3) - 0.1, -22, cut=(0.0, 2.2), fo=0.5)
for d in (3, 8, 13, 17, 22): place("register", tD(d) + 0.12, -15, at_onset=True)
place("horn", tD(3) + 0.9, -24, at_onset=True)
place("crowd", tD(8) + 0.1, -26, cut=(0.0, 2.4), fi=0.1, fo=0.6)
place("laugh", tD(8) + 0.5, -24, at_onset=True)
place("engine", tD(13) + 0.1, -23, cut=(0.8, 2.6), fi=0.1, fo=0.5)
place("bad", tD(22) + 0.25, -17, at_onset=True)
place("sad", tD(22) + 0.5, -23, at_onset=True)
# ---- overtaken ----
place("widehit", tOver, -14, at_onset=True)
place("good", tOver + 0.1, -17, at_onset=True)
place("crowd", tOver + 0.15, -24, cut=(0.0, 1.8), fi=0.05, fo=0.5)
# ---- the money mountain ----
place("whoosh", tD(29) + 0.05, -20)
place("rise", tEnd - dur("rise"), -22, fi=0.2, fo=0.02)
place("widehit", tEnd + 0.1, -13, at_onset=True)
place("glow", tEnd + 0.12, -15, at_onset=True)
place("coins", tEnd + 0.15, -16, at_onset=True)
place("good", tEnd + 0.3, -17, at_onset=True)
place("crowd", tEnd + 0.25, -23, cut=(0.0, 2.3), fi=0.05, fo=0.7)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
