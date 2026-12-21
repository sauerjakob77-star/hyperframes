"""Split Orbit cover: a frame of the video with a two-line headline (white + gold) above the arena and an
episode pill below it. Safe for TikTok's 3:4 profile grid crop (everything between y 260 and 1680).
Usage: python3 make_cover.py frame.png "LINE ONE" "LINE TWO" "02" out.png
"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
frame, l1, l2, num, out = sys.argv[1:6]
F = "/usr/share/fonts/opentype/inter/"
im = Image.open(frame).convert("RGB").resize((1080, 1920))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 1080, 498), fill=(0, 0, 0))          # clean dark band behind the headline
def fit(text, size, maxw):
    while True:
        f = ImageFont.truetype(F + "Inter-ExtraBold.otf", size)
        if d.textlength(text, font=f) <= maxw or size < 40: return f
        size -= 4
f1, f2 = fit(l1, 112, 960), fit(l2, 112, 960)
glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.text((540, 335), l1, font=f1, fill=(255, 255, 255, 140), anchor="mm"); gd.text((540, 445), l2, font=f2, fill=(255, 201, 74, 200), anchor="mm")
im.paste(glow.filter(ImageFilter.GaussianBlur(14)), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(im)
d.text((540, 335), l1, font=f1, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
d.text((540, 445), l2, font=f2, fill=(255, 201, 74), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
pf = ImageFont.truetype(F + "Inter-Bold.otf", 40); label = "SPLIT ORBIT  #" + num
w = d.textlength(label, font=pf) + 64
d.rounded_rectangle((540 - w / 2, 1530, 540 + w / 2, 1600), radius=35, fill=(255, 201, 74))
d.text((540, 1565), label, font=pf, fill=(10, 10, 12), anchor="mm")
im.save(out)
print("cover", out)
