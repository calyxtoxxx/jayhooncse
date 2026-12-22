"""Independent studio render + re-import inspection of an exported character GLB.

blender -b --factory-startup --python render_glb.py -- <in.glb> <out_prefix> [jay|sunghoon]

Writes <out_prefix>_full.png, <out_prefix>_portrait.png, <out_prefix>_back.png
and <out_prefix>_inspect.json. Uses the re-imported GLB, not the authoring scene.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
src = Path(args[0]).resolve()
prefix = str(Path(args[1]).resolve())
variant = args[2].lower() if len(args) > 2 else "jay"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
scene = bpy.context.scene
meshes = [o for o in scene.objects if o.type == "MESH"]
arms = [o for o in scene.objects if o.type == "ARMATURE"]

mn = Vector((1e30, 1e30, 1e30))
mx = Vector((-1e30, -1e30, -1e30))
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for k in range(3):
            mn[k] = min(mn[k], w[k])
            mx[k] = max(mx[k], w[k])
center = (mn + mx) * 0.5
dims = mx - mn
height = dims.z

info = {
    "source": str(src),
    "mesh_objects": [o.name for o in meshes],
    "armatures": [{"name": a.name, "bones": [b.name for b in a.data.bones]} for a in arms],
    "materials": sorted({s.material.name for o in meshes for s in o.material_slots if s.material}),
    "images": [(i.name, tuple(i.size)) for i in bpy.data.images if i.size[0] > 0],
    "shape_key_blocks": sorted({k.name for o in meshes if o.data.shape_keys for k in o.data.shape_keys.key_blocks}),
    "actions": [a.name for a in bpy.data.actions],
    "bounds_min": list(mn), "bounds_max": list(mx), "dims": list(dims),
    "triangles": sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
}
info["actions_fcurves"] = {}
for a in bpy.data.actions:
    try:
        info["actions_fcurves"][a.name] = len(a.fcurves)
    except Exception:
        info["actions_fcurves"][a.name] = len(getattr(a, "layers", []))
Path(prefix + "_inspect.json").write_text(json.dumps(info, indent=2), encoding="utf-8")

# Pose at frame 1 of the first action that is not a prop clip, for stable preview.
for a in bpy.data.actions:
    if a.name in ("Idle", "Guitar", "Regal"):
        if arms:
            arms[0].animation_data_create()
            arms[0].animation_data.action = a
            try:
                slot = a.slots[0] if len(a.slots) else None
                if slot:
                    arms[0].animation_data.action_slot = slot
            except Exception:
                pass
        scene.frame_set(1)
        break

# Stage: seamless cyclorama + distinct color works.
if variant == "sunghoon":
    wall = (0.16, 0.055, 0.14, 1.0)
    floor = (0.09, 0.035, 0.085, 1.0)
    key_col = (1.0, 0.82, 0.74)
    rim_col = (0.55, 0.55, 1.0)
    accent = (1.0, 0.27, 0.56, 1.0)
else:
    wall = (0.055, 0.025, 0.035, 1.0)
    floor = (0.035, 0.018, 0.025, 1.0)
    key_col = (1.0, 0.86, 0.78)
    rim_col = (0.9, 0.3, 0.36)
    accent = (0.86, 0.12, 0.2, 1.0)


def principled(name, color, rough=0.8, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    if emission:
        b.inputs["Emission Color"].default_value = color
        b.inputs["Emission Strength"].default_value = emission
    return m


# Floor
bpy.ops.mesh.primitive_plane_add(size=40, location=(center.x, center.y, mn.z - 0.002))
floor_obj = bpy.context.object
floor_obj.name = "QA_Floor"
floor_obj.data.materials.append(principled("QA_FloorMat", floor, 0.55))
# Back wall
bpy.ops.mesh.primitive_plane_add(size=40, location=(center.x, center.y + 3.0, center.z), rotation=(math.radians(90), 0, 0))
wall_obj = bpy.context.object
wall_obj.name = "QA_Wall"
wall_obj.data.materials.append(principled("QA_WallMat", wall, 0.82))
# Accent halo behind head as emissive ring
bpy.ops.mesh.primitive_torus_add(major_radius=0.62 if variant == "sunghoon" else 0.56, minor_radius=0.018, major_segments=96, minor_segments=12, location=(center.x, mx.y + 0.45, mx.z - 0.22), rotation=(math.radians(90), 0, 0))
halo = bpy.context.object
halo.name = "QA_Halo"
halo.data.materials.append(principled("QA_HaloMat", accent, 0.3, emission=5.0))
# plinth
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.46, depth=0.06, location=(center.x, center.y, mn.z - 0.028))
plinth = bpy.context.object
plinth.name = "QA_Plinth"
plinth.data.materials.append(principled("QA_PlinthMat", (0.07, 0.05, 0.065, 1), 0.32))
# bevel
mod = plinth.modifiers.new("Bevel", "BEVEL")
mod.width = 0.02
mod.segments = 3
for p in plinth.data.polygons:
    p.use_smooth = True


def area(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.shape = "DISK"
    ld.size = size
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


z = center.z
x = center.x
area("QA_Key", (x + 1.7, center.y - 2.4, z + 1.7), (x, center.y, z + 0.3), 340, key_col, 1.8)
area("QA_Fill", (x - 1.9, center.y - 1.8, z + 0.7), (x, center.y, z + 0.1), 150, (0.66, 0.78, 1.0), 2.2)
area("QA_RimL", (x - 1.4, center.y + 1.4, z + 1.1), (x, center.y, z + 0.25), 420, rim_col, 1.1)
area("QA_RimR", (x + 1.5, center.y + 1.2, z + 0.9), (x, center.y, z + 0.15), 300, accent[:3], 1.0)
area("QA_Top", (x, center.y - 0.2, z + dims.z * 0.75 + 1.3), (x, center.y, z + dims.z * 0.3), 160, (1.0, 0.92, 0.82), 1.5)

world = bpy.data.worlds.new("QA_World")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.035, 0.032, 0.045, 1.0)
bg.inputs[1].default_value = 0.35
scene.world = world

scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
try:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
except Exception:
    try:
        scene.render.engine = "BLENDER_EEVEE"
    except Exception:
        scene.render.engine = "CYCLES"
if scene.render.engine == "CYCLES":
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "OPTIX"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type != "CPU"
        scene.cycles.device = "GPU"
    except Exception:
        pass
try:
    scene.eevee.taa_render_samples = 64
    scene.eevee.use_raytracing = True
except Exception:
    pass
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.film_transparent = False

cam_data = bpy.data.cameras.new("QA_Cam")
cam = bpy.data.objects.new("QA_Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.sensor_width = 36
cam_data.lens = 72
cam_data.dof.use_dof = False


def shoot(name, target, direction, dist, res, lens=72):
    cam_data.lens = lens
    d = Vector(direction).normalized()
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.filepath = prefix + "_" + name + ".png"
    bpy.ops.render.render(write_still=True)
    print("QA_RENDERED", scene.render.filepath)


# full body at 3/4
fov = 2 * math.atan(cam_data.sensor_width / (2 * 72))
fit_h = max(height * 1.13, 1.0)
dist = (fit_h * 0.5) / math.tan(fov * 0.5) * 1.06
shoot("full", (x, center.y, mn.z + height * 0.50), (0.52, -1.0, 0.075), dist, (1024, 1365), 72)

# face close-up. Head is the upper region; frame generously including crown/collar.
head_z = mx.z - height * 0.125
shoot("portrait", (x, center.y, head_z), (0.27, -1.0, 0.065), 1.13, (1180, 1180), 86)

# front full for turnaround evidence
shoot("front", (x, center.y, mn.z + height * 0.50), (0.0, -1.0, 0.045), dist, (1024, 1365), 72)
# rear 3/4
shoot("back", (x, center.y, mn.z + height * 0.50), (-0.5, 1.0, 0.075), dist, (1024, 1365), 72)
print("QA_DONE", json.dumps({k: info[k] for k in ("triangles", "shape_key_blocks", "actions", "dims")}, default=str))
