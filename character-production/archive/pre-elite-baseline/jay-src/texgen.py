"""Tileable PBR texture generator for Jay / Marshall Lee (Pillow + numpy).

Run: python texgen.py   (bundled python)
Outputs JPG base colour, tangent-space normal and roughness maps to ./textures.
"""
from __future__ import annotations
import math
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "textures")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(117)
N = 1024
y, x = np.mgrid[0:N, 0:N].astype(np.float32)
u = x / N
v = y / N


def save_rgb(name, arr):
    arr = np.clip(arr, 0, 1)
    Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGB").save(
        os.path.join(OUT, name), quality=93, subsampling=0)


def save_gray(name, arr):
    arr = np.clip(arr, 0, 1)
    Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(OUT, name))


def normal_from_height(h, strength=2.0, blur=0.0):
    """Tileable normal map from scalar height (0..1)."""
    if blur > 0:
        im = Image.fromarray((np.clip(h, 0, 1) * 65535).astype(np.uint16).astype(np.int32), "I")
        # simple periodic gaussian blur via FFT
        H = np.fft.fft2(h)
        ky = np.fft.fftfreq(N)[:, None]
        kx = np.fft.fftfreq(N)[None, :]
        H *= np.exp(-2 * (math.pi ** 2) * (blur ** 2) * (kx ** 2 + ky ** 2))
        h = np.real(np.fft.ifft2(H))
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx = -dx * strength * 40.0
    ny = -dy * strength * 40.0
    nz = np.ones_like(nx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([(nx / l) * .5 + .5, (ny / l) * .5 + .5, (nz / l) * .5 + .5], -1)


def tile_noise(scale_x, scale_y, seed=0, octaves=4):
    r = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    amp = 1.0
    tot = 0.0
    for o in range(octaves):
        sx = max(1, int(scale_x * (2 ** o)))
        sy = max(1, int(scale_y * (2 ** o)))
        g = r.random((sy, sx)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8), "L").resize((N, N), Image.BICUBIC)
        out += np.asarray(im, np.float32) / 255.0 * amp
        tot += amp
        amp *= .5
    return out / tot


def smoothstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def periodic_gauss(c, s):
    d = np.abs(x / N - c)
    d = np.minimum(d, 1 - d)
    return np.exp(-0.5 * (d / s) ** 2)


def periodic_gauss_v(c, s):
    d = np.abs(y / N - c)
    d = np.minimum(d, 1 - d)
    return np.exp(-0.5 * (d / s) ** 2)


# ----------------------------------------------------------------------------
# 1. Red / charcoal tartan plaid (shirt)
# ----------------------------------------------------------------------------
def gen_plaid():
    # main colour
    base = np.zeros((N, N, 3), np.float32)
    red = np.array([0.60, 0.075, 0.065], np.float32)
    red_dark = np.array([0.30, 0.035, 0.04], np.float32)
    char = np.array([0.055, 0.052, 0.060], np.float32)
    cream = np.array([0.80, 0.72, 0.58], np.float32)
    ms = 1.0 - periodic_gauss_v(0.50, 0.115)  # horizontal charcoal band through middle
    mt = 1.0 - periodic_gauss(0.50, 0.115)
    # build woven tartan: multiply-like layering
    def lay(m, color, strength):
        nonlocal base_col
        a = (m * strength)[..., None]
        return base_col * (1 - a) + color * a
    base_col = np.ones((N, N, 3), np.float32) * red
    # subtle red twill shade
    tw = 0.5 + 0.5 * np.sin(2 * math.pi * (4 * (x + y) / N))
    base_col *= (0.88 + 0.12 * tw)[..., None]
    # charcoal wide bands (both directions) blended with twill
    damp = lambda m, col, s: (m * s)[..., None]
    base_col = base_col * (1 - damp(mt, None, .80)) + char * damp(mt, None, .80)
    base_col = base_col * (1 - damp(ms, None, .42)) + char * damp(ms, None, .42)
    # dark red guard stripes
    for c in (0.335, 0.665):
        g = (periodic_gauss(c, 0.012) + periodic_gauss_v(c, 0.012))
        a = np.clip(g, 0, 1)[..., None] * .85
        base_col = base_col * (1 - a) + red_dark * a
    # cream thin lines
    cream_m = np.zeros((N, N), np.float32)
    for c in (0.27, 0.73):
        cream_m += periodic_gauss(c, 0.0035) + periodic_gauss_v(c, 0.0035)
    for c in (0.385, 0.615):
        cream_m += 0.8 * (periodic_gauss(c, 0.0022) + periodic_gauss_v(c, 0.0022))
    a = np.clip(cream_m, 0, 1)[..., None] * .86
    base_col = base_col * (1 - a) + cream * a
    # yarn / fibre variation
    fib = (tile_noise(8, 520, 11, 3) * .10 + tile_noise(520, 8, 12, 3) * .10 - .10)
    base_col *= (1.0 + fib[..., None])
    # diagonal twill texture
    weave = 0.5 + 0.5 * np.sin(2 * math.pi * 190 * (x + y) / N)
    base_col *= (0.93 + 0.07 * weave)[..., None]
    save_rgb("plaid_base.jpg", base_col)
    h = (weave * .35 + tile_noise(5, 620, 3, 2) * .25 + tile_noise(620, 5, 4, 2) * .25
         + np.clip(cream_m, 0, 1) * .25 + np.clip(mt + ms, 0, 1) * .08)
    save_rgb("plaid_normal.jpg", normal_from_height(h, 0.55))
    rough = 0.72 + fib * .6 + tile_noise(40, 40, 7, 3) * .15
    save_gray("plaid_rough.jpg", rough)


