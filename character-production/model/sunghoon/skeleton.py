"""Rig definition, rest pose coordinates and shared pose helpers."""
from __future__ import annotations
import math
import bpy
from mathutils import Vector

# Key landmarks (facing -Y)
SH_R = Vector((-0.190, 0.000, 1.435))
EL_R = Vector((-0.338, 0.000, 1.215))
WR_R = Vector((-0.413, -0.123, 1.340))
SH_L = Vector((0.190, 0.000, 1.435))
EL_L = Vector((0.335, 0.005, 1.190))
WR_L = Vector((0.455, -0.005, 0.975))
STAFF_X, STAFF_Y = -0.462, -0.187
GRIP_Z = 1.305


def norm(v):
    return Vector(v).normalized()


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def left_hand_basis():
    d = norm((0.265, -0.12, -0.957))
    nh = Vector((-0.70, 0.70, 0.10))
    n = norm(nh - d * d.dot(nh))
    u = n.cross(d).normalized()   # width axis
    return d, u, n


def left_finger_paths():
    """Open, graceful hand: four softly curled articulated fingers + thumb.
    Returns {name: [p0,p1,p2,p3]} with three phalanges."""
    d, u, n = left_hand_basis()
    wrist = WR_L
    out = {}
    specs = [("index", -0.028, 0.077, 0.060, 0.049),
             ("middle", -0.009, 0.080, 0.066, 0.053),
             ("ring", 0.010, 0.077, 0.061, 0.049),
             ("pinky", 0.027, 0.069, 0.049, 0.039)]
    for name, uo, l1, l2, l3 in specs:
        root = wrist + d * (0.070 + (0.002 if name in ("middle", "ring") else 0.0)) + u * uo
        # palm plane slightly cups inward; fingers curl gently toward +n
        fix = (0.0, 0.12, 0.30)
        bend = [Vector((0.0, 0, 0)), norm(d * 0.98 + n * 0.10), norm(d * 0.93 + n * 0.34), norm(d * 0.83 + n * 0.55)]
        pts = [root, root + bend[1] * l1, root + bend[1] * l1 + bend[2] * l2, root + bend[1] * l1 + bend[2] * l2 + bend[3] * l3]
        # spread fingers slightly across the palm
        spread = (uo / 0.028) * 0.010
        for i in range(1, 4):
            pts[i] = pts[i] + u * spread * i * 0.6
        out[name] = pts
    # thumb: sits on the body-facing/inner edge, angled forward and out
    root = wrist + d * 0.036 - u * 0.029 + n * 0.004
    tdir = norm(d * 0.40 - u * 0.68 + n * 0.55)
    t2 = norm(d * 0.58 - u * 0.50 + n * 0.64)
    t3 = norm(d * 0.72 - u * 0.32 + n * 0.62)
    out["thumb"] = [root, root + tdir * 0.037, root + tdir * 0.037 + t2 * 0.031, root + tdir * 0.037 + t2 * 0.031 + t3 * 0.027]
    return out


def right_finger_paths():
    """Fingers curled around the vertical scepter shaft."""
    sx, sy = STAFF_X, STAFF_Y
    out = {}
    zs = {"index": 1.329, "middle": 1.315, "ring": 1.301, "pinky": 1.287}
    rads = {"index": 0.0072, "middle": 0.0075, "ring": 0.0070, "pinky": 0.0061}
    for name, z in zs.items():
        sc = 0.045 - (z - 1.287) * 0.20
        p0 = Vector((sx + 0.023, sy + 0.031 - (1.329 - z) * 0.15, z + 0.0005))
        # wrap from palm (outside) around the front (-Y) and to the other side
        p1 = Vector((sx + 0.011, sy - 0.004, z - 0.0015))
        p2 = Vector((sx - 0.008, sy - 0.020, z - 0.003))
        p3 = Vector((sx - 0.026, sy - 0.015, z - 0.004))
        out[name] = [p0, p2, p3, Vector((sx - 0.021, sy - 0.001, z - 0.004))] if False else [p0, p1, p2, p3]
    # thumb wraps over the top/front, pressing against the index root
    out["thumb"] = [Vector((sx + 0.034, sy + 0.029, 1.329)),
                    Vector((sx + 0.025, sy + 0.006, 1.345)),
                    Vector((sx + 0.006, sy - 0.006, 1.349)),
                    Vector((sx - 0.013, sy + 0.000, 1.343))]
    return out


