"""ep21 The Ice - SFX mix (self-contained). Usage: python3 mix_split.py <sfx_dir> <out.wav>"""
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

PL, PR = -0.4, 0.4
# ---- ep21 The Ice ----
place("wind", 0.0, 0, fo=1.5)
TAL_B, EGO_STOMP, EGO_B, CRK = 4.45, 7.88, 8.25, 10.0
k = 0                                                       # Talent sprints: a step and a crack every 0.27 s
while k * 0.27 < TAL_B:
    t = k * 0.27; near = min(1, max(0, (300 + 186 * t - 600) / 530))
    place("icestep", t, -18, at_onset=True, pan=PR * near)
    place("icecrack", t, -30 + 14 * near, at_onset=True, pan=PR * near); k += 1
place("pop", 1.6, -20, at_onset=True)                       # "TOO EASY."
place("slide", 3.3, -16, at_onset=True, pan=PR); place("icecrack", 3.35, -12, at_onset=True, pan=PR)   # stumble
place("icecrack", TAL_B - 0.05, -6, at_onset=True, pan=PR); place("plunge", TAL_B, -6, at_onset=True, pan=PR)
place("rumble", TAL_B, -22, fo=0.8)
TAL_BR, EGO_BR = TAL_B + 1.32, EGO_B + 1.22                 # edges break under their grip
for tb in (TAL_BR, EGO_BR): place("icecrack", tb, -8, at_onset=True); place("plunge", tb + 0.03, -12, at_onset=True)
for tb in (TAL_B, EGO_B):
    for d in (0.35, 0.85, 1.9): place("slide", tb + d, -24, at_onset=True)   # clawing at the edge
t = 0.5                                                     # Ego swaggers
while t < 6.95: place("icestep", t, -20, at_onset=True); t += 0.97
for k in range(1, 8): place("icecrack", k * 0.85, -28, at_onset=True)
place("pop", 6.4, -20, at_onset=True)                       # "WATCH THIS."
place("icestep", EGO_STOMP, -6, at_onset=True); place("icecrack", EGO_STOMP, -8, at_onset=True)
place("icecrack", EGO_B - 0.05, -6, at_onset=True); place("plunge", EGO_B, -6, at_onset=True)
for t in [0.35, 0.95, 1.55, 2.15]: place("icestep", t, -28, at_onset=True, pan=PL)   # Obsession knocks on the ice
for k in range(7):                                          # test tap, then weight shift
    t = 3.0 + k; place("icestep", t, -32, at_onset=True, pan=PL); place("icestep", t + 0.5, -24, at_onset=True, pan=PL)
place("icecrack", CRK, -4, at_onset=True); place("snap", CRK + 0.05, -16, at_onset=True); place("rumble", CRK, -16, fo=1.2)
for k in range(9): place("slide", 11.4 + k * (18.2 - 11.4) / 9 + 0.3, -24, at_onset=True)   # crawl pulls
for t in [13.2, 15.5, 17.4]: place("icecrack", t, -10, at_onset=True); place("rumble", t, -24, fo=0.8)
place("icestep", 18.6, -20, at_onset=True); place("icestep", 19.6, -22, at_onset=True); place("icestep", 20.0, -22, at_onset=True)
place("swell", DUR - 24 + 17.2, -16)                        # the sun comes up
for t0, n in [(0.0, 9), (0.6, 15), (19.6, 12), (20.5, 16)]:
    for k in range(n): place("tick", t0 + k / 22, -32, at_onset=True)
place("gong", 20.5, -22, fo=2.5)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
