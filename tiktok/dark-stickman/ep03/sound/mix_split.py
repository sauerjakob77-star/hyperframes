# SFX for the 24 s split-screen loop (dark stickman 03) -> 48 kHz stereo wav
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
def prog(t, a, d): return clamp((t - a) / d, 0, 1)
PL, PR = -0.6, 0.6
# a digital alarm clock: four short beeps
_b = np.arange(int(0.07 * SR)) / SR; _tone = (np.sin(2 * np.pi * 2600 * _b) + 0.3 * np.sin(2 * np.pi * 7800 * _b)) * np.minimum(1, np.minimum(_b, 0.07 - _b) / 0.004)
_g = np.zeros(int(0.52 * SR))
for k in range(4): i = int(k * 0.13 * SR); _g[i:i + len(_tone)] += _tone
BEEP = np.stack([_g, _g], 1) * 0.5
# ---- segment 1: snoozer vs riser ----
for r in (0, 1.4, 2.8, 4.2, 5.6):
    place(BEEP, r, -25, pan=PL); place("a_hand_slapping_a_table", r + 0.45, -20, at_onset=True, pan=PL)
place("a_man_snoring", 1.95, -30, cut=(0.0, 0.8), fo=0.2, pan=PL); place("a_man_snoring", 4.65, -30, cut=(0.0, 0.8), fo=0.2, pan=PL)
place(BEEP, 0.0, -25, pan=PR); place("tick_wood", 0.42, -18, at_onset=True, pan=PR)
place("puff", 0.55, -30, at_onset=True, pan=PR)
t = 1.35 + math.pi / 28
while t < 8.0: place("stepc", t, -24, at_onset=True, pan=PR); t += math.pi / 14
place("good", 6.3, -18, at_onset=True)
# ---- segment 2: night scroller vs sleeper ----
place("swish", 8.0, -20, at_onset=True)
TS = 0.2 + 6.0 * 5 / 8
t = 8.0 + math.pi / 14
while t < 8.0 + TS: place("tapph", t, -28, at_onset=True, pan=PL); t += math.pi / 7
place("a_man_snoring", 8.4, -29, fo=0.3, pan=PR); place("a_man_snoring", 12.2, -29, cut=(0.0, 2.0), fo=0.4, pan=PR)
place("a_man_snoring", 8.0 + TS + 0.4, -31, cut=(0.0, 1.6), fo=0.4, pan=PL)
place(BEEP, 14.2, -26)
place("a_yawn", 14.35, -24, cut=(0.0, 1.4), fo=0.3, at_onset=True, pan=PL)
place("good", 14.4, -18, at_onset=True)
# ---- segment 3: reactor vs planner ----
place("swish", 16.0, -20, at_onset=True)
k = 0; t = 16.0
while t < 24.0:
    place("notify_single" if k % 2 == 0 else "notify_pair", t, -30, cut=(0.0, 0.45), fo=0.15, pan=PL); k += 1; t = 16.0 + k * 0.32
for k in range(3): place("puff", 16.0 + (k + 0.5) / 1.4, -29, at_onset=True, pan=PR)
place("typing_on_a_keyboard", 18.05, -25, cut=(0.0, 1.7), fo=0.2, pan=PR)
place("a_phone_ringing", 19.75, -28, cut=(0.0, 0.7), fo=0.2, pan=PR)
for tt in (2.0, 4.0, 5.8):
    place("a_pen_ticking_a_checkbox", 16.0 + tt, -16, at_onset=True, pan=PR); place("success_rise", 16.0 + tt + 0.02, -27, cut=(0.0, 0.8), fo=0.3, pan=PR)
place("good", 22.3, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
