"""Texture-budget optimizer for ATLAS GLB assets (no external services).

Rewrites embedded raster images to bounded-resolution JPEG in place inside the
GLB buffer (bufferView offsets stay valid; only the view length shrinks and the
unused gap is zero-padded). Geometry, UVs, normals, materials and node hierarchy
are untouched. Editable .blend sources / generator scripts remain the authority.

Usage:
  python optimize_glb.py [--cap 512] [--hero-cap 768] [--quality 86] file.glb ...
  python optimize_glb.py --phase4          # all atlas/assets/models/benchmarks/Phase4_*.glb
"""
from __future__ import annotations

import argparse
import io
import json
import re
import struct
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ATLAS = HERE.parent.parent
BENCH = ATLAS / "assets" / "models" / "benchmarks"
WEB = ATLAS / "web" / "assets" / "models" / "benchmarks"
HERO_PATTERNS = [
    "Phase2_IcePalace", "Phase2_CandyFountain", "Phase2_CandyClocktower", "Phase2_GrassInn",
    "Phase2_GrassApothecary", "Phase2_GrassBridge", "Phase2_IceBridge", "Phase2_CandyCarriage",
    "Hearthglow_Cottage", "Sugarplum_Confectionery", "Frostgate_Gatehouse",
    "Phase3_CandyCastle", "Phase3_CandyGate", "Phase3_IceMountain", "Phase3_IceJetty", "Phase3_GrassWell","Phase4_IcePoolIceSheet","Phase4_IceJetty",
    "Phase4_CandyRockCandyA", "Phase4_CandyRockCandyB", "Phase4_CandyRockCandyC", "Phase4_HorizonRangeA", "Phase4_HorizonRangeB", "Phase4_HorizonRangeC",
    "Phase3_CandyTowerA", "Phase3_CandyTowerB", "Phase3_CandyTowerC", "Phase3_CandyTowerD", "Phase3_CandyTowerE", "Phase3_CandyTowerF",
    "Phase3_CandyWallSegment", "Phase3_CandyWallTower", "Phase3_IceWallSegment", "Phase3_IceWallTower",
]
JPEG_SAFE_SUFFIXES = ("_basecolor", "_normal", "_roughness", "_ao", "_height", "_emissive")


