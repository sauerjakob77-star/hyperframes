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
tJump, tStop, tStart = 4.0, 8.1, 5.0
tH = -10.0
# top: a soft tick each time he checks his watch
for i in range(2):
    place("click", i * 2.3 + 0.55, -26)
# top: day 62 he finally packs a ball and pushes it, slow crunchy steps
place("dirt", tStart - 0.2, -22)
t = tStart + 0.25
while t < tStop - 0.2:
    place("tap", t, -26); place("dirt", t + 0.01, -33); t += 0.4
# bottom: crunchy steps while he pushes (ball speed rises), the jump, the roll growing to a roar
t, k = 0.15, 0
while t < tJump - 0.1:
    place("tap", t, -22 + 2 * (k % 2)); place("dirt", t + 0.01, -30); k += 1
    t += 0.42 - 0.2 * (t / tJump)
place("swoosh", tJump - 0.05, -18, at_onset=True)
for i, g in enumerate((-30, -26, -22, -18)):
    place("wind", tJump + i * 1.0, g, cut=(1.0 + i, 2.3 + i), fi=0.3, fo=0.3)
place("deep", tJump + 1.6, -20, fi=0.4, fo=0.4)
place("deep", tJump + 2.8, -16, fi=0.3, fo=0.5)
# top: his ball is still small
place("bad", tStop + 0.12, -22, at_onset=True)
# bottom: it stops in the valley at sunrise
place("widehit", tStop, -12, at_onset=True)
place("glow", tStop + 0.05, -14, at_onset=True)
place("good", tStop + 0.12, -16, at_onset=True)
mu = dec(music)[int(12.0 * SR):]; mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
menv = 10 ** (-23 / 20) * np.clip(t / 0.03, 0, 1) * (1 - 0.5 * np.clip(1 - np.abs(t - tH - 0.4) / 0.9, 0, 1))
sf.write(out, mix + mu * menv[:, None], SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix + mu * menv[:, None]).max()), 1))
