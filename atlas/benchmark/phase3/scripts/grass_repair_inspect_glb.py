"""Inspect a GLB: embedded image bytes, primitive accessor counts, bounds."""
import json
import struct
import sys
from pathlib import Path

for p in sys.argv[1:]:
    d = Path(p).read_bytes()
    l = struct.unpack("<I", d[12:16])[0]
    j = json.loads(d[20:20 + l])
    print("==", Path(p).name, len(d))
    for im in j.get("images", []):
        bv = j["bufferViews"][im["bufferView"]]
        print("  img", im.get("name"), im.get("mimeType"), bv["byteLength"])
    tris = 0
    mn = [1e9] * 3
    mx = [-1e9] * 3
    for m in j.get("meshes", []):
        for pr in m["primitives"]:
            acc = j["accessors"][pr["indices"]]
            tris += acc["count"] // 3
            pa = j["accessors"][pr["attributes"]["POSITION"]]
            for i in range(3):
                mn[i] = min(mn[i], pa["min"][i])
                mx[i] = max(mx[i], pa["max"][i])
    print("  tris", tris, "bounds(gltf Y-up)", [round(v, 3) for v in mn], [round(v, 3) for v in mx])
    print("  materials", len(j.get("materials", [])), "meshes", len(j.get("meshes", [])))
