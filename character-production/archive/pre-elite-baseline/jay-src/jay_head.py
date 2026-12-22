"""Head, face features, hair and neck for Jay / Marshall Lee."""
from __future__ import annotations
import math
from mathutils import Vector, Matrix, Quaternion
from geolib import (Part, V, TAU, lerp, clamp, smoothstep, gauss, catmull, bezier, loft, tube, uv_sphere,
                    torus, disc, frame_from_dir)

# ----------------------------------------------------------------------------
# Head profile: (z, half-width rx, half-depth ry, centre-y cy)
# ----------------------------------------------------------------------------
PROFILE = [
    (1.5820, 0.0070, 0.0160, -0.0240),
    (1.5845, 0.0170, 0.0300, -0.0260),
    (1.5900, 0.0280, 0.0430, -0.0220),
    (1.5980, 0.0380, 0.0545, -0.0165),
    (1.6100, 0.0490, 0.0660, -0.0090),
    (1.6260, 0.0590, 0.0770, -0.0030),
    (1.6460, 0.0665, 0.0855, 0.0015),
    (1.6660, 0.0715, 0.0900, 0.0040),
    (1.6860, 0.0748, 0.0925, 0.0060),
    (1.7050, 0.0768, 0.0938, 0.0072),
    (1.7260, 0.0778, 0.0942, 0.0080),
    (1.7480, 0.0776, 0.0938, 0.0090),
    (1.7700, 0.0752, 0.0912, 0.0105),
    (1.7920, 0.0675, 0.0840, 0.0120),
    (1.8080, 0.0520, 0.0690, 0.0135),
    (1.8190, 0.0300, 0.0440, 0.0145),
    (1.8260, 0.0060, 0.0090, 0.0150),
]
PROFILE = [(r[0], r[1] * 1.075, r[2], r[3]) for r in PROFILE]
P = [Vector((r[0], r[1], r[2], r[3])) for r in PROFILE]
EX, EY, EZ = 0.0322, -0.0725, 1.6932       # eye centre
ER = 0.0128                                # eyeball radius
MZ = 1.6222                                # mouth centre z
MW = 0.0248                                # mouth half width
JAW_PIVOT = Vector((0.0, 0.018, 1.690))


def prof(z):
    z = clamp(z, PROFILE[0][0], PROFILE[-1][0])
    for i in range(len(PROFILE) - 1):
        if z <= PROFILE[i + 1][0]:
            t = (z - PROFILE[i][0]) / (PROFILE[i + 1][0] - PROFILE[i][0])
            t2 = t * t * (3 - 2 * t)
            a, b = PROFILE[i], PROFILE[i + 1]
            return (lerp(a[1], b[1], t2), lerp(a[2], b[2], t2), lerp(a[3], b[3], t2))
    return PROFILE[-1][1:]


def superpt(z, theta, grow=0.0):
    """Base head point at height z, angle theta (0 = front -Y)."""
    rx, ry, cy = prof(z)
    rx += grow
    ry += grow
    sx, cx = math.sin(theta), math.cos(theta)
    x = rx * math.copysign(abs(sx) ** 0.86, sx)
    c = abs(cx) ** 0.92
    y = cy - ry * math.copysign(c, cx)
    return Vector((x, y, z))


def surface_y(x, z):
    """Approximate front surface y of the head at (x, z)."""
    rx, ry, cy = prof(z)
    t = clamp(abs(x) / rx, 0.0, 0.9995)
    s = t ** (1 / 0.86)
    c = math.sqrt(max(0.0, 1 - s * s))
    y = cy - ry * (c ** 0.92)
    return y


def nose_bump(x, z):
    """Forward protrusion (-Y) and lateral shift of the sculpted nose."""
    ax = abs(x)
    if z < 1.624:
        return 0.0
    # height profile along bridge to tip
    if z < 1.638:
        h = lerp(0.0, 0.0310, smoothstep(1.624, 1.641, z))
    elif z < 1.649:
        h = 0.0310 + 0.0040 * gauss(z, 1.645, 0.0045)
    elif z < 1.668:
        h = lerp(0.0310, 0.0165, smoothstep(1.649, 1.668, z))
    elif z < 1.700:
        h = lerp(0.0150, 0.0075, smoothstep(1.668, 1.700, z))
    else:
        h = lerp(0.0075, 0.0010, smoothstep(1.700, 1.735, z))
    sw = lerp(0.0088, 0.0066, smoothstep(1.640, 1.715, z))
    ridge = h * gauss(x, 0.0, sw)
    # tip ball + alar wings
    tip = 0.0042 * gauss(ax, 0.0, 0.0088) * gauss(z, 1.6445, 0.0058)
    alar = 0.0072 * gauss(ax, 0.0132, 0.0054) * gauss(z, 1.6385, 0.0052)
    col = 0.0038 * gauss(ax, 0.0055, 0.0036) * gauss(z, 1.6315, 0.0038)
    return ridge + tip + alar + col


def face_disp(x, y, z):
    """Vector displacement applied to base head coordinates."""
    dx, dy, dz = 0.0, 0.0, 0.0
    rx, ry, cy = prof(z)
    front = clamp((cy - y) / max(ry, 1e-5), 0.0, 1.0)
    fw = smoothstep(0.08, 0.5, front)
    ax = abs(x)
    s = -1.0 if x < 0 else 1.0
    # nose
    nb = nose_bump(x, z) * fw
    dy -= nb
    # alar flare outward
    dx += s * 0.0034 * gauss(ax, 0.0138, 0.0054) * gauss(z, 1.6395, 0.0052) * fw
    # brow ridge
    brow = 0.0052 * gauss(z, 1.7180, 0.0075) * smoothstep(0.006, 0.022, ax) * (1 - smoothstep(0.050, 0.072, ax))
    glab = 0.0022 * gauss(ax, 0.0, 0.010) * gauss(z, 1.715, 0.010)
    dy -= (brow + glab) * fw
    # eye socket depression + orbital rim
    socket = -0.0062 * gauss(ax, 0.0322, 0.0165) * gauss(z, 1.6935, 0.0100)
    rim = 0.0018 * gauss(ax, 0.046, 0.012) * gauss(z, 1.707, 0.007)
    dy -= (socket + rim) * fw
    dz += 0.0010 * gauss(ax, 0.032, 0.015) * gauss(z, 1.681, 0.004) * fw
    # cheekbones / apples
    cheek = 0.0036 * gauss(ax, 0.050, 0.017) * gauss(z, 1.670, 0.012)
    dy -= cheek * fw
    dx += s * 0.0022 * gauss(ax, 0.057, 0.014) * gauss(z, 1.670, 0.014) * fw
    apple = 0.0032 * gauss(ax, 0.036, 0.016) * gauss(z, 1.646, 0.014)
    dy -= apple * fw
    # muzzle / mouth mound
    mound = 0.0068 * gauss(x, 0.0, 0.028) * gauss(z, 1.6215, 0.0145)
    dy -= mound * fw
    dx += s * 0.0030 * gauss(ax, 0.030, 0.012) * gauss(z, 1.620, 0.012) * fw
    # philtrum groove
    dy += 0.0016 * gauss(x, 0.0, 0.0032) * gauss(z, 1.6345, 0.0045) * fw
    # chin
    chin = 0.0058 * gauss(x, 0.0, 0.019) * gauss(z, 1.6010, 0.0115)
    dy -= chin * fw
    dz -= 0.0015 * gauss(x, 0.0, 0.022) * gauss(z, 1.588, 0.008) * fw
    # subtle jaw corner definition
    dy -= 0.0016 * gauss(ax, 0.052, 0.012) * gauss(z, 1.630, 0.016) * fw
    # temples hollow
    dx -= s * 0.0015 * gauss(ax, 0.073, 0.010) * gauss(z, 1.728, 0.022) * fw
    # nasolabial softness
    dy += 0.0010 * gauss(ax, 0.027, 0.006) * gauss(z, 1.637, 0.011) * fw
    return dx, dy, dz


