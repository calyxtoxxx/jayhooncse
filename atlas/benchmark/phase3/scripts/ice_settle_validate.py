"""Validate the Phase 3 Ice settlements / creatures / heraldry deliverables.

Host Python only (no Blender): parses GLB JSON + BIN chunks, embedded image dimensions, stats JSON,
1024x768 hero renders and .blend source presence. Prints a table and exits non-zero on any failure.
"""
from __future__ import annotations
import io
import json
import struct
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
P3 = HERE.parent
ROOT = P3.parents[2]
BENCH = ROOT / "atlas" / "assets" / "models" / "benchmarks"

SPECS = [
    ("Phase3_IceIglooA", 8000, 28000, 4.0),
    ("Phase3_IceIglooB", 8000, 28000, 4.0),
    ("Phase3_IceIglooC", 8000, 28000, 4.0),
    ("Phase3_IcePenguinA", 2000, 8000, 1.5),
    ("Phase3_IcePenguinB", 2000, 8000, 1.5),
    ("Phase3_IcePenguinC", 2000, 8000, 1.5),
    ("Phase3_IceGolem", 3000, 12000, 2.0),
    ("Phase3_IceGolemB", 3000, 12000, 2.0),
    ("Phase3_IceFlag", 3000, 10000, 2.0),
    ("Phase3_IceBanner", 3000, 10000, 2.0),
]


def parse_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and length == len(data), "bad GLB header"
    off = 12
    jl, jt = struct.unpack_from("<I4s", data, off)
    j = json.loads(data[off + 8: off + 8 + jl])
    off += 8 + jl
    bl, bt = struct.unpack_from("<I4s", data, off)
    binchunk = data[off + 8: off + 8 + bl]
    return j, binchunk


def image_dimensions(j, binchunk):
    dims = []
    for img in j.get("images", []):
        bv = j["bufferViews"][img["bufferView"]]
        raw = binchunk[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        im = Image.open(io.BytesIO(raw))
        dims.append((im.format, im.size[0], im.size[1], len(raw)))
    return dims


def main():
    ok = True
    rows = []
    print(f"{'asset':22s} {'tris':>6s} {'MB':>6s} {'size X x Y x Z (m)':>24s} {'tex':>4s} {'maxpx':>5s} {'status'}")
    for name, tmin, tmax, mbmax in SPECS:
        issues = []
        glb = BENCH / f"{name}.glb"
        blend = P3 / "sources" / f"{name}.blend"
        stf = P3 / "sources" / f"{name}_stats.json"
        hero = P3 / "renders" / f"{name}_hero.png"
        for p, label in ((glb, "glb"), (blend, "blend"), (stf, "stats"), (hero, "hero")):
            if not p.exists():
                issues.append(f"missing {label}")
        if issues:
            ok = False
            print(f"{name:22s} FAIL {issues}")
            continue
        j, binchunk = parse_glb(glb)
        tris = sum(j["accessors"][pr["indices"]]["count"] // 3 for m in j["meshes"] for pr in m["primitives"])
        size_mb = glb.stat().st_size / (1024 * 1024)
        st = json.loads(stf.read_text(encoding="utf-8"))
        size_xyz = st["size_xyz"]
        ims = image_dimensions(j, binchunk)
        maxpx = max([max(w, h) for _, w, h, _ in ims] or [0])
        hm = Image.open(hero)
        if hm.size != (1024, 768):
            issues.append(f"hero {hm.size}")
        if len(j.get("meshes", [])) == 0:
            issues.append("no meshes")
        if "animations" in j:
            issues.append("unexpected animations")
        if tris != st.get("triangles"):
            issues.append(f"tri mismatch glb {tris} stats {st.get('triangles')}")
        if not (tmin <= tris <= tmax):
            issues.append(f"tris {tris} outside {tmin}-{tmax}")
        if size_mb > mbmax + 1e-9:
            issues.append(f"size {size_mb:.2f}MB > {mbmax}MB")
        if maxpx > 1024:
            issues.append(f"texture {maxpx}px > 1024")
        if abs(size_mb * 1024 * 1024 - st.get("glb_bytes", -1)) > 1:
            issues.append("stats glb_bytes mismatch")
        status = "PASS" if not issues else "FAIL " + "; ".join(issues)
        if issues:
            ok = False
        rows.append((name, tris, size_mb, size_xyz, len(ims), maxpx, status, st.get("bounds_blender_min"), st.get("bounds_blender_max")))
        print(f"{name:22s} {tris:6d} {size_mb:6.2f} {str(size_xyz):>24s} {len(ims):4d} {maxpx:5d} {status}")
    print("\nBounds Blender (X right, +Y front, Z up):")
    for r in rows:
        print(f"  {r[0]:22s} min={r[7]} max={r[8]}")
    print("\nRESULT:", "ALL PASS" if ok else "FAILURES PRESENT")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
