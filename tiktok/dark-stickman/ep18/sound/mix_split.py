# SFX for Dark Stickman 18 (stacked split, 24 s, no music) -> 48 kHz stereo wav
# usage: python3 mix_split.py <sfx dir> <out.wav>   (sounds made with earshot, see the episode notes)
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
# ---- ep18 The Climb: top = overthinker at the foot of the wall (left), bottom = doer on the wall (right) ----
NF, L0, L1, CSPD = 3, 100, 101, 0.45
CH, FS, SS, LE = [], [], [], []
s = 0.05 - CSPD * 3
for i in range(NF):
    c = [3, 5, 7][i]; CH.append(c); SS.append(s); FS.append(s + CSPD * c); LE.append(FS[-1] + 0.7 + 0.1 * c); s = LE[-1] + 0.3
UEND = LE[-1] + 0.3; LS = (UEND - L0) / (L1 - L0)
real = lambda u: u if u < L0 else L0 + (u - L0) / LS
place("wind", 0.0, 2, fi=0.5, fo=2.0)
place("crickets", 15.4, -4, length=8.6, fi=1.5, fo=1.5, pan=PL)
for i in range(NF):                                     # every fall: rock breaks, rope snaps taut, gear rattles
    tf = real(FS[i]); lapse = FS[i] > L0
    place("crumble", max(0, tf - 0.05), -14 - (5 if lapse else 0), pan=PR)
    place("taut", max(0, real(FS[i] + 0.3) - 0.39), -12 - (6 if lapse else 0), pan=PR)
    if not lapse: place("clink", real(FS[i] + 0.3), -24, cut=(1.3, 2.1), fo=0.3, pan=PR)
    if not lapse:                                        # real-time climbing: a grab per hand move
        k = 0.5
        while k < CH[i]:
            u = SS[i] + CSPD * k
            if 0 <= u < FS[i]: place("grab", real(u), -26, pan=PR)
            k += 0.5
# the send: steady grabs, the dyno, the summit
A0, DY0, DY1, TOPT, CDY0, CDY1, CT = 10.2, 12.8, 13.7, 15.0, 9.5, 11, 14
k = 0.5
while k <= CDY0:
    place("grab", A0 + (DY0 - A0) * (k / CDY0) ** (1 / 1.12), -22, pan=PR); k += 0.5
place("swoosh", DY0 + 0.16 - 0.04, -14, pan=PR)          # launch
place("grab", DY0 + 0.45, -12, pan=PR)                   # one-hand catch
place("clink", DY0 + 0.47, -20, cut=(1.3, 2.3), fo=0.4, pan=PR)
k = CDY1 + 0.5
while k <= CT:
    place("grab", DY1 + (k - CDY1) / (CT - CDY1) * (TOPT - DY1), -22, pan=PR); k += 0.5
place("grab", TOPT + 0.15, -18, pan=PR); place("grab", TOPT + 0.3, -18, pan=PR)  # mantle
place("hit", 15.8 - 0.30, -12)                           # arms up on the summit
place("flag", 15.9, -16, pan=PR); place("flag", 16.9, -20, pan=PR)
# top: he touches the first hold and lets go
place("grab", 3.2, -28, pan=PL)
for k in range(11): place("tick", 16.9 + k / 22, -32, at_onset=True, pan=PL)
for k in range(17): place("tick", 17.7 + k / 22, -32, at_onset=True, pan=PR)
for t0 in [0.9, 3.0, 5.5, 7.7, 11.7, 13.9]: place("pop", t0, -22, at_onset=True, pan=PL)   # his excuse bubbles
place("gong", 19.8, -26, fo=2.0)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
