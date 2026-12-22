"""Royal hot-pink / violet court costume, tailored arms, articulated hands, trousers and boots."""
from __future__ import annotations
import math
from mathutils import Vector, Euler
from build_core import (MB, V, PI, gauss, smooth, lerp, interp_keys, orb, tube, sweep, torus, gem, vloft,
                        round_rect_ring, catmull, resample_polyline)
from skeleton import (w_torso, w_neck, w_leg, w_arm, w_finger, SH_L, EL_L, WR_L, SH_R, EL_R, WR_R, STAFF_X, STAFF_Y,
                      left_hand_basis, left_finger_paths, right_finger_paths, norm)
from props import gem3

TORSO_KEYS = [(0.780, (0.266, 0.190, 0.010)), (0.840, (0.251, 0.174, 0.009)), (0.900, (0.224, 0.151, 0.007)),
              (0.960, (0.194, 0.133, 0.006)), (1.020, (0.165, 0.115, 0.004)), (1.055, (0.149, 0.105, 0.003)),
              (1.100, (0.144, 0.102, 0.002)), (1.180, (0.157, 0.109, 0.001)), (1.260, (0.178, 0.122, 0.000)),
              (1.340, (0.197, 0.131, -0.003)), (1.400, (0.214, 0.130, 0.000)), (1.435, (0.216, 0.118, 0.000)),
              (1.455, (0.190, 0.104, 0.002))]
LEG_KEYS = [(0.345, (0.052, 0.057, 0.104, 0.004)), (0.40, (0.057, 0.062, 0.103, 0.003)),
            (0.47, (0.062, 0.068, 0.101, 0.001)), (0.535, (0.062, 0.069, 0.100, 0.000)),
            (0.61, (0.071, 0.077, 0.099, 0.000)), (0.70, (0.084, 0.090, 0.097, 0.001)),
            (0.80, (0.093, 0.099, 0.095, 0.002)), (0.89, (0.097, 0.104, 0.093, 0.003)),
            (0.975, (0.099, 0.107, 0.092, 0.003))]


def torso_at(z):
    return interp_keys(TORSO_KEYS, z)


def back_front_torso(x, z):
    rx, ry, cy = torso_at(z)
    return cy - ry * math.sqrt(max(0.0, 1 - (x / rx) ** 2))


def hem_z(theta):
    return 0.787 + 0.024 * math.cos(4 * theta + 0.25) + 0.009 * math.cos(8 * theta + 0.4)


def build_tunic(M):
    mb = MB("Sunghoon_TunicBodice")
    nc = 120
    # ---- fitted raspberry brocade bodice with pleated,ouched peplum hem -------
    rows = []
    zs = [0.0, 0.025, 0.06, 0.10, 0.15, 0.21, 0.27, 0.33, 0.40, 0.47, 0.54, 0.61, 0.68, 0.75, 0.82, 0.89, 0.94, 0.975, 1.0]
    for tz in zs:
        row = []
        for j in range(nc):
            th = 2 * PI * j / nc
            zb = hem_z(th)
            z = lerp(zb, 1.455, tz)
            rx, ry, cy = torso_at(z)
            pleat = 0.0
            if z < 1.075:
                k = smooth((1.075 - z) / 0.27)
                pleat = 0.021 * k * math.sin(11 * th + 0.35) + 0.010 * k * math.sin(5 * th + 1.1) + 0.005 * k * math.sin(17 * th)
            # gentle chest shaping contour
            chest = 0.006 * gauss(z, 1.33, 0.07) * max(0.0, -math.sin(th)) ** 2
            rr = 1.0 + pleat + chest
            row.append(Vector((rx * rr * math.cos(th), cy + ry * rr * math.sin(th), z)))
        rows.append(row)
    mb.grid(rows, "tunic", "bodice", w_torso, u_tiles=5.0, v_len=0.36, cap_start=False, cap_end=False, radial_jitter=None)
    return mb


