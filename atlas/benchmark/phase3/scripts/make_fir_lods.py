"""Create lightweight runtime LOD copies of the authored firs (Phase 3).

The full authored conifers remain the editable masters and are used close to
the camera. Distant forest instances share these decimated copies of the SAME
authored trees (branch silhouette, vertex colours and materials retained) so
the outer forest no longer needs the old primitive cone firs. Run with Blender:
  blender.exe -b -P make_fir_lods.py
"""
import os
import bpy

ATLAS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
BENCH = os.path.join(ATLAS, 'assets', 'models', 'benchmarks')
RATIOS = {'A': 0.13, 'B': 0.12}
for letter, ratio in RATIOS.items():
    src = os.path.join(BENCH, f'Phase3_GrassFir{letter}.glb')
    dst = os.path.join(BENCH, f'Phase3_GrassFir{letter}_LOD.glb')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    total_before = 0
    for obj in meshes:
        total_before += len(obj.data.polygons)
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        mod = obj.modifiers.new('RuntimeLOD', 'DECIMATE')
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = ratio
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.select_set(False)
    total_after = sum(len(o.data.polygons) for o in meshes)
    bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB')
    print(f'FIR LOD {letter}: faces {total_before} -> {total_after}; {dst}')
