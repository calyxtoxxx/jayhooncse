"""Phase 2 Grass Lands: 'The Stillroom' apothecary with attached open forge.

Run: blender.exe -b -P atlas/benchmark/phase2/scripts/grass_build_apothecary.py
A tall, crooked double-jettied herbalist's cottage with a canted leaded bay
full of modelled jars, shelves and a working copper alembic, plus a lower
open-front forge wing (stone hearth, copper hood, chimney, bellows, anvil on
oak stump, quench trough).  +X right, +Y FRONT, +Z up; origin at ground centre.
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
from grass_common import B, PI, FONT, TEXFOLDER, wall_x, wall_y, window, shingle_plane, stone_courses, barrel, lantern, text_light

DRAFT = os.environ.get("GRASS_DRAFT", "0") == "1"
NAME = "Phase2_Apothecary"
T0 = time.time()
ROOT = B.reset(NAME, seed=3117)
bp, fl = B.pbr, B.flat
rng = random.Random(3117)

# --------------------------------------------------------------------------- materials (26 total)
plaster = bp("p2g_apoth_plaster_lime", TEXFOLDER, "plaster_apoth", rough=0.88, normal_strength=0.60, uv_tile=2.0)
oak = bp("p2g_apoth_oak_sage", TEXFOLDER, "oak_sage", rough=0.82, normal_strength=0.9, uv_tile=1.35)
slate_a = bp("p2g_apoth_slate_green", TEXFOLDER, "slate_green", rough=0.78, normal_strength=0.85, uv_tile=1.0)
slate_b = bp("p2g_apoth_slate_blue", TEXFOLDER, "slate_blue", rough=0.80, normal_strength=0.85, uv_tile=1.0)
stone = bp("p2g_apoth_fieldstone", TEXFOLDER, "stone_cool", rough=0.93, normal_strength=1.05, uv_tile=2.0)
iron = fl("p2g_apoth_forged_iron", (0.05, 0.052, 0.056), rough=0.44, metal=0.78)
brass = fl("p2g_apoth_brass", (0.82, 0.54, 0.17), rough=0.27, metal=0.82)
copper = fl("p2g_apoth_copper", (0.62, 0.30, 0.13), rough=0.30, metal=0.86)
verdigris = fl("p2g_apoth_verdigris", (0.22, 0.43, 0.36), rough=0.48, metal=0.55)
glow_honey = fl("p2g_apoth_honey_glass", (1.0, 0.55, 0.20), rough=0.2, emit_color=(1.0, 0.36, 0.075), emit_strength=1.65)
glow_lantern = fl("p2g_apoth_lantern_flame", (1.0, 0.70, 0.30), rough=0.14, emit_color=(1.0, 0.46, 0.10), emit_strength=7.0)
ember = fl("p2g_apoth_embers", (1.0, 0.36, 0.06), rough=0.5, emit_color=(1.0, 0.22, 0.02), emit_strength=8.5)
glass_dark = fl("p2g_apoth_soot_dark", (0.028, 0.030, 0.032), rough=0.34, metal=0.12)
door_teal = fl("p2g_apoth_door_teal", (0.045, 0.19, 0.18), rough=0.55)
glass_green = fl("p2g_apoth_glass_green", (0.16, 0.48, 0.25), rough=0.12, emit_color=(0.18, 0.72, 0.32), emit_strength=0.42)
glass_amber = fl("p2g_apoth_glass_amber", (0.76, 0.38, 0.07), rough=0.12, emit_color=(0.95, 0.42, 0.08), emit_strength=0.38)
cork = fl("p2g_apoth_cork", (0.45, 0.29, 0.15), rough=0.82)
ceramic = fl("p2g_apoth_ceramic", (0.84, 0.78, 0.65), rough=0.34)
interior_plaster = fl("p2g_apoth_interior_plaster", (0.55, 0.39, 0.24), rough=0.9, emit_color=(1.0, 0.52, 0.24), emit_strength=0.16)
herb_green = fl("p2g_apoth_herb_green", (0.14, 0.29, 0.10), rough=0.8)
herb_light = fl("p2g_apoth_herb_light", (0.37, 0.50, 0.19), rough=0.75)
dried = cork  # shared warm tan for dried herbs, leather, soil and labels (keeps material count <= 26)
lavender = fl("p2g_apoth_lavender", (0.42, 0.27, 0.63), rough=0.66)
bloom_gold = fl("p2g_apoth_bloom_gold", (0.95, 0.72, 0.18), rough=0.62)
bloom_white = fl("p2g_apoth_bloom_white", (1.0, 0.90, 0.72), rough=0.64)
water = fl("p2g_apoth_quench_water", (0.045, 0.18, 0.20), rough=0.07, metal=0.1)
terracotta = fl("p2g_apoth_terracotta", (0.50, 0.22, 0.11), rough=0.82)
greens = [herb_green, herb_light]
blooms = [lavender, bloom_white, bloom_gold]

# =========================================================================== 01 PLINTH & FORGE FLOOR
B.set_collection("01_Plinth")
B.box("foundation_core", (0.025, -0.075, 0.14), (6.34, 5.34, 0.64), stone, bevel=0.06, segments=1)
stone_courses("plinth", -3.20, 3.25, -2.80, 2.65, 0.015, 0.47, stone, courses=2, thick=0.24, rng=rng)
B.box("forge_floor", (2.05, 0.0, 0.435), (2.34, 5.24, 0.075), stone, bevel=0.02)
for sx in (-1, 1):
    for sy, yy in ((1, 2.65), (-1, -2.80)):
        B.box(f"quoin_apoth_{sx}_{sy}", (sx * 3.08, yy, 0.30), (0.46, 0.44, 0.265), stone, bevel=0.055, segments=1)
        B.box(f"quoin_apoth2_{sx}_{sy}", (sx * 3.08, yy, 0.035), (0.48, 0.46, 0.24), stone, bevel=0.055, segments=1)

# =========================================================================== 02 COTTAGE GROUND FLOOR
B.set_collection("02_Cottage_GF")
CX0, CX1, FY, BY = -3.20, 0.85, 2.65, -2.80
GZ0, GZ1 = 0.45, 3.12
front_open = [(-2.62, -0.46, 0.98, 2.74), (-0.28, 0.62, 0.50, 2.74)]
left_open = [(-0.95, 0.40, 1.25, 2.55)]
back_open_c = [(-2.42, -1.32, 1.25, 2.55), (0.02, 1.18, 1.25, 2.55)]
wall_x("cot_gf_front", CX0, CX1, FY, 0.24, GZ0, GZ1, front_open, plaster)
wall_y("cot_gf_left", -2.8, 2.65, CX0, 0.24, GZ0, GZ1, left_open, plaster)
wall_x("cot_gf_back", CX0, CX1, BY, 0.24, GZ0, GZ1, back_open_c, plaster)
wall_y("cot_gf_right", -2.8, 2.65, CX1, 0.24, GZ0, GZ1, [], plaster)
for i, (a, b, wz0, wz1) in enumerate(back_open_c):
    window("y", BY, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"cot_back_win{i}")
window("x", CX0, -0.95, 0.40, 1.25, 2.55, -1, oak, stone, glow_honey, cols=3, rows=2, name="cot_left_win")
# ground-floor timber frame
for sx, xx in ((-1, CX0), (1, CX1)):
    for yy in (FY + 0.03, BY - 0.03):
        B.box(f"cot_gf_corner_{sx}_{yy>0}", (xx, yy, 2.0), (0.175, 0.15, 2.66), oak, bevel=0.025)
    B.box(f"cot_gf_top_{sx}", (xx + sx * 0.02, -0.08, 2.98), (0.145, 5.42, 0.19), oak, bevel=0.024)
    B.box(f"cot_gf_bot_{sx}", (xx + sx * 0.02, -0.08, 0.60), (0.145, 5.40, 0.16), oak, bevel=0.024)
B.box("cot_gf_back_top", (-1.18, BY - 0.03, 2.98), (4.02, 0.145, 0.19), oak, bevel=0.024)
B.box("cot_gf_back_bot", (-1.18, BY - 0.03, 0.60), (4.02, 0.145, 0.16), oak, bevel=0.024)
for x in (-2.62, -1.20, 0.0):
    B.box(f"cot_back_stud{x}", (x, BY - 0.03, 1.86), (0.145, 0.13, 2.32), oak, bevel=0.022)
B.beam("cot_back_brace_a", (-3.05, BY - 0.055, 0.76), (-2.56, BY - 0.055, 1.28), 0.105, 0.12, oak, bevel=0.022)
B.beam("cot_back_brace_b", (0.72, BY - 0.055, 2.50), (0.18, BY - 0.055, 2.94), 0.105, 0.12, oak, bevel=0.022)
for yy in (-2.66, 2.50):
    B.box(f"cot_left_stud{yy}", (CX0 - 0.03, yy, 1.86), (0.13, 0.145, 2.32), oak, bevel=0.022)
B.beam("cot_left_brace_a", (CX0 - 0.055, -2.52, 0.76), (CX0 - 0.055, -1.62, 1.60), 0.105, 0.12, oak, bevel=0.022)
B.beam("cot_left_brace_b", (CX0 - 0.055, 0.62, 1.72), (CX0 - 0.055, 1.26, 2.34), 0.105, 0.12, oak, bevel=0.022)
B.beam("cot_left_brace_c", (CX0 - 0.055, 2.48, 2.46), (CX0 - 0.055, 1.55, 2.94), 0.105, 0.12, oak, bevel=0.022)
# front framing: bay jambs + door casing
for i, x in enumerate((-2.68, -0.40)):
    B.box(f"bay_jamb_post{i}", (x, FY + 0.03, 1.90), (0.17, 0.16, 2.62), oak, bevel=0.026)
for i, x in enumerate((-0.35, 0.69)):
    B.box(f"door_jamb_post{i}", (x, FY + 0.04, 1.74), (0.145, 0.17, 2.48), oak, bevel=0.026)
B.box("bay_header_beam", (-1.54, FY + 0.06, 2.86), (2.50, 0.19, 0.20), oak, bevel=0.03)
B.beam("front_brace_right_hi", (0.68, FY + 0.07, 2.54), (0.20, FY + 0.07, 2.92), 0.11, 0.13, oak, bevel=0.022)
B.beam("front_brace_right_lo", (0.67, FY + 0.07, 0.72), (0.43, FY + 0.07, 1.12), 0.10, 0.13, oak, bevel=0.022)

# --- door: teal planks, arched honey fanlight, iron straps and brass ring knocker
DX0, DX1 = -0.26, 0.60
B.box("door_reveal_l", (DX0 + 0.03, FY - 0.06, 1.60), (0.08, 0.26, 2.12), oak, bevel=0.016)
B.box("door_reveal_r", (DX1 - 0.03, FY - 0.06, 1.60), (0.08, 0.26, 2.12), oak, bevel=0.016)
B.box("door_transom_bar", (0.17, FY - 0.02, 2.385), (0.96, 0.12, 0.09), oak, bevel=0.02)
# arched fanlight
fan = [(0.45 * math.cos(PI * j / 16), 0.45 * math.sin(PI * j / 16)) for j in range(17)]
B.extrude_poly("door_fanlight", fan, 0.045, glow_honey, origin=(0.17, FY - 0.08, 2.42), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
B.ring_torus("door_fanlight_arch", (0.17, FY + 0.02, 2.42), 0.455, 0.052, oak, segments=24, sides=7, axis="Y", arc=PI)
for ang in (PI / 6, PI / 3, PI / 2, 2 * PI / 3, 5 * PI / 6):
    B.beam(f"fan_bar_{ang:.2f}", (0.17, FY - 0.02, 2.42), (0.17 + 0.44 * math.cos(ang), FY - 0.02, 2.42 + 0.44 * math.sin(ang)), 0.032, 0.045, oak, up=(0, 1, 0), bevel=0.008)
B.ring_torus("fan_inner_arc", (0.17, FY - 0.02, 2.42), 0.22, 0.022, oak, segments=16, sides=6, axis="Y", arc=PI)
B.extrude_poly("door_arch_hood", [(-0.58, 0), (0.58, 0), (0.46, 0.13), (0, 0.29), (-0.46, 0.13)], 0.15, oak, origin=(0.17, FY + 0.10, 2.90), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.024)
B.sphere_uv("door_hood_boss", (0.17, FY + 0.185, 3.01), (0.07, 0.045, 0.07), brass, segments=14, rings=7)
db, dt = 0.50, 2.34
np = 5
for k in range(np):
    pw = (DX1 - DX0 - 0.10) / np
    px = DX0 + 0.05 + pw * (k + 0.5)
    B.box(f"door_plank{k}", (px, FY - 0.085, (db + dt) / 2), (pw - 0.008, 0.075, dt - db), door_teal, bevel=0.016, segments=1)
    B.box(f"door_panel_hi{k}", (px, FY - 0.04, 1.88), (pw - 0.075, 0.035, 0.56), door_teal, bevel=0.024, segments=1)
    B.box(f"door_panel_lo{k}", (px, FY - 0.04, 0.98), (pw - 0.075, 0.035, 0.50), door_teal, bevel=0.024, segments=1)
for hi, zz in enumerate((0.98, 2.08)):
    B.box(f"door_strap{hi}", (0.04, FY - 0.012, zz), (0.80, 0.04, 0.065), iron, bevel=0.012)
    B.extrude_poly(f"door_strap_spear{hi}", [(0, -0.06), (0.21, 0), (0, 0.06)], 0.042, iron, origin=(0.46, FY - 0.012, zz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.01)
    for rv in range(5):
        B.sphere_uv(f"door_rivet{hi}_{rv}", (DX0 + 0.12 + rv * 0.155, FY + 0.022, zz), (0.024, 0.017, 0.024), iron, segments=8, rings=5)
B.sphere_uv("door_knocker_boss", (0.43, FY + 0.035, 1.62), (0.075, 0.04, 0.075), brass, segments=14, rings=7)
B.ring_torus("door_knocker_ring", (0.43, FY + 0.085, 1.55), 0.075, 0.019, brass, segments=18, sides=7, axis="Y")
B.box("door_step_top", (0.17, FY + 0.28, 0.49), (1.28, 0.55, 0.16), stone, bevel=0.05, segments=1)
B.box("door_step_foot", (0.17, FY + 0.62, 0.36), (1.56, 0.52, 0.11), stone, bevel=0.045, segments=1)
B.box("door_step_ground", (0.17, FY + 0.93, 0.035), (1.80, 0.46, 0.08), stone, bevel=0.04, segments=1)

# =========================================================================== 03 APOTHECARY INTERIOR
B.set_collection("03_Interior")
BX0, BX1, BZC = -2.60, -0.44, 2.90
for k in range(5):
    B.box(f"shop_floor_plank{k}", (BX0 + 0.2 + k * 0.45, 1.48, 0.565), (0.43, 2.62, 0.08), oak, bevel=0.015)
B.box("shop_back_wall", (-1.52, 0.18, 1.80), (2.30, 0.16, 2.42), interior_plaster, bevel=0.02)
B.box("shop_side_wall_l", (-2.72, 1.45, 1.80), (0.14, 2.52, 2.42), interior_plaster, bevel=0.02)
B.box("shop_side_wall_r", (-0.32, 1.45, 1.80), (0.14, 2.52, 2.42), interior_plaster, bevel=0.02)
B.box("shop_ceiling", (-1.52, 1.45, 3.02), (2.38, 2.56, 0.11), oak, bevel=0.02)
for x in (-2.25, -1.52, -0.78):
    B.box(f"shop_ceiling_beam{x}", (x, 1.45, 2.92), (0.14, 2.54, 0.17), oak, bevel=0.022)
# shelves
SH_X0, SH_X1, SH_Y = -2.54, -0.52, 0.37
shelf_z = [1.52, 1.97, 2.42]
for zz in shelf_z:
    B.box(f"apoth_shelf_{zz}", ((SH_X0 + SH_X1) / 2, SH_Y, zz), (SH_X1 - SH_X0, 0.27, 0.05), oak, bevel=0.018)
    for k, bx in enumerate((-2.42, -1.95, -1.10, -0.64)):
        B.extrude_poly(f"apoth_bracket_{zz}_{k}", [(-0.035, 0), (0.035, 0), (0.035, -0.14), (0.0, -0.20), (-0.035, -0.14)], 0.055, oak, origin=(bx, SH_Y - 0.055, zz - 0.025), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.012)
for bx in (SH_X0 + 0.035, SH_X1 - 0.025):
    B.box(f"shelf_upright_{bx}", (bx, SH_Y - 0.08, 2.06), (0.07, 0.09, 1.86), oak, bevel=0.02)


def apoth_jar(name, x, y, z0, h, r, mat, style=0, label=False, lid=cork, sides=14):
    """Three apothecary vessel silhouettes: 0 squat jar, 1 round flask, 2 tall bottle."""
    if style == 0:
        prof = [(r * 0.84, 0), (r, 0.05 * h), (r, 0.66 * h), (r * 0.82, 0.80 * h), (r * 0.62, 0.86 * h), (r * 0.60, h), (r * 0.68, h + 0.01)]
        lh = h * 0.92
    elif style == 1:
        prof = [(r * 0.30, 0), (r * 0.70, 0.06 * h), (r, 0.26 * h), (r, 0.48 * h), (r * 0.76, 0.68 * h), (r * 0.36, 0.78 * h), (r * 0.26, 0.82 * h), (r * 0.26, 0.98 * h), (r * 0.32, h)]
        lh = h * 0.96
    else:
        prof = [(r * 0.88, 0), (r, 0.04 * h), (r, 0.60 * h), (r * 0.78, 0.72 * h), (r * 0.34, 0.80 * h), (r * 0.28, 0.86 * h), (r * 0.28, 0.97 * h), (r * 0.34, h)]
        lh = h * 0.95
    B.lathe(name + "_body", prof, sides, mat, center=(x, y, z0), smooth=True)
    B.lathe(name + "_stopper", [(r * 0.36, 0), (r * 0.42, lh + 0.025), (r * 0.34, lh + 0.055), (r * 0.22, lh + 0.06)], 10, lid, center=(x, y, z0), smooth=False)
    if label:
        B.box(name + "_label", (x, y + r * 0.94, z0 + h * (0.42 if style != 1 else 0.34)), (r * 0.95, 0.016, h * 0.27), ceramic, bevel=0.008, rot=(-0.06, 0, 0))


ZTOP = [z + 0.025 for z in shelf_z]
# ---- top shelf (2.445): rows of bright tincture bottles and ceramic jars
top = ZTOP[2]
spec = [(-2.44, glass_green, 1, .255, .066, True), (-2.22, glass_amber, 2, .225, .050, True), (-2.02, ceramic, 0, .205, .075, False),
        (-1.80, glass_amber, 1, .245, .066, True), (-1.57, ceramic, 0, .235, .082, True), (-1.34, glass_green, 2, .22, .052, True),
        (-1.12, glass_amber, 1, .25, .064, False), (-0.90, ceramic, 0, .19, .068, True), (-0.70, glass_green, 1, .235, .060, True)]
for i, (x, mat, st, h, r, lab) in enumerate(spec):
    apoth_jar(f"jar_top{i}", x, SH_Y + 0.01, top, h, r, mat, style=st, label=lab, lid=brass if mat == ceramic and i % 2 else cork)
# ---- middle shelf (1.995): bowls, stacked boxes, round flasks, tall bottles
mid = ZTOP[1]
spec = [(-2.44, ceramic, 0, .161, .074, False), (-2.22, glass_green, 1, .24, .068, True), (-1.98, glass_amber, 2, .265, .052, False),
        (-1.78, ceramic, 0, .175, .080, True), (-1.53, glass_green, 1, .22, .064, True), (-1.30, glass_amber, 1, .245, .069, True),
        (-1.06, ceramic, 0, .155, .070, True), (-0.86, glass_green, 2, .24, .050, True), (-0.66, glass_amber, 1, .20, .060, False)]
for i, (x, mat, st, h, r, lab) in enumerate(spec):
    apoth_jar(f"jar_mid{i}", x, SH_Y + 0.01, mid, h, r, mat, style=st, label=lab)
for k, (dx, hh, mat) in enumerate([(-0.0, .10, dried), (.0, .075, door_teal), (.0, .065, dried)]):
    pass
# ---- bottom shelf (1.545): larger carboys, mortar, boxes of herbs
bot = ZTOP[0]
spec = [(-2.42, glass_green, 2, .30, .065, True), (-2.20, ceramic, 0, .24, .092, False), (-1.96, glass_amber, 2, .28, .06, True),
        (-1.72, ceramic, 0, .22, .086, True), (-1.46, glass_green, 1, .27, .078, True)]
for i, (x, mat, st, h, r, lab) in enumerate(spec):
    apoth_jar(f"jar_bot{i}", x, SH_Y + 0.01, bot, h, r, mat, style=st, label=lab)
for k in range(3):
    B.box(f"herb_box_{k}", (-1.10, SH_Y + 0.01, bot + 0.055 + k * 0.0), (0.24, 0.18, 0.11), dried if k % 2 == 0 else oak, bevel=0.02, rot=(0, 0, (-0.1, 0.08, -0.03)[k]))
B.box("herb_box_teal", (-0.82, SH_Y + 0.01, bot + 0.055), (0.22, 0.18, 0.11), door_teal, bevel=0.022, rot=(0, 0, 0.09))
B.box("herb_box_gold", (-0.60, SH_Y + 0.01, bot + 0.06), (0.16, 0.16, 0.12), bloom_gold, bevel=0.024, rot=(0, 0, -0.12))
# small labels on boxes
for k, (bx, bw) in enumerate([(-1.10, .24), (-0.82, .22), (-0.60, .16)]):
    B.box(f"box_label{k}", (bx, SH_Y + 0.012 + 0.093, bot + 0.058), (bw * 0.62, 0.012, 0.055), ceramic, bevel=0.006)

# --- counter, alembic, mortar, books, scales
B.box("apoth_counter", (-1.52, 0.48, 0.82), (2.04, 0.52, 0.45), oak, bevel=0.03, segments=1)
B.box("apoth_counter_top", (-1.52, 0.46, 1.072), (2.16, 0.62, 0.07), oak, bevel=0.03, segments=2)
for k in range(5):
    px = -2.40 + k * 0.44
    B.box(f"apoth_counter_panel{k}", (px, 0.752, 0.82), (0.36, 0.035, 0.33), oak, bevel=0.026, segments=1)
    B.sphere_uv(f"apoth_drawer_knob{k}", (px, 0.78, 0.82), (0.032, 0.024, 0.032), brass, segments=10, rings=6)
CZ = 1.107
# copper alembic still on a little iron trivet over glowing embers
AX, AY = -1.78, 0.42
B.ring_torus("still_trivet", (AX, AY, CZ + 0.02), 0.22, 0.022, iron, segments=20, sides=6)
for k in range(3):
    a = k * math.tau / 3 + 0.3
    B.beam(f"still_trivet_leg{k}", (AX + math.cos(a) * 0.22, AY + math.sin(a) * 0.22, CZ + 0.03), (AX + math.cos(a) * 0.17, AY + math.sin(a) * 0.17, CZ + 0.16), 0.035, 0.04, iron, bevel=0.01)
B.lathe("still_embers", [(0.0, 0.028), (0.13, 0.028), (0.10, 0.06), (0.0, 0.075)], 18, ember, center=(AX, AY, CZ + 0.0), smooth=False)
# pot belly
B.lathe("still_pot", [(0.0, 0.12), (0.16, 0.12), (0.24, 0.16), (0.295, 0.26), (0.30, 0.40), (0.255, 0.53), (0.165, 0.61), (0.13, 0.64), (0.13, 0.69)], 24, copper, center=(AX, AY, CZ), smooth=True)
B.ring_torus("still_pot_band", (AX, AY, CZ + 0.655), 0.135, 0.022, brass, segments=20, sides=7)
B.lathe("still_helmet", [(0.16, 0.68), (0.175, 0.72), (0.16, 0.79), (0.105, 0.87), (0.052, 0.92), (0.042, 0.99)], 22, copper, center=(AX, AY, CZ), smooth=True)
neck = [(AX, AY, CZ + 0.98), (AX, AY, CZ + 1.06), (AX + 0.05, AY, CZ + 1.14), (AX + 0.17, AY, CZ + 1.18), (AX + 0.32, AY, CZ + 1.17), (AX + 0.46, AY, CZ + 1.10), (AX + 0.55, AY, CZ + 0.98), (AX + 0.585, AY, CZ + 0.86), (AX + 0.585, AY, CZ + 0.74)]
B.tube("still_swan_neck", neck, [0.043, 0.043, 0.043, 0.045, 0.047, 0.045, 0.040, 0.034, 0.030], 12, copper)
# receiving flask on a brass stand beneath the spout
RX, RY = AX + 0.585, AY
B.lathe("receiving_flask", [(0.0, 0.015), (0.075, 0.015), (0.13, 0.07), (0.155, 0.16), (0.14, 0.25), (0.085, 0.33), (0.048, 0.37), (0.045, 0.46), (0.062, 0.48), (0.062, 0.50), (0.038, 0.50)], 20, glass_green, center=(RX, RY, CZ), smooth=True)
B.lathe("receiving_stand", [(0.0, 0.0), (0.13, 0.0), (0.14, 0.02), (0.06, 0.03), (0.0, 0.03)], 16, brass, center=(RX, RY, CZ), smooth=False)
B.lathe("receiving_liquid", [(0.0, 0.10), (0.11, 0.10)], 18, ember if False else bloom_gold, center=(RX, RY, CZ), smooth=False) if False else None
B.tube("still_drip", [(RX, RY, CZ + 0.735), (RX, RY, CZ + 0.50)], 0.009, 6, bloom_gold)
# mortar and pestle
MX, MY, MZ = -1.04, 0.42, CZ
B.lathe("mortar_bowl", [(0.0, 0.0), (0.09, 0.0), (0.135, 0.035), (0.155, 0.12), (0.16, 0.18), (0.135, 0.185), (0.12, 0.12), (0.085, 0.06), (0.0, 0.045)], 22, ceramic, center=(MX, MY, MZ), smooth=True)
B.tube("pestle", [(MX - 0.04, MY, MZ + 0.07), (MX + 0.03, MY, MZ + 0.16), (MX + 0.11, MY + 0.02, MZ + 0.32), (MX + 0.14, MY + 0.03, MZ + 0.39)], [0.032, 0.042, 0.035, 0.028], 10, oak)
B.sphere_uv("mortar_contents", (MX, MY, MZ + 0.115), (0.105, 0.105, 0.06), dried, segments=14, rings=8)
# leather-bound books and folded cloth
for k, (bx, bz, mat, rot, w, d, h) in enumerate([(-0.72, CZ + 0.035, dried, 0.08, 0.30, 0.23, 0.07), (-0.71, CZ + 0.105, door_teal, -0.10, 0.27, 0.21, 0.065), (-0.70, CZ + 0.168, dried, 0.04, 0.24, 0.19, 0.055)]):
    B.box(f"book_cover{k}", (bx, 0.40, bz), (w, d, h), mat, rot=(0, 0, rot), bevel=0.02, segments=1)
    B.box(f"book_pages{k}", (bx + 0.012, 0.40 , bz), (w - 0.035, d - 0.025, h * 0.62), ceramic, rot=(0, 0, rot), bevel=0.012)
B.sphere_uv("apothecary_bottle_small", (-0.58, 0.37, CZ + 0.105), (0.075, 0.07, 0.105), glass_amber, segments=14, rings=8)
B.lathe("apothecary_bottle_neck", [(0.035, 0.0), (0.035, 0.085), (0.045, 0.10)], 12, glass_amber, center=(-0.58, 0.37, CZ + 0.20), smooth=True)
B.lathe("apothecary_bottle_cork", [(0.03, 0.0), (0.036, 0.02), (0.032, 0.055)], 10, cork, center=(-0.58, 0.37, CZ + 0.295), smooth=False)
# hanging herb bundles inside the bay
for bi, (hx, hy) in enumerate([(-2.30, 2.72), (-1.98, 2.74), (-1.15, 2.72), (-0.82, 2.74)]):
    B.tube(f"bay_herb_string{bi}", [(hx, hy, 2.96), (hx, hy, 2.68)], 0.011, 6, cork)
    for j in range(7):
        a = j * math.tau / 7 + bi * 0.7
        B.tube(f"bay_herb_sprig{bi}_{j}", [(hx, hy, 2.68), (hx + math.cos(a) * 0.055, hy + math.sin(a) * 0.055, 2.58), (hx + math.cos(a) * 0.09, hy + math.sin(a) * 0.09, 2.39 + 0.035 * (j % 2))], [0.010, 0.019, 0.007], 5, dried if j % 3 else herb_green)
        B.sphere_uv(f"bay_herb_bud{bi}_{j}", (hx + math.cos(a) * 0.07, hy + math.sin(a) * 0.07, 2.47), (0.026, 0.024, 0.042), bloom_gold if (j + bi) % 4 == 0 else lavender, segments=6, rings=3)
    B.ring_torus(f"bay_herb_tie{bi}", (hx, hy, 2.675), 0.027, 0.013, door_teal, segments=10, sides=5)
lantern("shop_lantern", -0.60, 2.38, 2.66, iron, glow_honey, s=0.56)
B.tube("shop_lantern_rod", [(-0.60, 2.38, 2.99), (-0.60, 2.38, 3.03)], 0.014, 6, iron)

# =========================================================================== 04 CANTED LEADED BAY
B.set_collection("04_Bay")
bay_poly = [(-2.66, 2.60), (-2.19, 3.30), (-0.89, 3.30), (-0.42, 2.60)]
B.extrude_poly("bay_base", bay_poly, 0.24, oak, origin=(0, 0, 0.925), U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1), bevel=0.045, segments=2)
B.extrude_poly("bay_cornice", [(-2.74, 2.58), (-2.22, 3.40), (-0.86, 3.40), (-0.34, 2.58)], 0.17, oak, origin=(0, 0, 2.80), U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1), bevel=0.035, segments=1)
# corner posts of the bay
for px, py in [(-2.20, 3.29), (-0.88, 3.29), (-2.61, 2.62), (-0.47, 2.62)]:
    B.box(f"bay_post_{px}", (px, py, 1.91), (0.135, 0.135, 1.72), oak, bevel=0.026, segments=1)
# little corbel brackets below the bay sill
for i, (px, py, ang) in enumerate([(-2.30, 3.16, 0.0), (-1.54, 3.26, 0.0), (-0.78, 3.16, 0.0)]):
    B.beam(f"bay_corbel{i}", (px, py - 0.42, 0.68), (px, py, 0.84), 0.105, 0.12, oak, bevel=0.022)


def canted_face(label, p0, p1, z0, z1, lights=1, transom=2.40):
    """Leaded open light face: frame, mullions, lead diamond cames on a plane between p0 and p1."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    U = Vector((dx / L, dy / L, 0))
    N = Vector((-dy / L, dx / L, 0))
    ang = math.atan2(dy, dx)

    def P(u, v, off=0.0):
        return Vector((x0, y0, 0)) + U * u + Vector((0, 0, 1)) * v + N * off

    # sill and head rails
    for zz, hh in ((z0, 0.095), (z1, 0.10)):
        c = P(L / 2, zz, 0.0)
        B.box(f"{label}_rail_{zz:.2f}", (c.x, c.y, c.z), (L + 0.04, 0.115, hh), oak, rot=(0, 0, ang), bevel=0.022, segments=1)
    # vertical light divisions
    for k in range(1, lights):
        c = P(L * k / lights, (z0 + z1) / 2, 0.0)
        B.box(f"{label}_mull{k}", (c.x, c.y, c.z), (0.056, 0.08, z1 - z0), oak, rot=(0, 0, ang), bevel=0.013)
    # transom bar
    c = P(L / 2, transom, 0.005)
    B.box(f"{label}_transom", (c.x, c.y, c.z), (L, 0.085, 0.052), oak, rot=(0, 0, ang), bevel=0.012)
    # lead cames: diamond lattice inside every light (both levels)
    rows = [(z0 + 0.04, transom - 0.03), (transom + 0.03, z1 - 0.05)]
    for ri, (va, vb) in enumerate(rows):
        for k in range(lights):
            ua = k * L / lights + 0.035
            ub = (k + 1) * L / lights - 0.035
            # two crossing diagonal lead bars + a smaller inset diamond for richness
            for offd in (0.0,):
                c1a, c1b = P(ua, va, 0.008), P(ub, vb, 0.008)
                c2a, c2b = P(ub, va, 0.008), P(ua, vb, 0.008)
                # shorten slightly so bars don't poke through the mullions
                B.beam(f"{label}_lead_x_{ri}_{k}_a", c1a.lerp(c1b, 0.06), c1a.lerp(c1b, 0.94), 0.018, 0.024, glass_dark, up=N, bevel=0.005)
                B.beam(f"{label}_lead_x_{ri}_{k}_b", c2a.lerp(c2b, 0.06), c2a.lerp(c2b, 0.94), 0.018, 0.024, glass_dark, up=N, bevel=0.005)
            # horizontal lead
            hz = (va + vb) / 2
            B.beam(f"{label}_lead_h_{ri}_{k}", P(ua + 0.02, hz, 0.006), P(ub - 0.02, hz, 0.006), 0.016, 0.022, glass_dark, up=N, bevel=0.004)