def build_tunic_overlays(M):
    """Purple yoke, collar, trims, brooch, belt, buttons, hem and skirt embroidery."""
    mb = MB("Sunghoon_RoyalTrim")
    nc = 120
    # ---- violet yoke panel with pointed front and back --------------------------
    rows = []
    nr = 16
    for i in range(nr + 1):
        s = i / nr
        row = []
        for j in range(nc):
            th = 2 * PI * j / nc
            df = math.atan2(math.sin(th + PI / 2), math.cos(th + PI / 2))
            db = math.atan2(math.sin(th - PI / 2), math.cos(th - PI / 2))
            zb = 1.339 - 0.050 * math.exp(-(df / 0.34) ** 2) - 0.034 * math.exp(-(db / 0.38) ** 2) + 0.010 * math.cos(2 * th + 0.3)
            z = lerp(zb, 1.452, s ** 0.92)
            rx, ry, cy = torso_at(z)
            lift = 0.0045 + 0.0040 * math.sin(PI * s) * (0.5 + 0.5 * max(0, -math.sin(th)))
            row.append(Vector(((rx + lift) * math.cos(th), cy + (ry + lift) * math.sin(th), z)))
        rows.append(row)
    mb.grid(rows, "purple", "yoke", w_torso, u_tiles=4.6, v_len=0.30, cap_start=False, cap_end=False)
    # gold piping along the pointed lower yoke edge
    pts = []
    for j in range(nc):
        th = 2 * PI * j / nc
        df = math.atan2(math.sin(th + PI / 2), math.cos(th + PI / 2))
        db = math.atan2(math.sin(th - PI / 2), math.cos(th - PI / 2))
        zb = 1.336 - 0.050 * math.exp(-(df / 0.34) ** 2) - 0.034 * math.exp(-(db / 0.38) ** 2) + 0.010 * math.cos(2 * th + 0.3)
        rx, ry, cy = torso_at(zb)
        pts.append(Vector(((rx + 0.009) * math.cos(th), cy + (ry + 0.009) * math.sin(th), zb)))
    tube(mb, pts, 0.0046, "gold", "yoke_piping", w_torso, sides=8, closed=True, samples=2, u_tiles=8, v_len=0.06)
    # scroll embroidery at the shoulders on the yoke
    for s in (-1, 1):
        for k, (th0, zz, scl) in enumerate([(s * 0.55, 1.405, 1.0), (s * 0.95, 1.398, 0.85), (s * 1.40, 1.40, 0.75)]):
            # th measured from +X axis; s=-1 is character's right and toward back
            path = []
            for q in range(14):
                a = q / 13 * 1.8 * PI
                ox = scl * (0.022 * math.cos(a) + 0.008 * math.cos(2 * a))
                oz = scl * (0.014 * math.sin(a) + 0.005 * math.sin(2 * a))
                th = th0 + ox
                z = zz + oz + 0.03 * math.sin(th0) * 0
                rx, ry, cy = torso_at(z)
                path.append(Vector(((rx + 0.014) * math.cos(th), cy + (ry + 0.014) * math.sin(th), z)))
            tube(mb, path, [0.0016, 0.0028, 0.0030, 0.0022, 0.0012], "gold", "yoke_embroidery", w_torso, sides=7, samples=2, taper_ends=True)

    # ---- standing high collar ---------------------------------------------------
    crows = []
    cnc, cnr = 72, 12
    for i in range(cnr + 1):
        s = i / cnr
        row = []
        for j in range(cnc):
            th = 2 * PI * j / cnc
            front = max(0.0, -math.sin(th))
            back = max(0.0, math.sin(th))
            ztop = 1.542 - 0.032 * front ** 2 + 0.010 * back ** 2
            z = lerp(1.441, ztop, s)
            flare = 0.010 * s ** 1.6
            rx = 0.078 + flare + 0.012 * s * 0.35
            ry = 0.070 + flare
            # collar pinches slightly in the middle for a sculpted Mandarin shape
            pinch = -0.004 * math.sin(PI * s)
            row.append(Vector(((rx + pinch) * math.cos(th), 0.006 + (ry + pinch) * math.sin(th), z)))
        crows.append(row)
    mb.grid(crows, "purple", "collar", w_neck, u_tiles=3.4, v_len=0.22, cap_start=False, cap_end=False)
    # collar piping top/bottom
    for s, rr in ((0.0, 0.0028), (0.985, 0.0040), (0.20, 0.0022)):
        pts = []
        for j in range(cnc):
            th = 2 * PI * j / cnc
            front = max(0.0, -math.sin(th)); back = max(0.0, math.sin(th))
            ztop = 1.542 - 0.032 * front ** 2 + 0.010 * back ** 2
            z = lerp(1.441, ztop, s)
            flare = 0.010 * s ** 1.6
            rx = 0.078 + flare + 0.012 * s * 0.35 + 0.003
            ry = 0.070 + flare + 0.003
            pinch = -0.004 * math.sin(PI * s)
            pts.append(Vector(((rx + pinch) * math.cos(th), 0.006 + (ry + pinch) * math.sin(th), z)))
        tube(mb, pts, rr, "gold", "collar_piping", w_neck, sides=8, closed=True, samples=2, u_tiles=6, v_len=0.06)
    # collar front jewel clasps
    for s in (-1, 1):
        th = -PI / 2 + s * 0.55
        p = Vector((0.083 * math.cos(th), 0.006 + 0.075 * math.sin(th), 1.480))
        n = Vector((math.cos(th), math.sin(th), 0.15)).normalized()
        t = Vector((-math.sin(th), math.cos(th), 0))
        gem3(mb, p, n, t, 0.0060, 0.0085, 0.008, "gem_lite", "collar_jewel", w_neck, sides=8, offset=0.003)
        loop = [p + n * 0.004 + t * (0.0085 * math.cos(2 * PI * q / 18)) + n.cross(t).normalized() * (0.011 * math.sin(2 * PI * q / 18)) for q in range(18)]
        tube(mb, loop, 0.0022, "gold", "collar_jewel", w_neck, sides=6, closed=True, samples=2)

    # ---- lappet wings / epaulette fans at collar base ---------------------------
    for s in (-1, 1):
        th0 = -PI / 2 + s * 0.36
        def surf(th, zz):
            rx, ry, cy = torso_at(zz)
            return Vector(((rx + 0.015) * math.cos(th), cy + (ry + 0.015) * math.sin(th), zz))
        # a stylised embroidered leaf fan sweeping out from the brooch
        outline = [(0.035, 1.396), (0.095, 1.422), (0.165, 1.436), (0.180, 1.424), (0.150, 1.402), (0.095, 1.386), (0.045, 1.378)]
        ptsf = []
        for dx, dz in outline:
            # x position approx from theta offset; compute on torso front/side
            th = -PI / 2 + s * (0.10 + dx * 2.0)
            ptsf.append(surf(th, dz))
        # build as an extruded leaf strip using pairs inward/outward along torso surface
        rows = []
        for q in range(16):
            t = q / 15
            # spine from brooch to shoulder
            dx = 0.018 + 0.160 * t
            z = 1.395 + 0.040 * t - 0.012 * t * t
            th = -PI / 2 + s * (0.06 + dx * 2.02)
            center = surf(th, z)
            ww = 0.026 * math.sin(PI * t ** 0.8) ** 0.8 + 0.004
            # width along Z for a feather shape
            rows.append([vector_offset(center, 0, 0, -ww), vector_offset(center, 0.004, 0, 0), vector_offset(center, 0, 0, ww)])
        # just use closed gold/purple feather as tube to stay clean and legible
        spine = [rows[q][1] for q in range(len(rows))]
        # purple leaf blade built flat ribbons
        for side_edge in (-1, 1):
            edge = [rows[q][0 if side_edge < 0 else 2] for q in range(len(rows))]
            tube(mb, edge, [0.0018, 0.0030, 0.0030, 0.0022, 0.0010], "gold", "lappet", w_torso, sides=6, samples=2, taper_ends=True)
        # openwork gold lappet wings: no fill panel, so the crisp violet yoke shows through
        tube(mb, spine, [0.0030, 0.0045, 0.0042, 0.0030, 0.0010], "gold", "lappet", w_torso, sides=7, samples=2, taper_ends=True)

    # ---- centre front placket piping & graduated sapphire buttons ---------------
    for s in (-1, 1):
        pts = []
        for k in range(28):
            z = lerp(1.085, 1.325, k / 27)
            x = s * 0.020
            pts.append(Vector((x, back_front_torso(x, z) - 0.0045, z)))
        tube(mb, pts, 0.0035, "gold", "placket_piping", w_torso, sides=8, samples=2, u_tiles=2, v_len=0.06, taper_ends=True)
    for k, (z, rx, rz, mat) in enumerate([(1.305, 0.012, 0.015, "gem"), (1.235, 0.0105, 0.013, "gem_lite"), (1.155, 0.0115, 0.014, "gem"), (1.005, 0.010, 0.012, "gem_lite")]):
        x = 0.0
        y = back_front_torso(x, z) - 0.007
        c = Vector((x, y, z)); n = Vector((0, -1, 0)); t = Vector((1, 0, 0))
        gem3(mb, c, n, t, rx, rz, 0.012, mat, "button", w_torso, sides=10, offset=0.005)
        frame = [c + n * 0.005 + t * (rx * 1.35 * math.cos(2 * PI * q / 22)) + Vector((0, 0, 1)) * (rz * 1.35 * math.sin(2 * PI * q / 22)) for q in range(22)]
        tube(mb, frame, 0.0030, "gold", "button", w_torso, sides=7, closed=True, samples=2)
        for s in (-1, 1):
            leaf = [c + Vector((s * rx * 1.45, 0.004, 0)) + n * 0.006,
                    c + Vector((s * rx * 2.25, 0.004, 0.006)) + n * 0.006,
                    c + Vector((s * rx * 2.75, 0.003, 0.0)) + n * 0.006]
            tube(mb, leaf, [0.0040, 0.0034, 0.0008], "gold", "button", w_torso, sides=7, samples=4)

    # ---- hero brooch: sapphire in a gold fleur setting --------------------------
    bz = 1.385
    by = back_front_torso(0, bz) - 0.010
    bc = Vector((0, by, bz))
    bn = Vector((0, -1, 0.08)).normalized(); bt = Vector((1, 0, 0))
    gem3(mb, bc, bn, bt, 0.020, 0.027, 0.018, "gem", "brooch", w_torso, sides=12, offset=0.007)
    gem3(mb, bc + bn * 0.019, bn, bt, 0.009, 0.013, 0.008, "gem_lite", "brooch", w_torso, sides=8, offset=0.001)
    frame = [bc + bn * 0.008 + bt * (0.027 * math.cos(2 * PI * q / 32)) + bn.cross(bt).normalized() * (0.035 * math.sin(2 * PI * q / 32)) for q in range(32)]
    tube(mb, frame, 0.0052, "gold", "brooch", w_torso, sides=9, closed=True, samples=2, u_tiles=3, v_len=0.06)
    frame2 = [bc + bn * 0.006 + bt * (0.032 * math.cos(2 * PI * q / 32)) + bn.cross(bt).normalized() * (0.040 * math.sin(2 * PI * q / 32)) for q in range(32)]
    tube(mb, frame2, 0.0022, "gold", "brooch", w_torso, sides=7, closed=True, samples=2)
    for q in range(8):
        ang = q * PI / 4 + PI / 8
        bx = 0.034 * math.cos(ang)
        bzz = 0.043 * math.sin(ang)
        p = bc + bn * 0.010 + bt * bx + Vector((0, 0, 1)) * bzz
        orb(mb, p, 0.0042 if q % 2 else 0.0052, "pearl" if q % 2 else "gold", "brooch", w_torso, seg=12, rings=8)
    # little gold crown/fleur above the brooch
    for s in (-1, 1):
        pts = [bc + bn * 0.006 + bt * (s * 0.020) + Vector((0, 0, 1)) * 0.036,
               bc + bn * 0.007 + bt * (s * 0.031) + Vector((0, 0, 1)) * 0.055,
               bc + bn * 0.006 + bt * (s * 0.046) + Vector((0, 0, 1)) * 0.058,
               bc + bn * 0.007 + bt * (s * 0.036) + Vector((0, 0, 1)) * 0.043]
        tube(mb, pts, [0.0050, 0.0042, 0.0030, 0.0010], "gold", "brooch", w_torso, sides=8, samples=4)
        orb(mb, bc + bn * 0.008 + bt * (s * 0.034) + Vector((0, 0, 1)) * 0.062, 0.0042, "gold", "brooch", w_torso, seg=12, rings=8)
    # chain swags from brooch toward shoulders
    for s in (-1, 1):
        pts = []
        for q in range(17):
            t = q / 16
            x = s * (0.030 + 0.150 * t)
            z = 1.385 + 0.050 * t - 0.024 * math.sin(PI * t)
            pts.append(Vector((x, back_front_torso(x, z) - 0.010, z)))
        tube(mb, pts, [0.0030] * len(pts), "gold", "brooch_chain", w_torso, sides=7, samples=2, u_tiles=4, v_len=0.05)
        for q in (4, 8, 12):
            orb(mb, pts[q] + Vector((0, -0.003, 0)), 0.0042, "pearl", "brooch_chain", w_torso, seg=10, rings=6)

    # ---- belt, piping, buckle and tassels ---------------------------------------
    vloft(mb, [(1.030, 0.155, 0.111, 0, 0.003), (1.036, 0.158, 0.113, 0, 0.003), (1.050, 0.159, 0.114, 0, 0.003),
               (1.064, 0.158, 0.113, 0, 0.003), (1.071, 0.155, 0.111, 0, 0.003)], "magenta", "belt", w_torso, n=80, exp=2.15, u_tiles=4.0, v_len=0.12, cap_start=False, cap_end=False)
    for z, R1, R2, rr in ((1.035, 0.157, 0.112, 0.0036), (1.067, 0.157, 0.112, 0.0036), (1.051, 0.159, 0.114, 0.0030)):
        pts = [Vector((R1 * math.copysign(abs(math.cos(a)) ** (2 / 2.15), math.cos(a)), 0.003 + R2 * math.copysign(abs(math.sin(a)) ** (2 / 2.15), math.sin(a)), z)) for a in [2 * PI * k / 90 for k in range(90)]]
        tube(mb, pts, rr, "gold", "belt_piping", w_torso, sides=8, closed=True, samples=2, u_tiles=6, v_len=0.06)
    # buckle
    byy = back_front_torso(0, 1.051) - 0.015
    bct = Vector((0, byy, 1.051)); n = Vector((0, -1, 0)); t = Vector((1, 0, 0))
    gem3(mb, bct, n, t, 0.021, 0.027, 0.016, "gold", "belt_buckle", w_torso, sides=12, offset=0.002)
    gem3(mb, bct + n * 0.016, n, t, 0.0135, 0.0185, 0.012, "gem", "belt_buckle", w_torso, sides=10, offset=0.003)
    fr = [bct + n * 0.008 + t * (0.025 * math.cos(2 * PI * q / 30)) + Vector((0, 0, 1)) * (0.032 * math.sin(2 * PI * q / 30)) for q in range(30)]
    tube(mb, fr, 0.0046, "gold", "belt_buckle", w_torso, sides=9, closed=True, samples=2, u_tiles=3, v_len=0.06)
    for s in (-1, 1):
        for k in (-1, 1):
            orb(mb, bct + n * 0.010 + t * (s * 0.034) + Vector((0, 0, 1)) * (k * 0.023), 0.0052, "pearl", "belt_buckle", w_torso, seg=12, rings=8)
        # hanging bead tassel
        tx = s * 0.082
        ty = back_front_torso(tx, 1.03) - 0.012
        pts = [Vector((tx, ty, 1.030)), Vector((tx * 1.05, ty - 0.004, 1.000)), Vector((tx * 1.08, ty - 0.006, 0.972))]
        tube(mb, pts, 0.0028, "gold", "belt_tassel", w_torso, sides=7, samples=3)
        for q, zz in enumerate((0.986, 0.968)):
            rr = 0.0075 if q == 0 else 0.0060
            orb(mb, Vector((tx * 1.06, ty - 0.006, zz)), rr, "gem_lite" if q == 0 else "pearl", "belt_tassel", w_torso, seg=14, rings=9)
        sweep(mb, [Vector((tx * 1.08, ty - 0.006, 0.963)), Vector((tx * 1.08, ty - 0.006, 0.946)), Vector((tx * 1.07, ty - 0.006, 0.928))], [0.0060, 0.0050, 0.0015], "gold", "belt_tassel", w_torso, sides=10, u_tiles=1, v_len=0.05)

    # ---- peplum hem piping and gold embroidery motifs ---------------------------
    hempts = []
    for j in range(nc):
        th = 2 * PI * j / nc
        z = hem_z(th) + 0.009
        rx, ry, cy = torso_at(z)
        k = smooth((1.075 - z) / 0.27)
        rr = 1.0 + 0.021 * k * math.sin(11 * th + 0.35) + 0.010 * k * math.sin(5 * th + 1.1) + 0.005 * k * math.sin(17 * th) + 0.011
        hempts.append(Vector((rx * rr * math.cos(th), cy + ry * rr * math.sin(th), z)))
    tube(mb, hempts, 0.0048, "gold", "hem_piping", w_torso, sides=8, closed=True, samples=2, u_tiles=8, v_len=0.06)
    hempts2 = []
    for j in range(nc):
        th = 2 * PI * j / nc
        z = hem_z(th) + 0.038
        rx, ry, cy = torso_at(z)
        k = smooth((1.075 - z) / 0.27)
        rr = 1.0 + 0.021 * k * math.sin(11 * th + 0.35) + 0.010 * k * math.sin(5 * th + 1.1) + 0.005 * k * math.sin(17 * th) + 0.008
        hempts2.append(Vector((rx * rr * math.cos(th), cy + ry * rr * math.sin(th), z)))
    tube(mb, hempts2, 0.0020, "gold", "hem_piping", w_torso, sides=6, closed=True, samples=2, u_tiles=9, v_len=0.06)
    # embroidered fleur scrolls around the skirt
    for k, th0 in enumerate([0.35, 0.95, 1.58, 2.22, 2.85, -0.35, -0.95, -1.58, -2.22, -2.85]):
        for sgn in (-1, 1):
            path = []
            for q in range(18):
                a = q / 17 * 2.0 * PI
                dth = sgn * (0.14 * math.cos(a) + 0.045 * math.cos(2 * a)) + (0.07 if sgn > 0 else -0.07)
                z = 0.930 - 0.012 * abs(th0) + 0.050 * math.sin(a) + 0.018 * math.sin(2 * a)
                th = th0 + dth
                rx, ry, cy = torso_at(z)
                kk = smooth((1.075 - z) / 0.27)
                rr = 1.0 + 0.021 * kk * math.sin(11 * th + 0.35) + 0.010 * kk * math.sin(5 * th + 1.1) + 0.005 * kk * math.sin(17 * th) + 0.007
                path.append(Vector((rx * rr * math.cos(th), cy + ry * rr * math.sin(th), z)))
            tube(mb, path, [0.0015, 0.0028, 0.0030, 0.0024, 0.0010], "gold", "skirt_embroidery", w_torso, sides=6, samples=2, taper_ends=True)
        # tiny central jewel at each motif
        th = th0
        z = 0.935 - 0.012 * abs(th0)
        rx, ry, cy = torso_at(z)
        kk = smooth((1.075 - z) / 0.27)
        rr = 1.0 + 0.021 * kk * math.sin(11 * th + 0.35) + 0.010 * kk * math.sin(5 * th + 1.1) + 0.005 * kk * math.sin(17 * th) + 0.009
        p = Vector((rx * rr * math.cos(th), cy + ry * rr * math.sin(th), z))
        n = Vector((math.cos(th) / max(rx, .01), math.sin(th) / max(ry, .01), 0)).normalized()
        t = Vector((-math.sin(th), math.cos(th), 0))
        orb(mb, p, (0.0070, 0.0070, 0.0070), "gem_lite" if k % 2 else "gem", "skirt_embroidery", w_torso, seg=14, rings=9)
    return mb


