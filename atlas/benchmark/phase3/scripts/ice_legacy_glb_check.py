"""Lightweight GLB container check for the three Ice legacy deliverables.
Run with host Python: python ice_legacy_glb_check.py
"""
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GLB_DIR = ROOT / "atlas" / "assets" / "models" / "benchmarks"
STATS = Path(__file__).resolve().parents[1] / "sources"
for name in ("Phase3_IceMountain", "Phase3_IceWallSegment", "Phase3_IceWallTower"):
    p = GLB_DIR / f"{name}.glb"
    data = p.read_bytes()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    jlen, jtype = struct.unpack_from("<II", data, 12)
    doc = json.loads(data[20:20 + jlen].decode("utf-8"))
    tris = 0
    verts = 0
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for mesh in doc.get("meshes", []):
        for prim in mesh["primitives"]:
            if prim.get("mode", 4) != 4:
                continue
            if "indices" in prim:
                tris += doc["accessors"][prim["indices"]]["count"] // 3
            pos = doc["accessors"][prim["attributes"]["POSITION"]]
            verts += pos["count"]
            for i in range(3):
                mn[i] = min(mn[i], pos["min"][i])
                mx[i] = max(mx[i], pos["max"][i])
    imgs = doc.get("images", [])
    img_bytes = sum(doc["bufferViews"][im["bufferView"]]["byteLength"] for im in imgs if "bufferView" in im)
    st = json.loads((STATS / f"{name}_stats.json").read_text(encoding="utf-8"))
    print(f"{name}: magic={magic} v{ver} total={total} actual={len(data)} tris={tris} verts={verts} meshes={len(doc.get('meshes', []))} nodes={len(doc.get('nodes', []))} mats={len(doc.get('materials', []))} images={len(imgs)} imgBytes={img_bytes} gltf_yup_min={[round(v,3) for v in mn]} max={[round(v,3) for v in mx]} stats_tris={st['triangles']} stats_bytes={st['glb_bytes']}")