canted_face("bay_front", (-2.18, 3.30), (-0.90, 3.30), 1.05, 2.70, lights=3, transom=2.36)
canted_face("bay_side_l", (-2.62, 2.66), (-2.20, 3.29), 1.05, 2.70, lights=1, transom=2.36)
canted_face("bay_side_r", (-0.88, 3.29), (-0.46, 2.66), 1.05, 2.70, lights=1, transom=2.36)
# slender copper gutter under the bay cap and little cabochon drops at its corners
B.tube("bay_cap_gutter", [(-2.74, 3.455, 2.82), (-1.78, 3.455, 2.82), (-0.80, 3.455, 2.82), (-0.32, 3.455, 2.82)], 0.045, 8, copper)
# bay cap mini slate roof
B.extrude_profile_x("bay_cap_deck", [(3.48, 2.795), (2.72, 3.075), (2.72, 3.12), (3.44, 2.855)], -2.78, -0.30, oak, bevel=0.012)
shingle_plane("bay_cap", (-1.54, 3.47, 2.84), (1, 0, 0), (0, -0.949, 0.316), 2.48, 0.78, 0.25, 0.255, 0.33, [slate_a, slate_b, slate_a], 511, weights=[0.50, 0.35, 0.15])
B.box("bay_cap_fascia", (-1.54, 3.49, 2.80), (2.52, 0.08, 0.13), oak, bevel=0.02)
for i, xx in enumerate((-2.48, -0.60)):
    B.box(f"bay_cap_pendant{i}", (xx, 3.48, 2.69), (0.11, 0.10, 0.17), oak, bevel=0.035)

