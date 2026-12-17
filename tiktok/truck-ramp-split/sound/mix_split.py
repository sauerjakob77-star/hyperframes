# SFX + Mixkit music for the 13 s split-screen loop -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 10.2; N = int(DUR * SR)
A, B, music, out = sys.argv[1:5]
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def get(n):
    for d in (A, B):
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
tH, TS, REW = 1.5, 4.8, 9.2
place("wind", 0, -26, length=DUR, fi=0.02, fo=0.3)
place("diesel", 0, -15, length=tH + 0.05, fo=0.05)
place("diesel", tH, -17, length=TS, fo=1.5)
place("horn", 0.0, -13, cut=(0.0, 1.45), fo=0.15)
place("screech", 0.15, -22, fi=0.2, fo=0.3)
# the wall
place("boom", tH, -13, at_onset=True); place("slam", tH, -14, at_onset=True); place("clang", tH + 0.03, -14, at_onset=True)
place("glass", tH + 0.05, -15, at_onset=True); place("debris", tH + 0.35, -18, at_onset=True); place("debris", tH + 1.1, -22, at_onset=True)
place("bad", tH + 0.45, -16, at_onset=True)
# the gravel: crunch that slows down with the truck
place("dirt", tH, -12, at_onset=True)
g = get("pebbles"); k = int(np.ceil(TS * SR / len(g))); g = np.tile(g, (k, 1))[: int(TS * SR)]
tt = np.arange(len(g)) / SR; env = np.clip(1 - tt / TS, 0, 1) ** 0.8 * np.clip(tt / 0.05, 0, 1)
i = int(tH * SR); mix[i:i + len(g)] += g * env[:, None] * 10 ** (-9 / 20)
place("good", tH + TS + 0.3, -15, at_onset=True)
# rewind back to the start for the loop
place("rewind", REW - 0.02, -14, at_onset=True)
place("rise", REW + 0.1, -16, fo=0.05)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
