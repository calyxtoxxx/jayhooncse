"""Procedural 512px PBR texture sets for the Phase 2 ice relics (ATLAS).

Run with the host Python (Pillow + NumPy):
  python ice_relic_textures.py
Writes basecolor / normal / roughness PNG maps to
atlas/benchmark/textures/phase2_ice_relics/.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "textures" / "phase2_ice_relics"
OUT.mkdir(parents=True, exist_ok=True)
N = 512


def smooth(t):
    return t * t * (3 - 2 * t)


def vnoise(n, cells, rng):
    g = rng.random((cells, cells)).astype(np.float32)
    t = np.arange(n, dtype=np.float32) / n * cells
    i = np.floor(t).astype(np.int32)
    f = smooth(t - i)
    i0 = i % cells
    i1 = (i + 1) % cells
    a = g[i0[:, None], i0[None, :]]
    b = g[i0[:, None], i1[None, :]]
    c = g[i1[:, None], i0[None, :]]
    d = g[i1[:, None], i1[None, :]]
    fx = f[None, :]
    fy = f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, base, octaves, rng, pers=0.5, ridged=False):
    out = np.zeros((n, n), np.float32)
    amp, tot, c = 1.0, 0.0, base
    for _ in range(octaves):
        v = vnoise(n, min(c, n // 2), rng)
        if ridged:
            v = 1.0 - np.abs(v * 2 - 1)
        out += v * amp
        tot += amp
        amp *= pers
        c *= 2
    return out / tot


def norm01(a):
    lo, hi = float(a.min()), float(a.max())
    return (a - lo) / max(hi - lo, 1e-6)


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    if t.ndim == 2:
        t = t[:, :, None]
    return a * (1 - t) + b * t


def normal_map(h, strength=3.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength * N / 64.0
    ny = -dy * strength * N / 64.0
    nz = np.ones_like(nx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], axis=-1)


def save(stem, color, h, rough, strength=3.0, normal=True, colors=128):
    color = np.clip(color, 0, 1)
    rgb8 = np.uint8(color * 255 + 0.5)
    im = Image.fromarray(rgb8, "RGB").quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    im.save(OUT / f"{stem}_basecolor.png", optimize=True)
    r = np.clip(rough, 0, 1)
    Image.fromarray(np.uint8(r * 255 + 0.5), "L").save(OUT / f"{stem}_roughness.png", optimize=True)
    if normal:
        nm = normal_map(np.clip(h, 0, 1), strength)
        imn = Image.fromarray(np.uint8(np.clip(nm, 0, 1) * 255 + 0.5), "RGB").quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        imn.save(OUT / f"{stem}_normal.png", optimize=True)
    for suf in (("_basecolor.png", "_roughness.png", "_normal.png") if normal else ("_basecolor.png", "_roughness.png")):
        p = OUT / f"{stem}{suf}"
        print(f"  {p.name}: {p.stat().st_size / 1024:.0f} KB")


# 1. Deep glacier sapphire crystal ------------------------------------------------
rng = np.random.default_rng(4101)
cloud = fbm(N, 4, 5, rng)
fine = fbm(N, 24, 3, rng)
vein = 1.0 - np.abs(fbm(N, 5, 4, rng, ridged=True) * 2 - 1)
vein = np.clip((vein - 0.78) / 0.22, 0, 1) ** 1.5
frost = np.clip((fbm(N, 18, 4, rng) - 0.58) / 0.18, 0, 1) * np.clip((cloud - 0.35) * 2.2, 0, 1)
col = mix(rgb("#082a5e"), rgb("#1c6fae"), norm01(cloud))
col = mix(col, rgb("#49b8dc"), np.clip(vein * 0.8 + fine * 0.22, 0, 1))
col = mix(col, rgb("#d8f4fb"), np.clip(frost * 0.9 + vein * 0.25, 0, 1))
h = norm01(cloud * 0.55 + fine * 0.25) - vein * 0.25
save("relic_glacier_blue", col, h, 0.13 + 0.16 * norm01(cloud) + 0.1 * vein, 2.6)

# 2. Aurora cyan crystal ----------------------------------------------------------
rng = np.random.default_rng(4102)
cloud = fbm(N, 3, 5, rng)
fine = fbm(N, 20, 3, rng)
streak = norm01(fbm(N, 6, 4, rng, ridged=True))
col = mix(rgb("#0f6f94"), rgb("#5bd8e6"), norm01(cloud * 0.65 + fine * 0.35))
col = mix(col, rgb("#c4f6f8"), np.clip(streak * 0.55 + fine * 0.15, 0, 1))
h = 0.5 + (cloud - 0.5) * 0.5 + (fine - 0.5) * 0.35 + (streak - 0.5) * 0.2
save("relic_aurora_cyan", col, h, 0.08 + 0.13 * norm01(cloud) + 0.05 * streak, 2.2)

# 3. Carved statue ice ------------------------------------------------------------
rng = np.random.default_rng(4103)
cloud = fbm(N, 3, 5, rng)
stri = fbm(N, 5, 4, rng)
y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
bands = 0.5 + 0.5 * np.sin((x * 1.0 + y * 0.35 + stri * 0.45) * math.tau * 3.0)
bands = bands ** 2
speck = fbm(N, 40, 2, rng)
col = mix(rgb("#5d93ae"), rgb("#a8d2df"), norm01(cloud * 0.7 + speck * 0.3))
col = mix(col, rgb("#e2f3f8"), np.clip(bands * 0.38 + (speck - 0.55) * 1.4, 0, 1))
col = mix(col, rgb("#3d7595"), np.clip((0.42 - cloud) * 1.7, 0, 0.5))
h = 0.45 + (cloud - 0.5) * 0.4 + bands * 0.14 + (speck - 0.5) * 0.3
save("relic_carved_ice", col, h, 0.21 + 0.16 * norm01(cloud) + 0.08 * bands, 2.4)

# 4. Rime stone / geode rind ------------------------------------------------------
rng = np.random.default_rng(4104)
n1 = fbm(N, 3, 5, rng)
n2 = fbm(N, 16, 4, rng)
crack = 1.0 - np.abs(fbm(N, 7, 4, rng, ridged=True) * 2 - 1)
cr = np.clip((crack - 0.8) / 0.2, 0, 1)
fro = np.clip((fbm(N, 10, 4, rng) - 0.52) / 0.2, 0, 1)
col = mix(rgb("#182a3d"), rgb("#486681"), norm01(n1 * 0.55 + n2 * 0.45))
col = mix(col, rgb("#93b7c9"), np.clip(cr * 0.5 + n2 * 0.18, 0, 1))
col = mix(col, rgb("#dcebf0"), np.clip(fro * (0.35 + 0.65 * n1), 0, 1))
h = norm01(n1 * 0.35 + n2 * 0.65) * 0.75 + cr * 0.18
save("relic_rime_stone", col, h, 0.68 + 0.22 * norm01(n1) - fro * 0.1, 6.0)

# 5. Frosted antique bronze -------------------------------------------------------
rng = np.random.default_rng(4105)
n1 = fbm(N, 4, 5, rng)
n2 = fbm(N, 22, 3, rng)
pat = np.clip((fbm(N, 7, 4, rng) - 0.5) / 0.16, 0, 1)
col = mix(rgb("#3b2414"), rgb("#a9793c"), norm01(n1 * 0.65 + n2 * 0.35))
col = mix(col, rgb("#d6ae6a"), np.clip((n2 - 0.6) * 2.2, 0, 1) * 0.55)
patina = pat * np.clip((n1 - 0.35) * 2.0, 0, 1)
col = mix(col, rgb("#3b737d"), np.clip(patina * 0.8, 0, 1))
col = mix(col, rgb("#b9dbe2"), np.clip((fbm(N, 14, 3, rng) - 0.63) * 3.2, 0, 0.75) * patina)
h = norm01(n1 * 0.4 + n2 * 0.6)
save("relic_frost_bronze", col, h, 0.34 + 0.26 * norm01(n1) + patina * 0.12, 3.4)

# 6. Packed snow ------------------------------------------------------------------
rng = np.random.default_rng(4106)
n1 = fbm(N, 4, 5, rng)
n2 = fbm(N, 28, 3, rng)
spark = np.clip((vnoise(N, 128, rng) - 0.78) * 4.5, 0, 1)
col = mix(rgb("#9ab6d2"), rgb("#f2f8fc"), np.clip(n1 * 0.55 + n2 * 0.45, 0, 1))
col = mix(col, rgb("#ffffff"), spark * 0.6)
h = norm01(n1 * 0.3 + n2 * 0.7)
save("relic_packed_snow", col, h, 0.72 + 0.16 * norm01(n1), 3.2)

# quick contact sheet for review
stems = ["relic_glacier_blue", "relic_aurora_cyan", "relic_carved_ice", "relic_rime_stone", "relic_frost_bronze", "relic_packed_snow"]
sheet = Image.new("RGB", (256 * len(stems), 256))
for i, s in enumerate(stems):
    sheet.paste(Image.open(OUT / f"{s}_basecolor.png").convert("RGB").resize((256, 256)), (i * 256, 0))
(HERE.parent / "renders").mkdir(parents=True, exist_ok=True)
sheet.save(HERE.parent / "renders" / "_ice_relics_texture_sheet.png")
print("done")
