"""Derive compact 512px PBR texture sets for the Phase 2 Grass buildings.

Runs with host Python + Pillow/NumPy.  Source pixels come from the existing
ATLAS 'cottage' texture set; outputs are resized / tinted variants stored in
atlas/benchmark/textures/phase2_grass_build/ so the GLBs stay light.
"""
from pathlib import Path
from PIL import Image, ImageEnhance
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / "textures" / "cottage"
DST = ROOT / "textures" / "phase2_grass_build"
DST.mkdir(parents=True, exist_ok=True)
SIZE = 512

# name -> (source stem, base RGB multiplier, saturation, contrast, brightness)
SETS = {
    "plaster_warm": ("plaster_limewash", (1.10, 0.99, 0.82), 1.10, 1.04, 1.00),
    "plaster_apoth": ("plaster_limewash", (0.96, 1.02, 0.86), 0.95, 1.03, 0.98),
    "oak_dark": ("oak_heartwood", (0.74, 0.64, 0.56), 0.95, 1.08, 0.90),
    "oak_sage": ("oak_heartwood", (0.66, 0.80, 0.68), 0.70, 1.10, 0.86),
    "slate_blue": ("slate_weathered", (0.94, 0.98, 1.06), 0.92, 1.05, 0.98),
    "slate_green": ("slate_moss", (0.92, 1.00, 0.92), 1.00, 1.04, 0.98),
    "stone_cool": ("fieldstone_plinth", (0.96, 0.98, 1.02), 0.90, 1.04, 0.98),
    "door_ruby": ("door_ruby_oak", (1.0, 0.96, 0.94), 1.0, 1.04, 0.95),
}


def tint_base(src, dst, mul, sat, con, bri):
    im = Image.open(src).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32) / 255.0
    arr *= np.array(mul, dtype=np.float32)
    arr = np.clip(arr, 0, 1)
    im = Image.fromarray((arr * 255).astype(np.uint8))
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    im = ImageEnhance.Brightness(im).enhance(bri)
    im.save(dst, optimize=True)


def resize_map(src, dst):
    im = Image.open(src)
    mode = "RGB" if im.mode not in ("RGB", "RGBA") else im.mode
    im = im.convert(mode).resize((SIZE, SIZE), Image.LANCZOS)
    im.save(dst, optimize=True)


for name, (stem, mul, sat, con, bri) in SETS.items():
    tint_base(SRC / f"{stem}_basecolor.png", DST / f"{name}_basecolor.png", mul, sat, con, bri)
    resize_map(SRC / f"{stem}_normal.png", DST / f"{name}_normal.png")
    print(name, (DST / f"{name}_basecolor.png").stat().st_size, (DST / f"{name}_normal.png").stat().st_size)

# contact sheet for a quick visual check
sheet = Image.new("RGB", (SIZE * 4, SIZE * 2), (30, 30, 30))
for i, name in enumerate(SETS):
    im = Image.open(DST / f"{name}_basecolor.png").resize((SIZE, SIZE))
    sheet.paste(im, ((i % 4) * SIZE, (i // 4) * SIZE))
sheet.resize((1024, 512)).save(DST / "_contact_preview.png")
