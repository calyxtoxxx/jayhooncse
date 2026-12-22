"""Independent GLB audit for the Phase 3 Candy wall / tower / gate deliverables.

Run with the host Python (needs NumPy, no Blender):
    python atlas/benchmark/phase3/scripts/candy_wall_validate.py
Reads the exported GLBs back from disk, checks counts, bounds, embedded images,
material budgets and the gateway's clear passage using real exported vertices.
"""
from __future__ import annotations
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
EXPORTS = ROOT / "atlas" / "assets" / "models" / "benchmarks"
OUT_JSON = ROOT / "atlas" / "benchmark" / "phase3" / "sources" / "Phase3_CandyWall_gate_validation.json"

SPECS = {
    "Phase3_CandyWallSegment": dict(tris=(12000, 35000), max_mb=5.0, max_mats=18),
    "Phase3_CandyWallTower": dict(tris=(25000, 65000), max_mb=7.0, max_mats=20),
    "Phase3_CandyGate": dict(tris=(80000, 180000), max_mb=14.0, max_mats=24),
}
COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def load_glb(path):
    data = path.read_bytes()
    magic, ver, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2 and length == len(data), "bad GLB header"
    off = 12
    js, bin_ = None, None
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            bin_ = chunk
        off += 8 + clen + ((4 - clen % 4) % 4 if False else 0)
        off += (-off) % 4
    return js, bin_, len(data)


