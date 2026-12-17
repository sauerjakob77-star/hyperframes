"""Build the voiceover with Kokoro (via `hyperframes tts`) and derive timings.

Run from the project folder:  python3 sound/make_voice.py
Outputs:
  assets/voice/<id>.wav   one file per line
  assets/voice/vo.wav     all lines joined with a short gap
  sound/timing.json       line starts/ends, word timings, mouth envelope (30 fps)
Word timings are estimated inside each line (proportional to syllable weight),
which is accurate enough for 1–3 word captions.
"""

import json
import os
import re
import subprocess
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = ["node", "/home/user/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs", "tts"]
FPS = 30


def read_wav(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        ch = w.getnchannels()
        data = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float32) / 32768
    if ch > 1:
        data = data.reshape(-1, ch).mean(axis=1)
    return data, sr


def write_wav(path, x, sr):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def trim(x, sr, thresh=0.01):
    idx = np.where(np.abs(x) > thresh)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(0.02 * sr))
    b = min(len(x), idx[-1] + int(0.06 * sr))
    return x[a:b]


def weight(word):
    caps = re.match(r"^([A-Z]{2,})(\S*)", word)
    if caps:  # spelled-out acronym: USB, USB-C, USB4
        rest = re.sub(r"[^A-Za-z0-9]", "", caps.group(2))
        return 1.1 * len(caps.group(1)) + (1.2 if rest else 0)
    w = re.sub(r"[^a-z0-9]", "", word.lower())
    if not w:
        return 0.5
    if w.isdigit() or re.match(r"^\d", w):
        return 1.5 + 0.4 * len(w)
    syl = max(1, len(re.findall(r"[aeiouy]+", w)))
    return syl + 0.15 * len(w)


def main():
    spec = json.load(open(os.path.join(HERE, "script.json")))
    gap = spec["gap"]
    out_dir = os.path.join(ROOT, "assets", "voice")
    os.makedirs(out_dir, exist_ok=True)
    parts, lines, t = [], [], 0.6  # lead-in: the opening crack plays alone
    sr = None
    for ln in spec["lines"]:
        path = os.path.join(out_dir, ln["id"] + ".wav")
        if not os.path.exists(path):
            subprocess.run(CLI + [ln.get("say", ln["text"]), "-v", spec["voice"], "-s", str(spec["speed"]), "-o", path], check=True, cwd=ROOT, capture_output=True)
        x, sr = read_wav(path)
        x = trim(x, sr)
        dur = len(x) / sr
        # words with estimated timing; pause weight after punctuation
        words = ln["text"].split()
        ws = []
        for w in words:
            ws.append(weight(w) + (0.9 if re.search(r"[.?!]$", w) else 0.35 if w.endswith(",") else 0))
        total = sum(ws)
        cur = t
        wt = []
        for w, k in zip(words, ws):
            d = dur * k / total
            wt.append({"w": w, "s": round(cur, 3), "e": round(cur + d, 3)})
            cur += d
        lines.append({"id": ln["id"], "text": ln["text"], "start": round(t, 3), "end": round(t + dur, 3), "words": wt})
        parts.append((t, x))
        t += dur + gap + float(ln.get("pause", 0))  # optional extra silence after a line
    total_len = t + 0.6
    vo = np.zeros(int(total_len * sr), dtype=np.float32)
    for st, x in parts:
        i = int(st * sr)
        vo[i : i + len(x)] += x
    peak = np.max(np.abs(vo))
    vo = vo / peak * 10 ** (-1.5 / 20)
    raw = os.path.join(out_dir, "vo_raw.wav")
    write_wav(raw, vo, sr)
    # gentle compression + loudness normalisation to about -16 LUFS for social
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=9", "-ar", str(sr), "-ac", "1", os.path.join(out_dir, "vo.wav")], check=True)
    # mouth envelope (0..1) at 30 fps for lip flaps
    hop = sr // FPS
    env = []
    for f in range(int(len(vo) / hop)):
        seg = vo[f * hop : (f + 1) * hop]
        env.append(float(np.sqrt(np.mean(seg**2))))
    env = np.array(env)
    env = np.clip(env / (np.percentile(env, 95) + 1e-6), 0, 1)
    json.dump({"duration": round(total_len, 3), "lines": lines, "mouth": [round(v, 2) for v in env]}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
    for ln in lines:
        print(f'{ln["id"]}  {ln["start"]:6.2f} – {ln["end"]:6.2f}  {ln["text"][:60]}')
    print("total", round(total_len, 2))


if __name__ == "__main__":
    main()
