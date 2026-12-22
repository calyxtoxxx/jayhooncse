"""Read-only structural verification of the Phase 2 ice architecture GLBs.

Run with the host Python:
    python atlas/benchmark/phase2/scripts/ice_verify_glb.py
"""
from __future__ import annotations

import json
import math
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
EXPORTS = BENCH.parent / "assets" / "models" / "benchmarks"
TEXDIR = BENCH / "textures" / "phase2_ice_arch"

SPECS = [
    ("Phase2_IcePalace", 150_000, 300_000, 18 * 1024 * 1024),
    ("Phase2_IceBridge", 45_000, 110_000, 11 * 1024 * 1024),
    ("Phase2_IcePavilion", 15_000, 80_000, 8 * 1024 * 1024),
]


def img_info(data):
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png", struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return "image/jpeg", (w, h)
            if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                i += 2
                continue
            seg = struct.unpack(">H", data[i + 2:i + 4])[0]
            i += 2 + seg
        return "image/jpeg", (0, 0)
    return "unknown", (0, 0)


def check(name, tri_min, tri_max, size_max):
    path = EXPORTS / f"{name}.glb"
    if not path.exists():
        print(f"{name}: MISSING {path}")
        return False
    data = path.read_bytes()
    magic, version, declared = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and declared == len(data), (name, magic, version, declared, len(data))
    jlen, jtype = struct.unpack_from("<II", data, 12)
    assert jtype == 0x4E4F534A
    doc = json.loads(data[20:20 + jlen])
    bin_off = 20 + jlen
    blen, btype = struct.unpack_from("<II", data, bin_off)
    assert btype == 0x004E4942
    blob = data[bin_off + 8:bin_off + 8 + blen]
    assert len(blob) == blen
    bvs, accs = doc["bufferViews"], doc["accessors"]
    tris = verts = prims = 0
    bad_indices = 0
    gmin = [math.inf] * 3
    gmax = [-math.inf] * 3
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            prims += 1
            pa = accs[prim["attributes"]["POSITION"]]
            ia = accs[prim["indices"]]
            verts += pa["count"]
            tris += ia["count"] // 3
            bv = bvs[ia["bufferView"]]
            fmt = {5121: "B", 5123: "H", 5125: "I"}[ia["componentType"]]
            off = bv.get("byteOffset", 0) + ia.get("byteOffset", 0)
            idx = struct.unpack_from("<" + fmt * ia["count"], blob, off)
            bad_indices += sum(1 for i in idx if i >= pa["count"])
            for k in range(3):
                gmin[k] = min(gmin[k], pa["min"][k])
                gmax[k] = max(gmax[k], pa["max"][k])
    images = []
    image_bytes = 0
    for im in doc.get("images", []):
        bv = bvs[im["bufferView"]]
        raw = blob[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        mime, dims = img_info(raw)
        image_bytes += len(raw)
        images.append((im.get("name", "?"), mime, dims, len(raw)))
    mats = doc.get("materials", [])
    roots = doc["scenes"][doc.get("scene", 0)]["nodes"]
    root_names = [doc["nodes"][i].get("name") for i in roots]
    # glTF is Y-up: Blender (x,y,z) -> glTF (x,z,-y)
    bx = (gmin[0], gmax[0])
    by = (-gmax[2], -gmin[2])
    bz = (gmin[1], gmax[1])
    dims = (bx[1] - bx[0], by[1] - by[0], bz[1] - bz[0])
    ok = (tri_min <= tris <= tri_max and len(data) <= size_max and bad_indices == 0
          and len(mats) <= 24 and len(images) > 0 and root_names == [name])
    print(f"\n=== {name} ===")
    print(f"GLB bytes {len(data):,} ({len(data)/1048576:.2f} MB) | budget {size_max/1048576:.0f} MB | pass={len(data) <= size_max}")
    print(f"triangles {tris:,} (target {tri_min:,}-{tri_max:,}) | exported vertices {verts:,} | primitives {prims} | materials {len(mats)}")
    print(f"glTF Y-up bounds min={tuple(round(v,3) for v in gmin)} max={tuple(round(v,3) for v in gmax)}")
    print(f"Blender-space bounds X[{bx[0]:.3f},{bx[1]:.3f}] Y[{by[0]:.3f},{by[1]:.3f}] Z[{bz[0]:.3f},{bz[1]:.3f}] -> size {tuple(round(v,3) for v in dims)}")
    print(f"bad indices {bad_indices} | scene roots {root_names} | nodes {len(doc['nodes'])}")
    print(f"embedded images {len(images)}, {image_bytes:,} bytes ({image_bytes/1048576:.2f} MB), max dim {max([d[0] for _,_,d,_ in images]+[0])} px")
    for nm, mime, dim, size in images:
        print(f"  {nm}: {mime} {dim[0]}x{dim[1]} {size:,} B")
    print(f"RESULT {name}: {'PASS' if ok else 'FAIL'}")
    return ok


if __name__ == "__main__":
    all_ok = True
    for spec in SPECS:
        if spec[0] == "Phase2_IcePavilion" and not (EXPORTS / f"{spec[0]}.glb").exists():
            continue
        all_ok = check(*spec) and all_ok
    tex = sorted(TEXDIR.glob("*.jpg"))
    print(f"\nNew texture derivative files in {TEXDIR}: {len(tex)} JPG, {sum(p.stat().st_size for p in tex):,} bytes")
    sys.exit(0 if all_ok else 1)