# ----------------------------------------------------------------------------
# 2. Faded indigo denim
# ----------------------------------------------------------------------------
def gen_denim():
    # diagonal twill ribs, fine yarn irregularity, slub horizontal threads
    warp = 0.5 + 0.5 * np.sin(2 * math.pi * 240 * (x + 0.5 * y) / N)
    weft = 0.5 + 0.5 * np.sin(2 * math.pi * 210 * y / N)
    rib = np.sin(2 * math.pi * 230 * (x * 1.0 + y * 0.28) / N)
    slub = tile_noise(3, 420, 21, 3)
    slub2 = tile_noise(420, 3, 22, 3)
    cloud = tile_noise(5, 5, 23, 5)
    indigo = np.array([0.115, 0.205, 0.385], np.float32)
    light = np.array([0.40, 0.53, 0.68], np.float32)
    white = np.array([0.78, 0.82, 0.86], np.float32)
    f = np.clip(0.50 * (warp - .5) + 0.35 * (slub - .5) + 0.35 * (cloud - .5) + 0.18 * (weft - .5), -0.5, 0.5)
    col = indigo[None, None, :] + (light - indigo)[None, None, :] * np.clip(f + .28, 0, 1)[..., None]
    # abrasion / whisker lightening
    abr = smoothstep(0.62, 0.86, cloud) * 0.45 + smoothstep(0.68, 0.9, slub * .6 + slub2 * .4) * 0.22
    col = col * (1 - abr[..., None]) + white * abr[..., None]
    dark = 0.86 + 0.14 * (0.5 + 0.5 * rib)
    col *= dark[..., None]
    save_rgb("denim_base.jpg", col)
    h = 0.55 * (0.5 + 0.5 * rib) + 0.25 * slub + 0.20 * weft + 0.10 * slub2
    save_rgb("denim_normal.jpg", normal_from_height(h, 0.60))
    rough = 0.78 + (cloud - .5) * .18 + (slub - .5) * .12
    save_gray("denim_rough.jpg", rough)


# ----------------------------------------------------------------------------
# 3. Skin micro detail (very low contrast, tileable)
# ----------------------------------------------------------------------------
def gen_skin():
    n1 = tile_noise(12, 12, 31, 4)
    n2 = tile_noise(90, 90, 32, 3)
    pores = tile_noise(220, 220, 33, 1)
    base = np.array([0.86, 0.635, 0.52], np.float32)
    warm = np.array([0.88, 0.56, 0.46], np.float32)
    col = base[None, None, :] * (0.955 + 0.075 * n1[..., None]) + (warm - base)[None, None, :] * (0.35 * (n2[..., None] - .5))
    save_rgb("skin_base.jpg", col)
    h = 0.45 * n2 + 0.35 * pores + 0.2 * n1
    save_rgb("skin_normal.jpg", normal_from_height(h, 0.22))


