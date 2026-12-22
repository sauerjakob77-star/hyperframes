"""Writes short.json for "The Dancing Plague" from audio/words.json.
Locations (one world, 60+ units apart):
  A  x=0     Strasbourg street, the first dancer, the crowd grows
  C  x=-60   guildhall square: the council and the doctor
  B  x=70    the wooden stage at the horse fair: band + dancing crowd
  D  x=-130  the St. Vitus shrine
"""
import json, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
words = json.load(open(os.path.join(HERE, "audio/words.json")))["words"]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
W = [norm(w["w"]) for w in words]


def at(phrase, n=1):
    """index of the n-th occurrence of a phrase -> 'w:i' (and its time)."""
    p = [norm(x) for x in phrase.split()]; hits = [i for i in range(len(W)) if W[i:i + len(p)] == p]
    i = hits[n - 1]; return "w:%d" % i, words[i]["t0"]


R = random.Random(1518)
chars, acts = [], []


def ch(id_, puppet, pos, face="default", h=1.8, flip=False):
    chars.append({"id": id_, "puppet": "puppets/" + puppet, "pos": pos, "height": h, "face": face, **({"flip": True} if flip else {})})


def act(t, who, **kw): acts.append({"t": round(t, 3), "who": who, **kw})


def dance(who, t0, t1, beat=0.2586, wild=1.0, face=None):
    """Alternating arm swings, leg kicks, head and body sway, the odd hop."""
    if face: act(t0, who, face=face)
    k = R.randint(0, 3); t = t0
    while t < t1:
        s = 1 if k % 2 else -1
        act(t, who, ease=0.11, pose={"armL": (60 + R.uniform(10, 90) * wild) if s > 0 else R.uniform(10, 40), "armR": -(R.uniform(10, 40) if s > 0 else 60 + R.uniform(10, 90) * wild),
                                     "legL": 14 * s * wild, "legR": 8 * s * wild, "head": 9 * s, "body": 6 * s * wild})
        if k % 4 == 0 and R.random() < 0.6: act(t, who, hop=0.1 + 0.08 * R.random() * wild)
        t += beat * R.choice((1, 1, 2)); k += 1
    act(t1, who, ease=0.25, pose={"armL": 0, "armR": 0, "legL": 0, "legR": 0, "head": 0, "body": 0})


def still(t, who, face=None):
    act(t, who, ease=0.3, pose={"armL": 0, "armR": 0, "legL": 0, "legR": 0, "head": 0, "body": 0}, **({"face": face} if face else {}))


T = {k: at(*v) for k, v in {
    "hook": ("In",), "band": ("hiring a band",), "july": ("July",), "woman": ("A woman steps",), "dance": ("starts to dance",),
    "nomusic": ("No music",), "cant": ("She just",), "hours": ("Hours",), "week": ("Within a week",), "month": ("Within a month",),
    "council": ("So the city council",), "guild": ("It clears",), "stage": ("It builds",), "pays": ("It pays",),
    "yousee": ("You see",), "blood": ("The dancers had",), "cure": ("and the only cure",), "keep": ("Keep them",),
    "but": ("But the music",), "pulled": ("It pulled",), "flip": ("So the council flipped",), "musicban": ("Music was banned",),
    "danceban": ("Public dancing",), "shrine": ("And the dancers",), "vitus": ("pray to Saint",), "slowly": ("Slowly",),
    "never": ("The cure for",), "silence": ("It was silence",)}.items()}
t = lambda k: T[k][1]
END = words[-1]["t1"] + 1.4

# ---------------------------------------------------------------- A: the street
ch("troffea", "troffea", [-2.6, 0, -2.4])
act(t("woman"), "troffea", to=[0, 0, 0], walk=True, over=1.4)
dance("troffea", t("dance"), t("council"), wild=0.8, face="happy")
act(t("nomusic"), "troffea", face="nervous"); act(t("cant"), "troffea", face="shocked", shake=0.6); act(t("hours"), "troffea", face="nervous")
spotsA = [(-2.4, 0.8), (2.3, 0.6), (-1.3, -2.2), (1.4, -2.5), (-3.8, -1.0), (3.8, -1.2), (0.1, 2.6), (-2.6, 3.1), (2.8, 3.0)]
for i, (x, z) in enumerate(spotsA):
    id_ = "a%d" % i; side = -1 if x < 0 else 1
    ch(id_, ["townA", "townB", "townC"][i % 3], [x + side * 11, 0, z], face="nervous", flip=side > 0)
    ta = t("week") + 0.12 * i if i < 4 else t("month") + 0.1 * (i - 4)
    act(ta, id_, to=[x, 0, z], walk=True, over=0.9)
    dance(id_, ta + 0.9, t("council"), wild=0.9)
