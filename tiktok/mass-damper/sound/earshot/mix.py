# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 28.5; N = int(DUR * SR)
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
tStiff, tCracks = W("l02", "stiff"), W("l02", "cracks")
tFlex = W("l03", "flexible")
tHang, tSways, tLags, tDampers, tEnergy, tDrops = (W("l04", k) for k in ("hang", "sways", "lags", "dampers", "energy", "drops"))
tThe = W("l04", "sway", 1) - 0.25
def prog(t, a, d): return np.clip((t - a) / d, 0, 1)
def eio(x): return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)
def loop(name, gain):
    x = dec(os.path.join(sfx_dir, name + ".wav")); k = int(np.ceil(N / len(x))); return np.tile(x, (k, 1))[:N] * 10 ** (gain / 20)
t = np.arange(N) / SR
# storm bed: rain + gale, the quake rumble follows the shaking in the picture
Qt = np.where(t < L3, 1.0, np.where(t < L4, 0.7, np.where(t < L5, 0.7 - 0.45 * prog(t, tThe, 2), 0.1)))
calm = 1 - 0.7 * prog(t, L5, 1.5)
sfx += loop("rain", -12) * calm[:, None] + loop("gale", -15) * calm[:, None] + loop("quake", -10) * Qt[:, None]
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
# thunder with the flashes
hit("crack", 0.0, -6, cut=(0, 3.2), fo=1.5)
hit("clap", 3.3, -12, cut=(0, 3.0), fo=1.5)
hit("dist", 8.2, -10, cut=(0, 3.0), fo=1.5)
# l02: stiff - it cracks
hit("rock", tCracks, -6); hit("rock", tCracks + 0.3, -10); hit("pane", tCracks + 0.12, -8); hit("glass", tCracks + 0.45, -12)
hit("floor", tStiff + 0.2, -12)
# steel groaning at each sway peak: louder as it sways further (l03), quieter with the damper (l04)
OM = 2 * np.pi / 1.7
def Eat(tt):
    if tt < L2: return 0.9
    if tt < L3: return 0.0
    if tt < L4: return 0.3 + 1.9 * float(eio(prog(tt, L3 + 0.25, L4 - L3 - 0.25)))
    if tt < L5: return 2.2 * (1 - 0.4 * float(eio(prog(tt, tLags, tDrops + 0.6 - tLags))))
    return 0.3
k = 0
while (k + 0.5) * 0.85 < L5:
    tp = (k + 0.5) * 0.85; k += 1
    if tp < L3 + 0.3: continue
    e = Eat(tp) / 2.2
    if e < 0.2: continue
    place("creak" if k % 2 else "gate", tp - 0.2, -26 + 12 * e, cut=(0, 1.1), fi=0.1, fo=0.4)
# l04: the ball is lowered in, then the dampers work at every swing
place("chain", tHang - 0.05, -8)
hit("hdrop", tHang + 0.75, -8)
place("low", tSways - 0.4, -12, fi=0.3)
k = 0
while (k + 0.5) * 0.85 < tThe + 1.0:
    tp = (k + 0.5) * 0.85; k += 1
    if tp < tDampers - 0.2: continue
    place("airsw", tp - 0.35, -16, cut=(0, 1.0), fi=0.15, fo=0.4)
place("sizzle", tEnergy - 0.2, -16)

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
