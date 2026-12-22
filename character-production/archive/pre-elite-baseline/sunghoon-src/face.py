"""Head, integrated facial sculpt, eyes, lids, brows, lips and beauty marks."""
from __future__ import annotations
import math
from mathutils import Vector, Euler
from build_core import MB, V, PI, gauss, smooth, orb, tube, sweep, catmull
from skeleton import left_hand_basis, left_finger_paths, right_finger_paths, w_finger

HEAD_CX, HEAD_CY, HEAD_CZ = 0.0, -0.002, 1.665
HEAD_RX, HEAD_RY, HEAD_RZ = 0.0755, 0.0945, 0.147
HEAD_PTS = []


def head_point(theta, phi):
    u = math.cos(phi)
    sp = math.sin(phi)
    z = HEAD_CZ + HEAD_RZ * sp
    x = HEAD_RX * u * math.cos(theta)
    y = HEAD_CY + HEAD_RY * u * math.sin(theta)
    fr = max(0.0, -math.sin(theta))
    # tapered oval / V-line jaw
    lower = max(0.0, (1.662 - z) / 0.145)
    jaw = 1.0 - 0.36 * (lower ** 1.58)
    # gentle narrowing at temples, fuller cheekbones
    x *= jaw
    x += math.copysign(0.0045, x) * gauss(abs(x), 0.049, 0.018) * gauss(z, 1.655, 0.020) * (1 if abs(x) > 1e-5 else 0)
    # slightly flatten the upper skull sides
    x *= 1.0 - 0.045 * gauss(z, 1.76, 0.04)
    fm = smooth(fr * 1.6) if fr > 0 else 0.0
    d = 0.0
    ax = abs(x)
    # forehead / temples
    d += 0.0025 * gauss(z, 1.735, 0.028) * gauss(x, 0, 0.050)
    # brow ridge
    d += 0.0048 * gauss(ax, 0.030, 0.022) * gauss(z, 1.7075, 0.011)
    # eye sockets
    d -= 0.0068 * gauss(ax, 0.031, 0.019) * gauss(z, 1.677, 0.012)
    # cheekbones and soft cheeks
    d += 0.0040 * gauss(ax, 0.047, 0.020) * gauss(z, 1.647, 0.019)
    d += 0.0022 * gauss(ax, 0.040, 0.020) * gauss(z, 1.615, 0.017)
    # subtle hollow under cheekbone
    d -= 0.0018 * gauss(ax, 0.044, 0.014) * gauss(z, 1.600, 0.014)
    # nose: slim straight bridge, defined tip
    bridge = 0.0165 * gauss(x, 0.0, 0.0102) * smooth((z - 1.636) / 0.024) * smooth((1.708 - z) / 0.022)
    tip = 0.0285 * gauss(x, 0.0, 0.0150) * gauss(z, 1.6405, 0.0118)
    col = 0.010 * gauss(x, 0.0, 0.012) * gauss(z, 1.631, 0.008)
    d += bridge + tip + col
    # philtrum groove and mouth mound
    d -= 0.0018 * gauss(x, 0.0, 0.0042) * gauss(z, 1.606, 0.006)
    d += 0.0042 * gauss(x, 0.0, 0.034) * gauss(z, 1.592, 0.019)
    # lip volumes
    d += 0.0060 * gauss(x, 0.0, 0.023) * gauss(z, 1.598, 0.0060)
    d += 0.0064 * gauss(x, 0.0, 0.025) * gauss(z, 1.582, 0.0070)
    d -= 0.0030 * gauss(x, 0.0, 0.027) * gauss(z, 1.590, 0.0035)
    # chin and jawline
    d += 0.0065 * gauss(x, 0.0, 0.019) * gauss(z, 1.552, 0.015)
    d -= 0.0020 * gauss(x, 0.0, 0.015) * gauss(z, 1.568, 0.007)
    d -= 0.0020 * gauss(ax, 0.027, 0.006) * gauss(z, 1.612, 0.013)
    # forward chin offset
    y -= (d * fm + 0.0020 * gauss(x, 0, 0.022) * gauss(z, 1.554, 0.022) * fm)
    return Vector((x, y, z))


