"""Arms, hands, forearm skin for Jay."""
from __future__ import annotations
import math
from mathutils import Vector, Matrix, Quaternion
from geolib import (Part, V, TAU, lerp, clamp, smoothstep, gauss, catmull, loft, tube, uv_sphere,
                    torus, disc, frame_from_dir)

# ----------------------------------------------------------------------------
# Shared skeleton landmarks (armature space, Z-up, character faces -Y, left = +X)
# ----------------------------------------------------------------------------
SH = Vector((0.192, 0.0, 1.438))
ELB = Vector((0.336, 0.004, 1.176))
WR = Vector((0.451, -0.038, 0.906))
FINGERS = {
    # name: (lateral offset along thumb-side axis u, length, base radius, splay angle deg)
    "index": (0.0285, 0.076, 0.0092, 5.0),
    "middle": (0.0092, 0.084, 0.0095, 1.0),
    "ring": (-0.0102, 0.077, 0.0088, -3.0),
    "pinky": (-0.0288, 0.063, 0.0078, -8.0),
}
SEG_LEN = (0.44, 0.31, 0.25)  # proportions of each finger length
BONE_SEGMENTS = {
    "index": [0.0195, 0.0846, 0.1585],   # segment start offsets from palm knuckle line ... filled dynamically
}


def arm_frame(sign=1.0):
    """Return wrist, finger dir t, thumb-side dir u, palm normal n for a hand."""
    t = (WR - ELB).normalized()
    if sign < 0:
        t = Vector((-t.x, t.y, t.z))
        wr = Vector((-WR.x, WR.y, WR.z))
        el = Vector((-ELB.x, ELB.y, ELB.z))
        n = Vector((0.92, -0.20, -0.30)).normalized()
    else:
        wr = WR.copy()
        el = ELB.copy()
        n = Vector((-0.92, -0.20, -0.30)).normalized()
    # orthonormalise n against t
    n = (n - t * n.dot(t)).normalized()
    u = n.cross(t).normalized()
    return wr, el, t, u, n


def finger_chain(sign, fname, origin_wrist=None):
    wr, el, t, u, n = arm_frame(sign)
    off, length, rad, splay = FINGERS[fname]
    # knuckle base at palm end (palm length .086)
    base = wr + t * 0.086 + u * off + n * 0.0005
    ang = math.radians(splay)
    d0 = (t * math.cos(ang) + u * math.sin(ang)).normalized()
    # natural relaxed curl toward palm (+n) with slight progressive bend
    bends = [math.radians(12), math.radians(20), math.radians(14)]
    lens = [length * f for f in SEG_LEN]
    chain = []
    p = base.copy()
    d = d0.copy()
    for k in range(3):
        chain.append((p.copy(), d.copy(), lens[k]))
        axis = u
        q = Quaternion(axis, bends[k] * sign * 0)  # placeholder; rotation about u axis bends toward n depending on sign
        # rotate toward +n: axis = d x n
        ax = d.cross(n).normalized()
        ang_b = bends[k]
        d = (Quaternion(ax, ang_b) @ d).normalized()
        p = p + chain[-1][1] * lens[k]
    # recompute properly: segment k uses direction after bending at joint k-1 and then bends after segment
    chain = []
    p = base.copy()
    d = d0.copy()
    for k in range(3):
        chain.append((p.copy(), d.copy(), lens[k]))
        ax = d.cross(n).normalized()
        d = (Quaternion(ax, bends[k]) @ d).normalized()
        p = p + chain[-1][1] * lens[k]
    return chain, rad


def thumb_chain(sign):
    wr, el, t, u, n = arm_frame(sign)
    # base on palm thumb-side near wrist, pointing out along u, forward t, palm side n
    base = wr + t * 0.022 + u * 0.031 + n * 0.006
    d0 = (u * 0.72 + t * 0.62 + n * 0.20).normalized()
    lens = [0.036, 0.030, 0.024]
    bends = [math.radians(10), math.radians(18), math.radians(14)]
    chain = []
    p = base.copy()
    d = d0.copy()
    for k in range(3):
        chain.append((p.copy(), d.copy(), lens[k]))
        # bend towards palm (+n) around axis perpendicular
        ax = d.cross(n).normalized()
        d = (Quaternion(ax, bends[k]) @ d).normalized()
        p = p + chain[-1][1] * lens[k]
    return chain, 0.0105


