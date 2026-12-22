"""Phase 2 Grass Lands: 'Hearth & Crumb' village inn and bakery (Blender 5.3.1).

Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_build_inn.py
Two-storey timber-framed inn with a jettied upper storey, a cross-gabled bay
carrying a raised Georgia sign, and a deep open bakery shop window revealing a
fully modelled interior (dome oven, shelves, counter, bread, pies, sausages).
+X right, +Y FRONT, +Z up; origin at ground centre.  Set GRASS_DRAFT=1 for a
quick half-resolution proof render; otherwise 1200x900 final plates.
"""
from __future__ import annotations
import json
import math
import os
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Matrix
from grass_common import B, PI, FONT, TEXFOLDER, wall_x, wall_y, window, shingle_plane, stone_courses, barrel, flowerbox, lantern, text_light

DRAFT = os.environ.get("GRASS_DRAFT", "0") == "1"
NAME = "Phase2_GrassInn"
T0 = time.time()
ROOT = B.reset(NAME, seed=2087)
bp, fl = B.pbr, B.flat
rng = random.Random(2087)

# --------------------------------------------------------------------------- materials
plaster = bp("p2g_inn_plaster_warm", TEXFOLDER, "plaster_warm", rough=0.86, normal_strength=0.60, uv_tile=2.0)
oak = bp("p2g_inn_oak_dark", TEXFOLDER, "oak_dark", rough=0.80, normal_strength=0.9, uv_tile=1.4)
slate_a = bp("p2g_inn_slate_blue", TEXFOLDER, "slate_blue", rough=0.76, normal_strength=0.85, uv_tile=1.0)
slate_b = bp("p2g_inn_slate_green", TEXFOLDER, "slate_green", rough=0.80, normal_strength=0.85, uv_tile=1.0)
stone = bp("p2g_inn_fieldstone", TEXFOLDER, "stone_cool", rough=0.93, normal_strength=1.05, uv_tile=2.0)
ruby = bp("p2g_inn_ruby_door", TEXFOLDER, "door_ruby", rough=0.62, normal_strength=0.8, uv_tile=1.2)
iron = fl("p2g_inn_forged_iron", (0.055, 0.058, 0.062), rough=0.42, metal=0.78)
brass = fl("p2g_inn_brass", (0.82, 0.53, 0.17), rough=0.28, metal=0.82)
copper = fl("p2g_inn_aged_copper", (0.25, 0.42, 0.34), rough=0.42, metal=0.68)
glow_honey = fl("p2g_inn_honey_glass", (1.0, 0.55, 0.20), rough=0.2, emit_color=(1.0, 0.36, 0.075), emit_strength=1.65)
glow_lantern = fl("p2g_inn_lantern_flame", (1.0, 0.70, 0.30), rough=0.14, emit_color=(1.0, 0.46, 0.10), emit_strength=7.5)
glass_dark = fl("p2g_inn_soot_dark", (0.030, 0.034, 0.038), rough=0.28, metal=0.15)
hearth_plaster = fl("p2g_inn_hearth_plaster", (0.52, 0.33, 0.18), rough=0.9, emit_color=(1.0, 0.48, 0.20), emit_strength=0.10)
terracotta = fl("p2g_inn_terracotta", (0.48, 0.20, 0.10), rough=0.80)
bread_crust = fl("p2g_inn_bread_crust", (0.50, 0.24, 0.075), rough=0.72)
bread_pale = fl("p2g_inn_bread_pale", (0.82, 0.61, 0.32), rough=0.78)
sausage = fl("p2g_inn_sausage", (0.34, 0.10, 0.055), rough=0.46)
herb_green = fl("p2g_inn_herb_green", (0.14, 0.30, 0.09), rough=0.78)
herb_light = fl("p2g_inn_herb_light", (0.34, 0.48, 0.16), rough=0.75)
bloom_red = fl("p2g_inn_bloom_red", (0.72, 0.17, 0.12), rough=0.62)
bloom_cream = fl("p2g_inn_bloom_cream", (1.0, 0.84, 0.58), rough=0.64)
soil = fl("p2g_inn_soil", (0.075, 0.052, 0.035), rough=0.96)
ceramic_blue = fl("p2g_inn_ceramic_blue", (0.18, 0.38, 0.44), rough=0.24, coat=0.3)
cheese_gold = fl("p2g_inn_cheese_gold", (0.88, 0.58, 0.16), rough=0.6)
blooms = [bloom_red, bloom_cream]
greens = [herb_green, herb_light]

# =========================================================================== 01 PLINTH
B.set_collection("01_Plinth")
B.box("foundation_core", (0, 0.05, 0.20), (8.24, 6.96, 0.74), stone, bevel=0.07, segments=1)
stone_courses("plinth", -4.10, 4.10, -3.40, 3.50, 0.015, 0.63, stone, courses=2, thick=0.26, rng=rng)
for sx in (-1, 1):
    for sy, yy in ((1, 3.50), (-1, -3.40)):
        for k in range(2):
            B.box(f"quoin_{sx}_{sy}_{k}", (sx * 3.98, yy, 0.18 + k * 0.30), (0.50, 0.46, 0.285), stone, bevel=0.06, segments=1)

# =========================================================================== 02 GROUND-FLOOR WALLS
B.set_collection("02_Ground_Walls")
Z0, Z1 = 0.60, 3.58
fy, by, sxw = 3.50, -3.40, 4.10
front_open = [(-3.55, -0.55, 1.18, 2.92), (0.60, 1.72, 0.64, 2.86), (2.45, 3.68, 1.25, 2.78)]
back_open = [(-2.95, -1.65, 1.32, 2.70), (0.95, 2.30, 1.32, 2.70)]
left_open = [(-1.25, 0.35, 1.35, 2.70)]
right_open = [(-0.80, 0.60, 1.35, 2.70), (1.35, 2.55, 1.35, 2.70)]
wall_x("gf_front", -4.10, 4.10, fy, 0.26, Z0, Z1, front_open, plaster)
wall_x("gf_back", -4.10, 4.10, by, 0.26, Z0, Z1, back_open, plaster)
wall_y("gf_left", -3.40, 3.50, -sxw, 0.26, Z0, Z1, left_open, plaster)
wall_y("gf_right", -3.40, 3.50, sxw, 0.26, Z0, Z1, right_open, plaster)
window("y", fy, 2.45, 3.68, 1.25, 2.78, +1, oak, stone, glow_honey, cols=2, rows=2, name="gf_front_win")
for i, (a, b, wz0, wz1) in enumerate(back_open):
    window("y", by, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"gf_back_win{i}")
window("x", -sxw, -1.25, 0.35, 1.35, 2.70, -1, oak, stone, glow_honey, cols=2, rows=2, name="gf_left_win")
for i, (a, b, wz0, wz1) in enumerate(right_open):
    window("x", sxw, a, b, wz0, wz1, +1, oak, stone, glow_honey, cols=2, rows=2, name=f"gf_right_win{i}")

# Ground-floor timber framing
for sx in (-1, 1):
    for yy in (fy + 0.035, by - 0.035):
        B.box(f"gf_post_corner_{sx}_{yy>0}", (sx * 4.0, yy, 2.03), (0.20, 0.15, 2.72), oak, bevel=0.026)
    B.box(f"gf_side_plate_top{sx}", (sx * (sxw + 0.02), 0.05, 3.39), (0.15, 6.86, 0.20), oak, bevel=0.024)
    B.box(f"gf_side_plate_bot{sx}", (sx * (sxw + 0.02), 0.05, 0.72), (0.15, 6.82, 0.17), oak, bevel=0.024)
    # diagonal braces on side walls outside window zones
    B.beam(f"gf_side_brace_a{sx}", (sx * (sxw + 0.045), -3.18, 0.86), (sx * (sxw + 0.045), -2.25, 1.72), 0.115, 0.12, oak, bevel=0.022)
    B.beam(f"gf_side_brace_b{sx}", (sx * (sxw + 0.045), 0.55, 1.86), (sx * (sxw + 0.045), 1.26, 2.56), 0.105, 0.12, oak, bevel=0.022)
    B.beam(f"gf_side_brace_c{sx}", (sx * (sxw + 0.045), 3.22, 2.6), (sx * (sxw + 0.045), 2.72, 3.1), 0.11, 0.12, oak, bevel=0.022)
    B.box(f"gf_side_stud{sx}_a", (sx * (sxw + 0.035), -2.95, 2.0), (0.13, 0.16, 2.58), oak, bevel=0.022)
    B.box(f"gf_side_stud{sx}_b", (sx * (sxw + 0.035), 0.85, 2.0), (0.13, 0.16, 2.58), oak, bevel=0.022)
B.box("gf_front_plate_top", (0, fy + 0.025, 3.39), (8.22, 0.15, 0.20), oak, bevel=0.024, segments=1)
B.box("gf_back_plate_top", (0, by - 0.025, 3.39), (8.22, 0.145, 0.20), oak, bevel=0.024)
B.box("gf_back_plate_bot", (0, by - 0.025, 0.72), (8.20, 0.145, 0.17), oak, bevel=0.024)
for x in (-2.30, -0.85, 1.64, 3.9):
    B.box(f"gf_back_stud_{x}", (x, by - 0.03, 2.02), (0.16, 0.12, 2.6), oak, bevel=0.022)
