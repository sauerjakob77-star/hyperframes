"""ep20 SFX mix (self-contained). Run: python3 mix_split.py <sfx dir> <out.wav>"""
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
# ---- ep20 The Wall, timed to the reference ----
place("night", 0.0, 0, fi=0.4, fo=1.0, length=18.4)
def steps(t0, t1, every, g):
    t = t0 + every * 0.5
    while t < t1: place("step", t, g, at_onset=True); t += every
steps(0, 2.0, 0.26, -24); steps(0.1, 2.0, 0.28, -26); steps(0.05, 2.0, 0.35, -24)   # all three walk up
steps(4.0, 4.45, 0.22, -26); steps(5.5, 7.1, 0.17, -26); steps(5.7, 6.6, 0.28, -26)
steps(10.2, 10.9, 0.16, -22); steps(11.85, 12.55, 0.2, -24); steps(11.85, 12.7, 0.25, -28)
place("punch", 2.3, -18, at_onset=True)                                            # Motivation pushes
for k in range(3): place("punch", 2.65 + 0.35 * k, -26, at_onset=True)
for t0 in [3.5, 4.4, 5.35, 11.0]: place("pop", t0, -20, at_onset=True)            # speech bubbles
place("punch", 4.6, -22, at_onset=True)                                            # the shove
for p in [7.2, 7.75, 8.3, 8.85, 9.3]: place("punch", p, -10, at_onset=True)       # Ego's punches
place("snap", 9.35, -20, at_onset=True)                                            # ...and his hand
HITS = [13.0, 13.7, 14.4, 15.0, 15.6, 16.2, 16.8, 17.3, 17.8, 18.3]
for i, h in enumerate(HITS):                                                       # Obsession's hits
    place("thudbig", h, -12 + min(i, 6) * 0.8, at_onset=True)
    if h >= 15: place("snap", h + 0.02, -18 + (i - 3) * 1.2, at_onset=True); place("crumble", h, -24 + (i - 3), cut=(0, 0.8), fo=0.3, at_onset=True)
place("rumble", 15.0, -24, fi=2.5, fo=0.3, length=3.4)                             # the wall groans
place("swell", 18.4 - 2.9, -16)
place("boom", 18.4, -4, at_onset=True); place("crash", 18.45, -10, at_onset=True)
place("crumble", 19.0, -14); place("crumble", 19.7, -18)                           # the blocks come down
place("hall", 18.6, -4, fi=1.0, fo=1.5, length=5.4)
for k in range(6): place("step", 20.2 + 0.41 * k, -24, at_onset=True)             # into the light
for t0, n in [(0.0, 21), (19.4, 14)]:
    for k in range(n): place("tick", t0 + k / 22, -32, at_onset=True)
place("gong", 19.0, -22, fo=2.5)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
