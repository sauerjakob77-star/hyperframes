# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 23.6; N = int(DUR * SR)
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
tOn, tFloods = W("l02", "on"), W("l02", "floods")
tSwitch, tNight = W("l03", "switch"), W("l03", "night")
tTiny, tAt, tExp, tBursts = W("l04", "tiny"), W("l04", "At"), W("l04", "expands"), W("l04", "bursts")
tAbove = W("l04", "above")
burstT = tBursts - 0.06
# hook: the fire flares up on frame 0, then crackles
hit("whoosh", 0.0, -2, fo=0.3)
place("camp", 0.0, 10, fi=0.05, fo=0.4, loop_to=L2 + 0.4)
place("large", 0.3, 4, fi=1.0, fo=0.4, loop_to=L2 - 0.1)
# every head opens: a wall of water, then the building fills
place("hose", tOn - 0.08, -7, fi=0.06, fo=0.35, loop_to=L3 - tOn + 0.1)
place("faucet", tOn + 0.3, -12, fi=0.5, fo=0.35, loop_to=L3 - tOn - 0.2)
hit("sizzle", tOn + 0.6, -8)
place("swell", tFloods - 0.6, -10, fi=0.3, fo=0.8)
# the switch, then night: the fire grows again, nobody there
hit("switch", tSwitch + 0.05, 0)
place("camp", L3, 8, fi=0.4, fo=0.3, loop_to=L4 - L3 + 0.05)
place("large", tNight - 0.3, 6, fi=1.2, fo=0.3, loop_to=L4 - tNight + 0.35)
hit("owl", tNight + 0.35, -16)
# macro: heat, the liquid expands, the glass shivers and bursts, water rushes out
place("airy", L4 - 0.15, -14, fi=0.1, fo=0.8)
place("large", tAt - 0.2, -2, fi=1.0, fo=0.1, loop_to=burstT - tAt + 0.2)
place("swell", tExp - 0.6, -6, fi=0.6, fo=0.1, loop_to=burstT - tExp + 0.6)
for k in range(5):
    hit("tick", tExp + 0.55 + k * 0.17, -20 + 2 * k)
hit("burst", burstT, 0); hit("glass", burstT + 0.01, -3)
hit("splash", burstT + 0.06, -6)
place("hose", burstT + 0.15, -8, fi=0.12, fo=0.3, loop_to=tAbove - burstT - 0.1)
# only the one above the fire: one spray, the fire hisses out
place("hose", tAbove, -11, fi=0.05, fo=0.3, loop_to=L5 - tAbove)
place("large", tAbove, 2, fo=1.2, loop_to=1.4)
hit("sizzle", tAbove + 0.3, -4)
# end shot: the sprinkler keeps spraying under the title
place("hose", L5, -12, fi=0.1, fo=1.0, loop_to=DUR - L5)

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
