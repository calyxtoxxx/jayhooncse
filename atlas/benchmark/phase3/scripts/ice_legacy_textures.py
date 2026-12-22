"""Derive <=1024 JPEG texture sets for the Phase 3 Ice mountain / curtain wall.

Run with the host Python (Pillow + NumPy):
    python ice_legacy_textures.py
Sources are the registered atlas/benchmark/textures/ice sets.  The compact JPEG
copies live in atlas/benchmark/phase3/textures/phase3_ice_legacy so the GLBs
stay inside their delivery budgets.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
SRC = BENCH / "textures" / "ice"
DST = HERE.parent / "textures" / "phase3_ice_legacy"
DST.mkdir(parents=True, exist_ok=True)

SETS = {
    "glacial": "glacial_ai",
    "ashlar": "ancient_ice_ashlar",
    "deep_ice": "glacial_ice",
    "rime_snow": "rime_snow",
    "bronze": "frozen_bronze",
}


def save_jpg(img, path, quality):
    img.convert("RGB").save(path, "JPEG", quality=quality, optimize=True, progressive=False)


for out_stem, src_stem in SETS.items():
    for kind, size, q in (("basecolor", 1024, 88), ("normal", 1024, 92), ("roughness", 512, 84)):
        im = Image.open(SRC / f"{src_stem}_{kind}.png").convert("RGB")
        if kind == "basecolor":
            im = im.resize((size, size), Image.LANCZOS)
        elif kind == "normal":
            im = im.resize((size, size), Image.LANCZOS)
        else:
            im = im.resize((size, size), Image.LANCZOS)
        if kind == "basecolor" and out_stem in ("ashlar", "glacial", "deep_ice"):
            # Gentle grade so large surfaces read as ancient blue ice-stone
            # rather than neon marbling: tame contrast and saturation while
            # keeping the registered source composition and features.
            a = np.asarray(im, dtype=np.float32) / 255.0
            mean = a.mean(axis=(0, 1), keepdims=True)
            contrast = {"ashlar": 0.88, "glacial": 0.73, "deep_ice": 0.74}[out_stem]
            sat = {"ashlar": 0.82, "glacial": 0.72, "deep_ice": 0.72}[out_stem]
            a = mean + (a - mean) * contrast
            lum = (a[..., 0:1] * 0.24 + a[..., 1:2] * 0.56 + a[..., 2:3] * 0.20)
            a = lum + (a - lum) * sat
            if out_stem == "ashlar":
                a = a * 1.03 + 0.012
            a = np.clip(a, 0, 1)
            im = Image.fromarray((a * 255).astype(np.uint8))
        save_jpg(im, DST / f"{out_stem}_{kind}.jpg", q)

# Froststone: a cold, dark, horizontally bedded slate built from seamless
# spectral noise (no masonry grid), with rime collected along fracture ridges.
N = 1024
rng = np.random.default_rng(41)
fy = np.fft.fftfreq(N)[:, None] * 2 * np.pi
fx = np.fft.fftfreq(N)[None, :] * 2 * np.pi


def spectral(beta, stretch_y=1.0, stretch_x=1.0, seed=0):
    r = np.random.default_rng(seed)
    mag = 1.0 / np.maximum(1e-6, ((fx * stretch_x) ** 2 + (fy * stretch_y) ** 2) ** (beta * 0.5))
    mag[0, 0] = 0
    phase = r.uniform(0, 2 * np.pi, (N, N))
    return np.real(np.fft.ifft2(mag * np.exp(1j * phase)))


def norm01(a):
    lo, hi = np.percentile(a, 1), np.percentile(a, 99)
    return np.clip((a - lo) / (hi - lo), 0, 1)


strata = norm01(spectral(1.55, stretch_y=5.5, stretch_x=1.0, seed=1))
ridge = 1.0 - np.abs(spectral(1.45, stretch_y=1.0, stretch_x=1.0, seed=2))
ridge = norm01(ridge) ** 2.4
fine = norm01(spectral(0.9, stretch_y=1.0, stretch_x=1.0, seed=3))
height = norm01(0.52 * strata + 0.30 * ridge + 0.18 * fine)
# crevice darkening + rime on the sharpest ridges
vein = np.clip((ridge - 0.66) / 0.34, 0, 1) ** 1.7
tone = 0.18 + 0.55 * (0.6 * strata + 0.4 * height)
rock = np.stack([0.018 + 0.165 * tone, 0.028 + 0.200 * tone, 0.045 + 0.255 * tone], axis=-1)
rock = rock * (1 - 0.62 * vein[..., None]) + np.array([0.58, 0.70, 0.80], dtype=np.float32) * (0.62 * vein[..., None])
rock = np.clip(rock, 0, 1)
save_jpg(Image.fromarray((rock * 255).astype(np.uint8)), DST / "froststone_basecolor.jpg", 88)
# tangent-space normal from the periodic height field
gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * (N / 150.0)
gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * (N / 150.0)
nz = np.ones_like(height) * 2.4
ln = np.sqrt(gx * gx + gy * gy + nz * nz)
nmap = np.stack([-gx / ln * 0.5 + 0.5, -gy / ln * 0.5 + 0.5, nz / ln * 0.5 + 0.5], axis=-1) * 255
save_jpg(Image.fromarray(np.clip(nmap, 0, 255).astype(np.uint8)), DST / "froststone_normal.jpg", 92)
rough = np.clip(0.78 - 0.32 * vein + 0.08 * (fine - 0.5), 0.32, 0.96)
rough = np.asarray(Image.fromarray((rough * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS))
Image.fromarray(rough).save(DST / "froststone_roughness.jpg", "JPEG", quality=84, optimize=True)

for p in sorted(DST.glob("*.jpg")):
    print(f"{p.name:32s} {p.stat().st_size/1024:7.1f} KB  {Image.open(p).size}")
print("total", round(sum(p.stat().st_size for p in DST.glob('*.jpg')) / 1024, 1), "KB")