def build_head_cloud(nc=100, nr=84):
    global HEAD_PTS
    HEAD_PTS = []
    for i in range(nr + 1):
        phi = -PI / 2 + PI * i / nr
        for j in range(nc):
            th = 2 * PI * j / nc
            p = head_point(th, phi)
            if p.y < 0.005:
                HEAD_PTS.append(p)


def front_y(x, z):
    """Approximate front head surface Y at (x,z) using the dense sculpt samples."""
    if not HEAD_PTS:
        build_head_cloud()
    best = None
    bd = 1e9
    for p in HEAD_PTS:
        d = (p.x - x) ** 2 + ((p.z - z) * 0.85) ** 2
        if d < bd:
            bd = d
            best = p
    return best.y


def build_face(M):
    mb = MB("Sunghoon_Face")
    build_head_cloud()
    # ---- sculpted head surface -------------------------------------------------
    nc, nr = 88, 68
    rows = []
    for i in range(nr + 1):
        phi = -PI / 2 + PI * i / nr
        rows.append([head_point(2 * PI * j / nc, phi) for j in range(nc)])
    mb.grid(rows, "skin", "head", "head", u_tiles=2.0, v_len=0.20, cap_start=True, cap_end=True)

    # ---- ears ------------------------------------------------------------------
    for s, suf in ((1, ".L"), (-1, ".R")):
        orb(mb, (s * 0.0755, 0.004, 1.661), (0.0120, 0.0210, 0.0325), "skin", "ear" + suf, "head", seg=24, rings=14, rot=(0.08, s * 0.18, s * 0.20))
        orb(mb, (s * 0.0800, -0.006, 1.662), (0.0046, 0.0100, 0.0190), "ear_inner", "ear_inner" + suf, "head", seg=18, rings=10, rot=(0.08, s * 0.18, s * 0.20))
        orb(mb, (s * 0.0812, -0.004, 1.653), (0.0036, 0.0058, 0.0082), "skin", "ear_lobe" + suf, "head", seg=16, rings=10)

    # ---- eyes ------------------------------------------------------------------
    ex, ez = 0.0305, 1.6780
    for s, suf in ((1, ".L"), (-1, ".R")):
        ey = -0.0836
        tilt = -s * 0.105
        # sclera
        orb(mb, (s * ex, ey, ez), (0.0165, 0.0108, 0.0110), "eye_white", "eye_white" + suf, "head", seg=28, rings=16, rot=(0, tilt, 0))
        # iris: flattened detailed textured dome
        ic = Vector((s * (ex - 0.0005), ey - 0.0105, ez - 0.0004))
        orb(mb, ic, (0.0076, 0.0026, 0.0082), "iris", "iris" + suf, "head", seg=28, rings=14, rot=(0, tilt, 0), u_tiles=1.0, v_len=0.03)
        # pupil + catchlight
        orb(mb, (ic.x, ic.y - 0.0020, ic.z + 0.0001), (0.0034, 0.0013, 0.0040), "pupil", "pupil" + suf, "head", seg=18, rings=10, rot=(0, tilt, 0))
        orb(mb, (ic.x - 0.0022, ic.y - 0.0031, ic.z + 0.0025), (0.00125, 0.00065, 0.00135), "glint", "glint" + suf, "head", seg=14, rings=8)
        orb(mb, (ic.x + 0.0021, ic.y - 0.0029, ic.z - 0.0022), (0.00055, 0.0004, 0.0006), "glint", "glint2" + suf, "head", seg=10, rings=6)

        # upper eyelid band follows the eyeball surface
        def eye_arc(a, lrx, lrz, lift=0.0, yoff=0.0, zoff=0.0):
            xx = ex + lrx * math.cos(a)
            zz = ez + lrz * math.sin(a) + lift + zoff
            ux = (xx / 0.0165)
            uz = ((lrz * math.sin(a) + zoff) / 0.0110)
            sq = math.sqrt(max(0.10, 1.0 - ux * ux - uz * uz * 0.72))
            yy = ey - 0.0108 * sq - 0.0010 + yoff
            return Vector((s * xx, yy, zz))
        # upper lid: skin fold, thicker toward outer third
        us = [0.10 + (PI - 0.20) * k / 10 for k in range(11)]
        pts = [eye_arc(a, 0.0160, 0.0080, 0.0001, -0.0005) for a in us]
        rr = [(0.0010 + 0.0019 * math.sin(PI * k / 10) ** 0.6, 0.0010 + 0.0012 * math.sin(PI * k / 10)) for k in range(11)]
        sweep(mb, pts, rr, "skin", "upper_lid" + suf, "head", sides=10, hint=(0, -1, 0), u_tiles=1, v_len=0.04)
        # dark upper lash line, slight outer flick
        ls = [0.16 + (PI - 0.42) * k / 9 for k in range(10)]
        lpts = [eye_arc(a, 0.0163, 0.0082, 0.0002, -0.0016) for a in ls]
        lpts.append(lpts[-1] + Vector((s * 0.0040, 0.0006, 0.0020)))
        lr = [(0.00055 + 0.00085 * math.sin(PI * (k / 10) ** 1.3) ** 0.7, 0.00055 + 0.0007 * math.sin(PI * (k / 10) ** 1.3) ** 0.7) for k in range(11)]
        sweep(mb, lpts, lr, "lash", "lash" + suf, "head", sides=8, hint=(0, -1, 0), u_tiles=1, v_len=0.04)
        # two small outer lashes for a cool, lifted eye
        for q, (aa, dx, dz) in enumerate(((0.36, 0.0048, 0.0030), (0.55, 0.0043, 0.0042))):
            base = eye_arc(aa, 0.0163, 0.0082, 0.0002, -0.0017)
            p1 = base + Vector((s * dx * 0.45, -0.0005, dz * 0.35))
            p2 = base + Vector((s * dx, 0.0002, dz))
            sweep(mb, [base, p1, p2], [0.00055, 0.00042, 0.00007], "lash", "lash" + suf, "head", sides=6, hint=(0, -1, 0))
        # lower lid / aegyo-sal hint
        ll = [PI + 0.14 + (PI - 0.30) * k / 9 for k in range(10)]
        lpts2 = [eye_arc(a, 0.0160, 0.0094, 0.0, -0.0002) for a in ll]
        lr2 = [(0.00065 + 0.0007 * math.sin(PI * k / 9), 0.0006 + 0.0005 * math.sin(PI * k / 9)) for k in range(10)]
        sweep(mb, lpts2, lr2, "skin", "lower_lid" + suf, "head", sides=8, hint=(0, -1, 0))
        lash2 = [eye_arc(a, 0.01615, 0.0092, -0.0002, -0.0012) for a in ll[1:-1]]
        sweep(mb, lash2, [0.00042] * len(lash2), "lash", "lower_lash" + suf, "head", sides=6, hint=(0, -1, 0))
        # crease above upper lid (soft double eyelid line)
        cs = [0.32 + (PI - 0.64) * k / 8 for k in range(9)]
        cpts = [eye_arc(a, 0.0180, 0.0108, 0.0016, 0.0030) for a in cs]
        cr = [(0.00055 + 0.00055 * math.sin(PI * k / 8), 0.00055 + 0.0004 * math.sin(PI * k / 8)) for k in range(9)]
        sweep(mb, cpts, cr, "skin", "eyelid_crease" + suf, "head", sides=6, hint=(0, -1, 0))

    # ---- eyebrows: tailored, sharply structured dark brows ----------------------
    for s, suf in ((1, ".L"), (-1, ".R")):
        xs = [0.0115, 0.019, 0.027, 0.036, 0.045, 0.053, 0.0605]
        zs = [1.6948, 1.6972, 1.6998, 1.7018, 1.7021, 1.7008, 1.6980]
        # outer tail slightly lower for a strong straight-to-arched brow
        pts = []
        for x, z in zip(xs, zs):
            pts.append(Vector((s * x, front_y(s * x, z) - 0.0018, z)))
        rr = [(0.00080, 0.00065), (0.0022, 0.0012), (0.0027, 0.00145), (0.0028, 0.00145), (0.0024, 0.0013), (0.0016, 0.0010), (0.00045, 0.0005)]
        # densify profile with smooth taper
        dense, rd = [], []
        for k in range(len(pts) - 1):
            for q in range(4):
                t = q / 4
                dense.append(pts[k].lerp(pts[k + 1], t))
                rd.append((rr[k][0] * (1 - t) + rr[k + 1][0] * t, rr[k][1] * (1 - t) + rr[k + 1][1] * t))
        dense.append(pts[-1]); rd.append(rr[-1])
        sweep(mb, dense, rd, "brow", "brow" + suf, "head", sides=10, hint=(0, -1, 0), u_tiles=1, v_len=0.05)
        # layered brow hairs (a few fine ridges on top)
        for q in (1, 3):
            sub = []
            for k in range(2, len(pts) - 1):
                x = xs[k] + (0.0006 * q)
                z = zs[k] + 0.0018 - 0.0010 * q
                sub.append(Vector((s * x, front_y(s * x, z) - 0.0038, z)))
            sweep(mb, sub, [(0.00055, 0.00045)] * len(sub), "brow", "brow" + suf, "head", sides=6, hint=(0, -1, 0))

    # ---- lips -------------------------------------------------------------------
    ux = [-0.0235, -0.018, -0.012, -0.006, 0.0, 0.006, 0.012, 0.018, 0.0235]
    uz = [1.5924, 1.5960, 1.5995, 1.6022, 1.6008, 1.6022, 1.5995, 1.5960, 1.5924]
    ur = [0.00065, 0.0018, 0.0024, 0.00215, 0.0019, 0.00215, 0.0024, 0.0018, 0.00065]
    up = [Vector((x, front_y(x, z) - 0.0022, z)) for x, z in zip(ux, uz)]
    sweep(mb, up, [(0.00055 + r, r * 0.72) for r in ur], "lip", "lip_upper", "head", sides=12, hint=(0, -1, 0), u_tiles=1, v_len=0.05, cap_start=True, cap_end=True)
    lx = [-0.0235, -0.0175, -0.011, -0.005, 0.0, 0.005, 0.011, 0.0175, 0.0235]
    lz = [1.5918, 1.5890, 1.5862, 1.5842, 1.5837, 1.5842, 1.5862, 1.5890, 1.5918]
    lr = [0.00065, 0.0018, 0.0029, 0.00335, 0.00355, 0.00335, 0.0029, 0.0018, 0.00065]
    lp = [Vector((x, front_y(x, z) - 0.0026, z)) for x, z in zip(lx, lz)]
    sweep(mb, lp, [(0.00060 + r, r * 0.78) for r in lr], "lip", "lip_lower", "head", sides=14, hint=(0, -1, 0), u_tiles=1, v_len=0.05, cap_start=True, cap_end=True)
    # mouth crease line
    mx = [-0.0225, -0.014, -0.006, 0.0, 0.006, 0.014, 0.0225]
    mp = [Vector((x, front_y(x, 1.591) - 0.0052, 1.5912 - 0.0002 * abs(x) / 0.0235)) for x in mx]
    sweep(mb, mp, [(0.00035 + 0.00045 * math.sin(PI * k / 6), 0.00045) for k in range(7)], "lip_dark", "mouth_line", "head", sides=6, hint=(0, -1, 0))
    # inner mouth cavity: hidden until jaw/mouth shapes open
    orb(mb, (0.0, -0.0785, 1.5905), (0.0195, 0.0080, 0.0060), "lip_dark", "mouth_inner", "head", seg=24, rings=12)

    # ---- nose refinement: alar wings and nostrils --------------------------------
    for s, suf in ((1, ".L"), (-1, ".R")):
        # the nasal wings are sculpted into the head; tiny recessed nostrils finish them
        nx = s * 0.0068
        ny = front_y(nx, 1.6300) - 0.0016
        orb(mb, (nx, ny, 1.6298), (0.0026, 0.0024, 0.00135), "lip_dark", "nostril" + suf, "head", seg=16, rings=8, rot=(0.30, s * 0.10, -s * 0.22))

    # ---- signature beauty marks --------------------------------------------------
    marks = [(-0.0225, 1.6545, 0.00175, "mole_under_eye"), (0.0315, 1.6115, 0.0019, "mole_left_cheek"),
             (-0.0285, 1.5990, 0.0015, "mole_right_cheek"), (0.0110, 1.7270, 0.0010, "mole_forehead")]
    for mx, mz, mr, nm in marks:
        orb(mb, (mx, front_y(mx, mz) - 0.0011, mz), (mr, 0.0009, mr * 0.92), "mole", nm, "head", seg=16, rings=8)
    return mb, build_face_shapes


