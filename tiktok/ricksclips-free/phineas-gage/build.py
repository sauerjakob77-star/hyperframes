"""Writes short.json for "Phineas Gage" (Cavendish, Vermont, 1848) from audio/words.json.
Locations: H x=140 hook, A x=0 the railroad cut (tamping, blast, the rod flies), B x=70 talking, the ox cart, the doctor,
C x=-70 night: no longer Gage, D x=-140 night: carrying the rod.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
words = json.load(open(os.path.join(HERE, "audio/words.json")))["words"]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
W = [norm(w["w"]) for w in words]


def at(phrase, n=1):
    p = [norm(x) for x in phrase.split()]; hits = [i for i in range(len(W)) if W[i:i + len(p)] == p]
    i = hits[n - 1]; return "w:%d" % i, words[i]["t0"]


chars, acts, props = [], [], []


def ch(id_, puppet, pos, face="default", h=1.8, flip=False, idle=True):
    c = {"id": id_, "puppet": "puppets/" + puppet, "pos": pos, "height": h, "face": face}
    if flip: c["flip"] = True
    if not idle: c["idle"] = False
    chars.append(c)


def act(t, who, **kw): acts.append({"t": round(t, 3), "who": who, **kw})


ROD = 1.5         # rod cutout height


def site(x0):
    """Railroad cut: rock ledges behind, a track bed of ties in front."""
    props.append({"type": "wall", "pos": [x0, 0, -11], "size": [60, 3.4, 1.6], "texture": "textures/ochre.jpg", "repeat": [16, 1]})
    for k in range(-12, 13): props.append({"type": "box", "pos": [x0 + k * 1.1, 0.05, -6.2], "size": [0.3, 0.1, 1.8], "texture": "textures/planks.jpg"})


def flyrod(id_, x, z, t0, y0=1.1, over=1.0, hold=0.0):
    ch(id_, "rod", [x, -8, z], h=ROD, idle=False)
    act(t0 - 0.03, id_, to=[x, y0, z], over=0.03); act(t0 + hold, id_, to=[x, 12, z], over=over, ease=0.05)


T = {k: at(*v) for k, v in {
    "hook": ("An iron",), "satup": ("and he sat",), "vt": ("Vermont",), "foreman": ("A railroad",), "packs": ("packs gunpowder",),
    "rod1": ("with a long",), "spark": ("A spark",), "explodes": ("The powder",), "rockets": ("The rod rockets",),
    "top": ("out the top",), "lands": ("and lands",), "minutes": ("Minutes later",), "cart": ("He rides",),
    "doctor": ("and tells",), "business": ("here's business",), "yousee": ("You see",), "survived": ("He survived",),
    "friends": ("but his",), "longer": ("no longer",), "ironrod": ("And the iron",), "kept": ("He kept",), "carried": ("and carried",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: hook - the rod is already flying out of his head; he falls, he gets up
HX = 140
site(HX)
ch("hb", "boulder", [HX + 1.3, 0, -3.6], h=1.1, idle=False)
ch("hgage", "gage", [HX, 0, -3.0], face="shocked")
act(0, "hgage", pose={"armL": 150, "armR": -150}, shake=0.8)
ch("hrod", "rod", [HX + 0.08, 1.2, -2.9], h=ROD, idle=False); act(0.75, "hrod", to=[HX + 0.08, 12, -2.9], over=1.0, ease=0.05)
ch("hblast", "blast", [HX + 1.3, -9, -3.8], h=3.0, idle=False); act(-0.1, "hblast", to=[HX + 1.3, 0, -3.8], over=0.03); act(0, "hblast", shake=0.6); act(0.7, "hblast", to=[HX + 1.3, -9, -3.8], over=0.05)
act(0.95, "hgage", pose={"body": -70, "armL": 40, "armR": -40}, ease=0.25)
act(t("satup"), "hgage", pose={"body": 0, "armL": 0, "armR": 0}, face="confused", ease=0.35)
act(t("satup") + 0.5, "hgage", face="happy", pose={"armR": -90})
for k, (p, dx) in enumerate([("workerA", -1.8), ("workerB", 1.9)]):
    ch("hw%d" % k, p, [HX + dx, 0, -4.4], face="shocked", flip=dx > 0)
    act(0.1, "hw%d" % k, pose={"armL": 150, "armR": -150}, shake=1.0)

# ---------------------------------------------------------------- A: the railroad cut - packing the powder, the blast, the rod flies
AX = 0
site(AX)
ch("b", "boulder", [AX + 0.9, 0, -3.6], h=1.1, idle=False)
ch("gage", "gage", [AX - 0.2, 0, -3.0])
ch("wA", "workerA", [AX - 2.6, 0, -4.8]); ch("wB", "workerB", [AX + 2.8, 0, -4.8], flip=True)
ch("trod", "rod", [AX + 0.9, 0.9, -3.5], h=ROD, idle=False)                   # the tamping iron in the hole
k = 0; tt = t("packs")
while tt < t("spark") - 0.1:
    act(tt, "trod", to=[AX + 0.9, 1.25, -3.5], over=0.14); act(tt + 0.16, "trod", to=[AX + 0.9, 0.95, -3.5], over=0.12); tt += 0.42
act(t("packs"), "gage", pose={"armR": -60}, face="default")
act(t("spark") + 0.05, "gage", face="shocked")
blast = "blast"; ch(blast, "blast", [AX + 0.9, -9, -3.8], h=3.2, idle=False)
act(t("explodes") - 0.03, blast, to=[AX + 0.9, 0, -3.8], over=0.03); act(t("explodes"), blast, shake=1.0); act(t("explodes") + 1.0, blast, to=[AX + 0.9, -9, -3.8], over=0.05)
act(t("explodes") + 0.02, "trod", to=[AX + 0.9, -8, -3.5], over=0.02)
act(t("explodes") + 0.1, "wA", face="shocked", pose={"armL": 150, "armR": -150}); act(t("explodes") + 0.1, "wB", face="shocked", pose={"armL": 150, "armR": -150})
act(t("explodes") + 0.1, "gage", pose={"armL": 140, "armR": -140}, shake=0.6)
flyrod("frod", AX - 0.12, -2.9, t("rockets") + 0.1, y0=1.15, over=1.6, hold=0.9)               # through cheek and out the top
act(t("top"), "gage", face="shocked", pose={"body": -60}, ease=0.3)
ch("lrod", "rodTilt", [AX + 4.4, -8, -4.4], h=1.4, idle=False)
act(t("lands") - 0.05, "lrod", to=[AX + 4.4, 9, -4.4], over=0.03); act(t("lands"), "lrod", to=[AX + 4.4, -0.15, -4.4], over=0.35, ease=0.05)
act(t("lands") + 0.35, "lrod", shake=0.3)

# ---------------------------------------------------------------- B: minutes later he talks, rides the ox cart, greets the doctor
BX = 70
site(BX)
ch("bgage", "gage", [BX - 0.4, 0, -3.0], face="happy")
ch("bwA", "workerA", [BX + 1.2, 0, -3.4], face="shocked", flip=True)
act(t("cart") - 0.05, "bgage", to=[BX - 0.4, -6, -3.0], over=0.02); act(t("cart") - 0.05, "bwA", to=[BX + 1.2, -6, -3.4], over=0.02)
act(t("minutes") + 0.2, "bgage", pose={"armR": -110}); act(t("minutes") + 0.6, "bgage", pose={"armR": -40, "armL": 60})
CART0 = [BX - 6.0, 0, -4.2]; CART1 = [BX + 1.0, 0, -4.2]
ch("cart", "oxcart", CART0, h=2.0, idle=False)
ch("cgage", "gage", [CART0[0] - 1.4, 0.92, -4.3], face="happy")
act(t("cart") - 0.3, "cart", to=CART1, over=1.6); act(t("cart") - 0.3, "cgage", to=[CART1[0] - 1.4, 0.92, -4.3], over=1.6)
act(t("cart") + 0.3, "cgage", pose={"armR": -140})
props.append({"type": "wall", "pos": [BX + 5.0, 0, -7.6], "size": [6, 3.0, 0.4], "texture": "textures/plaster.jpg", "repeat": [2, 1]})
ch("doc", "doctor", [BX + 5.4, 0, -4.4], flip=True)
ch("dgage", "gage", [BX + 4.2, 0, -4.0], face="happy")
act(t("doctor"), "doc", face="shocked", pose={"armL": 140}, shake=0.4)
act(t("business"), "dgage", pose={"armR": -120}, hop=0.12)

# ---------------------------------------------------------------- C: night - part of his brain was gone; no longer Gage
CX = -70
site(CX)
ch("ngage", "gage", [CX, 0, -3.0], face="confused")
act(t("survived"), "ngage", face="nervous")
FR = [("townA", -1.6), ("workerA", 1.4), ("workerB", 2.4)]
for k, (p, dx) in enumerate(FR):
    ch("fr%d" % k, p, [CX + dx, 0, -3.8], face="happy", flip=dx > 0)
    act(t("friends"), "fr%d" % k, face="confused")
    act(t("longer") + 0.05 * k, "fr%d" % k, flip=dx < 0, face="nervous")
    act(t("longer") + 0.3 + 0.05 * k, "fr%d" % k, to=[CX + dx * 3.5, 0, -4.6], walk=True, over=1.4)
act(t("longer") + 0.4, "ngage", face="shouting", pose={"armL": 120})

# ---------------------------------------------------------------- D: night - he carried the rod everywhere
DX = -140
site(DX)
G0, G1 = [DX - 1.9, 0, -3.2], [DX - 0.1, 0, -3.2]
ch("wgage", "gage", G0, face="happy")
ch("wrod", "rod", [G0[0] + 0.42, 0.05, -3.1], h=ROD, idle=False)
act(t("ironrod"), "wgage", pose={"armR": -30})
act(t("kept") + 0.3, "wgage", to=G1, walk=True, over=2.2); act(t("kept") + 0.3, "wrod", to=[G1[0] + 0.42, 0.05, -3.1], over=2.2)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "target": "hgage", "headWidth": 0.21, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 7, "pan": [-10, 8]},
    {"start": S("satup"), "target": "hgage", "headWidth": 0.24, "yaw": -12, "pitch": 4, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("vt"), "anchor": [AX, 1.4, -5.5], "distance": 13, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("packs"), "anchor": [AX + 0.4, 0.9, -3.3], "distance": 5.0, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("spark"), "target": "gage", "headWidth": 0.2, "yaw": 10, "pitch": 4, "zoom": 6, "pan": [-10, 0]},
    {"start": S("explodes"), "anchor": [AX + 0.4, 1.4, -3.6], "distance": 8.0, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 8, "pan": [12, 6]},
    {"start": S("rockets"), "anchor": [AX - 0.1, 1.9, -3.0], "distance": 5.0, "yaw": 8, "pitch": 0, "frameY": 0.0, "zoom": 6, "pan": [0, 12]},
    {"start": S("lands"), "anchor": [AX + 3.4, 1.2, -4.4], "distance": 10, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [-14, 0], "out": "dissolve"},
    {"start": S("minutes"), "target": "bgage", "headWidth": 0.2, "yaw": -10, "pitch": 4, "zoom": 6, "pan": [10, 0]},
    {"start": S("cart"), "anchor": [BX - 2.0, 1.3, -4.2], "distance": 9.5, "yaw": 6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [-16, 0]},
    {"start": S("doctor"), "anchor": [BX + 4.8, 1.4, -4.2], "distance": 6.5, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("yousee"), "target": "ngage", "headWidth": 0.22, "yaw": 10, "pitch": 4, "zoom": 6, "pan": [-10, 0]},
    {"start": S("friends"), "anchor": [CX + 0.4, 1.2, -3.6], "distance": 8.5, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [12, 0], "out": "dissolve"},
    {"start": S("ironrod"), "anchor": [DX - 1.4, 1.2, -3.2], "distance": 5.0, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("kept"), "anchor": [DX - 0.9, 1.2, -3.2], "distance": 7.5, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [-16, 0]},
]


spec = {
    "fps": 30,
    "audio": {"voice": "audio/voice.mp3", "music": "audio/music.mp3", "musicDb": -17},
    "words": "audio/words.json",
    "captions": {"wordsPer": 1},
    "moods": {
        "day": {"sun": {"azimuth": 35, "elevation": 55, "color": "#ffe8c0", "intensity": 2.6},
                "sky": {"top": "#5a92e0", "horizon": "#f4dcae"},
                "fill": {"sky": "#8ea8ff", "ground": "#5b6a4e", "intensity": 1.1}},
        "night": {"sun": {"azimuth": -40, "elevation": 42, "color": "#9fb4ff", "intensity": 1.8},
                  "sky": {"top": "#0f1a58", "horizon": "#4a4fa8"},
                  "fill": {"sky": "#6f80ee", "ground": "#4d4290", "intensity": 1.9}, "exposure": 1.3},
    },
    "lighting": [{"t": 0, "mood": "day"}, {"t": S("yousee"), "mood": "night", "fade": 0.8}],
    "ground": {"texture": "textures/grass.jpg", "repeat": [300, 300], "size": 600},
    "backdrop": {"image": "bg/kentucky.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
