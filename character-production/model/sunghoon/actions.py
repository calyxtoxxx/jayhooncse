"""Reusable 24 fps action library for the Sunghoon / Prince Gumball rig.
All rotations are local-bone XYZ eulers in degrees.  Loops close on their first pose.
"""
from __future__ import annotations
import math
import bpy

D = math.pi / 180.0


def r3(x=0.0, y=0.0, z=0.0):
    return (x * D, y * D, z * D)


def reset(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def blend_pose(a, b, t):
    out = {}
    for k in set(a) | set(b):
        va = a.get(k, (0, 0, 0)); vb = b.get(k, (0, 0, 0))
        out[k] = tuple(va[i] * (1 - t) + vb[i] * t for i in range(3))
    return out


def make_action(arm, name, keys, loc_keys=None, fps=24):
    """keys: list of (frame, {bone:(rx,ry,rz) degrees}); loc_keys: {frame:{bone:(x,y,z)}}"""
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    end = max(k[0] for k in keys)
    for f, pose in keys:
        reset(arm)
        for bone, rot in pose.items():
            if bone in arm.pose.bones:
                arm.pose.bones[bone].rotation_euler = rot
        if loc_keys and f in loc_keys:
            for bone, loc in loc_keys[f].items():
                if bone in arm.pose.bones:
                    arm.pose.bones[bone].location = loc
        for pb in arm.pose.bones:
            pb.keyframe_insert(data_path="rotation_euler", frame=f, group=pb.name)
            if pb.name in ("root", "pelvis"):
                pb.keyframe_insert(data_path="location", frame=f, group=pb.name)
    act["fps"] = fps
    act["loop"] = True
    act["frame_end"] = end
    # linear-ish clean interpolation; keep auto-clamped bezier for organic easing
    try:
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'
    except Exception:
        pass
    reset(arm)
    arm.animation_data.action = None
    return act


def build_actions(arm):
    acts = []

    def add(name, keys, loc_keys=None):
        acts.append(make_action(arm, name, keys, loc_keys))

    # ---------------- Idle: poised, slow breath, subtle asymmetric weight --------
    idle_a = {"chest": r3(0.5, 0, 0.3), "spine": r3(0.4, 0, 0.2), "pelvis": r3(0, 0.5, 0.4),
              "neck": r3(-0.5, 0, -0.5), "head": r3(-0.7, -1.5, 1.2),
              "upper_arm.L": r3(1.0, 0, -1.2), "forearm.L": r3(0, 0, 1.0), "hand.L": r3(1.5, 0, 0),
              "upper_arm.R": r3(-0.4, 0, 0.5), "forearm.R": r3(-0.5, 0, 0.6),
              "clavicle.L": r3(0.6, 0, 0), "clavicle.R": r3(0.4, 0, 0)}
    idle_b = {"chest": r3(-0.9, 0, -0.3), "spine": r3(-0.5, 0, -0.2), "pelvis": r3(0, -0.5, -0.3),
              "neck": r3(0.6, 0, 0.5), "head": r3(0.5, 1.8, -1.2),
              "upper_arm.L": r3(0.2, 0, 1.2), "forearm.L": r3(0, 0, -1.0), "hand.L": r3(-1.5, 0, 0),
              "upper_arm.R": r3(0.4, 0, -0.4), "forearm.R": r3(0.5, 0, -0.5),
              "clavicle.L": r3(-0.3, 0, 0), "clavicle.R": r3(-0.2, 0, 0)}
    add("Idle", [(1, idle_a), (13, blend_pose(idle_a, idle_b, 0.25)), (25, idle_b), (37, blend_pose(idle_a, idle_b, 0.72)), (49, idle_a)],
        {1: {"pelvis": (0, 0, 0)}, 13: {"pelvis": (0, 0.004, 0.002)}, 25: {"pelvis": (0, 0, 0)}, 37: {"pelvis": (0, -0.004, 0.002)}, 49: {"pelvis": (0, 0, 0)}})

    # ---------------- Regal: raises the scepter in salute, inclines head --------
    base = {"chest": r3(0, 0, 0), "spine": r3(0, 0, 0), "pelvis": r3(0, 0, 0), "neck": r3(0, 0, 0), "head": r3(0, 0, 0),
            "upper_arm.L": r3(0, 0, 0), "forearm.L": r3(0, 0, 0), "hand.L": r3(0, 0, 0),
            "upper_arm.R": r3(0, 0, 0), "forearm.R": r3(0, 0, 0), "hand.R": r3(0, 0, 0), "prop_scepter": r3(0, 0, 0)}
    lift = {"chest": r3(-2.2, 0, -1.2), "spine": r3(-1.0, 0, -0.6), "pelvis": r3(0, 0, 0.8), "neck": r3(2.0, 0, 0.5), "head": r3(5.0, -2.0, 2.0),
            "upper_arm.L": r3(8.0, 0, 0), "forearm.L": r3(15.0, 0, -5.0), "hand.L": r3(6.0, 0, 0),
            "upper_arm.R": r3(9.0, 0, 0), "forearm.R": r3(12.0, 0, 4.0), "hand.R": r3(2.0, 0, 0), "prop_scepter": r3(0, 0, 0)}
    lift2 = dict(lift); lift2["head"] = r3(9.0, -2.0, 2.0); lift2["chest"] = r3(-2.8, 0, -1.2); lift2["forearm.R"] = r3(14.0, 0, 4.0)
    add("Regal", [(1, base), (10, blend_pose(base, lift, 0.6)), (22, lift), (34, lift2), (46, lift), (58, blend_pose(base, lift, 0.3)), (73, base)],
        {1: {"pelvis": (0, 0, 0)}, 22: {"pelvis": (0, 0.015, 0.0)}, 34: {"pelvis": (0, 0.019, 0.0)}, 46: {"pelvis": (0, 0.015, 0.0)}, 73: {"pelvis": (0, 0, 0)}})

    # ---------------- Talk: conversational head/gaze and left-hand beats ---------
    t0 = {"chest": r3(0.5, 0, 0.4), "head": r3(1.5, 3.0, -2.0), "neck": r3(-1.0, 1.0, 0.5),
          "upper_arm.L": r3(4.0, 0, -2.0), "forearm.L": r3(8.0, 0, -4.0), "hand.L": r3(8.0, 0, -6.0),
          "upper_arm.R": r3(0.5, 0, 0.3), "forearm.R": r3(0.4, 0, 0.3)}
    t1 = {"chest": r3(-1.0, 0, -0.6), "head": r3(-4.0, -6.0, 3.5), "neck": r3(1.0, -2.0, -1.0),
          "upper_arm.L": r3(10.0, 0, 2.0), "forearm.L": r3(20.0, 0, 5.0), "hand.L": r3(14.0, -4.0, 10.0),
          "upper_arm.R": r3(-0.3, 0, 0.3), "forearm.R": r3(0.6, 0, 0.3)}
    t2 = {"chest": r3(1.2, 0, 1.0), "head": r3(4.5, 6.5, -3.0), "neck": r3(-1.5, 2.5, 1.0),
          "upper_arm.L": r3(5.0, 0, -3.0), "forearm.L": r3(11.0, 0, -7.0), "hand.L": r3(3.0, 3.0, -10.0),
          "upper_arm.R": r3(0.7, 0, -0.2), "forearm.R": r3(0.2, 0, 0.4)}
    add("Talk", [(1, t0), (8, blend_pose(t0, t1, 0.7)), (16, t1), (25, blend_pose(t1, t2, 0.5)), (33, t2), (41, blend_pose(t2, t0, 0.7)), (49, t0)])

    # ---------------- Nod ---------------------------------------------------------
    n0 = {"head": r3(0, 0, 0), "neck": r3(0, 0, 0), "chest": r3(0, 0, 0)}
    n1 = {"head": r3(11.0, 0, 0), "neck": r3(4.0, 0, 0), "chest": r3(1.5, 0, 0)}
    add("Nod", [(1, n0), (8, n1), (15, n0), (22, n1), (31, n0)])

    # ---------------- ShakeHead ---------------------------------------------------
    s0 = {"head": r3(0, 0, 0), "neck": r3(0, 0, 0)}
    s1 = {"head": r3(1.5, 13.0, -1.0), "neck": r3(0, 4.0, 0)}
    s2 = {"head": r3(-1.0, -13.0, 1.0), "neck": r3(0, -4.0, 0)}
    add("ShakeHead", [(1, s0), (7, s1), (14, s2), (21, s1), (28, s2), (35, s0)])

    # ---------------- Shrug -------------------------------------------------------
    sh0 = {"clavicle.L": r3(0, 0, 0), "clavicle.R": r3(0, 0, 0), "upper_arm.L": r3(0, 0, 0), "upper_arm.R": r3(0, 0, 0),
           "forearm.L": r3(0, 0, 0), "forearm.R": r3(0, 0, 0), "head": r3(0, 0, 0), "chest": r3(0, 0, 0)}
    sh1 = {"clavicle.L": r3(7.0, 0, -3.0), "clavicle.R": r3(7.0, 0, 3.0), "upper_arm.L": r3(9.0, 0, 2.0), "upper_arm.R": r3(9.0, 0, -2.0),
           "forearm.L": r3(15.0, 0, -8.0), "forearm.R": r3(10.0, 0, 6.0), "head": r3(-2.0, 0, 8.0), "chest": r3(-1.5, 0, 0)}
    add("Shrug", [(1, sh0), (9, sh1), (18, sh1), (28, sh0)])

    # ---------------- Laugh -------------------------------------------------------
    la = {"chest": r3(1.0, 0, 0.8), "spine": r3(0.5, 0, 0.5), "head": r3(3.0, 2.0, 2.0), "neck": r3(2.0, 0, 0),
          "clavicle.L": r3(1.0, 0, 0), "clavicle.R": r3(1.0, 0, 0), "upper_arm.L": r3(2.0, 0, -1.0), "upper_arm.R": r3(2.0, 0, 1.0)}
    lb = {"chest": r3(-2.8, 0, -0.8), "spine": r3(-1.8, 0, -0.5), "head": r3(-7.0, -2.0, -2.0), "neck": r3(-3.0, 0, 0),
          "clavicle.L": r3(3.0, 0, 0), "clavicle.R": r3(3.0, 0, 0), "upper_arm.L": r3(4.0, 0, -2.0), "upper_arm.R": r3(4.0, 0, 2.0)}
    add("Laugh", [(1, la), (4, lb), (8, la), (12, lb), (16, la), (20, lb), (25, la)],
        {1: {"pelvis": (0, 0, 0)}, 4: {"pelvis": (0, 0.004, 0.006)}, 8: {"pelvis": (0, 0, 0)}, 12: {"pelvis": (0, 0.004, 0.006)}, 25: {"pelvis": (0, 0, 0)}})

    # ---------------- Surprise ----------------------------------------------------
    su0 = {"head": r3(0, 0, 0), "neck": r3(0, 0, 0), "chest": r3(0, 0, 0), "clavicle.L": r3(0, 0, 0), "clavicle.R": r3(0, 0, 0),
           "upper_arm.L": r3(0, 0, 0), "upper_arm.R": r3(0, 0, 0), "forearm.L": r3(0, 0, 0), "forearm.R": r3(0, 0, 0)}
    su1 = {"head": r3(-8.0, 0, 0), "neck": r3(-3.5, 0, 0), "chest": r3(-3.0, 0, 0), "clavicle.L": r3(6.0, 0, 0), "clavicle.R": r3(6.0, 0, 0),
           "upper_arm.L": r3(12.0, 0, 0), "upper_arm.R": r3(8.0, 0, 0), "forearm.L": r3(18.0, 0, 0), "forearm.R": r3(4.0, 0, 0)}
    add("Surprise", [(1, su0), (5, su1), (14, su1), (23, blend_pose(su0, su1, 0.35)), (31, su0)])

    # ---------------- Wave (left hand, right keeps the scepter) ------------------
    w0 = {"upper_arm.L": r3(0, 0, 0), "forearm.L": r3(0, 0, 0), "hand.L": r3(0, 0, 0), "head": r3(0, 0, 0), "chest": r3(0, 0, 0)}
    w1 = {"upper_arm.L": r3(88.0, 0, -8.0), "forearm.L": r3(48.0, 0, -12.0), "hand.L": r3(0, 0, 16.0), "head": r3(1.0, -5.0, 4.0), "chest": r3(0, 0, -2.0)}
    w2 = dict(w1); w2["forearm.L"] = r3(48.0, 0, 12.0); w2["hand.L"] = r3(0, 0, -18.0)
    w3 = dict(w1); w3["forearm.L"] = r3(48.0, 0, -24.0); w3["hand.L"] = r3(0, 0, 22.0)
    add("Wave", [(1, w0), (7, blend_pose(w0, w1, 0.75)), (13, w1), (18, w2), (23, w3), (28, w2), (33, w3), (38, w1), (45, blend_pose(w0, w1, 0.5)), (53, w0)])

    # ---------------- Point -------------------------------------------------------
    p0 = {"upper_arm.L": r3(0, 0, 0), "forearm.L": r3(0, 0, 0), "hand.L": r3(0, 0, 0), "head": r3(0, 0, 0), "chest": r3(0, 0, 0)}
    p1 = {"upper_arm.L": r3(58.0, 0, -22.0), "forearm.L": r3(8.0, 0, -10.0), "hand.L": r3(-8.0, 0, -8.0), "head": r3(0, -8.0, 3.0), "chest": r3(0, 0, -2.5)}
    add("Point", [(1, p0), (9, p1), (20, p1), (31, p1), (39, blend_pose(p0, p1, 0.3)), (47, p0)])

    # ---------------- Walk (in-place 24fps loop, 24 frames) ----------------------
    st_a = {"thigh.L": r3(19, 0, 0), "shin.L": r3(-6, 0, 0), "foot.L": r3(-7, 0, 0), "thigh.R": r3(-17, 0, 0), "shin.R": r3(22, 0, 0), "foot.R": r3(8, 0, 0),
            "upper_arm.L": r3(0, 0, 13), "forearm.L": r3(5, 0, 7), "upper_arm.R": r3(2, 0, 5), "forearm.R": r3(1, 0, 1),
            "chest": r3(1.5, 4.0, 0), "spine": r3(0.5, -2.0, 0), "pelvis": r3(0, -4.0, 1.0), "head": r3(-1.0, 0, 0)}
    st_b = {"thigh.L": r3(-17, 0, 0), "shin.L": r3(22, 0, 0), "foot.L": r3(8, 0, 0), "thigh.R": r3(19, 0, 0), "shin.R": r3(-6, 0, 0), "foot.R": r3(-7, 0, 0),
            "upper_arm.L": r3(0, 0, -11), "forearm.L": r3(5, 0, -5), "upper_arm.R": r3(-1, 0, 5), "forearm.R": r3(1, 0, 1),
            "chest": r3(1.5, -4.0, 0), "spine": r3(0.5, 2.0, 0), "pelvis": r3(0, 4.0, -1.0), "head": r3(-1.0, 0, 0)}
    st_c = {"thigh.L": r3(-1, 0, 0), "shin.L": r3(5, 0, 0), "foot.L": r3(-2, 0, 0), "thigh.R": r3(-2, 0, 0), "shin.R": r3(34, 0, 0), "foot.R": r3(15, 0, 0),
            "upper_arm.L": r3(0, 0, 0), "forearm.L": r3(5, 0, 1), "upper_arm.R": r3(0, 0, 5), "forearm.R": r3(1, 0, 1),
            "chest": r3(2.0, 0, 0), "spine": r3(1.0, 0, 0), "pelvis": r3(0, 0, 0.5), "head": r3(-1.5, 0, 0)}
    add("Walk", [(1, st_a), (7, st_c), (13, st_b), (19, dict(st_c, **{"thigh.L": r3(-2, 0, 0), "thigh.R": r3(-1, 0, 0), "shin.L": r3(34, 0, 0), "shin.R": r3(5, 0, 0), "foot.L": r3(15, 0, 0), "foot.R": r3(-2, 0, 0)})), (25, st_a)],
        {1: {"pelvis": (0, 0, -0.018)}, 7: {"pelvis": (0, 0, 0.008)}, 13: {"pelvis": (0, 0, -0.018)}, 19: {"pelvis": (0, 0, 0.008)}, 25: {"pelvis": (0, 0, -0.018)}})

    # ---------------- Run (in-place 24fps loop, 16 frames) -----------------------
    ra = {"thigh.L": r3(40, 0, 0), "shin.L": r3(-18, 0, 0), "foot.L": r3(-10, 0, 0), "thigh.R": r3(-32, 0, 0), "shin.R": r3(66, 0, 0), "foot.R": r3(18, 0, 0),
          "upper_arm.L": r3(6, 0, 30), "forearm.L": r3(20, 0, 26), "upper_arm.R": r3(5, 0, 12), "forearm.R": r3(3, 0, 2),
          "chest": r3(5.0, 8.0, 0), "spine": r3(2.0, -4.0, 0), "pelvis": r3(2, -6.0, 1.5), "head": r3(-3.0, 0, -1.0)}
    rb = {"thigh.L": r3(-32, 0, 0), "shin.L": r3(66, 0, 0), "foot.L": r3(18, 0, 0), "thigh.R": r3(40, 0, 0), "shin.R": r3(-18, 0, 0), "foot.R": r3(-10, 0, 0),
          "upper_arm.L": r3(6, 0, -24), "forearm.L": r3(20, 0, -18), "upper_arm.R": r3(2, 0, 12), "forearm.R": r3(3, 0, 2),
          "chest": r3(5.0, -8.0, 0), "spine": r3(2.0, 4.0, 0), "pelvis": r3(2, 6.0, -1.5), "head": r3(-3.0, 0, 1.0)}
    rc = {"thigh.L": r3(3, 0, 0), "shin.L": r3(8, 0, 0), "foot.L": r3(-5, 0, 0), "thigh.R": r3(-10, 0, 0), "shin.R": r3(78, 0, 0), "foot.R": r3(25, 0, 0),
          "upper_arm.L": r3(6, 0, 2), "forearm.L": r3(20, 0, 4), "upper_arm.R": r3(3, 0, 12), "forearm.R": r3(3, 0, 2),
          "chest": r3(6.0, 0, 0), "spine": r3(2.0, 0, 0), "pelvis": r3(2, 0, 0), "head": r3(-4.0, 0, 0)}
    add("Run", [(1, ra), (5, rc), (9, rb), (13, dict(rc, **{"thigh.L": r3(-10, 0, 0), "shin.L": r3(78, 0, 0), "foot.L": r3(25, 0, 0), "thigh.R": r3(3, 0, 0), "shin.R": r3(8, 0, 0), "foot.R": r3(-5, 0, 0)})), (17, ra)],
        {1: {"pelvis": (0, 0, -0.045)}, 5: {"pelvis": (0, 0, 0.030)}, 9: {"pelvis": (0, 0, -0.045)}, 13: {"pelvis": (0, 0, 0.030)}, 17: {"pelvis": (0, 0, -0.045)}})

    # ---------------- Sit: graceful chair pose ------------------------------------
    sit0 = {"thigh.L": r3(0, 0, 0), "shin.L": r3(0, 0, 0), "foot.L": r3(0, 0, 0), "thigh.R": r3(0, 0, 0), "shin.R": r3(0, 0, 0), "foot.R": r3(0, 0, 0),
            "spine": r3(0, 0, 0), "chest": r3(0, 0, 0), "head": r3(0, 0, 0), "upper_arm.L": r3(0, 0, 0), "forearm.L": r3(0, 0, 0),
            "upper_arm.R": r3(0, 0, 0), "forearm.R": r3(0, 0, 0), "prop_scepter": r3(0, 0, 0)}
    sit1 = {"thigh.L": r3(78, 0, 5), "shin.L": r3(-82, 0, 0), "foot.L": r3(5, 0, 0), "thigh.R": r3(78, 0, -5), "shin.R": r3(-82, 0, 0), "foot.R": r3(5, 0, 0),
            "spine": r3(-3.0, 0, 0), "chest": r3(2.0, 0, 0), "head": r3(-2.0, 0, 0), "upper_arm.L": r3(7.0, 0, -4.0), "forearm.L": r3(20.0, 0, -8.0),
            "upper_arm.R": r3(5.0, 0, 3.0), "forearm.R": r3(5.0, 0, 4.0), "prop_scepter": r3(0, 0, 0)}
    add("Sit", [(1, sit0), (14, blend_pose(sit0, sit1, 0.55)), (27, sit1), (65, sit1), (81, blend_pose(sit0, sit1, 0.4)), (92, sit0)],
        {1: {"pelvis": (0, 0, 0)}, 14: {"pelvis": (0, 0.10, -0.24)}, 27: {"pelvis": (0, 0.17, -0.43)}, 65: {"pelvis": (0, 0.17, -0.43)}, 81: {"pelvis": (0, 0.06, -0.16)}, 92: {"pelvis": (0, 0, 0)}})
    reset(arm)
    return acts
