"""Writes short.json for "The Hanoi Rat Bounty" (1902) from audio/words.json.
Locations (one world, 60+ units apart):
  H  x=140   hook: a Hanoi street, rats pour across it
  A  x=0     the brand-new sewers: rats stream out of the outlet
  B  x=70    the bounty office: desk, coins, baskets of tails (day, later night)
  C  x=-70   night street: tailless rats; a hunter cuts a tail and lets the rat go
  D  x=-140  outside the city: a rat pen
  E  x=210   one year later: the plague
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


RAT_H = 0.85


def rat(id_, pos, tail=True, flip=False):
    ch(id_, "rat" if tail else "ratnt", pos, h=RAT_H, flip=flip, idle=False)


def scurry(id_, t0, to, over, hop=0.07):
    """A rat run: slide plus a quick gallop of small hops."""
    act(t0, id_, to=to, over=over)
    k = 0
    while k * 0.2 < over - 0.1:
        act(t0 + k * 0.2, id_, hop=hop); k += 1


def street(x0, palms=True, front=True):
    """A colonial Hanoi street running away from the camera (-z): yellow plaster, tiled roofs."""
    for side in (-1, 1):
        for i, z in enumerate((-3.5, -10, -16.5)):
            if i == 0 and not front:
                continue
            props.append({"type": "house", "pos": [x0 + side * 6.2, 0, z], "size": [4.4, 4.4 + 0.7 * ((i + (side > 0)) % 2), 6.0],
                          "wall": "textures/ochre.jpg" if (i + side) % 2 else "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"})
    if palms:
        props.extend([{"type": "model", "file": "models/palm.glb", "pos": [x0 - 3.6, 0, -6.8], "height": 6.2},
                      {"type": "model", "file": "models/palm.glb", "pos": [x0 + 3.7, 0, -13.2], "height": 5.6, "rotY": 70}])
    props.extend([{"type": "barrel", "pos": [x0 - 3.4, 0, -1.2]}, {"type": "crate", "pos": [x0 + 3.3, 0, -7.2], "size": 0.8, "texture": "textures/planks.jpg"},
                  {"type": "post", "pos": [x0 + 3.6, 0, 0.8], "h": 2.6}])


T = {k: at(*v) for k, v in {
    "hook": ("In",), "got": ("And got more rats",), "french": ("French",), "full": ("and they were full",), "afraid": ("Afraid",),
    "paid": ("paid hunters",), "cent": ("One cent",), "proof": ("The proof",), "bring": ("Just bring",), "thousands": ("Thousands",),
    "yousee": ("You see",), "spotted": ("spotted",), "notails": ("with no tails",), "cut": ("Hunters cut",), "let": ("let the rat go",),
    "make": ("so it could",), "some": ("Some even",), "cancelled": ("The city cancelled",), "year": ("One year later",),
    "came": ("the plague came",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook street
HX = 140
street(HX)
ch("hoff", "official", [HX - 1.3, 0, -5.0], face="nervous")
ch("htown", "townD", [HX + 1.4, 0, -5.6], face="shocked", flip=True)
act(0, "hoff", pose={"armL": 30, "armR": -30})
act(t("got") + 0.1, "hoff", face="shocked", hop=0.3, pose={"armL": 140, "armR": -140})
act(t("got") + 0.2, "htown", hop=0.25, pose={"armL": 120, "armR": -120})
for i in range(13):
    x0 = HX - 2.4 - (i * 1.7) % 2.4 + (0.9 * i if i < 5 else 0); z = -1.6 - (i * 1.3) % 3.2
    rat("hrat%d" % i, [x0, 0, z])
    start = 0.0 + 0.3 * i if i < 5 else t("got") - 0.1 + 0.09 * (i - 5)
    scurry("hrat%d" % i, start, [HX + 7 + i * 0.4, 0, z], 2.4)

# ---------------------------------------------------------------- A: the sewers
AX = 0
props += [{"type": "model", "file": "models/sewer.glb", "pos": [AX, 0, -9], "height": 4.0},
          {"type": "house", "pos": [AX - 9.5, 0, -14], "size": [7, 5.6, 6], "wall": "textures/ochre.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [AX + 9.5, 0, -14], "size": [7, 5.0, 6], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "model", "file": "models/palm.glb", "pos": [AX - 6.2, 0, -6.5], "height": 6.0},
          {"type": "model", "file": "models/palm.glb", "pos": [AX + 6.5, 0, -7.0], "height": 5.4, "rotY": 120}]
ch("ahuntA", "hunterA", [AX - 2.0, 0, -4.4])
ch("ahuntB", "hunterB", [AX + 2.1, 0, -4.8], flip=True)
for i in range(8):
    side = -1 if i % 2 else 1
    rat("arat%d" % i, [AX + side * 0.3, 0.05, -8.2], flip=side < 0)
    scurry("arat%d" % i, t("full") - 0.4 + 0.22 * i, [AX + side * (0.6 + (i % 4) * 0.5), 0, -5.0 + (i % 3) * 1.2], 1.4)
act(t("full") + 0.2, "ahuntA", face="shocked", pose={"armL": 120, "armR": -120})
act(t("full") + 0.3, "ahuntB", face="shocked", pose={"armL": 120, "armR": -120})

# ---------------------------------------------------------------- B: the bounty office
BX = 70
DESK = [BX, 0, -2.2]
props += [{"type": "model", "file": "models/desk.glb", "pos": DESK, "height": 1.22},
          {"type": "house", "pos": [BX, 0, -9], "size": [7.6, 5.8, 5], "wall": "textures/ochre.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX - 8.4, 0, -10], "size": [6.4, 5.0, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX + 8.4, 0, -10], "size": [6.4, 5.4, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "model", "file": "models/palm.glb", "pos": [BX - 4.6, 0, -5.6], "height": 6.0},
          {"type": "post", "pos": [BX + 4.8, 0, -3.0], "h": 2.4}]
ch("off", "official", [BX, 0, -3.3])
ch("bhuntA", "hunterA", [BX - 5.5, 0, -1.0])
ch("bhuntB", "hunterB", [BX - 7.0, 0, -0.4])
ch("coin", "coin", [BX + 0.95, 6, -1.9], h=0.38, idle=False)
act(t("paid"), "bhuntA", to=[BX - 1.6, 0, -1.2], walk=True, over=1.1)
act(t("paid") + 0.4, "bhuntB", to=[BX - 3.0, 0, -0.6], walk=True, over=1.1)
act(t("paid") + 0.3, "off", face="happy", pose={"armR": -60})
act(t("cent"), "coin", to=[BX + 0.95, 1.24, -1.9], over=0.35, ease=0.1)
act(t("cent") + 0.4, "coin", hop=0.12)
act(t("cent") + 0.1, "bhuntA", face="happy", hop=0.25, pose={"armL": 130})
act(t("proof"), "off", face="neutral", pose={"armR": -150, "head": 6})
act(t("bring") + 0.1, "off", pose={"armR": -20, "head": 0})
PILES = [([BX + 1.9, 0, -1.4], "bring", 0.4), ([BX + 2.9, 0, -2.2], "thousands", 0.0), ([BX + 2.35, 0.55, -1.8], "thousands", 0.45),
         ([BX + 3.8, 0, -1.3], "thousands", 0.9), ([BX + 3.3, 0.55, -1.7], "thousands", 1.25)]
for i, (pos, key, dt) in enumerate(PILES):
    ch("pile%d" % i, "tailpile", [pos[0], pos[1] + 7, pos[2]], h=0.85, idle=False)
    act(t(key) + dt, "pile%d" % i, to=pos, over=0.35, ease=0.1)
    act(t(key) + dt + 0.36, "pile%d" % i, hop=0.1)
act(t("bring") + 0.5, "bhuntB", face="happy", hop=0.25)
act(t("thousands") + 0.3, "off", face="shocked", pose={"armL": 60, "armR": -60})
# later, at night: the bounty is cancelled
act(t("yousee"), "off", face="default", pose={"armL": 0, "armR": 0})
act(t("yousee"), "bhuntA", to=[BX - 2.0, 0, -0.9], over=0.05)
act(t("yousee"), "bhuntB", to=[BX - 3.4, 0, -0.5], over=0.05)
act(t("yousee"), "bhuntA", face="happy")
act(t("cancelled") + 0.15, "off", face="shouting", hop=0.3, pose={"armR": -150, "armL": 40})
act(t("cancelled") + 0.35, "bhuntA", face="shocked", pose={"armL": 110, "armR": -110})
act(t("cancelled") + 0.45, "bhuntB", face="confused")

# ---------------------------------------------------------------- C: the night street
CX = -70
street(CX, front=False)
ch("ctown", "townD", [CX - 0.9, 0, -4.4], face="default")
ch("cman", "townC", [CX - 2.2, 0, -5.4], face="default")
act(t("notails") - 0.3, "ctown", face="shocked", pose={"armR": -120})
act(t("notails") - 0.2, "cman", face="confused", pose={"head": 10})
for i in range(4):
    z = -2.4 - i * 0.7
    rat("crat%d" % i, [CX + 3.5 + i * 0.8, 0, z], tail=False, flip=True)
    scurry("crat%d" % i, t("spotted") - 0.2 + 0.3 * i, [CX - 6 - i, 0, z], 2.6)
# the hunter's trick, on the right side of the same street
HUNT = [CX + 2.4, 0, -7.0]
ch("chunt", "hunterB", HUNT, flip=True)
rat("cratT", [HUNT[0] - 1.1, 0.0, HUNT[2] + 0.5], tail=True, flip=True)
rat("cratN", [HUNT[0] - 1.1, -3.0, HUNT[2] + 0.5], tail=False, flip=True)
act(t("cut") + 0.35, "chunt", pose={"armR": -40, "armL": -70}, face="shouting")
act(t("cut") + 0.55, "cratT", to=[HUNT[0] - 1.1, -3.0, HUNT[2] + 0.5], over=0.04)
act(t("cut") + 0.55, "cratN", to=[HUNT[0] - 1.1, 0.0, HUNT[2] + 0.5], over=0.04)
act(t("cut") + 0.58, "cratN", hop=0.25)
act(t("let") + 0.1, "chunt", face="happy", pose={"armR": 0, "armL": 0})
scurry("cratN", t("let") + 0.2, [CX - 9, 0, HUNT[2] + 1.5], 2.2)
for i in range(6):
    z = HUNT[2] + 2.5 + (i % 3) * 0.8
    rat("cbaby%d" % i, [CX + 3.0 + i * 0.6, 0, z], tail=False, flip=True)
    scurry("cbaby%d" % i, t("make") - 0.2 + 0.12 * i, [CX - 5 - i * 0.6, 0, z], 2.2)

# ---------------------------------------------------------------- D: the rat pen outside the city
DX = -140
props += [{"type": "box", "pos": [DX, 0, -6], "size": [44, 0.04, 30], "color": "#6f9452"},
          {"type": "model", "file": "models/pen.glb", "pos": [DX, 0.04, -4.5], "height": 1.15},
          {"type": "house", "pos": [DX + 6.5, 0, -9], "size": [5, 3.6, 4.5], "wall": "textures/planks.jpg", "roofTexture": "textures/shingles.jpg"},
          *[{"type": "model", "file": "models/palm.glb", "pos": [DX + x, 0, z], "height": h, "rotY": r}
            for x, z, h, r in ((-6.0, -8.5, 6.2, 0), (-9.5, -12, 5.6, 90), (2.0, -13, 6.4, 40), (11, -12, 5.8, 200))]]
ch("dhunt", "hunterA", [DX + 2.3, 0, -2.2], face="happy", flip=True)
act(t("some") + 0.3, "dhunt", pose={"armR": -130}, hop=0.2)
for i in range(10):
    x = DX - 1.7 + (i % 5) * 0.85; z = -5.6 + (i // 5) * 1.3
    rat("drat%d" % i, [x, 0.06, z], tail=False, flip=bool(i % 2))
    for k in range(6): act(t("some") - 0.4 + 0.33 * k + 0.07 * i, "drat%d" % i, hop=0.12)
    act(t("some") + 0.4 + 0.05 * i, "drat%d" % i, to=[x + (0.35 if i % 2 else -0.35), 0.06, z + 0.15], over=0.6)

# ---------------------------------------------------------------- E: one year later, the plague
EX = 210
street(EX)
ch("edoc", "doctor", [EX, 0, -3.6], face="nervous")
ch("etownA", "townD", [EX - 1.6, 0, -5.4], face="nervous")
ch("etownB", "hunterA", [EX + 1.7, 0, -5.8], face="nervous", flip=True)
act(t("came") + 0.1, "edoc", face="shocked", shake=1.2, pose={"armL": 130, "armR": -130})
act(t("came") + 0.2, "etownA", face="shocked", pose={"armL": 110, "armR": -110})
act(t("came") + 0.25, "etownB", face="shocked", pose={"armL": 110, "armR": -110})
for i in range(3):
    z = -1.2 - i * 0.9
    rat("erat%d" % i, [EX - 7 - i, 0, z])
    scurry("erat%d" % i, t("year") + 0.3 + 0.35 * i, [EX + 8 + i, 0, z], 2.8)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX, 1.0, -3.8], "distance": 8.5, "yaw": 8, "pitch": 10, "frameY": 0.0, "zoom": 8, "pan": [-20, 6]},
    {"start": S("got"), "anchor": [HX, 0.8, -2.8], "distance": 9, "yaw": -14, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [18, 0], "out": "dissolve"},
    {"start": S("french"), "anchor": [AX, 2.0, -6], "distance": 16, "yaw": 12, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [-16, 6]},
    {"start": S("full"), "anchor": [AX, 0.9, -6], "distance": 8.5, "yaw": -8, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("afraid"), "anchor": [BX - 1, 1.8, -2.5], "distance": 13, "yaw": 10, "pitch": 9, "frameY": 0.0, "zoom": 6, "pan": [-14, 4]},
    {"start": S("paid"), "anchor": [BX - 1.2, 1.4, -1.8], "distance": 8.5, "yaw": -12, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [14, 0]},
    {"start": S("cent"), "anchor": [BX + 0.4, 1.3, -1.9], "distance": 4.2, "yaw": 8, "pitch": 16, "frameY": 0.0, "zoom": 6, "pan": [-8, 0]},
    {"start": S("proof"), "target": "off", "headWidth": 0.22, "yaw": -10, "zoom": 6, "pan": [12, 0]},
    {"start": S("bring"), "anchor": [BX + 1.6, 1.2, -1.6], "distance": 7.5, "yaw": 14, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 0]},
    {"start": S("thousands"), "anchor": [BX + 1.6, 1.4, -1.8], "distance": 9.5, "yaw": -12, "pitch": 10, "frameY": 0.0, "zoom": 8, "pan": [14, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [CX - 0.6, 1.0, -4], "distance": 8.5, "yaw": 8, "pitch": 12, "frameY": 0.0, "zoom": 6, "pan": [-14, 0]},
    {"start": S("notails"), "anchor": [CX - 1.4, 1.0, -4.2], "distance": 6.5, "yaw": -12, "pitch": 12, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("cut"), "anchor": [HUNT[0] - 0.4, 1.0, HUNT[2] + 0.4], "distance": 6.0, "yaw": 10, "pitch": 10, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("let"), "anchor": [HUNT[0] - 2.2, 0.8, HUNT[2] + 1], "distance": 8, "yaw": -8, "pitch": 12, "frameY": 0.0, "zoom": -4, "pan": [14, 0]},
    {"start": S("make"), "anchor": [CX, 0.8, HUNT[2] + 2.8], "distance": 9.5, "yaw": 6, "pitch": 16, "frameY": 0.0, "zoom": 6, "pan": [-12, 0], "out": "dissolve"},
    {"start": S("some"), "anchor": [DX + 1.3, 0.9, -3.6], "distance": 7.5, "yaw": 10, "pitch": 16, "frameY": 0.0, "zoom": 6, "pan": [-14, 0], "out": "dissolve"},
    {"start": S("cancelled"), "anchor": [BX, 1.8, -3.0], "distance": 5.0, "yaw": 12, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-14, 4], "out": "dissolve"},
    {"start": S("year"), "anchor": [EX, 1.2, -3.6], "distance": 8.5, "yaw": -8, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [12, 0]},
    {"start": S("came"), "target": "edoc", "headWidth": 0.22, "yaw": 10, "pitch": 6, "zoom": 8, "pan": [-12, 0]},
]

spec = {
    "fps": 30,
    "audio": {"voice": "audio/voice.mp3", "music": "audio/music.mp3", "musicDb": -17},
    "words": "audio/words.json",
    "captions": {"wordsPer": 1},
    "moods": {
        "day": {"sun": {"azimuth": 35, "elevation": 55, "color": "#ffe4b8", "intensity": 2.6},
                "sky": {"top": "#5f90d8", "horizon": "#f6c890"},
                "fill": {"sky": "#8ea2ff", "ground": "#6a4b6e", "intensity": 1.1}},
        "night": {"sun": {"azimuth": -40, "elevation": 42, "color": "#9fb4ff", "intensity": 1.8},
                  "sky": {"top": "#0f1a58", "horizon": "#4a4fa8"},
                  "fill": {"sky": "#6f80ee", "ground": "#4d4290", "intensity": 1.9}, "exposure": 1.3},
    },
    "lighting": [{"t": 0, "mood": "day"}, {"t": S("yousee"), "mood": "night", "fade": 0.8}],
    "ground": {"texture": "textures/cobble.jpg", "repeat": [300, 300], "size": 600},
    "backdrop": {"image": "bg/hanoi.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
