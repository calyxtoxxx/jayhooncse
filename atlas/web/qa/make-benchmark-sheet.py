"""Contact sheet for the three authored benchmark assets (12 in-world plates)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
reports = here / "reports" / "current"
shots = reports / "shots"
rows = [
    ("GRASS LANDS  ·  HEARTHGLOW COTTAGE", [
        ("22-benchmark-cottage-full", "Full asset / world read"),
        ("23-benchmark-cottage-gameplay", "Gameplay distance"),
        ("24-benchmark-cottage-detail", "Porch, joinery & shingles"),
    ]),
    ("CANDY KINGDOM  ·  SUGARPLUM CONFECTIONERY", [
        ("25-benchmark-shop-full", "Full asset / silhouette"),
        ("26-benchmark-shop-gameplay", "Main-street gameplay"),
        ("27-benchmark-shop-detail", "Shopfront & display bay"),
        ("28-benchmark-shop-skyline", "Roof, turret & lighting"),
    ]),
    ("ICE KINGDOM  ·  FROSTGATE GATEHOUSE", [
        ("29-benchmark-gate-full", "Full asset / approach"),
        ("30-benchmark-gate-gameplay", "Gameplay distance"),
        ("31-benchmark-gate-arch-detail", "Carved arch & portcullis"),
        ("32-benchmark-gate-crown", "Crystal crown & skyline"),
        ("33-benchmark-gate-materials", "Material & lantern detail"),
    ]),
]
W = 1800
margin, gap, cap_h = 28, 14, 76
cols = 5
cell_w = (W - 2 * margin - (cols - 1) * gap) // cols
thumb_h = round(cell_w * 9 / 16)
row_h = thumb_h + cap_h + gap
header_h = 112
H = header_h + len(rows) * row_h + 34
bg, panel, ink, muted, accent = (17, 15, 23), (29, 24, 38), (244, 239, 232), (184, 172, 180), (239, 173, 117)
img = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(img)


def font(name, size):
    for fn in (name, "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / fn), size)
        except OSError:
            pass
    return ImageFont.load_default()


serif, bold, small = font("georgiab.ttf", 38), font("segoeuib.ttf", 18), font("segoeui.ttf", 14)
d.text((margin, 20), "ATLAS  ·  ASSET CRAFTSMANSHIP BENCHMARK", font=serif, fill=ink)
d.text((margin + 2, 72), "THREE AUTHORED ASSETS  /  12 IN-WORLD PLATES  /  1600 × 900  /  BLENDER 5.3.1 + THREE.JS", font=small, fill=accent)
d.line((margin, 98, W - margin, 98), fill=(77, 57, 72), width=2)
for ri, (title, items) in enumerate(rows):
    y0 = header_h + ri * row_h
    d.text((margin, y0), title, font=bold, fill=accent)
    for ci, (name, caption) in enumerate(items):
        x = margin + ci * (cell_w + gap)
        y = y0 + 26
        path = shots / (name + ".jpg")
        d.rounded_rectangle((x - 4, y - 4, x + cell_w + 4, y + thumb_h + cap_h), radius=8, fill=panel)
        if not path.exists():
            d.text((x + 8, y + 10), "MISSING " + name, font=bold, fill=(255, 130, 120))
            continue
        im = Image.open(path).convert("RGB").resize((cell_w, thumb_h), Image.Resampling.LANCZOS)
        img.paste(im, (x, y))
        d.rectangle((x, y, x + cell_w - 1, y + thumb_h - 1), outline=(86, 66, 82), width=1)
        d.text((x + 2, y + thumb_h + 10), caption, font=bold, fill=ink)
        d.text((x + 2, y + thumb_h + 34), name, font=small, fill=muted)
d.text((margin, H - 27), "Plates captured from the live world by qa/capture-inspection.mjs · editable .blend sources and generator scripts in atlas/benchmark/", font=small, fill=muted)
out = reports / "benchmark-contact-sheet.jpg"
img.save(out, quality=92, subsampling=1)
print("wrote", out, img.size)