def head_point(z, theta, grow=0.0):
    p = superpt(z, theta, grow)
    dx, dy, dz = face_disp(p.x, p.y, p.z)
    return Vector((p.x + dx, p.y + dy, p.z + dz))


# ----------------------------------------------------------------------------
# Face (shape-keyed) object
# ----------------------------------------------------------------------------
def build_face(M):
    part = Part("Jay_Face")
    W = {"head": 1.0}
    # ---- skull / face loft
    NZ, NS = 62, 68
    zs = [lerp(PROFILE[0][0], PROFILE[-1][0], i / (NZ - 1)) for i in range(NZ)]
    # concentrate rings around nose / lips / eyes
    verts, uvs = [], []
    for i, z in enumerate(zs):
        for j in range(NS):
            th = TAU * j / NS
            verts.append(head_point(z, th))
    faces = []
    for i in range(NZ - 1):
        for j in range(NS):
            a = i * NS + j
            b = i * NS + (j + 1) % NS
            c = (i + 1) * NS + (j + 1) % NS
            d = (i + 1) * NS + j
            faces.append((a, b, c, d))
    part.add(verts, faces, "Skin", W, None, "face")
    # UVs for head: cylindrical, skin tile ~ 3 repeats
    base_head_face_start = 0

    # ---- ears
    for s, side in ((1, "L"), (-1, "R")):
        tag = "ear." + side
        c = Vector((s * 0.0765, 0.011, 1.688))
        # outer ear body: vertically elongated ellipsoid, flattened in x
        uv_sphere(part, c, (0.0110, 0.0185, 0.0300), "Skin", W, 20, 14, tag,
                  rot=Matrix.Rotation(s * -0.30, 3, "Z") @ Matrix.Rotation(s * 0.12, 3, "X"))
        # helix rim (C shaped torus arc)
        helix_pts = []
        for k in range(19):
            a = math.radians(35 + k * (290 / 18))
            helix_pts.append(c + Vector((s * 0.0082, -0.0015 + 0.0165 * math.cos(a) * 0.94, 0.0285 * math.sin(a))))
        tube(part, helix_pts, [0.0030 + 0.0012 * math.sin(math.pi * k / 18) for k in range(19)], 10, "Skin", W, tag=tag)
        # antihelix
        anti = []
        for k in range(12):
            a = math.radians(70 + k * (225 / 11))
            anti.append(c + Vector((s * 0.0112, 0.001 + 0.0095 * math.cos(a), 0.0180 * math.sin(a))))
        tube(part, anti, 0.0022, 8, "Skin", W, tag=tag)
        # concha shadow recess
        uv_sphere(part, c + Vector((s * 0.0102, -0.0030, -0.0015)), (0.0030, 0.0080, 0.0135), "SkinEar", W, 14, 10, tag)
        # tragus
        uv_sphere(part, c + Vector((s * 0.0100, -0.0120, -0.0035)), (0.0042, 0.0050, 0.0075), "Skin", W, 12, 8, tag)
        # earlobe
        uv_sphere(part, c + Vector((s * 0.0070, -0.0030, -0.0250)), (0.0058, 0.0082, 0.0090), "Skin", W, 12, 8, tag)
        # silver hoop earring + tiny stud
        torus(part, c + Vector((s * 0.0135, -0.0050, -0.0345)), 0.0062, 0.00125, "Silver", W,
              normal=Vector((s * 0.25, 1, 0.05)), major=28, minor=8, tag="earring." + side)
        uv_sphere(part, c + Vector((s * 0.0118, -0.0075, -0.0280)), (0.0024, 0.0024, 0.0024), "Silver", W, 10, 8, "earring." + side)
        # second small hoop higher on helix
        torus(part, c + Vector((s * 0.0125, 0.001, 0.006)), 0.0038, 0.0009, "Silver", W,
              normal=Vector((s * 0.3, 1, 0.05)), major=22, minor=7, tag="earring." + side)

    # ---- eyes
    for s, side in ((1, "L"), (-1, "R")):
        ec = Vector((s * EX, EY, EZ))
        et = "eye." + side
        R = ER
        # sclera (slightly compressed along view axis)
        uv_sphere(part, ec, (R, R * 1.02, R), "EyeWhite", W, 24, 14, et)
        # iris: dome built from concentric rings facing front, offset slightly outward for saccade rest
        gaze = Vector((s * 0.07, -1.0, -0.02)).normalized()

        def eye_disc(center, normal, rx, ry, rings, mat, dome, tag, sides=32):
            n = Vector(normal).normalized()
            x, y = frame_from_dir(n, Vector((0, 0, 1)))
            vv = []
            for i in range(rings + 1):
                rr = i / rings
                for j in range(sides):
                    a = TAU * j / sides
                    vv.append(Vector(center) + x * (rx * rr * math.cos(a)) + y * (ry * rr * math.sin(a)) + n * (dome * (1 - rr * rr)))
            ff = []
            for i in range(rings):
                for j in range(sides):
                    a = i * sides + j
                    b = i * sides + (j + 1) % sides
                    c = (i + 1) * sides + (j + 1) % sides
                    d = (i + 1) * sides + j
                    if i == 0:
                        ff.append((a, d, c))
                    else:
                        ff.append((a, b, c, d))
            part.add(vv, ff, mat, W, None, tag)

        surf_c = ec + gaze * (R * 1.03 + 0.0017)
        eye_disc(surf_c, gaze, R * 0.50, R * 0.50, 5, "Iris", 0.0018, et)
        eye_disc(surf_c + gaze * 0.0016, gaze, R * 0.39, R * 0.39, 4, "IrisInner", 0.0013, et)
        eye_disc(surf_c + gaze * 0.0027, gaze, R * 0.235, R * 0.235, 3, "Pupil", 0.0005, et)
        # catch lights: small crisp emissive discs
        hx, hy = frame_from_dir(gaze, Vector((0, 0, 1)))
        hl = surf_c + gaze * 0.0030 + hx * (-s * 0.0032) + hy * 0.0036
        eye_disc(hl, gaze, 0.00155, 0.00155, 2, "Highlight", 0.0002, et, sides=14)
        hl2 = surf_c + gaze * 0.0030 + hx * (s * 0.0036) + hy * (-0.0032)
        eye_disc(hl2, gaze, 0.00065, 0.00065, 1, "Highlight", 0.0001, et, sides=10)

        # eyelids
        def lid_point(t, upper):
            # t in [-1,1], inner -> outer
            xi = s * (-1.0)  # inner corner direction (toward nose)
            dx = s * (t * 0.0152 + 0.0008)  # outer corner further out
            if upper:
                h = 0.0088 * ((1 - t * t) ** 0.58) * (1.0 - 0.15 * t) + 0.0005
                zoff = h + 0.0011 * t
            else:
                h = 0.0044 * ((1 - t * t) ** 0.68) + 0.0002
                zoff = -h + 0.0013 * t
            px = s * EX + dx
            pz = EZ + zoff
            # sit on the eyeball sphere front
            rr2 = R * R - dx * dx - zoff * zoff
            py = EY - math.sqrt(max(rr2, 1e-8)) - 0.0007
            return Vector((px, py, pz))

        for upper in (True, False):
            pts = [lid_point(-0.985 + 1.97 * k / 27, upper) for k in range(28)]
            # skin fold above upper lid / under lower lid
            for fold, (r0, offz, mat, tag) in enumerate([
                (0.0026 if upper else 0.0016, 0.0, "Skin", ("lidU." if upper else "lidL.") + side),
                (0.0011, 0.0019 if upper else -0.0014, "Skin", ("lidFoldU." if upper else "lidFoldL.") + side),
            ]):
                pp = []
                for k, q in enumerate(pts):
                    t = -0.985 + 1.97 * k / 27
                    taper = 0.35 + 0.65 * math.sin(math.pi * k / 27) ** 0.45
                    q2 = q + Vector((0, -offz if fold == 0 else -0.0004, offz * (0.85 if fold == 0 else 1.0)))
                    pp.append(q2)
                rr = [r0 * (0.35 + 0.65 * math.sin(math.pi * k / 27) ** 0.42) for k in range(28)]
                tube(part, pp, rr, 10, mat, W, tag=tag)
            if upper:
                # lash line: thin black strip riding the upper rim, thicker toward outer corner
                lp = []
                for k in range(22):
                    t = -0.25 + 1.22 * k / 21
                    q = lid_point(min(t, 0.995), True) + Vector((0, -0.0022, 0.0004))
                    q.z -= 0.0006 * gauss(t, 0.3, 0.7)
                    lp.append(q)
                # wing flick at outer end
                for k in range(4):
                    f = k / 3
                    lp.append(lp[-1] + Vector((s * 0.0020 * f, -0.0002 * f, 0.0010 * f)))
                rr = [0.00035 + 0.00105 * math.sin(math.pi * min(1.0, k / 21 * 0.92)) ** 0.5 for k in range(22)] + [0.0008, 0.0006, 0.0004, 0.00015]
                tube(part, lp, rr, 8, "Lash", W, tag="lash." + side)
                # extra tiny lash spikes
                for k in (6, 9, 12, 15, 18):
                    t = -0.25 + 1.22 * k / 21
                    q = lid_point(min(t, 0.995), True) + Vector((0, -0.0018, 0.0006))
                    tip = q + Vector((s * (0.0016 + 0.0006 * k / 18), -0.0022, 0.0020 + 0.0006 * k / 18))
                    tube(part, [q, q.lerp(tip, .5) + Vector((0, -.0004, .0002)), tip], [0.00062, 0.00045, 0.00012], 6, "Lash", W, tag="lash." + side)
            if not upper:
                # thin lower lash hint on outer 45%
                lp = []
                for k in range(12):
                    t = 0.05 + 0.92 * k / 11
                    q = lid_point(min(t, 0.985), False) + Vector((0, -0.0015, -0.0005))
                    lp.append(q)
                rr = [0.00025 + 0.00045 * math.sin(math.pi * k / 11) ** 0.7 for k in range(12)]
                tube(part, lp, rr, 6, "Lash", W, tag="lashL." + side)

        # ---- eyebrows: layered strand tubes + soft core ribbon
        bt = "brow." + side
        # centre-line from inner (near nose) to outer tail
        ctrl = [(0.0130, 1.7205), (0.0205, 1.7248), (0.0300, 1.7272), (0.0410, 1.7262), (0.0510, 1.7208), (0.0602, 1.7135)]
        # inner->outer x sign
        def brow_pos(t):
            # t 0..1
            tt = t * (len(ctrl) - 1)
            k = min(int(tt), len(ctrl) - 2)
            f = tt - k
            f2 = f * f * (3 - 2 * f)
            bx = lerp(ctrl[k][0], ctrl[k + 1][0], f2)
            bz = lerp(ctrl[k][1], ctrl[k + 1][1], f2)
            bz += 0.0016 * gauss(bx, 0.014, 0.005)  # inner start slightly raised
            by = surface_y(bx, bz) - 0.0046 - 0.0008 * math.sin(math.pi * t)
            return Vector((s * bx, by, bz))

        for strand in range(16):
            f = strand / 15.0
            # each strand covers subset of brow with offset thickness
            off = (f - 0.5) * 0.0052
            thick = 0.00125 * (1 - 0.45 * abs(f - 0.5) * 2) + 0.0002
            pts = []
            n = 12
            for i in range(n):
                t = i / (n - 1)
                base = brow_pos(t)
                # vertical offset within brow, tapering at both ends
                taper = smoothstep(0.0, 0.14, t) * (1 - smoothstep(0.78, 1.0, t))
                # strands curve toward the tail
                shift = off * (0.35 + 0.65 * (1 - t) ** 0.6)
                z = base.z + shift * taper
                x = base.x
                y = surface_y(x, z) - 0.0047 - 0.0006 * math.sin(math.pi * t) - 0.0004 * (1 - abs(f - .5) * 2)
                pts.append(Vector((x, y, z)))
            rr = [thick * (0.35 + 0.65 * math.sin(math.pi * (i / (n - 1))) ** 0.45) for i in range(n)]
            tube(part, pts, rr, 6, "Brow", W, tag=bt, aspect=0.55)
        # soft brow underlay
        core = [brow_pos(i / 18) + Vector((0, 0.0002, 0)) for i in range(19)]
        rr = [0.0019 * (0.4 + 0.6 * max(0.0, math.sin(math.pi * i / 18)) ** 0.5) for i in range(19)]
        tube(part, core, rr, 8, "Brow", W, tag=bt, aspect=0.42)

    # ---- mouth interior (dark cavity)
    uv_sphere(part, (0.0, -0.0830, MZ - 0.0006), (0.0225, 0.0125, 0.0115), "LipLine", W, 20, 12, "mouthInner")

    # ---- lips
    def lip_ring_x(x, upper):
        s = clamp(abs(x) / MW, 0.0, 1.0)
        env = (1 - s * s) ** 0.55
        if upper:
            zc = 1.6263 + 0.0010 * gauss(abs(x), 0.0068, 0.0055) - 0.0030 * (s ** 2.2)
            hh = 0.00410 * env + 0.00030
            dep = 0.0080 * env + 0.0006
            bow = 0.0010 * gauss(abs(x), 0.0068, 0.0050) * (1 - s)
            zc += 0.0006 * bow
        else:
            zc = 1.6200 - 0.0009 * (s ** 2.0)
            hh = 0.00520 * env + 0.00032
            dep = 0.0082 * env + 0.0006
        ysurf = surface_y(x, zc + (0.003 if upper else -0.003)) - 0.0015 * (1 - s * s)
        yc = ysurf - 0.0064
        return Vector((x, yc, zc)), dep, hh

    for upper, mat, tag in ((True, "Lips", "lipU"), (False, "Lips", "lipL")):
        rings = []
        n = 30
        for i in range(n):
            t = i / (n - 1)
            x = (-1 + 2 * t) * MW
            # smooth ends slightly beyond
            c, dep, hh = lip_ring_x(x, upper)
            if i == 0 or i == n - 1:
                dep *= 0.25
                hh *= 0.35
            rings.append(dict(c=c, x=Vector((0, 1, 0)), y=Vector((0, 0, 1)), rx=dep, ry=hh))
        loft(part, rings, 18, mat, W, True, True, tag, uv_scale=(1, 1))
        # fuller lower-lip highlight roll
        if not upper:
            pts = []
            for i in range(15):
                t = i / 14
                x = (-0.82 + 1.64 * t) * MW
                c, dep, hh = lip_ring_x(x, upper)
                pts.append(Vector((x, c.y - dep * 0.74, c.z - hh * 0.05)))
            rr = [0.00145 * max(0.0, math.sin(math.pi * i / 14)) ** 0.5 + 0.00035 for i in range(15)]
            tube(part, pts, rr, 8, "Lips", W, tag="lipL", aspect=0.5)
    # mouth line / crease
    pts = []
    for i in range(33):
        t = i / 32
        x = (-1 + 2 * t) * (MW + 0.0008)
        s = abs(x) / MW
        z = MZ - 0.00115 * (s ** 2.3) + 0.00075 * smoothstep(0.72, 1.02, s)
        y = surface_y(x, z) - 0.0072 * (1 - min(1, s) ** 2) ** 0.35 - 0.0050
        pts.append(Vector((x, y, z)))
    rr = [0.00042 + 0.00055 * (1 - (i / 32) ** 2) ** 0.5 for i in range(33)]
    tube(part, pts, rr, 8, "LipLine", W, tag="lipLine", aspect=0.8)
    # mouth corner accents
    for s in (1, -1):
        c = Vector((s * (MW + 0.0012), surface_y(s * MW, 1.622) - 0.0074, MZ + 0.0006))
        uv_sphere(part, c, (0.0022, 0.0018, 0.0016), "LipLine", W, 10, 8, "lipLine")

    # ---- small subtle fang hints peeking under upper lip
    for s in (1, -1):
        bx = s * 0.0158
        by = surface_y(bx, 1.6215) - 0.0142
        pts = [Vector((bx, by, 1.6236)), Vector((bx + s * 0.0002, by - 0.0005, 1.6226)), Vector((bx + s * 0.0003, by - 0.0002, 1.6194))]
        tube(part, pts, [0.00135, 0.00110, 0.00012], 8, "Fang", W, tag="fang", aspect=0.8)
        uv_sphere(part, (bx, by + 0.0003, 1.6252), (0.0017, 0.0011, 0.0015), "Fang", W, 10, 6, "fang")

    # ---- beauty mark / tiny mole under right eye (distinctive human detail)
    mx, mzz = -0.046, 1.6785
    uv_sphere(part, (mx, surface_y(mx, mzz) - 0.0008, mzz), (0.00105, 0.0006, 0.00095), "Brow", W, 10, 6, "face")

    return part


