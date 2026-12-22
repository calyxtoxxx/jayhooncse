"""Plaid shirt, faded denim jeans, belt and chunky sneakers."""
from __future__ import annotations
import math
from mathutils import Vector, Matrix, Quaternion
from geolib import (Part, V, TAU, lerp, clamp, smoothstep, gauss, catmull, loft, tube, uv_sphere,
                    torus, disc, extrude_poly, frame_from_dir, box)
from jay_body import SH, ELB, WR, arm_frame

# ----------------------------------------------------------------------------
# Torso profile of shirt  (z, rx, ry, cy)
# ----------------------------------------------------------------------------
TORSO = [
    (1.092, 0.1530, 0.1020, 0.0040),
    (1.104, 0.1610, 0.1080, 0.0040),
    (1.120, 0.1720, 0.1160, 0.0040),
    (1.140, 0.1725, 0.1165, 0.0040),
    (1.165, 0.1660, 0.1115, 0.0030),
    (1.195, 0.1630, 0.1085, 0.0020),
    (1.240, 0.1710, 0.1120, 0.0010),
    (1.280, 0.1810, 0.1175, 0.0010),
    (1.320, 0.1930, 0.1230, 0.0010),
    (1.360, 0.2030, 0.1260, 0.0010),
    (1.395, 0.2085, 0.1245, 0.0010),
    (1.425, 0.2090, 0.1170, 0.0015),
    (1.448, 0.2020, 0.1065, 0.0020),
    (1.468, 0.1830, 0.0940, 0.0025),
    (1.486, 0.1480, 0.0820, 0.0030),
    (1.500, 0.1040, 0.0700, 0.0035),
    (1.510, 0.0780, 0.0630, 0.0040),
]
TORSO_WRAP = 2.0  # texture tiles around body (each holds ~5 tartan repeats)


def tors(vals, z):
    z = clamp(z, TORSO[0][0], TORSO[-1][0])
    for i in range(len(TORSO) - 1):
        if z <= TORSO[i + 1][0]:
            t = (z - TORSO[i][0]) / (TORSO[i + 1][0] - TORSO[i][0])
            t = t * t * (3 - 2 * t)
            a, b = TORSO[i], TORSO[i + 1]
            return tuple(lerp(a[k], b[k], t) for k in range(1, 4))
    return TORSO[-1][1:]


def torso_front(x, z, off=0.0):
    rx, ry, cy = tors(TORSO, z)
    t = clamp(abs(x) / rx, 0, 0.999)
    c = math.sqrt(max(0.0, 1 - t ** (2 / 0.84)))
    return cy - ry * c - off


def torso_back(x, z, off=0.0):
    rx, ry, cy = tors(TORSO, z)
    t = clamp(abs(x) / rx, 0, 0.999)
    c = math.sqrt(max(0.0, 1 - t ** (2 / 0.84)))
    return cy + ry * c + off


def wtor(p):
    z = p.z
    a = smoothstep(1.075, 1.16, z)
    b = smoothstep(1.16, 1.29, z)
    w = {"pelvis": (1 - a), "spine": a * (1 - b), "chest": b}
    # shoulders follow clavicle a little
    c = smoothstep(0.13, 0.20, abs(p.x)) * smoothstep(1.39, 1.47, z) * 0.35
    if c > 0.01:
        w["chest"] = w.get("chest", 0) * (1 - c)
        w[f"clavicle.{'L' if p.x > 0 else 'R'}"] = c
    return w


