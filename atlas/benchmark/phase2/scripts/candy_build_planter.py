"""ATLAS Phase 2 - Phase2_CandyPlanter: giant macaron planter with mint topiary."""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyPlanter"
B.reset(NAME, seed=5505)
M = C.make_materials()
rose_enamel = B.flat("candy_strawberry_macaron", (0.91, 0.46, 0.57), rough=0.34, coat=0.35)
mint_enamel = B.flat("candy_pistachio_macaron", (0.54, 0.82, 0.70), rough=0.34, coat=0.35)
cream_icing = B.flat("candy_vanilla_icing", (0.97, 0.91, 0.82), rough=0.32, coat=0.30)
lilac_enamel = B.flat("candy_lilac_icing", (0.78, 0.62, 0.88), rough=0.36, coat=0.30)

# ---------------------------------------------------------------------------
# 1. Three macaron feet
# ---------------------------------------------------------------------------
B.set_collection("01_Macaron_Feet")
for k, (ang, topmat) in enumerate(((PI / 2, M.pink), (PI / 2 + 2 * PI / 3, M.mint_gloss), (PI / 2 - 2 * PI / 3, M.pink))):
    x, y = math.cos(ang) * 0.225, math.sin(ang) * 0.225
    C.macaron(f"planter_macaron_foot_{k}", (x, y, 0.090), r=0.128, top=topmat, fill=M.porcelain, seg=22, h=0.095)
    # gold-centred sugar rosette pinned on each front-facing foot
    C.bead(f"foot_rosette_{k}", (x * 1.22, y * 1.22, 0.095), 0.034, M.gold, (1, 1, 0.55), segments=10, rings=6)

# ---------------------------------------------------------------------------
# 2. Giant macaron planter bowl: rose base shell, ruffled cream, mint bowl
# ---------------------------------------------------------------------------
B.set_collection("02_Macaron_Planter")


def ruffle(a, j, z):
    return 1.0 + 0.022 * math.cos(20 * a + 0.6 * math.sin(3 * z)) + 0.010 * math.cos(11 * a)


B.lathe("planter_lower_rose_shell", [(0.0, 0.196), (0.235, 0.196), (0.270, 0.202), (0.298, 0.212), (0.322, 0.230), (0.348, 0.262), (0.367, 0.310),
                                    (0.379, 0.375), (0.381, 0.435), (0.371, 0.474), (0.346, 0.495), (0.300, 0.500), (0.0, 0.500)], 36, rose_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.022 * math.cos(20 * a + 0.7 * z) * (0.7 if z < 0.25 else 1.0))
B.lathe("planter_cream_filling", [(0.0, 0.488), (0.340, 0.488), (0.361, 0.500), (0.374, 0.520), (0.375, 0.560), (0.363, 0.582), (0.342, 0.594), (0.0, 0.596)], 36, cream_icing, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.040 * math.cos(24 * a + 2.0 * z))
B.lathe("planter_upper_mint_bowl", [(0.0, 0.590), (0.340, 0.590), (0.366, 0.600), (0.386, 0.630), (0.400, 0.682), (0.406, 0.735), (0.399, 0.785),
                                    (0.384, 0.828), (0.374, 0.850), (0.361, 0.872), (0.345, 0.882), (0.333, 0.866), (0.329, 0.830), (0.322, 0.765), (0.300, 0.706), (0.238, 0.662), (0.0, 0.650)], 36, mint_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.024 * math.cos(20 * a) * (1.0 if z > 0.62 else 0.45))
# gilded lip, narrow gold band at waist and a little piped vanilla collar
C.ring_torus("planter_gold_rim", (0, 0, 0.874), 0.352, 0.022, M.gold, segments=36, sides=7)
C.ring_torus("planter_gold_waist", (0, 0, 0.503), 0.365, 0.015, M.gold_hi, segments=36, sides=6)
C.ring_torus("planter_cream_collar", (0, 0, 0.624), 0.386, 0.022, cream_icing, segments=32, sides=6)
# alternating icing kisses around the rim
for k in range(16):
    a = TAU * k / 16 + TAU / 32
    C.dollop(f"planter_rim_kiss_{k}", (math.cos(a) * 0.365, math.sin(a) * 0.365, 0.864), 0.120, (cream_icing, rose_enamel, cream_icing, mint_enamel)[k % 4], seg=8, twist=0.9 if k % 2 else -0.9)
