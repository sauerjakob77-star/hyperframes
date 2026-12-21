"""Dark Stickman 27 "The Ice Bath" (EGO VS OBSESSION), 24 s.
Five stick figures sit in ice baths, a stopwatch runs. MOTIVATION bails first ("NOPE."), TALENT gives up
("I'M DONE."), DISCIPLINE (gold) hits his GOAL 3:00 and leaves on purpose. "ONLY 2 LEFT." EGO goes RED MODE
(the water boils), OBSESSION goes BLUE MODE (the water freezes). A spark between them; Obsession freezes,
the watch stops at 10:01, EGO 2 - 1. End: "OBSESSION WENT BLUE." / "EGO SAW RED." / "ROUND 4?"
"""
# SFX mix (mixlib inlined). Usage: python3 mix_split.py <sfx dir> <out.wav>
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

# ---- ep27 The Ice Bath ----
place("room", 0.0, -10, fo=0.5, length=24)
place("cubes", 0.1, -16, at_onset=True, pan=-0.2); place("cubes", 0.35, -18, at_onset=True, pan=0.3)
# the stopwatch
t = 0.0
while t < 18.4:
    place("watch", t, -26 if t < 10.6 else -24, at_onset=True); t += 0.5 if t < 10.6 else 0.34
place("hit", 18.42, -6, at_onset=True)                                   # watch stops, EGO 2 - 1
# LAST ROUND spark
place("zap", 1.35, -18, length=1.5, fi=0.1, fo=0.3)
place("hit", 1.4, -12, at_onset=True)
# motivation bails
place("splash", 3.35, -9, at_onset=True, pan=-0.6); place("land", 4.02, -12, at_onset=True, pan=-0.7)
for i in range(5): place("mstep", 4.15 + i * 0.2, -18 - 2 * i, at_onset=True, pan=-0.8)
# talent gives up
place("splash", 5.25, -10, at_onset=True, pan=-0.4); place("land", 6.02, -12, at_onset=True, pan=-0.5)
for i in range(5): place("mstep", 6.15 + i * 0.2, -19 - 2 * i, at_onset=True, pan=-0.7)
# discipline: goal reached, leaves calmly
place("ding", 6.6, -12, at_onset=True, pan=0.4)
place("splash", 7.0, -16, at_onset=True, pan=0.5); place("land", 8.2, -15, at_onset=True, pan=0.6)
for i in range(4): place("kstep", 8.4 + i * 0.36, -18 - 2 * i, at_onset=True, pan=0.7)
place("thud", 8.45, -10, at_onset=True)                                  # ONLY 2 LEFT.
# RED MODE: flame, the water starts to boil
place("swell", 9.6, -16, length=1.0, fo=0.2)
place("fire", 10.55, -6, at_onset=True, pan=-0.2); place("hit", 10.6, -7, at_onset=True)
place("sizzle", 10.7, -12, pan=-0.2)
for k in range(4): place("boil", 11.0 + k * 3.3, -22, length=min(3.4, 23.9 - (11.0 + k * 3.3)), fi=0.2, fo=0.3, pan=-0.25)
# BLUE MODE: ice cracks, sparkle
place("magic", 12.75, -11, pan=0.2); place("hit", 13.0, -7, at_onset=True)
place("crack", 13.05, -6, at_onset=True, pan=0.25); place("crack", 13.6, -12, at_onset=True, pan=0.3)
# face-off spark
t = 14.2
while t < 17.4: place("zap", t, -20, length=1.0, fi=0.05, fo=0.05); t += 0.95
# obsession freezes
place("crack", 17.2, -6, at_onset=True, pan=0.25); place("crack", 17.75, -9, at_onset=True, pan=0.3)
# the ending
place("swell", 19.0, -12, length=2.5, fo=1.0)
place("thud", 19.3, -11, at_onset=True); place("thud", 20.4, -10, at_onset=True)
place("tick", 21.6, -14, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
