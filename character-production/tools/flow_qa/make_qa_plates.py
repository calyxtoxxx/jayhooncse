#!/usr/bin/env python
"""Build honest visual-QA comparison plates for the Flow-derived r384 candidates.

Inputs are existing files only. AFTER renders are produced beforehand from the
exact target GLBs with reconstruction/render_glb.py into ../reports/visual/flow/qa/renders.
The only image operation applied to AFTER renders is crop-to-silhouette and a
uniform exposure lift; BEFORE previews are used unmodified. Nothing is repainted,
inpainted, retouched or generated.

Usage (bundled Pillow):
    python character-production/tools/flow_qa/make_qa_plates.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
CP = ROOT / "character-production"
QA = CP / "reports" / "visual" / "flow" / "qa"
RENDERS = QA / "renders"

FONT_REG = "C:/Windows/Fonts/segoeui.ttf"
FONT_SEMI = "C:/Windows/Fonts/seguisb.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_MONO = "C:/Windows/Fonts/consola.ttf"

BG = (15, 17, 23)
PANEL = (24, 27, 36)
PANEL_EDGE = (45, 51, 66)
TEXT = (238, 241, 246)
MUTED = (157, 167, 184)
DIM = (112, 122, 141)
AMBER = (236, 174, 81)
TEAL = (72, 202, 184)
RED = (236, 112, 112)
GREEN = (118, 211, 145)

EXPOSURE = 1.28  # uniform gain on AFTER renders only
CROPS = {
    "full": (300, 250, 1100, 1150),      # shared full-body crop for turnaround
    "jay_before": CP / "model/out/preview_jay_beauty.png",
    "sunghoon_before": CP / "model/out/preview_sunghoon_final_full.png",
}

CHARS = {
    "jay": {
        "name": "JAY",
        "role": "Rock guitarist · red plaid shirt, crossbody strap, red guitar on back, denim, red boots",
        "glb": "jay_flow_r384_d90k_flow4096.glb",
        "before": "model/out/preview_jay_beauty.png",
        "before_note": "original procedural build, posed performance preview (beauty render)",
        "verdict": "NOT READY FOR TURNAROUND  ·  front view reads; side is a projection failure",
        "verdict_color": RED,
        "front_note": "Front reads as Jay: face, plaid shirt, crossbody strap, boots. Hair edges and sleeve seams show projection slivers.",
        "threequarter_note": "Rear hair shell and dark halo; cheek, ear and collar break into smears and pale holes.",
        "side_note": "FAIL: two profiles superimposed, separate rear-head lobe, doubled guitar neck, floating rear ribbon.",
        "back_note": "Guitar headstock and strap turn to dark confetti; sleeve ends in a detached jagged ribbon; boots soft.",
        "views": {
            "front": "patchy hair outline; face seam; thumb/finger webbing",
            "threequarter": "rear-head shell, tears and halo",
            "side": "double profile; floating geometry",
            "back": "confetti headstock; detached sleeve ribbon",
        },
        "details": [
            ("jay_zoom_head_front.png", "HEAD · FRONT (textured)",
             ["Vertical seam through nose / philtrum / chin and wavy skin",
              "tone transition beside the hairline; irregular dark hair",
              "edge with pale slivers where front and back projection meet."]),
            ("jay_zoom_head_34.png", "HEAD · THREE-QUARTER (textured)",
             ["Rear of the hair mass tears into dark holes and skin-toned",
              "blobs; ear and cheek melt into a horizontal smear. A dark",
              "halo/shell sits behind the crown and extends onto the collar."]),
            ("jay_zoom_hands_front.png", "HANDS · FRONT (textured)",
             ["Both hands read as mitten-like fused masses with short stub",
              "fingers and web gaps; the screen-left hand bleeds red guitar",
              "texture, and thin shadow slivers trail beside both sleeves."]),
            ("jay_clay_zoom_head_34.png", "HEAD · THREE-QUARTER (clay, no texture)",
             ["Geometry is much smoother than the textured view: a single",
              "sculpted hair cap with soft jaw and ear. This proves the",
              "most visible 'halo' is a texture-projection defect, not spikes."]),
        ],
    },
    "sunghoon": {
        "name": "SUNGHOON",
        "role": "Crowned prince · gold crown, magenta/gold doublet, star staff, purple boots",
        "glb": "sunghoon_flow_r384_d80k_flow4096.glb",
        "before": "model/out/preview_sunghoon_final_full.png",
        "before_note": "original procedural build, full-body portrait preview",
        "verdict": "NOT READY FOR TURNAROUND  ·  front is the strongest view; profile loses the staff",
        "verdict_color": RED,
        "front_note": "Closest to the approved front: face, crown, magenta/gold doublet and pose read. Staff topper and sleeve edges carry fringe sheets.",
        "threequarter_note": "Duplicate rear ear / face / hair layer; puff sleeve splits into doubled lobes; staff topper degrades into shards.",
        "side_note": "FAIL: staff is absent in profile; two faces/crowns overlap; jagged black holes at ear, nape and shoulder puff; sleeve smear.",
        "back_note": "Reads as the back of the coat, crown and star staff; pink ghost ribbon runs beside the shaft; boot edges are soft.",
        "views": {
            "front": "staff-top fringe; sleeve/armpit ghost sheet",
            "threequarter": "duplicate rear face; broken sleeve",
            "side": "double profile; staff absent; torn shoulder",
            "back": "pink ghost ribbon by staff shaft",
        },
        "details": [
            ("sunghoon_zoom_head_front.png", "HEAD & STAFF · FRONT (textured)",
             ["Face and crown crest read well. The staff star is ringed by",
              "jagged black and magenta shards, and a striped ghost sheet",
              "hangs between the staff and the left shoulder/armpit. Hair",
              "edges carry a thin dark fringe; a faint seam runs down the cheek."]),
            ("sunghoon_zoom_head_34.png", "HEAD · THREE-QUARTER (textured)",
             ["A second ear, cheek and hair layer appears behind the head;",
              "the right puff sleeve shows a second flattened lobe, and gold",
              "ornament breaks into triangles. The staff topper collapses",
              "into a flat dark shape with little readable filigree."]),
            ("sunghoon_zoom_head_side.png", "HEAD & SHOULDER · SIDE (textured)",
             ["Two profiles and two crown readouts are superimposed. The",
              "rear skull, nape and puff sleeve tear into black holes and",
              "pink/white streaks. The staff and star are not visible at",
              "all in this orthographic-like profile."]),
            ("sunghoon_clay_zoom_head_front.png", "HEAD, HANDS & STAFF · FRONT (clay)",
             ["Cleaner silhouette without texture ghosts, but geometry is",
              "simplified: crown is a round-pronged arc, staff star is a thick",
              "plate with two loops instead of open filigree, hands are",
              "fused masses with shallow finger ridges. No halo in clay."]),
        ],
    },
}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def text(draw: ImageDraw.ImageDraw, xy, s, f, fill=TEXT, anchor="la"):
    draw.text(xy, s, font=f, fill=fill, anchor=anchor)


def wrap(draw: ImageDraw.ImageDraw, s: str, f, max_w: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rounded_paste(canvas: Image.Image, img: Image.Image, box, radius=18, border=True):
    x, y, w, h = box
    img = img.convert("RGB").resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    canvas.paste(img, (x, y), mask)
    if border:
        ImageDraw.Draw(canvas).rounded_rectangle(
            (x, y, x + w - 1, y + h - 1), radius=radius, outline=PANEL_EDGE, width=2)


def fit(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    r = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)


def image_panel(canvas, im, box, bg=PANEL, radius=18):
    """Contain an image inside a rounded panel of size box=(x,y,w,h)."""
    x, y, w, h = box
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), radius=radius, fill=bg, outline=PANEL_EDGE, width=2)
    fitted = fit(im.convert("RGB"), w - 8, h - 8)
    canvas.paste(fitted, (x + (w - fitted.width) // 2, y + (h - fitted.height) // 2))


def crop_silhouette(im: Image.Image, pad_frac=0.035) -> Image.Image:
    """Crop the rendered figure from the renderer's vertical gradient."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    h, w, _ = a.shape
    edge = np.concatenate([a[:, :24], a[:, -24:]], axis=1)
    bg = np.median(edge, axis=1)[:, None, :]  # per-row background estimate
    diff = np.abs(a - bg).max(axis=2)
    mask = diff > 14
    rows = np.where(mask.sum(axis=1) > 2)[0]
    cols = np.where(mask.sum(axis=0) > 2)[0]
    if len(rows) == 0 or len(cols) == 0:
        raise RuntimeError("silhouette detection failed")
    y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    p = int(pad_frac * max(y1 - y0, x1 - x0))
    return im.crop((max(0, x0 - p), max(0, y0 - p), min(w, x1 + p), min(h, y1 + p)))


