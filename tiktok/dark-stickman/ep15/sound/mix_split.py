# SFX for Dark Stickman 12 "The Shot" (stacked split, 24 s) -> 48 kHz stereo wav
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
# ---- Dark Stickman 12 "The Shot": top = overthinker (left in the stereo field), bottom = doer (right) ----
# top: the arm creeps the whole time, a low whirr; heartbeat climbs; ticks on each bubble
place("servo", 1.2, -40, length=13.8, fi=1.0, fo=1.0, pan=PL)
place("heart", 3.0, -30, length=13.4, fi=1.5, fo=0.8, pan=PL)
place("heart", 9.0, -30, length=7.4, fi=2.0, fo=0.8, pan=PL)
for t in [1.3, 4.3, 7.6, 10.4]: place("tick", t, -20, at_onset=True, pan=PL)
place("dizzy", 7.65, -24, at_onset=True, pan=PL)
place("dizzy", 12.5, -24, at_onset=True, pan=PL)
place("pop", 14.6, -16, at_onset=True, pan=PL)
# bottom: walk in, quick arm, poke, thanks, walk out
for i in range(4): place("step", 0.1 + 0.27 * i, -30, cut=(0.0, 0.3), at_onset=True, pan=PR)
place("servo", 1.4, -30, cut=(0.3, 0.9), fi=0.05, fo=0.2, pan=PR)
place("poke", 1.9, -18, at_onset=True, pan=PR)
place("flash", 1.92, -24, at_onset=True, pan=PR)
place("servo", 2.15, -32, cut=(0.3, 0.9), fi=0.05, fo=0.3, pan=PR)
place("tick", 2.4, -20, at_onset=True, pan=PR)
for i in range(5): place("step", 3.35 + 0.26 * i, -30 - 1.5 * i, cut=(0.0, 0.3), at_onset=True, pan=PR)
place("whoosh", 4.75, -24, at_onset=True, pan=PR)
place("happy", 6.4, -22, at_onset=True, pan=PR)
t = 6.6
while t < 15.0: place("pop", t, -34, at_onset=True, pan=PR); t += 0.628
place("sofa", 15.25, -22, cut=(0.0, 1.4), fo=0.4, at_onset=True, pan=PR)
# close-up and reveal
place("zoom", 16.3, -22)
for k in range(22): place("tick", 16.8 + k / 22, -32, at_onset=True)
for k in range(13): place("tick", 17.6 + k / 22, -32, at_onset=True)
place("gong", 19.8, -26, fo=2.0)
place("power", 20.1, -26, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
