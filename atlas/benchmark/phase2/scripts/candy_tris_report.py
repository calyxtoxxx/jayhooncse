"""Host-run diagnostic: list heaviest source objects in a saved landmark .blend."""
import bpy, sys, re
from collections import defaultdict
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=path)
rows = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    o.data.calc_loop_triangles()
    rows.append((len(o.data.loop_triangles), o.name, o.data.materials[0].name if o.data.materials else "?"))
print("TOTAL", sum(r[0] for r in rows))
for r in sorted(rows, reverse=True)[:45]:
    print("OBJ", r)
groups = defaultdict(int)
for t, n, m in rows:
    key = re.sub(r"_?-?\d+(\.\d+)?$", "", n)
    key = re.sub(r"_?-?\d+(\.\d+)?_", "_", key)
    groups[key] += t
for k, v in sorted(groups.items(), key=lambda kv: -kv[1])[:28]:
    print("GRP", v, k)