props = []
for x, w, h, roof in ((-10.5, 6.5, 5.2, "#b5553a"), (-3.6, 6.4, 6.0, "#a94d36"), (3.2, 6.2, 5.0, "#b5553a"), (10.0, 6.6, 5.8, "#9c4632")):
    props.append({"type": "house", "pos": [x, 0, -10], "size": [w, h, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"})
props += [{"type": "model", "file": "models/cathedral.glb", "pos": [5, 0, -48], "height": 35, "rotY": -8},
          {"type": "crate", "pos": [-6.2, 0, -5.8], "size": 0.8, "texture": "textures/planks.jpg"},
          {"type": "crate", "pos": [-6.0, 0.8, -5.9], "size": 0.55, "rotY": 20, "texture": "textures/planks.jpg"},
          {"type": "barrel", "pos": [6.4, 0, -6.2]}, {"type": "barrel", "pos": [7.3, 0, -5.8], "color": "#7a4a30"},
          {"type": "post", "pos": [-5.0, 0, 1.5], "h": 2.8, "color": "#4a3a3f"}, {"type": "tree", "pos": [7.5, 0, -7.6], "scale": 1.4}]

# ---------------------------------------------------------------- C: guildhall square
CX = -60
ch("councillor", "councillor", [CX, 0, 0])
ch("doctor", "doctor", [CX + 2.4, 0, -0.6])
props += [{"type": "house", "pos": [CX - 1, 0, -9], "size": [13, 7.5, 6], "wall": "textures/planks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [CX + 10, 0, -9.5], "size": [7, 6, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [CX - 12, 0, -9.5], "size": [7, 6.4, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "barrel", "pos": [CX - 4.2, 0, -4.2]}, {"type": "crate", "pos": [CX + 4.6, 0, -4.6], "size": 0.9, "texture": "textures/planks.jpg"},
          {"type": "tree", "pos": [CX + 6.5, 0, -5.5], "scale": 1.3}]
act(t("council"), "councillor", face="shocked", pose={"head": -6})
act(t("council") + 0.95, "councillor", face="happy", pose={"armR": -135, "head": 6})
act(t("guild"), "councillor", face="shouting", pose={"armR": 0, "armL": 110, "head": -8})
act(t("guild") + 0.7, "councillor", pose={"armL": 0, "head": 0}, face="default")
act(t("yousee"), "doctor", face="default")
act(t("blood"), "doctor", face="happy", pose={"armR": -160, "head": 8})
act(t("blood") + 1.1, "doctor", face="shouting", shake=0.5)
dance("doctor", t("cure") + 0.9, t("keep"), wild=0.7, face="happy")

# ---------------------------------------------------------------- B: the stage at the horse fair
BX = 70; DECK = 1.09
props += [{"type": "model", "file": "models/stage.glb", "pos": [BX, 0, -3.2], "height": 4.2},
          {"type": "house", "pos": [BX - 9, 0, -12], "size": [7, 5.6, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX + 0.5, 0, -13], "size": [9, 7.5, 6], "wall": "textures/planks.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "house", "pos": [BX + 10, 0, -12], "size": [7, 6.2, 5], "wall": "textures/plaster.jpg", "roofTexture": "textures/shingles.jpg"},
          {"type": "post", "pos": [BX - 6, 0, 2], "h": 2.6}, {"type": "post", "pos": [BX + 6.5, 0, 2.5], "h": 2.6},
          {"type": "barrel", "pos": [BX - 5.2, 0, -1.5]}, {"type": "crate", "pos": [BX + 5, 0, -1.2], "size": 0.8, "texture": "textures/planks.jpg"}]
ch("piper", "piper", [BX - 1.2, DECK, -3.4])
ch("drummer", "townC", [BX + 1.4, DECK, -3.6])
spotsB = [(-3.0, 1.2), (-1.0, 1.6), (1.1, 1.3), (3.1, 1.7), (-2.1, 3.3), (0.1, 3.6), (2.2, 3.4), (-3.9, 3.0), (4.0, 3.2), (-0.9, 5.2), (1.4, 5.4)]
for i, (x, z) in enumerate(spotsB):
    id_ = "b%d" % i
    ch(id_, ["troffea", "townA", "townB", "townC"][i % 4], [BX + x, 0, z], face="happy")
    dance(id_, t("stage") + 0.1 * (i % 3), t("danceban"), wild=1.0)
    act(t("danceban") + 0.05 * i, id_, face="confused" if i % 2 else "nervous")
for i in range(5):                                  # "It pulled even more people in."
    id_ = "late%d" % i; x = [-5.4, 5.2, -4.4, 4.6, 0.3][i]; z = [5.8, 6.0, 7.2, 7.3, 7.6][i]
    ch(id_, ["townB", "townA", "townC", "troffea", "townB"][i], [BX + x * 2.4, 0, z + 6], face="happy", flip=x > 0)
    act(t("pulled") - 0.3 + 0.15 * i, id_, to=[BX + x, 0, z], walk=True, over=1.3)
    dance(id_, t("pulled") + 1.1 + 0.15 * i, t("danceban"), wild=1.0)
    act(t("danceban"), id_, face="nervous")
for who in ("piper", "drummer"):
    act(t("pays"), who, face="happy")
    k = 0; tt = t("pays")
    while tt < t("musicban"):
        s = 1 if k % 2 else -1
        act(tt, who, ease=0.1, pose={"armL": 150 + 8 * s, "armR": -150 + 8 * s, "head": 6 * s, "legL": 6 * s} if who == "piper" else
            {"armL": 70 + 40 * s, "armR": -70 + 40 * s, "head": 5 * s})
        tt += 0.2586 * 2; k += 1
    act(t("musicban"), who, face="shocked", ease=0.2, pose={"armL": 0, "armR": 0, "head": 0, "legL": 0})
ch("councillorB", "councillor", [BX - 8.5, 0, 9.5])
act(t("but"), "councillorB", face="nervous", pose={"head": -8})
act(t("flip"), "councillorB", face="shouting", shake=1.0, pose={"armL": 140, "armR": -140, "head": 0})
act(t("musicban") + 0.4, "councillorB", pose={"armL": 0, "armR": -100})
act(t("danceban"), "councillorB", pose={"armR": 0, "armL": 100})
act(t("danceban") + 0.8, "councillorB", pose={"armL": 0})
act(t("never"), "councillorB", face="default", pose={"head": 5})
act(t("silence"), "councillorB", face="neutral", pose={"head": 0})

# ---------------------------------------------------------------- D: the St. Vitus shrine
DX = -130
props += [{"type": "model", "file": "models/chapel.glb", "pos": [DX, 0, -6], "height": 7.2},
          {"type": "tree", "pos": [DX - 5, 0, -6], "scale": 1.6}, {"type": "tree", "pos": [DX + 5.2, 0, -7], "scale": 1.5},
          {"type": "tree", "pos": [DX + 8.5, 0, -4], "scale": 1.2}, {"type": "post", "pos": [DX - 3, 0, 0.5], "h": 2.4}]
for i, (x0, x1) in enumerate(((-3.6, -1.1), (3.4, 1.0), (-1.0, -0.1), (1.6, 1.7))):
    id_ = "d%d" % i
    ch(id_, ["troffea", "townA", "townB", "townC"][i], [DX + x0, 0, 5 + i * 0.6], face="nervous")
    act(t("shrine"), id_, to=[DX + x1, 0, -1.2 + i * 0.3], walk=True, over=2.6)
    act(t("vitus"), id_, face="default", pose={"head": -10, "armL": 25, "armR": -25})
    act(t("slowly"), id_, face="default", pose={"head": 0, "armL": 0, "armR": 0})
ch("troffeaD", "troffea", [DX - 1.2, 0, 4.6], face="nervous")
act(t("shrine"), "troffeaD", to=[DX - 0.6, 0, 1.4], walk=True, over=2.2)
dance("troffeaD", t("shrine"), t("vitus"), wild=0.35)
act(t("slowly"), "troffeaD", face="nervous"); still(t("slowly") + 0.7, "troffeaD", face="default")

# ---------------------------------------------------------------- shots
S = lambda k: T[k][0]
shots = [
    # hook: the paradox, already moving - a band plays for a dancing crowd
    {"start": 0, "anchor": [BX, 1.8, 2.2], "distance": 12.5, "yaw": 14, "pitch": 9, "frameY": 0.02, "zoom": 8, "pan": [-30, 6]},
    {"start": S("band"), "target": "piper", "headWidth": 0.24, "yaw": -18, "pitch": 10, "zoom": 6, "pan": [24, 0], "out": "dissolve"},
    {"start": S("july"), "anchor": [0, 2.2, -2], "distance": 17, "yaw": 10, "pitch": 12, "frameY": -0.05, "zoom": 6, "pan": [-14, 8]},
    {"start": S("woman"), "target": "troffea", "headWidth": 0.14, "yaw": -14, "zoom": 7, "pan": [26, 0]},
    {"start": S("nomusic"), "target": "troffea", "headWidth": 0.23, "yaw": 16, "zoom": 6, "pan": [-20, 6]},
    {"start": S("cant"), "target": "troffea", "headWidth": 0.3, "yaw": -6, "pitch": 6, "zoom": 9, "pan": [0, -10]},
    {"start": S("hours"), "target": "troffea", "headWidth": 0.12, "yaw": 32, "pitch": 14, "zoom": 5, "pan": [30, 0]},
    {"start": S("week"), "anchor": [0, 1.4, 0], "distance": 13, "yaw": -18, "pitch": 12, "frameY": -0.02, "zoom": -4, "pan": [-20, 0]},
    {"start": S("month"), "anchor": [0, 1.2, 0.3], "distance": 19, "yaw": 8, "pitch": 28, "frameY": -0.08, "zoom": -6, "pan": [16, 0], "out": "dissolve"},
    {"start": S("council"), "target": "councillor", "headWidth": 0.24, "yaw": 12, "zoom": 7, "pan": [-24, 6]},
    {"start": S("guild"), "target": "councillor", "headWidth": 0.13, "yaw": -20, "pitch": 8, "zoom": 5, "pan": [20, 0], "out": "dissolve"},
    {"start": S("stage"), "anchor": [BX, 2.0, -2.5], "distance": 13, "yaw": -20, "pitch": 10, "frameY": 0.0, "zoom": 6, "pan": [26, 0]},
    {"start": S("pays"), "target": "drummer", "headWidth": 0.17, "yaw": 16, "pitch": 22, "frameX": -0.16, "zoom": 7, "pan": [-22, 0], "out": "dissolve"},
    # the pivot: deep blue night
    {"start": S("yousee"), "target": "doctor", "headWidth": 0.24, "yaw": -12, "zoom": 6, "pan": [18, -6]},
    {"start": S("blood"), "target": "doctor", "headWidth": 0.28, "yaw": 4, "pitch": 6, "zoom": 8, "pan": [-14, 0]},
    {"start": S("cure"), "target": "doctor", "headWidth": 0.16, "yaw": -22, "pitch": 10, "zoom": 6, "pan": [24, 0], "out": "dissolve"},
    {"start": S("keep"), "anchor": [BX, 1.3, 2.4], "distance": 13, "yaw": 22, "pitch": 16, "frameY": -0.03, "zoom": 7, "pan": [-26, 0]},
    {"start": S("but"), "target": "councillorB", "headWidth": 0.23, "yaw": 18, "zoom": 6, "pan": [-16, 4]},
    {"start": S("pulled"), "anchor": [BX, 1.3, 4.8], "distance": 15, "yaw": -12, "pitch": 18, "frameY": -0.04, "zoom": -6, "pan": [20, 0]},
    {"start": S("flip"), "target": "councillorB", "headWidth": 0.27, "yaw": -10, "pitch": 4, "zoom": 10, "pan": [0, -8]},
    {"start": S("musicban"), "target": "piper", "headWidth": 0.2, "yaw": 20, "pitch": 20, "zoom": 6, "pan": [-20, 0]},
    {"start": S("danceban"), "anchor": [BX, 1.3, 3.2], "distance": 12, "yaw": 6, "pitch": 14, "frameY": -0.03, "zoom": 5, "pan": [14, 0], "out": "dissolve"},
    {"start": S("shrine"), "anchor": [DX, 2.2, -1], "distance": 15, "yaw": -14, "pitch": 9, "frameY": 0.0, "zoom": 6, "pan": [-20, 0]},
    {"start": S("slowly"), "target": "troffeaD", "headWidth": 0.25, "yaw": 12, "zoom": 5, "pan": [-14, 4], "out": "dissolve"},
    {"start": S("never"), "target": "councillorB", "headWidth": 0.22, "yaw": -16, "zoom": 6, "pan": [18, 0]},
    {"start": S("silence"), "anchor": [BX - 1, 1.6, 1.5], "distance": 15, "yaw": 8, "pitch": 10, "frameY": 0.0, "zoom": -5, "pan": [0, 4]},
]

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
                  "fill": {"sky": "#6676e6", "ground": "#40357e", "intensity": 1.6}, "exposure": 1.15},
    },
    "lighting": [{"t": 0, "mood": "day"}, {"t": S("yousee"), "mood": "night", "fade": 0.8}],
    "ground": {"texture": "textures/cobble.jpg", "repeat": [160, 160]},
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
