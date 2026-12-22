"""Tileable PBR texture authoring for the ATLAS benchmark assets.

Run with the host Python that ships with the DSH runtime (Pillow + NumPy):
  python texture_sources.py

Every map is generated from the same tileable height/pattern field so albedo,
normal and roughness stay registered.  `glacial_ice_source.png` is also copied
to the ComfyUI input folder for the local Tatami Image-to-Material pass; the
Comfy-generated maps replace the procedural glacial set when available.
"""
from __future__ import annotations

import math
import os
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
TEX = HERE / "textures"
SIZE = 1024


def clamp01(a):
    return np.clip(a, 0.0, 1.0)


def smoothstep(a, b, x):
    t = clamp01((x - a) / (b - a + 1e-9))
    return t * t * (3 - 2 * t)


def norm01(a):
    lo, hi = float(a.min()), float(a.max())
    return (a - lo) / (hi - lo + 1e-9)


def spectral_noise(size, seed, beta=2.0, aspect=(1.0, 1.0), min_cut=0.0):
    """Periodic fractal noise: no seams when tiled in either direction."""
    rng = np.random.default_rng(seed)
    fy = np.fft.fftfreq(size)[:, None] * aspect[0]
    fx = np.fft.fftfreq(size)[None, :] * aspect[1]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    amp = 1.0 / np.power(f, beta)
    if min_cut:
        amp *= smoothstep(min_cut * 0.5, min_cut, f)
    amp[0, 0] = 0
    phase = rng.uniform(0, 2 * np.pi, (size, size))
    out = np.fft.ifft2(amp * np.exp(1j * phase)).real
    return norm01(out)


def blur(a, radius):
    im = Image.fromarray(np.uint8(clamp01(a) * 255))
    im = im.filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, np.float32) / 255.0


def normal_from_height(height, strength=4.0):
    h = (height - float(height.mean()))
    # Wrapped derivative keeps normal maps seamless.
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
    return rgb.astype(np.float32)


def write_maps(folder, stem, color, height, roughness, strength=4.0, size=SIZE):
    folder = TEX / folder
    folder.mkdir(parents=True, exist_ok=True)
    if color.shape[:2] != (size, size):
        color = np.asarray(Image.fromarray(np.uint8(clamp01(color) * 255)).resize((size, size), Image.LANCZOS), np.float32) / 255
        height = np.asarray(Image.fromarray(np.uint8(clamp01(height) * 255)).resize((size, size), Image.LANCZOS), np.float32) / 255
        roughness = np.asarray(Image.fromarray(np.uint8(clamp01(roughness) * 255)).resize((size, size), Image.LANCZOS), np.float32) / 255
    Image.fromarray(np.uint8(clamp01(color) * 255), "RGB").save(folder / f"{stem}_basecolor.png", optimize=True)
    nrm = normal_from_height(height, strength)
    Image.fromarray(np.uint8(clamp01(nrm) * 255), "RGB").save(folder / f"{stem}_normal.png", optimize=True)
    Image.fromarray(np.uint8(clamp01(roughness) * 255), "L").save(folder / f"{stem}_roughness.png", optimize=True)
    Image.fromarray(np.uint8(clamp01(height) * 255), "L").save(folder / f"{stem}_height.png", optimize=True)


def mix(a, b, t):
    return a * (1 - t) + b * t


