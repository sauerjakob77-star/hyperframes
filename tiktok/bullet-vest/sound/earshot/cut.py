# Remove "Let's build one." (A..B, frame-exact at 30 fps) from the voice+SFX stem and lay the music fresh under the shorter film.
# usage: python3 cut.py <stem vo+sfx wav> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000; A, B = 159 / 30, 194 / 30
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
stem, music_file, music_lufs, out_path = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
x, sr = sf.read(stem, always_2d=True); assert sr == SR
a, b, xf = int(A * SR), int(B * SR), int(0.012 * SR)
head, tail = x[:a].copy(), x[b:].copy()
r = np.linspace(0, 1, xf)[:, None]
y = np.concatenate([head[:-xf], head[-xf:] * (1 - r) + tail[:xf] * r, tail[xf:]])
N = len(y); DUR = N / SR
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", music_file, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
mu = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float); mu = np.pad(mu, ((0, max(0, N - len(mu))), (0, 0)))[:N]
t = np.arange(N) / SR
VEND = json.load(open(os.path.join(ROOT, "sound", "timing.json")))["duration"] - (B - A)
g = np.full(N, -31.5 - music_lufs) + 6 * np.clip((t - VEND) / 0.5, 0, 1)
env = 10 ** (g / 20) * np.clip((DUR - t) / 1.4, 0, 1) * np.clip(t / 0.05, 0, 1)
sf.write(out_path, y + mu * env[:, None], SR, subtype="FLOAT")
print("duration", round(DUR, 3))