# porcelain sugar pearls set on the mint bowl shoulder
for k in range(12):
    a = TAU * k / 12 + TAU / 24
    C.bead(f"planter_shoulder_pearl_{k}", (math.cos(a) * 0.407, math.sin(a) * 0.407, 0.738), 0.029, M.porcelain if k % 3 else M.gold, (1, 1, 0.9), segments=8, rings=4)
# gilded lollipop badge on the front of the mint bowl
C.swirl_disc("planter_front_lollipop", (0.0, 0.408, 0.735), 0.080, 0.034, (0, 1, 0), M.swirl, M.gold_hi, rim_r=0.020, seg=24, rim_segments=20, rim_sides=6, bevel=0.008)
# cocoa soil and a few crumbs
B.lathe("planter_soil", [(0.0, 0.0), (0.300, 0.0), (0.322, 0.014), (0.318, 0.034), (0.280, 0.048), (0.0, 0.056)], 28, M.cookie_dark, center=(0, 0, 0.812), smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.012 * math.cos(9 * a + 14 * z))
rr = random.Random(55)
for k in range(16):
    a, rad = rr.uniform(0, TAU), rr.uniform(0.14, 0.285)
    C.bead(f"soil_crumb_{k}", (math.cos(a) * rad, math.sin(a) * rad, 0.864 + rr.uniform(-0.004, 0.006)), rr.uniform(0.012, 0.022), M.cookie_dark, (1, 1, 0.7), segments=6, rings=4)

# ---------------------------------------------------------------------------
# 3. Candy-cane topiary stem, mint clipped crown, rosy side buds
# ---------------------------------------------------------------------------
B.set_collection("03_Topiary")
stem_ctrl = [(0.0, 0.0, 0.855), (0.018, -0.012, 0.97), (0.035, 0.010, 1.085), (0.012, 0.022, 1.20), (-0.010, 0.005, 1.30), (0.0, 0.0, 1.36)]
stem_pts = C.catmull(stem_ctrl, 4)
B.tube("topiary_candy_cane_trunk", stem_pts, [0.046 - 0.010 * i / (len(stem_pts) - 1) for i in range(len(stem_pts))], 9, M.cane, smooth=True, uv_tile=0.42)
C.bead("topiary_trunk_gold_collar", (0.0, 0.0, 0.888), 0.062, M.gold, (1, 1, 0.55), segments=14, rings=7)
C.ring_torus("topiary_trunk_mid_ribbon", (0.021, -0.002, 1.025), 0.045, 0.014, M.gold, segments=16, sides=5)
# frosted twisted-sugar vine climbing the stem
vine_ctrl = [(0.04, 0.02, 0.90), (0.06, -0.025, 0.96), (0.02, -0.045, 1.03), (0.055, -0.005, 1.10), (0.04, 0.04, 1.16), (0.015, 0.045, 1.215)]
B.tube("topiary_sugar_vine", C.catmull(vine_ctrl, 4), 0.018, 5, cream_icing, smooth=True)


def side_branch(name, ctrl, r0, r1):
    pts = C.catmull(ctrl, 4)
    B.tube(name, pts, [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))], 7, M.cane, smooth=True, uv_tile=0.42)


side_branch("topiary_branch_left", [(-0.02, 0.0, 1.065), (-0.09, 0.018, 1.11), (-0.17, 0.03, 1.16), (-0.22, 0.025, 1.205)], 0.032, 0.022)
side_branch("topiary_branch_right", [(0.022, 0.0, 1.015), (0.09, 0.018, 1.07), (0.17, 0.024, 1.115), (0.215, 0.02, 1.16)], 0.030, 0.020)
# clipped frosting topiary composed of smoothly shaded overlapping sugar clouds
B.sphere_uv("topiary_crown_main", (0.0, 0.0, 1.430), (0.305, 0.300, 0.285), M.mint, segments=26, rings=15, smooth=True)
B.sphere_uv("topiary_crown_lower", (-0.055, 0.035, 1.285), (0.222, 0.216, 0.175), M.mint, segments=16, rings=9, smooth=True)
B.sphere_uv("topiary_crown_cap", (0.028, -0.012, 1.605), (0.185, 0.180, 0.145), M.mint, segments=16, rings=9, smooth=True)
B.sphere_uv("topiary_bud_left_rose", (-0.268, 0.035, 1.255), (0.168, 0.162, 0.156), M.rose, segments=16, rings=9, smooth=True)
B.sphere_uv("topiary_bud_right_lilac", (0.245, 0.030, 1.210), (0.148, 0.145, 0.135), lilac_enamel, segments=16, rings=9, smooth=True)


