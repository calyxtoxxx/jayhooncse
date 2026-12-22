"""Generate original PBR texture maps for the Sunghoon / Prince Gumball figure.
Run with the bundled Python (Pillow + numpy). No external imagery is used.
"""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "textures"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2718)
random.seed(2718)


def fbm(size, octaves=6, seed=1, base=4.0):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    out = np.zeros((size, size), np.float32)
    amp = 1.0
    norm = 0.0
    for o in range(octaves):
        f = base * (2 ** o)
        for k in range(3):
            ph = r.uniform(0, 6.283)
            ang = r.uniform(0, 3.1416)
            wave = np.sin((xx * np.cos(ang) + yy * np.sin(ang)) * f * 6.283 + ph)
            out += amp * wave
        norm += amp
        amp *= 0.52
    out /= norm
    return (out - out.min()) / (out.max() - out.min() + 1e-8)


def save(name, arr, quality=90, mode=None):
    a = np.clip(arr, 0, 255).astype(np.uint8)
    im = Image.fromarray(a, mode) if mode else Image.fromarray(a)
    im.save(OUT / name, quality=quality, subsampling=0)


def normal_from_height(h, strength=3.0):
    # tileable Sobel-ish derivatives
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    nz = np.ones_like(h)
    nx, ny = -dx, dy
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / ln * 0.5 + 0.5) * 255, (ny / ln * 0.5 + 0.5) * 255, (nz / ln * 0.5 + 0.5) * 255], -1)


def tile_noise(size, seed=0):
    f = fbm(size, 5, seed, 7.0)
    fine = np.random.default_rng(seed + 99).normal(0, 1, (size, size))
    return f, fine


def make_skin():
    S = 768
    f, fine = tile_noise(S, 3)
    yy, xx = np.mgrid[0:S, 0:S] / S
    base = np.zeros((S, S, 3), np.float32)
    base[:] = (235, 194, 169)
    # soft warm/cool mottling and very subtle rosy zones
    base += ((f[..., None] - 0.5) * np.array([12, 10, 8], np.float32))
    base += (fine[..., None] * 1.2)
    save("skin_base.jpg", base, 90)
    h = fbm(S, 5, 31, 36.0) * 0.45 + fbm(S, 4, 43, 90.0) * 0.3 + fine * 0.08
    save("skin_normal.jpg", normal_from_height(h, 0.85), 91)
    rough = 0.43 + (fbm(S, 4, 17, 11.0) - 0.5) * 0.12
    save("skin_rough.jpg", np.stack([rough] * 3, -1) * 255, 88)


def damask_motif(draw, cx, cy, s, col, width=3, fill=False):
    # stylised ogee / palmette flower, built from curves and petals
    for k in range(8):
        a = k * math.pi / 4
        px, py = cx + math.cos(a) * s * 0.32, cy + math.sin(a) * s * 0.32
        ex, ey = cx + math.cos(a) * s * 0.78, cy + math.sin(a) * s * 0.78
        if fill:
            draw.polygon([(cx, cy), (px + math.sin(a) * s * .17, py - math.cos(a) * s * .17), (ex, ey),
                          (px - math.sin(a) * s * .17, py + math.cos(a) * s * .17)], fill=col)
        else:
            draw.line([(cx, cy), (px + math.sin(a) * s * .17, py - math.cos(a) * s * .17), (ex, ey)], fill=col, width=width, joint="curve")
            draw.line([(ex, ey), (px - math.sin(a) * s * .17, py + math.cos(a) * s * .17), (cx, cy)], fill=col, width=width, joint="curve")
    # central bud rings
    for r in (s * .22, s * .11):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=width)
    # swirls between petals
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        ox, oy = cx + math.cos(a) * s * 1.05, cy + math.sin(a) * s * 1.05
        r = s * .26
        draw.arc([ox - r, oy - r, ox + r, oy + r], int(a * 180 / math.pi) + 20, int(a * 180 / math.pi) + 290, fill=col, width=max(2, width - 1))
        draw.ellipse([ox + math.cos(a + 2.4) * r * .65 - s * .045, oy + math.sin(a + 2.4) * r * .65 - s * .045,
                      ox + math.cos(a + 2.4) * r * .65 + s * .045, oy + math.sin(a + 2.4) * r * .65 + s * .045], fill=col)