def bone_table():
    """Arm + finger bones in the same format the armature builder expects."""
    out = []
    for sign, side in ((1.0, "L"), (-1.0, "R")):
        wr, el, t, u, n = arm_frame(sign)
        sh = Vector((sign * SH.x, SH.y, SH.z))
        clav_head = Vector((sign * 0.030, 0.004, 1.452))
        out.append((f"clavicle.{side}", clav_head, sh.copy(), "chest"))
        out.append((f"upper_arm.{side}", sh.copy(), el.copy(), f"clavicle.{side}"))
        out.append((f"forearm.{side}", el.copy(), wr.copy(), f"upper_arm.{side}"))
        kn = wr + t * 0.086
        out.append((f"hand.{side}", wr.copy(), kn.copy(), f"forearm.{side}"))
        for fname in ("index", "middle", "ring", "pinky"):
            chain, rad = finger_chain(sign, fname)
            parent = f"hand.{side}"
            for k, (p, d, ln) in enumerate(chain):
                bn = f"{fname}.{k + 1:02d}.{side}"
                out.append((bn, p.copy(), p + d * ln, parent))
                parent = bn
        tchain, trad = thumb_chain(sign)
        parent = f"hand.{side}"
        for k, (p, d, ln) in enumerate(tchain):
            bn = f"thumb.{k + 1:02d}.{side}"
            out.append((bn, p.copy(), p + d * ln, parent))
            parent = bn
    return out


# ----------------------------------------------------------------------------
def forearm_weights(sign, side):
    wr, el, t, u, n = arm_frame(sign)
    axis = (wr - el)
    ln2 = axis.length_squared

    def wf(p):
        tt = (p - el).dot(axis) / ln2
        f = smoothstep(-0.07, 0.10, tt)
        h = smoothstep(0.90, 1.01, tt)
        return {f"upper_arm.{side}": (1 - f) * 0.95 + 0.03, f"forearm.{side}": f * (1 - h) + 0.03, f"hand.{side}": h * 0.95}
    return wf


def build_forearms(M):
    part = Part("Jay_Arms")
    for sign, side in ((1.0, "L"), (-1.0, "R")):
        wr, el, t, u, n = arm_frame(sign)
        axis = (wr - el)
        L = axis.length
        d = axis.normalized()
        # local cross-section axes: x across forearm (radial/lateral), y front/back
        x_ax = Vector((1, 0, 0)) if False else n.cross(d).normalized() * -1.0
        y_ax = d.cross(x_ax).normalized()
        # make x roughly lateral, y roughly front
        if abs(x_ax.z) > abs(y_ax.z):
            x_ax, y_ax = y_ax, x_ax
        T = [(-0.045, 0.0495, 0.048), (0.02, 0.0505, 0.048), (0.10, 0.0515, 0.0485), (0.18, 0.0500, 0.046), (0.28, 0.0465, 0.042),
             (0.40, 0.0420, 0.038), (0.55, 0.0370, 0.033), (0.70, 0.0320, 0.028), (0.84, 0.0285, 0.024), (0.95, 0.0268, 0.0215), (1.03, 0.0260, 0.0205)]
        rings = []
        for tt, rx, ry in T:
            c = el + d * (tt * L) + y_ax * (-0.002 * math.sin(math.pi * clamp(tt)))
            rings.append(dict(c=c, x=x_ax, y=y_ax, rx=rx, ry=ry))
        loft(part, rings, 32, "Skin", forearm_weights(sign, side), True, True, "arm." + side, uv_scale=(1.2, 2.2))
        # subtle elbow crease ring
        ec = el + d * 0.004
    return part


