from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json, hashlib
R = Path(__file__).resolve().parent.parent
T = R / "materials" / "tatami"
rows = [("jay_plaid", "jay_scarlet_tartan_swatch.png", "JAY / MARSHALL LEE - scarlet tartan"), ("sunghoon_brocade", "sunghoon_raspberry_brocade_swatch.png", "SUNGHOON / PRINCE GUMBALL - royal brocade")]
W = 330
font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 19)
small = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 15)
title = ImageFont.truetype(r"C:\Windows\Fonts\georgiab.ttf", 34)
canvas = Image.new("RGB", (W * 6 + 100, 900), (18, 16, 24))
d = ImageDraw.Draw(canvas)
d.text((34, 22), "COMFY TATAMI  /  IMAGE TO PBR MATERIAL", font=title, fill=(245, 232, 214))
d.text((36, 68), "Installed ComfyUI 0.49.0 - official Image-to-Material workflow - flat tileable garment swatches to five predicted maps", font=small, fill=(172, 164, 178))
meta = []
for ri, (tag, inp, label) in enumerate(rows):
    y = 112 + ri * 392
    d.text((36, y), label, font=font, fill=(255, 210, 150) if ri == 0 else (255, 160, 200))
    files = [("INPUT", T / "inputs" / inp)] + [(k.upper(), T / f"{tag}_{k}_00001.png") for k in ("basecolor", "normal", "roughness", "height", "ao")]
    for ci, (lab, f) in enumerate(files):
        im = Image.open(f).convert("RGB")
        meta.append({"file": str(f.relative_to(R)).replace("\\", "/"), "size": im.size, "bytes": f.stat().st_size, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        im.thumbnail((W - 12, W - 12), Image.Resampling.LANCZOS)
        x = 36 + ci * (W + 8)
        canvas.paste(im, (x, y + 38))
        d.text((x + 4, y + 38 + W - 12 + 7), lab, font=small, fill=(231, 225, 233))
canvas.save(T / "contact-sheet.jpg", quality=92)
(T / "output-manifest.json").write_text(json.dumps({"workflow": "official ComfyUI Image-to-Material", "maps": meta}, indent=2), encoding="utf-8")
print("sheet", T / "contact-sheet.jpg")

