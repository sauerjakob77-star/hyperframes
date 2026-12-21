"""ep33 Overthinker vs Doer - SFX mix."""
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

# ---- ep33 Overthinker vs Doer ----
FLY = 1.4187
J = [1.0, 6.5, 12.0]; E = [j + FLY for j in J]
place("room", 0.0, -10, fo=0.5, length=24)
for k, j in enumerate(J):
    t = j - 0.55
    while t < j - 0.05: place("stone", t, -18, at_onset=True, pan=0.3); t += 0.16
    place("board", j, -12, at_onset=True, pan=0.3)
    place("air", j + 0.2, -16, length=1.2, fo=0.3)
for k in (0, 1):
    e = E[k]
    if k == 0: place("slap", e, -9, at_onset=True)
    place("bigsplash", e, -8, at_onset=True)
    for t in (e + 1.05, e + 1.35, e + 1.65): place("small", t, -20, at_onset=True, pan=0.3)
    t = e + 1.95
    while t < e + 3.0: place("rung", t, -20, at_onset=True, pan=0.45); t += 0.14
place("plunge", E[2], -9, at_onset=True)
place("swell", E[2] - 0.3, -12, length=2.5, fo=0.8); place("ding", E[2] + 0.1, -12, at_onset=True)
# rink
place("thud", 14.7, -16, at_onset=True)
place("glide", 15.0, -18, length=0.4, fo=0.1)
place("thump", 15.45, -8, at_onset=True)
place("glide", 16.5, -18, length=0.4, fo=0.1)
place("thump", 16.95, -8, at_onset=True)
place("glide", 17.9, -12, length=1.15, fi=0.1, fo=0.15)
place("air", 19.0, -18, length=0.4, fo=0.15)                     # hop turn
place("board", 19.38, -15, at_onset=True)                       # lands it
place("glide", 19.4, -11, length=1.0, fi=0.02, fo=0.1)           # long glide
place("glide", 20.38, -7, cut=(1.0, 1.4), fi=0.01, fo=0.2)        # the stop
place("rustle", 20.38, -12, at_onset=True)
place("swell", 20.2, -10, length=3.0, fo=1.0); place("ding", 20.62, -10, at_onset=True)
place("cheer", 20.6, -14, length=3.4, fo=1.2)
for t in (1.9, 7.2, 9.7, E[0] + 0.9, E[1] + 0.9, E[2] + 0.7, 15.7, 16.15, 18.6, 20.75): place("pop", t, -14, at_onset=True)
place("thud", 21.0, -10, at_onset=True); place("thud", 21.6, -8, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