def build_face_shapes(ob, mb):
    """Create all required facial shape keys as absolute/relative key blocks."""
    base = [Vector(v) for v in mb.verts]
    parts = mb.parts
    n = len(base)
    # Explicit Basis is essential: the first key block otherwise becomes the basis
    # and is not exported as a glTF morph target.
    if ob.data.shape_keys is None:
        basis = ob.shape_key_add(name="Basis", from_mix=False)
        for i in range(n):
            basis.data[i].co = base[i]
    # part-specific vertex index lists
    def idx(prefixes):
        return [i for i, p in enumerate(parts) if any(p == q or p.startswith(q + ".") or p.startswith(q) for q in prefixes)]
    lips_u = idx(["lip_upper"])
    lips_l = idx(["lip_lower"])
    mouth_line = idx(["mouth_line"])
    mouth_inner = idx(["mouth_inner"])
    head = idx(["head"])
    brows = idx(["brow"])
    up_lids = idx(["upper_lid"])
    lo_lids = idx(["lower_lid"])
    lashes = idx(["lash", "lower_lash"])

    def zmask(p, z0, z1):
        return smooth((p.z - z0) / (z1 - z0))

    def lip_corner(p):
        return smooth((abs(p.x) - 0.006) / 0.0175)

    def mouth_center_weight(p):
        return gauss(p.x, 0.0, 0.018)

    def make(name, fn):
        kb = ob.shape_key_add(name=name, from_mix=False)
        kb.slider_min, kb.slider_max = 0.0, 1.0
        for i in range(n):
            d = fn(i, base[i])
            if d is not None:
                kb.data[i].co = base[i] + Vector(d)
        kb.value = 0.0

    def zero(): return Vector((0, 0, 0))

    def smile_fn(amount, wide=0.0, cheeks=0.3):
        def f(i, p):
            d = Vector((0, 0, 0))
            pt = parts[i]
            if pt in ("head",):
                # mouth corners lift, cheeks follow, nasolabial region softens
                g = gauss(abs(p.x), 0.033, 0.018) * gauss(p.z, 1.594, 0.020)
                if p.y < -0.02:
                    d.z += amount * 0.55 * g
                gc = gauss(abs(p.x), 0.045, 0.024) * gauss(p.z, 1.632, 0.024)
                if p.y < -0.02:
                    d.z += cheeks * amount * 1.25 * gc
                    d.y -= cheeks * amount * 0.45 * gc
            if pt in ("lip_upper", "lip_lower", "mouth_line"):
                c = lip_corner(p)
                d.z += amount * c
                d.x += math.copysign(wide * c, p.x) if abs(p.x) > 1e-6 else 0.0
                d.y -= 0.0008 * c
            return d
        return f

    def brow_fn(dz_in, dz_out, dx_in=0.0):
        def f(i, p):
            if not parts[i].startswith("brow"):
                return None
            c = 1 - smooth((abs(p.x) - 0.012) / 0.047)
            return Vector((-math.copysign(dx_in * c, p.x), 0, dz_in * c + dz_out * (1 - c)))
        return f

    def jaw_fn(drop, show_inner=True):
        def f(i, p):
            pt = parts[i]
            if pt == "head":
                wj = zmask(p, 1.572, 1.612) * (1 - smooth((p.z - 1.612) / 0.05)) if p.z < 1.662 else 0.0
                # jaw drop: chin region moves down with blend up the cheeks
                if p.z < 1.615 and p.y < -0.005:
                    w = smooth((1.615 - p.z) / 0.055) * smooth((p.z - 1.505) / 0.035)
                    chin = 0.55 + 0.45 * gauss(p.x, 0, 0.036)
                    return Vector((0, -0.0008 * w, -drop * w * chin))
            if pt in ("lip_lower", "mouth_line", "mouth_inner"):
                w = 1.0 if pt == "lip_lower" else (0.45 if pt == "mouth_line" else 0.55)
                return Vector((0, 0.0005 * w, -drop * w))
            if pt == "lip_upper":
                return Vector((0, 0, drop * 0.04))
            return None
        return f

    def mouth_round(roundness, pucker=0.0):
        def f(i, p):
            pt = parts[i]
            if pt not in ("lip_upper", "lip_lower", "mouth_line", "mouth_inner"):
                return None
            out = -pucker * 0.0045 if pt != "mouth_inner" else 0.0
            if pt == "mouth_inner":
                return Vector((p.x * -roundness * 0.5, 0, 0.0008 * roundness))
            # contract mouth width and protrude
            sx = p.x * -(0.50 * roundness + 0.22 * pucker)
            # push centre vertically toward round opening
            zc = 1.5895
            sz = (p.z - zc) * (0.55 * roundness + 0.05 * pucker)
            return Vector((sx, out, sz * 0.85 + (0.0025 if pt == "lip_upper" else -0.0018) * roundness))
        return f

    def blink_fn(amount):
        def f(i, p):
            pt = parts[i]
            if pt.startswith("upper_lid") or pt.startswith("lash") or pt.startswith("eyelid_crease"):
                if pt.startswith("lower"):
                    return Vector((0, 0, amount * 0.0025))
                # upper lid + lashes slide down over eye
                base_drop = amount * 0.0130
                return Vector((0, -0.0012 * amount, -base_drop * (0.85 + 0.15 * gauss(p.z, 1.69, 0.01))))
            if pt.startswith("lower_lid"):
                return Vector((0, 0, amount * 0.0025))
            return None
        return f

    def eye_move(dx, dz):
        def f(i, p):
            pt = parts[i]
            if pt.startswith("iris") or pt.startswith("pupil") or pt.startswith("glint"):
                return Vector((dx, 0, dz))
            return None
        return f

    def mouth_wide(amount):
        def f(i, p):
            pt = parts[i]
            if pt in ("lip_upper", "lip_lower", "mouth_line"):
                c = smooth((abs(p.x) - 0.005) / 0.018)
                return Vector((math.copysign(amount * 0.0052 * c, p.x), 0, -0.0005 * amount * c))
            return None
        return f

    def mouth_frown(amount):
        def f(i, p):
            pt = parts[i]
            if pt in ("lip_upper", "lip_lower", "mouth_line"):
                c = lip_corner(p)
                return Vector((0, 0, -amount * 0.0048 * c))
            if pt == "head":
                g = gauss(abs(p.x), 0.033, 0.018) * gauss(p.z, 1.580, 0.018)
                return Vector((0, 0, -amount * 0.0009 * g)) if (p.z < 1.64 and p.y < -0.015) else None
            return None
        return f

    def mouth_thin(amount):
        def f(i, p):
            pt = parts[i]
            if pt in ("lip_upper", "lip_lower"):
                zc = 1.591
                return Vector((0, 0, -(p.z - zc) * 0.28 * amount))
            return None
        return f

    def combine(*fns):
        def f(i, p):
            d = Vector((0, 0, 0)); any_ = False
            for fn in fns:
                r = fn(i, p)
                if r is not None:
                    d += r; any_ = True
            return d if any_ else None
        return f

    def none(): return lambda i, p: None

    # neutral jaw helper
    make("blink", blink_fn(1.0))
    make("happy", combine(smile_fn(0.0048, 0.0015, 0.55), blink_fn(0.24), brow_fn(0.0028, 0.0010)))
    make("sad", combine(brow_fn(0.0050, 0.0005, 0.0015), mouth_frown(0.9), mouth_thin(0.25)))
    make("angry", combine(brow_fn(-0.0048, -0.0015, 0.0028), mouth_frown(0.55), blink_fn(0.16)))
    make("surprised", combine(jaw_fn(0.0135), brow_fn(0.0068, 0.0052), eye_move(0, 0.0), blink_fn(-0.0)))
    make("smile", smile_fn(0.0050, 0.0010, 0.35))
    make("frown", mouth_frown(1.0))
    make("jawOpen", jaw_fn(0.0135))
    make("mouthWide", mouth_wide(1.0))
    make("mouthRound", mouth_round(1.0, 0.0))
    make("mouthPucker", mouth_round(0.30, 1.0))
    make("mouthSmile", smile_fn(0.0065, 0.0016, 0.40))
    make("eyebrowsUp", brow_fn(0.0065, 0.0048))
    make("eyebrowsDown", brow_fn(-0.0060, -0.0018, 0.0030))
    make("eyesLeft", eye_move(-0.0042, 0.0))
    make("eyesRight", eye_move(0.0042, 0.0))
    make("lookUp", eye_move(0.0, 0.0035))
    make("lookDown", eye_move(0.0, -0.0035))
    make("viseme_AA", combine(jaw_fn(0.0105), mouth_wide(0.65)))
    make("viseme_E", combine(jaw_fn(0.0048), mouth_wide(0.85), smile_fn(0.0018, 0.0008, 0.1)))
    make("viseme_I", combine(jaw_fn(0.0024), mouth_wide(0.42), smile_fn(0.0036, 0.0012, 0.15)))
    make("viseme_O", combine(jaw_fn(0.0088), mouth_round(0.9, 0.0)))
    make("viseme_U", combine(jaw_fn(0.0032), mouth_round(0.25, 1.0)))
    make("viseme_rest", none())


