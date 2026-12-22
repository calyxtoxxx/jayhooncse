"""Canonical production inspection renders for the authoritative character blends.

Run:
  blender -b character-production/model/out/jay.blend -P character-production/tools/inspect_character.py -- --prefix baseline_jay --shots front,threequarter,side,back,face,hair,clothing,accessories,clay,wire
All cameras, lights and scales are fixed per shot so before/after plates are comparable.
"""
from __future__ import annotations
import bpy, sys, os, math, argparse
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "reports", "visual")

p = argparse.ArgumentParser()
p.add_argument("--prefix", required=True)
p.add_argument("--shots", default="front,threequarter,side,back,face,hair,clothing,hands,accessories,clay,wire")
p.add_argument("--out", default=OUT)
p.add_argument("--scale", type=float, default=1.0)
p.add_argument("--samples", type=int, default=48)
args = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
args.out = os.path.abspath(args.out)
os.makedirs(args.out, exist_ok=True)
sc = bpy.context.scene

# ---------------- render / colour management ----------------
sc.render.engine = "CYCLES"
sc.cycles.device = "GPU"
sc.cycles.samples = args.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.cycles.transparent_max_bounces = 4
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.compression = 30
sc.render.film_transparent = False
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
for look in ("AgX - Medium High Contrast", "Medium High Contrast", "None"):
    try:
        sc.view_settings.look = look
        break
    except Exception:
        pass
sc.view_settings.exposure = 0.0

# ---------------- world / studio ----------------
w = bpy.data.worlds.get("InspectionWorld") or bpy.data.worlds.new("InspectionWorld")
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.055, 0.065, 0.085, 1.0)
bg.inputs["Strength"].default_value = 0.35
sc.world = w

STAGE = []

def link_obj(ob):
    sc.collection.objects.link(ob)
    ob["inspection_stage"] = True
    STAGE.append(ob)
    return ob

def clear_stage():
    for ob in list(STAGE):
        try:
            bpy.data.objects.remove(ob, do_unlink=True)
        except Exception:
            pass
    STAGE.clear()

def matte(name, color, rough=0.72, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m

def add_plane(name, loc, rot, size, material):
    me = bpy.data.meshes.new(name + "_mesh")
    s = size * 0.5
    me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)])
    me.update()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(material)
    return link_obj(ob)

def add_light(name, loc, target, power, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    ob = bpy.data.objects.new(name, data)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return link_obj(ob)

def build_stage(neutral=True):
    clear_stage()
    floor = matte("InspectFloor", (0.060, 0.064, 0.074), 0.58)
    back = matte("InspectBack", (0.075, 0.085, 0.105), 0.9)
    add_plane("InspectFloor", (0, 0, -0.006), (0, 0, 0), 16, floor)
    add_plane("InspectBack", (0, 3.2, 2.8), (math.radians(78), 0, 0), 16, back)
    # Large soft key, cool fill, warm rim. Neutral enough to expose form rather than hide it.
    add_light("InspectKey", (-2.6, -3.3, 3.5), (0, 0, 1.45), 340, (1.0, 0.93, 0.86), 2.4)
    add_light("InspectFill", (3.0, -2.1, 2.1), (0, 0, 1.2), 105, (0.78, 0.87, 1.0), 3.0)
    add_light("InspectRim", (1.6, 2.4, 2.9), (0, 0, 1.5), 300, (0.80, 0.88, 1.0), 1.8)
    add_light("InspectRimWarm", (-1.9, 1.7, 2.3), (0, 0, 1.4), 135, (1.0, 0.66, 0.52), 1.6)
    add_light("InspectTop", (0.0, -0.4, 3.8), (0, 0, 1.6), 85, (1.0, 0.98, 0.95), 2.2)

def camera(loc, target, lens=85.0, res=(900, 1200)):
    cd = bpy.data.cameras.new("InspectCam")
    cd.lens = lens
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new("InspectCam", cd)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    link_obj(cam)
    sc.camera = cam
    sc.render.resolution_x = int(res[0] * args.scale)
    sc.render.resolution_y = int(res[1] * args.scale)

# Find character rig/action and restore neutral pose.
arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
if arm and arm.animation_data:
    for clip in ("Idle", "idle"):
        act = bpy.data.actions.get(clip)
        if act:
            arm.animation_data.action = act
            try:
                if hasattr(arm.animation_data, "action_slot") and len(act.slots):
                    arm.animation_data.action_slot = act.slots[0]
            except Exception:
                pass
            break
sc.frame_set(1)
for kb in ([] if not bpy.data.objects else []):
    pass
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks:
            kb.value = 0.0
bpy.context.view_layer.update()

# ---------------- materials for clay/wire overrides ----------------
clay_mat = matte("InspectClay", (0.47, 0.45, 0.43), 0.68)
clay_mat.use_nodes = True
nt = clay_mat.node_tree
b = nt.nodes.get("Principled BSDF")
b.inputs["Base Color"].default_value = (0.47, 0.45, 0.43, 1)
b.inputs["Roughness"].default_value = 0.68
b.inputs["Specular IOR Level"].default_value = 0.36
# Wireframe material: neutral clay with dark topology lines derived from the actual mesh.
wire_mat = bpy.data.materials.new("InspectWire")
wire_mat.use_nodes = True
nt = wire_mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
outn = nt.nodes.new("ShaderNodeOutputMaterial")
mix = nt.nodes.new("ShaderNodeMixShader")
wire = nt.nodes.new("ShaderNodeWireframe")
wire.use_pixel_size = False
wire.inputs["Size"].default_value = 0.00065
clayn = nt.nodes.new("ShaderNodeBsdfPrincipled")
clayn.inputs["Base Color"].default_value = (0.62, 0.64, 0.68, 1)
clayn.inputs["Roughness"].default_value = 0.7
linen = nt.nodes.new("ShaderNodeEmission")
linen.inputs["Color"].default_value = (0.015, 0.025, 0.055, 1)
linen.inputs["Strength"].default_value = 1.0
nt.links.new(wire.outputs["Fac"], mix.inputs[0])
nt.links.new(clayn.outputs[0], mix.inputs[1])
nt.links.new(linen.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], outn.inputs["Surface"])

