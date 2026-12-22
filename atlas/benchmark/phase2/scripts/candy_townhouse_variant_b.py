"""Phase2_CandyTownhouseB - Macaron Music Hall / Tea Room.

Cream-wafer main block with a two-storey porch of four fluted chocolate
columns, balcony balustrade, striped scalloped canopy, tall arched windows and
a rounded, fluted rose-macaron corner bay carrying a lilac dome and sugar-spire
finial.  Scalloped coronary parapet, piped roof ribbons, roof vent chimney and
a hanging music-note plaque identify the tea room / music hall.  +Y is front.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy
from mathutils import Vector
import atlas_bench as B
import candy_townhouse_variant_common as C
from candy_townhouse_variant_common import lerp, PI, TAU

NAME = "Phase2_CandyTownhouseB"
ROOT = B.reset(NAME, seed=5102)
B.set_collection("01_Platform")

# ---------------------------------------------------------------------------
# Materials: four 512px derived candy PBR sets + flat PBR accents (15 total)
# ---------------------------------------------------------------------------
shell_cream = C.pbr("ct_b_cream_shell", "ct_cream", rough=0.48, normal_strength=0.60, uv_tile=1.9)
mac_rose = C.pbr("ct_b_macaron_rose", "ct_rose", rough=0.44, normal_strength=0.55, uv_tile=1.5)
roof_lilac = C.pbr("ct_b_blueberry_lilac", "ct_lilac", rough=0.46, normal_strength=0.55, uv_tile=1.5)
choco = C.pbr("ct_b_chocolate_column", "ct_choco", rough=0.62, normal_strength=0.80, uv_tile=1.1)
mint = C.flat("ct_b_pistachio_icing", (0.55, 0.82, 0.70), rough=0.40)
pink = C.flat("ct_b_raspberry_icing", (0.93, 0.46, 0.60), rough=0.40)
cream = C.flat("ct_b_vanilla_cream", (0.97, 0.90, 0.76), rough=0.46)
lilac = C.flat("ct_b_lilac_icing", (0.68, 0.55, 0.88), rough=0.42)
dark = C.flat("ct_b_dark_couverture", (0.14, 0.06, 0.04), rough=0.38)
glass_tea = C.flat("ct_b_tea_glass", (0.76, 0.94, 0.95), rough=0.06, alpha=0.22, double_sided=True)
glass_honey = C.flat("ct_b_honey_window", (1.0, 0.72, 0.36), rough=0.18, emit_color=(1.0, 0.52, 0.20), emit_strength=0.60)
glass_rose = C.flat("ct_b_rose_window", (1.0, 0.50, 0.58), rough=0.18, emit_color=(1.0, 0.30, 0.38), emit_strength=0.45)
brass = C.flat("ct_b_brass", (0.76, 0.52, 0.19), rough=0.26, metal=0.85)
gold = C.flat("ct_b_gold_leaf", (0.92, 0.65, 0.24), rough=0.28, metal=0.80)

# ---------------------------------------------------------------------------
# Layout constants
# ---------------------------------------------------------------------------
PLZ = 0.30
RX, SX, FY, BY, TH = 3.45, 3.45, 2.95, -3.05, 0.30
YC = (FY + BY) / 2
GF0, GF1 = PLZ, 3.96
U0, U1 = 3.96, 8.06
BX, BY_, BR = 1.55, 1.45, 1.90
A0, A1 = 0.0, math.radians(185)
EAVE_Z, ROOF_RISE, ROOF_HD = 8.20, 1.82, 3.36
ROOF_YC = -0.07
COL_XS = (-3.12, -2.14, -1.16, -0.18)
COL_Y = 3.33

# ===========================================================================
# 1. MACARON PLINTH / TERRACE
# ===========================================================================
B.set_collection("01_Platform")
B.box("plinth_couverture_foot", (0, 0.02, -0.08), (7.70, 7.20, 0.38), choco, bevel=0.12, segments=2)
B.box("plinth_cream_terrace", (0, 0.04, 0.145), (7.46, 6.94, 0.31), cream, bevel=0.11, segments=3)
B.box("plinth_rose_welt", (0, 0.04, 0.035), (7.58, 7.06, 0.11), pink, bevel=0.05, segments=2)
B.box("plinth_mint_inlay", (0, 0.04, 0.306), (7.10, 6.58, 0.022), mint, bevel=0.02)
for k, xx in enumerate([-3.50 + i * 0.4375 for i in range(17)]):
    C.gumdrop(f"plinth_kiss_front_{k}", (xx, 3.47, 0.29), 0.10, pink if k % 2 == 0 else cream, tall=0.95)
for s in (-1, 1):
    for k, yy in enumerate([-3.18 + i * 0.46 for i in range(15)]):
        C.gumdrop(f"plinth_kiss_side_{s}_{k}", (s * 3.65, yy, 0.29), 0.095, mint if k % 2 else cream, tall=0.95)
DX = -1.65
for k, (ww, dd, yy, zz, mat) in enumerate([(1.66, 0.46, 3.66, 0.255, cream), (1.88, 0.38, 3.92, 0.175, pink), (2.06, 0.30, 4.14, 0.095, cream)]):
    B.box(f"door_step_{k}", (DX, yy, zz), (ww, dd, 0.16), mat, bevel=0.055, segments=2)

# ===========================================================================
# 2. WALLS: PUNCHED OPENINGS ON ALL FOUR SIDES
# ===========================================================================
B.set_collection("02_Walls")
DOOR_OPEN = (-2.16, -1.14, 0.50, 3.48)
WIN_L = (-3.04, -2.22, 1.06, 3.18)
WIN_R = (-1.08, -0.28, 1.06, 3.18)
UF_WIN = [(-3.14, -2.22, 4.95, 7.08), (-1.38, -0.46, 4.95, 7.08)]
C.wall_x("gf_front", -RX, RX, FY, TH, GF0, GF1, [WIN_L, DOOR_OPEN, WIN_R], shell_cream)
C.wall_x("gf_back", -RX, RX, BY, TH, GF0, GF1, [(-2.22, -1.07, 1.12, 3.38), (1.07, 2.22, 1.12, 3.38)], shell_cream)
C.wall_y("gf_side_r", SX, TH, BY, FY, GF0, GF1, [(-1.60, -0.42, 1.12, 3.42)], shell_cream)
C.wall_y("gf_side_l", -SX, TH, BY, FY, GF0, GF1, [(-1.07, 0.12, 1.12, 3.42)], shell_cream)
C.wall_x("uf_front", -RX, RX, FY, TH, U0, U1, [(a, b, c, d) for a, b, c, d in UF_WIN], shell_cream)
C.wall_x("uf_back", -RX, RX, BY, TH, U0, U1, [(-2.20, -1.08, 4.98, 7.14), (1.08, 2.20, 4.98, 7.14)], shell_cream)
C.wall_y("uf_side_r", SX, TH, BY, FY, U0, U1, [(-1.64, -0.46, 4.98, 7.16)], shell_cream)
C.wall_y("uf_side_l", -SX, TH, BY, FY, U0, U1, [(-0.90, 0.28, 4.98, 7.16)], shell_cream)
# floor slabs, belt courses, cornice and corner quoins
B.box("gf_floor_slab", (0, YC, GF0 + 0.03), (6.95, 5.95, 0.10), choco, bevel=0.02)
B.box("belt_course", (0, YC, 3.97), (7.18, 6.18, 0.24), cream, bevel=0.075, segments=2)
B.box("belt_rose_rail", (0, YC, 3.85), (7.08, 6.08, 0.10), pink, bevel=0.04)
B.box("cornice_couverture", (0, YC, 8.04), (7.22, 6.22, 0.22), choco, bevel=0.075, segments=2)
B.box("cornice_cream_dentil", (0, YC, 8.16), (7.28, 6.28, 0.08), cream, bevel=0.035)
for s in (-1, 1):
    for yy in (BY, FY):
        B.box(f"quoin_gf_{s}_{yy}", (s * RX, yy, (GF0 + GF1) / 2), (0.30, 0.36, GF1 - GF0), cream, bevel=0.075, segments=2)
        B.box(f"quoin_uf_{s}_{yy}", (s * RX, yy, (U0 + U1) / 2), (0.27, 0.31, U1 - U0), cream, bevel=0.07, segments=2)
        B.box(f"quoin_choco_uf_{s}_{yy}", (s * (RX + 0.005), yy, 4.22), (0.31, 0.35, 0.20), choco, bevel=0.05)
        B.box(f"quoin_choco_uf_top_{s}_{yy}", (s * (RX + 0.005), yy, 7.86), (0.31, 0.35, 0.18), choco, bevel=0.05)
B.box("gf_base_front", (0, FY + 0.165, 0.56), (7.0, 0.07, 0.36), choco, bevel=0.03)
for s in (-1, 1):
    B.box(f"gf_base_side_{s}", (s * (SX + 0.165), YC, 0.56), (0.07, 5.85, 0.36), choco, bevel=0.03)

# ===========================================================================
# 3. GROUND-FLOOR ARCHED TEA-ROOM WINDOWS AND DOUBLE DOOR
# ===========================================================================
B.set_collection("03_Shopfront")
for i, (lo, hi, gm, tm) in enumerate(((WIN_L[0], WIN_L[1], glass_honey, mint), (WIN_R[0], WIN_R[1], glass_rose, pink))):
    xc = (lo + hi) / 2
    C.opening_window(f"tearoom_win_{i}", (xc, FY, 1.06), (1, 0, 0), (0, 0, 1), (0, 1, 0), hi - lo, 2.12, TH,
                     frame_mat=cream, glass_mat=gm, mull_mat=choco, wall_mat=shell_cream, arch="round",
                     n_v=1, n_h=1, frame_r=0.052, trim_mat=tm, trim_r=0.048, sill_mat=cream, sill_w=hi - lo + 0.38)
    # little scalloped hood crest over each arched window
    for k in range(5):
        xx = xc - 0.28 + k * 0.14
        B.sphere_uv(f"tearoom_win_scallop_{i}_{k}", (xx, FY + 0.20, 3.06 + 0.10 * math.sin(PI * (k + 0.5) / 5) - 0.04 * abs(k - 2)), (0.085, 0.065, 0.095), cream if k % 2 else tm, segments=8, rings=5)

# double doors with glazed upper panels, fanlight and brass pulls
dcx = DX
for s in (-1, 1):
    B.box(f"door_reveal_side_{s}", (dcx + s * 0.56, FY, 1.96), (0.11, 0.42, 2.92), cream, bevel=0.03)
    lx = dcx + s * 0.247
    B.box(f"door_leaf_{s}", (lx, FY - 0.01, 1.745), (0.482, 0.125, 2.39), shell_cream, bevel=0.035, segments=1)
    # rose glass upper panel and lower carved panel on each leaf
    B.box(f"door_glass_{s}", (lx, FY + 0.065, 2.36), (0.30, 0.03, 0.92), glass_rose if s < 0 else glass_honey, bevel=0.035, segments=2)
    B.box(f"door_glass_bar_v_{s}", (lx, FY + 0.088, 2.36), (0.030, 0.035, 0.92), choco, bevel=0.0)
    B.box(f"door_glass_bar_h_{s}", (lx, FY + 0.088, 2.40), (0.30, 0.035, 0.030), choco, bevel=0.0)
    B.box(f"door_panel_{s}", (lx, FY + 0.058, 1.06), (0.335, 0.055, 0.64), cream, bevel=0.07, segments=2)
    B.box(f"door_panel_medallion_{s}", (lx, FY + 0.092, 1.06), (0.21, 0.035, 0.43), pink if s < 0 else mint, bevel=0.09, segments=2)
    B.box(f"door_kick_{s}", (lx, FY + 0.062, 0.63), (0.44, 0.035, 0.12), brass, bevel=0.025)
    B.box(f"door_handle_plate_{s}", (lx - s * 0.17, FY + 0.062, 1.67), (0.055, 0.035, 0.29), brass, bevel=0.02)
    B.ring_torus(f"door_pull_ring_{s}", (lx - s * 0.17, FY + 0.105, 1.62), 0.065, 0.020, brass, segments=16, sides=7, axis="Y")
B.box("door_reveal_head", (dcx, FY, 3.43), (1.15, 0.42, 0.11), cream, bevel=0.03)
B.box("door_astragal", (dcx, FY + 0.078, 1.74), (0.048, 0.05, 2.36), choco, bevel=0.012)
# arched fanlight above doors (real punched opening fills with this glazed tympanum)
fan_pts = [(-0.48, 0.0), (0.48, 0.0)] + [(math.cos(a) * 0.48, math.sin(a) * 0.48) for a in [PI * k / 16 for k in range(1, 16)]]
B.extrude_poly("door_fanlight_glass", fan_pts, 0.045, glass_honey, origin=(dcx, FY + 0.055, 2.99), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02, segments=1)
fan_ring = [(dcx + math.cos(TAU * k / 20) * 0.505, FY + 0.09, 2.99 + math.sin(TAU * k / 20) * 0.505) for k in range(20)]
B.tube("door_fanlight_rim", fan_ring, 0.052, 7, cream, smooth=True, closed=True)
for k in range(5):
    a = PI * k / 4
    B.beam(f"door_fanlight_ray_{k}", (dcx, FY + 0.10, 2.99), (dcx + math.cos(a) * 0.44, FY + 0.10, 2.99 + math.sin(a) * 0.44), 0.032, 0.040, gold, up=(0, 1, 0), bevel=0.008)
# piped arch over door running around the punched opening
arc_pts = [(dcx - 0.70, FY + 0.20, 0.55), (dcx - 0.70, FY + 0.20, 3.00)] + [(dcx - 0.70 * math.cos(PI * k / 14), FY + 0.20, 3.00 + 0.70 * math.sin(PI * k / 14)) for k in range(1, 14)] + [(dcx + 0.70, FY + 0.20, 3.00), (dcx + 0.70, FY + 0.20, 0.55)]
B.tube("door_piped_arch_outer", arc_pts, 0.078, 8, pink, smooth=True)
C.rosette("door_arch_rosette", (dcx, FY + 0.27, 3.50), 0.17, mint, gold, petals=6, normal=(0, 1, 0))
# a small polished brass plaque beside the door
B.box("door_brass_plaque", (dcx + 0.79, FY + 0.155, 2.22), (0.30, 0.03, 0.40), brass, bevel=0.03, segments=2)
C.letters("door_plaque_text", "TEA ROOM", (dcx + 0.79, FY + 0.175, 2.24), 0.078, dark, extrude=0.012, target=600)

# framed main windows on the other three sides (punched walls, deep liners)
def wall_window(name, origin, U, N, w, h, gm, tm):
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=gm, mull_mat=choco,
                     wall_mat=shell_cream, arch="round", n_v=1, n_h=1, frame_r=0.052, trim_mat=tm, trim_r=0.046,
                     sill_mat=cream, sill_w=w + 0.38)

for i, yc in enumerate((-0.42, 0.26)):
    sign = -1 if i == 0 else 1
    wall_window(f"left_side_gf_win_{i}", (-SX, yc, 1.12), (0, -1, 0), (-1, 0, 0), 1.16, 2.30, glass_honey, mint)
    wall_window(f"left_side_uf_win_{i}", (-SX, yc - 0.2, 4.98), (0, -1, 0), (-1, 0, 0), 1.14, 2.18, glass_rose, pink)
wall_window("right_side_gf_win", (SX, -1.01, 1.12), (0, 1, 0), (1, 0, 0), 1.16, 2.30, glass_rose, pink)
wall_window("right_side_uf_win", (SX, -1.05, 4.98), (0, 1, 0), (1, 0, 0), 1.16, 2.18, glass_honey, mint)
for i, xc in enumerate((-1.65, 1.65)):
    wall_window(f"back_gf_win_{i}", (xc, BY, 1.12), (1, 0, 0), (0, -1, 0), 1.13, 2.26, glass_honey, mint)
    wall_window(f"back_uf_win_{i}", (xc, BY, 4.98), (1, 0, 0), (0, -1, 0), 1.10, 2.16, glass_rose, pink)
for i, (a, b, c, d) in enumerate(UF_WIN):
    xc = (a + b) / 2
    C.opening_window(f"porch_uf_win_{i}", (xc, FY, 4.95), (1, 0, 0), (0, 0, 1), (0, 1, 0), b - a, d - c, TH,
                     frame_mat=cream, glass_mat=glass_honey if i == 0 else glass_rose, mull_mat=choco, wall_mat=shell_cream,
                     arch="round", n_v=1, n_h=1, frame_r=0.052, trim_mat=mint if i == 0 else pink, trim_r=0.046,
                     sill_mat=cream, sill_w=b - a + 0.36)

# ===========================================================================
# 4. TWO-STOREY PORCH: FLUTED CHOCOLATE COLUMNS, BALCONY, CANOPY, PEDIMENT
# ===========================================================================
B.set_collection("04_Porch")
def fluted_column(name, x, y, z0, z1):
    B.box(f"{name}_plinth", (x, y, z0 + 0.09), (0.58, 0.58, 0.18), dark, bevel=0.055, segments=2)
    B.lathe(f"{name}_base", [(0.0, 0.0), (0.29, 0.0), (0.31, 0.055), (0.25, 0.105), (0.21, 0.15), (0.19, 0.19)], 14, choco, center=(x, y, z0 + 0.18), radial_fn=lambda a, j, z: 1 + 0.045 * math.cos(10 * a), smooth=True)
    zs = z0 + 0.37
    h = (z1 - 0.34) - zs
    shaft_profile = [(0.0, 0.0), (0.185, 0.0), (0.195, h * 0.05), (0.205, h * 0.30), (0.200, h * 0.62), (0.190, h * 0.90), (0.205, h * 0.97), (0.215, h), (0.0, h)]
    B.lathe(f"{name}_shaft", shaft_profile, 14, choco, center=(x, y, zs), radial_fn=lambda a, j, z: 1 + 0.048 * math.cos(10 * a), smooth=True)
    # gilded collar at balcony level and turned capital
    B.lathe(f"{name}_collar", [(0.20, -0.05), (0.285, -0.035), (0.31, 0.0), (0.29, 0.045), (0.20, 0.07)], 14, gold, center=(x, y, 4.08), smooth=True)
    B.lathe(f"{name}_capital", [(0.19, 0.0), (0.25, 0.02), (0.31, 0.10), (0.335, 0.17), (0.30, 0.23), (0.24, 0.27), (0.0, 0.27)], 14, cream, center=(x, y, z1 - 0.36), radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(10 * a), smooth=True)
    B.box(f"{name}_abacus", (x, y, z1 - 0.035), (0.62, 0.62, 0.13), choco, bevel=0.05, segments=2)
    B.lathe(f"{name}_capital_ring", [(0.225, -0.03), (0.255, 0.0), (0.225, 0.035)], 14, gold, center=(x, y, z1 - 0.39), smooth=True)

for ci, xx in enumerate(COL_XS):
    fluted_column(f"porch_column_{ci}", xx, COL_Y, PLZ, 8.08)

# porch deck / first-floor balcony slab
B.box("balcony_slab", (-1.59, 3.14, 4.075), (3.48, 1.10, 0.18), choco, bevel=0.055, segments=2)
B.box("balcony_floor_inlay", (-1.59, 3.14, 4.172), (3.28, 0.94, 0.035), cream, bevel=0.02)
B.box("balcony_under_beam", (-1.59, 3.63, 3.985), (3.46, 0.13, 0.13), cream, bevel=0.035)
B.tube("balcony_fascia_gold", [(-3.32, 3.70, 4.075), (-0.60, 3.70, 4.075), (0.14, 3.70, 4.075)], 0.035, 7, gold, smooth=True)
for bi, xx in enumerate((-3.10, -2.10, -1.10, -0.16)):
    pts = [(xx, 3.70, 4.00), (xx, 3.60, 3.86), (xx, 3.35, 3.76), (xx, 3.08, 3.86)]
    B.tube(f"balcony_corbel_{bi}", pts, [0.07, 0.062, 0.055, 0.05], 7, choco, smooth=True)

# turned sweet balusters and rails around the balcony
def baluster(name, x, y, z0, mat):
    prof = [(0.0, 0.0), (0.074, 0.0), (0.095, 0.06), (0.048, 0.17), (0.092, 0.39), (0.052, 0.53), (0.105, 0.64), (0.060, 0.76), (0.0, 0.82)]
    return B.lathe(name, prof, 8, mat, center=(x, y, z0), smooth=True)

RAIL_Z = 5.16
for bi in range(3):
    xa, xb = COL_XS[bi], COL_XS[bi + 1]
    for k in range(1, 5):
        xx = lerp(xa, xb, k / 5)
        baluster(f"balcony_baluster_{bi}_{k}", xx, COL_Y, 4.24, [cream, pink, mint, cream][(k + bi) % 4])
B.box("balcony_top_rail", (-1.65, COL_Y, RAIL_Z), (3.06, 0.11, 0.10), choco, bevel=0.035, segments=1)
B.box("balcony_bot_rail", (-1.65, COL_Y, 4.235), (3.06, 0.09, 0.075), choco, bevel=0.025, segments=1)
B.tube("balcony_rail_gold", [(-3.17, COL_Y + 0.065, RAIL_Z + 0.072), (-2.14, COL_Y + 0.065, RAIL_Z + 0.072), (-1.16, COL_Y + 0.065, RAIL_Z + 0.072), (-0.15, COL_Y + 0.065, RAIL_Z + 0.072)], 0.034, 7, gold, smooth=True)
for s, xx in ((-1, COL_XS[0]), (1, COL_XS[-1])):
    B.box(f"balcony_side_rail_{s}", (xx, 3.16, RAIL_Z), (0.11, 0.36, 0.10), choco, bevel=0.03)
    for k in (1, 2):
        baluster(f"balcony_side_baluster_{s}_{k}", xx, lerp(COL_Y, 3.00, k / 3), 4.24, pink if k == 1 else mint)
# piped oval medallion on the balcony apron
C.rosette("balcony_apron_rosette", (-1.65, 3.714, 4.08), 0.115, pink, gold, petals=6, normal=(0, 1, 0))
for s in (-1, 1):
    C.rosette(f"balcony_apron_rosette_s_{s}", (-1.65 + s * 0.78, 3.714, 4.08), 0.085, mint, cream, petals=6, normal=(0, 1, 0))

# striped scalloped canopy beneath the balcony
C.awning("tea_canopy", -3.02, -0.28, 3.12, 4.00, 3.62, 3.28, 8, pink, cream, mint, choco,
         sag=0.070, valance_drop=0.235, ribs=True, scroll_xs=[-3.09, -2.14, -1.17, -0.21], scroll_mat=dark, wall_y=3.22)

# porch roof slab, beam, curved pediment crest
B.box("porch_roof_beam", (-1.59, 3.40, 8.06), (3.48, 0.26, 0.25), choco, bevel=0.055, segments=2)
B.box("porch_roof_slab", (-1.59, 3.14, 8.18), (3.50, 1.10, 0.13), choco, bevel=0.04, segments=1)
B.tube("porch_beam_gold", [(-3.32, 3.55, 7.955), (-2.14, 3.55, 7.955), (-0.70, 3.55, 7.955), (0.12, 3.55, 7.955)], 0.032, 7, gold, smooth=True)
ped_w, ped_h = 3.10, 0.74
ped_pts = [(0.0, 0.0), (ped_w, 0.0)] + [(ped_w * (1 - k / 12), ped_h * math.sin(PI * (1 - k / 12)) ** 0.82) for k in range(1, 12)]
ped_x0 = -3.28
B.extrude_poly("porch_pediment", ped_pts, 0.16, cream, origin=(ped_x0, 3.36, 8.20), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035, segments=1)
ped_curve = [(ped_x0 + ped_w * (1 - k / 24), 3.47, 8.20 + ped_h * math.sin(PI * (1 - k / 24)) ** 0.82 + 0.035) for k in range(25)]
B.tube("porch_pediment_piping", ped_curve, 0.058, 8, pink, smooth=True)
B.tube("porch_pediment_base_line", [(ped_x0 + ped_w * k / 24, 3.46, 8.23) for k in range(25)], 0.045, 7, mint, smooth=True)
for k in range(1, 12, 2):
    t = 1 - k / 12
    B.sphere_uv(f"porch_pediment_bead_{k}", (ped_x0 + ped_w * t, 3.50, 8.20 + ped_h * math.sin(PI * t) ** 0.82 - 0.13), (0.085, 0.065, 0.085), pink if (k // 2) % 2 else mint, segments=8, rings=5)
C.rosette("porch_pediment_rosette", (ped_x0 + ped_w * 0.5, 3.535, 8.68), 0.205, pink, gold, petals=6, normal=(0, 1, 0))
C.letters("porch_beam_text", "MACARON MUSIC HALL", (-1.59, 3.555, 8.075), 0.168, gold, extrude=0.025, target=1650)

# ===========================================================================
# 5. ROUNDED MACARON CORNER BAY: PARTIAL LATHE SHELL AND ARCHED WINDOWS
# ===========================================================================
B.set_collection("05_Macaron_Bay")
def arc_shell(name, cx, cy, profile, a0, a1, nseg, mat, thick=0.16):
    verts, faces = [], []
    rows = len(profile)
    for layer in (0, 1):
        for r, z in profile:
            rr = r - (thick if layer else 0.0)
            for k in range(nseg + 1):
                a = lerp(a0, a1, k / nseg)
                verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z))
    L = (nseg + 1) * rows
    def idx(j, k, layer=0):
        return layer * L + j * (nseg + 1) + k
    for j in range(rows - 1):
        for k in range(nseg):
            faces.append((idx(j, k), idx(j, k + 1), idx(j + 1, k + 1), idx(j + 1, k)))
            faces.append((idx(j, k, 1), idx(j + 1, k, 1), idx(j + 1, k + 1, 1), idx(j, k + 1, 1)))
    # rims, caps
    for k in range(nseg):
        faces.append((idx(0, k), idx(0, k, 1), idx(0, k + 1, 1), idx(0, k + 1)))
        faces.append((idx(rows - 1, k), idx(rows - 1, k + 1), idx(rows - 1, k + 1, 1), idx(rows - 1, k, 1)))
    for j in range(rows - 1):
        for k in (0, nseg):
            faces.append((idx(j, k), idx(j, k, 1), idx(j + 1, k, 1), idx(j + 1, k)))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)

# ruffled macaron foot + mint filling band + scalloped rose shell
arc_shell("bay_foot_lower_ruffle", BX, BY_, [(2.00, 4.035), (2.075, 4.055), (2.105, 4.105), (2.08, 4.155), (2.025, 4.185)], A0, A1, 36, mac_rose, thick=0.16)
arc_shell("bay_filling_mint", BX, BY_, [(2.035, 4.175), (2.06, 4.225), (2.06, 4.285), (2.035, 4.335)], A0, A1, 36, mint, thick=0.15)
bay_profile = [(2.00, 4.315), (2.025, 4.34), (2.055, 4.62), (2.065, 5.25), (2.060, 6.05), (2.03, 6.85), (1.985, 7.55), (1.935, 8.20), (1.90, 8.75), (1.88, 9.13)]
arc_shell("bay_rose_shell", BX, BY_, bay_profile, A0, A1, 40, mac_rose, thick=0.17)
arc_shell("bay_foot_top_ruffle", BX, BY_, [(1.955, 4.30), (2.035, 4.34), (2.085, 4.40), (2.065, 4.46), (2.01, 4.49)], A0, A1, 36, mac_rose, thick=0.15)

def bay_r(z):
    for (r0, z0), (r1, z1) in zip(bay_profile[:-1], bay_profile[1:]):
        if z <= z1:
            return lerp(r0, r1, (z - z0) / max(1e-6, z1 - z0))
    return bay_profile[-1][0]

# piped cream ropes at foot, waist and head; twisted flutes between windows
def arc_rope(name, radius_fn, z, a0, a1, r, mat, n=38, lift=0.025, sides=7):
    pts = [(BX + math.cos(lerp(a0, a1, k / n)) * (radius_fn(lerp(a0, a1, k / n)) + lift), BY_ + math.sin(lerp(a0, a1, k / n)) * (radius_fn(lerp(a0, a1, k / n)) + lift), z) for k in range(n + 1)]
    return B.tube(name, pts, r, sides, mat, smooth=True)

arc_rope("bay_waist_rope_low", lambda a: 2.035, 4.34, A0, A1, 0.062, cream, n=38)
arc_rope("bay_waist_rope_mid", lambda a: 2.07, 4.52, A0, A1, 0.045, mint, n=38)
arc_rope("bay_waist_rope_top", lambda a: 1.89, 9.10, A0, A1, 0.072, cream, n=38)
# vertical piped sugar flutes at angles that avoid the windows
for fi, deg in enumerate((4, 22, 49, 67, 111, 129, 158, 178)):
    pts = []
    for k in range(13):
        z = lerp(4.56, 9.02, k / 12)
        a = math.radians(deg)
        rr = bay_r(z) + 0.030
        pts.append((BX + math.cos(a) * rr, BY_ + math.sin(a) * rr, z))
    B.tube(f"bay_piped_flute_{fi}", pts, 0.043, 7, cream if fi % 2 == 0 else pink, smooth=True)

# tall arched bay windows at 32, 90, 148 degrees
for wi, (deg, gm, tm) in enumerate(((32, glass_honey, mint), (90, glass_rose, cream), (148, glass_honey, mint))):
    a = math.radians(deg)
    n = (math.cos(a), math.sin(a), 0.0)
    u = (-math.sin(a), math.cos(a), 0.0)
    rr = 2.075
    C.opening_window(f"bay_window_{wi}", (BX + math.cos(a) * rr, BY_ + math.sin(a) * rr, 5.02), u, (0, 0, 1), n, 0.92, 2.24, 0.17,
                     frame_mat=cream, glass_mat=gm, mull_mat=choco, wall_mat=None, arch="round",
                     n_v=1, n_h=1, frame_r=0.050, trim_mat=tm, trim_r=0.052, sill_mat=cream, sill_w=1.30,
                     reveal=True, glass_n=0.055, frame_n=0.075)
    # gilded arch crest at the head of each bay window
    crest = (BX + math.cos(a) * (rr + 0.105), BY_ + math.sin(a) * (rr + 0.105), 5.02 + 2.24 + 0.03)
    C.rosette(f"bay_window_crest_{wi}", crest, 0.125, pink if wi != 1 else mint, gold, petals=6, normal=n)

# dome roof with scalloped macaron collar and piped ribs
B.lathe("bay_dome_cream_collar", [(1.88, 9.055), (1.98, 9.075), (2.045, 9.14), (2.025, 9.22), (1.96, 9.245)], 36, cream, center=(BX, BY_, 0), smooth=True)
for k in range(15):
    a = lerp(A0 + 0.03, A1 - 0.03, k / 14)
    B.sphere_uv(f"bay_collar_scallop_{k}", (BX + math.cos(a) * 2.045, BY_ + math.sin(a) * 2.045, 9.155), (0.15, 0.15, 0.115), cream if k % 2 == 0 else pink, segments=8, rings=5)
dome = B.lathe("bay_lilac_macaron_dome", [(1.90, 9.17), (2.035, 9.22), (2.05, 9.29), (1.99, 9.40), (1.82, 9.62), (1.52, 9.86), (1.12, 10.04), (0.64, 10.15), (0.25, 10.20), (0.0, 10.21)], 40, roof_lilac, center=(BX, BY_, 0), smooth=True, radial_fn=lambda a, j, z: 1 + 0.022 * math.cos(22 * a) + 0.012 * math.cos(7 * a))
# piped dome ribs (meridians) in cream + sugar beads at the crown ring
for ri, deg in enumerate((12, 48, 86, 122, 158)):
    a = math.radians(deg)
    pts = []
    for k in range(11):
        t = k / 10
        z = lerp(9.30, 10.14, t)
        rr = 2.052 * math.sqrt(max(0.0, 1.0 - t ** 1.6)) + 0.045
        pts.append((BX + math.cos(a) * rr, BY_ + math.sin(a) * rr, z))
    B.tube(f"bay_dome_rib_{ri}", pts, [0.050 * (1 - 0.35 * k / 10) for k in range(11)], 7, cream if ri % 2 == 0 else pink, smooth=True)
# vertical piped side return at the bay's left cap
for s, a in ((0, A0), (1, A1)):
    xx, yy = BX + math.cos(a) * 2.035, BY_ + math.sin(a) * 2.035
    B.box(f"bay_cap_pilaster_{s}", (xx, yy, 6.72), (0.22, 0.22, 4.75), cream, bevel=0.06, segments=2)
    for k in range(4):
        C.rosette(f"bay_cap_rosette_{s}_{k}", (xx, yy + 0.12, 5.1 + k * 1.08), 0.095, pink if (k + s) % 2 else mint, gold, petals=6, normal=(0, 1, 0))

# ===========================================================================
# 6. MAIN LILAC ROOF, SCALLOPED PARAPET, RIDGE PIPES, CHIMNEY VENT
# ===========================================================================
B.set_collection("06_Roof")
roof, rzz = C.roof_xridge("lilac_cloud_roof", -3.66, 3.66, ROOF_YC, ROOF_HD, EAVE_Z, ROOF_RISE, roof_lilac, p=2.3, q=1.0, thick=0.18, nx=10, ny=30, smooth=True)
# curved gable-end infill walls close the ends of the lilac roof shell
for s in (-1, 1):
    gpts = [(-ROOF_HD + 0.02, 8.14), (ROOF_HD - 0.02, 8.14)] + [(ROOF_YC + ROOF_HD - 0.02 - (2 * ROOF_HD - 0.04) * k / 24, rzz(ROOF_YC + ROOF_HD - 0.02 - (2 * ROOF_HD - 0.04) * k / 24) - 0.085) for k in range(25)]
    B.extrude_poly(f"main_gable_end_wall_{s}", gpts, TH, shell_cream, origin=(s * RX, ROOF_YC, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.02)
    # little piped oculus high in each gable end
    B.tube(f"gable_end_oculus_rim_{s}", [(s * (RX + 0.055), ROOF_YC + math.cos(TAU * k / 16) * 0.36, 8.78 + math.sin(TAU * k / 16) * 0.36) for k in range(16)], 0.058, 6, pink, smooth=True, closed=True)
    B.extrude_poly(f"gable_end_oculus_glass_{s}", [(math.cos(TAU * k / 16) * 0.33, math.sin(TAU * k / 16) * 0.33) for k in range(16)], 0.05, glass_rose, origin=(s * (RX + 0.025), ROOF_YC, 8.78), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.012)
# eave, ridge and horizontal sugar piping
for s in (-1, 1):
    yy = ROOF_YC + s * (ROOF_HD - 0.02)
    B.tube(f"roof_eave_rope_{s}", [(lerp(-3.62, 3.62, k / 20), yy, rzz(yy) + 0.045) for k in range(21)], 0.070, 8, cream, smooth=True)
B.tube("roof_ridge_rope", [(lerp(-3.62, 3.62, k / 20), ROOF_YC, rzz(ROOF_YC) + 0.06) for k in range(21)], 0.088, 8, cream, smooth=True)
for k in range(11):
    xx = -3.25 + k * 0.65
    C.gumdrop(f"roof_ridge_bead_{k}", (xx, ROOF_YC, rzz(ROOF_YC) + 0.105), 0.085, pink if k % 2 else mint, tall=0.95)
for s in (-1, 1):
    for ri, tt in enumerate((0.32, 0.58)):
        yy = ROOF_YC + s * ROOF_HD * tt
        B.tube(f"roof_ribbon_{s}_{ri}", [(lerp(-3.56, 3.56, k / 16), yy, rzz(yy) + 0.032) for k in range(17)], 0.040, 6, mint if ri == 0 else pink, smooth=True)
# scalloped icing cresting puffs along the exposed stretches of the front eave
for k, xx in enumerate((-3.30, -2.64, -1.98, -1.32, -0.70, 3.30)):
    B.sphere_uv(f"roof_parapet_puff_{k}", (xx, 3.345, 8.455), (0.205, 0.12, 0.150), cream if k % 2 == 0 else pink, segments=9, rings=6)
    B.sphere_uv(f"roof_parapet_jewel_{k}", (xx, 3.445, 8.505), (0.070, 0.050, 0.070), gold if k % 2 == 0 else mint, segments=8, rings=5)
# round sugar drops along side eaves
for s in (-1, 1):
    for k in range(10):
        yy = -3.05 + k * 0.66
        B.sphere_uv(f"roof_side_parapet_drop_{s}_{k}", (s * 3.665, yy, 8.41), (0.105, 0.16, 0.145), cream if k % 2 else pink, segments=8, rings=5)
# roof-vent chimney with cream stack, chocolate bands and little spire cap
CHX, CHY = -2.55, -1.45
zc = rzz(CHY)
zc = EAVE_Z + ROOF_RISE * max(0.0, 1.0 - (abs(CHY - ROOF_YC) / ROOF_HD) ** 2.3)
B.box("vent_chimney_shaft", (CHX, CHY, (zc - 0.35 + 10.42) / 2), (0.62, 0.58, 10.42 - (zc - 0.35)), shell_cream, bevel=0.06, segments=2)
for k in range(4):
    B.box(f"vent_chimney_band_{k}", (CHX, CHY, zc + 0.04 + k * 0.24), (0.68, 0.64, 0.06), choco, bevel=0.02)
B.lathe("vent_chimney_crown", [(0.0, 0.0), (0.47, 0.0), (0.50, 0.06), (0.36, 0.13), (0.30, 0.22), (0.36, 0.29), (0.27, 0.37), (0.12, 0.43), (0.0, 0.45)], 16, pink, center=(CHX, CHY, 10.42), smooth=True, radial_fn=lambda a, j, z: 1 + 0.06 * math.cos(8 * a))
B.sphere_uv("vent_chimney_orb", (CHX, CHY, 10.99), (0.15, 0.15, 0.15), gold, segments=10, rings=6)
for k in range(6):
    a = TAU * k / 6
    B.crystal(f"vent_chimney_star_{k}", (CHX + math.cos(a) * 0.15, CHY + math.sin(a) * 0.15, 10.99), (math.cos(a), math.sin(a), 0.05), 0.23 if k % 2 == 0 else 0.16, 0.05, 5, gold, seed=5200 + k, twist=0.2, rough=0.10)

# ===========================================================================
# 7. DOME SPIRE FINIAL (sugar swirl, gilded orb and star)
# ===========================================================================
B.set_collection("07_Finial")
FZ = 10.16
B.lathe("finial_pedestal", [(0.0, 0.0), (0.37, 0.0), (0.40, 0.06), (0.29, 0.11), (0.22, 0.19), (0.19, 0.34), (0.27, 0.39), (0.23, 0.44), (0.15, 0.48), (0.0, 0.48)], 18, cream, center=(BX, BY_, FZ), smooth=True)
C.sugar_peak("finial_whipped_spire", (BX, BY_, FZ + 0.46), 0.275, 0.72, pink, twist=3.1, segs=14, levels=11)
# second rope winding around the spire for a piped read
pts = []
for k in range(38):
    t = k / 37
    rr = 0.265 * (1 - t) ** 0.72 + 0.028
    a = t * TAU * 2.0 + 0.6
    pts.append((BX + math.cos(a) * rr, BY_ + math.sin(a) * rr, FZ + 0.48 + 0.69 * t))
B.tube("finial_spire_rope", pts, [0.050 * (1 - 0.38 * k / 37) for k in range(38)], 7, mint, smooth=True)
STARZ = FZ + 1.24
B.sphere_uv("finial_gold_orb", (BX, BY_, STARZ - 0.10), (0.19, 0.19, 0.19), gold, segments=14, rings=9)
for k in range(8):
    a = TAU * k / 8
    rx, rz = 0.19, 0.50 if k % 2 == 0 else 0.39
    B.crystal(f"finial_star_ray_{k}", (BX + math.cos(a) * rx, BY_, STARZ - 0.10 + math.sin(a) * rx), (math.cos(a), 0, math.sin(a)), rz, 0.062, 5, gold if k % 2 == 0 else cream, seed=5300 + k, twist=0.2, rough=0.12)
B.lathe("finial_tip_needle", [(0.055, 0.0), (0.038, 0.11), (0.015, 0.23), (0.0, 0.32)], 9, gold, center=(BX, BY_, STARZ + 0.40), smooth=True)

# ===========================================================================
# 8. HANGING MUSIC-NOTE PLAQUE
# ===========================================================================
B.set_collection("08_Signage")
SGX, SGZ, WALLY, REACH = -0.53, 7.96, 3.42, 1.0
arm_x, arm_y = C.sign_arm("music_sign_bracket", SGX, WALLY, SGZ, REACH, gold, scroll=True, finial_mat=pink, finial=True)
bc = (SGX, arm_y + 0.01, SGZ - 0.64)
R_SIGN = 0.455
plq = []
for k in range(44):
    a = TAU * k / 44
    rr = R_SIGN * (1.0 + 0.035 * math.cos(10 * a))
    plq.append((math.cos(a) * rr, math.sin(a) * rr))
B.extrude_poly("music_sign_board", plq, 0.11, pink, origin=bc, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035, segments=1)
B.tube("music_sign_border", [(bc[0] + u * 0.95, bc[1] + 0.075, bc[2] + v * 0.95) for u, v in plq], 0.042, 7, cream, smooth=True, closed=True)
# paired quaver notes built from flattened beads, stems and a beam
n1 = (bc[0] - 0.16, bc[1] + 0.095, bc[2] + 0.06)
n2 = (bc[0] + 0.15, bc[1] + 0.095, bc[2] + 0.145)
for k, (p, mat) in enumerate(((n1, gold), (n2, gold))):
    B.sphere_uv(f"music_note_head_{k}", p, (0.105, 0.052, 0.078), mat, segments=12, rings=7)
    B.box(f"music_note_stem_{k}", (p[0] + 0.092, p[1], p[2] + 0.185), (0.036, 0.040, 0.38), choco, bevel=0.0, rot=(0, 0.08, 0))
B.beam("music_note_beam", (n1[0] + 0.10, n1[1], n1[2] + 0.34), (n2[0] + 0.10, n2[1], n2[2] + 0.35), 0.075, 0.042, choco, up=(0, 1, 0), bevel=0.012)
C.letters("music_sign_text", "TEA ROOM", (bc[0], bc[1] + 0.085, bc[2] - 0.245), 0.125, dark, extrude=0.018, target=700)
for s in (-1, 1):
    C.chain(f"music_sign_chain_{s}", (SGX + s * 0.30, arm_y, SGZ - 0.015), (bc[0] + s * 0.30, bc[1], bc[2] + 0.35), gold, r=0.020, links=3)

# ===========================================================================
# 9. EXPORT, SAVE, RENDER
# ===========================================================================
views = [
    {"name": "hero", "pos": (12.8, 19.5, 8.8), "target": (0.0, 0.2, 5.6), "lens": 43, "samples": 36},
    {"name": "porch_detail", "pos": (-4.2, 11.2, 4.2), "target": (-1.4, 3.2, 3.3), "lens": 40, "samples": 36},
    {"name": "dome_detail", "pos": (10.6, 12.6, 12.2), "target": (1.3, 1.0, 9.2), "lens": 46, "samples": 32},
]
C.finish(NAME, views, ground_color=(0.25, 0.25, 0.20), sun_color=(1.0, 0.86, 0.70), sky=(0.50, 0.60, 0.76), sun_energy=3.2, exposure=0.10, ground_z=-0.10)
