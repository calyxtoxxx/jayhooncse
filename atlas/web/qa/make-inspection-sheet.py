"""Build the QA visual-inspection contact sheet from capture-inspection.mjs output."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).resolve().parent
reports = here / "reports" / "current"
shots = reports / "shots"
selected = [
    ("01-world-overview", "01  World overview", "Ice / hill / Candy — connected by the two canonical trails"),
    ("02-world-alt-angle", "02  South-west reverse angle", "Second world angle confirms connectivity and spacing"),
    ("03-hill-hero", "03  Hill hero", "Treehouse, meadow, hamlets and open sightline"),
    ("04-treehouse-portrait", "04  Treehouse portrait", "Baku GLB seated by measured stair foot"),
    ("05-treehouse-ground", "05  Treehouse at ground level", "Stair foot flush with terrain, gables and bridge"),
    ("06-fireside-ground", "06  Fireside terrace", "Levelled hill terrace; characters and logs share one datum"),
    ("08-grasslands-cottage", "07  Grass Lands cottage", "Stone footing, timber frame, mullions and flower box"),
    ("09-grasslands-hamlet-wide", "08  Grass Lands hamlet", "Cottages seated on slope foundations"),
    ("21-grasslands-well", "09  Village well landmark", "Retaining plinth, stone ring, windlass, gable roof and bucket"),
    ("10-candy-gate-approach", "10  Candy gate approach", "Candy-cane pillars frame the raised portcullis and town"),
    ("11-candy-main-street", "11  Candy main street", "Frosting street, tiered floor, stalls facing the street"),
    ("12-candy-market-closeup", "12  Market counter close-up", "Food seated on measured countertops; stall faces street"),
    ("15-ice-entrance-ground", "13  Ice entrance from the snow", "Gatehouse, spires and stair seen from approach level"),
    ("16-ice-gate-portrait", "14  Ice mountain & stair", "Mouth, icicles, frozen stair and gatehouse"),
    ("18-ice-jetty-ground", "15  Jetty at lake level", "Piled deck top +0.515 m, lake sheet +0.14 m, canoe clear"),
    ("19-ice-lake-east", "16  Ice lake and forest", "Floes, snow firs and outer ridge"),
]

W = 2048
cols, rows = 4, 4
margin = 36
gap_x, gap_y = 20, 20
cell_w = (W - margin * 2 - gap_x * (cols - 1)) // cols
thumb_h = round(cell_w * 9 / 16)
cap_h = 60
header_h = 128
H = header_h + rows * (thumb_h + cap_h + gap_y) + 22
bg = (19, 17, 27)
panel = (29, 24, 38)
ink = (244, 239, 232)
muted = (184, 172, 180)
accent = (239, 173, 117)
img = Image.new("RGB", (W, H), bg)
draw = ImageDraw.Draw(img)


def font(name, size, bold=False):
    for fn in (name, "segoeuib.ttf" if bold else "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / fn), size)
        except OSError:
            pass
    return ImageFont.load_default()


serif = font("georgiab.ttf", 42)
sub = font("segoeui.ttf", 20)
cap = font("segoeuib.ttf", 21)
small = font("segoeui.ttf", 15)

draw.text((margin, 24), "ATLAS WORLD · ENVIRONMENT QA", font=serif, fill=ink)
draw.text((margin + 2, 80), "VISUAL INSPECTION   /   16 PLATES   /   1600 × 900   /   22 DEC 2026", font=small, fill=accent)
draw.text((W - margin - 500, 36), "Grounding · collision · routes · physical classes", font=sub, fill=muted)
draw.text((W - margin - 500, 68), "Companion evidence: world-audit.md · traversal-audit.md", font=small, fill=muted)
draw.line((margin, 108, W - margin, 108), fill=(77, 57, 72), width=2)

for i, (fn, title, desc) in enumerate(selected):
    r, c = divmod(i, cols)
    x = margin + c * (cell_w + gap_x)
    y = header_h + r * (thumb_h + cap_h + gap_y)
    path = shots / (fn + ".jpg")
    if not path.exists():
        draw.text((x + 6, y + 12), f"MISSING {fn}", font=cap, fill=(255, 130, 120))
        continue
    im = Image.open(path).convert("RGB").resize((cell_w, thumb_h), Image.Resampling.LANCZOS)
    draw.rounded_rectangle((x - 5, y - 5, x + cell_w + 5, y + thumb_h + cap_h - 1), radius=9, fill=panel)
    img.paste(im, (x, y))
    draw.rectangle((x, y, x + cell_w - 1, y + thumb_h - 1), outline=(86, 66, 82), width=1)
    draw.text((x + 3, y + thumb_h + 8), title, font=cap, fill=ink)
    draw.text((x + 3, y + thumb_h + 34), desc, font=small, fill=muted)

draw.text((margin, H - 30), "QA plates are generated from the live page by qa/capture-inspection.mjs · numeric evidence in qa/reports/current/", font=small, fill=muted)
out = reports / "inspection-contact-sheet.jpg"
img.save(out, quality=91, subsampling=1)
print("wrote", out, img.size)
