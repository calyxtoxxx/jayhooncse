"""Build compact, <=1024px texture sets for the Phase 3 Candy towers.

Run with the host Python (Pillow + NumPy):
  python candy_tower_repair_textures.py
Source swatches are the existing atlas/benchmark/textures/candy sets.  Outputs are
JPEG-compressed copies in atlas/benchmark/textures/phase3_candy_towers so the six
GLBs stay under the 9 MB pre-optimisation budget.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]                      # atlas/benchmark
SRC = BENCH / "textures" / "candy"
OUT = BENCH / "textures" / "phase3_candy_towers"
OUT.mkdir(parents=True, exist_ok=True)

SETS = ["wafer_biscuit", "cocoa_biscuit", "chocolate_wood", "frosting_cream",
        "frosting_rose", "frosting_mint", "frosting_lilac", "gummy_berry"]


def save(img, path, q):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path, "JPEG", quality=q, optimize=True, progressive=True)


for stem in SETS:
    base = Image.open(SRC / f"{stem}_basecolor.png").convert("RGB").resize((768, 768), Image.LANCZOS)
    save(base, OUT / f"{stem}_basecolor.jpg", 86)
    nrm = SRC / f"{stem}_normal.png"
    if nrm.exists():
        save(Image.open(nrm).convert("RGB").resize((512, 512), Image.LANCZOS), OUT / f"{stem}_normal.jpg", 86)
    rgh = SRC / f"{stem}_roughness.png"
    if rgh.exists():
        save(Image.open(rgh).convert("RGB").resize((384, 384), Image.LANCZOS), OUT / f"{stem}_roughness.jpg", 80)

# ---------------------------------------------------------------------------
# Licorice: dark, satin-black rebake of the chocolate swatch.
# ---------------------------------------------------------------------------
base = np.asarray(Image.open(SRC / "chocolate_wood_basecolor.png").convert("RGB").resize((768, 768), Image.LANCZOS)).astype(np.float32) / 255.0
lum = base.mean(axis=2, keepdims=True)
lic = np.clip(0.028 + (lum ** 1.6) * 0.26, 0, 1) * np.array([0.92, 0.80, 0.92], dtype=np.float32)
save(Image.fromarray((np.clip(lic, 0, 1) * 255).astype(np.uint8)), OUT / "licorice_basecolor.jpg", 88)
save(Image.open(SRC / "chocolate_wood_normal.png").convert("RGB").resize((512, 512), Image.LANCZOS), OUT / "licorice_normal.jpg", 86)
rg = np.asarray(Image.open(SRC / "chocolate_wood_roughness.png").convert("L").resize((384, 384), Image.LANCZOS)).astype(np.float32) / 255.0
rg = np.clip(0.38 + rg * 0.25, 0, 1)
Image.fromarray((rg * 255).astype(np.uint8)).save(OUT / "licorice_roughness.jpg", "JPEG", quality=80, optimize=True)

# ---------------------------------------------------------------------------
# Peppermint: hand-made pinwheel stripe glaze (512px, tileable).
# ---------------------------------------------------------------------------
N = 512
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
turns = 5.0
wave = 0.045 * np.sin((2*np.pi) * (yy * 1.0 + xx * 1.0)) + 0.02 * np.sin((2*np.pi) * (xx * 2.0 - yy))
s = (xx + yy) * turns + wave * 0.25
stripe = np.abs(((s % 1.0) - 0.5))
# red where stripe is small, with a soft glaze edge
redmask = np.clip((0.30 - stripe) / 0.055, 0, 1)
rng = np.random.default_rng(7)
noise = rng.normal(0, 1, (N, N)).astype(np.float32)
noise = np.asarray(Image.fromarray(np.clip(noise * 26 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255.0 - 0.5
white = np.stack([0.96 + noise * 0.07, 0.91 + noise * 0.07, 0.83 + noise * 0.06], axis=-1)
red = np.stack([0.80 + noise * 0.12, 0.075 + noise * 0.05, 0.115 + noise * 0.05], axis=-1)
mint = np.stack([0.45 + noise * 0.06, 0.78 + noise * 0.06, 0.68 + noise * 0.06], axis=-1)
img = white * (1 - redmask[..., None]) + red * redmask[..., None]
# pin-thin mint lines in the middle of the white fields
thin = np.clip((0.09 - np.abs(stripe - 0.25)) / 0.02, 0, 1)
img = img * (1 - thin[..., None] * 0.0) + img * thin[..., None] * 0.0
# sugar pearl dots on the red stripes
dots = ((np.sin((2*np.pi) * xx * 8) * np.sin((2*np.pi) * yy * 8)) > 0.74) & (redmask > 0.8)
img[dots] = np.array([1.0, 0.86, 0.82])
save(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), OUT / "peppermint_basecolor.jpg", 90)
# derived normal from the stripe mask
hgt = (1 - redmask) * 0.6 + 0.4
gx = np.gradient(hgt, axis=1)
gy = np.gradient(hgt, axis=0)
nrm = np.stack([-gx * 3.0, -gy * 3.0, np.ones_like(gx)], axis=-1)
nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
save(Image.fromarray(((nrm * 0.5 + 0.5) * 255).astype(np.uint8)), OUT / "peppermint_normal.jpg", 86)
rr = np.clip(0.23 + redmask * 0.05 + noise * 0.03, 0, 1)
Image.fromarray((rr * 255).astype(np.uint8)).save(OUT / "peppermint_roughness.jpg", "JPEG", quality=80, optimize=True)

# ---------------------------------------------------------------------------
# Candy-corn glaze: white tip -> orange -> yellow bands, tileable along V.
# ---------------------------------------------------------------------------
H, W = 512, 512
v = np.linspace(0, 1, H, dtype=np.float32)[:, None] * np.ones((1, W), np.float32)
u = np.linspace(0, 1, W, dtype=np.float32)[None, :] * np.ones((H, 1), np.float32)
# repeat twice vertically: white 0-.33, orange .33-.66, yellow .66-1
band = (v * 2.0) % 1.0
noise2 = rng.normal(0, 1, (H, W)).astype(np.float32)
noise2 = np.asarray(Image.fromarray(np.clip(noise2 * 22 + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32) / 255.0 - 0.5
c_white = np.array([0.97, 0.93, 0.80]); c_orange = np.array([0.98, 0.43, 0.045]); c_yellow = np.array([1.0, 0.79, 0.12])
w1 = np.clip((band - 0.26) / 0.09, 0, 1)[..., None]
w2 = np.clip((band - 0.60) / 0.09, 0, 1)[..., None]
img = c_white * (1 - w1) + c_orange * w1
img = img * (1 - w2) + c_yellow * w2
img = img + noise2[..., None] * 0.10
save(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)), OUT / "candycorn_basecolor.jpg", 90)
h2 = -w1[..., 0] * 0.35 - w2[..., 0] * 0.25
gx = np.gradient(h2, axis=1); gy = np.gradient(h2, axis=0)
nrm = np.stack([-gx * 2.0, -gy * 2.0, np.ones_like(gx)], axis=-1)
nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
save(Image.fromarray(((nrm * 0.5 + 0.5) * 255).astype(np.uint8)), OUT / "candycorn_normal.jpg", 86)
rr = np.clip(0.22 + noise2 * 0.05 + 0.06 * w2[..., 0], 0, 1)
Image.fromarray((rr * 255).astype(np.uint8)).save(OUT / "candycorn_roughness.jpg", "JPEG", quality=80, optimize=True)

print("textures written:", len(list(OUT.glob("*.jpg"))))
for p in sorted(OUT.glob("*.jpg")):
    print(f"  {p.name:38s} {p.stat().st_size // 1024:4d} KB")

