"""Dark trap bed for Glow Money episodes (code-made, deterministic).

python3 beat.py DURATION out.wav [seed]
75 bpm, C minor (Cm | Ab | Fm | G), gliding 808, kick, clap on 3, 1/8 hats with 1/16 rolls,
a low dark pad and a sparse glassy bell. Ends on a held Cm with a bell hit and a fade.
"""
import sys, wave
import numpy as np

DUR = float(sys.argv[1]); OUT = sys.argv[2]; SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
SR, BPM = 48000, 75.0
B = 60 / BPM; BAR = 4 * B
rng = np.random.default_rng(SEED)
N = int((DUR + 0.5) * SR)
L = np.zeros(N); R = np.zeros(N)

def add(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * g
    L[i:i + len(s)] += s * np.cos((pan + 1) * np.pi / 4) * 1.414
    R[i:i + len(s)] += s * np.sin((pan + 1) * np.pi / 4) * 1.414

def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)

midi = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [[48, 51, 55], [44, 48, 51], [41, 44, 48], [43, 47, 50]]     # Cm Ab Fm G
ROOT = [36, 32, 29, 31]

def e808(f0, length, glide_to=None):
    n = int(length * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.8 * np.exp(-t / 0.025))
    if glide_to: f = f * (glide_to / f0) ** np.clip((t - length * 0.6) / (length * 0.25), 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph); x = np.tanh(2.2 * x) * 0.8
    return x * env(n, 0.003, length * 0.55) * np.minimum(1, (length - t) / 0.03)

def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 52 + 110 * np.exp(-t / 0.03); x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return np.tanh(3 * x) * np.exp(-t / 0.12) * 0.9

def clap():
    n = int(0.3 * SR); x = rng.standard_normal(n)
    x = np.convolve(x, np.ones(6) / 6, "same") - np.convolve(x, np.ones(60) / 60, "same")   # band-ish
    t = np.arange(n) / SR; e = np.zeros(n)
    for o in (0, 0.011, 0.022): e += (t >= o) * np.exp(-np.maximum(t - o, 0) / (0.012 if o < 0.02 else 0.11))
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.04) * 0.4
    return (x * e * 0.55 + body) * 0.8

def hat(open_=False):
    n = int((0.25 if open_ else 0.06) * SR); x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(4) / 4, "same")      # high-pass
    return x * env(n, 0.001, 0.09 if open_ else 0.014) * 0.22

def pad(notes, length):
    n = int(length * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in notes:
        for d in (-0.08, 0.08):
            f = midi(m - 12 + d * 0 ) * (1 + d / 100)
            x += 2 * ((t * f) % 1) - 1
    k = np.exp(-2 * np.pi * 700 / SR)                     # one-pole low-pass, dark
    y = np.zeros(n); acc = 0.0
    for i in range(0, n):
        acc = (1 - k) * x[i] + k * acc; y[i] = acc
    a = np.minimum(1, t / 0.6) * np.minimum(1, (length - t) / 0.4)
    return y * a * 0.085

def bell(m, length=2.0):
    n = int(length * SR); t = np.arange(n) / SR; f = midi(m)
    x = np.sin(2 * np.pi * f * t + 0.55 * np.exp(-t / 0.25) * np.sin(2 * np.pi * f * 2.0 * t)) + 0.25 * np.sin(2 * np.pi * f * 0.5 * t)
    x = x * env(n, 0.008, 0.9) * 0.11
    y = x.copy(); dl = int(B * 0.75 * SR)                 # dotted-8th echoes for space
    for k in range(1, 4):
        if dl * k < n: y[dl * k:] += x[: n - dl * k] * (0.42 ** k)
    return y

bars = int(np.ceil(DUR / BAR))
end_bar = max(1, int((DUR - 1.2) // BAR))
for b in range(bars):
    t0 = b * BAR; c = b % 4
    last = b >= end_bar
    add(pad(CH[c] if not last else CH[0], BAR + 0.4), t0, 1.0)
    if last:
        add(e808(midi(ROOT[0]), 2.6), t0, 0.9); add(bell(72, 3.0), t0, 1.0, 0.2); add(bell(79, 3.0), t0 + 0.02, 0.6, -0.2)
        break
    # 808 + kick pattern (in beats)
    pat = [(0, 1.5), (1.5, 1.0), (2.75, 0.75), (3.5, 0.5)] if b % 2 == 0 else [(0, 2.0), (2.5, 0.75), (3.25, 0.75)]
    nxt = ROOT[(c + 1) % 4]
    for i, (bt, ln) in enumerate(pat):
        glide = midi(nxt) if (i == len(pat) - 1 and b % 2 == 1) else None
        add(e808(midi(ROOT[c]), ln * B * 0.95, glide), t0 + bt * B, 0.85)
        add(kick(), t0 + bt * B, 0.6)
    add(clap(), t0 + 2 * B, 0.55)
    if b % 2 == 1: add(clap(), t0 + 3.75 * B, 0.18, 0.1)
    # hats: 1/8, with 1/16 rolls on beat 4 every other bar and a triplet roll every 4th
    for k8 in range(8):
        tt = t0 + k8 * B / 2
        add(hat(open_=(k8 == 7 and b % 4 == 3)), tt, 0.9 if k8 % 2 == 0 else 0.6, 0.25)
        if b % 2 == 1 and k8 >= 6:
            add(hat(), tt + B / 4, 0.45, 0.25)
        if b % 4 == 2 and k8 == 5:
            for r in range(1, 3): add(hat(), tt + r * B / 6, 0.4, 0.25)
    # sparse bell motif
    mot = {0: [(0.0, 75), (1.5, 74), (3.0, 72)], 2: [(0.0, 72), (1.0, 68), (2.5, 67)]}
    for bt, m in mot.get(b % 4, []):
        add(bell(m), t0 + bt * B, 1.0, 0.3 if m > 70 else -0.3)

mix = np.stack([L, R], 1)[: int(DUR * SR)]
fade = np.minimum(1, (DUR - np.arange(len(mix)) / SR) / 0.8)[:, None]
mix = mix * np.clip(fade, 0, 1)
mix = np.tanh(mix * 1.1) / 1.1
mix /= max(1e-6, np.abs(mix).max()) / 0.89
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("beat", OUT, round(DUR, 2))
