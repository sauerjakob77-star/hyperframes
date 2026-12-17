# SFX for the 24 s split-screen loop (dark stickman 04) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 24.0; N = int(DUR * SR)
A, B, music, out = sys.argv[1:5]; C = os.environ.get("SFX3", "")
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
_cache = {}
def get(n):
    if n in _cache: return _cache[n]
    for d in (A, B, C):
        p = os.path.join(d, n + ".wav")
        if os.path.exists(p): _cache[n] = dec(p); return _cache[n]
    raise SystemExit("missing " + n)
mix = np.zeros((N, 2))
def onset(x):
    e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False, pan=0.0):
    x = get(n) if isinstance(n, str) else n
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
import math
def clamp(v, a, b): return min(b, max(a, v))
PL, PR = -0.6, 0.6
toT = lambda h: 0.2 + h * 6.0 / 7.05
# ---- segment 1: sprinter vs walker ----
for a, b in ((0, 0.6), (2.1, 2.5), (4.0, 4.3)):
    t0, t1 = (0.0 if a == 0 else toT(a)), toT(b); t = t0 + math.pi / 44
    while t < t1: place("stepc", t, -22, at_onset=True, pan=PL); t += math.pi / 22
P = "heavy_breathing_panting_after_running"
place(P, toT(0.6) + 0.05, -26, cut=(0.0, 1.2), fo=0.3, pan=PL); place(P, toT(2.5) + 0.05, -26, cut=(1.5, 2.6), fo=0.3, pan=PL); place(P, toT(4.3) + 0.05, -25, cut=(3.0, 5.6), fo=0.6, pan=PL)
t = math.pi / 18
while t < toT(42.2 / 6): place("stepc", t, -25, at_onset=True, pan=PR); t += math.pi / 9
place("cheer", toT(42.2 / 6) + 0.05, -27, cut=(0.0, 1.8), fo=0.6, at_onset=True, pan=PR)
place("good", 6.3, -18, at_onset=True)
# ---- segment 2: picker vs planter ----
place("swish", 8.0, -20, at_onset=True)
t = 8.0 + math.pi / 20
while t < 8.5: place("stepc", t, -26, at_onset=True, pan=PL); t += math.pi / 10
place("pop", 8.75, -22, at_onset=True, pan=PL)
for b in (9.0, 9.5, 10.0): place("biting_into_a_crisp_apple", b, -22, at_onset=True, pan=PL)
for k in range(3): place("planting_a_seed_in_soil", 8.05 + k * 0.31, -20, at_onset=True, pan=PR)
for y in (1.2, 2.2, 3.2): place("pouring_water_from_a_watering_can", 8.0 + max(0.0, 0.2 + (y - 1.25) * 1.5), -24, cut=(2.0, 2.75), fi=0.08, fo=0.2, pan=PR)
t = (math.pi / 2) / 5
while t < 8.0:
    if t > 4.55: place("pop", 8.0 + t, -27, at_onset=True, pan=PR)
    t += math.pi / 5
place("good", 14.3, -18, at_onset=True)
# ---- segment 3: quitter vs finisher ----
place("swish", 16.0, -20, at_onset=True)
D = "a_shovel_digging_into_dirt"
for k in range(8):
    tl_ = (math.pi / 2 + 2 * math.pi * k) / 8
    if tl_ < 4.5: place(D, 16.0 + tl_, -22, at_onset=True, pan=PL)
    tr_ = tl_ - 0.4 + (2 * math.pi / 8 if tl_ - 0.4 < 0 else 0)
    if tr_ < 5.3: place(D, 16.0 + tr_, -22, at_onset=True, pan=PR)
place("a_metal_tool_clanking_on_the_ground", 20.5, -24, at_onset=True, pan=PL)
place("a_big_water_splash", 21.3, -17, at_onset=True, pan=PR)
place("a_fountain_of_water_rushing", 21.35, -20, cut=(3.0, 5.7), fi=0.1, fo=0.6, pan=PR)
place("good", 22.3, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