def lifted(im: Image.Image) -> Image.Image:
    a = np.asarray(im.convert("RGB")).astype(np.float32) * EXPOSURE
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def header(canvas, eyebrow: str, title: str, subtitle: str, right_tag: str):
    d = ImageDraw.Draw(canvas)
    W = canvas.width
    text(d, (84, 58), eyebrow, font(FONT_SEMI, 25), TEAL)
    text(d, (84, 98), title, font(FONT_BOLD, 72), TEXT)
    text(d, (86, 190), subtitle, font(FONT_REG, 29), MUTED)
    # right status tag
    f = font(FONT_SEMI, 24)
    tw = d.textlength(right_tag, font=f)
    bx = W - 84 - tw - 44
    d.rounded_rectangle((bx, 80, W - 84, 132), radius=12, fill=(30, 35, 47), outline=PANEL_EDGE, width=2)
    text(d, (bx + 22, 106), right_tag, f, MUTED, anchor="lm")
    d.line((84, 246, W - 84, 246), fill=PANEL_EDGE, width=2)


def build_before_after(char_id: str) -> Path:
    c = CHARS[char_id]
    W, H = 2400, 2060
    canvas = Image.new("RGB", (W, H), BG)
    header(canvas, "CHARACTER PRODUCTION  /  VISUAL QA  /  FLOW r384",
           f"{c['name']} — Before / After",
           "Procedural baseline preview  vs.  current Flow-derived Hunyuan r384 + flow-projected candidate",
           "ACTUAL FILE RENDERS")
    d = ImageDraw.Draw(canvas)

    before = Image.open(CROPS[f"{char_id}_before"]).convert("RGB")
    after = lifted(crop_silhouette(Image.open(RENDERS / f"{char_id}_tex_front.png")))

    margin, gap = 84, 56
    col_w = (W - 2 * margin - gap) // 2
    label_y, img_y, img_h, cap_y = 286, 386, 1320, 1730

    for i, (tag, tag_color, heading, sub, img, cap_lines) in enumerate([
        ("BEFORE", AMBER, "Original procedural build",
         "Rejected-era baseline · authentic preview, unmodified",
         before,
         [f"Source: {c['before']}",
          c["before_note"] + ".",
          "Posed/staged differently from AFTER; not a like-for-like lighting or pose test."]),
        ("AFTER", TEAL, "Flow-derived r384 candidate",
         "Current target GLB · fresh render from the delivered mesh",
         after,
         [f"Source: reconstruction/work/flow_base/{c['glb']}",
          "Front view (az 0°, el 5°), moderngl render_glb.py · cropped to silhouette.",
          f"AFTER exposure lifted ×{EXPOSURE:.2f} for legibility only; no retouching or geometry edits."]),
    ]):
        x = margin + i * (col_w + gap)
        d.rounded_rectangle((x, label_y, x + 190, label_y + 46), radius=10, fill=tag_color)
        text(d, (x + 20, label_y + 23), tag, font(FONT_BOLD, 25), (16, 18, 24), anchor="lm")
        text(d, (x + 212, label_y + 4), heading, font(FONT_SEMI, 36), TEXT)
        text(d, (x + 2, label_y + 58), sub, font(FONT_REG, 24), MUTED)
        image_panel(canvas, img, (x, img_y, col_w, img_h))
        yy = cap_y
        for j, line in enumerate(cap_lines):
            f = font(FONT_MONO, 22) if j == 0 else font(FONT_REG, 24)
            for wl in wrap(d, line, f, col_w - 10):
                text(d, (x + 2, yy), wl, f, MUTED if j else DIM)
                yy += 32

    # verdict band
    by = 1912
    d.rounded_rectangle((84, by, W - 84, by + 82), radius=14, fill=(31, 26, 30), outline=(88, 52, 54), width=2)
    d.rounded_rectangle((84, by + 18, 96, by + 64), radius=5, fill=c["verdict_color"])
    text(d, (120, by + 41), "QA VERDICT", font(FONT_BOLD, 23), c["verdict_color"], anchor="lm")
    text(d, (302, by + 41), c["verdict"], font(FONT_SEMI, 29), TEXT, anchor="lm")
    text(d, (W - 108, by + 41), "Details: QA_CRITIQUE.md / .json", font(FONT_MONO, 22), DIM, anchor="rm")
    text(d, (84, H - 36), "Reference targets consulted: flow-output/selected/*_approved.jpg.  Images shown are the actual baseline preview and a fresh render of the actual target GLB.",
         font(FONT_REG, 21), DIM)

    out = QA / f"qa_{char_id}_before_after.png"
    canvas.save(out, optimize=True)
    return out


