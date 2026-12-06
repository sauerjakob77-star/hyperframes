# SFX for the 22 s split-screen loop (The Staircase) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 22.0; N = int(DUR * SR)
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
import schedule as SC
E = SC.E
tArr, tSit = SC.T_ARR, SC.T_SIT
tH = -10.0
def dur(n): return len(get(n)) / SR
# a footstep each time a foot lands on a step (a step down sounds a touch heavier)
# top steps get heavier with every crate he carries
for t0, leg, f0, f1, md in SC.TOP:
    n = sum(1 for e in E if t0 > e + 0.75)
    place("step", t0 + md * 0.82, -20 + 1.2 * n, at_onset=True)
    if n >= 2: place("crate", t0 + md * 0.82 + 0.03, -30 + 1.5 * n, at_onset=True)
for t0, leg, f0, f1, md in SC.BOT:
    place("step", t0 + md * 0.82, -18, at_onset=True)
# every excuse pops up on both sides
for t0 in E: place("pop", t0, -17, at_onset=True)
# top: he gives in and steps back; bottom: he kicks it off the stairs
# top: he lifts each excuse onto his back - a heave and a heavy drop
for i, t0 in enumerate(E):
    place("swish", t0 + 0.5, -24, at_onset=True)
    place("bagdrop", t0 + 0.74, -16 + i * 0.8, at_onset=True)
    place("crate", t0 + 0.76, -20, at_onset=True)
# out of breath while he rests with two or more crates
place("pant", 9.7, -27, cut=(0.0, 2.0), fi=0.2, fo=0.5)
place("pant", 13.65, -26, cut=(2.0, 2.8), fi=0.15, fo=0.3)
place("pant", 16.4, -24, cut=(1.0, 2.2), fi=0.2, fo=0.4)
place("sigh", tSit + 0.1, -21, cut=(0.0, 2.0), fo=0.6)
for t0 in E:
    place("kick", t0 + 0.3, -13, at_onset=True)
    place("swish", t0 + 0.34, -20, at_onset=True)
# the finale: he sits down for good, the door bursts open
place("bad", tSit + 0.3, -21, at_onset=True)
place("rise", tArr - dur("rise"), -22, fi=0.2, fo=0.02)
place("widehit", tArr, -13, at_onset=True)
place("glow", tArr + 0.05, -15, at_onset=True)
place("good", tArr + 0.2, -17, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
