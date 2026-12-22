"""Phase2_GrassCottageB - stone-and-slate weaver/chandler cottage.
Front-gabled fieldstone lower storey, cream upper gable with arched windows and
a circular oculus, broad exterior chimney breast, side lean-to woodstore.
Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_cottage_variant_b.py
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

NAME = "Phase2_GrassCottageB"
ROOT = B.reset(NAME, seed=2222)
L.RNG = random.Random(2202)
bp, fl = B.pbr, B.flat
T = "phase2_grass_variants"

plaster = bp("gvb_cream_plaster", T, "v_plaster_limewash", rough=0.86, normal_strength=0.60, uv_tile=2.3)
oak = bp("gvb_oak", T, "v_oak_heartwood", rough=0.82, normal_strength=0.9, uv_tile=1.5)
stone = bp("gvb_fieldstone", T, "v_fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=2.1)
roofA = bp("gvb_slate_blue", T, "v_slate_weathered", rough=0.78, normal_strength=0.85, uv_tile=1.0)
roofB = bp("gvb_slate_moss", T, "v_slate_moss", rough=0.80, normal_strength=0.85, uv_tile=1.0)
iron = fl("gvb_forged_iron", (0.055, 0.06, 0.065), rough=0.42, metal=0.78)
brass = fl("gvb_brass", (0.68, 0.43, 0.14), rough=0.26, metal=0.85)
copper = fl("gvb_copper", (0.25, 0.42, 0.34), rough=0.42, metal=0.68)
glass_warm = fl("gvb_window_glow", (1.0, 0.67, 0.26), rough=0.18, emit_color=(1.0, 0.46, 0.14), emit_strength=3.0)
terracotta = fl("gvb_terracotta", (0.55, 0.22, 0.12), rough=0.78)
soil = fl("gvb_potting_soil", (0.085, 0.058, 0.037), rough=0.96)
leaf = fl("gvb_leaf", (0.18, 0.36, 0.13), rough=0.74)
stem = fl("gvb_stem", (0.20, 0.38, 0.15), rough=0.8)
flower_a = fl("gvb_bloom_lilac", (0.62, 0.38, 0.86), rough=0.62)
flower_b = fl("gvb_bloom_cream", (1.0, 0.86, 0.62), rough=0.64)
flower_c = fl("gvb_bloom_gold", (1.0, 0.68, 0.16), rough=0.6)
L.set_mats(dict(plaster=plaster, oak=oak, door=oak, stone=stone, roofA=roofA, roofB=roofB, roofM=roofB,
                thatch=roofB, iron=iron, brass=brass, copper=copper, glass_warm=glass_warm, glass_upper=glass_warm,
                dark=iron, terracotta=terracotta, soil=soil, leaf=leaf, leaf2=leaf, stem=stem,
                flower_a=flower_a, flower_b=flower_b, flower_c=flower_c, flower_d=flower_b))

GX, FY, BY = 2.98, 2.58, -2.66
L0, L1 = 0.60, 3.10
U0, U1 = 3.10, 5.08
RIDGE_Z, EAVE_Z, HALF = 7.58, 5.03, 3.34
RISE = RIDGE_Z - EAVE_Z
Y0, Y1 = -3.02, 2.90

# ============================ 1. Foundation & chimney foot =================
B.set_collection("B01_Foundation")
L.foundation("foundation", -(GX + 0.02), GX + 0.02, BY - 0.02, FY + 0.02, -4.35, L0, course_h=0.28, block_len=(0.34, 0.58))
B.box("chimney_foot", (3.22, -1.35, (-4.35 + 0.12) / 2), (0.64, 1.16, 4.47), stone, bevel=0.05)

# ============================ 2. Exposed stone lower storey ================
B.set_collection("B02_Stone_Lower")
front_open = [(-0.88, 0.38, 1.00, 2.63), (0.95, 1.93, 0.68, 2.66)]
back_open = [(-1.75, -0.65, 1.20, 2.38), (0.55, 1.55, 1.52, 2.42)]
left_open = [(0.35, 1.35, 1.20, 2.30)]
right_open = [(0.10, 1.15, 1.20, 2.35)]
L.wall_x("ls_front", -GX, GX, FY, 0.26, L0, L1, front_open, stone, bevel=0.025)
L.wall_x("ls_back", -GX, GX, BY, 0.26, L0, L1, back_open, stone, bevel=0.025)
L.wall_y("ls_left", -2.56, 2.48, -GX, 0.26, L0, L1, left_open, stone, bevel=0.025)
L.wall_y("ls_right", -2.56, 2.48, GX, 0.26, L0, L1, right_open, stone, bevel=0.025)
# rough raised stone face blocks for real rubble relief on the lower walls
rr = random.Random(2229)
for side, yy, out in ((1, FY, 1), (-1, BY, -1)):
    for course in range(3):
        zz = 0.88 + course * 0.76
        x = -2.72 + (0.22 if course % 2 else 0.0)
        while x < 2.78:
            ww = rr.uniform(0.38, 0.60)
            if x + ww > 2.82:
                ww = 2.82 - x
            if ww < 0.16:
                break
            cx = x + ww / 2
            blocked = False
            for (lo, hi, zlo, zhi) in (front_open if side > 0 else back_open):
                if cx + ww / 2 > lo - 0.09 and cx - ww / 2 < hi + 0.09 and zz + 0.20 > zlo - 0.07 and zz - 0.20 < zhi + 0.07:
                    blocked = True
            if not blocked and abs(cx + 1.95) < 0.52 and side > 0 and 1.45 < zz < 2.40:
                blocked = True
            if not blocked:
                B.box(f"ls_stone_face_{side}_{course}_{cx:.1f}", (cx, yy + out * 0.145, zz), (ww - 0.035, 0.115, 0.27 + rr.uniform(-0.035, 0.035)), stone, bevel=0.045, rot=(0, 0, rr.uniform(-0.03, 0.03)))
            x += ww
# stone quoins running full height of the stone storey
for sx in (-1, 1):
    for sy, yy in ((1, FY), (-1, BY)):
        for k in range(8):
            long_x = (k % 2 == 0)
            zz = 0.72 + k * 0.30
            if sy > 0:
                cxq = sx * (GX - (0.32 if long_x else 0.20))
                cyq = yy + sy * 0.035
            else:
                cxq = sx * (GX - (0.32 if long_x else 0.20))
                cyq = yy + sy * 0.035
            B.box(f"ls_quoin_{sx}_{sy}_{k}", (cxq, cyq, zz), (0.58 if long_x else 0.40, 0.36 if long_x else 0.54, 0.275), stone, bevel=0.055)
# stone plinth band and string course between storeys
for s in (-1, 1):
    B.box(f"string_front_back{s}", (0, (FY if s > 0 else BY) + s * 0.035, L1 - 0.02), (6.28, 0.36, 0.16), stone, bevel=0.045, segments=1)
    B.box(f"string_sides{s}", (s * (GX + 0.035), -0.09, L1 - 0.02), (0.36, 5.34, 0.16), stone, bevel=0.045, segments=1)
# windows in the stone storey
L.arched_window("y", FY, -0.88, 0.38, 1.00, 2.00, +1, cols=2, rows=2, glass=glass_warm, name="ls_arch", wall_mat="stone", wall_thick=0.26)
L.round_window("y", FY + 0.13, -1.98, 1.93, 0.33, +1, glass=glass_warm, name="ls_round_l")
L.window("y", BY, -1.75, -0.65, 1.20, 2.38, -1, cols=2, rows=2, glass=glass_warm, name="ls_back_a")
L.window("y", BY, 0.55, 1.55, 1.52, 2.42, -1, cols=2, rows=2, glass=glass_warm, name="ls_back_b")
L.round_window("y", BY - 0.13, 2.15, 1.92, 0.30, -1, glass=glass_warm, name="ls_round_back")
L.window("x", -GX, 0.35, 1.35, 1.20, 2.30, -1, cols=2, rows=2, glass=glass_warm, name="ls_left_w")
L.window("x", GX, 0.10, 1.15, 1.20, 2.35, +1, cols=2, rows=2, glass=glass_warm, name="ls_right_w")
L.door_front("front_door", 1.44, FY, 0.68, 0.98, 1.98, out_dir=1, mat_key="oak", knob_side=-1)
# iron wall hooks and a hanging woven sign bracket for the chandler
B.beam("sign_arm", (2.38, FY + 0.02, 2.86), (2.38, FY + 0.62, 2.94), 0.04, 0.05, iron, bevel=0.011)
B.tube("sign_scroll", [(2.38, FY + 0.04, 2.58), (2.40, FY + 0.16, 2.55), (2.44, FY + 0.34, 2.66), (2.40, FY + 0.40, 2.82), (2.38, FY + 0.32, 2.86)], 0.022, 6, iron)
for dx in (-0.17, 0.17):
    B.tube(f"sign_chain_{dx}", [(2.38 + dx, FY + 0.52, 2.92), (2.38 + dx, FY + 0.52, 2.72)], 0.015, 5, iron)
B.box("sign_board", (2.38, FY + 0.52, 2.58), (0.45, 0.055, 0.34), oak, bevel=0.035, segments=1)
B.ring_torus("sign_spool_ring", (2.38, FY + 0.565, 2.58), 0.105, 0.028, brass, segments=14, sides=6, axis="Y")
B.box("sign_spool_core", (2.38, FY + 0.56, 2.58), (0.08, 0.05, 0.22), oak, bevel=0.02)
for zz in (2.50, 2.66):
    B.box(f"sign_spool_flange_{zz}", (2.38, FY + 0.56, zz), (0.20, 0.05, 0.035), oak, bevel=0.014)

# ============================ 3. Cream upper storey ========================
B.set_collection("B03_Cream_Upper")
# oak storey plate under the upper wall
for s in (-1, 1):
    B.box(f"storey_plate{s}", (0, (FY if s > 0 else BY) + s * 0.02, U0 + 0.035), (6.20, 0.18, 0.16), oak, bevel=0.025)
    B.box(f"storey_plate_side{s}", (s * (GX + 0.02), -0.09, U0 + 0.035), (0.18, 5.26, 0.16), oak, bevel=0.025)
uf_open = [(-0.52, 0.52, 3.72, 5.02)]
L.wall_x("us_front", -GX, GX, FY, 0.23, U0, U1, uf_open, plaster)
L.wall_x("us_back", -GX, GX, BY, 0.23, U0, U1, [(-1.65, -0.50, 3.65, 4.68)], plaster)
L.wall_y("us_left", -2.56, 2.48, -GX, 0.23, U0, U1, [], plaster)
L.wall_y("us_right", -2.56, 2.48, GX, 0.23, U0, U1, [(-0.20, 0.90, 3.62, 4.62)], plaster)
# gable triangles
for sy, yy in ((1, FY), (-1, BY)):
    B.extrude_poly(f"gable_tri{sy}", [(-GX, 0), (GX, 0), (0, RISE)], 0.23, plaster, origin=(0, yy, U1), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
# windows
L.arched_window("y", FY, -0.52, 0.52, 3.72, 4.50, +1, cols=2, rows=1, glass=glass_warm, name="us_arch", wall_mat="plaster", wall_thick=0.23)
L.window("y", BY, -1.65, -0.50, 3.65, 4.68, -1, cols=2, rows=2, glass=glass_warm, name="us_back_w")
L.round_window("y", BY - 0.115, 1.25, 4.08, 0.30, -1, glass=glass_warm, name="us_round_back")
L.round_window("x", -(GX + 0.115), 0.80, 4.05, 0.32, -1, glass=glass_warm, name="us_round_left")
L.window("x", GX, -0.20, 0.90, 3.62, 4.62, +1, cols=2, rows=2, glass=glass_warm, name="us_right_w")
L.round_window("y", FY + 0.115, 0.0, 6.28, 0.40, +1, glass=glass_warm, name="gable_oculus_front")
L.round_window("y", BY - 0.115, 0.0, 6.24, 0.36, -1, glass=glass_warm, name="gable_oculus_back")
# half-timber framing on the cream upper storey / front gable
fy = FY + 0.135
for sx in (-1, 1):
    B.box(f"uf_post_corner{sx}", (sx * (GX - 0.11), fy, (U0 + U1) / 2), (0.20, 0.13, U1 - U0 + 0.08), oak, bevel=0.026)
    B.box(f"uf_stud_inner{sx}", (sx * 1.45, fy, (U0 + U1) / 2), (0.16, 0.13, U1 - U0 + 0.04), oak, bevel=0.024)
for zz, hh in ((U0 + 0.16, 0.22), (U1 - 0.09, 0.20)):
    B.box(f"uf_rail_{zz}", (0, fy, zz), (5.72, 0.13, hh), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"uf_brace_top{sx}", (sx * 2.72, fy + 0.035, U1 - 0.22), (sx * 1.75, fy + 0.035, U0 + 0.30), 0.115, 0.12, oak, bevel=0.022)
    B.beam(f"uf_brace_side{sx}", (sx * 2.72, fy + 0.035, U0 + 0.32), (sx * 2.10, fy + 0.035, U1 - 0.24), 0.10, 12 * 0.01, oak, bevel=0.022)
# gable framing (tie beam, king post split around the oculus, collar and rakes)
gy = FY + 0.13
B.box("gable_tie", (0, gy - 0.01, U1 + 0.09), (5.74, 0.15, 0.20), oak, bevel=0.026)
B.box("gable_king_lo", (0, gy, U1 + 0.42), (0.15, 0.14, 0.62), oak, bevel=0.024)
B.box("gable_king_hi", (0, gy, 7.08), (0.15, 0.14, 0.66), oak, bevel=0.024)
B.box("gable_collar", (0, gy, 6.86), (1.74, 0.14, 0.17), oak, bevel=0.024)
for sx in (-1, 1):
    B.beam(f"gable_rake_brace{sx}", (sx * 2.76, gy, U1 + 0.16), (sx * 1.22, gy, 6.86), 0.125, 0.13, oak, bevel=0.022)
    B.beam(f"gable_king_brace{sx}", (sx * 0.82, gy, 6.86), (sx * 0.10, gy, 7.36), 0.10, 0.12, oak, bevel=0.02)
# back gable framing (simpler)
for sx in (-1, 1):
    B.beam(f"bgab_rake{sx}", (sx * 2.78, BY - 0.13, U1 + 0.15), (sx * 0.10, BY - 0.13, 7.38), 0.125, 0.125, oak, bevel=0.022)
B.box("bgab_king", (0, BY - 0.13, U1 + 1.02), (0.15, 0.13, 1.96), oak, bevel=0.024)
# side upper wall framing
for sx in (-1, 1):
    ox = sx * (GX + 0.125)
    for yy in (-2.46, 2.38, -1.55, 1.85):
        B.box(f"us_side_stud_{sx}_{yy}", (ox, yy, (U0 + U1) / 2), (0.115, 0.17, U1 - U0 - 0.05), oak, bevel=0.022)
    for zz in (U0 + 0.17, U1 - 0.10):
        B.box(f"us_side_rail_{sx}_{zz}", (ox, -0.05, zz), (0.115, 5.0, 0.19), oak, bevel=0.022)

# ============================ 4. Front-gable slate roof ====================
B.set_collection("B04_Roof")
slope_len = math.hypot(HALF, RISE)
theta = math.atan2(RISE, HALF)
for s in (-1, 1):
    B.box(f"roof_deck{s}", (s * HALF / 2, (Y0 + Y1) / 2, (RIDGE_Z + EAVE_Z) / 2 - 0.03), (slope_len + 0.10, Y1 - Y0 - 0.02, 0.13), oak, rot=(0, s * theta, 0), bevel=0.022)
    B.box(f"eave_fascia{s}", (s * (HALF + 0.01), (Y0 + Y1) / 2, EAVE_Z - 0.055), (0.105, Y1 - Y0 + 0.08, 0.22), oak, bevel=0.026)
    for k in range(10):
        yy = Y0 + 0.22 + k * 0.625
        B.beam(f"rafter_tail_{s}_{k}", (s * (HALF - 0.56), yy, EAVE_Z + 0.44), (s * (HALF + 0.02), yy, EAVE_Z - 0.13), 0.10, 0.15, oak, bevel=0.022)
    L.shingle_plane(f"roof_slope_{s}", (s * (HALF + 0.03), (Y0 + Y1) / 2, EAVE_Z + 0.02), (0, 1, 0), (-s * HALF, 0, RISE), Y1 - Y0 - 0.02, slope_len + 0.10, 0.425, 0.435, 0.535, [roofA, roofB], 521 + (s + 1), thickness=0.036, weights=[0.72, 0.28])
    # bargeboards front & back
    for sy, yy in ((1, Y1 - 0.07), (-1, Y0 + 0.07)):
        B.beam(f"bargeboard_{s}_{sy}", (s * (HALF + 0.02), yy, EAVE_Z - 0.03), (0, yy, RIDGE_Z + 0.17), 0.26, 0.115, oak, up=(0, 1, 0), bevel=0.026)
        B.box(f"barge_pendant_{s}_{sy}", (s * (HALF + 0.01), yy, EAVE_Z - 0.22), (0.22, 0.12, 0.22), oak, bevel=0.05, rot=(0, PI / 4, 0))
B.box("ridge_beam", (0, (Y0 + Y1) / 2, RIDGE_Z - 0.09), (0.20, Y1 - Y0 + 0.04, 0.20), oak, bevel=0.034)
# ridge cap slates cross-section extruded along Y in overlapping pieces
rc_prof = [(-0.15, 0.06), (-0.17, 0.16), (-0.12, 0.205), (0, 0.22), (0.12, 0.205), (0.17, 0.16), (0.15, 0.06)]
for k in range(10):
    yc = Y0 + 0.04 + (k + 0.5) * (Y1 - Y0 - 0.08) / 10
    B.extrude_poly(f"ridge_cap{k}", [(x, RIDGE_Z + z + (0.008 if k % 2 else 0)) for x, z in rc_prof], 0.64, roofB, origin=(0, yc, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
# carved apex finial on the front gable
B.extrude_poly("apex_finial", [(0, 0), (0.11, 0.20), (0.05, 0.36), (0.15, 0.55), (0.035, 0.49), (0, 0.68), (-0.035, 0.49), (-0.15, 0.55), (-0.05, 0.36), (-0.11, 0.20)], 0.13, oak, origin=(0, Y1 + 0.00, RIDGE_Z + 0.13), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)

# ============================ 5. Broad exterior chimney ====================
B.set_collection("B05_Chimney")
L.chimney("broad_chimney", 3.23, -1.35, 0.10, 7.56, 0.60, 1.12, pot_count=3, pot_radius=0.105, course_step=0.60)
# stone corbelled shoulders flanking the stack against the wall
for sy in (-1, 1):
    B.box(f"chimney_shoulder{sy}", (3.19, -1.35 + sy * 0.42, 6.98), (0.50, 0.36, 0.26), stone, bevel=0.04)

# ============================ 6. Side lean-to woodstore ===================
B.set_collection("B06_Woodstore")
WS_X_OUT = -4.28
WS_Y0, WS_Y1 = -2.16, 1.90
shed_ang = math.atan2(0.54, 1.22)
for yy in (WS_Y0 + 0.09, WS_Y1 - 0.09):
    B.box(f"ws_post_{yy}", (-4.20, yy, 1.08), (0.15, 0.15, 2.16), oak, bevel=0.028, segments=1)
    B.box(f"ws_post_pad_{yy}", (-4.20, yy, 0.10), (0.30, 0.30, 0.24), stone, bevel=0.05)
    B.beam(f"ws_post_brace_{yy}", (-4.20, yy, 1.55), (-3.55, yy, 2.42), 0.09, 0.10, oak, bevel=0.02)
B.box("ws_outer_beam", (-4.20, (WS_Y0 + WS_Y1) / 2, 2.16), (0.15, WS_Y1 - WS_Y0 + 0.16, 0.15), oak, bevel=0.028)
B.box("ws_wall_ledger", (-3.04, (WS_Y0 + WS_Y1) / 2, 2.70), (0.14, WS_Y1 - WS_Y0 + 0.06, 0.15), oak, bevel=0.028)
for k in range(6):
    yy = WS_Y0 + 0.04 + k * (WS_Y1 - WS_Y0 - 0.08) / 5
    B.beam(f"ws_rafter{k}", (-3.02, yy, 2.74), (-4.31, yy, 2.19), 0.09, 0.12, oak, up=(0, 0, 1), bevel=0.02)
# low rail and two side braces on the outer edge
B.box("ws_outer_rail_mid", (-4.20, (WS_Y0 + WS_Y1) / 2, 1.20), (0.09, WS_Y1 - WS_Y0 - 0.12, 0.11), oak, bevel=0.024)
B.box("ws_outer_rail_low", (-4.20, (WS_Y0 + WS_Y1) / 2, 0.36), (0.09, WS_Y1 - WS_Y0 - 0.12, 0.11), oak, bevel=0.024)
B.box("ws_low_kickboard", (-4.20, (WS_Y0 + WS_Y1) / 2, 0.64), (0.045, WS_Y1 - WS_Y0 - 0.16, 0.34), oak, bevel=0.016)
for k in range(7):
    yy = WS_Y0 + 0.35 + k * 0.54
    B.box(f"ws_baluster{k}", (-4.20, yy, 0.82), (0.06, 0.07, 0.72), oak, bevel=0.014)
# shed roof deck and individual small slates
B.box("ws_roof_deck", (-3.66, (WS_Y0 + WS_Y1) / 2, 2.49), (1.40, WS_Y1 - WS_Y0 + 0.16, 0.085), oak, rot=(0, -shed_ang, 0), bevel=0.02)
L.shingle_plane("ws_roof", (-4.36, (WS_Y0 + WS_Y1) / 2, 2.24), (0, 1, 0), (1.22, 0, 0.54), WS_Y1 - WS_Y0 + 0.22, math.hypot(1.22, 0.54) + 0.10, 0.30, 0.30, 0.39, [roofA, roofB], 541, thickness=0.03, weights=[0.75, 0.25])
B.box("ws_roof_fascia", (-4.35, (WS_Y0 + WS_Y1) / 2, 2.185), (0.075, WS_Y1 - WS_Y0 + 0.22, 0.15), oak, bevel=0.022)
# stacked logs (round ends facing front) under the lean-to
log_rng = random.Random(2299)
for row in range(8):
    zz = 0.13 + row * 0.155
    nlog = 4 if row < 7 else 3
    for col in range(nlog):
        xx = -3.94 + col * 0.172 + (0.086 if row % 2 else 0.0) + log_rng.uniform(-0.01, 0.01)
        yy = 0.72 + log_rng.uniform(-0.05, 0.05)
        B.tube(f"ws_log_{row}_{col}", [(xx, yy - 0.27, zz), (xx, yy + 0.27, zz)], 0.078 + log_rng.uniform(-0.006, 0.004), 7, oak, smooth=False)
# chopping block with a half-buried axe head
B.lathe("ws_chopping_block", [(0.0, 0.0), (0.235, 0.0), (0.245, 0.06), (0.23, 0.44), (0.24, 0.48), (0.0, 0.50)], 16, oak, center=(-3.62, -1.42, 0.0))
B.beam("ws_axe_handle", (-3.60, -1.42, 0.52), (-3.48, -1.36, 1.02), 0.045, 0.05, oak, bevel=0.012)
B.box("ws_axe_head", (-3.61, -1.42, 0.57), (0.19, 0.065, 0.13), iron, bevel=0.02, rot=(0.2, 0.2, 0.25))
# woven basket on the ground beside the leaf pile
B.lathe("ws_basket", [(0.0, 0.0), (0.17, 0.0), (0.24, 0.06), (0.27, 0.34), (0.30, 0.37), (0.255, 0.37), (0.225, 0.10), (0.14, 0.04), (0.0, 0.04)], 16, oak, center=(-3.62, -0.72, 0.0))
B.lathe("ws_basket_contents", [(0.0, 0.0), (0.25, 0.0), (0.20, 0.10), (0.08, 0.16), (0.0, 0.17)], 16, soil, center=(-3.62, -0.72, 0.30))

# ============================ 7. Gutters & rain chain =====================
B.set_collection("B07_Gutters")
L.gutter_y("gutter_right", Y0 + 0.05, Y1 - 0.05, HALF + 0.065, EAVE_Z - 0.095, +1, mat=copper, hangers=7, iron=iron)
L.gutter_y("gutter_left", Y0 + 0.05, Y1 - 0.05, -(HALF + 0.065), EAVE_Z - 0.095, -1, mat=copper, hangers=7, iron=iron)
for s in (-1, 1):
    B.tube(f"gutter_elbow{s}", [(s * (HALF + 0.085), Y1 - 0.02, EAVE_Z - 0.10), (s * (HALF + 0.085), Y1 + 0.12, EAVE_Z - 0.16), (s * (HALF + 0.085), Y1 + 0.18, EAVE_Z - 0.32)], 0.052, 9, copper)
sp = [(HALF + 0.085, Y1 + 0.19, EAVE_Z - 0.32), (HALF + 0.10, Y1 + 0.20, 4.40), (HALF + 0.11, Y1 + 0.21, 3.00), (HALF + 0.12, Y1 + 0.21, 1.20), (HALF + 0.24, Y1 + 0.30, 0.42)]
B.tube("front_downspout", sp, 0.052, 9, copper)
for i in range(len(sp) - 1):
    a, b = Vector(sp[i]), Vector(sp[i + 1])
    p = a.lerp(b, 0.45)
    B.ring_torus(f"downspout_strap{i}", (p.x, p.y, p.z), 0.062, 0.017, iron, segments=14, sides=6)
B.box("downspout_shoe", (HALF + 0.28, Y1 + 0.34, 0.25), (0.22, 0.18, 0.10), copper, bevel=0.03, rot=(0, 0.25, 0.2))

# ============================ 8. Flower & herb boxes =======================
B.set_collection("B08_Window_Boxes")
L.flowerbox("box_arch_herbs", -0.25, FY + 0.055, 0.825, 1.22, 321, kind="herbs", depth=0.26)
L.flowerbox("box_upper_flowers", 0.0, FY + 0.07, 3.50, 1.02, 322, kind="flowers", depth=0.25)
L.flowerbox("box_right_side", GX + 0.13, 0.35, 3.405, 1.04, 323, kind="flowers", depth=0.24, facing=0) if False else None
# side box for the right-storey casement (runs along Y under the sill)
B.box("box_right_trough", (GX + 0.30, 0.35, 3.405), (0.26, 1.04, 0.23), oak, bevel=0.032, segments=1)
B.box("box_right_soil", (GX + 0.30, 0.35, 3.525), (0.19, 0.95, 0.032), soil, bevel=0.01)
for k, yy in enumerate((0.02, 0.23, 0.47, 0.68)):
    base = Vector((GX + 0.30, yy, 3.54))
    tip = base + Vector((0.05, (k - 1.5) * 0.035, 0.25 + 0.05 * (k % 2)))
    B.tube(f"box_right_stem{k}", [base, base.lerp(tip, 0.5), tip], [0.011, 0.009, 0.005], 5, stem)
    for li in range(3):
        at = base.lerp(tip, 0.3 + 0.25 * li)
        B.sphere_uv(f"box_right_leaf{k}_{li}", at + Vector((-0.03, (-1) ** li * 0.045, 0.01)), (0.022, 0.058, 0.028), leaf, segments=6, rings=4)
    L.bloom(f"box_right_bloom{k}", tip, log_rng, [flower_a, flower_b, flower_c, flower_a][k], flower_c, petals=5, size=0.95, seg=6, rings=3, facing=1)

# ============================ 9. Paving & doorstep herbs ===================
B.set_collection("B09_Paving")
for i, (px, py, ww, dd, aa) in enumerate([(1.44, 4.18, 0.62, 0.42, 0.05), (2.02, 4.42, 0.42, 0.34, -0.14), (0.92, 4.52, 0.40, 0.33, 0.20), (1.55, 4.80, 0.50, 0.34, 0.06)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06),
           (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.06, stone, origin=(px, py, 0.032), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.022)
# terracotta pots with lavender either side of the door
for pi, (px, py) in enumerate(((0.66, 3.10), (2.30, 3.20))):
    B.lathe(f"door_pot{pi}", [(0.0, 0.0), (0.135, 0.0), (0.17, 0.05), (0.21, 0.30), (0.235, 0.335), (0.195, 0.335), (0.16, 0.08), (0.10, 0.04), (0.0, 0.04)], 16, terracotta, center=(px, py, 0.0))
    B.lathe(f"door_pot_soil{pi}", [(0.0, 0.0), (0.19, 0.0), (0.185, 0.02), (0.0, 0.04)], 16, soil, center=(px, py, 0.295))
    pr = random.Random(3300 + pi)
    for bi in range(7):
        a = bi * math.tau / 7 + pr.uniform(-0.2, 0.2)
        base = Vector((px + math.cos(a) * 0.06, py + math.sin(a) * 0.06, 0.33))
        tip = base + Vector((math.cos(a) * pr.uniform(0.06, 0.16), math.sin(a) * pr.uniform(0.06, 0.16), pr.uniform(0.28, 0.48)))
        B.tube(f"door_pot_stem{pi}_{bi}", [base, base.lerp(tip, 0.5), tip], [0.010, 0.008, 0.004], 5, stem)
        B.sphere_uv(f"door_pot_spike{pi}_{bi}", tip + Vector((0, 0, -0.02)), (0.024, 0.024, 0.085), flower_a, segments=6, rings=4)
        for li in range(2):
            at = base.lerp(tip, 0.35 + 0.25 * li)
            B.sphere_uv(f"door_pot_leaf{pi}_{bi}_{li}", at + Vector(((-1) ** li * 0.04, 0.02 * li, 0.01)), (0.026, 0.058, 0.028), leaf, segments=6, rings=4)

views = [
    {"name": "hero", "pos": (-11.8, 15.2, 7.0), "target": (-0.25, 0.3, 3.95), "lens": 42, "samples": 28},
    {"name": "front", "pos": (3.8, 14.6, 4.3), "target": (0.1, 1.2, 3.8), "lens": 46, "samples": 24},
]
L.finish(NAME, views, HERE.parent / "renders")
