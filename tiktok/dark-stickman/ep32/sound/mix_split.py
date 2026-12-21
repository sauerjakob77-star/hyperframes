"""ep32 Two Ladders - SFX mix."""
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

# ---- ep32 Two Ladders ----
place("room", 0.0, -10, fo=0.5, length=24)
def rungs(t0, t1, every, gain, pan):
    t = t0 + every
    while t < t1: place("rung", t, gain, at_onset=True, pan=pan); t += every
rungs(0.8, 4.8, 0.17, -22, -0.35)        # FAST up the red ladder
rungs(1.0, 12.8, 0.49, -19, 0.35)        # PATIENT, slow and steady
rungs(12.0, 14.4, 0.2, -22, -0.35)       # FAST back down
for t in (14.95, 15.35, 15.75): place("stone", t, -17, at_onset=True)
rungs(16.3, 24.0, 0.57, -19, 0.2)        # FAST again, the white ladder
# the storm on the left
place("crack", 7.0, -6, at_onset=True, pan=-0.4, length=6.5, fo=1.5)
for t in (9.6, 12.7, 17.4, 21.2): place("roll", t, -14, at_onset=True, pan=-0.4, length=min(5.0, 24 - t), fo=1.0)
place("rain", 6.95, -4, fi=0.3, length=12.0, fo=0.1, pan=-0.5)
place("rain", 18.95, -4, fi=0.05, length=5.05, fo=0.6, pan=-0.5)
# the sun on the right
place("swell", 12.9, -11, length=3.0, fo=1.0)
place("birds", 13.2, -6, fi=1.5, length=10.8, fo=0.8, pan=0.5)
# voices
for t in (0.15, 2.6, 5.6, 7.4, 10.0, 15.2, 16.6): place("pop", t, -14, at_onset=True)
place("thud", 18.8, -10, at_onset=True); place("thud", 19.6, -8, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
