# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 25.2; N = int(DUR * SR)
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
tEvery, tWhirl, tDrags, tBurns = (W("l02", k) for k in ("every", "whirl", "drags", "burns"))
tLonger, tWeaker, tBut, tGate = (W("l03", k) for k in ("longer", "weaker", "but", "gate"))
tUp, tShrinks, tFive = W("l04", "up"), W("l04", "shrinks"), W("l04", "five")
t = np.arange(N) / SR
apr = prog(t, tBut - 0.05, 0.1) * (1 - prog(t, L4 - 0.1, 0.15))
sky = 1 - apr
Vx = np.where(t < L2, 0.6, np.where(t < L3, 0.6 + 0.6 * eio(prog(t, tEvery, 1.6)), np.where(t < L4, 1.2 - 0.5 * eio(prog(t, tWeaker - 0.1, 0.8)), 1.2 - 0.85 * eio(prog(t, tShrinks - 0.15, 0.9)))))
sfx += loop("wind", -9) * (sky * 10 ** ((Vx - 0.6) * 8 / 20))[:, None]
sfx += loop("hum", -9) * sky[:, None]
sfx += loop("beeper", -20) * apr[:, None]
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
place("jet", 0.0, -12, cut=(1.2, 4.2), fo=1.2)
hit("spin", tWhirl - 0.2, -14)
place("deep", tDrags - 0.2, -14)
hit("pulse", tBurns + 0.15, -18)
hit("sword", tLonger - 0.2, -16)
place("swoosh", tBut - 0.35, -18)
hit("bad", tGate + 0.25, -14)
place("long", L4 - 0.6, -18)
hit("latch", tUp, -8)
hit("suck", tShrinks - 0.05, -12)
hit("good", tFive - 0.05, -14)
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
