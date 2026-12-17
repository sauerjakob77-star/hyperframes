# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 25.6; N = int(DUR * SR)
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
tStops, tWay, tSteel = W("l02", "stops"), W("l02", "way"), W("l02", "steel")
tFabric, tRips = W("l03", "fabric"), W("l03", "rips")
tWeave, tStack, tThey, tStretch = W("l04", "weave"), W("l04", "stack"), W("l04", "They"), W("l04", "stretch")
tSpread, tStop = W("l04", "spread"), W("l04", "stop")
BY = 1.45
# hook: the shot on frame 0, the casing lands, slow-motion swell, a pass as the dummy appears
hit("shot", 0.02, 0); hit("boom", 0.03, -4)
hit("tink", 0.89, -14)
place("swell", 0.25, -8, fi=0.4, fo=0.8)
place("pass", L2 - 1.0, -10, fo=0.3)
# steel plate: it slams on, the bullet clangs and drops, the dummy sinks, the plate falls off
hit("boom", tSteel + 0.05, -10)
place("pass", tStops - 0.75, -14, fo=0.2)
hit("clang", tStops, -2)
hit("bdrop", tStops + 0.18 + np.sqrt((BY - 0.03) / 4.9), -12)
hit("heavy", tWay - 0.05, -2)
hit("pdrop", L3 + np.sqrt(1.2 / 2.2), -10)
# fabric: it flaps on, the bullet tears through and hits the dummy
place("flag", tFabric - 0.25, -12, fo=0.3)
place("pass", tRips - 0.75, -14, fo=0.2)
hit("tear", tRips, -2); hit("punch", tRips + 0.04, -4)
# weave and stack
place("rustle", tWeave - 0.15, -8)
place("airy", L4 - 0.1, -16, fi=0.2, fo=0.8)
for i in (0, 4, 8, 12, 16, 19):
    hit("bag", tStack - 0.12 + i * 0.038 + 0.2, -10 - (0 if i == 19 else 3))
# cutaway: slow-motion approach, layers tear, the hit spreads, the bullet stops
XT0 = tStretch - 0.05; XDUR = tStop + 0.05 - XT0; XP = 4 * 0.05 + 0.38
tip = lambda t: XP * (1 - (1 - min(1, max(0, (t - XT0) / XDUR))) ** 2)
tearT = []
for i in range(4):
    tt = XT0
    while tip(tt) < i * 0.05 + 0.05: tt += 0.002
    tearT.append(tt)
place("swell", tThey - 0.3, -10, fi=0.2, fo=1.0)
hit("velcro", tearT[0], -8); hit("tear", tearT[2], -9)
place("airy", tSpread - 0.25, -12, fo=0.6)
hit("boom", tStop, -2); hit("heavy", tStop + 0.01, -6)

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
