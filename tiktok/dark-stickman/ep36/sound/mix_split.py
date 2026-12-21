"""Dark Stickman 36 "Your Plan vs God's Plan" (stacked split: top / bottom), 24 s.
Both panels start the same: a figure walks over a rope bridge between two cliffs. TOP, YOUR PLAN: he crosses, opens
a small chest, holds up one coin ("JUST AS PLANNED.") and sits down beside it ("GOOD ENOUGH."). BOTTOM, GOD'S PLAN
(gold hero): mid-bridge the planks snap, he falls deep into a dark cave, lands, gets up ("WHY ME?!"), finds one
glowing coin - and when he lifts it, the light shows a cave full of gold, gems, chests and a crown; he climbs a pile
and cheers. "SAME BRIDGE. / DIFFERENT PLAN." -> "WHEN YOUR PLAN BREAKS, / HIS PLAN BEGINS." Text sits right above the
picture.
"""
# SFX mix (mixlib inlined)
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
STEP = 3.14159 / 7.5
place("room", 0.0, -12, fo=0.5, length=24)
t = 0.15
while t < 5.8:                                                       # both walk the bridge (top keeps going)
    place("step", t, -15 if t < 3.5 else -18, at_onset=True, pan=0.15 if t >= 3.5 else 0.0); t += STEP
for c in (0.6, 2.2, 4.4): place("creak", c, -24, length=0.8, fi=0.05, fo=0.2)
# bottom: the bridge snaps, the fall, the landing
place("snap", 3.48, -8, at_onset=True); place("snap", 3.62, -12, at_onset=True)
place("fall", 3.7, -11, length=1.9, fi=0.1, fo=0.15)
place("land", 5.6, -7, at_onset=True); place("thud", 5.62, -8, at_onset=True)
place("drip", 5.4, -22, length=7.2, fi=0.8, fo=1.0)                # the dark cave
# top: the small chest
place("lid", 6.25, -14, at_onset=True, pan=0.3); place("coin", 7.3, -14, at_onset=True, pan=0.3); place("ding", 7.4, -24, at_onset=True, pan=0.3)
for b in (7.8, 8.3, 13.6): place("pop", b, -15, at_onset=True)
# bottom: up, a few steps, the coin, the light
t = 9.75
while t < 11.2: place("step", t, -21, at_onset=True, pan=-0.1); t += STEP
place("coin", 11.65, -16, at_onset=True); place("swell", 11.0, -14, length=1.35, fi=0.5, fo=0.1)
place("boom", 12.3, -9, at_onset=True); place("coins", 12.32, -10, at_onset=True); place("sparkle", 12.3, -18, length=11.7, fi=0.2, fo=1.2)
place("ding", 12.35, -13, at_onset=True)
t = 14.9
while t < 17.0: place("coins", t, -24, at_onset=True, pan=-0.2); t += STEP * 1.3         # climbing the gold
place("swell", 16.4, -15, length=0.9, fi=0.3, fo=0.1); place("ding", 17.3, -12, at_onset=True)
place("thud", 20.35, -11, at_onset=True); place("thud", 20.85, -9, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
