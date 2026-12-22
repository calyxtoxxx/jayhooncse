"""Regal crown (tilted jewelled circlet) and ornate crystal scepter."""
from __future__ import annotations
import math
from mathutils import Vector, Euler, Matrix
from build_core import MB, V, PI, gauss, smooth, lerp, orb, tube, sweep, torus, gem, box_poly, catmull, resample_polyline
from skeleton import STAFF_X, STAFF_Y, GRIP_Z

CROWN_C = Vector((0.0, 0.004, 1.818))
CROWN_R = Euler((-0.055, -0.125, 0.010), 'XYZ').to_matrix()
CROWN_RX, CROWN_RY = 0.091, 0.110


def crown_T(p):
    return CROWN_C + CROWN_R @ Vector(p)


def gem3(mb, c, n, u, rx, rz, thick, mat, part, w, sides=10, offset=0.0):
    """Faceted oval jewel with outward normal n, tangent u."""
    n = Vector(n).normalized(); u = Vector(u).normalized()
    if sides <= 10:
        sides = 8
    v = n.cross(u).normalized()
    c = Vector(c) + n * offset
    bases = []
    for depth, rf in ((-thick * 0.62, 0.04), (-thick * 0.30, 0.68), (0.0, 1.0), (thick * 0.48, 0.83), (thick * 0.66, 0.48)):
        row = []
        for j in range(sides):
            a = 2 * PI * j / sides + (PI / sides if depth < 0 else 0)
            row.append(c + n * depth + u * (rx * rf * math.cos(a)) + v * (rz * rf * math.sin(a)))
        bases.append(mb.add_vertices(row, part, w))
    for i in range(len(bases) - 1):
        for j in range(sides):
            j2 = (j + 1) % sides
            mb.face((bases[i] + j, bases[i] + j2, bases[i + 1] + j2, bases[i + 1] + j), mat,
                    [(j / sides, i * .2), ((j + 1) / sides, i * .2), ((j + 1) / sides, (i + 1) * .2), (j / sides, (i + 1) * .2)])
    mb.face(tuple(bases[0] + j for j in range(sides - 1, -1, -1)), mat)
    mb.face(tuple(bases[-1] + j for j in range(sides)), mat)


def crown_surface(a, out=0.0, zoff=0.0):
    ca, sa = math.cos(a), math.sin(a)
    n2 = Vector((ca / CROWN_RX, sa / CROWN_RY, 0.0)).normalized()
    p = Vector((CROWN_RX * ca, CROWN_RY * sa, zoff)) + n2 * out
    return crown_T(p), (CROWN_R @ n2).normalized(), (CROWN_R @ Vector((-sa * CROWN_RX, ca * CROWN_RY, 0)).normalized())


