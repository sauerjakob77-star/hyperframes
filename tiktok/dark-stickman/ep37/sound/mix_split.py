"""Dark Stickman 37 "Timing / Beginner vs Master", 38 s - three scenes with hard cuts and an end card.
SCENE 1 (0-10.5) "TRUST THE TIMING / OF YOUR LIFE.": at dusk on a dirt road the gold hero runs after a military truck
full of grey figures; the last one reaches back, but he is too slow - the truck pulls away and climbs the hill ("WAIT!").
He stops at its foot, hands on knees ("..."). Behind the ridge the truck explodes; he shields his face, then stands.
SCENE 2 (10.5-24) stacked: BEGINNER shoots 3 times (TRIES 1-2-3, all miss: "THIS IS HARD.", "I'M NOT TALENTED.")
and walks off. MASTER (gold) shoots in a time-lapse, MISSED races to 10,000, the floor fills with balls - then one
swish, gold flash. "THE MASTER HAS FAILED MORE TIMES / THAN THE BEGINNER HAS EVEN TRIED."
SCENE 3 (24-34.4) "THE DIFFERENCE BETWEEN I HAVE TO WIN / AND I NEED TO WIN.": a stadium sprint, the camera runs with
them. HAVE TO (grey) leads, NEED TO (gold) closes in and dives over the line in slow motion - photo-finish flash,
"0.01 S", grey: "SO CLOSE...". END (34.4-38): black, no logo, only the message fading in out of a blur:
"YOUR TIME / WILL COME." (gold).
"""
# SFX mix (mixlib inlined)
import subprocess, sys, os
import numpy as np, soundfile as sf
SR = 48000; DUR = 38.0; N = int(DUR * SR)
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
CUT = 10.5
# scene 1: the truck
place("wind", 0.0, -20, length=CUT, fo=0.3)
for k in range(9): place("engine", k * 1.0, -6 - k * 2.2, length=1.05, fi=0.05, fo=0.05, pan=min(0.8, k * 0.12))
place("fall", 4.5, -18, length=1.8, fi=0.2, fo=0.6, pan=0.4)                 # it speeds away
t = 0.1
while t < 6.4:
    place("run", t, -21 if t < 4.6 else -21 - (t - 4.6) * 4, at_onset=True, pan=-0.3); t += 3.14159 / 10 * (1 if t < 4.6 else 1.4)
place("pop", 4.4, -15, at_onset=True); place("pop", 7.2, -17, at_onset=True)
place("explode", 8.55, -6, at_onset=True, pan=0.5); place("boom", 8.6, -10, at_onset=True)
# scene 2: the gym
place("gym", CUT, -16, length=24 - CUT, fi=0.1)
BSH = [CUT + 0.7, CUT + 2.7, CUT + 4.7]
MSH = []; s, dt = CUT + 0.5, 0.8
while s < 19.6: MSH.append(s); s += dt; dt = max(0.22, dt * 0.86)
MSH += [19.9, 20.6, 21.3]; FINAL = 21.3
for s in BSH:
    place("bounce", s - 0.9, -18, at_onset=True, pan=-0.3); place("bounce", s - 0.55, -19, at_onset=True, pan=-0.3)
    place("rim", s + 0.85, -16, at_onset=True, pan=0.4); place("bounce", s + 1.35, -18, at_onset=True, pan=0.2); place("bounce", s + 1.75, -22, at_onset=True)
for i, s in enumerate(MSH):
    fast = 13 < s < 19.4
    if s == FINAL: continue
    place("rim", s + 0.85, -22 if fast else -16, at_onset=True, pan=0.45)
    if not fast or i % 2 == 0: place("bounce", s + 1.3, -24 if fast else -19, at_onset=True, pan=0.2)
t = MSH[0]
while t < 20.6: place("tick", t, -16, at_onset=True); t += 0.09 if 13 < t < 19.4 else 0.2
for b in (14.0, 16.2): place("pop", b, -15, at_onset=True)
place("swell", FINAL + 0.1, -15, length=0.8, fi=0.3, fo=0.05)
place("swish", FINAL + 0.85, -9, at_onset=True); place("ding", FINAL + 0.9, -10, at_onset=True)
# scene 3: the sprint (story time is slowed down around the dive)
CUT2, END = 24.0, 34.4
def real(s): return s if s < 7.6 else (7.6 + (s - 7.6) / 0.4 if s < 8.08 else 8.8 + (s - 8.08))
place("crowd", CUT2, -12, length=END - CUT2, fi=0.1, fo=0.5)
s = 0.1
while s < 7.5:
    place("run", CUT2 + s, -20, at_onset=True, pan=-0.2); place("run", CUT2 + s + 0.11, -23, at_onset=True, pan=0.2); s += 3.14159 / 13
place("heart", CUT2 + 7.25, -8, at_onset=True)                                 # slow motion: just the heart
place("fall", CUT2 + real(7.55) - 0.1, -12, length=1.0, fi=0.05, fo=0.2)          # the dive
place("shutter", CUT2 + real(7.82), -8, at_onset=True); place("hit", CUT2 + real(7.82), -12, at_onset=True)
place("slide", CUT2 + real(7.95), -10, at_onset=True); place("thud", CUT2 + real(7.95), -13, at_onset=True)
place("cheer", CUT2 + real(8.0), -9, length=END - CUT2 - real(8.0), fo=0.6)
place("ding", CUT2 + real(8.4), -14, at_onset=True)                               # 0.01 S
place("pop", CUT2 + real(8.9), -15, at_onset=True)                                # SO CLOSE...
# the end card: silence, then a deep heavy bass under each line
for t0 in (END + 0.35, END + 1.25):
    place("sub", t0, -2, at_onset=True); place("hit", t0, -5, at_onset=True); place("boom", t0, -6, at_onset=True)
place("swell", END + 1.6, -18, length=2.0, fi=0.4, fo=1.2)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
