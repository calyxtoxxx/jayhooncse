"""ATLAS Phase 2 - Phase2_CandyCarriage (Sugarplum Confectionery delivery coach).

Run: blender.exe -b -P atlas/benchmark/phase2/scripts/candy_build_carriage.py
Local +Y is forward (horse side / shafts), +Z up, origin on the ground under
the carriage centre.  All wheels, spokes, hubs, springs, shafts and ornament
are real geometry authored through the unmodified atlas_bench helpers.
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyCarriage"
ROOT = B.reset(NAME, seed=4201)
M = C.make_materials()
taper = C.taper

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
CY = -0.56            # cabin centre along Y
RX, RY, PEXP = 0.868, 1.132, 6.0
BODY_Z0, BODY_Z1 = 1.02, 2.42
REAR_Y, R_REAR, WHEEL_X, TRACK_W = -1.40, 0.72, 1.01, 0.17
FRONT_Y, R_FRONT = 0.86, 0.55
Z_AXLE_R, Z_AXLE_F = R_REAR, R_FRONT

# ===========================================================================
# 1. CHASSIS, UNDERCARRIAGE, SPRINGS
# ===========================================================================
B.set_collection("01_Chassis_Frame")
for sx in (-1, 1):
    B.beam(f"chassis_long_rail_{sx}", (sx * 0.56, -2.16, 0.985), (sx * 0.56, 1.30, 0.985), 0.10, 0.125, M.choco, bevel=0.022, segments=2)
    # iron fish-plates and rivets at rail joints
    for yy in (-1.86, -0.25, 0.74, 1.24):
        B.box(f"rail_fishplate_{sx}_{yy}", (sx * 0.56, yy, 0.985), (0.125, 0.24, 0.105), M.iron, bevel=0.018, segments=1)
        for dz in (-0.03, 0.03):
            C.bead(f"rail_rivet_{sx}_{yy}_{dz}", (sx * (0.56 + 0.064), yy, 0.985 + dz), 0.018, M.brass, segments=8, rings=5)
for i, yy in enumerate((-2.10, -1.78, -1.42, -0.96, -0.48, 0.0, 0.48, 0.90, 1.26)):
    B.box(f"chassis_crossmember_{i}", (0, yy, 0.985), (1.20, 0.075, 0.085), M.choco, bevel=0.022, segments=1)
# turned central king-bolt / draw-spring boss under the front of the cabin
C.lathe_x("chassis_front_bolster", [(0.0, -0.20), (0.10, -0.19), (0.13, -0.13), (0.115, -0.10), (0.115, 0.10), (0.13, 0.13), (0.10, 0.19), (0.0, 0.20)], 20, M.iron, center=(0, 0.70, 0.955))
C.bead("bolster_kingpin", (0, 0.70, 0.86), 0.048, M.brass, segments=12, rings=7)

B.set_collection("02_Axles_Leaf_Springs")
# --- axles ---------------------------------------------------------------
for tag, yy, zz in (("rear", REAR_Y, Z_AXLE_R), ("front", FRONT_Y, Z_AXLE_F)):
    B.tube(f"axle_{tag}", [(-0.985, yy, zz), (-0.60, yy, zz), (-0.20, yy, zz), (0.20, yy, zz), (0.60, yy, zz), (0.985, yy, zz)], 0.055, 12, M.iron, smooth=True)
    for sx in (-1, 1):
        C.lathe_x(f"axle_{tag}_journal_{sx}", [(0.0, -0.055), (0.062, -0.055), (0.072, -0.035), (0.072, 0.035), (0.062, 0.055), (0.0, 0.055)], 16, M.iron_lt, center=(sx * 0.865, yy, zz))
        C.lathe_x(f"axle_{tag}_brass_cap_{sx}", [(0.0, -0.025), (0.084, -0.025), (0.090, 0.0), (0.084, 0.025), (0.0, 0.025)], 18, M.brass, center=(sx * 0.885, yy, zz))
        C.band_x(f"axle_{tag}_inner_collar_{sx}", (sx * 0.66, yy, zz), 0.058, 0.082, 0.075, M.brass, segments=16, chamfer=0.012)

# --- semi-elliptic leaf springs -----------------------------------------
def leaf_spring(tag, yy, z_axle, length, z_main, leaves=5, xc=0.56):
    sag_total = length * 0.085
    fz = z_main
    for li in range(leaves):
        L = length * (1.0 - li * 0.155)
        sag = sag_total * (1.0 - li * 0.16)
        dz = -li * 0.027
        n = 17
        pts = []
        for k in range(n):
            s = -1.0 + 2.0 * k / (n - 1)
            pts.append((yy + s * L * 0.5, fz + dz - sag * (1.0 - s * s)))
        C.ribbon_yz(f"{tag}_leaf_{li}", pts, xc, 0.082, 0.024, M.iron if li % 2 == 0 else M.iron_lt)
        # rolled eye at each end of the main leaf
        if li == 0:
            for s in (-1, 1):
                C.band_x(f"{tag}_spring_eye_{s}", (xc, yy + s * L * 0.5, fz - sag), 0.020, 0.050, 0.10, M.brass, segments=14, chamfer=0.008)
                C.bead(f"{tag}_eye_bolt_{s}", (xc + 0.058, yy + s * L * 0.5, fz - sag), 0.026, M.brass, segments=9, rings=6)
    # centre spring clamp / axle saddle
    B.box(f"{tag}_spring_saddle", (xc, yy, z_axle + 0.075), (0.135, 0.17, 0.22), M.iron, bevel=0.028, segments=2)
    B.box(f"{tag}_spring_clamp", (xc, yy, fz - 0.062), (0.11, 0.095, 0.165), M.iron_lt, bevel=0.02, segments=1)
    for sy in (-1, 1):
        C.bead(f"{tag}_clamp_nut_{sy}", (xc + 0.068, yy + sy * 0.035, fz - 0.05), 0.023, M.brass, segments=8, rings=5)
        # iron shackle hanger from rail down to spring eye
        y_eye = yy + sy * length * 0.5
        z_eye = fz - sag_total
        B.tube(f"{tag}_spring_shackle_{sy}", [(xc, y_eye, z_eye), (xc, y_eye + sy * 0.015, z_eye + 0.055), (xc, y_eye + sy * 0.003, 0.955)], 0.024, 8, M.iron_lt, smooth=True)


for sx in (-1, 1):
    leaf_spring(f"rear_spring_{sx}", REAR_Y, Z_AXLE_R, 1.12, 0.928, 5, xc=sx * 0.56)
    leaf_spring(f"front_spring_{sx}", FRONT_Y, Z_AXLE_F, 0.90, 0.742, 4, xc=sx * 0.56)

# --- wrought-iron radius rods / truss braces ----------------------------
for sx in (-1, 1):
    B.tube(f"iron_brace_rear_upper_{sx}", [(sx * 0.60, -1.04, 0.965), (sx * 0.865, -1.40, 0.78)], 0.026, 8, M.iron, smooth=True)
    B.tube(f"iron_brace_rear_lower_{sx}", [(sx * 0.60, -1.86, 0.955), (sx * 0.865, -1.40, 0.67)], 0.024, 8, M.iron, smooth=True)
    B.tube(f"iron_brace_front_upper_{sx}", [(sx * 0.60, 0.56, 0.945), (sx * 0.865, 0.86, 0.60)], 0.024, 8, M.iron, smooth=True)
    B.tube(f"iron_brace_front_lower_{sx}", [(sx * 0.60, 1.26, 0.94), (sx * 0.865, 0.86, 0.515)], 0.022, 8, M.iron, smooth=True)
    C.bead(f"brace_knuckle_rear_{sx}", (sx * 0.865, -1.40, 0.67), 0.050, M.iron_lt, segments=10, rings=6)
    C.bead(f"brace_knuckle_front_{sx}", (sx * 0.865, 0.86, 0.515), 0.046, M.iron_lt, segments=10, rings=6)
# rear drag-brace / step support under the delivery platform
for sx in (-1, 1):
    pts = [(sx * 0.56, -2.15, 1.00), (sx * 0.62, -2.24, 0.93), (sx * 0.57, -2.28, 0.82), (sx * 0.50, -2.20, 0.80), (sx * 0.49, -2.13, 0.86)]

# ===========================================================================
# 3. WHEELS - four individual spoked candy wheels
# ===========================================================================
B.set_collection("03_Wheels")
C.wheel(M, "wheel_rear_right", WHEEL_X, REAR_Y, R_REAR, width=TRACK_W, spokes=12, x_out=1)
C.wheel(M, "wheel_rear_left", -WHEEL_X, REAR_Y, R_REAR, width=TRACK_W, spokes=12, x_out=-1)
C.wheel(M, "wheel_front_right", WHEEL_X, FRONT_Y, R_FRONT, width=0.155, spokes=10, x_out=1)
C.wheel(M, "wheel_front_left", -WHEEL_X, FRONT_Y, R_FRONT, width=0.155, spokes=10, x_out=-1)

# ===========================================================================
# 4. DRAFT GEAR: shafts / thills, harness bar, traces
# ===========================================================================
B.set_collection("04_Draft_Gear")
for sx in (-1, 1):
    ctrl = [(sx * 0.56, 1.26, 0.935), (sx * 0.55, 1.56, 0.905), (sx * 0.47, 1.92, 0.855), (sx * 0.37, 2.20, 0.820), (sx * 0.345, 2.42, 0.835), (sx * 0.335, 2.52, 0.885)]
    pts = C.catmull(ctrl, 5)
    rad = [0.062 - 0.024 * (i / (len(pts) - 1)) for i in range(len(pts))]
    B.tube(f"draft_shaft_{sx}", pts, rad, 12, M.choco, smooth=True)
    # gold ferrules at the socket, mid shaft and tip
    for j, idx in enumerate((2, len(pts) // 2, len(pts) - 5)):
        p = Vector(pts[idx])
        t = (Vector(pts[min(idx + 1, len(pts) - 1)]) - Vector(pts[max(idx - 1, 0)])).normalized()
        r = rad[idx] + 0.012
        # short gold sleeve around the shaft (thick tube following the tangent)
        B.tube(f"shaft_ferrule_{sx}_{j}", [tuple(p - t * 0.045), tuple(p - t * 0.02), tuple(p + t * 0.02), tuple(p + t * 0.045)], [r * 0.94, r, r, r * 0.94], 12, M.gold, smooth=True)
    C.bead(f"shaft_tip_knob_{sx}", (sx * 0.335, 2.54, 0.90), 0.050, M.gold, segments=14, rings=8)
    # socket / iron strap attaching the shaft to the chassis
    B.box(f"shaft_socket_{sx}", (sx * 0.56, 1.29, 0.925), (0.165, 0.20, 0.14), M.iron, bevel=0.03, segments=2)
    C.bead(f"shaft_socket_pin_{sx}", (sx * 0.655, 1.29, 0.925), 0.035, M.brass, segments=10, rings=6)
# single-tree / harness bar at the shaft ends
bar_pts = [(-0.84, 2.06, 0.875), (-0.62, 2.13, 0.855), (-0.32, 2.185, 0.842), (0.0, 2.20, 0.838), (0.32, 2.185, 0.842), (0.62, 2.13, 0.855), (0.84, 2.06, 0.875)]
B.tube("harness_bar_whiffletree", bar_pts, [0.040, 0.043, 0.043, 0.046, 0.043, 0.043, 0.040], 10, M.cocoa, smooth=True)
for sx in (-1, 1):
    C.bead(f"harness_bar_knob_{sx}", (sx * 0.87, 2.05, 0.878), 0.060, M.gold, segments=14, rings=8)
    C.ring_torus(f"harness_bar_ring_{sx}", (sx * 0.79, 2.085, 0.815), 0.060, 0.016, M.brass, segments=18, sides=7, axis="Y")
    # soft leather traces hanging from the harness rings
    B.tube(f"harness_trace_{sx}", C.catmull([(sx * 0.80, 2.075, 0.80), (sx * 0.805, 2.10, 0.66), (sx * 0.78, 2.09, 0.52), (sx * 0.74, 2.02, 0.46), (sx * 0.70, 1.96, 0.48)], 5), taper(26, 0.024, 0.014), 8, M.leather, smooth=True)
    C.bead(f"harness_trace_buckle_{sx}", (sx * 0.795, 2.09, 0.62), 0.036, M.brass, segments=10, rings=6)
# iron centre pivot linking bar to shafts
B.tube("harness_centre_hook", [(0.0, 2.06, 0.875), (0.0, 2.115, 0.868), (0.0, 2.155, 0.842), (0.0, 2.20, 0.838)], 0.035, 10, M.iron, smooth=True)
C.ring_torus("harness_centre_ring", (0.0, 2.135, 0.82), 0.058, 0.017, M.brass, segments=18, sides=7, axis="X")
B.tube("harness_centre_strap", [(0.0, 2.135, 0.765), (0.0, 2.17, 0.66), (0.0, 2.17, 0.57), (0.0, 2.12, 0.53)], [0.026, 0.024, 0.022, 0.018], 8, M.leather, smooth=True)

# ===========================================================================
# 5. SHAPED CABIN SHELL (rounded superellipse coach body)
# ===========================================================================
B.set_collection("05_Cabin_Shell")
prof = [(1.020, 0.720, 0.960, CY), (1.070, 0.820, 1.070, CY), (1.145, 0.860, 1.122, CY), (1.360, 0.868, 1.132, CY),
        (2.240, 0.868, 1.132, CY), (2.360, 0.848, 1.105, CY), (2.425, 0.800, 1.050, CY)]
rings = [C.super_ring(rx, ry, z, seg=64, p=PEXP, cx=0, cy=cy) for z, rx, ry, cy in prof]
C.loft_rings("cabin_wafer_body", rings, M.wafer, cap=True, smooth=True)
# waist, skirt and cornice rails wrapping the whole superellipse
for tag, zz, rx, ry, rr, mat in (
        ("skirt", 1.055, 0.828, 1.080, 0.044, M.choco),
        ("waist", 1.365, 0.874, 1.139, 0.042, M.choco),
        ("waist_gold", 1.402, 0.893, 1.158, 0.016, M.gold),
        ("upper_cornice", 2.330, 0.862, 1.125, 0.050, M.cocoa),
        ("cornice_gold", 2.373, 0.862, 1.122, 0.020, M.gold)):
    pts = C.super_ring(rx, ry, zz, seg=56, p=PEXP, cx=0, cy=CY)
    B.tube(f"cabin_{tag}_rail", pts, rr, 7, mat, closed=True, smooth=True)

# --- individually placed lower gingerbread panels with piped borders -----
def rounded_rect_loop(hw, hh, r, n=4):
    pts = []
    for cx, cz, a0 in ((hw - r, hh - r, 0.0), (-(hw - r), hh - r, PI / 2), (-(hw - r), -(hh - r), PI), (hw - r, -(hh - r), 3 * PI / 2)):
        for i in range(n + 1):
            a = a0 + (PI / 2) * i / n
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

WINDOW_Y = (CY - 0.345, CY + 0.345)
for sx in (-1, 1):
    for wi, yc in enumerate(WINDOW_Y):
        # raised gingerbread wainscot panel
        B.box(f"wainscot_panel_{sx}_{wi}", (sx * 0.876, yc, 1.205), (0.05, 0.52, 0.225), M.cocoa, bevel=0.04, segments=2)
        loop = [(sx * 0.906, yc + a, 1.205 + b) for a, b in rounded_rect_loop(0.225, 0.078, 0.045, 4)]
        B.tube(f"wainscot_pipe_{sx}_{wi}", loop, 0.020, 7, M.cream, closed=True, smooth=True)
        C.swirl_disc(f"wainscot_medallion_{sx}_{wi}", (sx * 0.912, yc, 1.205), 0.072, 0.028, (sx, 0, 0), M.swirl, M.gold, rim_r=0.020, seg=28)
    # piped vertical pilaster between the windows + gold capital
    px = sx * 0.886
    B.tube(f"window_pilaster_{sx}", [(px, CY, 1.405), (px, CY, 1.70), (px, CY, 2.05), (px, CY, 2.315)], [0.055, 0.062, 0.062, 0.05], 10, M.choco, smooth=True)
    # a cream sugar rope spiralling around the pilaster
    hel = []
    for k in range(36):
        t = k / 35
        zz = 1.43 + t * (2.28 - 1.43)
        a = t * TAU * 5.0
        hel.append((px + sx * 0.045 * abs(math.cos(a)) * 0.65 + sx * 0.012, CY + math.sin(a) * 0.062, zz))
    B.tube(f"window_pilaster_rope_{sx}", hel, 0.021, 6, M.cream, smooth=True)
    C.bead(f"pilaster_capital_{sx}", (px, CY, 2.30), 0.076, M.gold, (0.9, 1.0, 1.0), segments=12, rings=7)

# ===========================================================================
# 6. SIDE WINDOWS: lit panes, arched frames, mullions, curtains
# ===========================================================================
B.set_collection("06_Windows_Curtains")
WIN_Z0 = 1.515
WIN_HW = 0.25
WIN_RECTH = 0.50


def arch_loop(hw, rectH, n_arc=10):
    pts = [(-hw, 0.0), (hw, 0.0), (hw, rectH * 0.5), (hw, rectH)]
    for i in range(1, n_arc):
        a = PI * i / n_arc
        pts.append((hw * math.cos(a), rectH + hw * math.sin(a)))
    pts += [(-hw, rectH), (-hw, rectH * 0.5)]
    return pts


pane_poly = arch_loop(WIN_HW, WIN_RECTH, 14)
outer_loop = arch_loop(WIN_HW + 0.050, WIN_RECTH, 14)
inner_loop = arch_loop(WIN_HW - 0.010, WIN_RECTH - 0.004, 14)
for sx in (-1, 1):
    for wi, yc in enumerate(WINDOW_Y):
        pane_mat = M.glass_honey if wi == 1 else M.glass_rose
        B.extrude_poly(f"window_pane_{sx}_{wi}", pane_poly, 0.032, pane_mat, origin=(sx * 0.876, yc, WIN_Z0), U=(0, 1, 0), V=(0, 0, 1), N=(sx, 0, 0), bevel=0.012, segments=1)
        # glazed outer highlights: slim clear-glass sheet inset behind the piping
        B.extrude_poly(f"window_clear_glass_{sx}_{wi}", inner_loop, 0.012, M.glass, origin=(sx * 0.902, yc, WIN_Z0 + 0.006), U=(0, 1, 0), V=(0, 0, 1), N=(sx, 0, 0))
        # piped icing arch surround, chocolate inner fillet, gold outer pinstripe
        for tag, lp, xoff, rr, mat in (("piped", outer_loop, 0.906, 0.046, M.cream), ("fillet", inner_loop, 0.906, 0.020, M.choco), ("gold", arch_loop(WIN_HW + 0.072, WIN_RECTH, 14), 0.889, 0.015, M.gold)):
            pts = [(sx * (xoff + (0.004 if i % 2 else 0.0)), yc + a, WIN_Z0 + b + (0.010 if tag == "gold" else 0.0)) for i, (a, b) in enumerate(lp)]
            B.tube(f"window_{tag}_frame_{sx}_{wi}", pts, rr, 6, mat, closed=True, smooth=True)
        # mullions and transom
        xm = sx * 0.902
        B.beam(f"window_mullion_v_{sx}_{wi}", (xm, yc, WIN_Z0), (xm, yc, WIN_Z0 + WIN_RECTH + WIN_HW * 0.97), 0.048, 0.036, M.choco, bevel=0.012, segments=1)
        B.beam(f"window_mullion_h_{sx}_{wi}", (xm, yc - WIN_HW * 0.93, WIN_Z0 + WIN_RECTH), (xm, yc + WIN_HW * 0.93, WIN_Z0 + WIN_RECTH), 0.044, 0.040, M.gold, bevel=0.012, segments=1)
        for sy in (-1, 1):
            B.beam(f"window_fan_ray_{sx}_{wi}_{sy}", (xm, yc, WIN_Z0 + WIN_RECTH), (xm, yc + sy * WIN_HW * 0.66, WIN_Z0 + WIN_RECTH + WIN_HW * 0.74), 0.034, 0.028, M.gold, bevel=0.008, segments=1)
        # window sill block + gold sill rod
        B.box(f"window_sill_{sx}_{wi}", (sx * 0.900, yc, WIN_Z0 - 0.040), (0.095, 0.64, 0.060), M.choco, bevel=0.026, segments=2)
        B.tube(f"window_sill_gold_{sx}_{wi}", [(sx * 0.936, yc - 0.305, WIN_Z0 - 0.064), (sx * 0.940, yc, WIN_Z0 - 0.070), (sx * 0.936, yc + 0.305, WIN_Z0 - 0.064)], 0.019, 8, M.gold, smooth=True)
        # --- curtains: pink swags across the head, tied-back side drapes ---
        xc = sx * 0.906
        for si, ctrl in enumerate(([(yc - WIN_HW * 0.88, WIN_Z0 + WIN_RECTH + 0.03), (yc - WIN_HW * 0.50, WIN_Z0 + WIN_RECTH - 0.055), (yc, WIN_Z0 + WIN_RECTH + 0.035)],
                                    [(yc, WIN_Z0 + WIN_RECTH + 0.035), (yc + WIN_HW * 0.50, WIN_Z0 + WIN_RECTH - 0.055), (yc + WIN_HW * 0.88, WIN_Z0 + WIN_RECTH + 0.03)],
                                    [(yc - WIN_HW * 0.88, WIN_Z0 + WIN_RECTH - 0.05), (yc - WIN_HW * 0.50, WIN_Z0 + WIN_RECTH - 0.135), (yc, WIN_Z0 + WIN_RECTH - 0.05)],
                                    [(yc, WIN_Z0 + WIN_RECTH - 0.05), (yc + WIN_HW * 0.50, WIN_Z0 + WIN_RECTH - 0.135), (yc + WIN_HW * 0.88, WIN_Z0 + WIN_RECTH - 0.05)])):
            p3 = C.catmull([(xc - sx * 0.010, a, b) for a, b in ctrl], 6)
            B.tube(f"window_swag_{sx}_{wi}_{si}", p3, 0.030 if si < 2 else 0.022, 8, M.pink if si < 2 else M.cream, smooth=True)
        for sy in (-1, 1):
            ctrl = [(yc + sy * WIN_HW * 0.80, WIN_Z0 + 0.02), (yc + sy * WIN_HW * 0.70, WIN_Z0 + 0.12), (yc + sy * WIN_HW * 0.62, WIN_Z0 + 0.25), (yc + sy * WIN_HW * 0.76, WIN_Z0 + 0.36), (yc + sy * WIN_HW * 0.86, WIN_Z0 + 0.49)]
            p3 = C.catmull([(xc - sx * 0.008, a, b) for a, b in ctrl], 5)
            B.tube(f"window_drape_{sx}_{wi}_{sy}", p3, [0.022 + 0.018 * math.sin(PI * k / (len(p3) - 1)) for k in range(len(p3))], 8, M.rose if wi == 1 else M.lilac, smooth=True)
            # gold tie-back rosette pulls the drape in
            C.bead(f"window_tieback_{sx}_{wi}_{sy}", (xc, yc + sy * WIN_HW * 0.635, WIN_Z0 + 0.25), 0.040, M.gold, (1.0, 1.0, 0.8), segments=10, rings=6)

# ===========================================================================
# 7. ROOF: bombe icing dome, scalloped cornice, piped ribs, curls and finial
# ===========================================================================
B.set_collection("07_Roof_Icing")
roof_prof = [(2.420, 0.930, 1.195), (2.468, 0.962, 1.226), (2.545, 0.935, 1.190), (2.650, 0.838, 1.072),
             (2.755, 0.690, 0.890), (2.835, 0.500, 0.660), (2.880, 0.300, 0.420), (2.903, 0.090, 0.130)]
rings = [C.super_ring(rx, ry, z, seg=64, p=PEXP, cx=0, cy=CY) for z, rx, ry in roof_prof]
C.loft_rings("roof_bombe_dome", rings, M.rose, cap=True, smooth=True)
# cream scalloped eave piping
eave = C.super_ring(0.966, 1.230, 2.474, seg=64, p=PEXP, cx=0, cy=CY)
B.tube("roof_eave_piping", eave, 0.058, 8, M.cream, closed=True, smooth=True)
# alternating meringue kisses scalloping the cornice
N_SCAL = 36
for k in range(N_SCAL):
    a = TAU * k / N_SCAL
    x, y = C.super_pt(a, 0.952, 1.214, PEXP, 0.0, CY)
    mat = (M.cream, M.mint, M.cream, M.rose)[k % 4]
    C.dollop(f"roof_cornice_kiss_{k}", (x, y, 2.488), 0.105, mat, seg=8, twist=0.8 if k % 2 else -0.8)
# piped meringue ribs running up the dome (front and back)
for k, a_deg in enumerate((22, 48, 72, 90, 108, 132, 158, 202, 228, 252, 270, 288, 312, 338)):
    a = math.radians(a_deg)
    pts, radii = [], []
    for j in range(17):
        t = j / 16
        # interpolate roof profile along parameter
        idx = t * (len(roof_prof) - 1)
        i0 = min(int(idx), len(roof_prof) - 2)
        f = idx - i0
        z = roof_prof[i0][0] + (roof_prof[i0 + 1][0] - roof_prof[i0][0]) * f
        rx = roof_prof[i0][1] + (roof_prof[i0 + 1][1] - roof_prof[i0][1]) * f + 0.018
        ry = roof_prof[i0][2] + (roof_prof[i0 + 1][2] - roof_prof[i0][2]) * f + 0.018
        x, y = C.super_pt(a, rx, ry, PEXP, 0.0, CY)
        pts.append((x, y, z + 0.022))
        radii.append(0.048 * (1.0 - 0.42 * t))
    B.tube(f"roof_piped_rib_{k}", pts, radii, 6, M.cream if k % 2 == 0 else M.mint, smooth=True)
# piped crest garland draped along the roof shoulders
for sx in (-1, 1):
    pts = []
    for j in range(29):
        t = j / 28
        yy = CY - 0.88 + t * 1.76
        # sample the dome shoulder height at x = sx*0.68 approx
        zz = 2.495 + 0.24 * (1 - (2 * t - 1) ** 2) ** 0.8
        xx = sx * (0.64 - 0.06 * math.sin(PI * t))
        pts.append((xx, yy, zz + 0.14 * abs(2 * t - 1) ** 1.4))
    # keep garland on the surface by lifting only the ends
    pts = [(sx * (0.72 - 0.20 * math.sin(PI * (j / 28))), CY - 0.88 + (j / 28) * 1.76, 2.52 + 0.11 * math.sin(PI * (j / 28))) for j in range(29)]
    B.tube(f"roof_garland_{sx}", pts, [0.036 + 0.016 * math.sin(PI * j / 28) for j in range(29)], 6, M.cream, smooth=True)
    for j in range(2, 29, 4):
        C.bead(f"roof_garland_bead_{sx}_{j}", pts[j], 0.048, M.mint if (j // 4) % 2 else M.gold, (1, 1, 0.9), segments=10, rings=6)

# --- swan-neck curled candy-cane finials front and rear -------------------
def roof_finial(tag, sy):
    ctrl = []
    for (yr, zz) in ((0.08, 2.858), (0.24, 2.930), (0.40, 3.020), (0.535, 3.070), (0.632, 3.035), (0.648, 2.958), (0.585, 2.908), (0.498, 2.918), (0.455, 2.975), (0.492, 3.016), (0.545, 3.012)):
        ctrl.append((0.0, CY + sy * yr, zz))
    pts = C.catmull(ctrl, 4)
    rr = [0.058 - 0.032 * (i / (len(pts) - 1)) for i in range(len(pts))]
    B.tube(f"roof_finial_{tag}", pts, rr, 8, M.cane, smooth=True)
    C.bead(f"roof_finial_{tag}_eye", (0.0, CY + sy * 0.562, 2.972), 0.052, M.gold, (1.0, 1.0, 1.0), segments=12, rings=7)
    C.dollop(f"roof_finial_{tag}_root_kiss", (0.0, CY + sy * 0.085, 2.852), 0.155, M.cream if sy > 0 else M.mint, seg=12, twist=1.2)


roof_finial("front", 1)
roof_finial("rear", -1)
# central sugar-plum crown finial
B.lathe("roof_crown_collar", [(0.0, 0.0), (0.165, 0.0), (0.185, 0.035), (0.130, 0.075), (0.095, 0.105), (0.145, 0.145), (0.155, 0.185), (0.095, 0.225), (0.062, 0.255), (0.050, 0.34), (0.0, 0.36)], 24, M.gold, center=(0, CY, 2.895), smooth=True)
C.bead("roof_crown_sugarplum", (0, CY, 3.095), 0.105, M.cherry, segments=20, rings=12)
B.lathe("roof_crown_spire", [(0.0, 0.0), (0.035, 0.0), (0.030, 0.035), (0.014, 0.065), (0.004, 0.12), (0.0, 0.145)], 12, M.gold_hi, center=(0, CY, 3.19), smooth=True)
# four small gumdrop jewels around the crown collar
for k in range(4):
    a = TAU * k / 4 + PI / 4
    C.bead(f"roof_crown_jewel_{k}", (math.cos(a) * 0.168, CY + math.sin(a) * 0.168, 2.975), 0.050, (M.mint_gloss, M.pink)[k % 2], segments=12, rings=7)

# ===========================================================================
# 8. SCALLOPED ICING FENDERS over each wheel
# ===========================================================================
B.set_collection("08_Icing_Fenders")


def fender(name, sx, wy, R, w, mat, pipe_mat, strut_mat=M.iron):
    cx = sx * 1.005
    Ri, Ro = R + 0.040, R + 0.130
    th0, th1 = math.radians(170), math.radians(10)
    n = 19
    rings = []
    for i in range(n):
        th = th0 + (th1 - th0) * i / (n - 1)
        ct, st = math.cos(th), math.sin(th)
        rings.append([(cx - w / 2, wy + ct * Ri, R + st * Ri), (cx - w / 2, wy + ct * Ro, R + st * Ro), (cx + w / 2, wy + ct * Ro, R + st * Ro), (cx + w / 2, wy + ct * Ri, R + st * Ri)])
    C.loft_rings(name + "_shell", rings, mat, cap=True, smooth=True)
    # piped scroll border along outer crown and lower lip
    for side in (-1, 1):
        for rr, rad, pm in ((Ro + 0.010, 0.030, pipe_mat), (Ri - 0.004, 0.022, M.cream)):
            pts = [(cx + side * (w / 2 - 0.006), wy + math.cos(th0 + (th1 - th0) * i / 23) * rr, R + math.sin(th0 + (th1 - th0) * i / 23) * rr) for i in range(24)]
            B.tube(f"{name}_piping_{side}_{rad}", pts, rad, 8, pm, smooth=True)
    # scalloped dollops along the top of the fender alternating cream / mint
    for j, thd in enumerate((148, 122, 96, 70, 44)):
        th = math.radians(thd)
        pos = (cx, wy + math.cos(th) * (Ro - 0.028), R + math.sin(th) * (Ro - 0.028))
        C.dollop(f"{name}_scallop_{j}", pos, 0.095, (M.cream, M.mint_gloss, M.cream, M.pink, M.cream)[j], seg=10)
    # gold rosette studs at the fender ends
    for j, thd in enumerate((158, 22)):
        th = math.radians(thd)
        C.bead(f"{name}_stud_{j}", (cx + sx * (w / 2 + 0.004), wy + math.cos(th) * (Ro - 0.04), R + math.sin(th) * (Ro - 0.04)), 0.040, M.gold, segments=10, rings=6)
    # curved iron stay from the chassis rail to the underside of the fender crown
    p1 = (sx * 0.60, wy + 0.02, 0.99)
    p2 = (sx * 0.80, wy + 0.05, 1.10 + R * 0.55)
    p3 = (cx - sx * 0.02, wy, R + Ro - 0.01)
    B.tube(name + "_iron_stay", C.bezier(p1, (sx * 0.72, wy + 0.02, 1.02), (sx * 0.86, wy + 0.04, R * 0.9 + 0.55), p3, 12), [0.032 - 0.006 * i / 11 for i in range(12)], 8, strut_mat, smooth=True)


fender("fender_rear_right", 1, REAR_Y, R_REAR, 0.24, M.rose, M.cream)
fender("fender_rear_left", -1, REAR_Y, R_REAR, 0.24, M.rose, M.cream)
fender("fender_front_right", 1, FRONT_Y, R_FRONT, 0.225, M.mint, M.pink)
fender("fender_front_left", -1, FRONT_Y, R_FRONT, 0.225, M.mint, M.pink)

# ===========================================================================
# 9. DRIVER'S BENCH, FOOTBOARD, LANTERNS, CANDY-CANE HANDRAILS
# ===========================================================================
B.set_collection("09_Driver_Bench")
# plinth and scalloped apron
B.box("driver_plinth", (0, 0.925, 1.225), (1.48, 0.60, 0.38), M.choco, bevel=0.055, segments=2)
B.box("driver_plinth_front_panel", (0, 1.232, 1.23), (1.18, 0.045, 0.24), M.cocoa, bevel=0.04, segments=2)
# small peppermint roundels on the plinth front
for k, xx in enumerate((-0.42, 0.0, 0.42)):
    C.bead(f"plinth_gold_stud_{k}", (xx, 1.262, 1.24), 0.043, M.gold, segments=12, rings=7)
# footboard with inlaid icing and piped scalloped valance
B.box("footboard", (0, 1.36, 1.035), (1.40, 0.36, 0.085), M.choco, bevel=0.035, segments=2)
B.box("footboard_inlay", (0, 1.37, 1.080), (1.28, 0.29, 0.018), M.cocoa, bevel=0.014, segments=1)
for k in range(9):
    xx = -0.64 + k * 0.16
    C.dollop(f"footboard_valance_{k}", (xx, 1.535, 1.005), 0.115 if k % 2 == 0 else 0.095, (M.cream, M.pink)[k % 2], seg=10, twist=0.6 if k % 2 else -0.6)
B.tube("footboard_brass_lip", [(-0.68, 1.544, 1.062), (0.0, 1.548, 1.062), (0.68, 1.544, 1.062)], 0.020, 8, M.brass, smooth=True)
# plush striped seat cushion, piping and tufting buttons
B.box("bench_cushion", (0, 0.935, 1.478), (1.46, 0.56, 0.17), M.cloth, bevel=0.078, segments=3, smooth=True)
cushion_loop = [(a, 0.935 + b, 1.548) for a, b in rounded_rect_loop(0.675, 0.235, 0.11, 5)]
B.tube("bench_cushion_piping", cushion_loop, 0.030, 8, M.cream, closed=True, smooth=True)
for ix, xx in enumerate((-0.48, -0.24, 0.0, 0.24, 0.48)):
    for iy, yy in enumerate((0.80, 0.935, 1.07)):
        C.bead(f"bench_tuft_button_{ix}_{iy}", (xx, yy, 1.562), 0.032, M.gold, (1, 1, 0.65), segments=10, rings=6)
# rolled backrest with cloth, piping and buttons
BR_ROT = (-0.11, 0, 0)
B.box("bench_backrest", (0, 0.720, 1.675), (1.46, 0.135, 0.43), M.cloth, rot=BR_ROT, bevel=0.070, segments=3, smooth=True)
back_loop = [(a, 0.795 - (b * 0.11), 1.675 + b) for a, b in rounded_rect_loop(0.66, 0.155, 0.085, 5)]
B.tube("bench_backrest_piping", back_loop, 0.031, 8, M.cream, closed=True, smooth=True)
B.tube("bench_backrest_roll", [(-0.70, 0.648, 1.885), (-0.35, 0.642, 1.893), (0.0, 0.640, 1.895), (0.35, 0.642, 1.893), (0.70, 0.648, 1.885)], 0.050, 9, M.cream, smooth=True)
for ix, xx in enumerate((-0.45, -0.15, 0.15, 0.45)):
    for iz, zz in enumerate((1.635, 1.735)):
        C.bead(f"bench_back_button_{ix}_{iz}", (xx, 0.798 - (zz - 1.675) * 0.11 - 0.012, zz), 0.030, M.gold, (1, 1, 0.65), segments=10, rings=6)
# gilded rococo cheek scrolls each side of the backrest
for sx in (-1, 1):
    ctrl = [(sx * 0.735, 0.72, 1.47), (sx * 0.755, 0.74, 1.58), (sx * 0.77, 0.77, 1.70), (sx * 0.775, 0.82, 1.80), (sx * 0.77, 0.86, 1.865), (sx * 0.745, 0.875, 1.90), (sx * 0.735, 0.85, 1.925), (sx * 0.745, 0.825, 1.905)]
    B.tube(f"bench_cheek_scroll_{sx}", C.catmull(ctrl, 5), taper(len(C.catmull(ctrl, 5)), 0.042, 0.022), 8, M.gold, smooth=True)
    C.bead(f"bench_cheek_rosette_{sx}", (sx * 0.752, 0.792, 1.67), 0.060, M.pink, (0.55, 1.0, 1.0), segments=12, rings=7)

# --- curled striped candy-cane handrails either side of the driver -------
for sx in (-1, 1):
    ctrl = [(sx * 0.775, 1.43, 1.065), (sx * 0.782, 1.41, 1.30), (sx * 0.787, 1.36, 1.56), (sx * 0.792, 1.305, 1.81), (sx * 0.792, 1.25, 1.985), (sx * 0.792, 1.16, 2.075), (sx * 0.792, 1.065, 2.045), (sx * 0.792, 1.035, 1.965), (sx * 0.792, 1.085, 1.905), (sx * 0.792, 1.15, 1.922), (sx * 0.792, 1.165, 1.975), (sx * 0.792, 1.125, 1.995)]
    pts = C.catmull(ctrl, 4)
    B.tube(f"candy_cane_handrail_{sx}", pts, [0.043 - 0.006 * (i / (len(pts) - 1)) for i in range(len(pts))], 10, M.cane, smooth=True)
    C.bead(f"handrail_base_gold_{sx}", (sx * 0.775, 1.43, 1.10), 0.062, M.gold, (1, 1, 0.45), segments=12, rings=7)
    # gold collar around the cane at mid height
    B.tube(f"handrail_mid_collar_{sx}", [(sx * 0.792, 1.303, 1.795), (sx * 0.792, 1.300, 1.815), (sx * 0.792, 1.296, 1.835), (sx * 0.792, 1.292, 1.855)], [0.042, 0.052, 0.052, 0.042], 10, M.gold, smooth=True)

# --- brass carriage lanterns on scroll brackets --------------------------
def carriage_lantern(name, x, y, z):
    # foot + fluted base
    B.lathe(name + "_base", [(0.0, 0.0), (0.070, 0.0), (0.082, 0.022), (0.068, 0.040), (0.095, 0.062), (0.105, 0.090), (0.074, 0.105), (0.070, 0.130)], 8, M.gold, center=(x, y, z), smooth=False)
    # tapered octagonal glass housing
    B.lathe(name + "_glass", [(0.060, 0.118), (0.086, 0.155), (0.090, 0.255), (0.070, 0.315)], 8, M.lantern_glass, center=(x, y, z), smooth=False)
    # glowing bulb and flame cap
    C.bead(name + "_bulb", (x, y, z + 0.208), 0.047, M.bulb, (1.0, 1.0, 1.35), segments=16, rings=10)
    B.lathe(name + "_burner", [(0.0, 0.0), (0.040, 0.0), (0.034, 0.030), (0.018, 0.05), (0.0, 0.06)], 10, M.brass, center=(x, y, z + 0.135), smooth=True)
    # eight brass corner ribs and crown rings
    for k in range(8):
        a = TAU * k / 8 + TAU / 16
        pts = [(x + math.cos(a) * r, y + math.sin(a) * r, z + zz) for r, zz in ((0.063, 0.118), (0.088, 0.155), (0.092, 0.255), (0.072, 0.315))]
        B.tube(f"{name}_rib_{k}", pts, 0.013, 6, M.gold, smooth=True)
    for rr, zz in ((0.070, 0.318), (0.094, 0.150), (0.068, 0.128)):
        pts = [(x + math.cos(TAU * k / 16) * rr, y + math.sin(TAU * k / 16) * rr, z + zz) for k in range(16)]
        B.tube(f"{name}_ring_{rr}_{zz}", pts, 0.014, 7, M.gold, closed=True, smooth=True)
    # pagoda roof with scalloped mint cap and finial + carrying ring
    B.lathe(name + "_roof", [(0.070, 0.312), (0.118, 0.335), (0.142, 0.352), (0.118, 0.375), (0.076, 0.402), (0.050, 0.438), (0.032, 0.468), (0.022, 0.492), (0.0, 0.500)], 8, M.gold, center=(x, y, z), smooth=False, radial_fn=lambda a, j, zz: 1.0 + 0.06 * math.cos(8 * a))
    B.lathe(name + "_cap_band", [(0.072, 0.392), (0.088, 0.408), (0.074, 0.425)], 8, M.mint_gloss, center=(x, y, z), smooth=False)
    C.bead(name + "_finial", (x, y, z + 0.510), 0.040, M.gold_hi, segments=12, rings=8)
    C.ring_torus(name + "_hang_ring", (x, y, z + 0.575), 0.052, 0.014, M.brass, segments=18, sides=7, axis="X")
    return z + 0.60


B.set_collection("10_Brass_Lanterns")
for sx in (-1, 1):
    LX, LY, LZ = sx * 0.855, 0.845, 1.825
    carriage_lantern(f"coach_lantern_{sx}", LX, LY, LZ)
    # curved bracket arm reaching out from the cabin's front quarter to the lantern ring
    ctrl = [(sx * 0.76, 0.585, 2.235), (sx * 0.83, 0.64, 2.325), (sx * 0.868, 0.73, 2.405), (sx * 0.856, 0.82, 2.42), (sx * 0.855, 0.847, 2.425)]
    bp = C.catmull(ctrl, 5)
    B.tube(f"lantern_bracket_{sx}", bp, [0.034 + 0.008 * math.sin(PI * i / (len(bp) - 1)) - 0.008 * i / (len(bp) - 1) for i in range(len(bp))], 9, M.brass, smooth=True)
    # decorative scroll curling beneath the arm
    curl = [(sx * 0.79, 0.60, 2.25), (sx * 0.80, 0.66, 2.215), (sx * 0.815, 0.72, 2.235), (sx * 0.812, 0.765, 2.28), (sx * 0.80, 0.765, 2.325), (sx * 0.797, 0.735, 2.34), (sx * 0.803, 0.718, 2.318), (sx * 0.81, 0.735, 2.30)]
    B.tube(f"lantern_bracket_scroll_{sx}", C.catmull(curl, 5), taper(len(C.catmull(curl, 5)), 0.028, 0.016), 8, M.brass, smooth=True)
    B.box(f"lantern_bracket_plate_{sx}", (sx * 0.775, 0.593, 2.24), (0.13, 0.07, 0.20), M.gold, bevel=0.028, segments=2)
    for dz in (-0.06, 0.06):
        C.bead(f"lantern_plate_rivet_{sx}_{dz}", (sx * 0.775, 0.635, 2.24 + dz), 0.024, M.brass, segments=8, rings=5)

# ===========================================================================
# 10. RAISED GOLD SHOP PLAQUE on the cabin front (text faces +Y)
# ===========================================================================
B.set_collection("11_Shop_Plaque")
PLQ_Y, PLQ_Z = 0.598, 2.135
plq_pts = []
for k in range(56):
    a = TAU * k / 56
    c, s = math.cos(a), math.sin(a)
    rx, rz = 0.535, 0.208
    w = math.copysign(abs(c) ** 0.58, c) * rx
    h = math.copysign(abs(s) ** 0.72, s) * rz + 0.012 * math.cos(12 * a) * (abs(s) ** 1.5)
    plq_pts.append((w, h))
B.extrude_poly("shop_plaque_board", plq_pts, 0.085, M.cocoa, origin=(0, PLQ_Y, PLQ_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=2)
rim_pts = [(w * 0.985, PLQ_Y + 0.052, PLQ_Z + h * 0.965) for w, h in plq_pts]
B.tube("shop_plaque_gold_rim", rim_pts, 0.028, 9, M.gold, closed=True, smooth=True)
# raised gold shop lettering (Georgia): +Y facing rotation as specified
C.light_text("plaque_title_SUGARPLUM", "SUGARPLUM", (0.0, PLQ_Y + 0.060, PLQ_Z + 0.043), (PI / 2, 0, PI), 0.140, M.gold_hi, font_path=C.FONT, extrude=0.016, bevel=0.0, resolution=2, bevel_res=0)
C.light_text("plaque_subtitle_CONFECTIONERY", "C O N F E C T I O N E R Y", (0.0, PLQ_Y + 0.056, PLQ_Z - 0.092), (PI / 2, 0, PI), 0.050, M.gold_hi, font_path=C.FONT, extrude=0.010, bevel=0.0, resolution=1, bevel_res=0)
for sx in (-1, 1):
    C.bead(f"plaque_rosette_{sx}", (sx * 0.443, PLQ_Y + 0.062, PLQ_Z - 0.085), 0.028, M.gold_hi, segments=10, rings=6)
    C.bead(f"plaque_stud_top_{sx}", (sx * 0.492, PLQ_Y + 0.060, PLQ_Z + 0.128), 0.023, M.gold, segments=8, rings=5)
    C.bead(f"plaque_stud_bottom_{sx}", (sx * 0.492, PLQ_Y + 0.060, PLQ_Z - 0.128), 0.023, M.gold, segments=8, rings=5)

# ===========================================================================
# 11. REAR DELIVERY RACK with cakes, candy boxes and macarons
# ===========================================================================
B.set_collection("12_Delivery_Rack")
RACK_TOP = 1.115
for k, yy in enumerate((-1.735, -1.825, -1.915, -2.005, -2.095, -2.165)):
    B.box(f"rack_floor_slat_{k}", (0, yy, 1.082), (1.66, 0.074, 0.066), M.choco, bevel=0.022, segments=1)
for sx in (-1, 1):
    B.beam(f"rack_side_stile_{sx}", (sx * 0.56, -1.70, 1.00), (sx * 0.56, -2.20, 1.00), 0.085, 0.09, M.cocoa, bevel=0.02, segments=1)
    B.box(f"rack_rear_wing_{sx}", (sx * 0.80, -1.95, 1.075), (0.055, 0.44, 0.12), M.choco, bevel=0.025, segments=2)
    # gallery rail: candy-cane posts and rolled brass top rail ending in curls
    B.tube(f"rack_rail_post_front_{sx}", [(sx * 0.79, -1.735, 1.10), (sx * 0.79, -1.735, 1.30), (sx * 0.79, -1.74, 1.43)], 0.030, 8, M.brass, smooth=True)
    C.bead(f"rack_post_ball_{sx}", (sx * 0.79, -1.735, 1.475), 0.048, M.gold, segments=12, rings=7)
    rail = [(sx * 0.79, -1.735, 1.43), (sx * 0.80, -1.82, 1.44), (sx * 0.805, -1.95, 1.445), (sx * 0.80, -2.08, 1.44), (sx * 0.79, -2.145, 1.43), (sx * 0.77, -2.19, 1.465), (sx * 0.74, -2.20, 1.505), (sx * 0.715, -2.175, 1.495), (sx * 0.71, -2.155, 1.46), (sx * 0.735, -2.153, 1.44)]
    B.tube(f"rack_gallery_rail_{sx}", C.catmull(rail, 5), 0.027, 8, M.gold, smooth=True)
    for yy in (-1.84, -1.96, -2.08):
        B.tube(f"rack_rail_baluster_{sx}_{yy}", [(sx * 0.80, yy, 1.105), (sx * 0.802, yy, 1.22), (sx * 0.80, yy, 1.30), (sx * 0.802, yy, 1.37), (sx * 0.80, yy, 1.44)], [0.026, 0.036, 0.026, 0.036, 0.024], 8, M.cane, smooth=True)
# porcelain cake pedestal
B.lathe("rack_cake_pedestal", [(0.0, 0.0), (0.205, 0.0), (0.235, 0.030), (0.120, 0.062), (0.070, 0.075), (0.065, 0.125), (0.14, 0.150), (0.325, 0.172), (0.335, 0.194), (0.320, 0.208), (0.0, 0.208)], 28, M.porcelain, center=(0, -1.965, RACK_TOP), smooth=True)
B.ring_torus("rack_cake_pedestal_gold_band", (0, -1.965, RACK_TOP + 0.180), 0.325, 0.014, M.gold, segments=28, sides=7)
C.layer_cake(M, "delivery_hero_cake", (0, -1.965, RACK_TOP + 0.208), r=0.235, height=0.285, icing=M.rose, stripe=M.cream)

# left stack: two ribboned hatboxes
def hatbox(name, x, y, z, r, h, body, lid, ribbons=True):
    B.lathe(name + "_body", [(0.0, 0.0), (r * 0.96, 0.0), (r * 0.99, h * 0.10), (r, h * 0.88), (r * 1.03, h * 0.92), (0.0, h * 0.92)], 24, body, center=(x, y, z), radial_fn=lambda a, j, zz: 1.0 + 0.012 * math.cos(18 * a), smooth=True)
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.045, 0.0), (r * 1.065, 0.022), (r * 1.03, 0.050), (r * 0.82, 0.068), (r * 0.30, 0.080), (0.0, 0.085)], 24, lid, center=(x, y, z + h * 0.86), smooth=True)
    if ribbons:
        B.ring_torus(name + "_ribbon_band", (x, y, z + h * 0.57), r + 0.010, 0.022, M.gold, segments=24, sides=8)
        for sx in (-1, 1):
            B.ring_torus(name + "_bow_loop", (x + sx * r * 0.26, y, z + h * 0.86 + 0.115), r * 0.25, 0.020, M.gold_hi, segments=16, sides=7, axis="X")
        C.bead(name + "_bow_knot", (x, y, z + h * 0.86 + 0.112), 0.040, M.gold_hi, segments=10, rings=6)


hatbox("hatbox_lower_left", -0.50, -1.945, RACK_TOP, 0.175, 0.215, M.mint, M.cream)
hatbox("hatbox_upper_left", -0.50, -1.945, RACK_TOP + 0.215 + 0.085, 0.132, 0.155, M.lilac, M.porcelain)
# right: open chocolate confectionery tray lined with icing and six pastel macarons
B.box("macaron_tray_base", (0.50, -1.945, RACK_TOP + 0.025), (0.37, 0.32, 0.05), M.choco, bevel=0.022, segments=2)
for sx in (-1, 1):
    B.box(f"macaron_tray_side_x{sx}", (0.50 + sx * 0.172, -1.945, RACK_TOP + 0.085), (0.028, 0.33, 0.115), M.cocoa, bevel=0.022, segments=2)
    B.box(f"macaron_tray_side_y{sx}", (0.50, -1.945 + sx * 0.155, RACK_TOP + 0.085), (0.345, 0.028, 0.115), M.cocoa, bevel=0.022, segments=2)
B.box("macaron_tray_liner", (0.50, -1.945, RACK_TOP + 0.062), (0.33, 0.285, 0.028), M.cream, bevel=0.02, segments=2)
mac_specs = [(-1, -1, M.rose), (0, -1, M.mint), (1, -1, M.lilac), (-1, 1, M.mint), (0, 1, M.lilac), (1, 1, M.rose)]
for k, (ix, iy, mat) in enumerate(mac_specs):
    C.macaron(f"tray_macaron_{k}", (0.50 + ix * 0.100, -1.945 + iy * 0.068, RACK_TOP + 0.062 + 0.062), 0.062, mat, M.cream, seg=16, h=0.05)
# tiny gold price-card tucked into the tray
B.box("tray_price_card", (0.50, -1.790, RACK_TOP + 0.170), (0.16, 0.014, 0.085), M.gold, rot=(-0.25, 0, 0), bevel=0.008, segments=1)

# ===========================================================================
# 12. REAR PRETZEL MEDALLION (cookie decoration facing -Y)
# ===========================================================================
B.set_collection("13_Pretzel_Medallion")
REAR_FACE_Y = CY - RY + 0.004
C.swirl_disc("rear_medallion_base", (0, REAR_FACE_Y - 0.004, 2.035), 0.305, 0.07, (0, -1, 0), M.swirl, M.gold, rim_r=0.040, seg=40)
C.pretzel(M, "rear_pretzel", (0, REAR_FACE_Y - 0.070, 2.030), 0.245, 0.038, M.cookie, normal=(0, -1, 0), thick=0.05)
# piped sugar pearls framing the pretzel medallion
for k in range(16):
    a = TAU * k / 16
    C.bead(f"rear_medallion_pearl_{k}", (math.cos(a) * 0.292, REAR_FACE_Y - 0.985 * 0.07 - 0.006, 2.035 + math.sin(a) * 0.292), 0.036, M.cream, (1, 1, 1), segments=10, rings=6)

# ===========================================================================
# 13. FINISH: stats, editable source, GLB, review plates
# ===========================================================================
VIEWS = [
    {"name": "hero_front34", "pos": (6.9, 7.6, 3.4), "target": (0.0, 0.15, 1.48), "lens": 44, "samples": 40},
    {"name": "rear34", "pos": (-6.2, -7.2, 3.2), "target": (0.0, -0.30, 1.45), "lens": 44, "samples": 36},
    {"name": "side_details", "pos": (8.2, -0.4, 1.95), "target": (0.0, -0.25, 1.55), "lens": 46, "samples": 40},
    {"name": "front_plaque", "pos": (1.6, 4.3, 2.55), "target": (0.0, 0.35, 1.95), "lens": 50, "samples": 40},
]
C.finish(NAME, VIEWS, ground_color=(0.26, 0.24, 0.27), sun_color=(1.0, 0.82, 0.64), sun_energy=3.0, sky=(0.44, 0.40, 0.58), exposure=0.15, ground_z=-0.015)

