"""Phase2_CandyTownhouseD - Gingerbread Workshop.

A wafer-and-timber bakehouse: heavy chocolate half-timbering over wafer walls,
a real open-front workshop bay with workbench, rolling pin, cookie tray, shaped
gingerbread cookies and stocked shelves, a red-and-white peppermint rose
window, arched side windows with gumdrop boxes, a red-striped scalloped
workshop awning, steep intersecting cross-gable roofs piped in icing, and a
gilded star finial.  +Y is the street front, Z=0 is the city floor.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy
from mathutils import Vector, Matrix
import atlas_bench as B
import candy_townhouse_variant_common as C
from candy_townhouse_variant_common import lerp, PI, TAU

NAME = "Phase2_CandyTownhouseD"
ROOT = B.reset(NAME, seed=7104)
B.set_collection("01_Platform")

# ---------------------------------------------------------------------------
# Materials: 4 derived candy PBR sets + flats (17 total)
# ---------------------------------------------------------------------------
wafer = C.pbr("ct_d_wafer_wall", "ct_wafer", rough=0.72, normal_strength=0.95, uv_tile=2.0)
timber = C.pbr("ct_d_chocolate_timber", "ct_choco", rough=0.64, normal_strength=0.85, uv_tile=1.15)
roof_cocoa = C.pbr("ct_d_gingerbread_roof", "ct_cocoa", rough=0.70, normal_strength=0.9, uv_tile=1.7)
rose = C.pbr("ct_d_rose_frosting", "ct_rose", rough=0.44, normal_strength=0.55, uv_tile=1.3)
cream = C.flat("ct_d_royal_icing", (0.97, 0.92, 0.82), rough=0.42)
red = C.flat("ct_d_peppermint_red", (0.82, 0.10, 0.14), rough=0.26)
mint = C.flat("ct_d_mint_icing", (0.52, 0.80, 0.64), rough=0.40)
pink = C.flat("ct_d_pink_icing", (0.94, 0.50, 0.62), rough=0.40)
dark = C.flat("ct_d_dark_chocolate", (0.13, 0.065, 0.045), rough=0.38)
ginger = C.flat("ct_d_gingerbread_cookie", (0.60, 0.33, 0.14), rough=0.74)
glass_shop = C.flat("ct_d_clear_glass", (0.78, 0.95, 0.95), rough=0.06, alpha=0.22, double_sided=True)
glass_honey = C.flat("ct_d_honey_window", (1.0, 0.72, 0.36), rough=0.18, emit_color=(1.0, 0.52, 0.20), emit_strength=0.55)
glass_berry = C.flat("ct_d_berry_window", (1.0, 0.52, 0.56), rough=0.18, emit_color=(1.0, 0.30, 0.34), emit_strength=0.40)
brass = C.flat("ct_d_brass", (0.78, 0.54, 0.20), rough=0.26, metal=0.85)
gold = C.flat("ct_d_gold_leaf", (0.93, 0.68, 0.25), rough=0.28, metal=0.80)
leaf = C.flat("ct_d_mint_leaf", (0.16, 0.46, 0.27), rough=0.62)
yellow = C.flat("ct_d_buttercream_yellow", (0.97, 0.80, 0.30), rough=0.42)
worklamp = C.flat("ct_d_oven_lamp", (1.0, 0.82, 0.50), rough=0.32, emit_color=(1.0, 0.62, 0.28), emit_strength=2.0)

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
PLZ = 0.30
RX, SX, FY, BY, TH = 3.55, 3.55, 2.85, -3.05, 0.30
GF0, GF1 = PLZ, 3.72
UZ0, UZ1 = 3.72, 6.98
BAY = (-1.62, 2.62, 1.06, 3.20)
DOOR = (-3.26, -2.18, 0.50, 3.04)
MAIN_YC, MAIN_HD, MAIN_EAVE, MAIN_RISE, MAIN_P = -0.10, 3.35, 6.96, 2.28, 1.35
GX, GHW, GY0, GY1, GEAVE, GRISE, GP = 0.54, 2.10, 1.45, 3.57, 6.96, 2.82, 1.42
PEP_X, PEP_Z, PEP_R = 0.54, 5.24, 0.80

def main_z(y):
    d = min(1.0, abs(y - MAIN_YC) / MAIN_HD)
    return MAIN_EAVE + MAIN_RISE * max(0.0, 1.0 - d ** MAIN_P)

def cross_z(x):
    d = min(1.0, abs(x - GX) / GHW)
    return GEAVE + GRISE * max(0.0, 1.0 - d ** GP)

# ===========================================================================
# 1. GINGERBREAD CAKE PLINTH
# ===========================================================================
B.set_collection("01_Platform")
B.box("plinth_burnt_biscuit_foot", (0, -0.06, -0.08), (7.92, 7.02, 0.38), dark, bevel=0.11, segments=2)
B.box("plinth_cream_filling", (0, -0.06, 0.14), (7.66, 6.76, 0.31), cream, bevel=0.11, segments=3)
B.box("plinth_ginger_layer", (0, -0.06, 0.325), (7.34, 6.44, 0.085), roof_cocoa, bevel=0.035, segments=2)
B.box("plinth_red_welt", (0, -0.06, 0.035), (7.76, 6.86, 0.105), red, bevel=0.05, segments=2)
for k, xx in enumerate([-3.58 + i * (7.16 / 12) for i in range(13)]):
    C.gumdrop(f"plinth_kiss_front_{k}", (xx, 3.34, 0.29), 0.10, cream if k % 2 == 0 else red, tall=0.92)
for s in (-1, 1):
    for k, yy in enumerate([-3.06 + i * 0.735 for i in range(9)]):
        C.gumdrop(f"plinth_kiss_side_{s}_{k}", (s * 3.71, yy, 0.29), 0.095, mint if k % 2 else cream, tall=0.92)
DX = -2.72
for k, (ww, dd, yy, zz, mat) in enumerate([(1.56, 0.50, 3.30, 0.27, roof_cocoa), (1.80, 0.42, 3.57, 0.185, cream), (2.02, 0.32, 3.81, 0.10, roof_cocoa)]):
    B.box(f"door_step_{k}", (DX, yy, zz), (ww, dd, 0.17), mat, bevel=0.055, segments=2)
# shop-front display ledge at the open bay sill
B.box("workshop_display_ledge", (0.50, 3.01, 1.05), (4.32, 0.44, 0.11), roof_cocoa, bevel=0.045, segments=2)
B.box("workshop_display_ledge_cream", (0.50, 3.01, 1.115), (4.16, 0.33, 0.035), cream, bevel=0.02)

# ===========================================================================
# 2. GROUND FLOOR WALLS, TIMBER FRAME, DOOR AND SIDE WINDOWS
# ===========================================================================
B.set_collection("02_Ground_Walls")
GF_SIDE_R = (-1.05, 0.11, 1.28, 2.92)
GF_SIDE_L = (-0.80, 0.36, 1.28, 2.92)
C.wall_x("gf_front_wall", -RX, RX, FY, TH, GF0, GF1, [BAY, DOOR], wafer)
C.wall_x("gf_back_wall", -RX, RX, BY, TH, GF0, GF1, [(-1.12, 1.12, 1.20, 2.86)], wafer)
C.wall_y("gf_right_wall", SX, TH, BY, FY, GF0, GF1, [GF_SIDE_R], wafer)
C.wall_y("gf_left_wall", -SX, TH, BY, FY, GF0, GF1, [GF_SIDE_L], wafer)
B.box("gf_floor_slab", (0, -0.08, GF0 + 0.03), (7.05, 6.0, 0.09), dark, bevel=0.02)
# heavy chocolate sill and top plates
B.box("gf_base_front", (0, FY + 0.17, 0.56), (7.15, 0.10, 0.38), timber, bevel=0.035)
for s in (-1, 1):
    B.box(f"gf_base_side_{s}", (s * (SX + 0.17), -0.08, 0.56), (0.10, 5.9, 0.38), timber, bevel=0.035)
B.box("gf_top_plate", (0, -0.08, 3.72), (7.44, 6.34, 0.24), timber, bevel=0.075, segments=2)
B.box("gf_top_plate_cream", (0, -0.08, 3.835), (7.30, 6.20, 0.055), cream, bevel=0.025)
for s in (-1, 1):
    for yy in (BY, FY):
        B.box(f"gf_corner_post_{s}_{yy}", (s * RX, yy, (GF0 + GF1) / 2), (0.34, 0.38, GF1 - GF0), timber, bevel=0.075, segments=2)
        C.rosette(f"gf_corner_rosette_{s}_{yy}", (s * RX, yy + (0.20 if yy > 0 else -0.20), 3.32), 0.11, cream, red, petals=6, normal=(0, 1 if yy > 0 else -1, 0))
# posts flanking the open workshop bay + lintel beam (real heavy timber frame)
for s, xx in enumerate((BAY[0] - 0.11, BAY[1] + 0.11)):
    B.box(f"bay_timber_post_{s}", (xx, FY + 0.04, (GF0 + BAY[3]) / 2), (0.30, 0.40, BAY[3] - GF0 + 0.08), timber, bevel=0.065, segments=2)
    B.box(f"bay_timber_corbel_{s}", (xx, FY + 0.24, BAY[3] - 0.22), (0.36, 0.12, 0.22), dark, bevel=0.045)
B.box("bay_lintel_beam", (0.50, FY + 0.04, BAY[3] + 0.105), (4.62, 0.42, 0.25), timber, bevel=0.065, segments=2)
# angled waist braces across the spandrels
for s, xx0, xx1 in ((-1, -3.20, -1.86), (1, 3.20, 2.86)):
    B.beam(f"bay_brace_{s}", (xx0, FY + 0.22, 3.44), (xx1, FY + 0.22, 2.58), 0.15, 0.12, timber, up=(0, 1, 0), bevel=0.03)
# brick-like wafer corbels under the bay sill
for k in range(9):
    xx = -1.36 + k * 0.46
    B.box(f"bay_sill_corbel_{k}", (xx, FY + 0.22, 0.955), (0.22, 0.26, 0.17), timber, bevel=0.04)

# --- panelled arched door ---------------------------------------------------
B.set_collection("03_Door")
dcx = (DOOR[0] + DOOR[1]) / 2
DW, DZ0, DH = 1.00, 0.56, 2.38
for s in (-1, 1):
    B.box(f"door_reveal_side_{s}", (dcx + s * (DW / 2 + 0.06), FY, 1.79), (0.12, 0.42, 2.56), timber, bevel=0.03)
B.box("door_reveal_head", (dcx, FY, DOOR[3] - 0.06), (DW + 0.24, 0.42, 0.12), timber, bevel=0.03)
B.box("door_leaf", (dcx, FY + 0.005, DZ0 + DH / 2), (DW, 0.15, DH), roof_cocoa, bevel=0.045, segments=2)
B.box("door_leaf_cap", (dcx, FY + 0.035, DZ0 + DH + 0.005), (DW + 0.03, 0.18, 0.11), timber, bevel=0.045, segments=2)
for row, (pz, ph) in enumerate(((DZ0 + 0.38, 0.52), (DZ0 + 1.04, 0.55))):
    for col, px in enumerate((dcx - 0.235, dcx + 0.235)):
        B.box(f"door_panel_{row}_{col}", (px, FY + 0.092, pz), (0.355, 0.055, ph), cream if (row + col) % 2 == 0 else mint, bevel=0.075, segments=2)
        B.box(f"door_panel_inset_{row}_{col}", (px, FY + 0.126, pz), (0.23, 0.035, ph - 0.15), pink if (row + col) % 2 == 0 else cream, bevel=0.06, segments=2)
        if row == 1:
            C.gumdrop(f"door_panel_bud_{col}", (px, FY + 0.155, pz - 0.05), 0.072, red if col == 0 else mint, tall=0.95)
# little arched rose-glazed doorlight
dl = [(-0.22, 0.0), (0.22, 0.0), (0.22, 0.16)] + [(math.cos(a) * 0.22, 0.16 + math.sin(a) * 0.22) for a in [PI * k / 12 for k in range(1, 12)]] + [(-0.22, 0.16)]
B.extrude_poly("door_rose_light", dl, 0.04, glass_berry, origin=(dcx, FY + 0.088, DZ0 + 1.98), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.015)
dlring = [(dcx + math.cos(TAU * k / 20) * 0.26, FY + 0.11, DZ0 + 2.0 + math.sin(TAU * k / 20) * 0.26) for k in range(20)]
B.tube("door_rose_light_frame", dlring, 0.040, 7, red, smooth=True, closed=True)
# brass kick plate, knob, hinges
B.box("door_kickplate", (dcx, FY + 0.092, DZ0 + 0.105), (DW - 0.10, 0.06, 0.14), brass, bevel=0.025, segments=2)
B.sphere_uv("door_knob_boss", (dcx + 0.34, FY + 0.092, DZ0 + 1.02), (0.08, 0.042, 0.08), brass, segments=12, rings=7)
B.sphere_uv("door_knob_rose", (dcx + 0.34, FY + 0.132, DZ0 + 1.02), (0.038, 0.025, 0.038), red, segments=8, rings=5)
for s in (-1, 1):
    for k, zz in enumerate((DZ0 + 0.30, DZ0 + 1.02, DZ0 + 1.80)):
        B.box(f"door_hinge_{s}_{k}", (dcx + s * (DW / 2 - 0.028), FY + 0.09, zz), (0.09, 0.045, 0.19), brass, bevel=0.02)
# piped candy-cane arches (cream outer, red inner) and rosette
arc_outer = [(dcx - 0.64, FY + 0.20, 0.52), (dcx - 0.64, FY + 0.20, 2.96)] + [(dcx - 0.64 * math.cos(PI * k / 12), FY + 0.20, 2.96 + 0.64 * math.sin(PI * k / 12)) for k in range(1, 12)] + [(dcx + 0.64, FY + 0.20, 2.96), (dcx + 0.64, FY + 0.20, 0.52)]
B.tube("door_piped_arch_cream", arc_outer, 0.072, 8, cream, smooth=True)
arc_inner = [(dcx - 0.50, FY + 0.235, 0.60), (dcx - 0.50, FY + 0.235, 2.94)] + [(dcx - 0.50 * math.cos(PI * k / 12), FY + 0.235, 2.94 + 0.50 * math.sin(PI * k / 12)) for k in range(1, 12)] + [(dcx + 0.50, FY + 0.235, 2.94), (dcx + 0.50, FY + 0.235, 0.60)]
B.tube("door_piped_arch_red", arc_inner, 0.042, 7, red, smooth=True)
C.rosette("door_rosette", (dcx, FY + 0.26, 3.68), 0.155, cream, red, petals=6, normal=(0, 1, 0))
# striped peppermint columns at door jambs
for ci, xx in enumerate((DOOR[0] - 0.12, DOOR[1] + 0.12)):
    B.box(f"door_jamb_col_{ci}", (xx, FY + 0.22, 1.84), (0.155, 0.155, 2.70), cream, bevel=0.06, segments=2)
    B.lathe(f"door_jamb_col_base_{ci}", [(0.0, 0.0), (0.18, 0.0), (0.21, 0.07), (0.17, 0.15), (0.12, 0.21), (0.0, 0.21)], 12, red, center=(xx, FY + 0.22, PLZ - 0.06), smooth=True)
    B.lathe(f"door_jamb_col_cap_{ci}", [(0.0, 0.0), (0.16, 0.0), (0.20, 0.06), (0.22, 0.13), (0.15, 0.20), (0.0, 0.20)], 12, red, center=(xx, FY + 0.22, 3.17), smooth=True)
    for ri in range(2):
        pts = [(xx + math.cos(t * TAU * 2.0 + ri * PI) * 0.095, FY + 0.22 + math.sin(t * TAU * 2.0 + ri * PI) * 0.095, 0.72 + t * 2.42) for t in [k / 22 for k in range(23)]]
        B.tube(f"door_jamb_cane_{ci}_{ri}", pts, 0.037, 6, red, smooth=True)
    C.gumdrop(f"door_jamb_bud_{ci}", (xx, FY + 0.22, 3.37), 0.105, mint if ci == 0 else cream, tall=0.92)

# --- ground-floor side and back windows ------------------------------------
B.set_collection("04_Windows")
def wall_window(name, origin, U, N, w, h, gm, tm, mull=None, wall_mat=wafer, arch="round", n_v=1, n_h=1, trim_r=0.046, frame_r=0.052, sill_mat=cream):
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=gm, mull_mat=mull or timber, wall_mat=wall_mat,
                     arch=arch, n_v=n_v, n_h=n_h, frame_r=frame_r, trim_mat=tm, trim_r=trim_r, sill_mat=sill_mat, sill_w=w + 0.38)

wall_window("gf_right_window", (SX, -0.47, 1.28), (0, 1, 0), (1, 0, 0), 1.16, 1.64, glass_honey, mint)
wall_window("gf_left_window", (-SX, -0.22, 1.28), (0, -1, 0), (-1, 0, 0), 1.16, 1.64, glass_berry, mint)
wall_window("gf_back_window", (0.0, BY, 1.20), (1, 0, 0), (0, -1, 0), 2.14, 1.66, glass_honey, None, mull=timber, arch=None, n_v=2, n_h=1, frame_r=0.06, trim_r=0.052)

# ===========================================================================
# 3. OPEN-FRONT WORKSHOP BAY AND BAKING PROPS
# ===========================================================================
B.set_collection("05_Workshop_Bay")
X0, X1, Z0, Z1 = BAY
IN_BACK = 0.68
# linings around the punched opening + inside room shell
B.box("bay_sill_liner", (0.50, FY - 0.02, Z0 - 0.025), (4.24, 0.52, 0.085), timber, bevel=0.035, segments=2)
B.box("bay_head_liner", (0.50, FY - 0.02, Z1 + 0.035), (4.24, 0.52, 0.09), timber, bevel=0.035, segments=2)
for s, xx in enumerate((X0 - 0.025, X1 + 0.025)):
    B.box(f"bay_jamb_liner_{s}", (xx, FY - 0.02, (Z0 + Z1) / 2), (0.09, 0.52, Z1 - Z0), timber, bevel=0.035, segments=2)
B.box("workshop_room_floor", (0.50, 1.78, Z0 - 0.025), (4.18, 2.26, 0.085), roof_cocoa, bevel=0.025)
for k in range(8):
    B.box(f"workshop_floor_plank_{k}", (-1.28 + k * 0.50, 2.25, Z0 + 0.027), (0.035, 1.24, 0.025), dark, bevel=0.0)
B.box("workshop_back_wall", (0.50, IN_BACK - 0.03, (Z0 + Z1) / 2), (4.22, 0.09, Z1 - Z0 + 0.10), cream, bevel=0.02)
B.box("workshop_back_waist", (0.50, IN_BACK + 0.03, Z0 + 0.70), (4.22, 0.06, 1.28), roof_cocoa, bevel=0.03)
for s, xx in enumerate((X0 + 0.01, X1 - 0.01)):
    B.box(f"workshop_side_wall_{s}", (xx, (IN_BACK + 2.70) / 2, (Z0 + Z1) / 2), (0.10, 2.04, Z1 - Z0 + 0.10), roof_cocoa, bevel=0.025)
B.box("workshop_ceiling", (0.50, 1.78, Z1 + 0.075), (4.26, 2.30, 0.09), dark, bevel=0.02)
for k in range(4):
    B.box(f"workshop_ceiling_beam_{k}", (-1.20 + k * 1.15, 1.80, Z1 + 0.015), (0.16, 2.20, 0.15), timber, bevel=0.04)
# interior warm strip lights tucked behind the lintel
for s, xx in enumerate((-0.65, 1.65)):
    B.box(f"workshop_lamp_{s}", (xx, 2.42, Z1 - 0.06), (1.35, 0.10, 0.045), worklamp, bevel=0.02)
B.box("workshop_back_cove_lamp", (0.50, IN_BACK + 0.125, 3.085), (3.35, 0.07, 0.06), worklamp, bevel=0.02)
B.box("workshop_floor_lamp_glow", (0.50, 2.58, Z1 - 0.035), (1.30, 0.07, 0.04), worklamp, bevel=0.015)

# ---- shaped cookie cutter --------------------------------------------------
def shape_points(kind, s):
    if kind == "star":
        pts = []
        for k in range(10):
            a = PI / 2 + TAU * k / 10
            r = (0.50 if k % 2 == 0 else 0.215) * s
            pts.append((math.cos(a) * r, math.sin(a) * r))
        return pts
    if kind == "tree":
        half = [(0.0, 0.50), (0.15, 0.33), (0.075, 0.33), (0.24, 0.16), (0.12, 0.16), (0.31, -0.05), (0.34, -0.16), (0.34, -0.34), (0.10, -0.34), (0.10, -0.50)]
        left = [(-x, y) for x, y in half[:-1]][::-1]
        right = half
        return [(x * s / 0.72, y * s / 0.72) for x, y in left + [(x, y) for x, y in right]]
    if kind == "heart":
        pts = []
        for k in range(26):
            t = TAU * k / 26
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((x / 34.0 * s, y / 34.0 * s + 0.02 * s))
        return pts
    if kind == "man":
        h = [(0.10, 1.02), (0.19, 0.98), (0.24, 0.88), (0.23, 0.78), (0.19, 0.70), (0.34, 0.68), (0.62, 0.62), (0.64, 0.50), (0.38, 0.52), (0.27, 0.44), (0.27, 0.10), (0.44, -0.10), (0.47, -0.42), (0.30, -0.52), (0.06, -0.46), (0.04, -0.12)]
        right = h + [(-x, y) for x, y in h[:-1]][::-1]
        # trace clockwise: start top centre, down right side, crotch, up left side
        pts = [(x * s * 0.5, y * s * 0.5) for x, y in right]
        return pts
    return [(-0.5 * s, -0.5 * s), (0.5 * s, -0.5 * s), (0.5 * s, 0.5 * s), (-0.5 * s, 0.5 * s)]

def cookie(name, kind, center, s, mat=ginger, plane="top", depth=0.062, bevel=0.014, buttons=False, rot=0.0, icing=cream):
    if plane == "top":
        U, V, N = (math.cos(rot), math.sin(rot), 0), (-math.sin(rot), math.cos(rot), 0), (0, 0, 1)
    else:
        U, V, N = (math.cos(rot), 0, math.sin(rot)), (-math.sin(rot), 0, math.cos(rot)), (0, 1, 0)
    pts = shape_points(kind, s)
    o = B.extrude_poly(name, pts, depth, mat, origin=center, U=U, V=V, N=N, bevel=bevel, segments=1)
    if buttons:
        for vi, (du, dv, rr0) in enumerate(((0.0, 0.12, 0.036), (0.0, 0.24, 0.032), (0.0, 0.35, 0.027))):
            p = Vector(center) + Vector(U) * (du * s) + Vector(V) * (dv * s) + Vector(N) * (depth * 0.5 + 0.004)
            B.sphere_uv(name + f"_button{vi}", tuple(p), (rr0 * s, rr0 * s, rr0 * s), icing, segments=8, rings=5)
        for sgn in (-1, 1):
            p = Vector(center) + Vector(U) * (sgn * 0.075 * s) + Vector(V) * (0.77 * s) + Vector(N) * (depth * 0.5 + 0.004)
            B.sphere_uv(name + f"_eye{sgn}", tuple(p), (0.024 * s, 0.024 * s, 0.018 * s), dark, segments=6, rings=4)
    return o

# ---- workbench -------------------------------------------------------------
B.set_collection("06_Workbench")
BT = Z0 + 0.92   # bench top surface around z=1.98
B.box("workbench_top", (0.45, 1.55, BT - 0.055), (2.42, 0.86, 0.11), timber, bevel=0.04, segments=2)
B.box("workbench_apron_front", (0.45, 1.94, BT - 0.17), (2.18, 0.08, 0.16), dark, bevel=0.025)
for li, (lx, ly) in enumerate(((-0.63, 1.20), (1.53, 1.20), (-0.63, 1.90), (1.53, 1.90))):
    B.box(f"workbench_leg_{li}", (lx, ly, (Z0 + BT - 0.11) / 2 + 0.02), (0.125, 0.125, BT - 0.11 - Z0 - 0.04), timber, bevel=0.03, segments=1)
B.box("workbench_lower_shelf", (0.45, 1.55, Z0 + 0.36), (2.26, 0.72, 0.07), roof_cocoa, bevel=0.03, segments=1)
B.box("workbench_drawer", (0.92, 1.985, BT - 0.16), (0.56, 0.045, 0.15), roof_cocoa, bevel=0.025)
B.sphere_uv("workbench_drawer_knob", (0.92, 2.025, BT - 0.16), (0.045, 0.03, 0.045), brass, segments=8, rings=5)
for k, (bx, by, mat) in enumerate(((0.05, 1.32, mint), (0.30, 1.28, rose), (1.22, 1.30, cream), (1.35, 1.26, red))):
    # cloth/boxes on lower shelf
    B.box(f"workbench_lower_tin_{k}", (bx + 0.45, by, Z0 + 0.505), (0.28, 0.26, 0.20), mat, bevel=0.04, segments=2)
    B.lathe(f"workbench_lower_tin_lid_{k}", [(0.0, 0.0), (0.135, 0.0), (0.14, 0.025), (0.11, 0.045), (0.0, 0.05)], 12, cream if k % 2 else gold, center=(bx + 0.45, by, Z0 + 0.605), smooth=True)

# rolling board, dough, rolling pin, bowl, cookie tray
B.box("bench_cutting_board", (-0.16, 1.50, BT + 0.023), (1.08, 0.56, 0.046), wafer, bevel=0.025, segments=2)
B.lathe("bench_dough_disc", [(0.0, 0.0), (0.17, 0.0), (0.185, 0.018), (0.175, 0.038), (0.10, 0.046), (0.0, 0.047)], 16, ginger, center=(-0.36, 1.50, BT + 0.056), smooth=True)
# little star cut-outs still sitting in the dough
cookie("bench_dough_star_a", "star", (-0.36, 1.50, BT + 0.103), 0.17, mat=yellow, plane="top", depth=0.018, bevel=0.0, rot=0.2)
cookie("bench_dough_heart", "heart", (-0.10, 1.60, BT + 0.103), 0.19, mat=pink, plane="top", depth=0.018, bevel=0.0, rot=-0.2)
# rolling pin
B.tube("bench_rolling_pin_barrel", [(-0.20, 1.86, BT + 0.125), (0.46, 1.86, BT + 0.125)], 0.060, 12, cream, smooth=True)
for s, xx in enumerate((-0.30, 0.56)):
    B.tube(f"bench_rolling_pin_handle_{s}", [(xx - 0.08, 1.86, BT + 0.125), (xx + 0.08, 1.86, BT + 0.125)], 0.033, 8, red if s == 0 else timber, smooth=True)
    B.sphere_uv(f"bench_rolling_pin_knob_{s}", (xx + (-0.09 if s == 0 else 0.09), 1.86, BT + 0.125), (0.042, 0.042, 0.042), gold, segments=8, rings=5)
# mixing bowl with rose icing and spoon
B.lathe("bench_mixing_bowl", [(0.0, 0.0), (0.13, 0.0), (0.19, 0.045), (0.245, 0.15), (0.25, 0.19), (0.225, 0.195), (0.20, 0.13), (0.13, 0.055), (0.0, 0.045)], 18, mint, center=(-0.56, 1.84, BT), smooth=True)
B.lathe("bench_icing_swirl", [(0.0, 0.0), (0.185, 0.0), (0.175, 0.055), (0.105, 0.095), (0.035, 0.15), (0.0, 0.165)], 14, pink, center=(-0.56, 1.84, BT + 0.10), smooth=True)
B.tube("bench_spoon_handle", [(-0.46, 1.92, BT + 0.19), (-0.36, 2.00, BT + 0.28), (-0.27, 2.05, BT + 0.32)], [0.024, 0.022, 0.030], 7, cream, smooth=True)
# tray of shaped cookies
B.box("bench_cookie_tray", (1.36, 1.53, BT + 0.027), (0.98, 0.62, 0.050), dark, bevel=0.028, segments=2)
B.box("bench_cookie_tray_lip_f", (1.36, 1.84, BT + 0.055), (0.98, 0.035, 0.045), brass, bevel=0.015)
B.box("bench_cookie_tray_lip_b", (1.36, 1.22, BT + 0.055), (0.98, 0.035, 0.045), brass, bevel=0.015)
for k, (cx, cy, kind, sz, mt, rt, btn) in enumerate([
        (0.98, 1.68, "man", 0.34, ginger, 0.08, True), (1.32, 1.70, "star", 0.27, ginger, 0.15, False),
        (1.63, 1.68, "heart", 0.27, ginger, -0.12, False), (1.01, 1.38, "tree", 0.33, ginger, 0.05, False),
        (1.36, 1.40, "man", 0.31, ginger, -0.10, True), (1.67, 1.38, "star", 0.26, ginger, 0.30, False),
        (1.30, 1.55, "heart", 0.25, ginger, 0.2, False), (1.57, 1.53, "tree", 0.28, ginger, -0.20, False)]):
    cookie(f"tray_cookie_{k}", kind, (cx, cy, BT + 0.072), sz, mat=mt, plane="top", depth=0.060, bevel=0.014, buttons=btn, rot=rt)
# tray at the far left of the bench with iced heart cookies
B.box("bench_cooling_rack", (-0.56, 1.34, BT + 0.027), (0.44, 0.32, 0.04), brass, bevel=0.02)
for k, (cx, cy, km, mt) in enumerate(((-0.67, 1.40, "star", pink), (-0.46, 1.39, "heart", mint), (-0.56, 1.28, "man", yellow))):
    cookie(f"cooling_cookie_{k}", km, (cx, cy, BT + 0.055), 0.17, mat=ginger, plane="top", depth=0.04, bevel=0.012, buttons=(km == "man"), rot=0.3 * k)

# ---- back shelves with jars, tins, bowls and standing cookies --------------
B.set_collection("07_Workshop_Shelves")
SH_Y = IN_BACK + 0.20
for k, zz in enumerate((2.18, 2.60, 3.00)):
    B.box(f"workshop_shelf_{k}", (0.50, SH_Y, zz), (3.72, 0.32, 0.060), timber, bevel=0.022)
    for s, xx in enumerate((-1.22, 2.22)):
        B.box(f"workshop_shelf_bracket_{k}_{s}", (xx, SH_Y - 0.10, zz - 0.11), (0.085, 0.26, 0.19), dark, bevel=0.025)

def jar(name, pos, r=.09, h=.28, fill=pink, lid=brass):
    x, y, z = pos
    B.lathe(name + "_glass", [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.035), (r, h * 0.76), (r * 1.04, h * 0.83), (r * 1.04, h * 0.95), (r * 0.8, h), (0.0, h)], 9, glass_shop, center=(x, y, z), smooth=True)
    B.lathe(name + "_sweets", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, h * 0.68), (r * 0.72, h * 0.70), (0.0, h * 0.70)], 9, fill, center=(x, y, z + 0.012), smooth=True)
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.08, 0.0), (r * 1.08, 0.055), (r * 0.82, 0.075), (r * 0.30, 0.095), (0.0, 0.12)], 9, lid, center=(x, y, z + h * 0.955), smooth=True)

def tin(name, pos, r=.12, h=.24, mat=red, lidmat=None):
    x, y, z = pos
    B.lathe(name + "_body", [(0.0, 0.0), (r, 0.0), (r, h), (0.0, h)], 11, mat, center=(x, y, z), smooth=True)
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.05, 0.0), (r * 1.05, 0.045), (r * 0.80, 0.065), (r * 0.20, 0.08), (0.0, 0.09)], 11, lidmat or cream, center=(x, y, z + h), smooth=True)
    B.ring_torus(name + "_band", (x, y, z + h * 0.45), r * 1.01, 0.017, gold, segments=9, sides=5)

# top shelf: tins and jars
FILLS = [pink, yellow, mint, red, cream, rose]
for i, xx in enumerate((-1.05, -0.68, -0.30, 0.10, 0.52, 0.96, 1.50)):
    if i in (1, 4):
        tin(f"shelf3_tin_{i}", (xx, SH_Y + 0.015, 3.035), r=0.115, h=0.20 + 0.02 * (i % 3), mat=red if i % 2 else mint)
    else:
        jar(f"shelf3_jar_{i}", (xx, SH_Y + 0.015, 3.035), r=0.075 + 0.012 * (i % 3), h=0.20 + 0.035 * (i % 4), fill=FILLS[i % len(FILLS)], lid=brass if i % 2 else timber)
# middle shelf: tins + standing shaped cookies leaning on the wall
for i, xx in enumerate((-1.04, -0.70, 1.66, 2.02)):
    tin(f"shelf2_tin_{i}", (xx, SH_Y + 0.02, 2.635), r=0.12, h=0.22 + 0.02 * (i % 2), mat=mint if i % 2 == 0 else red)
for i, (xx, kind, sz, mt, rot) in enumerate(((-0.26, "man", 0.36, ginger, 0.0), (0.16, "star", 0.30, ginger, 0.1), (0.55, "heart", 0.29, ginger, -0.1), (0.93, "tree", 0.35, ginger, 0.03), (1.30, "man", 0.33, yellow, -0.06))):
    cookie(f"shelf2_cookie_{i}", kind, (xx, SH_Y + 0.06, 2.63 + sz * 0.5 + 0.03), sz, mat=mt, plane="front", depth=0.060, bevel=0.016, buttons=(kind == "man"))
# lower shelf: large jars of sweets + stacked cookie boxes
for i, xx in enumerate((-1.00, -0.64, 1.92)):
    jar(f"shelf1_bigjar_{i}", (xx, SH_Y + 0.015, 2.215), r=0.105, h=0.31, fill=[pink, yellow, mint][i], lid=brass if i != 1 else red)
for i, (xx, zz, w, mat) in enumerate(((-0.22, 2.26, 0.40, rose), (-0.22, 2.36, 0.34, mint), (0.28, 2.26, 0.36, yellow), (0.72, 2.26, 0.42, pink))):
    B.box(f"shelf1_box_{i}", (xx, SH_Y + 0.03, zz), (w, 0.24, 0.08), mat, bevel=0.025, segments=2)
    B.box(f"shelf1_box_ribbon_{i}", (xx, SH_Y + 0.155, zz), (0.055, 0.015, 0.085), red if i % 2 else cream, bevel=0.0)
# hanging cookie rack inside the bay head
B.box("hanging_rack_bar", (0.50, 2.44, Z1 - 0.12), (2.65, 0.065, 0.075), dark, bevel=0.025)
for k in range(7):
    xx = -0.65 + k * 0.385
    kind, sz, mt = [("man", 0.30, ginger), ("star", 0.25, ginger), ("heart", 0.25, yellow), ("man", 0.28, ginger), ("tree", 0.29, ginger), ("heart", 0.24, ginger), ("star", 0.26, yellow)][k]
    zc = Z1 - 0.48 - (0.06 if k % 2 else 0.0)
    B.tube(f"hanging_string_{k}", [(xx, 2.44, Z1 - 0.16), (xx, 2.44, zc + sz * 0.52)], 0.012, 5, cream, smooth=True)
    cookie(f"hanging_cookie_{k}", kind, (xx, 2.44, zc), sz, mat=mt, plane="front", depth=0.06, bevel=0.014, buttons=(kind == "man"))
# a few shaped cookies displayed on the outer sill ledge
cookie("ledge_cookie_star", "star", (-0.55, 3.03, 1.17), 0.24, mat=ginger, plane="top", depth=0.06, bevel=0.015, rot=0.2)
cookie("ledge_cookie_man", "man", (0.10, 3.03, 1.17), 0.27, mat=ginger, plane="top", depth=0.06, bevel=0.015, buttons=True, rot=-0.45)
cookie("ledge_cookie_heart", "heart", (0.82, 3.03, 1.17), 0.22, mat=ginger, plane="top", depth=0.06, bevel=0.015, rot=0.1)
cookie("ledge_cookie_tree", "tree", (1.48, 3.03, 1.17), 0.25, mat=ginger, plane="top", depth=0.06, bevel=0.015, rot=0.4)
# miniature standing "OPEN" gingerbread chalkboard on the ledge
B.box("ledge_blackboard_frame", (2.12, 3.04, 1.33), (0.36, 0.06, 0.36), timber, bevel=0.04, segments=2, rot=(-0.15, 0, 0))
B.box("ledge_blackboard_slate", (2.12, 3.075, 1.33), (0.27, 0.025, 0.27), dark, bevel=0.02, rot=(-0.15, 0, 0))

# ===========================================================================
# 4. RED-STRIPED SCALLOPED WORKSHOP AWNING
# ===========================================================================
B.set_collection("08_Awning")
C.awning("workshop_awning", -1.78, 2.78, FY + 0.19, FY + 1.04, 3.44, 3.10, 8, red, cream, mint, timber,
         sag=0.075, valance_drop=0.23, ribs=True, scroll_xs=[-1.76, 0.50, 2.76], scroll_mat=timber, wall_y=FY + 0.25, valance_depth=0.055)
for k in range(9):
    xx = -1.78 + 4.56 * k / 8
    C.gumdrop(f"awning_fringe_bud_{k}", (xx, FY + 1.10, 3.045), 0.058, mint if k % 2 else cream, tall=0.92)

# ===========================================================================
# 5. UPPER STOREY, HALF-TIMBERING, ARCHED WINDOWS AND PEPPERMINT ROSE WINDOW
# ===========================================================================
B.set_collection("09_Upper_Walls")
UF_L = (-2.90, -1.84, 4.44, 6.12)
UF_R = (1.92, 2.94, 4.44, 6.08)
PEP_OPEN = (PEP_X - PEP_R, PEP_X + PEP_R, PEP_Z - PEP_R, PEP_Z + PEP_R)
C.wall_x("uf_front_wall", -RX, RX, FY, TH, UZ0, UZ1, [UF_L, PEP_OPEN, UF_R], wafer)
C.wall_x("uf_back_wall", -RX, RX, BY, TH, UZ0, UZ1, [(-2.20, -1.14, 4.52, 6.02), (1.14, 2.20, 4.52, 6.02)], wafer)
C.wall_y("uf_right_wall", SX, TH, BY, FY, UZ0, UZ1, [(-0.95, 0.25, 4.46, 6.02)], wafer)
C.wall_y("uf_left_wall", -SX, TH, BY, FY, UZ0, UZ1, [(-0.85, 0.35, 4.46, 6.02)], wafer)
for wi, ((lo, hi, zlo, zhi), gm, tm, nm) in enumerate(((UF_L, glass_honey, mint, "uf_front_left"), (UF_R, glass_berry, pink, "uf_front_right"))):
    xc = (lo + hi) / 2
    C.opening_window(nm, (xc, FY, zlo), (1, 0, 0), (0, 0, 1), (0, 1, 0), hi - lo, zhi - zlo, TH, frame_mat=cream, glass_mat=gm,
                     mull_mat=timber, wall_mat=wafer, arch="round", n_v=1, n_h=1, frame_r=0.050, trim_mat=tm, trim_r=0.046,
                     sill_mat=cream, sill_w=hi - lo + 0.36)
    C.flower_box(f"uf_windowbox_{wi}", xc, FY + 0.31, zlo - 0.15, hi - lo + 0.16, 0.31, roof_cocoa, [red, mint, cream, yellow, pink], leaf, n=5, bracket_mat=timber)
for nm, origin, U, N, w, h, gm, tm in (
        ("uf_right_window", (SX, -0.35, 4.46), (0, 1, 0), (1, 0, 0), 1.20, 1.56, glass_berry, pink),
        ("uf_left_window", (-SX, -0.25, 4.46), (0, -1, 0), (-1, 0, 0), 1.20, 1.56, glass_honey, mint)):
    wall_window(nm, origin, U, N, w, h, gm, tm, wall_mat=wafer, frame_r=0.050)
for i, xc in enumerate((-1.67, 1.67)):
    wall_window(f"uf_back_window_{i}", (xc, BY, 4.52), (1, 0, 0), (0, -1, 0), 1.06, 1.50, glass_honey if i == 0 else glass_berry, None, wall_mat=wafer, frame_r=0.050)

# --- half-timbering on the upper front -------------------------------------
B.set_collection("10_Timber_Framing")
for s, xx in enumerate((-1.55, 1.62)):
    B.box(f"uf_front_timber_{s}", (xx, FY + 0.17, (UZ0 + UZ1) / 2), (0.20, 0.075, UZ1 - UZ0), timber, bevel=0.035)
for k, xx in enumerate((-3.28, 3.28)):
    B.box(f"uf_front_corner_timber_{k}", (xx, FY + 0.165, (UZ0 + UZ1) / 2), (0.30, 0.085, UZ1 - UZ0), timber, bevel=0.05, segments=2)
B.box("uf_front_rail_top", (0, FY + 0.17, 6.80), (7.02, 0.08, 0.17), timber, bevel=0.035)
B.box("uf_front_rail_mid", (0, FY + 0.17, 4.04), (7.02, 0.08, 0.16), timber, bevel=0.035)
B.box("uf_eave_plate_front", (0, FY + 0.16, 6.96), (7.30, 0.20, 0.20), timber, bevel=0.055, segments=2)
B.box("uf_eave_plate_cream", (0, FY + 0.17, 6.86), (7.20, 0.065, 0.070), cream, bevel=0.025)
# diagonal braces in the gable bays
for s, x0, x1 in ((-1, -3.14, -1.66), (1, 1.73, 3.14)):
    B.beam(f"uf_brace_low_{s}", (x0, FY + 0.185, 4.10), (x1, FY + 0.185, 4.36), 0.105, 0.075, timber, up=(0, 1, 0), bevel=0.022)
    B.beam(f"uf_brace_high_{s}", (x0, FY + 0.185, 6.77), (x1, FY + 0.185, 6.38), 0.105, 0.075, timber, up=(0, 1, 0), bevel=0.022)
# side and back corner timbers + rails
for s in (-1, 1):
    for yy in (BY, FY):
        B.box(f"uf_corner_timber_{s}_{yy}", (s * (RX - 0.015), yy, (UZ0 + UZ1) / 2), (0.28, 0.31, UZ1 - UZ0), timber, bevel=0.065, segments=2)
    for zz in (4.04, 6.80):
        B.box(f"uf_side_rail_{s}_{zz}", (s * (SX + 0.155), -0.08, zz), (0.07, 5.55, 0.15), timber, bevel=0.03)
    B.box(f"uf_side_mid_post_{s}", (s * (SX + 0.155), 1.25, (UZ0 + UZ1) / 2), (0.085, 0.20, UZ1 - UZ0), timber, bevel=0.035)
# window box supports and leafy window boxes already added; add small rosettes under each front arch

# --- peppermint rose window in a real square opening ------------------------
B.set_collection("11_Peppermint_Window")
px, pz, pr = PEP_X, PEP_Z, PEP_R
for sx in (-1, 1):
    for sz in (-1, 1):
        pts = [(sx * pr, sz * pr), (sx * pr, 0.0)] + [(sx * math.cos(a) * pr, sz * math.sin(a) * pr) for a in [PI / 2 * k / 8 for k in range(9)]]
        B.extrude_poly(f"peppermint_spandrel_{sx}_{sz}", pts, TH, wafer, origin=(px, FY, pz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
# circular reveal liner ring and backing glass
ring_in = [(px + math.cos(TAU * k / 20) * pr, FY - 0.05, pz + math.sin(TAU * k / 20) * pr) for k in range(20)]
B.tube("peppermint_inner_liner", ring_in, 0.055, 8, timber, smooth=True, closed=True)
disc = [(math.cos(TAU * k / 28) * (pr - 0.03), math.sin(TAU * k / 28) * (pr - 0.03)) for k in range(28)]
B.extrude_poly("peppermint_backglass", disc, 0.04, glass_honey, origin=(px, FY + 0.055, pz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
# pinwheel of alternating red and royal-icing blades
RAD = pr - 0.07
for k in range(12):
    a = k * TAU / 12 + 0.10
    U2 = (math.cos(a), 0, math.sin(a))
    V2 = (-math.sin(a), 0, math.cos(a))
    O2 = (px + math.cos(a) * RAD * 0.52, FY + 0.075, pz + math.sin(a) * RAD * 0.52)
    C.lbox(f"peppermint_blade_{k}", O2, U2, V2, (0, 1, 0), (0.0, 0.0, 0.0), (RAD * 0.94, RAD * 0.245, 0.045), red if k % 2 == 0 else cream, bevel=0.012)
# white piping ring just inside the red rim + hub
ring_mid = [(px + math.cos(TAU * k / 18) * (RAD * 0.50), FY + 0.11, pz + math.sin(TAU * k / 18) * (RAD * 0.50)) for k in range(18)]
B.tube("peppermint_mid_ring", ring_mid, 0.038, 7, cream, smooth=True, closed=True)
B.sphere_uv("peppermint_hub", (px, FY + 0.135, pz), (0.14, 0.075, 0.14), red, segments=14, rings=8)
B.sphere_uv("peppermint_hub_pearl", (px, FY + 0.20, pz), (0.065, 0.045, 0.065), cream, segments=10, rings=6)
# fat red-and-white outer piped frame and alternating peppermint beads
ring_out = [(px + math.cos(TAU * k / 20) * (pr + 0.075), FY + 0.175, pz + math.sin(TAU * k / 20) * (pr + 0.075)) for k in range(20)]
B.tube("peppermint_outer_piping", ring_out, 0.082, 9, cream, smooth=True, closed=True)
for k in range(12):
    a = TAU * k / 12
    rr0 = 0.095 if k % 2 == 0 else 0.068
    B.sphere_uv(f"peppermint_rim_bead_{k}", (px + math.cos(a) * (pr + 0.075), FY + 0.26, pz + math.sin(a) * (pr + 0.075)), (rr0, rr0 * 0.75, rr0), red if k % 2 == 0 else cream, segments=10, rings=6)
# little piped keystones top / bottom / left / right
for k, (dx, dz, mt) in enumerate(((0, pr + 0.19, red), (0, -pr - 0.19, red), (-pr - 0.19, 0, mint), (pr + 0.19, 0, mint))):
    C.rosette(f"peppermint_key_rosette_{k}", (px + dx, FY + 0.24, pz + dz), 0.115, mt, cream, petals=6, normal=(0, 1, 0))
# peppermint sill
B.box("peppermint_sill", (px, FY + 0.10, pz - pr - 0.16), (pr * 2 + 0.36, 0.46, 0.11), timber, bevel=0.045, segments=2)
B.box("peppermint_sill_cream", (px, FY + 0.11, pz - pr - 0.105), (pr * 2 + 0.44, 0.48, 0.045), cream, bevel=0.025)

# ===========================================================================
# 6. CROSS-GABLE GINGERBREAD ROOF, PIPING, STAR FINIAL, CHIMNEY
# ===========================================================================
B.set_collection("12_Main_Roof")
main_roof, mzf = C.roof_xridge("gingerbread_main_roof", -3.86, 3.86, MAIN_YC, MAIN_HD, MAIN_EAVE, MAIN_RISE, roof_cocoa,
                               p=MAIN_P, q=1.0, thick=0.20, nx=12, ny=32, smooth=True)
# gable-end infill walls on both side walls under the main roof
for s in (-1, 1):
    gpts = [(-MAIN_HD + 0.02, UZ1 - 0.02), (MAIN_HD - 0.02, UZ1 - 0.02)] + [(MAIN_YC + MAIN_HD - 0.02 - (2 * MAIN_HD - 0.04) * k / 22, mzf(MAIN_YC + MAIN_HD - 0.02 - (2 * MAIN_HD - 0.04) * k / 22) - 0.085) for k in range(23)]
    B.extrude_poly(f"main_gable_end_wall_{s}", gpts, TH, wafer, origin=(s * RX, MAIN_YC, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.02)
    # piped icing bargeboards following the roof curve at each side
    pts = [(s * (RX + 0.25), lerp(MAIN_YC + MAIN_HD - 0.02, MAIN_YC - MAIN_HD + 0.02, k / 15), mzf(lerp(MAIN_YC + MAIN_HD - 0.02, MAIN_YC - MAIN_HD + 0.02, k / 15)) + 0.055) for k in range(16)]
    B.tube(f"main_gable_icing_barge_{s}", pts, 0.072, 7, cream, smooth=True)
    B.box(f"main_gable_timber_mid_{s}", (s * (RX + 0.16), MAIN_YC, 8.02), (0.075, 0.19, 1.74), timber, bevel=0.03)
    B.box(f"main_gable_timber_top_{s}", (s * (RX + 0.16), MAIN_YC, 8.82), (0.075, 1.35, 0.18), timber, bevel=0.03)
    B.box(f"main_gable_timber_low_{s}", (s * (RX + 0.16), MAIN_YC, 7.30), (0.075, 5.60, 0.17), timber, bevel=0.03)
    for k, (dy, dz) in enumerate(((-1.70, 7.70), (1.70, 7.70), (-0.85, 8.55), (0.85, 8.55))):
        B.beam(f"main_gable_brace_{s}_{k}", (s * (RX + 0.165), MAIN_YC + dy, dz - 0.48), (s * (RX + 0.165), MAIN_YC + dy * 0.33, dz + 0.36), 0.13, 0.07, timber, up=(s, 0, 0), bevel=0.025)
    # small gable vent with piped round frame
    ring = [(s * (RX + 0.21), MAIN_YC + math.cos(TAU * k / 16) * 0.33, 8.27 + math.sin(TAU * k / 16) * 0.33) for k in range(16)]
    B.tube(f"main_gable_vent_ring_{s}", ring, 0.060, 7, red if s > 0 else mint, smooth=True, closed=True)
    B.extrude_poly(f"main_gable_vent_louvers_{s}", [(math.cos(TAU * k / 16) * 0.30, math.sin(TAU * k / 16) * 0.30) for k in range(16)], 0.05, dark, origin=(s * (RX + 0.11), MAIN_YC, 8.27), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.015)
# eave icing ropes for main roof
for s in (-1, 1):
    yy = MAIN_YC + s * (MAIN_HD - 0.02)
    B.tube(f"main_eave_icing_{s}", [(lerp(-3.82, 3.82, k / 14), yy + s * 0.035, mzf(yy) + 0.05) for k in range(15)], 0.078, 7, cream, smooth=True)
# main ridge icing runs the full length behind the projecting front cross gable
B.tube("main_ridge_icing", [(lerp(-3.82, 3.82, k / 16), MAIN_YC, MAIN_EAVE + MAIN_RISE + 0.075) for k in range(17)], 0.095, 8, cream, smooth=True)
for k in range(8):
    xx = -3.50 + k * 1.0
    C.gumdrop(f"main_ridge_bud_{k}", (xx, MAIN_YC, MAIN_EAVE + MAIN_RISE + 0.115), 0.088, red if k % 2 else mint, tall=0.95)
# horizontal piped ribbons on the exposed main front slope (left / right of cross gable)
for s, (xa, xb) in enumerate(((-3.78, GX - GHW - 0.08), (GX + GHW + 0.08, 3.78))):
    for ri, tt in enumerate((0.34, 0.62)):
        yy = MAIN_YC + MAIN_HD * tt
        B.tube(f"main_roof_ribbon_{s}_{ri}", [(lerp(xa, xb, k / 8), yy, mzf(yy) + 0.038) for k in range(9)], 0.044, 7, rose if ri else cream, smooth=True)

B.set_collection("13_Cross_Gable_Roof")
cross_roof, czf = C.roof_yridge("gingerbread_cross_gable_roof", GX, GHW, GY0, GY1, GEAVE, GRISE, roof_cocoa,
                                p=GP, q=1.0, thick=0.19, nx=30, ny=12, smooth=True)
# front and rear gable infill walls under the cross roof
for tag, yy, yfront in (("front", 3.035, 1), ("rear", GY0 + 0.015, -1)):
    pts = [(GX - GHW + 0.05, GEAVE - 0.06), (GX + GHW - 0.05, GEAVE - 0.06)] + [(x, czf(x) - 0.085) for x in [lerp(GX + GHW - 0.05, GX - GHW + 0.05, k / 24) for k in range(25)]]
    B.extrude_poly(f"cross_gable_infill_{tag}", pts, TH, wafer, origin=(0, yy, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02)
# cross-gable half-timbering on the front face
YF = 3.035 + TH / 2
B.box("cross_gable_timber_base", (GX, YF + 0.035, 7.16), (GHW * 1.88, 0.075, 0.20), timber, bevel=0.04)
B.box("cross_gable_timber_center_top", (GX, YF + 0.035, 8.25), (0.19, 0.075, 2.30), timber, bevel=0.035)
for s in (-1, 1):
    B.box(f"cross_gable_timber_side_{s}", (GX + s * (GHW - 0.28), YF + 0.035, 7.86), (0.19, 0.075, 1.48), timber, bevel=0.035)
    B.beam(f"cross_gable_brace_{s}", (GX + s * 0.12, YF + 0.04, 7.30), (GX + s * 1.48, YF + 0.04, 8.18), 0.125, 0.07, timber, up=(0, 1, 0), bevel=0.024)
# arched attic window in the cross gable front
C.opening_window("cross_attic_window", (GX, YF + 0.03, 7.38), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.74, 1.18, 0.11,
                 frame_mat=cream, glass_mat=glass_honey, mull_mat=timber, wall_mat=None, arch="round", n_v=1, n_h=1,
                 frame_r=0.046, trim_mat=red, trim_r=0.044, sill_mat=cream, sill_w=1.06, reveal=True, glass_n=0.045)
C.rosette("cross_attic_rosette", (GX, YF + 0.16, 7.34), 0.115, mint, red, petals=6, normal=(0, 1, 0))
# (rear cross-gable face is closed against the main roof by its infill wall)
# scalloped piped bargeboards along the front raked edges of the cross gable
for s in (-1, 1):
    pts = []
    for k in range(15):
        t = k / 14
        x = GX + s * (GHW - 0.02) * (1 - t)
        pts.append((x, GY1 - 0.015, czf(x) + 0.060))
    B.tube(f"cross_barge_piping_{s}", pts, 0.075, 8, cream, smooth=True)
    for k in range(6):
        t = (k + 0.5) / 6
        x = GX + s * (GHW - 0.02) * (1 - t) * 0.96
        B.sphere_uv(f"cross_barge_bead_{s}_{k}", (x, GY1 + 0.055, czf(x) + 0.015), (0.115, 0.075, 0.115), red if k % 2 else rose, segments=9, rings=6)
# cross ridge piping, beads, and little rosettes
B.tube("cross_ridge_piping", [(GX, lerp(GY0 + 0.04, GY1 - 0.04, k / 12), GEAVE + GRISE + 0.085) for k in range(13)], 0.105, 8, cream, smooth=True)
for k in range(6):
    yy = lerp(GY0 + 0.35, GY1 - 0.30, k / 5)
    C.gumdrop(f"cross_ridge_pearl_{k}", (GX, yy, GEAVE + GRISE + 0.125), 0.092 if k % 2 else 0.080, [red, cream, mint][k % 3], tall=0.95)
# front cross eave icing ropes + scalloped sugar-drip swags on both sides
for s in (-1, 1):
    pts = [(lerp(GX - GHW + 0.02, GX + GHW - 0.02, k / 14), GY1 - 0.025, czf(lerp(GX - GHW + 0.02, GX + GHW - 0.02, k / 14)) + 0.045) for k in range(15)]
    B.tube(f"cross_front_eave_piping_{s}", pts, 0.070, 7, cream, smooth=True)
    # horizontal piped lines across the visible cross-roof slope
    for ri, d in enumerate((0.62, 1.14, 1.66)):
        xx = GX + s * d
        B.tube(f"cross_slope_ribbon_{s}_{ri}", [(xx, lerp(GY0 + 0.18, GY1 - 0.10, k / 8), czf(xx) + 0.042) for k in range(9)], 0.042, 7, rose if ri == 1 else cream, smooth=True)
# side eaves of the cross roof along y
for s in (-1, 1):
    xx = GX + s * (GHW - 0.02)
    B.tube(f"cross_side_eave_piping_{s}", [(xx, lerp(GY0, GY1, k / 8), czf(xx) + 0.045) for k in range(9)], 0.070, 7, cream, smooth=True)
    for k in range(5):
        yy = lerp(GY0 + 0.15, GY1 - 0.18, k / 4)
        B.sphere_uv(f"cross_side_eave_scallop_{s}_{k}", (xx + s * 0.035, yy, czf(xx) - 0.035), (0.17, 0.14, 0.12), cream if k % 2 == 0 else rose, segments=8, rings=5)

# --- gilded star finial on the cross-gable apex ----------------------------
B.set_collection("14_Star_Finial")
APEX = GEAVE + GRISE
B.lathe("star_finial_post", [(0.0, 0.0), (0.27, 0.0), (0.30, 0.06), (0.19, 0.12), (0.13, 0.20), (0.11, 0.30), (0.17, 0.34), (0.13, 0.39), (0.07, 0.42), (0.0, 0.43)], 14, cream, center=(GX, GY1 - 0.30, APEX + 0.02), smooth=True)
STAR_C = (GX, GY1 - 0.30, APEX + 0.47)
B.sphere_uv("star_finial_orb", STAR_C, (0.205, 0.205, 0.205), gold, segments=16, rings=10)
for k in range(8):
    a = TAU * k / 8
    rx, rz = 0.19, 0.40 if k % 2 == 0 else 0.31
    B.crystal(f"star_finial_ray_{k}", (STAR_C[0] + math.cos(a) * rx, STAR_C[1], STAR_C[2] + math.sin(a) * rx), (math.cos(a), 0, math.sin(a)), rz, 0.068 if k % 2 == 0 else 0.056, 5, gold if k % 2 == 0 else red, seed=7200 + k, twist=0.18, rough=0.10, tip_ratio=0.22)
B.lathe("star_finial_tip", [(0.06, 0.0), (0.042, 0.06), (0.016, 0.13), (0.0, 0.19)], 9, gold, center=(GX, GY1 - 0.30, STAR_C[2] + 0.36), smooth=True)

# --- chimney with wafer courses and candy-cane pots -------------------------
B.set_collection("15_Chimney_Vents")
CHX, CHY = -2.55, -1.55
z_ch = mzf(CHY)
TOPZ = 9.88
B.box("chimney_stack", (CHX, CHY, (z_ch - 0.45 + TOPZ) / 2), (0.68, 0.62, TOPZ - (z_ch - 0.45)), wafer, bevel=0.055, segments=2)
for k in range(5):
    B.box(f"chimney_course_{k}", (CHX, CHY, z_ch + 0.02 + k * 0.255), (0.74, 0.68, 0.065), roof_cocoa, bevel=0.025)
B.box("chimney_crown_low", (CHX, CHY, TOPZ + 0.045), (0.92, 0.86, 0.13), cream, bevel=0.05, segments=2)
B.box("chimney_crown_top", (CHX, CHY, TOPZ + 0.185), (0.78, 0.72, 0.15), timber, bevel=0.045, segments=2)
for k, dx in enumerate((-0.21, 0.21)):
    B.lathe(f"chimney_candycane_pot_{k}", [(0.0, 0.0), (0.135, 0.0), (0.135, 0.34), (0.175, 0.39), (0.175, 0.47), (0.105, 0.47), (0.095, 0.15), (0.0, 0.15)], 12, cream, center=(CHX + dx, CHY, TOPZ + 0.26), smooth=True)
    pts = [(CHX + dx + math.cos(t * TAU * 1.9 + k * PI) * 0.142, CHY + math.sin(t * TAU * 1.9 + k * PI) * 0.142, TOPZ + 0.35 + t * 0.24) for t in [j / 14 for j in range(15)]]
    B.tube(f"chimney_candycane_stripe_{k}", pts, 0.030, 6, red if k == 0 else mint, smooth=True)
# small rotating roof vent on the right main slope
VX, VY = 3.02, 0.42
vz = mzf(VY)
B.lathe("roof_vent_base", [(0.0, 0.0), (0.23, 0.0), (0.25, 0.05), (0.17, 0.11), (0.10, 0.14), (0.0, 0.14)], 14, roof_cocoa, center=(VX, VY, vz - 0.05), smooth=True)
B.tube("roof_vent_stem", [(VX, VY, vz + 0.07), (VX, VY, vz + 0.42)], 0.055, 8, brass, smooth=True)
for k in range(4):
    a = TAU * k / 4 + 0.3
    B.sphere_uv(f"roof_vent_vanes_{k}", (VX + math.cos(a) * 0.19, VY + math.sin(a) * 0.19, vz + 0.38), (0.14, 0.16, 0.10), cream if k % 2 else rose, segments=10, rings=6)
B.sphere_uv("roof_vent_cap", (VX, VY, vz + 0.48), (0.10, 0.10, 0.13), red, segments=10, rings=6)

# ===========================================================================
# 7. HANGING GINGERBREAD SIGN
# ===========================================================================
B.set_collection("16_Signage")
SGX, SGZ, WALLY, REACH = 2.96, 3.70, FY + 0.16, 1.02
arm_x, arm_y = C.sign_arm("ginger_sign_bracket", SGX, WALLY, SGZ, REACH, timber, scroll=True, finial_mat=red, finial=True)
bc = (SGX, arm_y + 0.005, SGZ - 0.66)
bw, bh = 0.48, 0.52
plq = []
for k in range(40):
    a = TAU * k / 40
    u = math.copysign(abs(math.cos(a)) ** 0.50, math.cos(a)) * bw
    v = math.copysign(abs(math.sin(a)) ** 0.50, math.sin(a)) * bh + (0.04 * math.cos(7 * a) * abs(math.sin(a)) if math.sin(a) < 0 else 0.0)
    plq.append((u, v))
B.extrude_poly("ginger_sign_board", plq, 0.12, roof_cocoa, origin=bc, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.038, segments=1)
B.tube("ginger_sign_icing_border", [(bc[0] + u * 0.92, bc[1] + 0.08, bc[2] + v * 0.92) for u, v in plq], 0.044, 7, cream, smooth=True, closed=True)
# gingerbread man icon with icing buttons
cookie("ginger_sign_cookie_icon", "man", (bc[0], bc[1] + 0.082, bc[2] + 0.10), 0.42, mat=ginger, plane="front", depth=0.065, bevel=0.022, buttons=True, icing=red)
C.letters("ginger_sign_text", "WORKSHOP", (bc[0], bc[1] + 0.085, bc[2] - 0.355), 0.105, cream, extrude=0.016, target=600)
for s in (-1, 1):
    C.chain(f"ginger_sign_chain_{s}", (SGX + s * 0.30, arm_y, SGZ - 0.012), (bc[0] + s * 0.30, bc[1], bc[2] + 0.39), brass, r=0.020, links=3)

# ===========================================================================
# 8. EXPORT, SAVE, RENDER
# ===========================================================================
views = [
    {"name": "hero", "pos": (12.2, 19.2, 7.6), "target": (0.0, 0.0, 5.3), "lens": 44, "samples": 36},
    {"name": "workshop_detail", "pos": (-3.3, 10.6, 3.1), "target": (0.2, 2.2, 2.35), "lens": 40, "samples": 36},
    {"name": "roof_detail", "pos": (9.6, 13.6, 11.2), "target": (0.3, 0.6, 8.3), "lens": 46, "samples": 32},
]
C.finish(NAME, views, ground_color=(0.27, 0.22, 0.17), sun_color=(1.0, 0.83, 0.66), sky=(0.50, 0.57, 0.72), sun_energy=3.3, exposure=0.12, ground_z=-0.10)
