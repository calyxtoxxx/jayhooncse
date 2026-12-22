"""Re-import a finished landmark GLB into an empty Blender scene and report contents."""
import bpy, sys
path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
tris = 0
verts = 0
for o in meshes:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
    verts += len(o.data.vertices)
print("REIMPORT", path, "meshes", len(meshes), "tris", tris, "verts", verts, "materials", len(bpy.data.materials), "images", len([i for i in bpy.data.images if i.size[0] > 0]))
