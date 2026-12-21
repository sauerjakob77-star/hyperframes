"""Voiceover for a Glow Money episode: one Kokoro line per script entry, slightly deepened, joined with pauses.

Run from the episode folder:  python3 ../tools/vo.py
Reads  sound/script.json  [{"id": "...", "say": "...", "gap": 0.3}]
Writes assets/voice/vo.wav and sound/timing.json (line start/end and estimated word times).
"""
import json, os, re, subprocess, wave
import numpy as np

VOICE, SPEED, DEEPEN, LEAD = "am_michael", 1.0, 0.95, 0.25   # DEEPEN < 1 lowers the pitch, tempo unchanged
CLI = ["npx", "--yes", "hyperframes@0.10.4", "tts"]
ROOT = os.getcwd()
SR = 48000


def read(path):
    with wave.open(path, "rb") as w:
        sr, n, ch = w.getframerate(), w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    return (x.reshape(-1, ch).mean(1) if ch > 1 else x), sr


def trim(x, th=0.008):
    i = np.where(np.abs(x) > th)[0]
    return x if len(i) == 0 else x[max(0, i[0] - int(0.015 * SR)): i[-1] + int(0.06 * SR)]


def syl(w):
    return max(1, len(re.findall(r"[aeiouy]+", w.lower())))


lines = json.load(open(os.path.join(ROOT, "sound", "script.json")))
os.makedirs(os.path.join(ROOT, "assets", "voice"), exist_ok=True)
out, t, timing = [np.zeros(int(LEAD * SR), np.float32)], LEAD, []
for ln in lines:
    raw = os.path.join(ROOT, "assets", "voice", ln["id"] + "_raw.wav")
    fin = os.path.join(ROOT, "assets", "voice", ln["id"] + ".wav")
    if not os.path.exists(raw):
        subprocess.run(CLI + [ln["say"], "-v", VOICE, "-s", str(SPEED), "-o", raw], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    f"aresample=48000,asetrate={48000 * DEEPEN:.0f},aresample=48000,atempo={1 / DEEPEN:.5f}", "-ac", "1", "-ar", "48000", fin], check=True)
    x, _ = read(fin)
    x = trim(x)
    words = ln.get("show", ln["say"]).split()
    wts, acc, tot = [], 0, sum(syl(w) for w in ln["say"].split())
    for w in ln["say"].split():
        wts.append(round(t + len(x) / SR * acc / tot, 3)); acc += syl(w)
    timing.append({"id": ln["id"], "start": round(t, 3), "end": round(t + len(x) / SR, 3), "words": [{"w": w, "s": s} for w, s in zip(ln["say"].split(), wts)]})
    out.append(x); t += len(x) / SR
    gap = ln.get("gap", 0.28)
    out.append(np.zeros(int(gap * SR), np.float32)); t += gap
vo = np.concatenate(out)
with wave.open(os.path.join(ROOT, "assets", "voice", "vo.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(vo, -1, 1) * 32767).astype("<i2").tobytes())
json.dump({"duration": round(t, 3), "lines": timing}, open(os.path.join(ROOT, "sound", "timing.json"), "w"), indent=1)
print("vo %.2f s, %d lines" % (t, len(timing)))
