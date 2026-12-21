"""Writes short.json for "Napoleon vs. the Rabbits" (1807) from audio/words.json.
Locations (one world, 60+ units apart):
  H  x=140   hook: a wave of rabbits charges Napoleon in a meadow
  A  x=0     the chateau terrace: the treaty is signed
  B  x=70    the hunt meadow: cages, hunters, the charge
  C  x=-70   a farm at night: farm rabbits run to the farmer at feeding time
  D  x=-140  the chateau drive at night: Napoleon flees in his carriage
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


RAB_H = 0.62


def bunny(id_, pos, flip=False):
    ch(id_, "rabbit", pos, h=RAB_H, flip=flip, idle=False)


def hopto(id_, t0, to, over, hop=0.16, step=0.24):
    """Bunny hops: a slide plus a regular bounce."""
    act(t0, id_, to=to, over=over)
    k = 0
    while k * step < over - 0.05:
        act(t0 + k * step, id_, hop=hop); k += 1


def chateau(x0, z=-15):
    props.extend([{"type": "model", "file": "models/chateau.glb", "pos": [x0, 0, z], "height": 13.4},
                  {"type": "tree", "pos": [x0 - 12.5, 0, z + 5], "scale": 1.9}, {"type": "tree", "pos": [x0 + 12.5, 0, z + 5], "scale": 2.0}])


T = {k: at(*v) for k, v in {
    "hook": ("Napoleon beat",), "lost": ("then lost",), "july": ("July",), "signed": ("He just signed",), "wants": ("and wants",),
    "chief": ("His chief",), "hunters": ("The hunters",), "cages": ("The cages open",), "charge": ("And the rabbits",),
    "napoleon": ("straight at Napoleon",), "legs": ("Up his legs",), "coat": ("Under his coat",), "yousee": ("You see",),
    "bought": ("They were bought",), "tothem": ("To them",), "feeding": ("feeding time",), "runs": ("Napoleon runs",),
    "some": ("Some rabbits",), "man": ("The man who",), "fled": ("fled from bunnies",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook meadow
HX = 140
chateau(HX, z=-22)
props += [{"type": "model", "file": "models/fence.glb", "pos": [HX - 5, 0, -9], "height": 1.2},
          {"type": "model", "file": "models/fence.glb", "pos": [HX + 6, 0, -9.2], "height": 1.2}]
ch("hnap", "napoleon", [HX, 0, -4.2], face="shocked")
act(0, "hnap", pose={"armL": 140, "armR": -140}, shake=2.4)
for k in range(14):
    side = -1 if k % 2 else 1
    x0 = HX + side * (1.3 + (k % 4) * 0.55); z0 = -1.6 - (k % 5) * 0.6
    bunny("hb%d" % k, [x0, 0, z0], flip=side > 0)
    hopto("hb%d" % k, -0.2 + 0.08 * k, [HX + side * (0.35 + 0.12 * (k % 3)), 0, -3.6 + 0.12 * (k % 4)], 1.6 + 0.1 * (k % 3))
act(t("lost") + 0.1, "hnap", to=[HX - 0.6, 0, -4.6], over=0.5)

# ---------------------------------------------------------------- A: the treaty on the terrace
AX = 0
chateau(AX)
props += [{"type": "model", "file": "models/desk.glb", "pos": [AX, 0, -3.0], "height": 1.22}]
ch("anap", "napoleon", [AX - 0.4, 0, -4.0])
ch("aber", "berthier", [AX + 1.7, 0, -4.4], flip=True)
act(t("signed"), "anap", pose={"armR": -60})
act(t("signed") + 0.5, "anap", face="happy", pose={"armR": 0})
act(t("wants"), "anap", face="happy", hop=0.3, pose={"armL": 140, "armR": -140})
act(t("wants") + 0.3, "aber", face="happy", pose={"armL": 60})

# ---------------------------------------------------------------- B: the hunt
BX = 70
chateau(BX, z=-24)
CAGES = [BX - 3.0, BX - 1.0, BX + 1.0, BX + 3.0]
props += [{"type": "crate", "pos": [x, 0, -7.0], "size": 1.0, "texture": "textures/planks.jpg"} for x in CAGES]
props += [{"type": "tree", "pos": [BX - 8, 0, -9], "scale": 1.8}, {"type": "tree", "pos": [BX + 8.5, 0, -10], "scale": 2.0}]
ch("nap", "napoleon", [BX, 0, -2.0])
ch("ber", "berthier", [BX - 2.4, 0, -6.0])
HUNT = [("hunt0", "townA", BX - 4.6, -3.2), ("hunt1", "townC", BX - 3.6, -2.4), ("hunt2", "clerk", BX + 3.6, -2.4), ("hunt3", "townB", BX + 4.6, -3.2)]
for id_, p, x, z in HUNT: ch(id_, p, [x, 0, z], flip=x > BX)
act(t("chief"), "ber", face="happy", pose={"armR": -120})
act(t("chief") + 0.4, "nap", face="happy")
act(t("hunters"), "hunt0", pose={"armR": -70}); act(t("hunters") + 0.1, "hunt1", pose={"armR": -70})
act(t("hunters") + 0.15, "hunt2", pose={"armL": 70}); act(t("hunters") + 0.2, "hunt3", pose={"armL": 70})
for k in range(16):
    cx = CAGES[k % 4] + (k // 4 - 1.5) * 0.25
    id_ = "bb%d" % k
    bunny(id_, [cx, -1.0, -6.3], flip=cx > BX)
    act(t("cages") + 0.05 + 0.04 * k, id_, to=[cx, 0, -6.2 + 0.1 * (k // 4)], over=0.12)
    act(t("cages") + 0.1 + 0.04 * k, id_, hop=0.3)
    tx = BX + (-0.6 if cx < BX else 0.6) + 0.15 * ((k * 7) % 5 - 2); tz = -1.6 + 0.1 * ((k * 3) % 4)
    hopto(id_, t("charge") + 0.25 + 0.06 * k, [tx, 0, tz], 1.4)
act(t("charge") + 0.6, "nap", face="shocked", pose={"armL": 120, "armR": -120})
for id_, *_ in HUNT: act(t("charge") + 0.8, id_, face="shocked")
act(t("charge") + 0.9, "ber", face="nervous")
# up his legs, under his coat: a few bunnies climb him
CLIMB = [(-0.22, 0.35, "legs", 0.0), (0.24, 0.55, "legs", 0.15), (-0.18, 0.95, "coat", 0.0), (0.2, 1.15, "coat", 0.15), (0.0, 1.45, "coat", 0.3)]
for k, (dx, y, key, dt) in enumerate(CLIMB):
    id_ = "cl%d" % k
    bunny(id_, [BX + dx, -1.5, -1.7], flip=dx > 0)
    act(t(key) + dt - 0.05, id_, to=[BX + dx * 2.5, 0, -1.6], over=0.04)
    act(t(key) + dt, id_, to=[BX + dx, y, -1.62 + 0.01 * k], over=0.35)
    for j in range(5): act(t(key) + dt + 0.4 + 0.3 * j, id_, hop=0.1)
act(t("legs"), "nap", shake=2.0, pose={"armL": 150, "armR": -150})
act(t("coat"), "nap", face="shouting")

# ---------------------------------------------------------------- C: the farm at night
CX = -70
props += [{"type": "model", "file": "models/barn.glb", "pos": [CX + 3.5, 0, -12], "height": 6.8, "rotY": -10},
          {"type": "model", "file": "models/fence.glb", "pos": [CX - 3.5, 0, -7.5], "height": 1.2},
          {"type": "tree", "pos": [CX - 7, 0, -10], "scale": 1.9},
          *[{"type": "crate", "pos": [CX + x, 0, -5.6], "size": 0.9, "texture": "textures/planks.jpg"} for x in (-2.8, -1.8, 2.2)]]
ch("farmer", "farmer", [CX + 0.2, 0, -3.4])
act(t("bought") + 0.2, "farmer", face="happy")
act(t("feeding"), "farmer", face="happy", pose={"armR": -140}, hop=0.2)
for k in range(10):
    side = -1 if k % 2 else 1
    id_ = "fb%d" % k
    sx = CX + side * (3.0 + (k % 3) * 0.9); sz = -2.0 - (k % 4) * 0.8
    bunny(id_, [sx, 0, sz], flip=side > 0)
    hopto(id_, t("tothem") + 0.1 * k, [CX + 0.2 + side * (0.5 + 0.15 * (k % 3)), 0, -3.0 + 0.15 * (k % 3)], 1.4)

# ---------------------------------------------------------------- D: the escape
DX = -140
chateau(DX, z=-18)
CAR = [DX + 2.2, 0, -4.4]
ch("dnap", "napoleon", [DX - 4.5, 0, -3.6], face="shocked")
ch("car", "carriage", CAR, h=2.6, idle=False)
act(t("runs") - 0.2, "dnap", to=[CAR[0] - 0.6, 0, CAR[2] + 0.5], walk=True, over=1.1, shake=1.2, pose={"armL": 140, "armR": -140})
act(t("some") - 0.05, "dnap", to=[CAR[0] - 0.6, -3.5, CAR[2] - 0.6], over=0.1)
for k in range(8):
    id_ = "db%d" % k
    bunny(id_, [DX - 7 - k * 0.5, 0, -2.6 - (k % 3) * 0.6])
    hopto(id_, t("runs") + 0.05 * k, [CAR[0] - 1.6 + 0.2 * (k % 4), 0, -2.8 - (k % 3) * 0.5], 1.3)
for k in range(3):                       # three jump in through the window and vanish
    id_ = "db%d" % k
    act(t("some") + 0.35 + 0.25 * k, id_, to=[CAR[0] - 0.1, 1.5, CAR[2] + 0.2], over=0.3)
    act(t("some") + 0.7 + 0.25 * k, id_, to=[CAR[0] - 0.1, -3, CAR[2] - 0.5], over=0.05)
act(t("fled") - 0.4, "car", to=[CAR[0] + 4.2, 0, CAR[2]], over=2.2)
act(t("fled") - 0.2, "car", shake=2.0)
for k in range(3, 8):
    hopto("db%d" % k, t("fled") + 0.05 * k, [CAR[0] + 1.6 + 0.35 * k, 0, -2.8 - (k % 3) * 0.5], 2.0)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX, 1.3, -3.4], "distance": 6.8, "yaw": 6, "pitch": 6, "frameY": 0.0, "zoom": 8, "pan": [-12, 6]},
    {"start": S("lost"), "target": "hnap", "headWidth": 0.24, "yaw": -12, "pitch": 6, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("july"), "anchor": [AX, 3.2, -8], "distance": 17, "yaw": 10, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [-14, 4]},
    {"start": S("signed"), "anchor": [AX + 0.4, 1.4, -3.6], "distance": 6.5, "yaw": -10, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("wants"), "anchor": [AX - 0.4, 2.0, -4.0], "distance": 3.8, "yaw": 12, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-12, 0], "out": "dissolve"},
    {"start": S("chief"), "anchor": [BX - 1.4, 1.0, -6.2], "distance": 8, "yaw": 12, "pitch": 30, "frameY": 0.0, "zoom": 6, "pan": [-12, 0]},
    {"start": S("hunters"), "anchor": [BX, 1.4, -3.0], "distance": 11, "yaw": -8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("cages"), "anchor": [BX, 0.5, -6.4], "distance": 7.0, "yaw": 6, "pitch": 32, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("charge"), "anchor": [BX, 1.0, -3.8], "distance": 8.5, "yaw": -10, "pitch": 14, "frameY": 0.0, "zoom": 7, "pan": [12, 0]},
    {"start": S("napoleon"), "target": "nap", "headWidth": 0.2, "yaw": 10, "pitch": 6, "zoom": 6, "pan": [-12, 0]},
    {"start": S("legs"), "anchor": [BX, 1.0, -1.8], "distance": 4.6, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [CX, 1.2, -4], "distance": 9.5, "yaw": 10, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("tothem"), "anchor": [CX + 0.2, 1.0, -3.0], "distance": 6.0, "yaw": -10, "pitch": 12, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("feeding"), "target": "farmer", "headWidth": 0.2, "yaw": 10, "pitch": 6, "zoom": 6, "pan": [-10, 0], "out": "dissolve"},
    {"start": S("runs"), "anchor": [DX - 0.6, 1.4, -3.6], "distance": 10, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-14, 0]},
    {"start": S("some"), "anchor": [CAR[0] - 0.4, 1.3, CAR[2] + 1.2], "distance": 7, "yaw": -10, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("man"), "anchor": [CAR[0] + 1.6, 1.3, CAR[2] + 1.2], "distance": 9, "yaw": 6, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [24, 0]},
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
