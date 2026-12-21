"""QuickY profile picture variants (800x800, shown as a circle on YouTube).
usage: python3 profile.py <out_dir>
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "stage"))
sys.path.insert(0, os.path.dirname(__file__))
import character as C
import puppet

S = 800
INK = (39, 25, 37, 255)


def bg_split():
    """Warm daylight top-left, deep blue bottom-right: the channel's twist in one picture."""
    im = Image.new("RGBA", (S, S)); d = ImageDraw.Draw(im)
    for y in range(S):
        k = y / S; d.line([(0, y), (S, y)], fill=(int(255 - 20 * k), int(196 - 60 * k), int(110 - 40 * k), 255))
    blue = Image.new("RGBA", (S, S))
    bd = ImageDraw.Draw(blue)
    for y in range(S):
        k = y / S; bd.line([(0, y), (S, y)], fill=(int(40 - 15 * k), int(56 - 20 * k), int(150 - 40 * k), 255))
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon([(S * 1.05, S * 0.2), (S, S), (S * -0.05, S)], fill=255)
    im.paste(blue, (0, 0), m.filter(ImageFilter.GaussianBlur(2)))
    return im


def bg_rays(c0, c1, n=14):
    im = Image.new("RGBA", (S, S), c0); d = ImageDraw.Draw(im); cx, cy = S / 2, S * 0.42
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + 2 * S * math.cos(a0), cy + 2 * S * math.sin(a0)), (cx + 2 * S * math.cos(a1), cy + 2 * S * math.sin(a1))], fill=c1)
    return im


def qmark(im, xy, size, col, width):
    d = ImageDraw.Draw(im); x, y = xy; r = size * 0.32
    d.arc([x - r, y - r, x + r, y + r], 180, 400, fill=col, width=width)
    d.line([(x + r * 0.17, y + r * 0.95), (x, y + r * 1.25), (x, y + r * 1.7)], fill=col, width=width, joint="curve")
    d.ellipse([x - width * 0.7, y + r * 2.15 - width * 0.7, x + width * 0.7, y + r * 2.15 + width * 0.7], fill=col)


def figure(face, angles, head_px):
    rig = puppet.read_rig(os.path.join(os.path.dirname(__file__), "..", "library", "puppets", "quicky"))
    im = puppet.compose(rig, angles=angles, face=face, pad=0.45)
    k = head_px / rig["head"]["diameter"]
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS), k, rig


def place(bg, fig, k, rig, head_center):
    W, H = rig["size"]; px, py = int(W * 0.45), int(H * 0.08)
    hx, hy = (rig["head"]["center"][0] + px) * k, (rig["head"]["center"][1] + py) * k
    shadow = Image.new("RGBA", fig.size, (0, 0, 0, 0)); shadow.putalpha(fig.getchannel("A").point(lambda v: int(v * 0.35)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    ox, oy = round(head_center[0] - hx), round(head_center[1] - hy)
    bg.alpha_composite(shadow, (ox + 14, oy + 18)); bg.alpha_composite(fig, (ox, oy))
    return bg


def circle_preview(ims, out):
    tiles = []
    for im in ims:
        for size in (400, 98, 40):
            m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, size * 4, size * 4], fill=255)
            t = Image.new("RGBA", (size, size), (0, 0, 0, 0)); t.paste(im.resize((size, size), Image.LANCZOS), (0, 0), m.resize((size, size), Image.LANCZOS))
            tiles.append(t)
    sheet = Image.new("RGB", (3 * (400 + 98 + 40 + 60), 440), (24, 24, 28)); x = 20
    for i, t in enumerate(tiles):
        sheet.paste(t, (x, 20 + (400 - t.height) // 2), t); x += t.width + 20
    sheet.save(out)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    lib = os.path.join(os.path.dirname(__file__), "..", "library", "puppets")
    C.build({"id": "quicky", "cloth": "#e2702e", "detail": "tunic", "hat": "beret", "hatColor": "#2b2233", "feather": "#f4d35e"}, lib)
    v = []
    # A: shocked, pointing up - "wait, WHAT?" on the day/night split
    bg = bg_split(); fig, k, rig = figure("shocked", {"armR": -115, "armL": 25, "head": 6}, 440)
    v.append(place(bg, fig, k, rig, (S * 0.45, S * 0.47)))
    # B: confused, one brow up, a big question mark behind on warm rays
    bg = bg_rays((246, 186, 96, 255), (238, 168, 80, 255)); qmark(bg, (S * 0.74, S * 0.25), 230, (39, 25, 37, 255), 30)
    fig, k, rig = figure("confused", {"armR": -20, "head": -8}, 440)
    v.append(place(bg, fig, k, rig, (S * 0.43, S * 0.5)))
    # C: happy, night blue rays (the "You see" moment)
    bg = bg_rays((34, 46, 128, 255), (46, 62, 156, 255)); fig, k, rig = figure("happy", {"armL": 120, "armR": -120}, 470)
    v.append(place(bg, fig, k, rig, (S * 0.5, S * 0.47)))
    for name, im in zip("ABC", v): im.convert("RGB").save(os.path.join(out, "quicky_profile_%s.png" % name))
    circle_preview(v, os.path.join(out, "preview_circles.png")); print("ok")
