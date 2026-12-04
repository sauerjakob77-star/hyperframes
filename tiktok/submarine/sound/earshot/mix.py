# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 26.2; N = int(DUR * SR)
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
tSinks, tStone = W("l02", "sinks"), W("l02", "stone")
tCant = W("l03", "can't")
tTanks, tOpen, tWater, tDives, tBlow, tComp, tPushed, tRises = (W("l04", k) for k in ("tanks", "Open", "water", "dives", "Blow", "compressed", "pushed", "rises"))
def prog(t, a, d): return np.clip((t - a) / d, 0, 1)
tImp = L3
for tt in np.arange(L2, L3, 0.005):
    if -0.6 - 0.8 * (tt - L2) - 8 * max(0, tt - (tSinks - 0.5)) ** 2 <= -19.05: tImp = tt; break
def loop(name, gain):
    x = dec(os.path.join(sfx_dir, name + ".wav")); k = int(np.ceil(N / len(x))); return np.tile(x, (k, 1))[:N] * 10 ** (gain / 20)
t = np.arange(N) / SR
# under water everywhere, quieter while the sub sits at the surface (l03, start of l04) where the waves come in
atSurf = ((t >= L3) & (t < tDives)).astype(float)
K = int(0.3 * SR); cs = np.concatenate([[0], np.cumsum(atSurf)]); ix = np.arange(N); sm = (cs[np.clip(ix + K // 2, 0, N)] - cs[np.clip(ix - K // 2, 0, N)]) / K
sfx += loop("under", -6) * (1 - 0.6 * sm)[:, None] + loop("waves", -14) * sm[:, None]
sfx[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
# frame 0: the giant dives, bubbling
hit("heavy", 0.0, -6); place("low", 0.0, -8, fo=0.6)
for k, tb in enumerate([0.05, 0.9, 1.7, 2.6, 3.4, 4.3, 5.1]): place("bub", tb, -8 - (k % 2) * 3)
place("straw", 0.1, -14, fi=0.2, fo=0.6)
# l02: solid steel - sinks like a stone, hits the seabed
place("low", tSinks - 0.6, -6, fi=0.2)
place("straw", L2 + 0.4, -16, fi=0.3, fo=0.4)
hit("boom", tImp, -2); hit("hdrop", tImp, -6); hit("gate", tImp + 0.02, -16, cut=(0, 1.2), fo=0.6)
# l03: hollow - dropped in, floats, bobs back up
hit("plunge", L3, -10); hit("plop", L3 + 0.1, -8)
place("bub", L3 + 0.2, -10)
place("low", tCant - 0.2, -12, cut=(0, 1.2), fi=0.1, fo=0.4)
hit("plop", tCant + 0.55, -12)
# l04: tanks appear, vents open (air hisses out), water rushes in, it dives
hit("metal", tTanks, -16)
hit("latch", tOpen, -4); hit("latch", tOpen + 0.08, -8)
place("airsw", tOpen + 0.05, -9, fo=0.4)
place("spray", tOpen + 0.1, -14, fo=0.3)
place("river", tWater - 0.35, -13, cut=(0, 2.2), fi=0.15, fo=0.5)
place("gurgle", tWater - 0.2, -12, cut=(0.5, 2.6), fi=0.1, fo=0.5)
hit("latch", tDives + 0.3, -8)
place("low", tDives - 0.25, -11, fi=0.2)
place("bub", tDives + 0.2, -12)
# compressed air blown in: hiss, bubbles in the tanks, water pushed out, it rises
place("airsw", tBlow, -9, fo=0.6)
place("spray", tComp, -16, loop_to=1.4, fi=0.05, fo=0.4)
place("straw", tComp + 0.1, -14, fi=0.1, fo=0.4, loop_to=2.0)
place("hose", tComp + 0.25, -16, cut=(0, 2.2), fi=0.2, fo=0.5)
place("low", tRises - 1.4, -13, fi=0.4)
for k, tb in enumerate([tPushed - 0.2, tRises - 0.3, L5 + 0.3, L5 + 1.5]): place("bub", tb, -12 - (k % 2) * 3)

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
