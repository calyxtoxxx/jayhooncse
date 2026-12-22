"""Render pose + facial-morph QA samples from jay_flow.blend.

blender -b jay_flow.blend -P render_samples.py -- <outdir> [poses|morphs|all]
"""
from __future__ import annotations
import bpy, sys, os, math, json
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(argv[0]) if argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
MODE = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
arm = next(o for o in sc.objects if o.type == "ARMATURE")
mesh = next(o for o in sc.objects if o.type == "MESH")

sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.taa_render_samples = 32
    sc.eevee.use_raytracing = True
except Exception:
    pass
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.0

# -------- neutral studio stage --------
w = bpy.data.worlds.new("QA_World")
w.use_nodes = True
bg = w.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.045, 0.05, 0.07, 1.0)
bg.inputs[1].default_value = 0.55
sc.world = w

def matte(name, color, rough=0.7, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1.0)
        b.inputs["Emission Strength"].default_value = emit
    return m

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.003))
floor = bpy.context.object; floor.name = "QA_Floor"; floor.data.materials.append(matte("QA_FloorMat", (0.10, 0.11, 0.14), 0.6))
# soft back wall / cyclorama
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3.2, 5.0), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.name = "QA_Wall"; wall.data.materials.append(matte("QA_WallMat", (0.07, 0.075, 0.10), 0.85))

def area(name, loc, target, energy, color, size):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = energy; ld.color = color; ld.shape = "DISK"; ld.size = size
    lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

area("QA_Key", (2.2, -3.3, 2.9), (0, 0, 1.1), 520, (1.0, 0.9, 0.82), 2.4)
area("QA_Fill", (-2.6, -2.5, 1.3), (0, 0, 1.0), 260, (0.68, 0.80, 1.0), 2.8)
area("QA_RimL", (-1.8, 1.9, 2.5), (0, 0, 1.2), 460, (0.75, 0.55, 0.95), 1.6)
area("QA_RimR", (2.0, 1.7, 2.2), (0, 0, 1.1), 380, (1.0, 0.62, 0.62), 1.5)
area("QA_Top", (0.0, -0.4, 4.3), (0, 0, 1.1), 180, (1.0, 0.95, 0.88), 2.0)

camd = bpy.data.cameras.new("QA_Cam"); cam = bpy.data.objects.new("QA_Cam", camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_width = 36; camd.dof.use_dof = False

def shoot(path, target, direction, dist, res, lens=60, ortho=None):
    tgt = Vector(target); d = Vector(direction).normalized()
    cam.location = tgt + d * dist
    cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    camd.lens = lens
    if ortho:
        camd.type = "ORTHO"; camd.ortho_scale = ortho
    else:
        camd.type = "PERSP"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("QA_RENDERED", path)

def set_action(name):
    arm.animation_data_create()
    if name is None:
        arm.animation_data.action = None
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        bpy.context.view_layer.update()
        return
    act = bpy.data.actions[name]
    arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception as ex:
        print("slot", ex)

def clear_morphs():
    if mesh.data.shape_keys:
        for kb in mesh.data.shape_keys.key_blocks:
            kb.value = 0.0
        mesh.data.shape_keys.update_tag()
        mesh.update_tag()
        bpy.context.view_layer.update()

# pose samples: (clip, frame, expected description)
POSE_SAMPLES = [
    ("rest", None, "00_rest"),
    ("Idle", 18, "idle"), ("Walk", 8, "walk"), ("Run", 6, "run"), ("Wave", 24, "wave"), ("Point", 23, "point"),
    ("Nod", 8, "nod"), ("ShakeHead", 8, "shakehead"), ("Shrug", 20, "shrug"), ("Talk", 12, "talk"),
    ("Laugh", 40, "laugh"), ("Surprise", 6, "surprise"), ("Sit", 24, "sit"), ("Guitar", 24, "guitar"),
]
pose_meta = {}
if MODE in ("poses", "all"):
    clear_morphs()
    for clip, frame, tag in POSE_SAMPLES:
        set_action(None if clip == "rest" else clip)
        sc.frame_set(0 if frame is None else frame)
        bpy.context.view_layer.update()
        # compute deformed bounds for the report
        dg = bpy.context.evaluated_depsgraph_get()
        ev = mesh.evaluated_get(dg)
        em = ev.to_mesh()
        zs = [(ev.matrix_world @ v.co) for v in em.vertices]
        bbmin = [round(min(p[k] for p in zs), 4) for k in range(3)]
        bbmax = [round(max(p[k] for p in zs), 4) for k in range(3)]
        ev.to_mesh_clear()
        pose_meta[clip] = {"frame": frame, "bbox_min": bbmin, "bbox_max": bbmax}
        path = os.path.join(OUT, f"pose_{tag}.png")
        shoot(path, (0.0, 0.0, 1.03), (0.42, -1.0, 0.08), 5.25, (620, 800), lens=62)
    open(os.path.join(OUT, "pose_meta.json"), "w").write(json.dumps(pose_meta, indent=2))

MORPH_SAMPLES = ["rest", "blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide", "mouthRound", "mouthPucker",
                 "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U",
                 "viseme_rest", "lookUp", "lookDown"]
if MODE in ("morphs", "all"):
    set_action(None)
    sc.frame_set(0)
    for mn in MORPH_SAMPLES:
        clear_morphs()
        if mn != "rest":
            mesh.data.shape_keys.key_blocks[mn].value = 1.0
            mesh.data.shape_keys.update_tag(); mesh.update_tag(); bpy.context.view_layer.update()
        path = os.path.join(OUT, f"morph_{mn}.png")
        shoot(path, (0.0, -0.06, 1.815), (0.22, -1.0, 0.04), 2.05, (560, 600), lens=96)
print("QA_SAMPLES_DONE", MODE)
