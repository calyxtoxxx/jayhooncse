"""Grass Lands Phase 3 repair: procedural PBR sets for the swamp kit, rocks and banner.

Run with the host Python (Pillow + NumPy):
  python atlas/benchmark/phase3/scripts/grass_repair_textures.py
Outputs registered basecolour / normal / roughness maps (<=1024) into
atlas/benchmark/textures/phase3_grass_swamp/.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]            # atlas/benchmark
OUT = ROOT / "textures" / "phase3_grass_swamp"
OUT.mkdir(parents=True, exist_ok=True)
SIZE = 1024


def clamp01(a):
    return np.clip(a, 0.0, 1.0)


def smoothstep(a, b, x):
    t = clamp01((x - a) / (b - a + 1e-9))
    return t * t * (3.0 - 2.0 * t)


def norm01(a):
    lo, hi = float(a.min()), float(a.max())
    return (a - lo) / (hi - lo + 1e-9)


def spectral(size, seed, beta=2.0, aspect=(1.0, 1.0), min_cut=0.0):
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
    return norm01(np.fft.ifft2(amp * np.exp(1j * phase)).real)


def gblur(a, radius):
    im = Image.fromarray(np.uint8(clamp01(a) * 255))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255.0


def normal_map(h, strength=4.0):
    h = h - float(h.mean())
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return (np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5).astype(np.float32)


def save_set(stem, base, rough, height, nstrength=5.0, normal=None):
    """base: HxWx3 float, rough: HxW float."""
    Image.fromarray(np.uint8(clamp01(base) * 255)).save(OUT / f"{stem}_basecolor.png")
    Image.fromarray(np.uint8(clamp01(rough) * 255)).save(OUT / f"{stem}_roughness.png")
    if normal is None:
        normal = normal_map(height, nstrength)
    Image.fromarray(np.uint8(clamp01(normal) * 255)).save(OUT / f"{stem}_normal.png")
    print("texture", stem, flush=True)


def colorize(t, c0, c1):
    c0, c1 = np.array(c0, np.float32), np.array(c1, np.float32)
    return c0[None, None, :] + (c1 - c0)[None, None, :] * t[..., None]


# ---------------------------------------------------------------------------
# weathered bog planks: long silver-grey boards, deep grain, knots, algae
# ---------------------------------------------------------------------------
def make_boards():
    s = SIZE
    yy = np.linspace(0, 1, s, endpoint=False)[:, None]
    xx = np.linspace(0, 1, s, endpoint=False)[None, :]
    # 8 planks across V with staggered butt joints
    nplank = 8
    plank_id = np.floor(yy * nplank).astype(int)
    fv = yy * nplank - plank_id
    grain = spectral(s, 11, beta=1.9, aspect=(1.0, 7.0))
    grain = np.roll(grain, 0, axis=0)
    fine = spectral(s, 12, beta=1.2, aspect=(1.0, 16.0))
    knots = spectral(s, 13, beta=2.6, aspect=(1.0, 3.0))
    h = 0.55 * grain + 0.3 * fine + 0.15 * np.sin((fv + 0.06 * grain) * math.tau * 3.0)
    gap = smoothstep(0.0, 0.045, fv) * smoothstep(0.0, 0.045, 1.0 - fv)
    # butt joints per plank, varying positions
    rng = np.random.default_rng(5)
    joint = np.ones((s, s), np.float32)
    for pid in range(nplank):
        for j in range(2):
            u = (pid * 0.37 + j * 0.5 + rng.uniform(-0.07, 0.07)) % 1.0
            d = np.abs(xx - u)
            d = np.minimum(d, 1.0 - d)
            joint = np.where(plank_id == pid, np.minimum(joint, smoothstep(0.0, 0.005, d)), joint)
    h = (h - 0.25) * 0.55 + 0.55
    h = h * (0.55 + 0.45 * gap) * (0.55 + 0.45 * joint)
    # streaks along length
    streak = gblur(np.tile(rng.uniform(0, 1, (s, 1)).astype(np.float32), (1, s)), 1.5)
    streak = np.roll(streak, 0, axis=0)
    tone = 0.45 + 0.28 * (streak - 0.5) + 0.22 * (grain - 0.5) + 0.08 * (fine - 0.5)
    tone = np.clip(tone, 0.0, 1.0)
    base = colorize(tone, (0.23, 0.20, 0.16), (0.60, 0.54, 0.44))
    # algae green-grey patches
    algae = smoothstep(0.52, 0.72, spectral(s, 21, beta=2.4)) * smoothstep(0.1, 0.5, 1 - fv)
    base = base * (1 - 0.45 * algae[..., None]) + np.array((0.20, 0.27, 0.16), np.float32) * 0.45 * algae[..., None]
    # dark gaps
    base *= (0.35 + 0.65 * gap[..., None]) * (0.45 + 0.55 * joint[..., None])
    save_set("bog_planks", base, 0.72 + 0.2 * (1 - gap), h, nstrength=7.0)


# ---------------------------------------------------------------------------
# hemp/hemp rope: diagonal twisted strands (tileable)
# ---------------------------------------------------------------------------
def make_rope():
    s = SIZE
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) / s
    a = xx * 16 + yy * 2
    b = yy * 16 - xx * 2
    strand = 0.5 + 0.5 * np.sin(a * math.tau)
    fibre = spectral(s, 31, beta=1.4, aspect=(6.0, 1.0))
    h = 0.65 * strand + 0.35 * fibre
    tone = clamp01(0.30 + 0.42 * strand + 0.28 * (fibre - 0.5))
    base = colorize(tone, (0.17, 0.13, 0.08), (0.68, 0.55, 0.34))
    save_set("bog_rope", base, 0.86 + 0.1 * (1 - strand), h, nstrength=6.0)


# ---------------------------------------------------------------------------
# marsh water: tea-dark teal with soft ripples
# ---------------------------------------------------------------------------
def make_water():
    s = SIZE
    ripple = spectral(s, 41, beta=1.6, aspect=(1.0, 1.0))
    ripple = gblur(ripple, 1.0)
    f2 = spectral(s, 42, beta=2.0)
    h = 0.75 * ripple + 0.25 * f2
    tone = norm01(h)
    base = colorize(tone, (0.070, 0.170, 0.150), (0.300, 0.470, 0.400))
    # warm shallow tea tint mottles
    tea = smoothstep(0.55, 0.8, spectral(s, 43, beta=2.6))
    base = base * (1 - 0.22 * tea[..., None]) + np.array((0.30, 0.25, 0.10), np.float32) * 0.22 * tea[..., None]
    save_set("bog_water", base, 0.06 + 0.08 * tone, h, nstrength=6.5)


# ---------------------------------------------------------------------------
# wet moss / lichen
# ---------------------------------------------------------------------------
def make_moss():
    s = SIZE
    n1 = spectral(s, 51, beta=1.5, min_cut=0.015)
    n2 = spectral(s, 52, beta=1.1, min_cut=0.05)
    n3 = spectral(s, 53, beta=2.4)
    h = 0.45 * n1 + 0.4 * n2 + 0.15 * n3
    base = colorize(norm01(0.6 * n2 + 0.4 * n3), (0.075, 0.16, 0.045), (0.42, 0.52, 0.16))
    dry = smoothstep(0.58, 0.82, n3)
    base = base * (1 - 0.4 * dry[..., None]) + np.array((0.48, 0.44, 0.18), np.float32) * 0.4 * dry[..., None]
    save_set("bog_moss", base, 0.88 + 0.1 * n1, h, nstrength=7.5)


# ---------------------------------------------------------------------------
# wet bog bark / weathered hardwood
# ---------------------------------------------------------------------------
def make_bark():
    s = SIZE
    rng = np.random.default_rng(61)
    ridge = spectral(s, 62, beta=1.7, aspect=(1.0, 4.0), min_cut=0.008)
    ridge2 = spectral(s, 63, beta=1.3, aspect=(1.0, 9.0), min_cut=0.03)
    furrow = np.abs(ridge - 0.5) * 2.0
    h = clamp01(0.6 * furrow + 0.4 * ridge2)
    tone = clamp01(0.20 + 0.55 * furrow + 0.25 * (ridge2 - 0.5))
    base = colorize(tone, (0.075, 0.06, 0.045), (0.40, 0.33, 0.24))
    moss = smoothstep(0.56, 0.8, spectral(s, 64, beta=2.2)) * smoothstep(0.2, 0.6, ridge)
    base = base * (1 - 0.55 * moss[..., None]) + np.array((0.16, 0.24, 0.085), np.float32) * 0.55 * moss[..., None]
    save_set("bog_bark", base, 0.86 + 0.1 * (1 - furrow), h, nstrength=8.0)


# ---------------------------------------------------------------------------
# woven festival cloth: olive green melton with a gold leaf-band stripe
# ---------------------------------------------------------------------------
def weave(s, seed):
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) / s
    wu = 64
    p = (0.5 + 0.5 * np.sin(xx * wu * math.tau)) * (0.5 + 0.5 * np.sin(yy * wu * math.tau))
    t = (np.sin(xx * wu * math.tau) * 0.5 + 0.5) * (np.sin(yy * wu * math.tau + (xx * wu).astype(int) * math.pi) * 0.5 + 0.5)
    return clamp01(0.6 * t + 0.4 * p)


def leaf_mask(s, cx, cy, ang, length, width):
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) / s
    dx, dy = xx - cx, yy - cy
    ca, sa = math.cos(ang), math.sin(ang)
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    prof = clamp01(np.sin(clamp01((u / length + 0.5)) * math.pi))
    m = (np.abs(v) < width * prof ** 0.8) & (np.abs(u) < length * 0.5)
    return m.astype(np.float32)


def make_cloth(stem, c_dark, c_light, gold=False, seed=71):
    s = SIZE
    wv = weave(s, seed)
    fuzz = spectral(s, seed + 1, beta=1.8, min_cut=0.01)
    shade = clamp01(0.5 + 0.35 * (fuzz - 0.5) + 0.25 * (wv - 0.5))
    base = colorize(shade, c_dark, c_light)
    h = 0.6 * wv + 0.4 * fuzz
    if gold:
        # embroidered leaf sprigs & lozenges arranged tileably in a vertical band
        mask = np.zeros((s, s), np.float32)
        rng = np.random.default_rng(seed)
        for gx in range(4):
            for gy in range(2):
                cx = (gx + 0.5) / 4 + (0.25 if gy else 0.0)
                cy = (gy + 0.5) / 2
                for k, ang in enumerate((-0.8, 0.0, 0.8)):
                    mask = np.maximum(mask, leaf_mask(s, cx + 0.035 * (k - 1), cy, ang, 0.20, 0.035))
                mask = np.maximum(mask, leaf_mask(s, cx, cy, 0.0, 0.05, 0.16))
                # wrap around edges
                for ox in (-1, 0, 1):
                    mask = np.maximum(mask, np.roll(leaf_mask(s, cx + ox, cy, 0.0, 0.045, 0.045), 0, axis=0))
        mask = gblur(mask, 0.8)
        gold_c = colorize(clamp01(0.45 + 0.4 * (wv - 0.5) + 0.3 * (fuzz - 0.5)),
                          (0.50, 0.30, 0.06), (0.98, 0.74, 0.24))
        base = base * (1 - mask[..., None]) + gold_c * mask[..., None]
        h = h + 0.45 * mask
    save_set(stem, base, 0.86 - (0.22 * (mask if gold else 0)) + 0.05 * wv, h, nstrength=4.5)


# ---------------------------------------------------------------------------
# damp limestone / fieldstone for rocks & well accent
# ---------------------------------------------------------------------------
def make_stone():
    s = SIZE
    n1 = spectral(s, 81, beta=2.2)
    n2 = spectral(s, 82, beta=1.4, min_cut=0.01)
    n3 = spectral(s, 83, beta=1.0, min_cut=0.05)
    cr = np.abs(n2 - 0.5) * 2
    h = clamp01(0.45 * n1 + 0.3 * cr + 0.25 * n3)
    tone = clamp01(0.2 + 0.45 * n1 + 0.4 * (n3 - 0.5))
    base = colorize(tone, (0.16, 0.16, 0.14), (0.58, 0.55, 0.48))
    lichen = smoothstep(0.60, 0.78, spectral(s, 84, beta=2.0))
    base = base * (1 - 0.4 * lichen[..., None]) + np.array((0.52, 0.52, 0.36), np.float32) * 0.4 * lichen[..., None]
    damp = smoothstep(0.48, 0.72, spectral(s, 85, beta=2.6))
    base = base * (1 - 0.35 * damp[..., None]) + np.array((0.12, 0.22, 0.10), np.float32) * 0.35 * damp[..., None]
    save_set("bog_stone", base, 0.78 + 0.16 * (1 - damp), h, nstrength=6.5)


if __name__ == "__main__":
    make_boards()
    make_rope()
    make_water()
    make_moss()
    make_bark()
    make_cloth("festival_green", (0.055, 0.14, 0.045), (0.24, 0.40, 0.12), seed=71)
    make_cloth("festival_gold", (0.40, 0.26, 0.07), (0.86, 0.66, 0.26), gold=True, seed=91)
    make_stone()