# ----------------------------------------------------------------------------
# 4. Dark hair strands (vertical)
# ----------------------------------------------------------------------------
def gen_hair():
    r = np.random.default_rng(41)
    streak = np.zeros((N, N), np.float32)
    for i in range(220):
        cx = r.random()
        sig = r.uniform(0.0008, 0.003)
        amp = r.uniform(0.25, 1.0)
        streak += amp * periodic_gauss(cx, sig) * (0.8 + 0.2 * np.sin(2 * math.pi * (r.uniform(1, 3) * v) + r.uniform(0, 6)))
    streak = np.clip(streak / 2.2, 0, 1)
    fine = tile_noise(400, 4, 42, 2)
    base = np.array([0.022, 0.018, 0.021], np.float32)
    hi = np.array([0.22, 0.15, 0.11], np.float32)
    col = base[None, None, :] + (hi - base)[None, None, :] * (streak * 0.65 + fine * 0.2)[..., None]
    save_rgb("hair_base.jpg", col)
    save_rgb("hair_normal.jpg", normal_from_height(streak * .7 + fine * .3, 0.7))
    save_gray("hair_rough.jpg", 0.34 + 0.25 * streak + 0.1 * fine)


# ----------------------------------------------------------------------------
# 5. Crimson / charcoal figured wood for the axe-bass
# ----------------------------------------------------------------------------
def gen_wood():
    # warped ring grain, tileable-ish noise
    warp = (tile_noise(4, 10, 51, 4) - .5) * 0.35
    grain = 0.5 + 0.5 * np.sin(2 * math.pi * (14 * (u + 0.0) + warp * 3 + 0.35 * np.sin(2 * math.pi * (v * 2 + u))))
    fine = tile_noise(160, 6, 52, 3)
    hi = np.array([0.38, 0.035, 0.045], np.float32)
    lo = np.array([0.075, 0.012, 0.018], np.float32)
    t = np.clip(grain * .72 + fine * .38 - .05, 0, 1)
    col = lo[None, None, :] + (hi - lo)[None, None, :] * t[..., None]
    # dark charcoal smoky figure bands
    smoke = smoothstep(0.55, 0.8, tile_noise(3, 8, 53, 3))
    col = col * (1 - smoke[..., None] * .62)
    save_rgb("wood_base.jpg", col)
    save_rgb("wood_normal.jpg", normal_from_height(grain * .55 + fine * .45, 0.42))
    save_gray("wood_rough.jpg", 0.26 + 0.24 * fine + 0.12 * grain)


# ----------------------------------------------------------------------------
# 6. Cream pearloid pickguard, woven strap, leather grain
# ----------------------------------------------------------------------------
def gen_misc():
    sw = np.sin(2 * math.pi * (7 * u + 9 * v + 0.6 * np.sin(2 * math.pi * (5 * u - 3 * v)))) * np.sin(2 * math.pi * (11 * v - 6 * u))
    pearl = 0.5 + 0.5 * sw
    n = tile_noise(70, 70, 61, 4)
    cream = np.array([0.87, 0.79, 0.63], np.float32)
    col = cream[None, None, :] * (0.86 + 0.15 * pearl[..., None] + 0.06 * n[..., None] - 0.03)
    col[..., 2] *= 0.97
    save_rgb("pearl_base.jpg", col)
    save_gray("pearl_rough.jpg", 0.14 + 0.12 * n)

    # woven guitar strap: charcoal with crimson bat / diamond motifs
    yv = v
    motif = ((np.abs(((u * 8) % 1) - .5) + 0.55 * np.abs(((v * 4) % 1) - .5)) < 0.36).astype(np.float32)
    stripe = (periodic_gauss_v(0.5, 0.02) > .3).astype(np.float32)
    wv = 0.5 + 0.5 * np.sin(2 * math.pi * 180 * (u + v) / N)
    c0 = np.array([0.045, 0.03, 0.035], np.float32)
    c1 = np.array([0.58, 0.055, 0.065], np.float32)
    col = c0[None, None, :] + (c1 - c0)[None, None, :] * (motif * .92)[..., None]
    col = col * (0.84 + 0.20 * wv[..., None])
    save_rgb("strap_base.jpg", col)
    save_rgb("strap_normal.jpg", normal_from_height(wv * .8 + motif * .2, 0.6))

    # leather grain (neutral gray, tinted by material)
    l1 = tile_noise(30, 30, 71, 4)
    l2 = tile_noise(160, 160, 72, 2)
    save_rgb("leather_normal.jpg", normal_from_height(l1 * .5 + l2 * .5, 0.5))
    save_gray("leather_rough.jpg", 0.42 + 0.2 * l1 + 0.08 * l2)


def main():
    gen_plaid()
    gen_denim()
    gen_skin()
    gen_hair()
    gen_wood()
    gen_misc()
    print("textures written to", OUT)


if __name__ == "__main__":
    main()
