"""Phase2_CandyTownhouseA - Bonbon Books & Sweets.

A wafer-biscuit townhouse bookshop: true arched shop-window opening with a
book-lined interior bay, panelled arched door, pink/green piped joinery,
striped scalloped awning, gumdrop flower boxes, a curved rose-frosting mansard
roof with overlapping cream scales, an arched dormer, chimney and a hanging
book-and-bonbon plaque.  +Y is the street front, Z=0 is the city floor.
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy
from mathutils import Vector
import atlas_bench as B
import candy_townhouse_variant_common as C
from candy_townhouse_variant_common import lerp, PI, TAU

NAME = "Phase2_CandyTownhouseA"
ROOT = B.reset(NAME, seed=4101)
B.set_collection("01_Platform")

# ---------------------------------------------------------------------------
# Materials (4 derived 512px candy PBR sets + flat accents = 17 materials)
# ---------------------------------------------------------------------------
wafer = C.pbr("ct_a_wafer_wall", "ct_wafer", rough=0.72, normal_strength=0.9, uv_tile=2.2)
cocoa = C.pbr("ct_a_cocoa_biscuit", "ct_cocoa", rough=0.72, normal_strength=0.85, uv_tile=1.5)
roof_rose = C.pbr("ct_a_frosting_rose", "ct_rose", rough=0.46, normal_strength=0.55, uv_tile=1.4)
frost_cream = C.pbr("ct_a_frosting_cream", "ct_cream", rough=0.46, normal_strength=0.55, uv_tile=1.3)
mint = C.flat("ct_a_pistachio_icing", (0.56, 0.82, 0.68), rough=0.42)
pink = C.flat("ct_a_strawberry_icing", (0.94, 0.48, 0.60), rough=0.40)
cream = C.flat("ct_a_vanilla_cream", (0.96, 0.88, 0.72), rough=0.48)
choco = C.flat("ct_a_dark_chocolate", (0.16, 0.07, 0.045), rough=0.42)
glass_shop = C.flat("ct_a_shop_glass", (0.78, 0.94, 0.95), rough=0.06, alpha=0.20, double_sided=True)
glass_honey = C.flat("ct_a_honey_window", (1.0, 0.70, 0.34), rough=0.18, emit_color=(1.0, 0.50, 0.18), emit_strength=0.55)
glass_rose = C.flat("ct_a_rose_window", (1.0, 0.50, 0.58), rough=0.18, emit_color=(1.0, 0.30, 0.38), emit_strength=0.45)
brass = C.flat("ct_a_brass", (0.74, 0.50, 0.18), rough=0.26, metal=0.85)
gold = C.flat("ct_a_gold_leaf", (0.90, 0.63, 0.22), rough=0.28, metal=0.80)
leaf = C.flat("ct_a_mint_leaf", (0.16, 0.46, 0.27), rough=0.62)
lilac = C.flat("ct_a_berry_lilac", (0.66, 0.50, 0.84), rough=0.40)
lamp = C.flat("ct_a_amber_lamp", (1.0, 0.78, 0.44), rough=0.30, emit_color=(1.0, 0.55, 0.22), emit_strength=1.1)

# ---------------------------------------------------------------------------
# Dimensions
# ---------------------------------------------------------------------------
PLZ = 0.30
FY, TH = 2.72, 0.28
SX = 3.30
GF0, GF1 = PLZ, 3.72
U0, U1 = 3.72, 6.58
RX, RY = 3.30, 2.72
RIDGE_X0, RIDGE_X1 = -3.56, 3.56
ROOF_YC, ROOF_HD = -0.05, 3.18
ROOF_EAVE, ROOF_RISE = 6.52, 3.86
ROOF_P, ROOF_Q = 1.72, 1.12

def rz(y):
    d = min(1.0, abs(y - ROOF_YC) / ROOF_HD)
    return ROOF_EAVE + ROOF_RISE * max(0.0, 1.0 - d ** ROOF_P) ** ROOF_Q

# ===========================================================================
# 1. PLATFORM / PLINTH
# ===========================================================================
B.set_collection("01_Platform")
B.box("plinth_biscuit_base", (0, -0.07, -0.08), (7.30, 6.38, 0.38), cocoa, bevel=0.10, segments=2)
B.box("plinth_cream_step", (0, -0.07, 0.14), (7.08, 6.16, 0.30), frost_cream, bevel=0.11, segments=3)
B.box("plinth_mint_welt", (0, -0.07, 0.045), (7.20, 6.28, 0.11), mint, bevel=0.05, segments=2)
# piped ivory/rose kisses around the exposed three sides
for k, x in enumerate([-3.42 + i * 0.428 for i in range(17)]):
    C.gumdrop(f"plinth_kiss_f{k}", (x, 3.03, 0.285), 0.105, cream if k % 2 else pink, tall=0.95)
for s in (-1, 1):
    for k, y in enumerate([-2.85 + i * 0.47 for i in range(13)]):
        C.gumdrop(f"plinth_kiss_s{s}_{k}", (s * 3.57, y, 0.285), 0.095, mint if k % 2 else cream, tall=0.95)
# door steps (wafer + ivory)
DX = 1.09
for k, (ww, dd, yy, zz, mat) in enumerate([(1.62, 0.56, 3.16, 0.255, frost_cream), (1.86, 0.46, 3.48, 0.175, cocoa), (2.08, 0.36, 3.74, 0.09, frost_cream)]):
    B.box(f"door_step_{k}", (DX, yy, zz), (ww, dd, 0.16), mat, bevel=0.055, segments=2)

# ===========================================================================
# 2. WALLS WITH REAL OPENINGS
# ===========================================================================
B.set_collection("02_Walls")
WIN = (-2.58, -0.32, 1.05, 3.10)
DOOR = (0.42, 1.76, 0.50, 3.16)
SIDE_W = (2.12, 3.00, 1.18, 2.86)
C.wall_x("gf_front", -RX, RX, FY, TH, GF0, GF1, [WIN, DOOR, SIDE_W], wafer)
C.wall_x("gf_back", -RX, RX, -FY, TH, GF0, GF1, [(-1.05, 0.25, 1.25, 2.90)], wafer)
C.wall_y("gf_side_r", SX, TH, -FY, FY, GF0, GF1, [(-0.42, 0.66, 1.22, 2.88)], wafer)
C.wall_y("gf_side_l", -SX, TH, -FY, FY, GF0, GF1, [(-0.42, 0.66, 1.22, 2.88)], wafer)
# upper storey walls (separate storey, same footprint)
C.wall_x("uf_front", -RX, RX, FY, TH, U0, U1, [(-2.42, -1.20, 4.42, 6.22), (0.62, 1.84, 4.42, 6.22)], wafer)
C.wall_x("uf_back", -RX, RX, -FY, TH, U0, U1, [(-2.14, -1.02, 4.55, 6.12), (1.02, 2.14, 4.55, 6.12)], wafer)
C.wall_y("uf_side_r", SX, TH, -FY, FY, U0, U1, [(-0.68, 0.50, 4.45, 6.16)], wafer)
C.wall_y("uf_side_l", -SX, TH, -FY, FY, U0, U1, [(-0.68, 0.50, 4.45, 6.16)], wafer)
# floor slab / cornice bands and corner biscuit pilasters
B.box("gf_floor_slab", (0, 0, GF0 + 0.03), (6.56, 5.42, 0.10), choco, bevel=0.02)
B.box("belt_cornice", (0, 0, 3.74), (7.10, 6.10, 0.26), frost_cream, bevel=0.08, segments=3)
B.box("belt_choco_rail", (0, 0, 3.60), (7.02, 6.02, 0.10), cocoa, bevel=0.04, segments=2)
B.box("top_cornice", (0, 0, 6.52), (7.12, 6.12, 0.23), cocoa, bevel=0.075, segments=2)
B.box("top_cornice_cream", (0, 0, 6.66), (7.22, 6.22, 0.09), cream, bevel=0.04, segments=2)
for sx in (-1, 1):
    for yy in (-FY, FY):
        B.box(f"gf_corner_pilaster_{sx}_{yy}", (sx * RX, yy, (GF0 + GF1) / 2), (0.32, 0.34, GF1 - GF0), cocoa, bevel=0.07, segments=2)
        B.box(f"uf_corner_quoin_{sx}_{yy}", (sx * RX, yy, (U0 + U1) / 2), (0.25, 0.26, U1 - U0), cream, bevel=0.06, segments=2)
# biscuit base rails along the three visible facades
B.box("gf_base_front", (0, FY + 0.16, 0.55), (6.65, 0.08, 0.36), cocoa, bevel=0.03)
for s in (-1, 1):
    B.box(f"gf_base_side_{s}", (s * (SX + 0.15), 0, 0.55), (0.08, 5.45, 0.36), cocoa, bevel=0.03)

# ===========================================================================
# 3. ARCHED SHOP WINDOW, INTERIOR BOOK BAY, PIPED JOINERY
# ===========================================================================
B.set_collection("03_Shopfront")
wc = (WIN[0] + WIN[1]) / 2
C.opening_window("shopwin", (wc, FY, WIN[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                 WIN[1] - WIN[0], WIN[3] - WIN[2], TH, frame_mat=cream, glass_mat=glass_shop,
                 mull_mat=mint, wall_mat=wafer, arch="round", n_v=1, n_h=0, frame_r=0.060,
                 trim_mat=pink, trim_r=0.055, sill_mat=cocoa, sill_w=2.64, glass_n=0.07)
# small arched biscuit-window on the right pier of the shopfront
C.opening_window("shopwin_right_pier", ((SIDE_W[0] + SIDE_W[1]) / 2, FY, SIDE_W[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                 SIDE_W[1] - SIDE_W[0], SIDE_W[3] - SIDE_W[2], TH, frame_mat=cream, glass_mat=glass_rose,
                 mull_mat=mint, wall_mat=wafer, arch="round", n_v=1, n_h=1, frame_r=0.048,
                 trim_mat=mint, trim_r=0.043, sill_mat=cocoa, sill_w=1.18)
# secondary mint inner arch piping inside the glass edge
arch_pts = []
for k in range(21):
    a = PI * k / 20
    arch_pts.append((wc + math.cos(a) * (1.02), FY + 0.135, 2.00 + math.sin(a) * 1.02))
B.tube("shopwin_inner_mint_arch", arch_pts, 0.038, 7, mint, smooth=True)
for i, (u, mat) in enumerate([(-1.02, pink), (1.02, pink)]):
    B.tube(f"shopwin_inner_mint_jamb{i}", [(wc + u, FY + 0.135, WIN[2] + 0.06), (wc + u, FY + 0.135, 2.0)], 0.038, 7, mat, smooth=True)
# twisted piped pilasters: rose + mint ropes on cocoa-plum bases, flanking the bay
for ci, xx in enumerate((WIN[0] - 0.24, WIN[1] + 0.22)):
    B.box(f"piped_pilaster_plinth_{ci}", (xx, FY + 0.22, 0.82), (0.38, 0.34, 0.86), cocoa, bevel=0.075, segments=2)
    B.lathe(f"piped_pilaster_cap_{ci}", [(0.0, 0.0), (0.20, 0.02), (0.24, 0.10), (0.18, 0.19), (0.13, 0.22)], 14, cream, center=(xx, FY + 0.24, 3.16), smooth=True)
    for ri, (mat, rad, phase) in enumerate(((pink, 0.062, 0.0), (mint, 0.058, PI))):
        pts = []
        for k in range(25):
            t = k / 24
            a = phase + t * TAU * 2.15
            pts.append((xx + math.cos(a) * rad, FY + 0.24 + math.sin(a) * rad, 1.27 + t * 1.88))
        B.tube(f"piped_pilaster_rope_{ci}_{ri}", pts, 0.055, 7, mat, smooth=True)
    C.gumdrop(f"piped_pilaster_finial_{ci}", (xx, FY + 0.24, 3.37), 0.13, mint)

# interior bay behind the transparent shop glass
BAY_X0, BAY_X1 = WIN[0] + 0.02, WIN[1] - 0.02
BAY_Z0 = WIN[2] + 0.01
B.box("bay_floor", (wc, 2.25, WIN[2] + 0.01), (WIN[1] - WIN[0] + 0.08, 1.05, 0.07), choco, bevel=0.025)
for s in (-1, 1):
    B.box(f"bay_jamb_lining_{s}", (wc + s * ((WIN[1] - WIN[0]) / 2 - 0.025), 2.38, 2.06), (0.05, 0.92, 2.02), cocoa, bevel=0.02)
B.box("bay_display_deck", (wc, 2.62, WIN[2] + 0.09), (WIN[1] - WIN[0] - 0.10, 0.34, 0.075), frost_cream, bevel=0.035, segments=2)
B.box("bay_back_oak", (wc, 1.66, 2.06), (WIN[1] - WIN[0] + 0.08, 0.10, 2.04), cocoa, bevel=0.02)
# bookcase on the bay back
SHELF_Y = 1.80
for k, zz in enumerate((1.19, 1.62, 2.05, 2.48, 2.90)):
    B.box(f"bookcase_shelf_{k}", (wc, SHELF_Y, zz), (WIN[1] - WIN[0] - 0.05, 0.30, 0.060), choco, bevel=0.018)
for k, xx in enumerate((WIN[0] + 0.07, wc, WIN[1] - 0.07)):
    B.box(f"bookcase_upright_{k}", (xx, SHELF_Y, 2.04), (0.070, 0.31, 1.84), cocoa, bevel=0.02)
BOOK_MATS = [pink, mint, lilac, cream, gold, pink, mint]
rr = __import__("random").Random(4117)
for row, zz in enumerate((1.22, 1.65, 2.08, 2.51)):
    x = WIN[0] + 0.13
    bi = 0
    while x < WIN[1] - 0.16:
        bw = rr.uniform(0.060, 0.105)
        bh = rr.uniform(0.23, 0.35)
        bm = BOOK_MATS[(bi * 3 + row) % len(BOOK_MATS)]
        B.box(f"book_{row}_{bi}", (x + bw / 2, SHELF_Y + 0.075, zz + 0.030 + bh / 2), (bw, 0.19, bh), bm, bevel=0.0, rot=(0, rr.uniform(-0.025, 0.025), 0))
        # raised spine band
        if bi % 4 == 0:
            B.box(f"book_band_{row}_{bi}", (x + bw / 2, SHELF_Y + 0.176, zz + 0.030 + bh * 0.72), (bw * 0.86, 0.012, 0.028), gold, bevel=0.004)
        x += bw + rr.uniform(0.006, 0.018)
        bi += 1
# a display book stack and a couple of bonbons on the window deck
for k in range(3):
    B.box(f"deck_book_{k}", (wc - 0.52 + 0.02 * k, 2.63, WIN[2] + 0.185 + k * 0.070), (0.46 - 0.04 * k, 0.25, 0.060), [pink, mint, lilac][k], bevel=0.02, rot=(0, 0, 0.08 * (k - 1)))
B.box("deck_book_pages", (wc - 0.52, 2.63, WIN[2] + 0.155), (0.40, 0.22, 0.045), cream, bevel=0.015)
for k, (gx, gz, gm) in enumerate([(wc + 0.28, WIN[2] + 0.14, pink), (wc + 0.48, WIN[2] + 0.14, mint), (wc + 0.68, WIN[2] + 0.14, lilac)]):
    C.gumdrop(f"deck_bonbon_{k}", (gx, 2.62, gz), 0.11, gm, tall=0.95)
# warm little shelf lamp strip hidden at the bay head
B.box("bay_lamp_bar", (wc, 2.42, WIN[3] - 0.16), (1.10, 0.10, 0.055), lamp, bevel=0.02)

# ===========================================================================
# 4. DOOR, PIPED ARCH AND FANLIGHT
# ===========================================================================
B.set_collection("04_Door")
dcx = (DOOR[0] + DOOR[1]) / 2
DW = 1.10
DZ0 = 0.565
DH = 2.40
# lining of the punched opening (two sides + head)
for s in (-1, 1):
    B.box(f"door_reveal_s{s}", (dcx + s * (DW / 2 + 0.06), FY, 1.82), (0.12, 0.40, 2.66), cocoa, bevel=0.035, segments=2)
B.box("door_reveal_head", (dcx, FY, DOOR[3] - 0.055), (DW + 0.24, 0.40, 0.11), cocoa, bevel=0.035, segments=2)
# arched door leaf, slightly ajar look is avoided: closed leaf with real panels
spring_d = DH - DW / 2
door_outline = [(-DW / 2, 0.0), (DW / 2, 0.0), (DW / 2, spring_d)] + [(math.cos(a) * DW / 2, spring_d + math.sin(a) * DW / 2) for a in [PI * k / 20 for k in range(1, 20)]] + [(-DW / 2, spring_d)]
B.extrude_poly("door_leaf", door_outline, 0.15, cocoa, origin=(dcx, FY + 0.015, DZ0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.040, segments=1)
# lower and middle recessed panels (2 x 2), each with raised icing borders
for row, (pz, ph) in enumerate(((DZ0 + 0.40, 0.56), (DZ0 + 1.08, 0.52))):
    for col, px in enumerate((dcx - 0.25, dcx + 0.25)):
        B.box(f"door_panel_{row}_{col}", (px, FY + 0.102, pz), (0.385, 0.05, ph), frost_cream if (row + col) % 2 == 0 else cocoa, bevel=0.075, segments=3)
        B.box(f"door_panel_inner_{row}_{col}", (px, FY + 0.135, pz), (0.255, 0.035, ph - 0.15), pink if (row + col) % 2 == 0 else mint, bevel=0.055, segments=3)
# arched rose-glass fanlight in the top of the door
arc_glass = [(-0.36, 0.0), (0.36, 0.0)] + [(math.cos(a) * 0.36, math.sin(a) * 0.36) for a in [PI * k / 16 for k in range(1, 16)]]
B.extrude_poly("door_fanlight", arc_glass, 0.055, glass_rose, origin=(dcx, FY + 0.12, DZ0 + 1.62), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
fan_ring = [(dcx + math.cos(TAU * k / 28) * 0.40, FY + 0.15, DZ0 + 1.62 + math.sin(TAU * k / 28) * 0.40) for k in range(28)]
B.tube("door_fanlight_frame", fan_ring, 0.052, 8, cream, smooth=True, closed=True)
for k in range(5):
    a = PI * k / 4
    B.beam(f"door_fanlight_ray_{k}", (dcx, FY + 0.165, DZ0 + 1.62), (dcx + math.cos(a) * 0.34, FY + 0.165, DZ0 + 1.62 + math.sin(a) * 0.34), 0.034, 0.038, gold, up=(0, 1, 0), bevel=0.01)
# kick plate, knob, mail slot, strap hinges
B.box("door_kickplate", (dcx, FY + 0.112, DZ0 + 0.115), (DW - 0.10, 0.065, 0.17), brass, bevel=0.03, segments=2)
B.box("door_mailslot_frame", (dcx, FY + 0.115, DZ0 + 0.84), (0.46, 0.055, 0.115), brass, bevel=0.03, segments=2)
B.box("door_mailslot", (dcx, FY + 0.145, DZ0 + 0.84), (0.36, 0.022, 0.045), choco, bevel=0.012)
B.sphere_uv("door_knob_boss", (dcx + 0.385, FY + 0.135, DZ0 + 1.02), (0.085, 0.040, 0.085), brass, segments=14, rings=8)
B.ring_torus("door_knob_ring", (dcx + 0.385, FY + 0.19, DZ0 + 0.955), 0.085, 0.023, brass, segments=18, sides=8, axis="Y")
for s in (-1, 1):
    B.box(f"door_hinge_{s}", (dcx + s * (DW / 2 - 0.035), FY + 0.11, DZ0 + 1.02), (0.10, 0.05, 0.22), brass, bevel=0.025)
    for zz in (DZ0 + 0.23, DZ0 + 1.50):
        B.sphere_uv(f"door_stud_{s}_{zz}", (dcx + s * 0.33, FY + 0.105, zz), (0.052, 0.035, 0.052), mint, segments=10, rings=6)
# piped pink and mint arches over the door (two concentric ropes)
for ri, (mat, rad, rr0) in enumerate(((pink, 0.64, 0.085), (mint, 0.76, 0.062))):
    pts = [(dcx - rad, FY + 0.22, DZ0 + 0.02), (dcx - rad, FY + 0.22, DZ0 + spring_d)] + [(dcx - rad * math.cos(PI * k / 12), FY + 0.22, DZ0 + spring_d + rad * math.sin(PI * k / 12)) for k in range(1, 12)] + [(dcx + rad, FY + 0.22, DZ0 + spring_d), (dcx + rad, FY + 0.22, DZ0 + 0.02)]
    B.tube(f"door_piped_arch_{ri}", pts, rr0, 7, mat, smooth=True)
C.rosette("door_rosette", (dcx, FY + 0.30, DZ0 + spring_d + 0.80), 0.17, cream, gold, petals=6, normal=(0, 1, 0))
# pair of little twisted candy columns at the door jambs
for ci, xx in enumerate((DOOR[0] - 0.13, DOOR[1] + 0.13)):
    B.lathe(f"door_col_base_{ci}", [(0.0, 0.0), (0.16, 0.0), (0.19, 0.06), (0.15, 0.13), (0.12, 0.17)], 14, cream, center=(xx, FY + 0.22, PLZ + 0.01), smooth=True)
    B.box(f"door_col_shaft_{ci}", (xx, FY + 0.22, 2.0), (0.155, 0.155, 2.30), frost_cream, bevel=0.06, segments=2)
    pts = [(xx + math.cos(t * TAU * 2.3) * 0.095, FY + 0.22 + math.sin(t * TAU * 2.3) * 0.095, 0.80 + t * 2.2) for t in [k / 26 for k in range(27)]]
    B.tube(f"door_col_spiral_{ci}", pts, 0.050, 6, pink if ci == 0 else mint, smooth=True)
    B.lathe(f"door_col_cap_{ci}", [(0.0, 0.0), (0.19, 0.0), (0.20, 0.07), (0.15, 0.14), (0.0, 0.14)], 14, pink if ci == 0 else mint, center=(xx, FY + 0.22, 3.12), smooth=True)
    C.gumdrop(f"door_col_drop_{ci}", (xx, FY + 0.22, 3.25), 0.115, cream, tall=0.9)

# ===========================================================================
# 5. STRIPED SCALLOPED AWNING OVER THE SHOP BAY
# ===========================================================================
B.set_collection("05_Awning")
C.awning("shop_awning", -2.86, 0.02, FY + 0.24, FY + 1.42, 3.34, 2.88, 6, pink, cream, mint, cocoa,
         sag=0.085, valance_drop=0.29, ribs=True, scroll_xs=[-2.72, -1.42, -0.12], scroll_mat=cocoa, wall_y=FY + 0.26)
# bead fringe along the scallop valance
for k in range(7):
    xx = -2.86 + 2.88 * k / 6
    B.sphere_uv(f"awning_fringe_bead_{k}", (xx, FY + 1.49, 2.80), (0.065, 0.065, 0.065), mint, segments=10, rings=6)

# ===========================================================================
# 6. UPPER STOREY WINDOWS, SHUTTERS, FLOWER BOXES, PIPED PILASTERS
# ===========================================================================
B.set_collection("06_Upper_Storey")
for i, (xc, mat_g) in enumerate(((-1.81, glass_honey), (1.23, glass_rose))):
    C.opening_window(f"upperwin_{i}", (xc, FY, 4.42), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.22, 1.80, TH,
                     frame_mat=cream, glass_mat=mat_g, mull_mat=mint, wall_mat=wafer, arch="round",
                     n_v=1, n_h=1, frame_r=0.056, trim_mat=pink if i == 0 else mint, trim_r=0.050,
                     sill_mat=frost_cream, sill_w=1.72)
    C.flower_box(f"upper_windowbox_{i}", xc, FY + 0.31, 4.10, 1.42, 0.33, cocoa, [pink, mint, lilac, cream], leaf, n=7, bracket_mat=choco)
    # decorative mint/rose frosting roundel in the arch head
    C.rosette(f"upperwin_rosette_{i}", (xc, FY + 0.205, 4.42 + 1.80 - 0.27), 0.135, cream, gold, petals=6, normal=(0, 1, 0))
# piped quarter columns between the upper windows and at the corners
for ci, xx in enumerate((-3.02, -0.16, 2.80)):
    B.lathe(f"upper_pilaster_base_{ci}", [(0.0, 0.0), (0.17, 0.0), (0.19, 0.07), (0.14, 0.16), (0.12, 0.22)], 14, cream, center=(xx, FY + 0.20, U0 + 0.16), smooth=True)
    for k in range(6):
        zz = U0 + 0.42 + k * 0.435
        B.sphere_uv(f"upper_pilaster_bead_{ci}_{k}", (xx, FY + 0.22, zz), (0.125, 0.110, 0.145), cream if k % 3 == 0 or k == 5 else (pink if ci == 1 else mint), segments=9, rings=6)
    C.rosette(f"upper_pilaster_rosette_{ci}", (xx, FY + 0.34, U1 - 0.30), 0.15, pink if ci != 1 else mint, gold, petals=6, normal=(0, 1, 0))

def side_window(name, xc, sign, yc, zs, w, h, glass_mat):
    N = (sign, 0, 0)
    U = (0, sign, 0)
    C.opening_window(name, (xc, yc, zs), U, (0, 0, 1), N, w, h, TH, frame_mat=cream, glass_mat=glass_mat,
                     mull_mat=mint, wall_mat=wafer, arch="round", n_v=1, n_h=1, frame_r=0.052,
                     trim_mat=pink if sign > 0 else mint, trim_r=0.046, sill_mat=frost_cream, sill_w=w + 0.42)
side_window("gf_sidewin_r", SX, 1, 0.12, 1.22, 1.06, 1.66, glass_honey)
side_window("gf_sidewin_l", -SX, -1, 0.12, 1.22, 1.06, 1.66, glass_honey)
side_window("uf_sidewin_r", SX, 1, -0.09, 4.45, 1.16, 1.72, glass_rose)
side_window("uf_sidewin_l", -SX, -1, -0.09, 4.45, 1.16, 1.72, glass_honey)
# back windows (punched walls + frames), simple and durable
C.opening_window("back_gf_win", (0, -FY, 1.25), (1, 0, 0), (0, 0, 1), (0, -1, 0), 1.28, 1.66, TH, frame_mat=cream, glass_mat=glass_honey,
                 mull_mat=mint, wall_mat=wafer, arch="round", n_v=1, n_h=1, trim_mat=pink, trim_r=0.045, sill_mat=frost_cream)
for i, xc in enumerate((-1.58, 1.58)):
    C.opening_window(f"back_uf_win_{i}", (xc, -FY, 4.55), (1, 0, 0), (0, 0, 1), (0, -1, 0), 1.10, 1.58, TH, frame_mat=cream, glass_mat=glass_rose if i else glass_honey,
                     mull_mat=mint, wall_mat=wafer, arch="round", n_v=1, n_h=1, trim_mat=mint, trim_r=0.044, sill_mat=frost_cream)

# ===========================================================================
# 7. CURVED FROSTING MANSARD ROOF, SCALES, DORMER, CHIMNEY, FINIAL
# ===========================================================================
B.set_collection("07_Roof")
roof_obj, rzf = C.roof_xridge("frosting_mansard_roof", RIDGE_X0, RIDGE_X1, ROOF_YC, ROOF_HD, ROOF_EAVE, ROOF_RISE,
                              roof_rose, p=ROOF_P, q=ROOF_Q, thick=0.18, nx=12, ny=36, smooth=True)
# curved gable-end infill on both side walls under the frosting
for s in (-1, 1):
    pts = [(-RY - 0.02, 6.58), (RY + 0.02, 6.58)] + [(y, rz(y) - 0.10) for y in [lerp(RY, -RY, k / 20) for k in range(21)]]
    B.extrude_poly(f"gable_end_wall_{s}", pts, TH, wafer, origin=(s * RX, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.02)
    # oculus round window on the gable ends
    ring = [(s * (RX + 0.06), math.cos(TAU * k / 16) * 0.40, 7.70 + math.sin(TAU * k / 16) * 0.40) for k in range(16)]
    B.tube(f"gable_oculus_frame_{s}", ring, 0.068, 6, mint, smooth=True, closed=True)
    disc = [(math.cos(TAU * k / 16) * 0.36, math.sin(TAU * k / 16) * 0.36) for k in range(16)]
    B.extrude_poly(f"gable_oculus_glass_{s}", disc, 0.06, glass_honey, origin=(s * (RX + 0.02), 0, 7.70), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.015)
# overlapping cream scales on the front slope
C.fish_scales("roof_scale", -3.34, 3.34, ROOF_YC, ROOF_HD, ROOF_EAVE, ROOF_RISE, frost_cream,
              rows=4, cols=10, scale=0.58, p=ROOF_P, q=ROOF_Q, y_sign=1, thick=0.035)
# piped eave ribbons and ridge rope
for s in (-1, 1):
    yy = ROOF_YC + s * (ROOF_HD - 0.02)
    pts = [(lerp(RIDGE_X0, RIDGE_X1, k / 28), yy, rz(yy) + 0.055) for k in range(29)]
    B.tube(f"roof_eave_rope_{s}", pts, 0.085, 9, frost_cream, smooth=True)
    pts = [(lerp(RIDGE_X0, RIDGE_X1, k / 20), lerp(yy, ROOF_YC, 0.10 * s), rz(lerp(yy, ROOF_YC, 0.10 * s)) + 0.035) for k in range(21)]
    B.tube(f"roof_eave_rope_inner_{s}", pts, 0.048, 7, mint, smooth=True)
# scalloped valance under the front eave: alternating cream/pink half-round pendants
for k in range(17):
    xx = -3.36 + k * 0.42
    B.sphere_uv(f"roof_eave_scallop_{k}", (xx, ROOF_YC + ROOF_HD - 0.06, rz(ROOF_HD) - 0.03), (0.19, 0.10, 0.15), frost_cream if k % 2 == 0 else pink, segments=8, rings=5)
# ridge piping with mint bead crest
B.tube("roof_ridge_rope", [(lerp(RIDGE_X0 + 0.05, RIDGE_X1 - 0.05, k / 28), ROOF_YC, rzf(ROOF_YC) + 0.075) for k in range(29)], 0.105, 9, frost_cream, smooth=True)
for k in range(15):
    xx = -3.15 + k * 0.45
    C.gumdrop(f"roof_ridge_pearl_{k}", (xx, ROOF_YC, rzf(ROOF_YC) + 0.13), 0.085, pink if k % 2 else mint, tall=0.9)
# three piped horizontal sugar ribbons on each slope
for s in (-1, 1):
    for ri, tt in enumerate((0.30, 0.49, 0.67)):
        yy = ROOF_YC + s * ROOF_HD * tt
        pts = [(lerp(RIDGE_X0 + 0.10, RIDGE_X1 - 0.10, k / 14), yy, rz(yy) + 0.035) for k in range(15)]
        B.tube(f"roof_ribbon_{s}_{ri}", pts, 0.038, 6, pink if ri == 1 else frost_cream, smooth=True)
# side eave scroll ropes down the hips
for s in (-1, 1):
    xx = s * (RIDGE_X1 - 0.02)
    pts = [(xx, ROOF_YC + ROOF_HD * (1 - 2 * k / 24), rz(ROOF_YC + ROOF_HD * (1 - 2 * k / 24)) + 0.055) for k in range(25)]
    B.tube(f"roof_side_eave_rope_{s}", pts, 0.075, 8, frost_cream, smooth=True)

# --- dormer with arched window and piped sweets roof -------------------------
B.set_collection("08_Dormer_Chimney")
DMX = 0.02
DM_Y0, DM_Y1 = 1.28, 2.46
DM_Z0, DM_Z1 = 7.55, 9.82
C.wall_x("dormer_front_wall", DMX - 0.72, DMX + 0.72, DM_Y1, 0.15, DM_Z0, DM_Z1, [(-0.34, 0.34, 8.82, 9.80)], frost_cream)
B.box("dormer_light_backing", (DMX, DM_Y1 - 0.085, 9.18), (1.46, 0.03, 1.36), frost_cream, bevel=0.0)
for s in (-1, 1):
    B.box(f"dormer_side_wall_{s}", (DMX + s * 0.69, (DM_Y0 + DM_Y1) / 2, (DM_Z0 + DM_Z1) / 2), (0.14, DM_Y1 - DM_Y0, DM_Z1 - DM_Z0), frost_cream, bevel=0.035)
B.box("dormer_floor", (DMX, (DM_Y0 + DM_Y1) / 2, DM_Z0 + 0.03), (1.44, DM_Y1 - DM_Y0, 0.10), cocoa, bevel=0.03)
# decorative rosette panel on the grounded dormer apron
B.box("dormer_apron_panel", (DMX, DM_Y1 + 0.085, 8.14), (0.62, 0.035, 0.42), pink, bevel=0.07, segments=2)
C.rosette("dormer_apron_rosette", (DMX, DM_Y1 + 0.125, 8.14), 0.145, cream, gold, petals=6, normal=(0, 1, 0))
# arched dormer window facing front
C.opening_window("dormer_window", (DMX, DM_Y1, 8.82), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.68, 0.98, 0.15,
                 frame_mat=cream, glass_mat=glass_honey, mull_mat=mint, wall_mat=frost_cream, arch="round",
                 n_v=1, n_h=1, frame_r=0.042, trim_mat=pink, trim_r=0.040, sill_mat=cocoa, sill_w=0.94, glass_n=0.05, reveal=True)
# dormer sweets roof: front-facing curved little gable (ridge along Y)
dr, dzs = C.roof_yridge("dormer_roof", DMX, 0.93, DM_Y0 - 0.05, DM_Y1 + 0.24, 9.66, 0.74, roof_rose,
                        p=1.55, q=1.0, thick=0.13, nx=20, ny=8, smooth=True)
# gable infill at dormer front under the curved roof
dpts = [(-0.72, 9.80)] + [(x, dzs(DMX + x) - 0.065) for x in [lerp(-0.72, 0.72, k / 14) for k in range(15)]] + [(0.72, 9.80)]
B.extrude_poly("dormer_gable_infill", dpts, 0.15, frost_cream, origin=(DMX, DM_Y1, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
# pink piped bargeboards along both curved front edges of the dormer roof
for s in (-1, 1):
    pts = [(DMX + s * (0.93 - 1.86 * k / 12), DM_Y1 + 0.22, dzs(DMX + s * (0.93 - 1.86 * k / 12)) + 0.035) for k in range(13)]
    B.tube(f"dormer_barge_{s}", pts, 0.058, 7, pink, smooth=True)
B.tube("dormer_ridge_rope", [(DMX, lerp(DM_Y0 - 0.02, DM_Y1 + 0.27, k / 8), dzs(DMX) + 0.055) for k in range(9)], 0.065, 8, frost_cream, smooth=True)
for k, (yy, gm) in enumerate([(2.56, mint), (2.26, cream), (1.96, pink)]):
    C.gumdrop(f"dormer_ridge_bud_{k}", (DMX, yy, dzs(DMX) + 0.13), 0.07 + 0.01 * k, gm, tall=0.95)
C.rosette("dormer_rosette", (DMX, DM_Y1 + 0.155, 9.87), 0.14, pink, gold, petals=6, normal=(0, 1, 0))

# --- chimney stack with layered cap and pink pots ---------------------------
CHX, CHY = -2.30, -1.28
ch_base = rz(CHY) - 0.70
B.box("chimney_stack", (CHX, CHY, (ch_base + 10.98) / 2), (0.66, 0.60, 10.98 - ch_base), cocoa, bevel=0.055, segments=2)
# wafer brick courses on the stack
for k in range(6):
    zz = ch_base + 0.32 + k * 0.23
    B.box(f"chimney_course_{k}", (CHX, CHY, zz), (0.70, 0.64, 0.055), frost_cream, bevel=0.022)
B.box("chimney_cap_low", (CHX, CHY, 11.02), (0.86, 0.80, 0.12), frost_cream, bevel=0.045, segments=2)
B.box("chimney_cap_top", (CHX, CHY, 11.15), (0.72, 0.66, 0.14), cocoa, bevel=0.045, segments=2)
for k, dx in enumerate((-0.20, 0.20)):
    B.lathe(f"chimney_pot_{k}", [(0.0, 0.0), (0.13, 0.0), (0.13, 0.34), (0.165, 0.38), (0.165, 0.46), (0.10, 0.46), (0.09, 0.14), (0.0, 0.14)], 14, pink if k == 0 else mint, center=(CHX + dx, CHY, 11.22), smooth=True)
# little sugar scroll crest at ridge right + star finial over the bay
for k, (xx, mat, rr0) in enumerate([(2.25, pink, 0.115), (2.55, mint, 0.095), (2.82, cream, 0.08)]):
    C.gumdrop(f"ridge_swirl_bud_{k}", (xx, ROOF_YC, rzf(ROOF_YC) + 0.12), rr0, mat, tall=1.25)
B.sphere_uv("ridge_star_orb", (2.25, ROOF_YC, rzf(ROOF_YC) + 0.52), (0.17, 0.17, 0.17), gold, segments=14, rings=8)
for k in range(8):
    a = TAU * k / 8
    B.crystal(f"ridge_star_ray_{k}", (2.25 + math.cos(a) * 0.18, ROOF_YC, rzf(ROOF_YC) + 0.52 + math.sin(a) * 0.18), (math.cos(a), 0, math.sin(a)), 0.26 if k % 2 == 0 else 0.19, 0.055, 5, gold, seed=4200 + k, twist=0.2, rough=0.12)

# ===========================================================================
# 8. HANGING BOOK-AND-BONBON SIGN + FASCIA LETTERING
# ===========================================================================
B.set_collection("09_Signage")
SGX = 2.62
SGZ = 4.74
arm_x, arm_y = C.sign_arm("hanging_sign_bracket", SGX, FY + 0.16, SGZ, 1.06, choco, finial_mat=gold)
board_c = (SGX, FY + 0.985, SGZ - 0.64)
# rounded book-shaped plaque with scalloped lower edge
bw, bh = 0.50, 0.47
plq = []
for k in range(64):
    a = TAU * k / 64
    u = math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)) * bw
    v = math.copysign(abs(math.sin(a)) ** 0.55, math.sin(a)) * bh + (0.035 * math.cos(6 * a) * abs(math.sin(a)) if math.sin(a) < 0 else 0.0)
    plq.append((u, v))
B.extrude_poly("hanging_sign_board", plq, 0.13, cocoa, origin=board_c, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.045, segments=1)
B.tube("hanging_sign_piping", [(board_c[0] + u * 0.93, board_c[1] + 0.085, board_c[2] + v * 0.93) for u, v in plq[::1]], 0.042, 6, mint, smooth=True, closed=True)
# open book icon (two fanned pages, spine and page lines)
for s in (-1, 1):
    px = board_c[0] + s * 0.14
    B.box(f"sign_book_page_{s}", (px, board_c[1] + 0.10, board_c[2] + 0.15), (0.25, 0.055, 0.25), cream, bevel=0.03, rot=(0, s * 0.11, 0))
    for k in range(3):
        B.box(f"sign_book_line_{s}_{k}", (px + s * 0.012, board_c[1] + 0.132, board_c[2] + 0.09 + k * 0.060), (0.17, 0.018, 0.018), pink if s > 0 else mint, bevel=0.005)
B.box("sign_book_spine", (board_c[0], board_c[1] + 0.10, board_c[2] + 0.145), (0.045, 0.065, 0.255), gold, bevel=0.02)
# wrapped bonbon icon under the book
bx, bz = board_c[0], board_c[2] - 0.165
B.sphere_uv("sign_bonbon_wrap", (bx, board_c[1] + 0.115, bz), (0.10, 0.065, 0.085), pink, segments=14, rings=8)
for s in (-1, 1):
    B.crystal(f"sign_bonbon_twist_{s}", (bx + s * 0.075, board_c[1] + 0.115, bz), (s, 0, 0), 0.125, 0.060, 5, pink, seed=4300 + s, twist=0.5, rough=0.10, tip_ratio=0.4)
C.letters("sign_book_title", "BOOKS", (board_c[0], board_c[1] + 0.145, board_c[2] - 0.325), 0.135, gold, target=1100)
for s in (-1, 1):
    C.chain(f"sign_chain_{s}", (SGX + s * 0.33, arm_y, SGZ - 0.02), (board_c[0] + s * 0.33, board_c[1], SGZ - 0.25), choco, r=0.022, links=3)
# fascia lettering on the cream belt over the shop awning
C.letters("fascia_shop_name", "BONBON BOOKS & SWEETS", (-1.30, FY + 0.285, 3.75), 0.205, choco, extrude=0.028, target=1500)
for s in (-1, 1):
    C.rosette(f"fascia_rosette_{s}", (-1.30 + s * 1.56, FY + 0.27, 3.75), 0.10, pink, mint, petals=6, normal=(0, 1, 0))

# ===========================================================================
# 9. EXPORT, SAVE, RENDER
# ===========================================================================
views = [
    {"name": "hero", "pos": (12.6, 19.0, 8.6), "target": (0.0, 0.0, 5.3), "lens": 44, "samples": 36},
    {"name": "shopfront", "pos": (-2.6, 11.6, 3.7), "target": (-0.8, 2.6, 2.4), "lens": 40, "samples": 36},
    {"name": "roof_detail", "pos": (9.2, 13.2, 11.6), "target": (0.0, 0.8, 8.6), "lens": 46, "samples": 32},
]
C.finish(NAME, views, ground_color=(0.28, 0.24, 0.21), sun_color=(1.0, 0.84, 0.68), sky=(0.52, 0.58, 0.72), sun_energy=3.2, exposure=0.12, ground_z=-0.10)
