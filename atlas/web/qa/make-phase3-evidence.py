"""Match-camera Phase 3 evidence: original 21 before/after pairs + close-up index.

Before plates: reports/current/phase3-before/ (captured from the unmodified
Phase 2 commit with the original camera definitions). After plates:
reports/current/shots/ (same definitions, same ordering, same FOV, recaptured
after repairs). Close-ups: reports/current/phase3-evidence/*.jpg.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent / "reports" / "current"
BEFORE, AFTER = ROOT / "phase3-before", ROOT / "shots"
EVID, PAIRS = ROOT / "phase3-evidence", ROOT / "phase3-evidence" / "pairs"
PAIRS.mkdir(parents=True, exist_ok=True)


def font(name, size):
    for fn in (name, "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(str(Path(r"C:\Windows\Fonts") / fn), size)
        except OSError:
            pass
    return ImageFont.load_default()


serif, bold, small, tagf = font("georgiab.ttf", 36), font("segoeuib.ttf", 16), font("segoeui.ttf", 12), font("segoeuib.ttf", 11)
GROUPS = {
    "01-world-before-after": ("WORLD SILHOUETTE", [("01-world-overview", "World overview"), ("02-world-alt-angle", "World alternate angle")]),
    "02-grass-before-after": ("GRASS LANDS", [("03-hill-hero", "Hill hero / treehouse"), ("04-treehouse-portrait", "Treehouse portrait"), ("05-treehouse-ground", "Treehouse ground"), ("06-fireside-ground", "Fireside ground"), ("07-campfire-close", "Campfire close"), ("08-grasslands-cottage", "Grasslands cottage"), ("09-grasslands-hamlet-wide", "Hamlet wide"), ("20-forest-fir-close", "Forest fir / vegetation close"), ("21-grasslands-well", "Village well")]),
    "03-candy-before-after": ("CANDY KINGDOM", [("10-candy-gate-approach", "Gate approach"), ("11-candy-main-street", "Main street"), ("12-candy-market-closeup", "Market close-up"), ("13-candy-town-from-wall", "Town from wall / skyline"), ("14-candy-hamlet", "Outer hamlet")]),
    "04-ice-before-after": ("ICE KINGDOM", [("15-ice-entrance-ground", "Entrance ground"), ("16-ice-gate-portrait", "Gate portrait"), ("17-ice-mountain-flank", "Mountain flank"), ("18-ice-jetty-ground", "Frozen pool jetty ground"), ("19-ice-lake-east", "Frozen pool from east")]),
}
# 1. Individual exact-frame pairs (1600x~490, each tile 786x442).
for name, (_, views) in GROUPS.items():
    for slug, caption in views:
        a, b = Image.open(BEFORE / (slug + ".jpg")).convert("RGB"), Image.open(AFTER / (slug + ".jpg")).convert("RGB")
        tw, th = 786, 442
        im = Image.new("RGB", (tw * 2 + 36, th + 62), (17, 15, 23))
        d = ImageDraw.Draw(im)
        for i, (src, label, col) in enumerate(((a, "BEFORE  ·  original camera frame", (245, 156, 128)), (b, "AFTER  ·  same position / target / FOV", (139, 221, 158)))):
            x = 12 + i * (tw + 12)
            d.text((x, 12), label, font=bold, fill=col)
            im.paste(src.resize((tw, th), Image.Resampling.LANCZOS), (x, 38))
            d.rectangle((x, 38, x + tw - 1, 38 + th - 1), outline=(84, 66, 82), width=1)
        d.text((12, th + 44), f"{slug}  ·  {caption}", font=small, fill=(210, 198, 192))
        im.save(PAIRS / f"{slug}-before-after.jpg", quality=92, subsampling=1)

# 2. District before/after sheets (2 pairs per row).
for sheetname, (title, views) in GROUPS.items():
    cols = 2
    tw, th = 376, 212
    pw, gap, margin, header, row_h = tw * 2 + 8, 22, 26, 106, 258
    rows = (len(views) + cols - 1) // cols
    W = margin * 2 + cols * pw + (cols - 1) * gap
    H = header + rows * row_h + 38
    sheet = Image.new("RGB", (W, H), (17, 15, 23))
    d = ImageDraw.Draw(sheet)
    d.text((margin, 18), f"ATLAS  ·  PHASE 3 LEGACY REPAIR  ·  {title}", font=serif, fill=(246, 240, 233))
    d.text((margin + 2, 68), "SAME-CAMERA BEFORE / AFTER  ·  ORIGINAL 21 INSPECTION VIEWS  ·  BEFORE = PHASE 2 COMMIT e5d67bb  ·  AFTER = PHASE 3 BUILD", font=small, fill=(239, 173, 117))
    d.line((margin, 92, W - margin, 92), fill=(78, 58, 74), width=2)
    for idx, (slug, caption) in enumerate(views):
        r, c = divmod(idx, cols)
        px = margin + c * (pw + gap)
        py = header + r * row_h
        d.text((px + 2, py + 2), f"{slug.split('-', 1)[0]}  ·  {caption}", font=bold, fill=(242, 231, 223))
        for i, (folder, lab, col) in enumerate(((BEFORE, "BEFORE", (255, 122, 110)), (AFTER, "AFTER", (128, 226, 148)))):
            x = px + i * (tw + 8)
            src = Image.open(folder / (slug + ".jpg")).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(src, (x, py + 26))
            d.rectangle((x, py + 26, x + tw - 1, py + 26 + th - 1), outline=(86, 66, 82), width=1)
            d.rounded_rectangle((x + 6, py + 32, x + 62, py + 48), radius=4, fill=(20, 17, 25))
            d.text((x + 12, py + 34), lab, font=tagf, fill=col)
    d.text((margin, H - 26), "Unedited original camera position, target and FOV for every plate. Close-up geometry evidence: reports/current/phase3-evidence/", font=small, fill=(184, 172, 180))
    sheet.save(ROOT / f"phase3-{sheetname}.jpg", quality=92, subsampling=1)
    print("wrote", ROOT / f"phase3-{sheetname}.jpg", sheet.size)

# 3. Close-up geometry evidence index (live-world detail shots, not asset renders).
items = [
    ("c01-candy-castle-entrance", "Sugarspire castle · entrance & towers"), ("c02-candy-castle-upper", "Sugarspire castle · gallery & crown"), ("c03-candy-tower-peppermint-lighthouse", "Tower B · Peppermint Lighthouse"), ("c04-candy-tower-macaron-pagoda", "Tower D · Macaron Pagoda"), ("c05-candy-tower-soda-bottle", "Tower F · Soda-Bottle Gables"),
    ("c06-candy-gate-front", "Rebuilt Candy gate · twin towers, arch, guardians"), ("c07-candy-wall-bay", "Candy curtain wall · authored bay"), ("c08-candy-marzipan-inn", "Marzipan Inn & Tea Garden"), ("c09-candy-toy-emporium", "Jellybean Toy Emporium"), ("c10-candy-peppermint-hamlet", "Peppermint Gable hamlet cottage"),
    ("c11-candy-lollipop-bouquet", "Lollipop Bouquet cotton tree"), ("c12-candy-waffle-softserve-tree", "Waffle Soft-Serve cotton tree"), ("i01-ice-mountain-portal", "Ice mountain-castle · carved portal"), ("i02-ice-mountain-southhall", "Ice mountain-castle · South Hall flank"), ("i03-ice-curtain-wall-bay", "Frozen curtain wall · authored bay"),
    ("i04-ice-curtain-wall-tower", "Frozen curtain wall · authored bastion"), ("i05-ice-community-igloo", "Ice settlement · community longhouse igloo"), ("i06-ice-classic-igloo", "Carved block igloo"), ("i07-ice-penguin", "Authored penguins · poses & plumage"), ("i08-ice-snow-golem", "Authored snow golems · carved snow/ice"),
    ("i09-ice-district-flag", "Ice district flag · pole & cloth"), ("i10-ice-heraldic-banner", "Ice heraldic wall banner"), ("i11-ice-jetty-detail", "Ice pool jetty · authored deck/piles"), ("i12-ice-pool-floes", "Frozen pool · authored fractured floes"), ("g01-grass-well-shaded-side", "Village well · stones, windlass, roof, banners"),
    ("g02-grass-swamp-pool", "New swamp pool & marsh garden"), ("g03-grass-swamp-dock-punt", "Swamp boardwalk & moored punt"), ("g04-grass-swamp-lilies", "Swamp lilies, reeds, log & willow"), ("g05-grass-authored-fir", "Authored conifers · near master & far LOD"), ("g06-grass-treehouse-surroundings", "Treehouse surroundings · authored ferns  "),
]
W, cols, margin, gap, tw, th, cap = 2000, 5, 24, 12, 376, 212, 62
cw = (W - 2 * margin - (cols - 1) * gap) // cols
rows = (len(items) + cols - 1) // cols
H = 104 + rows * (th + cap + gap) + 16
sheet = Image.new("RGB", (W, H), (17, 15, 23)); d = ImageDraw.Draw(sheet)
d.text((margin, 16), "ATLAS  ·  PHASE 3  ·  IN-WORLD GEOMETRY CLOSE-UPS", font=serif, fill=(246, 240, 233))
d.text((margin + 2, 66), "30 LIVE-WORLD EVIDENCE PLATES  ·  THE REPAIRED ASSETS AT THEIR ORIGINAL LOCATIONS  ·  SEPARATE FROM THE 21 MATCH-CAMERA BEFORE/AFTER VIEWS", font=small, fill=(239, 173, 117))
for i, (slug, caption) in enumerate(items):
    r, c = divmod(i, cols); x = margin + c * (cw + gap); y = 104 + r * (th + cap + gap)
    p = EVID / (slug + ".jpg")
    if p.exists():
        sheet.paste(Image.open(p).convert("RGB").resize((cw, th), Image.Resampling.LANCZOS), (x, y))
        d.rectangle((x, y, x + cw - 1, y + th - 1), outline=(86, 66, 82), width=1)
        # wrap caption
        words, line, lines = caption.split(), "", []
        for word in words:
            trial = (line + " " + word).strip()
            if d.textlength(trial, font=bold) > cw - 4 and line:
                lines.append(line); line = word
            else:
                line = trial
        if line: lines.append(line)
        for li, ln in enumerate(lines[:2]): d.text((x + 2, y + th + 8 + li * 19), ln, font=bold, fill=(240, 231, 223))
        d.text((x + 2, y + th + 46), slug, font=small, fill=(160, 147, 158))
    else:
        d.text((x + 4, y + 20), "MISSING " + slug, font=bold, fill=(255, 120, 110))
out = ROOT / "phase3-repairs-contact.jpg"; sheet.save(out, quality=92, subsampling=1); print("wrote", out, sheet.size)
