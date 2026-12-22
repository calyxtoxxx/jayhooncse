"""Phase 3 Grass swamp repair: Phase3_SwampWillow.

Authored weeping swamp willow / tupelo.  A leaning, fluted and gnarled trunk
rises from buttress roots and knobbly root knees; six twisted scaffold limbs
fork into thirty arching secondary boughs.  Hundreds of long hanging streamers
(fresh twigs with individually arranged folded willow leaves) and pale hanging
moss beards drape below the canopy, clothed with fresh sprays on top.

Run: blender.exe -b -P forest_pool_willow.py -- [render]
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from forest_pool_common import *  # noqa: F401,F403
import forest_pool_common as F

V = Vector
PI = math.pi
NAME = "Phase3_SwampWillow"
SEED = 3401
rng = random.Random(SEED)


def LERP(a, b, t):
    return a + (b - a) * t


def radii_lerp(ctrl, n):
    """Resample a control radius list to n values (linear in index)."""
    out = []
    for i in range(n):
        f = i / (n - 1) * (len(ctrl) - 1)
        j = min(len(ctrl) - 2, int(f))
        out.append(ctrl[j] * (1 - (f - j)) + ctrl[j + 1] * (f - j))
    return out


def build(render=True):
    root = B.reset(NAME, seed=SEED)
    F.BATCHES.clear()
    bark = B.pbr("fp_willow_bark", "phase2_grass_trees", "bark_willow", rough=0.92, normal_strength=1.1, uv_tile=1.2)
    F.register_material("fp_willow_bark", bark)
    F.register_material("fp_willow_foliage", F.vertex_material("fp_willow_foliage", rough=0.72, double_sided=True, coat=0.04))
    F.register_material("fp_willow_moss", F.vertex_material("fp_willow_moss", rough=0.93, double_sided=True))

    # colour palettes -------------------------------------------------------
    leaf_dark = [srgb("#2b3f22"), srgb("#354b25"), srgb("#3f5227")]
    leaf_mid = [srgb("#5d7435"), srgb("#6b823c"), srgb("#788b45"), srgb("#618044")]
    leaf_tip = [srgb("#9ca650"), srgb("#aeb35a"), srgb("#c2b760"), srgb("#8fa34f"), srgb("#b7bf76"), srgb("#7f9c6b")]
    moss_cols = [srgb("#728557"), srgb("#8b9a69"), srgb("#a4aa82"), srgb("#667b52"), srgb("#b2b790")]
    twig_cols = [srgb("#4c4a2c"), srgb("#55542f"), srgb("#5d5a34")]
    buds_gold = [srgb("#c9b34b"), srgb("#d8c15e"), srgb("#b9923e")]
    snow_no = None

    # ------------------------------------------------------------------ trunk
    B.set_collection("01_Trunk_Roots_Knees")
    trunk_b = F.batch("fp_willow_bark", "Leaning_Gnarl_Trunk", smooth=True, uv=(1.25, 1.25))
    tctrl = [V(p) for p in [(0.0, 0.0, -0.16), (0.025, 0.0, 0.30), (0.14, 0.02, 0.86), (0.38, 0.04, 1.45),
                            (0.68, 0.08, 1.98), (0.96, 0.13, 2.44), (1.13, 0.16, 2.86), (1.18, 0.19, 3.28)]]
    tp = F.catmull(tctrl, 3)  # 22 pts
    tr = radii_lerp([1.00, 0.89, 0.77, 0.70, 0.66, 0.61, 0.55, 0.47], len(tp))
    # roots flare at ground and old hollows along the bole
    for i, p in enumerate(tp):
        if p.z < 0.15:
            tr[i] *= 1.18
    def trunk_flute(a, i, n):
        z = tp[i].z
        return (1.0 + 0.115 * math.cos(6 * a + 1.2 * math.sin(z * 1.6)) * (1.0 - 0.35 * min(1.0, max(z, 0) / 3.0))
                + 0.07 * math.sin(3 * a + z * 2.2 + 0.4) + 0.028 * math.sin(9 * a + z * 3.4))
    F.add_tube(trunk_b, tp, tr, 18, closed=False, cap=True, uv_tile=(1.35, 1.35), radial=trunk_flute, twist=0.035)
    # a couple of gnarled burls / healing scars on the bole
    for k, (z_idx, ang, sz) in enumerate([(10, 2.2, (0.32, 0.27, 0.34)), (14, 4.4, (0.23, 0.2, 0.27)), (8, 5.2, (0.25, 0.21, 0.22))]):
        c = tp[z_idx] + V((math.cos(ang) * tr[z_idx] * 0.82, math.sin(ang) * tr[z_idx] * 0.82, 0.0))
        pp = []
        prof = [0.0, 0.35, 0.72, 0.95, 1.0, 0.86, 0.5, 0.0]
        cc = []
        for j, q in enumerate(prof):
            phi = PI * (1 - q * 0.999)
            pp.append((max(0.0, math.sin(phi)) * sz[0], sz[2] * (0.5 - q)))
            cc.append(srgb("#6b5c4a"))
        F.add_lathe(trunk_b, pp, 10, c, cols=cc)

    # --------------------------------------------------------- roots & knees
    knees_b = F.batch("fp_willow_bark", "Root_Knees_Buttresses", smooth=True, uv=(0.95, 0.95))
    knees_meta = []
    nk = 11
    for i in range(nk):
        a = TAU * i / nk + rng.uniform(-0.18, 0.18) + 0.35
        rk = rng.uniform(1.15, 2.05) if i not in (3, 7) else rng.uniform(2.25, 2.62)
        hk = rng.uniform(0.34, 0.86)
        radial = V((math.cos(a), math.sin(a), 0.0))
        tang = V((-math.sin(a), math.cos(a), 0.0))
        start = V((0.02, 0.0, 0.36)) + radial * 0.52
        lean = rng.uniform(-0.32, 0.32)
        ctrl = [start,
                radial * (rk * 0.55) + V((0.04, 0.02, rng.uniform(0.46, 0.62))) + tang * lean * 0.35,
                radial * rk + V((0.07, 0.03, hk)) + tang * lean * 0.6,
                radial * (rk + rng.uniform(0.25, 0.48)) + V((0.09, 0.04, hk * 0.42)) + tang * lean * 0.8,
                radial * (rk + rng.uniform(0.75, 1.05)) + V((0.10, 0.04, 0.055 + rng.uniform(0, 0.08))) + tang * lean]
        pts = F.catmull(ctrl, 3)
        radii = radii_lerp([0.25, 0.245, 0.215, 0.15, 0.06, 0.028], len(pts))
        F.add_tube(knees_b, pts, radii, 8, closed=False, cap=True, uv_tile=(0.85, 0.85), radial=lambda aa, jj, nn, ii=i: 1.0 + 0.10 * math.cos(4 * aa + jj * 0.35 + ii) + 0.05 * math.sin(3 * aa + jj * 0.5), twist=0.04)
        knees_meta.append((radial * rk + V((0.07, 0.03, hk + 0.015)), radial, rk, hk))
        # spreading surface root from the knee foot, some slipping under the sod
        for s in (-1, 1):
            if rng.random() < 0.25:
                continue
            rp = [radial * (rk + 0.22) + V((0.06, 0.03, 0.12)) + tang * s * 0.12,
                  radial * (rk + 0.60) + tang * s * rng.uniform(0.25, 0.55) + V((0.05, 0.03, 0.075)),
                  radial * (rk + 1.05) + tang * s * rng.uniform(0.55, 0.95) + V((0.04, 0.02, 0.025)),
                  radial * (rk + 1.45) + tang * s * rng.uniform(0.8, 1.25) + V((0.03, 0.02, -0.055))]
            pr = F.catmull(rp, 2)
            rr = radii_lerp([0.13, 0.10, 0.075, 0.045, 0.018], len(pr))
            F.add_tube(knees_b, pr, rr, 6, closed=False, cap=True, uv_tile=(0.73, 0.73), radial=lambda aa, jj, nn: 1.0 + 0.09 * math.sin(3 * aa + jj * 0.5))

    # ------------------------------------------------- canopy scaffold boughs
    B.set_collection("02_Scaffold_Boughs")
    limbs_b = F.batch("fp_willow_bark", "Twisted_Scaffold_Limbs", smooth=True, uv=(1.0, 1.05))
    second_b = F.batch("fp_willow_bark", "Arching_Secondary_Boughs", smooth=True, uv=(0.65, 0.72))
    limbs_ctrl = [
        ([V(p) for p in [(1.05, 0.16, 2.55), (1.42, 0.22, 3.65), (1.86, 0.28, 4.80), (1.78, 0.38, 6.15), (1.34, 0.32, 7.65), (1.22, 0.22, 9.34), (1.36, 0.12, 9.68)]], [0.46, 0.42, 0.36, 0.29, 0.22, 0.135, 0.04]),
        ([V(p) for p in [(0.98, 0.10, 2.48), (0.28, 0.22, 3.45), (-0.80, 0.36, 4.32), (-1.95, 0.44, 4.92), (-3.45, 0.58, 5.22), (-4.78, 0.74, 5.72), (-5.25, 0.80, 6.78)]], [0.40, 0.37, 0.31, 0.25, 0.19, 0.12, 0.032]),
        ([V(p) for p in [(1.16, 0.18, 2.46), (2.02, 0.30, 3.32), (2.96, 0.46, 4.06), (4.10, 0.58, 4.46), (5.18, 0.40, 4.86), (5.78, 0.12, 5.72), (5.94, -0.14, 6.62)]], [0.41, 0.37, 0.31, 0.25, 0.185, 0.115, 0.032]),
        ([V(p) for p in [(0.96, -0.02, 2.56), (0.92, -1.05, 3.44), (0.75, -2.22, 4.22), (0.58, -3.55, 4.78), (0.22, -4.78, 5.32), (-0.16, -5.56, 6.16), (-0.38, -5.82, 6.74)]], [0.38, 0.35, 0.30, 0.245, 0.185, 0.115, 0.03]),
        ([V(p) for p in [(1.04, 0.18, 2.62), (1.05, 0.92, 3.54), (1.38, 1.86, 4.28), (1.78, 3.05, 4.90), (1.98, 4.22, 5.44), (2.12, 5.12, 6.20), (2.05, 5.52, 6.86)]], [0.39, 0.36, 0.311, 0.245, 0.185, 0.115, 0.03]),
        ([V(p) for p in [(0.96, 0.08, 2.50), (0.24, -0.55, 3.56), (-0.92, -1.22, 4.42), (-2.24, -2.04, 4.98), (-3.52, -2.82, 5.42), (-4.42, -3.42, 5.98), (-4.82, -3.74, 6.70)]], [0.36, 0.34, 0.29, 0.235, 0.18, 0.11, 0.03]),
        ([V(p) for p in [(1.08, 0.16, 2.54), (1.78, 0.72, 3.60), (2.64, 1.36, 4.40), (3.55, 2.10, 4.98), (4.28, 2.86, 5.54), (4.66, 3.52, 6.16), (4.78, 3.82, 6.62)]], [0.35, 0.33, 0.28, 0.23, 0.175, 0.11, 0.03]),
    ]
    centre_xy = V((1.15, 0.22, 0.0))
    main_lines = []
    secondary_lines = []
    for li, (ctrl, rctrl) in enumerate(limbs_ctrl):
        pts = F.catmull(ctrl, 3)
        radii = radii_lerp(rctrl, len(pts))
        F.add_tube(limbs_b, pts, radii, 9, closed=False, cap=True, uv_tile=(1.05, 1.1),
                   radial=lambda a, j, n, ii=li: 1.0 + 0.085 * math.cos(4 * a + 0.55 * ii + j * 0.12) + 0.035 * math.sin(7 * a + j * 0.31), twist=0.035)
        main_lines.append(pts)
        # secondary branches
        nsb = 5 if li in (5, 6) else 4
        for si in range(nsb):
            f = 0.25 + 0.62 * si / max(1, nsb - 1) + rng.uniform(-0.04, 0.04)
            f = max(0.18, min(0.9, f))
            idx = int(f * (len(pts) - 1))
            P0 = pts[idx]
            T = (pts[min(idx + 1, len(pts) - 1)] - pts[max(idx - 1, 0)]).normalized()
            horiz_t = V((-T.y, T.x, 0.0))
            if horiz_t.length < 1e-4:
                horiz_t = V((1, 0, 0))
            horiz_t.normalize()
            outward = V((P0.x - centre_xy.x, P0.y - centre_xy.y, 0.0))
            if outward.length < 1e-4:
                outward = horiz_t.copy()
            outward.normalize()
            sgn = 1 if si % 2 == 0 else -1
            if li == 0:
                sgn = 1 if si % 2 == 0 else -1
            L = rng.uniform(1.75, 3.05) * (0.92 if li == 0 else 1.0)
            direction = (horiz_t * sgn * rng.uniform(0.72, 0.98) + outward * rng.uniform(0.18, 0.48) + V((0, 0, 0.1))).normalized()
            rise = rng.uniform(0.62, 1.22) * (0.8 + 0.3 * L / 3.0)
            droop = rng.uniform(0.45, 1.18)
            sidewig = (T.cross(V((0, 0, 1))) * rng.uniform(-0.4, 0.4))
            ctrl2 = []
            for u in (0.0, 0.22, 0.46, 0.72, 1.0):
                p = P0 + direction * (L * u) + V((0, 0, rise * math.sin(u * PI * 0.62) - droop * u ** 2.1)) + sidewig * (u * u) + V((0.06 * math.sin(u * 5 + si), 0.05 * math.sin(u * 4 + li), 0))
                ctrl2.append(p)
            pts2 = F.catmull(ctrl2, 3)
            rr2 = radii_lerp([0.21 * (rctrl[min(idx, len(rctrl) - 1)] / 0.33) ** 0.6, 0.125, 0.078, 0.045, 0.018], len(pts2))
            F.add_tube(second_b, pts2, rr2, 6, closed=False, cap=True, uv_tile=(0.62, 0.7),
                       radial=lambda a, j, n, ii=li * 7 + si: 1.0 + 0.09 * math.sin(3 * a + j * 0.3 + ii))
            secondary_lines.append((pts2, direction, outward, li, si))

    # -------------------------------------------------------- foliage drapes
    B.set_collection("03_Weeping_Foliage")
    twig_b = F.batch("fp_willow_foliage", "Streamer_Twigs_Moss_Beards", smooth=True)
    leaf_b = F.batch("fp_willow_foliage", "Drooping_Willow_Leaves", smooth=False)
    moss_b = F.batch("fp_willow_moss", "Moss_Cushions", smooth=True)

    def add_leaf(base, dv, normal, length, width, age=0.5, kind="hang"):
        if rng.random() < 0.20:
            cb = vary(rng.choice(leaf_dark), rng, 0.12)
            cm = vary(rng.choice(leaf_dark + leaf_mid[:2]), rng, 0.14)
            ct = vary(rng.choice(leaf_tip[:3]), rng, 0.14)
        else:
            lf = min(1.0, max(0.0, 0.20 + 0.45 * rng.random() + 0.20 * age))
            cb = vary(rng.choice(leaf_dark), rng, 0.12)
            cm = vary(lerp(rng.choice(leaf_mid), rng.choice(leaf_tip), lf * 0.6), rng, 0.14, 0.05)
            ct = vary(rng.choice(leaf_tip), rng, 0.15, 0.06)
            if kind == "fresh" and rng.random() < 0.1:
                ct = lerp(ct, rng.choice(buds_gold), rng.uniform(0.4, 0.8))
        F.add_blade(leaf_b, base, dv, normal, length, width, cb, cm, ct, fold=rng.uniform(0.014, 0.034) * (width / 0.075), droop=length * rng.uniform(0.12, 0.30), curve=rng.uniform(-0.11, 0.11))

    # hanging streamers from secondary boughs and main limb outer half
    streamers = []
    for pts2, direction, outward, li, si in secondary_lines:
        # anchor points along secondary: from 0.28 to the tip
        nst = 3 if rng.random() < 0.65 else 4
        for k in range(nst):
            f = 0.26 + (k + rng.uniform(0.1, 0.9)) / nst * 0.69
            f = max(0.1, min(0.985, f))
            idx = int(f * (len(pts2) - 1))
            P = pts2[idx]
            streamers.append((P, outward, li, 0.48 + 0.12 * rng.random()))
    for li, pts in enumerate(main_lines):
        if li == 0:
            continue
        for k in range(3):
            f = rng.uniform(0.55, 0.92)
            idx = int(f * (len(pts) - 1))
            P = pts[idx] + V((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), -0.04))
            out = V((P.x - centre_xy.x, P.y - centre_xy.y, 0)).normalized() if (V((P.x - centre_xy.x, P.y - centre_xy.y, 0)).length > 1e-4) else V((1, 0, 0))
            streamers.append((P, out, li, 0.60))
    # make sure some shorter hanging greenery sits around the central leader
    leader = main_lines[0]
    for k in range(7):
        f = rng.uniform(0.48, 0.94)
        idx = int(f * (len(leader) - 1))
        P = leader[idx] + V((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), -0.03))
        out = V((math.cos(k * 2.4), math.sin(k * 2.4), 0.0))
        streamers.append((P, out, 0, 0.5))

    for (P, outward, li, agebase) in streamers:
        maxdrop = P.z - rng.uniform(0.75, 2.55)
        if maxdrop < 0.9:
            continue
        drop = min(rng.uniform(2.2, 5.6), maxdrop)
        bow = rng.uniform(0.12, 0.68)
        sway = rng.uniform(-0.34, 0.34)
        npts = 8
        cp = []
        for k in range(npts):
            s = k / (npts - 1)
            p = P + outward * (bow * s + 0.08 * math.sin(s * 6.0 + agebase * 20)) + V((-outward.y, outward.x, 0.0)) * (sway * math.sin(s * PI * 1.15)) + V((0, 0, -drop * s ** 1.04))
            cp.append(p)
        tr_r = [0.019 * (1 - k / (npts - 1)) ** 0.8 + 0.0042 for k in range(npts)]
        tc = vary(rng.choice(twig_cols), rng, 0.1)
        F.add_tube(twig_b, cp, tr_r, 3, cols=[tc] * npts, cap=False, uv_tile=(0.2, 0.2))
        # leaf count scales with drop length (each is a separate folded blade)
        nleaf = max(9, int(drop * 3.75 + rng.uniform(-1.5, 2)))
        age = min(1.0, max(0.0, agebase + rng.uniform(-0.25, 0.2)))
        for q in range(nleaf):
            tt = 0.06 + (q + rng.uniform(0.1, 0.9)) / nleaf * 0.93
            tt = min(0.995, tt)
            fj = tt * (len(cp) - 1)
            ji = min(len(cp) - 2, int(fj))
            pos = cp[ji].lerp(cp[ji + 1], fj - ji)
            tan = (cp[ji + 1] - cp[ji]).normalized()
            side = V((-tan.y, tan.x, 0.0))
            if side.length < 1e-4:
                side = V((1, 0, 0))
            side.normalize()
            sgn = 1 if q % 2 == 0 else -1
            spread = rng.uniform(0.35, 0.88)
            # leaves hang from short petioles, fanning out from the streamer in all directions
            theta = rng.uniform(-1.0, 1.0)
            horiz = (side * sgn * (0.75 + 0.25 * abs(math.sin(theta))) + outward * (0.35 + 0.4 * theta) + V((-outward.y, outward.x, 0.0)) * rng.uniform(-0.3, 0.3)).normalized()
            dv = (tan * 0.72 + horiz * spread + V((0, 0, -0.16)) * abs(spread)).normalized()
            phi = rng.uniform(0, TAU)
            normal = (horiz * math.cos(phi) + V((-horiz.y, horiz.x, 0.0)) * math.sin(phi) + V((0, 0, 0.25))).normalized()
            ln = rng.uniform(0.29, 0.52) * (0.88 + 0.22 * math.sin(min(1.0, tt * 1.15) * PI))
            wd = rng.uniform(0.05, 0.10) * (0.92 + 0.16 * math.sin(tt * PI))
            base = pos + side * (sgn * rng.uniform(0.004, 0.022)) + outward * rng.uniform(-0.01, 0.025)
            add_leaf(base, dv, normal, ln, wd, age=age, kind="hang")
        # terminal tuft drooping from tip
        for q in range(3):
            tdir = (V((outward.x * rng.uniform(-0.2, 0.35), outward.y * rng.uniform(-0.2, 0.35), -1.0)) + V((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))).normalized()
            phi = rng.uniform(0, TAU)
            normal = V((math.cos(phi), math.sin(phi), 0.3)).normalized()
            add_leaf(cp[-1], tdir, normal, rng.uniform(0.26, 0.42), rng.uniform(0.05, 0.085), age=age)
        # pale hanging moss beard on a subset of streamers
        if rng.random() < 0.24:
            ml = rng.uniform(0.45, 1.45)
            side = V((-outward.y, outward.x, 0.0))
            mcp = []
            for k in range(6):
                s = k / 5
                mcp.append(P + outward * (bow * 0.5 * s) + side * (sway * 0.6 * math.sin(s * 4 + 1.2)) + V((0.035 * math.sin(s * 10 + age * 12), 0.03 * math.cos(s * 8), -0.15 * s - ml * s ** 1.15)))
            mcols = [rng.choice(moss_cols) if k % 2 == 0 else lerp(rng.choice(moss_cols), srgb("#cfd0aa"), 0.3) for k in range(6)]
            F.add_tube(twig_b, mcp, [0.028 * (1 - k / 5) ** 0.7 + 0.005 for k in range(6)], 3, cols=mcols, cap=False)

    # fresh sprays along the upper side of secondary boughs
    for pts2, direction, outward, li, si in secondary_lines:
        for q in range(6):
            f = 0.12 + (q + rng.uniform(0.1, 0.9)) / 6 * 0.86
            f = max(0.05, min(0.99, f))
            idx = int(f * (len(pts2) - 1))
            pos = pts2[idx]
            tan = (pts2[min(idx + 1, len(pts2) - 1)] - pts2[max(idx - 1, 0)]).normalized()
            side = V((-tan.y, tan.x, 0.0))
            if side.length < 1e-4:
                side = V((1, 0, 0))
            side.normalize()
            for kk in (-1, 1):
                dv = (tan * rng.uniform(0.55, 0.95) + side * kk * rng.uniform(0.35, 0.8) + outward * rng.uniform(0.05, 0.35) + V((0, 0, rng.uniform(0.12, 0.48)))).normalized()
                phi = rng.uniform(0, TAU)
                normal = (V((0, 0, 1)) * 0.70 + outward * 0.25 + V((math.cos(phi), math.sin(phi), 0.25)) * 0.33).normalized()
                add_leaf(pos + side * kk * 0.03 + V((0, 0, rng.uniform(0.0, 0.05))), dv, normal, rng.uniform(0.33, 0.58), rng.uniform(0.065, 0.12), age=rng.uniform(0.55, 1.0), kind="fresh")
            if rng.random() < 0.55:
                # new golden-green hanging catkin tuft at some nodes
                for kk in range(3):
                    dv = (tan * 0.2 + side * rng.uniform(-0.3, 0.3) + V((0, 0, -1.0))).normalized()
                    phi = rng.uniform(0, TAU)
                    add_leaf(pos + V((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), -0.02)), dv, V((math.cos(phi), math.sin(phi), 0.2)), rng.uniform(0.24, 0.40), rng.uniform(0.045, 0.075), age=0.8, kind="fresh")
    # young leafy shoots clothing the upper leader
    for q in range(26):
        f = rng.uniform(0.55, 0.995)
        idx = min(len(leader) - 2, int(f * (len(leader) - 1)))
        pos = leader[idx]
        az = rng.uniform(0, TAU)
        out = V((math.cos(az), math.sin(az), 0.0))
        for kk in range(3):
            dv = (out * rng.uniform(0.5, 1.0) + V((0, 0, rng.uniform(-0.25, 0.5)))).normalized()
            nrm = (V((0, 0, 1)) + out * rng.uniform(-0.4, 0.4) + V((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))).normalized()
            add_leaf(pos + out * rng.uniform(0.25, 0.45), dv, nrm, rng.uniform(0.31, 0.52), rng.uniform(0.06, 0.105), age=0.8, kind="fresh")

    # moss tufts and small trailing beards clinging to the wooden root knees
    # (real folded blade geometry rather than smooth pads)
    mc = [srgb("#3a4d23"), srgb("#4c612c"), srgb("#607436"), srgb("#74833f")]
    for k, (top, radial, rk, hk) in enumerate(knees_meta):
        if hk < 0.38 or rng.random() < 0.18:
            continue
        tangv = V((-radial.y, radial.x, 0.0))
        for q in range(rng.randint(4, 7)):
            az = rng.uniform(-0.3, 0.3)
            c = top + V((-radial.x * rng.uniform(0.03, 0.16), -radial.y * rng.uniform(0.03, 0.16), rng.uniform(-0.04, 0.025))) + tangv * rng.uniform(-0.12, 0.12)
            side = rng.choice((-1, 1))
            dv = (radial * rng.uniform(0.35, 0.8) + tangv * side * rng.uniform(0.2, 0.7) + V((0, 0, rng.uniform(-0.85, -0.15)))).normalized()
            nrm = (radial * 0.5 + tangv * rng.uniform(-0.5, 0.5) + V((0, 0, 0.75))).normalized()
            ln = rng.uniform(0.08, 0.21)
            F.add_blade(moss_b, c, dv, nrm, ln, rng.uniform(0.035, 0.075), vary(mc[0], rng, 0.12), vary(mc[1], rng, 0.12), vary(mc[2], rng, 0.12), fold=0.013, droop=0.018, curve=rng.uniform(-0.18, 0.18), tri=True)
        # a slightly longer mossy wisp dangling from the knee shoulder
        if rng.random() < 0.75:
            side = rng.choice((-1, 1))
            c = top + tangv * side * 0.13 + V((0, 0, -0.07))
            dv = (V((0, 0, -1.0)) + tangv * side * 0.30 + radial * 0.12).normalized()
            nrm = (radial + tangv * rng.uniform(-0.5, 0.5) + V((0, 0, 0.6))).normalized()
            F.add_blade(moss_b, c, dv, nrm, rng.uniform(0.16, 0.34), rng.uniform(0.045, 0.085), mc[0], mc[1], mc[2], fold=0.018, droop=0.035, curve=rng.uniform(-0.16, 0.16), tri=False)

    # ---------------------------------------------------------- save/export
    B.set_collection("99_Export")
    F.flush_all()
    st = B.asset_stats()
    print("SOURCE_TRIS", NAME, st["triangles"], st["size_xyz"], st["bounds_blender_min"], st["bounds_blender_max"], "streamers", len(streamers), flush=True)
    B.save_source(NAME)
    exp, out = B.export_glb(NAME)
    exp["source_stats"] = {k: st[k] for k in ("triangles", "vertices", "bounds_blender_min", "bounds_blender_max", "size_xyz")}
    exp["design"] = "Authored weeping swamp willow: leaning fluted trunk, root knees, twisted scaffold limbs, hanging leaf streamers and moss beards."
    B.write_stats(NAME, exp)
    print("EXPORT", NAME, exp["triangles"], exp["glb_bytes"], exp["size_xyz"], flush=True)
    if render:
        scene = bpy.context.scene
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        views = [
            {"name": "hero", "pos": (14.2, -20.5, 6.6), "target": (0.15, 0.0, 4.8), "lens": 43, "samples": 30},
            {"name": "detail", "pos": (6.4, -8.7, 4.3), "target": (1.35, -0.9, 4.6), "lens": 46, "samples": 26},
        ]
        B.stage_and_render(NAME, views, ground_color=(0.105, 0.155, 0.115), sky=(0.40, 0.49, 0.60), sun_color=(1.0, 0.84, 0.66), sun_energy=3.1, exposure=0.32)
    return exp


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(render="render" in argv or not argv)
