"""ATLAS Phase 2 - Phase2_CandyLamp: ornate 5 m twisted candy-cane street lamp."""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyLamp"
B.reset(NAME, seed=5101)
M = C.make_materials()
mint_enamel = B.flat("candy_mint_enamel", (0.52, 0.84, 0.72), rough=0.30, coat=0.30)
rose_enamel = B.flat("candy_rose_enamel", (0.92, 0.46, 0.58), rough=0.32, coat=0.30)
cream_icing = B.flat("candy_vanilla_icing", (0.97, 0.91, 0.82), rough=0.33, coat=0.25)
choco_flat = B.flat("candy_moulded_chocolate", (0.24, 0.095, 0.045), rough=0.46)

# ---------------------------------------------------------------------------
# 1. Turned, fluted cast-icing pedestal
# ---------------------------------------------------------------------------
B.set_collection("01_Pedestal")
B.lathe("pedestal_chocolate_foot", [(0.0, 0.0), (0.39, 0.0), (0.425, 0.032), (0.43, 0.072), (0.405, 0.10), (0.345, 0.125), (0.315, 0.160), (0.30, 0.175), (0.0, 0.175)], 32, choco_flat, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.030 * math.cos(20 * a) * (0.5 if z < 0.04 else 1.0))
# rosette studs around the plinth foot
for k in range(16):
    a = TAU * k / 16
    C.bead(f"foot_gold_stud_{k}", (math.cos(a) * 0.408, math.sin(a) * 0.408, 0.086), 0.032, M.gold, (1, 1, 0.7), segments=6, rings=4)
B.lathe("pedestal_mint_bulb", [(0.0, 0.165), (0.30, 0.165), (0.345, 0.178), (0.382, 0.215), (0.398, 0.258), (0.385, 0.302), (0.34, 0.346), (0.268, 0.382), (0.196, 0.408), (0.158, 0.436), (0.146, 0.47), (0.135, 0.495), (0.0, 0.495)], 32, mint_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.038 * math.cos(16 * a + 0.22 * j) * min(1.0, max(0.0, (z - 0.17) / 0.08)))
C.ring_torus("pedestal_gold_ring_low", (0, 0, 0.193), 0.345, 0.024, M.gold, segments=28, sides=6)
C.ring_torus("pedestal_gold_ring_high", (0, 0, 0.386), 0.235, 0.020, M.gold, segments=24, sides=6)
for k in range(16):
    a = TAU * k / 16 + TAU / 32
    C.bead(f"pedestal_scallop_pearl_{k}", (math.cos(a) * 0.365, math.sin(a) * 0.365, 0.315), 0.034, cream_icing, (1, 1, 0.95), segments=7, rings=4)
B.lathe("pedestal_rose_capital", [(0.0, 0.455), (0.14, 0.455), (0.182, 0.475), (0.202, 0.505), (0.19, 0.538), (0.158, 0.568), (0.138, 0.598), (0.132, 0.642), (0.124, 0.69), (0.112, 0.732), (0.098, 0.755), (0.0, 0.765)], 24, rose_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(18 * a + 2.5 * z) * max(0.0, 1.0 - abs(z - 0.52) / 0.15))
C.ring_torus("pedestal_collar_gold", (0, 0, 0.558), 0.168, 0.022, M.gold, segments=22, sides=6)
C.ring_torus("pedestal_neck_gold", (0, 0, 0.742), 0.112, 0.022, M.gold, segments=18, sides=6)

# ---------------------------------------------------------------------------
# 2. Fluted pulled-sugar shaft wrapped by two raised candy-cane ribbons
# ---------------------------------------------------------------------------
B.set_collection("02_Candy_Cane_Shaft")
Z0, Z1 = 0.735, 3.72


def shaft_r(z):
    t = max(0.0, min(1.0, (z - Z0) / (Z1 - Z0)))
    return 0.108 - 0.036 * t + 0.010 * math.sin(PI * t)


profile = [(shaft_r(Z0 + (Z1 - Z0) * j / 13), Z0 + (Z1 - Z0) * j / 13) for j in range(14)]
profile = [(0.0, Z0 - 0.02)] + profile + [(0.0, Z1 + 0.02)]
B.lathe("shaft_fluted_sugar_core", profile, 24, M.white, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.052 * math.cos(16 * a))
for ri, phase in enumerate((0.0, PI)):
    pts, rad = [], []
    n = 66
    for k in range(n):
        t = k / (n - 1)
        z = 0.82 + t * (3.585 - 0.82)
        a = phase + TAU * 6.0 * t
        rr = shaft_r(z) * 1.045
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
        rad.append(0.033)
    B.tube(f"shaft_candy_ribbon_{ri}", pts, rad, 7, M.red, smooth=True)
