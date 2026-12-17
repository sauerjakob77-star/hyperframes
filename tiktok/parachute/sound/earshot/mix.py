# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 23.9; N = int(DUR * SR)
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
tSheet, tBarely = W("l02", "Hold"), W("l02", "barely")
tFull, tJolt, tRips = W("l03", "full"), W("l03", "jolt"), W("l03", "rips")
tPack, tPilot, tPulls, tSlider, tSlowly = W("l04", "pack"), W("l04", "pilot"), W("l04", "pulls"), W("l04", "slider"), W("l04", "slowly")
tOpen3, tIn0, tIn1 = tFull - 0.05, tSlider - 0.25, tSlowly + 0.7
# free-fall wind roar that follows the speed (as in the picture: 200 km/h, the jolt, the slow canopy)
def prog(t, a, d): return np.clip((t - a) / d, 0, 1)
def eio(x): return np.where(x < 0.5, 4 * x ** 3, 1 - (-2 * x + 2) ** 3 / 2)
t = np.arange(N) / SR
v = np.full(N, 55.6)
m3 = (t >= tOpen3) & (t < L4)
v[m3] = np.where(t[m3] < tRips, 55.6 - 36 * prog(t[m3], tOpen3, 0.25), 19.6 + 36 * eio(prog(t[m3], tRips, 0.9)))
m4 = t >= L4
v[m4] = 55.6 - 50 * eio(prog(t[m4], tIn0 + 0.15, tIn1 - tIn0))
def loop(name, gain):
    x = dec(os.path.join(sfx_dir, name + ".wav")); k = int(np.ceil(N / len(x))); return np.tile(x, (k, 1))[:N] * 10 ** (gain / 20)
roar = (loop("gale", 6) + loop("mount", 9)) * (np.clip((v - 6) / 50, 0, 1) ** 1.5)[:, None]
calm = loop("calm", 4) * (1 - np.clip((v - 6) / 20, 0, 1))[:, None] * (t >= L4)[:, None]
sfx += roar + calm
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
# frame 0: out of the plane - the jet roars past
hit("jet", 0.0, -8, cut=(1.6, 4.2), fi=0.02, fo=1.2)
hit("heavy", 0.02, -2)
# the small sheet flaps
place("flag", tSheet - 0.1, -6, fi=0.1, fo=0.3, loop_to=L3 - tSheet)
# the huge canopy: bang open, the jolt, the tear
place("swell", tOpen3 - 0.5, -10, fi=0.3, fo=0.2, cut=(0, 0.8))
hit("thud", tOpen3 + 0.05, 0); hit("punch", tOpen3 + 0.06, -4)
place("flag", tOpen3 + 0.1, -10, fo=0.3, loop_to=tRips - tOpen3)
hit("tear", tRips, -1); hit("velcro", tRips + 0.12, -6)
# pack it, pilot chute out, pulled out, slider, opening
hit("rustle", tPack, -6); hit("latch", tPack + 0.55, -6)
hit("airy", tPilot - 0.1, -6)
hit("rope", tPulls, -4)
place("flag", tSlider - 0.2, -8, fi=0.2, fo=0.5, loop_to=tIn1 - tSlider + 0.4)
place("swell", tIn0, -10, fi=0.4, fo=0.8)
hit("thud", tIn1 - 0.35, -12)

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