def bone_list():
    B = []
    def add(name, head, tail, parent=None, deform=True):
        B.append((name, Vector(head), Vector(tail), parent, deform))
    add("root", (0, 0, 0), (0, 0, 0.14), None, False)
    add("pelvis", (0, 0, 0.955), (0, 0, 1.08), "root")
    add("spine", (0, 0, 1.08), (0, 0, 1.235), "pelvis")
    add("chest", (0, 0, 1.235), (0, 0, 1.445), "spine")
    add("neck", (0, 0, 1.445), (0, 0, 1.565), "chest")
    add("head", (0, 0, 1.565), (0, 0, 1.81), "neck")
    add("prop_crown", (0, 0, 1.82), (0, 0, 1.97), "head")
    for s, suf in ((1, ".L"), (-1, ".R")):
        sh = SH_L if s > 0 else SH_R
        el = EL_L if s > 0 else EL_R
        wr = WR_L if s > 0 else WR_R
        add("clavicle" + suf, (s * 0.028, 0.0, 1.415), sh, "chest")
        add("upper_arm" + suf, sh, el, "clavicle" + suf)
        add("forearm" + suf, el, wr, "upper_arm" + suf)
        if s > 0:
            d, u, n = left_hand_basis()
            add("hand.L", wr, wr + d * 0.075, "forearm.L")
            fingers = left_finger_paths()
        else:
            add("hand.R", wr, Vector((STAFF_X + 0.020, STAFF_Y + 0.030, 1.303)), "forearm.R")
            fingers = right_finger_paths()
        for fn in ("thumb", "index", "middle", "ring", "pinky"):
            pts = fingers[fn]
            for k in range(3):
                nm = f"{fn}.{k + 1:02d}{suf}"
                par = "hand" + suf if k == 0 else f"{fn}.{k:02d}{suf}"
                add(nm, pts[k], pts[k + 1], par)
    # lower body
    for s, suf in ((1, ".L"), (-1, ".R")):
        hip = (s * 0.092, 0.002, 0.955)
        knee = (s * 0.099, 0.000, 0.535)
        ankle = (s * 0.104, 0.006, 0.115)
        add("thigh" + suf, hip, knee, "pelvis")
        add("shin" + suf, knee, ankle, "thigh" + suf)
        add("foot" + suf, ankle, (s * 0.104, -0.135, 0.038), "shin" + suf)
        add("toe" + suf, (s * 0.104, -0.135, 0.038), (s * 0.104, -0.215, 0.032), "foot" + suf)
    add("prop_scepter", (STAFF_X, STAFF_Y, GRIP_Z), (STAFF_X, STAFF_Y, GRIP_Z + 0.24), "hand.R")
    return B


def create_armature():
    data = bpy.data.armatures.new("Sunghoon_PrinceGumball_Rig")
    arm = bpy.data.objects.new("Sunghoon_Rig", data)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    eb = data.edit_bones
    for name, head, tail, parent, deform in bone_list():
        b = eb.new(name)
        b.head = head
        b.tail = tail
        b.use_deform = True
        if parent:
            b.parent = eb[parent]
            b.use_connect = False
        # sensible rolls
        try:
            b.align_roll(Vector((0, 0, 1)))
        except Exception:
            pass
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.select_set(False)
    arm.show_in_front = True
    data.display_type = 'OCTAHEDRAL'
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
    return arm


# ---------------------------------------------------------------------------
# smooth analytic weights
# ---------------------------------------------------------------------------
def w_torso(p, i=None):
    z = p.z
    if z >= 1.32:
        return {"chest": 1.0}
    if z >= 1.22:
        t = (z - 1.22) / 0.10
        return {"spine": 1 - t, "chest": t}
    if z >= 1.10:
        t = (z - 1.10) / 0.12
        return {"pelvis": (1 - t) * 0.65, "spine": 0.35 + t * 0.65}
    if z >= 1.00:
        t = (z - 1.00) / 0.10
        return {"pelvis": 1 - 0.35 * t, "spine": 0.35 * t}
    return {"pelvis": 1.0}