# gold flange collars on the shaft
for ci, z in enumerate((0.96, 1.66, 2.36, 3.08, 3.54)):
    r = shaft_r(z)
    B.lathe(f"shaft_gold_collar_{ci}", [(r * 0.90, -0.055), (r * 1.16, -0.048), (r * 1.38, -0.026), (r * 1.44, 0.0), (r * 1.38, 0.026), (r * 1.16, 0.048), (r * 0.90, 0.055)], 20, M.gold, center=(0, 0, z), smooth=True)
# raised mint sugar pearl just below each collar
for ci, z in enumerate((1.03, 1.73, 2.43, 3.15)):
    r = shaft_r(z) + 0.012
    B.ring_torus(f"shaft_pearl_ring_{ci}", (0, 0, z), r, 0.016, M.gold_hi, segments=18, sides=5)

# ---------------------------------------------------------------------------
# 3. Ornate capital and four curled scroll brackets
# ---------------------------------------------------------------------------
B.set_collection("03_Capital_Scrolls")
B.lathe("lantern_capital", [(0.0, 3.56), (0.074, 3.56), (0.092, 3.585), (0.098, 3.62), (0.118, 3.645), (0.155, 3.668), (0.188, 3.70), (0.205, 3.735), (0.198, 3.762), (0.168, 3.772), (0.150, 3.792), (0.155, 3.822), (0.185, 3.842), (0.178, 3.864), (0.142, 3.882), (0.0, 3.895)], 28, M.gold, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.035 * math.cos(12 * a) * (1.0 if 3.66 < z < 3.78 else 0.0))
for k in range(12):
    a = TAU * k / 12
    C.bead(f"capital_mint_bead_{k}", (math.cos(a) * 0.188, math.sin(a) * 0.188, 3.753), 0.030, M.mint_gloss if k % 2 else cream_icing, (1, 1, 0.9), segments=6, rings=4)
for k in range(4):
    a = TAU * k / 4
    ctrl_r = [(0.083, 3.105), (0.155, 3.165), (0.255, 3.255), (0.365, 3.355), (0.455, 3.455), (0.492, 3.56), (0.478, 3.665), (0.418, 3.735), (0.338, 3.755), (0.278, 3.72), (0.268, 3.655), (0.312, 3.612), (0.375, 3.625), (0.405, 3.676)]
    pts = C.catmull([(math.cos(a) * rr, math.sin(a) * rr, zz) for rr, zz in ctrl_r], 3)
    B.tube(f"capital_scroll_bracket_{k}", pts, [0.036 - 0.016 * i / (len(pts) - 1) for i in range(len(pts))], 7, M.gold, smooth=True)
    C.bead(f"capital_scroll_eye_{k}", (math.cos(a) * 0.338, math.sin(a) * 0.338, 3.70), 0.036, M.gold_hi, segments=8, rings=5)
    # little hanging lollipop medallion nested in each bracket
    ca, sa = math.cos(a + PI / 4), math.sin(a + PI / 4)
    C.swirl_disc(f"bracket_lollipop_{k}", (ca * 0.405, sa * 0.405, 3.455), 0.088, 0.036, (ca, sa, 0), M.swirl, M.gold, rim_r=0.022, seg=16, rim_segments=16, rim_sides=5, bevel=0.008)
    # short brass hanger from bracket to medallion
    B.tube(f"bracket_lollipop_hanger_{k}", [(ca * 0.39, sa * 0.39, 3.505), (ca * 0.405, sa * 0.405, 3.48)], 0.012, 6, M.brass, smooth=True)

# ---------------------------------------------------------------------------
# 4. Hexagonal glass lantern, bulb, pagoda icing roof and cherry finial
# ---------------------------------------------------------------------------
B.set_collection("04_Lantern_Housing")
B.lathe("lantern_bottom_cup", [(0.0, 3.882), (0.112, 3.882), (0.148, 3.894), (0.156, 3.916), (0.142, 3.940), (0.132, 3.958), (0.138, 3.974), (0.0, 3.98)], 24, M.gold, smooth=True)
glass_prof = [(0.126, 3.95), (0.168, 4.02), (0.192, 4.12), (0.193, 4.24), (0.172, 4.355), (0.160, 4.40)]
B.lathe("lantern_glass_hexagon", glass_prof, 6, M.lantern_glass, smooth=False, start_angle=PI / 6)
# six gilded frame ribs following the hexagon corners
for k in range(6):
    a = PI / 6 + TAU * k / 6
    pts = [(math.cos(a) * (r + 0.005), math.sin(a) * (r + 0.005), z) for r, z in glass_prof]
    B.tube(f"lantern_frame_rib_{k}", pts, 0.0155, 7, M.gold, smooth=True)
