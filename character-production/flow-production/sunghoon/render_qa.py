"""Render pose and facial-morph QA plates from the built .blend (never edits outputs)."""
import bpy, sys, os, math, json
from pathlib import Path
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "character-production" / "reports" / "visual" / "flow" / "sunghoon-rig"
OUT.mkdir(parents=True, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BLEND = argv[0] if argv else str(HERE / "sunghoon_flow.blend")
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH")
scene.render.engine = "BLENDER_EEVEE"
scene.view_settings.view_transform = "Standard"
scene.render.film_transparent = False
scene.render.image_settings.file_format = "PNG"
world = bpy.data.worlds.new("QAWorld"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.075, 0.085, 0.105, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9


def light(name, loc, energy, color=(1, 1, 1), size=4.0):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.color = color; d.size = size
    ob = bpy.data.objects.new(name, d); scene.collection.objects.link(ob); ob.location = loc
    ob.rotation_euler = (Vector((0.0, 0, 1.15)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


light("QAKey", (-2.4, -3.4, 3.3), 520, (1.0, 0.95, 0.90)); light("QAFill", (2.8, -2.6, 2.0), 260, (0.82, 0.9, 1.0))
light("QARim", (1.2, 2.6, 3.0), 420, (0.85, 0.9, 1.0)); light("QATop", (0.0, -0.3, 3.8), 160, (1.0, 0.98, 0.95))
cd = bpy.data.cameras.new("QACam"); cam = bpy.data.objects.new("QACam", cd); scene.collection.objects.link(cam); scene.camera = cam


def set_cam(loc, target, ortho, res):
    cd.type = "ORTHO"; cd.ortho_scale = ortho
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x, scene.render.resolution_y = res; scene.render.resolution_percentage = 100


def reset_keys():
    if mesh.data.shape_keys:
        for kb in mesh.data.shape_keys.key_blocks:
            kb.value = 0.0


def set_action(name, frame):
    arm.animation_data_create()
    act = bpy.data.actions.get(name)
    arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    scene.frame_set(frame)
    bpy.context.view_layer.update()


# ---------------- pose plates ----------------
POSE_FRAMES = [("Idle", 25), ("Regal", 34), ("Talk", 16), ("Nod", 8), ("ShakeHead", 7), ("Shrug", 14), ("Laugh", 4),
               ("Surprise", 8), ("Wave", 23), ("Point", 20), ("Walk", 7), ("Run", 5), ("Sit", 40)]
# wide enough for the full in-place leg/arm range
set_cam((0.02, -6.0, 1.02), (0.02, 0.0, 1.02), 2.35, (640, 860))
for name, frame in POSE_FRAMES:
    reset_keys(); set_action(name, frame)
    scene.render.filepath = str(OUT / f"pose_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("[QA] pose", name, frame, flush=True)
# extra 3/4 plate of Wave + back/threequarter of Idle for silhouette check
set_cam((2.3, -5.2, 1.25), (0.02, 0.0, 1.02), 2.30, (640, 860))
reset_keys(); set_action("Wave", 23); scene.render.filepath = str(OUT / "pose_Wave_threequarter.png"); bpy.ops.render.render(write_still=True)
set_cam((0.02, 6.0, 1.10), (0.02, 0.0, 1.02), 2.30, (640, 860))
reset_keys(); set_action("Idle", 1); scene.render.filepath = str(OUT / "pose_Idle_back.png"); bpy.ops.render.render(write_still=True)

# ---------------- morph plates ----------------
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
set_cam((0.085, -5.0, 1.745), (0.085, 0.0, 1.745), 0.50, (560, 560))
key_names = [k.name for k in mesh.data.shape_keys.key_blocks]

SINGLE = ["Basis", "blink", "smile", "happy", "sad", "angry", "surprised", "jawOpen", "mouthWide", "mouthRound", "mouthPucker",
          "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "lookUp", "lookDown",
          "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U"]
for k in SINGLE:
    reset_keys()
    if k != "Basis": mesh.data.shape_keys.key_blocks[k].value = 1.0
    bpy.context.view_layer.update()
    scene.render.filepath = str(OUT / f"morph_{k}.png"); bpy.ops.render.render(write_still=True)
    print("[QA] morph", k, flush=True)

# runtime-style expression combinations (weights from runtime/js/config.js, additive shape key values)
EXPR = {
    "neutral": {"relaxed": 1.0, "viseme_rest": 0.8},
    "happy": {"happy": 0.95, "smile": 0.85, "joy": 0.8, "mouthSmile": 0.85, "mouthSmileLeft": 0.8, "mouthSmileRight": 0.8, "cheekSquintLeft": 0.45, "cheekSquintRight": 0.45, "eyeSquintLeft": 0.35, "eyeSquintRight": 0.35, "browInnerUp": 0.18, "eyebrowsUp": 0.22},
    "sad": {"sad": 0.95, "sorrow": 0.9, "mouthFrown": 0.85, "mouthFrownLeft": 0.8, "mouthFrownRight": 0.8, "browInnerUp": 0.85, "eyeLookDownLeft": 0.5, "eyeLookDownRight": 0.5, "mouthShrugLower": 0.45, "mouthLowerDownLeft": 0.25, "mouthLowerDownRight": 0.25, "frown": 0.9, "lookDown": 0.75, "mouthRound": 0.3, "eyebrowsUp": 0.35},
    "angry": {"angry": 0.95, "anger": 0.95, "browDown": 0.9, "browDownLeft": 0.9, "browDownRight": 0.9, "eyeSquintLeft": 0.55, "eyeSquintRight": 0.55, "mouthFrownLeft": 0.65, "mouthFrownRight": 0.65, "noseSneerLeft": 0.35, "noseSneerRight": 0.35, "jawOpen": 0.08, "frown": 0.85, "eyebrowsDown": 0.9, "mouthPucker": 0.28},
    "surprised": {"surprised": 0.95, "surprise": 0.95, "eyeWide": 0.9, "eyeWideLeft": 0.9, "eyeWideRight": 0.9, "browInnerUp": 0.85, "browOuterUpLeft": 0.8, "browOuterUpRight": 0.8, "jawOpen": 0.62, "mouthFunnel": 0.25, "eyebrowsUp": 0.9, "mouthRound": 0.55, "mouthWide": 0.2},
    "playful": {"playful": 0.9, "happy": 0.65, "smile": 0.55, "mouthSmileLeft": 0.8, "mouthSmileRight": 0.55, "mouthDimpleLeft": 0.65, "browOuterUpLeft": 0.55, "eyeSquintRight": 0.35, "cheekSquintLeft": 0.35, "mouthSmile": 0.78, "eyebrowsUp": 0.38},
    # blink overlaid on neutral + a talking vowel to test combination
    "blink_only": {"blink": 1.0},
    "blink_plus_viseme_AA": {"blink": 1.0, "viseme_AA": 0.85, "jawOpen": 0.6},
}
for ename, weights in EXPR.items():
    reset_keys()
    for k, v in weights.items():
        kb = mesh.data.shape_keys.key_blocks.get(k)
        if kb is not None and k != "Basis":
            kb.value = min(1.0, kb.value + v)
    bpy.context.view_layer.update()
    scene.render.filepath = str(OUT / f"expr_{ename}.png"); bpy.ops.render.render(write_still=True)
    print("[QA] expr", ename, flush=True)
print("QA_RENDER_DONE", OUT)
