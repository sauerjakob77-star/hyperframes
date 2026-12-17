"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {}
SEG = {
    "l01": [(0, 0.05, 3.10), (10, 3.52, 4.83)],
    "l02": [(0, 5.00, 7.34), (8, 7.66, 9.12)],
    "l03": [(0, 9.30, 10.91), (7, 11.37, 14.17)],
    "l04": [(0, 14.39, 16.88), (9, 17.13, 18.77), (15, 19.30, 21.19), (21, 21.29, 23.03)],
    "l05": [(0, 23.25, 25.31)],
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
