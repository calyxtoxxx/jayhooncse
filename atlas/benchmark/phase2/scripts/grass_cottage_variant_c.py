"""Phase2_GrassCottageC - twin-gable thatched timber cottage with asymmetric wing.
A tall left front gable and lower right front gable, both clad in layered straw
thatch with rolled ridges; a low wing extends to the right; a bracketed timber
gallery with turned balusters hangs off the right gable above an eyebrow thatch.
Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_cottage_variant_c.py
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

NAME = "Phase2_GrassCottageC"
ROOT = B.reset(NAME, seed=2233)
L.RNG = random.Random(2203)
bp, fl = B.pbr, B.flat
T = "phase2_grass_variants"

plaster = bp("gvc_warm_plaster", T, "v_plaster_limewash", rough=0.86, normal_strength=0.68, uv_tile=2.2)
oak = bp("gvc_oak", T, "v_oak_heartwood", rough=0.82, normal_strength=0.9, uv_tile=1.5)
stone = bp("gvc_fieldstone", T, "v_fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=2.2)
thatch = bp("gvc_golden_thatch", T, "v_thatch", rough=0.92, normal_strength=1.0, uv_tile=1.6)
iron = fl("gvc_forged_iron", (0.055, 0.06, 0.065), rough=0.42, metal=0.78)
brass = fl("gvc_brass", (0.68, 0.43, 0.14), rough=0.26, metal=0.85)
copper = fl("gvc_copper", (0.25, 0.42, 0.34), rough=0.42, metal=0.68)
glass_warm = fl("gvc_window_glow", (1.0, 0.67, 0.26), rough=0.18, emit_color=(1.0, 0.46, 0.14), emit_strength=3.0)
terracotta = fl("gvc_terracotta", (0.55, 0.22, 0.12), rough=0.78)
soil = fl("gvc_potting_soil", (0.085, 0.058, 0.037), rough=0.96)
leaf = fl("gvc_leaf", (0.18, 0.36, 0.13), rough=0.74)
stem = fl("gvc_stem", (0.20, 0.38, 0.15), rough=0.8)
flower_a = fl("gvc_bloom_poppy", (0.93, 0.22, 0.16), rough=0.62)
flower_b = fl("gvc_bloom_cream", (1.0, 0.86, 0.62), rough=0.64)
flower_c = fl("gvc_bloom_violet", (0.56, 0.36, 0.86), rough=0.6)
L.set_mats(dict(plaster=plaster, oak=oak, door=oak, stone=stone, roofA=thatch, roofB=thatch, roofM=thatch,
                thatch=thatch, iron=iron, brass=brass, copper=copper, glass_warm=glass_warm, glass_upper=glass_warm,
                dark=iron, terracotta=terracotta, soil=soil, leaf=leaf, leaf2=leaf, stem=stem,
                flower_a=flower_a, flower_b=flower_b, flower_c=flower_c, flower_d=flower_b))

FY, BY = 2.72, -2.90
G0 = 0.58
# ====================== 1. Foundation (main + wing) ========================
B.set_collection("C01_Foundation")
L.foundation("foundation_main", -3.22, 1.47, -2.92, 2.74, -4.35, G0, course_h=0.28, block_len=(0.72, 1.20), bevel=0.05)
L.foundation("foundation_wing", 1.43, 4.02, -2.47, 2.37, -4.35, G0, course_h=0.28, block_len=(0.68, 1.08), bevel=0.05)

# ====================== 2. Ground-floor walls ==============================
B.set_collection("C02_Ground_Walls")
# block L (tall gable), x -3.20..-0.55
L.wall_x("L_gf_front", -3.20, -0.55, FY, 0.24, G0, 3.06, [(-2.85, -1.72, 1.08, 2.42), (-1.52, -0.58, 0.68, 2.62)], plaster)
L.wall_x("L_gf_back", -3.20, -0.55, BY, 0.24, G0, 3.06, [(-2.72, -1.60, 1.10, 2.38)], plaster)
L.wall_y("L_gf_left", -2.78, 2.60, -3.20, 0.24, G0, 3.06, [(-0.60, 0.50, 1.08, 2.38)], plaster)
# block R (lower gable), x -0.55..1.45 ; left face shared with L interior, right face shared with wing lower
L.wall_x("R_gf_front", -0.55, 1.45, FY, 0.24, G0, 3.06, [(-0.25, 1.05, 1.06, 2.36)], plaster)
L.wall_x("R_gf_back", -0.55, 1.45, BY, 0.24, G0, 3.06, [(-0.15, 0.95, 1.10, 2.34)], plaster)
L.wall_x("R_uf_front_split", -0.55, 1.45, FY, 0.24, 3.06, 3.06 + 0.001, [], plaster) if False else None
# shared -0.55 wall is interior, keep a thin dark core to close the valley
L.wall_y("R_gf_left_core", -2.78, 2.60, -0.55, 0.20, G0, 5.15, [], plaster)
L.wall_y("R_gf_right", -2.78, 2.60, 1.45, 0.24, G0, 3.06, [], plaster)
# wing W, x 1.45..4.00, front/back y 2.35/-2.45
L.wall_x("W_gf_front", 1.45, 4.00, 2.35, 0.24, G0, 2.85, [(2.18, 3.28, 1.02, 2.12)], plaster)
L.wall_x("W_gf_back", 1.45, 4.00, -2.45, 0.24, G0, 2.85, [(2.32, 3.36, 1.08, 2.12)], plaster)
L.wall_y("W_gf_right", -2.33, 2.23, 4.00, 0.24, G0, 2.85, [(-0.60, 0.50, 1.06, 2.10)], plaster)
# windows & door
L.window("y", FY, -2.85, -1.72, 1.08, 2.42, +1, cols=2, rows=2, glass=glass_warm, name="L_gf_win")
L.window("y", FY, -0.25, 1.05, 1.06, 2.36, +1, cols=3, rows=2, glass=glass_warm, name="R_gf_win")
L.window("y", BY, -2.72, -1.60, 1.10, 2.38, -1, cols=2, rows=2, glass=glass_warm, name="L_gb_win")
L.window("y", BY, -0.15, 0.95, 1.10, 2.34, -1, cols=2, rows=2, glass=glass_warm, name="R_gb_win")
L.window("x", -3.20, -0.60, 0.50, 1.08, 2.38, -1, cols=2, rows=2, glass=glass_warm, name="L_gl_win")
L.window("y", 2.35, 2.18, 3.28, 1.02, 2.12, +1, cols=2, rows=1, glass=glass_warm, name="W_gf_win")
L.window("y", -2.45, 2.32, 3.36, 1.08, 2.12, -1, cols=2, rows=1, glass=glass_warm, name="W_gb_win")
L.window("x", 4.00, -0.60, 0.50, 1.06, 2.10, +1, cols=2, rows=1, glass=glass_warm, name="W_gr_win")
L.door_front("front_door", -1.05, FY, 0.68, 0.94, 1.94, out_dir=1, mat_key="oak", knob_side=1)

# ground floor exposed timber rails and posts (main + wing)
for sx, xx in ((-1, -3.10), (1, 1.35)):
    B.box(f"gf_corner_post{sx}", (xx, FY + 0.03, 1.83), (0.18, 0.15, 2.42), oak, bevel=0.026)
    B.box(f"gf_corner_post_b{sx}", (xx, BY - 0.03, 1.83), (0.18, 0.15, 2.42), oak, bevel=0.026)
for x0, x1 in ((-3.12, 1.37),):
    for sy, yy in ((1, FY), (-1, BY)):
        B.box(f"gf_sill_{sy}", ((x0 + x1) / 2, yy + sy * 0.025, 0.69), (x1 - x0, 0.135, 0.17), oak, bevel=0.025)
        B.box(f"gf_plate_{sy}", ((x0 + x1) / 2, yy + sy * 0.025, 2.985), (x1 - x0 + 0.06, 0.14, 0.18), oak, bevel=0.025)
for sx in (-1, 1):
    for yy, sy in ((2.62, 1), (-2.80, -1)):
        B.box(f"gf_side_post_{sx}_{yy}", (sx * 3.10 if sx < 0 else 1.35, yy, 1.83), (0.18, 0.18, 2.42), oak, bevel=0.026)
# front studs / braces around the openings
B.box("gf_stud_door_l", (-1.60, FY + 0.025, 1.84), (0.16, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_door_r", (-0.50, FY + 0.025, 1.84), (0.16, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_between", (-0.34, FY + 0.025, 1.84), (0.14, 0.14, 2.36), oak, bevel=0.024)
B.box("gf_stud_R_right", (1.24, FY + 0.025, 1.84), (0.15, 0.14, 2.36), oak, bevel=0.024)
B.beam("gf_brace_L_left", (-3.05, FY + 0.09, 1.72), (-2.92, FY + 0.09, 2.86), 0.10, 0.11, oak, bevel=0.02)
B.beam("gf_brace_L_win", (-1.78, FY + 0.09, 0.74), (-1.60, FY + 0.09, 1.02), 0.09, 0.10, oak, bevel=0.02)
B.beam("gf_brace_R_right", (1.28, FY + 0.09, 1.95), (1.10, FY + 0.09, 2.88), 0.10, 0.11, oak, bevel=0.02)
# left side wall timber
for yy in (-2.74, -0.66, 0.58, 2.58):
    B.box(f"gf_left_stud_{yy}", (-3.20 - 0.025, yy, 1.83), (0.14, 0.17, 2.38), oak, bevel=0.024)
for zz in (0.69, 2.985):
    B.box(f"gf_left_rail_{zz}", (-3.20 - 0.025, -0.09, zz), (0.135, 5.34, 0.17), oak, bevel=0.024)
B.beam("gf_left_brace", (-3.28, -2.66, 1.80), (-3.28, -1.95, 2.86), 0.10, 0.11, oak, bevel=0.02)
# wing ground framing
for xx in (1.57, 3.88):
    B.box(f"W_post_{xx}", (xx, 2.38, 1.70), (0.0001 + 0.16, 0.14, 2.14), oak, bevel=0.024) if False else None
for xx in (1.59, 3.88):
    B.box(f"Wfront_post_{xx}", (xx, 2.35 + 0.025, 1.69), (0.16, 0.14, 2.14), oak, bevel=0.024)
    B.box(f"Wback_post_{xx}", (xx, -2.45 - 0.025, 1.69), (0.16, 0.14, 2.14), oak, bevel=0.024)
for sy, yy in ((1, 2.35), (-1, -2.45)):
    B.box(f"W_sill_{sy}", (2.725, yy + sy * 0.025, 0.69), (2.52, 0.13, 0.17), oak, bevel=0.024)
    B.box(f"W_plate_{sy}", (2.725, yy + sy * 0.025, 2.75), (2.58, 0.14, 0.17), oak, bevel=0.024)
    for xx in (2.06, 1.98 if sy < 0 else 2.06, 3.42):
        if xx > 1.6:
            B.box(f"W_stud_{sy}_{xx}", (xx, yy + sy * 0.025, 1.69), (0.135, 0.13, 2.06), oak, bevel=0.022)
    B.beam(f"W_brace_a{sy}", (1.76, yy + sy * 0.09, 2.0), (1.96, yy + sy * 0.09, 2.70), 0.09, 0.10, oak, bevel=0.02)
    B.beam(f"W_brace_b{sy}", (3.88, yy + sy * 0.09, 2.0), (3.66, yy + sy * 0.09, 2.70), 0.09, 0.10, oak, bevel=0.02)
for sx in (-1, 1):
    B.box(f"W_side_plate{sx}", (4.00 + 0.025, -0.05, 2.75), (0.13, 4.64, 0.17), oak, bevel=0.024) if sx > 0 else None
for yy in (-2.28, -0.68, 0.58, 2.18):
    B.box(f"W_right_stud_{yy}", (4.00 + 0.025, yy, 1.69), (0.135, 0.17, 2.08), oak, bevel=0.024)
for zz in (0.69, 2.75):
    B.box(f"W_right_rail_{zz}", (4.00 + 0.025, -0.05, zz), (0.13, 4.6, 0.17), oak, bevel=0.024)

# ====================== 3. Upper walls, gables, windows ====================
B.set_collection("C03_Upper_Gables")
UF0 = 3.06
U1L, RL, EAL, XL = 5.25, 8.75, 5.25, -1.875
U1R, RR, EAR, XR = 5.15, 8.10, 4.80, 0.45
U1W, RW, EAW, XW = 2.85, 4.50, 2.80, 2.725
HALF_L, HALF_R, HALF_W = 1.505, 1.18, 1.455
# L upper walls
L.wall_x("L_uf_front", -3.20, -0.55, FY, 0.24, UF0, U1L, [(-2.72, -1.58, 3.64, 4.90)], plaster)
L.wall_x("L_uf_back", -3.20, -0.55, BY, 0.24, UF0, U1L, [(-2.72, -1.60, 3.68, 4.86)], plaster)
L.wall_y("L_uf_left", -2.78, 2.60, -3.20, 0.24, UF0, U1L, [(-0.30, 0.80, 3.66, 4.84)], plaster)
L.wall_y("L_uf_right_core", -2.78, 2.60, -0.55, 0.22, U1R, U1L, [], plaster)
for sy, yy in ((1, FY), (-1, BY)):
    B.extrude_poly(f"L_gable{sy}", [(-1.32, 0), (1.32, 0), (0, RL - U1L - 0.02)], 0.24, plaster, origin=(XL, yy, U1L), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
    B.extrude_poly(f"R_gable{sy}", [(-0.99, 0), (0.99, 0), (0, RR - U1R - 0.02)], 0.24, plaster, origin=(XR, yy, U1R), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
    B.extrude_poly(f"W_gable{sy}", [(-1.26, 0), (1.26, 0), (0, RW - U1W - 0.02)], 0.24, plaster, origin=(XW, 2.35 if sy > 0 else -2.45, U1W), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
# R and W upper rectangles
L.wall_x("R_uf_front", -0.55, 1.45, FY, 0.24, UF0, U1R, [(0.07, 0.83, 3.68, 5.10)], plaster)
L.wall_x("R_uf_back", -0.55, 1.45, BY, 0.24, UF0, U1R, [(0.02, 0.90, 3.68, 4.84)], plaster)
L.wall_y("R_uf_right", -2.78, 2.60, 1.45, 0.24, UF0, U1R, [(-1.95, -0.85, 3.46, 4.56)], plaster)
L.wall_x("W_uf_front", 1.45, 4.00, 2.35, 0.24, U1W, U1W + 0.001, [], plaster)
L.wall_x("W_uf_back", 1.45, 4.00, -2.45, 0.24, U1W, U1W + 0.001, [], plaster)
# upper windows L
L.window("y", FY, -2.72, -1.58, 3.64, 4.90, +1, cols=2, rows=2, glass=glass_warm, name="L_uf_win")
L.window("y", BY, -2.72, -1.60, 3.68, 4.86, -1, cols=2, rows=2, glass=glass_warm, name="L_ub_win")
L.window("x", -3.20, -0.30, 0.80, 3.66, 4.84, -1, cols=2, rows=2, glass=glass_warm, name="L_ul_win")
L.window("y", BY, 0.02, 0.90, 3.68, 4.84, -1, cols=2, rows=2, glass=glass_warm, name="R_ub_win")
L.window("x", 1.45, -1.95, -0.85, 3.46, 4.56, +1, cols=2, rows=2, glass=glass_warm, name="R_ur_win")
# lit round gable lights + wing vents
L.round_window("y", FY + 0.125, XL, 6.62, 0.34, +1, glass=glass_warm, name="L_gable_oculus")
L.round_window("y", BY - 0.125, XL, 6.66, 0.32, -1, glass=glass_warm, name="L_gable_oculus_b")
L.round_window("y", FY + 0.125, XR, 6.38, 0.30, +1, glass=glass_warm, name="R_gable_oculus")
L.round_window("y", 2.35 + 0.125, XW, 3.55, 0.21, +1, glass=glass_warm, name="W_gable_oculus", spokes=True)
L.round_window("y", -2.45 - 0.125, XW, 3.55, 0.21, -1, glass=glass_warm, name="W_gable_oculus_b", spokes=True)

# balcony / gallery french door in the R gable opening (x .07...83, z 3.68..5.10)
B.board = None
gdx0, gdx1, gdz0, gdz1 = 0.07, 0.83, 3.68, 5.10
gcx, gdm = (gdx0 + gdx1) / 2, (gdz0 + gdz1) / 2
B.box("gallery_door_case_l", (gdx0 - 0.055, FY + 0.045, gdm), (0.13, 0.16, gdz1 - gdz0 + 0.14), oak, bevel=0.028)
B.box("gallery_door_case_r", (gdx1 + 0.055, FY + 0.045, gdm), (0.13, 0.16, gdz1 - gdz0 + 0.14), oak, bevel=0.028)
B.box("gallery_door_case_top", (gcx, FY + 0.055, gdz1 + 0.065), (gdx1 - gdx0 + 0.34, 0.20, 0.16), oak, bevel=0.032)
B.box("gallery_door_core", (gcx, FY - 0.09, gdm), (gdx1 - gdx0 - 0.10, 0.05, gdz1 - gdz0 - 0.06), oak, bevel=0.012)
for k, sx in enumerate((-1, 1)):
    B.box(f"gallery_door_stile{k}", (gcx + sx * 0.24, FY - 0.045, gdm), (0.12, 0.065, gdz1 - gdz0 - 0.07), oak, bevel=0.02)
for k, zz in enumerate((gdz0 + 0.07, gdz0 + 0.72, gdz1 - 0.07)):
    B.box(f"gallery_door_rail{k}", (gcx, FY - 0.045, zz), (gdx1 - gdx0 - 0.16, 0.065, 0.10), oak, bevel=0.018)
# glazed upper lights (2 side-by-side panes) and paneled lower boards
for k, sx in enumerate((-1, 1)):
    B.box(f"gallery_door_glass{k}", (gcx + sx * 0.108, FY - 0.085, gdz0 + 1.11), (0.185, 0.03, 0.56), glass_warm, bevel=0.008)
B.box("gallery_door_mull", (gcx, FY - 0.06, gdz0 + 1.11), (0.05, 0.055, 0.60), oak, bevel=0.011)
B.box("gallery_door_mull_h", (gcx, FY - 0.06, gdz0 + 1.11), (0.62, 0.055, 0.045), oak, bevel=0.011)
for k, sx in enumerate((-1, 1)):
    B.box(f"gallery_door_panel{k}", (gcx + sx * 0.108, FY - 0.07, gdz0 + 0.37), (0.185, 0.04, 0.46), oak, bevel=0.02)
B.ring_torus("gallery_door_handle", (gcx + 0.22, FY - 0.02, gdm), 0.05, 0.014, brass, segments=14, sides=6, axis="Y")

# timber framing on upper storeys / gables
fy = FY + 0.025
# L front upper framing and gable
for xx in (-3.09, -2.80, -1.50, -0.66, -1.875):
    if xx == -1.875:
        continue
    B.box(f"L_uf_stud_{xx}", (xx, fy + 0.01, 4.15), (0.16, 0.135, 2.08), oak, bevel=0.024)
for zz, hh in ((3.16, 0.20), (5.02, 0.20), (4.25, 0.11)):
    B.box(f"L_uf_rail_{zz}", (XL, fy, zz), (2.58, 0.13, hh), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"L_uf_brace_{sx}", (XL + sx * 1.25, fy + 0.03, 3.30), (XL + sx * 0.82, fy + 0.03, 4.20), 0.105, 0.115, oak, bevel=0.022)
    B.beam(f"L_uf_brace_hi_{sx}", (XL + sx * 1.25, fy + 0.03, 4.86), (XL + sx * 0.85, fy + 0.03, 4.28), 0.10, 0.115, oak, bevel=0.022)
# L gable framing
gy = FY + 0.125
B.box("L_gable_tie", (XL, gy, U1L + 0.04), (2.62, 0.15, 0.19), oak, bevel=0.025)
B.box("L_gable_king_lo", (XL, gy, 6.02), (0.15, 0.14, 0.56), oak, bevel=0.024)
B.box("L_gable_king_hi", (XL, gy, 7.32), (0.15, 0.14, 0.74), oak, bevel=0.024)
B.box("L_gable_collar", (XL, gy, 7.18), (1.56, 0.14, 0.16), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"L_gable_rake_brace_{sx}", (XL + sx * 1.22, gy, U1L + 0.15), (XL + sx * 0.62, gy, 7.18), 0.12, 0.13, oak, bevel=0.022)
    B.beam(f"L_gable_king_brace_{sx}", (XL + sx * 0.72, gy, 7.18), (XL + sx * 0.08, gy, 7.72), 0.095, 0.115, oak, bevel=0.02)
# R front framing (upper + gable)
for xx in (-0.42, 1.32, -0.03, 0.95, XR):
    B.box(f"R_uf_stud_{xx}", (xx, fy + 0.01, 4.12), (0.15, 0.13, 2.04), oak, bevel=0.023)
for zz, hh in ((3.16, 0.20), (5.02, 0.18), (4.10, 0.105)):
    B.box(f"R_uf_rail_{zz}", (XR, fy, zz), (1.92, 0.13, hh), oak, bevel=0.023)
for sx in (-1, 1):
    B.beam(f"R_uf_brace_{sx}", (XR + sx * 0.90, fy + 0.03, 3.34), (XR + sx * 0.58, fy + 0.03, 4.07), 0.095, 0.11, oak, bevel=0.02)
B.box("R_gable_tie", (XR, gy, U1R + 0.04), (1.98, 0.15, 0.18), oak, bevel=0.024)
B.box("R_gable_king_lo", (XR, gy, 5.62), (0.14, 0.14, 0.46), oak, bevel=0.022)
B.box("R_gable_king_hi", (XR, gy, 7.02), (0.14, 0.14, 0.72), oak, bevel=0.022)
B.box("R_gable_collar", (XR, gy, 6.88), (1.24, 0.14, 0.15), oak, bevel=0.023)
for sx in (-1, 1):
    B.beam(f"R_gable_rake_brace_{sx}", (XR + sx * 0.92, gy, U1R + 0.14), (XR + sx * 0.50, gy, 6.88), 0.11, 0.125, oak, bevel=0.021)
    B.beam(f"R_gable_king_brace_{sx}", (XR + sx * 0.58, gy, 6.88), (XR + sx * 0.07, gy, 7.38), 0.09, 0.11, oak, bevel=0.02)
# R back upper framing (Sparse) and L back
B.box("R_gable_tie_b", (XR, BY - 0.125, U1R + 0.04), (1.98, 0.14, 0.18), oak, bevel=0.023)
B.box("R_gable_king_b", (XR, BY - 0.125, 6.55), (0.14, 0.13, 1.65), oak, bevel=0.022)
for sx in (-1, 1):
    B.beam(f"R_gable_rake_b{sx}", (XR + sx * 0.93, BY - 0.125, U1R + 0.12), (XR + sx * 0.08, BY - 0.125, 7.42), 0.11, 0.12, oak, bevel=0.02)
B.box("L_gable_tie_b", (XL, BY - 0.125, U1L + 0.04), (2.62, 0.14, 0.18), oak, bevel=0.023)
B.box("L_gable_king_b", (XL, BY - 0.125, 7.08), (0.14, 0.13, 1.22), oak, bevel=0.022)
for sx in (-1, 1):
    B.beam(f"L_gable_rake_b{sx}", (XL + sx * 1.24, BY - 0.125, U1L + 0.12), (XL + sx * 0.08, BY - 0.125, 8.05), 0.11, 0.12, oak, bevel=0.02)
# side walls upper framing
for yy in (-2.74, -0.72, 0.64, 2.56):
    B.box(f"L_ul_stud_{yy}", (-3.20 - 0.025, yy, 4.15), (0.13, 0.17, 2.04), oak, bevel=0.023)
for zz in (3.17, 5.10):
    B.box(f"L_ul_rail_{zz}", (-3.20 - 0.025, -0.09, zz), (0.13, 5.32, 0.19), oak, bevel=0.023)
B.beam("L_ul_brace", (-3.275, -2.68, 3.32), (-3.275, -1.95, 4.18), 0.10, 0.115, oak, bevel=0.02)
# R right side upper framing
for yy in (-2.72, -2.03, -0.77, 0.08, 1.48, 2.52):
    B.box(f"R_ur_stud_{yy}", (1.45 + 0.145, yy, 4.14), (0.13, 0.17, 2.0), oak, bevel=0.023)
for zz in (3.18, 5.02):
    B.box(f"R_ur_rail_{zz}", (1.45 + 0.145, -0.09, zz), (0.13, 5.28, 0.19), oak, bevel=0.023)
B.beam("R_ur_brace_a", (1.60, 0.14, 3.34), (1.60, 0.92, 4.22), 0.10, 0.115, oak, bevel=0.02)
B.beam("R_ur_brace_b", (1.60, 1.42, 3.34), (1.60, 0.98, 4.22), 0.10, 0.115, oak, bevel=0.02)
# wing gable framing
wy = 2.35 + 0.125
for xx in (2.60, 2.86):
    B.beam(f"W_gable_strut_{xx}", (xx, wy, U1W + 0.02), (xx, wy, 3.28 if xx == 2.60 else 3.28), 0.11, 0.115, oak, bevel=0.02)
for sx in (-1, 1):
    B.beam(f"W_gable_rake_f{sx}", (XW + sx * 1.17, 2.35 + 0.135, U1W + 0.12), (XW + sx * 0.08, 2.35 + 0.135, RW - 0.06), 0.115, 0.13, oak, bevel=0.021)
    B.beam(f"W_gable_rake_b{sx}", (XW + sx * 1.17, -2.45 - 0.135, U1W + 0.12), (XW + sx * 0.08, -2.45 - 0.135, RW - 0.06), 0.115, 0.13, oak, bevel=0.021)
B.box("W_gable_tie_f", (XW, wy, U1W + 0.02), (2.40, 0.14, 0.16), oak, bevel=0.022)
B.box("W_gable_tie_b", (XW, -2.45 - 0.125, U1W + 0.02), (2.40, 0.14, 0.16), oak, bevel=0.022)

# ====================== 4. Layered thatch roofs ============================
B.set_collection("C04_Thatch_Roofs")
Y0, Y1 = -3.08, 2.92
def thatch_pair(label, xr, zr, xeL, xeR, ze, half, y0, y1, seed, thick=0.17, row=.43, tl=.68, cpm=1.65):
    rise = zr - ze
    length = math.hypot(half, rise)
    L.thatch_plane(label + "_left", (xeL, (y0 + y1) / 2, ze + 0.02), (0, 1, 0), (half, 0, rise), y1 - y0, length + 0.04, row_step=row, tile_len=tl, mat=thatch, seed=seed, cols_per_m=cpm, thickness=thick)
    L.thatch_plane(label + "_right", (xeR, (y0 + y1) / 2, ze + 0.02), (0, 1, 0), (-half, 0, rise), y1 - y0, length + 0.04, row_step=row, tile_len=tl, mat=thatch, seed=seed + 7, cols_per_m=cpm, thickness=thick)
    # rounded ridge roll with tapered ends and hazel ridge pegs
    pts = [(xr, y0 - 0.02, zr + 0.115 + (0.03 if 2 < i < 13 else 0.0)) for i in range(1, 15)]
    yk = [y0 + 0.02 + (y1 - y0 - 0.04) * i / 12 for i in range(13)]
    pts = [(xr, yy, zr + 0.13) for yy in yk]
    radii = [0.135] + [0.195] * 11 + [0.135]
    B.tube(label + "_ridge_roll", pts, radii, 8, thatch)
    for i, yy in enumerate(yk[2:-1:4]):
        B.box(f"{label}_ridge_ligger_a{i}", (xr, yy, zr + 0.305), (0.060, 0.09, 0.46), oak, bevel=0.018, rot=(0, 0.66, 0))
        B.box(f"{label}_ridge_ligger_b{i}", (xr, yy + 0.06, zr + 0.305), (0.060, 0.09, 0.46), oak, bevel=0.018, rot=(0, -0.66, 0))
    # oak eave rolls / spars along both eaves
    for xe in (xeL, xeR):
        B.tube(f"{label}_eave_spar_{xe}", [(xe, y0, ze + 0.035), (xe, y0 + 0.6, ze + 0.01), (xe, y1 - 0.6, ze + 0.01), (xe, y1, ze + 0.035)], 0.065, 6, oak)

thatch_pair("L_thatch", XL, RL, -3.38, -0.37, EAL, HALF_L, Y0, Y1, 601, thick=0.17, row=.44, tl=.69, cpm=1.35)
thatch_pair("R_thatch", XR, RR, -0.73, 1.63, EAR, HALF_R, Y0, Y1, 621, thick=0.165, row=.42, tl=.66, cpm=1.35)
thatch_pair("W_thatch", XW, RW, 1.27, 4.18, EAW, HALF_W, -2.65, 2.55, 641, thick=0.15, row=.37, tl=.60, cpm=1.40)
# valley roll where the two main roofs meet
B.tube("valley_thatch_roll", [(-0.4806, Y0 - 0.02, 5.60), (-0.4806, -1.0, 5.63), (-0.4806, 1.0, 5.63), (-0.4806, Y1 + 0.02, 5.60)], 0.095, 9, thatch)
# front gable bargeboards (oak) on all three gables
for label, xr, zr, xeL, xeR, ze, yy, th in (("L", XL, RL, -3.38, -0.37, EAL, Y1 - 0.02, 0.13), ("R", XR, RR, -0.73, 1.63, EAR, Y1 - 0.02, 0.125), ("W", XW, RW, 1.27, 4.18, EAW, 2.53, 0.115)):
    for s, xe in ((-1, xeL), (1, xeR)):
        B.beam(f"{label}_barge_{s}", (xe, yy, ze + 0.055), (xr, yy, zr + 0.10), 0.20, th, oak, up=(0, 1, 0), bevel=0.024)
        B.box(f"{label}_barge_pendant_{s}", (xe, yy + 0.01, ze - 0.09), (0.15, th * 0.9, 0.20), oak, bevel=0.04, rot=(0, PI / 4, 0)) if label != "W" else None
# carved apex finials
for label, xr, zr, yy in (("L", XL, RL, Y1 - 0.02), ("R", XR, RR, Y1 - 0.02)):
    B.extrude_poly(f"{label}_apex_finial", [(0, 0), (0.085, 0.18), (0.04, 0.32), (0.125, 0.48), (0.03, 0.43), (0, 0.62), (-0.03, 0.43), (-0.125, 0.48), (-0.04, 0.32), (-0.085, 0.18)], 0.095, oak, origin=(xr, yy, zr + 0.15), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)

# ====================== 5. Timber gallery + eyebrow thatch =================
B.set_collection("C05_Timber_Gallery")
GX0, GX1 = -0.46, 1.36
GYC, GYD = 3.08, 0.72   # deck centre y, depth
GDZ = 3.63
B.box("gallery_deck", ((GX0 + GX1) / 2, GYC, GDZ), (GX1 - GX0, GYD, 0.14), oak, bevel=0.028, segments=1)
B.box("gallery_front_beam", ((GX0 + GX1) / 2, GYC + GYD / 2 - 0.045, GDZ - 0.075), (GX1 - GX0 + 0.10, 0.15, 0.20), oak, bevel=0.03)
for k in range(7):
    xx = GX0 + 0.10 + k * (GX1 - GX0 - 0.20) / 6
    B.box(f"gallery_joist{k}", (xx, GYC, GDZ - 0.10), (0.095, GYD + 0.10, 0.13), oak, bevel=0.022)
# support brackets from wall to outer beam, with curved scroll braces
for k, xx in enumerate((GX0 + 0.09, (GX0 + GX1) / 2, GX1 - 0.09)):
    B.beam(f"gallery_bracket{k}", (xx, FY + 0.03, GDZ - 0.74), (xx, GYC + GYD / 2 - 0.08, GDZ - 0.14), 0.13, 0.14, oak, bevel=0.026)
    B.tube(f"gallery_scroll{k}", [(xx, FY + 0.05, GDZ - 0.26), (xx, FY + 0.20, GDZ - 0.23), (xx, FY + 0.40, GDZ - 0.34), (xx, FY + 0.50, GDZ - 0.52), (xx, FY + 0.44, GDZ - 0.66), (xx, FY + 0.33, GDZ - 0.63)], 0.040, 7, oak)
    B.box(f"gallery_wall_plate{k}", (xx, FY + 0.075, GDZ - 0.46), (0.15, 0.075, 0.70), oak, bevel=0.022)
# railings: posts, top & bottom rails, turned balusters
GYF = GYC + GYD / 2 - 0.06
for xx in (GX0 + 0.06, (GX0 + GX1) / 2, GX1 - 0.06):
    B.box(f"gallery_newel_post_{xx}", (xx, GYF, GDZ + 0.57), (0.115, 0.115, 1.02), oak, bevel=0.024)
    B.sphere_uv(f"gallery_newel_ball_{xx}", (xx, GYF, GDZ + 1.115), (0.075, 0.075, 0.075), oak, segments=12, rings=6)
B.box("gallery_top_rail", ((GX0 + GX1) / 2, GYF, GDZ + 1.095), (GX1 - GX0 + 0.10, 0.12, 0.095), oak, bevel=0.03, segments=1)
B.box("gallery_bottom_rail", ((GX0 + GX1) / 2, GYF, GDZ + 0.155), (GX1 - GX0, 0.085, 0.08), oak, bevel=0.022)
for k in range(12):
    xx = GX0 + 0.135 + k * (GX1 - GX0 - 0.27) / 11
    if abs(xx - (GX0 + GX1) / 2) < 0.06:
        continue
    B.lathe(f"gallery_baluster_f{k}", [(0.034, 0.0), (0.045, 0.07), (0.026, 0.20), (0.052, 0.35), (0.034, 0.50), (0.022, 0.64), (0.034, 0.88)], 6, oak, center=(xx, GYF, GDZ + 0.195), smooth=True)
# side railings at both ends of the gallery
for sx, xx in ((-1, GX0 + 0.06), (1, GX1 - 0.06)):
    B.box(f"gallery_side_top{sx}", (xx, GYC + 0.01, GDZ + 1.095), (0.085, GYD - 0.02, 0.085), oak, bevel=0.026, segments=1)
    B.box(f"gallery_side_bot{sx}", (xx, GYC + 0.01, GDZ + 0.155), (0.08, GYD - 0.02, 0.08), oak, bevel=0.022)
    for k, yy in enumerate((GYF - 0.17, GYF - 0.38)):
        B.lathe(f"gallery_baluster_s{sx}_{k}", [(0.034, 0.0), (0.045, 0.07), (0.026, 0.20), (0.052, 0.35), (0.034, 0.50), (0.022, 0.64), (0.034, 0.88)], 6, oak, center=(xx, yy, GDZ + 0.195), smooth=True)
# small thatch eyebrow canopy over the gallery door
L.thatch_plane("gallery_eyebrow", ((GX0 + GX1) / 2, GYC + GYD / 2 + 0.16, 4.845), (1, 0, 0), (0, -0.78, 0.50), GX1 - GX0 + 0.22, math.hypot(0.78, 0.50) + 0.02, row_step=0.40, tile_len=0.64, mat=thatch, seed=677, cols_per_m=1.7, thickness=0.125)
for k in range(7):
    xx = GX0 - 0.04 + k * (GX1 - GX0 + 0.08) / 6
    B.beam(f"gallery_eyebrow_rafter{k}", (xx, FY + 0.02, 5.20), (xx, GYC + GYD / 2 + 0.21, 4.84), 0.07, 0.095, oak, bevel=0.018)
B.box("gallery_eyebrow_plate", ((GX0 + GX1) / 2, FY + 0.11, 5.20), (GX1 - GX0 + 0.24, 0.12, 0.13), oak, bevel=0.025)
for yy, zz, ww in ((GYC + GYD / 2 + 0.215, 4.825, GX1 - GX0 + 0.24),):
    B.box("gallery_eyebrow_fascia", ((GX0 + GX1) / 2, yy, zz), (ww, 0.085, 0.12), oak, bevel=0.022)

# ====================== 6. Chimney =========================================
B.set_collection("C06_Chimney")
L.chimney("chimney", -1.46, -1.25, 6.05, 8.52, 0.72, 0.66, pot_count=2, pot_radius=0.11, course_step=0.55)
B.box("chimney_plinth_course", (-1.46, -1.25, 7.49), (0.94, 0.88, 0.20), stone, bevel=0.045)

# ====================== 7. Copper gutter on wing ===========================
B.set_collection("C07_Gutter")
L.gutter_y("wing_gutter", -2.60, 2.50, 4.275, 2.785, +1, mat=copper, hangers=6, iron=iron)
sp = [(4.33, 2.52, 2.72), (4.34, 2.55, 2.2), (4.35, 2.56, 1.2), (4.42, 2.66, 0.42), (4.50, 2.78, 0.26)]
B.tube("wing_downspout", sp, 0.05, 9, copper)
for i in range(3):
    B.ring_torus(f"wing_spout_strap{i}", (sp[i][0] + 0.01, sp[i][1] + 0.01, sp[i][2] - 0.1), 0.06, 0.017, iron, segments=14, sides=6)

# ====================== 8. Flower & herb boxes =============================
B.set_collection("C08_Herbs_Flowers")
L.flowerbox("box_L_ground", -2.27, FY + 0.20, 0.915, 1.06, 331, kind="flowers")
L.flowerbox("box_R_shop", 0.40, FY + 0.22, 0.905, 1.22, 332, kind="herbs")
L.flowerbox("box_L_upper", -2.15, FY + 0.10, 3.455, 1.06, 333, kind="flowers")
L.flowerbox("box_wing", 2.73, 2.35 + 0.205, 0.885, 1.04, 334, kind="herbs", depth=0.26)
# trailing pots on the gallery newel posts
for k, xx in enumerate((GX0 + 0.06, GX1 - 0.06)):
    B.lathe(f"gallery_pot{k}", [(0.0, 0.0), (0.09, 0.0), (0.13, 0.05), (0.15, 0.19), (0.16, 0.22), (0.13, 0.22), (0.10, 0.05), (0.0, 0.04)], 12, terracotta, center=(xx, GYF - 0.02, GDZ + 1.085))
    pr = random.Random(4400 + k)
    for bi in range(3):
        a = bi * math.tau / 3 + pr.uniform(-0.25, 0.25) + 0.5
        base = Vector((xx, GYF - 0.02, GDZ + 1.30))
        tip = base + Vector((math.cos(a) * 0.11, pr.uniform(0.02, 0.10), pr.uniform(0.16, 0.26) - (0.28 if bi == 0 else 0.0)))
        B.tube(f"gallery_pot_trail{k}_{bi}", [base, base.lerp(tip, 0.55) + Vector((0, 0.04, 0.04)), tip], [0.012, 0.010, 0.006], 5, stem)
        for li in range(2):
            at = base.lerp(tip, 0.5 + 0.35 * li) + Vector((0, 0.03, 0.02))
            B.sphere_uv(f"gallery_pot_leaf{k}_{bi}_{li}", at + Vector(((-1) ** li * 0.035, 0.02, 0.0)), (0.052, 0.024, 0.032), leaf, segments=6, rings=3)
        if bi < 1:
            L.bloom(f"gallery_pot_bloom{k}_{bi}", tip + Vector((0, 0.03, 0.03)), pr, [flower_a, flower_b, flower_c, flower_a][(k + bi) % 4], flower_b, petals=5, size=0.9, seg=6, rings=3, facing=1)

# ====================== 9. Paving, bench & woodpile ========================
B.set_collection("C09_Paving_Details")
for i, (px, py, ww, dd, aa) in enumerate([(-1.05, 4.42, 0.64, 0.43, 0.04), (-0.38, 4.66, 0.44, 0.36, -0.13), (-1.62, 4.72, 0.43, 0.34, 0.19), (-0.86, 5.02, 0.52, 0.36, 0.06), (-1.38, 5.22, 0.40, 0.32, -0.2)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.062, stone, origin=(px, py, 0.033), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.022)
# rustic oak bench under the right shop window
BX, BY_B = 0.42, FY + 0.55
B.box("bench_seat", (BX, BY_B, 0.48), (1.42, 0.36, 0.085), oak, bevel=0.028, segments=1)
B.box("bench_apron", (BX, BY_B, 0.40), (1.22, 0.09, 0.12), oak, bevel=0.02)
for sx in (-1, 1):
    B.box(f"bench_leg{sx}", (BX + sx * 0.54, BY_B, 0.245), (0.105, 0.31, 0.49), oak, bevel=0.024)
    B.beam(f"bench_strut{sx}", (BX + sx * 0.54, BY_B - 0.11, 0.33), (BX + sx * 0.54, BY_B + 0.11, 0.12), 0.06, 0.07, oak, bevel=0.014)
# terracotta pots with flowering herbs beside the wing
for pi, (px, py) in enumerate(((3.62, 2.82), (1.96, 2.86))):
    B.lathe(f"door_pot{pi}", [(0.0, 0.0), (0.14, 0.0), (0.175, 0.05), (0.215, 0.30), (0.24, 0.335), (0.20, 0.335), (0.165, 0.08), (0.10, 0.04), (0.0, 0.04)], 14, terracotta, center=(px, py, 0.0))
    B.lathe(f"door_pot_soil{pi}", [(0.0, 0.0), (0.195, 0.0), (0.19, 0.02), (0.0, 0.04)], 14, soil, center=(px, py, 0.295))
    pr = random.Random(4500 + pi)
    for bi in range(5):
        a = bi * math.tau / 5 + pr.uniform(-.2, .2)
        base = Vector((px + math.cos(a) * 0.06, py + math.sin(a) * 0.06, 0.33))
        tip = base + Vector((math.cos(a) * pr.uniform(0.05, 0.13), math.sin(a) * pr.uniform(0.05, 0.13), pr.uniform(0.22, 0.36)))
        B.tube(f"door_pot_stem{pi}_{bi}", [base, base.lerp(tip, 0.5), tip], [0.010, 0.008, 0.004], 5, stem)
        B.sphere_uv(f"door_pot_bloom{pi}_{bi}", tip, (0.055, 0.055, 0.05), [flower_a, flower_b, flower_c][(bi + pi) % 3], segments=6, rings=4)
        for li in range(2):
            at = base.lerp(tip, 0.32 + 0.26 * li)
            B.sphere_uv(f"door_pot_leaf{pi}_{bi}_{li}", at + Vector(((-1) ** li * 0.045, 0.02, 0.01)), (0.060, 0.026, 0.032), leaf, segments=6, rings=3)

views = [
    {"name": "hero", "pos": (10.6, 16.8, 7.4), "target": (0.25, 0.35, 4.55), "lens": 42, "samples": 28},
    {"name": "front", "pos": (1.2, 15.6, 4.7), "target": (0.25, 1.0, 4.35), "lens": 45, "samples": 24},
]
L.finish(NAME, views, HERE.parent / "renders")
