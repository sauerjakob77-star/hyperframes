"""Hand-painted-looking comic textures and the far backdrop, painted in code.
All textures tile seamlessly (periodic noise, wrapped Voronoi). Deterministic.
usage: python3 paint.py <library_dir>
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from scipy import ndimage as ndi

INK = np.array([39, 25, 37], float)
rng = np.random.default_rng(1518)


def pnoise(n, scale, seed):
    """Periodic smooth noise in [0,1] (band-limited white noise via FFT)."""
    r = np.random.default_rng(seed).standard_normal((n, n))
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    x = np.real(np.fft.ifft2(np.fft.fft2(r) * np.exp(-f * (n / scale) ** 2 * 4)))
    return (x - x.min()) / (x.max() - x.min())


def save(a, path): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=92)


def voronoi(n, pts):
    """Wrapped Voronoi: nearest id, d1, d2 for every pixel."""
    off = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
    allp = np.concatenate([pts + np.array(o) * n for o in off]); ids = np.tile(np.arange(len(pts)), 9)
    yy, xx = np.mgrid[0:n, 0:n]; q = np.stack([xx.ravel(), yy.ravel()], 1)
    d, i = cKDTree(allp).query(q, k=2)
    return ids[i[:, 0]].reshape(n, n), d[:, 0].reshape(n, n), d[:, 1].reshape(n, n)


def cobble(n=1024):
    g = 12; gy, gx = np.mgrid[0:g, 0:g]
    pts = (np.stack([gx.ravel() + (gy.ravel() % 2) * 0.5, gy.ravel()], 1) + rng.uniform(-0.28, 0.28, (g * g, 2)) + 0.5) * (n / g) % n
    idx, d1, d2 = voronoi(n, pts)
    edge = d2 - d1
    base = np.array([[196, 172, 150], [178, 160, 146], [205, 185, 160], [168, 150, 140], [190, 166, 140]], float)
    col = base[rng.integers(0, len(base), len(pts))][idx]
    col *= (0.9 + 0.2 * pnoise(n, 30, 2))[..., None]
    dome = np.clip(edge / 26, 0, 1) ** 0.6                  # rounded stone
    gy, gx = np.gradient(ndi.gaussian_filter(dome, 3))
    light = np.clip(1 + 3.2 * (-gx - gy), 0.72, 1.3)
    col = col * light[..., None] * (0.75 + 0.25 * dome[..., None])
    mortar = np.clip((7 - edge) / 4, 0, 1)[..., None]
    col = col * (1 - mortar) + (INK * 1.7 + 20) * mortar
    return col


def plaster(n=1024):
    a = np.array([236, 214, 178], float) * (0.88 + 0.16 * pnoise(n, 8, 3))[..., None]
    a *= (0.95 + 0.08 * pnoise(n, 60, 4))[..., None]
    stain = np.clip((pnoise(n, 5, 5) - 0.62) * 4, 0, 1)[..., None]
    a = a * (1 - 0.18 * stain) + np.array([205, 170, 140]) * 0.18 * stain
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(6):                                    # little painted cracks and chips
        x, y = rng.uniform(80, n - 80, 2); pts = [(x, y)]
        for _ in range(4): x += rng.uniform(-28, 28); y += rng.uniform(8, 30); pts.append((x, y))
        d.line(pts, fill=(120, 90, 90), width=3)
    for _ in range(4):
        x, y = rng.uniform(40, n - 40, 2); w = rng.uniform(30, 50)
        d.rounded_rectangle([x, y, x + w, y + w * 0.55], 8, fill=(190, 150, 120), outline=(110, 80, 85), width=3)
    return np.asarray(im, float)


def shingles(n=1024, rows=10, cols=10):
    a = np.zeros((n, n, 3)); h = n / rows; w = n / cols
    im = Image.new("RGB", (n, n), (120, 50, 40)); d = ImageDraw.Draw(im)
    for r in range(rows + 1):
        for c in range(-1, cols + 1):
            x = c * w + (w / 2 if r % 2 else 0); y = r * h - h * 0.15
            tone = rng.uniform(0.85, 1.1); base = (int(184 * tone), int(84 * tone), int(58 * tone))
            for yy in (y, y - n):                         # wrap vertically
                d.rounded_rectangle([x + 3, yy, x + w - 3, yy + h * 1.15], radius=int(w * 0.45), fill=base, outline=(70, 32, 40), width=6)
                d.line([(x + 14, yy + h * 0.9), (x + w * 0.5, yy + h * 0.98)], fill=(int(220 * tone), int(130 * tone), int(96 * tone)), width=5)
    a = np.asarray(im, float) * (0.93 + 0.1 * pnoise(n, 40, 6))[..., None]
    return a


def planks(n=1024, k=6):
    im = Image.new("RGB", (n, n)); d = ImageDraw.Draw(im); w = n / k
    for i in range(k):
        t = rng.uniform(0.86, 1.1); d.rectangle([i * w, 0, (i + 1) * w, n], fill=(int(160 * t), int(108 * t), int(66 * t)))
    a = np.asarray(im, float)
    grain = pnoise(n, 90, 7); grain = np.repeat(grain[:, :1], n, 1) * 0 + grain
    yy, xx = np.mgrid[0:n, 0:n]
    g = np.sin((xx + 30 * pnoise(n, 6, 8)) * 0.35) * 0.5 + 0.5
    a *= (0.88 + 0.12 * g)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for i in range(k + 1): d.line([(i * w, 0), (i * w, n)], fill=(64, 34, 36), width=7)
    for i in range(k):
        for y0 in rng.uniform(0, n, 2):
            x0 = i * w + rng.uniform(25, w - 25); d.ellipse([x0 - 9, y0 - 14, x0 + 9, y0 + 14], outline=(90, 52, 40), width=4)
        for y0 in (n * 0.18 + i * 37 % 200, n * 0.68 + i * 53 % 200):
            d.ellipse([i * w + 14, y0, i * w + 24, y0 + 10], fill=(64, 34, 36))
    return np.asarray(im, float)


def backdrop(W=2520, H=1080):
    yy = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([110, 150, 220]) * (1 - yy) + np.array([246, 206, 160]) * yy
    a = np.repeat(sky, W, 1).astype(float)
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(9):                                     # soft painted clouds
        cx, cy = rng.uniform(0, W), rng.uniform(80, 420); s = rng.uniform(80, 170)
        for _ in range(6):
            ox, oy = rng.uniform(-1.6, 1.6) * s, rng.uniform(-0.3, 0.3) * s; r = s * rng.uniform(0.45, 0.8)
            d.ellipse([cx + ox - r * 1.4, cy + oy - r, cx + ox + r * 1.4, cy + oy + r * 0.7], fill=(255, 246, 236, 150))
    hz = int(H * 0.8)
    xs = np.arange(0, W + 40, 40)                          # far hills (periodic)
    hills = hz - 90 - 60 * np.sin(xs / W * 2 * np.pi * 3) - 40 * np.sin(xs / W * 2 * np.pi * 7 + 1)
    d.polygon([(0, H)] + list(zip(xs, hills)) + [(W, H)], fill=(146, 160, 178, 255))
    town = Image.new("RGBA", (W, H), (0, 0, 0, 0)); t = ImageDraw.Draw(town)
    x = 0
    while x < W:                                            # hazy rooftops of a town
        w = rng.uniform(50, 120); h = rng.uniform(40, 110); col = (176, 150, 150, 255) if rng.random() < .5 else (186, 160, 146, 255)
        t.rectangle([x, hz - h, x + w, H], fill=col); t.polygon([(x - 6, hz - h), (x + w / 2, hz - h - w * 0.55), (x + w + 6, hz - h)], fill=(170, 112, 104, 255))
        x += w - 4
    for cx in (W * 0.3, W * 0.3 + W / 4 * 2):               # a cathedral spire silhouette, twice around the wrap
        t.rectangle([cx - 46, hz - 330, cx + 46, H], fill=(160, 136, 150, 255))
        t.polygon([(cx - 46, hz - 330), (cx, hz - 520), (cx + 46, hz - 330)], fill=(150, 126, 142, 255))
    town = town.filter(ImageFilter.GaussianBlur(1.5))
    im.alpha_composite(town) if im.mode == "RGBA" else None
    im = im.convert("RGBA"); im.alpha_composite(town)
    haze = Image.new("RGBA", (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(haze)
    for i in range(60): hd.rectangle([0, hz - 260 + i * 6, W, H], fill=(240, 214, 190, 5))
    im.alpha_composite(haze)
    d = ImageDraw.Draw(im); d.rectangle([0, hz, W, H], fill=(170, 150, 128, 255))
    return np.asarray(im.convert("RGB"), float)


def bricks(n=1024, rows=16, cols=6):
    im = Image.new("RGB", (n, n), (96, 62, 66)); d = ImageDraw.Draw(im); h = n / rows; w = n / cols
    r2 = np.random.default_rng(1814)
    for r in range(rows):
        for c in range(-1, cols + 1):
            x = c * w + (w / 2 if r % 2 else 0); t = r2.uniform(0.82, 1.12)
            d.rounded_rectangle([x + 5, r * h + 5, x + w - 5, (r + 1) * h - 5], 6, fill=(int(170 * t), int(86 * t), int(64 * t)))
    return np.asarray(im, float) * (0.9 + 0.14 * pnoise(n, 30, 9))[..., None]


def hanoi(W=2520, H=1080):
    """Warm tropical sky, green tree canopy, low tiled roofs and twin cathedral towers (Hanoi, 1902)."""
    r = np.random.default_rng(1902)
    yy = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([96, 150, 214]) * (1 - yy) + np.array([250, 214, 160]) * yy
    im = Image.fromarray(np.repeat(sky, W, 1).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(9):
        cx, cy = r.uniform(0, W), r.uniform(80, 400); s = r.uniform(80, 170)
        for _ in range(6):
            ox, oy = r.uniform(-1.6, 1.6) * s, r.uniform(-0.3, 0.3) * s; rr = s * r.uniform(0.45, 0.8)
            d.ellipse([cx + ox - rr * 1.4, cy + oy - rr, cx + ox + rr * 1.4, cy + oy + rr * 0.7], fill=(255, 246, 236, 150))
    hz = int(H * 0.8); t = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(t)
    for cx in (W * 0.22, W * 0.22 + W / 2):                 # twin towers of the cathedral (wraps twice)
        for dx in (-70, 70):
            td.rectangle([cx + dx - 42, hz - 330, cx + dx + 42, H], fill=(150, 132, 140, 255))
            td.polygon([(cx + dx - 48, hz - 330), (cx + dx, hz - 372), (cx + dx + 48, hz - 330)], fill=(140, 120, 132, 255))
        td.rectangle([cx - 70, hz - 230, cx + 70, H], fill=(156, 138, 146, 255))
    x = 0
    while x < W:                                            # canopy of tropical trees
        rr = r.uniform(40, 90); td.ellipse([x - rr, hz - 120 - rr * 0.8, x + rr, hz - 120 + rr * 0.8], fill=(98, 138, 104, 255)); x += rr * 1.1
    for k in range(14):                                     # palm silhouettes
        cx = (k + 0.3 + r.uniform(-0.2, 0.2)) * W / 14; top = hz - r.uniform(200, 280)
        td.line([(cx, hz), (cx + 10, top)], fill=(96, 106, 96, 255), width=8)
        for a in range(7):
            ang = a / 7 * np.pi * 2; td.line([(cx + 10, top), (cx + 10 + 60 * np.cos(ang), top + 26 + 22 * np.sin(ang))], fill=(84, 118, 88, 255), width=10)
    x = 0
    while x < W:                                            # low houses with orange tile roofs
        w = r.uniform(60, 130); h = r.uniform(40, 90); col = (226, 196, 140, 255) if r.random() < .5 else (214, 180, 132, 255)
        td.rectangle([x, hz - h, x + w, H], fill=col); td.polygon([(x - 6, hz - h), (x + w / 2, hz - h - w * 0.35), (x + w + 6, hz - h)], fill=(196, 110, 76, 255))
        x += w - 4
    im.alpha_composite(t.filter(ImageFilter.GaussianBlur(1.5)))
    haze = Image.new("RGBA", (W, H)); hd = ImageDraw.Draw(haze)
    for i in range(60): hd.rectangle([0, hz - 300 + i * 6, W, H], fill=(246, 222, 190, 5))
    im.alpha_composite(haze); ImageDraw.Draw(im).rectangle([0, hz, W, H], fill=(176, 154, 124, 255))
    return np.asarray(im.convert("RGB"), float)


def ochre(n=1024):
    """Colonial yellow plaster."""
    a = plaster(n); return a * np.array([1.0, 0.9, 0.62]) + np.array([12, 8, 0])


def grass(n=1024):
    """Painted meadow: soft green patches plus short blade strokes. Tiles."""
    a = np.array([118, 164, 86], float) * (0.85 + 0.25 * pnoise(n, 10, 21))[..., None]
    a *= (0.93 + 0.12 * pnoise(n, 50, 22))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(1876)
    for _ in range(2600):
        x, y = r.uniform(0, n, 2); h = r.uniform(8, 18); c = (84, 132, 66) if r.random() < 0.6 else (150, 190, 104)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.line([(x + ox, y + oy), (x + ox + r.uniform(-4, 4), y + oy - h)], fill=c, width=3)
    return np.asarray(im, float)


def kentucky(W=2520, H=1080):
    """Blue sky, rolling green hills, scattered trees (Bath County, 1876)."""
    r = np.random.default_rng(76)
    yy = np.linspace(0, 1, H)[:, None, None]
    sky = np.array([92, 150, 224]) * (1 - yy) + np.array([232, 226, 196]) * yy
    im = Image.fromarray(np.repeat(sky, W, 1).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(8):
        cx, cy = r.uniform(0, W), r.uniform(80, 380); s = r.uniform(70, 150)
        for _ in range(6):
            ox, oy = r.uniform(-1.6, 1.6) * s, r.uniform(-0.3, 0.3) * s; rr = s * r.uniform(0.45, 0.8)
            d.ellipse([cx + ox - rr * 1.4, cy + oy - rr, cx + ox + rr * 1.4, cy + oy + rr * 0.7], fill=(255, 250, 240, 160))
    hz = int(H * 0.8); xs = np.arange(0, W + 20, 20)
    for k, (col, base, amp) in enumerate((((150, 178, 160), 170, 60), ((120, 162, 112), 110, 45), ((104, 150, 92), 50, 30))):
        y = hz - base - amp * np.sin(xs / W * 2 * np.pi * (2 + k) + k) - amp * 0.5 * np.sin(xs / W * 2 * np.pi * (5 + k))
        t = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(t); td.polygon([(0, H)] + list(zip(xs, y)) + [(W, H)], fill=col + (255,))
        for _ in range(26 + 12 * k):
            x = r.uniform(0, W); yi = np.interp(x, xs, y) + r.uniform(4, 30); rr = r.uniform(10, 22) * (1 + 0.5 * k)
            td.ellipse([x - rr, yi - rr * 1.4, x + rr, yi + rr * 0.4], fill=(70 + 10 * k, 116 + 10 * k, 70, 255))
        im.alpha_composite(t.filter(ImageFilter.GaussianBlur(1.6 - 0.4 * k)))
    ImageDraw.Draw(im).rectangle([0, hz, W, H], fill=(108, 150, 84, 255))
    return np.asarray(im.convert("RGB"), float)


def wheat(n=1024):
    """Golden wheat stubble: warm patches plus short pale strokes. Tiles."""
    a = np.array([214, 178, 92], float) * (0.85 + 0.25 * pnoise(n, 10, 31))[..., None]
    a *= (0.93 + 0.12 * pnoise(n, 50, 32))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(1932)
    for _ in range(2600):
        x, y = r.uniform(0, n, 2); h = r.uniform(8, 20); c = (176, 134, 60) if r.random() < 0.55 else (240, 214, 140)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.line([(x + ox, y + oy), (x + ox + r.uniform(-4, 4), y + oy - h)], fill=c, width=3)
    return np.asarray(im, float)


def water(n=1024):
    """Calm painted sea: blue with soft light ripples. Tiles."""
    a = np.array([62, 118, 176], float) * (0.88 + 0.2 * pnoise(n, 8, 41))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(1859)
    for _ in range(500):
        x, y = r.uniform(0, n, 2); w = r.uniform(20, 60)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.arc([x + ox - w, y + oy - 8, x + ox + w, y + oy + 8], 200, 340, fill=(150, 196, 232), width=3)
    return np.asarray(im, float)


def _sky(W, H, top, bot, seed, clouds=8):
    r = np.random.default_rng(seed); yy = np.linspace(0, 1, H)[:, None, None]
    sky = np.array(top) * (1 - yy) + np.array(bot) * yy
    im = Image.fromarray(np.repeat(sky, W, 1).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for _ in range(clouds):
        cx, cy = r.uniform(0, W), r.uniform(80, 380); s = r.uniform(70, 150)
        for _ in range(6):
            ox, oy = r.uniform(-1.6, 1.6) * s, r.uniform(-0.3, 0.3) * s; rr = s * r.uniform(0.45, 0.8)
            d.ellipse([cx + ox - rr * 1.4, cy + oy - rr, cx + ox + rr * 1.4, cy + oy + rr * 0.7], fill=(255, 250, 240, 160))
    return im, r


def _ridge(im, xs, y, col, H, blur):
    t = Image.new("RGBA", im.size); ImageDraw.Draw(t).polygon([(0, H)] + list(zip(xs, y)) + [(im.size[0], H)], fill=col + (255,))
    im.alpha_composite(t.filter(ImageFilter.GaussianBlur(blur)))


def outback(W=2520, H=1080):
    """Pale hot sky, flat red-ochre plains, a few gum trees (Western Australia, 1932)."""
    im, r = _sky(W, H, [110, 160, 220], [246, 222, 184], 32, 5)
    hz = int(H * 0.8); xs = np.arange(0, W + 20, 20)
    for k, (col, base, amp) in enumerate((((196, 150, 120), 90, 22), ((206, 128, 84), 40, 12))):
        _ridge(im, xs, hz - base - amp * np.sin(xs / W * 2 * np.pi * (2 + k) + k), col, H, 1.4 - 0.4 * k)
    d = ImageDraw.Draw(im)
    for _ in range(18):
        x = r.uniform(0, W); y = hz - r.uniform(0, 30); s = r.uniform(0.6, 1.2)
        d.line([(x, y), (x + 4, y - 70 * s)], fill=(150, 130, 120, 255), width=int(6 * s) + 1)
        for _ in range(5):
            ox, oy = r.uniform(-34, 34) * s, r.uniform(-110, -60) * s
            d.ellipse([x + ox - 26 * s, y + oy - 16 * s, x + ox + 26 * s, y + oy + 16 * s], fill=(122, 140, 96, 255))
    d.rectangle([0, hz, W, H], fill=(214, 176, 96, 255))
    return np.asarray(im.convert("RGB"), float)


def sanjuan(W=2520, H=1080):
    """Blue sky, a strait of sea, dark fir-covered islands and a far snowy peak (San Juan Island, 1859)."""
    im, r = _sky(W, H, [92, 150, 224], [226, 230, 222], 59, 7)
    hz = int(H * 0.8); xs = np.arange(0, W + 20, 20)
    peak = hz - 140 - 260 * np.exp(-((xs - W * 0.7) / 260.0) ** 2)
    _ridge(im, xs, peak, (186, 196, 214), H, 2)
    d = ImageDraw.Draw(im); d.polygon([(W * 0.7 - 120, hz - 330), (W * 0.7, hz - 400), (W * 0.7 + 130, hz - 320), (W * 0.7, hz - 350)], fill=(246, 248, 252, 255))
    d.rectangle([0, hz - 120, W, H], fill=(70, 124, 178, 255))
    for k, (col, base, amp) in enumerate((((76, 110, 98), 120, 40), ((54, 92, 72), 50, 26))):
        y = hz - base - amp * np.abs(np.sin(xs / W * 2 * np.pi * (1.5 + k) + k)) * 2 + 40
        y = np.where(np.sin(xs / W * 2 * np.pi * (1.2 + k) + 2 * k) > -0.2, y, hz - 60 + 40 * k + 60)
        _ridge(im, xs, np.minimum(y, hz + 10), col, H, 1.2)
    ImageDraw.Draw(im).rectangle([0, hz, W, H], fill=(108, 150, 84, 255))
    return np.asarray(im.convert("RGB"), float)


def colorado(W=2520, H=1080):
    """Blue sky, red sandstone mesas behind green farmland (Fruita, Colorado, 1945)."""
    im, r = _sky(W, H, [92, 150, 224], [236, 220, 196], 45, 6)
    hz = int(H * 0.8); xs = np.arange(0, W + 20, 20)
    mesa = hz - 120 - 170 * (np.clip(np.sin(xs / W * 2 * np.pi * 1.6 + 0.6) * 3, -1, 1) + 1) / 2
    _ridge(im, xs, mesa, (192, 104, 76), H, 1.0)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon([(0, H)] + list(zip(xs, mesa)) + [(W, H)], fill=255)
    st = Image.new("RGBA", im.size); sd = ImageDraw.Draw(st)
    for k in range(6): sd.line([(0, hz - 140 - k * 26), (W, hz - 140 - k * 26)], fill=(160, 82, 62, 255), width=5)
    st.putalpha(Image.fromarray(np.minimum(np.asarray(m), np.asarray(st.getchannel("A"))))); im.alpha_composite(st)
    _ridge(im, xs, hz - 40 - 18 * np.sin(xs / W * 2 * np.pi * 3), (112, 156, 92), H, 1.2)
    ImageDraw.Draw(im).rectangle([0, hz, W, H], fill=(108, 150, 84, 255))
    return np.asarray(im.convert("RGB"), float)


def sand(n=1024):
    """Pale beach sand: soft warm patches, fine grain, a few shell flecks. Tiles."""
    a = np.array([226, 204, 160], float) * (0.9 + 0.16 * pnoise(n, 10, 51))[..., None]
    a *= (0.95 + 0.08 * pnoise(n, 60, 52))[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = np.random.default_rng(1970)
    for _ in range(5000):
        x, y = r.uniform(0, n, 2); c = (196, 172, 128) if r.random() < 0.7 else (246, 236, 214)
        d.point([(x, y)], fill=c)
    for _ in range(400):
        x, y = r.uniform(0, n, 2); w = r.uniform(18, 50)
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.arc([x + ox - w, y + oy - 6, x + ox + w, y + oy + 6], 200, 340, fill=(206, 182, 138), width=2)
    return np.asarray(im, float)


def oregon(W=2520, H=1080):
    """Grey-blue Pacific sky, the sea, a dark headland and grassy dunes (Florence, Oregon, 1970)."""
    im, r = _sky(W, H, [104, 150, 206], [226, 226, 216], 70, 7)
    hz = int(H * 0.8); xs = np.arange(0, W + 20, 20)
    d = ImageDraw.Draw(im); d.rectangle([0, hz - 150, W, H], fill=(70, 120, 168, 255))
    for k in range(5): d.line([(0, hz - 140 + k * 26), (W, hz - 140 + k * 26)], fill=(110, 156, 196, 255), width=3)
    head = hz - 150 - 220 * np.exp(-((xs - W * 0.18) / 220.0) ** 2) - 120 * np.exp(-((xs - W * 0.78) / 160.0) ** 2)
    head = np.where(head < hz - 152, head, hz + 50)
    _ridge(im, xs, head, (62, 92, 84), H, 1.4)
    dune = hz - 40 - 30 * np.abs(np.sin(xs / W * 2 * np.pi * 3.3))
    _ridge(im, xs, dune, (206, 188, 146), H, 1.0)
    d = ImageDraw.Draw(im)
    for _ in range(160):
        x = r.uniform(0, W); y = np.interp(x, xs, dune) + r.uniform(2, 12)
        d.line([(x, y), (x + r.uniform(-8, 8), y - r.uniform(14, 30))], fill=(120, 142, 86, 255), width=3)
    d.rectangle([0, hz, W, H], fill=(214, 194, 150, 255))
    return np.asarray(im.convert("RGB"), float)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "oregon":
    lib = sys.argv[1]; save(oregon(), lib + "/bg/oregon.jpg"); save(sand(), lib + "/textures/sand.jpg"); print("ok"); sys.exit()


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "three":
    lib = sys.argv[1]; save(outback(), lib + "/bg/outback.jpg"); save(wheat(), lib + "/textures/wheat.jpg")
    save(sanjuan(), lib + "/bg/sanjuan.jpg"); save(water(), lib + "/textures/water.jpg"); save(colorado(), lib + "/bg/colorado.jpg"); print("ok"); sys.exit()


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "kentucky":
    lib = sys.argv[1]; save(kentucky(), lib + "/bg/kentucky.jpg"); save(grass(), lib + "/textures/grass.jpg"); print("ok"); sys.exit()

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "hanoi":
    lib = sys.argv[1]; save(hanoi(), lib + "/bg/hanoi.jpg"); save(ochre(), lib + "/textures/ochre.jpg"); print("ok"); sys.exit()

if __name__ == "__main__":
    lib = sys.argv[1]; os.makedirs(lib + "/textures", exist_ok=True); os.makedirs(lib + "/bg", exist_ok=True)
    save(cobble(), lib + "/textures/cobble.jpg"); save(plaster(), lib + "/textures/plaster.jpg")
    save(shingles(), lib + "/textures/shingles.jpg"); save(planks(), lib + "/textures/planks.jpg")
    save(backdrop(), lib + "/bg/strasbourg.jpg"); save(bricks(), lib + "/textures/bricks.jpg"); print("ok")
