# SFX for Dark Stickman 10 "The Rope" (split screen) (24 s, 3 acts of 8 s) -> 48 kHz stereo wav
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
# ---- the two climbers' clocks, same as visuals_gen.py ----
TOP = 6000
def HR(T):
    if T < 8: return 20 + 70 * T
    if T < 16: u = (T - 8) / 8; return 580 + 5170 * (0.6 * u + 0.4 * u * u)
    return min(TOP - 20, 5750 + 70 * (T - 16))
LSEG = [(0, 3.0, "climb", 70), (3.0, 3.9, "look", 0), (3.9, 4.25, "slip", -170), (4.25, 4.7, "hold", 0), (4.7, 6.3, "climb", 70), (6.3, 7.0, "look", 0), (7.0, 7.3, "slip", -110), (7.3, 8.2, "hold", 0)]
for i in range(5):
    t = 8.2 + 1.55 * i; LSEG += [(t, t + 0.85, "climb", 150), (t + 0.85, t + 1.25, "look", 0), (t + 1.25, t + 1.55, "slip", -118)]
LSEG += [(15.95, 21.8, "freeze", 0), (21.8, 24.1, "climb", 45)]
# ---- grips: one each time a hand closes on the rope (every 44 px climbed) ----
def grips(climbed_at, t0, t1, pan, g, maxrate=None):
    last = None; prev = math.floor(climbed_at(t0) / 44)
    for k in range(int((t1 - t0) * 1000)):
        T = t0 + k / 1000; n = math.floor(climbed_at(T) / 44)
        if n > prev:
            prev = n
            if maxrate and last is not None and T - last < maxrate: continue
            last = T; place("grab", T, g + (n % 3) * -1.2, at_onset=True, pan=pan)
grips(HR, 0.0, 8.0, PR, -26)
place("rub", 8.0, -36, length=8.0, fi=0.4, fo=0.6, pan=PR)            # time-lapse: hands on rope, a dry bed
grips(HR, 8.0, 16.0, PR, -31, maxrate=0.16)
grips(HR, 16.0, 19.3, PR, -26)
for s in LSEG:
    if s[2] == "climb":
        rate = s[3]; t0 = s[0]
        grips(lambda T, t0=t0, rate=rate: (T - t0) * rate + 22, t0, min(s[1], 24.0), PL, -26 if rate < 100 else -30, maxrate=0.16)
    if s[2] == "look":
        place("heart", s[0], -22 if s[0] < 8 else -26, cut=(0.0, 0.95), fi=0.05, fo=0.2, pan=PL)
    if s[2] == "slip":
        place("sweep", s[0], -22, at_onset=True, pan=PL)
        place("rub", s[0], -26, cut=(0.0, 0.35), fi=0.02, fo=0.1, pan=PL)
        place("fall", s[1] - 0.05, -30, at_onset=True, pan=PL)
place("heart", 15.95, -27, length=4.4, fi=0.3, fo=0.8, pan=PL)            # frozen on the rope
for t in [3.05, 9.2, 11.9, 14.4]: place("tick", t, -26, at_onset=True, pan=PL)
place("creak", 0.0, -40, length=24.0, fi=0.0, fo=0.5)                    # the rope creaking, very low, all through
place("good", 6.3, -18, at_onset=True)
place("swish", 8.0, -20, at_onset=True)
place("good", 14.2, -18, at_onset=True)
place("swish", 16.0, -20, at_onset=True)
# ---- act 3 ----
place("tick", 17.2, -24, at_onset=True)
place("roll", 18.4, -24, fi=0.6, length=0.95, fo=0.05)
place("rustle", 19.35, -24, cut=(0.0, 0.6), fo=0.2, at_onset=True, pan=PR)
place("step", 20.1, -24, cut=(0.0, 0.3), at_onset=True, pan=PR)
place("timp", 20.3, -15, at_onset=True, fo=0.6)
place("gong", 20.3, -26, cut=(0.0, 2.6), fo=1.0)
place("sparkle", 20.4, -22, at_onset=True)
place("chime", 20.45, -17, at_onset=True)
place("gasp", 20.5, -24, at_onset=True, pan=PL)
place("cheer", 20.9, -29, cut=(0.0, 1.75), fo=0.6, at_onset=True)
place("good", 22.2, -17, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
