"""Generate compact 512 px tileable PBR sets for the Phase 3 Ice settlement family.

Run with host Python (Pillow + NumPy). Output: atlas/benchmark/phase3/textures/phase3_ice_settlement/
Every set is basecolor.jpg + roughness.jpg + normal.png so GLBs stay small.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "textures" / "phase3_ice_settlement"
OUT.mkdir(parents=True, exist_ok=True)
N = 512
rng = np.random.default_rng(7319)


def smooth_noise(size, sigma, seed):
    r = np.random.default_rng(seed).normal(0, 1, (size, size)).astype(np.float32)
    f = np.fft.fft2(r)
    ky = np.fft.fftfreq(size)[:, None]
    kx = np.fft.fftfreq(size)[None, :]
    g = np.exp(-2 * (math.pi * sigma) ** 2 * (kx * kx + ky * ky))
    out = np.fft.ifft2(f * g).real
    out = (out - out.mean()) / (out.std() + 1e-6)
    return out


def fbm(size, seed, sigmas=(1.2, 2.6, 5.5, 11.0, 24.0), weights=(0.20, 0.24, 0.24, 0.20, 0.12)):
    acc = np.zeros((size, size), np.float32)
    for i, (s, w) in enumerate(zip(sigmas, weights)):
        acc += w * smooth_noise(size, s, seed + i * 17)
    return acc


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -dx * strength, dy * strength, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    return Image.fromarray(np.uint8(np.clip(n * 0.5 + 0.5, 0, 1) * 255), "RGB")


def save(name, rgb, rough, height, nstrength, normal_sigma=0.0):
    rgb_img = Image.fromarray(np.uint8(np.clip(rgb, 0, 1) * 255), "RGB")
    rgb_img.save(OUT / f"{name}_basecolor.jpg", quality=90, optimize=True)
    r_img = Image.fromarray(np.uint8(np.clip(rough, 0, 1) * 255), "L")
    r_img.save(OUT / f"{name}_roughness.jpg", quality=88, optimize=True)
    normal_from_height(height, nstrength).save(OUT / f"{name}_normal.jpg", quality=93, subsampling=0)
    print("wrote", name, flush=True)


def col(c):
    return np.array(c, np.float32)


def grid():
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
    return x, y


x, y = grid()

# ---------------------------------------------------------------------------
# 1. Packed glacial snow-ice (igloo blocks): frosty blue-white with sediment
#    laminations, hairline cracks and darker compressed ice veins.
# ---------------------------------------------------------------------------
h_base = fbm(N, 101, sigmas=(1.3, 3.2, 8.0, 18.0, 40.0))
lam = np.sin((y * 11.0 + 0.35 * np.sin(x * math.tau * 2) + 0.22 * h_base) * math.tau)
lam2 = np.sin((y * 23.0 + 0.6 * h_base) * math.tau)
cloud = fbm(N, 171, sigmas=(4.0, 12.0, 28.0), weights=(0.3, 0.4, 0.3))
mix = np.clip(0.5 + 0.30 * h_base + 0.12 * lam, 0, 1)
c_lo, c_mid, c_hi = col((0.24, 0.47, 0.66)), col((0.55, 0.77, 0.89)), col((0.87, 0.95, 0.985))
rgb = np.where(mix[..., None] < 0.5, c_lo + (c_mid - c_lo) * (mix[..., None] * 2), c_mid + (c_hi - c_mid) * ((mix[..., None] - 0.5) * 2))
rgb = rgb * (0.93 + 0.07 * np.clip(lam2, -1, 1)[..., None]) + 0.045 * np.clip(cloud, -1.4, 1.4)[..., None]
# slush pockets
pocket = np.clip((fbm(N, 222, sigmas=(5.0, 14.0), weights=(0.5, 0.5)) - 0.55) * 2.2, 0, 1)
rgb = rgb * (1 - pocket[..., None] * 0.45) + col((0.72, 0.86, 0.94)) * pocket[..., None] * 0.45
# cracks drawn on a periodic canvas
crack = Image.new("L", (N, N), 0)
dr = ImageDraw.Draw(crack)
for k in range(26):
    px, py = rng.uniform(0, N), rng.uniform(0, N)
    ang = rng.uniform(0, math.tau)
    for seg in range(int(rng.integers(2, 6))):
        ang += rng.uniform(-0.8, 0.8)
        ln = rng.uniform(14, 60)
        qx, qy = px + math.cos(ang) * ln, py + math.sin(ang) * ln
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                dr.line([(px + ox, py + oy), (qx + ox, qy + oy)], fill=int(rng.uniform(120, 235)), width=1)
        px, py = qx, qy
crack = crack.filter(ImageFilter.GaussianBlur(0.55))
cr = np.asarray(crack, np.float32) / 255.0
rgb = rgb * (1 - 0.55 * cr[..., None]) + col((0.90, 0.97, 1.0)) * 0.55 * cr[..., None]
sw = np.clip(0.62 + 0.26 * h_base - 0.35 * cr, 0.18, 0.92)
save("iglacie_ice", rgb, sw, h_base * 0.6 + lam * 0.25 - cr * 1.2, 6.5)

# ---------------------------------------------------------------------------
# 2. Wind-crusted snow (roof drifts, snow blocks).
# ---------------------------------------------------------------------------
h = fbm(N, 401, sigmas=(1.2, 2.8, 6.5, 14.0, 32.0), weights=(0.16, 0.2, 0.26, 0.24, 0.14))
spark = np.random.default_rng(421).normal(0, 1, (N, N)).astype(np.float32)
crust = np.sin((x * 9 + 0.5 * h + 0.15 * np.sin(y * math.tau * 2)) * math.tau)
rgb = col((0.80, 0.875, 0.93)) + (h * 0.075 + crust * 0.018 + spark * 0.012)[..., None]
shadow = np.clip((fbm(N, 480, sigmas=(9.0, 22.0), weights=(0.55, 0.45)) - 0.25), 0, 1)[..., None]
rgb = rgb * (1 - 0.11 * shadow) + col((0.62, 0.76, 0.90)) * 0.11 * shadow
save("iglacie_snow", rgb, np.clip(0.80 - h * 0.12 + 0.05 * spark, 0.45, 0.98), h + 0.25 * crust, 7.0)

# ---------------------------------------------------------------------------
# 3. Weathered dark driftwood / warm old timber (doors, racks, trestles).
# ---------------------------------------------------------------------------
n1 = fbm(N, 511, sigmas=(0.9, 2.0, 5.0), weights=(0.4, 0.35, 0.25))
# anisotropic grain: stretch noise horizontal
def aniso(seed, sx, sy):
    r = np.random.default_rng(seed).normal(0, 1, (N, N)).astype(np.float32)
    f = np.fft.fft2(r)
    ky = np.fft.fftfreq(N)[:, None]
    kx = np.fft.fftfreq(N)[None, :]
    g = np.exp(-2 * (math.pi * sx) ** 2 * kx * kx - 2 * (math.pi * sy) ** 2 * ky * ky)
    o = np.fft.ifft2(f * g).real
    return (o - o.mean()) / (o.std() + 1e-6)

grain = aniso(555, 18.0, 1.1) * 0.7 + aniso(556, 40.0, 2.2) * 0.3
rings = np.sin((y * 14.0 + 0.35 * grain + 0.2 * np.sin(x * math.tau)) * math.tau)
mix = np.clip(0.48 + 0.24 * grain + 0.15 * rings + 0.10 * n1, 0, 1)
c_dark, c_mid, c_light = col((0.13, 0.075, 0.045)), col((0.34, 0.20, 0.115)), col((0.57, 0.39, 0.24))
rgb = np.where(mix[..., None] < 0.5, c_dark + (c_mid - c_dark) * (mix[..., None] * 2), c_mid + (c_light - c_mid) * ((mix[..., None] - 0.5) * 2))
# frost dust in grooves
frost = np.clip((fbm(N, 577, sigmas=(3.0, 8.0), weights=(0.5, 0.5)) - 0.55) * 1.6, 0, 1)
rgb = rgb * (1 - 0.38 * frost[..., None]) + col((0.78, 0.86, 0.92)) * 0.38 * frost[..., None]
# plank seams every 1/4 along v
seam = np.exp(-((np.abs(((y * 4.0) % 1.0) - 0.5) - 0.5) / 0.012) ** 2)
rgb = rgb * (1 - 0.72 * seam[..., None])
hwood = grain * 0.5 + rings * 0.25 + n1 * 0.2 - seam * 2.2
save("iglacie_wood", rgb, np.clip(0.58 + 0.2 * grain - 0.15 * frost + 0.3 * seam, 0.25, 0.95), hwood, 4.5)

# ---------------------------------------------------------------------------
# 4. Midnight woven cloth (double-sided banners/flags, scarves).
# ---------------------------------------------------------------------------
weave = np.sin((x * 96 + y * 96) * math.tau) * 0.5 + np.sin((x * 96 - y * 96) * math.tau) * 0.5
weft = np.sin((y * 192) * math.tau)
fade = fbm(N, 611, sigmas=(4.0, 12.0, 30.0), weights=(0.3, 0.4, 0.3))
mix = np.clip(0.5 + 0.22 * fade + 0.12 * weave, 0, 1)
c0, c1 = col((0.012, 0.035, 0.10)), col((0.055, 0.16, 0.34))
rgb = c0 + (c1 - c0) * mix[..., None]
rgb += (weave * 0.012 + weft * 0.006)[..., None] * col((0.55, 0.82, 1.0))
# sparse silver-thread pinstripes
pin = np.exp(-((((x * 8.0) % 1.0) - 0.5) / 0.03) ** 2) * 0.5 + np.exp(-((((y * 8.0) % 1.0) - 0.5) / 0.025) ** 2) * 0.32
rgb = rgb + pin[..., None] * col((0.20, 0.34, 0.46)) * (0.6 + 0.4 * fade[..., None])
hcloth = weave * 0.5 + weft * 0.35 + fade * 0.2
save("iglacie_cloth", rgb, np.clip(0.84 + 0.08 * weave - 0.05 * fade, 0.55, 0.97), hcloth, 3.0)

# ---------------------------------------------------------------------------
# 5. Blue-black mountain rock (golem clubs, plinths, flag base).
# ---------------------------------------------------------------------------
hf = fbm(N, 701, sigmas=(1.0, 2.5, 6.0, 14.0, 30.0))
ridge = 1 - np.abs(fbm(N, 733, sigmas=(2.5, 6.0, 14.0), weights=(0.4, 0.35, 0.25)))
mix = np.clip(0.42 + 0.26 * hf + 0.18 * (ridge - 0.6), 0, 1)
c0, c1, c2 = col((0.035, 0.05, 0.075)), col((0.16, 0.20, 0.27)), col((0.42, 0.49, 0.57))
rgb = np.where(mix[..., None] < 0.55, c0 + (c1 - c0) * (mix[..., None] / 0.55), c1 + (c2 - c1) * ((mix[..., None] - 0.55) / 0.45))
speck = np.random.default_rng(711).normal(0, 1, (N, N)).astype(np.float32)
rgb += (speck * 0.022 + 0.03 * np.clip(fbm(N, 744, sigmas=(5.0, 15.0), weights=(0.5, 0.5)), -1, 1))[..., None]
frost = np.clip((fbm(N, 755, sigmas=(2.0, 7.0), weights=(0.5, 0.5)) - 0.5) * 1.3, 0, 1)
rgb = rgb * (1 - 0.55 * frost[..., None]) + col((0.66, 0.79, 0.89)) * 0.55 * frost[..., None]
save("iglacie_rock", rgb, np.clip(0.62 + 0.3 * frost + 0.15 * ridge - 0.12 * hf, 0.25, 0.96), hf * 0.55 + ridge * 0.8, 8.0)

print("ALL DONE ->", OUT)
