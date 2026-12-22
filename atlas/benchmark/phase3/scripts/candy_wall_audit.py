"""Audit helper: open a saved Phase3 candy wall/gate .blend and report triangle
counts per material and per collection.  Usage:
  blender.exe -b <file.blend> -P candy_wall_audit.py
"""
import bpy
from collections import Counter

mat_tris = Counter()
col_tris = Counter()
prefix_tris = Counter()
total = 0
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data:
        continue
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    total += n
    mname = me.materials[0].name if me.materials and me.materials[0] else "none"
    mat_tris[mname] += n
    cols = [c.name for c in o.users_collection]
    col_tris[cols[0] if cols else "none"] += n
    prefix_tris[o.name.split("_")[0]] += n
print("AUDIT total tris", total)
print("AUDIT by material:")
for k, v in mat_tris.most_common():
    print(f"  {v:7d}  {k}")
print("AUDIT by collection:")
for k, v in col_tris.most_common():
    print(f"  {v:7d}  {k}")
print("AUDIT top prefixes:")
for k, v in prefix_tris.most_common(18):
    print(f"  {v:7d}  {k}")