# =========================================================================== 05 JETTIED UPPER STOREYS
B.set_collection("05_Upper_Storeys")
# first jetty
B.box("jetty1_deck", (-1.175, 0.13, 3.13), (4.25, 6.06, 0.20), oak, bevel=0.035, segments=1)
B.box("jetty1_bressummer_front", (-1.175, 3.06, 3.10), (4.30, 0.22, 0.28), oak, bevel=0.035, segments=1)
B.box("jetty1_bressummer_back", (-1.175, -2.86, 3.10), (4.30, 0.19, 0.26), oak, bevel=0.03, segments=1)
for sx, xx in ((-1, -3.30), (1, 0.96)):
    B.box(f"jetty1_bressummer_side{sx}", (xx, 0.10, 3.10), (0.20, 6.35, 0.28), oak, bevel=0.032, segments=1)
for k in range(8):
    xx = -3.10 + k * 0.55
    B.box(f"jetty1_joist_f{k}", (xx, 3.145, 3.11), (0.11, 0.28, 0.16), oak, bevel=0.024)
for sx, xx in ((-1, -3.32), (1, 0.98)):
    for yy in (-2.70, -1.60, -0.50, 0.60, 1.70, 2.80):
        B.box(f"jetty1_joist_s{sx}_{yy}", (xx, yy, 3.11), (0.27, 0.11, 0.16), oak, bevel=0.024)
for xx in (-3.20, -2.48, -1.75, -1.03, -0.30, 0.42, 0.88):
    B.beam(f"jetty1_corbel_f{xx}", (xx, 2.58, 2.76), (xx, 3.11, 3.11), 0.145, 0.16, oak, bevel=0.026)
for sx, xx, xt in ((-1, -3.09, -3.31), (1, 0.86, 0.97)):
    for yy in (-2.6, -1.25, 0.10, 1.45, 2.45):
        B.beam(f"jetty1_corbel_s{sx}_{yy}", (xx, yy, 2.76), (xt, yy, 3.11), 0.15, 0.16, oak, bevel=0.026)
# level 1 walls
U1Z0, U1Z1 = 3.22, 5.25
U1X0, U1X1, U1YF, U1YB = -3.28, 0.93, 3.05, -2.82
u1_front = [(-2.78, -1.82, 3.95, 4.95), (-0.72, 0.22, 3.95, 4.95)]
u1_back = [(-2.55, -1.50, 3.95, 4.95), (0.00, 0.30, 4.05, 4.85)]
u1_left = [(-2.25, -1.20, 3.95, 4.95), (0.35, 1.45, 3.95, 4.95)]
wall_x("u1_front", U1X0, U1X1, U1YF, 0.22, U1Z0, U1Z1, u1_front, plaster)
wall_x("u1_back", U1X0, U1X1, U1YB, 0.22, U1Z0, U1Z1, u1_back, plaster)
wall_y("u1_left", -2.84, 3.06, U1X0, 0.22, U1Z0, U1Z1, u1_left, plaster)
wall_y("u1_right", -2.84, 3.06, U1X1, 0.22, U1Z0, U1Z1, [], plaster)
for nm, a, b, wz0, wz1 in [("u1_front_l", -2.78, -1.82, 3.95, 4.95), ("u1_front_r", -0.72, 0.22, 3.95, 4.95)]:
    window("y", U1YF, a, b, wz0, wz1, +1, oak, stone, glow_honey, cols=2, rows=2, name=nm)
