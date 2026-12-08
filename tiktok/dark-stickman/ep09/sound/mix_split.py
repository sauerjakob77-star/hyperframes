# SFX for Dark Stickman 09 "The Roots" (split screen) (24 s, 3 acts of 8 s) -> 48 kHz stereo wav
# usage: python3 mix_split.py <sfx dir> <out.wav>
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
PL, PR = -0.6, 0.6
# ---- planting (0-1.2 s), both sides ----
for p in (PL, PR):
    place("dig", 0.15, -30, cut=(0.0, 0.5), fo=0.15, at_onset=True, pan=p)
    place("rustle", 0.55, -32, cut=(0.0, 0.5), fo=0.2, at_onset=True, pan=p)
# ---- right: waters every day ----
for k in range(10): place("pour", 1.2 + 0.68 * k + 0.07, -30, cut=(0.0, 0.45), fi=0.03, fo=0.15, pan=PR)
place("pour", 8.0, -36, length=8.0, fi=0.4, fo=0.6, pan=PR)          # time-lapse: watering bed
for k in range(8): place("pour", 16.0 + 0.5 * k + 0.05, -31, cut=(0.0, 0.4), fi=0.03, fo=0.15, pan=PR)
# ---- left: plants, waters once, sees nothing, walks off to a new spot (9 spots) ----
SPOTS = 9
for i in range(SPOTS):
    s0 = 0 if i == 0 else [0, 3.2, 6.2][i] if i < 3 else 9.0 + 1.15 * (i - 3)
    D = dict(walk=0.7 if i else 0, plant=1.0, stand=0.3, water=0.6) if i < 3 else dict(walk=0.4, plant=0.4, stand=0.1, water=0.25)
    g = 0 if i < 3 else -3
    if i:
        n = 4 if i < 3 else 3
        for k in range(n): place("step", s0 + D["walk"] * k / n, -31 + g, cut=(0.0, 0.25), at_onset=True, pan=PL)
        pS = s0 + D["walk"]
        place("dig", pS + 0.1 * D["plant"], -31 + g, cut=(0.0, 0.4), fo=0.12, at_onset=True, pan=PL)
        place("rustle", pS + 0.55 * D["plant"], -33 + g, cut=(0.0, 0.4), fo=0.15, at_onset=True, pan=PL)
    wS = s0 + D["walk"] + D["plant"] + D["stand"]
    place("pour", wS + 0.05, -30 + g, cut=(0.0, max(0.25, D["water"] - 0.1)), fi=0.03, fo=0.12, pan=PL)
place("sad", 6.0, -28, at_onset=True, pan=PL)
for t in [2.3, 5.7, 9.4, 11.8, 14.0]: place("tick", t, -26, at_onset=True, pan=PL)
place("good", 6.3, -18, at_onset=True)
# ---- act 2 / act 3 seams ----
place("swish", 8.0, -20, at_onset=True)
place("good", 14.2, -18, at_onset=True)
place("swish", 16.0, -20, at_onset=True)
# ---- act 3: the left gives up, the right's tree breaks through ----
place("fall", 16.1, -24, at_onset=True, pan=PL * 0.6)
place("tick", 17.3, -24, at_onset=True)
place("sad", 17.3, -24, at_onset=True, pan=PR)
place("roll", 18.6, -24, fi=0.6, length=1.0, fo=0.05)
place("timp", 19.6, -15, at_onset=True, fo=0.6)
place("gong", 19.6, -26, cut=(0.0, 2.6), fo=1.0)
place("sparkle", 19.7, -22, at_onset=True)
place("chime", 19.75, -17, at_onset=True)
place("rustle", 19.8, -26, cut=(0.0, 0.8), fo=0.3, at_onset=True, pan=PR)
place("gasp", 20.2, -24, at_onset=True, pan=PL)
place("sad", 20.65, -24, at_onset=True, pan=PL)   # "every one had started."
place("cheer", 20.8, -29, cut=(0.0, 1.75), fo=0.6, at_onset=True)
place("good", 22.2, -17, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