def rgb(hexval):
    hexval = hexval.lstrip("#")
    return np.array([int(hexval[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)


def solid(c):
    return np.ones((SIZE, SIZE, 3), np.float32) * rgb(c)[None, None, :]


def coord(size=SIZE):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / size
    return xx, yy


# ---------------------------------------------------------------------------
# Masonry families (fieldstone for the cottage, ancient ice ashlar for Frostgate)
# ---------------------------------------------------------------------------
def masonry(folder, stem, rows, cols, seed, palette, mortar_color, frost_color=None,
            mortar_width=0.018, rough=(0.72, 0.94), warp=0.035, noise_amt=0.12, offset_cycle=0.5):
    xx, yy = coord()
    wx = spectral_noise(SIZE, seed + 11, 2.1) - 0.5
    wy = spectral_noise(SIZE, seed + 12, 2.0) - 0.5
    # Periodic warp; it changes the edge silhouette but wraps at the tile border.
    x2 = (xx + warp * wx) % 1.0
    y2 = (yy + warp * wy * 0.7) % 1.0
    rowf = y2 * rows
    row = np.floor(rowf).astype(np.int32) % rows
    v = rowf - np.floor(rowf)
    offset = (row % 2) * offset_cycle + 0.11 * np.sin(row * 2.17 + seed)
    colf = (x2 + offset) * cols
    col = np.floor(colf).astype(np.int32) % cols
    u = colf - np.floor(colf)
    # Edge metric in tile units; cell aspect differs by rows/cols.
    ex = np.minimum(u, 1 - u) / cols
    ey = np.minimum(v, 1 - v) / rows
    edge = np.minimum(ex, ey)
    mw = mortar_width * (0.75 + 0.5 * spectral_noise(SIZE, seed + 13, 1.6))
    bevel = smoothstep(mw, mw + 0.016, edge)
    n_mid = spectral_noise(SIZE, seed + 14, 1.9)
    n_hi = spectral_noise(SIZE, seed + 15, 1.3)
    h = blur(bevel, 0.7) * (0.72 + 0.28 * n_mid) + 0.04 * n_hi
    # Per-block palette selection and tonal variation.
    rng = np.random.default_rng(seed + 100)
    block_pal = rng.integers(0, len(palette), (rows, cols))
    block_tone = rng.uniform(0.88, 1.12, (rows, cols))
    idx = block_pal[row, col]
    pal = np.array([rgb(p) for p in palette], np.float32)
    colr = pal[idx] * block_tone[row, col][..., None]
    # Surface mottling and dirty seams.
    colr *= (0.80 + 0.32 * n_mid[..., None]) * (0.94 + 0.12 * n_hi[..., None])
    mortar_mask = 1 - smoothstep(mw * 0.65, mw + 0.008, edge)
    colr = mix(colr, solid(mortar_color), mortar_mask[..., None] * 0.9)
    if frost_color:
        vein = smoothstep(0.58, 0.86, spectral_noise(SIZE, seed + 21, 1.55))
        frost_mask = np.clip((1 - bevel) * 0.9 + vein * 0.45, 0, 0.85)
        colr = mix(colr, solid(frost_color), frost_mask[..., None] * 0.72)
        h = h + vein * 0.09 * bevel
    colr += (n_hi[..., None] - 0.5) * noise_amt
    r = mix(np.ones_like(h) * rough[1], np.ones_like(h) * rough[0], bevel) + 0.08 * (n_mid - 0.5)
    write_maps(folder, stem, colr, h, clamp01(r), strength=6.0)


# ---------------------------------------------------------------------------
# Cottage surfaces
# ---------------------------------------------------------------------------
def plaster():
    xx, yy = coord()
    broad = spectral_noise(SIZE, 101, 2.4)
    mid = spectral_noise(SIZE, 102, 1.7)
    fine = spectral_noise(SIZE, 103, 0.9)
    trowel = spectral_noise(SIZE, 104, 2.2, aspect=(0.45, 2.0))
    h = 0.48 + 0.25 * trowel + 0.16 * mid + 0.07 * fine
    base = mix(solid("#d8c39b"), solid("#f2e5c8"), broad[..., None])
    warm = smoothstep(0.5, 0.85, spectral_noise(SIZE, 105, 2.6))
    base = mix(base, solid("#e6c89c"), warm[..., None] * 0.28)
    base *= (0.91 + 0.16 * mid[..., None]) * (0.97 + 0.06 * fine[..., None])
    # Fine hairline cracks / aggregate flecks.
    ridge = 1 - np.abs(spectral_noise(SIZE, 107, 1.4) * 2 - 1)
    crack = smoothstep(0.94, 0.995, ridge) * smoothstep(0.5, 0.7, spectral_noise(SIZE, 108, 2.2))
    base = mix(base, solid("#84755d"), crack[..., None] * 0.55)
    h -= crack * 0.18
    r = clamp01(0.78 + 0.14 * (mid - 0.5) + 0.10 * (fine - 0.5) - 0.1 * trowel)
    write_maps("cottage", "plaster_limewash", base, h, r, strength=3.2)


def timber(folder="cottage", stem="oak_heartwood", red_paint=False, dark_choc=False):
    xx, yy = coord()
    planks = 5
    u = (xx * planks) % 1.0
    pidx = np.floor(xx * planks).astype(np.int32) % planks
    seam_d = np.minimum(u, 1 - u) / planks
    seam = smoothstep(0.004, 0.024, seam_d)
    warp = spectral_noise(SIZE, 210, 2.2)
    grain = spectral_noise(SIZE, 211, 1.45, aspect=(9.0, 1.0))
    grain2 = spectral_noise(SIZE, 212, 1.1, aspect=(18.0, 1.0))
    rings = 0.5 + 0.5 * np.sin(2 * np.pi * (xx * 22 + warp * 2.2 + 0.11 * np.sin(yy * 2 * np.pi * 2)))
    fine = spectral_noise(SIZE, 213, 0.8)
    kn = smoothstep(0.79, 0.95, spectral_noise(SIZE, 214, 2.5))
    h = (0.62 + 0.16 * grain + 0.14 * rings + 0.06 * fine) * blur(seam, 0.5) - 0.12 * (1 - seam)
    h -= 0.15 * kn * rings
    if dark_choc:
        a, b, c = rgb("#2a160f"), rgb("#5a3324"), rgb("#78452d")
    elif red_paint:
        a, b, c = rgb("#5d1717"), rgb("#9b2d25"), rgb("#bb4330")
    else:
        a, b, c = rgb("#2f1d11"), rgb("#654328"), rgb("#8a6039")
    base = mix(solid("#%02x%02x%02x" % tuple(np.uint8(a * 255)),),
               solid("#%02x%02x%02x" % tuple(np.uint8(b * 255)),), grain[..., None])
    base = mix(base, solid("#%02x%02x%02x" % tuple(np.uint8(c * 255)),), (rings * 0.30)[..., None])
    # Plank-to-plank tone shifts and worn edges.
    tones = np.array([0.86, 1.08, 0.94, 1.15, 1.0], np.float32)[:planks]
    base *= tones[pidx][..., None]
    base *= (0.86 + 0.23 * fine[..., None])
    if red_paint:
        chip = smoothstep(0.71, 0.82, spectral_noise(SIZE, 217, 1.7))
        chip *= smoothstep(0.55, 0.9, (1 - np.abs(rings - 0.5) * 2))
        base = mix(base, solid("#6e4b31"), chip[..., None] * 0.6)
    base = mix(base, solid("#1c120d"), (1 - seam)[..., None] * 0.8)
    base = mix(base, solid("#21140d"), kn[..., None] * 0.45)
    r = clamp01((0.72 if red_paint else 0.82) + 0.10 * (grain - 0.5) - (0.08 if red_paint else 0))
    write_maps(folder, stem, base, h, r, strength=4.2)


def slate_grain():
    broad = spectral_noise(SIZE, 301, 2.2)
    mid = spectral_noise(SIZE, 302, 1.55)
    fine = spectral_noise(SIZE, 303, 0.9)
    lichen = smoothstep(0.72, 0.9, spectral_noise(SIZE, 304, 2.3))
    grain = spectral_noise(SIZE, 305, 1.2, aspect=(2.2, 0.8))
    h = 0.45 + 0.26 * mid + 0.18 * grain + 0.08 * fine
    base = mix(solid("#233d39"), solid("#4f7165"), broad[..., None])
    base = mix(base, solid("#738b72"), lichen[..., None] * 0.42)
    base *= (0.86 + 0.25 * fine[..., None])
    r = clamp01(0.74 + 0.16 * (mid - 0.5) + 0.08 * lichen)
    write_maps("cottage", "slate_weathered", base, h, r, strength=4.5)
    # Second tone used on alternating shingles so modelled tiles are not uniform.
    base2 = base * np.array([0.92, 1.04, 1.16], np.float32)[None, None, :]
    r2 = clamp01(r + 0.04)
    write_maps("cottage", "slate_moss", base2, h * 0.94 + 0.04 * lichen, r2, strength=4.5)


def fieldstone():
    masonry("cottage", "fieldstone_plinth", rows=6, cols=4, seed=401,
            palette=["#4d5350", "#66625a", "#76736a", "#545a59", "#7c6c5a", "#606868"],
            mortar_color="#3c3830", mortar_width=0.022, rough=(0.78, 0.96), warp=0.06,
            noise_amt=0.14)


# ---------------------------------------------------------------------------
# Confectionery surfaces
# ---------------------------------------------------------------------------
def wafer():
    xx, yy = coord()
    warp = spectral_noise(SIZE, 501, 2.1) - 0.5
    n1 = spectral_noise(SIZE, 502, 1.8)
    n2 = spectral_noise(SIZE, 503, 1.1)
    pores = spectral_noise(SIZE, 504, 0.55)
    # Diamond waffle relief on a raised biscuit sheet.
    s = np.sin(2 * np.pi * 9 * (xx + yy) + warp * 1.2)
    t = np.sin(2 * np.pi * 9 * (xx - yy) + warp * 1.2)
    grid = np.maximum(np.exp(-(s / 0.34) ** 2), np.exp(-(t / 0.34) ** 2))
    dimple = smoothstep(0.78, 0.93, pores)
    h = 0.35 + 0.34 * grid + 0.16 * n2 + 0.10 * n1 - 0.22 * dimple
    base = mix(solid("#9a622e"), solid("#d39c52"), n1[..., None])
    base = mix(base, solid("#f0c77a"), (grid * 0.46)[..., None])
    base *= (0.80 + 0.32 * n2[..., None])
    base = mix(base, solid("#5e3216"), dimple[..., None] * 0.42)
    r = clamp01(0.68 + 0.14 * (n2 - 0.5) - 0.12 * grid + 0.10 * dimple)
    write_maps("candy", "wafer_biscuit", base, h, r, strength=5.0)
    # Darker cocoa biscuit for sign board, door and roof trim.
    base_dark = base * np.array([0.58, 0.48, 0.44], np.float32)[None, None, :]
    write_maps("candy", "cocoa_biscuit", base_dark, h, clamp01(r + 0.05), strength=5.0)


def frosting(folder="candy", stem="frosting_cream", tint="#f3e6d1", shade="#d9b8a4", highlight="#fff9ee", ridges=7):
    xx, yy = coord()
    swirl_phase = 2 * np.pi * ridges * (xx + 0.12 * np.sin(2 * np.pi * yy)) + 1.8 * np.sin(2 * np.pi * 2 * yy)
    pipe = 0.5 + 0.5 * np.cos(swirl_phase)
    mid = spectral_noise(SIZE, 520, 2.0)
    fine = spectral_noise(SIZE, 521, 0.9)
    # Phase-2 correction: hand-piped meringue should read as a soft, slightly
    # uneven sugar shell, not a hard wavy stripe.  The modelled ropes, beads,
    # ribs and geometry supply the primary relief; albedo stays nearly uniform
    # and the normal map carries only gentle hand-worked undulation.
    h = 0.44 + 0.14 * pipe ** 1.3 + 0.28 * mid + 0.08 * fine
    # Keep albedo almost pattern-free: soft handmade mottling only.  Piping,
    # ribs, swags and beads are modelled; the normal map gives only gentle
    # undulation so there is no zebra/wave pattern in the surface colour.
    base = mix(solid(shade), solid(tint), smoothstep(0.20, 0.86, 0.82 * mid + 0.18 * fine + 0.04)[..., None])
    base = mix(base, solid(highlight), (smoothstep(0.86, 0.995, pipe) * 0.055)[..., None])
    base *= (0.985 + 0.03 * fine[..., None])
    r = clamp01(0.34 + 0.22 * (sf := spectral_noise(SIZE, 522, 1.8)) + 0.06 * (fine - 0.5))
    write_maps(folder, stem, base, h, r, strength=1.8)


def candy_thread():
    xx, yy = coord()
    # A small tile of twisted red/cream sugar thread; repeated along UV-mapped tubes.
    s = np.sin(2 * np.pi * (xx * 4 + yy * 4))
    red = smoothstep(-0.1, 0.1, s)
    fine = spectral_noise(SIZE, 550, 1.1)
    base = mix(solid("#f4e6cf"), solid("#c81e3a"), red[..., None])
    base = mix(base, solid("#7e1129"), (smoothstep(0.2, 0.8, 1 - red) * smoothstep(0.6, 0.85, fine) * 0.28)[..., None])
    h = 0.5 + 0.28 * np.cos(2 * np.pi * (xx * 4 + yy * 4)) + 0.12 * (fine - 0.5)
    r = clamp01(0.18 + 0.08 * (fine - 0.5))
    write_maps("candy", "sugar_thread", base, h, r, strength=2.4)
    # Green thread for contrasting trims.
    baseg = mix(solid("#f4e6cf"), solid("#3a9d7d"), red[..., None])
    write_maps("candy", "sugar_thread_green", baseg, h, r, strength=2.4)


def gummy():
    base = mix(solid("#ad2e5c"), solid("#ed6a91"), spectral_noise(SIZE, 560, 1.7)[..., None])
    h = 0.5 + 0.2 * spectral_noise(SIZE, 561, 2.2)
    r = np.ones((SIZE, SIZE), np.float32) * 0.16
    write_maps("candy", "gummy_berry", base, h, r, strength=1.8)


# ---------------------------------------------------------------------------
# Frostgate surfaces
# ---------------------------------------------------------------------------
def glacial_ice_source():
    xx, yy = coord()
    deep = spectral_noise(SIZE, 701, 2.3)
    mid = spectral_noise(SIZE, 702, 1.7)
    fine = spectral_noise(SIZE, 703, 0.9)
    # Ridged noise makes long branching frost seams and pressure cracks.
    rid1 = 1 - np.abs(spectral_noise(SIZE, 704, 1.8, aspect=(1.8, 0.7)) * 2 - 1)
    rid2 = 1 - np.abs(spectral_noise(SIZE, 705, 1.5, aspect=(0.65, 2.0)) * 2 - 1)
    vein = np.maximum(smoothstep(0.86, 0.995, rid1), smoothstep(0.91, 0.997, rid2) * 0.7)
    cloud = smoothstep(0.55, 0.9, spectral_noise(SIZE, 706, 2.1))
    base = mix(solid("#123a5c"), solid("#3c8bb6"), smoothstep(0.15, 0.82, deep + 0.25 * (mid - 0.5))[..., None])
    base = mix(base, solid("#91d8e8"), (cloud * 0.42)[..., None])
    base = mix(base, solid("#d9f6fb"), (vein * 0.82)[..., None])
    base *= (0.9 + 0.2 * fine[..., None])
    h = 0.45 + 0.28 * mid + 0.18 * deep - 0.20 * vein + 0.10 * fine
    Image.fromarray(np.uint8(clamp01(base) * 255), "RGB").save(TEX / "glacial_ice_source.png")
    big = Image.fromarray(np.uint8(clamp01(base) * 255), "RGB").resize((2048, 2048), Image.LANCZOS)
    cpath = Path(r"F:\AI\ComfyUI\ComfyUI_windows_portable\ComfyUI\input\atlas_glacial_ice.png")
    cpath.parent.mkdir(parents=True, exist_ok=True)
    big.save(cpath)


def glacial_fallback():
    xx, yy = coord()
    deep = spectral_noise(SIZE, 711, 2.3)
    mid = spectral_noise(SIZE, 712, 1.7)
    fine = spectral_noise(SIZE, 713, 0.9)
    rid1 = 1 - np.abs(spectral_noise(SIZE, 714, 1.7, aspect=(1.7, 0.7)) * 2 - 1)
    vein = smoothstep(0.84, 0.995, rid1)
    cloud = smoothstep(0.55, 0.9, spectral_noise(SIZE, 716, 2.1))
    base = mix(solid("#103653"), solid("#3d91b6"), smoothstep(0.15, 0.82, deep)[..., None])
    base = mix(base, solid("#8ad1e5"), (cloud * 0.45)[..., None])
    base = mix(base, solid("#d9f6fb"), (vein * 0.8)[..., None])
    base *= (0.9 + 0.2 * fine[..., None])
    h = 0.45 + 0.3 * mid + 0.16 * deep - 0.16 * vein + 0.08 * fine
    write_maps("ice", "glacial_ice", base, h, clamp01(0.20 + 0.22 * mid + 0.08 * cloud), strength=5.5)


def rime_snow():
    wind = spectral_noise(SIZE, 801, 2.2, aspect=(0.55, 2.2))
    mid = spectral_noise(SIZE, 802, 1.5)
    fine = spectral_noise(SIZE, 803, 0.65)
    sparkle = smoothstep(0.93, 0.985, spectral_noise(SIZE, 804, 0.35))
    h = 0.42 + 0.30 * wind + 0.16 * mid + 0.10 * fine
    base = mix(solid("#b8cee2"), solid("#f3f8ff"), smoothstep(0.15, 0.88, wind + 0.22 * mid)[..., None])
    base = mix(base, solid("#ffffff"), (sparkle * 0.65)[..., None])
    base *= (0.95 + 0.07 * fine[..., None])
    write_maps("ice", "rime_snow", base, h, clamp01(0.70 + 0.18 * (mid - 0.5)), strength=4.0)


def ice_ashlar():
    masonry("ice", "ancient_ice_ashlar", rows=7, cols=3, seed=901,
            palette=["#356c90", "#3d83a8", "#2c5e83", "#4797b7", "#336f93", "#559ec0"],
            mortar_color="#173b58", frost_color="#d3f1f8", mortar_width=0.014,
            rough=(0.20, 0.52), warp=0.028, noise_amt=0.08)


def frozen_bronze():
    pitting = spectral_noise(SIZE, 950, 1.5)
    fine = spectral_noise(SIZE, 951, 0.7)
    streaks = spectral_noise(SIZE, 952, 1.8, aspect=(0.3, 3.0))
    frost = smoothstep(0.65, 0.9, spectral_noise(SIZE, 953, 2.2))
    h = 0.44 + 0.20 * pitting + 0.12 * fine - 0.10 * (fine < 0.3)
    base = mix(solid("#13222f"), solid("#36556a"), smoothstep(0.15, 0.85, streaks)[..., None])
    base = mix(base, solid("#7ea4b0"), (frost * 0.62)[..., None])
    r = clamp01(0.32 + 0.22 * pitting + 0.16 * frost)
    write_maps("ice", "frozen_bronze", base, h, r, strength=4.5)
    # glTF metalness is a constant factor; the runtime preserves it.


def run_all():
    TEX.mkdir(parents=True, exist_ok=True)
    plaster()
    timber("cottage", "oak_heartwood")
    timber("cottage", "door_ruby_oak", red_paint=True)
    timber("candy", "chocolate_wood", dark_choc=True)
    slate_grain()
    fieldstone()
    wafer()
    frosting(stem="frosting_cream", tint="#f4e9d9", shade="#d8bfae", highlight="#fffaf0", ridges=6)
    frosting(stem="frosting_rose", tint="#f7b4c7", shade="#d66f94", highlight="#ffe6ee", ridges=6)
    frosting(stem="frosting_mint", tint="#a9e6d1", shade="#4eb59b", highlight="#e7fff6", ridges=6)
    frosting(stem="frosting_lilac", tint="#cdb5ef", shade="#8b65bc", highlight="#f4eaff", ridges=6)
    candy_thread()
    gummy()
    glacial_ice_source()
    glacial_fallback()
    rime_snow()
    ice_ashlar()
    frozen_bronze()
    print("textures written to", TEX)


if __name__ == "__main__":
    run_all()
