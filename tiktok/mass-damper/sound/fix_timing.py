"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"660-ton": "six hundred sixty ton", "40": "forty"}
SEG = {
    "l01": [(0, 0.05, 2.06), (7, 2.46, 4.72)],
    "l02": [(0, 4.91, 6.05), (4, 6.28, 7.53)],
    "l03": [(0, 7.72, 8.74), (4, 9.09, 10.84)],
    "l04": [(0, 11.04, 14.37), (9, 14.77, 16.33), (13, 16.46, 18.96), (21, 19.12, 21.06), (27, 21.59, 23.83)],
    "l05": [(0, 24.01, 26.24)],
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
