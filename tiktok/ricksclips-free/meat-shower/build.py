"""Writes short.json for "The Kentucky Meat Shower" (1876) from audio/words.json.
Locations (one world, 60+ units apart):
  H  x=140   hook: meat rains on a farm, two men taste it
  A  x=0     the Crouch farm: the soap kettle, the meat shower, the two tasters (day; night at the end)
  B  x=70    the lab: microscope (night)
  C  x=-70   the same kind of farm at night: vultures fly over and throw up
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


N_MEAT = [0]


def meat(t0, land, h=0.42, drop=11, over=0.75):
    """A chunk falls from the sky at t0 and lands (with a small bounce) at `land`."""
    i = N_MEAT[0]; N_MEAT[0] += 1; id_ = "meat%d" % i
    ch(id_, "meatA" if i % 2 else "meatB", [land[0], -4, land[2]], h=h, idle=False, flip=bool(i % 3 == 0))
    if t0 > -0.5:                                               # hidden underground until it starts to fall
        act(t0 - 0.04, id_, to=[land[0], land[1] + drop, land[2]], over=0.03)
        act(t0, id_, to=list(land), over=over, ease=0.1)
    else:
        act(-1, id_, to=list(land), over=over, ease=0.1)
    act(t0 + over, id_, hop=0.12)
    return id_


def farm(x0, fence_z=-7.5):
    props.extend([
        {"type": "model", "file": "models/barn.glb", "pos": [x0 + 4.5, 0, -13], "height": 6.8, "rotY": -12},
        {"type": "model", "file": "models/fence.glb", "pos": [x0 - 3.5, 0, fence_z], "height": 1.2},
        {"type": "model", "file": "models/fence.glb", "pos": [x0 + 6.8, 0, fence_z - 0.2], "height": 1.2},
        {"type": "house", "pos": [x0 - 8.5, 0, -14], "size": [6, 4.2, 5], "wall": "textures/planks.jpg", "roofTexture": "textures/shingles.jpg"},
        {"type": "tree", "pos": [x0 - 4.2, 0, -11], "scale": 2.0}, {"type": "tree", "pos": [x0 + 10, 0, -10], "scale": 1.7},
        {"type": "tree", "pos": [x0 - 13, 0, -9], "scale": 1.8},
        {"type": "barrel", "pos": [x0 + 3.0, 0, -5.2]}, {"type": "crate", "pos": [x0 + 3.7, 0, -5.8], "size": 0.7, "texture": "textures/planks.jpg"}])


T = {k: at(*v) for k, v in {
    "hook": ("It rained",), "two": ("and two men",), "march": ("March",), "wife": ("A farmer's",), "then": ("Then chunks",),
    "clear": ("clear blue",), "big": ("Some as big",), "covers": ("It covers",), "try": ("Two men try",), "mutton": ("Mutton",),
    "venison": ("Venison",), "yousee": ("You see",), "lung": ("Lung",), "real": ("Real animal",), "best": ("The best",),
    "flock": ("A flock",), "threw": ("and threw up",), "vdo": ("Vultures do",), "so": ("So those",), "vomit": ("vulture vomit",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook farm
HX = 140
farm(HX)
ch("hwife", "farmwife", [HX - 1.6, 0, -4.4], face="shocked")
ch("hman1", "farmer", [HX + 0.9, 0, -4.0], face="confused")
ch("hman2", "townA", [HX + 2.2, 0, -4.6], face="shocked", flip=True)
act(0, "hwife", pose={"armL": 140, "armR": -140, "head": -14})
act(0, "hman2", pose={"armL": 120, "armR": -120})
for k, (x, z, dt) in enumerate(((-2.6, -3.2, 0.0), (0.2, -2.6, 0.15), (1.6, -3.4, 0.3), (-0.8, -2.0, 0.45), (3.0, -2.8, 0.6),
                                  (-3.4, -5.6, 0.75), (0.6, -6.0, 0.9), (2.4, -1.6, 1.05), (-1.8, -1.4, 1.2), (1.0, -1.2, 1.35))):
    meat(dt - 0.25, [HX + x, 0, z], h=0.55, drop=3.4, over=0.7)
ch("hbite", "meatA", [HX + 0.5, 1.15, -3.7], h=0.28, idle=False)          # the bite in the farmer's hand
act(t("two"), "hman1", face="happy", pose={"armR": -95, "head": 6})
act(t("two") + 0.3, "hman2", face="happy", pose={"armL": 0, "armR": 0})
act(t("two") + 0.35, "hman1", hop=0.15)

# ---------------------------------------------------------------- A: the Crouch farm
AX = 0
farm(AX)
props.append({"type": "model", "file": "models/kettle.glb", "pos": [AX - 1.7, 0, -4.4], "height": 1.5})
ch("wife", "farmwife", [AX - 0.2, 0, -4.4])
ch("man1", "farmer", [AX + 6.5, 0, -2.0])
ch("man2", "townA", [AX + 7.8, 0, -2.6], flip=True)
act(t("wife"), "wife", face="happy", pose={"armR": -60})
act(t("then") + 0.4, "wife", face="shocked", pose={"armL": 150, "armR": -150, "head": -16})
LAND = [(-3.0, -3.0), (0.9, -2.6), (-1.0, -1.8), (2.2, -3.6), (-4.2, -5.0), (1.6, -1.6), (-2.2, -6.2), (3.4, -2.2),
        (0.0, -6.4), (-3.6, -1.6), (4.6, -4.4), (-5.4, -3.2)]
for k, (x, z) in enumerate(LAND):
    meat(t("then") + 0.25 + 0.22 * k, [AX + x, 0, z])
BIG = meat(t("big") - 0.5, [AX - 0.6, 0, -2.4], h=0.62)
for k, x in enumerate((-6.0, -4.6, -2.8, -1.2, 4.6, 6.4)):
    meat(t("covers") + 0.05 + 0.13 * k, [AX + x, 0.98 if k % 2 else 0.5, -7.35], h=0.36)
act(t("covers") + 0.3, "wife", face="nervous", pose={"armL": 30, "armR": -30, "head": 0})
act(t("try") - 0.6, "man1", to=[AX + 1.4, 0, -2.4], walk=True, over=1.0)
act(t("try") - 0.45, "man2", to=[AX + 2.8, 0, -2.9], walk=True, over=1.0)
ch("abite1", "meatB", [AX + 1.0, -3, -2.1], h=0.26, idle=False)
ch("abite2", "meatA", [AX + 2.4, -3, -2.6], h=0.26, idle=False)
act(t("try") + 0.2, "abite1", to=[AX + 1.0, 1.15, -2.1], over=0.3)
act(t("try") + 0.3, "abite2", to=[AX + 2.4, 1.15, -2.6], over=0.3)
act(t("try") + 0.2, "man1", pose={"armR": -95})
act(t("try") + 0.3, "man2", pose={"armL": 95})
act(t("mutton"), "man1", face="happy", hop=0.2, pose={"head": 8})
act(t("venison"), "man2", face="happy", hop=0.2, pose={"head": -8})
act(t("venison") + 0.2, "man1", face="confused")
# night, the very end: what they ate
act(t("yousee"), "man1", face="default", pose={"armR": 0, "head": 0})
act(t("yousee"), "man2", face="default", pose={"armL": 0, "head": 0})
act(t("yousee"), "abite1", to=[AX + 1.0, -3, -2.1], over=0.05)
act(t("yousee"), "abite2", to=[AX + 2.4, -3, -2.6], over=0.05)
act(t("so") + 0.2, "man1", face="nervous")
act(t("so") + 0.3, "man2", face="nervous")
act(t("vomit") + 0.05, "man1", face="shocked", shake=1.4, pose={"armL": 140, "armR": -140})
act(t("vomit") + 0.15, "man2", face="shocked", shake=1.4, pose={"armL": 140, "armR": -140})

# ---------------------------------------------------------------- B: the lab
BX = 70
props += [{"type": "model", "file": "models/desk.glb", "pos": [BX, 0, -2.2], "height": 1.22},
          {"type": "model", "file": "models/microscope.glb", "pos": [BX - 0.5, 1.12, -2.2], "height": 0.6},
          {"type": "house", "pos": [BX, 0, -8.5], "size": [7.6, 5.4, 5], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX - 8.2, 0, -9.5], "size": [6.4, 4.8, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX + 8.2, 0, -9.5], "size": [6.4, 5.0, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"}]
ch("doc", "doctor", [BX + 0.9, 0, -3.3])
ch("slide", "meatA", [BX - 0.05, 1.12, -1.8], h=0.24, idle=False)
act(t("yousee") + 0.3, "doc", pose={"head": -14, "armR": -40})
act(t("lung"), "doc", face="shocked", pose={"head": 0, "armR": -150})
act(t("lung") + 0.25, "doc", hop=0.2)
act(t("real"), "doc", face="nervous", pose={"armR": -60, "armL": 60})

# ---------------------------------------------------------------- C: vultures over a farm at night
CX = -70
farm(CX)
ch("cwife", "farmwife", [CX - 1.0, 0, -4.6], face="default")
act(t("threw") + 0.4, "cwife", face="shocked", pose={"armL": 140, "armR": -140, "head": -16})
for k in range(5):
    y = 6.2 + (k % 3) * 0.9; z = -5.5 - (k % 2) * 2.0
    id_ = "vul%d" % k
    ch(id_, "vulture", [CX - 14 - 2.2 * k, y, z], h=1.5 + 0.2 * (k % 2), idle=False)
    act(t("best") + 0.2 * k, id_, to=[CX + 1.5 - 1.6 * k, y, z], over=2.8)
    for j in range(8): act(t("best") + 0.35 * j + 0.1 * k, id_, hop=0.25)
    act(t("vdo") + 0.1 * k, id_, to=[CX + 16 - k, y + 4.5, z - 2], over=1.6)
for k in range(9):
    x = CX - 4.4 + k * 1.1; z = -4.0 - (k % 3) * 0.9
    meat(t("threw") + 0.05 + 0.11 * k, [x, 0, z], drop=6.4, over=0.65)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX - 0.4, 1.5, -3.6], "distance": 7.4, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 8, "pan": [-16, 6]},
    {"start": S("two"), "anchor": [HX + 1.4, 1.6, -4.2], "distance": 5.2, "yaw": -12, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [14, 0], "out": "dissolve"},
    {"start": S("march"), "anchor": [AX, 1.8, -5], "distance": 14, "yaw": 12, "pitch": 9, "frameY": 0.0, "zoom": 6, "pan": [-14, 4]},
    {"start": S("wife"), "target": "wife", "headWidth": 0.2, "yaw": -12, "zoom": 6, "pan": [12, 0]},
    {"start": S("then"), "anchor": [AX - 0.8, 2.0, -3.8], "distance": 6.5, "yaw": 10, "pitch": -2, "frameY": 0.0, "zoom": 7, "pan": [-12, 6]},
    {"start": S("big"), "anchor": [AX - 0.6, 0.35, -2.4], "distance": 3.2, "yaw": -14, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("covers"), "anchor": [AX - 0.5, 0.8, -4.5], "distance": 13, "yaw": 14, "pitch": 22, "frameY": 0.0, "zoom": 5, "pan": [-14, 0]},
    {"start": S("try"), "anchor": [AX + 2.0, 1.5, -2.6], "distance": 7, "yaw": -10, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("mutton"), "target": "man1", "headWidth": 0.22, "yaw": 12, "zoom": 6, "pan": [-12, 0]},
    {"start": S("venison"), "target": "man2", "headWidth": 0.22, "yaw": -12, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [BX, 1.6, -2.6], "distance": 8.5, "yaw": 10, "pitch": 9, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("lung"), "anchor": [BX - 0.1, 1.5, -2.2], "distance": 4.2, "yaw": -12, "pitch": 8, "frameY": 0.0, "zoom": 7, "pan": [12, 0]},
    {"start": S("real"), "target": "doc", "headWidth": 0.22, "yaw": 10, "zoom": 6, "pan": [-12, 0], "out": "dissolve"},
    {"start": S("best"), "anchor": [CX, 2.6, -4.5], "distance": 13, "yaw": 8, "pitch": 2, "frameY": 0.0, "zoom": 5, "pan": [-12, 6]},
    {"start": S("flock"), "anchor": [CX - 1.5, 6.4, -6], "distance": 11, "yaw": -10, "pitch": -14, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("threw"), "anchor": [CX - 0.5, 2.4, -4.4], "distance": 11, "yaw": 10, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("vdo"), "anchor": [CX + 4, 7, -7], "distance": 13, "yaw": -8, "pitch": -12, "frameY": 0.0, "zoom": -5, "pan": [16, 6], "out": "dissolve"},
    {"start": S("so"), "anchor": [AX + 2.1, 1.6, -2.6], "distance": 5.5, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("vomit"), "target": "man1", "headWidth": 0.24, "yaw": -8, "pitch": 4, "zoom": 9, "pan": [10, 0]},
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
