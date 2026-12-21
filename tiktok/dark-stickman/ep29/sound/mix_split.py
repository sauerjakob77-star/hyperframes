"""Dark Stickman 29 "The Tire" (five lanes: ???, FEAR, EGO, ANGER, DISCIPLINE), 24 s.
"NEW DARE: FLIP THE TIRE. FIRST ONE TO QUIT LOSES." FEAR fails one lift ("IT'S TOO HEAVY.") and sits down.
EGO flips fast ("TOO EASY."), flexes, collapses. ANGER slams two flips ("MOVE!!"), burns out, collapses.
"DISCIPLINE WINS." ... but the dark top lane lights up: ??? (gold, a bigger tire) never stopped.
End: "??? NEVER STOPPED." / "WHO IS ???" / "COMMENT YOUR GUESS."
"""
# SFX mix (mixlib inlined). Usage: python3 mix_split.py <sfx dir> <out.wav>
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

# ---- ep29 The Tire ----
def series(t0, every, dur, until):
    a, s = [], t0
    while s + dur < until: a.append((s, dur, "full")); s += every
    return a
SCH = [series(0.3, 1.75, 1.6, 24.5),
       [(0.2, 2.1, "full"), (2.7, 1.3, "fail")],
       series(0.1, 1.3, 1.15, 7.2) + [(7.5, 0.95, "full"), (9.8, 0.75, "fail")],
       series(0.4, 1.45, 1.3, 11.4) + [(11.75, 0.95, "full"), (12.8, 0.95, "full"), (13.85, 0.6, "fail")],
       series(0.6, 1.9, 1.75, 17.4)]
FOCUS = [(2.9, 6.1, 1), (7.4, 10.9, 2), (11.8, 14.9, 3), (19.0, 24, 0)]
def gain(i, t):
    for a, b, k in FOCUS:
        if a <= t < b: return -9 if k == i else -30
    return -20 if i else (-30 if t < 18.2 else -14)
place("room", 0.0, -10, fo=0.5, length=24)
for i, sch in enumerate(SCH):
    for (t0, d, kind) in sch:
        land = t0 + d * (0.88 if kind == "full" else 0.82)
        if land < 23.9: place("place", land, gain(i, land) - (4 if kind == "fail" else 0), at_onset=True, pan=0.0)
        if land < 23.9 and i == 3 and t0 > 11: place("hit", land, -9, at_onset=True)        # anger slams
# fear: bubble, shaking, sits down
place("pop", 3.4, -14, at_onset=True); place("grab", 5.4, -18, at_onset=True)
# ego: bubble, collapse
place("pop", 7.45, -14, at_onset=True); place("fall", 10.45, -11, at_onset=True)
# anger: steam, bubble, collapse
place("hiss", 11.2, -20, length=3.2, fi=0.3, fo=0.5); place("pop", 12.0, -14, at_onset=True); place("fall", 14.6, -11, at_onset=True)
# QUIT stamps
for t in [5.6, 10.9, 14.9]: place("stamp", t, -10, at_onset=True); place("thud", t, -16, at_onset=True)
# discipline wins, then the top lane lights up
place("swell", 15.3, -13, length=2.5, fo=0.8); place("thud", 15.6, -10, at_onset=True)
place("pop", 17.6, -16, at_onset=True)
place("hit", 18.2, -7, at_onset=True); place("ding", 18.25, -12, at_onset=True); place("swell", 18.0, -12, length=3.0, fo=1.0)
place("thud", 18.7, -10, at_onset=True)
place("thud", 21.4, -9, at_onset=True); place("tick", 22.0, -15, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
