"""ATLAS Phase 2 - Phase2_CandyBench: pastel wrought-icing garden bench."""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyBench"
B.reset(NAME, seed=5303)
M = C.make_materials()
taper = C.taper
icing_ivory = B.flat("candy_wrought_icing_ivory", (0.96, 0.90, 0.80), rough=0.30, coat=0.35)
icing_mint = B.flat("candy_wrought_icing_mint", (0.55, 0.84, 0.73), rough=0.28, coat=0.35)
icing_rose = B.flat("candy_wrought_icing_rose", (0.93, 0.55, 0.62), rough=0.30, coat=0.30)

SEAT_Z = 0.462          # centre of the seat slats
TILT = 0.11             # backrest rake
BACK_Y = -0.290         # backrest foot along Y

# ---------------------------------------------------------------------------
# 1. Wrought-icing seat frame and individually modelled cloth slats
# ---------------------------------------------------------------------------
B.set_collection("01_Seat_Frame")
B.box("seat_front_rail", (0.0, 0.262, 0.398), (1.56, 0.070, 0.070), icing_mint, bevel=0.030, segments=2)
B.box("seat_rear_rail", (0.0, -0.262, 0.416), (1.56, 0.070, 0.070), icing_mint, bevel=0.030, segments=2)
for sx in (-1, 1):
    B.beam(f"seat_side_rail_{sx}", (sx * 0.742, -0.275, 0.402), (sx * 0.742, 0.275, 0.388), 0.060, 0.070, icing_mint, bevel=0.025, segments=2)
    # scalloped icing apron under the front rail
    for k in range(3):
        C.bead(f"apron_pearl_{sx}_{k}", (sx * 0.742, 0.292 - k * 0.135, 0.365), 0.045, M.porcelain if k % 2 else icing_rose, (1.0, 1.0, 1.05), segments=10, rings=6)
# six individual softly rounded striped-cloth slats
for i in range(6):
    yy = -0.250 + i * 0.100
    B.box(f"seat_slat_{i}", (0.0, yy, SEAT_Z), (1.585, 0.084, 0.050), M.cloth, bevel=0.022, segments=2, smooth=True)
# front-and-back gilded piping cords running across the slat ends
for sx in (-1, 1):
    for row, yy in enumerate((-0.250, 0.250)):
        C.bead(f"seat_end_rosette_{sx}_{row}", (sx * 0.795, yy, SEAT_Z + 0.004), 0.042, M.gold, (0.7, 1.0, 1.0), segments=10, rings=6)

# ---------------------------------------------------------------------------
# 2. Individually modelled raked backrest slats with arched crest
# ---------------------------------------------------------------------------
B.set_collection("02_Backrest_Slats")
BACK_X = [-0.72 + i * 0.18 for i in range(9)]
for i, xx in enumerate(BACK_X):
    u = abs(xx) / 0.72
    h = 0.50 + 0.105 * math.cos(u * PI / 2) ** 1.3
    zc = 0.505 + h * 0.5 * math.cos(TILT)
    yc = BACK_Y - 0.020 - math.sin(TILT) * h * 0.5
    mat = icing_ivory if i % 2 == 0 else icing_rose
    B.box(f"back_slat_{i}", (xx, yc, zc), (0.112, 0.048, h), mat, rot=(TILT, 0, 0), bevel=0.023, segments=2, smooth=True)
    # gold pinstripe bead capping each slat crown
    top_y = BACK_Y - math.sin(TILT) * h - 0.018 - 0.006
    top_z = 0.505 + h * math.cos(TILT) + 0.006
    C.bead(f"back_slat_cap_{i}", (xx, top_y, top_z), 0.035, M.gold, (1.0, 0.8, 0.8), segments=10, rings=6)
# lower back rail holding the slats
B.box("back_lower_rail", (0.0, BACK_Y + 0.005, 0.548), (1.56, 0.068, 0.062), icing_mint, rot=(TILT, 0, 0), bevel=0.028, segments=2)
# rolled mint-cream crest rail arching over the slat tops
crest = []
for k in range(25):
    xx = -0.805 + 1.61 * k / 24
    u = min(1.0, abs(xx) / 0.72)
    h = 0.50 + 0.105 * math.cos(u * PI / 2) ** 1.3
    crest.append((xx, BACK_Y - 0.020 - math.sin(TILT) * (h + 0.012) - 0.022, 0.505 + (h + 0.010) * math.cos(TILT)))