# ----------------------------------------------------------------------------
def build_hands(M):
    part = Part("Jay_Hands")
    for sign, side in ((1.0, "L"), (-1.0, "R")):
        wr, el, t, u, n = arm_frame(sign)
        hb = f"hand.{side}"

        def wpalm(p):
            s = (p - wr).dot(t)
            f = smoothstep(-0.012, 0.022, s)
            h = smoothstep(0.072, 0.098, s)
            return {f"forearm.{side}": (1 - f) * 0.85, hb: 0.15 + f * 0.85 * (1 - h * 0.55), **{f"{fn}.01.{side}": h * 0.55 * w for fn, w in (("index", .2), ("middle", .3), ("ring", .3), ("pinky", .2))}}

        # palm loft: rings along t, axes u (width) and n (thickness)
        palm_specs = [(-0.016, 0.0280, 0.0210), (0.0, 0.0290, 0.0200), (0.020, 0.0345, 0.0195), (0.045, 0.0405, 0.0185), (0.065, 0.0425, 0.0165),
                      (0.080, 0.0415, 0.0145), (0.092, 0.0390, 0.0115), (0.099, 0.0320, 0.0060)]
        rings = []
        for s, w, th in palm_specs:
            c = wr + t * s + n * (0.001 + 0.003 * math.sin(math.pi * clamp(s / .1)))
            rings.append(dict(c=c, x=u, y=n, rx=w, ry=th))
        loft(part, rings, 32, "Skin", wpalm, True, True, "hand." + side, uv_scale=(0.5, 0.7))

        # thumb mound (thenar) for organic palm
        th_chain, th_rad = thumb_chain(sign)
        tc = wr + t * 0.034 + u * 0.025 + n * 0.010
        Mrot = Matrix((u, t, n)).transposed()  # columns u,t,n
        uv_sphere(part, tc, (0.019, 0.030, 0.014), "Skin", {hb: 1.0}, 18, 12, "hand." + side,
                  rot=Matrix.Rotation(math.atan2(u.x, t.x) * 0, 3, "Z") if False else None)

        def add_finger(fname, chain, rad, is_thumb=False):
            # build as one continuous smooth loft through 3 segments with knuckle bulges
            pts, rads, wts = [], [], []
            for k, (p0, d0, ln) in enumerate(chain):
                bn = f"{fname}.{k + 1:02d}.{side}"
                for q in range(4):
                    f = q / 4
                    pts.append(p0 + d0 * (ln * f))
                    # radii taper, knuckle slightly swollen at joints
                    taper = {0: 1.0, 1: 0.94, 2: 0.88}[k]
                    joint = 1.0 + 0.06 * (1 - f) + (0.05 if q == 0 and k > 0 else 0)
                    rr = rad * taper * joint * (1.0 if not is_thumb else (1.0 - 0.04 * k))
                    rads.append(rr)
                    wts.append(k)
            # tip point
            p0, d0, ln = chain[-1]
            pts.append(p0 + d0 * (ln * 0.96)); rads.append(rad * 0.58); wts.append(2)
            # weights smooth between segments based on index
            def wf(p):
                s = (p - man_origin_local[0]).dot(man_origin_local[1])
                w = {}
                # cumulative lengths
                cum = [0.0]
                for (_, _, ln) in chain:
                    cum.append(cum[-1] + ln)
                for k in range(3):
                    bn = f"{fname}.{k + 1:02d}.{side}"
                    # weight near segment k center
                    a = smoothstep(cum[k] - 0.006, cum[k] + 0.006, s) if k > 0 else 1.0
                    b = 1 - smoothstep(cum[k + 1] - 0.006, cum[k + 1] + 0.006, s) if k < 2 else 1.0
                    w[bn] = max(0.0, a * b)
                if s < 0.004:
                    w[hb] = 1 - smoothstep(-0.004, 0.006, s)
                return w

            # knuckle/manifold: hide origin far from finger
            man_origin_local = (chain[0][0], chain[0][1], 0)
            tube(part, pts, rads, 18, "Skin", wf, hint=n, aspect=0.92, tag="finger." + fname + "." + side,
                 uv_scale=(0.3, 0.9), cap_start=True, cap_end=True, groove=0.0)
            # nail on dorsal (back of hand = -n) of last phalanx
            p_last, d_last, ln_last = chain[-1]
            nc = p_last + d_last * (ln_last * 0.60) - n * (rad * 0.72)
            # nail plate: flattened ellipsoid
            nail_rot = Matrix((u, d_last, n)).transposed()
            uv_sphere(part, nc, (rad * 0.72, ln_last * 0.34, rad * 0.25), "Nail", {f"{fname}.03.{side}": 1.0}, 16, 8,
                      "nail." + fname + "." + side, rot=nail_rot)

        # regular fingers: need wf closure referencing chain; use helper factory
        for fname in ("index", "middle", "ring", "pinky"):
            chain, rad = finger_chain(sign, fname)
            man_origin_local = (chain[0][0], chain[0][1], 0)
            add_finger(fname, chain, rad, False)
        # thumb
        man_origin_local = (th_chain[0][0], th_chain[0][1], 0)
        add_finger("thumb", th_chain, th_rad, True)
        # knuckle bumps on back of hand (-n)
        for fname in ("index", "middle", "ring", "pinky"):
            off = FINGERS[fname][0]
            kc = wr + t * 0.084 + u * off - n * 0.010
            uv_sphere(part, kc, (0.0088, 0.010, 0.0060), "Skin", {hb: 1.0, f"{fname}.01.{side}": 0.35}, 14, 8, "hand." + side)
        # finger tendon ridges on back of hand
        for fname in ("index", "middle", "ring", "pinky"):
            off = FINGERS[fname][0] * 0.82
            pts = [wr + t * 0.018 + u * off * 0.55 - n * 0.017 + n * 0.000,
                   wr + t * 0.050 + u * off * 0.95 - n * 0.017,
                   wr + t * 0.082 + u * off - n * 0.0125]
            tube(part, pts, [0.0028, 0.0032, 0.0040], 8, "Skin", {hb: 1.0}, tag="hand." + side, aspect=0.55)
    return part
