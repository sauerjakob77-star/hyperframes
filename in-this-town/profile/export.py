"""Export 1080px JPGs plus a sheet showing the round TikTok crop at large and feed size."""
import os
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); N = [('A_shocked_purple', '000.80'), ('B_happy_town', '002.00'), ('C_smirk_orange', '003.40')]
sheet = Image.new('RGB', (1295, 600), '#121212')
for i, (n, t) in enumerate(N):
    im = Image.open(f'{D}/build/preview/t{t}.jpg').convert('RGB').resize((1080, 1080), Image.LANCZOS); im.save(f'{D}/{n}.jpg', quality=93)
    for size, y in ((400, 20), (96, 460)):
        m = Image.new('L', (size * 4,) * 2, 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
        sheet.paste(im.resize((size, size), Image.LANCZOS), (20 + i * 425 + (400 - size) // 2, y), m.resize((size, size), Image.LANCZOS))
sheet.save(f'{D}/build/circles.jpg', quality=93)
