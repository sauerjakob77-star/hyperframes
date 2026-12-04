"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"7,800": "seven thousand eight hundred"}
SEG = {
    "l01": [(0, 0.05, 1.60), (5, 1.99, 2.66), (7, 3.01, 5.66)],
    "l02": [(0, 5.88, 7.32), (5, 7.59, 8.90)],
    "l03": [(0, 9.12, 10.02), (4, 10.35, 12.21)],
    "l04": [(0, 12.43, 14.03), (6, 14.5, 15.37), (9, 15.67, 17.61), (15, 17.99, 19.43), (19, 19.73, 21.79)],
    "l05": [(0, 22.02, 24.0)],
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
