#!/usr/bin/env python
"""Dependency-free integrity + character-contract validator for production GLBs.

Uses only Python's standard library. Exits non-zero if structural checks fail.
Usage: python validate_glb.py <file.glb> [more.glb ...] [--json report.json]
"""
from __future__ import annotations
import hashlib
import json
import math
import struct
import sys
from pathlib import Path

COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}


def load_glb(path: Path):
    b = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", b, 0)
    if magic != b"glTF" or version != 2 or length != len(b):
        raise ValueError("not a valid GLB 2.0 container")
    off = 12
    js = None
    binc = None
    while off < length:
        clen, ctype = struct.unpack_from("<II", b, off)
        data = b[off + 8 : off + 8 + clen]
        if ctype == 0x4E4F534A:
            js = json.loads(data.decode("utf-8"))
        elif ctype == 0x004E4942:
            binc = data
        off += 8 + clen
    if js is None or binc is None:
        raise ValueError("missing JSON or BIN chunk")
    return js, binc, len(b)


def accessor(js, binc, idx):
    a = js["accessors"][idx]
    fmt, size = COMP[a["componentType"]]
    n = NCOMP[a["type"]]
    count = a["count"]
    if "bufferView" in a:
        bv = js["bufferViews"][a["bufferView"]]
        stride = bv.get("byteStride", size * n)
        start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        out = [struct.unpack_from("<" + fmt * n, binc, start + i * stride) for i in range(count)]
    else:
        # glTF permits accessors with no bufferView when sparse or all-zero.
        if "sparse" not in a and a.get("count", 0) > 0:
            raise ValueError("accessor has neither bufferView nor sparse")
        out = [(0,) * n for _ in range(count)]
    if "sparse" in a:
        sp = a["sparse"]
        sn = sp["count"]
        ibv = js["bufferViews"][sp["indices"]["bufferView"]]
        ifmt, isize = COMP[sp["indices"]["componentType"]]
        istart = ibv.get("byteOffset", 0) + sp["indices"].get("byteOffset", 0)
        indices = [struct.unpack_from("<" + ifmt, binc, istart + k * isize)[0] for k in range(sn)]
        vbv = js["bufferViews"][sp["values"]["bufferView"]]
        vstart = vbv.get("byteOffset", 0) + sp["values"].get("byteOffset", 0)
        for k, target in enumerate(indices):
            if target >= len(out):
                raise ValueError("sparse index out of range")
            out[target] = struct.unpack_from("<" + fmt * n, binc, vstart + k * size * n)
    return out


