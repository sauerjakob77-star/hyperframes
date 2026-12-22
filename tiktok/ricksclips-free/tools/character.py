"""Draw a doodle puppet in code: layer PNGs, six replacement faces and rig.json.

The stand-in for "generate the character + emotion sheet + slice": every
character is drawn straight into its layers, so nothing has to be cut apart.
usage: python3 character.py <out_root>   (draws every character in CHARS)
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter

INK = (39, 25, 37, 255)          # #271925, never pure black
SKIN = (246, 243, 228, 255)
SKIN_SH = (196, 192, 204, 255)
SS = 3                           # supersampling
W, H = 470, 1000                 # cutout size
HC, HD = (235, 262), 400         # head centre / diameter
OL = 16                          # outline width (4% of head)
LIMB = 15                        # stick limb width
NECK = (235, 468)
HIP = (235, 786)
SHOULDER = {"armL": (108, 520), "armR": (362, 520)}
HAND = {"armL": (62, 752), "armR": (408, 752)}
LEGS = {"legL": ((192, 776), (178, 990)), "legR": ((278, 776), (292, 990))}


def hexc(h, a=255):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


class Pen:
    """Draw in cutout pixels on a supersampled canvas."""
    def __init__(self):
        self.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)

    def P(self, pts): return [(x * SS, y * SS) for x, y in pts]

    def ellipse(self, c, rx, ry, fill=None, outline=INK, w=OL):
        x, y = c; self.d.ellipse([(x - rx) * SS, (y - ry) * SS, (x + rx) * SS, (y + ry) * SS], fill=fill, outline=outline if w else None, width=int(w * SS) if w else 0)

    def poly(self, pts, fill=None, outline=INK, w=OL):
        self.d.polygon(self.P(pts), fill=fill)
        if w and outline: self.line(pts + [pts[0]], outline, w)

    def line(self, pts, col=INK, w=LIMB):
        self.d.line(self.P(pts), fill=col, width=int(w * SS), joint="curve")
        for x, y in (pts[0], pts[-1]): self.dot((x, y), w / 2, col)

    def dot(self, c, r, col=INK): self.ellipse(c, r, r, fill=col, w=0)

    def arc(self, c, rx, ry, a0, a1, col=INK, w=8):
        x, y = c; self.d.arc([(x - rx) * SS, (y - ry) * SS, (x + rx) * SS, (y + ry) * SS], a0, a1, fill=col, width=int(w * SS))

    def done(self): return self.im.resize((W, H), Image.LANCZOS)


def bezier(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


# ------------------------------------------------------------------ head
def head_ball(p, c):
    x, y = HC; r = HD / 2
    p.ellipse(HC, r, r, fill=SKIN, w=0)
    # cel shadow: the part of the ball left of an offset circle
    sh = Image.new("L", p.im.size, 0); sd = ImageDraw.Draw(sh)
    sd.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=255)
    sd.ellipse([(x - r + 40) * SS, (y - r + 10) * SS, (x + r + 40) * SS, (y + r + 10) * SS], fill=0)
    p.im.paste(Image.new("RGBA", p.im.size, SKIN_SH), (0, 0), sh)
    if c.get("cheeks"):
        for cx in (170, 318): p.ellipse((cx, 330), 26, 15, fill=(236, 170, 160, 150), w=0)
    p.ellipse(HC, r, r, fill=None, w=OL)


def hat(p, c):
    kind = c.get("hat"); col = hexc(c.get("hatColor", "#2f2630")); x, y = HC; r = HD / 2
    if kind == "beret":          # flat Renaissance cap, tilted
        p.ellipse((x + 10, y - r + 48), r * 0.98, 62, fill=col)
        p.ellipse((x + 10, y - r + 38), r * 0.9, 44, fill=shade(col, 1.25), w=0)
        p.line([(x - r * 0.78, y - r + 78), (x + r * 0.98, y - r + 70)], shade(col, 0.6), 10)
        if c.get("feather"):
            f = hexc(c["feather"]); pts = bezier((x + 120, y - r + 30), (x + 230, y - r - 90), (x + 140, y - r - 150))
            p.line(pts, f, 26); p.line(pts, shade(f, 0.7), 6)
    elif kind == "coif":         # white linen bonnet
        p.d.chord([(x - r - 14) * SS, (y - r - 22) * SS, (x + r + 14) * SS, (y + r * 0.05) * SS], 180, 360, fill=col, outline=INK, width=OL * SS)
        p.d.chord([(x - r + 6) * SS, (y - r - 2) * SS, (x + r - 6) * SS, (y - r * 0.1) * SS], 200, 340, fill=shade(col, 0.93))
    elif kind == "tall":         # doctor's dark round cap with a brim
        p.poly([(x - 120, y - r + 70), (x - 100, y - r - 70), (x + 110, y - r - 70), (x + 130, y - r + 70)], fill=col)
        p.ellipse((x + 5, y - r + 72), 190, 34, fill=shade(col, 1.2))
    elif kind == "helmet":       # colonial pith helmet: dome + brim + band
        p.ellipse((x, y - r + 70), r + 40, 40, fill=shade(col, 0.9))
        p.d.chord([(x - r + 10) * SS, (y - r - 52) * SS, (x + r - 10) * SS, (y - r + 150) * SS], 180, 360, fill=col, outline=INK, width=OL * SS)
        p.line([(x - r + 16, y - r + 40), (x + r - 16, y - r + 40)], shade(col, 0.7), 18)
    elif kind == "conical":      # woven conical straw hat
        p.poly([(x - r - 70, y - r + 92), (x, y - r - 54), (x + r + 70, y - r + 92)], fill=col)
        for k in range(1, 4):
            t = k / 4; p.line([(x - (r + 70) * t, y - r - 54 + 146 * t), (x + (r + 70) * t, y - r - 54 + 146 * t)], shade(col, 0.75), 6)
    elif kind == "straw":        # wide-brim farmer's straw hat
        p.ellipse((x, y - r + 70), r + 70, 38, fill=col)
        p.d.chord([(x - r * 0.62) * SS, (y - r - 52) * SS, (x + r * 0.62) * SS, (y - r + 150) * SS], 180, 360, fill=shade(col, 1.06), outline=INK, width=OL * SS)
        p.line([(x - r * 0.6, y - r + 44), (x + r * 0.6, y - r + 44)], hexc("#9b3b30"), 16)
    elif kind == "bicorne":      # Napoleonic bicorne, worn side to side, with a tricolour cockade
        L, R = (x - r - 24, y - r + 86), (x + r + 24, y - r + 86)
        pts = bezier(L, (x, y - r - 170), R) + bezier(R, (x, y - r + 40), L)[1:]
        p.poly(pts, fill=col)
        p.line([(x - r + 10, y - r + 64), (x + r - 10, y - r + 64)], hexc("#d9b24a"), 8)
        cx, cy = x + 10, y - r + 6
        if c.get("cockade", True): p.ellipse((cx, cy), 34, 34, fill=hexc("#2f4fa8"), w=6); p.ellipse((cx, cy), 22, 22, fill=hexc("#f4efe4"), w=0); p.dot((cx, cy), 11, hexc("#c43a3a"))
        else: p.ellipse((cx, cy), 30, 30, fill=hexc("#1c1a24"), w=6); p.dot((cx, cy), 10, hexc("#e0b13c"))
        if c.get("feather"):
            f = hexc(c["feather"]); pts = bezier((x - 70, y - r - 10), (x - 20, y - r - 70), (x + 90, y - r - 48))
            p.line(pts, f, 30); p.line(pts, shade(f, 0.75), 6)
    elif kind == "slouch":       # Australian slouch hat, left brim pinned up
        p.ellipse((x + 20, y - r + 74), r + 54, 30, fill=col)
        p.d.chord([(x - r * 0.66) * SS, (y - r - 50) * SS, (x + r * 0.66) * SS, (y - r + 150) * SS], 180, 360, fill=shade(col, 1.08), outline=INK, width=OL * SS)
        p.line([(x - r * 0.64, y - r + 46), (x + r * 0.64, y - r + 46)], shade(col, 0.55), 16)
        p.poly([(x - r * 0.6, y - r + 72), (x - r - 12, y - r + 62), (x - r * 0.75, y - r - 26)], fill=shade(col, 0.92))
        p.dot((x - r * 0.72, y - r + 30), 14, hexc("#e0b13c"))
    elif kind == "kepi":         # 1850s US forage cap with a visor
        p.poly([(x - r * 0.72, y - r + 72), (x - r * 0.6, y - r - 44), (x + r * 0.7, y - r - 24), (x + r * 0.74, y - r + 72)], fill=col)
        p.ellipse((x + r * 0.55, y - r + 78), 96, 20, fill=hexc("#1c1a22"))
        p.line([(x - r * 0.7, y - r + 54), (x + r * 0.72, y - r + 54)], shade(col, 0.6), 10)
        p.dot((x + 30, y - r + 8), 13, hexc("#e0b13c"))
    elif kind == "shako":        # British shako: short tall cap, visor, white pompom
        p.poly([(x - r * 0.62, y - r + 74), (x - r * 0.68, y - r - 40), (x + r * 0.68, y - r - 40), (x + r * 0.62, y - r + 74)], fill=col)
        p.ellipse((x, y - r - 40), r * 0.68, 16, fill=shade(col, 1.3), w=8)
        p.ellipse((x + r * 0.4, y - r + 80), 100, 20, fill=shade(col, 0.7))
        p.line([(x - r * 0.62, y - r + 56), (x + r * 0.62, y - r + 56)], hexc("#e9e1cf"), 10)
        p.dot((x + 6, y - r + 4), 18, hexc("#e0b13c")); p.ellipse((x + 6, y - r + 4), 18, 18, w=5)
        p.ellipse((x, y - r - 50), 22, 14, fill=hexc("#f4efe4"), w=6)
    elif kind == "tophat":       # short top hat with a band
        p.poly([(x - r * 0.52, y - r + 64), (x - r * 0.56, y - r - 46), (x + r * 0.56, y - r - 46), (x + r * 0.52, y - r + 64)], fill=col)
        p.line([(x - r * 0.53, y - r + 40), (x + r * 0.53, y - r + 40)], hexc(c.get("band", "#8a2f3a")), 18)
        p.ellipse((x, y - r + 68), r * 0.95, 24, fill=shade(col, 1.25))
    elif kind == "hardhat":      # 1970 work hard hat with a ridge and a brim
        p.ellipse((x, y - r + 74), r * 0.98, 26, fill=shade(col, 0.9))
        p.d.chord([(x - r * 0.84) * SS, (y - r - 44) * SS, (x + r * 0.84) * SS, (y - r + 170) * SS], 180, 360, fill=col, outline=INK, width=OL * SS)
        p.line([(x, y - r - 40), (x, y - r + 60)], shade(col, 0.8), 14)
    elif kind == "cap":          # baseball-style cap with a bill to the right
        p.d.chord([(x - r * 0.8) * SS, (y - r - 36) * SS, (x + r * 0.8) * SS, (y - r + 150) * SS], 180, 360, fill=col, outline=INK, width=OL * SS)
        p.ellipse((x + r * 0.7, y - r + 66), 88, 18, fill=shade(col, 0.8))
    elif kind == "hair":
        hc = hexc(c.get("hatColor", "#5a3a2a"))
        p.d.chord([(x - r - 4) * SS, (y - r - 8) * SS, (x + r + 4) * SS, (y + r * 0.2) * SS], 185, 355, fill=hc, outline=INK, width=OL * SS)


def face(p, c, expr):
    x, y = HC; ex = [(x - 52, y + 22), (x + 62, y + 22)]; mouth = (x + 10, y + 122)
    brow = 14
    if c.get("glasses"):
        for e in ex: p.ellipse(e, 38, 34, fill=(255, 255, 255, 90), w=7)
        p.line([(ex[0][0] + 38, ex[0][1]), (ex[1][0] - 38, ex[1][1])], INK, 7)
    if expr == "shocked":
        for e in ex: p.ellipse(e, 30, 32, fill=(255, 255, 255, 255), w=7); p.dot(e, 9)
    else:
        for e in ex: p.dot(e, 16)
    # eyebrows: (inner dy, outer dy) per eye, relative to a base above the eye
    b = {"neutral": (0, 0), "happy": (-14, -6), "nervous": (-22, 8), "shocked": (-34, -26),
         "shouting": (18, -14), "confused": None}[expr]
    for i, e in enumerate(ex):
        sgn = 1 if i == 0 else -1; outer = (e[0] - sgn * 38, e[1] - 58); inner = (e[0] + sgn * 30, e[1] - 58)
        if b is None: bi, bo = ((-30, -30) if i == 1 else (4, 4))
        else: bi, bo = b
        p.line([(outer[0], outer[1] + bo), (inner[0], inner[1] + bi)], INK, brow)
    mx, my = mouth
    if expr == "neutral":
        p.line([(mx - 26, my), (mx + 26, my - 3)], INK, 8)
    elif expr == "happy":
        p.d.chord([(mx - 62) * SS, (my - 46) * SS, (mx + 62) * SS, (my + 52) * SS], 0, 180, fill=INK)
        p.d.chord([(mx - 46) * SS, (my - 20) * SS, (mx + 46) * SS, (my + 20) * SS], 0, 180, fill=(250, 250, 245, 255))
        p.d.chord([(mx - 30) * SS, (my + 18) * SS, (mx + 30) * SS, (my + 46) * SS], 180, 360, fill=(214, 96, 104, 255))
    elif expr == "nervous":
        pts = [(mx - 40 + i * 10, my + (6 if i % 2 else -6)) for i in range(9)]
        p.line(pts, INK, 7)
        drop = [(x + 150, y - 90), (x + 134, y - 50), (x + 150, y - 36), (x + 166, y - 50)]
        p.poly(drop, fill=(150, 205, 245, 255), w=6)
    elif expr == "shocked":
        p.ellipse((mx, my + 8), 24, 34, fill=INK, w=0)
    elif expr == "shouting":
        p.poly([(mx - 58, my - 26), (mx + 58, my - 26), (mx + 36, my + 52), (mx - 36, my + 52)], fill=INK, w=8)
        p.d.chord([(mx - 28) * SS, (my + 22) * SS, (mx + 28) * SS, (my + 60) * SS], 180, 360, fill=(214, 96, 104, 255))
    elif expr == "confused":
        pts = [(mx - 34 + i * 8.5, my + 8 * math.sin(i * 1.3)) for i in range(9)]
        p.line(pts, INK, 7)
    if c.get("moustache"):
        for s in (-1, 1): p.line(bezier((mx + 2 * s, my - 56), (mx + s * 44, my - 36), (mx + s * 70, my - 66)), INK, 13)


def draw_head(c, expr):
    p = Pen(); head_ball(p, c); face(p, c, expr); hat(p, c); return p.done()


# ------------------------------------------------------------------ body + limbs
def draw_body(c):
    p = Pen(); col = hexc(c["cloth"]); x = HIP[0]
    top, bot, rx = 455, 800, 146
    pts = []
    for i in range(72):
        t = i / 72 * 2 * math.pi; u = (1 - math.cos(t)) / 2          # 0 at top, 1 at bottom
        pts.append((x + rx * math.sin(t) * (0.8 + 0.2 * math.sin(u * math.pi * 0.9 + 0.15)), (top + bot) / 2 - (bot - top) / 2 * math.cos(t)))
    p.poly(pts, fill=col, w=0)
    # soft shadow on the left
    m = Image.new("L", p.im.size, 0); md = ImageDraw.Draw(m); md.polygon(p.P(pts), fill=255)
    md.polygon(p.P([(px + 44, py + 6) for px, py in pts]), fill=0)
    p.im.paste(Image.new("RGBA", p.im.size, shade(col, 0.72)), (0, 0), m)
    det = c.get("detail")
    if det == "robe":            # fur collar + gold chain of office + belt
        p.ellipse((x, top + 18), 118, 40, fill=hexc("#e9dcc0"), w=8)
        p.line(bezier((x - 70, top + 40), (x, top + 150), (x + 70, top + 40)), hexc("#e0b13c"), 9)
        p.dot((x, top + 128), 16, hexc("#e0b13c")); p.ellipse((x, top + 128), 16, 16, w=5)
        p.line([(x, top + 60), (x, bot - 6)], shade(col, 0.6), 7)
    elif det == "apron":
        p.poly([(x - 80, top + 120), (x + 80, top + 120), (x + 104, bot - 40), (x - 104, bot - 40)], fill=hexc("#f2ece0"), w=8)
        p.line([(x - 118, top + 118), (x + 118, top + 118)], INK, 8)
    elif det == "stripes":
        q = Pen()
        for i in range(-3, 4): q.line([(x + i * 40, top - 20), (x + i * 40, bot + 20)], hexc(c.get("stripe", "#d8b23a")), 18)
        bm = Image.new("L", p.im.size, 0); ImageDraw.Draw(bm).polygon(p.P(pts), fill=255)
        q.im.putalpha(Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(q.im.getchannel("A")), __import__("numpy").asarray(bm))))
        p.im.alpha_composite(q.im)
    elif det == "gown":          # doctor: long dark gown with buttons
        for k in range(4): p.dot((x + 18, top + 90 + k * 58), 9, hexc("#d9c27a"))
        p.line([(x - 60, top + 30), (x + 18, top + 70), (x + 90, top + 30)], hexc("#efe9dc"), 16)
    elif det == "uniform":       # military coat: white front, gold buttons, epaulettes, optional sash
        p.poly([(x - 40, top + 20), (x + 40, top + 20), (x + 52, bot - 30), (x - 52, bot - 30)], fill=hexc("#f2ede2"), w=8)
        for k in range(4): p.dot((x - 62, top + 80 + k * 55), 9, hexc("#e0b13c")); p.dot((x + 62, top + 80 + k * 55), 9, hexc("#e0b13c"))
        for sx in (-1, 1): p.ellipse((x + sx * 112, top + 52), 40, 20, fill=hexc("#e0b13c"), w=7)
        if c.get("sash"): p.line([(x - 120, top + 60), (x + 110, bot - 70)], hexc(c["sash"]), 26)
    elif det == "khaki":         # 1930s army khaki: brown belt, shoulder strap, two pockets
        for sx in (-1, 1): p.poly([(x + sx * 40 - 30, top + 90), (x + sx * 40 + 30, top + 90), (x + sx * 40 + 30, top + 150), (x + sx * 40 - 30, top + 150)], fill=shade(col, 0.85), w=6)
        p.line([(x - 120, top + 40), (x + 110, bot - 120)], hexc("#6b4429"), 16)
        p.line([(x - 136, bot - 110), (x + 136, bot - 110)], hexc("#6b4429"), 20); p.dot((x, bot - 110), 14, hexc("#c9a446"))
    elif det == "redcoat":       # red coat with white cross belts
        p.line([(x - 120, top + 50), (x + 110, bot - 90)], hexc("#f2ede2"), 20); p.line([(x + 120, top + 50), (x - 110, bot - 90)], hexc("#f2ede2"), 20)
        p.dot((x, top + 150), 16, hexc("#e0b13c"))
        p.line([(x - 136, bot - 100), (x + 136, bot - 100)], hexc("#f2ede2"), 18)
    elif det == "tunic":
        p.line([(x - 132, bot - 110), (x + 132, bot - 110)], hexc("#5a3a2a"), 18)
        p.dot((x, bot - 110), 14, hexc("#c9a446"))
    p.poly(pts, fill=None, w=OL)
    return p.done()


def draw_arm(k):
    p = Pen(); s, h = SHOULDER[k], HAND[k]; mid = ((s[0] + h[0]) / 2 + (-26 if k == "armL" else 26), (s[1] + h[1]) / 2)
    p.line(bezier(s, mid, h), INK, LIMB); p.dot(h, 21); return p.done()


def draw_leg(k):
    p = Pen(); a, b = LEGS[k]; p.line([a, b], INK, LIMB)
    foot = (b[0] + (-34 if k == "legL" else 34), b[1] + 2); p.line([b, foot], INK, LIMB); return p.done()


def bbox_crop(im):
    bx = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox(); return im.crop(bx), bx


def build(c, root):
    out = os.path.join(root, c["id"]); os.makedirs(os.path.join(out, "faces"), exist_ok=True)
    layers = {"body": draw_body(c), "head": draw_head(c, "neutral"), "armL": draw_arm("armL"), "armR": draw_arm("armR"),
              "legL": draw_leg("legL"), "legR": draw_leg("legR")}
    pivots = {"body": HIP, "head": NECK, "armL": SHOULDER["armL"], "armR": SHOULDER["armR"], "legL": LEGS["legL"][0], "legR": LEGS["legR"][0]}
    rig = {"version": 2, "name": c["id"], "size": [W, H], "feetY": 994, "head": {"center": list(HC), "diameter": HD},
           "skin": "#f6f3e4", "layers": {}, "order": ["legL", "legR", "armL", "armR", "body", "head"],
           "eyes": [{"c": [HC[0] - 52, HC[1] + 22], "r": 15}, {"c": [HC[0] + 62, HC[1] + 22], "r": 15}], "faces": {}}
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k in rig["order"]:
        im, bx = bbox_crop(layers[k]); im.save(os.path.join(out, k + ".png"))
        rig["layers"][k] = {"file": k + ".png", "box": [bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1]], "pivot": list(pivots[k])}
        full.alpha_composite(layers[k])
    full.save(os.path.join(out, "source.png"))
    hb = rig["layers"]["head"]["box"]
    for e in ["happy", "nervous", "shocked", "shouting", "confused", "neutral"]:
        im = draw_head(c, e).crop((hb[0] - 60, 0, hb[0] + hb[2] + 60, hb[1] + hb[3] + 10))
        im.save(os.path.join(out, "faces", e + ".png"))
        rig["faces"][e] = {"file": "faces/%s.png" % e, "size": [im.width, im.height], "pivot": [NECK[0] - hb[0] + 60, NECK[1]],
                           "center": [HC[0] - hb[0] + 60, HC[1]], "diameter": HD}
    json.dump(rig, open(os.path.join(out, "rig.json"), "w"), indent=1)
    return out


CHARS = [
    {"id": "councillor", "cloth": "#9b2f2f", "detail": "robe", "hat": "beret", "hatColor": "#2b2233", "moustache": True},
    {"id": "troffea", "cloth": "#4f7d4a", "detail": "apron", "hat": "coif", "hatColor": "#f4efe4", "cheeks": True},
    {"id": "doctor", "cloth": "#2e3550", "detail": "gown", "hat": "tall", "hatColor": "#241d2b", "glasses": True},
    {"id": "piper", "cloth": "#c4552f", "detail": "stripes", "stripe": "#e3bd45", "hat": "beret", "hatColor": "#3c5a8a", "feather": "#f1e6c8"},
    {"id": "townA", "cloth": "#8a6a3e", "detail": "tunic", "hat": "hair", "hatColor": "#5a3a2a"},
    {"id": "townB", "cloth": "#5d6f9c", "detail": "apron", "hat": "coif", "hatColor": "#efe6d4", "cheeks": True},
    {"id": "townC", "cloth": "#7a4d7e", "detail": "tunic", "hat": "beret", "hatColor": "#6b3d2a"},
    {"id": "brewer", "cloth": "#2f5a46", "detail": "gown", "hat": "tall", "hatColor": "#1f1a26", "moustache": True},
    {"id": "official", "cloth": "#ece5d3", "detail": "gown", "hat": "helmet", "hatColor": "#efe3c2", "moustache": True},
    {"id": "hunterA", "cloth": "#4a6d8c", "detail": "tunic", "hat": "conical", "hatColor": "#e3c27e"},
    {"id": "hunterB", "cloth": "#8a5a3a", "detail": "tunic", "hat": "conical", "hatColor": "#d9b46c"},
    {"id": "townD", "cloth": "#b5543e", "detail": "apron", "hat": "hair", "hatColor": "#231c22", "cheeks": True},
    {"id": "farmer", "cloth": "#4a6aa0", "detail": "tunic", "hat": "straw", "hatColor": "#e6cf8a"},
    {"id": "farmwife", "cloth": "#8c4a6a", "detail": "apron", "hat": "coif", "hatColor": "#f4efe4", "cheeks": True},
    {"id": "napoleon", "cloth": "#2c3a6e", "detail": "uniform", "hat": "bicorne", "hatColor": "#22202a"},
    {"id": "berthier", "cloth": "#2f4a7a", "detail": "uniform", "hat": "bicorne", "hatColor": "#2a2630", "feather": "#f4efe4", "sash": "#b8323a", "moustache": True},
    {"id": "clerk", "cloth": "#6d7a86", "detail": "tunic", "hat": "hair", "hatColor": "#2e2420"},
    {"id": "meredith", "cloth": "#8f7d52", "detail": "khaki", "hat": "slouch", "hatColor": "#7a6440", "moustache": True},
    {"id": "gunner", "cloth": "#87784e", "detail": "khaki", "hat": "slouch", "hatColor": "#6f5c3c"},
    {"id": "cutlar", "cloth": "#9b4a3a", "detail": "tunic", "hat": "straw", "hatColor": "#d9bf7a"},
    {"id": "griffin", "cloth": "#2f4a3a", "detail": "gown", "hat": "tophat", "hatColor": "#2a2430", "moustache": True},
    {"id": "usA", "cloth": "#2c3a6e", "detail": "tunic", "hat": "kepi", "hatColor": "#2c3a6e"},
    {"id": "usB", "cloth": "#33437a", "detail": "tunic", "hat": "kepi", "hatColor": "#33437a", "moustache": True},
    {"id": "pickett", "cloth": "#2c3a6e", "detail": "uniform", "hat": "kepi", "hatColor": "#26325e", "moustache": True},
    {"id": "rmA", "cloth": "#b8323a", "detail": "redcoat", "hat": "shako", "hatColor": "#1f1c26"},
    {"id": "rmB", "cloth": "#a82e36", "detail": "redcoat", "hat": "shako", "hatColor": "#1f1c26", "moustache": True},
    {"id": "baynes", "cloth": "#1f2a4a", "detail": "uniform", "hat": "bicorne", "hatColor": "#1c1a24", "cockade": False, "moustache": True},
    {"id": "thornton", "cloth": "#e07a2e", "detail": "khaki", "hat": "hardhat", "hatColor": "#f2d14a", "glasses": True},
    {"id": "workerA", "cloth": "#4a6aa0", "detail": "tunic", "hat": "hardhat", "hatColor": "#f2d14a"},
    {"id": "workerB", "cloth": "#5d7a4a", "detail": "tunic", "hat": "hardhat", "hatColor": "#f4f0e6", "moustache": True},
    {"id": "umen", "cloth": "#8a3a3a", "detail": "stripes", "stripe": "#d9c27a", "hat": "cap", "hatColor": "#2f4a7a", "moustache": True},
    {"id": "hayes", "cloth": "#d63c46", "detail": "tunic", "hat": "cap", "hatColor": "#fad646"},
    {"id": "steward", "cloth": "#3a3f5a", "detail": "tunic", "hat": "tophat", "hatColor": "#2a2630", "moustache": True},
    {"id": "gage", "cloth": "#8a5a3a", "detail": "tunic", "hat": "straw", "hatColor": "#d9b46a"},
    {"id": "doctor", "cloth": "#2e2a36", "detail": "tunic", "hat": "tophat", "hatColor": "#26222c", "glasses": True, "moustache": True},
    {"id": "showman", "cloth": "#7a2f5a", "detail": "stripes", "stripe": "#e3bd45", "hat": "tophat", "hatColor": "#c43a3a", "band": "#e3bd45", "moustache": True},
]

if __name__ == "__main__":
    root = sys.argv[1]
    only = sys.argv[2:]
    for c in CHARS:
        if not only or c["id"] in only: print(build(c, root))
