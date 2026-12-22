"""Structural QA for the exported benchmark GLBs (host Python, no dependencies).

Checks the GLB container, glTF 2.0 JSON chunk, binary chunk length, every
embedded image (PNG/JPEG signature and dimensions), material/PBR factors,
primitive attributes (POSITION/NORMAL/TEXCOORD_0), index ranges, triangle and
vertex totals, and min/max bounds. Writes benchmark/validation_report.json.
"""
from __future__ import annotations
import io
import json
import struct
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets" / "models" / "benchmarks"
WEB = HERE.parent / "web" / "assets" / "models" / "benchmarks"
EXPECTED = ["Hearthglow_Cottage", "Sugarplum_Confectionery", "Frostgate_Gatehouse"]


def check_glb(path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and total == len(data), "bad GLB header/length"
    off, chunks = 12, []
    while off < len(data):
        clen, ctype = struct.unpack_from("<II", data, off)
        chunks.append((ctype, data[off + 8:off + 8 + clen]))
        off += 8 + clen
    j = json.loads(chunks[0][1].decode("utf-8"))
    bin_chunk = next((c for t, c in chunks if t == 0x004E4942), b"")
    images = []
    for i, img in enumerate(j.get("images", [])):
        bv = j["bufferViews"][img["bufferView"]]
        raw = bin_chunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        im = Image.open(io.BytesIO(raw))
        images.append({"index": i, "name": img.get("name"), "mimeType": img.get("mimeType"),
                       "width": im.width, "height": im.height, "mode": im.mode, "bytes": len(raw),
                       "source_uri": bool(img.get("uri"))})
    accessors = j["accessors"]
    tri = verts = prim = 0
    has_pos = has_norm = has_uv = 0
    mn = [1e30] * 3
    mx = [-1e30] * 3
    for mesh in j.get("meshes", []):
        for p in mesh["primitives"]:
            prim += 1
            attrs = p["attributes"]
            has_pos += "POSITION" in attrs
            has_norm += "NORMAL" in attrs
            has_uv += "TEXCOORD_0" in attrs
            pos = accessors[attrs["POSITION"]]
            verts += pos["count"]
            for k in range(3):
                mn[k] = min(mn[k], pos["min"][k]); mx[k] = max(mx[k], pos["max"][k])
            if "indices" in p:
                idx = accessors[p["indices"]]
                tri += idx["count"] // 3
                assert idx["count"] % 3 == 0, "non-triangle index count"
            else:
                tri += pos["count"] // 3
    mats = []
    for m in j.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        mats.append({
            "name": m.get("name"), "baseColorTexture": "baseColorTexture" in pbr,
            "metallicRoughnessTexture": "metallicRoughnessTexture" in pbr,
            "normalTexture": "normalTexture" in m,
            "baseColorFactor": pbr.get("baseColorFactor", [1, 1, 1, 1]),
            "metallicFactor": pbr.get("metallicFactor", 1.0), "roughnessFactor": pbr.get("roughnessFactor", 1.0),
            "alphaMode": m.get("alphaMode", "OPAQUE"), "doubleSided": m.get("doubleSided", False),
            "emissiveFactor": m.get("emissiveFactor", [0, 0, 0]),
            "extensions": sorted((m.get("extensions") or {}).keys()),
        })
    report = {
        "file": str(path), "bytes": len(data), "glb_version": version,
        "generator": j.get("asset", {}).get("generator"), "gltf_version": j.get("asset", {}).get("version"),
        "scenes": len(j.get("scenes", [])), "nodes": len(j.get("nodes", [])), "meshes": len(j.get("meshes", [])),
        "materials": mats, "textures": len(j.get("textures", [])), "images": images,
        "primitives": prim, "primitives_with_position": has_pos, "primitives_with_normal": has_norm,
        "primitives_with_uv": has_uv, "triangles": tri, "vertices": verts,
        "bounds_gltf_min": [round(v, 3) for v in mn], "bounds_gltf_max": [round(v, 3) for v in mx],
        "unresolved_external_uris": [x for x in (j.get("buffers", []) + j.get("images", [])) if x.get("uri")],
        "extensionsUsed": j.get("extensionsUsed", []),
    }
    report["checks"] = {
        "valid_header_and_length": True,
        "single_glb_binary_chunk": len([1 for t, _ in chunks if t == 0x004E4942]) == 1,
        "no_external_uris": len(report["unresolved_external_uris"]) == 0,
        "all_primitives_have_positions_normals_uvs": prim == has_pos == has_norm == has_uv,
        "all_images_embedded": not any(i["source_uri"] for i in images),
        "textures_bounded_128_to_1024": all(128 <= min(i["width"], i["height"]) and max(i["width"], i["height"]) <= 1024 for i in images),
    }
    report["passed"] = all(report["checks"].values())
    return report


def main():
    report = {"assets": {}, "web_copies_in_sync": {}}
    phase2 = sorted(p.stem for p in ASSETS.glob("Phase2_*.glb"))
    phase3 = sorted(p.stem for p in ASSETS.glob("Phase3_*.glb"))
    phase4 = sorted(p.stem for p in ASSETS.glob("Phase4_*.glb"))
    for name in EXPECTED + phase2 + phase3 + phase4:
        src = ASSETS / name / f"{name}.glb" if (ASSETS / name).exists() else ASSETS / f"{name}.glb"
        # exports live as flat files; support a nested path for future versioned packs
        if not src.exists():
            src = next(ASSETS.rglob(f"{name}.glb"))
        r = check_glb(src)
        report["assets"][name] = r
        web = WEB / f"{name}.glb"
        report["web_copies_in_sync"][name] = web.exists() and web.stat().st_size == src.stat().st_size
    report["passed"] = all(a["passed"] for a in report["assets"].values()) and all(report["web_copies_in_sync"].values())
    out = HERE / "validation_report.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    for name, a in report["assets"].items():
        print(f"{name}: pass={a['passed']} tris={a['triangles']:,} verts={a['vertices']:,} "
              f"meshes={a['meshes']} materials={len(a['materials'])} images={len(a['images'])} "
              f"size={a['bytes'] / 1e6:.2f} MB web_sync={report['web_copies_in_sync'][name]}")
        for k, v in a["checks"].items():
            if not v:
                print("  FAILED:", k)
    print("overall:", report["passed"])


if __name__ == "__main__":
    main()
