"""Writes short.json for "The Dead Jockey" (Frank Hayes, Belmont Park 1923) from audio/words.json.
Locations: H x=140 hook, A x=0 Belmont / the stable hand, B x=70 the slump, C x=-70 the fence and the win,
D x=-140 night: stewards find him dead, E x=-210 night: the horse never raced again.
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


HH = 2.4          # horse cutout height (with rider headroom)


def track(x0):
    """Dirt track along x, white rail behind it, grandstand far behind."""
    props.append({"type": "box", "pos": [x0, 0, -4.2], "size": [150, 0.03, 5.6], "texture": "textures/sand.jpg", "repeat": [40, 2]})
    props.append({"type": "box", "pos": [x0, 1.0, -7.4], "size": [150, 0.09, 0.09], "color": "#f4f1e8"})
    for k in range(-14, 15): props.append({"type": "post", "pos": [x0 + k * 2.2, 0, -7.4], "h": 1.0, "color": "#f4f1e8"})


def gallop(id_, t0, t1, period=0.3, h=0.09):
    t = t0
    while t < t1: act(t, id_, hop=h); t += period


def run(ids, t0, a, b, over):
    """Move one or more same-path horses from x a to x b (keeping each one's y and z)."""
    for id_, y, z in ids: act(t0, id_, to=[b, y, z], over=over)


T = {k: at(*v) for k, v in {
    "hook": ("A jockey",), "dead": ("while dead",), "ny": ("New York",), "belmont": ("Belmont Park",),
    "stable": ("A stable hand",), "odds": ("on a",), "halfway": ("Halfway",), "slumps": ("he slumps",),
    "but": ("But he",), "passes": ("His horse passes",), "jumps": ("jumps the",), "wins": ("and wins",),
    "yousee": ("You see",), "heart": ("his heart",), "when": ("When they",), "gone": ("already gone",),
    "never": ("The horse never",), "people": ("People called",), "death": ("Sweet Kiss",)}.items()}
t = lambda k: T[k][1]
S = lambda k: T[k][0]
END = words[-1]["t1"] + 1.0

# ---------------------------------------------------------------- H: hook - the dead jockey is already galloping, rivals behind
HX = 140
track(HX)
ch("hstand", "stand", [HX, 0, -15], h=5.0, idle=False)
ch("hs", "horseSlump", [HX - 2.2, 0, -3.4], h=HH, idle=False)
act(0, "hs", to=[HX - 0.6, 0, -3.4], over=t("dead") + 0.1); gallop("hs", 0, t("ny"))
for k, (p, dx, dz) in enumerate([("rivalA", -3.6, -5.0), ("rivalB", -4.6, -4.4), ("rivalC", -5.4, -5.6)]):
    ch("hr%d" % k, p, [HX + dx, 0, dz], h=HH, idle=False)
    act(0, "hr%d" % k, to=[HX + dx + 1.4, 0, dz], over=2.0); gallop("hr%d" % k, 0.1 * k, t("ny"))
for k, (p, dx) in enumerate([("townA", -1.8), ("clerk", -0.6), ("farmwife", 0.6), ("townD", 1.8)]):
    ch("hc%d" % k, p, [HX + dx, 0, -8.6], face="shocked")
    act(0.1, "hc%d" % k, pose={"armL": 150, "armR": -150}, shake=1.6)

# ---------------------------------------------------------------- A: Belmont Park, the stable hand and his long-shot horse
AX = 0
track(AX)
ch("stand", "stand", [AX, 0, -15], h=5.0, idle=False)
for k, (p, dx) in enumerate([("rivalA", -3.0), ("rivalB", -1.0), ("rivalC", 3.0)]):
    ch("ar%d" % k, p, [AX + dx, 0, -4.6 - 0.3 * k], h=HH, idle=False)
ch("ahorse", "horse", [AX + 1.0, 0, -4.0], h=HH, idle=False)
ch("hayes", "hayes", [AX + 0.1, 0, -2.6], face="nervous")
act(t("stable") + 0.2, "hayes", pose={"armR": -100}); act(t("odds"), "hayes", face="happy", hop=0.15, pose={"armR": -150})
ch("bettor", "townB", [AX + 2.4, 0, -2.4], flip=True)
act(t("odds") + 0.2, "bettor", face="confused", pose={"armL": 60})

# ---------------------------------------------------------------- B: the race - he slumps but stays in the saddle
BX = 70
track(BX)
ch("bstand", "stand", [BX, 0, -15], h=5.0, idle=False)
RED = [("bup", 0, -3.4), ("bsl", -8, -3.4)]
ch("bup", "horseUp", [BX - 3.0, 0, -3.4], h=HH, idle=False); ch("bsl", "horseSlump", [BX - 3.0, -8, -3.4], h=HH, idle=False)
dur = t("passes") - t("halfway") + 0.4
run(RED, t("halfway") - 0.2, BX - 3.0, BX + 1.0, dur)
gallop("bup", t("halfway") - 0.2, t("slumps")); gallop("bsl", t("slumps"), t("passes"))
# swap at the slump word: both ride the same path, only y changes
sx = BX - 3.0 + 4.0 * (t("slumps") + 0.1 - t("halfway") + 0.2) / dur
act(t("slumps") + 0.1, "bup", to=[BX + 1.0, -8, -3.4], over=0.02)
act(t("slumps") + 0.1, "bsl", to=[sx, 0, -3.4], over=0.02); act(t("slumps") + 0.13, "bsl", to=[BX + 1.0, 0, -3.4], over=dur - (t("slumps") + 0.13 - t("halfway") + 0.2))
for k, (p, dx, dz) in enumerate([("rivalA", -1.6, -5.0), ("rivalB", 0.4, -4.6), ("rivalC", -0.6, -5.6)]):
    ch("br%d" % k, p, [BX + dx - 3, 0, dz], h=HH, idle=False)
    act(t("halfway") - 0.2, "br%d" % k, to=[BX + dx + 1, 0, dz], over=dur); gallop("br%d" % k, t("halfway") - 0.2 + 0.08 * k, t("passes"))

# ---------------------------------------------------------------- C: passes everyone, jumps the last fence, wins
CX = -70
track(CX)
ch("cstand", "stand", [CX + 6, 0, -15], h=5.0, idle=False)
ch("hedge", "hedge", [CX + 1.0, 0, -3.0], h=1.0, idle=False)
ch("cs", "horseSlump", [CX - 4.0, 0, -3.6], h=HH, idle=False)
for k, (p, dx, dz) in enumerate([("rivalA", -2.6, -4.6), ("rivalB", -1.8, -5.2), ("rivalC", -3.4, -5.6)]):
    ch("cr%d" % k, p, [CX + dx, 0, dz], h=HH, idle=False)
    act(t("passes") - 0.2, "cr%d" % k, to=[CX + dx + 2.2, 0, dz], over=t("wins") - t("passes") + 0.8); gallop("cr%d" % k, t("passes") - 0.2, t("yousee"))
act(t("passes") - 0.2, "cs", to=[CX - 0.4, 0, -3.6], over=t("jumps") - t("passes") + 0.25); gallop("cs", t("passes") - 0.2, t("jumps") + 0.05)
act(t("jumps") + 0.1, "cs", to=[CX + 2.6, 0, -3.6], over=0.55); act(t("jumps") + 0.1, "cs", hop=1.0)
act(t("jumps") + 0.7, "cs", to=[CX + 6.0, 0, -3.6], over=1.2); gallop("cs", t("jumps") + 0.7, t("yousee"))
props.append({"type": "post", "pos": [CX + 5.0, 0, -1.4], "h": 2.4, "color": "#d8423a"})
for k, (p, dx) in enumerate([("townA", 3.6), ("clerk", 4.6), ("farmwife", 5.8), ("townD", 6.8), ("farmer", 7.8)]):
    ch("cc%d" % k, p, [CX + dx, 0, -8.6], face="happy")
    act(t("wins") + 0.05 * k, "cc%d" % k, hop=0.3, pose={"armL": 150, "armR": -150})

# ---------------------------------------------------------------- D: night - his heart had stopped
DX = -140
track(DX)
ch("dstand", "stand", [DX, 0, -15], h=5.0, idle=False)
ch("ds", "horseSlump", [DX + 0.4, 0, -4.0], h=HH, idle=False)
ch("stw", "steward", [DX - 5.0, 0, -2.6]); ch("stw2", "townC", [DX - 6.0, 0, -3.0])
act(t("when"), "stw", to=[DX - 1.2, 0, -2.6], walk=True, over=1.0); act(t("when") + 0.1, "stw2", to=[DX - 2.2, 0, -3.0], walk=True, over=1.0)
act(t("when") + 0.6, "stw", face="happy", pose={"armR": -120}); act(t("when") + 0.6, "stw2", face="happy", pose={"armL": 140})
act(t("gone") - 0.15, "stw", face="shocked", pose={"armL": 150, "armR": -150}, shake=0.8); act(t("gone") - 0.1, "stw2", face="shocked", pose={"armL": 150, "armR": -150})

# ---------------------------------------------------------------- E: night - the horse never raced again
EX = -210
track(EX)
ch("estand", "stand", [EX, 0, -15], h=5.0, idle=False)
ch("eh", "horse", [EX, 0, -4.2], h=HH, idle=False)

# ---------------------------------------------------------------- shots
SH = lambda x, z: [x + 0.6, 1.45, z]      # the slumped rider's head on a horse at (x, z)
shots = [
    {"start": 0, "anchor": [HX - 1.6, 1.4, -4.4], "distance": 9.0, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-14, 0]},
    {"start": S("dead"), "anchor": SH(HX - 0.6, -3.4), "distance": 3.6, "yaw": -10, "pitch": 4, "frameY": 0.05, "zoom": 6, "pan": [10, 0], "out": "dissolve"},
    {"start": S("ny"), "anchor": [AX, 2.2, -8], "distance": 15, "yaw": 6, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-12, 4]},
    {"start": S("stable"), "target": "hayes", "headWidth": 0.2, "yaw": 10, "pitch": 4, "zoom": 6, "pan": [-10, 0]},
    {"start": S("odds"), "anchor": [AX + 1.2, 1.2, -3.4], "distance": 7.0, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [10, 0], "out": "dissolve"},
    {"start": S("halfway"), "anchor": [BX - 1.2, 1.3, -4.2], "distance": 8.5, "yaw": 6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [-14, 0]},
    {"start": S("slumps"), "anchor": SH(BX - 1.35, -3.4), "distance": 4.6, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-24, 0]},
    {"start": S("but"), "anchor": [BX + 0.4, 1.2, -4.0], "distance": 7.5, "yaw": 10, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-12, 0], "out": "dissolve"},
    {"start": S("passes"), "anchor": [CX - 1.4, 1.2, -4.2], "distance": 8.5, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [14, 0]},
    {"start": S("jumps"), "anchor": [CX + 1.4, 1.6, -3.4], "distance": 7.5, "yaw": 8, "pitch": 2, "frameY": 0.0, "zoom": 6, "pan": [-10, 6]},
    {"start": S("wins"), "anchor": [CX + 5.6, 1.4, -5.0], "distance": 9.0, "yaw": -8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [12, 0], "out": "dissolve"},
    {"start": S("yousee"), "anchor": SH(DX + 0.4, -4.0), "distance": 4.0, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 6, "pan": [-10, 0]},
    {"start": S("when"), "anchor": [DX - 0.6, 1.2, -3.4], "distance": 8.0, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 5, "pan": [12, 0]},
    {"start": S("gone"), "target": "stw", "headWidth": 0.22, "yaw": 10, "pitch": 4, "zoom": 6, "pan": [-10, 0], "out": "dissolve"},
    {"start": S("never"), "anchor": [EX, 1.2, -4.2], "distance": 9.0, "yaw": -6, "pitch": 4, "frameY": 0.0, "zoom": 4, "pan": [10, 0]},
    {"start": S("people"), "anchor": [EX + 0.6, 1.8, -4.2], "distance": 5.0, "yaw": 8, "pitch": 4, "frameY": 0.0, "zoom": 7, "pan": [-8, 0]},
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