def vector_offset(v, dx, dy, dz):
    return Vector((v.x + dx, v.y + dy, v.z + dz))


def build_trousers(M):
    mb = MB("Sunghoon_Trousers")
    n = 72
    rows_by_side = {}
    for s, suf in ((1, ".L"), (-1, ".R")):
        rows = []
        zs = [0.345 + (0.975 - 0.345) * i / 38 for i in range(39)]
        for z in zs:
            rx, ry, cx, cy = interp_keys(LEG_KEYS, z)
            row = []
            for j in range(n):
                th = 2 * PI * j / n
                # soft leather folds at knee and upper thigh
                fold = 1 + 0.012 * math.sin(9 * th + z * 28) * gauss(z, 0.54, 0.07) + 0.008 * math.sin(5 * th - z * 17) * gauss(z, 0.80, 0.12)
                row.append(Vector((s * (cx + rx * fold * math.cos(th)), cy + ry * fold * math.sin(th), z)))
            rows.append(row)
        mb.grid(rows, "magenta", "trouser" + suf, w_leg(suf), u_tiles=2.4, v_len=0.22, cap_start=True, cap_end=True)
        rows_by_side[suf] = rows
        # purple side-seam stripe, outside of each thigh, with twin gold piping
        stripe = []
        for i in range(40):
            z = lerp(0.355, 0.955, i / 39)
            rx, ry, cx, cy = interp_keys(LEG_KEYS, z)
            fold = 1 + 0.012 * math.sin(0 + z * 28) * gauss(z, 0.54, 0.07) + 0.008 * math.sin(-z * 17) * gauss(z, 0.80, 0.12)
            th = 0.0 if s > 0 else PI
            x = s * (cx + (rx * fold + 0.003) * (1 if s > 0 else -1))
            # use uniform formula
            x = s * cx + s * (rx * fold + 0.003)
            stripe.append((Vector((x, cy + 0.003, z)), rx, fold))
        pts = [p for p, _, _ in stripe]
        radii = [(0.0035, 0.0155)] * len(pts)
        sweep(mb, pts, radii, "purple", "trouser_stripe" + suf, w_leg(suf), sides=10, hint=(0, -1, 0), u_tiles=1.4, v_len=0.13)
        for dy, rr in ((-0.0145, 0.0024), (0.0145, 0.0024)):
            pts2 = []
            for i, (p, rx, fold) in enumerate(stripe):
                z = p.z
                _, ry, cx, cy = interp_keys(LEG_KEYS, z)
                f = 1 + 0.012 * math.sin(0 + z * 28) * gauss(z, 0.54, 0.07) + 0.008 * math.sin(-z * 17) * gauss(z, 0.80, 0.12)
                # sit flush on the trouser surface, just beside the purple stripe
                pts2.append(Vector((p.x + s * 0.0016, cy + dy, z)))
            tube(mb, pts2, rr, "gold", "trouser_stripe" + suf, w_leg(suf), sides=7, samples=2, u_tiles=1, v_len=0.06)
    return mb


