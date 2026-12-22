"""Read-only GLB validator for the Phase 4 frozen-pool asset family.

Parses each exported GLB (header + JSON chunk + BIN chunk), counts triangles and
vertices from the actual index accessors, gathers bounds, materials, attributes,
embedded image payload sizes and extensions, and checks the contract budgets.

Run: host python ice_pool_validate.py
Writes: atlas/benchmark/phase4/sources/Phase4_Ice_pool_validation.json
"""
from __future__ import annotations

import json
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
P4 = HERE.parent
ROOT = P4.parent.parent.parent          # repo root F:\jayhooncse
EXPORTS = ROOT / "atlas" / "assets" / "models" / "benchmarks"
SOURCES = P4 / "sources"

ASSETS = {
    "Phase4_IcePoolIceSheet": dict(tris=(25000, 65000), mb=12.0, mats=20),
    "Phase4_IcePoolShoreA": dict(tris=(6000, 20000), mb=3.0, mats=20),
    "Phase4_IcePoolShoreB": dict(tris=(6000, 20000), mb=3.0, mats=20),
    "Phase4_IceMarshReedA": dict(tris=(2000, 9000), mb=1.5, mats=20),
    "Phase4_IceMarshReedB": dict(tris=(2000, 9000), mb=1.5, mats=20),
    "Phase4_IceDeadTree": dict(tris=(12000, 30000), mb=3.5, mats=20),
}


def parse_glb(path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and total == len(data), f"bad GLB header {path}"
    off = 12
    js = None
    binlen = 0
    while off < total:
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binlen = clen
        off += 8 + clen
    return js, binlen, len(data)


def main():
    report = {}
    ok_all = True
    for name, lim in ASSETS.items():
        p = EXPORTS / f"{name}.glb"
        if not p.exists():
            report[name] = {"exists": False}
            ok_all = False
            continue
        js, binlen, nbytes = parse_glb(p)
        accessors = js["accessors"]
        tris = verts = prims = 0
        attrs = set()
        mats_used = set()
        has_uv = has_col = has_nrm = True
        for mesh in js.get("meshes", []):
            for pr in mesh["primitives"]:
                prims += 1
                at = pr["attributes"]
                attrs.update(at.keys())
                verts += accessors[at["POSITION"]]["count"]
                if "indices" in pr:
                    tris += accessors[pr["indices"]]["count"] // 3
                else:
                    tris += accessors[at["POSITION"]]["count"] // 3
                if "material" in pr:
                    mats_used.add(pr["material"])
                has_uv &= "TEXCOORD_0" in at
                has_col &= "COLOR_0" in at
                has_nrm &= "NORMAL" in at
        # bounds from POSITION accessors (glTF is Y-up: (x, z_blender, -y_blender))
        mn = [1e9] * 3
        mx = [-1e9] * 3
        for mesh in js.get("meshes", []):
            for pr in mesh["primitives"]:
                a = accessors[pr["attributes"]["POSITION"]]
                for i in range(3):
                    mn[i] = min(mn[i], a["min"][i])
                    mx[i] = max(mx[i], a["max"][i])
        bmin = [round(mn[0], 3), round(-mx[2], 3), round(mn[1], 3)]
        bmax = [round(mx[0], 3), round(-mn[2], 3), round(mx[1], 3)]
        mats = [m["name"] for m in js.get("materials", [])]
        imgs = js.get("images", [])
        img_info = []
        for im in imgs:
            bv = js["bufferViews"][im["bufferView"]]
            img_info.append({"mime": im.get("mimeType"), "bytes": bv["byteLength"]})
        tex_mats = []
        for m in js.get("materials", []):
            pbr = m.get("pbrMetallicRoughness", {})
            if "baseColorTexture" in pbr or "normalTexture" in m or "metallicRoughnessTexture" in pbr:
                tex_mats.append(m["name"])
        mb = nbytes / (1024 * 1024)
        tri_ok = lim["tris"][0] <= tris <= lim["tris"][1]
        mb_ok = mb <= lim["mb"]
        mat_ok = len(mats) <= lim["mats"]
        stats = json.loads((SOURCES / f"{name}_stats.json").read_text(encoding="utf-8"))
        stats_tris = stats["triangles"]
        ok = tri_ok and mb_ok and mat_ok and (stats_tris == tris)
        ok_all &= ok
        report[name] = {
            "exists": True, "ok": ok, "glb": str(p), "glb_bytes": nbytes, "mb": round(mb, 3),
            "triangles": tris, "vertices_glb": verts, "primitives": prims, "nodes": len(js.get("nodes", [])),
            "meshes": len(js.get("meshes", [])),
            "materials": mats, "materials_used": len(mats_used),
            "textured_materials": tex_mats, "images": img_info,
            "extensions_used": js.get("extensionsUsed", []),
            "attributes_all_primitives": sorted(attrs),
            "every_primitive_has_NORMAL": has_nrm, "every_primitive_has_TEXCOORD_0": has_uv,
            "every_primitive_has_COLOR_0": has_col,
            "bounds_gltf_yup_min": [round(v, 3) for v in mn], "bounds_gltf_yup_max": [round(v, 3) for v in mx],
            "bounds_blender_min": bmin, "bounds_blender_max": bmax,
            "size_xyz_blender": [round(bmax[i] - bmin[i], 3) for i in range(3)],
            "stats_json_triangles": stats_tris,
            "checks": {"tri_budget": tri_ok, "size_budget": mb_ok, "material_budget": mat_ok, "stats_match": stats_tris == tris},
        }
        print(f"{name:26s} tris={tris:6d} verts={verts:6d} mb={mb:6.3f} mats={len(mats):2d} "
              f"bounds={bmin}..{bmax} imgs={len(img_info)} OK={ok}")

    # render / preview inventory
    renders = sorted(p.name for p in (P4 / "renders").glob("Phase4_Ice*.png"))
    blends = sorted(p.name for p in SOURCES.glob("Phase4_Ice*.blend"))
    report["_summary"] = {"all_ok": ok_all, "renders": renders, "blend_sources": blends,
                          "render_count": len(renders)}
    out = SOURCES / "Phase4_Ice_pool_validation.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("ALL_OK", ok_all, "renders", len(renders), "blends", len(blends))
    print("wrote", out)


if __name__ == "__main__":
    main()
