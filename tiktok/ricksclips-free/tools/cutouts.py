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


if __name__ == "__main__":
    root = sys.argv[1]
    save(os.path.join(root, "beerwave"), wave(), "beerwave")
    save(os.path.join(root, "hoop"), hoop(), "hoop")
    save(os.path.join(root, "moneybag"), moneybag(), "moneybag")
    print("ok")
