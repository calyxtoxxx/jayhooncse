"""Phase 3 Forest/Pool repair: authored compact PBR texture sets (<=1024).

Run with host python (Pillow + NumPy):
  python forest_pool_make_textures.py
Outputs to atlas/benchmark/textures/phase3_forest_pool/.
"""
from __future__ import annotations
import math
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "textures" / "phase3_forest_pool"
OUT.mkdir(parents=True, exist_ok=True)


def fbm(shape, beta, seed, aniso=(1.0, 1.0)):
    """Periodic spectral noise, normalised 0..1. aniso stretches frequency axes."""
    rng = np.random.default_rng(seed)
    h, w = shape
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[1]
    fx = np.fft.rfftfreq(w)[None, :] * w * aniso[0]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    amp = f ** (-beta / 2.0)
    amp[0, 0] = 0.0
    spec = (rng.normal(size=(h, w // 2 + 1)) + 1j * rng.normal(size=(h, w // 2 + 1))) * amp
    n = np.fft.irfft2(spec, s=(h, w))
    n -= n.min()
    n /= max(n.max(), 1e-9)
    return n


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = t[..., None] if t.ndim == 2 else t
    return a * (1 - t) + b * t


def colour(stops, t):
    """Piecewise linear colour ramp; stops list of (pos, (r,g,b) 0..255)."""
    out = np.zeros(t.shape + (3,), dtype=np.float64)
    for (p0, c0), (p1, c1) in zip(stops[:-1], stops[1:]):
        w = np.clip((t - p0) / (p1 - p0), 0, 1)
        sel = (t >= p0) & (t <= p1)
        for k in range(3):
            out[..., k] = np.where(sel, c0[k] * (1 - w) + c1[k] * w, out[..., k])
    out[t <= stops[0][0]] = stops[0][1]
    out[t >= stops[-1][0]] = stops[-1][1]
    return out / 255.0


def normal_from_height(h, strength=2.0):
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * strength
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / ln, ny / ln, nz / ln], axis=-1) * 0.5 + 0.5


def save(name, rgb, rough=None, height=None, nstrength=2.0):
    a = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(a, "RGB").save(OUT / f"{name}_basecolor.png", optimize=True)
    if rough is not None:
        r = (np.clip(rough, 0, 1) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(r, "L").save(OUT / f"{name}_roughness.png", optimize=True)
    if height is not None:
        n = (normal_from_height(height, nstrength) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(n, "RGB").save(OUT / f"{name}_normal.png", optimize=True)
    print("wrote", name, [(p.name, p.stat().st_size) for p in OUT.glob(name + "*")], flush=True)


# ---------------------------------------------------------------------------
# 1. Weathered silver-grey jetty timber, grain running along V, cracks, rust.
# ---------------------------------------------------------------------------
N = 1024
yy, xx = np.mgrid[0:N, 0:N].astype(np.float64) / N
warp = fbm((N, N), 2.4, 11, aniso=(0.55, 1.6))
# stretch grain: low frequency across U, long features along V
grain_fine = fbm((N, N), 1.1, 12, aniso=(0.18, 1.0))
grain_med = fbm((N, N), 2.0, 13, aniso=(0.30, 1.25))
grain = 0.55 * grain_fine + 0.45 * grain_med
grain = np.clip((grain - 0.5) * 1.7 + 0.5 + 0.10 * (warp - 0.5), 0, 1)
# growth rings: warped stripes along V
u_w = xx + 0.055 * np.sin(yy * math.tau * 1.0 + warp * 5.0) + 0.03 * (grain_med - 0.5)
rings = 0.5 + 0.5 * np.sin((u_w * 38.0 + 3.2 * grain_med) * math.tau / 2.0)
rings = rings ** 2.2
# longitudinal drying cracks (dark narrow valleys)
crack_src = fbm((N, N), 2.7, 14, aniso=(0.12, 1.7))
cracks = 1.0 - smoothstep(0.018, 0.060, np.abs(crack_src - 0.5))
cracks *= smoothstep(0.25, 0.55, fbm((N, N), 2.0, 15, aniso=(1.2, 0.4)))
# end-grain knots
knot_src = fbm((N, N), 2.5, 16)
knots = (1 - smoothstep(0.08, 0.20, np.abs(knot_src - 0.57))) * 0.7
col_t = np.clip(0.15 + 0.62 * grain + 0.22 * rings - 0.35 * cracks - 0.28 * knots, 0, 1)
wood = colour([(0.0, (26, 23, 21)), (0.25, (63, 55, 48)), (0.5, (111, 101, 89)),
               (0.74, (154, 145, 130)), (1.0, (196, 190, 175))], col_t)
# cool silver weathering and warm faded patches
weather = fbm((N, N), 2.6, 17)
cool = np.array([0.80, 0.89, 0.96])
wood = wood * (1 - 0.22 * weather[..., None] * cool)
# rust / old tar stains
stain = smoothstep(0.63, 0.82, fbm((N, N), 2.3, 18))
wood = mix(wood, np.array([0.28, 0.17, 0.10]), stain * 0.28)
# frost rime caught in grain ridges
rime = smoothstep(0.52, 0.80, fbm((N, N), 2.1, 19)) * smoothstep(0.45, 0.75, grain)
wood = mix(wood, np.array([0.82, 0.90, 0.96]), rime * 0.34)
height = 0.52 * grain + 0.22 * rings - 0.55 * cracks - 0.22 * knots + 0.1 * weather
rough = np.clip(0.70 + 0.20 * (1 - grain) + 0.12 * rime, 0.45, 0.97)
save("jetty_timber", wood, rough, height, 5.0)
# Normal and roughness are low-frequency masks: keep them at 512 so the GLB
# embeds a compact tangent-space normal map while the base colour stays 1024.
for _stem in ("jetty_timber_normal.png", "jetty_timber_roughness.png"):
    _p = OUT / _stem
    Image.open(_p).resize((512, 512), Image.Resampling.LANCZOS).save(_p, optimize=True)
print("downscaled jetty normal/roughness to 512", flush=True)


# ---------------------------------------------------------------------------
# 2. Lake-ice surface: blue bubblestone ice, white frozen cracks, drift rime.
# ---------------------------------------------------------------------------
N = 1024
n1 = fbm((N, N), 2.8, 31)
n2 = fbm((N, N), 1.9, 32)
n3 = fbm((N, N), 1.0, 33)
# layered blue depth bands
bands = 0.5 + 0.5 * np.sin((n1 * 2.4 + yy * 0.7) * math.tau)
t_ice = np.clip(0.25 + 0.42 * n1 + 0.25 * bands + 0.10 * n2, 0, 1)
ice = colour([(0.0, (9, 39, 67)), (0.3, (21, 77, 112)), (0.55, (48, 124, 156)),
              (0.78, (109, 177, 200)), (1.0, (176, 218, 230))], t_ice)
# cloudy white inclusions
clouds = smoothstep(0.52, 0.80, n2) * smoothstep(0.35, 0.65, n1)
ice = mix(ice, np.array([0.79, 0.90, 0.94]), clouds * 0.62)
# frozen crack network: ridges of ridged noise
def ridges(seed, beta=1.5, aniso=(1, 1)):
    a = fbm((N, N), beta, seed, aniso=aniso)
    return 1 - np.abs(a * 2 - 1)
c1 = smoothstep(0.955, 0.998, ridges(41, 1.5))
c2 = smoothstep(0.965, 0.999, ridges(42, 1.4, (1.4, 0.7)))
crack = np.clip(c1 + 0.6 * c2, 0, 1)
ice = mix(ice, np.array([0.86, 0.95, 0.98]), crack * 0.88)
# dark hairline fractures
d1 = smoothstep(0.985, 0.999, ridges(43, 1.35, (0.8, 1.3)))
darkline = d1 * (1 - crack)
ice = mix(ice, np.array([0.10, 0.33, 0.48]), darkline * 0.55)
# trapped air bubbles: soft tiny pale dots clustered
rng = np.random.default_rng(44)
bub = np.zeros((N, N))
for _ in range(950):
    cx, cy = rng.integers(0, N, 2)
    r = rng.choice([1, 1, 1, 2, 2, 3])
    b = 0.25 + 0.6 * rng.random()
    ys = (np.arange(cy - r, cy + r + 1) % N)
    xs = (np.arange(cx - r, cx + r + 1) % N)
    gy, gx = np.meshgrid(np.arange(-r, r + 1), np.arange(-r, r + 1), indexing="ij")
    g = np.exp(-(gx * gx + gy * gy) / max(0.5, r * r * 0.45))
    ix = np.meshgrid(ys, xs)
    bub[np.ix_(ys, xs)] = np.maximum(bub[np.ix_(ys, xs)], b * g)
bub_mask = (bub > 0.05)[..., None]
ice = np.where(bub_mask, mix(ice, np.array([0.82, 0.93, 0.97]), np.clip(bub * 1.3, 0, 1)), ice)
# wind-blown snow dusting on high spots
snow = smoothstep(0.58, 0.80, fbm((N, N), 2.2, 45)) * smoothstep(0.30, 0.65, n2)
ice = mix(ice, np.array([0.925, 0.965, 0.985]), snow * 0.78)
height = 0.35 * n2 + 0.35 * snow + 0.3 * clouds - 0.25 * crack - 0.3 * darkline + 0.12 * bub
rough = np.clip(0.22 + 0.42 * snow + 0.28 * crack + 0.10 * clouds - 0.05 * n1, 0.08, 0.92)
# Floes are vertex-coloured meshes (no embedded image maps) to stay <1.5 MB.

# ---------------------------------------------------------------------------
# 3. Mossy willow drapery (basecolor only, used on hanging leaf-sheath strands)
# ---------------------------------------------------------------------------
N = 512
a = fbm((N, N), 1.9, 61, aniso=(0.35, 1.5))
b = fbm((N, N), 1.0, 62, aniso=(0.4, 1.0))
a5 = fbm((N, N), 1.9, 61, aniso=(0.35, 1.5))
b5 = fbm((N, N), 1.0, 62, aniso=(0.4, 1.0))
ys5 = (np.arange(N)[:, None] / N + 0 * a5)
t = np.clip(0.48 * a5 + 0.32 * b5 + 0.1 * np.sin(ys5 * math.tau * 6 + a5 * 8) + 0.5, 0, 1)
moss = colour([(0.0, (24, 34, 20)), (0.3, (56, 72, 32)), (0.55, (100, 112, 54)),
               (0.78, (150, 148, 82)), (1.0, (196, 185, 118))], t)
save("willow_moss", moss)
