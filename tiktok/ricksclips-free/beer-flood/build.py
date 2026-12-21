"""Writes short.json for "The London Beer Flood" (1814) from audio/words.json.
Locations (one world, 60+ units apart):
  H  x=140   hook: a beer wave rolls down a street, people run
  A  x=0     Horse Shoe Brewery yard: the vats, the hoop, the burst
  B  x=70    St Giles slum street behind the brewery wall (the wave arrives)
  K  x=210   the wake: mourners in front of a house
  C  x=-70   the same kind of street after the flood (beer on the ground, rubble)
  D  x=-140  the inquest square: coroner, brewer, the tax refund
"""
import json, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
words = json.load(open(os.path.join(HERE, "audio/words.json")))["words"]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
W = [norm(w["w"]) for w in words]


def at(phrase, n=1):
    p = [norm(x) for x in phrase.split()]; hits = [i for i in range(len(W)) if W[i:i + len(p)] == p]
    i = hits[n - 1]; return "w:%d" % i, words[i]["t0"]


R = random.Random(1814)
chars, acts, props = [], [], []


def ch(id_, puppet, pos, face="default", h=1.8, flip=False, idle=True):
    c = {"id": id_, "puppet": "puppets/" + puppet, "pos": pos, "height": h, "face": face}
    if flip: c["flip"] = True
    if not idle: c["idle"] = False
    chars.append(c)


def act(t, who, **kw): acts.append({"t": round(t, 3), "who": who, **kw})


def street(x0, flooded=False, wall=True):
    """A narrow slum street running away from the camera (-z), brick wall at its end."""
    for side in (-1, 1):
        for i, z in enumerate((-3.5, -10, -16.5)):
            if flooded and side == 1 and i == 1:
                continue                                   # a collapsed house: rubble instead
            props.append({"type": "house", "pos": [x0 + side * 6.2, 0, z], "size": [4.4, 4.6 + 0.6 * ((i + (side > 0)) % 2), 6.0],
                          "wall": "textures/plaster.jpg" if (i + side) % 2 else "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"})
    if wall:
        props.append({"type": "wall", "pos": [x0, 0, -22], "size": [16, 6.5, 0.8], "texture": "textures/bricks.jpg", "repeat": [3, 1]})
    props.extend([{"type": "barrel", "pos": [x0 - 3.4, 0, -6.5]}, {"type": "crate", "pos": [x0 + 3.3, 0, -7.2], "size": 0.8, "texture": "textures/planks.jpg"},
                  {"type": "post", "pos": [x0 - 3.6, 0, 0.8], "h": 2.6}])
    if flooded:
        props.append({"type": "box", "pos": [x0, 0, -8], "size": [16, 0.06, 36], "color": "#b07a48"})
        for k, (dx, dz, r) in enumerate(((5.2, -9.5, 25), (4.2, -11, -18), (6.6, -11.8, 40))):
            props.append({"type": "crate", "pos": [x0 + dx, 0.03, dz], "size": 1.1 - 0.15 * k, "rotY": r, "texture": "textures/planks.jpg"})
        props.append({"type": "barrel", "pos": [x0 - 2.0, 0.03, -4.2], "color": "#6a4030"})


