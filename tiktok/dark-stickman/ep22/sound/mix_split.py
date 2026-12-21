"""ep22 The Rope - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

PL, PR = -0.35, 0.35
# ---- ep22 The Rope ----
place("wind", 0.0, 0, fo=1.5)
for t in [1.0, 6.4, 9.3, 14.2, 16.4]: place("creak", t, -27, at_onset=True)        # the ropes creak in the wind
# TALENT: tightrope steps, wobble, falls off, hangs one-handed, drops
t = 0.1
while t < 4.4: place("step", t, -31, at_onset=True, pan=PR * 0.5); t += 0.33
place("pop", 1.4, -20, at_onset=True)                                             # "NO HANDS NEEDED."
place("creak", 3.7, -18, at_onset=True)
place("grab", 4.55, -12, at_onset=True); place("tug", 4.8, -8, at_onset=True)
for t in [4.95, 5.3]: place("grab", t, -17, at_onset=True)
place("grab", 5.6, -10, at_onset=True); place("fall", 5.62, -7, at_onset=True)
# EGO: fast regrips, one arm, swings, jumps, misses
for k in range(12): place("grab", k * 0.5 + 0.225, -24, at_onset=True)
place("pop", 6.3, -20, at_onset=True); place("grab", 6.6, -16, at_onset=True)
for t in [7.3, 7.68]: place("creak", t, -15, at_onset=True)
place("grab", 8.0, -12, at_onset=True); place("tug", 8.05, -14, at_onset=True); place("fall", 8.12, -7, at_onset=True)
# OBSESSION: three tugs on the rope, clips in, steady regrips, slips, the line catches
for t in [0.57, 1.22, 1.87]: place("tug", t, -10, at_onset=True, pan=PL)
place("click", 2.6, -6, at_onset=True, pan=PL); place("grab", 3.05, -18, at_onset=True)
for k in range(13): place("grab", 3.6 + k * 0.62 + 0.28, -20, at_onset=True)
place("grab", 11.6, -6, at_onset=True); place("fall", 11.6, -14, at_onset=True, fo=0.25, length=0.4)
place("tug", 11.87, -1, at_onset=True); place("snap", 11.88, -18, at_onset=True); place("creak", 11.9, -10, at_onset=True); place("click", 11.9, -14, at_onset=True)
place("grab", 12.45, -12, at_onset=True)
for k in range(6): place("grab", 13.4 + k * 0.62 + 0.28, -20, at_onset=True)
place("grab", 17.6, -14, at_onset=True)
for t in [17.95, 18.45, 19.0, 19.55, 19.85, 20.15]: place("step", t, -22, at_onset=True)
place("swell", 17.0, -16)                                                         # the sun comes up
for t0, n in [(0.0, 9), (0.6, 14), (19.6, 25), (20.7, 22)]:
    for k in range(n): place("tick", t0 + k / 22, -32, at_onset=True)
place("gong", 20.7, -22, fo=2.5)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
