"""ep23 The Bar - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

PL, PR = -0.45, 0.45
CR = (1.45, 1.95)                                                          # a short bite of the creak
# ---- ep23 The Bar ----
place("room", 0.0, -2, fo=0.3, length=15.3)
for k in range(1, 15): place("bar", k - 0.05, -27, cut=CR, fo=0.15)              # HABIT: every rep the same
t = 0.05
while t < 8.3: place("bar", t, -27, cut=CR, fo=0.12, pan=PR); place("grab", t + 0.02, -30, at_onset=True, pan=PR); t += 0.5   # OBSESSION: explosive reps
for t in [0.9, 1.9, 2.8]: place("bar", t, -30, cut=CR, fo=0.12, pan=PL)          # HYPE: a few sloppy ones
place("grab", 3.45, -16, at_onset=True, pan=PL); place("land", 3.65, -8, at_onset=True, pan=PL); place("grab", 3.95, -22, at_onset=True, pan=PL)
place("grab", 6.45, -22, at_onset=True, pan=PL)
place("grab", 8.3, -10, at_onset=True, pan=PR); place("thud", 8.48, -2, at_onset=True, pan=PR); place("rumble", 8.5, -20, fo=0.6)
place("grab", 9.45, -18, at_onset=True, pan=PR); place("step", 10.05, -20, at_onset=True, pan=PR); place("step", 10.35, -20, at_onset=True, pan=PR)
place("grab", 10.6, -14, at_onset=True, pan=PR); place("bar", 10.8, -16, cut=CR, fo=0.15, pan=PR); place("grab", 10.8, -10, at_onset=True, pan=PR)
for t in [11.64, 12.69, 13.74, 14.79]: place("bar", t, -23, cut=CR, fo=0.15, pan=PR)   # one arm, still going
place("pop", 13.0, -20, at_onset=True)                                      # "HELL NAH."
for t in [13.5, 13.8, 14.1]: place("step", t, -21, at_onset=True, pan=PL)
place("whoosh", 14.0, -10, at_onset=True); place("swell", 13.9, -20, length=1.5, fo=0.2); place("whoosh", 15.05, -8, at_onset=True)
place("hit", 15.3, -4, at_onset=True)                                       # cut to the quotes
for t in [16.0, 16.5, 17.0, 18.5, 19.0, 20.0, 20.5, 21.0, 22.0]: place("flip", t, -12, at_onset=True)
place("type", 17.5, -10, length=0.5, fo=0.05); place("glitch", 18.0, -8, at_onset=True); place("glitch", 18.25, -13, at_onset=True)
place("hit", 23.0, -4, at_onset=True); place("gong", 23.0, -18, fo=0.8)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
