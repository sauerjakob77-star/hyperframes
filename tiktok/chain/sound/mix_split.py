# SFX for the 15.2 s split-screen loop (chain reaction) -> 48 kHz stereo wav
# usage: python3 mix_split.py <new sfx dir> <crumple sfx dir> <music.mp3> <out.wav>
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 13.6; N = int(DUR * SR)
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
def place(n, t0, gain, cut=None, fi=0.0, fo=0.05, length=None, at_onset=False):
    x = get(n)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    if length:
        k = int(np.ceil(length * SR / len(x))); x = np.tile(x, (k, 1))[: int(length * SR)]
    if at_onset: t0 = max(0.0, t0 - onset(x))
    x = x.copy(); n_ = len(x)
    if fi: k = min(n_, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n_, int(fo * SR)); x[n_ - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(N, i + n_)
    mix[i:j] += x[: j - i] * 10 ** (gain / 20)
import math, json, random
def dur(n): return len(get(n)) / SR
EV = json.load(open(os.environ["EVENTS"]))
trig, lands = EV["trig"], EV["lands"]
rng = random.Random(7)
T_FIRST = 0.35; tBig = T_FIRST + 10.0; tTags = tBig + 0.6
# the first ball lands, the first trap snaps
place("bounce", T_FIRST - 0.01, -16, at_onset=True)
place("latch", T_FIRST + 0.01, -13, at_onset=True)
# every trap snap; once they come thick, at most 3 per 10 ms bin
def binned(times, name, g0, cap, spread, cut=None):
    bins = {}
    for t in times:
        if t >= DUR - 0.05: continue
        bins.setdefault(int(t * 100), []).append(t)
    for b, ts in bins.items():
        for t in ts[:cap]:
            place(name, t + rng.uniform(0, spread), g0 + rng.uniform(-3, 2), cut=cut, fo=0.04, at_onset=True)
binned(trig[1:], "latch", -21, 3, 0.004, cut=(0.0, 0.2))
binned([t for t, k in lands if k == 0], "tap", -27, 2, 0.006, cut=(0.0, 0.18))
binned([t for t, k in lands if k > 0], "tap", -33, 1, 0.006, cut=(0.0, 0.15))
# size stamps
for n in (100, 1000, 3000): place("pop", trig[n - 1], -20, at_onset=True)
# top: one throw, one snap, one bounce, every 0.86 s
for n in range(14):
    tl_ = 0.2 + n * 0.86 + 0.5
    if tl_ < tBig - 0.3:
        place("latch", tl_, -20, at_onset=True); place("bounce", tl_ + 0.15, -26, at_onset=True)
# payoff
place("widehit", tBig, -9, at_onset=True)
place("glow", tBig + 0.05, -16)
place("good", tTags, -14, at_onset=True)
place("sad", tTags + 0.05, -19, at_onset=True)
place("crowdcheer", tTags + 0.05, -25, cut=(0.0, 2.5), fi=0.05, fo=0.6)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