# ----------------------------------------------------------------------------
# Shape keys
# ----------------------------------------------------------------------------
KEY_NAMES = ["blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide",
             "mouthRound", "mouthPucker", "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight",
             "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U", "viseme_rest", "lookUp", "lookDown"]


def key_deform(part, key):
    """Return list of displaced coordinates for the face part for a named key."""
    out = []
    # defaults
    lidU = 0.0; lidL = 0.0; brow_up = 0.0; brow_down = 0.0; brow_sad = 0.0; brow_angry = 0.0
    eye_rz = 0.0; eye_rx = 0.0
    happy_cheek = 0.0
    P = dict(jaw=0.0, wide=1.0, protrude=0.0, corner_up=0.0, corners_out=0.0, upper_up=0.0, lower_down=0.0,
             smile_cheek=0.0, roundness=0.0)
    if key == "blink":
        lidU = 1.0; lidL = 1.0; brow_up = -0.0008
    elif key == "happy":
        lidU = 0.35; lidL = 0.35; brow_up = 0.0012; happy_cheek = 1.0
        P.update(corner_up=0.0038, corners_out=0.0018, wide=1.035, smile_cheek=1.0)
    elif key == "sad":
        lidU = -0.15; brow_sad = 1.0; happy_cheek = -0.2
        P.update(corner_up=-0.0042, corners_out=-0.0010, wide=0.985)
    elif key == "angry":
        lidU = -0.25; lidL = -0.1; brow_angry = 1.0; happy_cheek = 0.15
        P.update(corner_up=-0.0022, corners_out=-0.0012, wide=0.975, jaw=0.025)
    elif key == "surprised":
        lidU = 0.6; brow_up = 0.0060
        P.update(jaw=0.135, upper_up=0.0038, lower_down=0.0058, wide=0.95, roundness=0.5)
    elif key == "smile":
        happy_cheek = 0.7
        P.update(corner_up=0.0042, corners_out=0.0022, wide=1.05, smile_cheek=1.0)
    elif key == "frown":
        P.update(corner_up=-0.0040, corners_out=-0.0008, wide=0.975)
    elif key == "jawOpen":
        P.update(jaw=0.225, upper_up=0.0010, lower_down=0.0022, wide=0.96)
    elif key == "mouthWide":
        P.update(wide=1.19, corners_out=0.0012, corner_up=0.0008)
    elif key == "mouthRound":
        P.update(wide=0.74, protrude=0.0032, upper_up=0.0014, lower_down=0.0016)
    elif key == "mouthPucker":
        P.update(wide=0.62, protrude=0.0068, upper_up=0.0009, lower_down=0.0010)
    elif key == "mouthSmile":
        P.update(corner_up=0.0042, corners_out=0.0022, wide=1.05, smile_cheek=1.0)
    elif key == "eyebrowsUp":
        brow_up = 0.0055
    elif key == "eyebrowsDown":
        brow_down = 0.0048; brow_angry = 0.5; lidU = -0.1
    elif key == "eyesLeft":
        eye_rz = 0.30
    elif key == "eyesRight":
        eye_rz = -0.30
    elif key == "lookUp":
        eye_rx = -0.26
    elif key == "lookDown":
        eye_rx = 0.24
    elif key == "viseme_AA":
        P.update(jaw=0.155, wide=1.01, upper_up=0.0028, lower_down=0.0042, corner_up=0.0006)
    elif key == "viseme_E":
        P.update(jaw=0.065, wide=1.12, upper_up=0.0016, lower_down=0.0022)
    elif key == "viseme_I":
        P.update(jaw=0.030, wide=1.16, upper_up=0.0008, lower_down=0.0009)
    elif key == "viseme_O":
        P.update(jaw=0.160, wide=0.73, protrude=0.0042, upper_up=0.0012, lower_down=0.0032, roundness=0.8)
    elif key == "viseme_U":
        P.update(jaw=0.060, wide=0.62, protrude=0.0080, upper_up=0.0005, lower_down=0.0012, roundness=0.8)
    elif key == "viseme_rest":
        pass
    jaw = P["jaw"]; wide = P["wide"]; protrude = P["protrude"]; c_up = P["corner_up"]; c_out = P["corners_out"]
    for p, tag in zip(part.v, part.tags):
        x, y, z = p.x, p.y, p.z
        dx = dy = dz = 0.0
        # ---------------- eyes / lids / lashes
        if tag.startswith("eye."):
            side = 1.0 if tag.endswith(".L") else -1.0
            ec = Vector((side * EX, EY, EZ))
            q = p - ec
            if eye_rz:
                a = eye_rz
                qx = q.x * math.cos(a) - q.y * math.sin(a)
                qy = q.x * math.sin(a) + q.y * math.cos(a)
                q = Vector((qx, qy, q.z))
            if eye_rx:
                a = eye_rx
                qy = q.y * math.cos(a) - q.z * math.sin(a)
                qz = q.y * math.sin(a) + q.z * math.cos(a)
                q = Vector((q.x, qy, qz))
            p2 = ec + q
            out.append(p2)
            continue
        if tag.startswith("lidU.") or tag.startswith("lidFoldU.") or tag.startswith("lash."):
            side = 1.0 if tag.endswith(".L") else -1.0
            # -1 = closed (down), + = wide (up)
            q = lidU
            if q > 0:
                dz += 0.0026 * q * gauss(x, side * EX, 0.013)
            else:
                closed = -q
                # move upper lid rim down toward lid crease line
                tgt_z = EZ - 0.0018
                w = 1.0 if tag.startswith("lash.") else (0.92 if tag.startswith("lidU.") else 0.55)
                dz += (tgt_z - z) * w * closed
                dy += 0.0009 * closed
                dx += side * 0.0004 * closed
        if tag.startswith("lidL.") or tag.startswith("lidFoldL."):
            side = 1.0 if tag.endswith(".L") else -1.0
            if lidL > 0.05:
                tgt_z = EZ - 0.0018
                w = 0.72 if tag.startswith("lidL.") else 0.35
                dz += (tgt_z - z) * w * lidL
                dy += 0.0005 * lidL
            elif lidL < -0.05:
                dz += 0.0013 * lidL * gauss(x, side * EX, 0.012)
        # ---------------- brows
        if tag.startswith("brow.") or tag == "forehead":
            side = 1.0 if tag.endswith(".L") else -1.0
            ax = abs(x)
            if brow_up:
                dz += brow_up * (0.8 + 0.2 * gauss(ax, 0.035, 0.025))
                dy -= 0.0008 * brow_up / 0.0055
            if brow_down:
                dz -= brow_down * (0.72 + 0.28 * gauss(ax, 0.030, 0.022))
                dy -= 0.0006
                dx -= side * 0.0010 * gauss(ax, 0.022, 0.015)
            if brow_sad:
                dz += 0.0048 * gauss(ax, 0.013, 0.008) - 0.0014 * smoothstep(0.034, 0.060, ax)
                dx -= side * 0.0008 * gauss(ax, 0.015, 0.01)
            if brow_angry:
                dz -= 0.0046 * gauss(ax, 0.014, 0.009) + 0.0006 * smoothstep(0.036, 0.06, ax)
                dx -= side * 0.0014 * gauss(ax, 0.016, 0.010)
                dy -= 0.0007 * gauss(ax, 0.03, 0.03)
        # ---------------- forehead skin response to brows
        if tag == "face" and (brow_up or brow_down or brow_sad or brow_angry):
            ax = abs(x)
            if z > 1.700 and z < 1.775 and y < -0.02:
                m = gauss(z, 1.730, 0.016)
                dz += (brow_up * 0.35 - brow_down * 0.25 + 0.0012 * brow_sad) * m * gauss(ax, 0.03, 0.035)
        # ---------------- mouth & jaw
        mouth_tags = ("lipU", "lipL", "lipLine", "fang", "mouthInner")
        is_mouth = tag in mouth_tags
        is_sk = tag == "face"
        if is_sk or is_mouth:
            s = clamp(abs(x) / 0.026, 0.0, 1.6)
            env = (1 - clamp(s, 0, 1) ** 2) if s < 1 else 0.0
            if is_mouth:
                if tag == "mouthInner":
                    dz += -0.0018 + jaw * 0.045
                else:
                    # widen / narrow around centre
                    dx += x * (wide - 1.0) * (0.6 + 0.4 * env)
                    dx += (1.0 if x >= 0 else -1.0) * c_out * (s ** 1.6)
                    dz += c_up * (s ** 2.1)
                    dz += protrude * 0.35 * env * -1.0 * 0  # keep z
                    if tag == "lipU" or tag == "fang":
                        dz += P["upper_up"] * env
                    if tag == "lipL":
                        dz += -P["lower_down"] * env
                    dy += -protrude * env
                    # jaw rotation applied fully to lower lip, partially to line
                    if jaw and tag == "lipL":
                        q = p - JAW_PIVOT
                        a = jaw * 0.55
                        dz += q.y * math.sin(a) + q.z * (math.cos(a) - 1)
                        dy += q.y * (math.cos(a) - 1) - q.z * math.sin(a)
                    if jaw and tag == "lipLine":
                        q = p - JAW_PIVOT
                        a = jaw * 0.22
                        dz += q.y * math.sin(a) + q.z * (math.cos(a) - 1)
                        dy += q.y * (math.cos(a) - 1) - q.z * math.sin(a)
            if is_sk:
                # mouth-adjacent skin response
                mm = gauss(x, 0.0, 0.026) * gauss(z, MZ + 0.002, 0.017)
                dx += x * (wide - 1.0) * 0.55 * mm
                dx += (1.0 if x >= 0 else -1.0) * c_out * mm * (s ** 1.6) * 0.6
                dz += c_up * (s ** 2.1) * mm * 0.8
                dz += -protrude * 0.55 * mm
                dy += -protrude * 0.55 * mm
                if P["smile_cheek"] or happy_cheek:
                    hc = (P["smile_cheek"] + happy_cheek * 0.35)
                    dz += 0.0026 * hc * gauss(abs(x), 0.036, 0.018) * gauss(z, 1.652, 0.014)
                    dy -= 0.0012 * hc * gauss(abs(x), 0.036, 0.016) * gauss(z, 1.652, 0.014)
                if jaw and z < 1.672 and y < 0.02:
                    fall = smoothstep(1.672, 1.600, z)
                    # restrict to face/front
                    a = jaw * fall
                    q = p - JAW_PIVOT
                    qy = q.y * math.cos(a) - q.z * math.sin(a)
                    qz = q.y * math.sin(a) + q.z * math.cos(a)
                    dy += qy - q.y
                    dz += qz - q.z
                    dx += (x * (wide - 1.0)) * fall * 0.45
                if P["roundness"]:
                    rr = P["roundness"]
                    ring = gauss(x, 0.0, 0.03) * gauss(z, MZ, 0.015)
                    dy -= 0.0022 * rr * ring
        out.append(Vector((p.x + dx, p.y + dy, p.z + dz)))
    return out


