"""Phase4_CandyLollipopTreeC - Sugar-Rose Lollipop Bower.

Crafted mint-bark trunk with a lobed root flare and braided turquoise/cream
piping, arching scaffold limbs and a rose-window tracery ring supporting one
large central swirled disc, six surrounding petal discs and two wing discs in
turquoise / mint / rose / cream.  Candied flowers nest in the tracery gaps,
ribbon fans hang below the bower and sugar pearls dangle on spun threads.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_lollipop_lib import *

NAME = "Phase4_CandyLollipopTreeC"
ROOT = B.reset(NAME, seed=4433)
rng = random.Random(4433)

M = palette("p4c", {
    "bark": ("ct_mint", 0.52, 1.0),
}, {
    "turq": {"color": "16bcc2", "rough": 0.20, "coat": 0.6},
    "teal": {"color": "0c8590", "rough": 0.26, "coat": 0.45},
    "mint": {"color": "7be5c6", "rough": 0.20, "coat": 0.6},
    "leaf": {"color": "46c99c", "rough": 0.26, "coat": 0.45},
    "rose": {"color": "ef5488", "rough": 0.20, "coat": 0.6},
    "deeprose": {"color": "c73568", "rough": 0.24, "coat": 0.5},
    "cream": {"color": "fff0d8", "rough": 0.22, "coat": 0.55},
    "pearl": {"color": "fffaf3", "rough": 0.14, "coat": 0.75},
    "lilac": {"color": "c4a4ee", "rough": 0.22, "coat": 0.55},
    "gold": {"color": "f0c354", "rough": 0.20, "metal": 0.72},
})

# ---------------------------------------------------------------------------
# Root flare with braided turquoise/cream root piping
# ---------------------------------------------------------------------------
def mound_rf(a, j, z):
    return 1 + 0.13 * math.cos(7 * a + 0.4) + 0.06 * math.cos(10 * a - 1.0) + 0.03 * math.sin(4 * a + j)


B.lathe("rootMound", [(0.0, 1.0), (0.45, 0.94), (0.70, 0.78), (0.95, 0.56), (1.15, 0.36), (1.32, 0.20), (1.44, 0.08), (1.50, 0.0), (0.0, 0.0)],
        32, M["bark"], center=(0, 0, 0), smooth=True, radial_fn=mound_rf, uv_tile=1.0)
for k in range(9):
    a = TAU * k / 9 + 0.12 + 0.10 * math.sin(k * 2.4)
    length = 1.86 + 0.40 * math.sin(k * 2.0 + 0.7)
    wig = 0.22 * math.sin(k * 3.3 + 0.4)
    ctrl = [(math.cos(a) * 0.36, math.sin(a) * 0.36, 0.66),
            (math.cos(a + 0.15) * 0.92, math.sin(a + 0.15) * 0.92, 0.46),
            (math.cos(a + wig) * (length * 0.78), math.sin(a + wig) * (length * 0.78), 0.23),
            (math.cos(a + wig * 0.5) * length, math.sin(a + wig * 0.5) * length, 0.055)]
    pts = catmull(ctrl, 11)
    rad = linear_radii(0.30, 0.038, 11, power=0.82, bulge=0.025)
    organic_tube(f"root{k}", pts, rad, 9, M["bark"], ridges=5, ridge_amp=0.12, twist=0.65, phase=k * 0.8, uv_tile=1.0)
    helix_ribbon(f"rootTurq{k}", pts[1:], rad[1:], M["turq"], starts=2, turns=1.2 + 0.2 * (k % 2), width=0.058, phase=k * 0.9, sides=5)
    helix_ribbon(f"rootCream{k}", pts[1:], rad[1:], M["cream"], starts=2, turns=1.2 + 0.2 * (k % 2), width=0.040, phase=k * 0.9 + PI / 2, sides=5)
    if k % 3 == 0:
        aa = a + 0.34
        flower(f"rootBud{k}", (math.cos(aa) * 1.36, math.sin(aa) * 1.36, 0.10), (math.cos(aa) * 0.5, math.sin(aa) * 0.5, 0.86), 0.30,
               [M["rose"], M["cream"]], M["gold"], petals=5, layers=1)

# ---------------------------------------------------------------------------
# Crafted trunk
# ---------------------------------------------------------------------------
TRUNK_CTRL = [(0.0, 0.0, 0.42), (0.17, 0.05, 0.95), (0.40, 0.20, 2.40), (0.02, 0.30, 3.85),
              (-0.27, 0.10, 5.05), (0.00, 0.20, 6.15), (0.30, 0.30, 6.95)]
trunk = catmull(TRUNK_CTRL, 20)
trad = linear_radii(0.68, 0.35, 20, flare=0.14, power=0.84, bulge=0.035)
organic_tube("barkTrunk", trunk, trad, 15, M["bark"], ridges=6, ridge_amp=0.09, twist=1.0, phase=0.2, uv_tile=1.0)
helix_ribbon("trunkTurq", trunk, trad, M["turq"], starts=3, turns=3.3, width=[0.112 - 0.054 * (i / 20) for i in range(21)], phase=0.25, sides=6)
helix_ribbon("trunkCream", trunk, trad, M["cream"], starts=3, turns=3.3, width=[0.078 - 0.034 * (i / 20) for i in range(21)], phase=0.25 + PI / 3, sides=5)

HUB = Vector((0.22, 0.28, 6.72))
for i, (p, s, mm) in enumerate(((HUB, (0.48, 0.46, 0.36), "bark"), ((0.03, 0.20, 3.86), (0.62, 0.58, 0.32), "bark"),
                                ((0.01, 0.17, 5.15), (0.48, 0.44, 0.29), "bark"))):
    sphere_at(f"knot{i}", p, 1.0, M["bark"], segments=14, rings=8, scale=s)

# ---------------------------------------------------------------------------
# Rose-window layout: central disc + six petal discs + two wing discs
# ---------------------------------------------------------------------------
W = Vector((0.0, 0.48, 12.15))
RHO = 2.98
DISC_SPECS = []
DISC_SPECS.append(("heart", (0.0, 0.66, 12.15), (0.03, 0.86, 0.50), 1.96, 0.44, "mint", "rose", "cream", "gold", 4, 0.86, 0.30, 16))
OUTER = [
    (90,  "top",     "cream", "rose", "turq", "gold", 3, 0.95, 0.15),
    (30,  "upperR",  "mint", "cream", "rose", "gold", 3, 1.05, 0.55),
    (-30, "lowerR",  "rose", "cream", "turq", "gold", 3, 1.02, 0.20),
    (-90, "bottom",  "turq", "cream", "mint", "gold", 3, 1.08, 0.70),
    (-150,"lowerL",  "cream", "turq", "rose", "rose", 3, 1.0, 0.05),
    (150, "upperL",  "rose", "mint", "cream", "gold", 3, 0.98, 0.40),
]
for (deg, tag, base, stripe, rim, boss, arms, wind, roll) in OUTER:
    a = math.radians(deg)
    c = (math.cos(a) * RHO, 0.48 + 0.50 * math.cos(a) + 0.26 * max(0.0, -math.sin(a)), 12.15 + math.sin(a) * RHO)
    n = (math.cos(a) * 0.40, 0.80, math.sin(a) * 0.40 + 0.13)
    DISC_SPECS.append((tag, c, n, 1.29, 0.34, base, stripe, rim, boss, arms, wind, roll, 0))
DISC_SPECS.append(("wingL", (-4.48, 0.92, 10.02), (-0.16, 0.88, 0.36), 1.10, 0.31, "turq", "cream", "rose", "gold", 3, 1.05, 0.25, 0))
DISC_SPECS.append(("wingR", (4.52, 0.58, 10.68), (0.58, 0.72, 0.38), 1.12, 0.31, "rose", "cream", "mint", "gold", 3, 1.0, 0.60, 0))

DC = {}
for (tag, c, nrm, R, th, base, stripe, rim, boss, arms, wind, roll, beads) in DISC_SPECS:
    swirl_disc(f"lolli_{tag}", c, nrm, R, th, M[base], M[stripe], M[rim], M[boss], arms=arms, winding=wind,
               segs=32 if R > 1.8 else 26, roll=roll, front=True, back=True, relief=1.0, beads=beads,
               bead_mat=M["pearl"] if beads else None)
    DC[tag] = (Vector(c), Vector(nrm).normalized(), R, th)

# extra cream filigree arms on the heart disc for a richer rose-window swirl
Ch, Nh, Rh, Th = DC["heart"]
_, Uh, Vh = plane_frame(Nh, 0.30 + PI / 4)
for k in range(4):
    sp, sr = [], []
    for i in range(21):
        s = i / 20
        rho = 0.26 + 0.63 * s
        ang = 0.30 + PI / 4 + TAU * k / 4 + 0.86 * TAU * s
        p = Ch + (Uh * math.cos(ang) + Vh * math.sin(ang)) * (Rh * 0.945 * rho) + Nh * (Rh * 0.118 * (1.0 if s < 0.98 else 0.9))
        sp.append(tuple(p))
        sr.append(Rh * 0.030 * (0.4 + 0.6 * min(1.0, s * 4)))
    B.tube(f"heartFiligree{k}", sp, sr, 5, M["cream"], smooth=True)

# ---------------------------------------------------------------------------
# Scaffold limbs: central leader, six radiating branches, two wing arches
# ---------------------------------------------------------------------------
def limb(name, start, end, r0, r1, bow=(0, 0, 0), turns=1.8, stripes=("turq", "cream"), n=11, stripe_w=0.062, sides=10):
    start, end = Vector(start), Vector(end)
    d = end - start
    c1 = start + d * 0.26 + Vector(bow)
    c2 = start + d * 0.70 + Vector(bow) * 0.55
    pts = catmull([start, c1, c2, end], n)
    rad = linear_radii(r0, r1, n, power=0.86, bulge=0.022)
    organic_tube(name, pts, rad, sides, M["bark"], ridges=5, ridge_amp=0.09, twist=1.3, phase=(start.x + start.y) * 1.7, uv_tile=1.0)
    for j, sm in enumerate(stripes):
        helix_ribbon(f"{name}_s{j}", pts, rad, M[sm], starts=2, turns=turns, width=[stripe_w * (1 - 0.42 * j) - 0.025 * (i / n) for i in range(n + 1)],
                     phase=j * PI / 2 + 0.4, sides=5)
    return pts, rad


def attach(tag, frac=0.2):
    C, N, R, th = DC[tag]
    return C - N * (th * frac)


# central scaffold stem into the back of the heart disc
limb("scaffoldHeart", HUB - Vector((0, 0, 0.12)), attach("heart", 0.22), 0.35, 0.105, bow=(0.10, 0.12, 0.15), turns=2.5, stripes=("turq", "cream", "rose"), n=15, stripe_w=0.082, sides=11)

# one arching limb per outer petal disc, starting at the hub fork
for i, (deg, tag, base, stripe, rim, boss, *_) in enumerate(OUTER):
    a = math.radians(deg)
    end = attach(tag, 0.20)
    out = Vector((math.cos(a), 0.10 * math.sin(a), math.sin(a)))
    start = HUB + Vector((math.cos(a) * 0.15, 0.02, math.sin(a) * 0.15 - 0.12))
    # limbs rise steeply near the trunk then fan out to the petal discs
    bow = (out.x * 0.55, -0.10 + 0.25 * max(0.0, -out.z), 0.78 + 0.38 * max(0.0, out.z) + 0.25 * max(0.0, -math.sin(a)))
    limb(f"limb_{tag}", start, end, 0.255 if abs(deg) != 90 else 0.275, 0.09, bow=bow, turns=1.75 + 0.15 * (i % 2), stripes=("turq", "cream"), n=12, stripe_w=0.060, sides=10)

# two low wing arches from the same fork
limb("limb_wingL", HUB + Vector((-0.16, 0.0, -0.20)), attach("wingL", 0.20), 0.265, 0.092, bow=(-0.55, -0.18, 0.68), turns=2.1, stripes=("turq", "cream"), n=12, stripe_w=0.062, sides=10)
limb("limb_wingR", HUB + Vector((0.16, 0.0, -0.26)), attach("wingR", 0.20), 0.265, 0.092, bow=(0.55, -0.18, 0.86), turns=2.1, stripes=("turq", "cream"), n=12, stripe_w=0.062, sides=10)

# rose-window tracery ring + scalloped spokes sitting behind the discs
torus_at("traceryRing", W, (0, 1, 0), RHO, 0.105, M["turq"], segs=48, sides=8)
torus_at("traceryRingInner", W, (0, 1, 0), 2.08, 0.080, M["cream"], segs=40, sides=7)
for k in range(12):
    a = TAU * k / 12
    if k % 2 == 0:
        # spokes from inner cream ring to outer turquoise ring, between discs
        a2 = a + TAU / 12
        p0 = W + Vector((math.cos(a2) * 2.08, 0.0, math.sin(a2) * 2.08))
        p1 = W + Vector((math.cos(a2) * RHO, 0.0, math.sin(a2) * RHO))
        B.tube(f"spoke{k}", [tuple(p0), tuple(W + (p1 - W) * 0.5 + Vector((0, 0.05, 0))), tuple(p1)], 0.070, 7, M["turq"], smooth=True)
    else:
        # beaded outer cusps along the ring
        p = W + Vector((math.cos(a) * RHO, 0.0, math.sin(a) * RHO))
        sphere_at(f"cuspBead{k}", p + Vector((0, -0.06, 0)), 0.15, M["cream"], segments=12, rings=7)
# mint calyx beads seated on the tracery ring between the petal discs
for k in range(6):
    a = TAU * k / 6 + TAU / 12
    p = W + Vector((math.cos(a) * RHO, 0.03, math.sin(a) * RHO))
    sphere_at(f"ringCalyx{k}", p, 0.16, M["mint"], segments=12, rings=7)

# ---------------------------------------------------------------------------
# Candied flowers nested in the tracery gaps + blossoms on limbs
# ---------------------------------------------------------------------------
GAP_FLOWERS = [
    (60, 0.48, ["rose", "mint"], "gold"), (0, 0.44, ["turq", "cream"], "gold"), (-60, 0.46, ["cream", "rose"], "gold"),
    (-120, 0.47, ["mint", "lilac"], "gold"), (180, 0.46, ["rose", "cream"], "gold"), (120, 0.46, ["turq", "cream"], "gold"),
]
for i, (deg, R, ms, ce) in enumerate(GAP_FLOWERS):
    a = math.radians(deg)
    c = W + Vector((math.cos(a) * 3.48, 0.16 + 0.58 * math.cos(a) + 0.25 * max(0.0, -math.sin(a)), math.sin(a) * 3.48))
    n = (math.cos(a) * 0.45, 0.86, math.sin(a) * 0.32)
    flower(f"gapFlower{i}", c, n, R, [M[x] for x in ms], M[ce], petals=6, layers=2, roll=0.36 * i)
    # mint calyx bead beneath each gap flower
    sphere_at(f"gapFlowerCalyx{i}", c - Vector(n) * R * 0.24, R * 0.42, M["mint"], segments=12, rings=7)

LIMB_FLOWERS = [
    ((0.62, 0.72, 7.72), (0.32, 0.86, 0.42), 0.37, ["rose", "pearl"], "gold"),
    ((-1.15, 0.78, 8.18), (-0.55, 0.80, 0.38), 0.32, ["mint", "cream"], "gold"),
    ((1.25, 0.82, 8.28), (0.55, 0.80, 0.38), 0.32, ["turq", "cream"], "gold"),
    ((-3.38, 1.08, 9.32), (-0.80, 0.55, 0.26), 0.30, ["rose", "cream"], "gold"),
    ((3.46, 0.92, 9.52), (0.82, 0.52, 0.26), 0.30, ["lilac", "cream"], "gold"),
    ((-1.92, 0.42, 9.38), (0.0, 0.88, 0.46), 0.27, ["mint", "pearl"], "gold"),
    ((1.92, 0.48, 9.34), (0.0, 0.88, 0.46), 0.27, ["rose", "mint"], "gold"),
]
for i, (p, n, r, ms, ce) in enumerate(LIMB_FLOWERS):
    flower(f"limbFlower{i}", p, n, r, [M[x] for x in ms], M[ce], petals=6, layers=2, roll=0.25 * i + 0.1)

# ---------------------------------------------------------------------------
# Ribbon fans: leaf-like candy fans at the bower underside and hub
# ---------------------------------------------------------------------------
FANS = [
    ((0.02, 1.10, 8.16), (0.02, 0.32, -0.94), 1.42, 0.155, ["mint", "turq", "cream", "rose"], 6),
    ((-2.12, 0.92, 9.36), (-0.64, 0.25, -0.72), 1.34, 0.145, ["turq", "mint", "cream", "lilac"], 6),
    ((2.14, 0.96, 9.42), (0.64, 0.25, -0.72), 1.34, 0.145, ["rose", "mint", "cream", "turq"], 6),
    ((-4.58, 0.92, 9.22), (-0.42, 0.28, -0.86), 1.28, 0.14, ["mint", "cream", "turq", "rose"], 5),
    ((4.62, 0.72, 9.88), (0.42, 0.28, -0.86), 1.28, 0.14, ["rose", "turq", "cream", "mint"], 5),
    ((0.26, 0.82, 7.42), (0.06, 0.56, 0.82), 1.50, 0.15, ["mint", "cream", "rose", "turq"], 6),
    ((-1.02, 0.88, 7.58), (-0.66, 0.30, 0.68), 1.30, 0.135, ["turq", "mint", "cream", "lilac"], 5),
    ((1.28, 1.02, 7.70), (0.68, 0.30, 0.64), 1.30, 0.135, ["rose", "cream", "mint", "turq"], 5),
]
for i, (base, toward, ln, wd, ms, nb) in enumerate(FANS):
    ribbon_fan(f"fan{i}", base, toward, ln, [M[x] for x in ms], blades=nb, spread=1.3, width=wd, thick=0.06, bend=(0, 0.10, 0.04), steps=6)

# ---------------------------------------------------------------------------
# Dangling sugar pearls
# ---------------------------------------------------------------------------
DANGLES = [
    ((0.02, 1.16, 8.02), 1.36, (0.15, 0.09), 0.155, ["pearl", "rose", "gold"], 3),
    ((-2.22, 1.18, 9.20), 1.18, (0.12, 0.08), 0.14, ["mint", "pearl", "gold"], 3),
    ((2.24, 1.20, 9.26), 1.32, (0.13, 0.10), 0.15, ["rose", "pearl", "gold"], 3),
    ((-4.72, 1.16, 9.05), 1.25, (0.12, 0.08), 0.14, ["turq", "pearl", "gold"], 2),
    ((4.76, 0.96, 9.70), 1.10, (0.12, 0.09), 0.135, ["lilac", "pearl", "gold"], 2),
    ((-3.28, 1.28, 10.86), 0.92, (0.11, 0.08), 0.125, ["rose", "pearl", "gold"], 2),
    ((3.42, 1.46, 11.28), 1.05, (0.12, 0.08), 0.13, ["mint", "pearl", "gold"], 2),
]
for i, (st, drop, sway, pr, ms, nb) in enumerate(DANGLES):
    dangle(f"dangle{i}", st, drop, sway, pr, M["cream"], [M[x] for x in ms], beads=nb)

views = [
    {"name": "hero", "pos": (11.7, 21.7, 8.5), "target": (0.0, 0.25, 7.98), "lens": 37, "samples": 32},
    {"name": "detail", "pos": (7.4, 12.0, 12.4), "target": (0.05, 0.9, 12.45), "lens": 36, "samples": 28},
]
stats, est = finalize(NAME, views, ground_color=(0.14, 0.20, 0.14), sun_color=(1.0, 0.79, 0.58),
                      sky=(0.24, 0.35, 0.58), sun_energy=4.0, exposure=0.03, ground_z=-0.04, target_tris=37000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"], len(stats["materials"]))
