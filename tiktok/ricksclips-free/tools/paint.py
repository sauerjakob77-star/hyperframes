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


if __name__ == "__main__":
    lib = sys.argv[1]; os.makedirs(lib + "/textures", exist_ok=True); os.makedirs(lib + "/bg", exist_ok=True)
    save(cobble(), lib + "/textures/cobble.jpg"); save(plaster(), lib + "/textures/plaster.jpg")
    save(shingles(), lib + "/textures/shingles.jpg"); save(planks(), lib + "/textures/planks.jpg")
    save(backdrop(), lib + "/bg/strasbourg.jpg"); save(bricks(), lib + "/textures/bricks.jpg"); print("ok")
