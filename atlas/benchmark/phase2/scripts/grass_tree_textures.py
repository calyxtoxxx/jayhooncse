"""Generate original tileable bark + leaf PBR textures for the Grass Lands trees.

Run with host Python (Pillow + NumPy):
  python grass_tree_textures.py
Outputs 512px basecolor / roughness / normal PNGs into
atlas/benchmark/textures/phase2_grass_trees/.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "textures" / "phase2_grass_trees"
OUT.mkdir(parents=True, exist_ok=True)
N = 512
rng = np.random.default_rng(20261222)


def fft_noise(size, fx, fy, octaves=4, persistence=0.55, seed=0):
    """Tileable band-limited noise in [0,1]."""
    r = np.random.default_rng(seed)
    out = np.zeros((size, size), np.float32)
    amp = 1.0
    norm = 0.0
    kx = np.fft.fftfreq(size)[None, :]
    ky = np.fft.fftfreq(size)[:, None]
    for o in range(octaves):
        white = r.normal(size=(size, size)).astype(np.float32)
        f = np.exp(-(((kx * size / (fx * (2 ** o))) ** 2) + ((ky * size / (fy * (2 ** o))) ** 2)) * 2.2)
        layer = np.real(np.fft.ifft2(np.fft.fft2(white) * f))
        layer = (layer - layer.mean()) / (layer.std() + 1e-6)
        out += layer * amp
        norm += amp
        amp *= persistence
    out /= norm
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    return out


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(c0, c1, t):
    c0 = np.array(c0, np.float32)[None, None, :]
    c1 = np.array(c1, np.float32)[None, None, :]
    return c0 * (1 - t[..., None]) + c1 * t[..., None]


def save_set(stem, rgb, height, rough, normal_strength=6.0, normal_blur=True):
    rgb = np.clip(rgb, 0, 1)
    # subtle grain
    g = rng.normal(0, 0.018, rgb.shape[:2]).astype(np.float32)
    rgb = np.clip(rgb + g[..., None], 0, 1)
    Image.fromarray((rgb * 255).astype(np.uint8), "RGB").save(OUT / f"{stem}_basecolor.png", optimize=True)
    Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8), "L").save(OUT / f"{stem}_roughness.png", optimize=True)
    h = height.astype(np.float32)
    if normal_blur:
        im = Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.6))
        h = np.asarray(im, np.float32) / 255.0
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * normal_strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * normal_strength
    nx, ny, nz = -dx, dy, np.ones_like(dx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrm = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
    Image.fromarray((nrm * 255).astype(np.uint8), "RGB").save(OUT / f"{stem}_normal.png", optimize=True)
    print("wrote", stem, rgb.shape)


def bark_furrowed(stem, dark, mid, light, depth=0.7, scale=1.0, seed=1):
    # vertical fibres: stretched along y (v axis)
    n1 = fft_noise(N, 22 * scale, 3.2 * scale, octaves=4, seed=seed)
    n2 = fft_noise(N, 10 * scale, 2.0 * scale, octaves=4, seed=seed + 7)
    n3 = fft_noise(N, 48, 48, octaves=2, seed=seed + 19)
    # diagonal shearing for less mechanical fissures
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    shear = np.sin(2 * math.pi * (yy * 3 + xx * 1)) * 0.11
    furrow = np.zeros((N, N), np.float32)
    for ox, oy, w in ((0.0, 0.0, 0.55), (0.31, 0.22, 0.3), (0.63, 0.51, 0.25)):
        ix = ((xx + shear * 0.5 + ox) % 1.0 * N).astype(int) % N
        iy = ((yy + oy) % 1.0 * N).astype(int) % N
        furrow = np.maximum(furrow, n1[iy, ix] * w + n2[iy, ix] * (1 - w) * 0.7)
    ridge = 1.0 - np.abs(furrow * 2 - 1)
    ridge = ridge ** 2.0
    h = np.clip(ridge * depth + n2 * 0.28 + (n3 - 0.5) * 0.16, 0, 1)
    col = mix(dark, mid, smoothstep(0.15, 0.62, h))
    col = col * (1 - smoothstep(0.6, 0.95, ridge)[..., None] * 0.7) + np.array(light, np.float32)[None, None, :] * smoothstep(0.6, 0.95, ridge)[..., None] * 0.7
    # mossy tint in some recesses
    moss = fft_noise(N, 6, 6, octaves=2, seed=seed + 33)
    mm = smoothstep(0.62, 0.85, moss) * (1 - h) * 0.45
    col = col * (1 - mm[..., None]) + np.array([0.20, 0.27, 0.10], np.float32)[None, None, :] * mm[..., None]
    rough = 0.80 + (1 - h) * 0.14 - ridge * 0.05
    save_set(stem, col, h, rough, normal_strength=5.5 * scale)


def main():
    # ---------------- OAK: deep grey-brown furrows ----------------
    bark_furrowed("bark_oak", (0.085, 0.058, 0.036), (0.30, 0.23, 0.15), (0.47, 0.38, 0.25), depth=0.86, scale=1.05, seed=11)

    # ---------------- WILLOW: twisted grey-brown ropes ----------------
    n1 = fft_noise(N, 30, 2.2, octaves=4, seed=41)
    n2 = fft_noise(N, 12, 5.5, octaves=4, seed=42)
    n3 = fft_noise(N, 64, 64, octaves=2, seed=43)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
    warp = fft_noise(N, 5, 3, octaves=2, seed=44) * 0.12
    ix = ((xx + warp + 0.05 * np.sin(2 * math.pi * yy * 2)) % 1.0 * N).astype(int) % N
    iy = (yy * N).astype(int) % N
    ropes = np.abs(n1[iy, ix] * 2 - 1)
    ridges = np.clip(1 - ropes * 2.6, 0, 1) ** 1.4
    h = np.clip(ridges * 0.72 + n2 * 0.3 + n3 * 0.12, 0, 1)
    col = mix((0.095, 0.078, 0.060), (0.38, 0.32, 0.23), smoothstep(0.15, 0.7, h))
    col = col * (1 - ridges[..., None] * 0.35) + np.array([0.50, 0.44, 0.33], np.float32)[None, None, :] * ridges[..., None] * 0.35
    save_set("bark_willow", col, h, 0.84 + (1 - h) * 0.10, normal_strength=5.2)

    # ---------------- BIRCH: pale papery bark with lenticels ----------------
    paper = fft_noise(N, 5, 9, octaves=4, seed=71)
    fine = fft_noise(N, 60, 8, octaves=2, seed=72)
    base = mix((0.80, 0.78, 0.70), (0.93, 0.91, 0.84), paper)
    base = base * (0.94 + fine[..., None] * 0.10)
    # horizontal dark lenticels
    lent = np.zeros((N, N), np.float32)
    for _ in range(190):
        cx, cy = rng.integers(0, N), rng.integers(0, N)
        ln = rng.integers(5, 38)
        th = rng.integers(1, 4)
        for k in range(ln):
            x = (cx + k) % N
            y = (cy + int(round(math.sin(k * 0.33 + _) * 1.2))) % N
            lent[y:y + th, x] = 1.0
    lent_im = Image.fromarray((lent * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(0.7))
    lent = np.asarray(lent_im, np.float32) / 255.0
    lent = np.clip(lent * 1.8, 0, 1)
    # big dark peeling scars / branch eyebrows
    scars = np.zeros((N, N), np.float32)
    im = Image.new("L", (N, N), 0)
    dr = ImageDraw.Draw(im)
    for _ in range(11):
        cx, cy = int(rng.integers(0, N)), int(rng.integers(0, N))
        w = int(rng.integers(14, 46))
        hh = int(rng.integers(4, 11))
        pts = [(cx - w // 2, cy), (cx - w // 4, cy - hh), (cx + w // 4, cy - hh), (cx + w // 2, cy), (cx + w // 5, cy + hh), (cx - w // 5, cy + hh)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dr.polygon([(x + ox, y + oy) for x, y in pts], fill=255)
    scars = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255.0
    col = base * (1 - lent[..., None] * 0.72) + np.array([0.14, 0.11, 0.085], np.float32)[None, None, :] * lent[..., None] * 0.72
    col = col * (1 - scars[..., None] * 0.88) + np.array([0.075, 0.058, 0.046], np.float32)[None, None, :] * scars[..., None] * 0.88
    h = np.clip(0.55 + paper * 0.14 + fine * 0.08 - lent * 0.16 - scars * 0.35, 0, 1)
    rough = 0.72 + paper * 0.12 + scars * 0.1
    save_set("bark_birch", col, h, rough, normal_strength=2.6)

    # ---------------- PINE: reddish layered plates ----------------
    n1 = fft_noise(N, 13, 6, octaves=4, seed=91)
    n2 = fft_noise(N, 34, 24, octaves=3, seed=92)
    n3 = fft_noise(N, 70, 70, octaves=1, seed=93)
    plates = np.abs(n1 * 2 - 1)
    plate_face = np.clip(1 - plates * 2.5, 0, 1)
    cracks = 1 - smoothstep(0.0, 0.22, plates)
    h = np.clip(plate_face * 0.62 + n2 * 0.26 + (1 - cracks) * 0.20, 0, 1)
    col = mix((0.085, 0.047, 0.030), (0.44, 0.24, 0.125), smoothstep(0.15, 0.75, h))
    col = col * (1 - cracks[..., None] * 0.45) + np.array([0.24, 0.11, 0.055], np.float32)[None, None, :] * cracks[..., None] * 0.45
    warm = smoothstep(0.55, 0.9, plate_face) * smoothstep(0.5, 0.8, n2)
    col = col * (1 - warm[..., None] * 0.35) + np.array([0.56, 0.33, 0.17], np.float32)[None, None, :] * warm[..., None] * 0.35
    save_set("bark_pine", col, h, 0.78 + (1 - h) * 0.14, normal_strength=6.4)

    # ---------------- LEAF TEXTURES ----------------
    def leaf_texture(stem, dark, mid, light, vein_col, veins=9, seed=0, narrow=False, spots=False, rough=0.62):
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / (N - 1)
        # u across leaf, v base->tip; tileable isn't needed for one leaf but noise is periodic
        n1 = fft_noise(N, 9, 9, octaves=4, seed=seed)
        n2 = fft_noise(N, 40, 40, octaves=2, seed=seed + 3)
        cell = fft_noise(N, 70, 70, octaves=1, seed=seed + 5)
        h = 0.5 + (n1 - 0.5) * 0.28 + (n2 - 0.5) * 0.10
        # midrib near x=0.5 with slight wobble
        wob = (n1 - 0.5) * 0.05
        dx = xx - 0.5 - wob * np.sin(yy * math.pi)
        midrib = np.exp(-(dx * dx) / (2 * 0.011 ** 2)) * (0.7 + 0.3 * (1 - yy))
        h += midrib * 0.42
        # lateral veins rising toward the tip
        vphase = (yy * veins + np.abs(dx) * (2.6 if narrow else 1.7)) % 1.0
        lat = np.exp(-((vphase - 0.5) ** 2) / (2 * (0.045 if narrow else 0.055) ** 2))
        lat = lat * smoothstep(0.02, 0.3, np.abs(dx) * 2) * smoothstep(0.98, 0.75, yy) * 0.55
        h += lat * 0.20
        # colour: mottled gradient
        col = mix(dark, mid, smoothstep(0.18, 0.68, n1 * 0.65 + yy * 0.35))
        col = col * (1 - smoothstep(0.55, 0.95, n2)[..., None] * 0.7) + np.array(light, np.float32)[None, None, :] * smoothstep(0.55, 0.95, n2)[..., None] * 0.7
        # lighter toward tip and midrib
        tip = smoothstep(0.55, 1.0, yy + (n1 - 0.5) * 0.4) * 0.22
        col = col * (1 - tip[..., None]) + np.array(light, np.float32)[None, None, :] * tip[..., None]
        veins_t = np.clip(midrib * 0.8 + lat * 1.1, 0, 1) * 0.55
        col = col * (1 - veins_t[..., None]) + np.array(vein_col, np.float32)[None, None, :] * veins_t[..., None]
        h = np.clip(h + (cell - 0.5) * 0.16, 0, 1)
        if spots:
            sp = smoothstep(0.72, 0.8, fft_noise(N, 20, 20, octaves=1, seed=seed + 11)) * smoothstep(0.4, 0.7, n2)
            col = col * (1 - sp[..., None] * 0.55) + np.array([0.52, 0.40, 0.12], np.float32)[None, None, :] * sp[..., None] * 0.55
        save_set(stem, col, h, np.full((N, N), rough, np.float32) + (1 - h) * 0.12, normal_strength=3.0, normal_blur=False)

    leaf_texture("leaf_oak", (0.075, 0.17, 0.045), (0.16, 0.34, 0.075), (0.36, 0.52, 0.14), (0.55, 0.62, 0.28), veins=8, seed=111, spots=True, rough=0.66)
    leaf_texture("leaf_birch", (0.20, 0.33, 0.06), (0.42, 0.55, 0.11), (0.68, 0.72, 0.22), (0.78, 0.80, 0.40), veins=10, seed=131, narrow=True, spots=True, rough=0.58)
    leaf_texture("leaf_pine", (0.045, 0.14, 0.065), (0.12, 0.29, 0.115), (0.27, 0.45, 0.18), (0.46, 0.57, 0.30), veins=22, seed=151, narrow=True, rough=0.52)
    leaf_texture("leaf_willow", (0.15, 0.27, 0.06), (0.30, 0.44, 0.11), (0.56, 0.66, 0.24), (0.72, 0.78, 0.46), veins=15, seed=171, narrow=True, rough=0.60)


if __name__ == "__main__":
    main()
