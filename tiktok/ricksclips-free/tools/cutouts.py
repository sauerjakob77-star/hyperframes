"""Flat 2D cutouts for things that have to MOVE in a scene (props can't): a beer
wave, a falling iron hoop, a money bag. Each is a one-layer "puppet" so the
stage can slide it with "to", hop it, shake it and light it like a character.
usage: python3 cutouts.py <puppets_dir>
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (39, 25, 37, 255); SS = 3


def save(rig_dir, img, name, head_d=None):
    os.makedirs(rig_dir, exist_ok=True)
    img = img.resize((img.width // SS, img.height // SS), Image.LANCZOS); w, h = img.size
    img.save(os.path.join(rig_dir, "body.png")); Image.new("RGBA", (4, 4)).save(os.path.join(rig_dir, "head.png"))
    d = head_d or min(w, h) * 0.5
    rig = {"version": 2, "name": name, "size": [w, h], "feetY": h - 2, "head": {"center": [w / 2, h * 0.35], "diameter": d},
           "skin": "#f6f3e4", "layers": {"body": {"file": "body.png", "box": [0, 0, w, h], "pivot": [w / 2, h - 2]},
                                    "head": {"file": "head.png", "box": [w // 2 - 2, 0, 4, 4], "pivot": [w / 2, 4]}},
           "order": ["body", "head"], "faces": {}}
    json.dump(rig, open(os.path.join(rig_dir, "rig.json"), "w"), indent=1)


def wave():
    W, H = 1500 * SS, 900 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    xs = np.linspace(0, 1, 240)
    y = 0.34 + 0.07 * np.sin(xs * 2 * np.pi * 2.2 + 0.4) + 0.03 * np.sin(xs * 2 * np.pi * 5.1)
    y = y + 0.5 * (1 - np.sin(np.clip(xs / 0.12, 0, 1) * np.pi / 2)) + 0.5 * (1 - np.sin(np.clip((1 - xs) / 0.12, 0, 1) * np.pi / 2))
    top = [(x * W, v * H) for x, v in zip(xs, y)]
    body = [(0, H)] + top + [(W, H)]
    d.polygon(body, fill=(92, 48, 26, 255))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(body, fill=255)
    sw = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sw)
    for k in range(5):                                  # darker swirls in the porter
        y0 = H * (0.52 + k * 0.09); pts = [(x, y0 + 26 * SS * math.sin(x / W * 9 + k)) for x in np.linspace(0, W, 80)]
        sd.line(pts, fill=(64, 32, 20, 255), width=10 * SS)
    im.paste(sw, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(sw.getchannel("A")))))
    d.line(top, fill=INK, width=12 * SS, joint="curve")
    for x, v in zip(xs[14:-14:9], y[14:-14:9]):         # cream foam crest on top of the line
        r = (34 + 14 * math.sin(x * 37)) * SS; cx, cy = x * W, v * H - 6 * SS
        d.ellipse([cx - r * 1.2, cy - r * 0.8, cx + r * 1.2, cy + r * 0.8], fill=(244, 226, 190, 255), outline=INK, width=8 * SS)
    for i in range(14):                                 # flying droplets
        x = 0.15 + (i * 211 % 97) / 97 * 0.7; yy = 0.06 + (i * 53 % 41) / 41 * 0.14; r = (10 + i % 4 * 5) * SS
        d.ellipse([x * W - r, yy * H - r, x * W + r, yy * H + r], fill=(120, 66, 34, 255), outline=INK, width=5 * SS)
    return im


def hoop():
    W, H = 900 * SS, 340 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.ellipse([20 * SS, 20 * SS, W - 20 * SS, H - 20 * SS], outline=INK, width=46 * SS)
    d.ellipse([34 * SS, 34 * SS, W - 34 * SS, H - 34 * SS], outline=(110, 104, 118, 255), width=20 * SS)
    d.line([(W * 0.62, 10 * SS), (W * 0.66, H * 0.35)], fill=(0, 0, 0, 0), width=40 * SS)     # the break
    return im


def moneybag():
    W, H = 600 * SS, 700 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.ellipse([60 * SS, 200 * SS, W - 60 * SS, H - 20 * SS], fill=(214, 182, 118, 255), outline=INK, width=14 * SS)
    d.polygon([(200 * SS, 230 * SS), (W - 200 * SS, 230 * SS), (W - 150 * SS, 90 * SS), (150 * SS, 90 * SS)], fill=(214, 182, 118, 255), outline=INK)
    d.line([(150 * SS, 90 * SS), (W - 150 * SS, 90 * SS), (W - 200 * SS, 230 * SS), (200 * SS, 230 * SS), (150 * SS, 90 * SS)], fill=INK, width=14 * SS)
    d.rounded_rectangle([170 * SS, 210 * SS, W - 170 * SS, 250 * SS], 16 * SS, fill=(150, 64, 52, 255), outline=INK, width=8 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 230 * SS)
    d.text((W / 2, 470 * SS), "£", font=f, fill=(90, 60, 30, 255), anchor="mm")
    return im


def bez(p0, p1, p2, n=30):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def rat(tail=True):
    """Side view, facing right. Without a tail: a short cut stub."""
    W, H = 1000 * SS, 460 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    PINK, GREY, GREY_L = (232, 150, 160, 255), (132, 126, 142, 255), (176, 170, 184, 255)
    if tail:
        pts = [(x * SS, y * SS) for x, y in bez((360, 300), (120, 400), (40, 200))]
        d.line(pts, fill=INK, width=40 * SS, joint="curve"); d.line(pts, fill=PINK, width=22 * SS, joint="curve")
    else:
        d.line(S(372, 300, 318, 316), fill=INK, width=40 * SS); d.line(S(372, 300, 322, 315), fill=PINK, width=22 * SS)
        d.ellipse(S(300, 300, 334, 332), fill=(200, 70, 80, 255), outline=INK, width=6 * SS)
    for x in (430, 520, 650, 730):                                # little legs
        d.line(S(x, 340, x + 12, 412), fill=INK, width=18 * SS); d.line(S(x + 12, 412, x + 40, 412), fill=INK, width=16 * SS)
    d.ellipse(S(340, 150, 760, 390), fill=GREY, outline=INK, width=14 * SS)        # body
    d.polygon(S(700, 170, 940, 270, 905, 300, 700, 350), fill=GREY)                 # snout
    d.line(S(700, 170, 940, 270, 905, 300, 700, 350), fill=INK, width=14 * SS)
    d.ellipse(S(410, 260, 700, 380), fill=GREY_L)                                   # belly
    d.ellipse(S(670, 110, 770, 210), fill=PINK, outline=INK, width=12 * SS)         # ear
    d.ellipse(S(915, 255, 955, 295), fill=PINK, outline=INK, width=8 * SS)          # nose
    d.ellipse(S(790, 225, 822, 257), fill=INK)                                      # eye
    d.ellipse(S(800, 230, 810, 240), fill=(255, 255, 255, 255))
    for dy in (-18, 0, 18): d.line(S(905, 285, 985, 285 + dy * 2), fill=INK, width=4 * SS)
    return im


def tailpile():
    W, H = 900 * SS, 620 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1902)
    d.polygon([(90 * SS, 330 * SS), (810 * SS, 330 * SS), (740 * SS, 600 * SS), (160 * SS, 600 * SS)], fill=(186, 140, 82, 255))   # basket
    for i in range(14):
        a = 330 + i * 19; d.line([(90 * SS + (a - 330) * 0.26 * SS, a * SS), (810 * SS - (a - 330) * 0.26 * SS, a * SS)], fill=(150, 106, 58, 255), width=5 * SS)
    for k in range(38):                                     # heaped tails above the rim
        cx, cy = rng.uniform(170, 730), rng.uniform(140, 330) + abs(rng.uniform(-1, 1)) * 0.0
        cy = 330 - (230 - abs(cx - 450) * 0.6) * rng.uniform(0.15, 1.0)
        a, L = rng.uniform(0, 2 * np.pi), rng.uniform(110, 190); bend = rng.uniform(-80, 80)
        p0 = (cx - np.cos(a) * L / 2, cy - np.sin(a) * L / 2 * 0.5); p2 = (cx + np.cos(a) * L / 2, cy + np.sin(a) * L / 2 * 0.5)
        pts = [(x * SS, y * SS) for x, y in bez(p0, (cx - np.sin(a) * bend, cy + np.cos(a) * bend * 0.5), p2)]
        d.line(pts, fill=INK, width=26 * SS, joint="curve"); d.line(pts, fill=(232, 150, 160, 255), width=13 * SS, joint="curve")
    d.line([(90 * SS, 330 * SS), (810 * SS, 330 * SS), (740 * SS, 600 * SS), (160 * SS, 600 * SS), (90 * SS, 330 * SS)], fill=INK, width=14 * SS)
    return im


def coin():
    W = H = 520 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.ellipse([20 * SS, 20 * SS, W - 20 * SS, H - 20 * SS], fill=(236, 186, 70, 255), outline=INK, width=16 * SS)
    d.ellipse([80 * SS, 80 * SS, W - 80 * SS, H - 80 * SS], outline=(196, 140, 40, 255), width=10 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 190 * SS)
    d.text((W / 2, H / 2 + 6 * SS), "1¢", font=f, fill=(120, 74, 20, 255), anchor="mm")
    return im


def meat(seed):
    """A raw chunk of meat: red, darker marbling, a streak of fat."""
    W, H = 600 * SS, 460 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    n = 11; ang = np.sort(r.uniform(0, 2 * np.pi, n)); rad = r.uniform(0.75, 1.0, n)
    pts = [((300 + 250 * rr * np.cos(a)) * SS, (240 + 190 * rr * np.sin(a)) * SS) for a, rr in zip(ang, rad)]
    d.polygon(pts, fill=(196, 58, 64, 255))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    q = Image.new("RGBA", (W, H)); qd = ImageDraw.Draw(q)
    for k in range(5):
        y0 = r.uniform(120, 360); pts2 = [(x * SS, (y0 + 26 * np.sin(x / 60 + k)) * SS) for x in np.linspace(40, 560, 40)]
        qd.line(pts2, fill=(150, 34, 46, 255), width=12 * SS)
    y0 = r.uniform(170, 300); qd.line([(x * SS, (y0 + 30 * np.sin(x / 90)) * SS) for x in np.linspace(40, 560, 40)], fill=(246, 222, 200, 255), width=26 * SS)
    im.paste(q, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(q.getchannel("A")))))
    d.line(pts + [pts[0]], fill=INK, width=14 * SS, joint="curve")
    return im


def vulture():
    """Flying vulture, wings spread, facing right."""
    W, H = 1400 * SS, 700 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    BR, BR_D = (78, 60, 58, 255), (52, 40, 42, 255)
    L = [(690, 330), (430, 210), (130, 150), (80, 205), (170, 218), (120, 262), (215, 266), (180, 315), (290, 308), (300, 352), (420, 345), (650, 425)]
    for wing in (L, [(1460 - x, y) for x, y in L]):
        pts = [(x * SS, y * SS) for x, y in wing]
        d.polygon(pts, fill=BR)
        for k in range(4):
            t = 0.3 + 0.17 * k; a0 = wing[0]; a1 = wing[2]
            d.line(S(a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t + 20, a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t + 120), fill=BR_D, width=9 * SS)
        d.line(pts + [pts[0]], fill=INK, width=12 * SS, joint="curve")
    d.ellipse(S(580, 300, 880, 460), fill=BR, outline=INK, width=14 * SS)                 # body
    d.polygon(S(560, 380, 430, 330, 440, 450), fill=BR_D); d.line(S(560, 380, 430, 330, 440, 450, 560, 400), fill=INK, width=12 * SS)   # tail
    d.ellipse(S(860, 300, 940, 360), fill=(240, 236, 226, 255), outline=INK, width=10 * SS)   # ruff
    d.ellipse(S(905, 250, 1015, 340), fill=(206, 92, 84, 255), outline=INK, width=12 * SS)     # bald red head
    d.polygon(S(1005, 290, 1070, 310, 1005, 322), fill=(236, 220, 180, 255)); d.line(S(1005, 290, 1070, 310, 1005, 322), fill=INK, width=8 * SS)
    d.ellipse(S(965, 272, 985, 292), fill=INK)
    return im


def rabbit():
    """Side view, facing right: a round farm rabbit mid-hop, tall ears, white cotton tail."""
    W, H = 760 * SS, 680 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    FUR, FUR_D, PINK = (176, 140, 110, 255), (140, 106, 82, 255), (236, 168, 176, 255)
    d.ellipse(S(60, 330, 200, 460), fill=(250, 248, 242, 255), outline=INK, width=12 * SS)        # tail
    d.ellipse(S(110, 300, 520, 620), fill=FUR, outline=INK, width=14 * SS)                         # body
    d.ellipse(S(140, 470, 330, 640), fill=FUR_D, outline=INK, width=12 * SS)                       # hind leg
    d.ellipse(S(440, 560, 560, 630), fill=FUR_D, outline=INK, width=10 * SS)                       # front paw
    for ex, tilt in ((470, -30), (540, 10)):                                                       # ears
        d.ellipse(S(ex - 40 + tilt, 30, ex + 40 + tilt, 330), fill=FUR, outline=INK, width=12 * SS)
        d.ellipse(S(ex - 18 + tilt, 70, ex + 18 + tilt, 290), fill=PINK)
    d.ellipse(S(400, 230, 690, 480), fill=FUR, outline=INK, width=14 * SS)                         # head
    d.ellipse(S(560, 300, 600, 340), fill=INK); d.ellipse(S(572, 306, 584, 318), fill=(255, 255, 255, 255))
    d.ellipse(S(664, 360, 700, 392), fill=PINK, outline=INK, width=7 * SS)
    for dy in (-14, 6, 26): d.line(S(660, 390, 740, 390 + dy * 1.6), fill=INK, width=4 * SS)
    d.ellipse(S(470, 390, 560, 440), fill=(236, 200, 190, 255))
    return im


def carriage():
    """Side view of a dark coach with gold trim, a window and two big wheels (it can drive off)."""
    W, H = 1600 * SS, 1100 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    BODY, GOLD = (52, 40, 70, 255), (224, 178, 64, 255)
    d.rounded_rectangle(S(330, 230, 1260, 800), 90 * SS, fill=BODY, outline=INK, width=16 * SS)
    d.rounded_rectangle(S(380, 280, 1210, 750), 60 * SS, outline=GOLD, width=10 * SS)
    d.rounded_rectangle(S(520, 320, 1060, 560), 30 * SS, fill=(250, 226, 160, 255), outline=INK, width=12 * SS)
    d.line(S(790, 320, 790, 560), fill=INK, width=10 * SS)
    d.rectangle(S(300, 170, 1290, 240), fill=(70, 56, 90, 255), outline=INK, width=12 * SS)
    d.ellipse(S(760, 610, 820, 670), fill=GOLD, outline=INK, width=8 * SS)
    for cx, r in ((470, 210), (1130, 230)):
        cy = 1080 - r
        d.ellipse(S(cx - r, cy - r, cx + r, cy + r), fill=(120, 60, 46, 255), outline=INK, width=16 * SS)
        d.ellipse(S(cx - r + 40, cy - r + 40, cx + r - 40, cy + r - 40), fill=(0, 0, 0, 0), outline=(90, 46, 36, 255), width=10 * SS)
        for a in range(8):
            t = a / 8 * 2 * np.pi; d.line(S(cx, cy, cx + (r - 30) * np.cos(t), cy + (r - 30) * np.sin(t)), fill=INK, width=10 * SS)
        d.ellipse(S(cx - 34, cy - 34, cx + 34, cy + 34), fill=GOLD, outline=INK, width=8 * SS)
    return im


def emu():
    """Side view, facing right, running: shaggy grey-brown body, long neck, long legs."""
    W, H = 900 * SS, 1300 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    FE, FE_D, SK = (112, 96, 84, 255), (84, 70, 62, 255), (120, 140, 170, 255)
    for (hx, hy), (kx, ky), (fx, fy) in (((400, 760), (300, 1000), (360, 1270)), ((470, 760), (600, 980), (700, 1180))):
        d.line(S(hx, hy, kx, ky, fx, fy), fill=INK, width=30 * SS, joint="curve"); d.line(S(hx, hy, kx, ky, fx, fy), fill=(150, 140, 120, 255), width=16 * SS, joint="curve")
        d.line(S(fx, fy, fx + 70, fy + 6), fill=INK, width=18 * SS)
    d.ellipse(S(140, 430, 640, 820), fill=FE, outline=INK, width=16 * SS)             # body
    for k in range(9):                                                                 # shaggy feather strokes
        x0 = 190 + k * 48; d.line(S(x0, 560 + (k % 3) * 40, x0 - 50, 740 + (k % 2) * 40), fill=FE_D, width=12 * SS)
    neck = [(x * SS, y * SS) for x, y in bez((560, 520), (700, 380), (690, 120))]
    d.line(neck, fill=INK, width=96 * SS, joint="curve"); d.line(neck, fill=SK, width=70 * SS, joint="curve")
    d.ellipse(S(620, 50, 790, 190), fill=SK, outline=INK, width=14 * SS)               # head
    d.polygon(S(770, 110, 880, 135, 770, 160), fill=(60, 52, 50, 255)); d.line(S(770, 110, 880, 135, 770, 160), fill=INK, width=10 * SS)
    d.ellipse(S(705, 92, 745, 132), fill=(240, 120, 60, 255), outline=INK, width=6 * SS); d.ellipse(S(718, 104, 734, 120), fill=INK)
    for k in range(4): d.line(S(630 + k * 20, 70, 600 + k * 26, 30), fill=FE_D, width=10 * SS)
    return im


def truck():
    """Side view, facing right: a 1930s flatbed truck with a machine gun on the back."""
    W, H = 1800 * SS, 1100 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    BODY, BODY_D = (96, 112, 84, 255), (70, 84, 62, 255)
    d.rectangle(S(120, 620, 1120, 760), fill=(140, 104, 64, 255), outline=INK, width=14 * SS)               # flatbed
    for x in range(160, 1120, 120): d.line(S(x, 630, x, 750), fill=(110, 80, 48, 255), width=8 * SS)
    d.rounded_rectangle(S(1100, 360, 1460, 780), 40 * SS, fill=BODY, outline=INK, width=16 * SS)            # cab
    d.rounded_rectangle(S(1160, 420, 1400, 580), 20 * SS, fill=(196, 222, 236, 255), outline=INK, width=12 * SS)
    d.rounded_rectangle(S(1440, 540, 1740, 790), 50 * SS, fill=BODY, outline=INK, width=16 * SS)            # bonnet
    for k in range(5): d.line(S(1500 + k * 44, 580, 1500 + k * 44, 720), fill=BODY_D, width=10 * SS)
    d.ellipse(S(1700, 600, 1760, 660), fill=(250, 230, 160, 255), outline=INK, width=8 * SS)
    for cx in (420, 1480):
        r = 170; cy = 1090 - r
        d.ellipse(S(cx - r, cy - r, cx + r, cy + r), fill=(52, 46, 54, 255), outline=INK, width=16 * SS)
        d.ellipse(S(cx - 70, cy - 70, cx + 70, cy + 70), fill=(170, 160, 150, 255), outline=INK, width=10 * SS)
    d.line(S(560, 620, 600, 470), fill=INK, width=24 * SS)                                                  # gun post
    d.rounded_rectangle(S(420, 410, 900, 480), 20 * SS, fill=(60, 56, 64, 255), outline=INK, width=12 * SS)  # gun
    d.rectangle(S(900, 428, 1080, 460), fill=(60, 56, 64, 255), outline=INK, width=10 * SS)
    d.ellipse(S(560, 340, 700, 420), fill=(80, 76, 86, 255), outline=INK, width=10 * SS)                    # drum magazine
    return im


def lewis():
    """A machine gun on a bipod, facing right."""
    W, H = 1100 * SS, 520 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    for x2 in (700, 820): d.line(S(760, 220, x2, 510), fill=INK, width=18 * SS)
    d.polygon(S(40, 250, 260, 200, 260, 300, 60, 340), fill=(140, 104, 64, 255)); d.line(S(40, 250, 260, 200, 260, 300, 60, 340, 40, 250), fill=INK, width=12 * SS)
    d.rounded_rectangle(S(250, 170, 860, 280), 40 * SS, fill=(70, 66, 74, 255), outline=INK, width=14 * SS)
    for k in range(8): d.line(S(560 + k * 36, 180, 560 + k * 36, 270), fill=(46, 42, 50, 255), width=8 * SS)
    d.rectangle(S(860, 205, 1080, 245), fill=(70, 66, 74, 255), outline=INK, width=10 * SS)
    d.ellipse(S(330, 60, 560, 190), fill=(88, 84, 94, 255), outline=INK, width=12 * SS)
    return im


def pig():
    """Side view, facing right: a round pink pig."""
    W, H = 900 * SS, 620 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    PK, PK_D = (240, 170, 176, 255), (214, 136, 146, 255)
    for x in (250, 340, 560, 650): d.rounded_rectangle(S(x - 32, 430, x + 32, 600), 16 * SS, fill=PK_D, outline=INK, width=12 * SS)
    d.line([(x * SS, y * SS) for x, y in bez((110, 300), (40, 250), (80, 200))], fill=INK, width=16 * SS, joint="curve")
    d.ellipse(S(90, 170, 720, 520), fill=PK, outline=INK, width=16 * SS)
    d.ellipse(S(560, 150, 820, 420), fill=PK, outline=INK, width=16 * SS)
    d.ellipse(S(770, 250, 870, 350), fill=PK_D, outline=INK, width=12 * SS)
    for y in (285, 315): d.ellipse(S(820, y - 10, 840, y + 10), fill=INK)
    d.polygon(S(600, 190, 640, 70, 700, 170), fill=PK_D); d.line(S(600, 190, 640, 70, 700, 170), fill=INK, width=12 * SS)
    d.ellipse(S(700, 220, 740, 260), fill=INK); d.ellipse(S(710, 226, 722, 238), fill=(255, 255, 255, 255))
    return im


def warship():
    """Side view, facing right: a dark three-masted steam frigate with white sails and gun ports."""
    W, H = 2000 * SS, 1700 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    for mx, mh in ((560, 360), (1000, 200), (1440, 360)):
        d.line(S(mx, 1250, mx, mh), fill=INK, width=26 * SS)
        for k, (w, y0, y1) in enumerate(((340, mh + 60, mh + 330), (300, mh + 360, mh + 620), (250, mh + 650, mh + 880))):
            if y1 > 1200: continue
            pts = S(mx - w / 2, y0, mx + w / 2, y0, mx + w / 2 + 20, y1, mx - w / 2 - 20, y1)
            d.polygon(pts, fill=(246, 240, 224, 255)); d.line(pts + pts[:2], fill=INK, width=10 * SS)
        d.polygon(S(mx, mh - 60, mx + 110, mh - 30, mx, mh), fill=(200, 50, 60, 255))
    d.rectangle(S(1100, 1000, 1180, 1250), fill=(40, 36, 44, 255), outline=INK, width=10 * SS)              # funnel
    hull = S(80, 1180, 1940, 1180, 1820, 1520, 220, 1520)
    d.polygon(hull, fill=(36, 34, 44, 255)); d.line(hull + hull[:2], fill=INK, width=16 * SS)
    d.rectangle(S(140, 1270, 1880, 1310), fill=(236, 226, 200, 255))
    for x in range(260, 1800, 130): d.rectangle(S(x, 1276, x + 50, 1304), fill=INK)
    d.line(S(1940, 1180, 2000, 1080), fill=INK, width=14 * SS)
    return im


def cannon():
    W, H = 900 * SS, 520 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.polygon(S(120, 200, 800, 130, 820, 250, 140, 330), fill=(60, 58, 66, 255)); d.line(S(120, 200, 800, 130, 820, 250, 140, 330, 120, 200), fill=INK, width=14 * SS)
    d.ellipse(S(60, 180, 200, 340), fill=(60, 58, 66, 255), outline=INK, width=12 * SS)
    d.ellipse(S(220, 230, 500, 510), fill=(140, 96, 58, 255), outline=INK, width=14 * SS)
    for a in range(6):
        t = a / 6 * np.pi; d.line(S(360 - 130 * np.cos(t), 370 - 130 * np.sin(t), 360 + 130 * np.cos(t), 370 + 130 * np.sin(t)), fill=INK, width=8 * SS)
    return im


def chicken(headless=False):
    """Side view, facing right: a white farm chicken; headless: a neck stub instead of a head."""
    W, H = 700 * SS, 820 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    WH, WH_D, RED, YEL = (250, 248, 240, 255), (214, 210, 200, 255), (214, 58, 58, 255), (240, 182, 60, 255)
    for x in (300, 380):
        d.line(S(x, 640, x - 10, 790), fill=YEL, width=16 * SS); d.line(S(x - 10, 790, x + 50, 795), fill=YEL, width=12 * SS)
    d.polygon(S(130, 470, 40, 300, 110, 330, 90, 250, 190, 400), fill=WH); d.line(S(130, 470, 40, 300, 110, 330, 90, 250, 190, 400), fill=INK, width=12 * SS)
    d.ellipse(S(100, 360, 560, 700), fill=WH, outline=INK, width=16 * SS)
    d.ellipse(S(200, 450, 420, 600), fill=WH_D, outline=INK, width=10 * SS)                              # wing
    if headless:
        d.rounded_rectangle(S(420, 250, 540, 440), 40 * SS, fill=WH, outline=INK, width=14 * SS)          # neck stub
        d.ellipse(S(424, 222, 536, 282), fill=(196, 70, 74, 255), outline=INK, width=10 * SS)
    else:
        d.rounded_rectangle(S(420, 250, 540, 440), 40 * SS, fill=WH)
        d.ellipse(S(400, 120, 600, 320), fill=WH, outline=INK, width=14 * SS)
        for k in range(3): d.ellipse(S(430 + k * 46, 70 + (k % 2) * 16, 490 + k * 46, 150), fill=RED, outline=INK, width=8 * SS)
        d.polygon(S(590, 200, 680, 225, 590, 250), fill=YEL); d.line(S(590, 200, 680, 225, 590, 250), fill=INK, width=8 * SS)
        d.ellipse(S(560, 250, 600, 320), fill=RED, outline=INK, width=6 * SS)
        d.ellipse(S(520, 180, 550, 210), fill=INK)
    return im


def axe():
    W, H = 360 * SS, 900 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.rounded_rectangle(S(150, 120, 210, 880), 20 * SS, fill=(170, 120, 72, 255), outline=INK, width=12 * SS)
    d.polygon(S(130, 60, 330, 20, 340, 260, 130, 220), fill=(190, 194, 206, 255)); d.line(S(130, 60, 330, 20, 340, 260, 130, 220, 130, 60), fill=INK, width=12 * SS)
    return im


def dropper():
    W, H = 200 * SS, 700 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.rounded_rectangle(S(50, 20, 150, 200), 50 * SS, fill=(214, 70, 70, 255), outline=INK, width=12 * SS)
    d.polygon(S(64, 200, 136, 200, 116, 640, 84, 640), fill=(220, 236, 246, 255)); d.line(S(64, 200, 136, 200, 116, 640, 84, 640, 64, 200), fill=INK, width=10 * SS)
    d.rectangle(S(72, 360, 128, 600), fill=(240, 220, 150, 255))
    return im


def quarter():
    W = H = 520 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.ellipse([20 * SS, 20 * SS, W - 20 * SS, H - 20 * SS], fill=(206, 208, 214, 255), outline=INK, width=16 * SS)
    d.ellipse([80 * SS, 80 * SS, W - 80 * SS, H - 80 * SS], outline=(160, 162, 172, 255), width=10 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 170 * SS)
    d.text((W / 2, H / 2 + 6 * SS), "25¢", font=f, fill=(90, 92, 104, 255), anchor="mm")
    return im


def tent():
    """A striped sideshow tent with a banner: MIRACLE MIKE."""
    W, H = 1800 * SS, 1600 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    base = [(120, 1580), (1680, 1580), (1600, 800), (200, 800)]
    for k in range(8):
        x0 = 120 + k * 195; c = (214, 62, 62, 255) if k % 2 == 0 else (250, 240, 220, 255)
        d.polygon(S(x0, 1580, x0 + 195, 1580, 200 + (k + 1) * 175, 800, 200 + k * 175, 800), fill=c)
    d.line(S(*sum(base + [base[0]], ())), fill=INK, width=16 * SS)
    roof = S(150, 820, 900, 260, 1650, 820)
    d.polygon(roof, fill=(214, 62, 62, 255)); d.line(roof + roof[:2], fill=INK, width=16 * SS)
    for k in range(1, 5): d.line(S(900, 260, 150 + k * 300, 820), fill=(250, 240, 220, 255), width=40 * SS)
    d.line(roof + roof[:2], fill=INK, width=16 * SS)
    d.line(S(900, 260, 900, 120), fill=INK, width=14 * SS); d.polygon(S(900, 120, 1040, 160, 900, 200), fill=(240, 182, 60, 255))
    d.polygon(S(700, 1580, 1100, 1580, 900, 1060), fill=(52, 40, 56, 255))
    d.rounded_rectangle(S(260, 860, 1540, 1060), 30 * SS, fill=(250, 226, 120, 255), outline=INK, width=14 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 130 * SS)
    d.text((900 * SS, 962 * SS), "MIRACLE MIKE", font=f, fill=(170, 40, 40, 255), anchor="mm")
    return im


def motelsign():
    W, H = 900 * SS, 1300 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.rectangle(S(420, 500, 480, 1290), fill=(90, 84, 96, 255), outline=INK, width=12 * SS)
    d.rounded_rectangle(S(80, 40, 820, 520), 60 * SS, fill=(44, 110, 120, 255), outline=INK, width=16 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 190 * SS)
    d.text((450 * SS, 290 * SS), "MOTEL", font=f, fill=(255, 120, 110, 255), anchor="mm")
    return im


def pigdead():
    """The pig on its back, legs up, X eyes."""
    im = pig().rotate(180); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    W, H = im.size; ex, ey = W / SS - 720, H / SS - 240
    for a in (-1, 1): d.line(S(ex - 26, ey - 26 * a, ex + 26, ey + 26 * a), fill=INK, width=12 * SS)
    return im


def tomb():
    W, H = 700 * SS, 900 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.rectangle(S(300, 60, 400, 880), fill=(150, 108, 66, 255), outline=INK, width=12 * SS)
    d.rectangle(S(80, 240, 620, 340), fill=(150, 108, 66, 255), outline=INK, width=12 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 80 * SS)
    d.text((350 * SS, 292 * SS), "PIG", font=f, fill=(250, 240, 220, 255), anchor="mm")
    d.ellipse(S(120, 820, 580, 900), fill=(110, 84, 60, 255), outline=INK, width=10 * SS)
    return im


def whale():
    """A dead sperm whale lying on the sand, side view, head (blunt) to the right."""
    W, H = 2400 * SS, 760 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    G, G_D, BELLY = (112, 116, 134, 255), (84, 86, 104, 255), (196, 190, 196, 255)
    body = [(x * SS, y * SS) for x, y in bez((260, 520), (900, 110), (2300, 160))] + [(2340 * SS, 300 * SS), (2340 * SS, 690 * SS)] + \
           [(x * SS, y * SS) for x, y in bez((2300, 740), (1200, 760), (260, 600))]
    d.polygon(S(270, 540, 40, 380, 120, 560, 30, 720, 290, 600), fill=G_D); d.line(S(270, 540, 40, 380, 120, 560, 30, 720, 290, 600), fill=INK, width=14 * SS)
    d.polygon(body, fill=G)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(body, fill=255)
    q = Image.new("RGBA", (W, H)); qd = ImageDraw.Draw(q)
    qd.ellipse(S(700, 560, 2300, 900), fill=BELLY)
    for k in range(7): qd.line(S(1000 + k * 170, 280 + (k % 2) * 30, 1080 + k * 170, 330), fill=G_D, width=10 * SS)
    im.paste(q, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(q.getchannel("A")))))
    d.line(body + [body[0]], fill=INK, width=16 * SS, joint="curve")
    d.polygon(S(1500, 560, 1720, 700, 1440, 690), fill=G_D); d.line(S(1500, 560, 1720, 700, 1440, 690, 1500, 560), fill=INK, width=12 * SS)
    for a in (-1, 1): d.line(S(2160 - 22, 330 - 22 * a, 2160 + 22, 330 + 22 * a), fill=INK, width=12 * SS)     # X eye
    d.line(S(1960, 600, 2330, 600), fill=INK, width=10 * SS)
    for k in range(3):                                                                                         # stink lines
        x = 900 + k * 420; d.line([(xx * SS, yy * SS) for xx, yy in bez((x, 150), (x + 60, 90), (x, 30))], fill=(120, 150, 80, 255), width=12 * SS)
    return im


def blubber(seed):
    """A chunk of whale: pale pink-grey flesh with a dark grey skin edge."""
    W, H = 600 * SS, 460 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    n = 10; ang = np.sort(r.uniform(0, 2 * np.pi, n)); rad = r.uniform(0.72, 1.0, n)
    pts = [((300 + 250 * rr * np.cos(a)) * SS, (240 + 190 * rr * np.sin(a)) * SS) for a, rr in zip(ang, rad)]
    d.polygon(pts, fill=(232, 196, 186, 255))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    q = Image.new("RGBA", (W, H)); qd = ImageDraw.Draw(q)
    qd.rectangle([0, 0, W, 130 * SS], fill=(96, 98, 116, 255))
    for k in range(3): qd.line([(x * SS, (200 + k * 60 + 18 * np.sin(x / 70 + k)) * SS) for x in np.linspace(40, 560, 40)], fill=(206, 160, 152, 255), width=10 * SS)
    im.paste(q, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(q.getchannel("A")))))
    d.line(pts + [pts[0]], fill=INK, width=14 * SS, joint="curve")
    return im


def blast():
    """A big sand-and-smoke explosion cloud with flying chunks."""
    W, H = 1800 * SS, 1800 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(12); S = lambda *v: [x * SS for x in v]
    d.polygon(S(600, 1800, 1200, 1800, 1120, 900, 680, 900), fill=(196, 170, 128, 255))
    for k in range(26):
        a = r.uniform(np.pi * 1.05, np.pi * 1.95); rr = r.uniform(200, 560); cx = 900 + np.cos(a) * rr * 0.9; cy = 820 + np.sin(a) * rr * 0.9
        s = r.uniform(120, 230); c = (226, 206, 168, 255) if k % 3 else (180, 160, 130, 255)
        d.ellipse(S(cx - s, cy - s, cx + s, cy + s), fill=c, outline=INK, width=10 * SS)
    d.ellipse(S(560, 520, 1240, 1100), fill=(248, 196, 90, 255), outline=INK, width=12 * SS)
    d.ellipse(S(700, 640, 1100, 980), fill=(255, 238, 170, 255))
    for k in range(9):
        a = r.uniform(np.pi * 1.1, np.pi * 1.9); rr = r.uniform(640, 820); cx = 900 + np.cos(a) * rr; cy = 820 + np.sin(a) * rr * 0.9
        d.ellipse(S(cx - 40, cy - 30, cx + 40, cy + 30), fill=(232, 196, 186, 255), outline=INK, width=8 * SS)
    return im


def car(crushed=False):
    """Side view, facing right: a shiny new 1970 sedan; crushed: roof caved in, a whale chunk on top."""
    W, H = 1900 * SS, 760 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    BODY, BODY_L = (60, 132, 160, 255), (120, 186, 206, 255)
    d.rounded_rectangle(S(60, 330, 1840, 590), 60 * SS, fill=BODY, outline=INK, width=16 * SS)
    roof = S(440, 340, 600, 140, 1240, 140, 1420, 340) if not crushed else S(440, 340, 640, 300, 1220, 300, 1420, 340)
    d.polygon(roof, fill=BODY); d.line(roof + roof[:2], fill=INK, width=16 * SS)
    if not crushed:
        for wpts in (S(520, 330, 640, 180, 900, 180, 900, 330), S(940, 330, 940, 180, 1200, 180, 1330, 330)):
            d.polygon(wpts, fill=(206, 230, 240, 255)); d.line(wpts + wpts[:2], fill=INK, width=10 * SS)
    d.line(S(90, 440, 1810, 440), fill=(236, 236, 240, 255), width=14 * SS)
    d.line(S(100, 470, 1800, 470), fill=BODY_L, width=6 * SS)
    d.ellipse(S(1780, 380, 1850, 440), fill=(250, 236, 170, 255), outline=INK, width=8 * SS)
    for cx in (420, 1480):
        r = 150; cy = 750 - r
        d.ellipse(S(cx - r, cy - r, cx + r, cy + r), fill=(40, 36, 44, 255), outline=INK, width=14 * SS)
        d.ellipse(S(cx - 70, cy - 70, cx + 70, cy + 70), fill=(214, 214, 222, 255), outline=INK, width=10 * SS)
    if not crushed:
        for x, y in ((700, 250), (1500, 400)): d.line(S(x - 30, y, x + 30, y), fill=(255, 255, 255, 255), width=8 * SS); d.line(S(x, y - 30, x, y + 30), fill=(255, 255, 255, 255), width=8 * SS)
    else:
        ch = blubber(5).resize((700 * SS, 540 * SS)); im.alpha_composite(ch, (560 * SS, 0))
        for k in range(5): d.line(S(600 + k * 150, 330, 640 + k * 150, 400), fill=INK, width=8 * SS)
    return im


def gull():
    """A seagull flying, wings up, facing right."""
    W, H = 900 * SS, 520 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    for wing in (S(430, 300, 200, 40, 120, 70, 330, 330), S(470, 300, 640, 30, 720, 60, 560, 330)):
        d.polygon(wing, fill=(236, 238, 242, 255)); d.line(wing + wing[:2], fill=INK, width=12 * SS)
    d.polygon(S(120, 70, 200, 40, 230, 120), fill=(60, 60, 70, 255)); d.polygon(S(640, 30, 720, 60, 660, 120), fill=(60, 60, 70, 255))
    d.ellipse(S(260, 280, 680, 420), fill=(250, 250, 252, 255), outline=INK, width=12 * SS)
    d.ellipse(S(620, 250, 760, 360), fill=(250, 250, 252, 255), outline=INK, width=12 * SS)
    d.polygon(S(750, 300, 850, 320, 750, 335), fill=(240, 190, 60, 255)); d.line(S(750, 300, 850, 320, 750, 335), fill=INK, width=8 * SS)
    d.ellipse(S(690, 280, 712, 302), fill=INK)
    d.polygon(S(270, 340, 160, 300, 180, 400), fill=(236, 238, 242, 255)); d.line(S(270, 340, 160, 300, 180, 400, 270, 380), fill=INK, width=10 * SS)
    return im


def plunger():
    """A TNT plunger detonator box."""
    W, H = 500 * SS, 700 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    d.rectangle(S(230, 60, 270, 360), fill=(150, 150, 160, 255), outline=INK, width=10 * SS)
    d.rounded_rectangle(S(120, 30, 380, 90), 20 * SS, fill=(60, 56, 64, 255), outline=INK, width=10 * SS)
    d.rectangle(S(60, 340, 440, 690), fill=(170, 54, 48, 255), outline=INK, width=14 * SS)
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 120 * SS)
    d.text((250 * SS, 520 * SS), "TNT", font=f, fill=(250, 236, 200, 255), anchor="mm")
    return im


def horse(rider=None, silk=(214, 60, 70), cap=(250, 214, 70), coat=(150, 94, 58), stride=0):
    """Side view, facing right, galloping race horse; rider None / "up" (alive, crouched) / "slump" (lifeless over the neck)."""
    W, H = 1500 * SS, 1300 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    C, CD = coat + (255,), tuple(int(v * 0.72) for v in coat) + (255,)
    def leg(x, y, a1, a2, col):
        x1, y1 = x + 230 * np.sin(a1), y + 230 * np.cos(a1); x2, y2 = x1 + 220 * np.sin(a2), y1 + 220 * np.cos(a2)
        d.line(S(x, y, x1, y1, x2, y2), fill=INK, width=64 * SS, joint="curve"); d.line(S(x, y, x1, y1, x2, y2), fill=col, width=44 * SS, joint="curve")
        d.ellipse(S(x2 - 34, y2 - 20, x2 + 34, y2 + 24), fill=(60, 50, 56, 255), outline=INK, width=8 * SS)
    g = [(0.6, -0.5, -0.7, 0.4), (-0.7, 0.3, 0.9, -0.3)][stride % 2]
    leg(1000, 760, g[0] + 0.25, g[1] + 0.2, CD); leg(420, 760, g[2] - 0.25, g[3] - 0.2, CD)
    d.polygon([(x * SS, y * SS) for x, y in bez((300, 640), (120, 640), (60, 940))] + S(110, 960, 330, 720), fill=(70, 50, 44, 255), outline=INK, width=10 * SS)
    d.ellipse(S(280, 540, 1120, 880), fill=C, outline=INK, width=16 * SS)
    neck = S(950, 620, 1150, 330, 1290, 300, 1200, 720)
    d.polygon(neck, fill=C); d.line(neck + neck[:2], fill=INK, width=16 * SS)
    d.ellipse(S(980, 580, 1180, 820), fill=C)
    head = S(1150, 280, 1290, 240, 1460, 420, 1420, 480, 1260, 430)
    d.polygon(head, fill=C); d.line(head + head[:2], fill=INK, width=16 * SS)
    d.polygon(S(1180, 290, 1200, 200, 1240, 280), fill=C, outline=INK, width=10 * SS)
    d.ellipse(S(1290, 300, 1316, 326), fill=INK); d.ellipse(S(1410, 430, 1426, 446), fill=INK)
    d.line([(x * SS, y * SS) for x, y in bez((1170, 300), (1030, 400), (980, 620))], fill=(70, 50, 44, 255), width=34 * SS)
    leg(960, 780, g[0], g[1], C); leg(380, 780, g[2], g[3], C)
    d.ellipse(S(560, 520, 820, 600), fill=(236, 230, 214, 255), outline=INK, width=10 * SS)
    d.text((690 * SS, 760 * SS), "7", fill=INK, anchor="mm")
    if rider:
        SI, CA = silk + (255,), cap + (255,)
        if rider == "up":
            body = S(620, 560, 820, 330, 940, 380, 760, 590); hx, hy = 960, 280
        else:
            body = S(620, 560, 900, 470, 1010, 540, 760, 600); hx, hy = 1080, 520
        d.line(S(680, 570, 760, 700, 820, 640), fill=INK, width=50 * SS, joint="curve"); d.line(S(680, 570, 760, 700, 820, 640), fill=(240, 240, 236, 255), width=32 * SS, joint="curve")
        d.polygon(body, fill=SI); d.line(body + body[:2], fill=INK, width=14 * SS)
        if rider == "up":
            d.line(S(860, 400, 1040, 440, 1180, 360), fill=INK, width=40 * SS, joint="curve"); d.line(S(860, 400, 1040, 440, 1180, 360), fill=SI, width=24 * SS, joint="curve")
        else:
            d.line(S(940, 520, 1000, 660, 1010, 760), fill=INK, width=40 * SS, joint="curve"); d.line(S(940, 520, 1000, 660, 1010, 760), fill=SI, width=24 * SS, joint="curve")
        r = 120
        d.ellipse(S(hx - r, hy - r, hx + r, hy + r), fill=(246, 242, 230, 255), outline=INK, width=14 * SS)
        d.chord(S(hx - r * 0.95, hy - r - 20, hx + r * 0.95, hy + 40), 180, 360, fill=CA, outline=INK, width=12 * SS)
        d.ellipse(S(hx + 40, hy - 30, hx + 190, hy + 6), fill=CA, outline=INK, width=10 * SS)
        if rider == "up":
            for ex in (hx + 10, hx + 70): d.ellipse(S(ex - 12, hy + 14, ex + 12, hy + 40), fill=INK)
            d.line(S(hx + 20, hy + 76, hx + 70, hy + 72), fill=INK, width=8 * SS)
        else:
            for ex in (hx - 10, hx + 60): d.line(S(ex - 22, hy + 30, ex + 22, hy + 30), fill=INK, width=9 * SS)
            d.ellipse(S(hx + 14, hy + 64, hx + 46, hy + 92), outline=INK, width=8 * SS)
    return im


def hedge():
    """A steeplechase fence: brushwood hedge on a white frame."""
    W, H = 1400 * SS, 560 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(4); S = lambda *v: [x * SS for x in v]
    d.rectangle(S(40, 380, 1360, 540), fill=(246, 244, 236, 255), outline=INK, width=12 * SS)
    for k in range(40):
        x = 60 + k * 33; h = r.uniform(250, 340)
        d.polygon(S(x - 40, 400, x, 400 - h, x + 40, 400), fill=(74 + int(r.uniform(0, 30)), 112, 58, 255), outline=INK, width=6 * SS)
    return im


def stand():
    """A 1920s wooden grandstand with a striped roof and a crowd."""
    W, H = 2400 * SS, 1100 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); r = np.random.default_rng(23); S = lambda *v: [x * SS for x in v]
    d.polygon(S(60, 1090, 2340, 1090, 2340, 420, 60, 420), fill=(214, 200, 176, 255), outline=INK, width=14 * SS)
    for row in range(4):
        y = 520 + row * 140
        d.line(S(60, y + 60, 2340, y + 60), fill=(160, 130, 100, 255), width=12 * SS)
        for k in range(30):
            x = 120 + k * 76 + (row % 2) * 38; c = [(214, 70, 70), (70, 110, 170), (230, 190, 80), (90, 140, 90), (240, 236, 226)][int(r.integers(0, 5))]
            d.rectangle(S(x - 22, y + 10, x + 22, y + 60), fill=c + (255,)); d.ellipse(S(x - 20, y - 30, x + 20, y + 10), fill=(244, 238, 226, 255), outline=INK, width=5 * SS)
    for k in range(12):
        x0 = 20 + k * 200; d.polygon(S(x0, 420, x0 + 200, 420, x0 + 200, 300, x0, 300), fill=(200, 60, 60, 255) if k % 2 else (246, 240, 226, 255))
    d.polygon(S(0, 300, 2400, 300, 2300, 200, 100, 200), fill=(150, 60, 60, 255), outline=INK, width=12 * SS)
    d.line(S(0, 420, 2400, 420), fill=INK, width=14 * SS); d.rectangle(S(0, 200, 2400, 420), outline=INK, width=14 * SS)
    for x in (80, 800, 1600, 2320): d.line(S(x, 420, x, 1090), fill=(120, 90, 70, 255), width=22 * SS)
    return im


def rod(angle=0, streaks=False):
    """The tamping iron: a long dark iron rod with a tapered point at the top, tilted by `angle` degrees; streaks: speed lines behind it."""
    L, w = 1800, 40; W = H = 2600 if streaks else 2000
    im = Image.new("RGBA", (W * SS, H * SS)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    a = np.radians(angle); dx, dy = np.sin(a), -np.cos(a); cx, cy = W / 2, H / 2
    p0 = (cx - dx * L / 2, cy - dy * L / 2); p1 = (cx + dx * L * 0.42, cy + dy * L * 0.42); tip = (cx + dx * L / 2, cy + dy * L / 2)
    d.line(S(*p0, *p1), fill=INK, width=(w + 20) * SS); d.line(S(*p0, *p1), fill=(92, 92, 104, 255), width=w * SS)
    nx, ny = -dy, dx
    q = [(p1[0] + nx * w / 2, p1[1] + ny * w / 2), tip, (p1[0] - nx * w / 2, p1[1] - ny * w / 2)]
    d.polygon(S(*q[0], *q[1], *q[2]), fill=(92, 92, 104, 255), outline=INK, width=10 * SS)
    d.line(S(p0[0] + nx * 8, p0[1] + ny * 8, p1[0] + nx * 8, p1[1] + ny * 8), fill=(170, 170, 182, 255), width=8 * SS)
    if streaks:
        for k, off in enumerate((-70, 0, 70)):
            a0 = (p0[0] - dx * 60 + nx * off, p0[1] - dy * 60 + ny * off); ln = 420 - 120 * abs(k - 1)
            a1 = (a0[0] - dx * ln, a0[1] - dy * ln)
            d.line(S(*a0, *a1), fill=(255, 255, 255, 230), width=22 * SS); d.line(S(*a0, *a1), fill=INK, width=6 * SS)
    return im.crop(im.getbbox())


def rodstub(angle=24, L=600):
    """The tail end of the rod (no point), for the piece that sticks out below the cheek."""
    w = 40; W = H = 1000; im = Image.new("RGBA", (W * SS, H * SS)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    a = np.radians(angle); dx, dy = np.sin(a), -np.cos(a)
    p0 = (500 - dx * L / 2, 500 - dy * L / 2); p1 = (500 + dx * L / 2, 500 + dy * L / 2)
    d.line(S(*p0, *p1), fill=INK, width=(w + 20) * SS); d.line(S(*p0, *p1), fill=(92, 92, 104, 255), width=w * SS)
    d.line(S(p0[0] - dy * 8, p0[1] + dx * 8, p1[0] - dy * 8, p1[1] + dx * 8), fill=(170, 170, 182, 255), width=8 * SS)
    d.ellipse(S(p1[0] - 40, p1[1] - 40, p1[0] + 40, p1[1] + 40), fill=(206, 60, 60, 255), outline=INK, width=8 * SS)   # entry wound
    return im.crop(im.getbbox())


def star():
    """A jagged yellow impact star."""
    W = H = 700; im = Image.new("RGBA", (W * SS, H * SS)); d = ImageDraw.Draw(im)
    pts = []
    for k in range(20):
        a = k * np.pi / 10; r = 330 if k % 2 == 0 else 150
        pts.append(((350 + r * np.cos(a)) * SS, (350 + r * np.sin(a)) * SS))
    d.polygon(pts, fill=(255, 214, 70, 255)); d.line(pts + pts[:1], fill=INK, width=16 * SS)
    d.polygon([((350 + 0.5 * (x / SS - 350)) * SS, (350 + 0.5 * (y / SS - 350)) * SS) for x, y in pts], fill=(255, 248, 200, 255))
    return im


def boulder():
    """A grey rock ledge with a drilled blast hole on top."""
    W, H = 1400 * SS, 800 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    pts = S(40, 790, 120, 300, 380, 120, 900, 90, 1240, 260, 1370, 790)
    d.polygon(pts, fill=(150, 146, 140, 255)); d.line(pts + pts[:2], fill=INK, width=16 * SS)
    for a, b in ((300, 360, ), (800, 420)): d.line(S(a, b, a + 160, b + 120, a + 120, b + 260), fill=(110, 106, 104, 255), width=12 * SS)
    d.polygon(S(380, 120, 900, 90, 860, 200, 420, 220), fill=(178, 174, 166, 255))
    d.ellipse(S(600, 110, 680, 150), fill=(50, 44, 50, 255), outline=INK, width=8 * SS)
    return im


def oxcart():
    """Side view, facing right: an ox pulling a plain wooden cart."""
    W, H = 2600 * SS, 1000 * SS; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); S = lambda *v: [x * SS for x in v]
    WOOD, WOOD_D = (170, 120, 72, 255), (120, 82, 50, 255)
    d.rectangle(S(80, 520, 1100, 640), fill=WOOD, outline=INK, width=14 * SS)
    for x in (120, 360, 600, 840, 1060): d.line(S(x, 440, x, 640), fill=WOOD_D, width=26 * SS)
    d.line(S(80, 450, 1100, 450), fill=WOOD_D, width=26 * SS)
    d.line(S(1100, 600, 1640, 560), fill=WOOD_D, width=30 * SS)
    cx, cy, r = 600, 820, 170
    d.ellipse(S(cx - r, cy - r, cx + r, cy + r), fill=WOOD, outline=INK, width=16 * SS)
    for k in range(6):
        a = k * np.pi / 3; d.line(S(cx, cy, cx + r * np.cos(a), cy + r * np.sin(a)), fill=WOOD_D, width=16 * SS)
    d.ellipse(S(cx - 34, cy - 34, cx + 34, cy + 34), fill=WOOD_D, outline=INK, width=8 * SS)
    OX, OX_D = (196, 150, 104, 255), (150, 110, 76, 255)
    for x in (1700, 1820, 2180, 2300): d.line(S(x, 700, x, 960), fill=INK, width=60 * SS); d.line(S(x, 700, x, 950), fill=OX_D, width=40 * SS)
    d.ellipse(S(1600, 430, 2400, 780), fill=OX, outline=INK, width=16 * SS)
    d.ellipse(S(2300, 400, 2560, 640), fill=OX, outline=INK, width=16 * SS)
    d.line(S(2350, 420, 2300, 330), fill=INK, width=26 * SS); d.line(S(2350, 420, 2300, 330), fill=(240, 230, 210, 255), width=14 * SS)
    d.line(S(2480, 420, 2540, 330), fill=INK, width=26 * SS); d.line(S(2480, 420, 2540, 330), fill=(240, 230, 210, 255), width=14 * SS)
    d.ellipse(S(2440, 480, 2466, 506), fill=INK); d.ellipse(S(2490, 560, 2560, 620), fill=(214, 160, 150, 255), outline=INK, width=8 * SS)
    d.line(S(1620, 520, 1560, 700), fill=INK, width=14 * SS)
    return im


if __name__ == "__main__":
    root = sys.argv[1]
    save(os.path.join(root, "beerwave"), wave(), "beerwave")
    save(os.path.join(root, "hoop"), hoop(), "hoop")
    save(os.path.join(root, "moneybag"), moneybag(), "moneybag")
    save(os.path.join(root, "rat"), rat(True), "rat")
    save(os.path.join(root, "ratnt"), rat(False), "ratnt")
    save(os.path.join(root, "tailpile"), tailpile(), "tailpile")
    save(os.path.join(root, "coin"), coin(), "coin")
    save(os.path.join(root, "meatA"), meat(1), "meatA")
    save(os.path.join(root, "meatB"), meat(7), "meatB")
    save(os.path.join(root, "vulture"), vulture(), "vulture")
    save(os.path.join(root, "rabbit"), rabbit(), "rabbit")
    save(os.path.join(root, "carriage"), carriage(), "carriage")
    for n, f in (("emu", emu), ("truck", truck), ("lewis", lewis), ("pig", pig), ("warship", warship), ("cannon", cannon), ("chicken", chicken),
                 ("headless", lambda: chicken(True)), ("axe", axe), ("dropper", dropper), ("quarter", quarter), ("tent", tent), ("motelsign", motelsign), ("pigdead", pigdead), ("tomb", tomb), ("whale", whale), ("blubberA", lambda: blubber(3)),
                 ("blubberB", lambda: blubber(11)), ("blast", blast), ("car", car), ("carcrushed", lambda: car(True)), ("gull", gull), ("plunger", plunger), ("horse", horse), ("horseUp", lambda: horse("up")), ("horseUp2", lambda: horse("up", stride=1)),
                 ("horseSlump", lambda: horse("slump")), ("horseSlump2", lambda: horse("slump", stride=1)),
                 ("rivalA", lambda: horse("up", (60, 110, 190), (240, 240, 240), (110, 70, 50))), ("rivalB", lambda: horse("up", (60, 150, 80), (40, 40, 50), (70, 50, 44), 1)),
                 ("rivalC", lambda: horse("up", (240, 180, 50), (130, 60, 160), (190, 130, 80))), ("hedge", hedge), ("stand", stand),
                 ("rod", rod), ("rodTilt", lambda: rod(28)), ("rodFly", lambda: rod(24, True)), ("rodT", lambda: rod(24)), ("star", star), ("rodStub", rodstub), ("boulder", boulder), ("oxcart", oxcart)):
        save(os.path.join(root, n), f(), n)
    print("ok")
