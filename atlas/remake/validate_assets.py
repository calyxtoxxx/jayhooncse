"""Read-only structural check of the four remade GLBs (stdlib only)."""
import json
import struct
import sys
from pathlib import Path

ATLAS = Path(__file__).resolve().parents[1]
MODELS = ATLAS / "assets" / "models"

EXPECT = {
    "treehouse.glb": {"min_tris": 8000, "max_tris": 40000, "animations": []},
    "gnarled_tree.glb": {"min_tris": 1500, "max_tris": 40000, "animations": []},
    "jay.glb": {"min_tris": 5000, "max_tris": 30000, "animations": ["Guitar"]},
    "sunghoon.glb": {"min_tris": 5000, "max_tris": 30000, "animations": ["Idle"]},
}


def read_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and length == len(data), str(path)
    pos = 12
    doc = None
    while pos < len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, pos)
        chunk = data[pos + 8:pos + 8 + chunk_len]
        if chunk_type == 0x4E4F534A:
            doc = json.loads(chunk)
        pos += 8 + chunk_len
    assert doc is not None, str(path)
    return doc, len(data)


def triangle_count(doc):
    total = 0
    for mesh in doc.get("meshes", []):
        for prim in mesh.get("primitives", []):
            acc = prim.get("indices")
            if acc is not None:
                total += doc["accessors"][acc]["count"] // 3
            else:
                total += doc["accessors"][prim["attributes"]["POSITION"]]["count"] // 3
    return total


def main():
    failed = False
    for name, spec in EXPECT.items():
        p = MODELS / name
        if not p.is_file():
            print("MISSING", p)
            failed = True
            continue
        doc, size = read_glb(p)
        tris = triangle_count(doc)
        anims = [a.get("name") for a in doc.get("animations", [])]
        mats = len(doc.get("materials", []))
        meshes = len(doc.get("meshes", []))
        nodes = len(doc.get("nodes", []))
        ok = spec["min_tris"] <= tris <= spec["max_tris"] and anims == spec["animations"]
        failed |= not ok
        print(f"{'OK ' if ok else 'BAD'} {name:18} {size/1024:6.0f} KiB  meshes={meshes:2} "
              f"nodes={nodes:2} materials={mats:2} tris={tris:5} animations={anims}")
    print("RESULT:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
