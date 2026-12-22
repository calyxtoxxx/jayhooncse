import bpy
rows = []
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        rows.append((len(o.data.loop_triangles), o.name))
for n, name in sorted(rows, reverse=True):
    print("OBJ", n, name)
    o = bpy.data.objects[name]
    mz = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    if mz < 0.0:
        print("BELOW", name, round(mz, 3))
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if abs(p.z - mz) < 1e-4:
                print("   PT", name, round(p.x, 2), round(p.y, 2), round(p.z, 3))
                break
print("TOTAL", sum(n for n, _ in rows))
