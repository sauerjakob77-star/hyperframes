# usage: python3 scripts/sheet.py <dir> <out.jpg> [columns] [cell width]  -> contact sheet of all stills in a folder
import glob, os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1:3]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 6
w = int(sys.argv[4]) if len(sys.argv) > 4 else 300
fs = sorted(glob.glob(os.path.join(d, "*.jpg")))
h = w * 16 // 9
sheet = Image.new("RGB", (cols * w, -(-len(fs) // cols) * h))
for i, f in enumerate(fs):
    im = Image.open(f).resize((w, h))
    ImageDraw.Draw(im).text((6, 4), os.path.basename(f)[:-4], fill="white", stroke_width=2, stroke_fill="black", font_size=18)
    sheet.paste(im, (i % cols * w, i // cols * h))
sheet.save(out, quality=88)
