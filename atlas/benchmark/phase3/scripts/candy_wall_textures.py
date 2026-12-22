"""ATLAS Phase 3 - Candy wall / tower / gate texture atelier.

Run with the host Python (Pillow + NumPy):
    python candy_wall_textures.py

Writes compact, seamless <=1024 texture sets into
atlas/benchmark/textures/phase3_candy_wall/:
    wafer_block      golden waffle-embossed biscuit for modelled ashlar blocks
    wafer_ashlar     coursed wafer-marble ashlar courses for wall / tower drums
    sugar_marble     blush pulled-sugar marble for panelled insets
    frosting_cream / frosting_rose / frosting_mint / frosting_lilac  soft clouds
    cocoa_glaze      dark chocolate / gingerbread with wavy grain
    candy_cane       diagonal peppermint twist for helical ribbon columns
    stained_glass    leaded jewel panes (emissive, base colour only)
Only the colour, normal and roughness maps actually needed are written.
"""
from __future__ import annotations
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "textures" / "phase3_candy_wall"
OUT.mkdir(parents=True, exist_ok=True)


def save_rgb(path, arr):
    arr = np.clip(arr, 0.0, 1.0)
    Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGB").save(path, optimize=True)


def save_gray(path, arr, size):
    a = np.clip(arr, 0.0, 1.0)
    if a.shape[0] != size:
        im = Image.fromarray((a * 255.0 + 0.5).astype(np.uint8), "L").resize((size, size), Image.LANCZOS)
        a = np.asarray(im, dtype=np.float32) / 255.0
    g = (a * 255.0 + 0.5).astype(np.uint8)
    Image.fromarray(np.stack([g, g, g], axis=-1), "RGB").save(path, optimize=True)


def pnoise(n, cells, seed):
    """Periodic bicubic value noise in [0,1]."""
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells), dtype=np.float32)
    im = Image.fromarray((g * 255.0).astype(np.uint8), "L")
    big = Image.new("L", (cells * 3, cells * 3))
    for i in range(3):
        for j in range(3):
            big.paste(im, (i * cells, j * cells))
    up = np.asarray(big.resize((n * 3, n * 3), Image.BICUBIC), dtype=np.float32) / 255.0
    return up[n:2 * n, n:2 * n]


def fbm(n, seed, base=4, octaves=4, gain=0.5):
    acc = np.zeros((n, n), dtype=np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        acc += amp * pnoise(n, base * (2 ** o), seed + o * 17)
        tot += amp
        amp *= gain
    return acc / tot


def normal_from_height(h, strength=2.0):
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    # image rows run down, world V runs up: flip Y gradient sign for OpenGL-style +Y
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], axis=-1)


def grid(n):
    u, v = np.meshgrid(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, n, endpoint=False))
    return u.astype(np.float32), v.astype(np.float32)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def col(c):
    return np.array(c, dtype=np.float32)


def mix(a, b, t):
    return a * (1.0 - t[..., None]) + b * t[..., None]


