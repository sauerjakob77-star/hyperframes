"""Writes short.json for "The Exploding Whale" (1970) from audio/words.json.
Locations: H x=140 hook, A x=0 the beach (dynamite, warning, blast, chunk rain),
C x=-70 night: gulls fled, whale still there, D x=-140 night: the crushed car.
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


N_CH = [0]


def chunk(t0, land, h=0.42, drop=9, over=0.7):
    """A whale chunk falls from the sky at t0 and lands (small bounce) at `land`; hidden underground until then."""
    i = N_CH[0]; N_CH[0] += 1; id_ = "ch%d" % i
    ch(id_, "blubberA" if i % 2 else "blubberB", [land[0], -4, land[2]], h=h, idle=False, flip=bool(i % 3 == 0))
    if t0 > -0.5:
        act(t0 - 0.04, id_, to=[land[0], land[1] + drop, land[2]], over=0.03)
        act(t0, id_, to=list(land), over=over, ease=0.1)
    else:
        act(-1, id_, to=list(land), over=over, ease=0.1)
    act(t0 + over, id_, hop=0.12)
    return id_


def beach(x0, z_sea=-16):
    props.append({"type": "box", "pos": [x0, 0, z_sea - 26], "size": [140, 0.04, 52], "texture": "textures/water.jpg", "repeat": [16, 6]})


def blast_at(id_, pos, t0, h=7.5, hold=1.6):
    ch(id_, "blast", [pos[0], -12, pos[2]], h=h, idle=False)
    act(t0 - 0.03, id_, to=list(pos), over=0.03); act(t0, id_, shake=hold)
    act(t0 + hold, id_, to=[pos[0], -12, pos[2]], over=0.05)


T = {k: at(*v) for k, v in {
    "hook": ("They blew up",), "rained": ("and it rained",), "nov": ("November",), "whale8": ("An eight-ton",),
    "highway": ("The highway",), "dyn": ("half a ton",), "warns": ("One man warns",), "much": ("that's way",),
    "ignore": ("They ignore",), "hundreds": ("Hundreds",), "boom": ("Boom",), "chunks": ("Whale chunks",),
    "runs": ("Everyone runs",), "yousee": ("You see",), "gulls": ("tiny pieces",), "fled": ("But the seagulls",),
    "most": ("And most",), "man": ("And the man",), "car": ("His brand-new",), "crushed": ("crushed by",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook - the blast is up, whale rains on the crowd
HX = 140
beach(HX)
ch("hwhale", "whale", [HX + 1.0, 0, -11], h=2.4, idle=False)
blast_at("hblast", [HX + 1.0, 0, -10.6], -0.5, h=8.0, hold=3.0)
HC = [("umen", -1.4, -3.4), ("townD", -0.4, -3.9), ("clerk", 0.8, -3.5), ("farmwife", 1.7, -4.2)]
for k, (p, dx, dz) in enumerate(HC):
    ch("hc%d" % k, p, [HX + dx, 0, dz], face="shocked", flip=dx > 0)
    act(0, "hc%d" % k, pose={"armL": 150, "armR": -150}, shake=1.4)
for k in range(9):
    chunk(-0.9 + 0.22 * k, [HX - 2.0 + (k * 0.53) % 4.2, 0, -2.6 - (k % 3) * 0.6], drop=7 + (k % 3), over=1.0 + 0.1 * (k % 2))
for k in range(5): chunk(t("rained") + 0.05 + 0.12 * k, [HX - 1.6 + k * 0.6, 0, -3.0 - (k % 2) * 0.5], drop=7)
act(t("rained") + 0.3, "hc0", to=[HX - 3.4, 0, -3.0], walk=True, over=0.9)
act(t("rained") + 0.35, "hc2", to=[HX + 3.0, 0, -3.0], walk=True, over=0.9)

# ---------------------------------------------------------------- A: the beach in daylight, dynamite, the warning, the blast
AX = 0
beach(AX)
WH = [AX, 0, -9.0]
ch("whale", "whale", WH, h=2.4, idle=False)
for k in range(6): props.append({"type": "box", "pos": [AX - 3.6 + (k % 3) * 0.55, 0.25 + 0.5 * (k // 3), -6.4], "size": [0.5, 0.5, 0.5], "color": "#b8403a"})
ch("thorn", "thornton", [AX - 2.6, 0, -4.6])
ch("plunger", "plunger", [AX - 1.7, 0, -4.0], h=0.6, idle=False)
ch("wkA", "workerA", [AX - 6.5, 0, -6.0]); ch("wkB", "workerB", [AX - 7.4, 0, -6.6])
act(t("highway") - 0.2, "wkA", to=[AX - 1.6, 0, -7.0], walk=True, over=1.6); act(t("highway") - 0.1, "wkB", to=[AX - 2.4, 0, -7.6], walk=True, over=1.6)
act(t("highway") + 0.3, "thorn", face="happy", pose={"armR": -120})
ch("umen", "umen", [AX + 2.2, 0, -4.2], flip=True)
act(t("warns"), "umen", face="shouting", pose={"armL": 130}, shake=0.5)
act(t("much"), "umen", face="nervous", pose={"armL": 150, "armR": -150})
act(t("ignore"), "thorn", face="happy", pose={"armR": 0, "armL": 60}); act(t("ignore") + 0.4, "umen", face="confused", pose={"armL": 0, "armR": 0})
CROWD = [("townA", 3.4, -3.0), ("townB", 4.3, -3.6), ("townC", 5.2, -2.8), ("clerk", 6.1, -3.5), ("townD", 3.9, -4.6), ("farmer", 5.6, -4.8), ("farmwife", 6.8, -4.3), ("cutlar", 7.4, -3.0)]
for k, (p, dx, dz) in enumerate(CROWD):
    ch("cr%d" % k, p, [AX + dx + 8, 0, dz], face="happy", flip=True)
    act(t("hundreds") - 0.6 + 0.06 * k, "cr%d" % k, to=[AX + dx, 0, dz], walk=True, over=1.3)
act(t("boom") - 0.25, "thorn", pose={"armR": -30}, face="shouting"); act(t("boom") - 0.2, "plunger", to=[AX - 1.7, -0.25, -4.0], over=0.15)
blast_at("blast", [AX, 0, -8.6], t("boom"), h=8.0, hold=2.0)
for k, (p, dx, dz) in enumerate(CROWD): act(t("boom") + 0.2 + 0.03 * k, "cr%d" % k, face="shocked", pose={"armL": 150, "armR": -150})
act(t("boom") + 0.25, "umen", face="shocked"); act(t("boom") + 0.25, "thorn", face="shocked")
for k in range(14):
    chunk(t("chunks") - 0.3 + 0.13 * k, [AX + 2.8 + (k * 0.61) % 5.0, 0, -2.6 - (k % 4) * 0.7], drop=9, over=0.8)
for k, (p, dx, dz) in enumerate(CROWD):
    act(t("runs") + 0.04 * k, "cr%d" % k, to=[AX + dx + (6 if k % 2 else -9), 0, dz + 1.0], walk=True, over=1.2)

# ---------------------------------------------------------------- C: night - the gulls fled, the whale is still there
CX = -70
beach(CX)
ch("cwhale", "whale", [CX, 0, -6.0], h=2.4, idle=False)
ch("cthorn", "thornton", [CX - 3.6, 0, -3.6], face="confused")
for k in range(5):
    gp = [CX - 2.0 + k * 1.0, 0.0, -3.6 - (k % 2) * 0.5]
    ch("gull%d" % k, "gull", gp, h=0.5, idle=False, flip=k % 2 == 1)
    act(t("gulls") + 0.3 * k % 0.8, "gull%d" % k, hop=0.15)
    act(t("fled") + 0.15 + 0.08 * k, "gull%d" % k, to=[gp[0] + (8 if k % 2 == 0 else -8), 6.5, gp[2] - 4], over=1.2)
act(t("most"), "cthorn", face="shocked", pose={"armL": 140, "armR": -140})

# ---------------------------------------------------------------- D: night - the brand-new car
DX = -140
beach(DX)
CAR = [DX + 0.8, 0, -4.4]
ch("car", "car", CAR, h=1.4, idle=False)
ch("carx", "carcrushed", [CAR[0], -6, CAR[2]], h=1.4, idle=False)
ch("dumen", "umen", [DX - 1.4, 0, -3.6])
act(t("car"), "dumen", face="happy", pose={"armR": -100})
big = "bigchunk"; ch(big, "blubberA", [CAR[0], -6, CAR[2] + 0.1], h=0.9, idle=False)
act(t("crushed") - 0.45, big, to=[CAR[0], 9, CAR[2] + 0.1], over=0.03); act(t("crushed") - 0.4, big, to=[CAR[0], 0.8, CAR[2] + 0.1], over=0.4, ease=0.1)
act(t("crushed") - 0.02, big, to=[CAR[0], -6, CAR[2] + 0.1], over=0.02)
act(t("crushed") - 0.02, "car", to=[CAR[0], -6, CAR[2]], over=0.02); act(t("crushed") - 0.02, "carx", to=list(CAR), over=0.02)
act(t("crushed"), "carx", shake=0.5)
act(t("crushed") + 0.1, "dumen", face="shocked", pose={"armL": 150, "armR": -150}, shake=1.2)

# ---------------------------------------------------------------- shots (median ~1.2 s, the skill's pacing)
shots = [
    {"start": 0, "anchor": [HX + 0.2, 1.6, -4.2], "distance": 9.5, "yaw": 6, "pitch": 4, "frameY": 0.0, "zoom": 8, "pan": [-10, 6]},
    {"start": S("rained"), "anchor": [HX, 0.7, -3.2], "distance": 5.0, "yaw": -12, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("nov"), "anchor": [AX + 0.6, 1.4, -8], "distance": 17, "yaw": 10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("whale8"), "anchor": [AX + 0.8, 1.0, -9.0], "distance": 10, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 6, "pan": [12, 0]},
    {"start": S("highway"), "anchor": [AX - 2.6, 1.2, -5.6], "distance": 8.5, "yaw": 10, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("dyn"), "anchor": [AX - 2.9, 0.7, -6.0], "distance": 6.5, "yaw": -8, "pitch": 12, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("warns"), "target": "umen", "headWidth": 0.22, "yaw": -12, "pitch": 6, "zoom": 6, "pan": [10, 0]},
    {"start": S("ignore"), "target": "thorn", "headWidth": 0.22, "yaw": 12, "pitch": 6, "zoom": 6, "pan": [-10, 0]},
    {"start": S("hundreds"), "anchor": [AX + 4.4, 1.2, -3.8], "distance": 9, "yaw": -6, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("boom"), "anchor": [AX + 1.0, 2.6, -7.0], "distance": 15, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 8, "pan": [-10, 8]},
    {"start": S("chunks"), "anchor": [AX + 5.0, 1.0, -3.6], "distance": 8.0, "yaw": -8, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("runs"), "anchor": [AX + 4.0, 1.1, -3.0], "distance": 10, "yaw": 6, "pitch": 6, "frameY": 0.0, "zoom": 4, "pan": [-12, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [CX, 1.0, -5.0], "distance": 10, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 4]},
    {"start": S("gulls"), "anchor": [CX, 0.5, -3.8], "distance": 5.5, "yaw": -8, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("fled"), "anchor": [CX, 2.2, -5.0], "distance": 10, "yaw": 6, "pitch": -2, "frameY": 0.0, "zoom": 4, "pan": [0, 14]},
    {"start": S("most"), "anchor": [CX - 1.6, 1.1, -5.0], "distance": 12, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [10, 0], "out": "dissolve"},
    {"start": S("man"), "target": "dumen", "headWidth": 0.22, "yaw": 10, "pitch": 6, "zoom": 6, "pan": [-10, 0]},
    {"start": S("car"), "anchor": [DX - 0.3, 1.0, -4.0], "distance": 9.0, "yaw": -4, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [-8, 0]},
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
    "ground": {"texture": "textures/sand.jpg", "repeat": [300, 300], "size": 600},
    "backdrop": {"image": "bg/oregon.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
