"""Downsample / re-encode the authored texture maps for a compact embedded GLB."""
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parent / "textures"
total = 0
for p in sorted(ROOT.glob("*.jpg")):
    if p.name == "studio_backdrop.jpg":
        continue
    im = Image.open(p).convert("RGB")
    w, h = im.size
    is_base = ("_base" in p.stem) and not p.stem.endswith("rough")
    if "tatami_base" in p.stem:
        size, q = 768, 86
    elif is_base:
        size, q = 512, 86
    elif "normal" in p.stem:
        size, q = 512, 84
    else:
        size, q = 384, 82
    if max(w, h) > size:
        im = im.resize((size, size), Image.Resampling.LANCZOS)
    im.save(p, quality=q, subsampling=1)
    total += p.stat().st_size
print("textures total MB", round(total / 1048576, 2), "files", len(list(ROOT.glob("*.jpg"))) - 1)
