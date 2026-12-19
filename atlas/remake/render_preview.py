"""Headless Blender preview renderer for a GLB.

blender -b --factory-startup --python render_preview.py -- in.glb out.png [front|side|top] [size]
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
inp = args[0] if args else "input.glb"
out = args[1] if len(args) > 1 else "preview.png"
view = args[2] if len(args) > 2 else "three_quarter"
size = int(args[3]) if len(args) > 3 else 640

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(inp).resolve()))

objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
mn = Vector((1e30, 1e30, 1e30))
mx = Vector((-1e30, -1e30, -1e30))
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
        mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
center = (mn + mx) * 0.5
dim = mx - mn
radius = max(dim.length * 0.5, 0.1)

scene = bpy.context.scene
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.lens = 50
cam_data.sensor_width = 36

if view == "front":
    d = Vector((0, -1, 0.10))
elif view == "side":
    d = Vector((1, 0, 0.10))
elif view == "top":
    d = Vector((0, -0.001, 1))
elif view == "three_quarter":
    d = Vector((0.72, -1.0, 0.35))
elif view == "left34":
    d = Vector((-0.72, -1.0, 0.35))
elif view == "rear":
    d = Vector((0.5, 1.0, 0.3))
else:
    d = Vector((0.72, -1.0, 0.35))
d.normalize()
dist = radius / math.tan(cam_data.angle * 0.5) * 1.12
cam.location = center + d * dist
direction = center - cam.location
cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# Lights: key + fill sun lamps.
for name, loc, energy, color in [
    ("Key", (center.x + radius * 2, center.y - radius * 2, center.z + radius * 3), 3.4, (1.0, 0.88, 0.72)),
    ("Fill", (center.x - radius * 3, center.y - radius, center.z + radius), 1.0, (0.6, 0.75, 1.0)),
]:
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (center - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

world = bpy.data.worlds.new("W")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.16, 0.19, 0.2, 1)
bg.inputs[1].default_value = 0.8
scene.world = world

scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = size
scene.render.resolution_y = size
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.render.filepath = str(Path(out).resolve())
bpy.ops.render.render(write_still=True)
print("RENDERED", out, "from", inp)
