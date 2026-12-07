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
tShoot = 8.0
RESTARTS = [1.75, 3.65, 5.55, 7.45]
tH = -10.0
def dur(n): return len(get(n)) / SR
# bottom: he never stops watering
place("pour", 0.0, -12, length=tShoot + 0.3, fo=0.3)
# top: watering, then he rips it out and throws it away, again and again
starts = [0.0] + [r + 0.25 for r in RESTARTS]
for i, st in enumerate(starts):
    end = RESTARTS[i] - 0.7 if i < len(RESTARTS) else tShoot + 0.2
    if end > st + 0.1: place("pour", st, -14, cut=(0.5, 3.0), length=end - st, fi=0.1, fo=0.15)
for r in RESTARTS:
    place("rip", r - 0.42, -17, at_onset=True)
    place("toss", r - 0.16, -21, at_onset=True)
# a soft ping when a new year begins
for y in (2.0, 4.0, 6.0):
    place("ping", y, -24, at_onset=True)
# year 5: the bamboo bursts out of the ground
place("rise", tShoot - dur("rise"), -20, fi=0.2, fo=0.02)
place("dirt", tShoot, -15, at_onset=True)
place("swoosh", tShoot + 0.02, -16, at_onset=True)
place("creak", tShoot + 0.15, -22, at_onset=True)
place("widehit", tShoot, -12, at_onset=True)
place("glow", tShoot + 0.05, -14, at_onset=True)
place("good", tShoot + 0.2, -16, at_onset=True)
place("bad", tShoot + 0.3, -24, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
