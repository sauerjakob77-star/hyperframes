# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 22.7; N = int(DUR * SR)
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
tTail, tSpins, tOther = 0.2, W("l02", "spins"), W("l02", "other")
tHeavier, tStill, tBarely = W("l03", "heavier"), W("l03", "still"), W("l03", "barely")
tSide, tPushes, tHolds = W("l04", "side"), W("l04", "pushes"), W("l04", "holds")
t = np.arange(N) / SR
# the rotor: loud while flying, lower and laboured when heavy on the ground
hv = np.where((t >= L3) & (t < L4), 0.55 + 0.25 * prog(t, tBarely - 0.2, 0.5), 1.0)
sfx += loop("heli", -15) * hv[:, None]
sfx += loop("wind", -24)
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
hit("clang", tTail + 0.05, -20); hit("pdown", tTail + 0.1, -20); hit("beep", 1.55, -22); hit("spin", 1.2, -22)
for k in range(5): hit("spin", L2 + 0.25 + k * 0.95, -19 - (2 if k % 2 else 0))
hit("bad", tOther + 0.5, -20)
hit("slam", tHeavier + 0.05, -15)
hit("bad", L4 - 0.15, -20)
hit("pup", tSide, -16)
hit("spin", L4 + 0.2, -21)
hit("good", tHolds + 0.4, -15)
place("swin", L5 - 0.35, -22)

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