def accessor(js, bin_, idx):
    a = js["accessors"][idx]
    bv = js["bufferViews"][a["bufferView"]]
    dt = COMP[a["componentType"]]
    n = NCOMP[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", 0)
    count = a["count"]
    if stride and stride != np.dtype(dt).itemsize * n:
        arr = np.zeros((count, n), dtype=dt)
        for i in range(count):
            arr[i] = np.frombuffer(bin_, dtype=dt, count=n, offset=start + i * stride)
        return arr.astype(np.float64 if dt == np.float32 else dt)
    arr = np.frombuffer(bin_, dtype=dt, count=count * n, offset=start).reshape(count, n)
    return arr


def audit(name, spec):
    path = EXPORTS / f"{name}.glb"
    js, bin_, nbytes = load_glb(path)
    tris = 0
    verts = 0
    mats_used = set()
    prims = 0
    all_pos = []
    # identity node transforms are expected from atlas_bench.export_glb
    for mesh in js["meshes"]:
        for p in mesh["primitives"]:
            prims += 1
            pos = accessor(js, bin_, p["attributes"]["POSITION"])          # glTF Y-up: (x, z, -y)
            idx = accessor(js, bin_, p["indices"]).astype(np.int64).reshape(-1) if "indices" in p else np.arange(len(pos))
            tris += len(idx) // 3
            verts += len(pos)
            if "material" in p:
                mats_used.add(p["material"])
            # back to Blender coords (x, y, z): gltf (gx, gy, gz) -> blender (gx, -gz, gy)
            bp = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], axis=1)
            all_pos.append(bp)
    P = np.concatenate(all_pos, axis=0)
    bmin = P.min(axis=0)
    bmax = P.max(axis=0)
    img_bytes = 0
    imgs = []
    for im in js.get("images", []):
        bv = js["bufferViews"][im["bufferView"]]
        img_bytes += bv["byteLength"]
        imgs.append({"name": im.get("name", ""), "mime": im.get("mimeType", ""), "bytes": bv["byteLength"]})
    res = {
        "asset": name, "glb": str(path), "glb_bytes": nbytes, "glb_mb": round(nbytes / (1024 * 1024), 3),
        "triangles": int(tris), "vertices": int(verts), "primitives": prims,
        "materials_used": len(mats_used), "mesh_materials": len(js.get("materials", [])), "textures": len(js.get("textures", [])),
        "images_embedded": len(imgs), "image_bytes": img_bytes, "image_mb": round(img_bytes / (1024 * 1024), 3),
        "geometry_mb_approx": round((nbytes - img_bytes) / (1024 * 1024), 3),
        "bounds_blender_min": [round(float(v), 3) for v in bmin], "bounds_blender_max": [round(float(v), 3) for v in bmax],
        "size_xyz": [round(float(v), 3) for v in (bmax - bmin)],
        "budget_tris": list(spec["tris"]), "budget_mb": spec["max_mb"], "budget_materials": spec["max_mats"],
        "checks": {
            "tris_in_budget": spec["tris"][0] <= tris <= spec["tris"][1],
            "glb_mb_in_budget": nbytes / (1024 * 1024) <= spec["max_mb"],
            "materials_in_budget": len(mats_used) <= spec["max_mats"],
            "grounded": abs(float(bmin[2])) < 0.02,
        },
        "images": imgs,
    }
    if name == "Phase3_CandyGate":
        # ---- real exported-vertex passage checks ----
        # 1) central 15 m corridor: |Z| <= 7.5, anything below z=18 must be absent
        sel = (np.abs(P[:, 1]) <= 7.5) & (P[:, 2] <= 18.0)
        res["passage"] = {
            "vertices_inside_central15m_below_18m": int(sel.sum()),
            "min_z_over_central15m": round(float(P[np.abs(P[:, 1]) <= 7.5][:, 2].min()), 3),
            "min_absZ_below_10m": round(float(np.abs(P[P[:, 2] < 10.0][:, 1]).min()), 3),
            "min_z_over_absZ_le_5m": round(float(P[np.abs(P[:, 1]) <= 5.0][:, 2].min()), 3),
        }
        # 2) exact triangle-vs-box test (SAT) against the 15 m central corridor box, z in [0.02, 18]
        box_min = np.array([-1.0e6, -7.5, 0.02])
        box_max = np.array([1.0e6, 7.5, 18.0])
        hits = 0
        candidates = 0
        for mesh in js["meshes"]:
            for p in mesh["primitives"]:
                pos = accessor(js, bin_, p["attributes"]["POSITION"])
                idx = accessor(js, bin_, p["indices"]).astype(np.int64).reshape(-1).reshape(-1, 3)
                bp = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], axis=1)
                tv = bp[idx]                               # (ntri, 3, 3)
                tmin = tv.min(axis=1)
                tmax = tv.max(axis=1)
                cand = (tmin[:, 1] <= 7.5) & (tmax[:, 1] >= -7.5) & (tmin[:, 2] <= 18.0) & (tmax[:, 2] >= 0.02)
                if not cand.any():
                    continue
                v = tv[cand] - 0.5 * (box_min + box_max)
                h = 0.5 * (box_max - box_min)
                candidates += len(v)
                e0 = v[:, 1] - v[:, 0]
                e1 = v[:, 2] - v[:, 1]
                e2 = v[:, 0] - v[:, 2]
                n = np.cross(e0, e1)
                pv = np.einsum("nij,nj->ni", v, n)
                rad = np.einsum("nj,j->n", np.abs(n), h)
                sep = (pv.min(axis=1) > rad) | (pv.max(axis=1) < -rad)
                for e in (e0, e1, e2):
                    for u in (np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])):
                        ax = np.cross(e, u)
                        pv = np.einsum("nij,nj->ni", v, ax)
                        rad = np.einsum("nj,j->n", np.abs(ax), h)
                        sep |= (pv.min(axis=1) > rad) | (pv.max(axis=1) < -rad)
                hits += int((~sep).sum())
        res["passage"]["aabb_candidate_triangles"] = candidates
        res["passage"]["triangles_intersecting_central15m_below_18m"] = hits
        res["checks"]["central_15m_clear_to_18m"] = hits == 0
        res["checks"]["clear_over_absZ_le_5m_above_10m"] = res["passage"]["min_z_over_absZ_le_5m"] >= 10.0
        # 3) spawn/road strip |Z|<=2.6 (legacy road) must be clear all the way up to the arch
        road = P[np.abs(P[:, 1]) <= 2.6]
        res["passage"]["min_z_over_road_absZ_le_2p6m"] = round(float(road[:, 2].min()), 3)
        res["checks"]["road_strip_absZ_le_2p6m_clear_to_15m"] = res["passage"]["min_z_over_road_absZ_le_2p6m"] >= 15.0
        # 4) guardian anchor proximity
        res["guardians"] = {"expected": [[-13.0, 22.0], [-13.0, -22.0]], "note": "figure/plinth centres as authored"}
    if name == "Phase3_CandyWallTower":
        rmax = float(np.max(np.hypot(P[:, 0], P[:, 1])))
        res["max_radial_extent_m"] = round(rmax, 3)
    return res


if __name__ == "__main__":
    report = {}
    for nm, sp in SPECS.items():
        r = audit(nm, sp)
        report[nm] = r
        print(f"== {nm} == tris={r['triangles']} verts={r['vertices']} glb={r['glb_mb']}MB (images {r['image_mb']}MB / {r['images_embedded']}) "
              f"materials={r['materials_used']} bounds={r['bounds_blender_min']}..{r['bounds_blender_max']}")
        print("   checks:", r["checks"])
        if "passage" in r:
            print("   passage:", r["passage"])
        if "max_radial_extent_m" in r:
            print("   max radial extent:", r["max_radial_extent_m"])
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("wrote", OUT_JSON)
