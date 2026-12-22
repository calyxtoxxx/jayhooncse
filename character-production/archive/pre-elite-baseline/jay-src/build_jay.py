"""Build JAY as MARSHALL LEE â€” original procedural collectible figure.
Run: blender -b -P build_jay.py
Outputs out/jay.blend and out/jay.glb (+ jay_manifest.json)
"""
from __future__ import annotations
import bpy, sys, os, math, json, time
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import geolib as GL
from geolib import Part, finalize, build_materials, V, lerp, clamp, smoothstep, gauss
import jay_head as JH
import jay_body as JB
import jay_outfit as JO
import jay_guitar as JG

ROOT = os.path.dirname(HERE)          # character-production/model
OUT = os.path.join(ROOT, "out")       # character-production/model/out
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0


# ---------------------------------------------------------------------------
def make_armature():
    ad = bpy.data.armatures.new("Jay_Armature")
    arm = bpy.data.objects.new("Jay_Armature", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = ad.edit_bones
    defs = [
        ("root", (0, 0, 0), (0, 0, 0.12), None),
        ("pelvis", (0, 0, 0.935), (0, 0, 1.045), "root"),
        ("spine", (0, 0, 1.045), (0, 0, 1.195), "pelvis"),
        ("chest", (0, 0, 1.195), (0, 0, 1.452), "spine"),
        ("neck", (0, 0, 1.452), (0, 0, 1.588), "chest"),
        ("head", (0, 0, 1.588), (0, 0, 1.825), "neck"),
    ]
    defs += JB.bone_table()
    for s, side in ((1.0, "L"), (-1.0, "R")):
        defs += [
            (f"thigh.{side}", (s * 0.094, 0.0, 0.935), (s * 0.098, -0.004, 0.515), "pelvis"),
            (f"shin.{side}", (s * 0.098, -0.004, 0.515), (s * 0.098, 0.012, 0.108), f"thigh.{side}"),
            (f"foot.{side}", (s * 0.098, 0.012, 0.108), (s * 0.098, -0.095, 0.034), f"shin.{side}"),
            (f"toe.{side}", (s * 0.098, -0.095, 0.034), (s * 0.098, -0.215, 0.030), f"foot.{side}"),
        ]
    defs += [("prop_guitar", tuple(JG.BODY_POS), tuple(JG.BODY_POS + Vector((0.10, 0.0, 0.12))), "chest")]
    for name, head, tail, parent in defs:
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = name != "root"
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    ad.display_type = "OCTAHEDRAL"
    arm.show_in_front = False
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm, defs


# ---------------------------------------------------------------------------
# Actions
# ---------------------------------------------------------------------------
def action_begin(arm, name):
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    # Blender 4.4+/5.x slotted actions: make sure a slot is assigned to this object
    try:
        if hasattr(arm.animation_data, "action_slot"):
            if arm.animation_data.action_slot is None:
                slot = act.slots.new(id_type="OBJECT", name=arm.name)
                arm.animation_data.action_slot = slot
    except Exception as ex:
        print("slot setup note:", ex)
    return act


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def key_bones(arm, names, frame, loc=False):
    for n in names:
        pb = arm.pose.bones[n]
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        if loc or n in ("root", "pelvis", "prop_guitar"):
            pb.keyframe_insert(data_path="location", frame=frame)


def qaxis(axis, deg):
    return Quaternion(Vector(axis).normalized(), math.radians(deg))


def set_local(arm, mapping):
    for name, q in mapping.items():
        if name.startswith("__"):
            continue
        pb = arm.pose.bones[name]
        pb.rotation_quaternion = q


def make_local_loop(arm, name, nframes, fn, step=2, extra_bones=()):
    act = action_begin(arm, name)
    names = ["pelvis", "spine", "chest", "neck", "head", "prop_guitar"] + list(extra_bones)
    for side in ("L", "R"):
        names += [f"clavicle.{side}", f"upper_arm.{side}", f"forearm.{side}", f"hand.{side}", f"thigh.{side}", f"shin.{side}", f"foot.{side}"]
    frames = list(range(1, nframes + 1, step))
    if frames[-1] != nframes:
        frames.append(nframes)
    for f in frames:
        clear_pose(arm)
        t = (f - 1) / nframes * math.tau
        m = fn(t, f)
        set_local(arm, m)
        # root/pelvis translation
        loc = m.get("__loc__")
        if loc:
            # pelvis bone local Y is world +Z, local Z is world -Y
            arm.pose.bones["pelvis"].location = (loc[0], loc[2], -loc[1] if len(loc) > 1 else 0.0)
        key_bones(arm, names, f, loc=True)
    act.use_frame_range = True
    act.frame_start = 1
    act.frame_end = nframes
    return act


def build_actions(arm, defs):
    all_bones = [d[0] for d in defs]
    # ---------------- Idle (72f = 3s loop): subtle breath, weight shift, guitar sway
    def idle(t, f):
        b = math.sin(t * 2)
        return {
            "spine": qaxis((1, 0, 0), 1.2 + 0.8 * b) @ qaxis((0, 0, 1), 0.6 * math.sin(t)),
            "chest": qaxis((1, 0, 0), -1.0 + 1.0 * b) @ qaxis((0, 1, 0), 0.7 * math.sin(t)),
            "neck": qaxis((0, 1, 0), 1.5 * math.sin(t + 0.5)),
            "head": qaxis((1, 0, 0), 1.5 * math.sin(t * 2 + 0.8)) @ qaxis((0, 1, 0), 2.0 * math.sin(t + 0.3)),
            "clavicle.L": qaxis((0, 1, 0), 1.0 * b),
            "clavicle.R": qaxis((0, 1, 0), -1.0 * b),
            "upper_arm.L": qaxis((1, 0, 0), 1.2 * math.sin(t + 0.6)),
            "upper_arm.R": qaxis((1, 0, 0), -1.0 * math.sin(t + 0.6)),
            "prop_guitar": qaxis((1, 0, 0), 0.8 * math.sin(t)) @ qaxis((0, 0, 1), 0.8 * math.sin(t + 0.5)),
        }
    make_local_loop(arm, "Idle", 72, idle, step=4)

    # ---------------- Guitar (96f = 4s loop): arms posed on the instrument with strumming motion
    act = action_begin(arm, "Guitar")
    sh_r = Vector((-JB.SH.x, JB.SH.y, JB.SH.z)); sh_l = Vector((JB.SH.x, JB.SH.y, JB.SH.z))
    frames = list(range(1, 98, 3))
    for f in frames:
        clear_pose(arm)
        t = (f - 1) / 96.0 * math.tau
        # subtle body groove
        arm.pose.bones["spine"].rotation_quaternion = qaxis((1, 0, 0), 2.0 + 1.2 * math.sin(t * 2)) @ qaxis((0, 1, 0), 2.2 * math.sin(t))
        arm.pose.bones["chest"].rotation_quaternion = qaxis((0, 1, 0), -1.5 * math.sin(t)) @ qaxis((1, 0, 0), 1.2 * math.sin(t * 2 + 0.6))
        arm.pose.bones["neck"].rotation_quaternion = qaxis((1, 0, 0), 4.0 + 1.0 * math.sin(t * 2))
        arm.pose.bones["head"].rotation_quaternion = qaxis((1, 0, 0), 5.0 + 2.5 * math.sin(t * 2 + 0.5)) @ qaxis((0, 1, 0), 3.0 * math.sin(t))
        arm.pose.bones["prop_guitar"].rotation_quaternion = qaxis((1, 0, 0), 0.8 * math.sin(t * 2)) @ qaxis((0, 0, 1), 0.7 * math.sin(t))
        bpy.context.view_layer.update()

        def aim(name, head, direction, ref=Vector((1, 0, 0))):
            pb = arm.pose.bones[name]
            y = Vector(direction).normalized()
            x = y.cross(ref)
            if x.length < 1e-4:
                x = y.cross(Vector((0, 1, 0)))
            x.normalize()
            z = x.cross(y).normalized()
            rot = Matrix((x, y, z)).transposed().to_4x4()
            pb.matrix = Matrix.Translation(Vector(head)) @ rot
            bpy.context.view_layer.update()
            return pb

        def set_hand(side, wrist_ref, tg, ng):
            wr, el, t, u, n = JB.arm_frame(1.0 if side == "L" else -1.0)
            pb = arm.pose.bones[f"forearm.{side}"]
            head = pb.tail.copy()
            tg = Vector(tg).normalized(); ng = Vector(ng).normalized()
            ug = ng.cross(tg).normalized()
            Fg = Matrix((ug, tg, -ng)).transposed()
            Fr = Matrix((u, t, -n)).transposed()
            R = Fg @ Fr.transposed()
            rest_b = arm.data.bones[f"hand.{side}"].matrix_local.to_3x3()
            rot = R @ rest_b
            M = rot.to_4x4()
            M.translation = head
            arm.pose.bones[f"hand.{side}"].matrix = M
            bpy.context.view_layer.update()

        # RIGHT arm: strumming across the strings
        strum = math.sin(t * 3)
        e_r = Vector((-0.292 + 0.010 * math.sin(t * 2), -0.086, 1.185 + 0.010 * math.sin(t * 2 + 0.4)))
        aim("upper_arm.R", sh_r, e_r - sh_r)
        # forearm from actual elbow tail
        e_r_actual = arm.pose.bones["upper_arm.R"].tail.copy()
        w_r = Vector((-0.092 + 0.020 * strum, -0.268 - 0.010 * strum, 1.095 + 0.026 * strum))
        aim("forearm.R", e_r_actual, w_r - e_r_actual)
        set_hand("R", w_r, (0.34, 0.10, 0.92), (0.05, 0.94, -0.22 + 0.20 * strum))
        # LEFT arm: fretting hand on the neck
        e_l = Vector((0.300, -0.072 + 0.008 * math.sin(t), 1.238 + 0.006 * math.sin(t)))
        aim("upper_arm.L", sh_l, e_l - sh_l)
        e_l_actual = arm.pose.bones["upper_arm.L"].tail.copy()
        slide = 0.012 * math.sin(t * 2 + 0.4)
        w_l = Vector((0.250 + 0.55 * slide, -0.262, 1.372 + 0.75 * slide))
        aim("forearm.L", e_l_actual, w_l - e_l_actual)
        set_hand("L", w_l, (0.44, 0.38 + 0.05 * math.sin(t * 2), 0.82), (-0.80, 0.52, 0.20))
        # gentle finger articulation on fretting hand
        for fn in ("index", "middle", "ring", "pinky"):
            pb = arm.pose.bones[f"{fn}.01.L"]
            pb.rotation_quaternion = qaxis((1, 0, 0), 8.0 + 6.0 * math.sin(t * 2 + {"index": 0.2, "middle": 1.0, "ring": 1.8, "pinky": 2.4}[fn]))
            pb = arm.pose.bones[f"{fn}.02.L"]
            pb.rotation_quaternion = qaxis((1, 0, 0), 10.0 + 5.0 * math.sin(t * 2))
        key_bones(arm, all_bones, f, loc=True)
    act.use_frame_range = True; act.frame_start = 1; act.frame_end = 96

    # ---------------- Walk (32f loop) â€” striding in place, arms swing, guitar carried on strap
    def walk(t, f):
        s = math.sin(t); c = math.cos(t)
        return {
            "pelvis": qaxis((0, 0, 1), 4.0 * s) @ qaxis((0, 1, 0), 2.0 * s),
            "spine": qaxis((0, 0, 1), -3.0 * s) @ qaxis((1, 0, 0), 2.0),
            "chest": qaxis((0, 0, 1), -3.0 * s) @ qaxis((1, 0, 0), 1.0),
            "head": qaxis((0, 0, 1), 2.5 * s) @ qaxis((1, 0, 0), -1.5),
            "thigh.L": qaxis((1, 0, 0), -24.0 * s), "thigh.R": qaxis((1, 0, 0), 24.0 * s),
            "shin.L": qaxis((1, 0, 0), 16.0 + 16.0 * max(0.0, -c)), "shin.R": qaxis((1, 0, 0), 16.0 + 16.0 * max(0.0, c)),
            "foot.L": qaxis((1, 0, 0), -6.0 * s), "foot.R": qaxis((1, 0, 0), 6.0 * s),
            "upper_arm.L": qaxis((1, 0, 0), 16.0 * s - 8.0), "upper_arm.R": qaxis((1, 0, 0), -16.0 * s - 8.0),
            "forearm.L": qaxis((1, 0, 0), -14.0 - 8.0 * s), "forearm.R": qaxis((1, 0, 0), -14.0 + 8.0 * s),
            "prop_guitar": qaxis((0, 0, 1), 1.8 * s),
            "__loc__": (0, 0, -0.012 + 0.014 * abs(c)),
        }
    make_local_loop(arm, "Walk", 32, walk, step=2)

    # ---------------- Run (24f loop)
    def run(t, f):
        s = math.sin(t); c = math.cos(t)
        return {
            "pelvis": qaxis((1, 0, 0), 8.0) @ qaxis((0, 0, 1), 7.0 * s),
            "spine": qaxis((1, 0, 0), 8.0) @ qaxis((0, 0, 1), -5.0 * s),
            "chest": qaxis((1, 0, 0), 4.0) @ qaxis((0, 0, 1), -4.0 * s),
            "head": qaxis((1, 0, 0), -9.0) @ qaxis((0, 0, 1), 3.0 * s),
            "thigh.L": qaxis((1, 0, 0), -42.0 * s - 12.0), "thigh.R": qaxis((1, 0, 0), 42.0 * s - 12.0),
            "shin.L": qaxis((1, 0, 0), 38.0 + 32.0 * max(0.0, -c)), "shin.R": qaxis((1, 0, 0), 38.0 + 32.0 * max(0.0, c)),
            "foot.L": qaxis((1, 0, 0), -10.0 * s), "foot.R": qaxis((1, 0, 0), 10.0 * s),
            "upper_arm.L": qaxis((1, 0, 0), 34.0 * s - 14.0), "upper_arm.R": qaxis((1, 0, 0), -34.0 * s - 14.0),
            "forearm.L": qaxis((1, 0, 0), -48.0 - 14.0 * s), "forearm.R": qaxis((1, 0, 0), -48.0 + 14.0 * s),
            "prop_guitar": qaxis((1, 0, 0), 2.0 * s),
            "__loc__": (0, 0, 0.012 + 0.028 * abs(s)),
        }
    make_local_loop(arm, "Run", 24, run, step=2)

    # ---------------- Wave (48f): raise right arm and wave hand
    def wave(t, f):
        w = math.sin(t * 4)
        return {
            "spine": qaxis((0, 1, 0), -3.0), "head": qaxis((0, 1, 0), -7.0 + 2.0 * math.sin(t * 2)) @ qaxis((1, 0, 0), -3.0),
            "clavicle.R": qaxis((0, 1, 0), 12.0), "upper_arm.R": qaxis((0, 1, 0), -105.0) @ qaxis((1, 0, 0), 12.0),
            "forearm.R": qaxis((0, 1, 0), -52.0 + 8.0 * w), "hand.R": qaxis((0, 1, 0), 18.0 * w) @ qaxis((1, 0, 0), 8.0),
            "upper_arm.L": qaxis((1, 0, 0), 3.0 * math.sin(t)), "prop_guitar": qaxis((1, 0, 0), 1.0 * math.sin(t)),
        }
    make_local_loop(arm, "Wave", 48, wave, step=2)

    # ---------------- Point (48f): right arm extended forward pointing
    def point(t, f):
        return {
            "spine": qaxis((0, 0, 1), 7.0), "chest": qaxis((0, 0, 1), 5.0), "head": qaxis((0, 0, 1), -10.0) @ qaxis((1, 0, 0), 2.0),
            "clavicle.R": qaxis((0, 1, 0), 6.0),
            "upper_arm.R": qaxis((1, 0, 0), -74.0 - 3.0 * math.sin(t * 2)) @ qaxis((0, 1, 0), -14.0),
            "forearm.R": qaxis((1, 0, 0), -10.0), "hand.R": qaxis((1, 0, 0), -4.0),
            "prop_guitar": qaxis((1, 0, 0), 1.0 * math.sin(t)),
        }
    make_local_loop(arm, "Point", 48, point, step=2)

    # ---------------- Nod (32f)
    def nod(t, f):
        s = math.sin(t * 2)
        return {"head": qaxis((1, 0, 0), 13.0 * s), "neck": qaxis((1, 0, 0), 5.0 * s), "chest": qaxis((1, 0, 0), 1.5 * s)}
    make_local_loop(arm, "Nod", 32, nod, step=2)

    # ---------------- ShakeHead (32f)
    def shake(t, f):
        s = math.sin(t * 2)
        return {"head": qaxis((0, 0, 1), 17.0 * s) @ qaxis((0, 1, 0), 3.0 * math.sin(t * 4)), "neck": qaxis((0, 0, 1), 7.0 * s), "chest": qaxis((0, 0, 1), 2.0 * s)}
    make_local_loop(arm, "ShakeHead", 32, shake, step=2)

    # ---------------- Shrug (40f)
    def shrug(t, f):
        s = (1 - math.cos(t)) * 0.5  # 0..1..0
        return {"clavicle.L": qaxis((0, 1, 0), -14.0 * s), "clavicle.R": qaxis((0, 1, 0), 14.0 * s),
                "upper_arm.L": qaxis((0, 1, 0), -12.0 * s), "upper_arm.R": qaxis((0, 1, 0), 12.0 * s),
                "forearm.L": qaxis((1, 0, 0), -22.0 * s), "forearm.R": qaxis((1, 0, 0), -22.0 * s),
                "head": qaxis((0, 1, 0), 7.0 * s) @ qaxis((1, 0, 0), 2.0 * s), "spine": qaxis((1, 0, 0), -1.5 * s)}
    make_local_loop(arm, "Shrug", 40, shrug, step=2)

    # ---------------- Talk (48f): conversational head/hand gestures
    def talk(t, f):
        s = math.sin(t * 2); s2 = math.sin(t * 4 + 0.5)
        return {"head": qaxis((1, 0, 0), 3.0 * s2 + 1.5 * s) @ qaxis((0, 0, 1), 6.0 * s) @ qaxis((0, 1, 0), 3.0 * s2),
                "neck": qaxis((1, 0, 0), 1.5 * s2), "chest": qaxis((0, 0, 1), 2.5 * s),
                "upper_arm.R": qaxis((1, 0, 0), -26.0 - 8.0 * s2) @ qaxis((0, 1, 0), 16.0 * s),
                "forearm.R": qaxis((1, 0, 0), -62.0 - 12.0 * s2), "hand.R": qaxis((0, 1, 0), 14.0 * s2),
                "upper_arm.L": qaxis((1, 0, 0), 3.0 * s), "prop_guitar": qaxis((0, 0, 1), 1.2 * s)}
    make_local_loop(arm, "Talk", 48, talk, step=2)

    # ---------------- Laugh (40f): shoulders bounce, head tips back
    def laugh(t, f):
        s = math.sin(t * 4); e = (1 - math.cos(t)) * 0.5
        return {"head": qaxis((1, 0, 0), -9.0 * e + 4.5 * s * e) @ qaxis((0, 1, 0), 4.0 * s * e),
                "neck": qaxis((1, 0, 0), -3.0 * e), "chest": qaxis((1, 0, 0), -3.0 * e + 1.5 * s * e),
                "spine": qaxis((1, 0, 0), -1.5 * e + 1.0 * s * e),
                "clavicle.L": qaxis((0, 1, 0), -5.0 * abs(s) * e), "clavicle.R": qaxis((0, 1, 0), 5.0 * abs(s) * e),
                "upper_arm.L": qaxis((0, 1, 0), -3.0 * abs(s) * e), "upper_arm.R": qaxis((0, 1, 0), 3.0 * abs(s) * e),
                "prop_guitar": qaxis((1, 0, 0), 1.4 * s * e)}
    make_local_loop(arm, "Laugh", 40, laugh, step=2)

    # ---------------- Surprise (36f): recoil, shoulders up, lean back, then settle
    def surprise(t, f):
        e = math.exp(-3.5 * t) * (1 - math.exp(-2.2 * t))
        e = max(0.0, e) / 0.62
        return {"spine": qaxis((1, 0, 0), -7.0 * e), "chest": qaxis((1, 0, 0), -5.0 * e), "head": qaxis((1, 0, 0), -8.0 * e),
                "neck": qaxis((1, 0, 0), -3.0 * e),
                "clavicle.L": qaxis((0, 1, 0), -14.0 * e), "clavicle.R": qaxis((0, 1, 0), 14.0 * e),
                "upper_arm.L": qaxis((0, 1, 0), -16.0 * e) @ qaxis((1, 0, 0), -12.0 * e), "upper_arm.R": qaxis((0, 1, 0), 16.0 * e) @ qaxis((1, 0, 0), -12.0 * e),
                "forearm.L": qaxis((1, 0, 0), -48.0 * e), "forearm.R": qaxis((1, 0, 0), -48.0 * e),
                "prop_guitar": qaxis((1, 0, 0), -3.0 * e)}
    make_local_loop(arm, "Surprise", 36, surprise, step=2)

    # ---------------- Sit (96f loop): seated pose with subtle breathing
    def sit(t, f):
        b = math.sin(t * 2)
        loc_z = -0.40 + 0.002 * b
        return {"pelvis": qaxis((1, 0, 0), -6.0), "spine": qaxis((1, 0, 0), 8.0 + 1.0 * b), "chest": qaxis((1, 0, 0), 4.0 + 1.0 * b),
                "neck": qaxis((1, 0, 0), -5.0), "head": qaxis((1, 0, 0), -5.0 + 1.5 * b),
                "thigh.L": qaxis((1, 0, 0), -82.0), "thigh.R": qaxis((1, 0, 0), -82.0),
                "shin.L": qaxis((1, 0, 0), 84.0), "shin.R": qaxis((1, 0, 0), 84.0),
                "foot.L": qaxis((1, 0, 0), -4.0), "foot.R": qaxis((1, 0, 0), -4.0),
                "upper_arm.L": qaxis((1, 0, 0), -16.0 + 1.5 * b), "upper_arm.R": qaxis((1, 0, 0), -16.0 + 1.5 * b),
                "forearm.L": qaxis((1, 0, 0), -46.0), "forearm.R": qaxis((1, 0, 0), -46.0),
                "prop_guitar": qaxis((1, 0, 0), 1.0 * b),
                "__loc__": (0, 0.0, loc_z)}
    make_local_loop(arm, "Sit", 96, sit, step=4)

    # set Idle as the active action
    arm.animation_data.action = bpy.data.actions["Idle"]
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = 96
    sc.frame_set(1)


# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    reset()
    M = build_materials()
    arm, defs = make_armature()
    print("bones:", len(defs))
    meshes = []
    # --- face first (shape keys need basis Part)
    print("[build] face ...")
    face_part = JH.build_face(M)
    face_obj = finalize(face_part, M, arm)
    JH.add_shape_keys(face_obj, face_part)
    meshes.append(face_obj)
    print("  face verts", len(face_part.v), "tris", face_part.tri_count())
    for name, builder, source in [
        ("Jay_Hair", lambda: JH.build_hair(M), "part"),
        ("Jay_Neck", lambda: JH.build_neck(M), "part"),
        ("Jay_Arms", lambda: JB.build_forearms(M), "part"),
        ("Jay_Hands", lambda: JB.build_hands(M), "part"),
        ("Jay_Shirt", lambda: JO.build_shirt(M), "part"),
        ("Jay_Jeans", lambda: JO.build_jeans(M), "part"),
        ("Jay_Shoes", lambda: JO.build_shoes(M), "part"),
        ("Jay_Guitar", lambda: JG.build_guitar(M), "part"),
        ("Jay_Strap", lambda: JG.build_strap(), "part"),
    ]:
        print("[build]", name, "...")
        t1 = time.time()
        p = builder()
        ob = finalize(p, M, arm)
        meshes.append(ob)
        print(f"  {name}: verts {len(p.v)} tris {p.tri_count()} ({time.time()-t1:.1f}s)")
    print("[build] actions ...")
    build_actions(arm, defs)
    # stats
    total_tris = 0
    for ob in meshes:
        me = ob.data
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        total_tris += tris
        print(f"  MESH {ob.name:12s} verts={len(me.vertices):6d} tris={tris:6d} mats={len(me.materials)} groups={len(ob.vertex_groups)}")
    print("TOTAL TRIS", total_tris)
    # save blend (pack images)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    try:
        bpy.ops.file.pack_all()
    except Exception as ex:
        print("pack_all:", ex)
    blend_path = os.path.join(OUT, "jay.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("saved blend", blend_path)
    # export GLB with all character objects selected
    bpy.ops.object.select_all(action="DESELECT")
    for ob in meshes + [arm]:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm
    glb_path = os.path.join(OUT, "jay.glb")
    kw = dict(filepath=glb_path, export_format="GLB", use_selection=True, export_apply=False,
              export_animations=True, export_animation_mode="ACTIONS", export_morph=True, export_morph_normal=False,
              export_skins=True, export_image_format="JPEG", export_jpeg_quality=86, export_yup=True, export_cameras=False, export_lights=False,
              export_extras=True, export_anim_single_armature=True, export_force_sampling=True, export_frame_range=False,
              export_bake_animation=False, export_optimize_animation_size=True, export_nla_strips=False,
              export_texcoords=True, export_normals=True, export_materials="EXPORT", export_vertex_color="NONE")
    # only pass supported kwargs
    props = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    kw = {k: v for k, v in kw.items() if k in props}
    print("export kwargs:", sorted(kw.keys()))
    try:
        res = bpy.ops.export_scene.gltf(**kw)
        print("export result", res)
    except Exception as ex:
        print("GLB EXPORT FAILED:", ex)
        raise
    info = {"tris": total_tris, "glb_bytes": os.path.getsize(glb_path), "blend_bytes": os.path.getsize(blend_path),
            "bones": len(defs), "actions": [a.name for a in bpy.data.actions], "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(OUT, "jay_manifest.json"), "w") as f:
        json.dump(info, f, indent=2)
    print("DONE", info)


if __name__ == "__main__":
    main()