def validate(path: Path):
    r = {"file": str(path), "exists": path.exists(), "errors": [], "warnings": []}
    err, warn = r["errors"], r["warnings"]
    if not path.exists():
        err.append("file missing")
        return r
    r["bytes"] = path.stat().st_size
    r["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    try:
        js, binc, _ = load_glb(path)
    except Exception as e:  # noqa: BLE001
        err.append(str(e))
        return r
    r["generator"] = js.get("asset", {}).get("generator")
    nodes = js.get("nodes", [])
    meshes = js.get("meshes", [])
    mats = js.get("materials", [])
    r["counts"] = {"nodes": len(nodes), "meshes": len(meshes), "materials": len(mats), "skins": len(js.get("skins", [])), "animations": len(js.get("animations", [])), "images": len(js.get("images", [])), "textures": len(js.get("textures", []))}
    # Buffers / images
    for i, bv in enumerate(js.get("bufferViews", [])):
        end = bv.get("byteOffset", 0) + bv["byteLength"]
        if end > len(binc):
            err.append(f"bufferView {i} overruns BIN ({end}>{len(binc)})")
        if bv.get("byteOffset", 0) % 4:
            warn.append(f"bufferView {i} unaligned offset")
    for i, im in enumerate(js.get("images", [])):
        if "uri" in im:
            if im["uri"].startswith("data:"):
                warn.append(f"image {i} data URI")
            else:
                warn.append(f"image {i} external URI {im['uri']}")
        elif "bufferView" not in im:
            err.append(f"image {i} has neither uri nor bufferView")
        else:
            bv = js["bufferViews"][im["bufferView"]]
            blob = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
            ok = blob[:8] == b"\x89PNG\r\n\x1a\n" or blob[:2] == b"\xff\xd8" or blob[:4] == b"RIFF"
            if not ok:
                err.append(f"image {i} embedded bytes not recognized image")
    r["images"] = [{"name": im.get("name"), "mimeType": im.get("mimeType"), "embedded": "bufferView" in im} for im in js.get("images", [])]

    # Triangle accounting and normals/UV sanity
    tris = verts = 0
    primitive_count = 0
    has_normals = has_uv = has_tangent = 0
    morph_names = set()
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    for mi, m in enumerate(meshes):
        if m.get("weights"):
            for name in m.get("extras", {}).get("targetNames", []):
                morph_names.add(name)
        for pi, p in enumerate(m.get("primitives", [])):
            primitive_count += 1
            attrs = p.get("attributes", {})
            if "POSITION" not in attrs:
                err.append(f"mesh {mi} prim {pi} missing POSITION")
                continue
            acc = js["accessors"][attrs["POSITION"]]
            verts += acc["count"]
            if "indices" in p:
                tris += js["accessors"][p["indices"]]["count"] // 3
            else:
                tris += acc["count"] // 3
            if "NORMAL" in attrs:
                has_normals += 1
            if "TEXCOORD_0" in attrs:
                has_uv += 1
            if "TANGENT" in attrs:
                has_tangent += 1
            for t in p.get("targets", []):
                if "POSITION" in t:
                    # confirm delta accessor readable
                    try:
                        accessor(js, binc, t["POSITION"])
                    except Exception as e:  # noqa: BLE001
                        err.append(f"mesh {mi} morph accessor unreadable: {e}")
            if acc.get("min") and len(acc["min"]) >= 3:
                # accessor bounds are local; aggregate rough local extents
                for k in range(3):
                    lo[k] = min(lo[k], acc["min"][k])
                    hi[k] = max(hi[k], acc["max"][k])
            if "material" in p and not (0 <= p["material"] < len(mats)):
                err.append(f"mesh {mi} invalid material index")
            if len(p.get("targets", [])) != len(m.get("extras", {}).get("targetNames", [])) and p.get("targets"):
                warn.append(f"mesh {mi} morph target count mismatch")
    r["geometry"] = {"triangles": tris, "vertices": verts, "primitives": primitive_count, "primitives_with_normals": has_normals, "primitives_with_uv": has_uv, "primitives_with_tangents": has_tangent, "local_bounds_min": lo if tris else None, "local_bounds_max": hi if tris else None}
    r["morph_targets"] = sorted(morph_names)
    if tris == 0:
        err.append("no triangles")
    if has_normals < primitive_count:
        warn.append("some primitives lack normals")
    if not morph_names:
        err.append("no facial morph targets found")

    # Materials
    r["materials"] = []
    for m in mats:
        pbr = m.get("pbrMetallicRoughness", {})
        entry = {"name": m.get("name"), "tex": []}
        for key, obj in (("baseColorTexture", pbr.get("baseColorTexture")), ("metallicRoughnessTexture", pbr.get("metallicRoughnessTexture")), ("normalTexture", m.get("normalTexture")), ("occlusionTexture", m.get("occlusionTexture")), ("emissiveTexture", m.get("emissiveTexture"))):
            if obj:
                ti = obj.get("index")
                if ti is not None and ti < len(js.get("textures", [])):
                    src = js["textures"][ti].get("source")
                    entry["tex"].append({"slot": key, "image": js["images"][src].get("name") if src is not None and src < len(js.get("images", [])) else None})
                else:
                    err.append(f"material {m.get('name')} bad {key} index")
        r["materials"].append(entry)

    # Skins
    skins = js.get("skins", [])
    r["skins"] = [{"name": s.get("name"), "joints": len(s.get("joints", [])), "hasInverseBind": "inverseBindMatrices" in s} for s in skins]
    if not skins:
        err.append("no skin/armature exported")
    for s in skins:
        if s.get("joints"):
            try:
                accessor(js, binc, s["inverseBindMatrices"])
            except Exception as e:  # noqa: BLE001
                err.append(f"inverse bind unreadable: {e}")

    # Animations
    anims = []
    for a in js.get("animations", []):
        dur = 0.0
        bad = 0
        for s in a.get("samplers", []):
            try:
                t = accessor(js, binc, s["input"])
                if t:
                    dur = max(dur, t[-1][0])
                accessor(js, binc, s["output"])
            except Exception:  # noqa: BLE001
                bad += 1
        chans = set()
        for c in a.get("channels", []):
            p = c.get("target", {})
            if "node" in p and p["node"] < len(nodes):
                nm = nodes[p["node"]].get("name", str(p["node"]))
                chans.add(nm)
            if p.get("path") == "weights":
                # Must target a node with a mesh that has morph targets
                ni = p.get("node")
                if ni is not None:
                    nmesh = nodes[ni].get("mesh")
                    if nmesh is None or not meshes[nmesh].get("extras", {}).get("targetNames"):
                        warn.append(f"animation {a.get('name')} weights target has no morph names")
        if bad:
            err.append(f"animation {a.get('name')} has {bad} unreadable samplers")
        anims.append({"name": a.get("name"), "channels": len(a.get("channels", [])), "duration": round(dur, 3), "targets": sorted(chans)})
    r["animations"] = anims
    if not anims:
        err.append("no animation clips")
    r["bone_names"] = sorted({nodes[j].get("name", str(j)) for s in skins for j in s.get("joints", [])})

    # Facial contract
    required = ["blink", "happy", "sad", "angry", "surprised", "jawOpen", "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U"]
    r["missing_required_morphs"] = [k for k in required if k not in morph_names]
    if r["missing_required_morphs"]:
        err.append("missing required morphs: " + ", ".join(r["missing_required_morphs"]))
    clips = {a["name"] for a in anims}
    r["clips"] = sorted(clips)
    if "Idle" not in clips:
        err.append("missing Idle clip")
    return r


def main():
    args = sys.argv[1:]
    out = None
    if "--json" in args:
        i = args.index("--json")
        out = args[i + 1]
        del args[i:i + 2]
    reports = []
    failed = False
    for a in args:
        r = validate(Path(a))
        reports.append(r)
        print(f"\n=== {Path(a).name} ===")
        for k in ("bytes", "sha256", "generator", "counts", "geometry", "skins", "morph_targets", "animations", "missing_required_morphs"):
            if k in r:
                v = r[k]
                if k == "animations":
                    v = [{kk: vv for kk, vv in x.items() if kk != "targets"} for x in v]
                print(f"{k}: {v}")
        for w in r["warnings"]:
            print("WARN:", w)
        for e in r["errors"]:
            print("ERROR:", e)
        if r["errors"]:
            failed = True
    if out:
        Path(out).write_text(json.dumps(reports, indent=2), encoding="utf-8")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
