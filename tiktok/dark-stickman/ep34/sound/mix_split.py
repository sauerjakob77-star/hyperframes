"""Dark Stickman 34 "Perfectionist vs Action Taker", 24 s (revised).
"ONE WANTS IT PERFECT. / ONE JUST STARTS." Two easels on one table. The PERFECTIONIST stays at the very beginning
of his one canvas: a pencil plan, a few strokes, hand on chin ("NOT YET."), measures with his thumb ("ALMOST..."),
wipes it out ("NOT RIGHT.", "START OVER."), scratches his head - and at the end is still "STILL PLANNING...".
The ACTION TAKER (gold) paints a try every second; failed tries go on the pile ("NEXT!"), and every 3-4 tries he
masters a new motif (sunset, night lake, green hills, northern lights) that flies up into a gold gallery ("GOT IT!").
"15 TRIES. / 4 MASTERED." He starts #16. End: "DONE IS BETTER / THAN PERFECT." Text sits low, right above the wall.
"""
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

# ---- ep34 Perfectionist vs Action Taker (revised: 4 masterpieces fly to the gallery) ----
N0, NP, PAINT, EXTRA, FL, N16 = 0.4, 1.08, 0.72, 0.5, 0.8, 20.95
MS = [4, 8, 12, 15]
ST = [0, N0]
for n in range(1, 16): ST.append(ST[n] + NP + (EXTRA if n in MS else 0))
place("room", 0.0, -10, fo=0.5, length=24)
for n in range(1, 16):
    t0 = ST[n]; toss = t0 + PAINT + 0.02
    place("brush", t0, -15, length=PAINT, fi=0.03, fo=0.08, pan=0.35)
    if n in MS:   # up to the wall
        place("swipe", toss, -13, at_onset=True, pan=0.1)
        place("swell", toss, -15, length=FL + 0.3, fo=0.3)
        place("ding", toss + FL - 0.02, -12, at_onset=True)
        place("pop", toss + 0.05, -15, at_onset=True)      # "GOT IT!"
    else:         # onto the pile
        place("swipe", toss, -12, at_onset=True, pan=0.2)
        place("land", toss + 0.36, -14, at_onset=True)
# perfectionist: a few careful strokes in each paint phase
for a, b in [(0.5, 2.2), (4.6, 6.2), (7.6, 9.3), (12.4, 14.2), (19.2, 21.2)]:
    t = a + 0.3
    while t < b - 0.3: place("brush", t, -27, length=0.35, fi=0.05, fo=0.1, pan=-0.4); t += 1.1
for w in (9.3, 15.6):   # wiping it out
    place("rustle", w + 0.05, -14, at_onset=True, pan=-0.4); place("rustle", w + 0.4, -16, at_onset=True, pan=-0.4)
# perfectionist bubbles
for t in (2.5, 6.4, 9.3, 11.0, 15.7, 21.5): place("pop", t, -15, at_onset=True, pan=-0.2)
# action taker "NEXT!"
for t in (ST[1] + PAINT + 0.02, ST[6] + PAINT + 0.02, ST[10] + PAINT + 0.02, 20.55): place("pop", t, -15, at_onset=True, pan=0.2)
# the result lines
place("thud", 18.6, -11, at_onset=True); place("thud", 19.0, -10, at_onset=True)
place("thud", 21.0, -10, at_onset=True); place("thud", 21.5, -8, at_onset=True)
place("brush", N16, -15, length=2.8, fo=0.2, pan=0.35)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
