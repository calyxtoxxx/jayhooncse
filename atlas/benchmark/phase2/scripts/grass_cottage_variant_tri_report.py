"""Read-only triangle budget breakdown for an editable Grass variant .blend.
Run: blender.exe -b <file.blend> -P grass_cottage_variant_tri_report.py -- [prefixlen]
Groups mesh triangles by leading name token(s) so over-budget variants can be trimmed deliberately.
"""
import sys
from collections import defaultdict
import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
tok = int(args[0]) if args else 1
buckets = defaultdict(lambda: [0, 0])
for o in bpy.data.objects:
    if o.type != "MESH" or not o.data:
        continue
    o.data.calc_loop_triangles()
    key = "_".join(o.name.split("_")[:tok])
    buckets[key][0] += len(o.data.loop_triangles)
    buckets[key][1] += 1
total = sum(v[0] for v in buckets.values())
print("TRI_REPORT total", total, "objects", sum(v[1] for v in buckets.values()))
for k, (t, n) in sorted(buckets.items(), key=lambda kv: -kv[1][0]):
    print(f"TRI_REPORT {t:6d}  n={n:4d}  {k}")