def build_turnaround(char_id: str) -> Path:
    c = CHARS[char_id]
    W, H = 3360, 1710
    canvas = Image.new("RGB", (W, H), BG)
    header(canvas, "CHARACTER PRODUCTION  /  VISUAL QA  /  FLOW r384",
           f"{c['name']} — Four-view turnaround",
           "Target candidate only · front / three-quarter / side / back · fresh moderngl renders of the delivered r384 GLB",
           "TEXTURED · SAME CAMERA")
    d = ImageDraw.Draw(canvas)
    views = [("front", "FRONT", "az 0°", TEAL), ("threequarter", "THREE-QUARTER", "az 45°", TEAL),
             ("side", "SIDE PROFILE", "az 90°", RED), ("back", "BACK", "az 180°", TEAL)]
    margin, gap = 84, 32
    card_w = (W - 2 * margin - 3 * gap) // 4
    top, img_h = 292, 850
    crop = CROPS["full"]
    for i, (view, label, az, color) in enumerate(views):
        x = margin + i * (card_w + gap)
        # label row
        d.ellipse((x + 2, top + 8, x + 24, top + 30), fill=color)
        text(d, (x + 38, top + 19), label, font(FONT_BOLD, 31), TEXT, anchor="lm")
        text(d, (x + card_w - 2, top + 19), az, font(FONT_MONO, 25), MUTED, anchor="rm")
        im = lifted(Image.open(RENDERS / f"{char_id}_tex_{view}.png").crop(crop))
        image_panel(canvas, im, (x, top + 52, card_w, img_h))
        # caption
        yy = top + 52 + img_h + 22
        d.rounded_rectangle((x, yy, x + card_w, yy + 278), radius=14, fill=PANEL, outline=PANEL_EDGE, width=2)
        text(d, (x + 22, yy + 18), "WHAT THE VIEW SHOWS", font(FONT_SEMI, 21), DIM)
        lines = wrap(d, c[f"{view}_note"], font(FONT_REG, 26), card_w - 44)
        for k, line in enumerate(lines[:8]):
            text(d, (x + 22, yy + 54 + k * 33), line, font(FONT_REG, 26), TEXT)

    fy = 1616
    d.line((84, fy, W - 84, fy), fill=PANEL_EDGE, width=2)
    text(d, (84, fy + 24), f"SOURCE  reconstruction/work/flow_base/{c['glb']}", font(FONT_MONO, 23), DIM)
    text(d, (W - 84, fy + 24), f"Render: render_glb.py · el 5° · 1400 px · shared crop box · AFTER exposure ×{EXPOSURE:.2f}, no retouching",
         font(FONT_REG, 23), DIM, anchor="ra")
    text(d, (84, fy + 62), "Verdict: " + c["verdict"], font(FONT_SEMI, 24), c["verdict_color"])

    out = QA / f"qa_{char_id}_turnaround_4view.png"
    canvas.save(out, optimize=True)
    return out