def build_boots(M):
    mb = MB("Sunghoon_Boots")
    for s, suf in ((1, ".L"), (-1, ".R")):
        cx = s * 0.104
        w = w_leg(suf)
        # ---- shaft of the polished cavalier boot --------------------------------
        rings = []
        for z, rx, ry in ((0.105, 0.058, 0.071), (0.130, 0.058, 0.070), (0.165, 0.055, 0.064), (0.210, 0.054, 0.060),
                          (0.270, 0.058, 0.065), (0.330, 0.063, 0.070), (0.375, 0.068, 0.074), (0.405, 0.070, 0.077)):
            rings.append((z, rx, ry, cx, 0.005))
        vloft(mb, rings, "indigo", "boot_shaft" + suf, w, n=48, u_tiles=2.4, v_len=0.16, cap_start=True, cap_end=True)
        # fold-over cuff
        crings = [(0.358, 0.070, 0.076, cx, 0.005), (0.367, 0.078, 0.085, cx, 0.005), (0.386, 0.082, 0.090, cx, 0.005),
                  (0.410, 0.083, 0.091, cx, 0.005), (0.432, 0.080, 0.088, cx, 0.005), (0.442, 0.074, 0.082, cx, 0.005), (0.444, 0.067, 0.075, cx, 0.005)]
        vloft(mb, crings, "indigo", "boot_cuff" + suf, w, n=56, u_tiles=2.8, v_len=0.12, cap_start=False, cap_end=True)
        for z, R1, R2 in ((0.439, 0.0775, 0.0855), (0.365, 0.0750, 0.0820), (0.407, 0.084, 0.092)):
            pts = [Vector((cx + R1 * math.cos(a), 0.005 + R2 * math.sin(a), z)) for a in [2 * PI * k / 72 for k in range(72)]]
            tube(mb, pts, 0.0038 if z != 0.407 else 0.0022, "gold", "boot_cuff_piping" + suf, w, sides=8, closed=True, samples=2, u_tiles=4, v_len=0.06)
        # sapphire-set gold buttons along the outside of the shaft
        for k, z in enumerate((0.18, 0.225, 0.27, 0.315)):
            rx, ry, _, _ = interp_keys(LEG_KEYS, z)
            # shaft radius at z roughly interpolation
            if z <= .21: rr = lerp(0.057, 0.054, (z - .13) / .08)
            elif z <= .27: rr = lerp(0.054, 0.058, (z - .21) / .06)
            else: rr = lerp(0.058, 0.065, (z - .27) / .06)
            c = Vector((cx + s * (rr + 0.003), 0.005, z))
            n = Vector((s, 0, 0.05)).normalized(); t = Vector((0, 1, 0))
            gem3(mb, c, n, t, 0.0065, 0.0090, 0.009, "gem_lite" if k % 2 else "gem", "boot_button" + suf, w, sides=8, offset=0.004)
            loop = [c + n * 0.004 + t * (0.0095 * math.cos(2 * PI * q / 20)) + n.cross(t).normalized() * (0.0125 * math.sin(2 * PI * q / 20)) for q in range(20)]
            tube(mb, loop, 0.0025, "gold", "boot_button" + suf, w, sides=7, closed=True, samples=2)
        # ---- foot upper lofted from heel to tapered toe ---------------------------
        stations = [(0.085, 0.038, 0.050, 0.148), (0.075, 0.048, 0.040, 0.168), (0.055, 0.060, 0.034, 0.172),
                    (0.025, 0.065, 0.033, 0.155), (-0.010, 0.065, 0.033, 0.130), (-0.050, 0.063, 0.033, 0.110),
                    (-0.095, 0.066, 0.033, 0.096), (-0.135, 0.067, 0.033, 0.083), (-0.175, 0.060, 0.034, 0.072),
                    (-0.205, 0.047, 0.036, 0.063), (-0.222, 0.025, 0.040, 0.054), (-0.228, 0.010, 0.044, 0.049)]
        def foot_points(st, scale=1.0, off=0.0, yshift=0.0):
            y, ww, zb, zt = st
            zc = (zb + zt) / 2; hh = (zt - zb) / 2
            row = []
            for a in [2 * PI * j / 44 for j in range(44)]:
                ca, sa = math.cos(a), math.sin(a)
                x = (ww * scale + off) * math.copysign(abs(ca) ** 0.78, ca)
                z = zc + (hh * scale + off) * math.copysign(abs(sa) ** 0.78, sa)
                row.append(Vector((cx + x, y + yshift, z)))
            return row
        rows = [foot_points(st) for st in stations]
        mb.grid(rows, "indigo", "boot_foot" + suf, w, u_tiles=2.6, v_len=0.13, cap_start=True, cap_end=True)
        # toe cap overlay for a constructed shoe look
        toe_st = [(-0.130, 0.067, 0.033, 0.085), (-0.150, 0.067, 0.033, 0.080), (-0.175, 0.060, 0.034, 0.072),
                  (-0.195, 0.052, 0.035, 0.066), (-0.215, 0.034, 0.038, 0.058), (-0.228, 0.010, 0.044, 0.049)]
        rows = [foot_points(st, 1.018, 0.0022) for st in toe_st]
        mb.grid(rows, "indigo", "boot_toe" + suf, w, u_tiles=2.0, v_len=0.12, cap_start=False, cap_end=True)
        # gold piping at the toe-cap seam (arc in cross-section)
        arc = []
        st = toe_st[0]
        y, ww, zb, zt = st
        zc = (zb + zt) / 2; hh = (zt - zb) / 2
        for a in [0.12 + (PI - 0.24) * q / 21 for q in range(22)]:
            ca, sa = math.cos(a), math.sin(a)
            arc.append(Vector((cx + (ww + 0.004) * math.copysign(abs(ca) ** 0.78, ca), y - 0.002, zc + (hh + 0.0045) * math.copysign(abs(sa) ** 0.78, sa))))
        tube(mb, arc, 0.0038, "gold", "boot_toe_piping" + suf, w, sides=8, samples=2, u_tiles=3, v_len=0.06)
        # instep strap and ornate buckle
        sy = -0.048
        st = (-0.050, 0.063, 0.033, 0.110)
        y, ww, zb, zt = st
        zc = (zb + zt) / 2; hh = (zt - zb) / 2
        def foot_pt(a, off=0.004, dy=0.0):
            ca, sa = math.cos(a), math.sin(a)
            return Vector((cx + (ww + off) * math.copysign(abs(ca) ** 0.78, ca), sy + dy, zc + (hh + off) * math.copysign(abs(sa) ** 0.78, sa)))
        A = [foot_pt(0.22 + (PI - 0.44) * q / 22, 0.006, -0.012) for q in range(23)]
        B = [foot_pt(0.22 + (PI - 0.44) * q / 22, 0.008, 0.012) for q in range(23)]
        ba = mb.add_vertices(A, "boot_strap" + suf, w); bb = mb.add_vertices(B, "boot_strap" + suf, w)
        for q in range(22):
            mb.face((ba + q, ba + q + 1, bb + q + 1, bb + q), "indigo", [(q * .06, 0), ((q + 1) * .06, 0), ((q + 1) * .06, .12), (q * .06, .12)])
            mb.face((ba + q, bb + q, bb + q + 1, ba + q + 1), "indigo", [(q * .06, 0), (q * .06, .12), ((q + 1) * .06, .12), ((q + 1) * .06, 0)])
        for dy in (-0.016, 0.016):
            tube(mb, [foot_pt(0.20 + (PI - 0.40) * q / 22, 0.008, dy) for q in range(23)], 0.0032, "gold", "boot_strap" + suf, w, sides=8, samples=2)
        # buckle on the instep top
        bc = Vector((cx, sy, zt + 0.014))
        n = Vector((0, -0.28, 0.96)).normalized(); t = Vector((1, 0, 0))
        gem3(mb, bc, n, t, 0.013, 0.018, 0.012, "gold", "boot_buckle" + suf, w, sides=10, offset=0.0)
        gem3(mb, bc + n * 0.013, n, t, 0.0085, 0.012, 0.009, "gem_lite", "boot_buckle" + suf, w, sides=8, offset=0.0)
        # ---- sole (raised heel, separate welt) -----------------------------------
        sole_st = [(0.094, 0.032), (0.084, 0.044), (0.060, 0.058), (0.020, 0.064), (-0.030, 0.065), (-0.085, 0.067),
                   (-0.140, 0.070), (-0.185, 0.065), (-0.215, 0.053), (-0.234, 0.030), (-0.238, 0.010)]
        def outline(stations_, grow=0.0):
            left = [Vector((cx - ww - grow, y, 0)) for y, ww in stations_]
            right = [Vector((cx + ww + grow, y, 0)) for y, ww in reversed(stations_)]
            return left + right
        ol = outline(sole_st, 0.004)
        rows = [[Vector((p.x, p.y, z)) for p in ol] for z in (0.012, 0.019, 0.028, 0.035)]
        mb.grid(rows, "sole", "boot_sole" + suf, w, u_tiles=3.0, v_len=0.10, cap_start=True, cap_end=True)
        # stacked heel block
        heel_st = [(0.098, 0.030), (0.088, 0.045), (0.060, 0.054), (0.028, 0.058), (0.015, 0.050)]
        hol = outline(heel_st, 0.005)
        rows = [[Vector((p.x, p.y, z)) for p in hol] for z in (0.000, 0.007, 0.027, 0.042)]
        mb.grid(rows, "heel", "boot_heel" + suf, w, u_tiles=2.0, v_len=0.08, cap_start=True, cap_end=True)
        # gold welt piping along sole top edge
        wp = outline(sole_st, 0.006)
        pts = [Vector((p.x, p.y, 0.037)) for p in wp]
        tube(mb, pts, 0.0034, "gold", "boot_welt" + suf, w, sides=8, closed=True, samples=2, u_tiles=4, v_len=0.06)
    return mb


