"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {}
SEG = {
    "l01": [(0, 0.06, 1.93)],
    "l02": [(0, 2.14, 3.0), (3, 3.32, 5.13), (9, 5.62, 7.94)],
    "l03": [(0, 8.16, 9.47), (5, 9.92, 13.29)],
    "l04": [(0, 13.5, 15.09), (7, 15.44, 17.27), (13, 17.62, 19.77)],
    "l05": [(0, 19.97, 21.73)],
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