def build_crown(M):
    mb = MB("Sunghoon_Crown")
    W = "prop_crown"
    part = "crown"
    # ---- circlet band (closed, padded, rectangular section) ---------------------
    seg, bside = 80, 8
    rows = []
    for i in range(seg + 1):
        a = 2 * PI * i / seg
        ca, sa = math.cos(a), math.sin(a)
        n2 = Vector((ca / CROWN_RX, sa / CROWN_RY, 0.0)).normalized()
        cen = Vector((CROWN_RX * ca, CROWN_RY * sa, 0.0))
        row = []
        for j in range(bside):
            b = 2 * PI * j / bside
            # gently rounded-rectangle band: 0.0075 thick, half-height 0.027
            dx = 0.0068 * math.copysign(abs(math.cos(b)) ** 0.62, math.cos(b))
            dz = 0.027 * math.copysign(abs(math.sin(b)) ** 0.62, math.sin(b))
            row.append(crown_T(cen + n2 * dx + Vector((0, 0, dz))))
        rows.append(row)
    mb.grid(rows, "gold", part, W, u_tiles=7.0, v_len=0.085, close=True)
    # raised beaded rims at top and bottom
    for dz, rad in ((-0.0255, 0.0042), (0.0, 0.0036), (0.0255, 0.0042)):
        pts = [crown_surface(2 * PI * k / 80, 0.0082, dz)[0] for k in range(80)]
        tube(mb, pts, rad, "gold", part, W, sides=8, closed=True, samples=2, u_tiles=8.0, v_len=0.06)
    # inner darker velvet cap band (so the crown doesn't look hollow)
    rows = []
    for i in range(seg + 1):
        a = 2 * PI * i / seg
        ca, sa = math.cos(a), math.sin(a)
        row = []
        for zz, rr in ((-0.025, 0.985), (0.0, 0.97), (0.026, 0.985)):
            row.append(crown_T((CROWN_RX * rr * ca, CROWN_RY * rr * sa, zz)))
        rows.append(row)
    mb.grid(rows, "lining", part, W, u_tiles=5.0, v_len=0.09)

    # ---- fleur / lance prongs ---------------------------------------------------
    main_angles = [-PI / 2, -PI / 2 - 0.53, -PI / 2 + 0.53, -PI / 2 - 1.07, -PI / 2 + 1.07,
                   PI / 2 - 0.62, PI / 2 + 0.62, PI / 2]
    heights = [0.185, 0.140, 0.140, 0.103, 0.103, 0.088, 0.088, 0.100]

    def prong_leaf(a, height, width, base=0.022, out0=0.009, curve_out=0.010, thick=0.0056, nseg=14):
        # centerline in local cylindrical coordinates
        nsamp = nseg
        left, right, mids = [], [], []
        for k in range(nsamp + 1):
            s = k / nsamp
            az = a + 0.055 * s * (1 if a < 0 else -1)
            z = base + height * s
            out = out0 + curve_out * math.sin(PI * s) + 0.006 * s * s
            # width: narrow root, leaf shoulder at 0.28, long tapered tip
            w = width * (0.16 + 0.84 * math.sin(PI * (s ** 0.82)) ** 0.72) * (1 - s) ** 0.35
            if k == 0 or k == nsamp:
                w = 0.0004 if k == nsamp else width * 0.22
            c, n, t = crown_surface(az, out, z)
            left.append(c - t * w)
            right.append(c + t * w)
            mids.append(c)
        # two sides front/back + rim, built as one closed strip
        frontL = [p + n0 * thick * 0.5 for p, n0 in zip(left, [crown_surface(a + 0.055 * (k / nsamp) * (1 if a < 0 else -1), 0, 0)[1] for k in range(nsamp + 1)])]
        frontR = [p + n0 * thick * 0.5 for p, n0 in zip(right, [crown_surface(a + 0.055 * (k / nsamp) * (1 if a < 0 else -1), 0, 0)[1] for k in range(nsamp + 1)])]
        backL = [p - n0 * thick * 0.5 for p, n0 in zip(left, [crown_surface(a + 0.055 * (k / nsamp) * (1 if a < 0 else -1), 0, 0)[1] for k in range(nsamp + 1)])]
        backR = [p - n0 * thick * 0.5 for p, n0 in zip(right, [crown_surface(a + 0.055 * (k / nsamp) * (1 if a < 0 else -1), 0, 0)[1] for k in range(nsamp + 1)])]
        # ridge line makes the leaf diamond-sectioned and catches light
        ridge = [m + n0 * thick * 0.95 for m, n0 in zip(mids, [crown_surface(a + 0.055 * (k / nsamp) * (1 if a < 0 else -1), 0, 0)[1] for k in range(nsamp + 1)])]
        def strip(A, B, mat="gold", us=0.0):
            ba = mb.add_vertices(A, part, W); bb = mb.add_vertices(B, part, W)
            for k in range(nsamp):
                mb.face((ba + k, ba + k + 1, bb + k + 1, bb + k), mat,
                        [(us + 0.04, k * 0.03), (us + 0.04, (k + 1) * 0.03), (us + 0.10, (k + 1) * 0.03), (us + 0.10, k * 0.03)])
                mb.face((ba + k, bb + k, bb + k + 1, ba + k + 1), mat,
                        [(us + 0.04, k * 0.03), (us + 0.10, k * 0.03), (us + 0.10, (k + 1) * 0.03), (us + 0.04, (k + 1) * 0.03)])
        strip(frontL, ridge, "gold", 0.0)
        strip(ridge, frontR, "gold", 0.12)
        strip(backL, ridge, "gold", 0.24)
        strip(ridge, backR, "gold", 0.36)
        return mids[-1], crown_surface(a, out0 + 0.006, base + height)[1]

    for a, h in zip(main_angles, heights):
        tip, nrm = prong_leaf(a, h, 0.023 if h > 0.12 else 0.018, curve_out=0.012 if h > 0.12 else 0.008)
        # ball finial at the point, pearl on front five
        orb(mb, tip + nrm * 0.003, (0.0072, 0.0072, 0.0072), "gold", part, W, seg=16, rings=10)
        if h > 0.095:
            orb(mb, tip + nrm * 0.010, (0.0048, 0.0048, 0.0048), "pearl", part, W, seg=14, rings=8)
        # two elegant side leaves per prong (fleur-de-lis silhouette)
        if h >= 0.10:
            for sgn in (-1, 1):
                aa = a + sgn * 0.15 * (1 if a < 0 else -1) * (1.0 if a < -PI / 2 else 1)
                # side curl leaf as a tapered curved tube rising from the prong's shoulder
                base_p, n_, t_ = crown_surface(a, 0.014, 0.042)
                c1 = crown_surface(a + sgn * 0.085, 0.019, 0.042 + h * 0.26)[0]
                c2 = crown_surface(a + sgn * 0.16, 0.020, 0.042 + h * 0.48)[0]
                c3 = crown_surface(a + sgn * 0.185, 0.019, 0.042 + h * 0.63)[0]
                c4 = crown_surface(a + sgn * 0.15, 0.020, 0.042 + h * 0.57)[0]
                tube(mb, [base_p + n_ * 0.004, c1 + n_ * 0.004, c2 + n_ * 0.004, c3 + n_ * 0.004, c4 + n_ * 0.004],
                     [0.0050, 0.0068, 0.0056, 0.0036, 0.0010], "gold", part, W, sides=8, samples=4, u_tiles=1, v_len=0.07)
                orb(mb, c3 + n_ * 0.005, 0.0042, "gold", part, W, seg=12, rings=8)
        # filigree scrolls anchoring the prong to the band
        for sgn in (-1, 1):
            base_p, n_, t_ = crown_surface(a + sgn * 0.075, 0.011, 0.021)
            p1 = crown_surface(a + sgn * 0.13, 0.016, 0.034)[0]
            p2 = crown_surface(a + sgn * 0.17, 0.016, 0.049)[0]
            p3 = crown_surface(a + sgn * 0.145, 0.016, 0.060)[0]
            p4 = crown_surface(a + sgn * 0.108, 0.015, 0.052)[0]
            tube(mb, [base_p, p1, p2, p3, p4], [0.0046, 0.0052, 0.0044, 0.0032, 0.0012], "gold", part, W, sides=7, samples=4)
    # small intermediate gold pearls on the band between prongs
    for k in range(16):
        a = -PI / 2 + (k - 7.5) * 0.21
        p, n, t = crown_surface(a, 0.011, 0.016 if k % 2 else -0.016)
        orb(mb, p, 0.0040 if k % 2 else 0.0034, "gold", part, W, seg=12, rings=8)

    # ---- sapphires: a large central jewel + graduated side stones ---------------
    stones = [(-PI / 2, 0.0, 0.020, 0.026, "gem"), (-PI / 2 - 0.53, 0.0, 0.012, 0.015, "gem_lite"),
              (-PI / 2 + 0.53, 0.0, 0.012, 0.015, "gem"), (-PI / 2 - 1.07, 0.0, 0.010, 0.013, "gem_lite"),
              (-PI / 2 + 1.07, 0.0, 0.010, 0.013, "gem"), (-PI / 2 - 0.265, 0.0, 0.0085, 0.011, "gem_lite"),
              (-PI / 2 + 0.265, 0.0, 0.0085, 0.011, "gem_lite"), (-PI / 2 - 0.80, 0.0, 0.008, 0.010, "gem"),
              (-PI / 2 + 0.80, 0.0, 0.008, 0.010, "gem"), (PI / 2, 0.0, 0.013, 0.016, "gem")]
    for a, zz, rx, rz, mat in stones:
        c, n, t = crown_surface(a, 0.0125, zz)
        gem3(mb, c, n, t, rx, rz, 0.012, mat, part, W, sides=10, offset=0.004)
        # gold bezel loop
        frame = [c + n * 0.004 + t * (rx * 1.26 * math.cos(2 * PI * q / 28)) + n.cross(t).normalized() * (rz * 1.26 * math.sin(2 * PI * q / 28)) for q in range(28)]
        tube(mb, frame, 0.0033, "gold", part, W, sides=8, closed=True, samples=2, u_tiles=1, v_len=0.05)
        # four tiny bead claws
        for q in range(4):
            ang = PI / 4 + q * PI / 2
            bp = c + n * 0.011 + t * (rx * 1.13 * math.cos(ang)) + n.cross(t).normalized() * (rz * 1.13 * math.sin(ang))
            orb(mb, bp, 0.0028, "gold", part, W, seg=10, rings=6)
    # central crest above the hero sapphire: tiny gold crown scroll
    c0, n0, t0 = crown_surface(-PI / 2, 0.016, 0.041)
    tube(mb, [c0 - t0 * 0.030, c0 - t0 * 0.016 + n0 * 0.006, c0 + n0 * 0.011, c0 + t0 * 0.016 + n0 * 0.006, c0 + t0 * 0.030],
         [0.0050, 0.0068, 0.0082, 0.0068, 0.0050], "gold", part, W, sides=9, samples=5, u_tiles=1, v_len=0.06)
    orb(mb, c0 + n0 * 0.014, 0.0105, "pearl", part, W, seg=18, rings=12)
    return mb