for ri, (r, z) in enumerate(((0.127, 3.953), (0.168, 4.022), (0.192, 4.122), (0.194, 4.242), (0.174, 4.35), (0.162, 4.397))):
    ring = [(math.cos(PI / 6 + TAU * k / 6) * r, math.sin(PI / 6 + TAU * k / 6) * r, z) for k in range(6)]
    B.tube(f"lantern_frame_ring_{ri}", ring, 0.014 if ri not in (2, 3) else 0.017, 7, M.gold, closed=True, smooth=True)
# little curled fillets at the waist of each pane
for k in range(6):
    a = PI / 6 + TAU * k / 6
    C.bead(f"lantern_waist_bead_{k}", (math.cos(a) * 0.205, math.sin(a) * 0.205, 4.182), 0.026, M.gold_hi, segments=6, rings=4)
# candle stem, modest emissive bulb inside the glass
B.lathe("lantern_candle_stem", [(0.0, 3.95), (0.048, 3.95), (0.042, 3.985), (0.028, 4.01), (0.030, 4.04), (0.052, 4.055), (0.0, 4.06)], 12, M.brass, smooth=True)
C.bead("lantern_bulb", (0, 0, 4.14), 0.061, M.bulb, (1.0, 1.0, 1.42), segments=18, rings=11)
C.bead("lantern_bulb_inner", (0, 0, 4.185), 0.032, M.bulb, (1.0, 1.0, 1.55), segments=12, rings=8)
# fluted mint pagoda roof
B.lathe("lantern_pagoda_roof", [(0.0, 4.392), (0.176, 4.392), (0.226, 4.405), (0.252, 4.428), (0.238, 4.452), (0.196, 4.486), (0.154, 4.542), (0.110, 4.612), (0.070, 4.688), (0.042, 4.748), (0.028, 4.772), (0.0, 4.78)], 24, mint_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.050 * math.cos(8 * a) * max(0.0, min(1.0, (4.66 - z) / 0.22)))
C.ring_torus("lantern_roof_gold_eave", (0, 0, 4.397), 0.192, 0.024, M.gold, segments=22, sides=6)
for k in range(8):
    a = TAU * k / 8
    pts = [(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.238, 4.432), (0.196, 4.486), (0.154, 4.542), (0.110, 4.612), (0.070, 4.688), (0.042, 4.748))]
    B.tube(f"lantern_roof_gold_rib_{k}", pts, 0.014, 6, M.gold, smooth=True)
for k in range(8):
    a = TAU * k / 8 + TAU / 16
    C.bead(f"lantern_roof_drop_{k}", (math.cos(a) * 0.248, math.sin(a) * 0.248, 4.406), 0.029, rose_enamel if k % 2 else cream_icing, (1, 1, 1.15), segments=6, rings=4)
# gilded finial with a glossy sugar-plum
B.lathe("lantern_finial_stem", [(0.0, 4.752), (0.052, 4.752), (0.066, 4.775), (0.040, 4.802), (0.030, 4.832), (0.048, 4.858), (0.036, 4.886), (0.020, 4.904), (0.0, 4.912)], 16, M.gold, smooth=True)
C.bead("lantern_finial_cherry", (0, 0, 4.975), 0.072, M.cherry, segments=18, rings=11)
C.lathe("lantern_finial_needle", [(0.0, 5.03), (0.026, 5.03), (0.016, 5.06), (0.006, 5.10), (0.0, 5.12)], 10, M.gold_hi, smooth=True)

# ---------------------------------------------------------------------------
# 5. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (4.9, 5.9, 2.6), "target": (0.0, 0.0, 2.48), "lens": 36, "samples": 38},
    {"name": "lantern_detail", "pos": (1.55, 2.35, 4.42), "target": (0.0, 0.0, 4.38), "lens": 46, "samples": 40},
    {"name": "base_detail", "pos": (1.25, 1.65, 0.85), "target": (0.0, 0.0, 0.52), "lens": 48, "samples": 32},
]
C.finish(NAME, VIEWS, ground_color=(0.20, 0.26, 0.20), sun_color=(1.0, 0.82, 0.64), sun_energy=3.0, sky=(0.42, 0.44, 0.60), exposure=0.10, ground_z=-0.012)

