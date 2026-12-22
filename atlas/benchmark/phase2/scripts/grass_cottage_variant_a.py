"""Phase2_GrassCottageA - classic storybook plaster-and-oak cottage.
Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_cottage_variant_a.py
"""
from __future__ import annotations
import math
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

NAME = "Phase2_GrassCottageA"
ROOT = B.reset(NAME, seed=2211)
L.RNG = __import__("random").Random(2201)
bp, fl = B.pbr, B.flat
T = "phase2_grass_variants"

plaster = bp("gva_plaster", T, "v_plaster_limewash", rough=0.86, normal_strength=0.65, uv_tile=2.2)
oak = bp("gva_oak", T, "v_oak_heartwood", rough=0.82, normal_strength=0.9, uv_tile=1.5)
door = bp("gva_ruby_door", T, "v_door_ruby_oak", rough=0.62, normal_strength=0.8, uv_tile=1.2)
stone = bp("gva_fieldstone", T, "v_fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=2.3)
roofA = bp("gva_slate_blue", T, "v_slate_weathered", rough=0.78, normal_strength=0.85, uv_tile=1.0)
roofB = bp("gva_slate_moss", T, "v_slate_moss", rough=0.80, normal_strength=0.85, uv_tile=1.0)
iron = fl("gva_forged_iron", (0.055, 0.06, 0.065), rough=0.42, metal=0.78)
brass = fl("gva_brass", (0.68, 0.43, 0.14), rough=0.26, metal=0.85)
copper = fl("gva_copper", (0.25, 0.42, 0.34), rough=0.42, metal=0.68)
glass_warm = fl("gva_window_glow", (1.0, 0.67, 0.26), rough=0.18, emit_color=(1.0, 0.46, 0.14), emit_strength=3.2)
terracotta = fl("gva_terracotta", (0.55, 0.22, 0.12), rough=0.78)
soil = fl("gva_potting_soil", (0.085, 0.058, 0.037), rough=0.96)
leaf = fl("gva_leaf", (0.19, 0.36, 0.13), rough=0.74)
stem = fl("gva_stem", (0.20, 0.38, 0.15), rough=0.8)
flower_a = fl("gva_bloom_coral", (0.92, 0.30, 0.28), rough=0.62)
flower_b = fl("gva_bloom_cream", (1.0, 0.86, 0.62), rough=0.64)
flower_c = fl("gva_bloom_gold", (1.0, 0.68, 0.16), rough=0.6)
L.set_mats(dict(plaster=plaster, oak=oak, door=door, stone=stone, roofA=roofA, roofB=roofB, roofM=roofB,
                thatch=roofB, iron=iron, brass=brass, copper=copper, glass_warm=glass_warm, glass_upper=glass_warm,
                dark=iron, terracotta=terracotta, soil=soil, leaf=leaf, leaf2=leaf, stem=stem,
                flower_a=flower_a, flower_b=flower_b, flower_c=flower_c, flower_d=flower_c))

# ============================ 1. Foundation ================================
B.set_collection("A01_Foundation")
L.foundation("foundation", -3.24, 3.24, -2.84, 2.84, -4.35, 0.62, course_h=0.29, block_len=(0.36, 0.62))

# ============================ 2. Ground storey =============================
B.set_collection("A02_Ground_Walls")
G0, G1 = 0.62, 3.06
SX, FY, BY = 3.25, 2.82, -2.82
front_open = [(-2.52, -1.14, 0.98, 2.46), (1.025, 2.075, 0.70, 2.74), (2.40, 3.00, 1.18, 2.36)]
back_open = [(-2.25, -1.05, 1.16, 2.36), (0.65, 1.85, 1.44, 2.46)]
left_open = [(-0.45, 0.75, 1.16, 2.40)]
right_open = [(0.25, 1.45, 1.22, 2.40)]
L.wall_x("gf_front", -SX, SX, FY, 0.24, G0, G1, front_open, plaster)
L.wall_x("gf_back", -SX, SX, BY, 0.24, G0, G1, back_open, plaster)
L.wall_y("gf_left", -2.72, 2.72, -SX, 0.24, G0, G1, left_open, plaster)
L.wall_y("gf_right", -2.72, 2.72, SX, 0.24, G0, G1, right_open, plaster)
L.window("y", FY, -2.52, -1.14, 0.98, 2.46, +1, cols=3, rows=2, glass=glass_warm, name="gf_left_win")
L.window("y", FY, 2.40, 3.00, 1.18, 2.36, +1, cols=1, rows=2, glass=glass_warm, name="gf_right_win")
L.window("y", BY, -2.25, -1.05, 1.16, 2.36, -1, cols=2, rows=2, glass=glass_warm, name="gb_a")
L.window("y", BY, 0.65, 1.85, 1.44, 2.46, -1, cols=2, rows=2, glass=glass_warm, name="gb_b")
L.window("x", -SX, -0.45, 0.75, 1.16, 2.40, -1, cols=2, rows=2, glass=glass_warm, name="gl_a")
L.window("x", SX, 0.25, 1.45, 1.22, 2.40, +1, cols=2, rows=2, glass=glass_warm, name="gr_a")
# exposed ground-floor oak frame: sills, corner posts, braces, rails
for sy, yy, out in ((1, FY, 1), (-1, BY, -1)):
    B.box(f"gf_sill_{sy}", (0, yy + out * 0.015, 0.70), (6.35, 0.135, 0.18), oak, bevel=0.025)
    B.box(f"gf_plate_{sy}", (0, yy + out * 0.015, 2.955), (6.48, 0.15, 0.18), oak, bevel=0.026)
    for sx in (-1, 1):
        B.box(f"gf_post_{sy}_{sx}", (sx * 3.12, yy + out * 0.025, 1.84), (0.20, 0.15, 2.42), oak, bevel=0.026)
        B.beam(f"gf_brace_{sy}_{sx}", (sx * 2.98, yy + out * 0.085, 2.18), (sx * 2.58, yy + out * 0.085, 2.86), 0.11, 0.12, oak, bevel=0.022)
for sx, xx, out in ((-1, -SX, -1), (1, SX, 1)):
    B.box(f"gf_sill_s{sx}", (xx + out * 0.015, 0, 0.70), (0.135, 5.48, 0.18), oak, bevel=0.025)
    B.box(f"gf_plate_s{sx}", (xx + out * 0.015, 0, 2.955), (0.15, 5.62, 0.18), oak, bevel=0.026)
    for yy in (-2.62, 2.62):
        B.box(f"gf_post_s{sx}_{yy}", (xx + out * 0.025, yy, 1.84), (0.15, 0.20, 2.42), oak, bevel=0.026)
    B.beam(f"gf_brace_sa{sx}", (xx + out * 0.085, -2.48, 2.20), (xx + out * 0.085, -1.72, 2.86), 0.11, 0.12, oak, bevel=0.022)
    B.beam(f"gf_brace_sb{sx}", (xx + out * 0.085, 2.48, 2.20), (xx + out * 0.085, 1.9, 2.86), 0.11, 0.12, oak, bevel=0.022)
# studs flanking the front door
for xx in (0.86, 2.24):
    B.box(f"gf_door_stud_{xx}", (xx, FY + 0.025, 1.86), (0.17, 0.15, 2.32), oak, bevel=0.024)
# pegs
for xx, zz in ((-3.0, 2.82), (2.9, 2.82), (-2.92, 1.0), (-1.02, 2.74)):
    B.sphere_uv(f"gf_peg_{xx}_{zz}", (xx, FY + 0.10, zz), (0.038, 0.03, 0.038), oak, segments=8, rings=4)

# ============================ 3. Paneled door ==============================
B.set_collection("A03_Door_Porch")
L.door_front("front_door", 1.55, FY, 0.70, 1.05, 2.04, out_dir=1, mat_key="door", knob_side=1)

# ============================ 4. Jettied upper storey ======================
B.set_collection("A04_Jetty_Upper")
U0, U1 = 3.07, 5.34
UX, UYF, UYB = 3.37, 3.12, -2.94
B.box("jetty_deck", (0, 0.10, 3.065), (6.80, 6.16, 0.21), oak, bevel=0.032)
B.box("bressummer_front", (0, 3.00, 3.04), (6.88, 0.22, 0.28), oak, bevel=0.034)
for sx in (-1, 1):
    B.box(f"bressummer_side{sx}", (sx * 3.35, 0.12, 3.04), (0.20, 6.02, 0.27), oak, bevel=0.034)
for k in range(9):
    B.box(f"jetty_joist{k}", (-3.16 + k * 0.79, 3.07, 3.07), (0.12, 0.28, 0.16), oak, bevel=0.024)
for k, xx in enumerate((-3.02, -1.55, -0.05, 1.55, 3.02)):
    B.beam(f"jetty_corbel{k}", (xx, 2.85, 2.80), (xx, 3.20, 3.09), 0.15, 0.16, oak, bevel=0.026)
    B.box(f"jetty_corbel_cap{k}", (xx, 3.17, 3.015), (0.23, 0.12, 0.15), oak, bevel=0.024)
for sx in (-1, 1):
    for yy in (-2.2, -0.7, 0.9, 2.2):
        B.beam(f"jetty_side_corbel{sx}_{yy}", (sx * 3.22, yy, 2.80), (sx * 3.53, yy, 3.09), 0.15, 0.16, oak, bevel=0.026)

uf_front_open = [(-2.38, -1.18, 3.96, 4.98), (1.00, 2.20, 3.96, 4.98)]
uf_back_open = [(-1.95, -0.75, 3.96, 4.98), (0.95, 2.15, 3.96, 4.98)]
uf_left_open = [(-0.35, 0.85, 3.98, 4.98)]
uf_right_open = [(0.10, 1.30, 3.98, 4.98)]
L.wall_x("uf_front", -UX, UX, UYF, 0.23, U0, U1, uf_front_open, plaster)
L.wall_x("uf_back", -UX, UX, UYB, 0.23, U0, U1, uf_back_open, plaster)
L.wall_y("uf_left", -2.87, 2.87, -UX, 0.23, U0, U1, uf_left_open, plaster)
L.wall_y("uf_right", -2.87, 2.87, UX, 0.23, U0, U1, uf_right_open, plaster)
L.window("y", UYF, -2.38, -1.18, 3.96, 4.98, +1, cols=2, rows=2, glass=glass_warm, name="uf_front_l")
L.window("y", UYF, 1.00, 2.20, 3.96, 4.98, +1, cols=2, rows=2, glass=glass_warm, name="uf_front_r")
L.window("y", UYB, -1.95, -0.75, 3.96, 4.98, -1, cols=2, rows=2, glass=glass_warm, name="uf_back_l")
L.window("y", UYB, 0.95, 2.15, 3.96, 4.98, -1, cols=2, rows=2, glass=glass_warm, name="uf_back_r")
L.window("x", -UX, -0.35, 0.85, 3.98, 4.98, -1, cols=2, rows=2, glass=glass_warm, name="uf_left_w")
L.window("x", UX, 0.10, 1.30, 3.98, 4.98, +1, cols=2, rows=2, glass=glass_warm, name="uf_right_w")

# half-timber framing, front
fy = UYF + 0.025
for xx in (-3.24, -0.35, 0.35, 0.86, 2.42, 3.24):
    B.box(f"uf_stud_{xx}", (xx, fy, 4.20), (0.18, 0.135, 2.10), oak, bevel=0.025)
for zz, hh in ((3.20, 0.21), (5.20, 0.22), (4.47, 0.12)):
    B.box(f"uf_rail_{zz}", (0, fy, zz), (6.66, 0.13, hh), oak, bevel=0.025)
for sx in (-1, 1):
    B.beam(f"uf_brace_lo{sx}", (sx * 3.12, fy + 0.04, 3.48), (sx * 2.58, fy + 0.04, 4.42), 0.115, 0.12, oak, bevel=0.022)
    B.beam(f"uf_brace_hi{sx}", (sx * 3.12, fy + 0.04, 5.10), (sx * 2.72, fy + 0.04, 4.53), 0.105, 0.12, oak, bevel=0.022)
    B.beam(f"uf_brace_mid{sx}", (sx * 0.42, fy + 0.04, 4.53), (sx * 0.88, fy + 0.04, 5.10), 0.10, 0.12, oak, bevel=0.022)
# back framing
by = UYB - 0.025
for xx in (-3.24, -2.18, -0.52, 0.36, 0.72, 2.40, 3.24):
    B.box(f"ufb_stud_{xx}", (xx, by, 4.20), (0.17, 0.13, 2.08), oak, bevel=0.024)
for zz, hh in ((3.20, 0.21), (5.20, 0.22), (4.47, 0.12)):
    B.box(f"ufb_rail_{zz}", (0, by, zz), (6.66, 0.125, hh), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"ufb_brace{sx}", (sx * 3.12, by - 0.04, 3.50), (sx * 2.62, by - 0.04, 4.42), 0.11, 0.115, oak, bevel=0.022)
# side framing (both sides)
for sx in (-1, 1):
    ox = sx * (UX + 0.025)
    out = sx * 0.065
    for yy in (-2.82, 2.82, -1.92, -0.55, 1.02, 2.22):
        B.box(f"ufs_stud_{sx}_{yy}", (ox + out, yy, 4.20), (0.13, 0.18, 2.08), oak, bevel=0.024)
    for zz, hh in ((3.20, 0.21), (5.20, 0.22), (4.47, 0.12)):
        B.box(f"ufs_rail_{sx}_{zz}", (ox + out, 0, zz), (0.125, 5.62, hh), oak, bevel=0.024)
    B.beam(f"ufs_brace_lo{sx}", (ox + out, -2.72, 3.50), (ox + out, -2.05, 4.42), 0.11, 0.115, oak, bevel=0.022)
    B.beam(f"ufs_brace_hi{sx}", (ox + out, 2.72, 5.12), (ox + out, 2.18, 4.53), 0.10, 0.115, oak, bevel=0.022)
    B.beam(f"ufs_brace_mid{sx}", (ox + out, 1.55, 4.53), (ox + out, 2.08, 5.10), 0.10, 0.115, oak, bevel=0.022)
# oak pegs on the jetty corner
for sx in (-1, 1):
    for k in range(3):
        B.sphere_uv(f"uf_peg{sx}_{k}", (sx * (3.20 + k * 0.075), fy + 0.075, 3.32 - k * 0.05), (0.034, 0.028, 0.034), oak, segments=8, rings=4)

# ============================ 5. Roof & gables =============================
B.set_collection("A05_Roof")
RIDGE_Z, EAVE_Z, EAVE_Y = 8.16, 5.30, 3.30
rise, half = RIDGE_Z - EAVE_Z, EAVE_Y
slope_len = math.hypot(half, rise)
ang = math.atan2(rise, half)
GY0, GY1 = -2.94, 3.12
span = GY1 - GY0
apex_t = 0.5 * span
for sx in (-1, 1):
    B.extrude_poly(f"gable_wall{sx}", [(0, 0), (span, 0), (apex_t, rise - 0.03)], 0.23, plaster,
                   origin=(sx * UX, GY1, U1 - 0.02), U=(0, -1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
    gox = sx * (UX + 0.02)
    for dy in (-2.62, -1.55, 1.72, 2.68):
        zh = U1 + (half - abs((GY1 - dy) - apex_t)) / half * rise
        hh = zh - (U1 + 0.10)
        if hh > 0.25:
            B.box(f"gable_stud{sx}_{dy}", (gox + sx * 0.055, dy, U1 + 0.10 + hh / 2), (0.125, 0.16, hh), oak, bevel=0.024)
    B.box(f"gable_tie{sx}", (gox + sx * 0.055, GY1 - apex_t, U1 + 0.12), (0.13, span - 0.25, 0.20), oak, bevel=0.024)
    B.box(f"gable_king{sx}", (gox + sx * 0.055, GY1 - apex_t, U1 + 1.36), (0.125, 0.18, 2.30), oak, bevel=0.024)
    B.box(f"gable_collar{sx}", (gox + sx * 0.055, GY1 - apex_t, U1 + 1.25), (0.12, 2.30, 0.16), oak, bevel=0.024)
    for s in (-1, 1):
        B.beam(f"gable_brace{sx}_{s}", (gox + sx * 0.055, GY1 - apex_t + s * 1.95, U1 + 0.18), (gox + sx * 0.055, GY1 - apex_t + s * 0.10, U1 + 1.22), 0.12, 0.14, oak, bevel=0.024)
        B.beam(f"gable_brace_up{sx}_{s}", (gox + sx * 0.055, GY1 - apex_t + s * 1.15, U1 + 1.29), (gox + sx * 0.055, GY1 - apex_t + s * 0.10, U1 + 2.38), 0.11, 0.13, oak, bevel=0.022)
    # lit circular oculus in the plaster gable, near the apex
    L.round_window("x", sx * (UX + 0.10), GY1 - apex_t, U1 + 1.93, 0.30, sx, glass=glass_warm, name=f"gable_oculus{sx}", stone_ring=False)
    # bargeboards and pendants
    bx = sx * (UX + 0.27)
    for s in (-1, 1):
        B.beam(f"bargeboard{sx}_{s}", (bx, s * (half + 0.02), EAVE_Z - 0.03), (bx, 0, RIDGE_Z + 0.16), 0.115, 0.27, oak, bevel=0.028)
        B.box(f"barge_pendant{sx}_{s}", (bx, s * (half + 0.02), EAVE_Z - 0.19), (0.11, 0.24, 0.24), oak, bevel=0.055, rot=(PI / 4, 0, 0))
    for k in range(7):
        yy = -2.72 + k * 0.905
        if abs(yy) < 0.35:
            continue
        zz = RIDGE_Z - abs(yy) / half * rise
        B.beam(f"rafter_end{sx}_{k}", (sx * (UX + 0.02), yy, zz - 0.14), (sx * (UX + 0.30), yy, zz - 0.02), 0.12, 0.14, oak, bevel=0.022)
# roof decks
for s in (-1, 1):
    dir_y = s * half
    ang_d = math.atan2(-rise, dir_y) if s > 0 else math.atan2(rise, -dir_y) if False else None
    # rotation about X so that local +Y follows the down-slope direction (s*half, -rise)
    theta = math.atan2(-rise, dir_y)
    B.box(f"roof_deck{s}", (0, dir_y / 2, (RIDGE_Z + EAVE_Z) / 2 - 0.02), (6.98, slope_len + 0.10, 0.13), oak, rot=(theta, 0, 0), bevel=0.022)
    B.box(f"fascia{s}", (0, s * (half + 0.01), EAVE_Z - 0.055), (7.14, 0.10, 0.22), oak, bevel=0.026)
    B.box(f"gutter_batten{s}", (0, s * (half - 0.04), EAVE_Z + 0.02), (7.08, 0.10, 0.09), oak, bevel=0.02)
    # exposed rafter tails under the eave
    for k in range(11):
        xx = -3.30 + k * 0.66
        B.beam(f"rafter_tail_{s}_{k}", (xx, s * (half - 0.02), EAVE_Z - 0.13), (xx, s * (half - 0.55), EAVE_Z + 0.36), 0.10, 0.15, oak, bevel=0.022)
B.box("ridge_beam", (0, 0, RIDGE_Z - 0.08), (7.15, 0.20, 0.20), oak, bevel=0.034)
for sx in (-1, 1):
    B.extrude_poly(f"ridge_finial{sx}", [(0, 0), (0.13, 0.23), (0.055, 0.42), (0.18, 0.64), (0.04, 0.56), (0, 0.78), (-0.04, 0.56), (-0.18, 0.64), (-0.055, 0.42), (-0.13, 0.23)], 0.15, oak,
                   origin=(sx * (UX + 0.26), 0, RIDGE_Z + 0.02), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.024)
# individual slate fields
slate_mats = [roofA, roofB]
wts = [0.73, 0.27]
L.shingle_plane("roof_front", (0, EAVE_Y + 0.02, EAVE_Z + 0.02), (1, 0, 0), (0, -half, rise), 7.22, slope_len + 0.08, 0.405, 0.42, 0.53, slate_mats, 511, thickness=0.036, weights=wts)
L.shingle_plane("roof_back", (0, -(EAVE_Y + 0.02), EAVE_Z + 0.02), (1, 0, 0), (0, half, rise), 7.22, slope_len + 0.08, 0.405, 0.42, 0.53, slate_mats, 512, thickness=0.036, weights=wts)
# ridge cap stones
ridge_prof = [(-math.cos(a) * 0.165, RIDGE_Z + 0.175 + math.sin(a) * 0.165) for a in [PI * i / 8 for i in range(9)]] + [(0.14, RIDGE_Z + 0.10), (-0.14, RIDGE_Z + 0.10)]
for k in range(10):
    x0 = -3.56 + k * 0.715
    B.extrude_profile_x(f"ridge_cap{k}", [(y, z + (0.01 if k % 2 else 0)) for y, z in ridge_prof], x0 - 0.006, x0 + 0.67, roofB, bevel=0.02)

# bracket porch (canted timber brackets, small slate pent roof, hanging lantern)
PX, PY_FRONT = 1.55, 3.94
porch_len = 1.16
B.box("porch_roof_deck", (PX, 3.48, 3.135), (1.98, porch_len + 0.14, 0.075), oak, rot=(0.44, 0, 0), bevel=0.018)
L.shingle_plane("porch_roof", (PX, PY_FRONT + 0.02, 2.94), (1, 0, 0), (0, -1.10, 0.52), 2.06, 1.225, 0.255, 0.27, 0.35, slate_mats, 513, thickness=0.03, weights=wts)
B.box("porch_tie_beam", (PX, 3.93, 2.86), (2.04, 0.17, 0.17), oak, bevel=0.03)
for s in (-1, 1):
    xx = PX + s * 0.955
    B.beam(f"porch_barge{s}", (xx, 3.99, 2.89), (xx, 2.92, 3.41), 0.085, 0.16, oak, bevel=0.022)
    B.box(f"porch_barge_pendant{s}", (xx, 4.02, 2.80), (0.10, 0.16, 0.20), oak, bevel=0.04, rot=(PI / 4, 0, 0))
    # curved scroll bracket from wall to porch beam
    B.tube(f"porch_bracket{s}", [(xx, 2.92, 2.12), (xx, 2.98, 2.30), (xx, 3.22, 2.50), (xx, 3.58, 2.69), (xx, 3.86, 2.78)], [0.085, 0.085, 0.078, 0.072, 0.07], 8, oak)
    B.beam(f"porch_strut{s}", (xx, 2.92, 2.42), (xx, 3.56, 2.72), 0.085, 0.10, oak, bevel=0.02)
    B.box(f"porch_wall_plate{s}", (xx, 3.10, 2.46), (0.11, 0.10, 0.48), oak, bevel=0.02)
# lantern under the porch, left of the door
lx, ly, lz = PX - 0.72, 3.48, 2.44
B.tube("porch_lantern_chain", [(lx, ly, 3.07), (lx, ly, lz + 0.29)], 0.018, 6, iron)
B.tube("porch_lantern_arm", [(lx, 3.10, 3.00), (lx, 3.24, 3.07), (lx, 3.46, 3.05), (lx, ly, 3.00)], 0.022, 6, iron)
B.lathe("porch_lantern_cap", [(0.18, 0.0), (0.14, 0.05), (0.05, 0.10), (0.025, 0.19)], 10, iron, center=(lx, ly, lz + 0.17), smooth=False)
B.lathe("porch_lantern_glass", [(0.075, 0.015), (0.122, 0.045), (0.122, 0.20), (0.075, 0.23)], 6, glass_warm, center=(lx, ly, lz - 0.17), smooth=False)
B.lathe("porch_lantern_base", [(0.015, 0.0), (0.115, 0.022), (0.13, 0.06), (0.10, 0.075)], 6, iron, center=(lx, ly, lz - 0.255), smooth=False)
for k in range(6):
    a = k * math.tau / 6
    B.beam(f"porch_lantern_bar{k}", (lx + math.cos(a) * 0.118, ly + math.sin(a) * 0.118, lz - 0.255), (lx + math.cos(a) * 0.118, ly + math.sin(a) * 0.118, lz + 0.19), 0.022, 0.022, iron, bevel=0.006)

# ============================ 6. Chimney ====================================
B.set_collection("A06_Chimney")
L.chimney("chimney", 2.30, 0.72, 5.55, 8.20, 0.70, 0.64, pot_count=2, pot_radius=0.105)
# lead/stone flashing apron around stack on the front slope
for s in (-1, 1):
    B.box(f"chimney_flash{s}", (2.30 + s * 0.39, 0.72, 7.36), (0.16, 0.80, 0.09), iron, rot=(0.0, 0.0, 0.0), bevel=0.02)

# ============================ 7. Gutters & water ===========================
B.set_collection("A07_Gutters")
L.gutter_x("gutter_front", -3.56, 3.56, EAVE_Y + 0.055, EAVE_Z - 0.095, +1, mat=copper, hangers=9, iron=iron)
L.gutter_x("gutter_back", -3.56, 3.56, -(EAVE_Y + 0.055), EAVE_Z - 0.095, -1, mat=copper, hangers=9, iron=iron)
sp_pts = [(3.42, EAVE_Y + 0.11, EAVE_Z - 0.09), (3.42, EAVE_Y + 0.13, 4.75), (3.46, EAVE_Y + 0.11, 3.55), (3.50, EAVE_Y + 0.11, 2.2), (3.52, EAVE_Y + 0.16, 0.9), (3.60, EAVE_Y + 0.30, 0.42), (3.66, EAVE_Y + 0.48, 0.28)]
B.tube("front_downspout", sp_pts, 0.052, 9, copper)
for i in (1, 2, 3):
    px, py, pz = sp_pts[i]
    B.ring_torus(f"downspout_strap{i}", (px, py, pz), 0.062, 0.017, iron, segments=14, sides=6)
B.box("downspout_shoe", (3.66, EAVE_Y + 0.53, 0.25), (0.19, 0.22, 0.11), copper, bevel=0.035, rot=(0.25, 0, 0))

# ============================ 8. Flower boxes ==============================
B.set_collection("A08_Flower_Boxes")
L.flowerbox("box_ground_left", -1.83, FY + 0.215, 0.845, 1.38, 311, kind="flowers")
L.flowerbox("box_upper_left", -1.78, UYF + 0.105, 3.735, 1.12, 312, kind="flowers")
L.flowerbox("box_upper_right", 1.60, UYF + 0.105, 3.735, 1.12, 313, kind="herbs")

# ============================ 9. Paving & ivy ==============================
B.set_collection("A09_Paving")
slabs = [(1.55, 4.38, 0.62, 0.44, 0.05), (2.20, 4.60, 0.44, 0.36, -0.13), (1.02, 4.66, 0.40, 0.34, 0.22),
         (1.72, 4.98, 0.52, 0.36, 0.07), (2.28, 5.18, 0.40, 0.32, -0.24), (1.22, 5.27, 0.44, 0.32, 0.16)]
for i, (px, py, ww, dd, aa) in enumerate(slabs):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06),
           (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.065, stone, origin=(px, py, 0.034), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.024)
# climbing rose / ivy on the left-front corner: stem, tendrils and leaves
ivy_pts = [(-3.22, 2.92, 0.40), (-3.30, 2.96, 1.15), (-3.24, 2.97, 1.85), (-3.38, 3.16, 2.78), (-3.47, 3.22, 3.55), (-3.42, 3.23, 4.35), (-3.48, 3.22, 5.05), (-3.44, 3.10, 5.62)]
B.tube("ivy_main", ivy_pts, [0.045, 0.041, 0.036, 0.033, 0.028, 0.026, 0.021, 0.013], 7, stem)
branches = [[(-3.27, 2.97, 1.35), (-2.95, 2.98, 1.62), (-2.68, 2.96, 2.02)], [(-3.43, 3.20, 3.45), (-3.05, 3.23, 3.68), (-2.86, 3.22, 4.02)], [(-3.46, 3.22, 4.62), (-3.85, 3.18, 4.92), (-4.00, 2.96, 5.22)]]
leaf_sites = []
for bi, br in enumerate(branches):
    B.tube(f"ivy_branch{bi}", br, [0.026, 0.022, 0.018, 0.010], 6, stem)
    for t in (0.3, 0.55, 0.8, 1.0):
        k = min(len(br) - 2, int(t * (len(br) - 1)))
        f = t * (len(br) - 1) - k
        p = Vector(br[k]).lerp(Vector(br[k + 1]), f)
        leaf_sites.append((p, bi))
for j, p in enumerate(ivy_pts[1:]):
    for s in (-1, 1):
        leaf_sites.append((Vector(p) + Vector((s * 0.075, 0.03, 0.04)), j))
lr = __import__("random").Random(772)
for n, (p, bi) in enumerate(leaf_sites):
    sx, sz = lr.choice([-1, 1]), lr.choice([-1, 1])
    pts = [(-0.095, 0.0), (-0.045, 0.05), (0.0, 0.115), (0.05, 0.064), (0.10, 0.0), (0.036, -0.05), (0.0, -0.028), (-0.06, -0.054)]
    B.extrude_poly(f"ivy_leaf{n}", pts, 0.016, leaf if n % 3 else stem, origin=(p.x, p.y + 0.035, p.z), U=(0.78 * sx, 0.25, -0.52 * sz), V=(-0.34 * sx, 0.1, 0.86 * sz), N=(0.15, 1.0, 0.1), bevel=0.006)

# ============================ Finish =======================================
views = [
    {"name": "hero", "pos": (11.2, 15.4, 7.2), "target": (0, 0.5, 4.05), "lens": 42, "samples": 28},
    {"name": "front", "pos": (2.2, 13.8, 4.7), "target": (0.15, 1.0, 3.75), "lens": 46, "samples": 24},
]
L.finish(NAME, views, HERE.parent / "renders")
