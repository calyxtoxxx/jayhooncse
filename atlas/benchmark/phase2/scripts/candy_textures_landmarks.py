"""Author the single new 1024px PBR set for the Candy landmarks: sugar marble.

Run with host Python (numpy + Pillow). Writes into
atlas/benchmark/textures/phase2_candy_landmarks/ only.
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent.parent / "textures" / "phase2_candy_landmarks"
OUT.mkdir(parents=True, exist_ok=True)
N = 1024
y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
TAU = 2 * np.pi

def field(x, y, seed):
    rng = np.random.default_rng(seed)
    f = np.zeros_like(x)
    for k in range(1, 8):
        ax, ay = rng.integers(-6, 7, 2) * k
        if ax == 0 and ay == 0:
            ax = k
        ph = rng.uniform(0, TAU)
        f += np.sin(TAU * (ax * x + ay * y) + ph) / (k ** 0.75)
    return f / 3.0

# Periodic domain-warped flowing marble.
u = x + 0.055 * np.sin(TAU * y * 2 + 1.1) + 0.035 * field(x, y, 3)
v = y + 0.045 * np.sin(TAU * x * 2 + 0.4) + 0.03 * field(x, y, 8)
m = field(u, v, 11) + 0.30 * field(u * 2, v * 2, 19)
m = np.clip((m + 1.1) / 2.2, 0, 1)
mint = field(u * 1.1 + 0.2, v * 1.1, 27) * 0.5 + 0.5
vein = np.exp(-(np.abs(np.sin(TAU * (u * 3 + 0.7 * field(u, v, 14)))) * 13.0) ** 1.2)

cream = np.array([0.985, 0.925, 0.845], np.float32)
rose = np.array([0.925, 0.515, 0.565], np.float32)
mintc = np.array([0.52, 0.86, 0.72], np.float32)
gold = np.array([0.94, 0.70, 0.28], np.float32)
col = cream[None, None, :] + (rose - cream)[None, None, :] * (m ** 2.2)[..., None] * 0.82
col += (mintc - col) * np.clip((mint - 0.62) * 2.1, 0, 1)[..., None] * 0.45
col += (gold - col) * (vein ** 3.0)[..., None] * 0.78
rng = np.random.default_rng(5)
col += rng.normal(0, 0.012, (N, N, 1)).astype(np.float32)
col = np.clip(col, 0, 1)
Image.fromarray((col * 255).astype(np.uint8)).save(OUT / "sugar_marble_basecolor.png")

# Roughness: polished glaze with rougher matte veins.
rough = np.clip(0.24 + 0.16 * (1 - m) + 0.12 * vein, 0.16, 0.62)
Image.fromarray((rough * 255).astype(np.uint8), "L").save(OUT / "sugar_marble_roughness.png")

# Height and tangent-space normal derived from the same periodic field.
h = 0.9 * m - 0.35 * vein + 0.12 * field(u * 3, v * 3, 31)
gy, gx = np.gradient(h)
strength = 3.2
nx, ny, nz = -gx * strength * N / 64.0, gy * strength * N / 64.0, np.ones_like(h)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
nrm = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
Image.fromarray(np.clip((nrm * 0.5 + 0.5) * 255, 0, 255).astype(np.uint8)).save(OUT / "sugar_marble_normal.png")
print("wrote", sorted(p.name for p in OUT.iterdir()))