def save_set(stem, base, rough, height=None, nstrength=2.0, nsize=512, rsize=256):
    save_rgb(OUT / f"{stem}_basecolor.png", base)
    if height is not None:
        nm = normal_from_height(height, nstrength)
        if nm.shape[0] != nsize:
            im = Image.fromarray((np.clip(nm, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").resize((nsize, nsize), Image.LANCZOS)
            nm = np.asarray(im, dtype=np.float32) / 255.0
        save_rgb(OUT / f"{stem}_normal.png", nm)
    save_gray(OUT / f"{stem}_roughness.png", rough, rsize)
    print("wrote", stem, "base", base.shape[0], "normal", None if height is None else nsize, "rough", rsize, flush=True)


# ---------------------------------------------------------------------------
# 1. Waffle-embossed wafer biscuit block (512)
# ---------------------------------------------------------------------------
def wafer_block():
    n = 512
    u, v = grid(n)
    mot = fbm(n, 101, 4, 4)
    fine = pnoise(n, 96, 107)
    # diamond waffle emboss: two crossing wave trains, period 8 cells
    k = 8
    w1 = np.abs(np.sin(math.pi * k * (u + v)))
    w2 = np.abs(np.sin(math.pi * k * (u - v)))
    waffle = (w1 * w2) ** 0.55
    # baked unevenness, darker near the pinched waffle valleys
    light = col([0.965, 0.855, 0.640])
    golden = col([0.815, 0.605, 0.345])
    toasted = col([0.640, 0.405, 0.190])
    t = np.clip(0.30 + 0.55 * (mot - 0.5) + 0.22 * (1.0 - waffle), 0, 1)
    base = mix(light, golden, np.clip(t * 1.6, 0, 1))
    base = mix(base, toasted, np.clip((t - 0.62) * 1.8, 0, 1))
    base *= (0.93 + 0.11 * waffle[..., None])
    base *= (0.975 + 0.05 * fine[..., None])
    height = 0.55 * waffle + 0.30 * mot + 0.06 * fine
    rough = 0.50 + 0.16 * (1 - waffle) + 0.08 * (mot - 0.5)
    save_set("wafer_block", base, rough, height, 2.3, 256, 128)


# ---------------------------------------------------------------------------
# 2. Coursed wafer ashlar (1024 base / 512 normal / 256 rough), tile = 2m x 2m
# ---------------------------------------------------------------------------
def wafer_ashlar():
    n = 1024
    u, v = grid(n)
    rows, cols = 5, 3
    row = np.floor(v * rows).astype(np.int32)
    shift = (row % 2) * 0.5
    cu = u * cols + shift
    col_i = np.floor(cu).astype(np.int32) % cols
    fu = cu - np.floor(cu)
    fv = v * rows - row
    # per-block random tint
    rng = np.random.default_rng(202)
    tint = rng.random((rows, cols)).astype(np.float32)[row % rows, col_i]
    tint2 = rng.random((rows, cols)).astype(np.float32)[row % rows, col_i]
    mot = fbm(n, 210, 4, 4)
    fine = pnoise(n, 128, 213)
    # distance to the block edge (in block fractions)
    du = np.minimum(fu, 1.0 - fu)
    dv = np.minimum(fv, 1.0 - fv)
    # mortar groove width
    gu = 0.045
    gv = 0.085
    edge = np.minimum(du / gu, dv / gv)
    groove = smoothstep(0.0, 1.25, edge)          # 0 in mortar, 1 on block face
    # soft pillowed bevel of each block face
    pillow = smoothstep(0.0, 4.0, np.minimum(du, dv * 0.45))
    # faint waffle emboss on each face
    k = 7
    wf = (np.abs(np.sin(math.pi * k * (fu + fv / rows * cols))) * np.abs(np.sin(math.pi * k * (fu - fv / rows * cols)))) ** 0.5
    face = col([0.950, 0.850, 0.690])
    pale = col([0.985, 0.905, 0.800])
    gold = col([0.840, 0.660, 0.430])
    mortar = col([0.615, 0.455, 0.295])
    top = mix(gold, face, np.clip(0.35 + tint * 0.9 + (mot - 0.5) * 0.6, 0, 1))
    top = mix(top, pale, np.clip((tint2 - 0.62) * 2.2, 0, 0.7))
    top *= (0.955 + 1.6 * 0.035 * wf[..., None])
    top *= (0.972 + 0.055 * fine[..., None])
    base = mix(mortar, top, groove)
    # baked dark lip right at the mortar edge
    lip = np.exp(-((edge - 1.15) / 0.35) ** 2)
    base = mix(base, base * col([0.82, 0.74, 0.64]), lip * 0.55 * groove)
    height = groove * (0.72 + 0.20 * pillow) + 0.045 * wf * groove + 0.10 * mot + 0.025 * fine
    rough = 0.60 + 0.10 * (1 - groove) + 0.08 * (mot - 0.5) + 0.05 * (tint - 0.5)
    nm = normal_from_height(height, 2.6)
    im = Image.fromarray((np.clip(nm, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").resize((512, 512), Image.LANCZOS)
    nm = np.asarray(im, dtype=np.float32) / 255.0
    save_rgb(OUT / "wafer_ashlar_basecolor.png", base)
    save_rgb(OUT / "wafer_ashlar_normal.png", nm)
    save_gray(OUT / "wafer_ashlar_roughness.png", rough, 256)
    print("wrote wafer_ashlar 1024/512/256", flush=True)


# ---------------------------------------------------------------------------
# 3. Sugar marble (512)
# ---------------------------------------------------------------------------
def sugar_marble():
    n = 512
    u, v = grid(n)
    warp1 = fbm(n, 301, 4, 4) - 0.5
    warp2 = fbm(n, 333, 6, 3) - 0.5
    cloud = fbm(n, 309, 3, 5)
    # rose veins along warped sine ridges
    ph = 2 * math.pi * (2.0 * u + 1.5 * v + 0.9 * warp1 + 0.35 * warp2)
    vein = np.exp(-(np.abs(np.sin(ph)) / 0.085) ** 2)
    vein2 = np.exp(-(np.abs(np.sin(2.0 * ph + 1.3 + 3 * warp2)) / 0.045) ** 2)
    blush = col([0.975, 0.800, 0.825])
    cream = col([0.995, 0.935, 0.885])
    rose = col([0.800, 0.44, 0.53])
    mint = col([0.74, 0.90, 0.85])
    base = mix(cream, blush, np.clip(cloud * 1.25, 0, 1))
    base = mix(base, mint, np.clip((fbm(n, 317, 5, 3) - 0.55) * 0.9, 0, 0.35))
    base = mix(base, rose, np.clip(0.72 * vein + 0.45 * vein2, 0, 0.9) * 0.72)
    height = 0.3 * cloud + 0.05 * vein
    rough = 0.24 + 0.10 * cloud + 0.06 * vein
    save_set("sugar_marble", base, rough, height, 0.9, 256, 128)


# ---------------------------------------------------------------------------
# 4. Soft frosting clouds (512 base / 256 normal / 128 rough)
# ---------------------------------------------------------------------------
def frosting(stem, light, mid, shade, seed, swirl=False):
    n = 512
    u, v = grid(n)
    cloud = fbm(n, seed, 3, 4)
    fine = pnoise(n, 64, seed + 9)
    ridges = 0.5 + 0.5 * np.sin(2 * math.pi * (3 * u + 2 * v) + 3.0 * (cloud - 0.5) + 1.0 * np.sin(2 * math.pi * 2 * v))
    t = np.clip((cloud - 0.35) * 1.7 + 0.22 * (ridges - 0.5) * (1.0 if swirl else 0.35), 0, 1)
    base = mix(shade, mid, np.clip(t * 1.8, 0, 1))
    base = mix(base, light, np.clip((t - 0.42) * 1.7, 0, 1))
    base *= (0.975 + 0.05 * fine[..., None])
    height = 0.7 * cloud + 0.22 * ridges * (1.0 if swirl else 0.25) + 0.06 * fine
    rough = 0.38 + 0.12 * (1 - cloud) + 0.05 * (fine - 0.5)
    save_set(stem, base, rough, height, 1.1, 256, 128)


# ---------------------------------------------------------------------------
# 5. Cocoa / dark chocolate glaze (512)
# ---------------------------------------------------------------------------
def cocoa_glaze():
    n = 512
    u, v = grid(n)
    warp = fbm(n, 501, 3, 4) - 0.5
    warp2 = fbm(n, 511, 6, 3) - 0.5
    grain = 0.5 + 0.5 * np.sin(2 * math.pi * (9 * u + 1.4 * v + 2.2 * warp + 0.8 * np.sin(2 * math.pi * 2 * v + 3 * warp2)))
    fine = pnoise(n, 128, 520)
    dark = col([0.225, 0.095, 0.050])
    midc = col([0.345, 0.165, 0.085])
    light = col([0.475, 0.265, 0.135])
    t = np.clip(0.20 + 0.45 * warp + 0.22 * grain + 0.25 * (fine - 0.5), 0, 1)
    base = mix(dark, midc, np.clip(t * 1.7, 0, 1))
    base = mix(base, light, np.clip((t - 0.55) * 1.5, 0, 0.85))
    height = 0.45 * warp + 0.34 * grain + 0.08 * fine
    rough = 0.36 + 0.13 * grain + 0.08 * warp
    save_set("cocoa_glaze", base, rough, height, 1.3, 256, 128)


# ---------------------------------------------------------------------------
# 6. Candy-cane diagonal twist (512 base / 256 normal / 128 rough)
# ---------------------------------------------------------------------------
def candy_cane():
    n = 512
    u, v = grid(n)
    freq = 4
    p = (u + v) * freq
    frac = p - np.floor(p)
    edge = 0.045
    red = smoothstep(0.0, edge, frac) * (1 - smoothstep(0.5, 0.5 + edge, frac))
    # rounded, pulled-sugar ridge profile across each stripe
    ridge = 0.5 + 0.5 * np.cos(2 * np.pi * (frac - 0.25) * 1.0)
    mott = fbm(n, 610, 4, 3)
    white = col([0.975, 0.940, 0.885]) * (0.97 + 0.05 * mott[..., None])
    redc = col([0.760, 0.030, 0.085]) * (0.95 + 0.10 * mott[..., None])
    base = white * (1 - red[..., None]) + redc * red[..., None]
    shine = np.exp(-((frac - 0.25) / 0.13) ** 2) * red + np.exp(-((frac - 0.75) / 0.10) ** 2) * (1 - red) * 0.35
    base += 0.06 * shine[..., None]
    height = 0.72 + 0.16 * ridge - 0.10 * np.exp(-((np.minimum(frac, 1 - frac)) / 0.045) ** 2)
    rough = 0.18 + 0.08 * (1 - ridge) + 0.04 * red
    save_set("candy_cane", base, rough, height, 2.0, 256, 128)


# ---------------------------------------------------------------------------
# 7. Stained glass (512 base only)
# ---------------------------------------------------------------------------
def stained_glass():
    n = 512
    u, v = grid(n)
    # diamond leading grid, 4 x 4 cells
    cu = u * 4.0 + 0.5 * np.floor(v * 4.0)
    cv = v * 4.0
    fu, fv = cu - np.floor(cu), cv - np.floor(cv)
    du = np.minimum(fu, 1 - fu)
    dv = np.minimum(fv, 1 - fv)
    lead = np.clip(1.0 - smoothstep(0.035, 0.085, np.minimum(du, dv)), 0, 1)
    rng = np.random.default_rng(707)
    pal = np.array([[0.93, 0.32, 0.42], [0.99, 0.62, 0.24], [0.99, 0.84, 0.42],
                    [0.36, 0.76, 0.68], [0.56, 0.44, 0.88], [0.95, 0.46, 0.62],
                    [0.46, 0.68, 0.94], [0.99, 0.76, 0.68]], dtype=np.float32)
    ci = rng.integers(0, len(pal), size=(4, 4))
    # force a pleasant repeating sequence
    for r in range(4):
        for c in range(4):
            ci[r, c] = (r * 3 + c * 5 + r * c) % len(pal)
    colors = pal[ci[(np.floor(cv).astype(int)) % 4, (np.floor(cu).astype(int)) % 4]]
    cloud = fbm(n, 709, 4, 3)
    # soft glass ripples and a highlight toward pane centres
    center = smoothstep(0.08, 0.48, np.minimum(du, dv))
    rip = 0.88 + 0.18 * cloud + 0.10 * center
    base = colors * rip[..., None]
    # warm bloom around the centre
    halo = np.exp(-(((u - 0.5) ** 2 + (v - 0.5) ** 2) / 0.12))
    base += 0.10 * halo[..., None] * col([1.0, 0.85, 0.65])
    leadc = col([0.085, 0.050, 0.060])
    base = base * (1 - lead[..., None] * 0.93) + leadc * (lead[..., None] * 0.93)
    save_rgb(OUT / "stained_glass_basecolor.png", base)
    print("wrote stained_glass 512 base only", flush=True)


if __name__ == "__main__":
    wafer_block()
    wafer_ashlar()
    sugar_marble()
    frosting("frosting_cream", col([0.995, 0.955, 0.875]), col([0.960, 0.885, 0.780]), col([0.845, 0.735, 0.630]), 401)
    frosting("frosting_rose", col([1.000, 0.720, 0.790]), col([0.935, 0.540, 0.640]), col([0.790, 0.360, 0.470]), 411, swirl=True)
    frosting("frosting_mint", col([0.730, 0.955, 0.860]), col([0.500, 0.820, 0.720]), col([0.300, 0.660, 0.580]), 421, swirl=True)
    frosting("frosting_lilac", col([0.840, 0.730, 0.975]), col([0.680, 0.540, 0.900]), col([0.500, 0.360, 0.760]), 431)
    cocoa_glaze()
    candy_cane()
    stained_glass()
    print("phase3 candy wall textures complete:", OUT, flush=True)
