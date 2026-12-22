"""Downscaled runtime copies of the shared/new PBR sets for compact GLBs.

Run with host Python (Pillow):  python grass_repair_texopt.py
Keeps full-resolution authored maps untouched; writes opt_* copies (256-512px)
into atlas/benchmark/textures/phase3_grass_swamp/.
"""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve()
ROOT = HERE.parents[2]  # atlas/benchmark
TEX = ROOT / "textures"
OUT = TEX / "phase3_grass_swamp"
# (source folder, source stem, output stem, pixel size)
JOBS = [
    ("cottage", "fieldstone_plinth", "opt_fieldstone", 512),
    ("cottage", "oak_heartwood", "opt_oak", 512),
    ("cottage", "slate_weathered", "opt_slate", 512),
    ("cottage", "slate_moss", "opt_slate_moss", 256),
    ("phase3_grass_swamp", "bog_stone", "opt_stone", 384),
    ("phase3_grass_swamp", "bog_rope", "opt_rope", 256),
    ("phase3_grass_swamp", "bog_moss", "opt_moss", 256),
    ("phase3_grass_swamp", "bog_bark", "opt_bark", 256),
    ("phase3_grass_swamp", "bog_water", "opt_water", 256),
    ("phase3_grass_swamp", "bog_planks", "opt_planks", 512),
    ("phase3_grass_swamp", "festival_green", "opt_green", 384),
    ("phase3_grass_swamp", "festival_gold", "opt_gold", 384),
]
for folder, stem, out_stem, size in JOBS:
    total = 0
    for kind in ("basecolor", "normal", "roughness"):
        src = TEX / folder / f"{stem}_{kind}.png"
        if not src.exists():
            continue
        im = Image.open(src).convert("RGB")
        if im.size[0] != size:
            im = im.resize((size, size), Image.LANCZOS)
        dst = OUT / f"{out_stem}_{kind}.png"
        im.save(dst, optimize=True)
        total += dst.stat().st_size
    print(out_stem, size, total, flush=True)
