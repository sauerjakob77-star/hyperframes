"""Dark Stickman 35 "Rent vs Own", 24 s.
Two homes side by side: RENTS and OWNS (gold). Every pay day both take a coin from the screen. The renter drops his
into a basket that the LANDLORD (grey, top hat) pulls up onto his growing coin tower; the owner drops his into the
BANK slot and one more pane of his house lights up (YOURS: n%). A storm: both roofs leak; the owner pays his own fix,
the landlord patches the rental and raises the rent (+10%). The rental is SOLD; the renter moves into a smaller place
with his boxes ("NOT AGAIN..."). Year 25: the owner's roof turns gold (PAID OFF) and he sits down; the renter is still
paying. "ONE PAYS RENT. / ONE PAYS HIMSELF." -> "RENT PAYS FOR SOMEONE'S HOUSE. / A MORTGAGE PAYS FOR YOURS."
"""
# SFX mix (mixlib inlined)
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
PAY = [1.0, 2.6, 4.2, 5.8, 10.6, 12.2, 16.6, 18.0, 19.4, 21.2, 22.6]
PAIDOFF = 20.2
place("room", 0.0, -12, fo=0.5, length=24)
for p in PAY:
    place("coin", p - 0.6, -26, at_onset=True, pan=-0.2)                       # salary pops out of the screen
    place("coin", p + 0.35, -15, at_onset=True, pan=-0.45)                     # into the landlord's basket
    place("creak", p + 0.4, -22, length=0.8, fi=0.05, fo=0.2, pan=-0.6)        # basket goes up
    place("coins", p + 1.15, -21, at_onset=True, pan=-0.75)                    # onto his tower
    if p < PAIDOFF:
        place("coin", p + 0.35, -14, at_onset=True, pan=0.15)                  # into the bank
        place("ding", p + 0.4, -30, at_onset=True, pan=0.35)                   # one more pane is his
place("rain", 6.4, -16, length=4.2, fi=0.8, fo=0.9)
place("thunder", 6.75, -10, at_onset=True); place("thunder", 9.0, -14, at_onset=True)
place("coin", 8.05, -15, at_onset=True, pan=0.3); place("hammer", 8.45, -15, length=0.9, fo=0.15, at_onset=True, pan=0.3)
place("hammer", 9.45, -17, length=0.9, fo=0.15, at_onset=True, pan=-0.3)
for t in (2.9, 7.4, 8.6, 13.5, 17.0): place("pop", t, -15, at_onset=True)
place("thud", 10.45, -12, at_onset=True, pan=-0.4)                               # RENT +10%
place("stamp", 13.2, -10, at_onset=True, pan=-0.3)                              # SOLD
place("land", 13.8, -15, at_onset=True, pan=-0.2); place("land", 14.0, -16, at_onset=True, pan=-0.2)
place("swipe", 14.3, -15, at_onset=True, pan=-0.3)                              # into a smaller place
place("swell", 19.4, -14, length=1.0, fi=0.3, fo=0.2); place("ding", 20.2, -9, at_onset=True)   # PAID OFF
place("thud", 20.75, -15, at_onset=True, pan=0.3)                               # he sits down
place("thud", 20.55, -11, at_onset=True); place("thud", 21.1, -9, at_onset=True)
sf.write(out, mix, SR, subtype="FLOAT")
print("peak", round(20 * np.log10(np.abs(mix).max()), 1))
