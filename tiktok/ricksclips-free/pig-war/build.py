"""Writes short.json for "The Pig War" (1859) from audio/words.json.
Locations: H x=140 hook standoff, A x=0 potato patch, B x=70 soldiers + warships,
C x=-70 night: the claim and the admiral, D x=-140 the joint camp, E x=-210 the grave.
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


PIG_H = 0.8


def trot(id_, t0, to, over, hop=0.06, step=0.2):
    act(t0, id_, to=to, over=over)
    k = 0
    while k * step < over - 0.05:
        act(t0 + k * step, id_, hop=hop); k += 1


def sea(x0):
    props.append({"type": "box", "pos": [x0, 0, -40], "size": [120, 0.04, 52], "texture": "textures/water.jpg", "repeat": [14, 6]})


def fir(x, z, s=2.0): props.append({"type": "tree", "pos": [x, 0, z], "scale": s, "color": "#3f6e50"})


def potatoes(x0, z0):
    for i in range(4):
        for j in range(3): props.append({"type": "tree", "pos": [x0 + i * 0.5, -0.12, z0 - j * 0.45], "scale": 0.16, "color": "#5f9a4a"})


def armies(x0, pig=True, prefix="h"):
    """Americans on the left, redcoats on the right, cannons facing each other."""
    for k, (p, dx, dz) in enumerate((("pickett", -1.9, -3.0), ("usA", -2.6, -3.7), ("usB", -1.3, -4.1))):
        ch("%sus%d" % (prefix, k), p, [x0 + dx, 0, dz], face="shouting")
    for k, (p, dx, dz) in enumerate((("rmA", 1.9, -3.0), ("rmB", 2.6, -3.7), ("rmA", 1.3, -4.1))):
        ch("%srm%d" % (prefix, k), p, [x0 + dx, 0, dz], face="shouting", flip=True)
    ch(prefix + "canL", "cannon", [x0 - 1.25, 0, -2.4], h=0.9, idle=False)
    ch(prefix + "canR", "cannon", [x0 + 1.25, 0, -2.4], h=0.9, idle=False, flip=True)


T = {k: at(*v) for k, v in {
    "hook": ("Two countries",), "over": ("over one pig",), "june": ("June",), "farmer": ("An American farmer",), "pig": ("a British pig",),
    "shoots": ("He shoots it",), "offers": ("He offers",), "want": ("The British want",), "america": ("America sends",),
    "britain": ("Britain sends",), "cannons": ("Cannons aim",), "yousee": ("You see",), "excuse": ("The pig was",),
    "admiral": ("And the British admiral",), "stayed": ("So both armies",), "twelve": ("For twelve",), "sports": ("They even",),
    "only": ("The only casualty",), "was": ("was the pig",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: the hook, two armies and a pig in the middle
HX = 140
sea(HX); fir(HX - 8, -10); fir(HX + 8, -11, 2.3)
armies(HX)
ch("hpig", "pig", [HX - 0.7, 0, -1.9], h=PIG_H, idle=False)
trot("hpig", -0.2, [HX + 0.4, 0, -1.9], 1.9)
for id_ in ("hcanL", "hcanR"): act(0.2, id_, shake=0.4)
act(t("over"), "hpig", hop=0.3)
for k in range(3): act(t("over") + 0.1, "hus%d" % k, face="confused"); act(t("over") + 0.15, "hrm%d" % k, face="confused")

# ---------------------------------------------------------------- A: the potato patch
AX = 0
sea(AX); fir(AX - 9, -11); fir(AX + 9, -12, 2.4)
props += [{"type": "house", "pos": [AX - 4.2, 0, -7.5], "size": [3.2, 2.4, 3], "color": "#a07850", "roof": "#5a3a2a"},
          {"type": "model", "file": "models/fence.glb", "pos": [AX + 1.5, 0, -6.6], "height": 1.1}]
potatoes(AX - 0.6, -3.6)
ch("cut", "cutlar", [AX - 1.6, 0, -2.8])
ch("apig", "pig", [AX + 0.3, 0, -3.0], h=PIG_H, idle=False, flip=True)
ch("apigd", "pigdead", [AX + 0.3, -2.0, -3.0], h=0.75, idle=False)
for j in range(8): act(t("june") + j * 0.45, "apig", shake=0.25)
act(t("pig") + 0.1, "cut", face="shouting", pose={"armL": 120, "armR": -120})
act(t("shoots"), "cut", pose={"armR": -90, "armL": 0})
act(t("shoots") + 0.15, "apig", hop=0.5)
act(t("shoots") + 0.45, "apig", to=[AX + 0.3, -2.0, -3.0], over=0.03); act(t("shoots") + 0.45, "apigd", to=[AX + 0.3, -0.12, -3.0], over=0.03)
act(t("shoots") + 0.5, "cut", face="nervous", pose={"armR": 0})
ch("grif", "griffin", [AX + 6, 0, -3.0], face="shouting", flip=True)
act(t("shoots") + 0.3, "grif", to=[AX + 1.7, 0, -3.0], walk=True, over=0.8)
act(t("offers"), "cut", face="happy", pose={"armR": -70})
act(t("want"), "grif", face="shouting", pose={"armL": 140}, shake=0.6)
act(t("want") + 0.3, "cut", face="shocked", pose={"armR": 0})

# ---------------------------------------------------------------- B: soldiers land, warships arrive
BX = 70
sea(BX); fir(BX - 9, -10.5)
for k in range(6):
    p = ("pickett", "usA", "usB")[k % 3]; z0 = -2.8 - (k // 3) * 1.0
    ch("bus%d" % k, p, [BX - 9 - k * 0.9, 0, z0], face="shouting")
    act(t("america") - 0.3, "bus%d" % k, to=[BX - 1.9 - (k % 3) * 0.7, 0, z0], walk=True, over=1.4)
for k in range(5):
    x0 = BX - 6 + k * 3.4; z0 = -15 - (k % 2) * 4
    ch("ship%d" % k, "warship", [x0 + 30, 0.03, z0], h=6.5, idle=False)
    act(t("britain") - 0.6 + 0.12 * k, "ship%d" % k, to=[x0, 0.03, z0], over=1.4)
ch("bcanL", "cannon", [BX - 1.1, 0, -2.0], h=0.9, idle=False)
ch("bcanR", "cannon", [BX + 1.1, 0, -2.0], h=0.9, idle=False, flip=True)
for k, (p, x) in enumerate((("rmA", BX + 1.9), ("rmB", BX + 2.5))): ch("brm%d" % k, p, [x, 0, -2.8 - 0.6 * k], face="shouting", flip=True)
act(t("cannons"), "bcanL", hop=0.2); act(t("cannons") + 0.2, "bcanR", hop=0.2)

# ---------------------------------------------------------------- C: night, the island both claim, the admiral says no
CX = -70
sea(CX); fir(CX - 8, -10.5); fir(CX + 8, -11, 2.2)
ch("cpk", "pickett", [CX - 1.3, 0, -3.2], face="shouting")
ch("cbay", "baynes", [CX + 1.3, 0, -3.2], face="shouting", flip=True)
act(t("yousee") + 0.2, "cpk", pose={"armR": -100}); act(t("yousee") + 0.5, "cbay", pose={"armL": 100})
ch("cpig", "pigdead", [CX, -0.12, -2.6], h=0.75, idle=False)
act(t("excuse"), "cpk", face="confused", pose={"armR": 0}); act(t("excuse"), "cbay", face="confused", pose={"armL": 0})
act(t("admiral"), "cbay", face="nervous", shake=0.8)
act(t("admiral") + 1.1, "cbay", face="happy", pose={"armL": 140, "armR": -140})

# ---------------------------------------------------------------- D: twelve years of joint camp and sports days
DX = -140
sea(DX); fir(DX - 9, -11); fir(DX + 9, -12, 2.4)
props += [{"type": "house", "pos": [DX - 6, 0, -9], "size": [3, 2.2, 2.6], "color": "#e6dcc4", "roof": "#3f5a8a"},
          {"type": "house", "pos": [DX + 6, 0, -9], "size": [3, 2.2, 2.6], "color": "#e6dcc4", "roof": "#a8343a"}]
RUN = [("pickett", -3.0), ("rmA", -1.0), ("usA", 1.0), ("rmB", 3.0)]
for k, (p, dx) in enumerate(RUN):
    ch("dr%d" % k, p, [DX + dx * 0.6 - 2.5, 0, -2.6 - k * 0.5], face="happy")
    act(t("sports") - 0.1, "dr%d" % k, to=[DX + dx * 0.6 + 2.8 + 0.4 * (k % 2), 0, -2.6 - k * 0.5], walk=True, over=1.3)
for k in range(4): act(t("twelve") + 0.1 * k, "dr%d" % k, hop=0.25)

# ---------------------------------------------------------------- E: the only casualty
EX = -210
sea(EX); fir(EX - 7, -10.5); fir(EX + 7, -11.5, 2.2)
ch("etomb", "tomb", [EX, 0, -4.0], h=1.3, idle=False)
ch("epig", "pigdead", [EX - 0.2, -0.12, -3.0], h=0.75, idle=False)
for k, (p, dx, fl) in enumerate((("pickett", -1.1, False), ("usA", -1.7, False), ("rmA", 1.1, True), ("rmB", 1.7, True))):
    ch("em%d" % k, p, [EX + dx, 0, -3.8 - 0.3 * (k % 2)], face="nervous", flip=fl)
act(t("was"), "etomb", hop=0.1)

# ---------------------------------------------------------------- shots
shots = [
    {"start": 0, "anchor": [HX, 1.0, -3.0], "distance": 12.5, "yaw": 6, "pitch": 8, "frameY": 0.0, "zoom": 8, "pan": [-10, 4]},
    {"start": S("over"), "anchor": [HX + 0.4, 0.5, -1.9], "distance": 3.6, "yaw": -10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("june"), "anchor": [AX - 1, 1.6, -5], "distance": 13, "yaw": 10, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("farmer"), "anchor": [AX - 0.5, 0.9, -3.0], "distance": 7.0, "yaw": -4, "pitch": 10, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("shoots"), "anchor": [AX - 0.5, 0.9, -3.0], "distance": 7.0, "yaw": 4, "pitch": 10, "frameY": 0.0, "zoom": 5, "pan": [-10, 0]},
    {"start": S("offers"), "anchor": [AX + 0.05, 1.1, -2.9], "distance": 9.0, "yaw": 0, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [10, 0]},
    {"start": S("want"), "target": "grif", "headWidth": 0.22, "yaw": 10, "pitch": 6, "zoom": 6, "pan": [-10, 0], "out": "dissolve"},
    {"start": S("america"), "anchor": [BX - 3.2, 1.3, -3.2], "distance": 9, "yaw": 8, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [-12, 0]},
    {"start": S("britain"), "anchor": [BX + 1, 3.0, -16], "distance": 16, "yaw": -6, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("cannons"), "anchor": [BX + 0.2, 0.9, -2.6], "distance": 9.5, "yaw": 6, "pitch": 8, "frameY": 0.0, "zoom": 6, "pan": [-10, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "anchor": [CX, 1.2, -3.0], "distance": 8.5, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 4]},
    {"start": S("excuse"), "anchor": [CX, 0.4, -2.6], "distance": 3.4, "yaw": -8, "pitch": 14, "frameY": 0.0, "zoom": 6, "pan": [10, 0]},
    {"start": S("admiral"), "target": "cbay", "headWidth": 0.22, "yaw": -10, "pitch": 6, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("stayed"), "anchor": [DX, 1.6, -5], "distance": 13, "yaw": 8, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-12, 0]},
    {"start": S("sports"), "anchor": [DX + 0.6, 1.1, -3.4], "distance": 8, "yaw": -8, "pitch": 6, "frameY": 0.0, "zoom": 5, "pan": [14, 0], "out": "dissolve"},
    {"start": S("only"), "anchor": [EX, 1.1, -3.6], "distance": 9, "yaw": 6, "pitch": 8, "frameY": 0.0, "zoom": 5, "pan": [-10, 4]},
    {"start": S("was"), "anchor": [EX - 0.1, 0.5, -3.0], "distance": 3.6, "yaw": -6, "pitch": 12, "frameY": 0.0, "zoom": 6, "pan": [8, 0]},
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
    "backdrop": {"image": "bg/sanjuan.jpg"},
    "ink": {"set": 4},
    "characters": chars,
    "props": props,
    "actions": sorted(acts, key=lambda a: a["t"]),
    "shots": shots,
    "end": round(END, 2),
}
json.dump(spec, open(os.path.join(HERE, "short.json"), "w"), indent=1)
print("short.json: %d characters, %d props, %d actions, %d shots, %.2f s" % (len(chars), len(props), len(acts), len(shots), END))