for i, (a, b, wz0, wz1) in enumerate(u1_back):
    window("y", U1YB, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2 if b - a > 0.8 else 1, rows=2, name=f"u1_back_win{i}")
for i, (a, b, wz0, wz1) in enumerate(u1_left):
    window("x", U1X0, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2 if b - a > 0.85 else 1, rows=2, name=f"u1_left_win{i}")
# level 1 framing
for zz, hh in ((3.42, 0.20), (5.11, 0.22)):
    B.box(f"u1_front_rail_{zz}", (-1.175, U1YF + 0.125, zz), (4.16, 0.14, hh), oak, bevel=0.028, segments=1)
    B.box(f"u1_back_rail_{zz}", (-1.175, U1YB - 0.05, zz), (4.16, 0.13, hh), oak, bevel=0.026, segments=1)
for xx in (-3.18, -2.95, -1.62, -0.92, 0.02, 0.82):
    B.box(f"u1_front_stud{xx}", (xx, U1YF + 0.12, 4.30), (0.155, 0.135, 1.98), oak, bevel=0.024)
B.box("u1_front_sillrail_l", (-2.30, U1YF + 0.135, 3.84), (1.20, 0.085, 0.10), oak, bevel=0.02)
B.box("u1_front_sillrail_r", (-0.25, U1YF + 0.135, 3.84), (1.18, 0.085, 0.10), oak, bevel=0.02)
B.beam("u1_front_brace_a", (-3.14, U1YF + 0.125, 3.55), (-2.82, U1YF + 0.125, 3.86), 0.10, 0.125, oak, bevel=0.022)
B.beam("u1_front_brace_b", (0.82, U1YF + 0.125, 5.02), (0.22, U1YF + 0.125, 4.52), 0.10, 0.125, oak, bevel=0.022)
B.beam("u1_front_brace_c", (-0.92, U1YF + 0.125, 4.04), (-1.45, U1YF + 0.125, 4.04), 0.10, 0.125, oak, bevel=0.022) if False else None
for zz, hh in ((3.42, 0.20), (5.11, 0.22)):
    for sx, xx in ((-1, U1X0 - 0.035), (1, U1X1 + 0.035)):
        B.box(f"u1_side_rail{sx}_{zz}", (xx, 0.10, zz), (0.14, 5.92, hh), oak, bevel=0.028, segments=1)
for yy in (-2.74, 2.94, -2.45, 0.20, -0.88, 1.72):
    B.box(f"u1_left_stud{yy}", (U1X0 - 0.04, yy, 4.30), (0.135, 0.155, 1.98), oak, bevel=0.024)
for yy in (-2.74, 2.94, -1.5, 0.0, 1.5):
    B.box(f"u1_right_stud{yy}", (U1X1 + 0.04, yy, 4.30), (0.135, 0.155, 1.98), oak, bevel=0.024)
for zz in (3.70, 4.95):
    B.box(f"u1_right_rail{zz}", (U1X1 + 0.04, 0.10, zz), (0.13, 5.8, 0.13), oak, bevel=0.024)
B.beam("u1_left_brace_a", (U1X0 - 0.05, -2.58, 3.62), (U1X0 - 0.05, -2.12, 3.98), 0.10, 0.125, oak, bevel=0.022)
B.beam("u1_left_brace_b", (U1X0 - 0.05, 0.32, 4.08), (U1X0 - 0.05, 1.28, 4.98), 0.10, 0.125, oak, bevel=0.022)
B.beam("u1_left_brace_c", (U1X0 - 0.05, 2.92, 4.36), (U1X0 - 0.05, 1.72, 5.04), 0.10, 0.125, oak, bevel=0.022)
B.beam("u1_right_brace_a", (U1X1 + 0.05, 2.92, 5.00), (U1X1 + 0.05, 1.70, 4.00), 0.105, 0.125, oak, bevel=0.022)
for xx in (-3.14, -2.84, -1.20, -0.82, 0.16, 0.80):
    B.box(f"u1_back_stud{xx}", (xx, U1YB - 0.04, 4.30), (0.15, 0.125, 1.98), oak, bevel=0.024)
B.beam("u1_back_brace_a", (-3.14, U1YB - 0.05, 3.55), (-2.72, U1YB - 0.05, 3.95), 0.10, 0.12, oak, bevel=0.022)
B.beam("u1_back_brace_b", (-1.45, U1YB - 0.05, 5.02), (-0.70, U1YB - 0.05, 4.25), 0.10, 0.12, oak, bevel=0.022)
B.beam("u1_back_brace_c", (0.38, U1YB - 0.05, 5.02), (0.86, U1YB - 0.05, 4.62), 0.10, 0.12, oak, bevel=0.022)

# second jetty
B.box("jetty2_deck", (-1.20, 0.33, 5.30), (4.40, 6.42, 0.18), oak, bevel=0.035, segments=1)
B.box("jetty2_bressummer_front", (-1.20, 3.28, 5.27), (4.44, 0.22, 0.27), oak, bevel=0.035, segments=1)
B.box("jetty2_bressummer_back", (-1.20, -2.88, 5.27), (4.44, 0.19, 0.25), oak, bevel=0.03, segments=1)
for sx, xx in ((-1, -3.38), (1, 0.99)):
    B.box(f"jetty2_bressummer_side{sx}", (xx, 0.25, 5.27), (0.20, 6.90, 0.27), oak, bevel=0.032, segments=1)
for k in range(8):
    xx = -3.22 + k * 0.57
    B.box(f"jetty2_joist_f{k}", (xx, 3.36, 5.28), (0.11, 0.28, 0.155), oak, bevel=0.024)
for xx in (-3.28, -2.55, -1.80, -1.05, -0.30, 0.45, 0.90):
    B.beam(f"jetty2_corbel_f{xx}", (xx, 2.98, 4.98), (xx, 3.32, 5.28), 0.135, 0.15, oak, bevel=0.026)
for sx, xx, xt in ((-1, -3.17, -3.39), (1, 0.90, 1.00)):
    for yy in (-2.55, -1.20, 0.15, 1.50, 2.65):
        B.beam(f"jetty2_corbel_s{sx}_{yy}", (xx, yy, 4.98), (xt, yy, 5.28), 0.14, 0.15, oak, bevel=0.026)
# level 2 walls
U2Z0, U2Z1 = 5.38, 7.02
U2X0, U2X1, U2YF, U2YB = -3.34, 0.95, 3.25, -2.80
u2_front = [(-2.38, -1.08, 5.90, 6.78), (-0.42, 0.28, 5.98, 6.74)]
u2_back = [(-1.75, -0.65, 5.92, 6.74)]
u2_left = [(0.45, 1.55, 5.92, 6.74), (-2.15, -1.15, 5.98, 6.70)]
u2_right = [(1.30, 2.35, 5.92, 6.74), (-1.7, -0.7, 5.98, 6.72)]
wall_x("u2_front", U2X0, U2X1, U2YF, 0.22, U2Z0, U2Z1, u2_front, plaster)
wall_x("u2_back", U2X0, U2X1, U2YB, 0.22, U2Z0, U2Z1, u2_back, plaster)
wall_y("u2_left", -2.82, 3.26, U2X0, 0.22, U2Z0, U2Z1, u2_left, plaster)
wall_y("u2_right", -2.82, 3.26, U2X1, 0.22, U2Z0, U2Z1, u2_right, plaster)
for nm, a, b, wz0, wz1, cols in [("u2_front_big", -2.38, -1.08, 5.90, 6.78, 2), ("u2_front_small", -0.42, 0.28, 5.98, 6.74, 1)]:
    window("y", U2YF, a, b, wz0, wz1, +1, oak, stone, glow_honey, cols=cols, rows=2, name=nm)
for i, (a, b, wz0, wz1) in enumerate(u2_back):
    window("y", U2YB, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"u2_back_win{i}")
for i, (a, b, wz0, wz1) in enumerate(u2_left):
    window("x", U2X0, a, b, wz0, wz1, -1, oak, stone, glow_honey, cols=2, rows=2, name=f"u2_left_win{i}")
for i, (a, b, wz0, wz1) in enumerate(u2_right):
    window("x", U2X1, a, b, wz0, wz1, +1, oak, stone, glow_honey, cols=2, rows=2, name=f"u2_right_win{i}")
# level 2 framing
for zz, hh in ((5.56, 0.18), (6.92, 0.21)):
    B.box(f"u2_front_rail_{zz}", (-1.195, U2YF + 0.125, zz), (4.24, 0.14, hh), oak, bevel=0.028, segments=1)
    B.box(f"u2_back_rail_{zz}", (-1.195, U2YB - 0.05, zz), (4.24, 0.13, hh), oak, bevel=0.026, segments=1)
for xx in (-3.24, -2.52, -0.94, -0.55, 0.45, 0.86):
    B.box(f"u2_front_stud{xx}", (xx, U2YF + 0.12, 6.18), (0.15, 0.135, 1.62), oak, bevel=0.024)
B.beam("u2_front_brace_a", (-3.22, U2YF + 0.125, 5.64), (-2.62, U2YF + 0.125, 5.86), 0.10, 0.125, oak, bevel=0.022)
B.beam("u2_front_brace_b", (0.84, U2YF + 0.125, 5.64), (0.46, U2YF + 0.125, 5.88), 0.10, 0.125, oak, bevel=0.022)
for sy, yy in ((-1, U2YB - 0.05), (1, U2YF + 0.125)):
    for sx, xx in ((-1, U2X0 - 0.035), (1, U2X1 + 0.035)):
        B.box(f"u2_side_rail_{sx}_{sy}", (xx, -0.05 if sy < 0 else 0.2, 6.16), (0.137, 6.05, 1.56), oak, bevel=0.026) if False else None
for zz, hh in ((5.56, 0.18), (6.92, 0.21)):
    for sx, xx in ((-1, U2X0 - 0.035), (1, U2X1 + 0.035)):
        B.box(f"u2_side_rail{sx}_{zz}", (xx, 0.22, zz), (0.137, 6.18, hh), oak, bevel=0.028, segments=1)
for yy in (-2.72, 3.16, 0.20, -2.28, -0.95, 1.68):
    B.box(f"u2_left_stud{yy}", (U2X0 - 0.04, yy, 6.18), (0.135, 0.15, 1.58), oak, bevel=0.024)
for yy in (-2.72, 3.16, 0.20, 1.02, 2.50, -1.95, -0.42):
    B.box(f"u2_right_stud{yy}", (U2X1 + 0.04, yy, 6.18), (0.135, 0.15, 1.58), oak, bevel=0.024)
B.beam("u2_left_brace", (U2X0 - 0.05, 2.92, 6.88), (U2X0 - 0.05, 1.98, 6.08), 0.10, 0.125, oak, bevel=0.022)
B.beam("u2_right_brace", (U2X1 + 0.05, -1.86, 5.64), (U2X1 + 0.05, -1.02, 5.96), 0.10, 0.125, oak, bevel=0.022)
for xx in (-3.24, -2.05, -1.45, -0.42, 0.15, 0.86):
    B.box(f"u2_back_stud{xx}", (xx, U2YB - 0.04, 6.18), (0.15, 0.12, 1.58), oak, bevel=0.024)
B.beam("u2_back_brace", (-3.22, U2YB - 0.05, 5.64), (-2.46, U2YB - 0.05, 6.12), 0.10, 0.12, oak, bevel=0.022)
# pegs
for (px, py, pz) in [(-2.95, U1YF + 0.20, 3.50), (-1.62, U1YF + 0.20, 5.03), (0.82, U1YF + 0.20, 3.50), (-3.18, U1YF + 0.20, 5.02), (0.82, U1YF + 0.20, 5.04),
                     (-3.25, U2YF + 0.20, 5.63), (-0.55, U2YF + 0.20, 6.84), (0.86, U2YF + 0.20, 5.64), (-0.94, U2YF + 0.20, 6.84),
                     (U1X0 - 0.12, -2.45, 5.02), (U1X0 - 0.12, 0.20, 3.50), (U1X0 - 0.12, 2.94, 5.03), (U1X1 + 0.12, 2.94, 3.50), (U1X1 + 0.12, -1.5, 5.02),
                     (U2X0 - 0.12, 2.4, 6.84), (U2X0 - 0.12, -2.28, 5.64), (U2X1 + 0.12, 2.50, 5.64), (U2X1 + 0.12, -1.95, 6.84)]:
    B.sphere_uv(f"apoth_peg_{px:.2f}_{py:.2f}_{pz:.2f}", (px, py, pz), (0.030, 0.03, 0.030), oak, segments=8, rings=5)

