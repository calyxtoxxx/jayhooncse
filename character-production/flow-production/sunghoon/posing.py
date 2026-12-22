"""Pose / action authoring helpers in armature space for the Flow Sunghoon rig."""
from __future__ import annotations
import math
import bpy
from mathutils import Matrix, Vector, Quaternion, Euler

D = math.pi / 180.0


def arm_rot(rx=0.0, ry=0.0, rz=0.0):
    """Rotation about armature-space X (pitch), Y (roll), Z (yaw), degrees."""
    return (Matrix.Rotation(rz * D, 3, "Z") @ Matrix.Rotation(ry * D, 3, "Y") @ Matrix.Rotation(rx * D, 3, "X"))


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def apply_pose(arm, pose, loc=None):
    """pose: {bone: (rx, ry, rz) degrees in armature axes}.
    loc: {bone: (dx, dy, dz) armature-space translation, metres}."""
    reset_pose(arm)
    for name, rot in (pose or {}).items():
        pb = arm.pose.bones.get(name)
        if pb is None:
            raise KeyError(f"unknown bone {name}")
        R0 = pb.bone.matrix_local.to_3x3()
        Rl = R0.inverted() @ arm_rot(*rot) @ R0
        pb.rotation_quaternion = Rl.to_quaternion()
    for name, d in (loc or {}).items():
        pb = arm.pose.bones.get(name)
        if pb is None:
            raise KeyError(f"unknown bone {name}")
        R0 = pb.bone.matrix_local.to_3x3()
        pb.location = R0.inverted() @ Vector(d)


def blend_pose(a, b, t):
    a = a or {}; b = b or {}
    out = {}
    for k in set(a) | set(b):
        va = a.get(k, (0, 0, 0)); vb = b.get(k, (0, 0, 0))
        out[k] = tuple(va[i] * (1 - t) + vb[i] * t for i in range(3))
    return out


def blend_loc(a, b, t):
    a = a or {}; b = b or {}
    out = {}
    for k in set(a) | set(b):
        va = a.get(k, (0, 0, 0)); vb = b.get(k, (0, 0, 0))
        out[k] = tuple(va[i] * (1 - t) + vb[i] * t for i in range(3))
    return out


def scaled_pose(p, s):
    return {k: tuple(v * s for v in rot) for k, rot in (p or {}).items()}


def make_action(arm, name, keys, loc_keys=None, fps=24, loop=True, interpolation="BEZIER"):
    """keys: [(frame, pose_dict)], loc_keys: {bone: [(frame, (dx,dy,dz))]} or {frame:{bone:d}}.

    All 54 pose bones get rotation keys every keyframe so actions are
    self-contained when exported/sampled by glTF. Root and pelvis get location keys.
    """
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and len(act.slots):
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    frames = [k[0] for k in keys]
    # normalise loc_keys to {frame: {bone: vec}}
    lk = {}
    if loc_keys:
        if isinstance(next(iter(loc_keys)), (int, float)):
            lk = {int(f): v for f, v in loc_keys.items()}
        else:
            for bone, arr in loc_keys.items():
                for f, v in arr:
                    lk.setdefault(int(f), {})[bone] = v
    prev_q = {}
    for f, pose in keys:
        apply_pose(arm, pose, lk.get(int(f), {}))
        for pb in arm.pose.bones:
            q = pb.rotation_quaternion.copy()
            if pb.name in prev_q and prev_q[pb.name].dot(q) < 0:
                q.negate(); pb.rotation_quaternion = q
            prev_q[pb.name] = q.copy()
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f, group=pb.name)
            pb.keyframe_insert(data_path="location", frame=f, group=pb.name)
            pb.keyframe_insert(data_path="scale", frame=f, group=pb.name)
    # interpolation
    try:
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = interpolation
                if interpolation == "BEZIER":
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()
    except Exception as e:
        print("[posing] fcurve interpolation note:", e)
    act["fps"] = fps
    act["loop"] = bool(loop)
    act["frame_end"] = float(max(frames))
    reset_pose(arm)
    arm.animation_data.action = None
    return act
