"""Read-only delivery verification for the four Phase2 Grass Cottage variants.
Run with the host Python.  Parses each exported GLB container directly (no
Blender needed), recounts triangles/materials/images and checks the saved stats
and editable .blend files line up with the delivery limits.
"""
from __future__ import annotations
import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
PHASE2 = HERE.parent
EXPORTS = BENCH.parent / "assets" / "models" / "benchmarks"
LIMITS = dict(max_tris=55000, min_tris=20000, max_mb=7.0, max_mats=18)
NAMES = ["Phase2_GrassCottageA", "Phase2_GrassCottageB", "Phase2_GrassCottageC", "Phase2_GrassCottageD"]
ok_all = True
for name in NAMES:
    glb = EXPORTS / f"{name}.glb"
    raw = glb.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", raw, 0)
    assert magic == b"glTF" and version == 2 and length == len(raw)
    jlen, jtype = struct.unpack_from("<I4s", raw, 12)
    assert jtype == b"JSON"
    doc = json.loads(raw[20:20 + jlen].decode("utf-8"))
    bin_off = 20 + jlen
    blob = raw[bin_off + 8:]
    tris = 0
    prims = 0
    bmin = [1e9] * 3
    bmax = [-1e9] * 3
    for mesh in doc.get("meshes", []):
        for p in mesh["primitives"]:
            prims += 1
            idx = doc["accessors"][p["indices"]]
            tris += idx["count"] // 3
            pa = doc["accessors"][p["attributes"]["POSITION"]]
            for k in range(3):
                bmin[k] = min(bmin[k], pa["min"][k])
                bmax[k] = max(bmax[k], pa["max"][k])
    mats = doc.get("materials", [])
    images = doc.get("images", [])
    img_bytes = 0
    external = 0
    for im in images:
        if "bufferView" in im:
            img_bytes += doc["bufferViews"][im["bufferView"]]["byteLength"]
        else:
            external += 1
    # glTF is Y-up, -Z forward: (x, y, z)_gltf = (x, z, -y)_blender
    glb_mb = len(raw) / 1e6
    glb_mib = len(raw) / (1024 * 1024)
    blend = PHASE2 / "sources" / f"{name}.blend"
    sfile = PHASE2 / "sources" / f"{name}_stats.json"
    st = json.loads(sfile.read_text(encoding="utf-8"))
    above_grade_height = round(bmax[1], 3)
    checks = {
        "20k<=tris<=55k": LIMITS["min_tris"] <= tris <= LIMITS["max_tris"],
        "tris_match_stats": tris == st["triangles"],
        "glb<=7MB_decimal": glb_mb <= LIMITS["max_mb"],
        "materials<=18": len(mats) <= LIMITS["max_mats"],
        "skirt<=-4.3m": bmin[1] <= -4.3,
        "all_images_embedded": external == 0,
        "blend_exists": blend.exists() and blend.stat().st_size > 100000,
        "stats_match_export": st.get("glb_bytes") == len(raw),
    }
    ok = all(checks.values())
    ok_all &= ok
    print(f"== {name} == {'PASS' if ok else 'FAIL'}")
    print(f"   GLB {glb_mb:.3f} MB ({glb_mib:.3f} MiB), {len(raw)} bytes, {len(doc.get('meshes', []))} meshes / {prims} primitives")
    print(f"   triangles {tris}, vertices(source) {st['vertices']}, materials {len(mats)}, images {len(images)} embedded ({img_bytes/1e6:.2f} MB decoded image buffers)")
    print(f"   glTF bounds min {[round(v,3) for v in bmin]} max {[round(v,3) for v in bmax]} -> above-grade H {above_grade_height}, X width {bmax[0]-bmin[0]:.3f}, depth {bmax[2]-bmin[2]:.3f}, skirt bottom z={bmin[1]:.3f}")
    print(f"   source .blend {blend.stat().st_size/1e6:.2f} MB, stats {sfile.name}; nodes {[n.get('name') for n in doc.get('nodes', [])][:4]}...")
    failed = [k for k, v in checks.items() if not v]
    if failed:
        print("   FAILED:", failed)
print("ALL PASS" if ok_all else "SOME CHECKS FAILED")
