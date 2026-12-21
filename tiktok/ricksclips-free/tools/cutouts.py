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
    print("ok")
