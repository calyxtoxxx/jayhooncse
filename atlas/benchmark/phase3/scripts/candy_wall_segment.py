"""Phase3_CandyWallSegment - authored confectionery defensive wall module.

Replacement module for the 72-segment ring wall at radius 92 m (8 m tangent
spacing at the base).  The module is 9.4 m long along local X so neighbours
overlap / meet edge-to-edge; +Y is the outside front, Z up, origin on the
Candy floor at the module centre.

Run:  blender.exe -b -P atlas/benchmark/phase3/scripts/candy_wall_segment.py
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import candy_wall_common as C

B = C.B
PI, TAU = math.pi, math.tau
NAME = "Phase3_CandyWallSegment"
ROOT = B.reset(NAME, seed=7310)
M = C.make_materials()
RR = random.Random(7311)
HX = 4.70            # half module length (9.4 m)
CORE_HY = 1.35       # structural core half thickness (2.7 m); plinth ~3.6 m

# ---------------------------------------------------------------------------
# Vertical rhythm
# ---------------------------------------------------------------------------
PLINTH_TOP = 0.95
LOWER_TOP = 7.43
# 11 ashlar courses of 0.58 m starting at z=1.05
COURSE_H = 0.58
NROWS = 11
ROW_Z0 = 1.05
UPPER_Z0, UPPER_Z1 = 7.50, 11.35
CORNICE_Z = 11.82
PARAPET_Z0 = 12.02
MERLON_Z0 = 13.05
MERLON_H = 2.95
MERLON_W = 1.06
MERLON_X = [-4.17, -2.085, 0.0, 2.085, 4.17]
BAYS = [(-4.00, -1.91), (-1.19, 1.19), (1.91, 4.00)]
BUTT_X = [(-4.35, 0.70, True), (-1.55, 0.72, False), (1.55, 0.72, False), (4.35, 0.70, True)]
ROW_MATS = ["wafer", "wafer", "marble", "wafer", "mint", "wafer", "rose", "wafer", "cream", "wafer", "lilac"]

# arched openings on the outer face: (x, start_row, n_rows, w, h, rise, glass, frame)
FRONT_OPENINGS = [
    (-2.955, 3, 4, 0.48, 1.70, 0.52, M.glass, M.cream),
    (-0.560, 3, 3, 0.34, 1.27, 0.38, M.glass, M.cream),
    (0.560, 3, 3, 0.34, 1.27, 0.38, M.glass, M.cream),
    (2.955, 3, 4, 0.48, 1.70, 0.52, M.glass, M.cream),
]
BACK_OPENINGS = [
    (-2.955, 3, 4, 0.48, 1.62, 0.52, M.glass_dark, M.cream),
    (-0.560, 3, 3, 0.34, 1.27, 0.38, M.glass_dark, M.cream),
    (0.560, 3, 3, 0.34, 1.27, 0.38, M.glass_dark, M.cream),
    (2.955, 3, 4, 0.48, 1.62, 0.52, M.glass_dark, M.cream),
]

# ===========================================================================
# 1. PLINTH & STRUCTURAL CORE
# ===========================================================================
B.set_collection("01_Plinth_Core")
B.box("plinth_foot", (0, 0, 0.19), (2 * HX, 3.84, 0.38), M.cocoa, bevel=0.09, segments=1)
B.box("plinth_dado", (0, 0, 0.61), (2 * HX, 3.62, 0.48), M.marble, bevel=0.07, segments=1)
B.box("plinth_cap", (0, 0, 0.87), (2 * HX, 3.74, 0.17), M.cocoa, bevel=0.055, segments=1)
# scalloped frosting apron at the foot, both sides (candy drip skirt around the plinth)
for sy in (-1, 1):
    yf = sy * 1.86
    pts = [(-HX + 0.06 + (2 * HX - 0.12) * k / 32, yf + sy * 0.035, 0.93 - 0.115 * abs(math.sin(PI * 16 * (k / 32))) ** 0.65) for k in range(33)]
    B.tube(f"plinth_drip_rope_{sy}", pts, 0.085, 6, M.cream, smooth=True)
    for k in range(5):
        xk = -HX + (k + 0.5) * (2 * HX / 5)
        C.bead(f"plinth_drip_drop_{sy}_{k}", (xk, yf + sy * 0.04, 0.86), 0.085, M.rose if k % 2 else M.mint, (1, 1, 1.25), seg=10, rings=6)
# gold plinth studs
for sy in (1, -1):
    for k in range(7):
        xk = -HX + 0.55 + k * (2 * HX - 1.10) / 6
        C.bead(f"plinth_stud_{sy}_{k}", (xk, sy * 1.825, 0.61), 0.070, M.gold, (1, 1, 1), seg=10, rings=6)
# structural core, coursed wafer ashlar
B.box("wall_core_lower", (0, 0, (PLINTH_TOP + LOWER_TOP) * 0.5), (2 * HX, 2 * CORE_HY, LOWER_TOP - PLINTH_TOP), M.ashlar, bevel=0.025)
B.box("wall_core_upper", (0, 0, (UPPER_Z0 + UPPER_Z1) * 0.5), (2 * HX, 2.36, UPPER_Z1 - UPPER_Z0), M.ashlar, bevel=0.025)

# ===========================================================================
# 2. FRONT ASHLAR CLADDING (individually modelled wafer blocks, openings cut)
# ===========================================================================
B.set_collection("02_Wafer_Ashlar")
YCLAD = CORE_HY + 0.13      # block centre depth


def row_blocks(bay, r):
    """Two big ashlar blocks per bay and course, staggered like coursed rubble."""
    x0, x1 = bay
    cx = 0.5 * (x0 + x1)
    bw = x1 - x0
    offs = [-0.25, 0.17, -0.08, 0.27, -0.18, 0.08, 0.22, -0.27, 0.05, -0.12, 0.15]
    sp = cx + offs[r % len(offs)] * bw * 0.55
    gap = 0.022
    return [(x0, sp - gap), (sp + gap, x1)]


def cut_spans(a, b, holes):
    segs = [(a, b)]
    for h0, h1 in holes:
        new = []
        for s0, s1 in segs:
            if h1 <= s0 or h0 >= s1:
                new.append((s0, s1))
            else:
                if h0 - s0 > 0.22:
                    new.append((s0, h0))
                if s1 - h1 > 0.22:
                    new.append((h1, s1))
        segs = new
    return segs


def opening_span(op):
    sx, r0, nr, w, h, rise, glass, frame = op
    return (sx - w * 0.5 - 0.015, sx + w * 0.5 + 0.015)


for bi, bay in enumerate(BAYS):
    for r in range(NROWS):
        zc = ROW_Z0 + (r + 0.5) * COURSE_H
        holes = []
        for op in FRONT_OPENINGS:
            sx, r0, nr, w, h, rise, glass, frame = op
            if r0 <= r < r0 + nr:
                holes.append(opening_span(op))
        blocks = row_blocks(bay, r)
        mat = getattr(M, ROW_MATS[(r + (1 if bi == 1 else 0)) % len(ROW_MATS)])
        for (a, b) in blocks:
            for si, (sa, sb) in enumerate(cut_spans(a, b, holes)):
                bw = sb - sa
                if bw < 0.14:
                    continue
                B.box(f"ashlar_b{bi}_r{r}_{si}", ((sa + sb) * 0.5, YCLAD, zc), (bw - 0.022, 0.26, COURSE_H - 0.046), mat, bevel=0.052, segments=1)

# ---- recessed arched arrow loops / stained-glass slits on the outer face ----
B.set_collection("03_Arched_Loops_Front")
for i, op in enumerate(FRONT_OPENINGS):
    sx, r0, nr, w, h, rise, glass, frame = op
    z0 = ROW_Z0 + r0 * COURSE_H + 0.075
    top = ROW_Z0 + (r0 + nr) * COURSE_H - 0.075
    hh = top - z0 - rise
    C.window_arch(f"front_loop_{i}", (sx, CORE_HY + 0.012, z0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w, hh, rise, glass, frame, M.cocoa, M,
                  n=6, frame_r=0.058, hood_r=0.088, glass_off=0.02, frame_off=0.30, hood_gap=0.15, hood_off=0.275,
                  mullions=True, sill=True, crest=True, jamb=True, sill_mat=M.cream)
    # little gilded quatrefoil / pearl pair on the lintel above the hood
    zc_top = top + 0.24
    for k in (-1, 0, 1):
        C.bead(f"front_loop_gem_{i}_{k}", (sx + k * 0.15, CORE_HY + 0.285, zc_top + (0.05 if k == 0 else 0.0)), 0.062 if k == 0 else 0.048,
               M.gold if k == 0 else M.white, seg=9, rings=5)

# ---- back (city-side) loop surrounds: slightly simpler, dusk glass ----
B.set_collection("04_Arched_Loops_Back")
for i, op in enumerate(BACK_OPENINGS):
    sx, r0, nr, w, h, rise, glass, frame = op
    z0 = ROW_Z0 + r0 * COURSE_H + 0.085
    top = ROW_Z0 + (r0 + nr) * COURSE_H - 0.085
    hh = top - z0 - rise
    C.window_arch(f"back_loop_{i}", (sx, -CORE_HY - 0.012, z0), (1, 0, 0), (0, 0, 1), (0, -1, 0), w, hh, rise, glass, frame, M.cocoa, M,
                  n=5, frame_r=0.060, hood_r=0.092, glass_off=0.02, frame_off=0.15, hood_gap=0.15, hood_off=0.14,
                  mullions=False, sill=True, crest=False, jamb=False, sill_mat=M.cream)
# horizontal confectionery panel bands on the back lower wall (between back loops)
for zz, mname in ((2.30, "rose"), (6.55, "mint")):
    for bi, (a, b) in enumerate(BAYS):
        B.box(f"back_band_{mname}_{bi}", ((a + b) * 0.5, -CORE_HY - 0.085, zz), (b - a - 0.08, 0.17, 0.46), getattr(M, mname), bevel=0.06)

# ===========================================================================
# 3. CHOCOLATE BUTTRESSES / FLUTED PILASTERS (front and back)
# ===========================================================================
B.set_collection("05_Chocolate_Buttresses")


def buttress(side, idx, bx, bw, edge):
    s = side
    yb = s * 1.52
    # stepped foot
    B.box(f"butt_{s}_{idx}_foot", (bx, s * 1.70, 1.40), (bw + 0.26, 0.80, 0.90), M.cocoa, bevel=0.085, segments=1)
    B.box(f"butt_{s}_{idx}_foot_cap", (bx, s * 1.70, 1.91), (bw + 0.36, 0.88, 0.15), M.cream if not edge else M.marble, bevel=0.055, segments=1)
    # main shaft
    B.box(f"butt_{s}_{idx}_shaft", (bx, s * 1.64, 4.80), (bw, 0.58, 5.68), M.cocoa, bevel=0.07, segments=1)
    # recessed centre flute with piped edges (outer face fully articulated; inner face quieter)
    if s > 0:
        B.box(f"butt_{s}_{idx}_flute", (bx, s * 1.945, 4.80), (bw * 0.36, 0.055, 4.82), M.iron, bevel=0.018)
        for k, sx in enumerate((-1, 1)):
            xx = bx + sx * bw * 0.30
            B.tube(f"butt_{s}_{idx}_pipe{k}", [(xx, s * 1.955, 2.22), (xx, s * 1.955, 4.1), (xx, s * 1.955, 5.9), (xx, s * 1.955, 7.42)],
                   0.058, 5, M.cream if idx % 2 == 0 else M.mint, smooth=True)
        C.bead(f"butt_{s}_{idx}_boss", (bx, s * 1.975, 4.80), 0.105, M.gold, (1, 1, 1.4), seg=10, rings=6)
    # flared capital: stacked chocolate/cream/icing rings
    B.box(f"butt_{s}_{idx}_echinus", (bx, s * 1.66, 7.78), (bw + 0.16, 0.68, 0.30), M.cocoa, bevel=0.09, segments=1)
    B.box(f"butt_{s}_{idx}_abacus", (bx, s * 1.67, 8.02), (bw + 0.34, 0.80, 0.20), M.cream, bevel=0.06, segments=1)
    if s > 0:
        for k in range(3):
            C.bead(f"butt_{s}_{idx}_capbead{k}", (bx + (k - 1) * bw * 0.33, s * 2.09, 7.98), 0.070, M.rose if k != 1 else M.mint, seg=9, rings=5)
    # upper pilaster strip with inlaid frosting panel
    B.box(f"butt_{s}_{idx}_upper", (bx, s * 1.45, 9.70), (bw * 0.74, 0.40, 3.22), M.marble if edge else M.cream, bevel=0.07, segments=1)
    if s > 0:
        B.box(f"butt_{s}_{idx}_upper_inlay", (bx, s * 1.665, 9.70), (bw * 0.32, 0.07, 2.35), M.rose if idx % 2 else M.mint, bevel=0.035)
    for zz in ((8.22, 11.18) if s > 0 else (8.22,)):
        B.box(f"butt_{s}_{idx}_uppercap_{zz}", (bx, s * 1.53, zz), (bw * 0.86, 0.52, 0.20), M.cocoa, bevel=0.055, segments=1)


for s in (1, -1):
    for idx, (bx, bw, edge) in enumerate(BUTT_X):
        buttress(s, idx, bx, bw, edge)

# ===========================================================================
# 4. PIPED STRING COURSES, CORBELS AND SCALLOPED MACHICOLATION AWNING
# ===========================================================================
B.set_collection("06_String_Courses_Corbels")
for s in (1, -1):
    # main lower band at the top of the ashlar cladding
    B.box(f"string_main_{s}", (0, s * 1.46, 7.42), (2 * HX, 0.50, 0.34), M.cocoa, bevel=0.065, segments=1)
    B.tube(f"string_main_pipe_{s}", [(-HX + 0.02, s * 1.735, 7.53), (-2.4, s * 1.735, 7.53), (0, s * 1.735, 7.53), (2.4, s * 1.735, 7.53), (HX - 0.02, s * 1.735, 7.53)],
           0.095, 8, M.cream, smooth=True)
    B.tube(f"string_main_thin_{s}", [(-HX + 0.02, s * 1.755, 7.32), (0, s * 1.755, 7.32), (HX - 0.02, s * 1.755, 7.32)], 0.055, 7, M.rose if s > 0 else M.mint, smooth=True)
    # upper string course below the cornice
    B.box(f"string_upper_{s}", (0, s * 1.22, 11.02), (2 * HX, 0.34, 0.24), M.cocoa, bevel=0.05, segments=1)
    B.tube(f"string_upper_pipe_{s}", [(-HX + 0.02, s * 1.405, 11.06), (-2.5, s * 1.405, 11.06), (0, s * 1.405, 11.06), (2.5, s * 1.405, 11.06), (HX - 0.02, s * 1.405, 11.06)],
           0.078, 8, M.cream, smooth=True)
    # big scrolled corbels carrying the machicolation / cornice
    ncorb = 9
    for k in range(ncorb):
        xk = -HX + 0.52 + k * (2 * HX - 1.04) / (ncorb - 1)
        pts = [(xk, s * 1.34, 11.46), (xk, s * 1.60, 11.36), (xk, s * 1.76, 11.12),
               (xk, s * 1.68, 10.99), (xk, s * 1.62, 11.06)]
        B.tube(f"corbel_big_{s}_{k}", pts, [0.095, 0.084, 0.070, 0.058, 0.040], 6, M.cocoa, smooth=True)
        C.bead(f"corbel_big_tip_{s}_{k}", (xk, s * 1.70, 10.95), 0.072, M.gold if k % 2 else M.cherry, (1, 1, 1.15))
    # smaller corbels under the lower string course
    for k in range(6):
        xk = -HX + 0.78 + k * (2 * HX - 1.56) / 5
        pts = [(xk, s * 1.54, 7.27), (xk, s * 1.75, 7.17), (xk, s * 1.84, 6.99), (xk, s * 1.75, 6.92), (xk, s * 1.72, 7.0)]
        B.tube(f"corbel_small_{s}_{k}", pts, [0.062, 0.052, 0.044, 0.036, 0.028], 5, M.cocoa, smooth=True)

# ---- scalloped candy awning fringe hanging beneath the cornice, both faces ----
B.set_collection("07_Scalloped_Awning")
NSC = 16
scw = 2 * HX / NSC
for s in (1, -1):
    yfr = s * 1.905
    ztop = 11.70
    fr = 0.300
    for k in range(NSC):
        xc = -HX + (k + 0.5) * scw
        r = scw * 0.5 - 0.012
        n = 7
        poly = [(-r, 0.0)] + [(-r * math.cos(PI * j / n), -fr * 0.95 * math.sin(PI * j / n)) for j in range(1, n)] + [(r, 0.0), (r, 0.075), (-r, 0.075)]
        mat = [M.rose, M.cream, M.mint][k % 3]
        B.extrude_poly(f"scallop_{s}_{k}", poly, 0.095, mat, origin=(xc, yfr, ztop), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
        C.bead(f"scallop_tip_{s}_{k}", (xc, yfr + s * 0.035, ztop - fr * 0.95 + 0.01), 0.062, M.white if k % 2 else M.gold)

# ===========================================================================
# 5. UPPER STOREY PANELS, OVAL SUGAR WINDOWS, PIPED RELIEF
# ===========================================================================
B.set_collection("08_Upper_Storey")


def upper_face(s):
    y0 = s * 1.18      # core face
    # chocolate rails
    for bi, (a, b) in enumerate(BAYS):
        for zz in (8.38, 10.86):
            B.box(f"upper_rail_{s}_{bi}_{zz}", ((a + b) * 0.5, s * 1.28, zz), (b - a - 0.02, 0.22, 0.19), M.cocoa, bevel=0.055, segments=1)
    # outer bays: two tall framed frosting panels with piped outline and gold rosette
    for bi, (a, b) in ((0, BAYS[0]), (2, BAYS[2])):
        mats = [M.rose, M.cream] if bi == 0 else [M.mint, M.cream]
        pw = (b - a - 0.22) * 0.5
        for k in range(2):
            xc = a + 0.08 + pw * (k + 0.5) + k * 0.0
            B.box(f"upper_panel_{s}_{bi}_{k}", (xc, s * 1.255, 9.62), (pw - 0.10, 0.17, 2.22), mats[k], bevel=0.085, segments=1)
            # piped inner bead frame
            hw, hh = (pw - 0.10) * 0.5 - 0.11, 0.92
            pts = [(xc - hw, s * 1.355, 9.62 - hh), (xc + hw, s * 1.355, 9.62 - hh), (xc + hw, s * 1.355, 9.62 + hh), (xc - hw, s * 1.355, 9.62 + hh), (xc - hw, s * 1.355, 9.62 - hh)]
            B.tube(f"upper_panel_pipe_{s}_{bi}_{k}", pts, 0.040, 6, M.cream, smooth=True)
            if s > 0:
                C.bead(f"upper_panel_rosette_{s}_{bi}_{k}", (xc, s * 1.36, 9.62), 0.15, M.gold, (1, 1, 1), seg=12, rings=7)
                C.bead(f"upper_panel_pearl_{s}_{bi}_{k}", (xc, s * 1.40, 9.62), 0.072, M.white, (1, 1, 1), seg=9, rings=5)
            else:
                C.bead(f"upper_panel_rosette_{s}_{bi}_{k}", (xc, s * 1.36, 9.62), 0.14, M.gold if bi == 0 else M.white, (1, 1, 1))
    # central bay: tall oval stained-glass window, flanked by piped columns
    C.oval_window(f"upper_oval_{s}", (0, y0 + s * 0.02, 9.60), (1, 0, 0), (0, 0, 1), (0, s, 0), 1.22, 1.58,
                  M.glass if s > 0 else M.glass_dark, M.cream, M.cocoa, M, n=18, frame_r=0.068, hood_gap=0.15, glass_off=0.03, beads_n=(4 if s > 0 else 0),
                  frame_sides=5, hood_sides=5)
    for sx in (-1, 1):
        xx = sx * 0.985
        # twisted piped colonnette on the outer face, straight pilaster piping inside
        if s > 0:
            pts = [(xx + 0.055 * math.sin(t * TAU * 3.5), y0 + s * 0.13 + s * 0.02 * math.cos(t * TAU * 3.5), 8.52 + 2.16 * t) for t in [k / 16 for k in range(17)]]
            B.tube(f"upper_twist_col_{s}_{sx}", pts, 0.070, 6, M.rose, smooth=True)
        else:
            B.tube(f"upper_twist_col_{s}_{sx}", [(xx, y0 + s * 0.13, 8.52), (xx, y0 + s * 0.13, 10.68)], 0.070, 6, M.mint, smooth=True)
        for zz in (8.46, 10.76):
            B.lathe(f"upper_col_cap_{s}_{sx}_{zz}", [(0.0, 0.0), (0.15, 0.02), (0.17, 0.12), (0.11, 0.22), (0.0, 0.24)], 10, M.cream, center=(xx, y0 + s * 0.13, zz - 0.06))
    # sill swag under the oval (outer face only)
    if s > 0:
        for k in (-1, 1):
            pts = [(k * 0.70 * (1 - t), y0 + s * 0.225, 8.58 - 0.26 * math.sin(PI * t) + 0.02) for t in [j / 10 for j in range(11)]]
            B.tube(f"upper_swag_{s}_{k}", pts, 0.060, 5, M.cream, smooth=True)
            C.bead(f"upper_swag_bead_{s}_{k}", (k * 0.70, y0 + s * 0.25, 8.32), 0.085, M.cherry, (1, 1, 1.1))


for s in (1, -1):
    upper_face(s)

# ===========================================================================
# 6. PROJECTING CORNICE, PEARL ORNAMENT, GINGERBREAD PARAPET & MERLONS
# ===========================================================================
B.set_collection("09_Cornice_Parapet")
B.box("cornice_choco_lower", (0, 0, 11.48), (2 * HX, 3.44, 0.26), M.cocoa, bevel=0.07, segments=1)
B.box("cornice_cream", (0, 0, 11.82), (2 * HX, 3.74, 0.24), M.cream, bevel=0.095, segments=1)
B.box("cornice_rose_fillet", (0, 0, 11.985), (2 * HX, 3.60, 0.11), M.rose, bevel=0.045, segments=1)
# big pearl / gumdrop row along both cornice ledges
for s in (1, -1):
    for k in range(13):
        xk = -HX + 0.34 + k * (2 * HX - 0.68) / 12
        C.bead(f"cornice_pearl_{s}_{k}", (xk, s * 1.79, 12.075), 0.100, [M.white, M.gold, M.mintgloss, M.rosegloss][k % 4], (1, 1, 1.05), seg=10, rings=6)
    # continuous piped line hugging the cornice lip
    B.tube(f"cornice_pipe_{s}", [(-HX + 0.02, s * 1.84, 11.80), (-2.4, s * 1.875, 11.80), (0, s * 1.885, 11.80), (2.4, s * 1.875, 11.80), (HX - 0.02, s * 1.84, 11.80)], 0.085, 8, M.rose if s > 0 else M.mint, smooth=True)
# parapet base band (blush marble) with piped top
B.box("parapet_base", (0, 0, 12.55), (2 * HX, 2.32, 1.06), M.marble, bevel=0.055, segments=1)
B.box("parapet_walkway", (0, 0, 13.02), (2 * HX, 2.46, 0.16), M.cocoa, bevel=0.05, segments=1)
for s in (1, -1):
    B.tube(f"parapet_base_pipe_{s}", [(-HX + 0.02, s * 1.17, 12.86), (-2.4, s * 1.17, 12.86), (0, s * 1.17, 12.86), (2.4, s * 1.17, 12.86), (HX - 0.02, s * 1.17, 12.86)], 0.068, 7, M.cream, smooth=True)

# ---- merlons (gingerbread battlements with sweet coping and gumdrop finials) ----
B.set_collection("10_Merlons_Finials")
MERLON_TOP = MERLON_Z0 + MERLON_H
for i, mx in enumerate(MERLON_X):
    central = abs(mx) < 0.01
    extra = 0.42 if central else 0.0
    body_mat = M.marble if i % 2 == 0 else M.wafer
    body_mat = M.marble if central else body_mat
    h_body = MERLON_H + extra
    zc = MERLON_Z0 + h_body * 0.5
    B.box(f"merlon_body_{i}", (mx, 0, zc), (MERLON_W, 1.92, h_body), body_mat, bevel=0.075, segments=1)
    top = MERLON_Z0 + h_body
    # stepped chocolate + candy coping (glossy pulled sugar, never snow)
    B.box(f"merlon_cap_choco_{i}", (mx, 0, top + 0.085), (MERLON_W + 0.20, 2.08, 0.17), M.cocoa, bevel=0.055, segments=1)
    B.box(f"merlon_cap_glaze_{i}", (mx, 0, top + 0.235), (MERLON_W + 0.28, 2.16, 0.13), M.rosegloss if i % 2 else M.mintgloss, bevel=0.055, segments=1)
    B.box(f"merlon_cap_cream_{i}", (mx, 0, top + 0.33), (MERLON_W + 0.04, 1.90, 0.10), M.cream, bevel=0.045, segments=1)
    topc = top + 0.38
    # front & back chocolate frame, coloured almond/oval medallion, little piped arch
    for s in (1, -1):
        B.box(f"merlon_frame_{i}_{s}", (mx, s * 0.985, zc + 0.18 + extra * 0.3), (MERLON_W * 0.78, 0.12, h_body * 0.62), M.cocoa, bevel=0.06, segments=1)
        B.box(f"merlon_medal_{i}_{s}", (mx, s * 1.045, zc + 0.18 + extra * 0.3), (MERLON_W * 0.52, 0.075, h_body * 0.40), [M.rose, M.mint, M.cream][i % 3], bevel=0.075, segments=1)
        C.bead(f"merlon_medal_gem_{i}_{s}", (mx, s * 1.10, zc + 0.18 + extra * 0.3), 0.105, M.gold, (1, 0.7, 1), seg=11, rings=6)
    # finial: piped meringue crown, gilded collar, big gumdrop / cherry
    C.dollop(f"merlon_finial_{i}", (mx, 0, topc), 0.62 if not central else 0.74, [M.rose, M.mint, M.mint, M.rose, M.rose][i], seed=i * 1.3, seg=14)
    hfin = (0.74 if central else 0.62) * 0.80
    C.bead(f"merlon_finial_collar_{i}", (mx, 0, topc + hfin + 0.03), 0.145 if central else 0.12, M.gold, (1, 1, 0.72), seg=12, rings=7)
    C.bead(f"merlon_finial_cherry_{i}", (mx, 0, topc + hfin + (0.24 if central else 0.19)), 0.165 if central else 0.135, M.cherry, seg=12, rings=7)
    if central:
        # tiny gilded sugar star crowning the central merlon
        for k in range(3):
            a = TAU * k / 3 + PI * 0.5
            C.bead(f"merlon_star_{k}", (mx + math.cos(a) * 0.20, 0.03 * k, topc + hfin + 0.42 + math.sin(a) * 0.10), 0.085, M.gold, (1.3, 0.5, 0.6))
    # pearl drop on the outer merlon cap edge
    C.bead(f"merlon_corner_bead_{i}", (mx, 1.02, top + 0.085), 0.095, M.gold if i % 2 else M.white)

# ---- meringue balustrade sections sitting in the four crenels ----
B.set_collection("11_Meringue_Balustrade")
for gi in range(len(MERLON_X) - 1):
    gx = 0.5 * (MERLON_X[gi] + MERLON_X[gi + 1])
    B.box(f"crenel_floor_{gi}", (gx, 0, 13.10), (0.94, 2.30, 0.14), M.cream, bevel=0.045)
    B.box(f"crenel_rail_{gi}", (gx, 0, 13.74), (0.98, 2.26, 0.13), M.cocoa, bevel=0.05, segments=1)
    B.tube(f"crenel_rail_pipe_{gi}", [(gx - 0.44, 1.145, 13.82), (gx, 1.17, 13.82), (gx + 0.44, 1.145, 13.82)], 0.058, 7, M.cream, smooth=True)
    B.tube(f"crenel_rail_pipe_b_{gi}", [(gx - 0.44, -1.145, 13.82), (gx, -1.17, 13.82), (gx + 0.44, -1.145, 13.82)], 0.058, 7, M.cream, smooth=True)
    for s in (1, -1):
        for k, dx in enumerate((-0.24, 0.24)):
            mat = [M.mint, M.rose, M.cream][(k + gi) % 3]
            C.kiss(f"baluster_kiss_{gi}_{s}_{k}", (gx + dx, s * 0.74, 13.17), 0.50, mat, seed=k * 1.7 + gi, seg=7)
        # pearl finials at crenel rail ends
        for sx in (-1, 1):
            C.bead(f"crenel_goldfin_{gi}_{s}_{sx}", (gx + sx * 0.40, s * 1.04, 13.89), 0.080, M.gold, (1, 1, 1.1), seg=9, rings=5)

# ===========================================================================
# 7. LANTERN BRACKETS
# ===========================================================================
B.set_collection("12_Lanterns")
for i, (lx, s, sc) in enumerate([(-1.55, 1, 0.95), (1.55, 1, 0.95)]):
    C.lantern_bracket(f"lantern_{i}", (lx, s * 1.70, 10.32), (0, s), M, s=sc, drop=0.26, frame=M.gold)

# ensure root metadata / parent relationships
bpy.context.view_layer.update()

# ===========================================================================
# 8. SAVE SOURCE, EXPORT, STATS, RENDER REVIEW PLATES
# ===========================================================================
META = {
    "role": "replacement module for 72-segment Candy ring wall at radius 92 m",
    "axis_convention": "local X = tangent along wall, +Y = outward/outside front, Z up, origin on ground at module centre",
    "module_length_m": 9.4,
    "nominal_wall_thickness_m": 3.0,
    "ring_placement": "place centres every 9.4 m along the radius-92 m circle (64 modules close the ring; the documented 72-segment 8 m base spacing leaves slight overlap which the 9.4 m module absorbs)",
    "passage_note": "solid defensive wall module, not a gateway",
}
VIEWS = [
    {"name": "hero", "pos": (13.5, 22.5, 11.0), "target": (0.0, 0.2, 8.5), "lens": 38, "samples": 32},
    {"name": "front_detail", "pos": (2.6, 12.2, 6.3), "target": (0.4, 1.4, 8.1), "lens": 40, "samples": 36},
    {"name": "crown_detail", "pos": (-10.8, 11.8, 16.4), "target": (0.0, 0.6, 15.25), "lens": 34, "samples": 32},
]
if __name__ == "__main__":
    C.finish(NAME, VIEWS, meta=META, ground_color=(0.28, 0.20, 0.24), sky=(0.48, 0.42, 0.60), sun_energy=3.9, exposure=0.12)
