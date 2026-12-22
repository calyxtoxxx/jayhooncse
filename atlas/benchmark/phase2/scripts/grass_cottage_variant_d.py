"""Phase2_GrassCottageD - compact herbalist / miller's cottage with a rounded bay tower.
Plaster-and-stone main house with tarred vertical-board upper storey, a faceted
stone-and-board corner bay tower under a banded conical slate roof, squat broad
chimney, striped canvas awning over the shopfront, herb boxes and hanging bundles.
Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_cottage_variant_d.py
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
import bpy
from mathutils import Vector
import atlas_bench as B
import grass_cottage_variant_lib as L
from grass_cottage_variant_lib import PI

NAME = "Phase2_GrassCottageD"
ROOT = B.reset(NAME, seed=2244)
L.RNG = random.Random(2204)
bp, fl = B.pbr, B.flat
T = "phase2_grass_variants"

plaster = bp("gvd_plaster", T, "v_plaster_limewash", rough=0.86, normal_strength=0.66, uv_tile=2.2)
oak = bp("gvd_oak", T, "v_oak_heartwood", rough=0.82, normal_strength=0.9, uv_tile=1.5)
boards = bp("gvd_tarred_boards", T, "v_boards", rough=0.84, normal_strength=0.95, uv_tile=1.35)
stone = bp("gvd_fieldstone", T, "v_fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=2.2)
roofA = bp("gvd_slate_blue", T, "v_slate_weathered", rough=0.78, normal_strength=0.85, uv_tile=1.0)
roofB = bp("gvd_slate_moss", T, "v_slate_moss", rough=0.80, normal_strength=0.85, uv_tile=1.0)
door = oak   # oiled oak leaf (keeps the GLB texture budget under 7 MB)
iron = fl("gvd_forged_iron", (0.055, 0.06, 0.065), rough=0.42, metal=0.78)
brass = fl("gvd_brass", (0.68, 0.43, 0.14), rough=0.26, metal=0.85)
glass_warm = fl("gvd_window_glow", (1.0, 0.64, 0.25), rough=0.18, emit_color=(1.0, 0.44, 0.12), emit_strength=2.4)
terracotta = fl("gvd_terracotta", (0.55, 0.22, 0.12), rough=0.78)
soil = fl("gvd_potting_soil", (0.085, 0.058, 0.037), rough=0.96)
leaf = fl("gvd_leaf", (0.18, 0.36, 0.13), rough=0.74)
stem = fl("gvd_stem", (0.20, 0.38, 0.15), rough=0.8)
flower_a = fl("gvd_bloom_vermilion", (0.90, 0.20, 0.13), rough=0.66)
flower_b = fl("gvd_bloom_cream", (1.0, 0.86, 0.62), rough=0.66)
flower_c = fl("gvd_bloom_marigold", (1.0, 0.66, 0.14), rough=0.6)
L.set_mats(dict(plaster=plaster, oak=oak, door=door, boards=boards, stone=stone, roofA=roofA, roofB=roofB, roofM=roofB,
                thatch=roofB, iron=iron, brass=brass, copper=iron, glass_warm=glass_warm, glass_upper=glass_warm,
                dark=iron, terracotta=terracotta, soil=soil, leaf=leaf, leaf2=leaf, stem=stem,
                flower_a=flower_a, flower_b=flower_b, flower_c=flower_c, flower_d=flower_c))

X0, X1 = -3.05, 1.00
XM = (X0 + X1) / 2
FY, BY = 2.45, -2.55
YM = (FY + BY) / 2
G0, M1, U1, RZ = 0.58, 2.92, 5.00, 7.45
HALF = 2.80
RISE = RZ - U1
TX, TY, TR = 1.86, 1.82, 1.18
TZ0, TZ1, TZAPEX = 5.02, 2.26, 7.28

# ====================== 1. Foundation (house + round tower base) ============
B.set_collection("D01_Foundation")
L.foundation("foundation", X0 - 0.02, X1 + 0.02, BY - 0.02, FY + 0.02, -4.35, G0, course_h=0.29, block_len=(0.48, 0.82), bevel=0.05)
B.lathe("tower_foundation", [(TR + 0.04, -4.35), (TR + 0.045, -3.10), (TR + 0.05, -1.20), (TR + 0.06, 0.02), (TR + 0.115, 0.06), (TR + 0.115, 0.17), (TR + 0.04, 0.22)], 16, stone, center=(TX, TY, 0.0), smooth=True)
# radial footing blocks around the round base
for k in range(16):
    a = (k + 0.5) * math.tau / 16
    n = (math.sin(a), math.cos(a))
    B.box(f"tower_foot_block{k}", (TX + n[0] * (TR + 0.105), TY + n[1] * (TR + 0.105), 0.10), (0.40, 0.20, 0.19), stone, rot=(0, 0, -a), bevel=0.04)

# ====================== 2. Plaster ground storey ===========================
B.set_collection("D02_Ground_Walls")
L.wall_x("gf_front", X0, X1, FY, 0.24, G0, M1, [(-2.78, -1.52, 1.02, 2.22), (-1.53, -0.59, 0.68, 2.62), (-0.32, 0.34, 1.05, 2.15)], plaster)
L.wall_x("gf_back", X0, X1, BY, 0.24, G0, M1, [(-2.55, -1.45, 1.05, 2.25), (-0.25, 0.65, 1.08, 2.25)], plaster)
L.wall_y("gf_left", BY + 0.12, FY - 0.12, X0, 0.24, G0, M1, [(BY + 0.90, BY + 2.10, 1.05, 2.25), (0.35, 1.55, 1.08, 2.25)], plaster)
L.wall_y("gf_right", BY + 0.12, FY - 0.12, X1, 0.24, G0, M1, [(-1.85, -0.75, 1.08, 2.25)], plaster)
L.window("y", FY, -2.78, -1.52, 1.02, 2.22, +1, cols=3, rows=2, glass=glass_warm, name="shop_window")
L.window("y", FY, -0.32, 0.34, 1.05, 2.15, +1, cols=2, rows=2, glass=glass_warm, name="gf_front_right")
L.window("y", BY, -2.55, -1.45, 1.05, 2.25, -1, cols=2, rows=2, glass=glass_warm, name="gb_a")
L.window("y", BY, -0.25, 0.65, 1.08, 2.25, -1, cols=2, rows=2, glass=glass_warm, name="gb_b")
L.window("x", X0, BY + 0.90, BY + 2.10, 1.05, 2.25, -1, cols=2, rows=2, glass=glass_warm, name="gl_a")
L.window("x", X0, 0.35, 1.55, 1.08, 2.25, -1, cols=2, rows=2, glass=glass_warm, name="gl_b")
L.window("x", X1, -1.85, -0.75, 1.08, 2.25, +1, cols=2, rows=2, glass=glass_warm, name="gr_a")
L.door_front("front_door", -1.06, FY, 0.68, 0.94, 1.94, out_dir=1, mat_key="oak", knob_side=1)
# exposed ground-floor oak framing (plaster storey)
for xx, yy, out in ((X0 + 0.10, FY, 1), (X1 - 0.10, FY, 1), (X0 + 0.10, BY, -1), (X1 - 0.10, BY, -1)):
    B.box(f"gf_post_{xx:.2f}_{yy}", (xx, yy + out * 0.025, 1.82), (0.19, 0.15, 2.42), oak, bevel=0.026)
for yy, out in ((FY, 1), (BY, -1)):
    B.box(f"gf_sill_{out}", (XM, yy + out * 0.025, 0.69), (X1 - X0 - 0.12, 0.135, 0.17), oak, bevel=0.025)
    B.box(f"gf_plate_{out}", (XM, yy + out * 0.025, 2.83), (X1 - X0 - 0.06, 0.145, 0.19), oak, bevel=0.026)
    for xx in (-2.88, 0.85):
        B.beam(f"gf_brace_{out}_{xx}", (xx, yy + out * 0.085, 2.24), (xx - (0.28 if xx < 0 else -0.28), yy + out * 0.085, 2.74), 0.10, 0.115, oak, bevel=0.021)
B.box("gf_stud_door_l", (-1.63, FY + 0.025, 1.82), (0.16, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_door_r", (-0.49, FY + 0.025, 1.82), (0.15, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_win_r", (0.45, FY + 0.025, 1.82), (0.15, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_shop_l", (-2.89, FY + 0.025, 1.82), (0.16, 0.14, 2.36), oak, bevel=0.024)
for sx, xx in ((-1, X0 + 0.025), (1, X1 - 0.025)):
    B.box(f"gf_side_plate{sx}", (sx * 0 + xx, YM, 2.83), (0.145, 4.78, 0.19), oak, bevel=0.026)
    B.box(f"gf_side_sill{sx}", (xx, YM, 0.69), (0.135, 4.78, 0.17), oak, bevel=0.025)
    for yy in (BY + 0.10, FY - 0.10, BY + 0.82, 0.25, -0.63, 1.68):
        B.box(f"gf_side_stud_{sx}_{yy}", (xx + sx * 0.03, yy, 1.82), (0.15, 0.19, 2.36), oak, bevel=0.025)
B.beam("gf_left_brace_a", (X0 - 0.09, -2.42, 2.22), (X0 - 0.09, -1.72, 2.73), 0.10, 0.115, oak, bevel=0.021)
B.beam("gf_left_brace_b", (X0 - 0.09, 2.32, 2.22), (X0 - 0.09, 1.68, 2.73), 0.10, 0.115, oak, bevel=0.021)

# ====================== 3. Board-clad upper storey & plaster gables =========
B.set_collection("D03_Board_Upper")
uf_open_front = [(-2.50, -1.32, 3.54, 4.68), (-0.14, 0.62, 3.58, 4.66)]
L.wall_x("uf_front", X0, X1, FY, 0.24, M1, U1, uf_open_front, boards)
L.wall_x("uf_back", X0, X1, BY, 0.24, M1, U1, [(-2.38, -1.28, 3.55, 4.65)], boards)
L.wall_y("uf_left", BY + 0.12, FY - 0.12, X0, 0.24, M1, U1, [(-1.05, 0.10, 3.56, 4.72)], boards)
L.wall_y("uf_right", BY + 0.12, FY - 0.12, X1, 0.24, M1, U1, [(-1.92, -0.72, 3.52, 4.68)], boards)
L.window("y", FY, -2.50, -1.32, 3.54, 4.68, +1, cols=2, rows=2, glass=glass_warm, name="uf_front_a")
L.window("y", FY, -0.14, 0.62, 3.58, 4.66, +1, cols=2, rows=2, glass=glass_warm, name="uf_front_b")
L.window("y", BY, -2.38, -1.28, 3.55, 4.65, -1, cols=2, rows=2, glass=glass_warm, name="ub_a")
L.window("x", X0, -1.05, 0.10, 3.56, 4.72, -1, cols=2, rows=2, glass=glass_warm, name="ul_a")
L.window("x", X1, -1.92, -0.72, 3.52, 4.68, +1, cols=2, rows=2, glass=glass_warm, name="ur_a")
# belt between plaster and boards
for yy, out in ((FY, 1), (BY, -1)):
    B.box(f"belt_{out}", (XM, yy + out * 0.035, M1 + 0.015), (X1 - X0 + 0.12, 0.19, 0.17), oak, bevel=0.028)
for sx, xx in ((-1, X0), (1, X1)):
    B.box(f"belt_side{sx}", (xx + sx * 0.035, YM, M1 + 0.015), (0.19, FY - BY + 0.12, 0.17), oak, bevel=0.028)
# gable triangles (plaster with timber framing)
for sx, xx in ((-1, X0), (1, X1)):
    B.extrude_poly(f"gable_tri{sx}", [(0, 0), (FY - BY, 0), ((FY - BY) / 2, RISE - 0.03)], 0.24, plaster,
                   origin=(xx, FY, U1), U=(0, -1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
# left gable timber framing + lit oculus
gx = X0 - 0.135
B.box("L_gable_tie", (gx, YM, U1 + 0.04), (0.14, FY - BY - 0.10, 0.20), oak, bevel=0.025)
B.box("L_gable_king_lo", (gx, YM, 5.75), (0.14, 0.16, 0.92), oak, bevel=0.024)
B.box("L_gable_king_hi", (gx, YM, 7.08), (0.14, 0.16, 0.70), oak, bevel=0.024)
B.box("L_gable_collar", (gx, YM, 6.72), (0.13, 3.05, 0.17), oak, bevel=0.024)
for s in (-1, 1):
    B.beam(f"L_gable_rake{s}", (gx, YM + s * 2.20, 5.13), (gx, YM + s * 0.10, 6.72), 0.125, 0.14, oak, bevel=0.024)
    B.beam(f"L_gable_strut{s}", (gx, YM + s * 1.48, 6.72), (gx, YM + s * 0.10, 7.30), 0.10, 0.125, oak, bevel=0.021)
    B.box(f"L_gable_stud{s}", (gx, YM + s * 1.98, 5.56), (0.12, 0.16, 0.94), oak, bevel=0.022)
L.round_window("x", gx, YM, 6.20, 0.38, -1, glass=glass_warm, name="L_gable_oculus")
# upper oak framing on front & left side
fy = FY + 0.025
for xx in (X0 + 0.11, X1 - 0.11, -2.63, -1.20, -0.26, 0.74):
    B.box(f"uf_stud_{xx}", (xx, fy + 0.01, 3.97), (0.16, 0.135, 1.98), oak, bevel=0.024)
for zz, hh in ((M1 + 0.10, 0.19), (U1 - 0.09, 0.19), (4.22, 0.105)):
    B.box(f"uf_rail_{zz}", (XM, fy, zz), (X1 - X0 - 0.16, 0.13, hh), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"uf_brace{sx}", (XM + sx * 1.92, fy + 0.03, 3.22), (XM + sx * 1.62, fy + 0.03, 4.15), 0.105, 0.115, oak, bevel=0.022)
# left upper boards framing
for yy in (BY + 0.12, BY + 1.02, -1.15, 0.22, FY - 0.12):
    B.box(f"ul_stud_{yy}", (X0 - 0.025, yy, 3.97), (0.135, 0.17, 1.96), oak, bevel=0.023)
for zz in (M1 + 0.10, U1 - 0.09):
    B.box(f"ul_rail_{zz}", (X0 - 0.025, YM, zz), (0.135, 4.78, 0.19), oak, bevel=0.023)

# ====================== 4. Main slate roof =================================
B.set_collection("D04_Roof")
slope_len = math.hypot(HALF, RISE)
theta_f = math.atan2(-RISE, HALF)
theta_b = math.atan2(-RISE, -HALF)
RW_X, RW_W = 4.46, 0.0
XROOF = -1.025
for s, theta, eave_y in ((1, theta_f, YM + HALF), (-1, theta_b, YM - HALF)):
    B.box(f"roof_deck_{s}", (XROOF, YM + s * HALF / 2, (RZ + U1) / 2 - 0.03), (4.16, slope_len + 0.10, 0.13), oak, rot=(theta, 0, 0), bevel=0.022)
    B.box(f"fascia_{s}", (XROOF, eave_y + s * 0.01, U1 - 0.055), (4.30, 0.10, 0.21), oak, bevel=0.026)
    for k in range(7):
        xx = -3.10 + k * 0.69
        B.beam(f"rafter_tail_{s}_{k}", (xx, eave_y - s * 0.56, U1 + 0.43), (xx, eave_y + s * 0.02, U1 - 0.13), 0.10, 0.145, oak, bevel=0.022)
    up = (0, -s * HALF, RISE)
    L.shingle_plane(f"roof_slope_{s}", (XROOF, eave_y + s * 0.02, U1 + 0.02), (1, 0, 0), up, RW_X - 0.02, slope_len + 0.09, 0.40, 0.415, 0.52, [roofA, roofB], 711 + (s + 1), thickness=0.036, weights=[0.76, 0.24])
    # bargeboards on both gable ends (thickness in X)
    for sx, bx in ((-1, -3.225), (1, 1.175)):
        B.beam(f"bargeboard_{sx}_{s}", (bx, eave_y + s * 0.01, U1 - 0.03), (bx, YM, RZ + 0.16), 0.13, 0.255, oak, bevel=0.026)
        B.box(f"barge_pendant_{sx}_{s}", (bx, eave_y + s * 0.02, U1 - 0.20), (0.12, 0.23, 0.23), oak, bevel=0.05, rot=(PI / 4, 0, 0))
B.box("ridge_beam", (XROOF, YM, RZ - 0.085), (4.40, 0.20, 0.20), oak, bevel=0.034)
rc_prof = [(-0.165, 0.09), (-0.15, 0.20), (0, RZ + 0.24), (0.15, 0.20), (0.165, 0.09)]
for k in range(7):
    xc = -3.21 + (k + 0.5) * 4.37 / 7
    B.extrude_poly(f"ridge_cap{k}", [(YM + y, z + (0.008 if k % 2 else 0)) for y, z in rc_prof], 0.64, roofB, origin=(xc, 0, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02)
# forged iron finials at both ridge ends
for sx, fx in ((-1, -3.24), (1, 1.19)):
    base = (fx, YM, RZ + 0.20)
    B.lathe(f"ridge_finial_cup{sx}", [(0.0, 0.0), (0.095, 0.02), (0.11, 0.10), (0.07, 0.16), (0.045, 0.20), (0.0, 0.22)], 12, iron, center=base)
    B.tube(f"ridge_finial_rod{sx}", [(fx, YM, RZ + 0.38), (fx, YM, RZ + 0.64), (fx, YM, RZ + 0.86)], [0.045, 0.03, 0.013], 7, iron)
    B.tube(f"ridge_finial_scroll{sx}", [(fx, YM, RZ + 0.54), (fx + sx * 0.15, YM, RZ + 0.60), (fx + sx * 0.24, YM, RZ + 0.74), (fx + sx * 0.17, YM, RZ + 0.84), (fx + sx * 0.08, YM, RZ + 0.79)], 0.022, 6, iron)
    B.sphere_uv(f"ridge_finial_knob{sx}", (fx, YM, RZ + 0.69), (0.062, 0.062, 0.062), brass, segments=12, rings=6)

# ====================== 5. Round bay tower =================================
B.set_collection("D05_Round_Tower")
B.lathe("tower_stone_drum", [(TR + 0.01, G0), (TR + 0.03, 0.72), (TR + 0.03, 2.20), (TR + 0.06, TZ1), (TR + 0.06, TZ1 + 0.08)], 16, stone, center=(TX, TY, 0.0), smooth=False)
B.ring_torus("tower_belt_stone", (TX, TY, TZ1 + 0.045), TR + 0.075, 0.085, stone, segments=16, sides=6, axis="Z")
B.lathe("tower_board_drum", [(TR + 0.035, TZ1 + 0.10), (TR + 0.035, 2.46), (TR + 0.01, 2.55), (TR + 0.01, 4.94), (TR + 0.04, 5.0), (TR + 0.04, 5.07)], 16, boards, center=(TX, TY, 0.0), smooth=False)
B.ring_torus("tower_eave_oak", (TX, TY, 5.015), TR + 0.075, 0.075, oak, segments=16, sides=6, axis="Z")
B.ring_torus("tower_base_oak", (TX, TY, 2.42), TR + 0.06, 0.065, oak, segments=16, sides=6, axis="Z")
# conical banded slate roof: six overlapping frusta, alternating tiles
CONE_R0, CONE_ZA = TR + 0.22, TZAPEX
B.lathe("tower_cone_core", [(CONE_R0 - 0.04, TZ0 + 0.08), (0.20, CONE_ZA - 0.08), (0.03, CONE_ZA), (0.0, CONE_ZA + 0.02)], 16, roofB, center=(TX, TY, 0.0), smooth=False)
nbands = 6
for b in range(nbands):
    t0, t1 = b / nbands, (b + 1) / nbands
    r0 = CONE_R0 * (1 - t0) + 0.04 * t0
    r1 = CONE_R0 * (1 - t1) + 0.04 * t1
    z0 = TZ0 + (CONE_ZA - TZ0) * t0
    z1 = TZ0 + (CONE_ZA - TZ0) * t1
    mat = roofA if b % 2 == 0 else roofB
    B.lathe(f"tower_cone_band{b}", [(r0 + 0.09, z0 - 0.035), (r0 + 0.085, z0 + 0.025), (r1 + 0.075, z1 + 0.055), (r1 + 0.02, z1 + 0.035)], 16, mat, center=(TX, TY, 0.0), smooth=False)
# alternating raised slate tabs on the bands for modelled tile relief
for b in range(nbands):
    t0, t1 = b / nbands, (b + 1) / nbands
    tm = (t0 + t1) / 2
    r_m = CONE_R0 * (1 - tm) + 0.04 * tm + 0.095
    z_m = TZ0 + (CONE_ZA - TZ0) * tm
    for k in range(8):
        a = (k + (0.5 if b % 2 else 0.0)) * math.tau / 8
        n = (math.sin(a), math.cos(a))
        B.box(f"tower_cone_tab{b}_{k}", (TX + n[0] * r_m, TY + n[1] * r_m, z_m + 0.03), (0.30, 0.045, 0.20), roofA if b % 2 else roofB, rot=(0.56, 0, -a), bevel=0.018)
# forged weather vane finial
B.lathe("tower_finial_cup", [(0.0, 0.0), (0.12, 0.02), (0.14, 0.10), (0.085, 0.18), (0.05, 0.22), (0.0, 0.24)], 12, iron, center=(TX, TY, CONE_ZA - 0.01))
B.tube("tower_finial_rod", [(TX, TY, CONE_ZA + 0.22), (TX, TY, TZAPEX + 0.38), (TX, TY, TZAPEX + 0.56)], [0.042, 0.028, 0.014], 7, iron)
B.sphere_uv("tower_finial_ball", (TX, TY, TZAPEX + 0.25), (0.07, 0.07, 0.07), brass, segments=12, rings=6)
B.extrude_poly("tower_vane_arrow", [(-0.34, -0.035), (0.20, -0.035), (0.20, -0.085), (0.42, 0.0), (0.20, 0.085), (0.20, 0.035), (-0.34, 0.035), (-0.20, 0.035), (-0.20, 0.12), (-0.38, 0.12), (-0.38, -0.12), (-0.20, -0.12), (-0.20, -0.035)], 0.035, iron, origin=(TX, TY, TZAPEX + 0.44), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.014)


def tower_window(name, ang, z0, z1, w, cols=2, rows=2, glass=None):
    """Applied oriel-style casement on the faceted drum: local tangent frame."""
    glass = glass or glass_warm
    ca, sa = math.cos(ang), math.sin(ang)
    n = (sa, ca)
    t = (ca, -sa)
    rot = (0, 0, -ang)
    rbase = TR + 0.035
    def pt(u, rad, z):
        return (TX + n[0] * (rbase + rad) + t[0] * u, TY + n[1] * (rbase + rad) + t[1] * u, z)
    cx, cy, cz = (z0 + z1) / 2, 0, 0
    # dark framed backing slab, then glazing slightly proud, then projecting casing
    B.box(name + "_backing", pt(0, 0.018, (z0 + z1) / 2), (w + 0.10, 0.075, z1 - z0 + 0.10), oak, rot=rot, bevel=0.022)
    B.box(name + "_glass", pt(0, 0.070, (z0 + z1) / 2), (w - 0.11, 0.032, z1 - z0 - 0.10), glass, rot=rot, bevel=0.008)
    for k, u in enumerate((-(w / 2 + 0.065), w / 2 + 0.065)):
        B.box(f"{name}_case_s{k}", pt(u, 0.085, (z0 + z1) / 2), (0.14, 0.105, z1 - z0 + 0.24), oak, rot=rot, bevel=0.026)
    B.box(name + "_lintel", pt(0, 0.092, z1 + 0.095), (w + 0.35, 0.13, 0.16), oak, rot=rot, bevel=0.028)
    B.box(name + "_hood", pt(0, 0.16, z1 + 0.20), (w + 0.50, 0.24, 0.075), oak, rot=rot, bevel=0.024)
    for k in range(1, cols):
        B.box(f"{name}_mv{k}", pt(-w / 2 + w * k / cols, 0.095, (z0 + z1) / 2), (0.052, 0.058, z1 - z0 - 0.06), oak, rot=rot, bevel=0.011)
    for k in range(1, rows):
        B.box(f"{name}_mh{k}", pt(0, 0.095, z0 + (z1 - z0) * k / rows), (w - 0.06, 0.058, 0.052), oak, rot=rot, bevel=0.011)
    B.box(name + "_sill", pt(0, 0.10, z0 - 0.075), (w + 0.38, 0.36, 0.115), stone, rot=rot, bevel=0.032)
    B.box(name + "_sill_lip", pt(0, 0.255, z0 - 0.10), (w + 0.32, 0.07, 0.075), stone, rot=rot, bevel=0.022)


tower_window("tower_gf_win", 0.0, 1.02, 1.98, 1.16, cols=3, rows=2, glass=glass_warm)
tower_window("tower_gf_win_r", math.radians(60), 1.08, 1.96, 0.64, cols=1, rows=2, glass=glass_warm)
tower_window("tower_uf_win", 0.0, 3.02, 4.46, 1.02, cols=2, rows=2, glass=glass_warm)
tower_window("tower_uf_win_r", math.radians(60), 3.16, 4.38, 0.66, cols=1, rows=2, glass=glass_warm)
# oak corner battens on the board drum (between window bays)
for ang in (math.radians(34), math.radians(-34), math.radians(100), math.radians(150), math.radians(210), math.radians(260), math.radians(310)):
    n = (math.sin(ang), math.cos(ang))
    B.box(f"tower_batten_{int(math.degrees(ang))}", (TX + n[0] * (TR + 0.035), TY + n[1] * (TR + 0.035), 3.72), (0.12, 0.07, 2.42), oak, rot=(0, 0, -ang), bevel=0.02)

# ====================== 6. Squat broad chimney =============================
B.set_collection("D06_Chimney")
L.chimney("squat_chimney", -2.04, 1.02, 5.55, 7.24, 0.96, 0.86, pot_count=3, pot_radius=0.115, course_step=0.46)
B.box("chimney_flash", (-2.04, 1.02, 6.44), (1.10, 1.00, 0.10), iron, bevel=0.025)

# ====================== 7. Striped canvas awning over the shopfront ========
B.set_collection("D07_Awning")
AW_X0, AW_W, AW_N = -2.99, 0.24, 7
AW_C = AW_X0 + AW_W * AW_N / 2
AW_Y0, AW_Z0 = FY + 0.035, 2.565     # wall end
AW_Y1, AW_Z1 = FY + 0.93, 2.02       # outer end
AW_LEN = math.hypot(AW_Y1 - AW_Y0, AW_Z0 - AW_Z1)
AW_ANG = math.atan2(-(AW_Z0 - AW_Z1), AW_Y1 - AW_Y0)
AW_CY, AW_CZ = (AW_Y0 + AW_Y1) / 2, (AW_Z0 + AW_Z1) / 2
for k in range(AW_N):
    xx = AW_X0 + (k + 0.5) * AW_W
    B.box(f"awning_strip{k}", (xx, AW_CY, AW_CZ), (AW_W + 0.003, AW_LEN, 0.028), flower_a if k % 2 == 0 else flower_b, rot=(AW_ANG, 0, 0), bevel=0.012, segments=1)
    # scalloped hanging valance at the outer edge
    B.box(f"awning_valance{k}", (xx, AW_Y1, AW_Z1 - 0.085), (AW_W + 0.003, 0.028, 0.19), flower_a if k % 2 == 0 else flower_b, bevel=0.035, segments=2)
    B.sphere_uv(f"awning_tassel{k}", (xx, AW_Y1, AW_Z1 - 0.185), (0.032, 0.032, 0.045), flower_c if k % 2 else flower_a, segments=8, rings=5)
B.box("awning_front_rod", (AW_C, AW_Y1, AW_Z1 - 0.006), (AW_W * AW_N + 0.12, 0.05, 0.05), oak, bevel=0.02)
B.box("awning_wall_rod", (AW_C, AW_Y0, AW_Z0 + 0.02), (AW_W * AW_N + 0.10, 0.055, 0.055), oak, bevel=0.02)
for sx, xx in ((-1, AW_X0 - 0.03), (1, AW_X0 + AW_W * AW_N + 0.03)):
    B.tube(f"awning_iron_arm{sx}", [(xx, FY + 0.03, AW_Z0 - 0.40), (xx, FY + 0.10, AW_Z0 - 0.14), (xx, FY + 0.36, AW_Z0 - 0.11), (xx, AW_Y1 - 0.04, AW_Z1 - 0.04), (xx, AW_Y1, AW_Z1 - 0.10)], [0.03, 0.032, 0.03, 0.03, 0.026], 7, iron)
    B.tube(f"awning_iron_scroll{sx}", [(xx, FY + 0.04, AW_Z0 - 0.14), (xx, FY + 0.16, AW_Z0 - 0.0), (xx, FY + 0.28, AW_Z0 - 0.04), (xx, FY + 0.30, AW_Z0 - 0.14), (xx, FY + 0.23, AW_Z0 - 0.17)], 0.022, 6, iron)
# front support bar ends
for sx, xx in ((-1, AW_X0 - 0.03), (1, AW_X0 + AW_W * AW_N + 0.03)):
    B.tube(f"awning_front_drop{sx}", [(xx, AW_Y1, AW_Z1 - 0.02), (xx, AW_Y1, AW_Z1 - 0.32)], 0.026, 7, iron)
# hanging herb bundles drying from iron hooks under the awning front rod
for hb, hx in enumerate((-2.72, -2.30, -1.86)):
    hy, hz = AW_Y1 - 0.18, AW_Z1 - 0.30
    B.tube(f"herb_hook{hb}", [(hx, AW_Y1 - 0.02, AW_Z1 - 0.04), (hx, AW_Y1 - 0.08, hz + 0.16), (hx, AW_Y1 - 0.18, hz + 0.18), (hx, AW_Y1 - 0.22, hz + 0.10)], 0.017, 6, iron)
    B.tube(f"herb_twine{hb}", [(hx, hy, hz + 0.16), (hx, hy, hz + 0.02)], 0.022, 6, oak)
    for bi in range(4):
        a = bi * math.tau / 4 + hb * 0.4
        base = Vector((hx + math.cos(a) * 0.02, hy + math.sin(a) * 0.02, hz + 0.03))
        tip = base + Vector((math.cos(a) * 0.075, math.sin(a) * 0.075, -0.30))
        B.tube(f"herb_stem{hb}_{bi}", [base, base.lerp(tip, 0.5), tip], [0.010, 0.009, 0.005], 5, stem)
        for li in range(3):
            at = base.lerp(tip, 0.35 + 0.26 * li)
            side = -1 if (li + bi) % 2 else 1
            B.sphere_uv(f"herb_leaf{hb}_{bi}_{li}", at + Vector((side * 0.035, 0.015, 0.0)), (0.036, 0.030, 0.058), leaf, segments=5, rings=3)
    L.bloom(f"herb_bud{hb}", Vector((hx, hy, hz - 0.26)), random.Random(600 + hb), flower_c, flower_a, petals=4, size=0.72, seg=5, rings=3, facing=1)

# ====================== 8. Gutters & downspout =============================
B.set_collection("D08_Gutters")
L.gutter_x("gutter_front", -3.19, 1.14, YM + HALF + 0.055, U1 - 0.095, +1, mat=iron, hangers=7, iron=iron)
L.gutter_x("gutter_back", -3.19, 1.14, YM - HALF - 0.055, U1 - 0.095, -1, mat=iron, hangers=7, iron=iron)
sp = [(-3.11, YM + HALF + 0.10, U1 - 0.10), (-3.12, YM + HALF + 0.12, 4.30), (-3.13, YM + HALF + 0.12, 3.0), (-3.14, YM + HALF + 0.12, 1.25), (-3.26, YM + HALF + 0.24, 0.42), (-3.34, YM + HALF + 0.36, 0.27)]
B.tube("front_downspout", sp, 0.052, 9, iron)
for i in (1, 2, 3):
    B.ring_torus(f"downspout_strap{i}", (sp[i][0], sp[i][1], sp[i][2]), 0.062, 0.017, brass, segments=14, sides=6)

# ====================== 9. Herb & flower boxes =============================
B.set_collection("D09_Herbs_Flowers")
L.flowerbox("box_shop", -2.15, FY + 0.205, 0.895, 1.16, 341, kind="herbs", depth=0.27)
L.flowerbox("box_upper_a", -1.91, FY + 0.105, 3.365, 1.08, 342, kind="flowers", depth=0.26)
L.flowerbox("box_upper_b", 0.24, FY + 0.105, 3.405, 0.68, 343, kind="herbs", depth=0.25)
# tower bay window boxes following the tangent frames
def tower_box(name, ang, width, z, seed, kind="herbs"):
    r = random.Random(seed)
    sa, ca = math.sin(ang), math.cos(ang)
    n, t = (sa, ca), (ca, -sa)
    rot = (0, 0, -ang)
    def pt(u, rad, zz):
        return (TX + n[0] * (TR + 0.035 + rad) + t[0] * u, TY + n[1] * (TR + 0.035 + rad) + t[1] * u, zz)
    r0 = 0.36
    B.box(name + "_trough", pt(0, r0 + 0.10, z), (width, 0.27, 0.115 + 0.115), oak, rot=rot, bevel=0.032, segments=1)
    B.box(name + "_soil", pt(0, r0 + 0.11, z + 0.12), (width - 0.09, 0.19, 0.032), soil, rot=rot, bevel=0.01)
    for sx in (-1, 1):
        B.beam(name + f"_brk{sx}", tuple(pt(sx * width * 0.34, 0.10, z - 0.33)), tuple(pt(sx * width * 0.34, r0 + 0.20, z - 0.10)), 0.06, 0.06, oak, bevel=0.014)
    nb = max(4, int(width / 0.20))
    for k in range(nb):
        u = (k - (nb - 1) / 2) * (width - 0.20) / max(1, nb - 1) + r.uniform(-0.025, 0.025)
        base = Vector(pt(u, r0 + 0.10 + r.uniform(-0.03, 0.03), z + 0.14))
        tip = base + Vector((n[0] * r.uniform(0.02, 0.08) + t[0] * r.uniform(-0.05, 0.05), n[1] * r.uniform(0.02, 0.08) + t[1] * r.uniform(-0.05, 0.05), r.uniform(0.20, 0.33)))
        B.tube(f"{name}_stem{k}", [base, base.lerp(tip, 0.55), tip], [0.012, 0.009, 0.006], 5, stem)
        for li in range(2):
            at = base.lerp(tip, 0.32 + 0.24 * li)
            B.sphere_uv(f"{name}_leaf{k}_{li}", at + Vector((t[0] * (-1) ** li * 0.05 + n[0] * 0.015, t[1] * (-1) ** li * 0.05 + n[1] * 0.015, 0.008)), (0.058, 0.030, 0.034), leaf, segments=6, rings=3)
        if kind == "flowers":
            L.bloom(f"{name}_bloom{k}", tip, r, [flower_b, flower_c, flower_a, flower_b][(k + seed) % 4], flower_c, petals=5, size=0.98, seg=6, rings=3, facing=1)
        else:
            B.sphere_uv(f"{name}_bud{k}", tip, (0.032, 0.030, 0.058), [flower_c, flower_a, flower_b][(k + seed) % 3], segments=6, rings=3)

tower_box("tower_gf_box", 0.0, 0.98, 0.86, 351, kind="herbs")
tower_box("tower_uf_box", 0.0, 0.90, 2.87, 352, kind="flowers")
tower_box("tower_uf_box_r", math.radians(60), 0.62, 3.01, 353, kind="flowers")
# terracotta pots flanking the step
for pi, (px, py) in enumerate(((-0.22, FY + 0.42), (-1.92, FY + 0.58))):
    B.lathe(f"door_pot{pi}", [(0.0, 0.0), (0.14, 0.0), (0.18, 0.05), (0.22, 0.31), (0.245, 0.345), (0.20, 0.345), (0.165, 0.08), (0.10, 0.04), (0.0, 0.04)], 14, terracotta, center=(px, py, 0.0))
    B.lathe(f"door_pot_soil{pi}", [(0.0, 0.0), (0.195, 0.0), (0.19, 0.02), (0.0, 0.04)], 14, soil, center=(px, py, 0.30))
    pr = random.Random(4600 + pi)
    for bi in range(5):
        a = bi * math.tau / 5 + pr.uniform(-.2, .2)
        base = Vector((px + math.cos(a) * 0.06, py + math.sin(a) * 0.06, 0.335))
        tip = base + Vector((math.cos(a) * pr.uniform(0.05, 0.13), math.sin(a) * pr.uniform(0.05, 0.13), pr.uniform(0.22, 0.36)))
        B.tube(f"door_pot_stem{pi}_{bi}", [base, base.lerp(tip, 0.5), tip], [0.010, 0.008, 0.004], 5, stem)
        if pi == 0:
            B.sphere_uv(f"door_pot_bloom{pi}_{bi}", tip, (0.058, 0.058, 0.052), [flower_a, flower_b, flower_c][(bi + pi) % 3], segments=6, rings=3)
        else:
            B.sphere_uv(f"door_pot_spike{pi}_{bi}", tip + Vector((0, 0, -0.01)), (0.026, 0.026, 0.09), flower_c, segments=6, rings=3)
        for li in range(2):
            at = base.lerp(tip, 0.32 + 0.26 * li)
            B.sphere_uv(f"door_pot_leaf{pi}_{bi}_{li}", at + Vector(((-1) ** li * 0.045, 0.02, 0.01)), (0.062, 0.028, 0.032), leaf, segments=5, rings=3)

# ====================== 10. Paving & hanging shop lantern ==================
B.set_collection("D10_Paving_Lantern")
for i, (px, py, ww, dd, aa) in enumerate([(-1.06, 4.16, 0.64, 0.42, 0.04), (-0.42, 4.38, 0.42, 0.34, -0.14), (-1.66, 4.46, 0.42, 0.33, 0.2), (-1.03, 4.74, 0.50, 0.34, 0.07), (-1.58, 4.96, 0.38, 0.31, -0.22)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.06, stone, origin=(px, py, 0.032), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.022)
# wrought iron bracket lantern between the door and the tower bay
lx, ly, lz = 0.77, FY + 0.48, 2.22
B.beam("lantern_arm", (0.77, FY + 0.02, 2.68), (lx, ly, 2.72), 0.04, 0.05, iron, bevel=0.011)
B.tube("lantern_scroll", [(0.77, FY + 0.03, 2.38), (0.79, FY + 0.13, 2.30), (0.82, FY + 0.28, 2.36), (lx, ly - 0.02, 2.52), (lx, ly, 2.62)], 0.021, 6, iron)
B.tube("lantern_chain", [(lx, ly, 2.72), (lx, ly, lz + 0.22)], 0.016, 6, iron)
B.lathe("lantern_cap", [(0.17, 0.0), (0.13, 0.05), (0.05, 0.095), (0.025, 0.16)], 10, iron, center=(lx, ly, lz + 0.12), smooth=False)
B.lathe("lantern_glass", [(0.075, 0.015), (0.12, 0.045), (0.12, 0.19), (0.075, 0.22)], 6, glass_warm, center=(lx, ly, lz - 0.13), smooth=False)
B.lathe("lantern_base", [(0.015, 0.0), (0.11, 0.022), (0.125, 0.06), (0.10, 0.075)], 6, iron, center=(lx, ly, lz - 0.215), smooth=False)

views = [
    {"name": "hero", "pos": (11.8, 15.2, 6.4), "target": (0.1, 0.35, 3.95), "lens": 42, "samples": 28},
    {"name": "front", "pos": (-1.2, 13.8, 4.5), "target": (-0.1, 1.0, 3.75), "lens": 46, "samples": 24},
]
L.finish(NAME, views, HERE.parent / "renders")
