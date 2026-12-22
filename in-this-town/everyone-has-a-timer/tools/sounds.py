"""Synthesize this short's own sounds: ratchet, freeze, rolling digits, van engine, big bell, wind-up music sting."""
import sys, os, wave, numpy as np
SR = 44100; R = np.random.default_rng(7)
def save(name, x, peak=.7):
    x = np.asarray(x); x = x * peak / (np.abs(x).max() + 1e-9); f = min(len(x) // 4, 900); x[-f:] *= np.linspace(1, 0, f)
    os.makedirs(sys.argv[1], exist_ok=True)
    with wave.open(os.path.join(sys.argv[1], name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, round(len(x) / SR, 2), 's')
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
def clack(t, t0, f, a, d=170):
    u = np.maximum(0, t - t0); return (t >= t0) * a * (np.sin(2 * np.pi * f * u) * np.exp(-u * d) + .5 * np.sin(2 * np.pi * f * 2.7 * u) * np.exp(-u * d * 1.6))
t = T(.42); x = .35 * band(R.normal(size=len(t)), 1200, 5000) * np.exp(-t * 14)
for k in range(5): x += clack(t, .015 + k * .045, 900 + 60 * k, 1 if k == 4 else .6)
save('ratchet', x)
t = T(.9); x = np.zeros_like(t)
for k in range(26): x += clack(t, R.uniform(0, .28) ** 1.3, R.uniform(2200, 6500), R.uniform(.2, .8), R.uniform(18, 60))
save('freeze', x + .8 * band(R.normal(size=len(t)), 2500, 8000) * np.exp(-t * 9), .55)
t = T(1.0); x = np.zeros_like(t)
for k in range(24): x += clack(t, k * .04, 1500 + 350 * (k % 3), .7, 240)
save('roll', x, .5)
t = T(1.6); e = np.minimum(1, t / .3) * np.minimum(1, (1.6 - t) / .6); ph = 2 * np.pi * np.cumsum(52 + 14 * t) / SR
save('engine', e * (np.tanh(3 * np.sin(ph)) * .6 + .4 * np.sin(ph * 2.01) + .35 * band(R.normal(size=len(t)), 90, 900)), .5)
t = T(2.4); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in [(147, 1, 1.3), (294, .7, 1.7), (352, .5, 2), (441, .4, 2.4), (590, .3, 3), (880, .15, 5)]); save('bell', x + .3 * band(R.normal(size=len(t)), 300, 3000) * np.exp(-t * 60), .8)