def piped_rosette(name, center, normal, radius, tube_r, mat, turns=2.1, n=16):
    """A piped buttercream rose: tapering spiral rope laid on a domed tangent plane."""
    C0 = Vector(center)
    N = Vector(normal).normalized()
    ref = Vector((0, 0, 1)) if abs(N.z) < 0.9 else Vector((1, 0, 0))
    U = ref.cross(N).normalized()
    V = N.cross(U).normalized()
    pts, rad = [], []
    for i in range(n):
        t = i / (n - 1)
        ang = t * TAU * turns
        r = radius * (1.0 - 0.90 * t) + 0.004
        lift = radius * 0.20 * (t ** 0.8) + tube_r * 0.15
        pts.append(tuple(C0 + U * (math.cos(ang) * r) + V * (math.sin(ang) * r) + N * lift))
        rad.append(tube_r * (1.0 - 0.46 * t))
    B.tube(name, pts, rad, 5, mat, smooth=True, uv_tile=0.7)


def surface_frame(cx, cy, cz, rx, ry, rz, az_deg, el_deg, lift=0.0):
    az, el = math.radians(az_deg), math.radians(el_deg)
    p = Vector((cx + rx * math.cos(el) * math.cos(az), cy + ry * math.cos(el) * math.sin(az), cz + rz * math.sin(el)))
    nrm = Vector((math.cos(el) * math.cos(az) / rx, math.cos(el) * math.sin(az) / ry, math.sin(el) / rz)).normalized()
    return tuple(p + nrm * lift), tuple(nrm)


# vanilla buttercream rosettes piped across the mint crown and rosy side buds
MAIN_C = (0.0, 0.0, 1.430)
MAIN_R = (0.305, 0.300, 0.285)
for k, (az, el, rad) in enumerate(((90, 31, 0.076), (46, 20, 0.066), (134, 22, 0.066), (72, 66, 0.060), (120, 62, 0.058), (8, 6, 0.055), (172, 4, 0.055))):
    pos, nr = surface_frame(*MAIN_C, *MAIN_R, az, el, lift=-0.004)
    piped_rosette(f"topiary_cream_rosette_{k}", pos, nr, rad, 0.016, cream_icing)
piped_rosette("topiary_cream_rosette_crown", (0.0, 0.0, 1.716), (0.0, 0.0, 1.0), 0.072, 0.016, cream_icing)
pos, nr = surface_frame(-0.268, 0.035, 1.255, 0.168, 0.162, 0.156, 98, 24, lift=-0.003)
piped_rosette("topiary_rosebud_rosette_a", pos, nr, 0.062, 0.015, cream_icing)
pos, nr = surface_frame(0.245, 0.030, 1.210, 0.148, 0.145, 0.135, 72, 26, lift=-0.003)
piped_rosette("topiary_lilacbud_rosette", pos, nr, 0.055, 0.014, cream_icing)


# gumdrops, dragées and sugar pearls dotted over the topiary surface
def ellipsoid_pt(cx, cy, cz, rx, ry, rz, az, el):
    return (cx + rx * math.cos(el) * math.cos(az), cy + ry * math.cos(el) * math.sin(az), cz + rz * math.sin(el))