# ===========================================================================
# arms, puff sleeves, cuffs, articulated hands
# ===========================================================================
def arm_catmull(S, E, W, samples=14):
    # extend through wrist slightly to form a full forearm bell
    pts = catmull([S, E, W], samples)
    return pts


def seg_radius(t, keys):
    return interp_keys(keys, t)


def build_arms(M):
    """Magenta fitted under-sleeves, satin puff sleeves, slashes and ornate bell cuffs."""
    mb_tight = MB("Sunghoon_Undersleeves")
    mb_puff = MB("Sunghoon_PuffSleeves")
    mb_cuff = MB("Sunghoon_Cuffs")
    for s, suf in ((1, ".L"), (-1, ".R")):
        S, E, W = (SH_L, EL_L, WR_L) if s > 0 else (SH_R, EL_R, WR_R)
        wf = w_arm(suf, s)
        # fitted sleeve path with a smooth elbow bend
        path = arm_catmull(S, E, W, samples=12)
        # remove duplicate ends if any; add shoulder / wrist extension
        dirS = norm(E - S); dirW = norm(W - E)
        path = [S - dirS * 0.02] + path + [W + dirW * 0.028]
        rr = []
        for i in range(len(path)):
            t = i / (len(path) - 1)
            r = interp_keys([(0.0, (0.049, 0.050)), (0.16, (0.047, 0.048)), (0.48, (0.040, 0.041)), (0.56, (0.039, 0.039)),
                             (0.76, (0.039, 0.037)), (0.93, (0.031, 0.030)), (1.0, (0.028, 0.028))], t)
            rr.append(r)
        sweep(mb_tight, path, rr, "magenta", "undersleeve" + suf, wf, sides=28, hint=(0, -1, 0), u_tiles=2.2, v_len=0.15, cap_start=True, cap_end=True)

        # ---- puff sleeve: gathered at shoulder and cuff with a full bulb ----------
        tdir = norm(E - S); length = (E - S).length
        hint = Vector((0, -1, 0))
        u = hint.cross(tdir).normalized(); v = tdir.cross(u).normalized()
        s_keys = [(0.0, 0.062, 0.063), (0.10, 0.082, 0.084), (0.26, 0.099, 0.100), (0.42, 0.099, 0.098),
                  (0.56, 0.083, 0.084), (0.67, 0.061, 0.063), (0.70, 0.056, 0.058)]
        nr, npuff = 26, 88
        def puff_pt(sv, a, lift=0.0):
            rx, ry = interp_keys([(k[0], (k[1], k[2])) for k in s_keys], sv)
            gathers = gauss(sv, 0.02, 0.13) * 0.040 + gauss(sv, 0.67, 0.085) * 0.050
            g = 1.0 + gathers * math.cos(14 * a + 0.5) + 0.010 * math.sin(7 * a + sv * 9) + lift
            cen = S + tdir * (length * sv + 0.010)
            return cen + u * (rx * g * math.cos(a)) + v * (ry * g * math.sin(a))
        rows = [[puff_pt(sv, 2 * PI * j / npuff) for j in range(npuff)] for sv in [k[0] for k in s_keys[:1]] + [0.015 + 0.685 * i / (nr - 1) for i in range(nr - 1)]]
        mb_puff.grid(rows, "puff", "puff_sleeve" + suf, wf, u_tiles=5.0, v_len=0.20, cap_start=True, cap_end=False)
        # gathered end band and gold piping
        for sv, rad in ((0.695, 0.0040), (0.672, 0.0030)):
            pts = [puff_pt(sv, 2 * PI * j / 80, 0.006) for j in range(80)]
            tube(mb_puff, pts, rad, "gold", "puff_piping" + suf, wf, sides=8, closed=True, samples=2, u_tiles=4, v_len=0.06)
        # magenta slashed-ribbon insets following the puff surface
        slit_angles = [-0.45, 0.38, 1.16, 1.95, 2.72, 3.50, 4.25, 5.0] if s > 0 else [-0.20, 0.52, 1.25, 2.02, 2.80, 3.55, 4.30, 5.05]
        for ia, ang in enumerate(slit_angles[:6]):
            s0, s1 = 0.17 + 0.018 * (ia % 3), 0.615 - 0.018 * (ia % 2)
            ss = [s0 + (s1 - s0) * q / 12 for q in range(13)]
            left, right = [], []
            for q, sv in enumerate(ss):
                t = q / 12
                half = 0.17 * math.sin(PI * t) ** 0.68 + 0.012
                left.append([puff_pt(sv, ang + half * k / 3, 0.012 + 0.002 * math.sin(PI * k / 3)) for k in range(4)])
                right.append([puff_pt(sv, ang - half * k / 3, 0.012 + 0.002 * math.sin(PI * k / 3)) for k in range(4)])
            # magenta slash leaf as a raised satin strip
            for k in range(3):
                A = [left[q][k] for q in range(13)]; B = [left[q][k + 1] for q in range(13)]
                ba = mb_puff.add_vertices(A, "puff_slash" + suf, wf); bb = mb_puff.add_vertices(B, "puff_slash" + suf, wf)
                for q in range(12):
                    mb_puff.face((ba + q, ba + q + 1, bb + q + 1, bb + q), "ribbon", [(q * .05, k * .08), ((q + 1) * .05, k * .08), ((q + 1) * .05, (k + 1) * .08), (q * .05, (k + 1) * .08)])
                A = [right[q][k] for q in range(13)]; B = [right[q][k + 1] for q in range(13)]
                ba = mb_puff.add_vertices(A, "puff_slash" + suf, wf); bb = mb_puff.add_vertices(B, "puff_slash" + suf, wf)
                for q in range(12):
                    mb_puff.face((ba + q, bb + q, bb + q + 1, ba + q + 1), "ribbon", [(q * .05, k * .08), (q * .05, (k + 1) * .08), ((q + 1) * .05, (k + 1) * .08), ((q + 1) * .05, k * .08)])
            # gold piping down both edges of each slash
            for edge in (left, right):
                pts = [edge[q][3] if edge is left else edge[q][0] for q in range(13)]
                tube(mb_puff, pts, [0.0018, 0.0030, 0.0024, 0.0010], "gold", "puff_slash" + suf, wf, sides=6, samples=2, taper_ends=True)
            # little tied ribbon bow at the bottom of alternating slashes
            if ia % 2 == 0:
                cpt = puff_pt(s1, ang, 0.018)
                outn = (u * math.cos(ang) * 0.9 + v * math.sin(ang) * 0.9).normalized()
                for sg in (-1, 1):
                    bow = [cpt, cpt + outn * 0.008 + v.cross(tdir).normalized() * (sg * 0.016) + tdir * 0.010,
                           cpt + outn * 0.012 + v.cross(tdir).normalized() * (sg * 0.028) + tdir * 0.004,
                           cpt + outn * 0.008 + v.cross(tdir).normalized() * (sg * 0.014) - tdir * 0.004, cpt]
                    tube(mb_puff, bow, [(0.0050, 0.0035)] * 5, "ribbon", "puff_bow" + suf, wf, sides=8, samples=3)
                    orb(mb_puff, cpt + outn * 0.012, 0.0075, "gold", "puff_bow" + suf, wf, seg=14, rings=9)
                    tail = [cpt, cpt + outn * 0.007 + tdir * 0.020 + v.cross(tdir).normalized() * (sg * 0.010),
                            cpt + outn * 0.004 + tdir * 0.044 + v.cross(tdir).normalized() * (sg * 0.020)]
                    tube(mb_puff, tail, [(0.0060, 0.0020), (0.0065, 0.0015), (0.0040, 0.0010)], "ribbon", "puff_bow" + suf, wf, sides=8, samples=4)
        # shoulder epaulette / gathered rosette knot with sapphire
        ep = S + tdir * (length * 0.105) + u * 0.022 - v * 0.020
        n = (u * 0.65 - v * 0.76).normalized()
        t = v.cross(u).normalized()
        gem3(mb_puff, ep, n, t, 0.012, 0.016, 0.010, "gem_lite" if s > 0 else "gem", "shoulder_epaulette" + suf, {"clavicle" + suf: 0.5, "upper_arm" + suf: 0.5}, sides=10, offset=0.006)
        for gg in range(2):
            r = 0.021 if gg == 0 else 0.026
            loop = [ep + n * 0.005 + t * (r * math.cos(2 * PI * q / 24)) + n.cross(t).normalized() * (r * 1.15 * math.sin(2 * PI * q / 24)) for q in range(24)]
            tube(mb_puff, loop, 0.0040 if gg == 0 else 0.0028, "gold", "shoulder_epaulette" + suf, {"clavicle" + suf: 0.5, "upper_arm" + suf: 0.5}, sides=8, closed=True, samples=2, u_tiles=2, v_len=0.06)

        # ---- ornate bell cuff at the wrist ---------------------------------------
        fdir = norm(W - E)
        fu = hint.cross(fdir).normalized(); fv = fdir.cross(fu).normalized()
        cuff_centers = [W - fdir * 0.090, W - fdir * 0.060, W - fdir * 0.025, W + fdir * 0.004, W + fdir * 0.018, W + fdir * 0.030]
        cuff_radii = [(0.036, 0.035), (0.044, 0.043), (0.054, 0.053), (0.062, 0.060), (0.066, 0.064), (0.064, 0.062)]
        rows = []
        ncr = 22
        for i in range(ncr + 1):
            sv = i / ncr
            q = sv * (len(cuff_centers) - 1)
            k = min(int(q), len(cuff_centers) - 2); ft = q - k
            cen = cuff_centers[k].lerp(cuff_centers[k + 1], ft)
            ru, rv = lerp(cuff_radii[k][0], cuff_radii[k + 1][0], ft), lerp(cuff_radii[k][1], cuff_radii[k + 1][1], ft)
            row = []
            for j in range(64):
                a = 2 * PI * j / 64
                # scalloped embroidered edge: soft petal fluting
                petal = 1.0 + sv ** 2 * 0.055 * math.cos(8 * a + 0.5)
                row.append(cen + fu * (ru * petal * math.cos(a)) + fv * (rv * petal * math.sin(a)))
            rows.append(row)
        cuff_rows = rows
        mb_cuff.grid(cuff_rows, "magenta", "cuff" + suf, wf, u_tiles=3.0, v_len=0.12, cap_start=False, cap_end=True)
        # inner pale-pink ruffle peeking out of the cuff mouth
        for i, (rr1, rr2, off) in enumerate(((0.058, 0.064, 0.012), (0.050, 0.060, 0.020))):
            rows = []
            for q in range(8):
                sv = q / 7
                cen = W + fdir * (0.006 + i * 0.008 + 0.020 * sv)
                row = []
                for j in range(72):
                    a = 2 * PI * j / 72
                    r = lerp(rr1, rr2, sv) * (1 + 0.10 * sv * math.cos(16 * a + i))
                    row.append(cen + fu * (r * math.cos(a)) + fv * (r * math.sin(a)))
                rows.append(row)
            mb_cuff.grid(rows, "puff" if i == 0 else "purple", "cuff_ruffle" + suf, wf, u_tiles=4.0, v_len=0.12, cap_start=False, cap_end=False)
        # gold rim piping on cuff
        for idx, rr in ((20, 0.0038), (10, 0.0028), (4, 0.0030)):
            # use interpolated center
            q = idx / ncr * (len(cuff_centers) - 1); k = min(int(q), len(cuff_centers) - 2); ft = q - k
            cen = cuff_centers[k].lerp(cuff_centers[k + 1], ft)
            pts = [p.copy() for p in cuff_rows[idx]]
            pts = [cen + (p - cen) * 1.012 for p in pts]
            tube(mb_cuff, pts, rr, "gold", "cuff_piping" + suf, wf, sides=8, closed=True, samples=2, u_tiles=4, v_len=0.06)
        # gold filigree scrollwork around the cuff circumference
        for k in range(8):
            a0 = 2 * PI * k / 8 + 0.2
            path = []
            for q in range(16):
                a = q / 15 * 1.7 * PI
                da = 0.075 * math.cos(a) + 0.025 * math.cos(2 * a)
                cen = W - fdir * 0.040
                # blend onto bell surface radius at this position
                petal = 1.0 + 0.030 * math.cos(8 * (a0 + da) + 0.5)
                rr = 0.055 * petal
                path.append(cen + fdir * (-0.038 + 0.028 * math.sin(a) - 20 * 0.0) + fu * (rr * math.cos(a0 + da)) + fv * (rr * math.sin(a0 + da)))
            # simpler loop center on the available bell zone
            cen = W - fdir * 0.044
            path2 = []
            for q in range(16):
                a = q / 15 * 1.8 * PI
                da = 0.090 * math.cos(a) + 0.035 * math.cos(2 * a)
                dz = 0.020 * math.sin(a)
                rr = 0.0575
                path2.append(cen + fdir * dz + fu * (rr * math.cos(a0 + da)) + fv * (rr * math.sin(a0 + da)))
            tube(mb_cuff, path2, [0.0014, 0.0028, 0.0026, 0.0012], "gold", "cuff_embroidery" + suf, wf, sides=6, samples=2, taper_ends=True)
        # jeweled cuff clasp on the outer/front side
        aa = 0.55
        cp = W - fdir * 0.022 + (fu * math.cos(aa) + fv * math.sin(aa)) * 0.066
        cn = (fu * math.cos(aa) + fv * math.sin(aa)).normalized()
        ct = fdir.cross(cn).normalized()
        gem3(mb_cuff, cp, cn, ct, 0.010, 0.014, 0.010, "gem_lite", "cuff_jewel" + suf, wf, sides=10, offset=0.003)
        loop = [cp + cn * 0.003 + ct * (0.0145 * math.cos(2 * PI * q / 22)) + fdir * (0.019 * math.sin(2 * PI * q / 22)) for q in range(22)]
        tube(mb_cuff, loop, 0.0032, "gold", "cuff_jewel" + suf, wf, sides=8, closed=True, samples=2)
    return mb_tight, mb_puff, mb_cuff


