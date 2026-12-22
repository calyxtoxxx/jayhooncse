"""Phase 4 evidence: same-camera pairs for the 21 original views (before = Phase 3
final state, after = Phase 4 follow-up) plus a 16-plate close-up index for the
horizon ranges, Rock Candy ridge, lollipop trees and Ice marsh/pool."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent / "reports" / "current"
BEFORE, AFTER = ROOT / "phase4-before", ROOT / "shots"
EVID, PAIRS = ROOT / "phase4-evidence", ROOT / "phase4-evidence" / "pairs"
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
    "01-world-before-after": ("WORLD SILHOUETTE / HORIZON", [("01-world-overview", "World overview"), ("02-world-alt-angle", "World alternate angle")]),
    "02-grass-before-after": ("GRASS LANDS", [("03-hill-hero", "Hill hero / treehouse"), ("04-treehouse-portrait", "Treehouse portrait"), ("05-treehouse-ground", "Treehouse ground"), ("06-fireside-ground", "Fireside ground"), ("07-campfire-close", "Campfire close"), ("08-grasslands-cottage", "Grasslands cottage"), ("09-grasslands-hamlet-wide", "Hamlet wide"), ("20-forest-fir-close", "Forest fir / vegetation close"), ("21-grasslands-well", "Village well")]),
    "03-candy-before-after": ("CANDY KINGDOM", [("10-candy-gate-approach", "Gate approach"), ("11-candy-main-street", "Main street"), ("12-candy-market-closeup", "Market close-up"), ("13-candy-town-from-wall", "Town from wall / skyline"), ("14-candy-hamlet", "Outer hamlet")]),
    "04-ice-before-after": ("ICE KINGDOM / FROZEN MARSH", [("15-ice-entrance-ground", "Entrance ground"), ("16-ice-gate-portrait", "Gate portrait"), ("17-ice-mountain-flank", "Mountain flank"), ("18-ice-jetty-ground", "Frozen marsh jetty ground"), ("19-ice-lake-east", "Frozen marsh / pool from east")]),
}
for name, (_, views) in GROUPS.items():
    for slug, caption in views:
        a, b = Image.open(BEFORE / (slug + ".jpg")).convert("RGB"), Image.open(AFTER / (slug + ".jpg")).convert("RGB")
        tw, th = 786, 442
        im = Image.new("RGB", (tw * 2 + 36, th + 62), (17, 15, 23)); d = ImageDraw.Draw(im)
        for i, (src, label, col) in enumerate(((a, "BEFORE  ·  original camera frame", (245, 156, 128)), (b, "AFTER  ·  same position / target / FOV", (139, 221, 158)))):
            x = 12 + i * (tw + 12); d.text((x, 12), label, font=bold, fill=col)
            im.paste(src.resize((tw, th), Image.Resampling.LANCZOS), (x, 38)); d.rectangle((x, 38, x + tw - 1, 38 + th - 1), outline=(84, 66, 82), width=1)
        d.text((12, th + 44), f"{slug}  ·  {caption}", font=small, fill=(210, 198, 192)); im.save(PAIRS / f"{slug}-before-after.jpg", quality=92, subsampling=1)

for sheetname, (title, views) in GROUPS.items():
    cols, tw, th, gap, margin, header, row_h = 2, 376, 212, 22, 26, 106, 258
    pw = tw * 2 + 8; rows = (len(views) + cols - 1) // cols
    W, H = margin * 2 + cols * pw + (cols - 1) * gap, header + rows * row_h + 38
    sheet = Image.new("RGB", (W, H), (17, 15, 23)); d = ImageDraw.Draw(sheet)
    d.text((margin, 18), f"ATLAS  ·  PHASE 4 FOLLOW-UP  ·  {title}", font=serif, fill=(246, 240, 233))
    d.text((margin + 2, 68), "SAME-CAMERA BEFORE / AFTER  ·  ORIGINAL 21 INSPECTION VIEWS  ·  BEFORE = PHASE 3 FINAL  ·  AFTER = PHASE 4", font=small, fill=(239, 173, 117))
    d.line((margin, 92, W - margin, 92), fill=(78, 58, 74), width=2)
    for idx, (slug, caption) in enumerate(views):
        r, c = divmod(idx, cols); px = margin + c * (pw + gap); py = header + r * row_h
        d.text((px + 2, py + 2), f"{slug.split('-', 1)[0]}  ·  {caption}", font=bold, fill=(242, 231, 223))
        for i, (folder, lab, col) in enumerate(((BEFORE, "BEFORE", (255, 122, 110)), (AFTER, "AFTER", (128, 226, 148)))):
            x = px + i * (tw + 8); src = Image.open(folder / (slug + ".jpg")).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(src, (x, py + 26)); d.rectangle((x, py + 26, x + tw - 1, py + 26 + th - 1), outline=(86, 66, 82), width=1)
            d.rounded_rectangle((x + 6, py + 32, x + 62, py + 48), radius=4, fill=(20, 17, 25)); d.text((x + 12, py + 34), lab, font=tagf, fill=col)
    d.text((margin, H - 26), "Unedited original camera position, target and FOV. Phase 4 close-ups: reports/current/phase4-evidence/", font=small, fill=(184, 172, 180))
    sheet.save(ROOT / f"phase4-{sheetname}.jpg", quality=92, subsampling=1); print("wrote", sheetname, sheet.size)

items = [
    ("h01-horizon-ranges-midview", "Horizon massifs from the hill side · grounded ranges & snowfields"),
    ("h02-horizon-ranges-ice-side", "Ice Kingdom with authored horizon ranges"),
    ("r01-candy-rockcandy-ridge-wide", "Rock Candy ridge · authored crystal formations behind the city"),
    ("r02-rose-quartz-massif", "Rock Candy A · Rose Quartz Sugar Massif"),
    ("r03-mint-geode-crags", "Rock Candy B · Mint Geode Crags (hollow geode face)"),
    ("r04-berry-sherbet-spires", "Rock Candy C · Berry Sherbet Spires"),
    ("l01-peppermint-pinwheel-tree", "Candy Lollipop A · Peppermint Pinwheel Tree in-world"),
    ("l02-caramel-toffee-triple", "Candy Lollipop B · Caramel Toffee Triple in-world"),
    ("l03-sugar-rose-lollipop-bower", "Candy Lollipop C · Sugar-Rose Lollipop Bower in-world"),
    ("l04-candy-avenue-lollipop-grove", "Candy avenue · authored lollipop grove before the gate"),
    ("p01-ice-marsh-overview", "Ice frozen marsh/pool · authored sheet, banks, snag & reeds"),
    ("p02-ice-polynya-brash-detail", "Ice pool · open polynya with brash ice & slush collar"),
    ("p03-ice-shore-boulders", "Ice pool shore · snow-capped boulders, ledges & drift"),
    ("p04-ice-dead-tree-snag", "Ice marsh · rime-sheathed dead tree snag at the bank"),
    ("p05-ice-frozen-reeds", "Ice marsh · frozen cattail/reeds tussocks"),
    ("p06-ice-shelf-strata-detail", "Ice sheet · layered shelf strata, cracks & pressure ridge"),
]
W, cols, margin, gap, tw, th, cap = 2000, 4, 24, 12, 470, 264, 64
cw = (W - 2 * margin - (cols - 1) * gap) // cols; rows = (len(items) + cols - 1) // cols
H = 104 + rows * (th + cap + gap) + 16
sheet = Image.new("RGB", (W, H), (17, 15, 23)); d = ImageDraw.Draw(sheet)
d.text((margin, 16), "ATLAS  ·  PHASE 4 FOLLOW-UP  ·  LIVE-WORLD GEOMETRY CLOSE-UPS", font=serif, fill=(246, 240, 233))
d.text((margin + 2, 66), "16 IN-WORLD EVIDENCE PLATES  ·  AUTHORED HORIZON RANGES, ROCK CANDY RIDGE, LOLLIPOP TREES AND REBUILT ICE MARSH/POOL", font=small, fill=(239, 173, 117))
for i, (slug, caption) in enumerate(items):
    r, c = divmod(i, cols); x = margin + c * (cw + gap); y = 104 + r * (th + cap + gap); p = EVID / (slug + ".jpg")
    if p.exists():
        sheet.paste(Image.open(p).convert("RGB").resize((cw, th), Image.Resampling.LANCZOS), (x, y)); d.rectangle((x, y, x + cw - 1, y + th - 1), outline=(86, 66, 82), width=1)
        words, line, lines = caption.split(), "", []
        for word in words:
            trial = (line + " " + word).strip()
            if d.textlength(trial, font=bold) > cw - 4 and line: lines.append(line); line = word
            else: line = trial
        if line: lines.append(line)
        for li, ln in enumerate(lines[:2]): d.text((x + 2, y + th + 8 + li * 19), ln, font=bold, fill=(240, 231, 223))
        d.text((x + 2, y + th + 46), slug, font=small, fill=(160, 147, 158))
    else: d.text((x + 4, y + 20), "MISSING " + slug, font=bold, fill=(255, 120, 110))
out = ROOT / "phase4-repairs-contact.jpg"; sheet.save(out, quality=92, subsampling=1); print("wrote", out, sheet.size)
