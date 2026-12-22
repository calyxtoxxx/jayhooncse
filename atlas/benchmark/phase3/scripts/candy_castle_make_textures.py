"""Small companion textures for the Sugarspire palace (Pillow / NumPy)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT = Path(r"F:\jayhooncse\atlas\benchmark\textures\phase3_candy_castle")
OUT.mkdir(parents=True, exist_ok=True)
N = 1024
rng = np.random.default_rng(441)
y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N


def noise(scale):
    small = rng.random((scale + 1, scale + 1)).astype(np.float32)
    im = Image.fromarray(np.uint8(small * 255)).resize((N, N), Image.Resampling.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0


# Creamy veined marble with rose and a little warm gold in the mineral seams.
warp = noise(5) * 1.7 + noise(11) * 0.55 + noise(23) * 0.18
phase = np.pi * (3.0 * (x + 0.35 * y) + warp)
vein1 = np.abs(np.sin(phase))
vein1 = np.exp(-vein1 * 16.0)
vein2 = np.abs(np.sin(np.pi * (5.0 * (0.7 * x - 0.55 * y) + warp * 1.3)))
vein2 = np.exp(-vein2 * 25.0)
cloud = noise(4) * 0.6 + noise(9) * 0.4
base = np.stack([0.93 - 0.055 * cloud, 0.885 - 0.07 * cloud, 0.86 - 0.025 * cloud], axis=-1)
rose = np.array([0.80, 0.52, 0.57], dtype=np.float32)
gold = np.array([0.88, 0.70, 0.38], dtype=np.float32)
rose_tint = np.clip(vein1 * 0.42, 0, 1)[..., None]
col = base * (1 - rose_tint) + rose * rose_tint
gold_tint = np.clip(vein2 * 0.42, 0, 1)[..., None]
col = col * (1 - gold_tint) + gold * gold_tint
col = np.clip(col * 1.03, 0, 1)
Image.fromarray(np.uint8(col * 255)).save(OUT / "sugar_marble_basecolor.png", optimize=True)

# Delicate sugar-paste tile field used for the crown petals and spire scales.
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
scallop = 0.5 + 0.5 * np.cos(np.pi * 12 * xx + np.pi * 6 * yy)
row = np.sin(np.pi * 8 * yy) ** 10
warm = 0.025 * scallop
petal = np.stack([
    0.955 - warm - 0.06 * (yy - 0.3) * (yy - 0.3) + 0.03 * row,
    0.86 - 0.06 * scallop - 0.07 * (yy - 0.3) ** 2,
    0.86 - 0.04 * scallop - 0.03 * (yy - 0.3) ** 2,
], axis=-1)
Image.fromarray(np.uint8(np.clip(petal, 0, 1) * 255)).save(OUT / "petal_porcelain_basecolor.png", optimize=True)
print("wrote companion textures to", OUT)

# Lightweight JPEG copies of the shared candy-library base colours, used only
# by this asset so the GLB stays under the 20 MB delivery budget.  The
# originals in atlas/benchmark/textures/candy are never modified.
SHARED = OUT.parent / "candy"
for stem in ("frosting_cream", "frosting_rose", "frosting_mint", "frosting_lilac",
             "wafer_biscuit", "cocoa_biscuit", "chocolate_wood", "sugar_thread", "sugar_thread_green"):
    im = Image.open(SHARED / f"{stem}_basecolor.png").convert("RGB")
    im.save(OUT / f"{stem}_basecolor.jpg", quality=92, optimize=True, subsampling=0)
for stem in ("sugar_marble", "petal_porcelain"):
    im = Image.open(OUT / f"{stem}_basecolor.png").convert("RGB")
    im.save(OUT / f"{stem}_basecolor.jpg", quality=92, optimize=True, subsampling=0)
print("wrote lightweight JPEG base-colour copies")
