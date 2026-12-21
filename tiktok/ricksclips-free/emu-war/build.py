"""Writes short.json for "The Great Emu War" (1932) from audio/words.json.
Locations: H x=140 hook, A x=0 wheat farm, B x=70 the army, C x=-70 scatter + truck chase,
D x=-140 night run, E x=-210 the camp and the retreat.
"""
import json, math, os, re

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


EMU_H = 1.9


def emu(id_, pos, flip=False):
    ch(id_, "emu", pos, h=EMU_H, flip=flip, idle=False)


def run(id_, t0, to, over, hop=0.07, step=0.16):
    """Emu sprint: a fast slide plus a quick stride bounce."""
    act(t0, id_, to=to, over=over)
    k = 0
    while k * step < over - 0.05:
        act(t0 + k * step, id_, hop=hop); k += 1


def gumtree(x, z, s=1.8): props.append({"type": "tree", "pos": [x, 0, z], "scale": s, "color": "#7f9a5e"})


def ammo(x, z, s=0.6): props.append({"type": "crate", "pos": [x, 0, z], "size": s, "color": "#6b7448"})


T = {k: at(*v) for k, v in {
    "hook": ("The army brought",), "lost": ("and lost",), "nov": ("November",), "twenty": ("Twenty thousand",),
    "sends": ("The army sends",), "major": ("Major Meredith",), "two": ("two machine",), "ten": ("ten thousand bullets",),
    "scatter": ("The emus scatter",), "jams": ("A gun jams",), "truck": ("He puts",), "outrun": ("The emus outrun",),
    "yousee": ("You see",), "keep": ("and keep running",), "meredith": ("Meredith said",), "tanks": ("like tanks",),
    "month": ("After a month",), "home": ("The army went",), "kept": ("The emus kept",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook, emus sprint past a firing gun
HX = 140
gumtree(HX - 9, -12); gumtree(HX + 8, -14, 2.2)
ch("hmer", "meredith", [HX - 1.9, 0, -3.8], face="shocked")
ch("hgun", "gunner", [HX - 1.1, 0, -3.2], face="shouting")
ch("hlg", "lewis", [HX - 0.3, 0, -2.9], h=0.55, idle=False)
act(0, "hlg", shake=2.6); act(0, "hgun", shake=2.6, pose={"armR": -70})
act(0, "hmer", pose={"armL": 140, "armR": -140})
for k in range(9):
    x0 = HX + 2.2 + k * 1.3; z0 = -1.8 - (k % 3) * 1.6
    emu("he%d" % k, [x0, 0, z0], flip=True)
    run("he%d" % k, -0.3 + 0.12 * k, [x0 - 16, 0, z0 - 0.4], 3.4)
act(t("lost"), "hmer", face="confused", pose={"armL": 0, "armR": 0})

# ---------------------------------------------------------------- A: the wheat farm full of emus
AX = 0
props += [{"type": "model", "file": "models/barn.glb", "pos": [AX - 5, 0, -14], "height": 6.4, "rotY": 12},
          {"type": "model", "file": "models/fence.glb", "pos": [AX + 4, 0, -8], "height": 1.2}]
gumtree(AX + 9, -12, 2.1)
ch("afarm", "farmer", [AX - 2.6, 0, -3.0], face="shocked", flip=False)
act(t("twenty") + 0.3, "afarm", pose={"armL": 140, "armR": -140}, shake=1.2)
for k in range(16):
    x = AX - 1.0 + (k % 6) * 1.1 + (k // 6) * 0.5; z = -4.0 - (k // 6) * 1.8 - (k % 2) * 0.4
    emu("ae%d" % k, [x, 0, z], flip=k % 3 == 0)
    for j in range(5): act(t("nov") + 0.15 * k % 0.9 + j * 0.8, "ae%d" % k, hop=0.06)

# ---------------------------------------------------------------- B: the army arrives
BX = 70
gumtree(BX - 8, -11); gumtree(BX + 9, -13, 2.0)
ch("bmer", "meredith", [BX - 0.6, 0, -3.4])
ch("bgun", "gunner", [BX + 1.0, 0, -3.8], flip=True)
for k, x in enumerate((BX + 2.4, BX + 3.8)): ch("blg%d" % k, "lewis", [x, 0, -2.6], h=0.55, idle=False)
for k in range(6): ammo(BX - 3.6 + (k % 3) * 0.62, -3.6 - (k // 3) * 0.62)
for k in range(3): props.append({"type": "crate", "pos": [BX - 3.0 + k * 0.62, 0.6, -3.9], "size": 0.6, "color": "#6b7448"})
act(t("major"), "bmer", face="happy", pose={"armR": -150})
act(t("two"), "bgun", face="happy", pose={"armL": 80})
act(t("ten"), "bmer", pose={"armR": 0, "armL": 90})

# ---------------------------------------------------------------- C: the emus scatter, the gun jams, the truck
CX = -70
gumtree(CX - 10, -12); gumtree(CX + 10, -15, 2.2)
ch("cgun", "gunner", [CX - 3.4, 0, -2.8], face="happy")
ch("clg", "lewis", [CX - 2.6, 0, -2.5], h=0.55, idle=False)
act(t("scatter") - 0.3, "clg", shake=0.9); act(t("scatter") - 0.3, "cgun", shake=0.9, pose={"armR": -70})
act(t("jams"), "cgun", face="shocked", pose={"armL": 140, "armR": -140}); act(t("jams") + 0.1, "clg", hop=0.25)
for k in range(10):
    a = (k / 10) * 3.14159 * 2; x0 = CX + 1.5 + 0.8 * math.cos(a); z0 = -6.0 + 0.6 * math.sin(a)
    emu("ce%d" % k, [x0, 0, z0], flip=math.cos(a) < 0)
    run("ce%d" % k, t("scatter") + 0.03 * k, [CX + 1.5 + 9 * math.cos(a), 0, -6.0 + 4 * math.sin(a) - 2], 1.6)
# the truck chase
TRK = [CX - 23.5, 0, -4.0]
ch("ctruck", "truck", TRK, h=2.6, idle=False)
ch("cmer", "meredith", [TRK[0] - 0.4, 1.1, TRK[2] - 0.2], idle=False)
for k in range(5):
    emu("cr%d" % k, [CX - 19.5 - k * 0.9, 0, -7.0 - (k % 3) * 0.8])
GO = t("truck") + 0.1
act(GO, "ctruck", to=[TRK[0] + 15, 0, TRK[2]], over=3.2); act(GO, "ctruck", shake=3.2)
act(GO, "cmer", to=[TRK[0] + 15 - 0.4, 1.1, TRK[2] - 0.2], over=3.2); act(GO, "cmer", shake=3.2, face="shouting")
for k in range(5): run("cr%d" % k, GO + 0.2, [CX - 19.5 - k * 0.9 + 18, 0, -7.0 - (k % 3) * 0.8], 3.0)
act(t("outrun") + 0.3, "cmer", face="nervous")

# ---------------------------------------------------------------- D: night, emus can take a hit
DX = -140
gumtree(DX - 9, -14); gumtree(DX + 17, -15, 2.0)
for k in range(6):
    z0 = -3.0 - (k % 3) * 1.4
    emu("de%d" % k, [DX - 9 - k * 1.6, 0, z0])
    run("de%d" % k, t("yousee") + 0.1 * k, [DX + 14 - k * 1.6, 0, z0], 3.6)
act(t("keep") + 0.2, "de1", shake=0.6)
ch("dmer", "meredith", [DX + 30, 0, -3.4], face="nervous")
ch("dgun", "gunner", [DX + 31.6, 0, -3.8], face="confused", flip=True)
act(t("tanks"), "dmer", face="shocked", pose={"armL": 140, "armR": -140})

# ---------------------------------------------------------------- E: the camp after a month, the army leaves, emus take over
EX = -210
gumtree(EX - 9, -12); gumtree(EX + 9, -13, 2.2)
for k in range(5): ammo(EX - 3.2 + (k % 3) * 0.62, -4.4 - (k // 3) * 0.62)
for k in range(3): ammo(EX - 4.4 + k * 0.5, -2.4 + 0.2 * k, 0.3)
TR2 = [EX + 1.0, 0, -5.0]
ch("etruck", "truck", TR2, h=2.6, idle=False)
ch("emer", "meredith", [EX - 1.6, 0, -2.8], face="nervous")
ch("egun", "gunner", [EX - 0.4, 0, -2.6], face="nervous", flip=True)
act(t("month") + 0.6, "emer", face="confused", pose={"armL": 60, "armR": -60})
# go home: both hop onto the truck bed (teleport behind it) and it drives off
H0 = t("home") - 0.1
act(H0, "emer", to=[TR2[0] - 0.8, 1.1, TR2[2] - 0.3], over=0.25); act(H0, "egun", to=[TR2[0] - 0.1, 1.1, TR2[2] - 0.35], over=0.25)
for id_ in ("emer", "egun"): act(H0 + 0.1, id_, face="nervous")
act(H0 + 0.3, "etruck", to=[TR2[0] + 14, 0, TR2[2]], over=2.4); act(H0 + 0.3, "etruck", shake=2.4)
act(H0 + 0.3, "emer", to=[TR2[0] + 13.2, 1.1, TR2[2] - 0.3], over=2.4); act(H0 + 0.3, "egun", to=[TR2[0] + 13.9, 1.1, TR2[2] - 0.35], over=2.4)
for k in range(7):
    z0 = -2.4 - (k % 3) * 1.1
    emu("ee%d" % k, [EX - 9 - k * 1.2, 0, z0])
    run("ee%d" % k, t("kept") - 0.5 + 0.06 * k, [EX - 2.6 + (k % 4) * 1.1, 0, z0 - 0.3], 1.2)
    for j in range(4): act(t("kept") + 0.8 + 0.1 * k + j * 0.4, "ee%d" % k, hop=0.12)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX - 0.9, 1.2, -3.6], "distance": 11.5, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 8, "pan": [-12, 4]},
    {"start": S("lost"), "target": "hmer", "headWidth": 0.24, "yaw": -12, "pitch": 6, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("nov"), "anchor": [AX, 2.6, -6], "distance": 15, "yaw": 10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-14, 4]},
    {"start": S("twenty"), "anchor": [AX + 0.6, 1.2, -5.0], "distance": 9, "yaw": -10, "pitch": 12, "frameY": 0.0, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("sends"), "anchor": [BX, 1.4, -3.4], "distance": 10, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 0]},
    {"start": S("major"), "target": "bmer", "headWidth": 0.22, "yaw": -10, "pitch": 6, "zoom": 5, "pan": [10, 0]},
    {"start": S("two"), "anchor": [BX + 3.0, 0.5, -2.6], "distance": 4.2, "yaw": 10, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("ten"), "anchor": [BX - 3.0, 0.7, -3.8], "distance": 5, "yaw": -8, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("scatter"), "anchor": [CX + 1.2, 1.2, -5.5], "distance": 14, "yaw": 8, "pitch": 14, "frameY": 0.0, "zoom": 5, "pan": [-12, 0]},
    {"start": S("jams"), "target": "cgun", "headWidth": 0.2, "yaw": -10, "pitch": 6, "zoom": 6, "pan": [10, 0]},
    {"start": S("truck"), "anchor": [CX - 21.5, 1.3, -3.6], "distance": 12, "yaw": 6, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [10, 0]},
    {"start": S("outrun"), "anchor": [CX - 14.5, 1.3, -3.6], "distance": 14, "yaw": -6, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [26, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [DX - 2, 1.2, -3.8], "distance": 11, "yaw": 6, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [24, 0]},
    {"start": S("keep"), "anchor": [DX + 6, 1.2, -3.8], "distance": 9, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [20, 0]},
    {"start": S("meredith"), "target": "dmer", "headWidth": 0.22, "yaw": 10, "pitch": 6, "zoom": 6, "pan": [-10, 0], "out": "dissolve"},
    {"start": S("month"), "anchor": [EX - 1.2, 1.2, -3.6], "distance": 8, "yaw": 8, "pitch": 12, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("home"), "anchor": [EX + 3, 1.4, -4.4], "distance": 11, "yaw": -6, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [18, 0]},
    {"start": S("kept"), "anchor": [EX - 1.2, 1.1, -3.4], "distance": 7.5, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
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
    "ground": {"texture": "textures/wheat.jpg", "repeat": [300, 300], "size": 600},
    "backdrop": {"image": "bg/outback.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