gum = [(M.rose, M.porcelain, M.gold), (M.mint_gloss, M.gold_hi, M.cherry_hi)]
for k, (az_deg, el_deg, rad, mi) in enumerate(((20, 25, 0.040, 0), (62, 8, 0.036, 1), (112, 30, 0.042, 0), (150, 4, 0.035, 1), (198, 26, 0.040, 0),
                                                (240, 10, 0.038, 1), (292, 28, 0.041, 0), (336, 8, 0.036, 1), (86, -24, 0.035, 0), (260, -26, 0.038, 1), (0, 64, 0.036, 0), (180, 60, 0.036, 1))):
    p = ellipsoid_pt(0.0, 0.0, 1.430, 0.311, 0.306, 0.291, math.radians(az_deg), math.radians(el_deg))
    C.bead(f"topiary_gumdrop_{k}", p, rad, gum[mi][k % 3], (1, 1, 1.12), segments=10, rings=6)
for k in range(22):
    az = TAU * k / 22 * 3.3 + 0.4
    el = math.radians(-38 + (k * 13) % 82)
    p = ellipsoid_pt(0.004, -0.004, 1.432, 0.314, 0.309, 0.295, az, el)
    C.bead(f"topiary_sugar_pearl_{k}", p, 0.021 + 0.006 * (k % 3), (M.porcelain, M.gold_hi, M.cherry_hi)[k % 3], (1, 1, 1), segments=7, rings=4)
# ornate lollipop flowers pressed into the foliage (front-facing and reverse)
C.swirl_disc("topiary_lollipop_bloom", (0.055, 0.287, 1.505), 0.100, 0.060, (0, 1, 0), M.swirl, M.gold_hi, rim_r=0.022, seg=26, rim_segments=24, rim_sides=6, bevel=0.010)
C.swirl_disc("topiary_lollipop_reverse", (-0.050, -0.285, 1.500), 0.086, 0.058, (0, -1, 0), M.swirl, M.gold_hi, rim_r=0.020, seg=22, rim_segments=20, rim_sides=6, bevel=0.010)
C.swirl_disc("topiary_lollipop_bud", (-0.165, 0.246, 1.372), 0.058, 0.042, (0, 1, 0), M.swirl, M.gold, rim_r=0.016, seg=18, rim_segments=16, rim_sides=5, bevel=0.008)
# glossy cherry and mint leaf crowning the topiary
C.bead("topiary_crown_cherry", (0.0, 0.0, 1.802), 0.066, M.cherry, (1, 1, 0.95), segments=16, rings=10)
B.tube("topiary_cherry_stem", [(0.0, 0.0, 1.855), (0.015, -0.010, 1.900), (0.052, -0.020, 1.938), (0.095, -0.028, 1.958)], [0.018, 0.015, 0.012, 0.008], 7, M.leaf, smooth=True)
C.bead("topiary_cherry_leaf", (0.085, -0.025, 1.938), 0.055, M.leaf, (1.35, 0.45, 0.22), segments=10, rings=6)

# ---------------------------------------------------------------------------
# 4. Macaron buds nestled on the cocoa soil around the trunk
# ---------------------------------------------------------------------------
B.set_collection("04_Soil_Buds")
for k, (ang, rad, mat, r) in enumerate(((0.55, 0.225, M.rose, 0.064), (2.35, 0.205, lilac_enamel, 0.060), (3.95, 0.232, M.mint, 0.066), (5.35, 0.215, M.rose, 0.058))):
    x, y = math.cos(ang) * rad, math.sin(ang) * rad
    zc = 0.870 + r * 0.31 + 0.036 * (r / 0.1) * 0.52
    C.macaron(f"planter_soil_macaron_{k}", (x, y, 0.885), r=r, top=mat, fill=cream_icing, seg=14, h=0.060)

# ---------------------------------------------------------------------------
# 5. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (2.45, 3.35, 1.62), "target": (0.0, 0.0, 1.00), "lens": 44, "samples": 40},
    {"name": "planter_closeup", "pos": (0.95, 2.05, 1.02), "target": (0.0, 0.05, 0.63), "lens": 48, "samples": 38},
    {"name": "rear34", "pos": (-2.45, -3.10, 1.65), "target": (0.0, 0.0, 1.00), "lens": 44, "samples": 32},
]
C.finish(NAME, VIEWS, ground_color=(0.22, 0.28, 0.19), sun_color=(1.0, 0.82, 0.64), sun_energy=3.1, sky=(0.43, 0.45, 0.60), exposure=0.10, ground_z=-0.012)
