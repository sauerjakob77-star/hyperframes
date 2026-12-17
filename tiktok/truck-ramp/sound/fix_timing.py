"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {}
SEG = {
    "l01": [(0, 0.06, 2.35)],
    "l02": [(0, 2.57, 5.07), (10, 5.48, 7.3)],
    "l03": [(0, 7.48, 8.66), (6, 9.07, 11.61), (14, 11.92, 13.56)],
    "l04": [(0, 13.79, 14.26), (2, 14.36, 17.55), (12, 18.06, 21.0)],
    "l05": [(0, 21.23, 21.64), (1, 21.71, 23.23)],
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