# =========================================================================== 06 MAIN GABLE ROOF
B.set_collection("06_Roof")
RX, RZ = -1.195, 9.14
EY0, EY1 = -3.00, 3.64
EXL, EXR, EZ = -3.62, 1.23, 7.03
B.extrude_poly("gable_triangle_front", [(-2.13, 0), (2.13, 0), (0, 1.89)], 0.22, plaster, origin=(RX, U2YF, U2Z1), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=1)
B.extrude_poly("gable_triangle_back", [(-2.13, 0), (2.13, 0), (0, 1.89)], 0.22, plaster, origin=(RX, U2YB, U2Z1), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=1)
# roof sheathing
B.extrude_poly("roof_deck_l", [(EXL - 0.02, EZ - 0.075), (RX, RZ - 0.085), (RX, RZ - 0.005), (EXL - 0.015, EZ + 0.008)], 6.64, oak, origin=(0, (EY0 + EY1) / 2, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
B.extrude_poly("roof_deck_r", [(RX, RZ - 0.085), (EXR + 0.02, EZ - 0.075), (EXR + 0.015, EZ + 0.008), (RX, RZ - 0.005)], 6.64, oak, origin=(0, (EY0 + EY1) / 2, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
SL = math.hypot(RX - EXL, RZ - EZ)
upL = ((RX - EXL) / SL, 0, (RZ - EZ) / SL)
upR = ((RX - EXR) / SL, 0, (RZ - EZ) / SL)
shingle_plane("roof_left", (EXL, (EY0 + EY1) / 2, EZ), (0, 1, 0), upL, EY1 - EY0, SL, 0.36, 0.40, 0.46, [slate_a, slate_b, slate_a], 611, weights=[0.50, 0.34, 0.16])
shingle_plane("roof_right", (EXR, (EY0 + EY1) / 2, EZ), (0, 1, 0), upR, EY1 - EY0, SL, 0.36, 0.40, 0.46, [slate_a, slate_b, slate_a], 612, weights=[0.50, 0.34, 0.16])
# ridge cap and copper collars
B.tube("gable_ridge_cap", [(RX, EY0 - 0.04, RZ + 0.02), (RX, (EY0 + EY1) / 2, RZ + 0.025), (RX, EY1 + 0.04, RZ + 0.02)], 0.078, 12, slate_b)
for k, yy in enumerate((EY0 + 0.08, EY1 - 0.08)):
    B.ring_torus(f"gable_ridge_collar{k}", (RX, yy, RZ + 0.022), 0.085, 0.026, copper, segments=14, sides=6, axis="Y")
# bargeboards at front and back gables
for yy in (EY1 + 0.005, EY0 - 0.005):
    for s, ex in ((-1, EXL - 0.02), (1, EXR + 0.02)):
        ez = EZ - 0.05
        B.beam(f"gable_barge_{yy}_{s}", (RX, yy, RZ - 0.045), (ex, yy, ez), 0.215, 0.125, oak, up=(0, 1, 0), bevel=0.028)
        B.box(f"gable_barge_pendant_{yy}_{s}", (ex, yy, ez - 0.15), (0.14, 0.115, 0.23), oak, bevel=0.045)
    B.box(f"gable_barge_tie_{yy}", (RX, yy, RZ - 0.075), (0.30, 0.125, 0.19), oak, bevel=0.03)
# front gable timbering
YGF = U2YF + 0.15
B.box("gable_tie", (RX, YGF, 7.12), (4.30, 0.145, 0.20), oak, bevel=0.028, segments=1)
B.box("gable_collar", (RX, YGF, 8.02), (1.72, 0.14, 0.17), oak, bevel=0.026)
B.box("gable_kingpost", (RX, YGF + 0.005, 8.36), (0.155, 0.14, 0.98), oak, bevel=0.025)
for s in (-1, 1):
    B.beam(f"gable_strut{s}", (RX + s * 0.82, YGF, 8.04), (RX + s * 0.07, YGF, 8.76), 0.12, 0.135, oak, bevel=0.024)
    B.beam(f"gable_tiebrace{s}", (RX + s * 1.78, YGF, 7.22), (RX + s * 1.20, YGF, 7.96), 0.115, 0.135, oak, bevel=0.022)
    B.box(f"gable_queen{s}", (RX + s * 1.20, YGF, 7.57), (0.13, 0.13, 0.84), oak, bevel=0.022)
# small oculus in gable
OGX, OGY, OGZ = RX, YGF + 0.01, 7.52
B.ring_torus("gable_oculus_frame", (OGX, OGY, OGZ), 0.25, 0.062, oak, segments=22, sides=8, axis="Y")
disc = [(0.205 * math.cos(a), 0.205 * math.sin(a)) for a in [i * math.tau / 22 for i in range(22)]]
B.extrude_poly("gable_oculus_glass", disc, 0.045, glow_honey, origin=(OGX, OGY, OGZ), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
B.box("gable_oculus_mull_v", (OGX, OGY + 0.03, OGZ), (0.045, 0.045, 0.41), oak, bevel=0.01)
B.box("gable_oculus_mull_h", (OGX, OGY + 0.03, OGZ), (0.41, 0.045, 0.045), oak, bevel=0.01)
# crooked top finial (bent wrought-iron weather vane + carved oak spire)
fin = [(0, 0), (0.10, 0.16), (0.045, 0.29), (0.12, 0.45), (0.05, 0.56), (0.038, 0.81), (0.0, 0.95), (-0.038, 0.81), (-0.05, 0.56), (-0.12, 0.45), (-0.045, 0.29), (-0.10, 0.16)]
B.extrude_poly("gable_finial", fin, 0.125, oak, origin=(RX, EY1 + 0.05, RZ + 0.03), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
B.tube("gable_weathervane_rod", [(RX, EY1 + 0.05, RZ + 0.55), (RX + 0.04, EY1 + 0.08, RZ + 0.82), (RX + 0.16, EY1 + 0.10, RZ + 0.90), (RX + 0.22, EY1 + 0.10, RZ + 0.84)], 0.022, 7, iron)
B.extrude_poly("gable_weathervane_arrow", [(0, 0), (0.15, 0.05), (0.15, -0.05)], 0.025, iron, origin=(RX + 0.18, EY1 + 0.10, RZ + 0.88), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.008)
B.sphere_uv("gable_finial_orb", (RX, EY1 + 0.05, RZ + 0.52), (0.078, 0.07, 0.078), brass, segments=14, rings=7)
# back gable timbering (simple)
B.box("back_gable_tie", (RX, U2YB - 0.15, 7.12), (4.30, 0.14, 0.19), oak, bevel=0.026)
B.box("back_gable_collar", (RX, U2YB - 0.14, 8.02), (1.72, 0.135, 0.16), oak, bevel=0.024)
B.box("back_gable_king", (RX, U2YB - 0.14, 8.36), (0.15, 0.135, 0.96), oak, bevel=0.024)
for s in (-1, 1):
    B.beam(f"back_gable_strut{s}", (RX + s * 0.82, U2YB - 0.14, 8.04), (RX + s * 0.07, U2YB - 0.14, 8.76), 0.115, 0.13, oak, bevel=0.022)
    B.beam(f"back_gable_tiebrace{s}", (RX + s * 1.78, U2YB - 0.14, 7.22), (RX + s * 1.20, U2YB - 0.14, 7.96), 0.11, 0.13, oak, bevel=0.022)
# roof copper gutters along both eaves + downpipe at front-left
gutter_profile = [(-0.115, 0.035), (-0.078, -0.07), (0.0, -0.115), (0.078, -0.07), (0.115, 0.035), (0.09, 0.035), (0.055, -0.05), (0.0, -0.078), (-0.055, -0.05), (-0.09, 0.035)]
for s, ex in ((1, EXR + 0.08), (-1, EXL - 0.08)):
    B.extrude_profile_x(f"roof_gutter{s}", [(ex, EZ - 0.095 + z) for y, z in gutter_profile][:0] or [(s * (abs(ex) + y), EZ - 0.095 + z) for y, z in gutter_profile], EY0, EY1, copper, bevel=0.008)
    for k in range(7):
        yy = EY0 + 0.22 + k * 1.02
        B.beam(f"gutter_hanger{s}_{k}", (s * (abs(ex) - 0.08), yy, EZ - 0.02), (s * (abs(ex) + 0.12), yy, EZ - 0.16), 0.035, 0.06, iron, bevel=0.01)
sp = [(EXL - 0.10, 3.50, EZ - 0.19), (EXL - 0.10, 3.54, EZ - 0.80), (EXL + 0.02, 3.54, 5.00), (CX0 - 0.16, 3.06, 4.45), (CX0 - 0.17, 2.86, 3.60), (CX0 - 0.16, 2.82, 2.80), (CX0 - 0.18, 2.92, 2.25)]
B.tube("roof_downspout", sp, 0.050, 10, copper)
for i, (px, py, pz) in enumerate(sp[2:6]):
    B.ring_torus(f"downspout_strap{i}", (px, py, pz), 0.06, 0.017, iron, segments=14, sides=6, axis="Z" if abs(sp[3][2] - sp[2][2]) > 0.3 else "Z")

# =========================================================================== 07 FORGE WING
B.set_collection("07_Forge")
FX0, FX1, FBY, FFY = 0.85, 3.25, -2.80, 2.65
# back gable-following stone wall
B.extrude_poly("forge_back_wall", [(0.83, 0.45), (3.25, 0.45), (3.25, 3.56), (0.83, 4.62)], 0.25, stone, origin=(0, FBY, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025, segments=1)
# low side walls with heavy stone capped by oak plates
B.box("forge_right_lowwall", (FX1, -0.95, 0.88), (0.24, 3.70, 0.86), stone, bevel=0.045, segments=1)
B.box("forge_right_cap", (FX1, -0.95, 1.335), (0.32, 3.80, 0.10), oak, bevel=0.026)
# edge stones on low wall
for k in range(7):
    yy = -2.58 + k * 0.50
    B.box(f"forge_lowwall_stone{k}", (FX1 + 0.135, yy, 0.90 + (0.0 if k % 2 else 0.0)), (0.16, 0.46, 0.30), stone, bevel=0.045, segments=1, rot=(0, 0, rng.uniform(-0.02, 0.02)))
# heavy sloping front tie beam and posts
B.beam("forge_tie_beam", (0.94, 2.57, 4.50), (3.18, 2.57, 3.45), 0.20, 0.21, oak, up=(0, 1, 0), bevel=0.03, segments=1)
for i, (px, top, bot) in enumerate([(1.00, 4.40, 0.47), (3.12, 3.40, 0.47)]):
    B.box(f"forge_post{i}", (px, 2.55, (top + bot) / 2), (0.21, 0.21, top - bot), oak, bevel=0.032, segments=1)
    B.box(f"forge_post_base{i}", (px, 2.55, 0.60), (0.34, 0.34, 0.28), stone, bevel=0.055, segments=1)
    B.box(f"forge_post_cap{i}", (px, 2.55, top - 0.06), (0.28, 0.27, 0.11), oak, bevel=0.025)
B.beam("forge_brace_l", (1.10, 2.57, 3.86), (1.74, 2.57, 4.24), 0.115, 0.16, oak, bevel=0.024)
B.beam("forge_brace_r", (3.02, 2.57, 3.17), (2.50, 2.57, 3.72), 0.115, 0.16, oak, bevel=0.024)
# side eave post mid-right (supports eave) and a short brace
B.box("forge_eave_post", (3.12, 1.22, 1.93), (0.17, 0.17, 2.95), oak, bevel=0.028)
B.box("forge_eave_post_base", (3.12, 1.22, 0.60), (0.28, 0.28, 0.29), stone, bevel=0.05)
B.box("forge_eave_plate", (3.12, 2.00, 3.28), (0.19, 1.62, 0.19), oak, bevel=0.028)
B.beam("forge_eave_brace", (3.12, 1.34, 2.86), (3.12, 2.10, 3.20), 0.105, 0.13, oak, bevel=0.022)
# forge roof deck, rafters, slates, gutter, barge boards
FO_EAVE_X, FO_EAVE_Z, FO_HIGH_X, FO_HIGH_Z = 3.68, 3.28, 0.76, 4.72
B.extrude_poly("forge_roof_deck", [(FO_EAVE_X, FO_EAVE_Z - 0.075), (FO_HIGH_X, FO_HIGH_Z - 0.085), (FO_HIGH_X, FO_HIGH_Z - 0.01), (FO_EAVE_X - 0.04, FO_EAVE_Z + 0.012)], 6.58, oak, origin=(0, 0.31, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
FSL = math.hypot(FO_EAVE_X - FO_HIGH_X, FO_HIGH_Z - FO_EAVE_Z)
upF = (-(FO_EAVE_X - FO_HIGH_X) / FSL, 0, (FO_HIGH_Z - FO_EAVE_Z) / FSL)
shingle_plane("forge_roof", (FO_EAVE_X, 0.31, FO_EAVE_Z), (0, 1, 0), upF, 6.58, FSL, 0.36, 0.39, 0.46, [slate_a, slate_b, slate_a], 621, weights=[0.52, 0.32, 0.16])
B.box("forge_fascia", (FO_EAVE_X + 0.025, 0.31, FO_EAVE_Z - 0.065), (0.105, 6.64, 0.215), oak, bevel=0.026, segments=1)
for yy in (-2.88, 3.48):
    B.beam(f"forge_barge_{yy}", (FO_EAVE_X + 0.05, yy, FO_EAVE_Z - 0.03), (0.74, yy, FO_HIGH_Z + 0.01), 0.21, 0.125, oak, up=(0, 1, 0), bevel=0.028)
    B.box(f"forge_barge_pendant_{yy}", (FO_EAVE_X + 0.055, yy, FO_EAVE_Z - 0.16), (0.130, 0.115, 0.22), oak, bevel=0.045)
    B.box(f"forge_barge_foot_{yy}", (0.82, yy, FO_HIGH_Z - 0.03), (0.26, 0.125, 0.19), oak, bevel=0.03)
for k in range(8):
    yy = -2.72 + k * 0.85
    B.beam(f"forge_rafter{k}", (3.62, yy, 3.225), (2.90, yy, 3.59), 0.09, 0.13, oak, bevel=0.02)
gutter_prof2 = [(-0.11, 0.03), (-0.075, -0.065), (0.0, -0.11), (0.075, -0.065), (0.11, 0.03), (0.085, 0.03), (0.05, -0.045), (0.0, -0.07), (-0.05, -0.045), (-0.085, 0.03)]
B.extrude_profile_x("forge_gutter", [(FO_EAVE_X + 0.06 + y, FO_EAVE_Z - 0.10 + z) for y, z in gutter_prof2], -2.94, 3.53, copper, bevel=0.008)
for k in range(6):
    yy = -2.65 + k * 1.1
    B.beam(f"forge_gutter_hanger{k}", (FO_EAVE_X - 0.02, yy, FO_EAVE_Z - 0.02), (FO_EAVE_X + 0.16, yy, FO_EAVE_Z - 0.16), 0.035, 0.065, iron, bevel=0.01)

# ---- hearth, embers, copper hood, flue and stone chimney
HXC, HYC = 2.20, -2.03
B.box("forge_hearth", (HXC, HYC, 0.86), (1.66, 0.96, 0.82), stone, bevel=0.065, segments=1)
B.box("forge_hearth_cap", (HXC, HYC + 0.01, 1.305), (1.74, 1.04, 0.095), stone, bevel=0.038, segments=1)
for k in range(5):
    B.box(f"forge_hearth_fstone_l{k}", (HXC - 0.83, HYC + 0.01 + (0.0), 0.55 + k * 0.15), (0.09, 0.92, 0.13), stone, bevel=0.03, segments=1) if False else None
# coal mound and embers
B.sphere_uv("forge_coal_bed", (HXC, HYC, 1.36), (0.62, 0.33, 0.11), glass_dark, segments=20, rings=10)
cr = random.Random(912)
for k in range(15):
    ex = HXC + cr.uniform(-0.50, 0.50)
    ey = HYC + cr.uniform(-0.24, 0.24)
    ez = 1.36 + 0.11 * max(0.0, 1 - ((ex - HXC) / 0.62) ** 2 - ((ey - HYC) / 0.33) ** 2) ** 0.5
    r = cr.uniform(0.055, 0.11)
    B.sphere_uv(f"forge_ember{k}", (ex, ey, ez), (r, r * 0.9, r * 0.65), ember if k % 3 else glow_lantern, segments=8, rings=5)
    B.sphere_uv(f"forge_coal{k}", (ex + cr.uniform(-0.13, 0.13), ey + cr.uniform(-0.1, 0.1), ez + 0.008), (r * 1.15, r, r * 0.8), glass_dark, segments=7, rings=4)
# iron firedogs / grate bars across the fire
for k, dy in enumerate((-0.19, 0.0, 0.19)):
    B.tube(f"forge_grate_bar{k}", [(HXC - 0.58, HYC + dy, 1.345), (HXC + 0.58, HYC + dy, 1.345)], 0.019, 6, iron)
    B.box(f"forge_grate_foot{k}_l", (HXC - 0.56, HYC + dy, 1.37), (0.045, 0.045, 0.10), iron, bevel=0.01)
    B.box(f"forge_grate_foot{k}_r", (HXC + 0.56, HYC + dy, 1.37), (0.045, 0.045, 0.10), iron, bevel=0.01)
# copper hood: tapered rectangular funnel
hx0, hx1, hy0, hy1, hz0 = 1.38, 3.04, -2.58, -1.50, 1.94
tx0, tx1, ty0, ty1, tz1 = 2.02, 2.46, -2.60, -2.16, 3.35
hood_verts = [(hx0, hy0, hz0), (hx1, hy0, hz0), (hx1, hy1, hz0), (hx0, hy1, hz0),
              (tx0, ty0, tz1), (tx1, ty0, tz1), (tx1, ty1, tz1), (tx0, ty1, tz1)]
hood_faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]
B.mesh_obj("forge_hood", hood_verts, hood_faces, copper, bevel=0.022, bevel_segments=1)
B.beam("forge_hood_front_band", (hx0 - 0.02, hy1 + 0.015, hz0 + 0.025), (hx1 + 0.02, hy1 + 0.015, hz0 + 0.025), 0.075, 0.06, brass, up=(0, 1, 0), bevel=0.016)
B.beam("forge_hood_side_band_l", (hx0 - 0.015, hy0, hz0 + 0.025), (hx0 - 0.015, hy1, hz0 + 0.025), 0.075, 0.06, brass, up=(-1, 0, 0), bevel=0.016)
B.beam("forge_hood_side_band_r", (hx1 + 0.015, hy0, hz0 + 0.025), (hx1 + 0.015, hy1, hz0 + 0.025), 0.075, 0.06, brass, up=(1, 0, 0), bevel=0.016)
for k in range(9):
    rx = hx0 + 0.09 + k * (hx1 - hx0 - 0.18) / 8
    B.sphere_uv(f"hood_rivet{k}", (rx, hy1 + 0.052, hz0 + 0.03), (0.028, 0.025, 0.028), brass, segments=8, rings=5)
for s, xx in ((-1, hx0 - 0.048), (1, hx1 + 0.048)):
    for k in range(4):
        ry = hy0 + 0.16 + k * 0.24
        B.sphere_uv(f"hood_side_rivet{s}_{k}", (xx, ry, hz0 + 0.03), (0.025, 0.028, 0.028), brass, segments=8, rings=5)
B.ring_torus("hood_throat_ring", (2.24, -2.38, tz1 - 0.03), 0.235, 0.038, brass, segments=22, sides=7)
B.tube("hood_flue_pipe", [(2.24, -2.38, tz1 - 0.02), (2.24, -2.38, 4.24)], 0.195, 16, verdigris)
B.ring_torus("hood_flue_band", (2.24, -2.38, 3.84), 0.20, 0.03, copper, segments=20, sides=7)
# stone chimney stack rising through the forge roof
CHX, CHY = 2.24, -2.35
B.box("forge_chimney_core", (CHX, CHY, 6.05), (0.76, 0.70, 3.95), stone, bevel=0.04)
for cidx in range(12):
    zc = 4.15 + cidx * 0.275
    for sy in (-1, 1):
        if cidx % 2 == 0:
            B.box(f"fchim_fb_{cidx}_{sy}_a", (CHX - 0.19, CHY + sy * 0.315, zc), (0.38, 0.175, 0.254), stone, bevel=0.035, segments=1)
            B.box(f"fchim_fb_{cidx}_{sy}_b", (CHX + 0.205, CHY + sy * 0.315, zc), (0.42, 0.175, 0.254), stone, bevel=0.035, segments=1)
        else:
            B.box(f"fchim_fb_mid_{cidx}_{sy}", (CHX, CHY + sy * 0.315, zc), (0.90, 0.175, 0.254), stone, bevel=0.04, segments=1)
    for sx in (-1, 1):
        B.box(f"fchim_side_{cidx}_{sx}", (CHX + sx * 0.375, CHY, zc), (0.175, 0.74, 0.254), stone, bevel=0.035, segments=1)
B.box("forge_chimney_corbel_a", (CHX, CHY, 7.50), (0.94, 0.88, 0.15), stone, bevel=0.045, segments=1)
B.box("forge_chimney_corbel_b", (CHX, CHY, 7.63), (1.08, 1.00, 0.12), stone, bevel=0.04, segments=1)
B.box("forge_chimney_cap", (CHX, CHY, 7.765), (1.16, 1.08, 0.14), stone, bevel=0.05, segments=1)
B.lathe("forge_chimney_pot", [(0.16, 0.0), (0.19, 0.05), (0.185, 0.10), (0.155, 0.16), (0.145, 0.38), (0.185, 0.47), (0.21, 0.52), (0.16, 0.52)], 20, terracotta, center=(CHX, CHY, 7.83), smooth=True)
B.lathe("forge_chimney_pot_inner", [(0.0, 0.52), (0.145, 0.52), (0.07, 0.51)], 20, glass_dark, center=(CHX, CHY, 7.83), smooth=False)
# soot-dark opening under the hood
B.sphere_uv("forge_soot_lip", (2.20, -2.40, 1.94), (0.60, 0.42, 0.10), glass_dark, segments=18, rings=8)

# ---- anvil on oak stump
STX, STY, STZ = 2.56, 2.02, 0.47
B.lathe("anvil_stump", [(0.33, 0.0), (0.31, 0.06), (0.285, 0.30), (0.295, 0.50), (0.30, 0.555), (0.25, 0.56)], 22, oak, center=(STX, STY, STZ), smooth=True)
for k in range(14):
    a = k * math.tau / 14
    B.box(f"stump_rib{k}", (STX + math.cos(a) * 0.292, STY + math.sin(a) * 0.292, STZ + 0.28), (0.035, 0.028, 0.47), oak, rot=(0, 0, a), bevel=0.012) if False else None
anvil = [(-0.34, 0.0), (0.26, 0.0), (0.28, 0.025), (0.22, 0.075), (0.125, 0.105), (0.115, 0.265), (0.25, 0.305), (0.36, 0.31), (0.47, 0.345), (0.50, 0.375), (0.40, 0.405), (0.22, 0.42), (-0.22, 0.42), (-0.25, 0.335), (-0.11, 0.295), (-0.11, 0.115), (-0.26, 0.075), (-0.34, 0.045)]
B.extrude_poly("anvil_body", anvil, 0.23, iron, origin=(STX, STY, STZ + 0.56), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=1)
B.box("anvil_faceplate", (STX - 0.015, STY, STZ + 0.56 + 0.424), (0.44, 0.225, 0.022), iron, bevel=0.01)
B.box("anvil_hardy_hole", (STX - 0.15, STY, STZ + 0.56 + 0.435), (0.035, 0.035, 0.012), glass_dark, bevel=0.004)
# hammer resting on the anvil face
B.tube("anvil_hammer_handle", [(STX - 0.26, STY - 0.09, STZ + 0.56 + 0.478), (STX + 0.20, STY - 0.06, STZ + 0.56 + 0.485)], 0.024, 9, oak)
B.box("anvil_hammer_head", (STX + 0.24, STY - 0.06, STZ + 0.56 + 0.485), (0.105, 0.24, 0.105), iron, rot=(0, 0, 0.12), bevel=0.024, segments=1)
# tongs leaning on the stump and a horseshoe
for s in (-1, 1):
    B.tube(f"anvil_tongs_{s}", [(STX + 0.42, STY + 0.12 + s * 0.015, STZ), (STX + 0.27, STY + 0.10 + s * 0.02, STZ + 0.42), (STX + 0.18, STY + 0.07 + s * 0.045, STZ + 0.70)], 0.018, 6, iron)
B.ring_torus("anvil_tongs_pivot", (STX + 0.36, STY + 0.12, STZ + 0.15), 0.03, 0.012, iron, segments=10, sides=5, axis="Y")

# ---- bellows on an oak trestle to the left of the anvil
BLX, BLY = 1.33, 0.34
for yy in (0.02, 0.62):
    for sx in (-0.25, 0.25):
        B.beam(f"bellows_leg_{yy}_{sx}", (BLX + sx, BLY + yy, STZ), (BLX + sx * 0.86, BLY + yy, 1.045), 0.07, 0.07, oak, bevel=0.018)
    B.beam(f"bellows_stretcher_{yy}", (BLX - 0.27, BLY + yy, STZ + 0.28), (BLX + 0.27, BLY + yy, STZ + 0.28), 0.055, 0.065, oak, bevel=0.014)
B.beam("bellows_trestle_long", (BLX - 0.24, BLY - 0.02, 1.04), (BLX - 0.24, BLY + 0.68, 1.04), 0.065, 0.065, oak, bevel=0.016)
B.beam("bellows_trestle_long2", (BLX + 0.24, BLY - 0.02, 1.04), (BLX + 0.24, BLY + 0.68, 1.04), 0.065, 0.065, oak, bevel=0.016)
B.sphere_uv("bellows_bottom_board", (BLX, BLY + 0.06, 1.075), (0.30, 0.44, 0.045), oak, segments=18, rings=8)
B.sphere_uv("bellows_leather", (BLX, BLY + 0.06, 1.185), (0.288, 0.425, 0.125), dried, segments=20, rings=10)
for k, dy in enumerate((-0.28, -0.10, 0.08, 0.26)):
    pts = []
    for j in range(9):
        th = PI * j / 8
        pts.append((BLX + 0.298 * math.cos(th), BLY + 0.06 + dy, 1.185 + 0.138 * math.sin(th)))
    B.tube(f"bellows_rib{k}", pts, 0.014, 6, iron)
B.sphere_uv("bellows_top_board", (BLX, BLY + 0.06, 1.305), (0.30, 0.44, 0.05), oak, segments=18, rings=8)
B.tube("bellows_nozzle", [(BLX, BLY - 0.36, 1.175), (BLX, BLY - 0.62, 1.185), (BLX, BLY - 0.95, 1.20), (BLX, BLY - 1.22, 1.215)], [0.085, 0.070, 0.048, 0.032], 11, iron)
B.ring_torus("bellows_nozzle_ring", (BLX, BLY - 0.36, 1.175), 0.088, 0.02, brass, segments=16, sides=6, axis="Y")
B.tube("bellows_handle", [(BLX, BLY + 0.48, 1.31), (BLX, BLY + 0.64, 1.40), (BLX, BLY + 0.74, 1.45)], 0.030, 9, oak)
B.sphere_uv("bellows_handle_knob", (BLX, BLY + 0.755, 1.46), (0.045, 0.045, 0.045), oak, segments=12, rings=6)

# ---- quench trough with water on the right
QX, QY = 2.62, -0.28
B.box("quench_trough", (QX, QY, 0.725), (0.64, 0.98, 0.47), oak, bevel=0.032, segments=1)
for s in (-1, 1):
    B.box(f"quench_rim_yl{s}", (QX + s * 0.285, QY, 0.945), (0.085, 1.04, 0.09), oak, bevel=0.022)
    B.box(f"quench_rim_xl{s}", (QX, QY + s * 0.445, 0.945), (0.55, 0.09, 0.09), oak, bevel=0.022)
    B.box(f"quench_band_a{s}", (QX + s * 0.325, QY, 0.64), (0.02, 0.99, 0.055), iron, bevel=0.008)
    B.box(f"quench_band_b{s}", (QX + s * 0.325, QY, 0.84), (0.02, 0.99, 0.055), iron, bevel=0.008)
B.box("quench_water", (QX, QY, 0.918), (0.52, 0.86, 0.022), water, bevel=0.008)
B.tube("quench_dipper", [(QX + 0.12, QY + 0.25, 0.86), (QX + 0.11, QY + 0.28, 1.04), (QX + 0.18, QY + 0.44, 1.20)], 0.03, 8, iron)
B.extrude_poly("quench_trough_foot", [(-0.33, 0), (0.33, 0), (0.29, 0.12), (-0.29, 0.12)], 0.95, oak, origin=(QX, QY, 0.465), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02) if False else None

# ---- tool board on the cottage/forge party wall
TBX, TBY, TBZ = CX1 + 0.17, 1.86, 2.60
B.box("tool_board", (TBX, TBY, TBZ), (0.06, 1.18, 0.56), oak, bevel=0.022)
B.box("tool_board_rail", (TBX + 0.04, TBY, TBZ + 0.24), (0.035, 1.22, 0.075), oak, bevel=0.014)
for k in range(4):
    B.box(f"tool_peg{k}", (TBX + 0.06, TBY - 0.45 + k * 0.30, TBZ + 0.05), (0.09, 0.035, 0.035), oak, bevel=0.01)
# two hammers hanging vertically
for hi, (yy, hl) in enumerate([(-0.38, 0.40), (0.35, 0.34)]):
    B.tube(f"hanging_hammer_handle{hi}", [(TBX + 0.105, TBY + yy, TBZ - 0.14), (TBX + 0.105, TBY + yy + 0.01, TBZ - 0.14 + hl)], 0.025, 8, oak)
    B.box(f"hanging_hammer_head{hi}", (TBX + 0.11, TBY + yy + 0.01, TBZ - 0.16 + hl), (0.085, 0.21, 0.09), iron, bevel=0.022, segments=1)
# a pair of tongs and two horseshoes on the board
for s in (-1, 1):
    B.tube(f"hanging_tongs_{s}", [(TBX + 0.10, TBY - 0.18 + s * 0.02, TBZ + 0.20), (TBX + 0.10, TBY - 0.13, TBZ + 0.02), (TBX + 0.10, TBY - 0.04 + s * 0.045, TBZ - 0.20)], 0.017, 6, iron)
B.ring_torus("hanging_tongs_pivot", (TBX + 0.10, TBY - 0.145, TBZ + 0.06), 0.032, 0.013, iron, segments=10, sides=5, axis="X")
for hi, yy in enumerate((-0.08, 0.10)):
    B.tube(f"hanging_horseshoe{hi}", [(TBX + 0.085, TBY + yy + 0.09 * math.cos(a), TBZ + 0.06 + 0.10 * math.sin(a)) for a in [0.25 + 0.27 * i for i in range(17)]], 0.020, 6, iron)

# =========================================================================== 08 DRESSING: SIGN, LANTERNS, HERBS, VINES, PAVING
B.set_collection("08_Dressing")
# hanging Apothecary sign on a scrolled iron bracket right of the bay
SGX, SGY, SGZ = 0.79, 3.86, 2.88
B.beam("apoth_sign_arm", (SGX, U1YF + 0.12, 3.38), (SGX, 4.20, 3.38), 0.055, 0.07, iron, bevel=0.014)
B.tube("apoth_sign_scroll", [(SGX, U1YF + 0.16, 3.06), (SGX, U1YF + 0.30, 2.92), (SGX, U1YF + 0.52, 2.96), (SGX, U1YF + 0.66, 3.12), (SGX, U1YF + 0.57, 3.23), (SGX, U1YF + 0.46, 3.17)], 0.025, 7, iron)
B.sphere_uv("apoth_sign_arm_finial", (SGX, 4.22, 3.385), (0.052, 0.052, 0.052), brass, segments=12, rings=6)
for dy in (-0.28, 0.28):
    B.tube(f"apoth_sign_chain_{dy}", [(SGX, SGY + dy, 3.37), (SGX, SGY + dy, SGZ + 0.25)], 0.013, 6, iron)
    B.ring_torus(f"apoth_sign_link_{dy}", (SGX, SGY + dy, SGZ + 0.29), 0.030, 0.012, iron, segments=12, sides=5, axis="X")
board = [(-0.43, -0.17), (-0.40, 0.14), (-0.24, 0.31), (0.24, 0.31), (0.40, 0.14), (0.43, -0.17), (0.0, -0.37)]
B.extrude_poly("apoth_sign_board", board, 0.08, oak, origin=(SGX, SGY, SGZ), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.028, segments=2)
# raised copper retort-flask emblem on both sides
flask = [(-0.042, 0.015), (-0.14, 0.07), (-0.185, 0.14), (-0.15, 0.205), (-0.045, 0.235), (-0.033, 0.30), (0.033, 0.30), (0.045, 0.235), (0.15, 0.205), (0.185, 0.14), (0.14, 0.07), (0.042, 0.015)]
for s in (-1, 1):
    B.extrude_poly(f"sign_flask_{s}", [(u * 0.80, v * 0.80) for u, v in flask], 0.036, copper, origin=(SGX + s * 0.052, SGY, SGZ + 0.005), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.012)
    B.box(f"sign_flask_liquid_{s}", (SGX + s * 0.075, SGY, SGZ + 0.005 + 0.08), (0.014, 0.20, 0.035), glass_green, bevel=0.012)
    B.box(f"sign_flask_stopper_{s}", (SGX + s * 0.070, SGY, SGZ + 0.005 + 0.262), (0.035, 0.045, 0.035), brass, bevel=0.015)
    text_light(f"apoth_sign_text_{s}", "Apothecary", (SGX + s * 0.058, SGY, SGZ - 0.185), (PI / 2, 0, PI / 2 if s > 0 else -PI / 2), 0.132, brass, extrude=0.016, bevel=0.004, resolution_u=3, bevel_resolution=1)
for s in (-1, 1):
    _t = bpy.data.objects.get(f"apoth_sign_text_{s}")
    if _t is not None:
        _dm = _t.modifiers.new("LOD", "DECIMATE")
        _dm.ratio = 0.62
        bpy.context.view_layer.objects.active = _t
        for _o in bpy.context.selected_objects:
            _o.select_set(False)
        _t.select_set(True)
        bpy.ops.object.modifier_apply(modifier=_dm.name)
for sx in (-1, 1):
    for sz in (-1, 1):
        pass
# lantern on scrolled bracket left of the bay? place at x=-3.04 under jetty by the left corner
lantern("corner_lantern", -3.04, 3.10, 2.42, iron, glow_lantern, arm_from=(-3.04, 2.78, 2.86), s=0.92)


# ---------------- herb plants
def lavender_clump(name, cx, cy, cz, n, h, r):
    for k in range(n):
        a = r.uniform(0, math.tau)
        rr = r.uniform(0.0, 0.11)
        bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        hh = h * r.uniform(0.78, 1.12)
        tx, ty = bx + math.cos(a) * r.uniform(0.03, 0.09), by + math.sin(a) * r.uniform(0.02, 0.07)
        p0 = Vector((bx, by, cz))
        p1 = Vector(((bx + tx) / 2 + r.uniform(-.02, .02), (by + ty) / 2, cz + hh * 0.55))
        p2 = Vector((tx, ty, cz + hh))
        B.tube(f"{name}_stem{k}", [p0, p1, p2], [0.010, 0.008, 0.005], 5, herb_green)
        for j in range(7):
            t = 0.56 + 0.44 * j / 6
            pp = p0.lerp(p1, t / 0.55) if t <= 0.55 else p1.lerp(p2, (t - 0.55) / 0.45)
            off = 0.021 if j % 2 else -0.021
            B.sphere_uv(f"{name}_bud{k}_{j}", (pp.x + off, pp.y + r.uniform(-.012, .012), pp.z), (0.026, 0.023, 0.034), lavender, segments=6, rings=3)
        for li in range(2):
            lp = p0.lerp(p1, 0.25 + li * 0.22)
            B.sphere_uv(f"{name}_leaf{k}_{li}", (lp.x + (0.04 if li else -0.04), lp.y + 0.01, lp.z), (0.055, 0.016, 0.022), herb_light, segments=6, rings=3)


def bushy_herb(name, cx, cy, cz, n, h, r, flower_mat=None):
    for k in range(n):
        a = k * 2.4 + r.uniform(-0.3, 0.3)
        rr = r.uniform(0.02, 0.12)
        bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        hh = h * r.uniform(0.7, 1.15)
        tip = Vector((bx + math.cos(a) * r.uniform(0.02, 0.09), by + math.sin(a) * r.uniform(0.02, 0.08), cz + hh))
        p0 = Vector((bx, by, cz))
        B.tube(f"{name}_stem{k}", [p0, p0.lerp(tip, 0.55) + Vector((0.01, 0, 0)), tip], [0.009, 0.007, 0.004], 5, herb_green)
        for j in range(6):
            t = 0.3 + 0.68 * j / 5
            pp = p0.lerp(tip, t)
            side = 1 if j % 2 else -1
            B.sphere_uv(f"{name}_leaf{k}_{j}", (pp.x + side * 0.038, pp.y + r.uniform(-.018, .018), pp.z), (0.060, 0.022, 0.030), herb_green if j % 3 else herb_light, segments=6, rings=3)
        if flower_mat is not None:
            for j in range(3):
                B.sphere_uv(f"{name}_flower{k}_{j}", (tip.x + r.uniform(-.03, .03), tip.y + r.uniform(-.02, .03), tip.z + 0.015 * j), (0.035, 0.033, 0.028), flower_mat, segments=7, rings=3)


def terracotta_pot(name, x, y, z0, h, r, seed, kinds=("lavender", "bush")):
    rg = random.Random(seed)
    B.lathe(name + "_pot", [(r * 0.62, 0.0), (r * 0.72, 0.025), (r * 0.86, h * 0.68), (r * 0.94, h * 0.86), (r * 1.04, h * 0.90), (r * 1.04, h), (r * 0.92, h), (r * 0.88, h * 0.90), (r * 0.80, h * 0.88)], 20, terracotta, center=(x, y, z0), smooth=True)
    B.lathe(name + "_soil", [(0.0, h * 0.885), (r * 0.84, h * 0.885)], 18, dried, center=(x, y, z0), smooth=False)
    zt = z0 + h * 0.89
    if "lavender" in kinds:
        lavender_clump(name + "_lav", x + rg.uniform(-0.03, 0.03), y + 0.02, zt, 8, 0.50, rg)
    if "bush" in kinds:
        bushy_herb(name + "_bush", x - rg.uniform(0.02, 0.06), y - 0.04, zt, 7, 0.33, rg, flower_mat=bloom_white if seed % 2 else bloom_gold)


def herb_trough(name, x, y, z, width, seed, depth=0.28, kinds=("lavender", "bush", "lavender"), tall=0.0):
    rg = random.Random(seed)
    B.box(name + "_trough", (x, y + 0.18, z), (width, depth, 0.21), oak, bevel=0.03, segments=1)
    B.box(name + "_soil", (x, y + 0.19, z + 0.10), (width - 0.09, depth - 0.07, 0.03), dried, bevel=0.012)
    B.box(name + "_rimfront", (x, y + 0.18 + depth / 2 - 0.01, z + 0.075), (width + 0.04, 0.045, 0.085), oak, bevel=0.016)
    for sx in (-1, 1):
        B.beam(name + f"_bracket{sx}", (x + sx * width * 0.33, y + 0.02, z - 0.30), (x + sx * width * 0.33, y + 0.30, z - 0.08), 0.065, 0.065, oak, bevel=0.016)
    n = 4 if width > 1.2 else 3
    zt = z + 0.12
    for k in range(n):
        px = x + (k - (n - 1) / 2) * (width - 0.25) / max(1, n - 1)
        kind = kinds[k % len(kinds)]
        if kind == "lavender":
            lavender_clump(f"{name}_clump{k}", px, y + 0.18 + rg.uniform(-.03, .03), zt, 6, 0.40 + tall, rg)
        else:
            bushy_herb(f"{name}_clump{k}", px, y + 0.18 + rg.uniform(-.03, .03), zt, 5, 0.25 + tall, rg, flower_mat=bloom_gold if k % 2 else bloom_white)


# window herb troughs under upper windows
herb_trough("u1_box_l", -2.30, U1YF + 0.13, 3.68, 1.06, 701, kinds=("lavender", "bush"))
herb_trough("u1_box_r", -0.25, U1YF + 0.13, 3.68, 1.06, 702, kinds=("bush", "lavender"))
herb_trough("u2_box", -1.73, U2YF + 0.13, 5.63, 1.48, 703, kinds=("lavender", "bush", "lavender"), tall=0.02)
# ground pots by the bay and forge
terracotta_pot("pot_front_l", -3.06, 3.02, 0.02, 0.52, 0.28, 711, kinds=("lavender", "bush"))
terracotta_pot("pot_front_l2", -2.76, 3.45, 0.02, 0.38, 0.21, 712, kinds=("lavender", "bush"))
terracotta_pot("pot_front_r", 0.96, 3.05, 0.02, 0.48, 0.25, 713, kinds=("lavender", "bush"))
terracotta_pot("pot_forge", 3.55, 2.30, 0.02, 0.44, 0.23, 714, kinds=("bush", "lavender"))
# hanging dried herb bundles under the jetty overhang by the door
for bi, (hx, hy) in enumerate([(0.30, 3.16), (0.48, 3.16), (0.86, 3.10)]):
    B.tube(f"jetty_herb_string{bi}", [(hx, hy, 3.05), (hx, hy, 2.88)], 0.010, 6, cork)
    for j in range(6):
        a = j * math.tau / 6 + bi
        B.tube(f"jetty_herb_sprig{bi}_{j}", [(hx, hy, 2.88), (hx + math.cos(a) * 0.05, hy + math.sin(a) * 0.05, 2.78), (hx + math.cos(a) * 0.08, hy + math.sin(a) * 0.08, 2.61 + 0.03 * (j % 2))], [0.010, 0.019, 0.007], 5, dried if j % 2 else herb_green)
    B.ring_torus(f"jetty_herb_tie{bi}", (hx, hy, 2.88), 0.026, 0.013, door_teal, segments=10, sides=5)
# climbing vine along the left front corner up to the second jetty
vine = [(CX0 - 0.12, FY + 0.16, 0.45), (CX0 - 0.17, FY + 0.17, 1.15), (CX0 - 0.14, FY + 0.16, 1.85), (CX0 - 0.22, FY + 0.28, 2.55), (CX0 - 0.38, 3.12, 3.05), (CX0 - 0.48, 3.22, 3.55), (CX0 - 0.42, 3.17, 4.10), (CX0 - 0.50, 3.12, 4.62)]
B.tube("apoth_vine_stem", vine, [0.040, 0.036, 0.032, 0.029, 0.026, 0.023, 0.019, 0.013], 7, herb_green)
vbranches = [
    [(CX0 - 0.15, FY + 0.17, 1.30), (CX0 + 0.10, FY + 0.16, 1.52), (CX0 + 0.28, FY + 0.13, 1.84)],
    [(CX0 - 0.15, FY + 0.16, 2.05), (CX0 + 0.12, FY + 0.16, 2.22), (CX0 + 0.26, FY + 0.13, 2.50)],
    [(CX0 - 0.38, FY + 0.62, 3.02), (CX0 - 0.18, U1YF + 0.16, 3.22), (CX0 - 0.02, U1YF + 0.16, 3.50)],
    [(CX0 - 0.44, 3.20, 3.62), (CX0 - 0.60, 3.28, 3.86), (CX0 - 0.70, 3.36, 4.12)],
    [(CX0 - 0.44, 3.15, 4.25), (CX0 - 0.15, 3.10, 4.40), (CX0 + 0.02, 3.08, 4.62)],
]
leaf_pts = []
for bi, br in enumerate(vbranches):
    B.tube(f"apoth_vine_branch{bi}", br, [0.025, 0.020, 0.011], 6, herb_green)
    for j in range(6):
        t = (j + 0.5) / 6.0
        k = min(len(br) - 2, int(t * (len(br) - 1)))
        leaf_pts.append((Vector(br[k]).lerp(Vector(br[k + 1]), t * (len(br) - 1) - k), bi, j))
for j, p in enumerate(vine[1:]):
    for s in (-1, 1):
        leaf_pts.append((Vector(p) + Vector((s * 0.085, 0.02, 0.045)), 9, j))
lr = random.Random(791)
ivy_shape = [(-0.105, 0.0), (-0.05, 0.055), (0.0, 0.125), (0.055, 0.07), (0.11, 0.0), (0.04, -0.055), (0.0, -0.03), (-0.065, -0.06)]
for n, (p, bi, j) in enumerate(leaf_pts):
    sx, sz = lr.choice([-1, 1]), lr.choice([-1, 1])
    B.extrude_poly(f"apoth_vine_leaf{n}", ivy_shape, 0.017, herb_green if (n + bi) % 3 else herb_light, origin=(p.x, p.y + 0.045, p.z), U=(0.78 * sx, 0.25, -0.52 * sz), V=(-0.34 * sx, 0.1, 0.86 * sz), N=(0.15, 1.0, 0.1), bevel=0.005)
# small terracotta labels on stakes in the ground pots
for pi, (px, py, zz, lab) in enumerate([(-3.22, 2.72, 0.38, 0), (0.80, 2.86, 0.35, 1)]):
    B.tube(f"plant_label_stake{pi}", [(px, py, 0.02), (px - 0.02, py + 0.03, zz + 0.10)], 0.014, 6, cork)
    B.box(f"plant_label{pi}", (px - 0.02, py + 0.035, zz + 0.12), (0.13, 0.022, 0.085), ceramic, rot=(0.1, 0, 0.2), bevel=0.012)

# paving from the door out towards the lane and flagstone pad under the forge front
B.set_collection("09_Paving")
for i, (px, py, ww, dd, aa) in enumerate([(0.17, 3.55, 0.68, 0.46, 0.04), (-0.18, 3.90, 0.48, 0.36, -0.15), (0.50, 3.94, 0.54, 0.39, 0.11), (0.16, 4.31, 0.58, 0.38, 0.06), (-0.24, 4.58, 0.44, 0.34, -0.24), (0.55, 4.62, 0.49, 0.36, 0.19), (0.14, 4.95, 0.54, 0.34, -0.07)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"apoth_paving{i}", pts, 0.07, stone, origin=(px, py, 0.035), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.025)
for i, (px, py, ww, dd, aa) in enumerate([(1.95, 2.95, 1.05, 0.62, 0.02), (2.65, 3.28, 0.72, 0.48, -0.08), (1.60, 3.46, 0.55, 0.42, 0.14), (2.26, 3.66, 0.62, 0.40, 0.03), (1.20, 2.98, 0.50, 0.55, -0.05)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"forge_paving{i}", pts, 0.06, stone, origin=(px, py, 0.03), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.022)

# =========================================================================== SAVE / EXPORT / RENDER
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
export_stats["texture_sets"] = ["phase2_grass_build/plaster_apoth", "oak_sage", "slate_green", "slate_blue", "stone_cool"]
export_stats["build_seconds"] = round(time.time() - T0, 1)
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)

# preview-only interior lights (created after export; absent from GLB and source)
pl = bpy.data.collections.new("PREVIEW_INTERIOR_LIGHTS")
bpy.context.scene.collection.children.link(pl)
for lname, loc, energy, col, rad in [("shop_key", (-1.60, 2.10, 2.55), 42.0, (1.0, 0.70, 0.42), 0.14),
                                     ("shop_fill", (-0.85, 1.95, 2.05), 17.0, (1.0, 0.72, 0.46), 0.10),
                                     ("still_ember", (AX, AY - 0.05, CZ + 0.33), 5.0, (1.0, 0.38, 0.10), 0.06),
                                     ("forge_fire", (HXC, HYC + 0.20, 1.66), 38.0, (1.0, 0.42, 0.12), 0.12),
                                     ("forge_fill", (2.25, 1.72, 2.02), 105.0, (1.0, 0.80, 0.60), 0.34),
                                     ("forge_fill_l", (1.35, 1.10, 1.75), 34.0, (1.0, 0.82, 0.66), 0.22)]:
    ld = bpy.data.lights.new(lname, "POINT")
    ld.energy = energy
    ld.color = col
    ld.shadow_soft_size = rad
    lo = bpy.data.objects.new(lname, ld)
    lo.location = loc
    pl.objects.link(lo)

views = [
    {"name": "hero", "pos": (11.8, 17.0, 6.9), "target": (-0.15, 0.35, 4.40), "lens": 41, "samples": 38},
    {"name": "apothecary_bay", "pos": (2.9, 11.4, 3.15), "target": (-0.80, 2.0, 2.42), "lens": 47, "samples": 40},
    {"name": "stillroom_interior", "pos": (0.55, 8.8, 2.48), "target": (-1.55, 0.98, 2.04), "lens": 55, "samples": 40},
    {"name": "forge_detail", "pos": (4.6, 9.4, 2.55), "target": (2.05, 0.40, 1.95), "lens": 40, "samples": 40},
    {"name": "side_craft", "pos": (-13.4, 9.0, 6.3), "target": (-0.4, 0.15, 4.75), "lens": 42, "samples": 34},
]
if DRAFT:
    bpy.context.scene.render.resolution_percentage = 50
    for v in views:
        v["samples"] = 10
B.stage_and_render(NAME, views, ground_color=(0.16, 0.23, 0.11), sky=(0.36, 0.47, 0.66), exposure=0.28)
print("TOTAL SECONDS", round(time.time() - T0, 1), flush=True)
