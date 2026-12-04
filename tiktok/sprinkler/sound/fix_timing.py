"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"68": "sixty-eight", "°C,": "degrees"}
SEG = {
    "l01": [(0, 0.05, 1.87), (6, 2.21, 4.01)],
    "l02": [(0, 4.19, 5.39), (6, 5.73, 7.25)],
    "l03": [(0, 7.48, 8.51), (4, 8.89, 10.82)],
    "l04": [(0, 11.03, 13.88), (11, 14.45, 17.07), (17, 17.38, 18.47), (20, 18.56, 19.35), (24, 19.42, 21.10)],
    "l05": [(0, 21.32, 21.73), (2, 21.80, 23.35)],
}
def wt(w):
    s = SAY.get(w, w); return len(re.sub(r"[^a-z0-9]", "", s.lower())) + 1.5
for l in T["lines"]:
    ws = l["words"]; segs = SEG[l["id"]]
    for k, (i0, a, b) in enumerate(segs):
        i1 = segs[k + 1][0] if k + 1 < len(segs) else len(ws)
        tot = sum(wt(w["w"]) for w in ws[i0:i1]); t = a
        for w in ws[i0:i1]:
            d = (b - a) * wt(w["w"]) / tot; w["s"] = round(t, 3); w["e"] = round(t + d, 3); t += d
    l["start"] = ws[0]["s"]; l["end"] = ws[-1]["e"]
json.dump(T, open(P, "w"), indent=1)
for l in T["lines"]: print(l["id"], " ".join(f"{w['w']}@{w['s']:.2f}" for w in l["words"]))
