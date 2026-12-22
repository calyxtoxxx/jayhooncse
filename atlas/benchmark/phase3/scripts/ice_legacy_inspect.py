"""Read-only budget profiler: run blender -b <source.blend> -P ice_legacy_inspect.py"""
import bpy
from collections import defaultdict

by_col = defaultdict(int)
by_mat = defaultdict(int)
objs = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    by_col[o.users_collection[0].name if o.users_collection else "?"] += n
    for m in me.materials:
        by_mat[m.name if m else "?"] += n
    objs.append((n, o.name, len(me.vertices)))
print("=== TRIS BY COLLECTION ===")
for k, v in sorted(by_col.items(), key=lambda kv: -kv[1]):
    print(f"{v:8d}  {k}")
print("=== TRIS BY MATERIAL ===")
for k, v in sorted(by_mat.items(), key=lambda kv: -kv[1]):
    print(f"{v:8d}  {k}")
print("=== TOP OBJECTS ===")
for n, name, v in sorted(objs, reverse=True)[:35]:
    print(f"{n:8d}  v={v:6d}  {name}")
print("TOTAL", sum(by_col.values()))
