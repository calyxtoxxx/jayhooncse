import bpy, sys, json, math
from mathutils import Vector
argv = sys.argv[sys.argv.index('--')+1:]
src, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
info = {'objects': []}
for o in sc.objects:
    d = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
         'loc': list(o.location), 'rot': list(o.rotation_euler), 'scale': list(o.scale),
         'matrix_world': [list(r) for r in o.matrix_world]}
    if o.type == 'MESH':
        me = o.data
        wco = [o.matrix_world @ v.co for v in me.vertices]
        d.update(verts=len(me.vertices), polys=len(me.polygons), tris=sum(len(p.vertices)-2 for p in me.polygons),
                 uv_layers=[u.name for u in me.uv_layers], vcols=[c.name for c in me.color_attributes],
                 materials=[m.name if m else None for m in me.materials],
                 bounds_min=[min(c[k] for c in wco) for k in range(3)],
                 bounds_max=[max(c[k] for c in wco) for k in range(3)],
                 shape_keys=[k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
                 vgroups=len(o.vertex_groups), modifiers=[(m.name,m.type) for m in o.modifiers])
        # z histogram weighted average x per z band (rough silhouette profile)
        zs = [c.z for c in wco]
        z0, z1 = min(zs), max(zs)
        bins = []
        NB=32
        for b in range(NB):
            zlo=z0+(z1-z0)*b/NB; zhi=z0+(z1-z0)*(b+1)/NB
            sub=[c for c in wco if zlo<=c.z<=zhi]
            if sub:
                bins.append({'z':[round(zlo,3),round(zhi,3)],'n':len(sub),'xmin':round(min(c.x for c in sub),3),'xmax':round(max(c.x for c in sub),3),'ymin':round(min(c.y for c in sub),3),'ymax':round(max(c.y for c in sub),3)})
        d['zbins']=bins
    info['objects'].append(d)
info['materials']=[]
for m in bpy.data.materials:
    info['materials'].append({'name':m.name,'use_nodes':m.use_nodes,'nodes':[(n.name,n.bl_idname) for n in m.node_tree.nodes] if m.use_nodes else []})
info['images']=[(i.name,list(i.size),i.filepath,i.packed_file is not None) for i in bpy.data.images]
info['actions']=[a.name for a in bpy.data.actions]
open(out,'w').write(json.dumps(info,indent=2,default=str))
print('PROBE_OK', out)