def build_shirt(M):
    part = Part("Jay_Shirt")
    sides = 72
    zs = sorted(set([round(t[0], 4) for t in TORSO] + [1.10 + i * 0.011 for i in range(38)] + [1.475 + i * 0.0035 for i in range(10)]))
    verts = []
    for z in zs:
        rx, ry, cy = tors(TORSO, z)
        for j in range(sides):
            a = TAU * j / sides
            dx = math.copysign(abs(math.cos(a)) ** 0.86, math.cos(a))
            dy = math.copysign(abs(math.sin(a)) ** 0.92, math.sin(a))
            # cloth wrinkles: strongest near bloused waist, under chest and armpits
            wr = (0.0050 * math.sin(9 * a + 2.0 * math.sin(z * 55)) + 0.0030 * math.sin(15 * a - z * 38) + 0.0020 * math.sin(23 * a + z * 90))
            amp = 0.55 + 1.15 * gauss(z, 1.135, 0.040) + 0.55 * gauss(z, 1.205, 0.045) + 0.45 * gauss(z, 1.33, 0.05)
            # diagonal drape folds front: side-dependent asymmetry
            wr += 0.0040 * math.sin(24 * (z - 1.12) + 5.5 * a) * gauss(z, 1.23, 0.10) * max(0, -math.sin(a)) ** 1.5
            # keep collar area smooth
            amp *= 1 - 0.85 * smoothstep(1.455, 1.50, z)
            k = 1.0 + wr * amp
            verts.append(Vector((rx * dx * k, cy + ry * dy * k, z)))
    faces, uvs = [], []
    nz = len(zs)
    for i in range(nz - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))
            ua, ub = j / sides * TORSO_WRAP, (j + 1) / sides * TORSO_WRAP
            va, vb = (zs[i] - 1.09) * 3.0, (zs[i + 1] - 1.09) * 3.0
            uvs.append([(ua, va), (ub, va), (ub, vb), (ua, vb)])
    # bottom cap & top cap (top hidden by collar/neck)
    verts.append(Vector((0, 0.004, zs[0])))
    c0 = len(verts) - 1
    for j in range(sides):
        faces.append((c0, (j + 1) % sides, j))
        uvs.append([(1.0, 0.0), (1.0, 0.0), (1.0, 0.0)])
    verts.append(Vector((0, 0.004, zs[-1])))
    c1 = len(verts) - 1
    base = (nz - 1) * sides
    for j in range(sides):
        faces.append((c1, base + j, base + (j + 1) % sides))
        uvs.append([(0.5, 3.0), (0.5, 3.0), (0.5, 3.0)])
    part.add(verts, faces, "Plaid", wtor, uvs, "shirt")

    # ---------------- exposed chest V (skin) framed by collar
    vv, vf, vuv = [], [], []
    n = 16
    for i in range(n):
        t = i / (n - 1)
        z = lerp(1.408, 1.500, t)
        hw = 0.040 * smoothstep(0.0, 0.55, t) + 0.004
        for k in range(7):
            f = -1 + 2 * k / 6
            x = hw * f
            y = torso_front(x, z, 0.0028)
            vv.append(Vector((x, y, z)))
    for i in range(n - 1):
        for k in range(6):
            a = i * 7 + k
            vf.append((a, a + 1, a + 8, a + 7))
            vuv.append([(0, 0)] * 4)
    part.add(vv, vf, "Skin", {"chest": 0.8, "neck": 0.2}, vuv, "chestV")

    # ---------------- collar stand (band hugging back/side of neck)
    arc = []
    for k in range(31):
        a = math.radians(-58 - 244 * k / 30)  # from front-left around back to front-right
        c = Vector((0.070 * math.cos(a), 0.006 + 0.062 * math.sin(a), 1.512 + 0.004 * math.sin(a)))
        arc.append(c)
    # front is -Y: angle -90 = front. Sweep from left front (-58-244=-302 => 58deg left-front? careful)
    # Build from angle +58deg (front-right ...), through back (90..270), to 302 (front-left)
    arc = []
    for k in range(37):
        deg = lerp(46, 314, k / 36)
        a = math.radians(deg)
        arc.append(Vector((0.0705 * math.cos(a), 0.007 + 0.0635 * math.sin(a), 1.512 + 0.003 * (1 - math.sin(a)) * 0.5)))
    tube(part, arc, [0.0125 + 0.003 * (1 - math.sin(math.radians(lerp(46, 314, k / 36)))) for k in range(37)], 14, "Plaid", {"chest": 0.75, "neck": 0.25}, hint=Vector((0, 0, 1)), aspect=1.15, tag="collar")
    # ---------------- collar leaves (left & right) tapered smooth ribbons
    for s in (1, -1):
        ctrl = [Vector((s * 0.060, -0.010, 1.518)), Vector((s * 0.068, -0.048, 1.516)), Vector((s * 0.058, -0.086, 1.502)),
                Vector((s * 0.041, -0.114, 1.484)), Vector((s * 0.024, -0.133, 1.464)), Vector((s * 0.011, -0.143, 1.445))]
        pts = catmull(ctrl, 26)
        rr = []
        for i in range(26):
            t = i / 25
            rr.append(0.018 + 0.022 * math.sin(math.pi * min(1, t * 1.12)) ** 0.7 * (1 - 0.15 * t) + 0.002 * t)
        tube(part, pts, rr, 16, "Plaid", {"chest": 0.65, "neck": 0.35}, hint=Vector((s * 0.35, -1.0, 0.35)), aspect=0.16, tag="collar",
             uv_scale=(0.5, 0.5), cap_start=True, cap_end=True)
        # collar edge piping
        edge = [p + Vector((0, -0.0035, 0.004)) for p in pts]
        tube(part, edge, [0.0016] * 26, 6, "PlaidSeam", {"chest": 0.65, "neck": 0.35}, tag="collar")
    # collar tips tiny dark buttons (button-down)
    for s in (1, -1):
        p = Vector((s * 0.026, -0.1335, 1.466))
        disc(part, p, (s * 0.25, -1, 0.2), 0.0038, 0.0038, "Button", {"chest": 1.0}, 14, "collar", dome=0.0018)

    # ---------------- front placket, seam lines & buttons
    pl_pts = []
    for i in range(36):
        z = lerp(1.095, 1.485, i / 35)
        x = 0.0
        y = torso_front(x, z, 0.0035) - 0.0008 * math.sin(z * 80)
        pl_pts.append(Vector((x, y, z)))
    tube(part, pl_pts, [0.0165 + 0.0015 * gauss(p.z, 1.13, .04) for p in pl_pts], 12, "Plaid", wtor,
         hint=Vector((0, -1, 0)), aspect=0.10, tag="placket", uv_scale=(0.45, 1.1), cap_start=True, cap_end=True)
    for s in (1, -1):
        sp = [Vector((s * 0.0135, torso_front(s * 0.0135, p.z, 0.0050), p.z)) for p in pl_pts]
        tube(part, sp, 0.00075, 6, "PlaidSeam", wtor, tag="placket")
    bz = [1.458, 1.375, 1.290, 1.205, 1.125]
    for z in bz:
        y = torso_front(0, z, 0.0048)
        Wb = {"chest": 1.0} if z > 1.30 else {"spine": 1.0} if z > 1.15 else wtor(Vector((0, y, z)))
        c = Vector((0, y, z))
        # thick rim + button face
        disc(part, c, (0, -1, 0), 0.0088, 0.0088, "Button", Wb, 24, "button", dome=0.0020, rings=3)
        torus(part, c + Vector((0, -0.0012, 0)), 0.0078, 0.0014, "Button", Wb, normal=(0, -1, 0), major=24, minor=8, tag="button")
        for hx in (-0.0027, 0.0027):
            for hz in (-0.0027, 0.0027):
                disc(part, c + Vector((hx, -0.0023, hz)), (0, -1, 0), 0.00125, 0.00125, "ButtonHole", Wb, 10, "button")
        # thread X
        for (a, b) in (((-0.0027, -0.0027), (0.0027, 0.0027)), ((-0.0027, 0.0027), (0.0027, -0.0027))):
            tube(part, [c + Vector((a[0], -0.0026, a[1])), c + Vector((b[0], -0.0026, b[1]))], 0.00055, 6, "ButtonHole", Wb, tag="button")

    # ---------------- chest pocket (wearer's left) with flap & stitching
    px0, px1, pz0, pz1 = 0.070, 0.152, 1.225, 1.326
    nx, nz = 8, 12
    pv, pf, puv = [], [], []
    for j in range(nz + 1):
        z = lerp(pz0, pz1, j / nz)
        for i in range(nx + 1):
            x = lerp(px0, px1, i / nx)
            # pocket bottom corners rounded: lift bottom corners
            zz = z + (0.010 * (abs((i / nx) * 2 - 1) ** 2) * (1 - j / nz) ** 3)
            pv.append(Vector((x, torso_front(x, zz, 0.0042), zz)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            pf.append((a, a + 1, a + nx + 2, a + nx + 1))
            puv.append([(i / nx * 0.18 + .3, j / nz * 0.20 + .12), ((i + 1) / nx * 0.18 + .3, j / nz * 0.20 + .12), ((i + 1) / nx * 0.18 + .3, (j + 1) / nz * 0.20 + .12), (i / nx * 0.18 + .3, (j + 1) / nz * 0.20 + .12)])
    part.add(pv, pf, "Plaid", {"chest": 1.0}, puv, "pocket")
    # pocket outline stitching
    outline = []
    for i in range(nx + 1):
        x = lerp(px0, px1, i / nx)
        zz = pz0 + 0.010 * (abs(i / nx * 2 - 1) ** 2)
        outline.append(Vector((x, torso_front(x, zz, 0.0052), zz)))
    for i in range(nx + 1):
        x = lerp(px1, px0, i / nx)
        outline.append(Vector((x, torso_front(x, pz1, 0.0052), pz1)))
    tube(part, outline + [outline[0]], 0.00085, 6, "PlaidSeam", {"chest": 1.0}, tag="pocket")
    # pocket flap: slightly overlapping band
    fv, ff, fuv = [], [], []
    for j in range(4):
        z = lerp(1.295, 1.326, j / 3)
        for i in range(nx + 1):
            x = lerp(px0 - 0.003, px1 + 0.003, i / nx)
            zz = z - 0.006 * (abs(i / nx * 2 - 1) ** 2.2) * (1 - j / 3)
            fv.append(Vector((x, torso_front(x, zz, 0.0072), zz)))
    for j in range(3):
        for i in range(nx):
            a = j * (nx + 1) + i
            ff.append((a, a + 1, a + nx + 2, a + nx + 1))
            fuv.append([(0.2 + i * .03, .15 + j * .04), (0.23 + i * .03, .15 + j * .04), (0.23 + i * .03, .19 + j * .04), (0.2 + i * .03, .19 + j * .04)])
    part.add(fv, ff, "Plaid", {"chest": 1.0}, fuv, "pocket")
    fy = torso_front(px0 + 0.006, 1.310, 0.0090)
    disc(part, (px0 + 0.008, fy, 1.311), (0, -1, 0), 0.0042, 0.0042, "Button", {"chest": 1.0}, 16, "button", dome=0.002)

    # ---------------- back yoke seam + box pleat
    for zz, off in ((1.392, 0.004), (1.389, 0.004)):
        pts = [Vector((x, torso_back(x, zz, off), zz)) for x in [lerp(-0.185, 0.185, i / 30) for i in range(31)]]
        tube(part, pts, 0.0011, 6, "PlaidSeam", {"chest": 1.0}, tag="seam")
    for xx in (-0.022, 0.022):
        pts = [Vector((xx, torso_back(xx, z, 0.0032), z)) for z in [lerp(1.135, 1.39, i / 20) for i in range(21)]]
        tube(part, pts, 0.0018, 6, "PlaidSeam", wtor, tag="seam")
    # side seams
    for s in (1, -1):
        pts = []
        for i in range(24):
            z = lerp(1.10, 1.40, i / 23)
            rx, ry, cy = tors(TORSO, z)
            pts.append(Vector((s * (rx + 0.0005), cy, z)))
        tube(part, pts, 0.0010, 6, "PlaidSeam", wtor, tag="seam")

    # ---------------- sleeves with rolled cuffs
    for sign, side in ((1.0, "L"), (-1.0, "R")):
        sh = Vector((sign * SH.x, SH.y, SH.z))
        el = Vector((sign * ELB.x, ELB.y, ELB.z))
        wr, _, t, u, n = arm_frame(sign)
        ua = (el - sh).normalized()
        L = (el - sh).length
        fa = (wr - el).normalized()
        # frame for cross-section: ax across top, ay front/back
        ax = Vector((0, 1, 0)).cross(ua).normalized()  # roughly lateral-up? cross Y, down-out => ...
        # choose ax mostly forward/back for nicer UV? frame axes just need perpendicular
        ay = ua.cross(ax).normalized()
        # sleeve center path: slightly below elbow bend
        specs = [(-0.046, 0.0300), (-0.030, 0.0450), (-0.012, 0.0580), (0.006, 0.0680), (0.028, 0.0770), (0.050, 0.0775), (0.080, 0.0735), (0.115, 0.0695), (0.150, 0.0660),
                 (0.195, 0.0615), (0.240, 0.0585), (0.275, 0.0575), (0.300, 0.0590), (0.318, 0.0610)]
        rings = []
        for s, r in specs:
            if s <= L:
                c = sh + ua * s
            else:
                c = el + fa * (s - L)
                # blend direction around elbow
                c = sh + ua * L + (fa * 0.65 + ua * 0.35).normalized() * (s - L)
            if s < 0.06:
                c.z -= 0.034 * clamp((0.06 - s) / 0.07)
            # sleeve stays slightly larger than arm, with subtle wrinkles
            rings.append(dict(c=c, x=ax, y=ay, rx=r, ry=r * 1.02))
        def wsleeve(p):
            s = (p - sh).dot(ua)
            a = smoothstep(-0.03, 0.085, s)
            return {"chest": (1 - a) * 0.50, f"clavicle.{side}": (1 - a) * 0.50, f"upper_arm.{side}": a}

        loft(part, rings, 34, "Plaid", wsleeve, True, True, "sleeve." + side, uv_scale=(1.3, 1.05))
        # rolled cuff: two bumpy bands from s=.296 to .365
        cuffs = [(0.292, 0.0598), (0.300, 0.0650), (0.312, 0.0672), (0.326, 0.0658), (0.336, 0.0678), (0.352, 0.0680), (0.364, 0.0638), (0.368, 0.0560), (0.360, 0.0500)]
        crings = []
        for s, r in cuffs:
            c = sh + ua * L + (fa * 0.65 + ua * 0.35).normalized() * (s - L)
            crings.append(dict(c=c, x=ax, y=ay, rx=r, ry=r * 1.03))
        def wcuff(p):
            return {f"upper_arm.{side}": 1.0}
        loft(part, crings, 34, "Plaid", wcuff, True, True, "cuff." + side, uv_scale=(1.2, 0.28))
        # seam ridge at the roll
        torus(part, sh + ua * L + (fa * 0.65 + ua * 0.35).normalized() * 0.008, 0.0672, 0.0016, "PlaidSeam", wcuff,
              normal=(fa * 0.65 + ua * 0.35).normalized(), major=34, minor=6, tag="cuff." + side)
        # shoulder seam piping
        pts = []
        for k in range(0):
            a = math.radians(lerp(-75, 75, k / 14))
            pts.append(sh + Vector((-sign * 0.030, 0.0, 0.066)) + Vector((0, 0.066 * math.cos(a), 0.022 * math.sin(a) - 0.010)))
        if pts:
            tube(part, pts, 0.0011, 6, "PlaidSeam", wsleeve, tag="sleeve." + side)
    return part


# ----------------------------------------------------------------------------
# Denim
# ----------------------------------------------------------------------------
def build_jeans(M):
    part = Part("Jay_Jeans")
    # ---- pelvis / seat
    sides = 72
    pel = [(0.862, 0.1500, 0.0980, 0.006), (0.870, 0.1630, 0.1060, 0.006), (0.885, 0.1720, 0.1140, 0.006), (0.905, 0.1760, 0.1170, 0.006),
           (0.930, 0.1760, 0.1165, 0.005), (0.960, 0.1720, 0.1140, 0.005), (0.995, 0.1670, 0.1110, 0.004), (1.025, 0.1640, 0.1090, 0.004),
           (1.050, 0.1620, 0.1080, 0.004), (1.075, 0.1600, 0.1070, 0.004), (1.094, 0.1595, 0.1068, 0.004)]
    rings = []
    for i, (z, rx, ry, cy) in enumerate(pel):
        rings.append((0.0, cy, z, rx, ry))
    def wpelvis(p):
        a = smoothstep(1.03, 1.10, p.z)
        return {"pelvis": 1 - a * 0.75, "spine": a * 0.75}
    loft(part, rings, sides, "Denim", wpelvis, True, True, "jeansPelvis", uv_scale=(2.0, 0.45), u_range=(0.5, 1.5))

    # ---- belt (dark leather with glossy edges) + buckle
    belt_pts = []
    brz = 1.089
    for j in range(73):
        a = TAU * j / 72
        belt_pts.append(Vector(((0.1610 + 0.0075) * math.cos(a), 0.004 + (0.1075 + 0.0075) * math.sin(a), brz)))
    # extruded ring band via loft of 2 rings? use tube around ellipse (hint up, aspect tall)
    tube(part, belt_pts[:-1] + [belt_pts[0]], [0.0115] * 73, 12, "BeltLeather", {"pelvis": 0.55, "spine": 0.45}, hint=Vector((0, 0, 1)), aspect=1.45, tag="belt", uv_scale=(12, 0.15), cap_start=False, cap_end=False)
    # buckle frame: rounded rectangle made of 4 curved tubes + prong in silver, slightly in front
    bxc, byc, bzc = 0.0, 0.004 - 0.1165 - 0.006, brz
    bw, bh = 0.026, 0.0185
    cor = 0.006
    def rr_pts(w, h, r, n=6):
        out = []
        for cx, cz, a0 in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)):
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n)
                out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        return out
    frame = [Vector((bxc + x, byc, bzc + z)) for x, z in rr_pts(bw, bh, cor, 5)]
    tube(part, frame + [frame[0]], 0.0034, 10, "Silver", {"pelvis": 0.55, "spine": 0.45}, hint=Vector((0, 0, 1)), tag="belt")
    # belt prong
    tube(part, [Vector((bxc - bw + .003, byc - 0.0025, bzc)), Vector((bxc + 0.006, byc - 0.003, bzc))], [0.0022, 0.0016], 8, "Silver", {"pelvis": 0.55, "spine": 0.45}, tag="belt")
    # belt holes
    for k in range(4):
        x = 0.040 + k * 0.014
        a = math.acos(clamp(x / (0.1610 + 0.0075), -1, 1))
        a = -a
        p = Vector(((0.1610 + 0.0075) * math.cos(a), 0.004 - 0.1165 * abs(math.sin(a)), brz))
        disc(part, p + Vector((0, -0.0022, 0)), (0, -1, 0), 0.0022, 0.0022, "ButtonHole", {"pelvis": 0.55, "spine": 0.45}, 10, "belt")
    # belt loops (denim, 5): front-left, front-right, sides, back
    for ang_deg in (-60, -120, 0, 180, 55, 125):
        a = math.radians(ang_deg)
        rx, ry = 0.1600, 0.1070
        nx, ny = math.cos(a), math.sin(a)
        c = Vector((rx * nx * 1.0, 0.004 + ry * ny * 1.03, 1.086))
        # tangent direction
        tang = Vector((-rx * math.sin(a), ry * math.cos(a), 0)).normalized()
        nrm = Vector((nx, ny, 0)).normalized()
        # small box aligned: build as tube flat ribbon following z with hint normal
        pts = [c + Vector((0, 0, dz)) + nrm * 0.0075 for dz in (-0.028, -0.014, 0.0, 0.014, 0.028)]
        tube(part, pts, [0.0072] * 5, 10, "Denim", {"pelvis": 0.55, "spine": 0.45}, hint=nrm, aspect=0.30, tag="beltloop", uv_scale=(0.2, 0.3))

    # ---- fly stitching (J curve), waistband stitch, centre seam
    front_path = []
    for i in range(22):
        t = i / 21
        z = lerp(1.070, 0.952, t)
        x = 0.007 + 0.004 * math.sin(t * 2.6) - 0.010 * smoothstep(0.75, 1.0, t) * 0
        front_path.append((x, z))
    for i in range(8):
        f = i / 7
        front_path.append((0.007 + 0.018 * f * f, 0.952 - 0.020 * f))
    for s in (1, -1):
        pts = []
        for (x, z) in front_path:
            xx = s * x
            yy = 0.006 - 0.1068 * math.sqrt(max(0.0, 1 - (xx / 0.160) ** 2))
            pts.append(Vector((xx, yy - 0.0025, z)))
        tube(part, pts, 0.00085, 6, "ThreadGold", wpelvis, tag="stitch")
    # center fly seam
    pts = [Vector((0.0, -0.1040, z)) for z in [lerp(1.068, 0.89, i / 16) for i in range(17)]]
    tube(part, pts, 0.0014, 8, "DenimDark", wpelvis, tag="stitch")
    # waistband top-stitch (two horizontal lines around)
    for zz, off in ((1.071, 0.0020), (1.051, 0.0020)):
        pts = []
        for j in range(73):
            a = TAU * j / 72
            rx, ry, cy = tors([(1.04, .1615, .1075, .004), (1.10, .1595, .1068, .004)], zz)
            pts.append(Vector(((rx + off) * math.cos(a), cy + (ry + off) * math.sin(a), zz)))
        tube(part, pts, 0.0008, 6, "ThreadGold", wpelvis, tag="stitch", cap_start=False, cap_end=False)

    # ---- front scoop pockets + coin pocket + rivets
    for s in (1, -1):
        ctrl = []
        for k in range(16):
            t = k / 15
            ang = math.radians(lerp(8, 88, t))
            x = s * (0.075 + 0.082 * math.sin(ang))
            z = lerp(1.060, 0.990, t ** 1.5)
            y = 0.006 - 0.1085 * math.sqrt(max(0.0, 1 - (x / 0.163) ** 2)) - 0.0026
            ctrl.append(Vector((x, y, z)))
        tube(part, ctrl, 0.0015, 8, "DenimDark", wpelvis, tag="pocket")
        ctrl2 = [c + Vector((0, 0, -0.0045)) + Vector((-s * 0.002, -0.0005, 0)) for c in ctrl[1:-1]]
        tube(part, ctrl2, 0.0008, 6, "ThreadGold", wpelvis, tag="stitch")
        # rivet at pocket top outer & inner
        for p in (ctrl[1], ctrl[-2]):
            uv_sphere(part, p + Vector((0, -0.0015, 0.004)), (0.0036, 0.0022, 0.0036), "DenimRivet", wpelvis, 14, 8, "rivet")
    # coin pocket (right side = -X small)
    cx0, cx1, cz0, cz1 = -0.070, -0.028, 1.020, 1.056
    pv, pf, puv = [], [], []
    for j in range(5):
        z = lerp(cz0, cz1, j / 4)
        for i in range(5):
            x = lerp(cx0, cx1, i / 4)
            y = 0.006 - 0.1085 * math.sqrt(max(0.0, 1 - (x / 0.160) ** 2)) - 0.0042
            pv.append(Vector((x, y, z)))
    for j in range(4):
        for i in range(4):
            a = j * 5 + i
            pf.append((a, a + 5, a + 6, a + 1))
            puv.append([(0, 0)] * 4)
    part.add(pv, pf, "Denim", wpelvis, puv, "pocket")
    cpts = [pv[0], pv[4], pv[9], pv[14], pv[19], pv[24], pv[23], pv[22], pv[21], pv[20]]
    tube(part, cpts, 0.00085, 6, "ThreadGold", wpelvis, tag="stitch")

    # ---- back pockets (two pentagon patch pockets with stitching + arcuate stitch)
    for s in (1, -1):
        pv, pf, puv = [], [], []
        out2 = [(-0.046, 0.0), (0.046, 0.0), (0.048, -0.052), (0.036, -0.068), (0.0, -0.082), (-0.036, -0.068), (-0.048, -0.052)]
        # subdivide roughly with grid by fan triangulation is enough; build flat patch from outline + centre fan
        cx = s * 0.090
        cz = 1.032
        cy = 0.113
        cen = Vector((cx, cy, cz - 0.036))
        vv = [cen]
        for (ox, oz) in out2:
            x = cx + s * ox
            z = cz + oz
            y = 0.004 + 0.112 * math.sqrt(max(0.0, 1 - (x / 0.171) ** 2)) + 0.0042
            vv.append(Vector((x, y, z)))
        ff = []
        for k in range(len(out2)):
            a = 1 + k
            b = 1 + (k + 1) % len(out2)
            if s > 0:
                ff.append((0, a, b))
            else:
                ff.append((0, b, a))
        part.add(vv, ff, "DenimDark", {"pelvis": 1.0}, [[(0.3, 0.2), (0.4, 0.2), (0.36, 0.3)]] * len(ff), "pocket")
        # border stitch
        border = [vv[k] + Vector((0, 0.0012, 0)) for k in range(1, len(out2) + 1)] + [vv[1] + Vector((0, 0.0012, 0))]
        tube(part, border, 0.0009, 6, "ThreadGold", {"pelvis": 1.0}, tag="stitch")
        # arcuate double stitch
        for off in (0.0, -0.008):
            arc = []
            for k in range(13):
                t = k / 12
                x = cx + s * lerp(-0.032, 0.032, t)
                z = cz - 0.050 + off - 0.014 * math.sin(math.pi * t) + 0.004 * (abs(t * 2 - 1) ** 2)
                y = 0.004 + 0.112 * math.sqrt(max(0.0, 1 - (x / 0.171) ** 2)) + 0.0058
                arc.append(Vector((x, y, z)))
            tube(part, arc, 0.0008, 6, "ThreadGold", {"pelvis": 1.0}, tag="stitch")
        # rivets top corners
        for ox in (-0.042, 0.042, 0.0):
            x = cx + s * ox
            z = cz - 0.006
            y = 0.004 + 0.112 * math.sqrt(max(0.0, 1 - (x / 0.171) ** 2)) + 0.0062
            uv_sphere(part, (x, y, z), (0.0032, 0.0022, 0.0032), "DenimRivet", {"pelvis": 1.0}, 12, 8, "rivet")

    # ---- legs
    leg_table = [
        (0.135, 0.0600, 0.0660, 0.012),
        (0.155, 0.0600, 0.0670, 0.012),
        (0.190, 0.0595, 0.0675, 0.012),
        (0.240, 0.0585, 0.0685, 0.011),
        (0.300, 0.0580, 0.0700, 0.010),
        (0.360, 0.0580, 0.0715, 0.008),
        (0.420, 0.0585, 0.0715, 0.004),
        (0.470, 0.0595, 0.0710, 0.000),
        (0.510, 0.0610, 0.0710, -0.003),
        (0.550, 0.0635, 0.0730, -0.005),
        (0.600, 0.0670, 0.0775, -0.006),
        (0.660, 0.0720, 0.0830, -0.006),
        (0.720, 0.0780, 0.0890, -0.005),
        (0.790, 0.0840, 0.0950, -0.003),
        (0.850, 0.0880, 0.0990, -0.001),
        (0.900, 0.0895, 0.1000, 0.000),
        (0.940, 0.0885, 0.0995, 0.000),
        (0.965, 0.0850, 0.0970, 0.000),
    ]
    for s, side in ((1.0, "L"), (-1.0, "R")):
        def leg_weights(p, side=side):
            z = p.z
            a = smoothstep(0.455, 0.565, z)      # shin -> thigh
            b = smoothstep(0.885, 0.975, z)      # thigh -> pelvis at hip
            h = smoothstep(0.155, 0.125, z)      # ankle -> foot? cuff stays shin
            return {"shin." + side: (1 - a) * (1 - b) + 0.01, "thigh." + side: a * (1 - b) + 0.01, "pelvis": b * 0.85, "foot." + side: h * 0.10}
        NS = 48
        vv, ff, uu = [], [], []
        NL = len(leg_table)
        for i, (z, rx, ry, cy) in enumerate(leg_table):
            # centre x drifts slightly inward toward ankle
            cx = s * lerp(0.093, 0.098, 1 - smoothstep(0.14, 0.94, z) * 0.55)
            for j in range(NS):
                a = TAU * j / NS
                # knee/calf cloth bunching + thigh diagonal whiskers
                wr = 0.010 * math.sin(5 * a + z * 46) * gauss(z, 0.49, 0.055) + 0.007 * math.sin(7 * a - z * 31) * gauss(z, 0.18, 0.045) + 0.005 * math.sin(4 * a + z * 15) * gauss(z, 0.80, 0.10)
                dx = math.cos(a) * (1 + wr)
                dy = math.sin(a) * (1 + wr)
                vv.append(Vector((cx + rx * dx, cy + ry * dy, z)))
        for i in range(NL - 1):
            for j in range(NS):
                a = i * NS + j
                b = i * NS + (j + 1) % NS
                c = (i + 1) * NS + (j + 1) % NS
                d = (i + 1) * NS + j
                ff.append((a, b, c, d))
                u0, u1 = j / NS * 2.0 + (0.0 if s > 0 else 0.5), (j + 1) / NS * 2.0 + (0.0 if s > 0 else 0.5)
                v0, v1 = (0.94 - leg_table[i][0]) * 4.2, (0.94 - leg_table[i + 1][0]) * 4.2
                uu.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        # caps
        vv.append(Vector((s * 0.095, 0.0, leg_table[-1][0])))
        ci = len(vv) - 1
        base = (NL - 1) * NS
        for j in range(NS):
            ff.append((ci, base + j, base + (j + 1) % NS))
            uu.append([(0, 0), (0, 0), (0, 0)])
        part.add(vv, ff, "Denim", leg_weights, uu, "leg." + side)
        # rolled cuff: 3 fat rolls, denim (lighter inside/outside)
        cuff = [(0.128, 0.0632, 0.0696), (0.132, 0.0690, 0.0752), (0.143, 0.0718, 0.0780), (0.154, 0.0700, 0.0762), (0.162, 0.0722, 0.0784),
                (0.172, 0.0718, 0.0780), (0.182, 0.0696, 0.0760), (0.190, 0.0680, 0.0744), (0.193, 0.0632, 0.0696), (0.188, 0.0570, 0.0625)]
        cr = []
        for z, rx, ry in cuff:
            cx = s * lerp(0.093, 0.098, 1 - smoothstep(0.14, 0.94, z) * 0.55)
            cr.append((cx, 0.012, z, rx, ry))
        loft(part, cr, NS, "Denim", {"shin." + side: 0.9, "foot." + side: 0.1}, True, True, "cuff." + side, uv_scale=(2.0, 0.28))
        # outer side seams: gold/orange double stitch following outer leg
        for k, off in enumerate((0.000, 0.0035)):
            pts = []
            for (z, rx, ry, cy) in leg_table[1:-2]:
                cx = s * lerp(0.093, 0.098, 1 - smoothstep(0.14, 0.94, z) * 0.55)
                pts.append(Vector((cx + s * (rx + 0.0018 - off), cy + 0.002, z)))
            tube(part, pts, 0.00075, 6, "ThreadGold" if k == 0 else "DenimDark", leg_weights, tag="stitch")
    return part


