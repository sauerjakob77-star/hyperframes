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
tArr = 8.0
WT = [1.6, 3.4, 5.2, 7.0]
tH = -10.0
def dur(n): return len(get(n)) / SR
# the sea under everything
place("sea", 0.0, -20, length=9.4, fo=0.4)
# top: fast, frantic strokes (1.55 per second) until he gives up
n = 0
while n / 1.55 < 7.85:
    place("stroke", n / 1.55 + 0.02, -22 + (n % 2), at_onset=True); n += 1
# bottom: calm, steady strokes (0.85 per second) until he arrives
n = 0
while n / 0.85 < tArr - 0.4:
    place("stroke", n / 0.85 + 0.03, -19, at_onset=True); n += 1
# top: every shiny thing pings, then pops when he gets there
for i, t0 in enumerate(WT):
    place("ping", t0 - 1.2, -26, at_onset=True)
    place("pop", t0 + 0.02, -16, at_onset=True)
# year's end: the lighthouse comes on at sunrise
place("rise", tArr - dur("rise"), -22, fi=0.2, fo=0.02)
place("switch", tArr, -14, at_onset=True)
place("widehit", tArr, -13, at_onset=True)
place("glow", tArr + 0.05, -15, at_onset=True)
place("good", tArr + 0.2, -17, at_onset=True)
place("bad", tArr + 0.3, -23, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
