"""Contact sheet for Phase 2: 20 live in-world plates across the three districts."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
reports = here / "reports" / "current"
shots = reports / "shots"
items = [
    ("34-phase2-grass-inn-full", "GRASS", "Hearth & Crumb inn / bakery"),
    ("35-phase2-grass-inn-bakery-detail", "GRASS", "Bakery bay, shelves & breads"),
    ("36-phase2-grass-apothecary-full", "GRASS", "The Stillroom apothecary + forge"),
    ("37-phase2-grass-bridge-brook", "GRASS", "Arched bridge, brook & cobbles"),
    ("38-phase2-grass-village-wide", "GRASS", "Hamlet grown into a village"),
    ("39-phase2-grass-tree-close", "GRASS", "Authored birch, roots & village"),
    ("40-phase2-candy-fountain-full", "CANDY", "Sugar fountain landmark"),
    ("41-phase2-candy-fountain-plaza", "CANDY", "Macaron plaza & public realm"),
    ("42-phase2-candy-clocktower", "CANDY", "Town hall clocktower & authored houses"),
    ("43-phase2-candy-market-street", "CANDY", "Market street with stalls & lamps"),
    ("44-phase2-candy-carriage-close", "CANDY", "Sugarplum delivery carriage"),
    ("45-phase2-candy-display-cart", "CANDY", "Street furniture ensemble"),
    ("46-phase2-ice-palace-full", "ICE", "Rimecourt Palace, full silhouette"),
    ("47-phase2-ice-palace-gameplay", "ICE", "Palace approach at gameplay distance"),
    ("48-phase2-ice-palace-portal", "ICE", "Carved portal & heraldry"),
    ("49-phase2-ice-bridge-approach", "ICE", "Palace Way skybridge"),
    ("50-phase2-ice-bridge-landing", "ICE", "Bridge landing, statues & lanterns"),
    ("51-phase2-ice-crystal-garden", "ICE", "Authored crystal garden"),
    ("52-phase2-ice-sentinel-statue", "ICE", "Frost owl, lantern & obelisk"),
    ("53-phase2-ice-skyline-crystals", "ICE", "Crystal skyline over the Ice Kingdom"),
]
W = 2000
cols, margin, gap, cap_h = 5, 28, 14, 72
cell_w = (W - 2 * margin - (cols - 1) * gap) // cols
thumb_h = round(cell_w * 9 / 16)
row_h = thumb_h + cap_h + gap
rows = (len(items) + cols - 1) // cols
header_h = 118
H = header_h + rows * row_h + 34
bg, panel, ink, muted, accent = (17, 15, 23), (29, 24, 38), (244, 239, 232), (184, 172, 180), (239, 173, 117)
dist_col = {"GRASS": (142, 190, 110), "CANDY": (246, 156, 182), "ICE": (126, 200, 232)}
img = Image.new("RGB", (W, H), bg)
d = ImageDraw.Draw(img)


def font(name, size):
    for fn in (name, "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / fn), size)
        except OSError:
            pass
    return ImageFont.load_default()


serif, bold, tagf, small = font("georgiab.ttf", 40), font("segoeuib.ttf", 17), font("segoeuib.ttf", 11), font("segoeui.ttf", 12)
d.text((margin, 20), "ATLAS  ·  PHASE 2  WORLD ASSET PRODUCTION", font=serif, fill=ink)
d.text((margin + 2, 74), "36 ORIGINAL ASSETS  /  THREE REBUILT DISTRICTS  /  20 LIVE IN-WORLD PLATES  /  1600 × 900  /  BLENDER 5.3.1 + THREE.JS", font=small, fill=accent)
d.line((margin, 104, W - margin, 104), fill=(77, 57, 72), width=2)
for i, (name, district, caption) in enumerate(items):
    r, c = divmod(i, cols)
    x = margin + c * (cell_w + gap)
    y = header_h + r * row_h
    d.rounded_rectangle((x - 4, y - 4, x + cell_w + 4, y + thumb_h + cap_h), radius=8, fill=panel)
    path = shots / (name + ".jpg")
    if not path.exists():
        d.text((x + 8, y + 10), "MISSING " + name, font=bold, fill=(255, 130, 120))
        continue
    im = Image.open(path).convert("RGB").resize((cell_w, thumb_h), Image.Resampling.LANCZOS)
    img.paste(im, (x, y))
    d.rectangle((x, y, x + cell_w - 1, y + thumb_h - 1), outline=(86, 66, 82), width=1)
    col = dist_col.get(district, accent)
    d.rounded_rectangle((x + 2, y + thumb_h + 8, x + 2 + 52, y + thumb_h + 24), radius=4, fill=tuple(int(v * 0.25) for v in col))
    d.text((x + 8, y + thumb_h + 10), district, font=tagf, fill=col)
    d.text((x + 2, y + thumb_h + 30), caption, font=bold, fill=ink)
    d.text((x + 2, y + thumb_h + 52), name, font=small, fill=muted)
d.text((margin, H - 26), "Live-world plates: qa/capture-inspection.mjs · Editable sources and scripts: atlas/benchmark/phase2/ · Numeric QA: qa/reports/current/", font=small, fill=muted)
out = reports / "phase2-contact-sheet.jpg"
img.save(out, quality=92, subsampling=1)
print("wrote", out, img.size)