# ----------------------------------------------------------------------------
# Chunky red / grey / white sneakers
# ----------------------------------------------------------------------------
def build_shoes(M):
    part = Part("Jay_Shoes")
    for s, side in ((1.0, "L"), (-1.0, "R")):
        fx = s * 0.098
        FB = "foot." + side
        TB = "toe." + side

        def wfoot(p):
            # toe region bends with toe bone
            a = smoothstep(-0.115, -0.165, p.y)
            return {FB: 1 - a, TB: a}

        # ------ sole: gum outsole + cream midsole (loft along y, rings in XZ)
        def sole_loft(yw, mat, tag, uv_scale):
            rings = []
            for yv, wx, zc, zt in yw:
                rings.append(dict(c=Vector((fx, yv, zc)), x=Vector((1, 0, 0)), y=Vector((0, 0, 1)), rx=wx, ry=zt))
            loft(part, rings, 40, mat, wfoot, True, True, tag, uv_scale=uv_scale)
        # gum bottom tread (z centre .013, half thickness .007)
        sole_loft([(0.084, 0.030, 0.018, 0.007), (0.070, 0.041, 0.015, 0.007), (0.040, 0.047, 0.013, 0.007), (0.0, 0.050, 0.012, 0.007),
                   (-0.050, 0.053, 0.012, 0.007), (-0.100, 0.056, 0.013, 0.007), (-0.145, 0.058, 0.015, 0.007), (-0.185, 0.055, 0.019, 0.007),
                   (-0.212, 0.045, 0.025, 0.007), (-0.226, 0.028, 0.033, 0.006), (-0.232, 0.010, 0.037, 0.004)], "Gum", "sole", (1.0, 1.0))
        # tread lugs: little dark notches on the sides of gum sole
        for k in range(11):
            yv = lerp(0.060, -0.210, k / 10)
            wv = 0.049 * (1 - 0.5 * max(0, -yv - 0.16) / 0.07) if yv < -0.16 else 0.052
            zz = 0.014 + (0.004 if yv < -0.17 else 0)
            for q in (-1, 1):
                box(part, (fx + q * (wv + 0.0005), yv, zz), (0.006, 0.013, 0.009), "SneakerDark", wfoot, bevel=0.002, smooth=True)
        # midsole (cream rubber, rounded sidewall with bulge)
        sole_loft([(0.086, 0.030, 0.046, 0.013), (0.078, 0.043, 0.042, 0.019), (0.050, 0.050, 0.038, 0.021), (0.010, 0.0535, 0.036, 0.021),
                   (-0.040, 0.0560, 0.036, 0.021), (-0.090, 0.0585, 0.037, 0.021), (-0.140, 0.0610, 0.039, 0.022), (-0.180, 0.0590, 0.043, 0.022),
                   (-0.212, 0.050, 0.048, 0.021), (-0.230, 0.032, 0.053, 0.016), (-0.236, 0.012, 0.056, 0.008)], "Rubber", "midsole", (1.0, 0.6))
        # colourful stripe on midsole side
        for q in (-1, 1):
            pts = [Vector((fx + q * 0.0545, lerp(0.058, -0.145, t / 14), 0.040 + 0.002 * math.sin(math.pi * t / 14))) for t in range(15)]
            tube(part, pts, [0.0062] * 15, 8, "SneakerRed", wfoot, hint=Vector((q, 0, 0)), aspect=0.42, tag="midsole")

        # ------ upper main body (white leather) cross-sections along y: ellipse in XZ centred at zc
        up = [(0.081, 0.041, 0.064, 0.034), (0.060, 0.047, 0.062, 0.046), (0.030, 0.049, 0.060, 0.052), (0.000, 0.050, 0.061, 0.051),
              (-0.035, 0.051, 0.060, 0.047), (-0.070, 0.052, 0.060, 0.041), (-0.105, 0.054, 0.061, 0.036), (-0.140, 0.056, 0.062, 0.030),
              (-0.175, 0.055, 0.063, 0.023), (-0.205, 0.048, 0.064, 0.016), (-0.226, 0.033, 0.064, 0.010), (-0.236, 0.014, 0.064, 0.005)]
        rings = []
        for (yv, wx, zc, zt) in up:
            rings.append(dict(c=Vector((fx, yv, zc)), x=Vector((1, 0, 0)), y=Vector((0, 0, 1)), rx=wx, ry=zt))
        loft(part, rings, 40, "SneakerWhite", wfoot, True, True, "upper", uv_scale=(1.2, 1.2))

        # upper top surface helper
        def top_z(xrel, yv):
            # interpolate up table
            for i in range(len(up) - 1):
                if yv <= up[i][0] and yv >= up[i + 1][0]:
                    t = (up[i][0] - yv) / (up[i][0] - up[i + 1][0])
                    _, wx, zc, zt = [lerp(up[i][k], up[i + 1][k], t) for k in range(4)]
                    q = clamp(abs(xrel) / wx, 0, 0.98)
                    return zc + zt * math.sqrt(1 - q * q), wx
            if yv > up[0][0]:
                return up[0][2] + up[0][3], up[0][1]
            return up[-1][2] + up[-1][3], up[-1][1]

        # ------ red leather mudguard / toe cap overlay (slightly inflated loft over front)
        ov = [(yv, wx + 0.0022, zc + 0.0005, zt + 0.0022) for (yv, wx, zc, zt) in up if yv <= -0.098]
        orings = [dict(c=Vector((fx, yv, zc)), x=Vector((1, 0, 0)), y=Vector((0, 0, 1)), rx=wx, ry=zt) for (yv, wx, zc, zt) in ov]
        loft(part, orings, 40, "SneakerRed", wfoot, True, True, "toecap", uv_scale=(1.0, 0.8))
        # toe cap top white panel (second overlay at very front)
        ov2 = [(yv, wx + 0.0034, zc + 0.0008, zt + 0.0034) for (yv, wx, zc, zt) in up if yv <= -0.198]
        orings2 = [dict(c=Vector((fx, yv, zc)), x=Vector((1, 0, 0)), y=Vector((0, 0, 1)), rx=wx, ry=zt) for (yv, wx, zc, zt) in ov2]
        loft(part, orings2, 32, "SneakerWhite", wfoot, True, True, "toecap", uv_scale=(0.8, 0.5))

        # ------ side panels: grey saddle overlay + charcoal stripe + red accent
        for q in (-1, 1):
            def side_pt(yv, zfrac, out=0.0025):
                # yv from 0.055 to -0.105; zfrac relative between midsole top .05 and top surface
                # estimate half-width of upper at this z using ellipse table
                for i in range(len(up) - 1):
                    if yv <= up[i][0] and yv >= up[i + 1][0]:
                        t = (up[i][0] - yv) / (up[i][0] - up[i + 1][0])
                        _, wx, zc, zt = [lerp(up[i][k], up[i + 1][k], t) for k in range(4)]
                        z = lerp(0.054, zc + zt * 0.80, zfrac)
                        qq = clamp(abs(z - zc) / zt, 0, 0.96)
                        return Vector((fx + q * (wx * math.sqrt(1 - qq * qq) + out), yv, z))
                return Vector((fx + q * 0.05, yv, 0.07))
            # grey panel ribbon (wide)
            ctrl = [side_pt(yv, 0.42) for yv in [0.055, 0.030, 0.000, -0.030, -0.060, -0.090]]
            pts = catmull(ctrl, 20)
            rr = [0.017 * (0.55 + 0.45 * max(0.0, math.sin(math.pi * i / 19)) ** 0.5) for i in range(20)]
            tube(part, pts, rr, 10, "SneakerGrey", wfoot, hint=Vector((q, 0, 0.3)), aspect=0.22, tag="panel")
            # charcoal stripe in middle of panel
            ctrl2 = [side_pt(yv, 0.44, 0.0045) for yv in [0.050, 0.020, -0.015, -0.050, -0.085]]
            tube(part, catmull(ctrl2, 20), [0.0055 * (0.45 + 0.55 * max(0.0, math.sin(math.pi * i / 19)) ** 0.5) for i in range(20)], 8, "SneakerDark", wfoot, hint=Vector((q, 0, 0.3)), aspect=0.35, tag="panel")
            # red heel counter wrap
            ctrl3 = [side_pt(yv, 0.35, 0.004) for yv in [0.073, 0.060, 0.040, 0.020]]
            tube(part, catmull(ctrl3, 14), [0.018 * (0.6 + 0.4 * max(0.0, math.sin(math.pi * i / 13)) ** .5) for i in range(14)], 10, "SneakerRed", wfoot, hint=Vector((q, 0, 0.4)), aspect=0.24, tag="panel")
            # perforation dots on grey panel
            for k in range(5):
                p = side_pt(lerp(0.042, -0.070, k / 4), 0.27, 0.0040)
                uv_sphere(part, p, (0.0022, 0.0022, 0.0022), "SneakerDark", wfoot, 8, 6, "panel")

        # heel back overlay (grey padded heel with red tab)
        ringsh = [dict(c=Vector((fx, yv, zc)), x=Vector((1, 0, 0)), y=Vector((0, 0, 1)), rx=wx, ry=zt) for (yv, wx, zc, zt) in
                  [(0.086, 0.030, 0.070, 0.036), (0.079, 0.040, 0.064, 0.046), (0.068, 0.046, 0.060, 0.050)]]
        # vertical red heel tab as box ribbon on back
        tube(part, [Vector((fx, 0.080 + 0.006, lerp(0.070, 0.116, i / 8))) for i in range(9)], [0.0125 * (0.85 + 0.15 * math.sin(math.pi * i / 8)) for i in range(9)], 10, "SneakerRed", wfoot, hint=Vector((0, 1, 0)), aspect=0.35, tag="heel")
        tube(part, [Vector((fx, 0.081 + 0.010, lerp(0.078, 0.115, i / 8))) for i in range(9)], [0.0040] * 9, 8, "SneakerGrey", wfoot, hint=Vector((0, 1, 0)), aspect=0.5, tag="heel")
        # pull loop
        torus(part, (fx, 0.090, 0.113), 0.010, 0.0022, "SneakerRed", wfoot, normal=(1, 0, 0), major=18, minor=7, arc=math.pi * 1.1, start=0.0, tag="heel")

        # padded ankle collar ring
        collar = []
        for k in range(29):
            a = math.radians(-30 + 240 * k / 28)
            # arc from left front around heel to right front
            collar.append(Vector((fx + 0.044 * math.cos(a), 0.045 + 0.038 * math.sin(a) + 0.012 * (1 + math.sin(a)) * 0.5, 0.109 + 0.004 * math.sin(a))))
        # use simple circle around ankle
        collar = [Vector((fx + 0.046 * math.cos(math.radians(deg)), 0.028 + 0.050 * math.sin(math.radians(deg)), 0.108 + 0.004 * (1 - math.sin(math.radians(deg))) * 0.5)) for deg in [lerp(0, 360, k / 28) for k in range(29)]]
        tube(part, collar[:-1] + [collar[0]], 0.0105, 12, "SneakerGrey", wfoot, hint=Vector((0, 0, 1)), aspect=1.25, tag="collar", cap_start=False, cap_end=False)
        # dark inner sock liner
        loft(part, [(fx, 0.020, 0.085, 0.040, 0.047), (fx, 0.020, 0.100, 0.040, 0.047), (fx, 0.020, 0.118, 0.038, 0.044)], 24, "Sock", wfoot, False, False, "collar", uv_scale=(1, .2))

        # tongue: padded grey/red strip riding top
        tong = []
        for i in range(11):
            t = i / 10
            yv = lerp(0.055, -0.062, t)
            top, wx = top_z(0.0, yv)
            tong.append(Vector((fx, yv, top + 0.004 + 0.006 * math.sin(math.pi * t))))
        tube(part, tong, [0.025 + 0.006 * math.sin(math.pi * i / 10) for i in range(11)], 14, "SneakerRed", wfoot, hint=Vector((0, 0, 1)), aspect=0.24, tag="tongue")
        # tongue label patch
        top0, _ = top_z(0.0, 0.016)
        disc(part, (fx, 0.014, top0 + 0.014), (0, -0.35, 1), 0.015, 0.011, "CreamPlastic", wfoot, 20, "tongue", dome=0.0012)
        disc(part, (fx, 0.012, top0 + 0.0155), (0, -0.35, 1), 0.010, 0.007, "SneakerRed", wfoot, 20, "tongue", dome=0.0008)

        # laces: 5 rows of criss-cross + eyelet rings
        lace_rows = [(-0.066, 0.034), (-0.050, 0.035), (-0.033, 0.036), (-0.016, 0.037), (0.001, 0.037), (0.018, 0.036)]
        for k, (yv, xoff) in enumerate(lace_rows):
            for q in (-1, 1):
                xr = q * xoff
                z, wx = top_z(xr, yv)
                p = Vector((fx + xr, yv, z + 0.007))
                torus(part, p, 0.0043, 0.0015, "Chrome", wfoot, normal=Vector((q * 0.55, -0.1, 1)), major=18, minor=7, tag="eyelet")
                disc(part, p + Vector((0, 0, 0.0002)), (q * 0.55, -0.1, 1), 0.0028, 0.0028, "ButtonHole", wfoot, 12, "eyelet")
        for k in range(len(lace_rows) - 1):
            y0, x0 = lace_rows[k]
            y1, x1 = lace_rows[k + 1]
            for q in (-1, 1):
                pts = []
                for i in range(7):
                    t = i / 6
                    yv = lerp(y0, y1, t)
                    xr = q * lerp(-x0, x1, t)
                    z, wx = top_z(xr, yv)
                    # arch above tongue in middle
                    pts.append(Vector((fx + xr, yv, z + 0.0105 + 0.0045 * math.sin(math.pi * t))))
                tube(part, pts, 0.0026, 8, "Lace", wfoot, tag="lace")
        # bottom horizontal lace
        pts = []
        for i in range(9):
            t = i / 8
            xr = lerp(-lace_rows[0][1], lace_rows[0][1], t)
            z, wx = top_z(xr, lace_rows[0][0])
            pts.append(Vector((fx + xr, lace_rows[0][0] - 0.003, z + 0.011 + 0.003 * math.sin(math.pi * t))))
        tube(part, pts, 0.0027, 8, "Lace", wfoot, tag="lace")
        # little bow at the top
        for q in (-1, 1):
            pts = []
            for i in range(11):
                a = TAU * i / 10
                pts.append(Vector((fx + q * (0.011 + 0.012 * math.cos(a) * (0.7 + .3 * math.sin(a))), 0.012 + 0.015 * math.sin(a), 0.137 + 0.004 * math.cos(a) + q * 0.002)))
            tube(part, pts, 0.0023, 7, "Lace", wfoot, tag="lace")
            tube(part, [Vector((fx + q * 0.006, 0.016, 0.136)), Vector((fx + q * 0.018, 0.004, 0.131)), Vector((fx + q * 0.026, -0.012, 0.121))], [0.0024, 0.0022, 0.0018], 7, "Lace", wfoot, tag="lace")
        uv_sphere(part, (fx, 0.016, 0.138), (0.0048, 0.0048, 0.0040), "Lace", wfoot, 12, 8, "lace")
    return part
