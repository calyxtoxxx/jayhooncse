"""Phase4_CandyLollipopTreeA - Peppermint Pinwheel Tree.

Gnarled red-and-cream twisted candy-cane trunk with a lobed root flare and
real forked limbs carrying eight overlapping hand-pulled spiral lollipops
(raised multi-arm pinwheel ridges on both faces, rolled rims, sugar pearls),
two smaller side-branch lollipops, gumdrops, blossoms, ribbon fans and
hanging sugar dangles.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_lollipop_lib import *

NAME = "Phase4_CandyLollipopTreeA"
ROOT = B.reset(NAME, seed=4411)
rng = random.Random(4411)

M = palette("p4a", {
    "cane": ("ct_cream", 0.46, 1.0),
}, {
    "red": {"color": "d62046", "rough": 0.20, "coat": 0.6},
    "cherry": {"color": "b81f40", "rough": 0.24, "coat": 0.5},
    "rose": {"color": "ee4d80", "rough": 0.20, "coat": 0.6},
    "pink": {"color": "ff97b4", "rough": 0.22, "coat": 0.5},
    "mint": {"color": "4fd6b5", "rough": 0.20, "coat": 0.6},
    "leaf": {"color": "3fbd90", "rough": 0.26, "coat": 0.45},
    "cream": {"color": "ffecd2", "rough": 0.22, "coat": 0.55},
    "gold": {"color": "f0c354", "rough": 0.20, "metal": 0.72},
    "sugar": {"color": "fff9f0", "rough": 0.16, "coat": 0.7},
})

# ---------------------------------------------------------------------------
# Root flare: lobed mound + eight sinuous buttress roots
# ---------------------------------------------------------------------------
def mound_rf(a, j, z):
    return 1 + 0.115 * math.cos(5 * a + 0.6) + 0.055 * math.cos(9 * a - 1.3) + 0.03 * math.sin(3 * a + j)


B.lathe("rootMound", [(0.0, 0.95), (0.42, 0.90), (0.62, 0.76), (0.86, 0.54), (1.08, 0.34), (1.26, 0.20), (1.38, 0.09), (1.46, 0.0), (0.0, 0.0)],
        30, M["cane"], center=(0, 0, 0), smooth=True, radial_fn=mound_rf)
for k in range(8):
    a = TAU * k / 8 + 0.25 + 0.12 * math.sin(k * 2.3)
    length = 1.75 + 0.42 * math.sin(k * 1.9 + 0.5)
    wig = 0.24 * math.sin(k * 3.1)
    ctrl = [(math.cos(a) * 0.34, math.sin(a) * 0.34, 0.62),
            (math.cos(a + 0.16) * 0.86, math.sin(a + 0.16) * 0.86, 0.44),
            (math.cos(a + wig) * (length * 0.80), math.sin(a + wig) * (length * 0.80), 0.22),
            (math.cos(a + wig * 0.5) * length, math.sin(a + wig * 0.5) * length, 0.055)]
    pts = catmull(ctrl, 11)
    rad = linear_radii(0.30, 0.035, 11, power=0.8, bulge=0.025)
    organic_tube(f"root{k}", pts, rad, 9, M["cane"], ridges=4, ridge_amp=0.11, twist=0.55, phase=k * 0.8)
    helix_ribbon(f"rootKiss{k}", pts[1:], rad[1:], M["red"], starts=2, turns=1.15 + 0.2 * (k % 2), width=0.052, phase=k * 0.9, sides=5)
    # candied sugar pebbles nestled between roots
    if k % 2 == 0:
        aa = a + 0.39
        gumdrop(f"rootDrop{k}", (math.cos(aa) * 1.26, math.sin(aa) * 1.26, 0.05), 0.26, M[["rose", "mint", "red", "pink"][(k // 2) % 4]], hscale=1.15, segs=10)

# ---------------------------------------------------------------------------
# Twisted candy-cane trunk and leader
# ---------------------------------------------------------------------------
TRUNK_CTRL = [(0.0, 0.0, 0.40), (0.16, 0.06, 0.92), (0.42, 0.22, 2.35), (0.06, 0.30, 3.80),
              (-0.30, 0.08, 5.05), (0.02, 0.10, 6.15)]
trunk = catmull(TRUNK_CTRL, 19)
trad = linear_radii(0.70, 0.37, 19, flare=0.10, power=0.82, bulge=0.035)
organic_tube("caneTrunk", trunk, trad, 15, M["cane"], ridges=6, ridge_amp=0.085, twist=1.05, phase=0.3)
helix_ribbon("caneTrunkStripe", trunk[:18], trad[:18], M["red"], starts=4, turns=3.25, width=[0.125 - 0.050 * (i / 17) for i in range(18)], phase=0.35, sides=6, sink=1.08)
helix_ribbon("caneTrunkPearl", trunk[:18], [r + 0.012 for r in trad[:18]], M["pink"], starts=4, turns=3.25, width=0.040, phase=0.35 + PI / 4, sides=5, sink=1.13)

HUB = Vector((0.05, 0.10, 6.05))
leader_ctrl = [HUB, (0.30, 0.04, 7.15), (0.62, 0.02, 8.45), (0.36, 0.16, 9.85), (0.20, 0.12, 11.65), (0.15, 0.14, 13.38)]
leader = catmull(leader_ctrl, 15)
lrad = linear_radii(0.36, 0.105, 15, power=0.9, bulge=0.03)
organic_tube("leader", leader, lrad, 12, M["cane"], ridges=5, ridge_amp=0.085, twist=1.0, phase=1.1)
helix_ribbon("leaderStripe", leader, lrad, M["red"], starts=3, turns=2.7, width=[0.078 - 0.030 * (i / 14) for i in range(15)], phase=1.0, sides=5)

# swollen fork collars / knots
for i, (p, s, tag) in enumerate(((HUB, (0.47, 0.45, 0.34), "hub"), ((0.62, 0.04, 8.5), (0.26, 0.25, 0.20), "leaderMid"), ((0.02, 0.18, 3.85), (0.62, 0.58, 0.30), "waist"))):
    sphere_at(f"knot{tag}", p, 1.0, M["cane"], segments=14, rings=8, scale=s)

# ---------------------------------------------------------------------------
# Hand-pulled spiral lollipops
# ---------------------------------------------------------------------------
# tag, center, normal, R, thick, base, stripe, rim, boss, arms, winding, roll, beads
DISC_SPECS = [
    ("crown",   (0.15, 0.34, 13.56), (0.06, 0.42, 0.90), 2.08, 0.46, "cream", "red",    "mint",  "gold", 4, 0.82, 0.35, 14),
    ("left",    (-3.05, 0.60, 11.55), (-0.56, 0.63, 0.42), 1.76, 0.42, "mint",  "cream",  "rose",  "gold", 3, 1.00, 0.15, 0),
    ("right",   (3.15, 0.38, 11.45), (0.60, 0.60, 0.40), 1.73, 0.42, "rose",  "cream",  "mint",  "gold", 3, 1.00, 0.55, 0),
    ("lowleft", (-2.72, 2.38, 9.20), (-0.36, 0.86, 0.24), 1.56, 0.38, "cream", "rose",   "mint",  "gold", 2, 1.15, 0.25, 0),
    ("lowright",(2.58, 2.30, 9.05), (0.42, 0.86, 0.22), 1.52, 0.38, "rose",  "mint",   "cream", "gold", 3, 0.95, 0.65, 0),
    ("front",   (0.50, 2.76, 11.25), (0.12, 0.90, 0.36), 1.50, 0.38, "cream", "mint",   "rose",  "gold", 2, 1.25, 0.10, 0),
    ("backR",   (3.52, -1.30, 10.45), (0.62, -0.56, 0.42), 1.48, 0.36, "mint", "rose",   "cream", "gold", 3, 0.98, 0.30, 0),
    ("backL",   (-3.48, -1.15, 10.35), (-0.68, -0.52, 0.38), 1.45, 0.36, "cream", "red",   "mint",  "gold", 2, 1.08, 0.75, 0),
    ("smallL",  (-4.52, 1.20, 7.32), (-0.52, 0.78, 0.34), 0.84, 0.23, "mint", "rose",   "cream", "gold", 2, 1.20, 0.20, 0),
    ("smallR",  (4.66, 0.86, 7.88), (0.62, 0.72, 0.30), 0.88, 0.23, "cream", "rose",   "mint",  "gold", 2, 1.18, 0.60, 0),
]

DISC = {}
for (tag, c, nrm, R, th, base, stripe, rim, boss, arms, wind, roll, beads) in DISC_SPECS:
    big = R > 1.0
    swirl_disc(f"lolli_{tag}", c, nrm, R, th, M[base], M[stripe], M[rim], M[boss], arms=arms, winding=wind,
               segs=28 if big else 22, roll=roll, front=True, back=True, relief=1.0, beads=beads, bead_mat=M["sugar"] if beads else None)
    DISC[tag] = (Vector(c), Vector(nrm).normalized(), R, th)

# ---------------------------------------------------------------------------
# Real forked limbs from the central hub + leader (ends buried in disc backs)
# ---------------------------------------------------------------------------
limb_paths = {}
for i, (tag, c, nrm, R, th, *_rest) in enumerate(DISC_SPECS):
    if tag.startswith("small"):
        continue
    C, N = Vector(c), Vector(nrm).normalized()
    end = C - N * (th * 0.16)
    if tag == "crown":
        limb_paths[tag] = leader
        continue
    side = Vector((end.x, end.y, 0)) - Vector((HUB.x, HUB.y, 0))
    if side.length < 0.2:
        side = Vector((1, 0, 0))
    out = side.normalized()
    start = HUB + out * 0.12 - Vector((0, 0, 0.18))
    c1 = HUB + out * 0.85 + Vector((0, 0, 0.95 + 0.22 * (i % 3)))
    c2 = HUB.lerp(end, 0.62) + out * 0.42 + Vector((0, 0, 0.55 if end.z > HUB.z + 1.5 else -0.30))
    pts = catmull([start, c1, c2, end + N * 0.10], 12)
    rad = linear_radii(0.305 if R > 1.6 else 0.255, 0.095, 12, power=0.85, bulge=0.025)
    organic_tube(f"limb_{tag}", pts, rad, 10, M["cane"], ridges=5, ridge_amp=0.085, twist=1.25, phase=i * 0.9)
    helix_ribbon(f"limb_{tag}_stripe", pts, rad, M["red"], starts=2, turns=1.9, width=[0.062 - 0.028 * (j / 12) for j in range(13)], phase=i * 1.3, sides=5)
    limb_paths[tag] = pts
    # swollen fork node where the limb joins the hub
    sphere_at(f"limb_{tag}_collar", pts[1], 1.0, M["cane"], segments=10, rings=6, scale=(0.33 if R > 1.6 else 0.28, 0.33, 0.30))

# side branches for the two little lollipops (true forks along the trunk)
SIDE_SPECS = [("smallL", (-0.20, 0.04, 3.20), 0.245, 0.085), ("smallR", (0.20, 0.12, 4.25), 0.245, 0.085)]
for i, (tag, start, r0, r1) in enumerate(SIDE_SPECS):
    C, N, R, th = DISC[tag]
    end = C - N * (th * 0.20)
    sgn = -1 if C.x < 0 else 1
    ctrl = [start, (sgn * 0.95, 0.35, start[2] + 0.75), (sgn * 2.65, 0.95, end.z - 1.85), (sgn * 3.75, end.y - 0.20, end.z - 0.55), end + N * 0.08]
    pts = catmull(ctrl, 12)
    rad = linear_radii(r0, r1, 12, power=0.85, bulge=0.02)
    organic_tube(f"sideLimb_{tag}", pts, rad, 9, M["cane"], ridges=4, ridge_amp=0.09, twist=1.3, phase=0.7 + i)
    helix_ribbon(f"sideLimb_{tag}_stripe", pts, rad, M["red"], starts=2, turns=1.7, width=0.058, phase=i * 1.8, sides=5)
    limb_paths[tag] = pts

# ---------------------------------------------------------------------------
# Gumdrops, blossoms, ribbon fans and dangling sugar pearls
# ---------------------------------------------------------------------------
GUMS = [
    ((0.86, 0.52, 6.72), 0.30, "rose"), ((-0.62, 0.66, 6.52), 0.27, "mint"), ((0.05, 0.78, 7.42), 0.25, "pink"),
    ((-1.72, 1.38, 7.16), 0.28, "red"), ((1.86, 1.26, 7.32), 0.29, "mint"), ((0.30, 0.78, 3.86), 0.24, "rose"),
    ((3.36, 1.72, 8.52), 0.27, "pink"), ((-3.46, 1.68, 8.45), 0.28, "mint"),
]
for i, (p, r, mm) in enumerate(GUMS):
    gumdrop(f"gum{i}", p, r, M[mm], hscale=1.28, segs=10)

# ribbon leaf tufts flanking the hub and outer limbs
FANS = [
    ((0.05, 0.62, 7.05), (0.05, 0.55, 0.95), 1.65, 0.125, ["leaf", "cream", "mint", "pink"], 6),
    ((-1.55, 1.05, 7.25), (-0.75, 0.25, 0.62), 1.55, 0.115, ["mint", "leaf", "cream", "pink"], 6),
    ((1.62, 1.02, 7.40), (0.78, 0.25, 0.58), 1.55, 0.115, ["rose", "pink", "leaf", "cream"], 6),
    ((3.55, 1.75, 8.72), (0.70, 0.35, 0.62), 1.25, 0.095, ["mint", "leaf", "pink", "cream"], 5),
    ((-3.62, 1.76, 8.60), (-0.72, 0.35, 0.58), 1.25, 0.095, ["rose", "pink", "leaf", "cream"], 5),
    ((-3.40, 1.05, 10.15), (-0.85, 0.35, 0.38), 1.20, 0.090, ["leaf", "mint", "cream"], 5),
    ((3.42, 0.95, 10.20), (0.85, 0.35, 0.38), 1.20, 0.090, ["leaf", "mint", "cream", "pink"], 5),
]
for i, (base, toward, ln, wd, ms, nb) in enumerate(FANS):
    ribbon_fan(f"fan{i}", base, toward, ln, [M[x] for x in ms], blades=nb, spread=1.25, width=wd * 1.65, thick=0.065, bend=(0, 0.10, 0.05), steps=6)

# frosted candy blossoms dotted along limbs and rim knots
FLOWERS = [
    ((0.23, 0.98, 8.02), (0.05, 0.86, 0.50), 0.36, ["rose", "pink"], "gold"),
    ((-1.80, 1.68, 7.80), (-0.30, 0.80, 0.52), 0.32, ["mint", "sugar"], "gold"),
    ((1.92, 1.55, 7.95), (0.34, 0.80, 0.50), 0.32, ["pink", "cream"], "gold"),
    ((3.90, 2.42, 8.40), (0.55, 0.72, 0.42), 0.28, ["mint", "sugar"], "gold"),
    ((-3.95, 2.42, 8.30), (-0.55, 0.72, 0.42), 0.28, ["rose", "cream"], "gold"),
    ((0.88, 2.04, 9.98), (0.25, 0.90, 0.36), 0.28, ["rose", "pink"], "sugar"),
]
for i, (p, n, r, ms, ce) in enumerate(FLOWERS):
    flower(f"blossom{i}", p, n, r, [M[x] for x in ms], M[ce], petals=6, layers=2, roll=0.3 * i)

# dangling sugar threads with pearls from the low discs
DANGLES = [
    ((-2.86, 2.68, 7.95), 1.40, (0.16, 0.10), 0.155, ["pink", "rose", "gold"], 2),
    ((2.78, 2.60, 7.82), 1.55, (0.13, 0.12), 0.165, ["mint", "cream", "gold"], 3),
    ((0.42, 3.02, 9.98), 1.35, (0.15, 0.08), 0.145, ["rose", "pink", "gold"], 2),
    ((4.86, 1.22, 7.12), 1.22, (0.12, 0.12), 0.135, ["sugar", "mint", "gold"], 2),
    ((-4.70, 1.56, 6.58), 1.05, (0.12, 0.08), 0.13, ["rose", "cream", "gold"], 2),
]
for i, (st, drop, sway, pr, ms, nb) in enumerate(DANGLES):
    dangle(f"dangle{i}", st, drop, sway, pr, M["sugar"], [M[x] for x in ms], beads=nb)

views = [
    {"name": "hero", "pos": (12.4, 20.6, 8.3), "target": (0.0, 0.0, 7.72), "lens": 36, "samples": 32},
    {"name": "detail", "pos": (8.4, 11.4, 10.3), "target": (-0.1, 0.9, 10.8), "lens": 38, "samples": 28},
]
stats, est = finalize(NAME, views, ground_color=(0.14, 0.21, 0.10), sun_color=(1.0, 0.78, 0.56),
                      sky=(0.25, 0.36, 0.58), sun_energy=4.0, exposure=0.02, ground_z=-0.04, target_tris=36000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"], len(stats["materials"]))
