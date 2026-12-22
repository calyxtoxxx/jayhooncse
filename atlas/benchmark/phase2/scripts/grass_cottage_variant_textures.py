"""Prepare <=512px working textures for the four Phase2 Grass Cottage variants.

Run with the host Pillow/NumPy Python.  Re-samples the shared cottage PBR sets
into the variant texture folder and authors two small original materials
(thatch bundle + tarred vertical boards) with seeded procedural noise.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
TEX = HERE.parents[1] / "textures"
SRC = TEX / "cottage"
OUT = TEX / "phase2_grass_variants"
OUT.mkdir(parents=True, exist_ok=True)

SETS = ["plaster_limewash", "oak_heartwood", "slate_weathered", "slate_moss",
        "fieldstone_plinth", "door_ruby_oak"]
for stem in SETS:
    for kind, size in (("basecolor", 512), ("normal", 512), ("roughness", 256)):
        src = SRC / f"{stem}_{kind}.png"
        if not src.exists():
            continue
        im = Image.open(src).convert("RGB")
        im = im.resize((size, size), Image.LANCZOS)
        im.save(OUT / f"v_{stem}_{kind}.png", optimize=True)


def save(name, arr, mode="RGB"):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode).save(OUT / name, optimize=True)


def normal_from_height(h, strength=3.0):
    gy, gx = np.gradient(h.astype(np.float32))
    nx, ny, nz = -gx * strength, -gy * strength, np.ones_like(h, dtype=np.float32)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    out = np.stack([(nx / ln * 0.5 + 0.5), (ny / ln * 0.5 + 0.5), (nz / ln * 0.5 + 0.5)], axis=-1)
    return out * 255.0


rng = np.random.default_rng(20261222)
S = 512
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
u, v = xx / S, yy / S

# ---- thatch: vertical straw strands in courses, warm weathered reed ----
def tile_noise(scale, seed):
    r = np.random.default_rng(seed)
    small = r.random((scale, scale)).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC)
    return np.asarray(im, dtype=np.float32) / 255.0

n1 = tile_noise(64, 1)
n2 = tile_noise(128, 2)
streak = np.asarray(Image.fromarray((np.random.default_rng(3).random((S, 96)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), dtype=np.float32) / 255.0
strand = np.zeros((S, S), dtype=np.float32)
rr = np.random.default_rng(4)
for k in range(5):
    w = rr.integers(1, 4)
    offset = rr.integers(0, S, size=S)
    cols = rr.random(S)
    idx = (np.arange(S)[None, :] + offset[:, None]) % S
    strand += cols[idx] * (0.5 ** k)
strand = strand / strand.max()
rows = 10
course = (v * rows) % 1.0
course_id = (v * rows).astype(int)
# soft rounded lower lip of each thatch course
lip = np.clip(1.0 - np.abs(course - 0.72) * 3.2, 0, 1) ** 1.5
lip_shadow = np.clip((course - 0.76) * 5.0, 0, 1) * 0.35
height = 0.55 * strand + 0.25 * n1 + 0.20 * n2 + 0.5 * lip - 0.25 * lip_shadow
base = np.zeros((S, S, 3), dtype=np.float32)
shadow = 0.50 + 0.36 * strand + 0.20 * n1 - 0.32 * lip_shadow + 0.20 * lip
base[..., 0] = 150 * shadow + 26 * n2
base[..., 1] = 122 * shadow + 16 * n1
base[..., 2] = 66 * shadow + 6 * n2
# occasional darker/older reeds and mossy tint
for c in range(rows):
    r = np.random.default_rng(40 + c)
    for _ in range(6):
        x0 = r.integers(0, S)
        width = r.integers(2, 6)
        colsel = (np.arange(S) > c * S / rows) & (np.arange(S) <= (c + 1) * S / rows)
        xs = (np.arange(S)[:, None] - x0) % S
        mask = (xs < width) & colsel[None, :]
        mul = r.uniform(0.62, 1.15)
        base[mask] *= mul
save("v_thatch_basecolor.png", base)
save("v_thatch_roughness.png", np.repeat((0.92 - 0.12 * strand + 0.05 * lip)[..., None], 3, axis=-1) * 255.0)

# ---- tarred vertical boards for the smithy / herbalist cottage ----
plank_w = 8
px = (u * plank_w)
pid = np.floor(px).astype(int)
pf = px % 1.0
gap = np.minimum(pf, 1 - pf)
gapmask = np.clip(gap * 26.0, 0, 1)
grain = np.zeros((S, S), dtype=np.float32)
for k in range(4):
    gn = np.asarray(Image.fromarray((np.random.default_rng(100 + k).random((S, 12)) * 255).astype(np.uint8)).resize((S, S), Image.BICUBIC), dtype=np.float32) / 255.0
    # stretch vertical grain: blend along y
    g2 = np.roll(gn, k * 7, axis=1) * 0.25
    grain += (gn * 0.6 + g2) * (0.55 ** k)
grain /= grain.max()
board_tone = np.random.default_rng(7).uniform(0.72, 1.12, size=plank_w)[pid]
knots = tile_noise(48, 12) * tile_noise(96, 13)
hb = 0.6 * grain + 0.4 * knots
bbase = np.zeros((S, S, 3), dtype=np.float32)
val = (0.50 + 0.50 * grain) * board_tone * (0.22 + 0.78 * gapmask)
bbase[..., 0] = 98 * val + 10
bbase[..., 1] = 74 * val + 8
bbase[..., 2] = 54 * val + 6
# tarred upper weathering tint, subtle blue-grey
weathered = (tile_noise(96, 20) * 30)
bbase[..., 0] -= weathered * 0.25
bbase[..., 1] -= weathered * 0.12
bbase[..., 2] += weathered * 0.05
save("v_boards_basecolor.png", bbase)
save("v_boards_normal.png", normal_from_height(hb * 0.6 + gapmask * 0.55, 5.0))
save("v_boards_roughness.png", np.repeat((0.78 - 0.1 * grain + 0.08 * (1 - gapmask))[..., None], 3, axis=-1) * 255.0)
save("v_thatch_normal.png", normal_from_height(0.5 * strand + 0.7 * lip + 0.2 * n1 + 0.18 * n2, 6.0))

print("prepared textures:")
for p in sorted(OUT.glob("*.png")):
    print(f"  {p.name:44s} {p.stat().st_size/1024:7.1f} KB")
