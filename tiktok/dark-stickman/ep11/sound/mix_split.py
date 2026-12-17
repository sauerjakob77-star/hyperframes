# SFX for Dark Stickman 11 "The Chain" (split screen) (24 s, 3 acts of 8 s) -> 48 kHz stereo wav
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
import math
frac = lambda x: x - math.floor(x)
# ---- the two clocks, same as visuals_gen.py ----
JERK = 0.55
def cycR(T): return (T + 0.62) / 1.6 if T < 8 else 8.62 / 1.6 + (T - 8) / 0.8 if T < 16 else 8.62 / 1.6 + 10 + (T - 16) / 1.3
best, BRK = 9, 18.6
for k in range(800):
    t = 18.2 + k * 0.001; d = abs(frac(cycR(t)) - JERK)
    if d < best: best, BRK = d, t
SURFT = BRK + 1.15; OUT = SURFT + 0.25; UPT = OUT + 0.8
STOP = 10.4
def cycL(T):
    t = min(T, STOP)
    return (t + 0.62) / 1.6 if t < 5 else 5.62 / 1.6 + (t - 5) / 2.0 if t < 8 else 5.62 / 1.6 + 1.5 + (t - 8) / 2.4
def ampL(T): return 1 if T < 5 else 1 - 0.25 * min(1, T - 5) if T < 8 else 0.6
def crossings(cyc, at, t0, t1):
    out, prev = [], cyc(t0) - at
    for k in range(1, int((t1 - t0) * 1000) + 1):
        T = t0 + k / 1000; c = cyc(T) - at
        if math.floor(c) > math.floor(prev): out.append(T)
        prev = c
    return out
# ---- underwater bed ----
place("uw", 0.0, -30, length=24.0, fo=0.5)
# ---- each try: a push-off whoosh, then the chain snaps taut (clank + rattle) ----
for T in crossings(cycR, 0.18, 0.0, BRK - 0.05):
    place("kick", T, -30 if 8 <= T < 16 else -25, cut=(0.0, 0.6), fi=0.02, fo=0.25, pan=PR)
for T in crossings(cycR, JERK, 0.0, BRK - 0.05):
    lapse = 8 <= T < 16; strain = max(0.0, (T - 16) / (BRK - 16)) if T > 16 else 0
    g = -31 if lapse else -25 + 4 * strain
    place("clankw", T, g, at_onset=True, pan=PR); place("chainw", T + 0.03, g - 6, cut=(0.0, 0.45), fo=0.15, pan=PR)
for T in crossings(cycL, 0.18, 0.0, STOP):
    place("kick", T, -25 + 20 * math.log10(ampL(T)), cut=(0.0, 0.6), fi=0.02, fo=0.25, pan=PL)
for T in crossings(cycL, JERK, 0.0, STOP):
    g = -25 + 20 * math.log10(ampL(T))
    place("clankw", T, g, at_onset=True, pan=PL); place("chainw", T + 0.03, g - 6, cut=(0.0, 0.45), fo=0.15, pan=PL)
# ---- he gives up: last breath, a slowing heartbeat, then silence on his side ----
place("bubbles", STOP + 0.2, -22, cut=(0.0, 1.3), fo=0.5, pan=PL)
place("heart", STOP + 0.4, -26, cut=(0.0, 3.4), fo=1.6, pan=PL)
place("sad", STOP + 1.4, -27, at_onset=True, pan=PL)
place("heart", 16.0, -32, length=2.4, fi=0.6, fo=0.4, pan=PR)             # last tries: tension
for t in [5.3, 8.6, 9.9]: place("tick", t, -26, at_onset=True, pan=PL)
place("good", 6.3, -18, at_onset=True)
place("swish", 8.0, -20, at_onset=True)
place("good", 14.2, -18, at_onset=True)
place("swish", 16.0, -20, at_onset=True)
# ---- the break ----
place("roll", BRK - 1.0, -24, fi=0.7, length=1.0, fo=0.05)
place("snap", BRK, -21, at_onset=True)
place("hitm", BRK, -25, at_onset=True)
place("timp", BRK, -16, at_onset=True, fo=0.6)
place("bubbles", BRK + 0.02, -20, cut=(0.0, 1.2), fo=0.4, pan=PR * 0.5)
place("mdrop", BRK + 0.35, -28, at_onset=True, pan=PR)
# ---- up and out ----
place("plop", SURFT - 0.15, -22, at_onset=True, pan=PR)
place("splash", SURFT, -16, at_onset=True, pan=PR)
place("puddle", OUT + 0.3, -22, at_onset=True, pan=PR)
place("gasp", SURFT + 0.1, -22, at_onset=True, pan=PR)
place("gong", UPT - 0.1, -26, cut=(0.0, 2.6), fo=1.0)
place("sparkle", UPT, -22, at_onset=True)
place("chime", UPT + 0.05, -17, at_onset=True)
place("cheer", UPT + 0.4, -29, cut=(0.0, 1.75), fo=0.6, at_onset=True)
place("sad", UPT + 0.35, -28, at_onset=True, pan=PL)                    # "his was cracking too."
place("good", 22.2, -17, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1), "BRK", round(BRK, 3))
