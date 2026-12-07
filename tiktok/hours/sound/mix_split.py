# SFX for the 22 s split-screen loop (4 Hours a Day) -> 48 kHz stereo wav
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
def dur(n): return len(get(n)) / SR
tFlex, tTags = 19.5, 20.1
RW0, RW1 = 1.0, 1.6
def m(v): return RW1 + (v - 0.2) * (tFlex - RW1) / (tFlex - 0.2) if v < tFlex else v
_place = place
def yplace(n, v, *a, **k): _place(n, m(v), *a, **k)
# ---- hook: flash-forward flex at frame 0, then rewind to day 1 ----
place("widehit", 0.0, -16)
place("glow", 0.03, -17, at_onset=True)
place("scratch", RW0 - 0.02, -15, at_onset=True)
place("rrev", RW1 - dur("rrev") if False else RW0, -20, cut=(0.9, 1.5), fi=0.05, fo=0.02)
place("pop", RW1, -16, at_onset=True)
# ---- top: thumb on the phone the whole year ----
t = 0.35; k = 0
while t < 19.3:
    yplace("tap", t, -22 + (1.5 if k % 3 == 0 else 0), at_onset=True)
    if k % 4 == 2: yplace("swipe", t + 0.12, -26, at_onset=True)
    t += 0.62 + 0.11 * ((k * 7) % 3); k += 1
for i, t0 in enumerate([2.4, 6.7, 11.1, 14.9, 18.2]):
    yplace("notif" if i % 2 == 0 else "lift", t0, -26, at_onset=True)
for t0 in (5.2, 13.0): yplace("can", t0, -19, at_onset=True)
for t0 in (9.4, 16.6): yplace("bite", t0, -20, at_onset=True)
# ---- bottom: every rep, a little heavier as he grows ----
for i in range(2):
    t0 = 0.5 + 0.6 * i
    while t0 < 7.9:
        g = t0 / 19.5
        yplace("dgrab", t0 - 0.2, -22 + 4 * g, at_onset=True)
        yplace("puff", t0 - 0.05, -22 + 3 * g, at_onset=True)
        t0 += 1.2
yplace("dplace", 3.85, -13, at_onset=True); yplace("dgrab", 4.25, -15, at_onset=True)
for t0 in (7.85, 11.85, 15.85):
    yplace("plate", t0, -14, at_onset=True)
t0 = 8.8
while t0 < tFlex - 0.3:
    g = t0 / 19.5
    yplace("dplace", t0, -21 + 4 * g, at_onset=True)
    yplace("puff", t0 + 0.4, -19 + 3 * g, at_onset=True)
    t0 += 1.6
# ---- the flex ----
place("rise", tFlex - dur("rise"), -22, fi=0.2, fo=0.02)
place("widehit", tFlex, -13, at_onset=True)
place("glow", tFlex + 0.05, -15, at_onset=True)
place("good", tFlex + 0.2, -17, at_onset=True)
place("cheer", tFlex + 0.15, -27, cut=(0.0, 2.2), fi=0.1, fo=0.6)
place("bad", tTags, -21, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