def oval_patch(mb, center, n, along, half_w, half_l, half_t, mat, part, w, seg=14, rings=6):
    """Small raised nail patch: ellipsoid oriented by outward normal n and length along."""
    n = Vector(n).normalized(); l = (Vector(along) - n * Vector(along).dot(n)).normalized(); s = n.cross(l).normalized()
    c = Vector(center)
    rows = []
    for i in range(rings + 1):
        phi = -PI / 2 + PI * i / rings
        row = []
        for j in range(seg):
            a = 2 * PI * j / seg
            row.append(c + s * (half_w * math.cos(phi) * math.cos(a)) + l * (half_l * math.cos(phi) * math.sin(a)) + n * (half_t * (math.sin(phi) * 0.75 + 0.35)))
        rows.append(row)
    mb.grid(rows, mat, part, w, u_tiles=1.0, v_len=0.04)


def build_hands(M):
    mb = MB("Sunghoon_Hands")
    # ---------------- left hand: open, articulated, graceful --------------------
    d, u, n = left_hand_basis()
    wr = WR_L
    w_hand = lambda p, i=None: {"hand.L": 1.0} if (p - wr).dot(d) > 0.012 else {"forearm.L": 0.25, "hand.L": 0.75}
    # wrist stub blending into forearm
    sweep(mb, [wr - d * 0.030, wr - d * 0.012, wr + d * 0.008, wr + d * 0.022], [(0.027, 0.025), (0.027, 0.023), (0.027, 0.020), (0.028, 0.018)], "skin", "wrist.L", lambda p, i=None: {"forearm.L": 0.55, "hand.L": 0.45} if i < 20 else {"hand.L": 1.0}, sides=24, hint=n, u_tiles=1, v_len=0.09)
    # palm as an organic rounded loft
    centers = [wr + d * 0.014, wr + d * 0.032, wr + d * 0.052, wr + d * 0.073, wr + d * 0.088]
    halfw = [0.025, 0.032, 0.0365, 0.0375, 0.033]
    halfth = [0.013, 0.016, 0.017, 0.016, 0.012]
    rows = []
    for k in range(5):
        row = []
        for j in range(36):
            a = 2 * PI * j / 36
            ca, sa = math.cos(a), math.sin(a)
            # slightly boxy cuff-shaped cross-section
            row.append(centers[k] + u * (halfw[k] * math.copysign(abs(ca) ** 0.72, ca)) + n * (halfth[k] * math.copysign(abs(sa) ** 0.80, sa)))
        rows.append(row)
    mb.grid(rows, "skin", "palm.L", "hand.L", u_tiles=1.0, v_len=0.09, cap_start=True, cap_end=True)
    # thenar pad and knuckle ridge hints
    orb(mb, wr + d * 0.042 - u * 0.020 + n * 0.007, (0.018, 0.014, 0.017), "skin", "palm.L", "hand.L", seg=20, rings=12)
    fingers = left_finger_paths()
    for fn, pts in fingers.items():
        if fn == "thumb":
            base_r = 0.0100; tip_r = 0.0062
        else:
            base_r = {"index": 0.0088, "middle": 0.0092, "ring": 0.0086, "pinky": 0.0074}[fn]; tip_r = base_r * 0.68
        cps = catmull(pts, 6)
        npt = len(cps)
        rr = []
        for k in range(npt):
            t = k / (npt - 1)
            # knuckles at ~.33 and .67 with subtle swelling and tapered tips
            base = lerp(base_r, tip_r, t)
            swell = 1.0 + 0.07 * gauss(t, 0.33, 0.055) + 0.055 * gauss(t, 0.67, 0.05) - 0.10 * gauss(t, 0.50, 0.04) - 0.09 * gauss(t, 0.86, 0.04)
            rr.append((base * swell, base * swell * 0.94))
        wf = w_finger(".L", fn, pts)
        sweep(mb, cps, rr, "skin", "finger_" + fn + ".L", wf, sides=16, hint=n, u_tiles=1.0, v_len=0.06, cap_start=True, cap_end=True)
        # nail on the back (+n side) of the last phalanx
        t_dir = (cps[-1] - cps[-4]).normalized()
        tipc = cps[-1].lerp(cps[-3], 0.22)
        nrm = (n - t_dir * n.dot(t_dir)).normalized()
        oval_patch(mb, tipc + nrm * (tip_r * 0.88), nrm, t_dir, base_r * 0.68, base_r * 1.35, 0.0016, "nail", "nail_" + fn + ".L", wf, seg=14, rings=6)
        # knuckle crease lines on the back
        for jt in (0.33, 0.67):
            idx = int(jt * (npt - 1)); cp = cps[idx]
            tng = (cps[idx + 1] - cps[idx - 1]).normalized(); back = (n - tng * n.dot(tng)).normalized(); across = back.cross(tng).normalized()
            r_here = rr[idx][0]
            for off in (-0.003, 0.0, 0.003):
                a = cp + back * (r_here * 0.985) + across * off
                b = cp + back * (r_here * 0.94) + across * off + tng * 0.0022
                tube(mb, [a, b, a - tng * 0.0020], 0.00055, "ear_inner", "finger_crease.L", wf, sides=5, samples=2)

    # ---------------- right hand: fingers curled around the scepter --------------
    wr = WR_R
    hand_tail = Vector((STAFF_X + 0.020, STAFF_Y + 0.030, 1.303))
    dh = norm(hand_tail - wr)
    nh = norm((-0.60, -0.62, 0.50))
    nh = norm(nh - dh * dh.dot(nh))
    uh = nh.cross(dh).normalized()
    w_handR = lambda p, i=None: {"hand.R": 1.0} if (p - wr).dot(dh) > 0.010 else {"forearm.R": 0.3, "hand.R": 0.7}
    sweep(mb, [wr - dh * 0.030, wr - dh * 0.010, wr + dh * 0.010, wr + dh * 0.022], [(0.026, 0.025), (0.026, 0.024), (0.027, 0.022), (0.030, 0.021)], "skin", "wrist.R", w_handR, sides=24, hint=nh, u_tiles=1, v_len=0.09)
    centers = [wr + dh * 0.012, wr + dh * 0.030, wr + dh * 0.050, wr + dh * 0.070, wr + dh * 0.084]
    halfw = [0.024, 0.032, 0.036, 0.036, 0.031]
    halfth = [0.013, 0.017, 0.018, 0.017, 0.012]
    rows = []
    for k in range(5):
        row = []
        for j in range(36):
            a = 2 * PI * j / 36; ca, sa = math.cos(a), math.sin(a)
            row.append(centers[k] + uh * (halfw[k] * math.copysign(abs(ca) ** 0.72, ca)) + nh * (halfth[k] * math.copysign(abs(sa) ** 0.80, sa)))
        rows.append(row)
    mb.grid(rows, "skin", "palm.R", "hand.R", u_tiles=1.0, v_len=0.09, cap_start=True, cap_end=True)
    orb(mb, wr + dh * 0.045 - uh * 0.016 + nh * 0.008, (0.019, 0.014, 0.017), "skin", "palm.R", "hand.R", seg=20, rings=12, rot=(0, 0, 0.4))
    fingers = right_finger_paths()
    for fn, pts in fingers.items():
        base_r = {"thumb": 0.0100, "index": 0.0084, "middle": 0.0088, "ring": 0.0083, "pinky": 0.0072}[fn]
        tip_r = base_r * 0.70
        cps = catmull(pts, 6)
        npt = len(cps)
        rr = []
        for k in range(npt):
            t = k / (npt - 1)
            base = lerp(base_r, tip_r, t)
            swell = 1.0 + 0.07 * gauss(t, 0.33, 0.06) + 0.05 * gauss(t, 0.67, 0.05) - 0.08 * gauss(t, 0.50, 0.045)
            rr.append((base * swell, base * swell * 0.95))
        wf = w_finger(".R", fn, pts)
        sweep(mb, cps, rr, "skin", "finger_" + fn + ".R", wf, sides=16, hint=(0, 0, 1), u_tiles=1.0, v_len=0.06, cap_start=True, cap_end=True)
        # nails: on the outside of the curled fingertip, radial away from the staff
        tip = cps[-1]
        radial = Vector((tip.x - STAFF_X, tip.y - STAFF_Y, 0.15)).normalized()
        t_dir = (cps[-1] - cps[-4]).normalized()
        nrm = (radial - t_dir * radial.dot(t_dir)).normalized()
        oval_patch(mb, tip.lerp(cps[-3], 0.25) + nrm * (tip_r * 0.86), nrm, t_dir, base_r * 0.64, base_r * 1.25, 0.0015, "nail", "nail_" + fn + ".R", wf, seg=14, rings=6)
    return mb
