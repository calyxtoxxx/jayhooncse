"""Audit a GLB's per-mesh triangles and embedded image sizes (host Python)."""
import json, struct, sys
p = sys.argv[1]
d = open(p, "rb").read()
n = struct.unpack_from("<I", d, 12)[0]
j = json.loads(d[20:20 + n])
print("GLB", p, len(d), "bytes")
tot = 0
for im in j.get("images", []):
    v = j["bufferViews"][im["bufferView"]]
    print("IMG", im.get("name"), im["mimeType"], v["byteLength"])
    tot += v["byteLength"]
print("images total", tot)
acc = j["accessors"]
rows = []
for m in j["meshes"]:
    tris = sum(acc[prim["indices"]]["count"] // 3 for prim in m["primitives"])
    verts = sum(acc[prim["attributes"]["POSITION"]]["count"] for prim in m["primitives"])
    rows.append((tris, verts, m["name"]))
for r in sorted(rows, reverse=True):
    print("MESH", r)
by_mat = {}
for m in j["meshes"]:
    for prim in m["primitives"]:
        mat = j["materials"][prim["material"]]["name"]
        by_mat[mat] = by_mat.get(mat, 0) + acc[prim["indices"]]["count"] // 3
print("BYMAT", sorted(by_mat.items(), key=lambda kv: -kv[1]))
