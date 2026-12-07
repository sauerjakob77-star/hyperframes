"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"68": "sixty-eight", "°C,": "degrees"}
SEG = {
    "l01": [(0, 0.06, 2.04)],
    "l02": [(0, 2.23, 3.44), (6, 3.77, 5.29)],
    "l03": [(0, 5.52, 6.55), (4, 6.93, 8.86)],
    "l04": [(0, 9.07, 11.92), (11, 12.49, 15.11), (17, 15.42, 16.51), (20, 16.60, 17.39), (24, 17.46, 19.14)],
    "l05": [(0, 19.36, 19.77), (2, 19.84, 21.39)],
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
