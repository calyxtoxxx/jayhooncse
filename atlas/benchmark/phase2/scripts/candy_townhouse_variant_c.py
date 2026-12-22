"""Phase2_CandyTownhouseC - Licorice Apothecary / Candy Lab.

A crooked, twice-jettied apothecary: cocoa-biscuit ground floor with fluted
candy-cane corner posts, a potion bay behind bowed glazing, a leaning wafer
second storey carrying a glazed display bay with jars on shelves, a further
jettied top storey under a steep blueberry-lilac frosting gable roof crested
with candy corns and sugar sprinkles.  Hanging flask plaque, crooked chimney
and a small striped door canopy complete it.  +Y is front, Z=0 city floor.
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

NAME = "Phase2_CandyTownhouseC"
ROOT = B.reset(NAME, seed=6103)
B.set_collection("01_Platform")

# ---------------------------------------------------------------------------
# Materials: 4 derived candy PBR sets + 14 flats = 18 (limit 18)
# ---------------------------------------------------------------------------
cocoa = C.pbr("ct_c_cocoa_biscuit", "ct_cocoa", rough=0.74, normal_strength=0.9, uv_tile=1.8)
wafer = C.pbr("ct_c_wafer_wall", "ct_wafer", rough=0.72, normal_strength=0.9, uv_tile=2.0)
lilac_roof = C.pbr("ct_c_blueberry_frosting", "ct_lilac", rough=0.44, normal_strength=0.55, uv_tile=1.5)
mint_pbr = C.pbr("ct_c_mint_frosting", "ct_mint", rough=0.46, normal_strength=0.55, uv_tile=1.3)
cream = C.flat("ct_c_vanilla_cream", (0.96, 0.90, 0.76), rough=0.46)
dark = C.flat("ct_c_licorice_dark", (0.11, 0.055, 0.050), rough=0.36)
glass_shop = C.flat("ct_c_lab_glass", (0.76, 0.95, 0.94), rough=0.06, alpha=0.20, double_sided=True)
glass_warm = C.flat("ct_c_warm_window", (1.0, 0.72, 0.36), rough=0.18, emit_color=(1.0, 0.52, 0.20), emit_strength=0.55)
glass_green = C.flat("ct_c_potion_green", (0.42, 0.86, 0.42), rough=0.18, emit_color=(0.25, 0.85, 0.32), emit_strength=0.50)
pink = C.flat("ct_c_strawberry_icing", (0.93, 0.46, 0.60), rough=0.40)
lilac = C.flat("ct_c_lilac_icing", (0.68, 0.55, 0.88), rough=0.42)
yellow = C.flat("ct_c_candy_corn_yellow", (0.98, 0.76, 0.20), rough=0.38)
orange = C.flat("ct_c_candy_corn_orange", (0.97, 0.44, 0.10), rough=0.38)
red = C.flat("ct_c_peppermint_red", (0.82, 0.12, 0.18), rough=0.30)
brass = C.flat("ct_c_brass", (0.76, 0.52, 0.19), rough=0.26, metal=0.85)
gold = C.flat("ct_c_gold_leaf", (0.92, 0.65, 0.24), rough=0.28, metal=0.80)
leaf = C.flat("ct_c_mint_leaf", (0.16, 0.48, 0.29), rough=0.60)

# ---------------------------------------------------------------------------
# Dimensions and crooked-storey transforms
# ---------------------------------------------------------------------------
PLZ = 0.30
RX, FY, BY, TH = 3.35, 2.80, -2.95, 0.28
GF0, GF1 = PLZ, 3.72
S2_RX, S2_FY, S2_BY, S2_Z0, S2_Z1 = 3.40, 3.27, -2.95, 3.72, 7.02
S3_RX, S3_FY, S3_BY, S3_Z0, S3_Z1 = 3.30, 3.56, -3.02, 7.00, 9.34
ROOF_EAVE, ROOF_RISE, ROOF_HW = 9.34, 2.30, 3.46
ROOF_Y0, ROOF_Y1 = -3.22, 3.94
M2 = Matrix.Translation(Vector((0.10, 0.0, 0.0))) @ C.pivot_rot((0.0, -0.05, S2_Z0), (0.0, 0.036, -0.022))
M3 = Matrix.Translation(Vector((-0.12, 0.0, 0.0))) @ C.pivot_rot((0.0, 0.0, S3_Z0), (0.0, -0.045, 0.035))

def roof_zs_local(x):
    return ROOF_EAVE + ROOF_RISE * max(0.0, 1.0 - min(1.0, abs(x) / ROOF_HW) ** 1.5)

# ===========================================================================
# 1. PLINTH, STEPS AND LAB SIGN FASCIA
# ===========================================================================
B.set_collection("01_Platform")
B.box("plinth_licorice_foot", (0, -0.08, -0.08), (7.46, 6.66, 0.38), dark, bevel=0.11, segments=2)
B.box("plinth_wafer_mid", (0, -0.08, 0.13), (7.22, 6.42, 0.30), cocoa, bevel=0.10, segments=3)
B.box("plinth_mint_welt", (0, -0.08, 0.04), (7.34, 6.54, 0.11), mint_pbr, bevel=0.05, segments=2)
B.box("plinth_cream_deck", (0, -0.08, 0.292), (6.96, 6.16, 0.035), cream, bevel=0.03)
for k, xx in enumerate([-3.38 + i * 0.4225 for i in range(17)]):
    C.gumdrop(f"plinth_kiss_front_{k}", (xx, 3.19, 0.29), 0.098, mint_pbr if k % 2 == 0 else pink, tall=0.95)
for s in (-1, 1):
    for k, yy in enumerate([-2.95 + i * 0.47 for i in range(13)]):
        C.gumdrop(f"plinth_kiss_side_{s}_{k}", (s * 3.52, yy, 0.29), 0.092, cream if k % 2 else pink, tall=0.95)
DX = 1.07
for k, (ww, dd, yy, zz, mat) in enumerate([(1.62, 0.48, 3.40, 0.255, cream), (1.84, 0.40, 3.66, 0.175, cocoa), (2.04, 0.32, 3.89, 0.092, mint_pbr)]):
    B.box(f"door_step_{k}", (DX, yy, zz), (ww, dd, 0.16), mat, bevel=0.055, segments=2)

# ===========================================================================
# 2. GROUND STOREY: COCOA WALLS WITH REAL OPENINGS, LAB DISPLAY BAY
# ===========================================================================
B.set_collection("02_Ground_Storey")
WIN = (-2.54, -0.46, 1.10, 3.06)
DOOR = (0.43, 1.71, 0.50, 3.44)
C.wall_x("gf_front_wall", -RX, RX, FY, TH, GF0, GF1, [WIN, DOOR], cocoa)
C.wall_x("gf_back_wall", -RX, RX, BY, TH, GF0, GF1, [(-0.62, 0.62, 1.30, 2.88)], cocoa)
C.wall_y("gf_right_wall", RX, TH, BY, FY, GF0, GF1, [(-1.05, -0.05, 1.28, 2.86)], cocoa)
C.wall_y("gf_left_wall", -RX, TH, BY, FY, GF0, GF1, [(-0.70, 0.42, 1.28, 2.86)], cocoa)
B.box("gf_floor_slab", (0, -0.07, GF0 + 0.03), (6.75, 5.85, 0.09), dark, bevel=0.02)
# cocoa-ribbed base rail and top beam carrying the first jetty
B.box("gf_base_front", (0, FY + 0.17, 0.55), (6.85, 0.08, 0.34), dark, bevel=0.03)
for s in (-1, 1):
    B.box(f"gf_base_side_{s}", (s * (RX + 0.17), -0.07, 0.55), (0.08, 5.65, 0.34), dark, bevel=0.03)
B.box("gf_top_beam", (0, FY + 0.02, 3.55), (6.95, 0.38, 0.32), cocoa, bevel=0.065, segments=2)
B.box("gf_top_beam_cream", (0, FY + 0.216, 3.47), (6.82, 0.035, 0.055), cream, bevel=0.018)
for k in range(19):
    xx = -3.22 + k * 0.358
    B.sphere_uv(f"gf_beam_bead_{k}", (xx, FY + 0.225, 3.47), (0.052, 0.045, 0.052), mint_pbr if k % 2 else pink, segments=8, rings=5)
# cream shop fascia plaque with gold lettering right of the bay brackets
B.box("shop_fascia_plaque", (1.64, FY + 0.222, 3.58), (2.46, 0.06, 0.215), cream, bevel=0.035, segments=2)
for s in (-1, 1):
    C.rosette(f"shop_fascia_rosette_{s}", (1.64 + s * 1.13, FY + 0.265, 3.58), 0.078, pink if s < 0 else mint_pbr, gold, petals=6, normal=(0, 1, 0))
C.letters("shop_fascia_text", "LICORICE APOTHECARY", (1.64, FY + 0.262, 3.585), 0.155, dark, extrude=0.022, target=1550)

# --- fluted candy-cane corner posts (4) ------------------------------------
def candy_cane_post(name, x, y, z0, z1):
    r = 0.175
    B.box(f"{name}_foot", (x, y, z0 + 0.055), (0.50, 0.50, 0.11), cream, bevel=0.035, segments=2)
    B.lathe(f"{name}_base", [(0.0, 0.0), (0.25, 0.0), (0.275, 0.055), (0.22, 0.11), (r, 0.16), (0.0, 0.16)], 14, cream, center=(x, y, z0 + 0.11), smooth=True)
    h = z1 - z0 - 0.44
    prof = [(0.0, 0.0), (r * 0.92, 0.0), (r, h * 0.04), (r, h * 0.5), (r, h * 0.96), (r * 0.92, h), (0.0, h)]
    B.lathe(f"{name}_fluted_shaft", prof, 14, cream, center=(x, y, z0 + 0.24), radial_fn=lambda a, j, z: 1 + 0.075 * math.cos(9 * a), smooth=True)
    for k, phase in enumerate((0.0, PI)):
        pts = []
        for j in range(35):
            t = j / 34
            a = phase + t * TAU * 2.1
            rr = r * 1.035
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z0 + 0.30 + t * (h - 0.12)))
        B.tube(f"{name}_cane_spiral_{k}", pts, 0.044, 6, red, smooth=True)
    B.lathe(f"{name}_cap", [(0.0, 0.0), (0.20, 0.0), (0.235, 0.06), (0.18, 0.13), (0.10, 0.16), (0.0, 0.16)], 14, mint_pbr, center=(x, y, z1 - 0.19), smooth=True)

for pi, (sx, yy) in enumerate([(-1, 1), (1, 1), (-1, -1), (1, -1)]):
    candy_cane_post(f"cane_post_{pi}", sx * (RX + 0.04), FY + 0.04 if yy > 0 else BY - 0.04, PLZ, GF1 + 0.04)

# --- lab window: punched opening, glazing, potion interior ----------------
B.set_collection("03_Lab_Interior")
wc = (WIN[0] + WIN[1]) / 2
C.opening_window("lab_window", (wc, FY, WIN[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0), WIN[1] - WIN[0], WIN[3] - WIN[2], TH,
                 frame_mat=cream, glass_mat=glass_shop, mull_mat=mint_pbr, wall_mat=cocoa, arch=None, n_v=2, n_h=1,
                 frame_r=0.065, trim_mat=mint_pbr, trim_r=0.055, sill_mat=cocoa, sill_w=2.36, glass_n=0.06)
# small pointed finials on the three vertical mullions
for k, xx in enumerate((WIN[0] + (WIN[1] - WIN[0]) * 0.333, WIN[0] + (WIN[1] - WIN[0]) * 0.667, WIN[0], WIN[1])):
    B.sphere_uv(f"lab_window_mullion_bud_{k}", (xx, FY + 0.16, WIN[2] + 0.10), (0.068, 0.06, 0.085), pink if k % 2 else cream, segments=8, rings=5)
# interior side linings and warm back panel
for s in (-1, 1):
    B.box(f"lab_bay_lining_{s}", (wc + s * ((WIN[1] - WIN[0]) / 2 - 0.025), 2.25, 2.06), (0.05, 1.00, 2.00), cream, bevel=0.015)
B.box("lab_bay_floor", (wc, 2.25, WIN[2] + 0.015), (WIN[1] - WIN[0] + 0.04, 1.05, 0.06), dark, bevel=0.02)
B.box("lab_bay_backglow", (wc, 1.78, 2.08), (WIN[1] - WIN[0] - 0.06, 0.08, 1.98), glass_warm, bevel=0.0)
B.box("lab_bay_lamp_strip", (wc, 2.42, WIN[3] - 0.13), (WIN[1] - WIN[0] - 0.20, 0.08, 0.045), glass_warm, bevel=0.015)
# dark shelves and potion jars / flasks
for k, zz in enumerate((1.16, 1.62, 2.08, 2.54)):
    B.box(f"lab_shelf_{k}", (wc, 2.03, zz), (WIN[1] - WIN[0] - 0.10, 0.44, 0.055), dark if k % 2 == 0 else cocoa, bevel=0.018)
B.box("lab_counter", (wc, 2.52, WIN[2] + 0.085), (WIN[1] - WIN[0] - 0.12, 0.30, 0.075), cocoa, bevel=0.03, segments=2)

def potion_jar(name, pos, r=.085, h=.28, fill=None, lid=None, fill_frac=0.68):
    x, y, z = pos
    fill = fill or glass_green
    lid = lid or brass
    B.lathe(name + "_glass", [(0.0, 0.0), (r * 0.90, 0.0), (r, 0.035), (r, h * 0.74), (r * 1.04, h * 0.80), (r * 1.04, h * 0.92), (r * 0.78, h * 0.96), (0.0, h * 0.96)], 12, glass_shop, center=(x, y, z), smooth=True)
    B.lathe(name + "_potion", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, h * fill_frac), (r * 0.70, h * fill_frac + 0.014), (0.0, h * fill_frac + 0.02)], 12, fill, center=(x, y, z + 0.012), smooth=True)
    B.lathe(name + "_cork", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, 0.045), (r * 0.65, 0.07), (0.0, 0.072)], 12, lid, center=(x, y, z + h * 0.955), smooth=True)

def potion_flask(name, pos, r=.13, fill=None):
    x, y, z = pos
    fill = fill or glass_green
    prof = [(0.0, 0.0), (r * 0.62, 0.0), (r * 0.96, r * 0.22), (r, r * 0.55), (r * 0.80, r * 0.92), (r * 0.34, r * 1.16), (r * 0.25, r * 1.48), (r * 0.34, r * 1.58), (r * 0.34, r * 1.68), (0.0, r * 1.68)]
    B.lathe(name + "_glass", prof, 12, glass_shop, center=(x, y, z), smooth=True)
    fprof = [(0.0, 0.0), (r * 0.58, 0.0), (r * 0.88, r * 0.22), (r * 0.90, r * 0.58), (r * 0.70, r * 0.86), (r * 0.30, r * 1.10), (r * 0.22, r * 1.40), (0.0, r * 1.40)]
    B.lathe(name + "_potion", fprof, 12, fill, center=(x, y, z + r * 0.04), smooth=True)
    for k, (dx, dz, rr0) in enumerate(((-0.04, 0.36, 0.030), (0.045, 0.52, 0.022), (-0.015, 0.68, 0.018))):
        B.sphere_uv(f"{name}_bubble_{k}", (x + dx * r / .13, y - 0.01, z + dz * r / .13), (rr0, rr0, rr0), fill, segments=8, rings=5)

JAR_FILLS = [glass_green, yellow, orange, pink, lilac, mint_pbr]
rr = random.Random(6131)
for row, zz in enumerate((1.19, 1.65, 2.11, 2.57)):
    n = 5 if row < 3 else 4
    for j in range(n):
        jx = WIN[0] + 0.22 + (WIN[1] - WIN[0] - 0.44) * (j / (n - 1)) if n > 1 else wc
        jy = 2.07 + (0.03 if j % 2 else -0.01)
        jr = rr.uniform(0.070, 0.098)
        jh = rr.uniform(0.22, 0.33)
        if row == 1 and j in (1, 3):
            potion_flask(f"lab_flask_{row}_{j}", (jx, jy - 0.02, zz + 0.030), r=0.115, fill=JAR_FILLS[j % len(JAR_FILLS)])
        else:
            potion_jar(f"lab_jar_{row}_{j}", (jx, jy, zz + 0.030), r=jr, h=jh, fill=JAR_FILLS[(j + row) % len(JAR_FILLS)], lid=brass if (j + row) % 2 else dark)
# hero flask and stacked sweet jars on the counter in the foreground
potion_flask("lab_hero_flask", (wc - 0.55, 2.54, WIN[2] + 0.135), r=0.145, fill=glass_green)
potion_jar("lab_counter_jar_a", (wc + 0.15, 2.55, WIN[2] + 0.125), r=0.10, h=0.32, fill=pink, lid=brass)
potion_jar("lab_counter_jar_b", (wc + 0.46, 2.53, WIN[2] + 0.125), r=0.085, h=0.27, fill=yellow, lid=brass)
B.box("lab_ledger", (wc + 0.87, 2.53, WIN[2] + 0.15), (0.24, 0.20, 0.045), red, bevel=0.015, rot=(0, 0, 0.15))

# --- apothecary door: mint leaf with real panels, glazed oculus, fanlight --
B.set_collection("04_Door")
dcx = (DOOR[0] + DOOR[1]) / 2
DW, DZ0, DH = 1.08, 0.56, 2.30
for s in (-1, 1):
    B.box(f"door_reveal_side_{s}", (dcx + s * (DW / 2 + 0.055), FY, 1.97), (0.11, 0.42, 2.94), cocoa, bevel=0.03)
B.box("door_reveal_head", (dcx, FY, DOOR[3] - 0.055), (DW + 0.22, 0.42, 0.11), cocoa, bevel=0.03)
B.box("door_leaf", (dcx, FY + 0.005, DZ0 + DH / 2), (DW, 0.15, DH), mint_pbr, bevel=0.045, segments=2)
# lower carved panels (two columns x two rows)
for row, (pz, ph) in enumerate(((DZ0 + 0.34, 0.46), (DZ0 + 0.93, 0.48))):
    for col, px in enumerate((dcx - 0.245, dcx + 0.245)):
        B.box(f"door_panel_{row}_{col}", (px, FY + 0.092, pz), (0.365, 0.05, ph), cream, bevel=0.07, segments=2)
        B.box(f"door_panel_inset_{row}_{col}", (px, FY + 0.122, pz), (0.245, 0.035, ph - 0.14), cocoa if (row + col) % 2 == 0 else mint_pbr, bevel=0.06, segments=2)
# oculus in the door head with colored potion glass
oc = [(math.cos(TAU * k / 24) * 0.30, math.sin(TAU * k / 24) * 0.30) for k in range(24)]
B.extrude_poly("door_oculus_glass", oc, 0.045, glass_green, origin=(dcx, FY + 0.092, DZ0 + 1.72), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
ring = [(dcx + math.cos(TAU * k / 20) * 0.33, FY + 0.12, DZ0 + 1.72 + math.sin(TAU * k / 20) * 0.33) for k in range(20)]
B.tube("door_oculus_frame", ring, 0.052, 7, cream, smooth=True, closed=True)
for k in range(2):
    a = k * PI / 2
    B.beam(f"door_oculus_bar_{k}", (dcx - math.cos(a) * 0.29, FY + 0.132, DZ0 + 1.72 - math.sin(a) * 0.29), (dcx + math.cos(a) * 0.29, FY + 0.132, DZ0 + 1.72 + math.sin(a) * 0.29), 0.034, 0.038, brass, up=(0, 1, 0), bevel=0.008)
# pointed fanlight above the door leaf
fan_poly = [(-0.46, 0.0), (0.46, 0.0), (0.32, 0.22), (0.0, 0.44), (-0.32, 0.22)]
B.extrude_poly("door_fanlight_glass", fan_poly, 0.045, glass_warm, origin=(dcx, FY + 0.055, DZ0 + DH + 0.055), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
fan_pts = [(dcx - 0.51, FY + 0.085, DZ0 + DH + 0.045), (dcx - 0.36, FY + 0.085, DZ0 + DH + 0.29), (dcx, FY + 0.085, DZ0 + DH + 0.54), (dcx + 0.36, FY + 0.085, DZ0 + DH + 0.29), (dcx + 0.51, FY + 0.085, DZ0 + DH + 0.045)]
B.tube("door_fanlight_piping", fan_pts, 0.062, 8, mint_pbr, smooth=True)
B.tube("door_fanlight_mullion", [(dcx, FY + 0.09, DZ0 + DH + 0.055), (dcx, FY + 0.09, DZ0 + DH + 0.44)], 0.028, 6, brass, smooth=True)
# hardware
B.box("door_kickplate", (dcx, FY + 0.092, DZ0 + 0.11), (DW - 0.10, 0.06, 0.15), brass, bevel=0.028, segments=2)
B.sphere_uv("door_knob_boss", (dcx + 0.36, FY + 0.09, DZ0 + 1.46), (0.082, 0.04, 0.082), brass, segments=12, rings=7)
B.ring_torus("door_knob_ring", (dcx + 0.36, FY + 0.15, DZ0 + 1.39), 0.082, 0.022, brass, segments=16, sides=7, axis="Y")
for s in (-1, 1):
    for k, zz in enumerate((DZ0 + 0.28, DZ0 + 1.05, DZ0 + 1.86)):
        B.box(f"door_hinge_{s}_{k}", (dcx + s * (DW / 2 - 0.03), FY + 0.088, zz), (0.095, 0.045, 0.19), brass, bevel=0.022)
# piped surround around door opening in pink + cream beads
B.tube("door_piped_arch_outer", [(dcx - 0.68, FY + 0.20, 0.54), (dcx - 0.68, FY + 0.20, 2.92), (dcx - 0.52, FY + 0.20, 3.31), (dcx, FY + 0.20, 3.60), (dcx + 0.52, FY + 0.20, 3.31), (dcx + 0.68, FY + 0.20, 2.92), (dcx + 0.68, FY + 0.20, 0.54)], 0.060, 8, pink, smooth=True)
# (door arch apex left clean so the fascia lettering reads unbroken above it)

# side and back windows of the ground storey
def swin(name, origin, U, N, w, h, gm, tm):
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=gm, mull_mat=dark, wall_mat=cocoa,
                     arch="round", n_v=1, n_h=1, frame_r=0.052, trim_mat=tm, trim_r=0.046, sill_mat=cream, sill_w=w + 0.36)
swin("gf_right_win", (RX, -0.55, 1.28), (0, 1, 0), (1, 0, 0), 1.00, 1.58, glass_warm, mint_pbr)
swin("gf_left_win", (-RX, -0.14, 1.28), (0, -1, 0), (-1, 0, 0), 1.12, 1.58, glass_green, lilac)
swin("gf_back_win", (0.0, BY, 1.30), (1, 0, 0), (0, -1, 0), 1.24, 1.58, glass_warm, mint_pbr)

# small striped canopy over the apothecary door
B.set_collection("05_Door_Canopy")
C.awning("door_canopy", 0.30, 1.84, FY + 0.17, 3.46, 3.26, 3.03, 4, pink, cream, mint_pbr, cocoa,
         sag=0.050, valance_drop=0.21, ribs=True, scroll_xs=[DX - 0.70, DX + 0.70], scroll_mat=dark, wall_y=FY + 0.25)

# ===========================================================================
# 3. FIRST JETTY: CORBELS AND CROOKED SECOND STOREY
# ===========================================================================
B.set_collection("06_Jetty_Corbels")
for bi, (bx, by) in enumerate([(-2.95, FY + 0.20), (-1.45, FY + 0.20), (0.05, FY + 0.20), (3.05, BY - 0.20)]):
    sy = 1 if by > 0 else -1
    pts = [(bx, by, 3.38), (bx, by + sy * 0.14, 3.30), (bx, by + sy * 0.38, 3.36), (bx, by + sy * 0.60, 3.52), (bx, by + sy * 0.52, 3.66), (bx, by + sy * 0.38, 3.60)]
    B.tube(f"jetty_corbel_{bi}", pts, [0.070, 0.066, 0.060, 0.054, 0.048, 0.040], 8, dark, smooth=True)
    B.box(f"jetty_corbel_plate_{bi}", (bx, by - sy * 0.03, 3.52), (0.14, 0.08, 0.34), dark, bevel=0.03)

B.set_collection("07_Second_Storey")
snap2 = C.snapshot()
S2_Y0, S2_YB = S2_Z0, S2_Z1
# jetty floor and mouldings
B.box("s2_jetty_slab", (0, (S2_FY + S2_BY) / 2, S2_Z0 + 0.075), (7.10, S2_FY - S2_BY + 0.18, 0.20), cocoa, bevel=0.055, segments=2)
B.box("s2_jetty_cream_lip", (0, (S2_FY + S2_BY) / 2, S2_Z0 + 0.018), (7.14, S2_FY - S2_BY + 0.22, 0.075), cream, bevel=0.03)
# walls with punched openings
BAY_OPEN = (-2.80, -0.10, 4.40, 6.16)
S2W1 = (0.36, 1.42, 4.62, 6.17)
S2W2 = (1.90, 2.76, 4.62, 6.00)
C.wall_x("s2_front_wall", -S2_RX, S2_RX, S2_FY, TH, S2_Z0 + 0.16, S2_Z1, [BAY_OPEN, S2W1, S2W2], wafer)
C.wall_x("s2_back_wall", -S2_RX, S2_RX, S2_BY, TH, S2_Z0 + 0.16, S2_Z1, [(-0.58, 0.58, 4.64, 6.08)], wafer)
C.wall_y("s2_right_wall", S2_RX, TH, S2_BY, S2_FY, S2_Z0 + 0.16, S2_Z1, [(-0.78, 0.34, 4.62, 6.06)], wafer)
C.wall_y("s2_left_wall", -S2_RX, TH, S2_BY, S2_FY, S2_Z0 + 0.16, S2_Z1, [(-0.86, 0.26, 4.62, 6.06)], wafer)
B.box("s2_belt_cream", (0, (S2_FY + S2_BY) / 2, S2_Z1 - 0.07), (6.98, S2_FY - S2_BY + 0.10, 0.22), cream, bevel=0.075, segments=2)
B.box("s2_belt_cocoa", (0, (S2_FY + S2_BY) / 2, S2_Z1 - 0.21), (6.90, S2_FY - S2_BY + 0.04, 0.09), cocoa, bevel=0.035)
# corner licorice pilasters and applied half-timber ribs
for s in (-1, 1):
    for yy in (S2_BY, S2_FY):
        B.box(f"s2_corner_post_{s}_{yy}", (s * S2_RX, yy, (S2_Z0 + S2_Z1) / 2 + 0.10), (0.26, 0.28, S2_Z1 - S2_Z0 - 0.14), cocoa, bevel=0.06, segments=2)
    B.box(f"s2_side_rail_{s}", (s * (S2_RX + 0.155), (S2_FY + S2_BY) / 2, 4.30), (0.07, S2_FY - S2_BY - 0.20, 0.16), cocoa, bevel=0.03)
# S2 windows right of the glazed bay
for i, ((lo, hi, zlo, zhi), gm, tm) in enumerate(((S2W1, glass_warm, mint_pbr), (S2W2, glass_green, pink))):
    xc = (lo + hi) / 2
    C.opening_window(f"s2_window_{i}", (xc, S2_FY, zlo), (1, 0, 0), (0, 0, 1), (0, 1, 0), hi - lo, zhi - zlo, TH,
                     frame_mat=cream, glass_mat=gm, mull_mat=dark, wall_mat=wafer, arch="round", n_v=1, n_h=1,
                     frame_r=0.046, trim_mat=tm, trim_r=0.043, sill_mat=cream, sill_w=hi - lo + 0.34)
    C.flower_box(f"s2_windowbox_{i}", xc, S2_FY + 0.30, zlo - 0.27, hi - lo + 0.15, 0.30, cocoa, [pink, mint_pbr, lilac, yellow], leaf, n=6, bracket_mat=dark)
# S2 side and back windows
def s2_swin(name, origin, U, N, w, h, gm, tm):
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=gm, mull_mat=dark, wall_mat=wafer,
                     arch="round", n_v=1, n_h=1, frame_r=0.046, trim_mat=tm, trim_r=0.043, sill_mat=cream, sill_w=w + 0.34)
s2_swin("s2_right_win", (S2_RX, -0.22, 4.62), (0, 1, 0), (1, 0, 0), 1.10, 1.44, glass_warm, lilac)
s2_swin("s2_left_win", (-S2_RX, -0.30, 4.62), (0, -1, 0), (-1, 0, 0), 1.10, 1.44, glass_warm, mint_pbr)
s2_swin("s2_back_win", (0.0, S2_BY, 4.64), (1, 0, 0), (0, -1, 0), 1.14, 1.44, glass_green, pink)

# --- glazed display bay of the second storey -------------------------------
B.set_collection("08_Jars_Bay")
BX0, BX1 = -2.45, -0.45          # front glazing span
BXL, BXR = -2.80, -0.10          # wall opening span
BYF = 3.735                     # front glass plane
BYW = S2_FY + TH / 2 - 0.01     # wall face plane
BZ0, BZ1 = 4.40, 6.16
# sill, base skirt, header and projecting hood shelf
B.box("bay_base_sill", ((BXL + BXR) / 2, (BYW + BYF) / 2 - 0.02, BZ0 - 0.05), (BXR - BXL + 0.24, BYF - BYW + 0.34, 0.16), cocoa, bevel=0.05, segments=2)
B.box("bay_sill_cream", ((BXL + BXR) / 2, (BYW + BYF) / 2 + 0.02, BZ0 + 0.035), (BXR - BXL + 0.26, BYF - BYW + 0.34, 0.06), cream, bevel=0.028)
B.box("bay_skirt_front", ((BX0 + BX1) / 2, BYF - 0.01, BZ0 - 0.20), (BX1 - BX0 + 0.20, 0.14, 0.24), wafer, bevel=0.04, segments=2)
B.box("bay_header_beam", ((BXL + BXR) / 2, (BYW + BYF) / 2 + 0.03, BZ1 + 0.07), (BXR - BXL + 0.26, BYF - BYW + 0.40, 0.18), cocoa, bevel=0.05, segments=2)
B.box("bay_hood_ledge", ((BXL + BXR) / 2, (BYW + BYF) / 2 + 0.08, BZ1 + 0.19), (BXR - BXL + 0.34, BYF - BYW + 0.48, 0.09), cream, bevel=0.035)
# corner posts (front pair and wall-side pair)
for k, (px, py) in enumerate(((BX0, BYF), (BX1, BYF), (BXL, BYW), (BXR, BYW))):
    B.box(f"bay_post_{k}", (px, py, (BZ0 + BZ1) / 2), (0.115, 0.115, BZ1 - BZ0), cream, bevel=0.03)
    C.gumdrop(f"bay_post_bud_{k}", (px, py, BZ1 + 0.03), 0.085, mint_pbr if k % 2 else pink, tall=0.95)
# front transparent glazing and mullions
B.box("bay_front_glass", ((BX0 + BX1) / 2, BYF, (BZ0 + BZ1) / 2), (BX1 - BX0, 0.032, BZ1 - BZ0), glass_shop, bevel=0.0)
for k, xx in enumerate((BX0 + (BX1 - BX0) / 3, BX0 + 2 * (BX1 - BX0) / 3)):
    B.box(f"bay_front_mullion_{k}", (xx, BYF + 0.012, (BZ0 + BZ1) / 2), (0.050, 0.065, BZ1 - BZ0), cream, bevel=0.012)
B.box("bay_front_transom", ((BX0 + BX1) / 2, BYF + 0.012, BZ0 + 0.58), (BX1 - BX0, 0.065, 0.050), cream, bevel=0.012)
# angled side glazing
for s, (ax, bx_) in enumerate(((BXL, BX0), (BXR, BX1))):
    U = Vector((bx_ - ax, BYF - BYW, 0.0)).normalized()
    L = math.hypot(bx_ - ax, BYF - BYW)
    N = Vector((U.y, -U.x, 0)) if s == 0 else Vector((-U.y, U.x, 0))
    if N.y < 0:
        N = -N
    O = Vector((ax, BYW, BZ0))
    C.lbox(f"bay_side_glass_{s}", O, U, (0, 0, 1), N, (L / 2, (BZ1 - BZ0) / 2, 0.0), (L - 0.10, BZ1 - BZ0 - 0.04, 0.032), glass_shop)
    C.lbox(f"bay_side_rail_{s}", O, U, (0, 0, 1), N, (L / 2, 0.58, 0.0), (L, 0.050, 0.060), cream, bevel=0.01)
# interior shelves, dark backer, and rows of jars
B.box("bay_inner_back", ((BXL + BXR) / 2, BYW + 0.055, (BZ0 + BZ1) / 2), (BXR - BXL - 0.10, 0.05, BZ1 - BZ0 - 0.06), cocoa, bevel=0.0)
for k, zz in enumerate((4.58, 4.96, 5.34, 5.72)):
    B.box(f"bay_shelf_{k}", ((BXL + BXR) / 2, BYW + 0.24, zz), (BX1 - BX0 + 0.10, 0.32, 0.048), dark if k % 2 == 0 else cocoa, bevel=0.014)
B.box("bay_shelf_lamp", ((BX0 + BX1) / 2, BYF - 0.09, BZ1 - 0.07), (BX1 - BX0 - 0.22, 0.05, 0.035), glass_warm, bevel=0.012)
BAY_JARS = [(4.61, 4, 0.088), (4.99, 4, 0.095), (5.37, 4, 0.080), (5.75, 3, 0.105)]
for row, (zz, n, jr) in enumerate(BAY_JARS):
    for j in range(n):
        jx = lerp(BX0 + 0.26, BX1 - 0.26, j / (n - 1))
        jy = BYW + 0.25 + (0.03 if j % 2 else -0.02)
        if row == 2 and j == 1:
            potion_flask(f"bay_flask_{row}_{j}", (jx, jy, zz + 0.026), r=0.105, fill=glass_green)
        else:
            potion_jar(f"bay_jar_{row}_{j}", (jx, jy, zz + 0.026), r=jr * (1.0 + 0.10 * ((j + row) % 2)), h=0.235 + 0.032 * ((j + row) % 3), fill=[glass_green, yellow, orange, pink, lilac, glass_warm][(j * 2 + row) % 6], lid=brass if (j + row) % 2 else dark)
# piped eyebrows and little cloud hood over the bay
arc_pts = []
for k in range(9):
    xx = lerp(BXL - 0.08, BXR + 0.08, k / 8)
    arc_pts.append((xx, BYF - 0.02, BZ1 + 0.25 + 0.11 * math.sin(PI * k / 8)))
B.tube("bay_hood_piped_edge", arc_pts, 0.052, 7, pink, smooth=True)
for k, (xx, gm) in enumerate([(-2.55, mint_pbr), (-2.18, pink), (-1.80, cream), (-1.42, mint_pbr), (-1.04, pink), (-0.66, cream), (-0.30, mint_pbr)]):
    C.gumdrop(f"bay_hood_candy_{k}", (xx, BYF + 0.05, BZ1 + 0.25 + 0.07 * math.sin(PI * (xx - BXL + 0.08) / (BXR - BXL + 0.16))), 0.088, gm, tall=0.95)
# blueberry frosting eyebrow roof above the bay
C.roof_xridge("bay_eyebrow_roof", BXL - 0.20, BXR + 0.20, 3.36, 0.66, BZ1 + 0.34, 0.42, lilac_roof, p=1.9, q=1.0, thick=0.08, nx=6, ny=16, smooth=True)
for s in (-1, 1):
    B.sphere_uv(f"bay_eyebrow_bead_{s}", ((BXL + BXR) / 2 + s * 0.98, 4.015, BZ1 + 0.42), (0.075, 0.075, 0.075), cream, segments=8, rings=5)

C.transform_group(snap2, M2)

# ===========================================================================
# 4. SECOND JETTY AND CROOKED THIRD STOREY
# ===========================================================================
B.set_collection("09_Third_Storey")
snap3 = C.snapshot()
B.box("s3_jetty_slab", (0, (S3_FY + S3_BY) / 2, S3_Z0 + 0.085), (6.96, S3_FY - S3_BY + 0.20, 0.21), cocoa, bevel=0.055, segments=2)
B.box("s3_jetty_cream_lip", (0, (S3_FY + S3_BY) / 2, S3_Z0 + 0.018), (7.00, S3_FY - S3_BY + 0.24, 0.075), cream, bevel=0.03)
S3W1 = (-2.26, -1.16, 7.62, 9.10)
S3W2 = (0.54, 1.64, 7.62, 9.10)
C.wall_x("s3_front_wall", -S3_RX, S3_RX, S3_FY, TH, S3_Z0 + 0.17, S3_Z1, [S3W1, S3W2], wafer)
C.wall_x("s3_back_wall", -S3_RX, S3_RX, S3_BY, TH, S3_Z0 + 0.17, S3_Z1, [(-0.55, 0.55, 7.68, 8.95)], wafer)
C.wall_y("s3_right_wall", S3_RX, TH, S3_BY, S3_FY, S3_Z0 + 0.17, S3_Z1, [(-0.70, 0.36, 7.66, 9.02)], wafer)
C.wall_y("s3_left_wall", -S3_RX, TH, S3_BY, S3_FY, S3_Z0 + 0.17, S3_Z1, [(-0.70, 0.36, 7.66, 9.02)], wafer)
B.box("s3_eave_plate", (0, (S3_FY + S3_BY) / 2, S3_Z1 - 0.06), (6.92, S3_FY - S3_BY + 0.10, 0.20), cocoa, bevel=0.06, segments=2)
for s in (-1, 1):
    for yy in (S3_BY, S3_FY):
        B.box(f"s3_corner_timber_{s}_{yy}", (s * S3_RX, yy, (S3_Z0 + S3_Z1) / 2 + 0.10), (0.24, 0.26, S3_Z1 - S3_Z0 - 0.16), cocoa, bevel=0.055, segments=2)
    B.box(f"s3_side_rail_{s}", (s * (S3_RX + 0.15), (S3_FY + S3_BY) / 2, 7.38), (0.065, S3_FY - S3_BY - 0.20, 0.15), cocoa, bevel=0.03)
    B.box(f"s3_side_rail_top_{s}", (s * (S3_RX + 0.15), (S3_FY + S3_BY) / 2, 9.16), (0.065, S3_FY - S3_BY - 0.20, 0.13), cocoa, bevel=0.03)
for i, ((lo, hi, zlo, zhi), gm, tm) in enumerate(((S3W1, glass_green, mint_pbr), (S3W2, glass_warm, lilac))):
    xc = (lo + hi) / 2
    C.opening_window(f"s3_window_{i}", (xc, S3_FY, zlo), (1, 0, 0), (0, 0, 1), (0, 1, 0), hi - lo, zhi - zlo, TH,
                     frame_mat=cream, glass_mat=gm, mull_mat=dark, wall_mat=wafer, arch="round", n_v=1, n_h=1,
                     frame_r=0.046, trim_mat=tm, trim_r=0.043, sill_mat=cream, sill_w=hi - lo + 0.34)
    C.flower_box(f"s3_windowbox_{i}", xc, S3_FY + 0.28, zlo - 0.24, hi - lo + 0.12, 0.29, cocoa, [pink, yellow, mint_pbr, lilac], leaf, n=6, bracket_mat=dark)
def s3_swin(name, origin, U, N, w, h, gm, tm):
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=gm, mull_mat=dark, wall_mat=wafer,
                     arch="round", n_v=1, n_h=1, frame_r=0.046, trim_mat=tm, trim_r=0.043, sill_mat=cream, sill_w=w + 0.34)
s3_swin("s3_right_win", (S3_RX, -0.17, 7.66), (0, 1, 0), (1, 0, 0), 1.06, 1.36, glass_warm, mint_pbr)
s3_swin("s3_left_win", (-S3_RX, -0.17, 7.66), (0, -1, 0), (-1, 0, 0), 1.06, 1.36, glass_green, pink)
s3_swin("s3_back_win", (0.0, S3_BY, 7.68), (1, 0, 0), (0, -1, 0), 1.10, 1.27, glass_warm, lilac)

# ===========================================================================
# 5. STEEP BLUEBERRY-LILAC ROOF WITH CANDY-CORN RIDGE AND SPRINKLES
# ===========================================================================
B.set_collection("10_Frosting_Roof")
roof, rzz = C.roof_yridge("blueberry_frosting_roof", 0.0, ROOF_HW, ROOF_Y0, ROOF_Y1, ROOF_EAVE, ROOF_RISE, lilac_roof,
                          p=1.5, q=1.0, thick=0.17, nx=32, ny=10, smooth=True)
# front gable infill wall
gpts = [(-S3_RX + 0.04, S3_Z1 - 0.02), (S3_RX - 0.04, S3_Z1 - 0.02)] + [(x, rzz(x) - 0.075) for x in [lerp(S3_RX - 0.04, -S3_RX + 0.04, k / 26) for k in range(27)]]
B.extrude_poly("gable_infill_wall", gpts, TH, wafer, origin=(0, S3_FY, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02)
# piped cream eave ropes along front and back edges
for s, yy in ((0, ROOF_Y1 - 0.03), (1, ROOF_Y0 + 0.03)):
    pts = [(lerp(-ROOF_HW, ROOF_HW, k / 28), yy, rzz(lerp(-ROOF_HW, ROOF_HW, k / 28)) + 0.045) for k in range(29)]
    B.tube(f"roof_eave_rope_{s}", pts, 0.072, 8, cream, smooth=True)
# piped frosting ribbons down both slopes (parallel to ridge)
for s in (-1, 1):
    for ri, d in enumerate((0.72, 1.42, 2.12, 2.80)):
        zz = rzz(d) + 0.036
        B.tube(f"roof_ribbon_{s}_{ri}", [(s * d, ROOF_Y0 + 0.07, zz), (s * d, lerp(ROOF_Y0, ROOF_Y1, 0.33), zz), (s * d, lerp(ROOF_Y0, ROOF_Y1, 0.66), zz), (s * d, ROOF_Y1 - 0.07, zz)], 0.044, 7, mint_pbr if ri % 2 else cream, smooth=True)
# thick piped ridge rope from front to back
B.tube("roof_ridge_rope", [(0.0, lerp(ROOF_Y0 + 0.05, ROOF_Y1 - 0.04, k / 20), ROOF_EAVE + ROOF_RISE + 0.075) for k in range(21)], 0.105, 9, cream, smooth=True)
# candy-corn ridge crest
def candy_corn(name, x, y, z, s=1.0, segs=10):
    prof_y = [(0.0, 0.0), (0.18, 0.0), (0.215, 0.07), (0.195, 0.17), (0.150, 0.25)]
    prof_o = [(0.150, 0.245), (0.155, 0.31), (0.115, 0.40), (0.060, 0.48)]
    prof_w = [(0.066, 0.47), (0.054, 0.57), (0.026, 0.69), (0.0, 0.78)]
    for tag, prof, mat in (("yellow", prof_y, yellow), ("orange", prof_o, orange), ("cream", prof_w, cream)):
        B.lathe(f"{name}_{tag}", [(r * s, zz * s) for r, zz in prof], segs, mat, center=(x, y, z), radial_fn=lambda a, j, zz: 1 + 0.045 * math.cos(8 * a), smooth=True)

# large forward cob at the gable apex plus a row of smaller ridge corns behind it
candy_corn("ridge_hero_candycorn", 0.0, ROOF_Y1 - 0.15, ROOF_EAVE + ROOF_RISE - 0.055, s=1.12, segs=12)
for k in range(8):
    yy = lerp(ROOF_Y1 - 0.70, ROOF_Y0 + 0.55, k / 7)
    ss = 0.66 + 0.10 * math.sin(k * 1.7)
    candy_corn(f"ridge_corn_{k}", 0.0, yy, ROOF_EAVE + ROOF_RISE + 0.045, s=ss, segs=8)
# tri-colour candy-corn piping along the two raked gable edges
for s in (-1, 1):
    for seg, (t0, t1, mat) in enumerate(((0.03, 0.36, yellow), (0.36, 0.68, orange), (0.68, 0.985, cream))):
        pts = []
        for k in range(9):
            t = lerp(t0, t1, k / 8)
            x = s * ROOF_HW * (1 - t) * 0.985
            pts.append((x, ROOF_Y1 - 0.015, rzz(x) + 0.060))
        B.tube(f"roof_rake_pipe_{s}_{seg}", pts, 0.066, 7, mat, smooth=True)
# frosting scallop beads along the front eave
for k in range(19):
    xx = lerp(-ROOF_HW + 0.15, ROOF_HW - 0.15, k / 18)
    B.sphere_uv(f"roof_eave_scallop_{k}", (xx, ROOF_Y1 - 0.02, rzz(xx) - 0.02), (0.155, 0.115, 0.135), cream if k % 2 == 0 else lilac, segments=8, rings=5)
# sugar sprinkles scattered on both roof slopes
rspr = random.Random(6177)
SPR_MATS = [mint_pbr, pink, yellow, cream, lilac, orange]
for side in (-1, 1):
    for k in range(17):
        d = rspr.uniform(0.55, 2.90)
        yy = rspr.uniform(ROOF_Y0 + 0.35, ROOF_Y1 - 0.30)
        xx = side * d
        zz = rzz(xx) + 0.048
        ang = rspr.uniform(-0.7, 0.7)
        ln = rspr.uniform(0.13, 0.20)
        dx, dy = math.cos(ang) * ln * 0.5, math.sin(ang) * ln * 0.5
        B.tube(f"roof_sprinkle_{side}_{k}", [(xx - dx, yy - dy, zz), (xx + dx, yy + dy, zz + 0.004)], 0.030, 6, SPR_MATS[k % len(SPR_MATS)], smooth=True, uv_tile=0.4)

# gable attic window (decorative, applied on gable face)
C.opening_window("gable_attic_window", (0.0, S3_FY + 0.145, 9.82), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.72, 1.10, 0.10,
                 frame_mat=cream, glass_mat=glass_warm, mull_mat=dark, wall_mat=None, arch="round", n_v=1, n_h=1,
                 frame_r=0.044, trim_mat=pink, trim_r=0.042, sill_mat=cream, sill_w=1.00, reveal=True, glass_n=0.045)
C.rosette("gable_attic_rosette", (0.0, S3_FY + 0.28, 9.78), 0.115, mint_pbr, gold, petals=6, normal=(0, 1, 0))
# crooked chimney with stacked, slightly rotated courses
CHX, CHY = 1.82, -1.28
zc = rzz(CHX)
B.box("chimney_leaning_stack", (CHX, CHY, (zc - 0.35 + 11.25) / 2), (0.60, 0.56, 11.25 - (zc - 0.35)), cocoa, bevel=0.055, segments=2, rot=(0, 0.045, 0.05))
for k in range(5):
    B.box(f"chimney_cream_course_{k}", (CHX + 0.012 * k, CHY - 0.012 * k, zc + 0.18 + k * 0.25), (0.67, 0.63, 0.06), cream, bevel=0.025, rot=(0, 0.045, 0.05))
B.box("chimney_crown_low", (CHX + 0.045, CHY - 0.045, 11.32), (0.86, 0.82, 0.12), lilac, bevel=0.045, segments=2, rot=(0, 0.045, 0.05))
B.box("chimney_crown_top", (CHX + 0.05, CHY - 0.05, 11.455), (0.72, 0.68, 0.14), cream, bevel=0.045, segments=2, rot=(0, 0.045, 0.05))
for k, dx in enumerate((-0.19, 0.19)):
    B.lathe(f"chimney_pot_{k}", [(0.0, 0.0), (0.125, 0.0), (0.125, 0.30), (0.16, 0.34), (0.16, 0.42), (0.095, 0.42), (0.085, 0.12), (0.0, 0.12)], 12, mint_pbr if k == 0 else pink, center=(CHX + 0.05 + dx, CHY - 0.05, 11.50), smooth=True)

C.transform_group(snap3, M3)

# second-jetty brackets in world space under the front edge of the tilted top storey
B.set_collection("11_Jetty_Detail")
for bi, bx in enumerate((-2.78, -1.85, 1.65, 2.68)):
    pts = [(bx, 3.14, 6.80), (bx, 3.30, 6.75), (bx, 3.49, 6.84), (bx, 3.66, 7.02), (bx, 3.58, 7.15), (bx, 3.44, 7.08)]
    B.tube(f"jetty2_corbel_{bi}", pts, [0.064, 0.060, 0.055, 0.050, 0.044, 0.036], 7, dark, smooth=True)

# ===========================================================================
# 6. HANGING FLASK SIGN
# ===========================================================================
B.set_collection("12_Signage")
SGX, SGZ, WALLY, REACH = 2.96, 3.70, FY + 0.16, 1.05
arm_x, arm_y = C.sign_arm("flask_sign_bracket", SGX, WALLY, SGZ, REACH, dark, scroll=False, finial_mat=gold, finial=True)
bc = (SGX, arm_y + 0.005, SGZ - 0.63)
# flask-shaped cream plaque silhouette (bulb + neck + lip)
flask_pts = []
for k in range(27):
    a = PI + PI * k / 26
    flask_pts.append((math.cos(a) * 0.40, -0.31 + math.sin(a) * 0.40))
flask_pts += [(0.17, 0.26), (0.15, 0.37), (0.21, 0.39), (0.21, 0.45), (-0.21, 0.45), (-0.21, 0.39), (-0.15, 0.37), (-0.17, 0.26)]
B.extrude_poly("flask_sign_board", flask_pts, 0.11, cream, origin=bc, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04, segments=1)
B.tube("flask_sign_border", [(bc[0] + u * 0.94, bc[1] + 0.075, bc[2] + v * 0.94) for u, v in flask_pts], 0.040, 7, mint_pbr, smooth=True, closed=True)
# green potion pool (flat disc in the sign plane) + bubbles + little neck ring
potion_disc = [(math.cos(TAU * k / 22) * 0.245, -0.36 + math.sin(TAU * k / 22) * 0.235) for k in range(22)]
B.extrude_poly("flask_sign_potion", potion_disc, 0.035, glass_green, origin=(bc[0], bc[1] + 0.075, bc[2]), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)
for k, (dx, dz, rr0) in enumerate(((-0.12, -0.28, 0.050), (0.09, -0.22, 0.038), (0.00, -0.34, 0.034), (0.16, -0.32, 0.028))):
    B.sphere_uv(f"flask_sign_bubble_{k}", (bc[0] + dx, bc[1] + 0.105, bc[2] + dz), (rr0, rr0 * 0.55, rr0), glass_green, segments=10, rings=6)
B.box("flask_sign_neckring", (bc[0], bc[1] + 0.07, bc[2] + 0.30), (0.36, 0.035, 0.045), pink, bevel=0.015)
for k in range(3):
    B.sphere_uv(f"flask_sign_bubble_neck_{k}", (bc[0] - 0.06 + 0.06 * k, bc[1] + 0.10, bc[2] + 0.05 + 0.06 * (k % 2)), (0.030, 0.018, 0.030), pink, segments=8, rings=5)
C.letters("flask_sign_text", "LICORICE LAB", (bc[0], bc[1] + 0.11, bc[2] - 0.055), 0.088, dark, extrude=0.016, target=650)
for s in (-1, 1):
    C.chain(f"flask_sign_chain_{s}", (SGX + s * 0.17, arm_y, SGZ - 0.012), (bc[0] + s * 0.17, bc[1], bc[2] + 0.43), dark, r=0.019, links=2)

# ===========================================================================
# 7. EXPORT, SAVE, RENDER
# ===========================================================================
views = [
    {"name": "hero", "pos": (13.4, 20.6, 8.6), "target": (0.0, 0.1, 6.2), "lens": 43, "samples": 36},
    {"name": "labfront", "pos": (-4.2, 12.0, 3.6), "target": (-0.9, 2.8, 2.5), "lens": 40, "samples": 36},
    {"name": "roof_detail", "pos": (10.2, 14.2, 12.4), "target": (-0.1, 0.4, 9.5), "lens": 45, "samples": 32},
]
C.finish(NAME, views, ground_color=(0.20, 0.21, 0.25), sun_color=(1.0, 0.84, 0.68), sky=(0.46, 0.50, 0.66), sun_energy=3.3, exposure=0.14, ground_z=-0.10)
