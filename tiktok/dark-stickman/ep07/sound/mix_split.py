# SFX for Dark Stickman 07 "The Last Key" (24 s loop: 1 s cold open + 3 acts) -> 48 kHz stereo wav
# usage: python3 mix_split.py <sfx dir> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 24.0; N = int(DUR * SR)
A, out = sys.argv[1:3]
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_cache = {}
def get(n):
    if n not in _cache: _cache[n] = dec(os.path.join(A, n + ".wav"))
    return _cache[n]
mix = np.zeros((N, 2))
def onset(x):
    e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False, pan=0.0):
    x = get(n)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    if length:
        k = int(np.ceil(length * SR / len(x))); x = np.tile(x, (k, 1))[: int(length * SR)]
    if at_onset: t0 = max(0.0, t0 - onset(x))
    x = x.copy(); n_ = len(x)
    if fi: k = min(n_, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n_, int(fo * SR)); x[n_ - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(N, i + n_)
    pg = np.array([min(1.0, 1 - pan), min(1.0, 1 + pan)])
    mix[i:j] += x[: j - i] * 10 ** (gain / 20) * pg
PL, PR = -0.6, 0.6
def tries(t0, P, n, pan, g=0):
    for i in range(n):
        a = t0 + i * P
        place("lock", a + 0.2 * P, -31 + g, cut=(0.0, 0.25), fo=0.05, at_onset=True, pan=pan)
        place("latch", a + 0.45 * P, -27 + g, at_onset=True, pan=pan)
        place("clink", a + P, -32 + g, at_onset=True, pan=pan)
# ---- cold open (0-1 s): key 100 has turned, the door swings open into light ----
place("door", 0.0, -19, cut=(0.4, 1.9), fo=0.3, pan=PR * 0.5)
place("chime", 0.05, -19, at_onset=True, fo=0.4)
place("gong", 0.0, -27, cut=(0.0, 1.0), fo=0.3)
# ---- act 1 (1-8 s): three try a few keys and quit; YOU keeps going ----
place("swish", 1.0, -20, at_onset=True)
place("jingle", 1.05, -31, cut=(0.0, 1.2), fo=0.4, pan=PR)
tries(1.2, 0.5, 14, PR)
for (t0, P, n) in [(1.1, 0.55, 3), (3.75, 0.6, 1), (5.25, 0.28, 6)]:
    tries(t0, P, n, PL, -1); place("sad", t0 + P * n, -30, at_onset=True, pan=PL)
place("good", 6.3, -18, at_onset=True)
# ---- act 2 (8-16 s): they laugh, YOU tries key after key (time-lapse) ----
place("swish", 8.0, -20, at_onset=True)
import math
prev = 13
for k in range(int(7.6 * SR / 100)):
    T = 8.0 + k * 100 / SR; u = (T - 8.0) / 7.6; q = 13.6 + 82.4 * (0.6 * u + 0.4 * u * u)
    if math.floor(q) > prev:
        prev = math.floor(q); place("latch", T, -31 - (prev % 3) * 1.5, at_onset=True, pan=PR)
        if prev % 2 == 0: place("clink", T + 0.12, -35, at_onset=True, pan=PR)
place("laugh", 8.3, -25, fo=0.4, pan=PL); place("laugh1", 10.6, -26, fo=0.3, pan=PL); place("laugh", 12.3, -27, fo=0.4, pan=PL); place("laugh1", 13.9, -27, fo=0.3, pan=PL)
place("good", 14.2, -18, at_onset=True)
# ---- act 3 (16-24 s): 97, 98, 99 fail; key 100 opens the door ----
place("swish", 16.0, -20, at_onset=True)
for (a, d) in [(16.0, 1.1), (17.1, 1.1), (18.2, 1.2)]:
    place("lock", a + 0.2 * d, -27, cut=(0.0, 0.25), fo=0.05, at_onset=True, pan=PR)
    place("latch", a + 0.42 * d, -23, at_onset=True, pan=PR)
    place("fail", a + 0.47 * d, -27, cut=(0.0, 0.5), fo=0.1, at_onset=True)
    place("clink", a + d, -29, at_onset=True, pan=PR)
place("sad", 19.45, -22, at_onset=True)
place("laugh1", 19.5, -26, fo=0.3, pan=PL)
place("lock", 21.0, -15, at_onset=True, pan=PR * 0.5)
place("door", 21.3, -17, cut=(0.4, 2.1), fo=0.4, pan=PR * 0.5)
place("creak", 21.35, -26, cut=(0.0, 1.4), fo=0.4, pan=PR * 0.5)
place("gong", 21.3, -26, cut=(0.0, 2.6), fo=1.0)
place("chime", 21.4, -17, at_onset=True)
place("cheer", 21.65, -29, cut=(0.0, 2.3), fo=0.6, at_onset=True)
place("good", 22.25, -17, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
