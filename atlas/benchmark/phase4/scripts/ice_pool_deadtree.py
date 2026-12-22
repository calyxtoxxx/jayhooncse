"""Phase 4 Ice pool repair: Phase4_IceDeadTree — gnarled frozen swamp willow snag.

A leaning, pale-iced dead willow rising from root knees: fluted trunk forking into
gnarled bare limbs, forking secondary branches and a spray of frosted twigs, with
rime / snow caps along every upward face, snow knuckles at the forks and icicles.
Ground origin (0,0,0); about 9.5 m tall.

Run: blender.exe -b -P ice_pool_deadtree.py -- [norender]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import ice_pool_common as C  # noqa: E402
from ice_pool_common import (TAU, PI, srgb, lerp, clamp, smoothstep, n2, fbm, ridged, batch, add_blob,
                             add_tube, add_cone, catmull)  # noqa: E402
import atlas_bench as B  # noqa: E402

NAME = "Phase4_IceDeadTree"
DP = dict(
    bark_deep=srgb("#2f2b27"), bark_dark=srgb("#4b453d"), bark_mid=srgb("#756e62"),
    bark_pale=srgb("#a7a79d"), bark_frost=srgb("#c8d3d1"),
    spill=srgb("#8f7a63"),      # warm inner dead wood at snapped ends
    glaze=srgb("#a9c7cf"), rime_shade=srgb("#b8d3df"), rime=srgb("#e7f3f6"), snow=srgb("#f5fafb"),
    ice_pale=srgb("#b9e1e8"), ice_turq=srgb("#57b9c8"), ice_deep=srgb("#2a8fa6"),
)

KNUCKLES = []
ICICLE_SPOTS = []
TWIG_TIPS = []


def _mats():
    C.vertex_material("P4_Dead_Bark", rough=0.8, spec=0.32)
    C.vertex_material("P4_Dead_Rime", rough=0.68, spec=0.32)
    C.vertex_material("P4_Dead_Ice", rough=0.15, coat=0.42, coat_rough=0.07, spec=0.6)


def bark_col(p, up, seed, rime_k, ice_k, kind):
    grain = fbm(p.x * 3.4 + seed, p.y * 3.4 + p.z * 0.55, seed + 1.0, 3)
    grain2 = fbm(p.x * 7.5 - seed, p.z * 1.5 + p.y * 2.0, seed + 3.0, 2)
    crev = ridged(p.x * 4.4 + seed, p.y * 4.4 + p.z * 0.55, seed + 2.0, 2)
    c = lerp(DP["bark_dark"], DP["bark_mid"], 0.5 + 0.5 * smoothstep(-0.35, 0.25, grain))
    c = lerp(c, DP["bark_pale"], smoothstep(-0.05, 0.48, grain + 0.22 * up + 0.2 * grain2) * 0.80)
    c = lerp(c, DP["bark_deep"], smoothstep(0.54, 0.80, crev) * 0.52)
    c = lerp(c, DP["bark_deep"], smoothstep(0.04, 0.40, grain2 - 0.10 * up + 0.05) * 0.40)
    c = lerp(c, DP["bark_pale"], smoothstep(0.30, 0.60, grain2 + 0.2 * up) * 0.28)
    # iced glaze streaks (pale translucent grey-blue)
    glaze = smoothstep(0.06, 0.52, n2(p.x * 5.2 + seed, p.z * 2.0 + p.y * 3.2, 9.0) + 0.22 * up) * ice_k
    c = lerp(c, DP["glaze"], glaze * 0.62)
    # rime / snow riding the upward faces
    rn = fbm(p.x * 2.5 + seed, p.y * 2.5, p.z * 1.35, 2)
    rime = smoothstep(0.28, 0.80, up + 0.34 * rn) * rime_k
    c = lerp(c, DP["rime_shade"], rime * 0.92)
    c = lerp(c, DP["rime"], smoothstep(0.62, 0.95, up + 0.2 * rn) * rime_k * 0.95)
    if kind == "twig":
        c = lerp(c, DP["rime_shade"], 0.32 + 0.22 * up)
        c = lerp(c, DP["rime"], smoothstep(0.0, 0.6, up + 0.4 * rn) * 0.55)
    elif kind == "root":
        # wet dark roots lower down, rime only on the knee crest
        c = lerp(c, DP["bark_dark"], smoothstep(0.28, -0.15, up) * 0.35)
    return C.mul(c, 0.93 + 0.12 * n2(p.x * 8.0 + seed, p.y * 8.0, 3.0))


def gnarled_limb(tub, pts, radii, sides, seed, kind="limb", rime_k=0.75, ice_k=0.55, gnarl=0.06, twist=0.11,
                 cap=True, cap_col=None, splinter=None, bark_batch=None):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    tang = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tang.append(t.normalized())
    ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.85 else Vector((1, 0, 0))
    nrm = (ref - tang[0] * ref.dot(tang[0])).normalized()
    rings = []
    arc = 0.0
    for i in range(n):
        if i > 0:
            arc += (pts[i] - pts[i - 1]).length
            nrm = nrm - tang[i] * nrm.dot(tang[i])
            if nrm.length < 1e-5:
                ref = Vector((1, 0, 0)) if abs(tang[i].x) < 0.9 else Vector((0, 1, 0))
                nrm = ref - tang[i] * ref.dot(tang[i])
            nrm.normalize()
        binrm = tang[i].cross(nrm).normalized()
        tt = i / max(1, n - 1)
        ring = []
        for k in range(sides):
            a = TAU * k / sides + twist * i
            mod = 1.0 + gnarl * (math.sin(3 * a + i * 0.37 + seed) + 0.60 * math.sin(5 * a - i * 0.43 + seed * 2.1)
                                + 0.35 * math.sin(8 * a + i * 0.61 + seed * 0.7))
            dirv = nrm * math.cos(a) + binrm * math.sin(a)
            p = pts[i] + dirv * (radii[i] * mod)
            col = bark_col(p, dirv.z, seed + k * 0.0, rime_k, ice_k, kind)
            if splinter and i >= n - 3:
                col = lerp(col, DP["spill"], 0.45)
            ring.append(tub.v(p, col, (k / sides * 2.0, arc * 0.55)))
        rings.append(ring)
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            tub.face((a[k], a[k2], b[k2], b[k]))
    if cap:
        # start cap
        c0 = tub.v(pts[0], bark_col(pts[0], -0.2, seed, rime_k, ice_k, kind), (0.5, 0.5))
        for k in range(sides):
            tub.face((rings[0][(k + 1) % sides], rings[0][k], c0))
        # end cap (snapped wood / tip)
        ec = cap_col or bark_col(pts[-1], 0.4, seed, rime_k, ice_k, kind)
        c1 = tub.v(pts[-1], ec, (0.5, 0.5))
        for k in range(sides):
            tub.face((rings[-1][k], rings[-1][(k + 1) % sides], c1))
        if splinter and bark_batch is not None:
            # jagged snapped-wood splinters at a broken limb
            u, v, d = C.frame_from_dir(tang[-1], hint=(0, 0, 1))
            rr = radii[-1]
            for q in range(5):
                a = TAU * q / 5 + seed
                p0 = pts[-1] + (u * math.cos(a) + v * math.sin(a)) * rr * 0.62
                p1 = p0 + d * (rr * (1.1 + 0.9 * abs(math.sin(q * 2.3 + seed)))) + (u * math.cos(a) + v * math.sin(a)) * rr * 0.35
                add_cone(bark_batch, p0, p1, rr * 0.34, sides=4, cols=[DP["bark_mid"], DP["bark_frost"]])
    return rings


def make_branch(start, d0, length, r0, nseg, rng, gnarl=0.22, upbias=0.10, droop=0.0, r_end=0.018, swerve=0.12):
    pts = [Vector(start)]
    d = Vector(d0).normalized()
    p = Vector(start)
    phase = rng.uniform(0, TAU)
    for i in range(1, nseg + 1):
        t = (i - 0.5) / nseg
        step_g = gnarl / math.sqrt(nseg)
        d = d + Vector((rng.uniform(-1, 1) * step_g + swerve * math.sin(t * 5.2 + phase) / nseg,
                        rng.uniform(-1, 1) * step_g + swerve * math.cos(t * 4.1 + phase) / nseg,
                        rng.uniform(-0.55, 0.55) * step_g))
        d.z += upbias * (1.0 if t < 0.78 else -0.4) / nseg * 1.9
        if droop:
            d.z -= droop * (t ** 1.3) * 1.8 / nseg
        d.normalize()
        p = p + d * (length / nseg)
        pts.append(p.copy())
    radii = [max(r_end, r0 * (1.0 - i / nseg) ** 0.80 + r_end * (i / nseg)) for i in range(nseg + 1)]
    return pts, radii


def _perp_frame(t):
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.88 else Vector((1, 0, 0))
    u = t.cross(ref).normalized()
    v = t.cross(u).normalized()
    return u, v


def add_branch(bark, start, d0, length, r0, nseg, sides, rng, kind, seed, gnarl=0.22, upbias=0.10, droop=0.0,
               children=0, child_len=(1.0, 1.9), child_frac=(0.30, 0.46), child_kind="twig", child_gnarl=0.30,
               rime_k=0.7, ice_k=0.5, r_end=0.018, splinter=False, record_tip=False, spawn_range=(0.34, 0.9),
               child_spread=(0.45, 0.95), recurse_kwargs=None):
    pts, radii = make_branch(start, d0, length, r0, nseg, rng, gnarl=gnarl, upbias=upbias, droop=droop, r_end=r_end)
    gnarled_limb(bark, pts, radii, sides, seed, kind=kind, rime_k=rime_k, ice_k=ice_k,
                 gnarl=0.075 if kind != "twig" else 0.05, twist=0.10 if kind != "twig" else 0.22,
                 splinter=splinter, bark_batch=bark)
    tip = pts[-1]
    if record_tip or kind == "primary":
        TWIG_TIPS.append((tip.copy(), radii[-1]))
    children_data = []
    for c in range(children):
        tt = spawn_range[0] + (spawn_range[1] - spawn_range[0]) * ((c + rng.random() * 0.8) / max(1, children))
        tt = clamp(tt, 0.08, 0.94)
        idx = int(round(tt * nseg))
        idx = max(1, min(nseg - 1, idx))
        tangent = (pts[idx + 1] - pts[idx - 1]).normalized()
        u, v = _perp_frame(tangent)
        ang = rng.uniform(0, TAU)
        spread = rng.uniform(*child_spread)
        cd = (tangent * math.cos(spread) + (u * math.cos(ang) + v * math.sin(ang)) * math.sin(spread)).normalized()
        # bare willow twigs mostly reach up and out
        cd.z = max(-0.15, cd.z + rng.uniform(0.10, 0.45))
        cd.normalize()
        cl = rng.uniform(*child_len) * (1.0 - 0.28 * tt)
        cr = max(r_end, radii[idx] * rng.uniform(*child_frac))
        children_data.append((pts[idx], cd, cl, cr, idx))
    for ci, (cp, cd, cl, cr, idx) in enumerate(children_data):
        kw = dict(recurse_kwargs or {})
        add_branch(bark, cp, cd, cl, cr, max(5, int(nseg * 0.68)), max(5, sides - 3), rng, child_kind,
                   seed + 3.7 + ci * 2.1, gnarl=child_gnarl, upbias=kw.get("upbias", 0.22), droop=kw.get("droop", 0.35),
                   children=kw.get("children", 0), child_len=kw.get("child_len", (0.45, 0.95)),
                   child_frac=kw.get("child_frac", (0.34, 0.5)), child_kind="twig", child_gnarl=0.34,
                   rime_k=kw.get("rime_k", 0.86), ice_k=kw.get("ice_k", 0.5), r_end=0.008,
                   record_tip=True, spawn_range=(0.25, 0.9))
    return pts, radii


def snow_knuckle(rime, center, radii, seed, subdiv=3, shade=0.5):
    def col(p, d, up_t, radial):
        nn = n2(p.x * 2.4 + seed, p.y * 2.4, seed + 1.0)
        c = lerp(DP["rime_shade"], DP["rime"], smoothstep(-0.45, 0.35, d.z + 0.22 * nn))
        c = lerp(c, DP["snow"], smoothstep(0.05, 0.8, d.z + 0.15 * nn))
        c = lerp(c, DP["glaze"], smoothstep(-0.25, -0.7, d.z) * 0.35)
        return C.mul(c, 0.95 + 0.06 * nn)

    add_blob(rime, center, radii, DP["snow"], subdiv=subdiv, seed=seed, rough=0.30, freq=1.6, col_fn=col,
             smooth=True, flat_bottom=-0.4 * radii[2])


def build(do_render=True):
    C.reset_asset(NAME, seed=4505)
    _mats()
    KNUCKLES.clear()
    ICICLE_SPOTS.clear()
    TWIG_TIPS.clear()
    bark = batch("P4_Dead_Bark", "DeadTree_Trunk_Limbs_Roots", smooth=True)
    rime = batch("P4_Dead_Rime", "DeadTree_Snow_Rime_Caps", smooth=True)
    ice = batch("P4_Dead_Ice", "DeadTree_Icicles", smooth=True)
    rng = random.Random(4505)

    # ------------------------------------------------------------------ trunk
    tctrl = [(-0.05, 0.02, -0.14), (0.02, 0.00, 0.42), (0.16, -0.05, 0.95), (0.42, 0.02, 1.52),
             (0.68, 0.10, 2.12), (0.92, 0.12, 2.72), (1.16, 0.05, 3.28), (1.42, -0.03, 3.82),
             (1.66, -0.10, 4.36), (1.92, -0.18, 4.88), (2.16, -0.25, 5.36), (2.34, -0.30, 5.86),
             (2.38, -0.24, 6.30), (2.26, -0.12, 6.68), (2.10, 0.00, 6.95)]
    tr = catmull([(p[0], p[1], p[2], 0.0) for p in tctrl], 2)
    tpts = [(p.x, p.y, p.z) for p in tr]
    n_t = len(tpts)
    trad = []
    for i in range(n_t):
        t = i / (n_t - 1)
        # root flare near ground, swollen burl at the main fork, taper to a leader
        r = 0.52 * (1 - t) ** 0.82 + 0.05
        r += 0.18 * math.exp(-((t - 0.035) / 0.06) ** 2)
        r += 0.085 * math.exp(-((t - 0.50) / 0.045) ** 2)
        r += 0.06 * math.exp(-((t - 0.74) / 0.05) ** 2)
        trad.append(r * (1.0 + 0.045 * math.sin(i * 1.7 + 0.5)))
    gnarled_limb(bark, tpts, trad, 18, 5.3, kind="trunk", rime_k=0.52, ice_k=0.85, gnarl=0.075, twist=0.085,
                 cap=True, cap_col=DP["rime"])

    # ------------------------------------------------------------------ root knees
    root_info = []
    n_roots = 8
    for i in range(n_roots):
        ang = TAU * i / n_roots + rng.uniform(-0.26, 0.26)
        ca, sa = math.cos(ang), math.sin(ang)
        reach = rng.uniform(1.15, 2.05)
        h = rng.uniform(0.42, 0.86) * (1.0 - 0.25 * abs(math.cos(ang + 0.6)))
        ctrl = [(ca * 0.10, sa * 0.10, 0.78), (ca * 0.36, sa * 0.36, 0.36), (ca * (0.36 + reach * 0.30), sa * (0.36 + reach * 0.30), h * 0.66),
                (ca * (0.36 + reach * 0.60), sa * (0.36 + reach * 0.60), h), (ca * (0.36 + reach * 0.82), sa * (0.36 + reach * 0.82), h * 0.62),
                (ca * (0.36 + reach * 1.0), sa * (0.36 + reach * 1.0), 0.08), (ca * (0.36 + reach * 1.14), sa * (0.36 + reach * 1.14), -0.17)]
        pts = [(p.x, p.y, p.z) for p in catmull([(p[0], p[1], p[2], 0.0) for p in ctrl], 2)]
        nr = len(pts)
        r0 = rng.uniform(0.23, 0.30)
        radii = []
        for j in range(nr):
            t = j / (nr - 1)
            rr = r0 * (1.0 - 0.66 * t) * (1.0 + 0.10 * math.sin(j * 1.4 + i))
            if 0.42 < t < 0.72:
                rr *= 1.12   # knuckle swell
            radii.append(max(0.055, rr))
        gnarled_limb(bark, pts, radii, 10, 40.0 + i * 3.1, kind="root", rime_k=0.80, ice_k=0.45, gnarl=0.085, twist=0.14)
        apex = Vector(ctrl[3])
        KNUCKLES.append((apex + Vector((0, 0, radii[8] * 0.45)), (0.24 + 0.06 * rng.random(), 0.22, 0.10), 2, 400.0 + i))
        root_info.append((apex, radii[8]))
        # little knuckle spur
        if i % 2 == 0:
            d0 = (ca * 0.55 + rng.uniform(-0.3, 0.3), sa * 0.55 + rng.uniform(-0.3, 0.3), 0.35)
            add_branch(bark, apex + Vector((0, 0, 0.03)), d0, rng.uniform(0.35, 0.6), radii[8] * 0.45, 6, 7, rng, "root",
                       70.0 + i, gnarl=0.32, upbias=0.05, droop=0.75, rime_k=0.7, ice_k=0.4, r_end=0.03)

    # buttress burls / broken stub at the foot
    add_blob(bark, (0.36, 0.22, 0.42), (0.42, 0.36, 0.50), DP["bark_mid"], subdiv=3, seed=31.0, rough=0.26, freq=1.5,
             col_fn=lambda p, d, up_t, radial: bark_col(p, d.z, 31.0, 0.55, 0.6, "trunk")[:3], smooth=True, flat_bottom=-0.3)

    # ------------------------------------------------------------------ main fork limbs
    primaries = [
        # start, direction, length, r0, nseg, sides, seed, children, gnarl, upbias, droop, rime_k
        ((1.10, 0.02, 3.20), (-0.66, 0.34, 0.68), 4.35, 0.245, 17, 12, 101.0, 4, 0.27, 0.12, 0.35, 0.74),
        ((1.52, -0.08, 3.68), (0.36, -0.62, 0.70), 3.75, 0.215, 15, 12, 112.0, 3, 0.29, 0.15, 0.30, 0.76),
        ((1.34, -0.02, 3.58), (-0.16, 0.82, 0.55), 3.55, 0.205, 15, 11, 123.0, 3, 0.28, 0.15, 0.28, 0.76),
        ((2.02, -0.22, 5.06), (0.56, 0.36, 0.76), 3.95, 0.180, 16, 11, 134.0, 4, 0.26, 0.14, 0.34, 0.80),
        ((2.22, -0.28, 5.42), (-0.46, -0.50, 0.74), 3.25, 0.160, 14, 10, 145.0, 3, 0.28, 0.13, 0.32, 0.80),
        ((2.30, -0.28, 5.62), (0.86, -0.22, 0.48), 1.45, 0.135, 8, 9, 156.0, 0, 0.30, 0.05, 0.15, 0.72),
        ((1.74, -0.12, 4.02), (0.06, 0.62, 0.78), 3.20, 0.155, 13, 10, 167.0, 3, 0.30, 0.14, 0.32, 0.80),
        ((1.98, -0.19, 4.82), (0.88, 0.10, 0.46), 2.55, 0.145, 11, 10, 178.0, 3, 0.31, 0.10, 0.26, 0.80),
    ]
    for (st, dr, ln, rr, ns, sd, seed, ch, gn, ub, dro, rk) in primaries:
        pts, radii = add_branch(bark, st, dr, ln, rr, ns, sd, rng, "primary", seed, gnarl=gn, upbias=ub, droop=dro,
                                children=ch, child_len=(1.40, 2.50), child_frac=(0.28, 0.44), child_kind="secondary",
                                child_gnarl=0.31, rime_k=rk, ice_k=0.55, r_end=0.04 if ch == 0 else 0.028,
                                splinter=(ch == 0), record_tip=True, spawn_range=(0.30, 0.90), child_spread=(0.42, 0.92),
                                recurse_kwargs=dict(children=3, child_len=(0.55, 1.15), child_frac=(0.36, 0.52),
                                                    upbias=0.24, droop=0.45, rime_k=0.88, ice_k=0.5))
        if ch > 0:
            tip = Vector(pts[-1])
            tg = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
            for q in range(2):
                u, v = _perp_frame(tg)
                ang = rng.uniform(0, TAU)
                sp = rng.uniform(0.25, 0.62)
                cd = tg * math.cos(sp) + (u * math.cos(ang) + v * math.sin(ang)) * math.sin(sp)
                cd.z += rng.uniform(0.15, 0.42)
                cd.normalize()
                add_branch(bark, tip, cd, rng.uniform(0.60, 1.18), max(0.012, radii[-1] * rng.uniform(0.72, 1.0)), 7, 5,
                           rng, "twig", seed + 20.0 + q * 1.3, gnarl=0.34, upbias=0.20, droop=0.45, children=0,
                           rime_k=0.9, ice_k=0.5, r_end=0.007, record_tip=True)
        # snow knuckle at the limb root and occasional mid-limb snow saddle
        KNUCKLES.append((Vector(st) + Vector((0, 0, rr * 0.42)), (rr * 1.12, rr * 0.95, rr * 0.42), 3, seed + 0.5))
        idx = int(ns * 0.55)
        KNUCKLES.append((Vector(pts[idx]) + Vector((0, 0, radii[idx] * 0.72)), (radii[idx] * 1.45, radii[idx] * 1.2, radii[idx] * 0.60), 2, seed + 1.5))
        ICICLE_SPOTS.append((Vector(pts[int(ns * 0.38)]) + Vector((0, 0, -radii[int(ns * 0.38)] * 0.85)), radii[int(ns * 0.38)] * 0.42, 3, seed + 2.1))
        ICICLE_SPOTS.append((Vector(pts[int(ns * 0.72)]) + Vector((0, 0, -radii[int(ns * 0.72)] * 0.85)), radii[int(ns * 0.72)] * 0.36, 2, seed + 3.3))

    # crown snow cap at the leader tip
    top_tip = max(TWIG_TIPS, key=lambda q: q[0].z)
    KNUCKLES.append((top_tip[0] + Vector((0, 0, 0.02)), (0.20, 0.18, 0.11), 2, 901.0))
    # snow at a few outer twig clusters
    for q in range(6):
        tp, tr_ = TWIG_TIPS[rng.randrange(len(TWIG_TIPS))]
        KNUCKLES.append((tp + Vector((0, 0, 0.015)), (0.075 + rng.random() * 0.05, 0.07 + rng.random() * 0.04, 0.045), 2, 910.0 + q))

    for (center, radii, subdiv, seed) in KNUCKLES:
        snow_knuckle(rime, center, radii, seed, subdiv=subdiv)

    # ------------------------------------------------------------------ icicles
    for (p0, rr, count, seed) in ICICLE_SPOTS:
        rrng = random.Random(int(seed * 37))
        for q in range(count):
            off = Vector((rrng.uniform(-0.22, 0.22), rrng.uniform(-0.22, 0.22), 0.0))
            L = rrng.uniform(0.16, 0.46)
            p1 = p0 + off + Vector((rrng.uniform(-0.03, 0.03), rrng.uniform(-0.03, 0.03), -L))
            add_cone(ice, p0 + off, p1, rrng.uniform(0.020, 0.038), sides=5, cols=[DP["ice_pale"], DP["ice_turq"]])
    # a few icicles hanging from root knees / low burl
    for i in range(7):
        a = rng.uniform(0, TAU)
        px, py = math.cos(a) * 0.52, math.sin(a) * 0.46
        p0 = Vector((px * 1.1 + 0.2, py, 0.42 + 0.08 * rng.random()))
        p1 = p0 + Vector((rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), -rng.uniform(0.12, 0.30)))
        add_cone(ice, p0, p1, rng.uniform(0.018, 0.032), sides=5, cols=[DP["ice_pale"], DP["ice_turq"]])

    C.flush_all()
    st = B.asset_stats()
    st["glb_label"] = NAME
    st["notes"] = ("Ground origin; root knees bury at z~-0.2. Trunk leans toward +X and rises to "
                   "the leader fork; pale iced bark with rime/snow on upward faces, snow knuckles and icicles.")
    B.write_stats(NAME, st)
    B.save_source(NAME)
    st2, out = B.export_glb(NAME)
    st2.update({k: st[k] for k in ("glb_label", "notes")})
    B.write_stats(NAME, st2)
    print("STATS", NAME, {k: st2[k] for k in ("triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "materials")}, flush=True)
    if do_render:
        views = [
            dict(name="hero", pos=(8.9, -11.0, 4.9), target=(0.55, 0.0, 4.45), lens=35, samples=48),
            dict(name="detail_fork", pos=(4.4, -5.2, 3.9), target=(1.30, -0.05, 3.62), lens=46, samples=52),
            dict(name="detail_rime", pos=(-3.6, -5.0, 6.2), target=(0.4, 0.1, 5.4), lens=48, samples=52),
        ]
        C.render_views(NAME, views, ground_z=-0.04, ground_color=(0.52, 0.61, 0.74), sky=(0.26, 0.43, 0.70),
                       sun_color=(1.0, 0.90, 0.80), sun_energy=5.0, exposure=0.05, ground_size=100,
                       fill_energy=900, sun_rot=(54, 10, -38), sky_strength=0.85, samples_default=44)
    return st2


if __name__ == "__main__":
    build("norender" not in sys.argv)
