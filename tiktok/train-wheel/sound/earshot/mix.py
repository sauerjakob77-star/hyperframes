# Place earshot SFX on the train-wheel timeline and write a 48 kHz stereo SFX track.
import numpy as np, soundfile as sf, sys, os
SR = 48000; DUR = 35.1
D = os.path.dirname(os.path.abspath(__file__)) + "/out/"
out = np.zeros((int(DUR * SR), 2))
def load(n):
    x, sr = sf.read(D + n + ".wav", always_2d=True)
    assert sr == SR, sr
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
# (file, start s, gain dB, cut [a,b] or None, fade in, fade out)
CUES = [
 ("rollA", 0.0, -20, (0.6, 3.85), 0.0, 0.4),
 ("land", 4.92, -12, None, 0, 0.05),
 ("axle", 5.92, -10, None, 0, 0.05),
 ("rollB", 6.6, -16, (1.0, 6.0), 0.6, 0.5),
 ("squeal", 12.05, -7, None, 0.08, 0.15),
 ("squeal2", 12.95, -7, None, 0.05, 0.3),
 ("fall_low", 14.22, -9, None, 0, 0.1),
 ("rim", 15.35, -12, None, 0, 0.05),
 ("rollA", 14.9, -18, (0.5, 5.4), 0.5, 0.4),
 ("grind", 18.4, -3, (1.5, 3.3), 0.1, 0.25),
 ("morph", 21.14, -14, None, 0, 0.05),
 ("rollB", 21.0, -18, (0.3, 5.3), 0.6, 0.6),
 ("rollA", 28.4, -23, (0.0, 4.98), 0.5, 0.3),
 ("rollB", 33.2, -23, (1.0, 2.9), 0.3, 0.6),
]
for n, t0, g, cut, fi, fo in CUES:
    x = load(n)
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    x = x.copy(); L = len(x)
    if fi: k = min(L, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(L, int(fo * SR)); x[L - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(len(out), i + L)
    out[i:j] += x[: j - i] * 10 ** (g / 20)
pk = np.abs(out).max(); print("sfx peak dBFS", round(20 * np.log10(pk), 1))
sf.write(sys.argv[1], out, SR)
