# SFX for the 22 s split-screen loop (Who's Winning) -> 48 kHz stereo wav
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
ST = [0, 4.3, 8.6, 12.9, 17.2]
tH = -10.0
def dur(n): return len(get(n)) / SR
# every new year: a whoosh into a stamp hit
for k, t0 in enumerate(ST):
    if k: place("whoosh", t0 - 0.22, -20, at_onset=False)
    place("thud", t0 + 0.02, -15, at_onset=True)
# top: a new purchase at every checkpoint - the till rings each time
for t0 in ST[:4]: place("register", t0 + 0.35, -21, at_onset=True)
place("cheer", 0.0, -21, length=4.3, fo=0.5)
place("laugh", 0.6, -24, at_onset=True)
for t0 in (0.4, 2.2, 3.6): place("clink", t0, -24, at_onset=True)
place("sea", 4.3, -24, length=4.3, fi=0.1, fo=0.4)
place("laugh", 5.4, -29, at_onset=True)
place("sad", 8.95, -22, at_onset=True)
place("cheer", 13.0, -29, length=1.6, fo=0.6)
place("sad", 17.55, -18, at_onset=True)
# bottom: one job the whole way - a hammer strike on every swing until year 20
t0 = 0.43
while t0 < 17.15: place("nail", t0, -18 + 0.0, at_onset=True); t0 += 2 * 3.14159 / 11
for t0 in (1.25, 4.0, 11.6, 14.0): place("thud", t0, -24, at_onset=True)
# the lead switches at year 5
place("triad", 9.15, -18, at_onset=True)
# year 10: the house; year 20: sunrise
place("good", 13.2, -21, at_onset=True)
place("rise", 17.2 - dur("rise"), -22, fi=0.2, fo=0.02)
place("widehit", 17.2, -14, at_onset=True)
place("glow", 17.3, -16, at_onset=True)
place("cheer", 17.8, -24, length=3.6, fi=0.3, fo=0.8)
# the verdict
place("widehit", 20.0, -16, at_onset=True)
place("good", 20.1, -18, at_onset=True)
place("bad", 20.2, -23, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
