"""Independent GLB / stats verifier for the six Phase3_CandyTower repair assets.

Run with host Python (stdlib only):
  python candy_tower_repair_verify.py
Reads each exported GLB container, sums primitive triangle counts, inspects
materials / images / bounds, checks the 35k-95k tri, <=9 MB and <=20 material
budgets against the saved stats JSON, and writes a manifest beside the sources.
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
PHASE = BENCH / "phase3"
EXPORTS = BENCH.parent / "assets" / "models" / "benchmarks"
MODE = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and length == len(data), "bad GLB header"
    off = 12
    js, bin_chunk = None, None
    while off < length:
        clen, ctype = struct.unpack_from("<I4s", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == b"JSON":
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == b"BIN\x00":
            bin_chunk = chunk
        off += 8 + clen
    return js, bin_chunk, data


def tri_count(js):
    tris = 0
    prims = 0
    for mesh in js.get("meshes", []):
        for p in mesh.get("primitives", []):
            prims += 1
            mode = p.get("mode", 4)
            if "indices" in p:
                n = js["accessors"][p["indices"]]["count"]
            else:
                n = js["accessors"][p["attributes"]["POSITION"]]["count"]
            if mode == 4:
                tris += n // 3
    return tris, prims


def bounds(js):
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    verts = 0
    for mesh in js.get("meshes", []):
        for p in mesh.get("primitives", []):
            a = js["accessors"][p["attributes"]["POSITION"]]
            verts += a["count"]
            for i in range(3):
                mn[i] = min(mn[i], a["min"][i])
                mx[i] = max(mx[i], a["max"][i])
    return mn, mx, verts


def main():
    rows = []
    ok_all = True
    for suffix, label in zip("ABCDEF", ["Wafer Bell Tower", "Peppermint Lighthouse", "Licorice Spiral Spire", "Macaron Pagoda", "Candy-Corn Obelisk", "Soda Bottle Gables"]):
        name = f"Phase3_CandyTower{suffix}"
        glb = EXPORTS / f"{name}.glb"
        js, binc, data = read_glb(glb)
        tris, prims = tri_count(js)
        mn, mx, verts = bounds(js)
        # glTF is Y-up: Blender (x, y, z) -> glTF (x, z, -y)
        size_gltf = [round(mx[i] - mn[i], 3) for i in range(3)]
        blender_min = [round(mn[0], 3), round(-mx[2], 3), round(mn[1], 3)]
        blender_max = [round(mx[0], 3), round(-mn[2], 3), round(mx[1], 3)]
        mats = [m.get("name", "?") for m in js.get("materials", [])]
        imgs = js.get("images", [])
        img_bytes = 0
        for im in imgs:
            bv = js["bufferViews"][im["bufferView"]]
            img_bytes += bv["byteLength"]
        stats_path = PHASE / "sources" / f"{name}_stats.json"
        st = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.exists() else {}
        blend = PHASE / "sources" / f"{name}.blend"
        render = PHASE / "renders" / f"{name}_hero.png"
        tri_ok = 35000 <= tris <= 95000
        size_ok = len(data) <= 9 * 1024 * 1024
        mat_ok = len(mats) <= 20
        stats_match = st.get("triangles") == tris
        ok = tri_ok and size_ok and mat_ok and stats_match and blend.exists() and render.exists()
        ok_all = ok_all and ok
        row = dict(asset=name, label=label, glb=str(glb.relative_to(BENCH.parent.parent)).replace("\\", "/"),
                   blend=str(blend.relative_to(BENCH.parent.parent)).replace("\\", "/"),
                   render=str(render.relative_to(BENCH.parent.parent)).replace("\\", "/"),
                   triangles_glb=tris, triangles_stats=st.get("triangles"), vertices_glb=verts, primitives=prims,
                   materials=len(mats), material_names=mats, images=len(imgs), embedded_image_bytes=img_bytes,
                   glb_bytes=len(data), glb_mb=round(len(data) / 1048576, 3),
                   bounds_blender_min=blender_min, bounds_blender_max=blender_max, size_xyz_blender=size_gltf,
                   height_m=size_gltf[1], max_base_radius_xy=round(max(abs(blender_min[0]), abs(blender_max[0]), abs(blender_min[1]), abs(blender_max[1])), 3),
                   tri_ok=tri_ok, size_ok=size_ok, mat_ok=mat_ok, stats_match=stats_match,
                   stats_json_exists=stats_path.exists(), blend_exists=blend.exists(), render_exists=render.exists(), all_ok=ok)
        rows.append(row)
        print(f"{name} [{label}]: tris={tris} verts={verts} mats={len(mats)} glb={row['glb_mb']}MB h={size_gltf[1]}m size={size_gltf} ok={ok}")
    manifest = {"verified_by": "candy_tower_repair_verify.py (independent GLB parse)", "all_ok": ok_all, "assets": rows}
    out = PHASE / "sources" / "Phase3_CandyTower_repair_manifest.json"
    out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("ALL_OK", ok_all, "manifest:", out)


if __name__ == "__main__":
    main()
