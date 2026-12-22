"""Minimal sneaky pizzicato underscore, synthesized (Karplus-Strong plucks). Deterministic.
usage: pizzicato.py out.wav total_s [quiet_from quiet_to] [stop_at]"""
import sys, numpy as np, soundfile as sf
from scipy.signal import lfilter
SR = 44100
rng = np.random.default_rng(7)
def midi_hz(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(m, dur=0.6, bright=0.5, decay=0.996, amp=1.0):
    f = midi_hz(m); N = int(SR / f); n = int(SR * dur)
    x = np.zeros(n); burst = rng.uniform(-1, 1, N)
    burst = lfilter([bright, 1 - bright], [1], burst)          # darker attack = pizzicato thump
    x[:N] = burst
    a = np.zeros(N + 2); a[0] = 1; a[N] = -0.5 * decay; a[N + 1] = -0.5 * decay
    y = lfilter([1], a, x)
    env = np.exp(-np.arange(n) / (SR * dur * 0.28))            # short, dry pizz decay
    y *= env; y[-200:] *= np.linspace(1, 0, 200)
    return amp * y / (np.abs(y).max() + 1e-9)
total = float(sys.argv[2]); qa, qb = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (1e9, 1e9)
stop = float(sys.argv[5]) if len(sys.argv) > 5 else total
bpm = 116; e = 60 / bpm / 2                                      # eighth note
out = np.zeros(int(SR * (total + 2)))
def put(t, sig, pan=0.0):
    i = int(t * SR); j = min(len(out), i + len(sig)); out[i:j] += sig[: j - i]
# D minor tiptoe. bass roots per bar (8 eighths), melody 16-step patterns
bass = [38, 38, 34, 33, 38, 38, 36, 33]                         # D D Bb A D D C A
mel_a = [62, None, 65, None, 69, 68, 69, None, 62, None, 65, None, 70, 69, 67, None]
mel_b = [74, None, 72, None, 70, None, 69, 67, 65, None, 64, None, 62, None, 61, None]
bar = 8 * e; t = 0.0; k = 0
while t < stop - 0.05:
    quiet = qa <= t < qb
    root = bass[k % len(bass)]
    for s in (0, 4):                                             # bass on beats 1 and 3, octave hop on the off
        tt = t + s * e
        if tt < stop: put(tt, pluck(root, 0.7, 0.3, 0.997, 0.9))
        if tt + 2 * e < stop and not quiet: put(tt + 2 * e, pluck(root + 12, 0.4, 0.4, 0.995, 0.45))
    pat = (mel_a if (k // 2) % 2 == 0 else mel_b)[(k % 2) * 8:(k % 2) * 8 + 8]
    for s, m in enumerate(pat):
        tt = t + s * e
        if m is None or tt >= stop: continue
        if quiet and s % 4: continue                             # sparse, mysterious under "You see"
        put(tt, pluck(m + (0 if not quiet else -12 + 12), 0.35, 0.55, 0.994, 0.55 if quiet else 0.7))
    if k >= 8 and not quiet:                                     # tension: high ticking eighths from bar 9
        for s in range(0, 8, 2):
            tt = t + s * e + e
            if tt < stop: put(tt, pluck(86 if s % 4 else 81, 0.15, 0.7, 0.99, 0.12))
    t += bar; k += 1
# soft room: two short tapped delays
rev = out.copy()
for d, g in ((0.031, 0.35), (0.067, 0.25), (0.113, 0.18), (0.171, 0.1)):
    i = int(d * SR); rev[i:] += g * out[:-i]
i = int(stop * SR); rev[i:i + int(0.25 * SR)] *= np.linspace(1, 0, int(0.25 * SR)); rev[i + int(0.25 * SR):] = 0
rev = rev[: int(SR * total)]
rev = rev / np.abs(rev).max() * 0.8
sf.write(sys.argv[1], np.stack([rev, rev], 1), SR)
