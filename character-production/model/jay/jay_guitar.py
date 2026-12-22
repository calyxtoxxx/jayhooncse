"""Marshall Lee's crimson axe-bass guitar + woven strap."""
from __future__ import annotations
import math, random
from mathutils import Vector, Matrix, Quaternion
from geolib import (Part, V, TAU, lerp, clamp, smoothstep, gauss, catmull, loft, tube, uv_sphere,
                    torus, disc, extrude_poly, box, frame_from_dir)

# world placement of guitar (playing position, strapped across the body)
BODY_POS = Vector((0.012, -0.158, 1.086))
G_ANGLE = math.radians(37.0)
G_MAT = Matrix.Translation(BODY_POS) @ Matrix.Rotation(G_ANGLE, 4, "Y")
G_INV = G_MAT.inverted()


def G(p):
    return G_MAT @ Vector(p)


# body outline in local (x, z), CCW as seen from the front
BODY_OUTLINE = [
    (0.036, 0.196), (0.078, 0.196), (0.108, 0.212), (0.134, 0.248), (0.152, 0.262), (0.158, 0.238),
    (0.146, 0.178), (0.168, 0.118), (0.192, 0.050), (0.199, -0.012), (0.186, -0.070), (0.214, -0.120),
    (0.262, -0.204), (0.268, -0.244), (0.214, -0.226), (0.148, -0.172), (0.086, -0.160), (0.020, -0.174),
    (-0.040, -0.166), (-0.102, -0.176), (-0.168, -0.214), (-0.252, -0.248), (-0.262, -0.228), (-0.198, -0.104),
    (-0.178, -0.030), (-0.190, 0.030), (-0.166, 0.096), (-0.172, 0.156), (-0.206, 0.208), (-0.224, 0.268),
    (-0.188, 0.242), (-0.136, 0.198), (-0.092, 0.176), (-0.040, 0.196), (-0.036, 0.196),
]


