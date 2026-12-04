# voice + earshot SFX + Mixkit music -> 48 kHz stereo float wav (gain to -13.3 LUFS and limit when muxing)
# usage: python3 mix.py <sfx dir> <music.mp3> <music LUFS> <out.wav>
import json, os, subprocess, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 27.7; N = int(DUR * SR)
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
# re-entry rush: wind under everything, rocket roar while there is fire on screen (no hit at the start)
place("wind", 0.0, 4, loop_to=DUR, fi=0.1, fo=1.2)
place("roarA", 0.0, -9, cut=(4.0, 9.4), fi=0.15, fo=0.4)                    # hook
place("flare", W("l02", "slams") - 0.15, -10, fo=0.3)                       # the air slams into the tip
place("roarB", W("l02", "slams"), -12, cut=(0.2, 0.2 + (L3 - W("l02", "slams"))), fi=0.2, fo=0.3)
place("sizzle", W("l02", "melts") - 0.05, -9, fo=0.2)
place("sizzle", W("l02", "melts") + 0.45, -13, fo=0.3)
place("morph", W("l03", "blunt") - 0.4, -12)
place("boom", W("l03", "shock") - 0.05, -2, fo=0.1)
place("roarA", W("l03", "shock"), -12, cut=(3.0, 3.0 + (L4 - W("l03", "shock"))), fi=0.3, fo=0.3)
place("roarB", L4, -10, cut=(1.0, 1.0 + (L5 - L4)), fi=0.2, fo=0.4)
place("flare", W("l04", "blasts") - 0.1, -11, fo=0.4)                      # gas blasts the heat away
place("sizzle", W("l04", "gas") - 0.05, -15, fo=0.3)
place("crackle", W("l04", "flakes") - 0.15, 8, cut=(2.0, 2.0 + (L5 + 0.6 - W("l04", "flakes"))), fi=0.15, fo=0.5)
place("roarA", L5, -16, cut=(4.0, 4.0 + (DUR - L5)), fi=0.3, fo=1.4)

# the presenter presses the follow button (no voice): PRESS as in sound/common.py
PRESS = TM["duration"] + 1.15
place("tap", PRESS - 0.01, -6)
place("click", PRESS, -4)

vo = fit(dec(os.path.join(ROOT, "assets", "voice", "vo.wav")))
mu = fit(dec(music_file))
t = np.arange(N) / SR
VEND = TM["duration"]
g = np.full(N, -31.5 - music_lufs) + 6 * np.clip((t - VEND) / 0.5, 0, 1)
env = 10 ** (g / 20) * np.clip((DUR - t) / 1.4, 0, 1) * np.clip(t / 0.05, 0, 1)
sf.write(out_path, vo + sfx + mu * env[:, None], SR, subtype="FLOAT")
print("sfx peak dBFS", round(20 * np.log10(np.abs(sfx).max()), 1))
