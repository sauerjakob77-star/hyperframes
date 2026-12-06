# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 25.4; N = int(DUR * SR)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sfx_dir, music_file, music_lufs, out_path = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
TM = json.load(open(os.path.join(ROOT, "sound", "timing.json")))
L = {l["id"]: l for l in TM["lines"]}
def W(i, pre, n=0):
    ws = [w for w in L[i]["words"] if w["w"].lower().startswith(pre.lower())]
    return ws[n]["s"] if len(ws) > n else L[i]["start"]

def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def fit(x):
    return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]

sfx = np.zeros((N, 2))
def place(name, t0, gain, cut=None, fi=0.0, fo=0.05, loop_to=None):
    x = dec(os.path.join(sfx_dir, name + ".wav"))
    if cut: x = x[int(cut[0] * SR):int(cut[1] * SR)]
    if loop_to:
        k = int(np.ceil(loop_to * SR / len(x))); x = np.tile(x, (k, 1))[: int(loop_to * SR)]
    x = x.copy(); n = len(x)
    if fi: k = min(n, int(fi * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fo: k = min(n, int(fo * SR)); x[n - k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t0 * SR); j = min(N, i + n)
    sfx[i:j] += x[: j - i] * 10 ** (gain / 20)

L2, L3, L4, L5 = (L[k]["start"] for k in ("l02", "l03", "l04", "l05"))
def onset(name):
    x = dec(os.path.join(sfx_dir, name + ".wav")); e = np.abs(x).max(1); return int(np.argmax(e > e.max() * 0.25)) / SR
def hit(name, t, gain, **kw):  # place a sound so that its attack lands on t
    place(name, max(0.0, t - onset(name)), gain, **kw)
def prog(t, a, d): return np.clip((t - a) / d, 0, 1)
def eio(x): return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)
def loop(name, gain):
    x = dec(os.path.join(sfx_dir, name + ".wav")); k = int(np.ceil(N / len(x))); return np.tile(x, (k, 1))[:N] * 10 ** (gain / 20)
tA, tStops, tFaster, tFold = W("l01", "crumple"), W("l02", "stops"), W("l03", "faster"), W("l04", "fold")
tSecond, tHuge, tDrops, tNothing = W("l02", "second"), W("l03", "huge"), W("l04", "drops"), W("l03", "Nothing")
t = np.arange(N) / SR
sfx += loop("room", -20)
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
def approach(t0, th, g):  # the car pass, its loudest point just before the hit
    pk = 2.91; st = max(0.0, pk - (th - t0) - 0.05)
    place("pass", t0, g, cut=(st, pk + 0.02), fi=0.05 if t0 > 0 else 0.0, fo=0.03)
tA = 0.25
place("pass", 0.0, -16, cut=(2.91 - 0.27, 2.93), fo=0.03)
hit("boom", tA, -15); hit("glass", tA + 0.05, -17); hit("debris", tA + 0.5, -22); hit("debris", tA + 1.2, -24)
approach(L2, tStops, -18)
hit("boom", tStops, -14); hit("glass", tStops + 0.05, -17)
hit("bad", tSecond + 0.2, -16)
approach(L3 + 0.6, tFaster, -20)
hit("clang", tFaster, -13); hit("slam", tFaster + 0.02, -14)
hit("bad", tHuge + 0.3, -18)
approach(L4, tFold, -23)
hit("debris", tFold, -17); hit("boom", tFold + 0.05, -25); hit("debris", tFold + 0.7, -21)
hit("good", tDrops + 0.45, -17)
place("swin", L5 - 0.2, -16)

# the presenter presses the follow button (no voice): PRESS as in sound/common.py
PRESS = TM["duration"] - 0.6
place("tap", PRESS - 0.01, -2)
place("click", PRESS, 0)
vo = fit(dec(os.path.join(ROOT, "assets", "voice", "vo.wav")))
mu = fit(dec(music_file))
t = np.arange(N) / SR
VEND = TM["duration"]
g = np.full(N, -31.5 - music_lufs) + 6 * np.clip((t - VEND) / 0.5, 0, 1)
env = 10 ** (g / 20) * np.clip((DUR - t) / 1.4, 0, 1) * np.clip(t / 0.05, 0, 1)
sf.write(out_path, vo + sfx + mu * env[:, None], SR, subtype="FLOAT")
print("sfx peak dBFS", round(20 * np.log10(np.abs(sfx).max()), 1))
