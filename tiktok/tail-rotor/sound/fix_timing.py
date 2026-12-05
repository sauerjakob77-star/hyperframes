"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {}
SEG = {
    "l01": [(0, 0.06, 1.5), (5, 1.64, 2.76)],
    "l02": [(0, 2.95, 4.62), (6, 4.95, 6.01), (10, 6.08, 6.93)],
    "l03": [(0, 7.11, 8.3), (5, 8.77, 9.25), (7, 9.32, 12.3)],
    "l04": [(0, 12.51, 12.99), (2, 13.08, 14.99), (9, 15.37, 18.29)],
    "l05": [(0, 18.52, 18.96), (1, 19.07, 20.5)],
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