def build_neck(M):
    mb = MB("Sunghoon_Neck")
    from skeleton import w_neck
    rows = []
    zs = [1.405, 1.425, 1.45, 1.48, 1.51, 1.54, 1.565, 1.585, 1.60]
    rx = [0.085, 0.073, 0.058, 0.050, 0.047, 0.046, 0.047, 0.050, 0.054]
    ry = [0.072, 0.064, 0.056, 0.050, 0.048, 0.047, 0.049, 0.053, 0.057]
    cy = [0.010, 0.007, 0.003, 0.000, -0.002, -0.002, 0.000, 0.002, 0.004]
    n = 48
    for k in range(len(zs)):
        rows.append([Vector((rx[k] * math.cos(2 * PI * j / n), cy[k] + ry[k] * math.sin(2 * PI * j / n), zs[k])) for j in range(n)])
    mb.grid(rows, "skin", "neck", w_neck, u_tiles=2, v_len=0.18, cap_start=True, cap_end=True)
    # sternomastoid hints
    for s in (-1, 1):
        pts = [Vector((s * 0.052, -0.022, 1.555)), Vector((s * 0.040, -0.040, 1.510)), Vector((s * 0.020, -0.052, 1.463))]
        tube(mb, pts, 0.0040, "skin", "neck_tendon", w_neck, sides=8, samples=6, taper_ends=True)
    return mb
