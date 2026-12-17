"""Re-time words inside pause-delimited segments measured in assets/voice/vo.wav.
Run after make_voice.py; SEG lists (line id, first word index, segment start, segment end)."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "timing.json"); T = json.load(open(P))
SAY = {"200": "two hundred", "km/h.": "kilometers an hour"}
SEG = {
    "l01": [(0, 0.05, 2.61), (5, 3.01, 4.74)],
    "l02": [(0, 4.92, 5.95), (4, 6.26, 7.78)],
    "l03": [(0, 7.98, 10.14), (8, 10.54, 11.80)],
    "l04": [(0, 12.0, 12.9), (4, 13.38, 15.34), (11, 15.5, 17.41), (18, 17.82, 19.69)],
    "l05": [(0, 19.88, 21.66)],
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
