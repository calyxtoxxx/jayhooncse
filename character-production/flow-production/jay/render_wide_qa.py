"""Front-stage wide QA renders for the shoulder-safe clips.
blender -b jay_flow.blend -P render_wide_qa.py -- <outdir>
"""
import bpy, sys, os, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0])
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
mesh = next(o for o in sc.objects if o.type == "MESH")
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 24
except Exception:
    pass
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"; sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
w = bpy.data.worlds.new("WideQA"); w.use_nodes = True
bg = w.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.035, 0.018, 0.05, 1.0); bg.inputs[1].default_value = 0.5; sc.world = w

def matte(name, color, rough=0.75, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1.0); b.inputs["Emission Strength"].default_value = emit
    return m
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.003)); floor = bpy.context.object; floor.data.materials.append(matte("F", (0.055, 0.04, 0.075), 0.55))
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3.4, 4.0), rotation=(math.radians(90), 0, 0)); wall = bpy.context.object; wall.data.materials.append(matte("W", (0.07, 0.035, 0.11), 0.9))
# warm halo disc behind the character to approximate the stage glow
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=1.05, fill_type="NGON", location=(0.1, 2.8, 1.65), rotation=(math.radians(90), 0, 0)); halo = bpy.context.object; halo.data.materials.append(matte("H", (0.42, 0.22, 0.36), 0.8)); halo.name="QA_BackdropDisc"

def area(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = color; ld.shape = "DISK"; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area("Key", (2.0, -3.4, 3.0), (0, 0, 1.05), 600, (1.0, 0.88, 0.8), 2.5)
area("Fill", (-2.4, -2.7, 1.5), (0, 0, 1.0), 340, (0.68, 0.76, 1.0), 2.8)
area("RimL", (-1.7, 2.1, 2.7), (0, 0, 1.2), 520, (0.75, 0.55, 0.95), 1.6)
area("RimR", (1.9, 2.0, 2.5), (0, 0, 1.1), 420, (1.0, 0.58, 0.62), 1.5)
area("Top", (0.0, -0.4, 4.4), (0, 0, 1.1), 220, (1.0, 0.95, 0.9), 2.0)
camd = bpy.data.cameras.new("WideCam"); cam = bpy.data.objects.new("WideCam", camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_width = 36; camd.lens = 58

def shoot(name, target, direction, dist, res):
    tgt = Vector(target); d = Vector(direction).normalized(); cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True); print("WIDE", name)

def set_action(name, frame):
    arm.animation_data_create(); act = bpy.data.actions[name]; arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and len(act.slots): arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    sc.frame_set(frame); bpy.context.view_layer.update()
if mesh.data.shape_keys:
    for kb in mesh.data.shape_keys.key_blocks: kb.value = 0.0

SAMPLES = [("Idle", 18, "idle"), ("Walk", 8, "walk"), ("Run", 4, "run_f4"), ("Run", 8, "run_f8"), ("Run", 12, "run_f12"), ("Run", 16, "run_f16"),
           ("Wave", 12, "wave_f12"), ("Wave", 24, "wave_f24"), ("Wave", 36, "wave_f36"), ("Point", 23, "point"), ("Shrug", 20, "shrug"),
           ("Talk", 12, "talk"), ("Laugh", 40, "laugh"), ("Surprise", 6, "surprise"), ("Sit", 24, "sit"), ("Guitar", 16, "guitar_f16"), ("Guitar", 48, "guitar_f48")]
for clip, frame, tag in SAMPLES:
    set_action(clip, frame)
    shoot(f"wide_{tag}.png", (0.03, 0.0, 1.03), (0.10, -1.0, 0.075), 5.0, (560, 680))
print("WIDE_QA_DONE")
