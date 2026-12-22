from pathlib import Path
from PIL import Image
src=Path(r"F:\jayhooncse\atlas\benchmark\textures\candy")
dst=Path(r"F:\jayhooncse\atlas\benchmark\textures\phase2_candy_variants")
dst.mkdir(parents=True, exist_ok=True)
sets={"wafer_biscuit":"ct_wafer","cocoa_biscuit":"ct_cocoa","chocolate_wood":"ct_choco","frosting_rose":"ct_rose","frosting_cream":"ct_cream","frosting_mint":"ct_mint","frosting_lilac":"ct_lilac","sugar_thread":"ct_thread","gummy_berry":"ct_gummy"}
for stem,new in sets.items():
    for kind in ("basecolor","roughness","normal"):
        p=src/f"{stem}_{kind}.png"
        if not p.exists(): continue
        im=Image.open(p).convert("RGB")
        im=im.resize((512,512), Image.Resampling.LANCZOS)
        out=dst/f"{new}_{kind}.png"
        im.save(out, optimize=True)
        print(out.name, out.stat().st_size, im.size)
