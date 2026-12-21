"""Mix a Glow Money episode: voice + dark trap bed (ducked under the voice) + sound effects.

Run in the episode folder:  python3 ../tools/mix.py SFX_DIR
Reads sound/timing.json, sound/sfx.json, assets/voice/vo.wav; writes assets/sfx/bed.wav and assets/sfx/mix.wav.
sfx.json: [["name", "W:l02:doubles", gain_db, offset_s], ...]  times: number, "S:id", "E:id" or "W:id:wordprefix".
"""
import json, os, subprocess, sys, wave
import numpy as np
SR = 48000
EP = os.getcwd(); HERE = os.path.dirname(os.path.abspath(__file__)); SFX = sys.argv[1]
TIM = json.load(open(os.path.join(EP, "sound", "timing.json")))
DUR = float(np.ceil(TIM["duration"] * 10) / 10)
LN = {l["id"]: l for l in TIM["lines"]}

def rd(p):
    with wave.open(p, "rb") as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2: x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    else: x = np.frombuffer(raw, "<f4").astype(np.float32)
    x = x.reshape(-1, ch)
    if ch == 1: x = np.repeat(x, 2, 1)
    if sr != SR:
        idx = np.arange(0, len(x), sr / SR); x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    return x

def when(s):
    if isinstance(s, (int, float)): return float(s)
    k = s.split(":")
    if k[0] == "S": return LN[k[1]]["start"]
    if k[0] == "E": return LN[k[1]]["end"]
    ws = [w for w in LN[k[1]]["words"] if "".join(c for c in w["w"].lower() if c.isalnum()).startswith(k[2].lower())]
    return ws[int(k[3]) if len(k) > 3 else 0]["s"] if ws else LN[k[1]]["start"]

N = int(DUR * SR)
vo = np.zeros((N, 2)); v = rd(os.path.join(EP, "assets", "voice", "vo.wav"))[:N]; vo[: len(v)] = v
# voice: gentle compression feel via normalising to a fixed RMS while talking
act = np.abs(vo[:, 0]) > 0.01
vo *= 0.16 / max(1e-6, np.sqrt(np.mean(vo[act, 0] ** 2)))
bedp = os.path.join(EP, "assets", "sfx", "bed.wav")
subprocess.run([sys.executable, os.path.join(HERE, "beat.py"), str(DUR), bedp], check=True, capture_output=True)
bed = rd(bedp)[:N]; bed = np.pad(bed, ((0, N - len(bed)), (0, 0)))
# sidechain: the bed dips under the voice
e = np.abs(vo[:, 0]); k = int(0.12 * SR); e = np.convolve(e, np.ones(k) / k, "same")
duck = 1 - 0.42 * np.clip(e / 0.05, 0, 1)
bed *= (10 ** (-14 / 20)) / max(1e-6, np.sqrt(np.mean(bed[:, 0] ** 2))) * 0.16 * duck[:, None]
fx = np.zeros((N, 2))
for name, t, gdb, *rest in json.load(open(os.path.join(EP, "sound", "sfx.json"))):
    x = rd(os.path.join(SFX, name + ".wav")); t0 = when(t) + (rest[0] if rest else 0); i = int(max(0, t0) * SR)
    if i >= N: continue
    x = x[: N - i] * 10 ** ((gdb - 4) / 20) * 0.16 / max(1e-6, np.sqrt(np.mean(x[:, 0] ** 2)) * 3)
    fx[i: i + len(x)] += x
mix = vo + bed + fx
mix /= max(1.0, np.abs(mix).max() / 0.95)
out = os.path.join(EP, "assets", "sfx", "mix.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("mix", out, DUR)
