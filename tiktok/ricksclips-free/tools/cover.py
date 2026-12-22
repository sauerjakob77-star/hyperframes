"""QuickY Shorts cover template (1080x1920), static or animated as an end card.

  python3 cover.py <background.jpg> "LINE ONE|LINE *KEY* TWO" <out.jpg> [--tag "TRUE STORY"]
Words in *stars* are set in amber. Keep it to 2-3 short lines.

endcard.py animates the same layers over the last seconds of a video, so the
last frame IS the cover (pick it as the Short's thumbnail frame).

Palette (matches the profile picture: warm day vs. deep blue night):
  navy #141A3C base gradient · amber #FFB23F key word + tag · coral #FF6A3D rule
  cream #FFF4E2 title + name · plum #271925 shadows (never pure black)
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


def ease(u): u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


class Card:
    """All cover elements as separate layers with their positions."""
    def __init__(self, text, tag="TRUE STORY"):
        self.lines = [l.strip() for l in text.upper().split("|")]
        for size in range(150, 60, -4):
            f = ImageFont.truetype(FONT, size)
            if all(f.getlength(l.replace("*", "")) <= W - 150 for l in self.lines): break
        self.f, lh = f, int(size * 1.06)
        top = int(H * 0.60) - len(self.lines) * lh // 2
        self.words = []                     # (layer, (x, y)) in reading order
        for i, line in enumerate(self.lines):
            x = (W - f.getlength(line.replace("*", ""))) / 2; y = top + i * lh; hot = False
            for tok in line.split(" "):
                hot_tok = tok.startswith("*") or hot; word = tok.replace("*", "")
                if tok.count("*") == 1: hot = not hot
                self.words.append((self._word(word, AMBER if hot_tok else CREAM), (x, y)))
                x += f.getlength(word + " ")
        ft = ImageFont.truetype(FONT_TAG, 40); tw = ft.getlength(tag)
        self.pill = Image.new("RGBA", (int(tw + 60), 72)); d = ImageDraw.Draw(self.pill)
        d.rounded_rectangle([0, 0, tw + 59, 71], 36, fill=AMBER); d.text(((tw + 60) / 2, 36), tag, font=ft, fill=PLUM, anchor="mm")
        self.pill_xy = ((W - self.pill.width) / 2, top - 110)
        self.rule_y = top + len(self.lines) * lh + 34
        self.badge = self._badge()

    def _word(self, word, col):
        pad = 30; f = self.f; w = int(f.getlength(word)) + 2 * pad; h = int(f.size * 1.4) + 2 * pad
        sh = Image.new("RGBA", (w, h)); ImageDraw.Draw(sh).text((pad + 6, pad + 8), word, font=f, fill=PLUM + (200,))
        im = sh.filter(ImageFilter.GaussianBlur(4)); ImageDraw.Draw(im).text((pad, pad), word, font=f, fill=col)
        return im, pad

    def _badge(self):
        r = 62; im = Image.new("RGBA", (520, 2 * r + 20)); d = ImageDraw.Draw(im); cx, cy = r + 10, r + 10
        d.ellipse([cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7], fill=CREAM)
        b = Image.open(BADGE).convert("RGBA").resize((2 * r, 2 * r), Image.LANCZOS)
        m = Image.new("L", (8 * r, 8 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 8 * r, 8 * r], fill=255)
        im.paste(b, (cx - r, cy - r), m.resize((2 * r, 2 * r), Image.LANCZOS))
        d.text((cx + r + 30, cy), "QuickY", font=ImageFont.truetype(FONT, 64), fill=CREAM, anchor="lm")
        return im

    def draw(self, bg, grad=1.0, pill=1.0, words=None, rule=1.0, badge=1.0):
        """bg: RGBA 1080x1920. Each value 0..1 is how far that element has arrived."""
        im = bg.copy()
        if grad > 0:
            g = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(g)
            for y in range(int(H * 0.38), H):
                gd.line([(0, y), (W, y)], fill=NAVY + (int(min(235, (y - H * 0.38) / (H * 0.30) * 235) * ease(grad)),))
            im.alpha_composite(g)

        def put(layer, xy, u, rise=24, pop=False):
            if u <= 0: return
            e = ease(u); a = layer.copy(); a.putalpha(a.getchannel("A").point(lambda v: int(v * min(1, u * 1.6))))
            if pop:
                s = 0.8 + 0.2 * e + 0.08 * (1 - e) * e * 4; a = a.resize((max(1, int(a.width * s)), max(1, int(a.height * s))), Image.LANCZOS)
                xy = (xy[0] + (layer.width - a.width) / 2, xy[1] + (layer.height - a.height) / 2)
            im.alpha_composite(a, (int(xy[0]), int(xy[1] + rise * (1 - e))))
        put(self.pill, self.pill_xy, pill, pop=True)
        for i, ((layer, pad), (x, y)) in enumerate(self.words):
            put(layer, (x - pad, y - pad), 1.0 if words is None else words[i], rise=34)
        if rule > 0:
            d = ImageDraw.Draw(im); half = 70 * ease(rule)
            d.rounded_rectangle([W / 2 - half, self.rule_y, W / 2 + half, self.rule_y + 12], 6, fill=CORAL)
        put(self.badge, (W / 2 - 222, H - 300 - 72), badge)
        return im


def make(bg_path, text, out, tag="TRUE STORY"):
    bg = cover_fill(Image.open(bg_path).convert("RGB")).convert("RGBA")
    Card(text, tag).draw(bg).convert("RGB").save(out, quality=90)


if __name__ == "__main__":
    a = sys.argv[1:]; tag = "TRUE STORY"
    if "--tag" in a: i = a.index("--tag"); tag = a[i + 1]; a = a[:i] + a[i + 2:]
    make(a[0], a[1], a[2], tag); print(a[2])
