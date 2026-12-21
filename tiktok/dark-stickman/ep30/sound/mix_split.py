"""Dark Stickman 30 "The Pile" (WORKER vs BOSS), 24 s.
"WHERE DOES YOUR MONEY GO?" A worker cranks a coin machine under a street lamp. Every coin flies up onto the
boss's gold pile or drops into the red COSTS hole; counters THEIR PILE / COSTS / YOURS ($0). The boss:
"KEEP CRANKING." The worker sinks to his knees, gets up, stops: "AND ME?" From then on he keeps a coin now and
then (boss: "HEY! THAT'S MINE."), turns gold and steps onto his own small stack.
End: "YOUR WORK BUILDS THEIR PILE." / "KEEP A COIN. BUILD YOURS."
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

# ---- ep30 The Pile ----
COINS = []
k = 0; t = 1.0
while t < 13.0:
    if not (8.5 < t < 10.1): COINS.append((t, ["boss", "boss", "cost"][k % 3])); k += 1
    t += 0.75
for i, w in enumerate(["you", "boss", "cost", "you", "boss", "you"]): COINS.append((14.1 + 0.95 * i, w))
FLY = 0.62
place("room", 0.0, -10, fo=0.5, length=24)
place("register", 0.2, -16, length=2.6, fo=0.4)
# the crank
for a, b in [(0.25, 8.5), (10.1, 13.0), (14.1, 19.8)]:
    s = a
    while s < b - 0.2: place("ratchet", s, -24, length=min(2.6, b - s), fi=0.05, fo=0.15); s += 2.5
for t0, w in COINS:
    place("clink", t0, -24, at_onset=True)
    land = t0 + FLY
    if w == "boss": place("cup", land, -17, at_onset=True, pan=0.35)
    elif w == "cost": place("thud", land, -16, at_onset=True, pan=-0.6); place("clink", land, -26, at_onset=True, pan=-0.6)
    else: place("bright", land, -11, at_onset=True, pan=-0.45); place("cup", land, -20, at_onset=True, pan=-0.45)
place("pop", 5.0, -14, at_onset=True)                              # KEEP CRANKING.
place("knee", 8.8, -12, at_onset=True)                             # he sinks down
place("grab", 9.7, -20, at_onset=True)
place("pop", 13.3, -14, at_onset=True)                             # AND ME?
place("pop", 14.9, -14, at_onset=True)                             # HEY! THAT'S MINE.
place("grab", 20.0, -18, at_onset=True); place("knee", 20.5, -16, at_onset=True)   # steps onto his stack
place("swell", 20.0, -12, length=3.0, fo=1.0)
place("thud", 20.4, -10, at_onset=True); place("ding", 21.5, -12, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
