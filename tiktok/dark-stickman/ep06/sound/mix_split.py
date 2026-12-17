# SFX for Dark Stickman 06 "Focus" (24 s loop: 1 s cold open + 3 comparisons) -> 48 kHz stereo wav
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
# ---- cold open (0-1 s): the fire, already burning; its crackle runs on from the end of the loop ----
place("crackle", 0.0, -20, cut=(3.0, 4.1), fo=0.1, pan=PR * 0.5)
place("ignite", 0.0, -19, cut=(0.35, 1.25), fo=0.3, pan=PR * 0.5)
# ---- comparison 1 (1-8 s): multitasker vs focused ----
place("swish", 1.0, -20, at_onset=True)
S1 = 1.0; SLOT = 5.0 / 15
for k in range(15): place("click", S1 + 0.2 + k * SLOT, -22 - (k % 2) * 2, at_onset=True, pan=PL)
k = 0
while 0.2 + k * 0.13 < 5.2:
    place("key", S1 + 0.2 + k * 0.13, -33 - (k % 3) * 1.5, cut=(0.0, 0.2), at_onset=True, pan=PR); k += 1
for i in range(3): place("done", S1 + 0.2 + (i + 1) * 5.0 / 3, -21, at_onset=True, pan=PR)
place("sad", S1 + 5.3, -29, at_onset=True, pan=PL)
place("good", S1 + 5.4, -18, at_onset=True)
# ---- comparison 2 (8-16 s): notifications on vs off ----
place("swish", 8.0, -20, at_onset=True)
place("off", 8.3, -20, at_onset=True, pan=PR)
for i in range(12):
    t = 8.0 + 0.3 + 0.5 * i
    place("buzz", t, -21, cut=(0.0, 0.3), fo=0.08, at_onset=True, pan=PL)
    place("ping", t + 0.02, -27, cut=(0.0, 0.45), fo=0.2, at_onset=True, pan=PL)
k = 0
while 0.2 + k * 0.12 < 6.2:
    place("key", 8.2 + k * 0.12, -33 - (k % 3) * 1.5, cut=(0.0, 0.2), at_onset=True, pan=PR); k += 1
place("good", 14.3, -18, at_onset=True)
# ---- comparison 3 (16-24 s): scattered vs focused ----
place("swish", 16.0, -20, at_onset=True)
place("ignite", 21.5, -15, at_onset=True, fo=0.4, pan=PR * 0.6)
place("crackle", 21.5, -20, cut=(0.4, 2.9), fi=0.2, fo=0.02, pan=PR * 0.5)
place("cheer", 21.75, -28, cut=(0.0, 1.8), fo=0.5, at_onset=True, pan=PR)
place("good", 22.3, -16, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