B.beam("gf_back_brace_l", (-3.95, by - 0.055, 0.84), (-3.12, by - 0.055, 1.62), 0.11, 0.12, oak, bevel=0.022)
B.beam("gf_back_brace_r", (3.95, by - 0.055, 2.48), (3.10, by - 0.055, 3.28), 0.11, 0.12, oak, bevel=0.022)
# shopfront posts, lintel and oak serving sill
for i, x in enumerate((-3.645, -0.455)):
    B.box(f"shop_post{i}", (x, fy + 0.045, 2.04), (0.19, 0.16, 2.76), oak, bevel=0.028, segments=1)
B.box("shop_header", (-2.05, fy + 0.06, 3.085), (3.42, 0.18, 0.25), oak, bevel=0.032, segments=1)
B.box("shop_header_step", (-2.05, fy + 0.13, 3.235), (3.20, 0.13, 0.09), oak, bevel=0.022)
B.box("shop_sill_beam", (-2.05, fy - 0.035, 1.105), (3.04, 0.34, 0.15), oak, bevel=0.028, segments=1)
for i, x in enumerate((-3.38, -2.72, -2.05, -1.38, -0.71)):
    B.beam(f"shop_sill_corbel{i}", (x, fy - 0.14, 0.86), (x, fy - 0.14, 1.06), 0.105, 0.13, oak, bevel=0.02)
    B.extrude_poly(f"shop_sill_scroll{i}", [(-0.13, 0), (0.12, 0), (0.13, 0.10), (0.06, 0.17), (0, 0.10)], 0.10, oak, origin=(x, fy + 0.02, 0.91), U=(0, -1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.016)

# =========================================================================== 03 DOOR
B.set_collection("03_Door")
door_x0, door_x1 = 0.60, 1.72
B.box("door_case_l", (door_x0 - 0.075, fy + 0.055, 1.78), (0.15, 0.17, 2.30), oak, bevel=0.028, segments=1)
B.box("door_case_r", (door_x1 + 0.075, fy + 0.055, 1.78), (0.15, 0.17, 2.30), oak, bevel=0.028, segments=1)
B.box("door_case_top", (1.16, fy + 0.07, 2.96), (1.60, 0.22, 0.20), oak, bevel=0.036, segments=1)
B.extrude_poly("door_pediment", [(-0.86, 0), (0.86, 0), (0.56, 0.19), (0, 0.34), (-0.56, 0.19)], 0.16, oak, origin=(1.16, fy + 0.10, 3.05), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
B.extrude_poly("door_pediment_inset", [(-0.46, 0), (0.46, 0), (0, 0.19)], 0.07, brass, origin=(1.16, fy + 0.185, 3.08), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
B.box("door_reveal_l", (door_x0 + 0.05, fy - 0.06, 1.80), (0.10, 0.27, 2.2), oak, bevel=0.018)
B.box("door_reveal_r", (door_x1 - 0.05, fy - 0.06, 1.80), (0.10, 0.27, 2.2), oak, bevel=0.018)
B.box("door_reveal_top", (1.16, fy - 0.06, 2.82), (1.02, 0.27, 0.10), oak, bevel=0.018)
B.box("door_transom", (1.16, fy - 0.045, 2.70), (0.95, 0.04, 0.21), glow_honey, bevel=0.01)
for k in range(4):
    B.box(f"transom_bar{k}", (0.83 + k * 0.22, fy - 0.0, 2.70), (0.045, 0.055, 0.23), oak, bevel=0.01)
B.box("transom_sill", (1.16, fy + 0.01, 2.575), (1.02, 0.09, 0.065), oak, bevel=0.018)
db, dt = 0.68, 2.54
for k in range(6):
    pw = 0.174
    px = door_x0 + 0.055 + pw / 2 + k * (pw + 0.006)
    B.box(f"door_plank{k}", (px, fy - 0.095, (db + dt) / 2), (pw, 0.085, dt - db), ruby, bevel=0.017, segments=1)
    B.box(f"door_panel_up{k}", (px, fy - 0.04, 1.95), (pw - 0.062, 0.04, 0.67), ruby, bevel=0.022, segments=1)
    B.box(f"door_panel_lo{k}", (px, fy - 0.04, 1.10), (pw - 0.062, 0.04, 0.45), ruby, bevel=0.022, segments=1)
for hi, zz in enumerate((1.02, 2.24)):
    B.box(f"strap_hinge{hi}", (1.03, fy - 0.002, zz), (0.86, 0.04, 0.07), iron, bevel=0.012)
    B.extrude_poly(f"hinge_spear{hi}", [(0, -0.062), (0.21, 0), (0, 0.062)], 0.045, iron, origin=(1.42, fy - 0.002, zz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.01)
    for rv in range(5):
        B.sphere_uv(f"hinge_rivet{hi}_{rv}", (0.70 + rv * 0.155, fy + 0.02, zz), (0.025, 0.018, 0.025), iron, segments=8, rings=5)
B.sphere_uv("door_knob_boss", (1.56, fy - 0.012, 1.58), (0.082, 0.04, 0.082), brass, segments=14, rings=7)
B.ring_torus("door_knob_ring", (1.56, fy + 0.052, 1.52), 0.08, 0.02, brass, segments=18, sides=7, axis="Y")
for k in range(4):
    B.sphere_uv(f"door_stud{k}", (0.83 + k * 0.22, fy - 0.0, 2.52), (0.024, 0.02, 0.024), brass, segments=8, rings=5)
B.box("door_step_top", (1.16, fy + 0.30, 0.585), (1.66, 0.58, 0.17), stone, bevel=0.055, segments=1)
B.box("door_step_lower", (1.16, fy + 0.66, 0.445), (1.94, 0.56, 0.13), stone, bevel=0.05, segments=1)
B.box("door_step_foot", (1.16, fy + 0.95, 0.035), (2.22, 0.48, 0.09), stone, bevel=0.04, segments=1)

# =========================================================================== 04 BAKERY INTERIOR
B.set_collection("04_Bakery_Interior")
# floor boards, side returns, ceiling and back wall form a real room behind the opening
for k in range(6):
    B.box(f"shop_floor_plank{k}", (-3.15 + k * 0.56, 0.84, 0.615), (0.54, 5.02, 0.085), oak, bevel=0.016)
B.box("shop_back_wall", (-1.62, -1.74, 2.06), (3.34, 0.18, 2.92), hearth_plaster, bevel=0.02)
B.box("shop_side_wall_l", (-3.30, 0.84, 2.06), (0.14, 5.10, 2.92), hearth_plaster, bevel=0.02)
B.box("shop_side_wall_r", (0.07, 0.84, 2.06), (0.14, 5.10, 2.92), hearth_plaster, bevel=0.02)
B.box("shop_ceiling", (-1.62, 0.84, 3.50), (3.40, 5.12, 0.12), oak, bevel=0.02)
for x in (-2.9, -1.6, -0.3):
    B.box(f"shop_ceiling_beam_{x}", (x, 0.84, 3.38), (0.17, 5.08, 0.19), oak, bevel=0.025)
for yy in (-1.30, -0.15, 1.05, 2.25):
    B.box(f"shop_back_post_{yy}", (0.0, yy, 2.0), (0.10, 0.15, 2.72), oak, bevel=0.02)
for yy in (-0.2, 1.4, 2.75):
    B.box(f"shop_back_tie_{yy}", (-1.60, yy, 3.25), (3.25, 0.10, 0.12), oak, bevel=0.02)

# --- dome oven at back-left
OX, OY = -2.55, -1.12
B.box("oven_plinth", (OX, -1.13, 0.875), (1.38, 0.88, 0.58), stone, bevel=0.065, segments=1)
B.box("oven_plinth_cap", (OX, -1.11, 1.185), (1.48, 0.98, 0.085), stone, bevel=0.04, segments=1)
B.sphere_uv("oven_dome", (OX, OY, 1.21), (0.70, 0.50, 0.61), terracotta, segments=24, rings=12)
# copper ribs following the ellipsoid dome
for ri, xoff in enumerate((-0.43, 0.0, 0.43)):
    pts = []
    for j in range(11):
        th = PI * j / 10
        pts.append((OX + xoff, OY + 0.515 * math.cos(th) * (1 - (xoff / 0.74) ** 2 * 0.35), 1.21 + 0.62 * math.sin(th) * math.sqrt(max(0.2, 1 - (xoff / 0.75) ** 2))))
    B.tube(f"oven_rib{ri}", pts, 0.024, 7, copper)
# oven mouth: dark interior + embers + terracotta arch + stone jambs
B.box("oven_mouth_dark", (OX, -0.615, 1.385), (0.52, 0.10, 0.32), glass_dark, bevel=0.015)
arch_pts = [(0.27 * math.cos(PI * j / 10), 0.27 * math.sin(PI * j / 10)) for j in range(11)] + [(-0.0, 0.0)]
B.extrude_poly("oven_mouth_arch", arch_pts, 0.11, glass_dark, origin=(OX, -0.62, 1.44), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
B.ring_torus("oven_arch_ring", (OX, -0.635, 1.44), 0.31, 0.062, terracotta, segments=22, sides=7, axis="Y", arc=PI)
for s in (-1, 1):
    B.box(f"oven_arch_jamb{s}", (OX + s * 0.31, -0.635, 1.30), (0.12, 0.16, 0.26), terracotta, bevel=0.03, segments=1)
for k in range(5):
    B.sphere_uv(f"oven_ember{k}", (OX - 0.17 + k * 0.085, -0.57, 1.265 + (k % 2) * 0.025), (0.07, 0.035, 0.04), glow_lantern, segments=8, rings=5)
B.box("oven_hearth_lip", (OX, -0.53, 1.235), (0.72, 0.30, 0.075), stone, bevel=0.03, segments=1)
B.tube("oven_flue", [(OX, OY, 1.76), (OX, OY - 0.03, 2.2), (OX, OY - 0.06, 2.8), (OX, OY - 0.06, 3.42)], 0.105, 12, copper)
B.ring_torus("oven_flue_collar", (OX, OY - 0.02, 1.98), 0.12, 0.032, brass, segments=18, sides=7)
# peel leaning on the oven plinth
B.box("baker_peel_blade", (OX + 0.94, -1.02, 1.10), (0.26, 0.035, 0.32), oak, bevel=0.03, rot=(0, 0.16, 0))
B.tube("baker_peel_handle", [(OX + 1.00, -1.00, 1.24), (OX + 1.08, -0.96, 1.86)], 0.028, 8, oak)

# --- back shelving with crocks, loaves and jars
SH_X0, SH_X1, SH_Y = -1.66, 0.0, -1.52
for zz in (1.62, 2.12, 2.62):
    B.box(f"shelf_board_{zz}", ((SH_X0 + SH_X1) / 2, SH_Y, zz), (SH_X1 - SH_X0, 0.30, 0.055), oak, bevel=0.018)
    for k, bx in enumerate((-1.55, -1.18, -0.48, -0.10)):
        B.extrude_poly(f"shelf_bracket_{zz}_{k}", [(-0.04, 0), (0.04, 0), (0.04, -0.16), (0.0, -0.22), (-0.04, -0.16)], 0.06, oak, origin=(bx, -1.60, zz - 0.025), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.012)
for bx in (SH_X0 + 0.04, SH_X1 - 0.03):
    B.box(f"shelf_post_{bx}", (bx, -1.62, 2.20), (0.075, 0.10, 2.02), oak, bevel=0.02)


def jar(name, x, y, z0, h, r, mat, lid=brass, sides=15):
    prof = [(r * 0.82, 0.0), (r, 0.06 * h), (r, 0.58 * h), (r * 0.86, 0.72 * h), (r * 0.62, 0.84 * h), (r * 0.60, 0.96 * h), (r * 0.70, h)]
    B.lathe(name + "_body", prof, sides, mat, center=(x, y, z0), smooth=True)
    B.lathe(name + "_lid", [(0.0, h + 0.035), (r * 0.66, h + 0.035), (r * 0.72, h), (r * 0.66, h - 0.012)], sides, lid, center=(x, y, z0), smooth=False)


def small_loaf(name, x, y, z, sx=0.28, sy=0.13, sz=0.12, rotz=0.0, mat=bread_crust):
    obj = B.sphere_uv(name, (x, y, z), (sx, sy, sz), mat, segments=14, rings=9)
    if rotz:
        R = Matrix.Rotation(rotz, 4, "Z")
        obj.data.transform(Matrix.Translation(Vector((x, y, z))) @ R @ Matrix.Translation(-Vector((x, y, z))))
        obj.data.update()
    # three pale scoring ridges across the crust
    ca, sa = math.cos(rotz), math.sin(rotz)
    for ci in (-0.1, 0.0, 0.1):
        B.box(f"{name}_score{ci}", (x + ca * ci * sx * 2.0, y + sa * ci * sx * 2.0, z + sz * 0.78), (0.035, sy * 0.82, 0.022), bread_pale, rot=(0, 0, rotz + 0.5), bevel=0.008)


# shelf 1 (top z = 1.6475): big boules & crocks
ztop = 1.6475
for i, (x, mat, h, r) in enumerate([(-1.52, ceramic_blue, 0.25, 0.085), (-1.31, bread_pale, 0.19, 0.095), (-1.07, terracotta, 0.22, 0.075), (-0.86, ceramic_blue, 0.17, 0.08), (-0.60, bread_pale, 0.24, 0.088)]):
    jar(f"shelfA_jar{i}", x, -1.50, ztop, h, r, mat, brass if i % 2 else terracotta)
for i, x in enumerate((-1.24, -0.84, -0.46, -0.18)):
    B.sphere_uv(f"shelfA_boule{i}", (x, -1.50, ztop + 0.105), (0.145, 0.125, 0.108), bread_crust if i % 2 else bread_pale, segments=14, rings=8)
# shelf 2 (top z = 2.1475): bread loaves in a row + jars
ztop = 2.1475
for i in range(4):
    small_loaf(f"shelfB_loaf{i}", -1.45 + i * 0.36, -1.50, ztop + 0.10, sx=0.23, sy=0.115, sz=0.10, rotz=0.10 * (i - 1.5), mat=bread_crust if i % 2 == 0 else bread_pale)
for i, (x, mat, h, r) in enumerate([(-0.28, ceramic_blue, 0.22, 0.075), (-0.10, terracotta, 0.19, 0.068)]):
    jar(f"shelfB_jar{i}", x, -1.51, ztop, h, r, mat, brass)
# shelf 3: plates, small jars, stacked pies
ztop = 2.6475
for i, (x, mat, h, r) in enumerate([(-1.55, ceramic_blue, 0.20, 0.07), (-1.36, ceramic_blue, 0.25, 0.075), (-1.14, terracotta, 0.17, 0.07), (-0.95, bread_pale, 0.21, 0.08), (-0.73, ceramic_blue, 0.18, 0.065), (-0.53, terracotta, 0.23, 0.072)]):
    jar(f"shelfC_jar{i}", x, -1.50, ztop, h, r, mat, brass if i % 2 == 0 else terracotta)
for i in range(3):
    B.lathe(f"shelfC_plate{i}", [(0.0, 0.015), (0.10, 0.015), (0.135, 0.035), (0.13, 0.045), (0.07, 0.025), (0.0, 0.025)], 18, bread_pale, center=(-0.29, -1.50, ztop + i * 0.03), smooth=False)

# --- counter and paneled shop front
CT_X0, CT_X1, CT_Y = -3.45, -0.42, 3.10
B.box("counter_cabinet", ((CT_X0 + CT_X1) / 2, CT_Y + 0.05, 0.855), (CT_X1 - CT_X0, 0.55, 0.535), oak, bevel=0.03, segments=1)
B.box("counter_top", ((CT_X0 + CT_X1) / 2, CT_Y - 0.02, 1.135), (CT_X1 - CT_X0 + 0.16, 0.78, 0.085), oak, bevel=0.034, segments=2)
B.box("counter_top_lip", ((CT_X0 + CT_X1) / 2, CT_Y + 0.37, 1.10), (CT_X1 - CT_X0 + 0.20, 0.075, 0.115), oak, bevel=0.024)
for k in range(5):
    px = CT_X0 + 0.31 + k * 0.59
    B.box(f"counter_panel{k}", (px, CT_Y + 0.332, 0.855), (0.46, 0.045, 0.39), oak, bevel=0.03, segments=1)
    B.box(f"counter_panel_inset{k}", (px, CT_Y + 0.36, 0.855), (0.34, 0.025, 0.27), ruby, bevel=0.022, segments=1)
for k in range(6):
    px = CT_X0 + 0.03 + k * 0.59
    B.box(f"counter_stile{k}", (px, CT_Y + 0.34, 0.855), (0.08, 0.065, 0.49), oak, bevel=0.02)
CZT = 1.1775
# display: three loaves on a board, two pies, a crock of preserves, cheese wheel
B.box("counter_board", (-3.02, CT_Y + 0.035, CZT + 0.02), (0.84, 0.42, 0.04), oak, bevel=0.015)
for i, (dx, rotz) in enumerate([(-0.24, 0.18), (0.02, -0.12), (0.26, 0.22)]):
    small_loaf(f"counter_loaf{i}", -3.02 + dx, CT_Y + 0.035 + (0.06 if i == 1 else 0), CZT + 0.115, sx=0.255, sy=0.125, sz=0.108, rotz=rotz, mat=bread_crust if i != 1 else bread_pale)


def pie(name, x, y, z, r=0.19):
    # shallow brass pie dish with crimped crust rim, red filling and pale lattice
    B.lathe(name + "_dish", [(0.0, 0.0), (r * 0.80, 0.0), (r * 0.98, 0.055), (r * 1.04, 0.075), (r * 0.99, 0.08), (r * 0.72, 0.035), (0.0, 0.035)], 22, brass, center=(x, y, z), smooth=False)
    B.lathe(name + "_crust", [(0.0, 0.065), (r * 0.84, 0.065), (r * 0.97, 0.09), (r * 0.94, 0.105), (0.0, 0.085)], 22, bread_pale, center=(x, y, z), smooth=False)
    B.lathe(name + "_rim", [(0.0, 0.0), (r * 0.15, 0.0)], 4, bread_pale, center=(x, y, z), smooth=False) if False else None
    B.ring_torus(name + "_crimped_rim", (x, y, z + 0.10), r * 0.94, 0.033, bread_crust, segments=24, sides=7)
    B.lathe(name + "_filling", [(0.0, 0.108), (r * 0.80, 0.108)], 22, bloom_red, center=(x, y, z), smooth=False)
    for k in range(-2, 3):
        L = 2 * math.sqrt(max(0.0, (r * 0.79) ** 2 - (k * r * 0.26) ** 2))
        if L > 0.03:
            for s in (-1, 1):
                B.box(f"{name}_lat{k}_{s}", (x, y, z + 0.132), (0.032, L, 0.022), bread_pale, rot=(0, 0, s * PI / 4), bevel=0.008)


pie("counter_pie_a", -2.02, CT_Y + 0.04, CZT, r=0.20)
pie("counter_pie_b", -2.42, CT_Y + 0.02, CZT, r=0.155)
# second board with a cheese wheel, stacked plates, small crock
B.box("counter_board_b", (-1.05, CT_Y + 0.04, CZT + 0.02), (0.92, 0.42, 0.04), oak, bevel=0.015)
B.lathe("cheese_wheel", [(0.0, 0.0), (0.185, 0.0), (0.195, 0.03), (0.19, 0.125), (0.175, 0.14), (0.0, 0.14)], 24, cheese_gold, center=(-1.31, CT_Y + 0.04, CZT + 0.04), smooth=True)
B.extrude_poly("cheese_wedge_cut", [(0, 0), (0.095, 0), (0.04, 0.11), (0, 0.11)], 0.038, bloom_cream, origin=(-1.09, CT_Y + 0.12, CZT + 0.09), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012) if False else None
jar("counter_crock", -0.92, CT_Y + 0.0, CZT + 0.04, 0.27, 0.10, ceramic_blue, brass)
jar("counter_crock_small", -0.70, CT_Y + 0.10, CZT + 0.04, 0.17, 0.075, bread_pale, terracotta)
# basket of bread rolls on the left end
B.lathe("roll_basket", [(0.0, 0.0), (0.23, 0.0), (0.30, 0.10), (0.33, 0.20), (0.31, 0.21), (0.28, 0.10), (0.20, 0.025), (0.0, 0.025)], 22, oak, center=(-3.67, CT_Y - 0.02, CZT + 0.04), smooth=False) if False else None
for i, (bx, bz, mat) in enumerate([(-3.05, CZT + 0.10, bread_crust), (-3.02, CZT + 0.19, bread_pale), (-3.09, CZT + 0.20, bread_crust)]):
    pass

# --- hanging sausage rail and links
B.tube("sausage_rail", [(-3.22, 2.52, 3.08), (-0.66, 2.52, 3.08)], 0.024, 8, iron)
for k, px in enumerate([-3.28, -2.63, -1.98, -1.33, -0.68]):
    B.beam(f"sausage_rail_hanger{k}", (px, 2.52, 3.08), (px, 2.52, 3.34), 0.03, 0.03, iron, bevel=0.008)
for k in range(8):
    sx = -3.10 + k * 0.315
    for side in (0, 1):
        dx = 0.055 * (1 if side == 0 else -1)
        x0 = sx + dx
        zt = 3.075
        pts = [(x0, 2.52, zt), (x0 + 0.065, 2.535, zt - 0.115), (x0 + 0.075, 2.555, zt - 0.255), (x0 + 0.035, 2.575, zt - 0.375)]
        rs = [0.028, 0.050, 0.052, 0.036] if side == 0 else [0.026, 0.047, 0.049, 0.034]
        B.tube(f"sausage_{k}_{side}", pts, rs, 9, sausage)
    B.tube(f"sausage_hook{k}", [(sx, 2.52, 3.08), (sx, 2.52, 3.04)], 0.010, 6, iron)
    B.box(f"sausage_knot{k}", (sx, 2.525, 3.05), (0.045, 0.035, 0.05), bread_pale, bevel=0.012)
# dried herb bundles hanging at the right ceiling
for bi, (hx, hy) in enumerate([(-0.62, 2.92), (-0.42, 2.20)]):
    B.tube(f"herb_string{bi}", [(hx, hy, 3.36), (hx, hy, 3.04)], 0.012, 6, bread_pale)
    for j in range(6):
        a = j * math.tau / 6 + bi
        B.tube(f"herb_sprig{bi}_{j}", [(hx, hy, 3.05), (hx + math.cos(a) * 0.07, hy + math.sin(a) * 0.07, 2.92), (hx + math.cos(a) * 0.10, hy + math.sin(a) * 0.10, 2.74)], [0.013, 0.018, 0.008], 5, herb_green if j % 2 else herb_light)
    B.ring_torus(f"herb_tie{bi}", (hx, hy, 3.04), 0.028, 0.014, bloom_red, segments=12, sides=5)
# store barrel and flour sacks inside
barrel("shop_barrel", -0.28, 0.32, 0.625, 0.62, 0.25, oak, iron, lid=True, hoops=2, sides=16)
B.sphere_uv("flour_sack_a", (-3.05, 2.20, 0.84), (0.23, 0.18, 0.30), bread_pale, segments=12, rings=8)
B.sphere_uv("flour_sack_b", (-2.72, 2.48, 0.80), (0.20, 0.16, 0.26), bread_pale, segments=12, rings=8)
# small interior lantern hanging from ceiling
lantern("shop_lantern", -0.86, 2.15, 2.72, iron, glow_honey, s=0.68)
B.tube("shop_lantern_rod", [(-0.86, 2.15, 3.09), (-0.86, 2.15, 3.38)], 0.016, 6, iron)

# =========================================================================== 05 AWNING
B.set_collection("05_Awning")
AX0, AX1, NAWN = -3.82, -0.32, 16
strips = []
for k in range(16):
    x = AX0 + (k + 0.5) * (AX1 - AX0) / 16
    strips.append(bloom_cream if k % 2 == 0 else bloom_red)
    mat = strips[-1]
    B.box(f"awning_strip{k}", (x, 4.045, 2.905), ((AX1 - AX0) / 16 - 0.006, 0.026, 1.01), mat, rot=(-2.025, 0, 0), bevel=0.012, segments=1)
    B.box(f"awning_valance{k}", (x, 4.505, 2.615), ((AX1 - AX0) / 16 - 0.004, 0.024, 0.15), mat, bevel=0.01, segments=1)
    scallop = [(0.102 * math.cos(PI * j / 8), -0.095 * math.sin(PI * j / 8)) for j in range(9)]
    B.extrude_poly(f"awning_scallop{k}", scallop, 0.022, mat, origin=(x, 4.505, 2.545), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.006)
for i, rx in enumerate((AX0 + 0.02, (AX0 + AX1) / 2, AX1 - 0.02)):
    B.tube(f"awning_rod{i}", [(rx, 3.62, 3.13), (rx, 4.00, 2.96), (rx, 4.515, 2.695)], 0.021, 7, iron)
B.tube("awning_front_bar", [(AX0 - 0.02, 4.52, 2.68), (AX1 + 0.02, 4.52, 2.68)], 0.022, 7, iron)
for i, rx in enumerate((AX0 + 0.02, AX1 - 0.02)):
    # scrolled iron brackets under the ends
    pts = [(rx, 3.605, 3.04), (rx, 3.72, 2.93), (rx, 3.86, 2.95), (rx, 3.94, 3.05), (rx, 3.86, 3.115)]
    B.tube(f"awning_bracket_scroll{i}", pts, 0.022, 7, iron)

# =========================================================================== 06 UPPER STOREY + JETTY
B.set_collection("06_Upper_Storey")
UF0, UF1 = 3.62, 6.20
ux, uyf, uyb = 4.45, 3.95, -3.35
BAY_X0, BAY_X1, BAY_C, BAY_Y, BAY_Z1 = -2.35, 1.85, -0.25, 4.32, 7.20
B.box("jetty_deck", (0, 0.49, 3.60), (9.16, 7.94, 0.22), oak, bevel=0.035, segments=1)
B.box("bressummer_front", (0, 3.72, 3.57), (9.20, 0.24, 0.30), oak, bevel=0.035, segments=1)
B.box("bressummer_back", (0, -3.44, 3.57), (9.20, 0.21, 0.28), oak, bevel=0.03, segments=1)
for sx in (-1, 1):
    B.box(f"bressummer_side{sx}", (sx * 4.58, 0.33, 3.57), (0.22, 7.6, 0.30), oak, bevel=0.035, segments=1)
for k in range(12):
    xx = -4.32 + k * 0.785
    B.box(f"jetty_joist_front{k}", (xx, 4.38, 3.585), (0.12, 0.32, 0.17), oak, bevel=0.024)
for sx in (-1, 1):
    for k in range(9):
        yy = -3.25 + k * 0.88
        B.box(f"jetty_joist_side{sx}_{k}", (sx * 4.55, yy, 3.585), (0.30, 0.12, 0.17), oak, bevel=0.024)
for xx in (-4.28, -2.95, -1.62, -0.28, 1.06, 2.40, 3.74, 4.28):
    B.beam(f"jetty_corbel_f{xx}", (xx, 3.30, 3.20), (xx, 3.98, 3.60), 0.16, 0.17, oak, bevel=0.026)
    B.box(f"jetty_corbel_fcap{xx}", (xx, 3.99, 3.52), (0.25, 0.13, 0.17), oak, bevel=0.025)
for sx in (-1, 1):
    for yy in (-3.05, -1.70, -0.35, 1.0, 2.35, 3.72):
        B.beam(f"jetty_corbel_s{sx}_{yy}", (sx * 4.06, yy, 3.20), (sx * 4.53, yy, 3.60), 0.16, 0.17, oak, bevel=0.026)
        B.box(f"jetty_corbel_scap{sx}_{yy}", (sx * 4.55, yy, 3.52), (0.13, 0.25, 0.17), oak, bevel=0.025)
# upper walls with openings
uf_front_open = [(-3.72, -2.72, 4.58, 5.78), (2.15, 3.78, 4.58, 5.72)]
uf_back_open = [(-2.85, -1.50, 4.55, 5.72), (1.00, 2.35, 4.55, 5.72)]
uf_left_open = [(-2.05, -0.65, 4.55, 5.75), (0.65, 1.95, 4.55, 5.75)]
uf_right_open = [(-2.20, -0.90, 4.55, 5.75), (0.60, 1.90, 4.55, 5.75)]
wall_x("uf_front", -ux, ux, uyf, 0.24, UF0, UF1, uf_front_open, plaster)
wall_x("uf_back", -ux, ux, uyb, 0.24, UF0, UF1, uf_back_open, plaster)
wall_y("uf_left", -3.30, 3.90, -ux, 0.24, UF0, UF1, uf_left_open, plaster)
wall_y("uf_right", -3.30, 3.90, ux, 0.24, UF0, UF1, uf_right_open, plaster)
for name, a, b, zz0, zz1, cols in [("uf_front_l", -3.72, -2.72, 4.58, 5.78, 2), ("uf_front_r", 2.15, 3.78, 4.58, 5.72, 3)]:
    window("y", uyf, a, b, zz0, zz1, +1, oak, stone, glow_honey, cols=cols, rows=2, name=name)
for i, (a, b, wz0, wz1) in enumerate(uf_back_open):
    window("y", uyb, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"uf_back_win{i}")
for i, (a, b, wz0, wz1) in enumerate(uf_left_open):
    window("x", -ux, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"uf_left_win{i}")
for i, (a, b, wz0, wz1) in enumerate(uf_right_open):
    window("x", ux, a, b, wz0, wz1, +1, oak, stone, glow_honey, cols=2, rows=2, name=f"uf_right_win{i}")

# half-timbering: front (outside bay), back, sides
for zz, hh in ((3.82, 0.20), (6.07, 0.22)):
    B.box(f"uf_front_rail_{zz}", (0, 4.075, zz), (9.0, 0.15, hh), oak, bevel=0.028, segments=1)
    B.box(f"uf_back_rail_{zz}", (0, uyb - 0.055, zz), (9.0, 0.14, hh), oak, bevel=0.026, segments=1)
for xx in (-3.97, -3.52, -2.56, 1.98, 3.93, 4.34):
    B.box(f"uf_front_stud_{xx}", (xx, 4.075, 4.93), (0.17, 0.145, 2.16), oak, bevel=0.024)
for zz, hh in ((4.32, 0.115), (5.93, 0.115)):
    pass
# short front braces outside the bay
B.beam("uf_front_brace_l", (-3.93, 4.08, 5.90), (-3.52, 4.08, 5.08), 0.105, 0.13, oak, bevel=0.022)
B.beam("uf_front_brace_r", (3.92, 4.08, 5.08), (4.30, 4.08, 5.86), 0.105, 0.13, oak, bevel=0.022)
B.beam("uf_front_brace_l2", (-3.92, 4.08, 4.05), (-3.55, 4.08, 4.48), 0.105, 0.13, oak, bevel=0.022)
B.beam("uf_front_brace_r2", (3.93, 4.08, 4.05), (2.25, 4.08, 4.05), 0.105, 0.13, oak, bevel=0.022) if False else None
for zz, hh in ((3.82, 0.20), (6.07, 0.22)):
    for sx in (-1, 1):
        B.box(f"uf_side_rail{sx}_{zz}", (sx * (ux + 0.035), 0.30, zz), (0.15, 7.1, hh), oak, bevel=0.028, segments=1)
for sx in (-1, 1):
    for yy in (-3.22, 3.82, -2.16, -0.30, 0.45, 2.06):
        B.box(f"uf_side_stud{sx}_{yy}", (sx * (ux + 0.045), yy, 4.93), (0.145, 0.17, 2.16), oak, bevel=0.024)
    for yy, sgn in ((-2.95, 1), (-0.55, 1), (2.25, -1)):
        B.beam(f"uf_side_brace{sx}_{yy}", (sx * (ux + 0.05), yy, 4.08), (sx * (ux + 0.05), yy + sgn * 0.62, 4.78), 0.105, 0.13, oak, bevel=0.022)
for xx in (-4.34, -3.98, -2.98, -1.40, 0.90, 2.43, 3.9, 4.34):
    B.box(f"uf_back_stud_{xx}", (xx, uyb - 0.055, 4.93), (0.17, 0.135, 2.16), oak, bevel=0.024)
B.beam("uf_back_brace_a", (-3.94, uyb - 0.06, 5.88), (-3.05, uyb - 0.06, 5.02), 0.105, 0.13, oak, bevel=0.022)
B.beam("uf_back_brace_b", (-1.38, uyb - 0.06, 4.08), (-0.65, uyb - 0.06, 4.80), 0.105, 0.13, oak, bevel=0.022)
B.beam("uf_back_brace_c", (2.45, uyb - 0.06, 5.88), (3.25, uyb - 0.06, 5.06), 0.105, 0.13, oak, bevel=0.022)
# timber pegs at joint crossings
for (px, py, pz) in [(-3.5, 4.16, 4.02), (-2.56, 4.16, 4.02), (1.98, 4.16, 6.0), (3.93, 4.16, 4.0), (4.30, 4.16, 6.0), (-3.92, 4.16, 4.06), (3.92, 4.16, 5.9), (-3.50, 4.16, 5.98),
                     (-3.97, -3.43, 4.02), (-1.40, -3.43, 6.0), (2.43, -3.43, 4.0), (3.9, -3.43, 6.0), (-4.5, 0.45, 4.02), (-4.5, 2.06, 6.0), (4.5, -0.3, 4.0), (4.5, 3.82, 5.98)]:
    B.sphere_uv(f"peg_{px}_{py}_{pz}", (px, py, pz), (0.032, 0.03, 0.032), oak, segments=8, rings=5)

# =========================================================================== 07 CROSS-GABLE BAY & SIGN
B.set_collection("07_Cross_Gable")
wall_x("bay_front", BAY_X0, BAY_X1, BAY_Y, 0.24, UF0, BAY_Z1, [(-1.78, 0.18, 4.62, 6.08), (0.68, 1.48, 4.86, 6.05)], plaster)
for sx, xx in ((-1, BAY_X0 + 0.10), (1, BAY_X1 - 0.10)):
    B.box(f"bay_cheek{sx}", (xx, (uyf + BAY_Y) / 2 + 0.12, (UF0 + BAY_Z1) / 2), (0.20, 0.58, BAY_Z1 - UF0), plaster, bevel=0.022)
window("y", BAY_Y, -1.78, 0.18, 4.62, 6.08, +1, oak, stone, glow_honey, cols=3, rows=3, name="bay_window_main")
window("y", BAY_Y, 0.68, 1.48, 4.86, 6.05, +1, oak, stone, glow_honey, cols=1, rows=2, name="bay_window_side")
# gable triangle above bay
B.extrude_poly("bay_gable_triangle", [(-2.10, 0), (2.10, 0), (0, 2.95)], 0.24, plaster, origin=(BAY_C, BAY_Y, BAY_Z1), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
# bay timber frame
YT = BAY_Y + 0.155
for xx in (BAY_X0 + 0.10, BAY_X1 - 0.10):
    B.box(f"bay_corner_post_{xx}", (xx, YT - 0.02, 5.40), (0.21, 0.14, 3.56), oak, bevel=0.028, segments=1)
for zz, hh in ((3.82, 0.22), (4.44, 0.15), (6.21, 0.15), (7.09, 0.21)):
    B.box(f"bay_rail_{zz}", (BAY_C, YT, zz), (4.18, 0.145, hh), oak, bevel=0.028, segments=1)
for xx, z0, z1 in [(-2.06, 4.50, 6.22), (0.43, 4.50, 6.22), (1.62, 4.50, 6.22), (-2.06, 6.25, 7.08), (1.68, 6.25, 7.08)]:
    B.box(f"bay_stud_{xx}_{z0}", (xx, YT, (z0 + z1) / 2), (0.135, 0.135, z1 - z0), oak, bevel=0.022)
B.beam("bay_brace_low_l", (-2.12, YT, 4.50), (-1.88, YT, 4.78), 0.095, 0.12, oak, bevel=0.02)
B.beam("bay_brace_low_r", (1.72, YT, 4.50), (1.88, YT, 4.84), 0.095, 0.12, oak, bevel=0.02)
B.beam("bay_corner_brace_l", (-2.24, YT, 6.95), (-1.92, YT, 6.75), 0.09, 0.12, oak, bevel=0.02) if False else None
# oval punched-copper/brass frieze mounts at both ends of the sign
for xx in (-2.03, 1.53):
    B.lathe(f"frieze_boss_{xx}", [(0.0, 0.0), (0.095, 0.0), (0.115, 0.025), (0.085, 0.055), (0.0, 0.065)], 18, brass, center=(xx, YT + 0.075, 6.64), smooth=True) if False else None
    B.sphere_uv(f"frieze_boss_{xx}", (xx, YT + 0.04, 6.64), (0.095, 0.055, 0.095), brass, segments=16, rings=8)
# sign board and raised Georgia text
SIGN_Z = 6.635
B.box("sign_board", (BAY_C, BAY_Y + 0.145, SIGN_Z), (3.56, 0.095, 0.51), oak, bevel=0.045, segments=2)
B.box("sign_board_step", (BAY_C, BAY_Y + 0.20, SIGN_Z), (3.36, 0.035, 0.37), oak, bevel=0.03, segments=1)
for sx in (-1, 1):
    for sz in (-1, 1):
        B.sphere_uv(f"sign_rosette_{sx}_{sz}", (BAY_C + sx * 1.64, BAY_Y + 0.20, SIGN_Z + sz * 0.185), (0.035, 0.03, 0.035), brass, segments=10, rings=6)
B.text_mesh("sign_text", "Hearth & Crumb", (BAY_C, BAY_Y + 0.232, SIGN_Z - 0.006), (PI / 2, 0, PI), 0.268, brass, font_path=FONT, extrude=0.024, bevel=0.007)
# decimate the hero lettering lightly while keeping the raised serifs readable
_txt = bpy.data.objects.get("sign_text")
if _txt is not None:
    _dm = _txt.modifiers.new("LOD", "DECIMATE")
    _dm.ratio = 0.25
    bpy.context.view_layer.objects.active = _txt
    for _o in bpy.context.selected_objects:
        _o.select_set(False)
    _txt.select_set(True)
    bpy.ops.object.modifier_apply(modifier=_dm.name)
# gable timbering
B.box("bay_tie_beam", (BAY_C, BAY_Y + 0.155, 7.24), (4.36, 0.145, 0.20), oak, bevel=0.028, segments=1)
B.box("bay_collar", (BAY_C, BAY_Y + 0.155, 8.42), (2.30, 0.145, 0.185), oak, bevel=0.028, segments=1)
B.box("bay_kingpost", (BAY_C, BAY_Y + 0.16, 9.24), (0.16, 0.14, 1.65), oak, bevel=0.026)
for s in (-1, 1):
    B.beam(f"bay_gable_strut{s}", (BAY_C + s * 1.12, BAY_Y + 0.155, 8.46), (BAY_C + s * 0.07, BAY_Y + 0.155, 9.34), 0.125, 0.14, oak, bevel=0.024)
    B.box(f"bay_queen_stud{s}", (BAY_C + s * 0.92, BAY_Y + 0.155, 7.86), (0.14, 0.135, 1.10), oak, bevel=0.022)
    B.beam(f"bay_tie_brace{s}", (BAY_C + s * 1.74, BAY_Y + 0.155, 7.30), (BAY_C + s * 1.12, BAY_Y + 0.155, 8.36), 0.12, 0.14, oak, bevel=0.024)
# round gable light
OCX, OGY, OCZ = BAY_C, BAY_Y + 0.165, 7.92
B.ring_torus("gable_oculus_frame", (OCX, OGY, OCZ), 0.295, 0.07, oak, segments=24, sides=8, axis="Y")
disc = [(0.245 * math.cos(a), 0.245 * math.sin(a)) for a in [i * math.tau / 24 for i in range(24)]]
B.extrude_poly("gable_oculus_glass", disc, 0.05, glow_honey, origin=(OCX, OGY, OCZ), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
B.box("gable_oculus_mull_v", (OCX, OGY + 0.035, OCZ), (0.052, 0.05, 0.49), oak, bevel=0.011)
B.box("gable_oculus_mull_h", (OCX, OGY + 0.035, OCZ), (0.49, 0.05, 0.052), oak, bevel=0.011)

# bay roof: deck, individual slates, bargeboards, ridge, finial
RIDGE_X, RIDGE_Z, BAY_RIDGE_Y0, BAY_RIDGE_Y1 = BAY_C, 10.38, 0.56, 4.86
EAVE_LX, EAVE_RX, EAVE_Z, EAVE_Y = -2.65, 2.15, 7.08, 2.71
B.extrude_poly("bay_roof_deck_l", [(EAVE_LX, EAVE_Z - 0.075), (RIDGE_X, RIDGE_Z - 0.085), (RIDGE_X, RIDGE_Z - 0.01), (EAVE_LX, EAVE_Z + 0.005)], 4.34, oak, origin=(0, EAVE_Y, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
B.extrude_poly("bay_roof_deck_r", [(RIDGE_X, RIDGE_Z - 0.085), (EAVE_RX, EAVE_Z - 0.075), (EAVE_RX, EAVE_Z + 0.005), (RIDGE_X, RIDGE_Z - 0.01)], 4.34, oak, origin=(0, EAVE_Y, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
shingle_plane("bay_roof_l", (EAVE_LX, EAVE_Y, EAVE_Z), (0, 1, 0), (0.588, 0, 0.809), 4.34, 4.08, 0.40, 0.42, 0.50, [slate_a, slate_b, slate_b], 311, weights=[0.50, 0.30, 0.20])
shingle_plane("bay_roof_r", (EAVE_RX, EAVE_Y, EAVE_Z), (0, 1, 0), (-0.588, 0, 0.809), 4.34, 4.08, 0.40, 0.42, 0.50, [slate_a, slate_b, slate_b], 312, weights=[0.50, 0.30, 0.20])
for yy in (BAY_RIDGE_Y1 + 0.03, BAY_RIDGE_Y0 - 0.03):
    for s in (-1, 1):
        ex = RIDGE_X + s * 2.50
        ez = EAVE_Z - 0.045
        B.beam(f"bay_barge_{yy}_{s}", (RIDGE_X, yy, RIDGE_Z - 0.035), (ex, yy, ez), 0.22, 0.13, oak, up=(0, 1, 0), bevel=0.028)
        B.box(f"bay_barge_pendant_{yy}_{s}", (ex, yy, ez - 0.16), (0.15, 0.12, 0.23), oak, bevel=0.045)
    B.box(f"bay_barge_tie_{yy}", (RIDGE_X, yy, RIDGE_Z - 0.07), (0.31, 0.13, 0.20), oak, bevel=0.03)
# ridge cap barrel tiles along Y
B.tube("bay_ridge_cap", [(RIDGE_X, BAY_RIDGE_Y0 - 0.02, RIDGE_Z + 0.025), (RIDGE_X, 2.7, RIDGE_Z + 0.025), (RIDGE_X, BAY_RIDGE_Y1 + 0.02, RIDGE_Z + 0.025)], 0.072, 12, slate_b)
for k in range(9):
    yy = BAY_RIDGE_Y0 + 0.05 + k * 0.52
    B.ring_torus(f"bay_ridge_band{k}", (RIDGE_X, yy, RIDGE_Z + 0.025), 0.076, 0.018, copper, segments=12, sides=5, axis="Y") if False else None
# carved finial at the front apex
fin = [(0, 0), (0.095, 0.17), (0.045, 0.31), (0.125, 0.50), (0.055, 0.60), (0.036, 0.95), (0, 1.08), (-0.036, 0.95), (-0.055, 0.60), (-0.125, 0.50), (-0.045, 0.31), (-0.095, 0.17)]
B.extrude_poly("bay_finial", fin, 0.13, oak, origin=(RIDGE_X, BAY_RIDGE_Y1 + 0.04, RIDGE_Z + 0.01), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
B.sphere_uv("bay_finial_orb", (RIDGE_X, BAY_RIDGE_Y1 + 0.04, RIDGE_Z + 0.55), (0.085, 0.075, 0.085), brass, segments=14, rings=8)
# flower box under the bay window
flowerbox("bay_flowerbox", -0.80, BAY_Y + 0.12, 4.27, 1.82, oak, soil, herb_green, greens, blooms, cheese_gold, 831, tall=0.02)

# =========================================================================== 08 MAIN ROOF & CHIMNEY
B.set_collection("08_Roof")
MRX0, MRX1, MRIDGE_Y, MRIDGE_Z = -4.95, 4.95, 0.30, 9.20
FE_Y, FE_Z, BE_Y, BE_Z = 4.55, 6.02, -3.95, 6.02
SL_LEN = math.hypot(FE_Y - MRIDGE_Y, MRIDGE_Z - FE_Z)
up_front = (0, -(FE_Y - MRIDGE_Y) / SL_LEN, (MRIDGE_Z - FE_Z) / SL_LEN)
up_back = (0, (FE_Y - MRIDGE_Y) / SL_LEN, (MRIDGE_Z - FE_Z) / SL_LEN)
B.extrude_profile_x("main_roof_deck_front", [(FE_Y - 0.03, FE_Z - 0.075), (MRIDGE_Y, MRIDGE_Z - 0.085), (MRIDGE_Y, MRIDGE_Z - 0.01), (FE_Y - 0.04, FE_Z + 0.012)], MRX0, MRX1, oak, bevel=0.012)
B.extrude_profile_x("main_roof_deck_back", [(MRIDGE_Y, MRIDGE_Z - 0.085), (BE_Y + 0.03, BE_Z - 0.075), (BE_Y + 0.04, BE_Z + 0.012), (MRIDGE_Y, MRIDGE_Z - 0.01)], MRX0, MRX1, oak, bevel=0.012)
shingle_plane("main_roof_front", (0, FE_Y, FE_Z), (1, 0, 0), up_front, 9.90, SL_LEN, 0.43, 0.45, 0.52, [slate_a, slate_b, slate_b], 321, weights=[0.52, 0.30, 0.18])
shingle_plane("main_roof_back", (0, BE_Y, BE_Z), (1, 0, 0), up_back, 9.90, SL_LEN, 0.43, 0.45, 0.52, [slate_a, slate_b, slate_b], 322, weights=[0.52, 0.30, 0.18])
B.box("fascia_front", (0, FE_Y + 0.035, FE_Z - 0.06), (10.0, 0.10, 0.23), oak, bevel=0.026, segments=1)
B.box("fascia_back", (0, BE_Y - 0.035, BE_Z - 0.06), (10.0, 0.10, 0.23), oak, bevel=0.026, segments=1)
for s, ey, ez, upv in ((1, FE_Y, FE_Z, (0, -1, 0)), (-1, BE_Y, BE_Z, (0, 1, 0))):
    for k in range(15):
        xx = -4.65 + k * 0.664
        B.beam(f"main_rafter_{s}_{k}", (xx, ey - s * 0.06, ez - 0.08), (xx, ey - s * 0.88, ez + 0.54), 0.10, 0.14, oak, bevel=0.02)
# ridge cap tiles
ridge_profile = [(-math.cos(a) * 0.18, 9.27 + math.sin(a) * 0.18) for a in [PI * i / 10 for i in range(11)]] + [(0.15, 9.18), (-0.15, 9.18)]
for k in range(13):
    x0 = MRX0 - 0.02 + k * 0.762
    B.extrude_profile_x(f"main_ridge_cap{k}", [(y, z + (0.014 if k % 2 else 0)) for y, z in ridge_profile], x0 - 0.01, x0 + 0.735, slate_b, bevel=0.022)
for sx in (-1, 1):
    B.extrude_poly(f"main_ridge_finial{sx}", [(0, 0), (0.11, 0.22), (0.05, 0.42), (0.16, 0.64), (0.045, 0.58), (0, 0.82), (-0.045, 0.58), (-0.16, 0.64), (-0.05, 0.42), (-0.11, 0.22)], 0.15, oak, origin=(sx * 4.98, MRIDGE_Y, 9.34), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)

# side gables
for sx in (-1, 1):
    B.extrude_poly(f"side_gable{sx}", [(-3.65, 0), (3.65, 0), (0, 3.0)], 0.24, plaster, origin=(sx * 4.45, MRIDGE_Y, 6.20), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
    xo = sx * (ux + 0.155)
    B.box(f"side_gable_plate{sx}", (xo, MRIDGE_Y, 6.235), (0.145, 7.0, 0.20), oak, bevel=0.026, segments=1)
    B.box(f"side_gable_collar{sx}", (xo, MRIDGE_Y, 7.52), (0.145, 2.55, 0.17), oak, bevel=0.025)
    B.box(f"side_gable_king{sx}", (xo, MRIDGE_Y, 8.34), (0.145, 0.17, 1.60), oak, bevel=0.025)
    for s in (-1, 1):
        B.beam(f"side_gable_strut{sx}_{s}", (xo, MRIDGE_Y + s * 1.20, 7.56), (xo, MRIDGE_Y + s * 0.10, 8.28), 0.125, 0.14, oak, bevel=0.024)
        B.beam(f"side_gable_lowbrace{sx}_{s}", (xo, MRIDGE_Y + s * 1.95, 7.06), (xo, MRIDGE_Y + s * 1.25, 7.48), 0.11, 0.13, oak, bevel=0.022)
        B.beam(f"side_gable_post{sx}_{s}", (xo, MRIDGE_Y + s * 1.52, 6.32), (xo, MRIDGE_Y + s * 1.52, 7.44), 0.13, 0.14, oak, bevel=0.024)
    # attic vent roundel
    B.ring_torus(f"side_vent_frame{sx}", (xo, MRIDGE_Y, 6.92), 0.30, 0.066, oak, segments=22, sides=8, axis="X")
    B.extrude_poly(f"side_vent_disc{sx}", disc[:], 0.045, glass_dark, origin=(xo + sx * 0.01, MRIDGE_Y, 6.92), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0))
    for k in range(3):
        B.box(f"side_vent_louver{sx}_{k}", (xo + sx * 0.045, MRIDGE_Y, 6.78 + k * 0.14), (0.06, 0.49, 0.045), oak, rot=(0, sx * 0.4, 0), bevel=0.01)
    # bargeboards on both main slopes
    for s, ey in ((1, FE_Y), (-1, BE_Y)):
        B.beam(f"main_barge{sx}_{s}", (sx * 4.985, ey + s * 0.03, FE_Z - 0.03), (sx * 4.985, MRIDGE_Y, MRIDGE_Z - 0.03), 0.23, 0.135, oak, up=(1, 0, 0), bevel=0.028)
        B.box(f"main_barge_pendant{sx}_{s}", (sx * 4.985, ey + s * 0.04, FE_Z - 0.19), (0.13, 0.13, 0.25), oak, bevel=0.045)

# stone ridge chimney
B.set_collection("09_Chimney")
CX, CY = 3.35, MRIDGE_Y
B.box("chimney_core", (CX, CY, 9.60), (0.76, 0.70, 2.50), stone, bevel=0.04)
for cidx in range(8):
    zc = 8.52 + cidx * 0.265
    for sy in (-1, 1):
        if cidx % 2 == 0:
            B.box(f"chimney_fb_{cidx}_{sy}_a", (CX - 0.19, CY + sy * 0.315, zc), (0.38, 0.17, 0.245), stone, bevel=0.035, segments=1)
            B.box(f"chimney_fb_{cidx}_{sy}_b", (CX + 0.205, CY + sy * 0.315, zc), (0.42, 0.17, 0.245), stone, bevel=0.035, segments=1)
        else:
            B.box(f"chimney_fb_mid_{cidx}_{sy}", (CX, CY + sy * 0.315, zc), (0.90, 0.17, 0.245), stone, bevel=0.04, segments=1)
    for sx in (-1, 1):
        B.box(f"chimney_side_{cidx}_{sx}", (CX + sx * 0.375, CY, zc), (0.17, 0.74, 0.245), stone, bevel=0.035, segments=1)
B.box("chimney_corbel_a", (CX, CY, 10.66), (0.94, 0.88, 0.15), stone, bevel=0.045, segments=1)
B.box("chimney_corbel_b", (CX, CY, 10.79), (1.08, 1.00, 0.12), stone, bevel=0.04, segments=1)
B.box("chimney_cap", (CX, CY, 10.925), (1.16, 1.08, 0.14), stone, bevel=0.05, segments=1)
for i, dy in enumerate((-0.22, 0.22)):
    px, py, pz = CX + (0.10 if i == 0 else -0.08), CY + dy, 10.99
    B.lathe(f"chimney_pot{i}", [(0.115, 0), (0.14, 0.05), (0.14, 0.10), (0.115, 0.16), (0.11, 0.36), (0.14, 0.44), (0.16, 0.48), (0.12, 0.48)], 18, terracotta, center=(px, py, pz))
    B.lathe(f"chimney_pot_inner{i}", [(0.0, 0.48), (0.108, 0.48), (0.05, 0.47)], 18, glass_dark, center=(px, py, pz))
# small copper roof vent on rear-left slope
VX, VY, VZ = -3.30, -0.95, 7.96
B.tube("roof_vent_stack", [(VX, VY, VZ - 0.45), (VX, VY, VZ + 0.42)], 0.095, 12, copper)
B.lathe("roof_vent_cone", [(0.24, -0.03), (0.11, 0.16), (0.02, 0.25), (0.0, 0.27)], 16, copper, center=(VX, VY, VZ + 0.40), smooth=True)
B.ring_torus("roof_vent_collar", (VX, VY, VZ + 0.01), 0.13, 0.035, copper, segments=18, sides=7)

# =========================================================================== 10 GUTTERS, WATER BUTT, BARRELS
B.set_collection("10_Gutters_Water")
gutter_profile = [(-0.125, 0.035), (-0.085, -0.075), (0.0, -0.125), (0.085, -0.075), (0.125, 0.035), (0.098, 0.035), (0.060, -0.053), (0.0, -0.083), (-0.060, -0.053), (-0.098, 0.035)]
for s, ey in ((1, FE_Y + 0.075), (-1, BE_Y - 0.075)):
    B.extrude_profile_x(f"copper_gutter{s}", [(s * ey + y, FE_Z - 0.075 + z) for y, z in gutter_profile], -4.95, 4.95, copper, bevel=0.008)
    for k in range(9):
        xx = -4.65 + k * 1.16
        B.beam(f"gutter_hanger{s}_{k}", (xx, s * (abs(ey) - 0.06), FE_Z - 0.02), (xx, s * (abs(ey) + 0.16), FE_Z - 0.17), 0.04, 0.07, iron, bevel=0.01)
sp_pts = [(4.93, 4.55, 5.86), (4.93, 4.58, 5.25), (4.86, 4.54, 4.50), (4.80, 4.26, 3.20), (4.78, 4.06, 2.30), (4.72, 3.98, 1.60), (4.62, 3.97, 1.30)]
B.tube("copper_downspout", sp_pts, 0.055, 10, copper)
for i, (px, py, pz) in enumerate(sp_pts[1:6]):
    B.ring_torus(f"downspout_strap{i}", (px, py, pz - 0.10), 0.064, 0.018, iron, segments=14, sides=6)
barrel("water_butt", 4.55, 3.98, 0.0, 1.14, 0.30, oak, iron, lid=False, hoops=3)
B.lathe("water_butt_lid", [(0.0, 1.115), (0.24, 1.115), (0.255, 1.15), (0.16, 1.17), (0.0, 1.17)], 20, copper, center=(4.55, 3.98, 0.0), smooth=False)
barrel("ale_barrel", -4.50, 3.95, 0.0, 0.98, 0.335, oak, iron, lid=True, hoops=3)
barrel("ale_barrel_small", -4.52, 3.22, 0.0, 0.72, 0.27, oak, iron, lid=True, hoops=3)
B.box("ale_barrel_tap", (-4.20, 3.94, 0.42), (0.20, 0.05, 0.055), brass, bevel=0.014)
B.tube("ale_barrel_tap_spout", [(-4.12, 3.94, 0.42), (-4.04, 3.94, 0.42), (-4.03, 3.94, 0.36)], 0.024, 8, brass)
# bread crate outside the right window
B.box("bread_crate_base", (3.28, 4.06, 0.045), (0.68, 0.48, 0.07), oak, bevel=0.02)
for i, (dx, dy, dz, mat) in enumerate([(-.18, -.06, .19, bread_crust), (.12, -.07, .20, bread_pale), (-.02, .09, .21, bread_crust), (.22, .10, .18, bread_crust)]):
    small_loaf(f"crate_loaf{i}", 3.28 + dx, 4.06 + dy, dz, sx=0.23, sy=0.12, sz=0.105, rotz=0.25 * (i - 1.5), mat=mat)
B.box("bread_crate_front", (3.28, 4.30, 0.16), (0.68, 0.035, 0.27), oak, bevel=0.014)
B.box("bread_crate_back", (3.28, 3.82, 0.20), (0.68, 0.035, 0.34), oak, bevel=0.014)
for s in (-1, 1):
    B.box(f"bread_crate_side{s}", (3.28 + s * 0.335, 4.06, 0.19), (0.035, 0.48, 0.33), oak, bevel=0.014)

# =========================================================================== 11 LANTERNS, HANGING SIGN, FLOWERS, IVY
B.set_collection("11_Dressing")
# lantern on scrolled bracket right of the door
lantern("porch_lantern", 1.94, 3.93, 2.52, iron, glow_lantern, arm_from=(1.94, 3.56, 2.93), s=1.0)
# upper flower box under the right upper window
flowerbox("uf_right_flowerbox", 2.965, uyf + 0.12, 4.28, 1.55, oak, soil, herb_green, greens, blooms, cheese_gold, 841)
# hanging 'Ales' sign perpendicular to the front
SAX, SAY = 3.98, 4.30
B.beam("pub_sign_arm", (SAX, fy + 0.06, 3.36), (SAX, 4.66, 3.38), 0.055, 0.07, iron, bevel=0.014)
B.tube("pub_sign_scroll", [(SAX, 3.60, 3.04), (SAX, 3.76, 2.92), (SAX, 3.96, 2.95), (SAX, 4.10, 3.10), (SAX, 4.02, 3.22), (SAX, 3.90, 3.18)], 0.024, 7, iron)
for dy in (-0.23, 0.23):
    B.tube(f"pub_sign_chain_{dy}", [(SAX, SAY + dy, 3.365), (SAX, SAY + dy, 3.015)], 0.013, 6, iron)
    B.ring_torus(f"pub_sign_link_{dy}", (SAX, SAY + dy, 2.995), 0.028, 0.011, iron, segments=12, sides=5, axis="X")
board_pts = [(-0.33, -0.23), (0.33, -0.23), (0.36, 0.06), (0.20, 0.23), (-0.20, 0.23), (-0.36, 0.06)]
B.extrude_poly("pub_sign_board", board_pts, 0.075, oak, origin=(SAX, SAY, 2.735), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.028)
B.box("pub_sign_border", (SAX + 0.043, SAY, 2.735), (0.02, 0.56, 0.33), oak, bevel=0.008) if False else None
text_light("pub_sign_text_plus", "ALES", (SAX + 0.052, SAY, 2.725), (PI / 2, 0, PI / 2), 0.205, brass, extrude=0.018, bevel=0.006)
text_light("pub_sign_text_minus", "ALES", (SAX - 0.052, SAY, 2.725), (PI / 2, 0, -PI / 2), 0.205, brass, extrude=0.018, bevel=0.006)
# carved wheat sprigs above the lettering, both faces
for s in (-1, 1):
    xx = SAX + s * 0.055
    B.tube(f"sign_wheat_stem{s}", [(xx, SAY, 2.84), (xx, SAY, 2.90)], 0.012, 6, brass)
    for k in range(3):
        for dy in (-0.035, 0.035):
            B.sphere_uv(f"sign_wheat_grain{s}_{k}_{dy}", (xx, SAY + dy, 2.852 + k * 0.028), (0.017, 0.022, 0.032), brass, segments=8, rings=5, )
# ivy climbing the front-left corner from the barrel up to the jettied storey
ivy_main = [(-4.24, 3.69, 0.42), (-4.30, 3.72, 1.25), (-4.22, 3.74, 2.05), (-4.34, 3.86, 2.85), (-4.53, 3.84, 3.55), (-4.62, 3.70, 4.20), (-4.55, 3.66, 4.72)]
B.tube("ivy_main_stem", ivy_main, [0.042, 0.038, 0.034, 0.030, 0.027, 0.024, 0.017], 7, herb_green)
ivy_branches = [
    [(-4.28, 3.73, 1.35), (-4.02, 3.72, 1.55), (-3.86, 3.68, 1.90), (-3.72, 3.68, 2.18)],
    [(-4.26, 3.75, 2.15), (-3.99, 3.72, 2.36), (-3.84, 3.68, 2.72)],
    [(-4.36, 3.86, 3.0), (-4.58, 3.98, 3.20), (-4.72, 4.06, 3.55)],
    [(-4.58, 3.76, 4.0), (-4.30, 4.02, 4.18), (-4.12, 4.06, 4.46)],
    [(-4.56, 3.68, 4.35), (-4.72, 3.60, 4.60)],
]
leaf_pts = []
for bi, br in enumerate(ivy_branches):
    B.tube(f"ivy_branch{bi}", br, [0.026, 0.021, 0.016, 0.010], 6, herb_green)
    for j in range(7):
        t = (j + 0.5) / 7.0
        k = min(len(br) - 2, int(t * (len(br) - 1)))
        leaf_pts.append((Vector(br[k]).lerp(Vector(br[k + 1]), t * (len(br) - 1) - k), bi, j))
for j, p in enumerate(ivy_main[1:]):
    for s in (-1, 1):
        leaf_pts.append((Vector(p) + Vector((s * 0.085, 0.015, 0.04)), 9, j))
lr = random.Random(792)
ivy_shape = [(x * 1.38, y * 1.38) for x, y in [(-0.105, 0.0), (-0.05, 0.055), (0.0, 0.125), (0.055, 0.07), (0.11, 0.0), (0.04, -0.055), (0.0, -0.03), (-0.065, -0.06)]]
for n, (p, bi, j) in enumerate(leaf_pts):
    sx, sz = lr.choice([-1, 1]), lr.choice([-1, 1])
    outy = 1.0 if p.y > 3.5 else 0.2
    B.extrude_poly(f"ivy_leaf{n}", ivy_shape, 0.017, herb_green if (n + bi) % 3 else herb_light, origin=(p.x, p.y + 0.045, p.z), U=(0.78 * sx, 0.25, -0.52 * sz), V=(-0.34 * sx, 0.1, 0.86 * sz), N=(0.15, outy, 0.1), bevel=0.005)

# irregular flagstones leading to the bakery door
B.set_collection("12_Paving")
for i, (px, py, ww, dd, aa) in enumerate([(1.16, 4.52, 0.70, 0.46, 0.04), (0.80, 4.86, 0.46, 0.36, -0.14), (1.48, 4.92, 0.54, 0.40, 0.10), (1.10, 5.28, 0.58, 0.38, 0.07), (0.72, 5.58, 0.44, 0.34, -0.26), (1.56, 5.60, 0.48, 0.36, 0.20), (1.12, 5.92, 0.52, 0.34, -0.08)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.07, stone, origin=(px, py, 0.035), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.025)

# =========================================================================== SAVE / EXPORT / RENDER
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
blend_path = B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
export_stats["texture_sets"] = ["phase2_grass_build/plaster_warm", "oak_dark", "slate_blue", "slate_green", "stone_cool", "door_ruby"]
export_stats["build_seconds"] = round(time.time() - T0, 1)
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)

# Preview-only warm point lights inside the bakery niche (created after export, never in GLB/source)
pl = bpy.data.collections.new("PREVIEW_INTERIOR_LIGHTS")
bpy.context.scene.collection.children.link(pl)
for lname, loc, energy, col, rad in [("shop_key", (-1.95, 2.30, 2.68), 62.0, (1.0, 0.68, 0.40), 0.16),
                                     ("shop_fill", (-0.75, 2.05, 2.2), 24.0, (1.0, 0.72, 0.46), 0.11),
                                     ("oven_glow", (OX, -0.30, 1.42), 7.0, (1.0, 0.42, 0.12), 0.08)]:
    ld = bpy.data.lights.new(lname, "POINT")
    ld.energy = energy
    ld.color = col
    ld.shadow_soft_size = rad
    lo = bpy.data.objects.new(lname, ld)
    lo.location = loc
    pl.objects.link(lo)

views = [
    {"name": "hero", "pos": (13.9, 20.2, 8.9), "target": (0.0, 0.45, 5.20), "lens": 39, "samples": 38},
    {"name": "front_detail", "pos": (1.1, 13.4, 4.05), "target": (-1.10, 2.2, 3.34), "lens": 44, "samples": 38},
    {"name": "side_craft", "pos": (-14.8, 9.8, 6.7), "target": (-0.3, 0.35, 4.85), "lens": 44, "samples": 34},
    {"name": "bakery_window", "pos": (-1.25, 9.2, 2.85), "target": (-2.05, 1.35, 1.92), "lens": 54, "samples": 40},
]
if DRAFT:
    bpy.context.scene.render.resolution_percentage = 50
    for v in views:
        v["samples"] = 10
B.stage_and_render(NAME, views, ground_color=(0.17, 0.24, 0.105), sky=(0.36, 0.47, 0.66), exposure=0.22)
print("TOTAL SECONDS", round(time.time() - T0, 1), flush=True)
