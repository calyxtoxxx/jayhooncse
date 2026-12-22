"""Rest-pose landmarks and 54-bone definition for the Flow-derived Sunghoon mesh.

Coordinates are authored in "Flow metres": Blender import Z-up coordinates with
+1.0 added to Z so the soles sit on Z=0, X still in the raw Flow frame (body
centre about X=+0.075).  normalize_point() recentres the body on X=0.
The Flow mesh is NOT a T-pose: it is the approved Flow film pose, right hand
gripping the upright scepter, left fist folded across the waist.  Every bone
below is fitted to that reconstructed rest pose.
"""
from __future__ import annotations
import math
from mathutils import Vector

X_SHIFT = -0.075   # recentre torso/head on X=0
Z_SHIFT = 1.0      # feet on Z=0


def P(x, y, z):
    return Vector((x + X_SHIFT, y, z + Z_SHIFT))


def bone_table():
    """Return ordered list of dicts(name, head, tail, parent, connect, deform)."""
    B = []

    def add(name, head, tail, parent=None, connect=False, deform=True):
        B.append(dict(name=name, head=P(*head), tail=P(*tail), parent=parent, connect=connect, deform=deform))

    # ---- core -------------------------------------------------------------
    add("root", (0.075, 0.02, 0.0), (0.075, 0.02, 0.15), None, False, False)
    add("pelvis", (0.075, 0.02, 0.945), (0.075, 0.02, 1.075), "root")
    add("spine", (0.075, 0.025, 1.075), (0.075, 0.02, 1.235), "pelvis")
    add("chest", (0.075, 0.02, 1.235), (0.075, 0.015, 1.59), "spine")
    add("neck", (0.085, 0.02, 1.595), (0.085, 0.015, 1.678), "chest")
    add("head", (0.085, 0.015, 1.678), (0.085, 0.02, 1.90), "neck")
    add("prop_crown", (0.10, 0.035, 1.885), (0.10, 0.04, 1.995), "head")

    # ---- arms -------------------------------------------------------------
    add("clavicle.L", (0.095, 0.03, 1.575), (0.225, 0.025, 1.565), "chest")
    add("upper_arm.L", (0.225, 0.025, 1.565), (0.385, 0.045, 1.27), "clavicle.L")
    add("forearm.L", (0.385, 0.045, 1.27), (0.162, -0.125, 1.165), "upper_arm.L")
    add("hand.L", (0.162, -0.125, 1.165), (0.095, -0.165, 1.142), "forearm.L", True)

    add("clavicle.R", (0.065, 0.03, 1.575), (-0.06, 0.03, 1.565), "chest")
    add("upper_arm.R", (-0.06, 0.03, 1.565), (-0.245, 0.085, 1.225), "clavicle.R")
    add("forearm.R", (-0.245, 0.085, 1.225), (-0.205, -0.09, 1.305), "upper_arm.R")
    add("hand.R", (-0.205, -0.09, 1.305), (-0.285, -0.132, 1.315), "forearm.R", True)
    add("prop_scepter", (-0.305, -0.098, 1.31), (-0.335, -0.098, 1.55), "hand.R")

    # ---- fingers (root -> joint -> joint -> tip), three deform segments ---
    fingers = {
        ".L": {
            "thumb": [(0.125, -0.150, 1.185), (0.095, -0.175, 1.198), (0.065, -0.190, 1.195), (0.040, -0.188, 1.186)],
            "index": [(0.102, -0.165, 1.178), (0.080, -0.183, 1.180), (0.058, -0.192, 1.176), (0.036, -0.188, 1.172)],
            "middle": [(0.102, -0.167, 1.151), (0.078, -0.186, 1.153), (0.055, -0.194, 1.150), (0.032, -0.190, 1.146)],
            "ring": [(0.100, -0.168, 1.125), (0.078, -0.185, 1.126), (0.056, -0.192, 1.123), (0.036, -0.188, 1.120)],
            "pinky": [(0.098, -0.166, 1.100), (0.080, -0.180, 1.101), (0.060, -0.185, 1.098), (0.045, -0.182, 1.095)],
        },
        ".R": {
            "thumb": [(-0.240, -0.125, 1.345), (-0.262, -0.155, 1.360), (-0.282, -0.160, 1.378), (-0.295, -0.148, 1.395)],
            "index": [(-0.268, -0.145, 1.362), (-0.300, -0.170, 1.360), (-0.332, -0.165, 1.352), (-0.345, -0.130, 1.340)],
            "middle": [(-0.268, -0.148, 1.335), (-0.302, -0.172, 1.333), (-0.336, -0.165, 1.325), (-0.348, -0.128, 1.312)],
            "ring": [(-0.266, -0.148, 1.308), (-0.300, -0.172, 1.305), (-0.334, -0.165, 1.297), (-0.346, -0.128, 1.285)],
            "pinky": [(-0.264, -0.146, 1.282), (-0.296, -0.168, 1.279), (-0.326, -0.160, 1.271), (-0.338, -0.125, 1.260)],
        },
    }
    for suf in (".L", ".R"):
        for fn in ("thumb", "index", "middle", "ring", "pinky"):
            pts = fingers[suf][fn]
            for k in range(3):
                nm = f"{fn}.{k + 1:02d}{suf}"
                par = ("hand" + suf) if k == 0 else f"{fn}.{k:02d}{suf}"
                add(nm, pts[k], pts[k + 1], par, k > 0)

    # ---- legs -------------------------------------------------------------
    add("thigh.L", (0.175, 0.025, 0.925), (0.215, 0.015, 0.49), "pelvis")
    add("shin.L", (0.215, 0.015, 0.49), (0.250, 0.035, 0.115), "thigh.L", True)
    add("foot.L", (0.250, 0.035, 0.115), (0.310, -0.075, 0.040), "shin.L", True)
    add("toe.L", (0.310, -0.075, 0.040), (0.345, -0.160, 0.032), "foot.L", True)
    add("thigh.R", (-0.045, 0.025, 0.925), (-0.065, 0.015, 0.49), "pelvis")
    add("shin.R", (-0.065, 0.015, 0.49), (-0.055, 0.035, 0.115), "thigh.R", True)
    add("foot.R", (-0.055, 0.035, 0.115), (-0.100, -0.075, 0.040), "shin.R", True)
    add("toe.R", (-0.100, -0.075, 0.040), (-0.135, -0.160, 0.032), "foot.R", True)
    return B


def make_armature(name="Sunghoon_Flow_Rig"):
    import bpy
    data = bpy.data.armatures.new("Sunghoon_Flow_Armature")
    arm = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = data.edit_bones
    table = bone_table()
    for e in table:
        b = eb.new(e["name"])
        b.head = e["head"]
        b.tail = e["tail"]
        b.use_deform = e["deform"]
    for e in table:
        b = eb[e["name"]]
        if e["parent"]:
            b.parent = eb[e["parent"]]
            b.use_connect = bool(e["connect"])
        # deterministic roll
        axis = Vector((0, 1, 0)) if abs((b.tail - b.head).normalized().dot(Vector((0, 1, 0)))) < 0.95 else Vector((1, 0, 0))
        b.align_roll(axis)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.show_in_front = True
    data.display_type = "OCTAHEDRAL"
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def expected_names():
    return [e["name"] for e in bone_table()]


if __name__ == "__main__":
    for e in bone_table():
        print(e["name"], e["parent"], tuple(round(v, 3) for v in e["head"]), tuple(round(v, 3) for v in e["tail"]))