def rrect(w, h, r, n=5):
    w, h = w * .5, h * .5
    r = min(r, w * .99, h * .99)
    out = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-(w - r), h - r, 90), (-(w - r), -(h - r), 180), (w - r, -(h - r), 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def build_guitar_local():
    p = Part("Jay_Guitar")
    W = {"prop_guitar": 1.0}
    # ---------------- body slab with rounded bevel
    extrude_poly(p, BODY_OUTLINE, 0.058, "Wood", W, Matrix.Identity(4), tag="guitar", bevel=0.0075, bevel_rings=3,
                 uv_scale=(2.3, 2.3), smooth=True, side_mat="WoodDark")
    # centre accent rail (charcoal inlaid stripe) on front & back
    for yy, sgn in ((-0.0295, -1), (0.0310, 1)):
        # thin dark bevel-covered raised plate following lower blade line as decorative inlay
        for sx in (-1, 1):
            pts = [Vector((sx * 0.104, yy, 0.152)), Vector((sx * 0.132, yy, 0.085)), Vector((sx * 0.146, yy, 0.010)),
                   Vector((sx * 0.136, yy, -0.065)), Vector((sx * 0.126, yy, -0.105))]
            tube(p, catmull(pts, 22), [0.0050 * (1 - 0.4 * (i / 21) ** 2) for i in range(22)], 8, "WoodDark", W,
                 hint=Vector((0, 1, 0)), aspect=0.45, tag="guitar")
    # binding along front and back edge
    for yy in (-0.0294, 0.0294):
        pts = [Vector((x * 0.965, yy, z * 0.965)) for (x, z) in BODY_OUTLINE]
        tube(p, pts + [pts[0]], 0.0026, 8, "CreamPlastic", W, tag="guitar", cap_start=False, cap_end=False)
    # ---------------- pearloid pickguard (front -Y)
    pg = [(0.060, 0.156), (0.100, 0.125), (0.128, 0.072), (0.152, 0.028), (0.168, -0.028), (0.150, -0.086),
          (0.108, -0.128), (0.060, -0.150), (0.022, -0.128), (0.040, -0.070), (0.050, -0.010), (0.040, 0.050), (0.043, 0.100)]
    extrude_poly(p, pg, 0.0045, "Pearl", W, Matrix.Translation(Vector((0, -0.0315, 0))), tag="guitar", bevel=0.0018, bevel_rings=2,
                 uv_scale=(3.2, 3.2), smooth=True)
    # pickguard perimeter cream edge
    tube(p, [Vector((x, -0.0338, z)) for (x, z) in pg] + [Vector((pg[0][0], -0.0338, pg[0][1]))], 0.0013, 6, "CreamPlastic", W, tag="guitar", cap_start=False, cap_end=False)

    # ---------------- pickups (two dark blades with cream bezel)
    for cz in (0.058, -0.052):
        # cream bezel
        extrude_poly(p, rrect(0.094, 0.040, 0.010), 0.008, "CreamPlastic", W, Matrix.Translation(Vector((0.012, -0.0338, cz))), tag="guitar", bevel=0.0022, bevel_rings=2, smooth=True)
        # black bobbin
        extrude_poly(p, rrect(0.078, 0.028, 0.007), 0.007, "BlackMetal", W, Matrix.Translation(Vector((0.012, -0.0392, cz))), tag="guitar", bevel=0.0018, bevel_rings=2, smooth=True)
        for k in range(6):
            xx = 0.012 + (k - 2.5) * 0.0108
            disc(p, Vector((xx, -0.0432, cz)), Vector((0, -1, 0)), 0.0034, 0.0034, "Chrome", W, 12, "guitar", dome=0.0012, rings=2)
        # pickup ring screws
        for sx in (-1, 1):
            for sz in (-1, 1):
                uv_sphere(p, Vector((0.012 + sx * 0.043, -0.0385, cz + sz * 0.016)), 0.0022, "Chrome", W, 10, 6, "guitar")
    # ---------------- bridge (chrome tune-o-matic) & tailpiece
    bz = -0.108
    extrude_poly(p, rrect(0.098, 0.022, 0.005), 0.012, "Chrome", W, Matrix.Translation(Vector((0, -0.0385, bz))), tag="guitar", bevel=0.003, bevel_rings=2, smooth=True)
    extrude_poly(p, rrect(0.086, 0.034, 0.006), 0.009, "BlackMetal", W, Matrix.Translation(Vector((0, -0.0340, bz - 0.002))), tag="guitar", bevel=0.0025, bevel_rings=2, smooth=True)
    for k in range(6):
        xx = (k - 2.5) * 0.0108
        box(p, (xx, -0.0465, bz + (k % 2 - .5) * 0.004), (0.0075, 0.008, 0.012), "Chrome", W, bevel=0.0015, smooth=True)
    # tailpiece
    extrude_poly(p, rrect(0.102, 0.020, 0.007), 0.010, "Chrome", W, Matrix.Translation(Vector((0, -0.0365, -0.150))), tag="guitar", bevel=0.0025, bevel_rings=2, smooth=True)
    for k in range(6):
        xx = (k - 2.5) * 0.0112
        torus(p, (xx, -0.044, -0.150), 0.0055, 0.0018, "Chrome", W, normal=(0, -1, 0), major=16, minor=6, tag="guitar")
    # ---------------- control knobs + switch + jack plate
    for i, (kx, kz, mat) in enumerate(((0.118, -0.090, "CreamPlastic"), (0.132, -0.042, "CreamPlastic"), (0.102, -0.110, "CrimsonPlastic"))):
        c = Vector((kx, -0.036, kz))
        # pot shaft + knurled knob
        disc(p, c + Vector((0, -0.004, 0)), Vector((0, -1, 0)), 0.0115, 0.0115, "BlackMetal", W, 22, "guitar", rings=2)
        loft(p, [(kx, -0.034, kz, 0.0118, 0.0118), (kx, -0.041, kz, 0.0130, 0.0130), (kx, -0.051, kz, 0.0122, 0.0122), (kx, -0.0555, kz, 0.0100, 0.0100)], 24, mat, W, True, True, "guitar", uv_scale=(1, 0.2))
        disc(p, (kx, -0.056, kz), (0, -1, 0), 0.0078, 0.0078, mat, W, 20, "guitar", dome=0.0012)
        # indicator line
        box(p, (kx, -0.0572, kz + 0.004), (0.0015, 0.0008, 0.0060), "BlackMetal", W, smooth=False)
    # pickup selector switch on upper bout (local -x is upper horn side)
    sw = Vector((-0.080, -0.0315, 0.118))
    disc(p, sw, (0, -1, 0), 0.0140, 0.0175, "CreamPlastic", W, 20, "guitar", dome=0.0015)
    tube(p, [sw + Vector((0, -0.001, 0)), sw + Vector((-0.010, -0.022, 0.014))], [0.0032, 0.0022], 8, "Chrome", W, tag="guitar")
    uv_sphere(p, sw + Vector((-0.011, -0.024, 0.015)), 0.0050, "CreamPlastic", W, 12, 8, "guitar")
    # jack plate on blade edge
    disc(p, (0.190, -0.030, -0.070), (0.5, -1, 0.0), 0.015, 0.0095, "Chrome", W, 18, "guitar", dome=0.0018)
    # strap buttons
    for sx, sz in ((-0.066, 0.192), (0.060, -0.172), (0.008, -0.172)):
        uv_sphere(p, (sx, 0.031, sz), 0.0075, "Chrome", W, 14, 8, "guitar")

    # ---------------- neck (mahogany) + ebony fretboard
    NUT_Z, NECK_Z = 0.598, 0.172
    scale_len = NUT_Z - bz
    # neck profile rings along z with rounded-rectangle-ish shape
    def neck_ring(z, w, h, cy=0.0, mat_off=0.0):
        return dict(c=Vector((0.006, cy, z)), x=Vector((1, 0, 0)), y=Vector((0, 1, 0)), rx=w, ry=h)
    def rs(a, dx, dy):
        return (math.copysign(abs(dx) ** 0.62, dx) * 1.0, math.copysign(abs(dy) ** 0.85, dy) * 1.0)
    nr = []
    for i in range(14):
        t = i / 13
        z = lerp(NECK_Z - 0.018, NUT_Z, t)
        w = lerp(0.0295, 0.0225, t)
        h = lerp(0.0225, 0.0175, t)
        nr.append(dict(c=Vector((0.006, 0.004 + 0.006 * (1 - t), z)), x=Vector((1, 0, 0)), y=Vector((0, 1, 0)), rx=w, ry=h, shape=rs))
    loft(p, nr, 24, "NeckWood", W, True, True, "guitar", uv_scale=(0.6, 2.6))
    # fretboard (ebony) sits on front of neck, slightly wider
    fr = []
    for i in range(14):
        t = i / 13
        z = lerp(NECK_Z - 0.004, NUT_Z + 0.002, t)
        w = lerp(0.0310, 0.0240, t)
        fr.append(dict(c=Vector((0.006, -0.0275 + 0.0022 * t, z)), x=Vector((1, 0, 0)), y=Vector((0, 1, 0)), rx=w, ry=0.0070, shape=lambda a, dx, dy: (math.copysign(abs(dx) ** 0.36, dx), math.copysign(abs(dy) ** 0.75, dy))))
    loft(p, fr, 24, "Fretboard", W, True, True, "guitar", uv_scale=(0.5, 2.6))
    # fretboard front helper
    def fb_front(z):
        t = clamp((z - NECK_Z) / (NUT_Z - NECK_Z), 0, 1)
        return -0.0345 + 0.0022 * t
    # neck heel block
    extrude_poly(p, rrect(0.070, 0.085, 0.024), 0.038, "NeckWood", W, Matrix.Translation(Vector((0.006, -0.001, 0.185))), tag="guitar", bevel=0.005, bevel_rings=2, smooth=True)
    # headstock — double axe-blade
    hs = [(-0.025, 0.588), (0.025, 0.588), (0.034, 0.620), (0.056, 0.652), (0.083, 0.692), (0.094, 0.752), (0.080, 0.762), (0.054, 0.740),
          (0.030, 0.722), (0.008, 0.728), (-0.008, 0.728), (-0.030, 0.722), (-0.054, 0.740), (-0.080, 0.762), (-0.094, 0.752), (-0.083, 0.692),
          (-0.056, 0.652), (-0.034, 0.620)]
    hs_shift = [(x + 0.006, z) for x, z in hs]
    extrude_poly(p, hs_shift, 0.026, "Wood", W, Matrix.Translation(Vector((0, -0.002, 0))), tag="guitar", bevel=0.0055, bevel_rings=3, uv_scale=(2.5, 2.5), smooth=True, side_mat="WoodDark")
    # headstock cream binding
    tube(p, [Vector((x, -0.014, z)) for x, z in hs_shift] + [Vector((hs_shift[0][0], -0.014, hs_shift[0][1]))], 0.0022, 8, "CreamPlastic", W, tag="guitar", cap_start=False, cap_end=False)
    # truss cover
    extrude_poly(p, [(0.000, 0.606), (0.014, 0.632), (0.000, 0.660), (-0.014, 0.632)], 0.005, "BlackMetal", W, Matrix.Translation(Vector((0.006, -0.017, 0))), tag="guitar", smooth=True, bevel=0.0012, bevel_rings=1)
    # ---------------- nut
    box(p, (0.006, -0.0345, NUT_Z + 0.002), (0.050, 0.012, 0.006), "CreamPlastic", W, bevel=0.002, smooth=True)
    # ---------------- frets, markers
    for n in range(1, 20):
        z = NUT_Z - scale_len * (1 - 2 ** (-n / 12))
        if z < NECK_Z + 0.008:
            break
        w = lerp(0.0245, 0.0315, (z - NECK_Z) / (NUT_Z - NECK_Z))
        yy = fb_front(z) - 0.0008
        pts = [Vector((0.006 + w * q, yy - 0.0012 * (1 - q * q), z)) for q in [lerp(-1.0, 1.0, i / 10) for i in range(11)]]
        tube(p, pts, 0.00125, 6, "Fret", W, tag="guitar")
        if n in (3, 5, 7, 9, 12, 15, 17):
            if n == 12:
                offsets = (-0.010, 0.010)
            else:
                offsets = (0.0,)
            for ox in offsets:
                disc(p, Vector((0.006 + ox, fb_front(z + (scale_len * (1 - 2 ** (-(n + 0.5) / 12)) - 1 + 2 ** (-n / 12))) - 0.0006, z + 0.004)), Vector((0, -1, 0)), 0.0038, 0.0038, "CreamPlastic", W, 16, "guitar", rings=2)
    # side dot markers on top edge of fretboard
    for n in (3, 5, 7, 9, 12, 15, 17):
        z = NUT_Z - scale_len * (1 - 2 ** (-(n + .5) / 12))
        uv_sphere(p, (0.006, -0.030, z), (0.0018, 0.0012, 0.0018), "CreamPlastic", W, 8, 6, "guitar")
    # fretboard binding
    for sx in (-1, 1):
        pts = []
        for i in range(16):
            t = i / 15
            z = lerp(NECK_Z - 0.004, NUT_Z + 0.002, t)
            w = lerp(0.0310, 0.0240, t)
            pts.append(Vector((0.006 + sx * w, -0.0278 + 0.0022 * t, z)))
        tube(p, pts, 0.0016, 6, "CreamPlastic", W, tag="guitar")
    # ---------------- tuning machines: 3 per side (posts front, buttons on back/sides)
    tuner_pos = []
    for sgn in (-1, 1):
        for k, z in enumerate((0.640, 0.676, 0.712)):
            xx = 0.006 + sgn * (0.058 + 0.008 * k)
            # post
            c = Vector((xx, -0.028, z))
            tube(p, [c, c + Vector((0, -0.011, 0))], 0.0042, 14, "Chrome", W, tag="guitar")
            disc(p, c + Vector((0, -0.0115, 0)), Vector((0, -1, 0)), 0.0052, 0.0052, "Chrome", W, 16, "guitar", dome=0.001, rings=2)
            # gear housing on back/side
            box(p, (xx + sgn * 0.004, 0.013, z), (0.016, 0.008, 0.016), "Chrome", W, bevel=0.003, smooth=True)
            # button stem + cream tulip button
            tube(p, [Vector((xx + sgn * 0.006, 0.013, z)), Vector((xx + sgn * 0.020, 0.018, z))], 0.0022, 8, "Chrome", W, tag="guitar")
            uv_sphere(p, (xx + sgn * 0.027, 0.019, z), (0.0110, 0.0050, 0.0075), "CreamPlastic", W, 16, 10, "guitar",
                      rot=Matrix.Rotation(sgn * 0.25, 3, "Y"))
            tuner_pos.append((xx, z, sgn))
    # ---------------- six strings (bronze wound bass, steel treble) bridge -> nut -> tuner posts
    string_x = [0.006 + (k - 2.5) * 0.0086 for k in range(6)]
    radii = [0.00165, 0.00135, 0.00110, 0.00085, 0.00068, 0.00055]
    mats = ["StringBronze", "StringBronze", "StringBronze", "StringBronze", "StringSteel", "StringSteel"]
    for k in range(6):
        xb = string_x[k]
        # bridge to nut (straight slightly above fretboard)
        pts = []
        for i in range(17):
            t = i / 16
            z = lerp(bz - 0.002, NUT_Z + 0.004, t)
            yy = lerp(-0.0475, fb_front(z) - 0.0075, t) - 0.004 * math.sin(math.pi * t)
            pts.append(Vector((x := lerp((k - 2.5) * 0.0108, xb, min(1, t * 4)), yy, z)))
        tube(p, pts, radii[k], 8, mats[k], W, tag="guitar")
        # nut to tuner post
        sgn = -1 if k < 3 else 1
        # which tuner: bass side mapping
        idx = k if k < 3 else k - 3
        tx = 0.006 + sgn * (0.058 + 0.008 * idx)
        tz = (0.640, 0.676, 0.712)[idx]
        pts = [Vector((xb, fb_front(NUT_Z) - 0.0075, NUT_Z + 0.002)),
               Vector((lerp(xb, tx, .35), -0.044, lerp(NUT_Z, tz, .35) + 0.006)),
               Vector((lerp(xb, tx, .75), -0.040, lerp(NUT_Z, tz, .75) + 0.004)),
               Vector((tx, -0.036, tz))]
        tube(p, catmull(pts, 12), radii[k] * 0.95, 8, mats[k], W, tag="guitar")
        # wraps around post
        torus(p, (tx, -0.033, tz), 0.0052, radii[k] * 0.9, mats[k], W, normal=(0, 0, 1), major=14, minor=6, tag="guitar")
    # ---------------- decorative bat emblem inlay on lower blade (dark) and signature plate
    bat = [(-0.056, 0.0), (-0.035, 0.008), (-0.017, 0.022), (0.0, 0.012), (0.017, 0.022), (0.035, 0.008), (0.056, 0.0), (0.036, -0.010), (0.040, -0.022),
           (0.019, -0.014), (0.0, -0.026), (-0.019, -0.014), (-0.040, -0.022), (-0.036, -0.010)]
    bat = [(x * 0.95 + 0.010, z * 0.95 - 0.088) for x, z in bat]
    extrude_poly(p, list(reversed(bat)), 0.0038, "CreamPlastic", W, Matrix.Translation(Vector((0, -0.0315, 0))), tag="guitar", bevel=0.0011, bevel_rings=1, smooth=True)
    for ex in (-0.040, 0.060):
        uv_sphere(p, (ex, -0.0335, -0.088 + 0.000), 0.0019, "CrimsonPlastic", W, 8, 6, "guitar") if False else None
    # tiny red gems on bat emblem
    for gx in (-0.024, 0.044):
        uv_sphere(p, (gx, -0.0342, -0.094), (0.0022, 0.0014, 0.0022), "CrimsonPlastic", W, 10, 6, "guitar")
    return p


def build_guitar(M):
    lp = build_guitar_local()
    # transform local -> world
    lp.v = [G(v) for v in lp.v]
    lp.name = "Jay_Guitar"
    return lp


def build_strap():
    """Woven strap looping from top horn over the left shoulder around the back to the body pin.
    Built in armature space, weighted mostly to chest/prop."""
    part = Part("Jay_Strap")
    Wc = {"chest": 0.85, "spine": 0.15}
    upper = [G((-0.060, 0.0, 0.192)) + Vector((0, 0.030, 0)), G((-0.050, 0.0, 0.198)) + Vector((0, 0.030, 0))]
    # path in armature space
    ctrl = [Vector((0.052, -0.150, 1.405)),
            Vector((0.075, -0.133, 1.452)),
            Vector((0.112, -0.100, 1.492)),
            Vector((0.140, -0.055, 1.520)),
            Vector((0.150, 0.000, 1.530)),
            Vector((0.146, 0.050, 1.512)),
            Vector((0.120, 0.098, 1.470)),
            Vector((0.070, 0.125, 1.400)),
            Vector((0.025, 0.130, 1.310)),
            Vector((-0.005, 0.122, 1.200)),
            Vector((-0.020, 0.112, 1.090)),
            Vector((-0.022, 0.106, 1.000)),
            Vector((-0.012, 0.102, 0.945))]
    pts = catmull(ctrl, 64)
    # flattening hint: outward normal of torso approximated by pointing away from central axis
    radii = []
    for i in range(len(pts)):
        t = i / (len(pts) - 1)
        radii.append(0.0155 + 0.004 * math.sin(math.pi * t) ** 0.7)
    # Build tube with parallel transport starting upward hint; should stay roughly flat against torso
    # Custom loft along path with ring axes: across = tangent x normal_guess ; normal_guess radial from torso centre
    verts, faces, uvs = [], [], []
    NS = 12
    n = len(pts)
    rings = []
    prevx = None
    for i in range(n):
        if i == 0:
            tan = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tan = (pts[-1] - pts[-2]).normalized()
        else:
            tan = (pts[i + 1] - pts[i - 1]).normalized()
        # radial guess
        rad = Vector((pts[i].x * 1.0, (pts[i].y - 0.004) * 0.95, 0.0))
        if rad.length < 1e-4:
            rad = Vector((0, -1, 0))
        rad.normalize()
        # make normal perpendicular to tangent
        nrm = (rad - tan * rad.dot(tan))
        if nrm.length < 1e-4:
            nrm = Vector((0, 0, 1))
        nrm.normalize()
        across = tan.cross(nrm).normalized()
        if prevx is not None and across.dot(prevx) < 0:
            across = -across
        prevx = across
        rings.append((pts[i], across, nrm, radii[i]))
    for i, (c, ax, ny, r) in enumerate(rings):
        for j in range(NS):
            a = TAU * j / NS
            g = 1.0 + 0.04 * math.cos(2 * a)
            verts.append(c + ax * (r * g * math.cos(a)) + ny * (r * 0.16 * math.sin(a)))
    for i in range(n - 1):
        for j in range(NS):
            a = i * NS + j
            b = i * NS + (j + 1) % NS
            c = (i + 1) * NS + (j + 1) % NS
            d = (i + 1) * NS + j
            faces.append((a, b, c, d))
            uvs.append([(j / NS * 1.0, i / (n - 1) * 9.0), ((j + 1) / NS, i / (n - 1) * 9.0), ((j + 1) / NS, (i + 1) / (n - 1) * 9.0), (j / NS, (i + 1) / (n - 1) * 9.0)])
    # end caps
    verts.append(pts[0]); ci = len(verts) - 1
    for j in range(NS):
        faces.append((ci, (j + 1) % NS, j)); uvs.append([(0, 0)] * 3)
    verts.append(pts[-1]); ci = len(verts) - 1
    base = (n - 1) * NS
    for j in range(NS):
        faces.append((ci, base + j, base + (j + 1) % NS)); uvs.append([(0, 1)] * 3)
    def wstrap(p):
        # ends near guitar keep closer to prop
        d0 = (p - pts[0]).length
        d1 = (p - pts[-1]).length
        a = clamp(min(d0, d1) / 0.07)
        return {"chest": 0.85 * a + 0.05, "spine": 0.15 * a, "prop_guitar": 1 - a * 0.95} if a < 1 else Wc
    part.add(verts, faces, "Strap", wstrap, uvs, "strap")
    # metal rings/buckles at both ends and adjuster
    for idx in (1, 62):
        c = pts[idx]
        tan = (pts[idx + 1] - pts[idx - 1]).normalized()
        torus(part, c, 0.018, 0.0022, "Chrome", {"chest": .6, "prop_guitar": .4}, normal=tan, major=22, minor=7, tag="strap")
    return part