def make_brocade(name, base_rgb, hi_rgb, lo_rgb, seed, gold_line=False):
    S = 1024
    im = Image.new("RGB", (S, S), tuple(base_rgb))
    d = ImageDraw.Draw(im)
    # woven diamond ground
    for i in range(-S, S * 2, 64):
        d.line([(i, 0), (i + S, S)], fill=tuple(int(c * 0.91) for c in base_rgb), width=2)
        d.line([(i, 0), (i - S, S)], fill=tuple(int(c * 1.08) if c < 240 else c for c in base_rgb), width=2)
    # damask repeat
    step = 256
    for row in range(0, S // step + 1):
        for col in range(0, S // step + 1):
            cx = col * step + (step // 2 if row % 2 else 0)
            cy = row * step + step // 2
            for dx in (-S, 0, S):
                for dy in (-S, 0, S):
                    damask_motif(d, cx + dx, cy + dy, 72, hi_rgb, 4)
                    damask_motif(d, cx + dx, cy + dy, 36, hi_rgb, 2)
            # diamond frame + small fleur
            ox, oy = (col + (0 if row % 2 else 1)) * step, row * step
            for dx in (-S, 0, S):
                for dy in (-S, 0, S):
                    pts = [(ox + dx, oy + dy - 72), (ox + dx + 72, oy + dy), (ox + dx, oy + dy + 72), (ox + dx - 72, oy + dy)]
                    d.line(pts + [pts[0]], fill=tuple(int(c * 0.82) for c in base_rgb), width=4)
                    d.ellipse([ox + dx - 16, oy + dy - 16, ox + dx + 16, oy + dy + 16], outline=hi_rgb, width=3)
    if gold_line:
        for k in range(0, S, 128):
            d.line([(k, 0), (k, S)], fill=(214, 166, 86), width=1)
    arr = np.asarray(im).astype(np.float32)
    f, fine = tile_noise(S, seed)
    # subtle raised-thread shading and fabric weave
    arr += (f[..., None] - .5) * 22 + fine[..., None] * 2.4
    yy, xx = np.mgrid[0:S, 0:S]
    weave = (np.sin(xx * 2 * math.pi / 3.0) * .5 + np.sin(yy * 2 * math.pi / 3.0) * .5) * 3.2
    arr += weave[..., None]
    save(name + "_base.jpg", arr, 92)
    lum = np.asarray(im.convert("L")).astype(np.float32) / 255
    h = lum * .7 + fbm(S, 5, seed + 5, 30) * .15 + (np.sin(xx * 2 * math.pi / 3.0) * .08)
    save(name + "_normal.jpg", normal_from_height(h, 5.0), 90)
    rough = 0.57 - lum * 0.14 + (f - .5) * .11
    save(name + "_rough.jpg", np.stack([rough] * 3, -1) * 255, 86)


def make_satin_puff():
    S = 1024
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # fine gathered vertical pleats, as on a puffed silk sleeve
    pleat = np.sin(xx * 2 * math.pi * 36 + np.sin(yy * 2 * math.pi * 2) * 1.4) * .5 + .5
    fine = np.sin(xx * 2 * math.pi * 144) * .5 + .5
    base = np.zeros((S, S, 3), np.float32)
    base[:] = (246, 145, 178)
    shade = 0.80 + 0.26 * pleat + 0.05 * fine + (fbm(S, 4, 22, 8) - .5) * .10
    arr = base * shade[..., None]
    arr[..., 0] += pleat * 8
    arr[..., 1] += pleat * 16
    arr[..., 2] += pleat * 22
    save("puff_satin_base.jpg", arr, 92)
    h = pleat * .55 + fine * .10 + fbm(S, 5, 9, 25) * .12
    save("puff_satin_normal.jpg", normal_from_height(h, 7.0), 90)
    rough = 0.42 + (1 - pleat) * .14 + (fbm(S, 3, 5, 15) - .5) * .06
    save("puff_satin_rough.jpg", np.stack([rough] * 3, -1) * 255, 86)


def leather(name, rgb, seed, grain=1.0, rough0=0.34, gloss=0.11):
    S = 768
    f = fbm(S, 6, seed, 14.0)
    f2 = fbm(S, 4, seed + 13, 48.0)
    fine = np.random.default_rng(seed + 1).normal(0, 1, (S, S)).astype(np.float32)
    # pebbled cells: ridged noise
    cells = np.abs(f2 - .5) * 2
    cells = 1 - cells
    cells = cells ** 3
    arr = np.zeros((S, S, 3), np.float32)
    arr[:] = rgb
    arr += ((f[..., None] - .5) * np.array([18, 14, 22])) + (cells[..., None] - .4) * 15 + fine[..., None] * 1.2
    save(name + "_base.jpg", arr, 92)
    h = cells * grain + f * .25 + fine * .03
    save(name + "_normal.jpg", normal_from_height(h, 3.4 * grain), 91)
    rough = rough0 + (1 - cells) * gloss + (f - .5) * .10
    save(name + "_rough.jpg", np.stack([rough] * 3, -1) * 255, 88)


def make_gold():
    S = 768
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # filigree scroll lattice: engraved brighter/darker chasing
    swirl = np.sin(xx * 2 * math.pi * 8 + np.sin(yy * 2 * math.pi * 4) * 2.2)
    swirl2 = np.sin(yy * 2 * math.pi * 8 + np.cos(xx * 2 * math.pi * 4) * 2.2)
    lattice = np.maximum(swirl, swirl2)
    ridge = np.exp(-((np.abs(swirl) * 7) ** 2)) + np.exp(-((np.abs(swirl2) * 7) ** 2))
    f = fbm(S, 5, 8, 12.0)
    base = np.zeros((S, S, 3), np.float32)
    base[:] = (222, 170, 76)
    shade = 0.80 + ridge * .22 + lattice * .045 + (f - .5) * .10
    arr = base * shade[..., None]
    arr[..., 1] += ridge * 16
    arr[..., 2] += ridge * 24
    save("gold_base.jpg", arr, 92)
    h = ridge * .65 + lattice * .16 + f * .1 + fbm(S, 4, 3, 50) * .05
    save("gold_normal.jpg", normal_from_height(h, 5.5), 92)
    rough = 0.25 + (1 - np.clip(ridge, 0, 1)) * .16 + (f - .5) * .08
    save("gold_rough.jpg", np.stack([rough] * 3, -1) * 255, 90)


def make_hair():
    S = 1024
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    # long anisotropic strands running mostly along V (locks unwrap U across, V along)
    strands = np.zeros((S, S), np.float32)
    r = np.random.default_rng(77)
    for i in range(220):
        x0 = r.uniform(0, 1)
        amp = r.uniform(.3, 1.0)
        w = r.uniform(.0007, .003)
        phase = r.uniform(0, 6.28)
        center = x0 + 0.018 * np.sin(yy * 2 * math.pi * r.integers(1, 3) + phase) + 0.006 * np.sin(yy * 2 * math.pi * 5 + phase * 2)
        strands += amp * np.exp(-(((xx - center + .5) % 1 - .5) / w) ** 2)
    strands = np.clip(strands, 0, 2.5)
    f = fbm(S, 4, 21, 8.0)
    base = np.zeros((S, S, 3), np.float32)
    base[:] = (25, 18, 24)
    # cool espresso with subtle plum/blue sheen
    arr = base + strands[..., None] * np.array([31, 23, 34], np.float32) + (f[..., None] - .5) * 10
    save("hair_base.jpg", arr, 92)
    h = fbm(S, 4, 5, 20) * .18 + strands * .12
    save("hair_normal.jpg", normal_from_height(h, 5.0), 91)
    rough = 0.29 + np.clip(strands, 0, 1) * .10 + (f - .5) * .08
    save("hair_rough.jpg", np.stack([rough] * 3, -1) * 255, 88)


def make_iris():
    S = 256
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cx = cy = S / 2
    dx, dy = (xx - cx) / (S / 2), (yy - cy) / (S / 2)
    rr = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    fibre = np.sin(ang * 46 + np.sin(rr * 22) * 1.8) * .5 + .5
    fibre2 = np.sin(ang * 83 + rr * 11) * .5 + .5
    arr = np.zeros((S, S, 3), np.float32)
    arr[:] = (48, 31, 23)
    arr += (fibre[..., None] * np.array([42, 28, 19])) + (fibre2[..., None] * np.array([17, 11, 6]))
    # cooler dark limbal ring and golden peripupillary ring
    limbus = np.clip((rr - .80) / .2, 0, 1)
    arr *= (1 - limbus[..., None] * .62)
    inner = np.exp(-((rr - .36) / .11) ** 2)
    arr += inner[..., None] * np.array([46, 30, 10])
    # vertical soft sheen
    arr += (np.exp(-((dx + .18) / .12) ** 2 - ((dy + .2) / .3) ** 2)[..., None] * np.array([32, 30, 28]))
    save("iris_base.jpg", arr, 94)


make_skin()
make_brocade("tunic_brocade", (202, 26, 86), (248, 92, 142), (150, 12, 64), 5, True)
make_brocade("purple_brocade", (86, 28, 120), (154, 80, 190), (56, 16, 88), 12, True)
make_satin_puff()
leather("magenta_leather", (158, 16, 86), 31, 1.0, 0.34, 0.12)
leather("indigo_leather", (42, 27, 92), 44, 0.7, 0.24, 0.10)
make_gold()
make_hair()
make_iris()
print("textures written:", len(list(OUT.glob("*.jpg"))), "files")
