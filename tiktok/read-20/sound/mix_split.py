# SFX + Mixkit music for the 13 s split-screen loop -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 12.4; N = int(DUR * SR)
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
tEnd, REW = 9.0, 11.4
tH = -10.0
place("laughs", 0.0, -12, fo=0.6)
place("laugh1", 0.8, -15, fo=0.4)
place("laughs", 1.7, -19, fo=0.6)
for t0, g in ((2.7, -20), (3.4, -23), (4.6, -22), (6.1, -24), (7.6, -23)):
    place("ping", t0, g)
for k in range(1, 25):
    tb = tEnd * ((15 * k - 1) / 364) ** (1 / 1.12)
    place("bookplace", tb - 0.02, -17 + 4 * (k / 24), at_onset=True)
for i in range(5):
    place("pageturn", 0.5 + i * 1.7, -27)
place("rise", tEnd - 1.5, -14, fo=0.02)
place("widehit", tEnd, -11, at_onset=True)
place("glow", tEnd + 0.05, -14, at_onset=True)
place("rewind", REW - 0.02, -14, at_onset=True)
place("rise", REW + 0.05, -17, fo=0.05)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
