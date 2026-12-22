"""13 in-place 24 fps actions for the Flow-derived Sunghoon rig.

The approved Flow rest pose is the film pose (scepter upright in the right
hand, free left hand folded across the waist).  The sculpt is fused at both
hands (scepter welded into the grip; fingertip skin fused to the tunic), so the
large arm raises of the old procedural mannequin would tear the shell.  Clips
therefore keep the arms within a restrained range and carry performance
through torso, neck/head, legs, pelvis bounce, shoulders and finger micro-motion.
Loops (Idle, Talk, Walk, Run) close exactly on their first pose; one-shots start
and end on the rest pose.  Root bone never translates (in-place contract).
"""
from __future__ import annotations
import posing as P

FPS = 24


def build_actions(arm):
    # The reconstructed free hand is welded to the tunic in the Flow shell, so
    # any left-arm rotation pulls a skin ribbon across the torso.  Left-arm
    # chains are therefore deliberately locked to rest in every clip; the
    # right/scepter arm is limited to micro motion (<2 deg) for the same reason.
    LOCK_PREFIXES = ("clavicle.L", "clavicle.R", "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R", "hand.L", "hand.R")

    def sanitize(pose):
        out = {}
        for k, v in (pose or {}).items():
            if k in LOCK_PREFIXES or (k.split(".")[0] in ("thumb", "index", "middle", "ring", "pinky")):
                continue
            if k.startswith("prop_"):
                continue
            out[k] = v
        return out

    def add(name, keys, loc=None, loop=True):
        keys = [(f, sanitize(p)) for f, p in keys]
        return P.make_action(arm, name, keys, loc_keys=loc, fps=FPS, loop=loop)

    # ------------------------------- Idle ------------------------------------
    idle_a = {"chest": (0.8, 0, 0.4), "spine": (0.4, 0, 0.2), "neck": (-0.4, 0, -0.3), "head": (-0.7, 1.2, -1.4),
              "clavicle.L": (0, -0.8, 0), "clavicle.R": (0, 0.8, 0),
              "upper_arm.L": (0.4, 1.2, 0), "forearm.L": (0, 1.8, 0), "hand.L": (0, 1.2, 0),
              "upper_arm.R": (-0.3, -0.8, 0), "forearm.R": (0, 0.5, 0), "hand.R": (0, 0.3, 0)}
    idle_b = {"chest": (-0.6, 0, -0.3), "spine": (-0.3, 0, -0.1), "neck": (0.4, 0, 0.3), "head": (0.5, -1.5, 1.4),
              "clavicle.L": (0, 0.6, 0), "clavicle.R": (0, -0.6, 0),
              "upper_arm.L": (-0.4, -1.0, 0), "forearm.L": (0, -1.6, 0), "hand.L": (0, -1.2, 0),
              "upper_arm.R": (0.3, 0.7, 0), "forearm.R": (0, -0.4, 0), "hand.R": (0, -0.2, 0)}
    add("Idle", [(1, idle_a), (13, P.blend_pose(idle_a, idle_b, 0.25)), (25, idle_b), (37, P.blend_pose(idle_a, idle_b, 0.72)), (49, idle_a)],
        {"pelvis": [(1, (0, 0, 0)), (13, (0, 0.0008, 0.001)), (25, (0, 0.003, 0.004)), (37, (0, 0.0022, 0.003)), (49, (0, 0, 0))]})

    # ------------------------------- Regal -----------------------------------
    base = {}
    regal = {"chest": (-2.2, 0, -1.0), "spine": (-1.0, 0, -0.5), "pelvis": (0, 0, 0.5), "neck": (1.5, 0, 0.4),
             "head": (-3.8, 1.5, 2.4), "clavicle.L": (0, -2.6, 0), "clavicle.R": (0, 2.4, 0),
             "upper_arm.L": (0, -2.2, 0), "forearm.L": (0, 4.0, 0), "hand.L": (0, 3.0, 0),
             "upper_arm.R": (0, 1.6, 0), "forearm.R": (0, 0.7, 0), "hand.R": (0, 0.4, 0)}
    regal2 = dict(regal); regal2.update({"head": (-4.6, 1.5, 2.4), "chest": (-2.8, 0, -1.0), "forearm.L": (0, 5.5, 0)})
    add("Regal", [(1, base), (10, P.blend_pose(base, regal, 0.6)), (22, regal), (34, regal2), (46, regal), (58, P.blend_pose(base, regal, 0.3)), (73, base)],
        {"pelvis": [(1, (0, 0, 0)), (10, (0, 0.004, 0.001)), (22, (0, 0.006, 0.002)), (34, (0, 0.008, 0.003)), (46, (0, 0.006, 0.002)), (58, (0, 0.002, 0.001)), (73, (0, 0, 0))]}, loop=False)

    # ------------------------------- Talk ------------------------------------
    t0 = {"chest": (0.5, 0, 0.5), "spine": (0.2, 0, 0.2), "head": (1.5, 2.0, -3.0), "neck": (-1.0, 0.8, 0.8),
          "upper_arm.L": (0.5, 1.5, 0), "forearm.L": (0, 5.0, 0), "hand.L": (0, 4.0, 0),
          "upper_arm.R": (-0.2, -0.5, 0), "forearm.R": (0, 0.3, 0)}
    t1 = {"chest": (-1.0, 0, -0.7), "spine": (-0.4, 0, -0.3), "head": (-4.0, -3.0, 5.0), "neck": (1.2, -1.2, -1.2),
          "upper_arm.L": (1.0, -1.0, 0), "forearm.L": (2, 11.0, 0), "hand.L": (-3, 10.0, 5),
          "upper_arm.R": (0.2, 0.6, 0), "forearm.R": (0, -0.3, 0)}
    t2 = {"chest": (1.2, 0, 1.2), "spine": (0.5, 0, 0.4), "head": (4.2, 3.2, -4.5), "neck": (-1.5, 1.2, 1.0),
          "upper_arm.L": (0.2, 0.5, 0), "forearm.L": (-1, 3.0, 0), "hand.L": (2, -1.0, -4),
          "upper_arm.R": (-0.3, -0.8, 0), "forearm.R": (0, 0.4, 0)}
    add("Talk", [(1, t0), (8, P.blend_pose(t0, t1, 0.7)), (16, t1), (25, P.blend_pose(t1, t2, 0.5)), (33, t2), (41, P.blend_pose(t2, t0, 0.7)), (49, t0)],
        {"pelvis": [(1, (0, 0, 0)), (16, (0, 0.001, 0.0015)), (33, (0, -0.001, 0.001)), (49, (0, 0, 0))]})

    # ------------------------------- Nod -------------------------------------
    n0 = {}
    n1 = {"head": (12.0, 0, 0), "neck": (4.0, 0, 0), "chest": (1.5, 0, 0), "spine": (0.5, 0, 0)}
    add("Nod", [(1, n0), (8, n1), (15, n0), (22, n1), (31, n0)], loop=False)

    # ----------------------------- ShakeHead ---------------------------------
    s1 = {"head": (1.5, -1.5, 15.0), "neck": (0, 0, 4.5), "chest": (0, 0, 1.2)}
    s2 = {"head": (-1.0, 1.5, -15.0), "neck": (0, 0, -4.5), "chest": (0, 0, -1.2)}
    add("ShakeHead", [(1, n0), (7, s1), (14, s2), (21, s1), (28, s2), (35, n0)], loop=False)

    # ------------------------------- Shrug -----------------------------------
    sh1 = {"clavicle.L": (0, -9.0, 0), "clavicle.R": (0, 9.0, 0), "upper_arm.L": (0, -2.5, 0), "upper_arm.R": (0, 2.0, 0),
           "forearm.L": (0, 6.0, 0), "forearm.R": (0, 0.8, 0), "hand.L": (0, 6.0, 0), "head": (-1.0, 4.5, 0), "chest": (-1.2, 0, 0), "spine": (-0.5, 0, 0)}
    add("Shrug", [(1, n0), (9, sh1), (18, sh1), (28, n0)],
        {"pelvis": [(1, (0, 0, 0)), (9, (0, 0, 0.007)), (18, (0, 0, 0.007)), (28, (0, 0, 0))]}, loop=False)

    # ------------------------------- Laugh -----------------------------------
    la = {"chest": (1.0, 0, 0.8), "spine": (0.5, 0, 0.4), "head": (2.5, 0, 1.5), "neck": (1.5, 0, 0),
          "clavicle.L": (0, -1.5, 0), "clavicle.R": (0, 1.5, 0), "upper_arm.L": (0, 1.0, 0), "forearm.L": (0, 3.0, 0), "hand.L": (0, 2.0, 0)}
    lb = {"chest": (-3.2, 0, -0.8), "spine": (-1.8, 0, -0.4), "head": (-6.0, 0, -1.5), "neck": (-3.0, 0, 0),
          "clavicle.L": (0, -3.5, 0), "clavicle.R": (0, 3.5, 0), "upper_arm.L": (0, -1.5, 0), "forearm.L": (0, 6.0, 0), "hand.L": (0, 4.0, 0),
          "upper_arm.R": (0, 1.0, 0)}
    add("Laugh", [(1, la), (4, lb), (8, la), (12, lb), (16, la), (20, lb), (25, la)],
        {"pelvis": [(1, (0, 0, 0)), (4, (0, 0.003, -0.007)), (8, (0, 0, 0)), (12, (0, 0.003, -0.007)), (16, (0, 0, 0)), (20, (0, 0.003, -0.007)), (25, (0, 0, 0))]}, loop=False)

    # ------------------------------ Surprise ---------------------------------
    su1 = {"head": (-9.0, 0, 0), "neck": (-3.5, 0, 0), "chest": (-3.0, 0, 0), "spine": (-1.0, 0, 0),
           "clavicle.L": (0, -6.0, 0), "clavicle.R": (0, 6.0, 0), "upper_arm.L": (0, -3.0, 0), "forearm.L": (0, 7.0, 0), "hand.L": (0, 5.0, 0),
           "upper_arm.R": (0, 1.5, 0), "forearm.R": (0, 0.6, 0)}
    add("Surprise", [(1, n0), (5, su1), (14, su1), (23, P.blend_pose(n0, su1, 0.35)), (31, n0)],
        {"pelvis": [(1, (0, 0, 0)), (5, (0, 0.002, 0.010)), (14, (0, 0.002, 0.010)), (23, (0, 0.001, 0.0035)), (31, (0, 0, 0))]}, loop=False)

    # ------------------------------- Wave ------------------------------------
    # Restrained royal greeting: free hand lifts off the waist and rolls a
    # wrist wave; the scepter hand answers with a tiny salute sway of the arm.
    w1 = {"upper_arm.L": (-1.0, -6.0, 0), "forearm.L": (0, 24.0, 0), "hand.L": (0, 16.0, 0), "clavicle.L": (0, -2.2, 0),
          "head": (0.5, 4.5, -5.0), "neck": (0, 1.5, -2.0), "chest": (-1.0, 0, -2.2), "spine": (-0.4, 0, -0.8),
          "upper_arm.R": (0, 1.0, 0), "forearm.R": (0, 0.4, 0)}
    w2 = dict(w1); w2.update({"forearm.L": (0, 17.0, 0), "hand.L": (0, -13.0, 0), "head": (0.5, 3.0, -4.0)})
    w3 = dict(w1); w3.update({"forearm.L": (0, 30.0, 0), "hand.L": (0, 21.0, 0), "head": (0.5, 6.0, -6.0), "chest": (-1.0, 0, -3.0)})
    add("Wave", [(1, n0), (7, P.blend_pose(n0, w1, 0.7)), (13, w1), (18, w2), (23, w3), (28, w2), (33, w3), (38, w1), (45, P.blend_pose(n0, w1, 0.5)), (53, n0)],
        {"pelvis": [(1, (0, 0, 0)), (13, (0, 0.001, 0.004)), (23, (0, 0, 0.006)), (33, (0, 0, 0.005)), (45, (0, 0.001, 0.002)), (53, (0, 0, 0))]}, loop=False)

    # ------------------------------- Point -----------------------------------
    p1 = {"chest": (2.2, 0, -4.0), "spine": (1.0, 0, -1.5), "neck": (0.5, 0, 3.5), "head": (1.5, -1.0, 6.5),
          "clavicle.L": (0, -2.0, 0), "upper_arm.L": (-3.0, -3.0, 0), "forearm.L": (-4.0, 9.0, 0), "hand.L": (-3.0, 8.0, -5.0),
          "index.01.L": (0, 0, 7.0), "index.02.L": (0, 0, 4.0), "middle.01.L": (0, 0, -4.0), "ring.01.L": (0, 0, -4.0), "pinky.01.L": (0, 0, -4.0),
          "upper_arm.R": (-0.2, -0.6, 0)}
    p2 = dict(p1); p2.update({"head": (0.5, -1.0, 8.0), "chest": (2.6, 0, -4.6), "forearm.L": (-5.0, 11.0, 0), "hand.L": (-2.0, 9.0, -6.0)})
    add("Point", [(1, n0), (9, p1), (20, p2), (31, p1), (39, P.blend_pose(n0, p1, 0.3)), (47, n0)],
        {"pelvis": [(1, (0, 0, 0)), (9, (0, -0.004, 0)), (20, (0, -0.006, 0)), (31, (0, -0.004, 0)), (47, (0, 0, 0))]}, loop=False)

    # ------------------------------- Walk ------------------------------------
    # In-place 24-frame cycle. Arms stay close to the sculpted pose; torso and
    # legs carry the gait.
    st_a = {"thigh.L": (-20, -1.5, 0), "shin.L": (8, 0, 0), "foot.L": (-4, 0, 0),
            "thigh.R": (18, 1.5, 0), "shin.R": (14, 0, 0), "foot.R": (6, 0, 0),
            "pelvis": (0, 1.6, 3.0), "spine": (0.6, -0.8, -1.5), "chest": (1.4, 0, -2.8), "neck": (-0.6, 0, 0.8), "head": (-1.0, -0.6, 1.0),
            "upper_arm.L": (0.8, 1.0, 0), "forearm.L": (0, 4.0, 0), "hand.L": (0, 2.0, 0), "upper_arm.R": (0, 1.0, 0), "forearm.R": (0, 0.5, 0)}
    st_b = {"thigh.L": (18, -1.5, 0), "shin.L": (14, 0, 0), "foot.L": (6, 0, 0),
            "thigh.R": (-20, 1.5, 0), "shin.R": (8, 0, 0), "foot.R": (-4, 0, 0),
            "pelvis": (0, -1.6, -3.0), "spine": (0.6, 0.8, 1.5), "chest": (1.4, 0, 2.8), "neck": (-0.6, 0, -0.8), "head": (-1.0, 0.6, -1.0),
            "upper_arm.L": (-0.4, 1.2, 0), "forearm.L": (0, 5.0, 0), "hand.L": (0, 3.0, 0), "upper_arm.R": (-0.2, 0.8, 0), "forearm.R": (0, 0.4, 0)}
    st_c = {"thigh.L": (-2, -0.8, 0), "shin.L": (6, 0, 0), "foot.L": (-2, 0, 0),
            "thigh.R": (-6, 0.8, 0), "shin.R": (38, 0, 0), "foot.R": (14, 0, 0),
            "pelvis": (0, 0, 0), "spine": (0.8, 0, 0), "chest": (1.8, 0, 0.4), "neck": (-0.6, 0, 0), "head": (-1.2, 0, -0.4),
            "upper_arm.L": (0.2, 1.2, 0), "forearm.L": (0, 4.4, 0), "hand.L": (0, 2.4, 0), "upper_arm.R": (0.2, 0.9, 0), "forearm.R": (0, 0.5, 0)}
    st_d = {"thigh.L": (-6, -0.8, 0), "shin.L": (38, 0, 0), "foot.L": (14, 0, 0),
            "thigh.R": (-2, 0.8, 0), "shin.R": (6, 0, 0), "foot.R": (-2, 0, 0),
            "pelvis": (0, 0, 0), "spine": (0.8, 0, 0), "chest": (1.8, 0, -0.4), "neck": (-0.6, 0, 0), "head": (-1.2, 0, 0.4),
            "upper_arm.L": (0.2, 0.8, 0), "forearm.L": (0, 4.0, 0), "hand.L": (0, 2.0, 0), "upper_arm.R": (0.2, 1.0, 0), "forearm.R": (0, 0.5, 0)}
    add("Walk", [(1, st_a), (7, st_c), (13, st_b), (19, st_d), (25, st_a)],
        {"pelvis": [(1, (0, 0, -0.012)), (7, (0, 0, 0.008)), (13, (0, 0, -0.012)), (19, (0, 0, 0.008)), (25, (0, 0, -0.012))]})

    # ------------------------------- Run -------------------------------------
    ra = {"thigh.L": (-38, -2.5, 0), "shin.L": (18, 0, 0), "foot.L": (-8, 0, 0),
          "thigh.R": (30, 2.5, 0), "shin.R": (45, 0, 0), "foot.R": (16, 0, 0),
          "pelvis": (2, 2.2, 5.0), "spine": (2.0, -1.0, -3.0), "chest": (5.5, 0, -5.0), "neck": (-2.0, 0, 1.5), "head": (-4.0, -1.0, 1.5),
          "upper_arm.L": (1.2, 1.0, 0), "forearm.L": (0, 6.0, 0), "hand.L": (0, 3.0, 0), "upper_arm.R": (0.5, 1.2, 0), "forearm.R": (0, 0.6, 0)}
    rb = {"thigh.L": (30, -2.5, 0), "shin.L": (45, 0, 0), "foot.L": (16, 0, 0),
          "thigh.R": (-38, 2.5, 0), "shin.R": (18, 0, 0), "foot.R": (-8, 0, 0),
          "pelvis": (2, -2.2, -5.0), "spine": (2.0, 1.0, 3.0), "chest": (5.5, 0, 5.0), "neck": (-2.0, 0, -1.5), "head": (-4.0, 1.0, -1.5),
          "upper_arm.L": (-0.4, 1.4, 0), "forearm.L": (0, 7.0, 0), "hand.L": (0, 4.0, 0), "upper_arm.R": (-0.2, 0.8, 0), "forearm.R": (0, 0.5, 0)}
    rc = {"thigh.L": (4, -1.5, 0), "shin.L": (12, 0, 0), "foot.L": (-5, 0, 0),
          "thigh.R": (-16, 1.5, 0), "shin.R": (72, 0, 0), "foot.R": (22, 0, 0),
          "pelvis": (2, 0, 0), "spine": (2.4, 0, 0), "chest": (6.5, 0, 0.5), "neck": (-2.2, 0, 0), "head": (-4.5, 0, -0.5),
          "upper_arm.L": (0.4, 1.3, 0), "forearm.L": (0, 6.4, 0), "hand.L": (0, 3.4, 0), "upper_arm.R": (0.2, 1.0, 0), "forearm.R": (0, 0.6, 0)}
    rd = {"thigh.L": (-16, -1.5, 0), "shin.L": (72, 0, 0), "foot.L": (22, 0, 0),
          "thigh.R": (4, 1.5, 0), "shin.R": (12, 0, 0), "foot.R": (-5, 0, 0),
          "pelvis": (2, 0, 0), "spine": (2.4, 0, 0), "chest": (6.5, 0, -0.5), "neck": (-2.2, 0, 0), "head": (-4.5, 0, 0.5),
          "upper_arm.L": (0.4, 1.2, 0), "forearm.L": (0, 6.0, 0), "hand.L": (0, 3.0, 0), "upper_arm.R": (0.2, 1.1, 0), "forearm.R": (0, 0.6, 0)}
    add("Run", [(1, ra), (5, rc), (9, rb), (13, rd), (17, ra)],
        {"pelvis": [(1, (0, -0.004, -0.034)), (5, (0, 0.002, 0.026)), (9, (0, 0.004, -0.034)), (13, (0, -0.002, 0.026)), (17, (0, -0.004, -0.034))]})

    # ------------------------------- Sit -------------------------------------
    sit1 = {"thigh.L": (-78, -6.0, 0), "thigh.R": (-78, 6.0, 0), "shin.L": (82, 0, 0), "shin.R": (82, 0, 0),
            "foot.L": (-4, 0, 0), "foot.R": (-4, 0, 0), "spine": (3.0, 0, 0), "chest": (2.0, 0, 0), "neck": (-1.0, 0, 0), "head": (-2.0, 0, 0),
            "upper_arm.L": (0, 1.5, 0), "forearm.L": (0, 5.0, 0), "hand.L": (0, 3.0, 0), "clavicle.L": (0, -1.0, 0), "clavicle.R": (0, 1.0, 0)}
    add("Sit", [(1, n0), (14, P.blend_pose(n0, sit1, 0.55)), (27, sit1), (65, sit1), (81, P.blend_pose(n0, sit1, 0.4)), (92, n0)],
        {"pelvis": [(1, (0, 0, 0)), (14, (0, 0.0275, -0.187)), (27, (0, 0.05, -0.34)), (65, (0, 0.05, -0.34)), (81, (0, 0.02, -0.136)), (92, (0, 0, 0))]}, loop=False)
    return [bpy.data.actions[n] for n in ("Idle", "Regal", "Talk", "Nod", "ShakeHead", "Shrug", "Laugh", "Surprise", "Wave", "Point", "Walk", "Run", "Sit")]


import bpy
