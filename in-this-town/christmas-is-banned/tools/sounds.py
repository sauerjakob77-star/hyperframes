"""Synthesize this short's own sounds: click, sleigh bells, erasing, servo, explosion and a music-box "Silent Night" (Gruber, 1818, public domain)."""
import sys, os, wave, numpy as np
SR = 44100; R = np.random.default_rng(5)
def save(name, x, peak=.7):
    x = np.asarray(x); x = x * peak / (np.abs(x).max() + 1e-9); f = min(len(x) // 4, 900); x[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(sys.argv[1], name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, round(len(x) / SR, 2), 's')
T = lambda d: np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(F, len(x))
# switch click: two short clacks and a warm bell that says "light on"
t = T(.6); x = np.zeros_like(t)
for t0, f, a in [(0, 1900, 1), (.045, 1300, .7)]:
    u = np.maximum(0, t - t0); x += (t >= t0) * a * (band(R.normal(size=len(t)), 900, 6000) * .5 * np.exp(-u * 260) + np.sin(2 * np.pi * f * u) * np.exp(-u * 190))
u = np.maximum(0, t - .05); x += (t >= .05) * .22 * sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u * d) for f, a, d in [(1046, 1, 7), (1568, .6, 9), (2093, .3, 12)]); save('click', x)
# sleigh bells: three shakes
t = T(1.1); x = np.zeros_like(t)
for k, t0 in enumerate([0, .22, .44, .66]):
    u = np.maximum(0, t - t0); g = (t >= t0) * (1 if k % 2 == 0 else .7)
    for f in R.uniform(3000, 8200, 22): d = R.uniform(0, .03); v = np.maximum(0, u - d); x += g * R.uniform(.3, 1) * np.sin(2 * np.pi * f * v) * np.exp(-v * R.uniform(14, 26))
save('sleigh', x, .5)
# erasing: rubbing strokes
t = T(.8); n = band(R.normal(size=len(t)), 350, 2600); save('erase', n * np.abs(np.sin(2 * np.pi * 4.2 * t)) ** .7 * np.exp(-t * 1.2) + .4 * band(R.normal(size=len(t)), 60, 200), .7)
# servo: heavy machine turning
t = T(1.1); f = 70 + 60 * np.sin(np.pi * np.clip(t / 1.0, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; e = np.sin(np.pi * np.clip(t / 1.08, 0, 1)) ** .5
save('servo', e * (np.tanh(2 * np.sin(ph)) * .5 + .3 * np.sin(ph * 6) + .25 * band(R.normal(size=len(t)), 200, 1500)), .6)
# explosion
t = T(2.2); f = 95 * np.exp(-t * 4) + 32; x = 1.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4) + 1.1 * band(R.normal(size=len(t)), 40, 900) * np.exp(-t * 3) * 3 + band(R.normal(size=len(t)), 900, 7000) * np.exp(-t * 9) * 1.5; save('explosion', np.tanh(x * 1.1), .9)
# steam / smoke
t = T(1.3); save('steam', band(R.normal(size=len(t)), 1800, 7500) * np.minimum(1, t / .1) * np.exp(-t * 1.4), .4)
# Silent Night, music box
N = dict(E4=64, G4=67, A4=69, B4=71, C5=72, D5=74, E5=76, F5=77, G5=79)
MEL = [('G4', 1.5), ('A4', .5), ('G4', 1), ('E4', 3), ('G4', 1.5), ('A4', .5), ('G4', 1), ('E4', 3), ('D5', 2), ('D5', 1), ('B4', 3), ('C5', 2), ('C5', 1), ('G4', 3)]
BASS = {0: 48, 3: 48, 6: 48, 9: 48, 12: 43, 15: 43, 18: 48, 21: 48}
def note(m, g): f = 440 * 2 ** ((m + 12 - 69) / 12); u = T(2.4); return g * np.minimum(1, u / .003) * sum(a * np.sin(2 * np.pi * f * r * u) * np.exp(-u * d) for r, a, d in [(1, 1, 2), (2, .35, 3.4), (3.01, .16, 6), (5.4, .07, 14)])
def tune(name, k, beat):
    out = np.zeros(SR * 40); b = 0
    for n, d in MEL[:k]:
        x = note(N[n], .5); i = int(b * beat * SR); out[i:i + len(x)] += x; b += d
    for bb, m in BASS.items():
        if bb < b:
            for j, q in enumerate((0, 7, 12)): y = note(m + q, .13); i = int((bb + j) * beat * SR); out[i:i + len(y)] += y
    out = out[:int((b * beat + 1.2) * SR)]; out[-SR:] *= np.linspace(1, 0, SR); save(name, out, .6)
tune('silent_a', 4, .36); tune('silent_b', 8, .36); tune('silent_c', 14, .30)
