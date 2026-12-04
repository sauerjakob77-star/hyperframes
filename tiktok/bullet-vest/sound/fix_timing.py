"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"1,300": "thirteen hundred", "km/h.": "kilometers an hour"}
SEG = {
    "l01": [(0, 0.05, 3.12), (6, 3.54, 4.66)],
    "l02": [(0, 4.86, 5.85), (4, 6.21, 8.32)],
    "l03": [(0, 8.53, 9.65), (4, 10.11, 12.28)],
    "l04": [(0, 12.46, 15.68), (8, 15.76, 16.61), (12, 16.93, 18.15), (17, 18.45, 19.21), (20, 19.50, 20.97)],
    "l05": [(0, 21.16, 21.57), (1, 21.65, 23.39)],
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
