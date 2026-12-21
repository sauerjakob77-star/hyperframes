"""ep25 The Tower - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

# ---- ep25 The Tower ----
RUNS = {-0.5: [(0.45, 0.62, 6)], 0.0: [(0.3, 0.8, 5), (4.3, 1.3, 1)], 0.5: [(0.8, 1.4, 16)]}
place("room", 0.0, -8, fo=0.5, length=24)
for pan, runs in RUNS.items():
    for t0, per, cnt in runs:
        for k in range(cnt):
            tp, ts = t0 + (k + 0.33) * per, t0 + (k + 0.8) * per
            boost = 5 if (pan == 0.5 and 8.2 < ts < 13.6) else 0
            last = pan == 0.5 and k == cnt - 1
            place("bpick", tp, -22 + boost, at_onset=True, pan=pan)
            place("bset", ts, (-8 if last else -15) + boost, at_onset=True, pan=pan)
place("twk", 0.25, -20, at_onset=True, pan=-0.5)                    # TALENT's sparkle
place("fire", 0.0, -16, fo=2.8, length=7.0, pan=0.0)                # MOTIVATION's flame, dying
place("hiss", 6.9, -18, at_onset=True)                              # ...and out
place("grab", 6.0, -20, at_onset=True, pan=-0.5); place("grab", 7.3, -19, at_onset=True); place("grab", 11.0, -24, at_onset=True, pan=-0.5)
place("swell", 14.0, -12, length=2.5, fo=0.8)                       # the beam finds his tower
place("swell", 22.4, -14, length=1.6, fo=0.5); place("thud", 23.22, -14, at_onset=True, pan=0.5)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