def add_shape_keys(ob, part):
    ob.shape_key_add(name="Basis", from_mix=False)
    for k in KEY_NAMES:
        sk = ob.shape_key_add(name=k, from_mix=False)
        co = key_deform(part, k)
        flat = [0.0] * (len(co) * 3)
        for i, p in enumerate(co):
            flat[3 * i] = p.x
            flat[3 * i + 1] = p.y
            flat[3 * i + 2] = p.z
        sk.data.foreach_set("co", flat)
        sk.value = 0.0


# ----------------------------------------------------------------------------
# Hair: dark parted curtain with layered locks
# ----------------------------------------------------------------------------
def scalp(theta, elev, grow=0.0):
    """Point on an ellipsoid approximating the skull. theta=0 front, elev 0 = eye level, 90 = top.
    theta in radians, positive toward +X side."""
    rx, ry, rz, cy, cz = 0.0825 + grow, 0.100 + grow, 0.118 + grow, 0.014, 1.708
    ce = math.cos(elev)
    x = rx * math.sin(theta) * ce
    y = cy - ry * math.cos(theta) * ce
    z = cz + rz * math.sin(elev)
    return Vector((x, y, z))


def build_hair(M):
    part = Part("Jay_Hair")
    W = {"head": 1.0}
    # --- skull cap shell with hairline
    NS, NR = 64, 28
    verts = []
    for i in range(NR):
        f = i / (NR - 1)  # 0 hairline edge -> 1 top
        for j in range(NS):
            th = TAU * j / NS - math.pi
            # hairline elevation: low at back/nape, higher at forehead
            ct = math.cos(th)  # 1 front, -1 back
            front = clamp(ct, 0, 1)
            back = clamp(-ct, 0, 1)
            side = abs(math.sin(th))
            # hairline at forehead ~ elev 22deg, temples ~ 2deg, behind ears ~ -30deg, nape ~ -42deg
            hl = lerp(-0.62, 0.36, smoothstep(-0.55, 0.75, ct))
            hl = lerp(hl, 0.40, front ** 2 * 0.8)
            hl = lerp(hl, 0.58, 0.25 * side)
            el = lerp(hl, math.pi / 2, f ** 0.92)
            p = scalp(th, el, 0.004 + 0.003 * math.sin(math.pi * f))
            # slight forward quiff volume on top
            p.z += 0.010 * math.sin(math.pi * f) * (0.4 + 0.6 * front)
            p.y -= 0.006 * math.sin(math.pi * f) * front
            verts.append(p)
    faces = []
    for i in range(NR - 1):
        for j in range(NS):
            a = i * NS + j
            b = i * NS + (j + 1) % NS
            c = (i + 1) * NS + (j + 1) % NS
            d = (i + 1) * NS + j
            faces.append((a, b, c, d))
    part.add(verts, faces, "HairC", W, [(j / 12, i / 6) for i in range(NR) for j in range(0)], "haircap") if False else None
    uv_cap = []
    for i in range(NR - 1):
        for j in range(NS):
            uv_cap.append([(j / NS * 6, i / NR * 3), ((j + 1) / NS * 6, i / NR * 3), ((j + 1) / NS * 6, (i + 1) / NR * 3), (j / NS * 6, (i + 1) / NR * 3)])
    part.add(verts, faces, "HairC", W, uv_cap, "haircap")

    mats = ["HairA", "HairA", "HairC", "HairB", "HairA", "HairC"]

    def lock(ctrl, width, mat="HairA", n=24, sides=10, groove=0.10, root_taper=0.55, tip_taper=0.06, peak=0.42,
             hint=None, tag="hair", uv_rep=2.0):
        """ctrl: list of control points (catmull-rom); flattened lock tapering to tip."""
        pts = catmull(ctrl, n)
        rr = []
        for i in range(n):
            t = i / (n - 1)
            if t < peak:
                r = lerp(root_taper, 1.0, smoothstep(0, peak, t) ** 0.85)
            else:
                r = lerp(1.0, tip_taper, smoothstep(peak, 1.0, t) ** 0.9)
            rr.append(width * r)
        # default tube hint toward outward from head centre
        mid = pts[n // 2]
        h = hint or Vector((mid.x, mid.y - 0.005, 0.02))

        # add waviness
        if groove > 0.02:
            for i in range(1, n - 2):
                t = i / (n - 1)
                pts[i] = pts[i] + Vector((0.0016 * math.sin(t * 9 + width * 300), -0.0008 * math.sin(t * 11), 0)).normalized() * 0
        tube(part, pts, rr, sides, mat, W, hint=h, aspect=thick, tag=tag, groove=groove, groove_freq=3,
             uv_scale=(1.0, uv_rep), cap_start=True, cap_end=True)

    thick = 0.36  # locks are ribbons: thickness relative to width

    # ----------------------------------------------------------- top & side long layers
    # part line slightly off-centre to the character's right(-X) for natural asymmetry
    part_x = -0.012
    for side in (1, -1):
        # TOP layers: start at part, sweep out over crown to temples/sides, ending down at ear/jaw
        specs = [
            # (theta0, elev0, optional outward, end target guess, width, mat, wave, lengthkind)
            (0.05, 1.38, 0.014, "side", 0.0170, "HairA"),
            (0.20, 1.40, 0.016, "side", 0.0185, "HairA"),
            (0.36, 1.36, 0.017, "side", 0.0180, "HairC"),
            (0.52, 1.30, 0.017, "side", 0.0175, "HairA"),
            (0.68, 1.22, 0.016, "side", 0.0180, "HairB"),
            (0.84, 1.13, 0.018, "side", 0.0175, "HairA"),
            (1.00, 1.03, 0.018, "side", 0.0180, "HairC"),
            (1.16, 0.92, 0.017, "back", 0.0185, "HairA"),
            (1.32, 0.82, 0.018, "back", 0.0180, "HairB"),
            (1.50, 0.74, 0.018, "back", 0.0185, "HairA"),
            (1.70, 0.66, 0.018, "back", 0.0180, "HairC"),
            (1.92, 0.60, 0.019, "back", 0.0185, "HairA"),
            (2.15, 0.56, 0.019, "back", 0.0190, "HairB"),
            (2.40, 0.52, 0.019, "back", 0.0190, "HairA"),
            (2.68, 0.50, 0.019, "back", 0.0190, "HairC"),
            (2.96, 0.48, 0.019, "back", 0.0185, "HairA"),
        ]
        for k, (th0, el0, out, kind, w, mat) in enumerate(specs):
            # Sweep from the part over the crown OUTWARD to the sides / back (never straight down the face)
            th0e = max(th0, 1.16 + 0.18 * math.sin(k * 1.9) + 0.07 * (k % 3))
            th_end = side * min(th0e, 3.10)
            th1 = side * (th0e * 0.42)
            th2 = side * (th0e * 0.82)
            root = scalp(th1 * 0.45, 1.50 + 0.04 * math.sin(k * 2.1), 0.015)
            root.x = part_x + side * 0.004 + side * 0.008 * (k % 3) * 0.3
            p1 = scalp(th1, min(1.48, el0 + 0.04), out + 0.002)
            p2 = scalp(th2, max(0.08, el0 - 0.30), out + 0.003)
            el_end = lerp(-0.34, -0.52, (k % 4) / 4.0) if th0e < 1.75 else -0.50 - 0.05 * (k % 3)
            p3 = scalp(th_end, el_end, out + 0.010)
            p3.x += side * 0.006
            p3.z -= 0.020
            ctrl = [root, root.lerp(p1, .55) + Vector((0, 0, 0.004)), p1, p2, p3]
            lock(ctrl, w, mat, n=22, sides=10, groove=0.09, root_taper=0.5, tip_taper=0.05, peak=0.30, tag="top")

    # ----------------------------------------------------------- curtain fringe: front locks sweeping from part to sides
    # each side: inner shorter locks framing forehead/temple to eye level, outer longer to cheek/jaw
    for side in (1, -1):
        fr = [
            # (root_x offset toward side, sweep_end_x, end_z, end_y, bulge, width, mat, wave)
            (0.010, 0.058, 1.742, -0.076, 0.014, 0.0110, "HairA", 0.004),
            (0.012, 0.066, 1.722, -0.070, 0.015, 0.0125, "HairC", 0.006),
            (0.015, 0.074, 1.700, -0.062, 0.016, 0.0135, "HairA", 0.005),
            (0.018, 0.081, 1.676, -0.052, 0.017, 0.0140, "HairB", 0.007),
            (0.021, 0.087, 1.654, -0.040, 0.018, 0.0145, "HairA", 0.004),
            (0.024, 0.092, 1.636, -0.026, 0.017, 0.0145, "HairC", 0.006),
            (0.027, 0.096, 1.622, -0.010, 0.016, 0.0145, "HairA", 0.005),
            (0.030, 0.099, 1.613, 0.008, 0.015, 0.0145, "HairB", 0.006),
            (0.032, 0.094, 1.612, 0.028, 0.014, 0.0140, "HairA", 0.004),
        ]
        for k, (rx, ex, ez, ey, bulge, w, mat, wave) in enumerate(fr):
            # root on the part/crown
            root = Vector((part_x + side * rx, -0.038 - 0.012 * (k / 8), 1.838 - 0.006 * (k / 8)))
            # first big arch up and forward over forehead hairline
            arch = Vector((part_x + side * (rx + 0.034 + bulge), -0.090 + 0.012 * (k / 8), 1.834 - 0.010 * (k / 8)))
            mid = Vector((side * (ex * 0.88 + 0.008), ey - 0.014 + 0.004 * math.sin(k * 1.7), lerp(1.790, ez + 0.024, 0.55)))
            # gentle S wave: bulge outward then inward near tip
            mid2 = Vector((side * (ex * 0.99 + 0.005 * math.sin(k * 2.1)) + wave * side * 0.5, ey - 0.007 + 0.004 * math.cos(k * 1.2), lerp(1.790, ez, 0.82)))
            tip = Vector((side * (ex + 0.004 * math.sin(k * 2.3 + side)), ey, ez))
            ctrl = [root, arch, mid, mid2, tip]
            lock(ctrl, w, mat, n=26, sides=10, groove=0.13, root_taper=0.45, tip_taper=0.04, peak=0.38, uv_rep=2.2, tag="fringe")
        # additional fine wispy curtain strands crossing the forehead a little (delicate S)
        for k in range(3):
            t = k / 2
            ex = lerp(0.050, 0.076, t)
            ez = lerp(1.746, 1.716, t)
            root = Vector((part_x + side * (0.004 + 0.008 * t), -0.040, 1.836))
            arch = Vector((part_x + side * (0.060 + 0.02 * t), -0.094, 1.830))
            p2 = Vector((side * (ex * 0.94 + 0.012), -0.090 + 0.008 * t, lerp(1.79, ez + .02, 0.55)))
            p3 = Vector((side * (ex * 1.02 + 0.010), -0.084 + 0.014 * t, ez + 0.008))
            tip = Vector((side * (ex + 0.008 + 0.003 * math.sin(k * 2.0)), -0.082 + 0.016 * t, ez))
            lock([root, arch, p2, p3, tip], 0.0052, "HairA" if k % 2 else "HairC", n=26, sides=8, groove=0.16,
                 root_taper=.5, tip_taper=.03, peak=.36, uv_rep=2.4, tag="wispy")

    # ----------------------------------------------------------- side layers in front of / over ears, down to jaw
    for side in (1, -1):
        sl = [
            # (x_end, y_end, z_end, width, mat, layer_out)
            (0.084, -0.022, 1.628, 0.0140, "HairA", 0.014),
            (0.086, -0.006, 1.640, 0.0150, "HairB", 0.017),
            (0.088, 0.012, 1.635, 0.0145, "HairA", 0.019),
            (0.086, 0.030, 1.642, 0.0150, "HairC", 0.020),
        ]
        for k, (ex, ey, ez, w, mat, out) in enumerate(sl):
            root = Vector((part_x + side * (0.040 + 0.010 * k), 0.010 + 0.010 * k, 1.835))
            p1 = scalp(side * (1.15 + 0.08 * k), 0.72 - 0.06 * k, 0.018 + out * .4)
            p2 = scalp(side * (1.30 + 0.06 * k), 0.15 - 0.07 * k, 0.014 + out * .8)
            p3 = Vector((side * (ex - 0.004), ey, ez + 0.048))
            tip = Vector((side * (ex + 0.006 * math.sin(k * 2 + 1)), ey - 0.004, ez))
            lock([root, p1, p2, p3, tip], w, mat, n=24, sides=10, groove=0.12, root_taper=.5, tip_taper=.04, peak=.36, tag="side")

    # ----------------------------------------------------------- back / nape layers (collar-skimming at back)
    for k in range(13):
        f = k / 12.0  # 0 left .. 1 right
        th = math.pi + lerp(-1.20, 1.20, f)
        # stagger endpoints at two nape tiers
        tier = k % 2
        zend = lerp(1.612, 1.590, (k % 3) / 2.0)
        root = scalp(th * 0.55, lerp(1.50, 1.35, abs(th) / 2), 0.020)
        p1 = scalp(th * 0.90, 0.78, 0.022)
        p2 = scalp(th, 0.10, 0.018)
        px = math.sin(th) * 0.086
        py = 0.014 - math.cos(th) * 0.104 + 0.008
        p3 = Vector((px, py, zend + 0.035))
        # flip tips outward a bit
        tip = Vector((px * 1.04 + 0.004 * math.sin(k * 2.2), py + 0.010 * (1 if tier else .5), zend))
        mat = ["HairA", "HairC", "HairB"][k % 3]
        lock([root, p1, p2, p3, tip], 0.0175 + 0.0015 * ((k * 7) % 3 - 1) * 0.5, mat, n=22, sides=10, groove=0.11,
             root_taper=.55, tip_taper=.05, peak=.36, uv_rep=2.0, tag="back")

    # ----------------------------------------------------------- crown quiff / volume lift for silhouette
    for side in (1, -1):
        for k in range(5):
            t = k / 4.0
            root = Vector((part_x + side * 0.018, lerp(-0.052, 0.030, t), 1.846))
            p1 = Vector((side * (0.036 + 0.020 * t), lerp(-0.058, 0.020, t), 1.838 + 0.002 * math.sin(k * 1.6)))
            p2 = Vector((side * (0.070 + 0.016 * t), lerp(-0.030, 0.060, t), 1.822 - 0.010 * t))
            p3 = Vector((side * (0.094 + 0.004 * t), lerp(0.010, 0.078, t), 1.748 - 0.018 * t))
            tip = p3 + Vector((side * 0.004, 0.002, -0.030))
            lock([root, p1, p2, p3, tip], 0.0150 + 0.001 * (k % 2), ["HairB", "HairA", "HairC", "HairA", "HairB"][k], n=22, sides=10,
                 groove=0.11, root_taper=.5, tip_taper=.05, peak=.32, tag="quiff")

    # ----------------------------------------------------------- a few flyaway strands for life
    for side in (1, -1):
        for k in range(0):
            f = k / 3.0
            root = scalp(side * (0.35 + 0.25 * f), 1.15, 0.022)
            pts = [root,
                   root + Vector((side * (0.022 + .012 * f), -0.020 + .02 * k, 0.020)),
                   root + Vector((side * (0.056 + .016 * f), -0.010 + .03 * k, 0.004 - .012 * f)),
                   root + Vector((side * (0.086 + .010 * f), 0.010 + .035 * k, -0.040 - .016 * f))]
            lock(pts, 0.0022 + 0.0004 * f, "HairA" if k % 2 else "HairB", n=20, sides=6, groove=0.0, root_taper=.7, tip_taper=.04, peak=.3, uv_rep=2.5)

    from collections import defaultdict
    st = defaultdict(lambda: [0, 0, 9.0])
    for p, tg in zip(part.v, part.tags):
        if tg == "haircap":
            continue
        st[tg][0] += 1
        if abs(p.x) < 0.050 and p.y < -0.060 and 1.625 < p.z < 1.755:
            st[tg][1] += 1
            st[tg][2] = min(st[tg][2], round(p.z, 3))
    print("HAIRDIAG", {k: v for k, v in st.items()})
    return part


# ----------------------------------------------------------------------------
# Neck
# ----------------------------------------------------------------------------
def build_neck(M):
    part = Part("Jay_Neck")
    NS = 56
    zs = [1.405, 1.42, 1.44, 1.46, 1.48, 1.50, 1.52, 1.54, 1.56, 1.575, 1.59, 1.605]
    rx = [0.085, 0.074, 0.062, 0.054, 0.051, 0.0505, 0.0505, 0.051, 0.0525, 0.054, 0.056, 0.058]
    ry = [0.075, 0.068, 0.059, 0.054, 0.052, 0.0515, 0.0515, 0.052, 0.0535, 0.055, 0.057, 0.060]
    cy = [0.018, 0.016, 0.014, 0.012, 0.010, 0.009, 0.008, 0.007, 0.005, 0.003, 0.0, -0.004]
    rings = []
    for z, a, b, c in zip(zs, rx, ry, cy):
        rings.append((0.0, c, z, a, b))
    # weights blend chest at base -> neck -> head at top
    def wn(p):
        t = smoothstep(1.435, 1.565, p.z)
        h = smoothstep(1.565, 1.605, p.z)
        return {"chest": (1 - t) * 0.9 + 0.04, "neck": t * (1 - h) + 0.02, "head": h * 0.92}
    # sternocleidomastoid subtle ridges are skipped; add taper + collarbone transition caps at bottom
    loft(part, rings, NS, "Skin", wn, True, True, "neck", uv_scale=(2.0, 1.2))
    return part
