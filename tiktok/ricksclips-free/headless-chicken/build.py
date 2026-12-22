"""Writes short.json for "Mike the Headless Chicken" (1945) from audio/words.json.
Locations: H x=140 hook, A x=0 the farm (axe, walking, eyedropper), B x=70 night lab,
C x=-70 the sideshow tent, D x=-140 the motel.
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


CK = 0.8


def strut(id_, t0, to, over, hop=0.08, step=0.22):
    act(t0, id_, to=to, over=over)
    k = 0
    while k * step < over - 0.05:
        act(t0 + k * step, id_, hop=hop); k += 1


def farm(x0):
    props.extend([{"type": "model", "file": "models/barn.glb", "pos": [x0 + 4.5, 0, -12], "height": 6.4, "rotY": -12},
                  {"type": "model", "file": "models/fence.glb", "pos": [x0 - 3.5, 0, -7.5], "height": 1.1},
                  {"type": "tree", "pos": [x0 - 8, 0, -10], "scale": 1.9}])


T = {k: at(*v) for k, v in {
    "hook": ("This chicken",), "without": ("without a head",), "sept": ("September",), "farmer": ("A farmer swings",), "axe": ("his axe",),
    "dinner": ("for dinner",), "gets": ("But the chicken",), "walks": ("It walks",), "peck": ("tries to peck",), "crow": ("It even",),
    "feeds": ("So the farmer",), "dropper": ("With an eyedropper",), "neck": ("Straight down",), "yousee": ("You see",),
    "stem": ("most of the brain",), "runs": ("And the brain",), "named": ("They named",), "tour": ("took him on",),
    "people": ("People paid",), "quarter": ("a quarter",), "survived": ("Mike survived",), "choked": ("then choked",), "motel": ("in a motel",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook, a headless chicken strutting around
HX = 140
farm(HX)
ch("hfarm", "farmer", [HX - 0.9, 0, -3.5], face="shocked")
act(0, "hfarm", pose={"armL": 140, "armR": -140}, shake=1.0)
ch("hmike", "headless", [HX + 0.7, 0, -2.6], h=CK, idle=False, flip=True)
strut("hmike", -0.1, [HX - 0.2, 0, -2.4], 1.8)
act(1.75, "hmike", flip=False); strut("hmike", 1.8, [HX + 0.6, 0, -2.5], 1.0)
act(t("without"), "hfarm", face="nervous", pose={"armL": 0, "armR": 0})

# ---------------------------------------------------------------- A: the chopping block (and everything after, in daylight)
AX = 0
farm(AX)
props.append({"type": "barrel", "pos": [AX + 0.5, 0, -3.2], "r": 0.34, "h": 0.55, "color": "#8a5a34"})
ch("olsen", "farmer", [AX - 0.9, 0, -3.6])
ch("axe", "axe", [AX - 0.3, 0.9, -3.4], h=0.9, idle=False)
ch("cki", "chicken", [AX + 0.55, 0.55, -3.15], h=CK, idle=False)
ch("mike", "headless", [AX + 0.55, -2.0, -3.15], h=CK, idle=False)
act(t("farmer"), "olsen", pose={"armR": -150}); act(t("farmer"), "axe", to=[AX - 0.1, 1.5, -3.4], over=0.3)
act(t("axe") + 0.25, "axe", to=[AX + 0.3, 0.55, -3.1], over=0.12); act(t("axe") + 0.25, "olsen", pose={"armR": -40})
act(t("dinner") - 0.05, "cki", to=[AX + 0.55, -2.0, -3.15], over=0.03); act(t("dinner") - 0.05, "mike", to=[AX + 0.55, 0.55, -3.15], over=0.03)
act(t("dinner") + 0.1, "olsen", face="happy")
# gets up, walks around, pecks, crows
act(t("gets"), "mike", hop=0.4); act(t("gets") + 0.1, "mike", to=[AX + 1.2, 0, -2.8], over=0.45)
act(t("gets") + 0.3, "olsen", face="shocked", pose={"armL": 140, "armR": -140}); act(t("gets") + 0.3, "axe", to=[AX - 0.6, -2.0, -3.4], over=0.03)
strut("mike", t("walks"), [AX - 0.2, 0, -2.4], 0.9)
act(t("walks") + 0.9, "mike", flip=True)
for j in range(3): act(t("peck") + 0.12 + j * 0.22, "mike", to=[AX - 0.2 - 0.1 * (j % 2), -0.06 * ((j + 1) % 2), -2.4], over=0.1)
act(t("crow") + 0.3, "mike", hop=0.35); act(t("crow") + 0.3, "mike", shake=0.8)
act(t("crow"), "olsen", face="confused", pose={"armL": 0, "armR": 0})
# eyedropper feeding
ch("drop", "dropper", [AX - 0.2, -2.0, -2.35], h=0.45, idle=False)
act(t("feeds"), "olsen", face="happy", to=[AX - 0.9, 0, -2.6], over=0.4)
act(t("dropper") - 0.05, "drop", to=[AX - 0.12, 1.05, -2.3], over=0.03)
act(t("dropper") + 0.2, "olsen", pose={"armR": -60})
act(t("neck"), "drop", to=[AX - 0.12, 0.78, -2.3], over=0.4); act(t("neck") + 0.6, "drop", to=[AX - 0.12, 0.9, -2.3], over=0.2)
act(t("neck") + 0.8, "drop", to=[AX - 0.12, 0.76, -2.3], over=0.2)

# ---------------------------------------------------------------- B: night, the lab
BX = 70
props += [{"type": "model", "file": "models/desk.glb", "pos": [BX, 0, -3.4], "height": 1.0},
          {"type": "model", "file": "models/microscope.glb", "pos": [BX + 0.75, 1.0, -3.5], "height": 0.7},
          {"type": "wall", "pos": [BX, 0, -6.5], "size": [12, 3.6, 0.3], "color": "#c9b89a"}]
ch("doc", "doctor", [BX - 1.1, 0, -3.9])
ch("bmike", "headless", [BX - 0.2, 1.0, -3.4], h=CK, idle=False, flip=True)
act(t("yousee") + 0.3, "doc", face="confused", pose={"armR": -90})
act(t("stem"), "doc", face="shocked"); act(t("runs"), "doc", face="happy", pose={"armR": -150})
act(t("runs") + 0.3, "bmike", hop=0.15)

# ---------------------------------------------------------------- C: the sideshow
CX = -70
props += [{"type": "tree", "pos": [CX - 8, 0, -10], "scale": 1.9}, {"type": "tree", "pos": [CX + 8, 0, -11], "scale": 2.1}]
ch("tent", "tent", [CX, 0, -9.5], h=5.2, idle=False)
props.append({"type": "crate", "pos": [CX, 0, -4.6], "size": 0.8, "texture": "textures/planks.jpg"})
ch("cmike", "headless", [CX, 0.8, -4.5], h=CK, idle=False)
ch("show", "showman", [CX - 1.5, 0, -4.8], face="happy")
CROWD = [("townA", -1.8, -1.8), ("townB", -0.6, -1.4), ("townD", 0.6, -1.5), ("clerk", 1.8, -1.9), ("townC", 2.6, -2.6)]
for k, (p, dx, dz) in enumerate(CROWD):
    ch("cr%d" % k, p, [CX + dx, 0, dz], face="shocked", flip=dx > 0)
    act(t("people") + 0.1 * k, "cr%d" % k, hop=0.25, pose={"armL": 140, "armR": -140})
act(t("named"), "show", pose={"armL": 150, "armR": -150}); act(t("named") + 0.2, "cmike", hop=0.2)
ch("coin", "quarter", [CX + 0.9, -2.0, -2.0], h=0.55, idle=False)
act(t("quarter") - 0.05, "coin", to=[CX + 0.9, 1.1, -2.0], over=0.25); act(t("quarter") + 0.2, "coin", hop=0.2)

# ---------------------------------------------------------------- D: the motel
DX = -140
props += [{"type": "house", "pos": [DX - 2.5, 0, -8], "size": [3.4, 2.4, 3], "color": "#e0d2b6", "roof": "#3f5a6a"},
          {"type": "house", "pos": [DX + 1.5, 0, -8], "size": [3.4, 2.4, 3], "color": "#e0d2b6", "roof": "#3f5a6a"},
          {"type": "tree", "pos": [DX + 7, 0, -10], "scale": 1.8, "color": "#6f8a4e"}]
ch("msign", "motelsign", [DX + 2.2, 0, -5.0], h=3.0, idle=False)
ch("dfarm", "farmer", [DX - 0.9, 0, -3.6], face="happy")
ch("dmike", "headless", [DX + 0.3, 0, -3.0], h=CK, idle=False, flip=True)
act(t("survived"), "dmike", hop=0.25)
act(t("choked"), "dmike", shake=1.0); act(t("choked") + 0.2, "dfarm", face="shocked", pose={"armL": 140, "armR": -140}, shake=0.8)
act(t("motel") + 0.2, "dmike", to=[DX + 0.3, -0.25, -3.0], over=0.4)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX - 0.1, 0.8, -2.9], "distance": 5.6, "yaw": 6, "pitch": 8, "frameY": 0.0, "zoom": 8, "pan": [-10, 4]},
    {"start": S("without"), "anchor": [HX + 0.4, 0.45, -2.5], "distance": 3.0, "yaw": -10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("sept"), "anchor": [AX, 1.8, -6], "distance": 14, "yaw": 10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("farmer"), "anchor": [AX - 0.1, 0.9, -3.3], "distance": 5.0, "yaw": -8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("gets"), "anchor": [AX + 0.4, 0.7, -3.0], "distance": 5.5, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("walks"), "anchor": [AX + 0.4, 0.5, -2.5], "distance": 4.2, "yaw": -8, "pitch": 10, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("crow"), "anchor": [AX - 0.2, 0.45, -2.4], "distance": 2.8, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-8, 0]},
    {"start": S("feeds"), "anchor": [AX - 0.5, 0.9, -2.5], "distance": 4.8, "yaw": -8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("neck"), "anchor": [AX - 0.15, 0.7, -2.4], "distance": 2.6, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-8, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [BX - 0.5, 1.3, -3.6], "distance": 6.5, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 4]},
    {"start": S("runs"), "anchor": [BX - 0.2, 1.4, -3.4], "distance": 3.2, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("named"), "anchor": [CX, 2.0, -6.5], "distance": 13, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("people"), "anchor": [CX + 0.3, 1.1, -2.8], "distance": 8.0, "yaw": -6, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [10, 0], "out": "dissolve"},
    {"start": S("survived"), "anchor": [DX - 0.3, 1.0, -3.4], "distance": 6.5, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("motel"), "anchor": [DX + 1.2, 1.3, -4.0], "distance": 7.5, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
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
    "backdrop": {"image": "bg/colorado.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
