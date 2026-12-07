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
tBreak = 8.0
HITS = [0.3, 1.05, 1.85, 5.35, 6.1, 6.9]
RESTS = [(2.35, 4.4), (7.4, 99)]
TAPS = []
t = tBreak
while t > 0.2:
    TAPS.insert(0, round(t, 3)); t -= 0.5
tH = -10.0
def dur(n): return len(get(n)) / SR
# top: big swings, each a little weaker
for i, h in enumerate(HITS):
    g = -2.0 * (i % 3)
    place("swoosh", h - 0.12, -22 + g, at_onset=True)
    place("strike", h, -14 + g, at_onset=True, fo=0.4)
    place("thud", h, -16 + g, at_onset=True)
    place("pebbles", h + 0.03, -26 + g, at_onset=True, cut=(0, 0.5))
# he drops the hammer
for a, b in RESTS:
    place("hdrop", a + 0.12, -18, at_onset=True)
    if b < 9: place("swoosh", b + 0.15, -26, at_onset=True)
# bottom: one small tap a day, a faint crackle every few days
for i, tp in enumerate(TAPS):
    if tp >= tBreak: continue
    place("nail", tp, -14 + (i % 2), cut=(0.0, 0.42), at_onset=True, fo=0.1)
    if i % 4 == 3: place("crack", tp + 0.05, -25 + i * 0.3, at_onset=True, fo=0.2)
# day 365: it splits
place("rise", tBreak - dur("rise"), -22, fi=0.2, fo=0.02)
place("nail", tBreak, -18, cut=(0.0, 0.42), at_onset=True, fo=0.1)
place("crack", tBreak + 0.02, -12, at_onset=True)
place("boom", tBreak + 0.05, -14, at_onset=True, cut=(0, 1.4), fo=0.5)
place("debris", tBreak + 0.1, -16, at_onset=True)
place("widehit", tBreak, -13, at_onset=True)
place("glow", tBreak + 0.05, -15, at_onset=True)
place("good", tBreak + 0.2, -17, at_onset=True)
place("bad", tBreak + 0.3, -24, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