SHOTS = {
    "front": dict(loc=(0.0, -4.85, 1.11), tgt=(0.0, 0.0, 0.95), lens=78, res=(900, 1250)),
    "threequarter": dict(loc=(2.75, -3.95, 1.28), tgt=(0.0, 0.0, 0.96), lens=78, res=(900, 1250)),
    "side": dict(loc=(4.95, 0.0, 1.14), tgt=(0.0, 0.0, 0.95), lens=78, res=(900, 1250)),
    "back": dict(loc=(-1.35, 4.65, 1.28), tgt=(0.0, 0.0, 0.95), lens=78, res=(900, 1250)),
    "face": dict(loc=(0.0, -0.80, 1.688), tgt=(0.0, -0.035, 1.682), lens=88, res=(1000, 1100)),
    "face34": dict(loc=(0.42, -0.68, 1.70), tgt=(0.0, -0.03, 1.682), lens=88, res=(1000, 1100)),
    "hair": dict(loc=(0.56, -0.70, 1.86), tgt=(0.0, 0.0, 1.735), lens=80, res=(1000, 1100)),
    "clothing": dict(loc=(0.25, -1.65, 1.42), tgt=(0.0, 0.0, 1.30), lens=78, res=(1000, 1100)),
    "hands": dict(loc=(-0.28, -2.4, 1.25), tgt=(0.02, 0.0, 0.99), lens=85, res=(1000, 1000)),
    "accessories": dict(loc=(0.75, -2.15, 1.56), tgt=(0.05, -0.08, 1.25), lens=78, res=(1000, 1100)),
}

for shot in args.shots.split(","):
    shot = shot.strip()
    if not shot:
        continue
    is_clay = shot in ("clay", "wire")
    build_stage(neutral=True)
    if shot == "back":
        back_ob = bpy.data.objects.get("InspectBack")
        if back_ob:
            back_ob.hide_render = True
    if is_clay:
        bpy.context.view_layer.material_override = clay_mat if shot == "clay" else wire_mat
        # Move lights and backdrop for a clean neutral inspection environment.
        bg.inputs["Color"].default_value = (0.32, 0.34, 0.38, 1.0)
        bg.inputs["Strength"].default_value = 0.8
        spec = dict(loc=(2.60, -4.05, 1.27), tgt=(0.0, 0.0, 0.96), lens=78, res=(900, 1250))
    else:
        bpy.context.view_layer.material_override = None
        bg.inputs["Color"].default_value = (0.055, 0.065, 0.085, 1.0)
        bg.inputs["Strength"].default_value = 0.35
        if shot not in SHOTS:
            continue
        spec = SHOTS[shot]
    camera(spec["loc"], spec["tgt"], spec["lens"], spec["res"])
    label = shot
    path = os.path.join(args.out, f"{args.prefix}_{label}.png")
    sc.render.filepath = path
    print(f"[inspect] rendering {shot} -> {path}", flush=True)
    bpy.ops.render.render(write_still=True)
    print(f"[inspect] wrote {path}", flush=True)
print("[inspect] complete")