def build_details(char_id: str) -> Path:
    c = CHARS[char_id]
    W, H = 2880, 2140
    canvas = Image.new("RGB", (W, H), BG)
    header(canvas, "CHARACTER PRODUCTION  /  VISUAL QA  /  FLOW r384",
           f"{c['name']} — Defect evidence sheet",
           "Inspection closeups rendered from the delivered GLB (moderngl, el 5°) · textured and clay as labelled · exposure lifted for legibility only",
           "CLOSEUPS")
    d = ImageDraw.Draw(canvas)
    margin, gap = 84, 40
    cw = (W - 2 * margin - gap) // 2
    ih = 760
    ch = 838
    for i, (fname, label, bullets) in enumerate(c["details"]):
        col, row = i % 2, i // 2
        x = margin + col * (cw + gap)
        y = 280 + row * ch
        text(d, (x + 2, y + 18), label, font(FONT_SEMI, 29), TEXT, anchor="lm")
        im = lifted(Image.open(RENDERS / fname))
        image_panel(canvas, im, (x, y + 48, ih, ih))
        bx, bw = x + ih + 30, cw - ih - 30
        d.rounded_rectangle((bx, y + 48, bx + bw - 1, y + 48 + ih - 1), radius=16, fill=PANEL, outline=PANEL_EDGE, width=2)
        text(d, (bx + 26, y + 78), "OBSERVED", font(FONT_SEMI, 21), TEAL)
        yy = y + 124
        for b in [" ".join(bullets)]:
            first = True
            for wl in wrap(d, b, font(FONT_REG, 26), bw - 88):
                text(d, (bx + 26, yy), "•" if first else " ", font(FONT_BOLD, 24), TEAL)
                text(d, (bx + 54, yy), wl, font(FONT_REG, 26), TEXT)
                yy += 35
                first = False
            yy += 12
    text(d, (84, H - 40), "These are actual rendered outputs from the candidate; defects are present in the delivered mesh/texture projection and are documented in QA_CRITIQUE.md.",
         font(FONT_REG, 22), DIM)
    out = QA / f"qa_{char_id}_detail_evidence.png"
    canvas.save(out, optimize=True)
    return out


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT.resolve())).replace("\\", "/")