def w_neck(p, i=None):
    z = p.z
    if z < 1.47:
        t = max(0.0, (z - 1.42) / 0.05)
        return {"chest": 1 - t, "neck": t}
    if z < 1.56:
        t = (z - 1.47) / 0.09
        return {"neck": 1 - 0.35 * t, "head": 0.35 * t}
    t = min(1.0, (z - 1.56) / 0.035)
    return {"neck": 1 - t, "head": t}


def w_leg(suf):
    def fn(p, i=None):
        z = p.z
        if z > 0.90:
            t = min(1.0, (z - 0.90) / 0.08)
            return {"thigh" + suf: 1 - 0.25 * t, "pelvis": 0.25 * t}
        if z > 0.59:
            return {"thigh" + suf: 1.0}
        if z > 0.47:
            t = (z - 0.47) / 0.12
            return {"thigh" + suf: t, "shin" + suf: 1 - t}
        if z > 0.17:
            return {"shin" + suf: 1.0}
        if z > 0.10:
            t = (z - 0.10) / 0.07
            return {"shin" + suf: t, "foot" + suf: 1 - t}
        return {"foot" + suf: 1.0}
    return fn


def w_arm_path(path_bones, cuts):
    """Smooth weights along a 3D limb path. cuts = [(t0,t1,boneA,boneB), ...]
    Not used directly; arms use nearest-point projection helpers below."""
    def fn(p, i=None):
        pass
    return fn


def seg_closest(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
    return t, (a + ab * t - p).length


def w_arm(suf, side, wrist=True):
    """Soft weights for sleeves/hands on an arm. side +1 L, -1 R."""
    sh, el, wr = (SH_L, EL_L, WR_L) if side > 0 else (SH_R, EL_R, WR_R)
    def fn(p, i=None):
        # projections onto upper and fore segments
        tu, du = seg_closest(p, sh, el)
        tf, df = seg_closest(p, el, wr)
        # blend across elbow based on longitudinal position
        if du < 0.12 and p.z > el.z - 0.01 and side > 0:
            # upper arm region
            if tu < 0.12:
                t = smooth(tu / 0.12)
                return {"clavicle" + suf: 0.32 * (1 - t), "upper_arm" + suf: 0.68 + 0.32 * t}
            if tu > 0.86:
                t = smooth((tu - 0.86) / 0.14)
                return {"upper_arm" + suf: 1 - 0.5 * t, "forearm" + suf: 0.5 * t}
            return {"upper_arm" + suf: 1.0}
        if side < 0:
            # right arm: distance to elbow picks the segment
            v = (p - sh).dot((el - sh).normalized())
            L1 = (el - sh).length
            if v < L1 * 0.86:
                if v < 0.085:
                    t = smooth(max(0.0, v) / 0.085)
                    return {"clavicle" + suf: 0.30 * (1 - t), "upper_arm" + suf: 0.70 + 0.30 * t}
                return {"upper_arm" + suf: 1.0}
            if v < L1 * 1.02:
                t = smooth((v - L1 * 0.86) / (L1 * 0.16))
                return {"upper_arm" + suf: 1 - 0.5 * t, "forearm" + suf: 0.5 * t}
            return {"forearm" + suf: 1.0}
        # left forearm region
        if tf < 0.12:
            t = smooth(tf / 0.12)
            return {"upper_arm" + suf: 0.5 * (1 - t), "forearm" + suf: 0.5 + 0.5 * t}
        if tf > 0.90:
            t = smooth((tf - 0.90) / 0.10)
            return {"forearm" + suf: 1 - 0.45 * t, "hand" + suf: 0.45 * t}
        return {"forearm" + suf: 1.0}
    return fn


def w_finger(suf, fn, pts):
    def w(p, i=None):
        # nearest of three phalanges with soft neighbour blend
        ds = []
        for k in range(3):
            t, d = seg_closest(p, pts[k], pts[k + 1])
            ds.append((d, k, t))
        ds.sort()
        names = [f"{fn}.{k + 1:02d}{suf}" for k in range(3)]
        best = ds[0]
        wd = {names[best[1]]: 1.0}
        if len(ds) > 1 and ds[1][0] - best[0] < 0.008:
            k2 = ds[1][1]
            mix = 0.5 * (1 - (ds[1][0] - best[0]) / 0.008)
            wd = {names[best[1]]: 1 - mix, names[k2]: mix}
        return wd
    return w
