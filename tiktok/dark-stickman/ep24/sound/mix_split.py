"""ep24 The Escalator - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

# ---- ep24 The Escalator ----
TD, EV = 26, 34
def steps(p0, speed, t0, t1, gain, pan, louder=None):
    p, t, last, dt = p0, 0.0, None, 1 / 600
    while t < t1:
        p += speed(t) * dt; t += dt; n = int(p // TD)
        if last is not None and n > last and t >= t0:
            gg = gain + (louder(t) if louder else 0)
            place("mstep", t, gg + (n % 2) * -2, at_onset=True, pan=pan)
        last = n
ss = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
place("hum", 0.0, -14, fo=0.5); place("hum", 19.6, -14, fi=0.4, fo=0.6, length=4.4)
place("room", 0.0, -8, fo=0.5, length=24)
for i in range(25): place("tick", 0.3 + i / 24, -27, at_onset=True)            # LIFE IS A DOWN ESCALATOR.
steps(455, lambda t: 62 * (1 - ss((t - 2.15) / 0.3)), 0, 2.5, -25, -0.3)        # EGO
steps(390, lambda t: 62 * (1 - ss((t - 4.0) / 0.3)), 0, 4.3, -26, -0.1)         # TALENT
steps(228, lambda t: 62 * (1 - ss((t - 18.8) / 0.45)), 0, 19.3, -22, 0.15, lambda t: 9 * ss((t - 14.8) / 1.0))  # DISCIPLINE
steps(300, lambda t: 62 if t < 1.5 else 62 * (1 - (t - 1.5) / 5.8) if t < 7.3 else 0, 0, 7.3, -26, 0.3)       # MOTIVATION
steps(0, lambda t: 56 * __import__("math").sin(3.14159 * (t - 12.85) / 1.3) if 12.85 < t < 14.15 else 0, 12.85, 14.15, -20, 0.2)
place("grab", 2.75, -20, at_onset=True, pan=-0.3); place("grab", 3.3, -22, at_onset=True, pan=-0.3)
place("grab", 4.6, -21, at_onset=True, pan=-0.1); place("grab", 6.1, -21, at_onset=True, pan=-0.1)
for t in [7.0, 11.2, 15.4]: place("snore", t, -26, fo=0.3, pan=-0.1)
place("grab", 7.2, -22, at_onset=True, pan=0.3); place("land", 8.65, -16, at_onset=True, pan=0.3)
place("grab", 12.3, -18, at_onset=True, pan=0.2); place("land", 14.2, -11, at_onset=True, pan=0.2); place("thud", 14.22, -16, at_onset=True)
place("switch", 18.8, -10, at_onset=True, pan=0.15); place("swell", 18.85, -15, length=2.0, fo=0.6)
for i in range(13): place("tick", 20.2 + i / 22, -25, at_onset=True)            # STOP WALKING,
for i in range(17): place("type", 21.0 + i / 20, -24, length=0.12, fo=0.03)      # YOU GO BACKWARDS.
place("thud", 21.9, -12, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