def main():
    QA.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for cid in CHARS:
        outputs.append(build_before_after(cid))
        outputs.append(build_turnaround(cid))
        outputs.append(build_details(cid))
    manifest = {
        "generated_by": "character-production/tools/flow_qa/make_qa_plates.py",
        "after_exposure_gain": EXPOSURE,
        "after_treatment": "crop to shared render region (turnaround) or silhouette (before/after); uniform brightness gain on AFTER only; no retouching, inpainting, or geometry edits",
        "before_treatment": "none (original procedural preview files)",
        "renderer": "character-production/reconstruction/render_glb.py (moderngl), az 0/45/90/180, el 5, 1400 px; clay via --clay",
        "sources": {
            cid: {
                "before": {"path": rel(CP / CHARS[cid]["before"]), "sha256": sha256(CP / CHARS[cid]["before"])},
                "after_glb": {"path": rel(CP / "reconstruction/work/flow_base" / CHARS[cid]["glb"]),
                              "sha256": sha256(CP / "reconstruction/work/flow_base" / CHARS[cid]["glb"])},
            } for cid in CHARS
        },
        "outputs": [{"path": rel(p), "sha256": sha256(p), "bytes": p.stat().st_size,
                     "size": list(Image.open(p).size)} for p in outputs],
        "render_inputs_inspected": sorted(rel(p) for p in RENDERS.glob("*.png")),
    }
    (QA / "qa_plate_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for p in outputs:
        print("wrote", p, p.stat().st_size)


if __name__ == "__main__":
    main()
