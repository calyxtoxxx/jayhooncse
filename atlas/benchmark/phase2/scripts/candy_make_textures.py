"""ATLAS Phase 2 - Candy Kingdom street set: original PIL/NumPy texture atlas.

Run with the host Python (Pillow + NumPy):
    python candy_make_textures.py
Writes three <=1024px tiling material sets into
atlas/benchmark/textures/phase2_candy_street/ :
    candy_cane_*     diagonal peppermint twist for tubes, rails and canes
    candy_awning_*   pastel rose / ivory candy stripes for cloth and upholstery
    candy_swirl_*    radial pink-and-cream lollipop pinwheel for discs/toppers
"""
from __future__ import annotations
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "textures" / "phase2_candy_street"
OUT.mkdir(parents=True, exist_ok=True)
N = 1024


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def normal_from_height(h, strength=2.0):
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], axis=-1)
    rgb = np.clip((n * 0.5 + 0.5) * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def save_set(stem, base, height, rough, normal_strength):
    Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), "RGB").save(OUT / f"{stem}_basecolor.png", optimize=True)
    r = np.clip(rough * 255, 0, 255).astype(np.uint8)
    Image.fromarray(np.stack([r, r, r], axis=-1), "RGB").save(OUT / f"{stem}_roughness.png", optimize=True)
    normal_from_height(height, normal_strength).save(OUT / f"{stem}_normal.png", optimize=True)
    print("wrote", stem)


def pane():
    u, v = np.meshgrid(np.linspace(0, 1, N, endpoint=False), np.linspace(0, 1, N, endpoint=False))
    return u, v


# ---------------------------------------------------------------------------
# 1. Peppermint twist (diagonal, seamless in both U and V)
# ---------------------------------------------------------------------------
u, v = pane()
freq = 4
p = (u + v) * freq
frac = p - np.floor(p)
# rounded band edges: 0 = white, 1 = red
edge = 0.035
red = smoothstep(0.0, edge, frac) * (1 - smoothstep(0.5, 0.5 + edge, frac))
# adding a soft highlight band down the middle of each red stripe for glossy pulled-sugar feel
shine = np.exp(-((frac - 0.25) / 0.16) ** 2)
col_white = np.array([0.965, 0.925, 0.850])
col_red = np.array([0.770, 0.045, 0.095])
base = col_white[None, None, :] * (1 - red[..., None]) + (col_red[None, None, :] * (1.0 + 0.10 * shine[..., None])) * red[..., None]
# faint warm sugar mottling
rng = np.random.default_rng(11)
mot = Image.fromarray((rng.random((N // 8, N // 8)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))
mot = np.asarray(mot, dtype=np.float32) / 255.0
base *= (0.975 + 0.05 * mot[..., None])
height = 0.55 + 0.45 * (1.0 - red) + 0.08 * np.cos(frac * 2 * np.pi * 2) * 0.0
rough = 0.20 + 0.10 * (1.0 - red)
save_set("candy_cane", base, height, rough, 2.3)

# ---------------------------------------------------------------------------
# 2. Pastel candy stripe cloth (vertical stripes, subtle woven tooth)
# ---------------------------------------------------------------------------
u, v = pane()
freq = 6
p = u * freq
frac = p - np.floor(p)
edge = 0.018
isk = smoothstep(0.0, edge, frac) * (1 - smoothstep(0.5, 0.5 + edge, frac))
col_rose = np.array([0.925, 0.420, 0.520])
col_ivory = np.array([0.980, 0.925, 0.835])
# gentle width-wise shading to suggest the pull of the cloth
shade = 0.93 + 0.07 * np.sin(np.pi * (frac % 0.5) / 0.5)
base = (col_ivory[None, None, :] * (1 - isk[..., None]) + col_rose[None, None, :] * isk[..., None]) * shade[..., None]
weave = 0.5 + 0.25 * np.sin(u * 2 * np.pi * 192) * np.sin(v * 2 * np.pi * 160) + 0.25 * np.sin(v * 2 * np.pi * 192)
base *= (0.955 + 0.055 * weave[..., None])
height = 0.5 + 0.16 * weave + 0.28 * isk
rough = 0.72 - 0.10 * isk + 0.04 * weave
save_set("candy_awning", base, height, rough, 1.4)

# ---------------------------------------------------------------------------
# 3. Lollipop pinwheel swirl (radial, centered)
# ---------------------------------------------------------------------------
u, v = pane()
dx, dy = u - 0.5, v - 0.5
r = np.sqrt(dx * dx + dy * dy) * 2.0
ang = np.arctan2(dy, dx) / (2 * np.pi)
arms = 6
ph = ang * arms + r * 2.1
frac = ph - np.floor(ph)
edge = 0.06
isk = smoothstep(0.0, edge, frac) * (1 - smoothstep(0.5, 0.5 + edge, frac))
col_a = np.array([0.955, 0.300, 0.430])
col_b = np.array([0.995, 0.945, 0.880])
base = col_b[None, None, :] * (1 - isk[..., None]) + col_a[None, None, :] * isk[..., None]
# radial glazing highlight
gloss = 0.94 + 0.06 * np.cos((u - 0.38) * 9.0) * np.exp(-r * 1.5)
base *= gloss[..., None]
# concentric pulled-sugar ridges
ridge = 0.5 + 0.5 * np.sin(r * 58.0)
height = 0.5 * isk + 0.22 * ridge * np.clip(1.0 - r, 0, 1) ** 0.4 + 0.25
rough = 0.17 + 0.09 * (1 - isk) + 0.04 * ridge
save_set("candy_swirl", base, height, rough, 1.2)
# ---------------------------------------------------------------------------
# 4. Compact 512px derivatives of the project's Candy Kingdom PBR pack.
#    The carriage has a 12 MB GLB cap and each street item a 3 MB cap, so the
#    existing 1024px maps are re-sampled to 512px inside our own folder.
# ---------------------------------------------------------------------------
SRC = OUT.parent / "candy"
DERIVED = [
    ("ginger_wafer", "wafer_biscuit"),
    ("caramel_cocoa", "cocoa_biscuit"),
    ("choc_wood", "chocolate_wood"),
    ("frost_cream", "frosting_cream"),
    ("frost_rose", "frosting_rose"),
    ("frost_mint", "frosting_mint"),
    ("frost_lilac", "frosting_lilac"),
    ("sugar_thread", "sugar_thread"),
    ("berry_glaze", "gummy_berry"),
]
for new_stem, old_stem in DERIVED:
    for suffix in ("basecolor", "roughness", "normal", "height"):
        src = SRC / f"{old_stem}_{suffix}.png"
        if not src.exists():
            continue
        if suffix == "height":
            continue  # never sampled by our materials / not exported
        im = Image.open(src).convert("RGB")
        size = 512
        if im.size[0] != size:
            im = im.resize((size, size), Image.LANCZOS)
        if suffix == "normal":
            im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=35, threshold=2))
        im.save(OUT / f"{new_stem}_{suffix}.png", optimize=True)
    print("derived", new_stem)
print("texture atlas complete ->", OUT)