T = {k: at(*v) for k, v in {
    "hook": ("In",), "water": ("It wasn't water",), "oct": ("October",), "giant": ("A giant vat",), "held": ("held together",),
    "snaps": ("One hoop snaps",), "panics": ("Nobody panics",), "hour": ("An hour later",), "bursts": ("bursts",),
    "smashes": ("It smashes",), "wave": ("and a wave of beer",), "tears": ("tears through",), "yousee": ("You see",),
    "tiny": ("Tiny houses",), "two": ("Two homes collapse",), "inone": ("In one",), "mother": ("His mother",),
    "inquest": ("The inquest",), "blamed": ("Nobody is blamed",), "brewery": ("And the brewery",),
    "asked": ("It asked for",), "gotit": ("And got it",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0
FAR = 400                                                 # where things wait off-camera

# ---------------------------------------------------------------- H: the hook street
HX = 140
street(HX)
for i, (x, h) in enumerate(((-1.6, 4.6), (2.4, 4.2))):
    ch("hwave%d" % i, "beerwave", [HX + x, 0, -24 - i * 1.5], h=h)
    act(0.05 + 0.25 * i, "hwave%d" % i, to=[HX + x, 0, 3], over=4.6)
for i, (x, p) in enumerate(((-1.4, "townA"), (1.3, "townB"), (0.1, "clerk"))):
    ch("hrun%d" % i, p, [HX + x, 0, -12 - i * 1.6], face="shocked")
    act(0.0, "hrun%d" % i, to=[HX + x * 1.6, 0, 9 + i], walk=True, over=3.2, shake=3.0, pose={"armL": 130, "armR": -130})

# ---------------------------------------------------------------- A: the brewery yard
AX = 0
VAT = [AX - 3.5, 0, -9]
props += [{"type": "model", "file": "models/vat.glb", "pos": VAT, "height": 7.6},
          {"type": "model", "file": "models/vat.glb", "pos": [AX + 4.8, 0, -10.5], "height": 7.6, "rotY": 30},
          {"type": "model", "file": "models/vat.glb", "pos": [AX - 11, 0, -10.5], "height": 7.6, "rotY": -20},
          *[{"type": "house", "pos": [AX + x, 0, -20], "size": [8.4, 9.5 - 1.2 * (k % 2), 5], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"} for k, x in enumerate((-13, -4.5, 4, 12.5))],
          {"type": "wall", "pos": [AX + 12, 0, -6], "size": [0.8, 5.5, 14], "texture": "textures/bricks.jpg"},
          {"type": "barrel", "pos": [AX + 2.5, 0, -3.8]}, {"type": "barrel", "pos": [AX + 3.4, 0, -4.4], "color": "#6a4030"},
          {"type": "barrel", "pos": [AX + 2.9, 0.95, -4.1]},
          {"type": "crate", "pos": [AX - 7.5, 0, -4.5], "size": 0.9, "texture": "textures/planks.jpg"}]
ch("hoop", "hoop", [VAT[0], 5.4, VAT[2] + 2.32], h=1.6, idle=False)
act(t("snaps") + 0.25, "hoop", to=[VAT[0] + 1.6, 0, VAT[2] + 3.4], over=0.55, ease=0.1)
act(t("snaps") + 0.8, "hoop", hop=0.25)
ch("clerk", "clerk", [AX + 0.8, 0, -3.4])
ch("brewer", "brewer", [AX + 2.6, 0, -2.4])
act(t("snaps") + 0.3, "clerk", face="shocked", pose={"armR": -120, "head": -10})
act(t("panics"), "clerk", face="nervous", pose={"armR": 0})
act(t("panics") + 0.1, "brewer", face="happy", pose={"armL": 60, "armR": -60, "head": 8})
act(t("panics") + 1.0, "brewer", face="default", pose={"armL": 0, "armR": 0, "head": 0})
act(t("bursts") + 0.05, "clerk", face="shocked", shake=1.4, pose={"armL": 140, "armR": -140})
act(t("bursts") + 0.1, "brewer", face="shocked", shake=1.2, pose={"armL": 120, "armR": -120})
act(t("wave") + 0.2, "clerk", to=[AX + 4, 0, 6], walk=True, over=1.6)
act(t("wave") + 0.3, "brewer", to=[AX + 7.5, 0, 5], walk=True, over=1.6)
for i, (pos, h, rise, surge) in enumerate((([VAT[0], -4.8, VAT[2] + 2.6], 4.8, "bursts", ("wave", [AX - 2, 0, 6], 1.7)),
                                            ([AX + 4.8, -4.8, -8.2], 4.4, "smashes", ("wave", [AX + 3.5, 0, 5], 1.9)),
                                            ([AX - 11, -4.8, -8.2], 4.4, "smashes", ("tears", [AX - 7, 0, 5], 1.6)))):
    id_ = "awave%d" % i
    ch(id_, "beerwave", pos, h=h)
    act(t(rise) + 0.05 + 0.2 * i, id_, to=[pos[0], 0, pos[2]], over=0.45, shake=0.6)
    act(t(surge[0]) + 0.15 * i, id_, to=surge[1], over=surge[2])

# ---------------------------------------------------------------- B: the slum street behind the wall
BX = 70
street(BX)
for i, (x, z, p, flip) in enumerate(((-3.2, -4.2, "townB", False), (-2.2, -3.0, "townC", False), (3.0, -9.6, "troffea", True), (2.4, -3.4, "townA", True))):
    id_ = "fam%d" % i
    ch(id_, p, [BX + x, 0, z], flip=flip)
    act(t("two") + 0.35 + 0.1 * i, id_, face="shocked", shake=0.8, pose={"armL": 110, "armR": -110})
for i, (x, h) in enumerate(((-1.4, 4.6), (2.0, 4.3))):
    id_ = "bwave%d" % i
    ch(id_, "beerwave", [BX + x, 0, -24.5 - 1.2 * i], h=h)
    act(t("two") + 0.1 + 0.25 * i, id_, to=[BX + x, 0, 8], over=2.4)

# ---------------------------------------------------------------- K: the wake
KX = 210
props += [{"type": "house", "pos": [KX, 0, -6.5], "size": [8, 5.2, 6], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [KX - 9, 0, -7], "size": [6, 5.6, 6], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [KX + 9, 0, -7], "size": [6, 4.8, 6], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "post", "pos": [KX + 3.4, 0, -2.2], "h": 2.2}]
for i, (x, z, p) in enumerate(((-2.0, -2.0, "townB"), (-0.6, -2.6, "townA"), (0.8, -2.3, "troffea"), (2.1, -1.8, "townC"), (-3.2, -1.4, "clerk"))):
    id_ = "mourn%d" % i
    ch(id_, p, [KX + x, 0, z], face="nervous")
    act(0, id_, pose={"head": -12 if i % 2 else 12})

# ---------------------------------------------------------------- C: after the flood
CX = -70
street(CX, flooded=True)

# ---------------------------------------------------------------- D: the inquest square
DX = -140
props += [{"type": "house", "pos": [DX - 3.6, 0, -9.5], "size": [6.4, 7.2, 5], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [DX + 3.0, 0, -9.5], "size": [6.4, 6.4, 5], "wall": "textures/bricks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [DX + 10.5, 0, -9.5], "size": [6, 6, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [DX - 11, 0, -9.5], "size": [6, 6.4, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "barrel", "pos": [DX - 4.2, 0, -4.2]}, {"type": "tree", "pos": [DX + 6.5, 0, -5.5], "scale": 1.3}]
ch("coroner", "doctor", [DX - 1.4, 0, -0.6])
ch("brewerD", "brewer", [DX + 1.3, 0, 0])
ch("bag", "moneybag", [DX + 2.4, 7.5, 0.6], h=1.0, idle=False)
act(t("inquest"), "coroner", face="default", pose={"armR": -150, "head": 6})
act(t("blamed"), "coroner", pose={"armR": 0, "armL": 40, "head": -6}, face="confused")
act(t("blamed") + 0.3, "brewerD", face="happy", pose={"head": 8})
act(t("brewery"), "brewerD", face="default", pose={"head": -6})
act(t("asked") + 0.2, "brewerD", face="happy", pose={"armR": -110, "head": 8})
act(t("asked") + 0.6, "bag", to=[DX + 2.4, 0, 0.6], over=0.5, ease=0.1)
act(t("asked") + 1.1, "bag", hop=0.3)
act(t("gotit"), "brewerD", face="happy", hop=0.35, pose={"armL": 140, "armR": -140})
act(t("gotit") + 0.45, "brewerD", hop=0.25)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX, 1.8, -6], "distance": 15, "yaw": 10, "pitch": 9, "frameY": 0.0, "zoom": 8, "pan": [-20, 6]},
    {"start": S("water"), "target": "hrun2", "headWidth": 0.2, "yaw": -14, "pitch": 6, "zoom": 7, "pan": [20, 0], "out": "dissolve"},
    {"start": S("oct"), "anchor": [AX - 2, 3.0, -6], "distance": 20, "yaw": 14, "pitch": 10, "frameY": -0.04, "zoom": 6, "pan": [-16, 6]},
    {"start": S("giant"), "anchor": [VAT[0], 4.4, VAT[2] + 2], "distance": 12, "yaw": -12, "pitch": -4, "frameY": 0.0, "zoom": 6, "pan": [0, 12]},
    {"start": S("held"), "anchor": [VAT[0], 5.6, VAT[2] + 2.4], "distance": 7, "yaw": 10, "pitch": 2, "frameY": 0.0, "zoom": 8, "pan": [-16, 0]},
    {"start": S("snaps"), "anchor": [VAT[0] + 0.8, 3.2, VAT[2] + 3], "distance": 11, "yaw": -6, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [0, -16]},
    {"start": S("panics"), "target": "brewer", "headWidth": 0.2, "yaw": 16, "frameX": 0.12, "zoom": 6, "pan": [-18, 0]},
    {"start": S("hour"), "anchor": [VAT[0] + 1, 3.6, VAT[2] + 3], "distance": 15, "yaw": -10, "pitch": 6, "frameY": 0.0, "zoom": 10, "pan": [0, 8]},
    {"start": S("smashes"), "anchor": [AX - 2, 3, -6], "distance": 21, "yaw": 16, "pitch": 12, "frameY": -0.03, "zoom": 6, "pan": [-18, 0]},
    {"start": S("wave"), "anchor": [AX, 1.6, 0], "distance": 12, "yaw": -18, "pitch": 8, "frameY": 0.0, "zoom": -6, "pan": [22, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [BX, 2.4, -8], "distance": 16, "yaw": 8, "pitch": 10, "frameY": 0.0, "zoom": 7, "pan": [-14, 0]},
    {"start": S("tiny"), "target": "fam0", "headWidth": 0.2, "yaw": 18, "zoom": 6, "pan": [-18, 4]},
    {"start": S("two"), "anchor": [BX, 1.8, -4], "distance": 14, "yaw": -10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [16, 0], "out": "dissolve"},
    {"start": S("inone"), "anchor": [KX, 1.3, -2], "distance": 8.5, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [-10, 0]},
    {"start": S("mother"), "target": "mourn0", "headWidth": 0.2, "yaw": -10, "zoom": 3, "pan": [8, 0], "out": "dissolve"},
    {"start": S("inquest"), "target": "coroner", "headWidth": 0.22, "yaw": 12, "zoom": 6, "pan": [-16, 4]},
    {"start": S("blamed"), "anchor": [DX, 1.5, 0], "distance": 10.5, "yaw": -14, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [16, 0]},
    {"start": S("brewery"), "target": "brewerD", "headWidth": 0.26, "yaw": 10, "zoom": 9, "pan": [0, -8]},
    {"start": S("asked"), "anchor": [DX + 1.9, 1.4, 0.2], "distance": 7, "yaw": -12, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [14, 0]},
    {"start": S("gotit"), "target": "brewerD", "headWidth": 0.2, "yaw": 8, "pitch": 6, "frameX": -0.12, "zoom": 8, "pan": [-14, 0]},
]
# the flooded street replaces the wake's last beat: "His mother and four mourners are killed." -> empty, flooded street
shots[14] = {"start": S("mother"), "anchor": [CX, 1.2, -8], "distance": 16, "yaw": 0, "pitch": 22, "frameY": 0.0, "zoom": 3, "pan": [-8, 0], "out": "dissolve"}

spec = {
    "fps": 30,
    "audio": {"voice": "audio/voice.mp3", "music": "audio/music.mp3", "musicDb": -17},
    "words": "audio/words.json",
    "captions": {"wordsPer": 1},
    "moods": {
        "day": {"sun": {"azimuth": 35, "elevation": 52, "color": "#ffe0b5", "intensity": 2.5},
                "sky": {"top": "#5f86d8", "horizon": "#f2b98a"},
                "fill": {"sky": "#8ea2ff", "ground": "#6a3b6e", "intensity": 1.1}},
        "night": {"sun": {"azimuth": -40, "elevation": 42, "color": "#9fb4ff", "intensity": 1.8},
                  "sky": {"top": "#0f1a58", "horizon": "#4a4fa8"},
                  "fill": {"sky": "#6f80ee", "ground": "#4d4290", "intensity": 1.9}, "exposure": 1.3},
    },
    "lighting": [{"t": 0, "mood": "day"}, {"t": S("yousee"), "mood": "night", "fade": 0.8}],
    "ground": {"texture": "textures/cobble.jpg", "repeat": [300, 300], "size": 600},
    "backdrop": {"image": "bg/strasbourg.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
