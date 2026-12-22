"""Prepare a Flow-derived Hunyuan r384 mesh: join, clean, quadric-decimate, export.
Run: blender -b -P prepare_flow_mesh.py -- --in raw.glb --out work/name.glb --ratio 0.28
"""
import bpy, bmesh, sys, os, argparse
p = argparse.ArgumentParser()
p.add_argument('--in', dest='inp', required=True)
p.add_argument('--out', required=True)
p.add_argument('--ratio', type=float, default=0.28)
p.add_argument('--blend', default='')
args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(args.inp))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
ob.name = 'FlowBaseMesh'
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
# Clean weld and refresh normals.
me = ob.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free(); me.update()
print('BEFORE', len(me.vertices), len(me.polygons))
mod = ob.modifiers.new('FlowDetailDecimate', 'DECIMATE')
mod.decimate_type = 'COLLAPSE'
mod.ratio = args.ratio
mod.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=mod.name)
mod = ob.modifiers.new('FlowNormalsSmooth', 'WEIGHTED_NORMAL')
mod.keep_sharp = False
bpy.ops.object.modifier_apply(modifier=mod.name)
me = ob.data
print('AFTER', len(me.vertices), len(me.polygons), 'dims', tuple(round(x, 4) for x in ob.dimensions))
for poly in me.polygons:
    poly.use_smooth = True
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True)
out = os.path.abspath(args.out); os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_yup=True,
                          export_apply=False, export_materials='NONE', export_texcoords=False, export_normals=True)
if args.blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.blend))
print('EXPORTED', out, os.path.getsize(out))