B.tube("back_crest_rail", crest, 0.046, 9, icing_mint, smooth=True)
for sx in (-1, 1):
    C.bead(f"back_crest_finial_{sx}", (sx * 0.815, crest[0][1] - 0.004, crest[0][2] + 0.006), 0.060, M.gold, segments=14, rings=8)
    C.bead(f"back_crest_bud_{sx}", (sx * 0.815, crest[0][1] - 0.004, crest[0][2] + 0.095), 0.040, M.cherry, segments=12, rings=7)

# ---------------------------------------------------------------------------
# 3. Macaron feet, curled legs, armrests and scroll supports
# ---------------------------------------------------------------------------
B.set_collection("03_Macarons_Scrollwork")
FEET = [(-0.705, 0.288, M.pink, M.porcelain), (0.705, 0.288, M.pink, M.porcelain), (-0.705, -0.288, M.mint_gloss, M.porcelain), (0.705, -0.288, M.mint_gloss, M.porcelain)]
for k, (fx, fy, topmat, fill) in enumerate(FEET):
    C.macaron(f"macaron_foot_{k}", (fx, fy, 0.084), r=0.110, top=topmat, fill=fill, seg=20, h=0.092)
# front legs: scrolled down from the seat rail to the macaron crown
for sx in (-1, 1):
    ctrl = [(sx * 0.708, 0.262, 0.425), (sx * 0.735, 0.300, 0.405), (sx * 0.748, 0.314, 0.350), (sx * 0.735, 0.300, 0.285), (sx * 0.705, 0.286, 0.232), (sx * 0.700, 0.288, 0.185), (sx * 0.705, 0.288, 0.153)]
    pts = C.catmull(ctrl, 5)
    B.tube(f"front_leg_{sx}", pts, [0.040 - 0.008 * i / (len(pts) - 1) for i in range(len(pts))], 9, icing_mint, smooth=True)
    # decorative outward volute at the knee of the front leg
    vol = [(sx * 0.735, 0.304, 0.36), (sx * 0.79, 0.322, 0.365), (sx * 0.835, 0.322, 0.33), (sx * 0.845, 0.31, 0.29), (sx * 0.815, 0.30, 0.27), (sx * 0.785, 0.302, 0.288), (sx * 0.787, 0.306, 0.312), (sx * 0.805, 0.306, 0.312)]
    pv = C.catmull(vol, 4)
    B.tube(f"front_leg_volute_{sx}", pv, [0.026 - 0.009 * i / (len(pv) - 1) for i in range(len(pv))], 8, icing_ivory, smooth=True)
    C.bead(f"front_leg_volute_eye_{sx}", (sx * 0.790, 0.307, 0.303), 0.026, M.gold, segments=10, rings=6)
    # rear leg sweeping backwards to the rear macaron
    ctrl = [(sx * 0.735, -0.265, 0.425), (sx * 0.752, -0.302, 0.395), (sx * 0.755, -0.314, 0.335), (sx * 0.740, -0.300, 0.272), (sx * 0.710, -0.290, 0.216), (sx * 0.705, -0.288, 0.180), (sx * 0.705, -0.288, 0.153)]
    pts = C.catmull(ctrl, 5)
    B.tube(f"rear_leg_{sx}", pts, [0.040 - 0.008 * i / (len(pts) - 1) for i in range(len(pts))], 9, icing_mint, smooth=True)
    # rear stile rising from the seat to meet the armrest
    stile = [(sx * 0.735, -0.262, 0.428), (sx * 0.750, -0.282, 0.52), (sx * 0.760, -0.305, 0.64), (sx * 0.766, -0.300, 0.735), (sx * 0.766, -0.284, 0.812)]
    B.tube(f"back_stile_{sx}", C.catmull(stile, 5), 0.040, 9, icing_mint, smooth=True)
    # curled armrest sweeping forward and finishing in a scroll
    arm_ctrl = [(sx * 0.766, -0.286, 0.814), (sx * 0.800, -0.235, 0.806), (sx * 0.816, -0.130, 0.778), (sx * 0.822, 0.0, 0.764), (sx * 0.820, 0.130, 0.766), (sx * 0.806, 0.232, 0.748), (sx * 0.762, 0.294, 0.704), (sx * 0.694, 0.306, 0.656), (sx * 0.642, 0.278, 0.630), (sx * 0.632, 0.228, 0.634), (sx * 0.664, 0.196, 0.654), (sx * 0.710, 0.204, 0.668), (sx * 0.723, 0.238, 0.671), (sx * 0.702, 0.262, 0.661)]
    arm_pts = C.catmull(arm_ctrl, 5)
    B.tube(f"curled_armrest_{sx}", arm_pts, [0.038 - 0.008 * i / (len(arm_pts) - 1) for i in range(len(arm_pts))], 9, icing_mint, smooth=True)
    C.bead(f"armrest_scroll_eye_{sx}", (sx * 0.697, 0.254, 0.663), 0.032, M.gold, segments=10, rings=6)
    C.bead(f"armrest_back_rosette_{sx}", (sx * 0.780, -0.292, 0.816), 0.060, M.porcelain, (0.65, 0.8, 1.0), segments=12, rings=7)
    C.bead(f"armrest_back_rosette_gold_{sx}", (sx * 0.780, -0.306, 0.816), 0.032, M.gold, (0.6, 0.8, 1.0), segments=10, rings=6)
    # mirrored S-scroll under each arm forming the front arm support
    sup_xz = [(0.812, 0.754), (0.846, 0.706), (0.848, 0.640), (0.812, 0.578), (0.748, 0.535), (0.706, 0.493), (0.716, 0.452), (0.752, 0.442), (0.778, 0.466), (0.762, 0.494), (0.738, 0.486)]
    sup = C.catmull([(sx * x, 0.105 + 0.018 * math.sin(PI * k / (len(sup_xz) - 1)), z) for k, (x, z) in enumerate(sup_xz)], 4)
    B.tube(f"arm_scroll_support_{sx}", sup, [0.032 - 0.010 * i / (len(sup) - 1) for i in range(len(sup))], 8, icing_ivory, smooth=True)
    C.bead(f"arm_support_eye_{sx}", (sx * 0.749, 0.118, 0.473), 0.027, M.gold, segments=10, rings=6)
    # little double-scroll where the arm meets the back
    B.tube(f"arm_curl_back_{sx}", C.catmull([(sx * 0.800, -0.255, 0.804), (sx * 0.823, -0.215, 0.746), (sx * 0.820, -0.175, 0.708), (sx * 0.795, -0.165, 0.706), (sx * 0.778, -0.188, 0.727), (sx * 0.790, -0.205, 0.744), (sx * 0.808, -0.195, 0.735)], 4), taper(25, 0.026, 0.016), 8, icing_ivory, smooth=True)

