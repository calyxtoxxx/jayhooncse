"""Studio renders for Jay / Marshall Lee.  blender -b out/jay.blend -P render_jay.py -- [shots] [scale]"""
from __future__ import annotations
import bpy, sys, os, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.dirname(HERE)
OUT = os.path.join(MODEL_DIR, "out")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
shots = args[0].split(",") if args else ["beauty", "face", "ref"]
scale = float(args[1]) if len(args) > 1 else 1.0
SUFFIX = args[2] if len(args) > 2 else ""

sc = bpy.context.scene
arm = bpy.data.objects["Jay_Armature"]
face = bpy.data.objects["Jay_Face"]


def set_view():
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        pass
    for look in ("AgX - Medium High Contrast", "AgX - AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            sc.view_settings.look = look
            break
        except Exception:
            pass
    sc.view_settings.exposure = -0.15


def clear_stage():
    for ob in list(bpy.data.objects):
        if ob.get("stage"):
            bpy.data.objects.remove(ob, do_unlink=True)


def make_mat_emissionish(name, color, rough=.5, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def build_stage(mode="crimson"):
    clear_stage()
    stage = []
    # backdrop: large plane behind, with radial crimson glow to charcoal
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 2.4, 1.9), rotation=(math.radians(90), 0, 0))
    back = bpy.context.object; back.name = "StageBack"; back["stage"] = True
    m = bpy.data.materials.new("StageGradient_" + mode)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (.02, .012, .016, 1)
    b.inputs["Roughness"].default_value = .85
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.location = (-720, 0)
    mp.inputs["Location"].default_value = (-0.5, -0.5, 0)
    mp.inputs["Scale"].default_value = (1.0, 1.4, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    # radial distance from centre using vector math
    vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = "LENGTH"; vm.location = (-520, 0)
    nt.links.new(mp.outputs["Vector"], vm.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-330, 0)
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.20, 0.016, 0.028, 1) if mode == "crimson" else (0.10, 0.022, 0.032, 1)
    cr.elements[1].position = 0.62; cr.elements[1].color = (0.006, 0.005, 0.010, 1)
    e = cr.elements.new(0.26); e.color = (0.070, 0.008, 0.016, 1) if mode == "crimson" else (0.040, 0.010, 0.018, 1)
    nt.links.new(vm.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    # slight emission so the gradient remains rich under studio lights
    nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.20
    back.data.materials.append(m)
    # floor
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.004))
    floor = bpy.context.object; floor.name = "StageFloor"; floor["stage"] = True
    fm = make_mat_emissionish("StageFloorMat_" + mode, (0.012, 0.009, 0.013), rough=.28)
    fm.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.25
    floor.data.materials.append(fm)
    stage += [back, floor]
    return stage


def add_light(name, kind, loc, target, power, color, size=1.0, spot_size=60):
    data = bpy.data.lights.new(name, kind)
    data.energy = power
    data.color = color
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    elif kind == "SPOT":
        data.spot_size = math.radians(spot_size)
        data.spot_blend = 0.5
        data.shadow_soft_size = size
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    ob["stage"] = True
    return ob


def rig_lights(loc_scale=1.0, rim=True, warm=True):
    tgt = (0, 0, 1.25)
    lights = []
    lights.append(add_light("Key", "AREA", (-1.35, -2.35, 2.55), (0, -0.05, 1.45), 110, (1.0, 0.88, 0.80), size=1.3))
    lights.append(add_light("Fill", "AREA", (1.75, -1.85, 1.65), (0, -0.05, 1.25), 34, (0.74, 0.84, 1.0), size=2.0))
    if rim:
        lights.append(add_light("RimCrimson", "AREA", (1.25, 1.25, 2.25), (0, 0, 1.42), 130, (1.0, 0.30, 0.34), size=0.9))
        lights.append(add_light("RimCool", "AREA", (-1.55, 1.05, 2.05), (0, 0, 1.35), 60, (0.60, 0.70, 1.0), size=0.9))
    lights.append(add_light("HairKick", "SPOT", (0.15, -1.6, 2.75), (0, -0.02, 1.72), 24, (1.0, 0.92, 0.82), size=0.35, spot_size=38))
    return lights


def setup_camera(loc, target, lens=85.0, res=(1100, 1500)):
    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = lens
    cam_data.sensor_width = 36.0
    cam = bpy.data.objects.new("StudioCam", cam_data)
    sc.collection.objects.link(cam)
    cam["stage"] = True
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.resolution_x = int(res[0] * scale)
    sc.render.resolution_y = int(res[1] * scale)
    sc.render.resolution_percentage = 100
    return cam


def configure_render(samples=64):
    sc.render.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    for attr, val in (("taa_render_samples", samples), ("use_shadows", True), ("use_raytracing", True), ("use_gtao", True)):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass
    try:
        sc.render.image_settings.file_format = "PNG"
        sc.render.image_settings.color_mode = "RGB"
        sc.render.image_settings.compression = 30
    except Exception:
        pass
    # world: very dark warm
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.018, 0.012, 0.016, 1)
    bg.inputs["Strength"].default_value = 0.22


def set_action(name, frame, morphs=None):
    act = bpy.data.actions.get(name)
    arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception as ex:
        print("slot", ex)
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    for kb in face.data.shape_keys.key_blocks:
        kb.value = 0.0
    if morphs:
        for k, v in morphs.items():
            if k in face.data.shape_keys.key_blocks:
                face.data.shape_keys.key_blocks[k].value = v
    bpy.context.view_layer.update()


set_view()
configure_render(int(args[3]) if len(args) > 3 else 48)

for shot in shots:
    if shot == "beauty":
        build_stage("crimson")
        rig_lights()
        set_action("Guitar", 25, {"smile": 0.45})
        setup_camera((1.02, -4.55, 1.42), (0.105, -0.03, 0.99), lens=80.0, res=(1100, 1500))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_beauty{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
    elif shot == "face":
        build_stage("crimson")
        rig_lights()
        set_action("Idle", 18, {"smile": 0.55})
        setup_camera((0.115, -0.90, 1.705), (0.012, -0.03, 1.708), lens=85.0, res=(1100, 1200))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_face{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
    elif shot == "ref":
        build_stage("ref")
        rig_lights()
        set_action("Idle", 1, {"smile": 0.25})
        setup_camera((-0.98, -4.6, 1.30), (0.02, -0.02, 0.965), lens=80.0, res=(1100, 1500))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_ref{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
    elif shot == "back":
        build_stage("crimson")
        rig_lights()
        set_action("Idle", 1, {})
        setup_camera((0.85, 4.4, 1.40), (0.0, 0.0, 0.98), lens=80.0, res=(1000, 1400))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_back{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
    elif shot == "side":
        build_stage("crimson")
        rig_lights()
        set_action("Idle", 1, {})
        setup_camera((4.4, -0.6, 1.45), (0.0, 0.0, 0.98), lens=80.0, res=(1000, 1400))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_side{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
    elif shot == "bust":
        build_stage("crimson")
        rig_lights()
        set_action("Guitar", 25, {"smile": 0.4})
        setup_camera((0.55, -2.25, 1.58), (0.04, -0.05, 1.48), lens=85.0, res=(1200, 1300))
        sc.render.filepath = os.path.join(OUT, f"preview_jay_bust{SUFFIX}.png")
        bpy.ops.render.render(write_still=True)
print("renders complete")
