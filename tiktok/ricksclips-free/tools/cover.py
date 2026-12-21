"""QuickY Shorts cover template (1080x1920). Same layout and palette for every video.

usage: python3 cover.py <background.jpg> "LINE ONE|LINE *KEY* TWO|LINE THREE" <out.png> [--tag "TRUE STORY"]
Words in *stars* are set in amber. Keep it to 2-3 short lines.

Palette (matches the profile picture: warm day vs. deep blue night):
  navy   #141A3C   deep night blue, the base
  amber  #FFB23F   highlight word, tag
  coral  #FF6A3D   accent line
  cream  #FFF4E2   title text
  plum   #271925   ink (never pure black)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
NAVY, AMBER, CORAL, CREAM, PLUM = (20, 26, 60), (255, 178, 63), (255, 106, 61), (255, 244, 226), (39, 25, 37)
FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
FONT_TAG = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
HERE = os.path.dirname(os.path.abspath(__file__))
BADGE = os.path.join(HERE, "..", "channel", "profile", "quicky_profile_A.png")


def cover_fill(im):
    k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))


def fit_size(lines, maxw):
    for size in range(150, 60, -4):
        f = ImageFont.truetype(FONT, size)
        if all(f.getlength(l.replace("*", "")) <= maxw for l in lines): return f, size
    return ImageFont.truetype(FONT, 60), 60


def make(bg_path, text, out, tag="TRUE STORY"):
    im = cover_fill(Image.open(bg_path).convert("RGB")).convert("RGBA")
    # navy gradient from the middle down, so the title always reads, whatever the frame
    grad = Image.new("RGBA", (W, H)); g = ImageDraw.Draw(grad)
    for y in range(H):
        a = 0 if y < H * 0.38 else min(235, int((y - H * 0.38) / (H * 0.30) * 235))
        g.line([(0, y), (W, y)], fill=NAVY + (a,))
    im.alpha_composite(grad)
    d = ImageDraw.Draw(im)
    lines = [l.strip() for l in text.upper().split("|")]
    f, size = fit_size(lines, W - 150); lh = int(size * 1.06)
    top = int(H * 0.60) - len(lines) * lh // 2
    # tag pill
    ft = ImageFont.truetype(FONT_TAG, 40); tw = ft.getlength(tag)
    px, py = (W - tw) / 2 - 30, top - 110
    d.rounded_rectangle([px, py, px + tw + 60, py + 72], 36, fill=AMBER)
    d.text((W / 2, py + 36), tag, font=ft, fill=PLUM, anchor="mm")
    # title, centred, highlight words in amber, soft plum shadow
    for i, line in enumerate(lines):
        parts = line.split("*"); total = f.getlength(line.replace("*", "")); x = (W - total) / 2; y = top + i * lh
        for j, part in enumerate(parts):
            col = AMBER if j % 2 else CREAM
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 6, y + 8), part, font=f, fill=PLUM + (200,))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
            ImageDraw.Draw(im).text((x, y), part, font=f, fill=col); x += f.getlength(part)
    d = ImageDraw.Draw(im)
    yb = top + len(lines) * lh + 34
    d.rounded_rectangle([W / 2 - 70, yb, W / 2 + 70, yb + 12], 6, fill=CORAL)
    # channel badge: the profile picture in a cream ring + name
    r = 62; bx, by = W / 2 - 150, H - 300
    badge = Image.open(BADGE).convert("RGBA").resize((2 * r, 2 * r), Image.LANCZOS)
    m = Image.new("L", (8 * r, 8 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 8 * r, 8 * r], fill=255)
    d.ellipse([bx - r - 7, by - r - 7, bx + r + 7, by + r + 7], fill=CREAM)
    im.paste(badge, (int(bx - r), int(by - r)), m.resize((2 * r, 2 * r), Image.LANCZOS))
    fn = ImageFont.truetype(FONT, 64); d = ImageDraw.Draw(im)
    d.text((bx + r + 30, by), "QuickY", font=fn, fill=CREAM, anchor="lm")
    im.convert("RGB").save(out, quality=90)


if __name__ == "__main__":
    a = sys.argv[1:]; tag = "TRUE STORY"
    if "--tag" in a: i = a.index("--tag"); tag = a[i + 1]; a = a[:i] + a[i + 2:]
    make(a[0], a[1], a[2], tag); print(a[2])