# ---------------------------------------------------------------------------
# 4. Back medallion: gilded oval, rose enamel and centred lollipop swirl
# ---------------------------------------------------------------------------
B.set_collection("04_Back_Medallion")
MED_Z, MED_Y = 1.095, -0.352
oval = [(0.175 * math.cos(TAU * k / 32), 0.205 * math.sin(TAU * k / 32)) for k in range(32)]
B.extrude_poly("medallion_oval_rose", oval, 0.060, icing_rose, origin=(0, MED_Y, MED_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=2)
rim = [(0.186 * math.cos(TAU * k / 36), MED_Y + 0.030, MED_Z + 0.216 * math.sin(TAU * k / 36)) for k in range(36)]
B.tube("medallion_gold_oval_rim", rim, 0.022, 8, M.gold, closed=True, smooth=True)
C.swirl_disc("medallion_lollipop_swirl", (0, MED_Y + 0.040, MED_Z), 0.118, 0.050, (0, 1, 0), M.swirl, M.gold_hi, rim_r=0.022, seg=32)
for k in range(8):
    a = TAU * k / 8 + PI / 8
    C.bead(f"medallion_sugar_pearl_{k}", (math.cos(a) * 0.145, MED_Y + 0.034, MED_Z + math.sin(a) * 0.170), 0.024, M.porcelain if k % 2 else M.gold_hi, segments=8, rings=5)
# small cresting shell above the oval and two dangling sugar drops below
C.dollop("medallion_top_shell", (0, MED_Y + 0.010, MED_Z + 0.212), 0.115, icing_ivory, seg=12, twist=1.0)
for sx in (-1, 1):
    C.bead(f"medallion_drop_{sx}", (sx * 0.115, MED_Y + 0.028, MED_Z - 0.222), 0.035, M.cherry, (1, 1, 1.2), segments=10, rings=6)

# ---------------------------------------------------------------------------
# 5. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (2.25, 3.25, 1.55), "target": (0.0, 0.0, 0.56), "lens": 46, "samples": 40},
    {"name": "front_detail", "pos": (0.9, 2.35, 0.95), "target": (0.0, -0.08, 0.64), "lens": 48, "samples": 38},
    {"name": "rear34", "pos": (-2.3, -2.8, 1.4), "target": (0.0, 0.0, 0.58), "lens": 46, "samples": 32},
]
C.finish(NAME, VIEWS, ground_color=(0.22, 0.28, 0.20), sun_color=(1.0, 0.82, 0.64), sun_energy=3.1, sky=(0.43, 0.45, 0.60), exposure=0.10, ground_z=-0.012)