def optimize(path: Path, cap: int, hero_cap: int, quality: int) -> dict:
    data = path.read_bytes()
    if data[:4] != b"glTF":
        raise ValueError(f"{path} is not a GLB")
    _, version, total = struct.unpack_from("<4sII", data, 0)
    off, chunks = 12, []
    while off < total:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunks.append([ctype, data[off + 8:off + 8 + clen]])
        off += 8 + clen
    j = json.loads(chunks[0][1].decode("utf-8"))
    binc = bytearray(next(c for t, c in chunks if t == 0x004E4942))
    original_bin = bytes(binc)
    use_cap = hero_cap if any(p in path.name for p in HERO_PATTERNS) else cap
    before = len(data)
    img_before = img_after = 0
    changed = 0
    replacements = {}
    for idx, img in enumerate(j.get("images", [])):
        if "bufferView" not in img:
            continue
        bv = j["bufferViews"][img["bufferView"]]
        start = bv.get("byteOffset", 0)
        length = bv["byteLength"]
        raw = original_bin[start:start + length]
        img_before += len(raw)
        try:
            im = Image.open(io.BytesIO(raw))
            orig_mode = im.mode
            if max(im.size) > use_cap:
                sc = use_cap / max(im.size)
                im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.Resampling.LANCZOS)
            # Keep alpha only if the image genuinely has non-opaque pixels.
            has_alpha = False
            if im.mode in ("RGBA", "LA"):
                a = im.getchannel("A")
                has_alpha = a.getextrema()[0] < 250
            if im.mode in ("I;16", "I;16B", "I"):
                arr = im.point(lambda p: p * (1 / 256)).convert("L")
                im = arr
            if orig_mode == "L" or im.mode == "L":
                im = im.convert("L")
            elif not has_alpha:
                im = im.convert("RGB")
            buf = io.BytesIO()
            if has_alpha:
                im.save(buf, "PNG", optimize=True)
                mime = "image/png"
            else:
                im.save(buf, "JPEG", quality=quality, optimize=True, progressive=False)
                mime = "image/jpeg"
            new_img = buf.getvalue()
            # Only accept if smaller (or if it is still oversized); JPEG of a
            # normal map can occasionally be larger than a tiny PNG.
            if len(new_img) >= len(raw):
                new_img, mime = raw, img.get("mimeType", "image/png")
            if len(new_img) <= length:
                replacements[img["bufferView"]] = new_img
                img_after += len(new_img)
                if len(new_img) != len(raw):
                    changed += 1
            else:
                img_after += len(raw)
        except Exception as e:
            img_after += len(raw)
            print(f"  image {idx} skipped: {e}")
    # Compact the binary buffer: every bufferView is re-emitted (4-byte aligned)
    # in its original order and its byteOffset/byteLength updated. This removes
    # the dead space left by shrinking embedded textures, which is essential to
    # the GLB-size win while leaving geometry/accessor contents bit-identical.
    new_bin = bytearray()
    for bvid, bv in enumerate(j.get("bufferViews", [])):
        old_off = bv.get("byteOffset", 0)
        old_len = bv["byteLength"]
        raw = replacements.get(bvid)
        if raw is None:
            raw = original_bin[old_off:old_off + old_len]
        pad = (-len(new_bin)) % 4
        if pad:
            new_bin += b"\x00" * pad
        bv["byteOffset"] = len(new_bin)
        bv["byteLength"] = len(raw)
        new_bin += raw
    for img in j.get("images", []):
        if "bufferView" in img and img["bufferView"] in replacements:
            img["mimeType"] = "image/jpeg" if replacements[img["bufferView"]].startswith(b"\xff\xd8") else "image/png"
    if j.get("buffers"):
        j["buffers"][0]["byteLength"] = len(new_bin)
    js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    js += b" " * ((4 - len(js) % 4) % 4)
    new_chunks = [(0x4E4F534A, js), (0x004E4942, bytes(new_bin))]
    out = bytearray(struct.pack("<4sII", b"glTF", 2, 12 + sum(8 + len(c) for _, c in new_chunks)))
    for ctype, c in new_chunks:
        out += struct.pack("<II", len(c), ctype) + c
    path.write_bytes(out)
    return {"file": path.name, "bytes_before": before, "bytes_after": len(out),
            "image_bytes_before": img_before, "image_bytes_after": img_after,
            "images_rewritten": changed, "cap": use_cap, "quality": quality}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--phase4", action="store_true")
    ap.add_argument("--cap", type=int, default=512)
    ap.add_argument("--hero-cap", type=int, default=768)
    ap.add_argument("--quality", type=int, default=86)
    args = ap.parse_args()
    files = [Path(f).resolve() for f in args.files]
    if args.phase4 or not files:
        files += sorted(BENCH.glob("Phase4_*.glb"))
    results = []
    for f in files:
        if not f.exists():
            print("missing", f)
            continue
        r = optimize(f, args.cap, args.hero_cap, args.quality)
        web = WEB / f.name
        if web.exists():
            web.write_bytes(f.read_bytes())
            r["web_copy_updated"] = True
        results.append(r)
        print(f"{r['file']}: {r['bytes_before']/1e6:.2f} MB -> {r['bytes_after']/1e6:.2f} MB "
              f"(images {r['image_bytes_before']/1e6:.2f} -> {r['image_bytes_after']/1e6:.2f} MB, "
              f"rewritten {r['images_rewritten']}, cap {r['cap']})")
    report = HERE / "optimization_report.json"
    old = []
    if report.exists():
        try:
            old = json.loads(report.read_text(encoding="utf-8"))
        except Exception:
            old = []
    by_name = {r["file"]: r for r in old}
    for r in results:
        by_name[r["file"]] = r
    report.write_text(json.dumps(sorted(by_name.values(), key=lambda r: r["file"]), indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
