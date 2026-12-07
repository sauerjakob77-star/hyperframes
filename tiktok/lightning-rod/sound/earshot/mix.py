# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 27.6; N = int(DUR * SR)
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
tBlasts, tRoof, tWood, tFire = W("l02", "blasts"), W("l02", "roof"), W("l02", "wood"), W("l02", "fire")
tRod, tJumps = W("l03", "rod"), W("l03", "jumps")
tRun, tGround, tCurrent, tAround, tEarth = W("l04", "run"), W("l04", "ground"), W("l04", "current"), W("l04", "around"), W("l04", "earth")
def strike(t, g=0):  # crack on the flash, then the thunder rolls
    hit("whip", t + 0.01, g - 2); hit("thunder", t + 0.02, g - 1, cut=(0, 2.4), fo=1.2)
# rain under everything
place("rain", 0.0, 0, fi=0.02, fo=1.0, loop_to=DUR)
# hook: a strike on frame 0, then a far one
strike(0.0, 0)
hit("roll", 2.8, -12, cut=(0, 3.0), fo=1.0)
# no protection: the roof blasts open and burns
strike(tBlasts - 0.06, -1); hit("near", tBlasts, -2)
for k, dt in enumerate((0.55, 0.72, 0.9)):
    hit("debris", tBlasts + dt, -16 - 2 * k)
hit("whoosh", tRoof - 0.1, -6)
place("camp", tBlasts + 0.1, 8, fi=0.3, fo=0.3, loop_to=L3 - tBlasts - 0.1)
place("large", tWood - 0.4, 3, fi=0.6, fo=0.3, loop_to=L3 - tWood + 0.4)
# the rod drops onto the roof; the bolt hits it and jumps into the house
place("airy", tRod - 0.45, -14, fo=0.2)
hit("clang", tRod, -8)
strike(tJumps - 0.12, -1)
hit("zap", tJumps, -4); hit("glass", tJumps + 0.04, -6)
# the copper cable runs down to the ground rod
place("swell", tRun - 0.2, -14, fi=0.3, fo=0.6)
hit("drop", tGround + 0.25, -8)
# the current runs around the house into the earth
strike(tCurrent - 0.05, -1)
place("buzz", tCurrent, -18, fi=0.05, fo=0.4, loop_to=tEarth + 0.6 - tCurrent)
hit("zap", tEarth - 0.1, -8)
hit("roll", tEarth + 0.1, -13, cut=(0, 2.5), fo=1.0)
# end: one more strike into the rod
strike(L5 + 0.55, -3)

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