def build_scepter(M):
    mb = MB("Sunghoon_Scepter")
    W = "prop_scepter"
    part = "scepter"
    sx, sy = STAFF_X, STAFF_Y
    def P(x, y, z):
        return Vector((sx + x, sy + y, z))
    # ---- shaft ------------------------------------------------------------------
    rings = []
    for z, r in ((0.105, 0.013), (0.14, 0.017), (0.60, 0.015), (1.10, 0.015), (1.225, 0.0155), (1.375, 0.0155), (1.55, 0.015), (1.80, 0.015), (1.855, 0.017)):
        rings.append((z, r, r, sx, sy))
    from build_core import vloft
    vloft(mb, rings, "enamel", part, W, n=24, u_tiles=1.0, v_len=0.18, cap_start=True, cap_end=True)
    # gold spiral chasing along the shaft
    for z0, z1, turns, phase, rad in ((0.16, 1.22, 9.0, 0.0, 0.0185), (1.39, 1.80, 5.0, PI, 0.0185), (0.16, 1.22, 9.0, PI, 0.0185)):
        pts = []
        N = int(turns * 16)
        for k in range(N + 1):
            s = k / N
            a = phase + 2 * PI * turns * s
            pts.append(P(rad * math.cos(a), rad * math.sin(a), lerp(z0, z1, s)))
        sweep(mb, pts, [(0.0030, 0.0044)] * len(pts), "gold", part, W, sides=8, u_tiles=1.0, v_len=0.07)
    # gold collars at intervals
    for z, R, r in ((0.118, 0.023, 0.0075), (0.148, 0.026, 0.0080), (0.66, 0.021, 0.0050), (0.90, 0.021, 0.0050),
                    (1.10, 0.022, 0.0055), (1.228, 0.028, 0.0080), (1.376, 0.029, 0.0085), (1.42, 0.024, 0.0065),
                    (1.56, 0.021, 0.0048), (1.745, 0.022, 0.0055), (1.808, 0.028, 0.0080), (1.856, 0.034, 0.0100)):
        torus(mb, P(0, 0, z), R, r, "gold", part, W, seg=32, sides=9, u_tiles=2.0, v_len=0.06)
    # pearl studs at major collars
    for z, rr in ((0.148, 0.033), (1.228, 0.035), (1.376, 0.036), (1.808, 0.035), (1.856, 0.041)):
        for k in range(8):
            a = 2 * PI * k / 8
            orb(mb, P(rr * math.cos(a), rr * math.sin(a), z), 0.0053, "pearl" if k % 2 else "gold", part, W, seg=12, rings=8)
    # ---- leather-wrapped grip ---------------------------------------------------
    rows = []
    for i in range(13):
        z = 1.245 + (1.36 - 1.245) * i / 12
        row = []
        for j in range(24):
            a = 2 * PI * j / 24
            rr = 0.0215 + 0.0009 * math.sin(a * 8 + i * 1.4)
            row.append(P(rr * math.cos(a), rr * math.sin(a), z))
        rows.append(row)
    mb.grid(rows, "indigo", "grip", W, u_tiles=2.0, v_len=0.06, cap_start=True, cap_end=True)
    for phase in (0.0, PI):
        pts = []
        for k in range(81):
            s = k / 80
            a = phase + 2 * PI * 4.0 * s
            rr = 0.0228
            pts.append(P(rr * math.cos(a), rr * math.sin(a), 1.249 + (1.356 - 1.249) * s))
        sweep(mb, pts, [(0.0032, 0.0018)] * len(pts), "gold", part, W, sides=6, u_tiles=1, v_len=0.05)

    # ---- pommel: faceted gold butt with an inverted sapphire ---------------------
    orb(mb, P(0, 0, 0.088), (0.030, 0.030, 0.036), "gold", part, W, seg=24, rings=14)
    torus(mb, P(0, 0, 0.074), 0.027, 0.0060, "gold", part, W, seg=28, sides=8)
    gem3(mb, P(0, -0.0285, 0.088), (0, -1, 0), (1, 0, 0), 0.013, 0.016, 0.010, "gem", part, W, sides=10, offset=0.0)
    gem3(mb, P(0, 0.0285, 0.088), (0, 1, 0), (-1, 0, 0), 0.013, 0.016, 0.010, "gem", part, W, sides=10, offset=0.0)
    gem3(mb, P(-0.0285, 0, 0.088), (-1, 0, 0), (0, -1, 0), 0.013, 0.016, 0.010, "gem_lite", part, W, sides=10, offset=0.0)
    gem3(mb, P(0.0285, 0, 0.088), (1, 0, 0), (0, 1, 0), 0.013, 0.016, 0.010, "gem_lite", part, W, sides=10, offset=0.0)
    # drop finial under pommel
    sweep(mb, [P(0, 0, 0.068), P(0, 0, 0.050), P(0, 0, 0.032), P(0, 0, 0.022)], [0.018, 0.014, 0.008, 0.002], "gold", part, W, sides=12, u_tiles=1, v_len=0.05)
    orb(mb, P(0, 0, 0.024), 0.0080, "pearl", part, W, seg=14, rings=8)

    # ---- regal finial: gold cage, crescents, sapphire spindle, pearl ------------
    # great collar dish
    vloft(mb, [(1.846, 0.033, 0.033, sx, sy), (1.862, 0.046, 0.046, sx, sy), (1.878, 0.050, 0.050, sx, sy), (1.890, 0.042, 0.042, sx, sy),
               (1.900, 0.031, 0.031, sx, sy), (1.912, 0.030, 0.030, sx, sy)], "gold", part, W, n=36, u_tiles=3, v_len=0.07, cap_start=True, cap_end=True)
    # engraved dark band
    torus(mb, P(0, 0, 1.878), 0.0505, 0.0042, "enamel", part, W, seg=40, sides=8)
    torus(mb, P(0, 0, 1.878), 0.0540, 0.0028, "gold", part, W, seg=40, sides=8)
    # central gold cup under the crystal
    orb(mb, P(0, 0, 1.925), (0.041, 0.041, 0.032), "gold", part, W, seg=32, rings=18)
    torus(mb, P(0, 0, 1.944), 0.035, 0.0060, "gold", part, W, seg=32, sides=9)
    # sapphire spindle crystal (elongated, faceted) in two parts
    gem(mb, P(0, 0, 2.035), 0.034, 0.034, 0.096, "gem", part, W, sides=10, crown_h=0.80, table=0.11, pavilion=0.92, u_tiles=2.0)
    gem(mb, P(0, 0, 2.035), 0.022, 0.022, 0.112, "gem_lite", part, W, sides=8, crown_h=0.82, table=0.05, pavilion=0.95, u_tiles=1.0)
    # front/back emerald-cut sapphires set in gold on the cup
    for a in (-PI / 2, PI / 2, 0.0, PI):
        n = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
        gem3(mb, P(0.036 * n.x, 0.036 * n.y, 1.925), n, t, 0.014, 0.018, 0.011, "gem_lite" if a in (-PI / 2, 0) else "gem", part, W, sides=10, offset=0.005)
        frame = [P(0.041 * n.x, 0.041 * n.y, 1.925) + n * 0.004 + t * (0.017 * math.cos(2 * PI * q / 24)) + Vector((0, 0, 1)) * (0.022 * math.sin(2 * PI * q / 24)) for q in range(24)]
        tube(mb, frame, 0.0032, "gold", part, W, sides=7, closed=True, samples=2)
    # four sweeping cage arms around the crystal
    for k in range(4):
        a = PI / 4 + k * PI / 2
        n = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
        pts = [P(0.050 * n.x, 0.050 * n.y, 1.885), P(0.072 * n.x, 0.072 * n.y, 1.925), P(0.078 * n.x, 0.078 * n.y, 1.980),
               P(0.062 * n.x, 0.062 * n.y, 2.055), P(0.035 * n.x, 0.035 * n.y, 2.118), P(0.014 * n.x, 0.014 * n.y, 2.142)]
        tube(mb, pts, [0.0090, 0.0095, 0.0080, 0.0062, 0.0045, 0.0022], "gold", part, W, sides=10, samples=6, u_tiles=1, v_len=0.08)
        orb(mb, pts[1] + n * 0.004, 0.0075, "gold", part, W, seg=14, rings=9)
    # crescent moon wings (left & right feature silhouette)
    for s in (-1, 1):
        wing = [P(s * 0.038, 0, 1.875), P(s * 0.075, 0.008, 1.905), P(s * 0.108, 0.012, 1.952),
                P(s * 0.125, 0.012, 2.012), P(s * 0.112, 0.008, 2.068), P(s * 0.083, 0.002, 2.104)]
        tube(mb, wing, [0.0120, 0.0165, 0.0170, 0.0140, 0.0090, 0.0020], "gold", part, W, sides=12, samples=7, u_tiles=2, v_len=0.09)
        # inner counter-scroll fork
        fork = [P(s * 0.088, 0.004, 1.930), P(s * 0.113, 0.006, 1.955), P(s * 0.128, 0.004, 1.993), P(s * 0.120, 0.000, 2.020), P(s * 0.103, 0.000, 2.016)]
        tube(mb, fork, [0.0068, 0.0075, 0.0064, 0.0042, 0.0012], "gold", part, W, sides=9, samples=5)
        # raised chased ridge bead on outer wing
        for q in range(5):
            bp = P(s * (0.074 + q * 0.011), 0.008 + 0.006 * math.sin(q), 1.906 + q * 0.038)
            orb(mb, bp, 0.0040, "pearl" if q % 2 == 0 else "gold", part, W, seg=12, rings=8)
        # dangling jewel beneath each wing
        gem3(mb, P(s * 0.105, 0.0, 1.906), Vector((s, 0, -0.4)).normalized(), Vector((0, 1, 0)), 0.010, 0.015, 0.009, "gem" if s < 0 else "gem_lite", part, W, sides=8, offset=0.010)
    # top crown needle & pearl
    sweep(mb, [P(0, 0, 2.120), P(0, 0, 2.148), P(0, 0, 2.170), P(0, 0, 2.187)], [0.010, 0.0075, 0.0050, 0.0020], "gold", part, W, sides=10, u_tiles=1, v_len=0.05)
    orb(mb, P(0, 0, 2.198), (0.012, 0.012, 0.014), "pearl", part, W, seg=20, rings=14)
    torus(mb, P(0, 0, 2.155), 0.0115, 0.0032, "gold", part, W, seg=20, sides=8)
    return mb
