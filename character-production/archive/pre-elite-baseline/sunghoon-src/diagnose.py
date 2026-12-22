import bpy
from mathutils import Vector
print('---BOUNDS---')
for o in bpy.data.objects:
    if o.type == 'MESH':
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        print('BOUND', o.name, [round(x, 3) for x in mn], [round(x, 3) for x in mx])
o = bpy.data.objects['Sunghoon_Face']
sk = o.data.shape_keys
print('KEYBLOCKS', [(k.name, round(k.value, 2)) for k in sk.key_blocks])
for k in list(sk.key_blocks)[:6]:
    co = [k.data[i].co for i in range(len(o.data.vertices))]
    print('KEYRANGE', k.name, round(max(c.z for c in co), 3), round(min(c.z for c in co), 3), round(max(c.x for c in co), 3))
arm = bpy.data.objects['Sunghoon_Rig']
print('POSE', [(p.name, tuple(round(x, 3) for x in p.rotation_euler), tuple(round(x, 3) for x in p.location)) for p in arm.pose.bones if any(abs(x) > 1e-4 for x in p.rotation_euler) or any(abs(x) > 1e-4 for x in p.location)][:12])
print('MODS', [(m.name, m.type, getattr(m, 'object', None).name if getattr(m, 'object', None) else None) for m in o.modifiers])
print('OBJ MATRIX', [list(r) for r in o.matrix_world])
