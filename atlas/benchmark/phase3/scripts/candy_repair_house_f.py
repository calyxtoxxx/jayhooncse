"""Phase3_CandyHouseF - Ribbon & Ruffle Haberdashery.

A tall narrow three-storey townhouse: striped cloth awnings, a canted bay
window, a little iron balcony, a two-tier mansard roof with dormers and a
large sculpted ribbon-bow pediment crowning the front.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHouseF"
ROOT = B.reset(NAME, seed=8302)

M = palette("p3f", {
    "wafer": ("ct_wafer", 0.72, 1.0),
    "choco": ("ct_choco", 0.62, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
    "lilac": ("ct_lilac", 0.60, 1.0),
    "mint": ("ct_mint", 0.55, 1.0),
}, {
    "glass": (hx("ffc677"), 0.12, 0.0, hx("ff9f45"), 1.45, 0.55),
    "glass_cool": (hx("a9e6e2"), 0.10, 0.0, hx("63d4cb"), 0.75, 0.55),
    "brass": (hx("d8a447"), 0.28, 0.88, None, 0.0, 0.2),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "lamp": (hx("ffe3a0"), 0.3, 0.0, hx("ffbf5e"), 3.2),
    "red": (hx("e0485a"), 0.30, 0.0, None, 0.0, 0.35),
    "pink": (hx("ff9fb8"), 0.34, 0.0, None, 0.0, 0.35),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "blue": (hx("72b9ef"), 0.30, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe374"), 0.32, 0.0, None, 0.0, 0.35),
    "icing": (hx("fff1df"), 0.42, 0.0, None, 0.0, 0.2),
    "ink": (hx("5a2e35"), 0.5, 0.0),
}, lite=("wafer", "choco", "rose"))

Z0, Z1, Z2, Z3 = 0.28, 3.92, 7.34, 10.02


def side_window(name, xc, sign, yc, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, thick=0.26, frame="cream"):
    C.opening_window(name, (xc + sign * 0.13, yc, z0), (0, -sign, 0), (0, 0, 1), (sign, 0, 0), w, h, thick,
                     M[frame], M["glass"], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.056, trim_mat=M[trim], trim_r=0.038, sill_mat=M[frame])


def back_window(name, yc, xw, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, thick=0.26, frame="cream"):
    C.opening_window(name, (xw, yc - 0.13, z0), (1, 0, 0), (0, 0, 1), (0, -1, 0), w, h, thick,
                     M[frame], M["glass"], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.056, trim_mat=M[trim], trim_r=0.038, sill_mat=M[frame])


def ring(z, hx, hy):
    return [(-hx, -hy, z), (hx, -hy, z), (hx, hy, z), (-hx, hy, z)]


# ---------------------------------------------------------------------------
# Plinth and ground storey
# ---------------------------------------------------------------------------
B.box("plinth", (0, 0, 0.14), (6.06, 5.46, 0.28), M["choco"], bevel=0.07, segments=2)
B.box("plinth_top", (0, 0, 0.29), (5.94, 5.34, 0.10), M["cream"], bevel=0.04)
C.wall_x("g_front", -2.9, 2.9, 2.60, 0.26, Z0, Z1,
         [(-2.16, -0.64, 1.04, 3.16), (0.40, 1.48, 0.40, 2.84), (1.84, 2.58, 1.14, 3.10)], M["wafer"])
C.wall_x("g_back", -2.9, 2.9, -2.60, 0.26, Z0, Z1,
         [(-1.95, -0.80, 1.15, 3.05), (0.75, 1.90, 1.15, 3.05)], M["wafer"])
C.wall_y("g_left", -2.9, 0.26, -2.60, 2.60, Z0, Z1,
         [(-1.85, -0.70, 1.15, 3.05), (0.70, 1.85, 1.15, 3.05)], M["wafer"])
C.wall_y("g_right", 2.9, 0.26, -2.60, 2.60, Z0, Z1,
         [(-1.85, -0.70, 1.15, 3.05), (0.70, 1.85, 1.15, 3.05)], M["wafer"])

# ground display windows, door, hardware
rect_window("shop_big", -1.40, 2.60, 1.06, 1.52, 2.08, M, frame="cream", glass="glass", trim="rose", n_v=2, n_h=1, thick=0.26, frame_r=0.062)
rect_window("shop_small", 2.21, 2.60, 1.16, 0.74, 1.90, M, frame="cream", glass="glass", trim="rose", n_v=1, n_h=2, thick=0.26, arch="round", wall="wafer", frame_r=0.052)
door("shop_door", 0.94, 2.60, 0.40, 1.04, 2.40, M, arch="round", leaf="choco", frame="cream", glass="glass", trim="rose", wall="wafer", knob="brass")
steps("shop_steps", 0.94, 2.72, 0.40, 1.30, M["cream"], n=3, rise=0.132)
C.flower_box("big_box", -1.40, 2.88, 0.78, 1.62, 0.30, M["choco"], [M["rose"], M["pink"], M["lilac"], M["lemon"]], M["lime"], n=9)
C.flower_box("small_box", 2.21, 2.88, 0.88, 0.92, 0.27, M["choco"], [M["rose"], M["red"], M["mint"]], M["lime"], n=6)
for i, xw in enumerate((-1.375, 1.325)):
    side_window(f"g_lw{i}", -2.9, -1, xw, 1.15, 1.14, 1.90, "wafer", trim="rose", arch="round")
    side_window(f"g_rw{i}", 2.9, 1, xw, 1.15, 1.14, 1.90, "wafer", trim="rose", arch="round")
    # side flower boxes
    for sx, xc in ((-1, -2.9), (1, 2.9)):
        B.box(f"g_sidebox{sx}{i}", (xc + sx * 0.30, xw, 0.93), (0.27, 1.28, 0.23), M["choco"], bevel=0.05)
        for k in range(7):
            yy = xw - 0.52 + 1.04 * k / 6
            C.gumdrop(f"g_sidedrop{sx}{i}_{k}", (xc + sx * 0.33, yy, 1.04), 0.085 + 0.02 * (k % 2), [M["rose"], M["lilac"], M["mint"], M["pink"]][k % 4])
            B.sphere_uv(f"g_sidelead{sx}{i}_{k}", (xc + sx * 0.35, yy + 0.06, 1.14), (0.05, 0.08, 0.05), M["lime"], segments=8, rings=5)
for i, xw in enumerate((-1.375, 1.325)):
    back_window(f"g_bw{i}", -2.60, xw, 1.15, 1.14, 1.90, "wafer", trim="mint", arch="round")

# chocolate corner posts with frosting bands
for sx in (-2.9, 2.9):
    for sy in (-2.6, 2.6):
        B.box("g_corner", (sx, sy, (Z0 + Z1) / 2), (0.42, 0.42, Z1 - Z0), M["choco"], bevel=0.06, segments=2)
        for zz in (0.52, 2.18, Z1 - 0.22):
            B.box("g_corner_band", (sx, sy, zz), (0.48, 0.48, 0.11), M["cream"], bevel=0.03)

# belt course between ground and first floor
for zz, hh, mm, over in ((Z1, 0.20, "cream", 0.16), (Z1 - 0.13, 0.085, "choco", 0.10)):
    B.box("belt1_xf", (0, 2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt1_xb", (0, -2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt1_yl", (-2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt1_yr", (2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)

# striped fabric awnings (three separate canopies)
C.awning("awn_big", -2.26, -0.54, 2.60, 3.58, 3.30, 2.93, 8, M["rose"], M["cream"], M["mint"], M["brass"], sag=0.09, valance_drop=0.28, scroll_xs=[-2.16, -0.64], wall_y=2.62)
C.awning("awn_door", 0.40, 1.48, 2.60, 3.36, 3.34, 3.02, 5, M["lilac"], M["cream"], M["rose"], M["brass"], sag=0.075, valance_drop=0.22, scroll_xs=[0.48, 1.40], wall_y=2.62)
C.awning("awn_small", 1.72, 2.70, 2.60, 3.40, 3.27, 2.99, 4, M["mint"], M["cream"], M["rose"], M["brass"], sag=0.07, valance_drop=0.20, scroll_xs=[1.80, 2.62], wall_y=2.62)

# shop fascia
signboard("fascia", (0.0, 2.79, 3.66), 4.30, 0.44, M, board="choco", frame="brass", text="RIBBON & RUFFLE", text_mat="gold", text_size=0.255, depth=0.11, r=0.10)
for s in (-1, 1):
    for xx in (s * 2.18,):
        B.sphere_uv(f"fascia_bead{s}", (xx, 2.86, 3.66), (0.095, 0.075, 0.095), M["gold"], segments=12, rings=7)

# ---------------------------------------------------------------------------
# First floor: bay window, French door + balcony, right window, side windows
# ---------------------------------------------------------------------------
C.wall_x("f1_front", -2.9, 2.9, 2.60, 0.26, Z1, Z2,
         [(-2.25, -0.55, 4.56, 6.98), (0.38, 1.50, 4.34, 6.70), (2.04, 2.68, 4.95, 6.56)], M["rose"])
C.wall_x("f1_back", -2.9, 2.9, -2.60, 0.26, Z1, Z2,
         [(-2.12, -1.02, 4.92, 6.66), (0.42, 1.52, 4.92, 6.66)], M["rose"])
C.wall_y("f1_left", -2.9, 0.26, -2.60, 2.60, Z1, Z2,
         [(-1.90, -0.80, 4.92, 6.56), (0.55, 1.65, 4.92, 6.56)], M["rose"])
C.wall_y("f1_right", 2.9, 0.26, -2.60, 2.60, Z1, Z2,
         [(-1.90, -0.80, 4.92, 6.56), (0.55, 1.65, 4.92, 6.56)], M["rose"])

# canted bay window projecting from the left two-thirds of the front
BAY_X, BAY_Y = -1.40, 2.60
bay_front = bay_window("bay", BAY_X, BAY_Y + 0.13, 4.42, 7.03, 1.70, 0.82, M, wall="cream", frame="cream", glass="glass",
                       trim="choco", roof_mat="lilac", panels=3, peak=0.66, base_h=0.34, crown_h=0.24)
C.flower_box("bay_box", BAY_X, BAY_Y + 0.82 + 0.14, 4.44, 1.55, 0.28, M["choco"], [M["rose"], M["pink"], M["lilac"], M["lemon"], M["mint"]], M["lime"], n=9)

# French door onto the little balcony
door("french_door", 0.94, 2.60, 4.34, 1.06, 2.36, M, arch="round", leaf="choco", frame="cream", glass="glass", trim="lilac", wall="rose", knob="brass")
# balcony slab, curved brackets, railing
B.box("balcony_slab", (0.94, 2.98, 4.29), (1.58, 0.96, 0.16), M["cream"], bevel=0.06, segments=2)
B.box("balcony_under", (0.94, 2.98, 4.18), (1.34, 0.80, 0.10), M["choco"], bevel=0.04)
for s in (-1, 1):
    scroll_bracket(f"balcony_scroll{s}", 0.94 + s * 0.62, 2.68, 4.18, 0.30, 0.42, M["brass"], side=s * 0.5, r=0.055)
railing("balc_front", (0.21, 3.40), (1.67, 3.40), 4.37, 0.86, M, rail="cream", baluster="rose", r_top=0.060)
railing("balc_l", (0.21, 2.72), (0.21, 3.40), 4.37, 0.86, M, rail="cream", baluster="lilac", r_top=0.060)
railing("balc_r", (1.67, 2.72), (1.67, 3.40), 4.37, 0.86, M, rail="cream", baluster="lilac", r_top=0.060)
for px in (0.21, 1.67):
    turned_post(f"balc_post{px}", px, 3.40, 4.37, 5.42, 0.060, M, body="cream", stripe="rose", spiral=True)
# little thread basket on the balcony
B.lathe("balc_basket", [(0.0, 0.0), (0.14, 0.0), (0.19, 0.10), (0.20, 0.24), (0.18, 0.25), (0.17, 0.12), (0.12, 0.03), (0.0, 0.03)], 14, M["choco"], center=(1.33, 3.10, 4.37), smooth=True)
for k, mm in enumerate(("rose", "mint", "lemon", "lilac")):
    B.sphere_uv(f"balc_yarn{k}", (1.24 + 0.08 * k, 3.10 + 0.05 * (k % 2), 4.63 + 0.025 * ((k * 3) % 2)), (0.085, 0.085, 0.085), M[mm], segments=12, rings=7)

rect_window("f1_win_r", 2.36, 2.60, 4.97, 0.62, 1.59, M, frame="cream", glass="glass", trim="lilac", n_v=1, n_h=2, thick=0.26, arch="round", wall="rose", frame_r=0.048, trim_r=0.034)
for i, yw in enumerate((-1.35, 1.10)):
    side_window(f"f1_lw{i}", -2.9, -1, yw, 4.92, 1.10, 1.64, "rose", trim="lilac", arch="round")
    side_window(f"f1_rw{i}", 2.9, 1, yw, 4.92, 1.10, 1.64, "rose", trim="lilac", arch="round")
    B.box(f"f1_sidebox_l{i}", (-3.20, yw, 4.70), (0.27, 1.24, 0.23), M["choco"], bevel=0.05)
    B.box(f"f1_sidebox_r{i}", (3.20, yw, 4.70), (0.27, 1.24, 0.23), M["choco"], bevel=0.05)
    for k in range(7):
        yy = yw - 0.5 + 1.0 * k / 6
        C.gumdrop(f"f1_sd_l{i}_{k}", (-3.22, yy, 4.81), 0.08 + 0.02 * (k % 2), [M["rose"], M["lilac"], M["mint"], M["pink"]][k % 4])
        C.gumdrop(f"f1_sd_r{i}_{k}", (3.22, yy, 4.81), 0.08 + 0.02 * (k % 2), [M["rose"], M["lilac"], M["mint"], M["pink"]][(k + 2) % 4])
for i, xw in enumerate((-1.57, 0.97)):
    back_window(f"f1_bw{i}", -2.60, xw, 4.92, 1.10, 1.74, "rose", trim="lilac", arch="round")
    B.box(f"f1_b_backbox{i}", (xw, -2.86, 4.68), (1.22, 0.26, 0.22), M["choco"], bevel=0.05)
    for k in range(7):
        C.gumdrop(f"f1_b_backdrop{i}_{k}", (xw - 0.50 + k / 6, -2.88, 4.79), 0.08 + 0.02 * (k % 2), [M["rose"], M["lilac"], M["mint"]][k % 3])

# belt course between first and second floor
for zz, hh, mm, over in ((Z2, 0.22, "cream", 0.18), (Z2 - 0.14, 0.09, "lilac", 0.11), (Z2 + 0.12, 0.08, "choco", 0.20)):
    B.box("belt2_xf", (0, 2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt2_xb", (0, -2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt2_yl", (-2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt2_yr", (2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)

# ---------------------------------------------------------------------------
# Second floor (lilac plaster) with three tall front windows
# ---------------------------------------------------------------------------
F2X = (-2.225, -1.275), (-0.475, 0.475), (1.275, 2.225)
C.wall_x("f2_front", -2.9, 2.9, 2.60, 0.26, Z2, Z3, [(a, b, 8.06, 9.78) for a, b in F2X], M["lilac"])
C.wall_x("f2_back", -2.9, 2.9, -2.60, 0.26, Z2, Z3, [(a, b, 8.06, 9.78) for a, b in F2X], M["lilac"])
C.wall_y("f2_left", -2.9, 0.26, -2.60, 2.60, Z2, Z3, [(-1.95, -0.85, 8.06, 9.66), (0.55, 1.65, 8.06, 9.66)], M["lilac"])
C.wall_y("f2_right", 2.9, 0.26, -2.60, 2.60, Z2, Z3, [(-1.95, -0.85, 8.06, 9.66), (0.55, 1.65, 8.06, 9.66)], M["lilac"])

for i, (a, b) in enumerate(F2X):
    xw = (a + b) / 2
    rect_window(f"f2_frontwin{i}", xw, 2.60, 8.08, 0.95, 1.68, M, frame="cream", glass="glass", trim="rose", n_v=1, n_h=1,
                thick=0.26, arch="round", wall="lilac", frame_r=0.056, pediment="arch" if i == 1 else None)
    C.flower_box(f"f2_box{i}", xw, 2.88, 7.84, 1.02, 0.28, M["choco"], [M["rose"], M["pink"], M["mint"], M["lemon"], M["lilac"]], M["lime"], n=7)
    back_window(f"f2_backwin{i}", -2.60, xw, 8.08, 0.95, 1.68, "lilac", trim="mint", arch="round")
    B.box(f"f2_backbox{i}", (xw, -2.88, 7.83), (1.04, 0.27, 0.23), M["choco"], bevel=0.05)
    for k in range(6):
        C.gumdrop(f"f2_backdrop{i}_{k}", (xw - 0.40 + 0.16 * k, -2.90, 7.94), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"]][k % 3])
for i, yw in enumerate((-1.40, 1.10)):
    side_window(f"f2_lw{i}", -2.9, -1, yw, 8.06, 1.10, 1.60, "lilac", trim="mint", arch="round")
    side_window(f"f2_rw{i}", 2.9, 1, yw, 8.06, 1.10, 1.60, "lilac", trim="mint", arch="round")
    for sx, xc, tag in ((-1, -2.9, "l"), (1, 2.9, "r")):
        B.box(f"f2_sidebox_{tag}{i}", (xc + sx * 0.30, yw, 7.82), (0.27, 1.24, 0.22), M["choco"], bevel=0.05)
        for k in range(7):
            yy = yw - 0.5 + 1.0 * k / 6
            C.gumdrop(f"f2_sd_{tag}{i}_{k}", (xc + sx * 0.32, yy, 7.93), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["pink"], M["lemon"]][k % 4])

# upper storey corner pilasters / quoins
for sx in (-2.9, 2.9):
    for sy in (-2.6, 2.6):
        B.box("upper_quoin", (sx, sy, (Z1 + Z3) / 2 + 0.1), (0.28, 0.28, Z3 - Z1 - 0.1), M["cream"], bevel=0.05)
        for k in range(7):
            zz = Z1 + 0.42 + k * 0.86
            if zz < Z3 - 0.1:
                B.box("upper_quoin_block", (sx, sy, zz), (0.34, 0.34, 0.24), M["rose"] if k % 2 else M["mint"], bevel=0.04)
# pilasters framing the central front bay of the second storey
for sx in (-0.58, 0.58):
    B.box("f2_pilaster", (sx, 2.755, (Z2 + Z3) / 2), (0.20, 0.12, Z3 - Z2 - 0.2), M["cream"], bevel=0.04)
    for zz in (Z2 + 0.35, Z3 - 0.35):
        B.box("f2_pil_cap", (sx, 2.77, zz), (0.28, 0.17, 0.16), M["rose"], bevel=0.04)

# top cornice
for zz, hh, mm, over in ((Z3 + 0.02, 0.22, "cream", 0.26), (Z3 + 0.18, 0.10, "rose", 0.32), (Z3 - 0.10, 0.08, "choco", 0.16)):
    B.box("cornice_xf", (0, 2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.055)
    B.box("cornice_xb", (0, -2.60, zz), (5.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.055)
    B.box("cornice_yl", (-2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.055)
    B.box("cornice_yr", (2.9, 0, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.055)
# dentil beads under the cornice
for k in range(27):
    xx = -2.8 + 5.6 * k / 26
    B.sphere_uv(f"dentil_f{k}", (xx, 2.86, Z3 - 0.075), (0.075, 0.075, 0.075), M["cream"] if k % 2 else M["rose"], segments=8, rings=5)
    B.sphere_uv(f"dentil_b{k}", (xx, -2.86, Z3 - 0.075), (0.075, 0.075, 0.075), M["cream"] if k % 2 else M["rose"], segments=8, rings=5)

# ---------------------------------------------------------------------------
# Mansard roof: steep lower skirt + curved upper cap, scales, dormers, bow
# ---------------------------------------------------------------------------
BHX, BHY, THX, THY = 3.12, 2.82, 2.30, 1.98
MB, MT = Z3 + 0.10, 11.46
ob = ring(Z3 + 0.10, BHX, BHY)
ot = ring(MT, THX, THY)
ib = ring(Z3 + 0.10, BHX - 0.18, BHY - 0.18)
it = ring(MT, THX - 0.18, THY - 0.18)
verts = ob + ot + ib + it
faces = []
for i in range(4):
    j = (i + 1) % 4
    faces.append((i, j, 4 + j, 4 + i))           # outer slope
    faces.append((8 + i, 12 + i, 12 + j, 8 + j)) # inner slope
    faces.append((4 + i, 4 + j, 12 + j, 12 + i)) # top rim
    faces.append((i, 8 + i, 8 + j, j))           # bottom rim
B.mesh_obj("mansard_skirt", verts, faces, M["rose"], smooth=False, bevel=0.0)
# hip ribs
for i in range(4):
    B.tube(f"mansard_hip{i}", [ob[i], ot[i]], 0.085, 8, M["cream"], smooth=True)
    C.gumdrop(f"mansard_hipknob{i}", (ot[i][0], ot[i][1], MT), 0.16, M["cream"], tall=1.3)
# cornice band at mansard top
for zz, hh, mm, over in ((MT - 0.05, 0.17, "cream", 0.14), (MT - 0.19, 0.075, "lilac", 0.17)):
    B.box("mansard_cornice_xf", (0, (THY + over), zz), (2 * (THX + over), 0.18 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("mansard_cornice_xb", (0, -(THY + over), zz), (2 * (THX + over), 0.18 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("mansard_cornice_yl", (-(THX + over), 0, zz), (0.18 + 2 * over, 2 * (THY + over), hh), M[mm], bevel=0.05)
    B.box("mansard_cornice_yr", ((THX + over), 0, zz), (0.18 + 2 * over, 2 * (THY + over), hh), M[mm], bevel=0.05)


def planar_scales(name, base, top, rows, cols, scale, mat, thick=0.045, lift=0.04):
    """Scalloped shingles on a straight sloped roof plane running along X."""
    b, t = Vector(base), Vector(top)
    V = (t - b).normalized()
    U = Vector((1, 0, 0))
    N = U.cross(V).normalized()
    if N.y < 0:
        N = -N
    width = 2 * (abs(b.x - t.x) * 0 + (t.x - base[0])) if False else (top[3] if len(top) > 3 else 2 * abs(base[0]))
    x0, x1 = -abs(base[0]), abs(base[0])
    spacing = (x1 - x0) / cols
    for r in range(rows):
        tt = (r + 0.52) / rows
        c0 = b.lerp(t, tt) + N * lift
        # shrink rows to the trapezoid width at this height
        half = abs(base[0]) + (abs(top[0]) - abs(base[0])) * tt
        for c in range(cols + (r % 2)):
            cx = -half + spacing * (c + 0.54 - 0.5 * (r % 2))
            if cx > half - spacing * 0.3 or cx < -half + spacing * 0.3:
                continue
            pts = [(-scale * 0.5, 0.0), (scale * 0.5, 0.0)] + [(math.cos(PI * k / 4) * scale * 0.5, -math.sin(PI * k / 4) * scale * 0.80) for k in range(5)]
            B.extrude_poly(f"{name}_{r}_{c}", pts, thick, mat, origin=(cx, c0.y, c0.z), U=tuple(U), V=tuple(V), N=tuple(N))


plantar = dict(rows=4, cols=13, scale=0.37)
planar_scales("man_scales_front", (BHX - 0.10, BHY - 0.02, Z3 + 0.12), (THX - 0.05, THY - 0.02, MT - 0.05), mat=M["cream"], thick=0.05, lift=0.06, rows=4, cols=12, scale=0.40)
planar_scales("man_scales_back", (BHX - 0.10, -(BHY - 0.02), Z3 + 0.12), (THX - 0.05, -(THY - 0.02), MT - 0.05), mat=M["cream"], thick=0.05, lift=0.06, rows=4, cols=12, scale=0.40)
# side slopes get rows of bead tiles instead of scallops (reads as pleated fabric)
for sx in (-1, 1):
    for r in range(4):
        tt = (r + 0.55) / 4
        xx = sx * ((BHX - 0.12) + ((THX - 0.06) - (BHX - 0.12)) * tt) + sx * 0.05
        zz = (Z3 + 0.14) + (MT - 0.10 - (Z3 + 0.14)) * tt
        hy = BHY + (THY - BHY) * tt - 0.15
        B.tube(f"man_side_pleat{sx}_{r}", [(xx, -hy + 0.3 * hy * k / 6, zz) for k in range(7)], 0.055, 7, M["cream"], smooth=True)

# curved upper cap
CAP_Z = MT - 0.06
cap, zcap = C.roof_xridge("roof_cap", -THX - 0.06, THX + 0.06, 0.0, THY + 0.08, CAP_Z, 0.86, M["mint"], p=2.2, q=1.0, thick=0.17, nx=14, ny=24)
C.fish_scales("cap_scales_f", -THX + 0.18, THX - 0.18, 0.0, THY + 0.08, CAP_Z, 0.86, M["cream"], rows=3, cols=10, scale=0.42, p=2.2, y_sign=1, thick=0.05)
C.fish_scales("cap_scales_b", -THX + 0.18, THX - 0.18, 0.0, THY + 0.08, CAP_Z, 0.86, M["lilac"], rows=3, cols=10, scale=0.42, p=2.2, y_sign=-1, thick=0.05)
for sg in (-1, 1):
    B.tube(f"cap_eave{sg}", [(-THX - 0.06 + (2 * THX + 0.12) * k / 24, sg * (THY + 0.09), CAP_Z) for k in range(25)], 0.085, 8, M["cream"], smooth=True)
    for k in range(11):
        C.gumdrop(f"cap_eavedrop{sg}_{k}", (-THX + 0.25 + (2 * THX - 0.5) * k / 10, sg * (THY + 0.11), CAP_Z - 0.09), 0.085, [M["rose"], M["cream"], M["mint"]][k % 3])
RIDGE_Z = CAP_Z + 0.86
B.tube("cap_ridge", [(-THX - 0.10, 0, RIDGE_Z + 0.02), (THX + 0.10, 0, RIDGE_Z + 0.02)], 0.095, 10, M["cream"], smooth=True)
for k in range(11):
    xx = -THX + 0.2 + (2 * THX - 0.4) * k / 10
    B.sphere_uv(f"cap_ridgebead{k}", (xx, 0, RIDGE_Z + 0.11), (0.085, 0.085, 0.08), M["rose"] if k % 2 else M["mint"], segments=10, rings=6)
for sg in (-1, 1):
    C.gumdrop(f"cap_finial{sg}", (sg * (THX + 0.05), 0, RIDGE_Z + 0.02), 0.19, M["gold"], tall=1.6)

# dormers on the front mansard slope
for i, dx in enumerate((-1.12, 1.12)):
    dz = 10.52
    ys = BHY + (THY - BHY) * ((dz + 0.62 - (Z3 + 0.10)) / (MT - (Z3 + 0.10)))
    B.box(f"dormer_body{i}", (dx, ys - 0.28, dz + 0.62), (0.94, 1.20, 1.22), M["cream"], bevel=0.07, segments=2)
    B.box(f"dormer_back{i}", (dx, ys - 0.86, dz + 0.60), (0.74, 0.30, 1.02), M["lilac"], bevel=0.05)
    # arched face panel
    pts = [(-0.47, 0.0), (0.47, 0.0), (0.47, 0.88)] + [(math.cos(PI * k / 12) * 0.47, 0.88 + math.sin(PI * k / 12) * 0.30) for k in range(1, 12)] + [(-0.47, 0.88)]
    B.extrude_poly(f"dormer_face{i}", pts, 0.12, M["rose"], origin=(dx, ys + 0.36, dz + 0.02), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04)
    C.opening_window(f"dormer_win{i}", (dx, ys + 0.36, dz + 0.15), (1, 0, 0), (0, 0, 1), (0, 0.02, 1) if False else (0, 1, 0), 0.58, 0.88, 0.16,
                     M["cream"], M["glass"], mull_mat=M["cream"], arch="round", n_v=1, n_h=1, frame_r=0.046, trim_mat=M["lilac"], trim_r=0.032, sill_mat=M["cream"])
    # bow-shaped hood over dormer
    B.tube(f"dormer_hood{i}", [(dx - 0.50, ys + 0.46, dz + 0.92), (dx - 0.42, ys + 0.48, dz + 1.18), (dx, ys + 0.50, dz + 1.38), (dx + 0.42, ys + 0.48, dz + 1.18), (dx + 0.50, ys + 0.46, dz + 0.92)], 0.07, 8, M["lilac"], smooth=True)
    C.gumdrop(f"dormer_knob{i}", (dx, ys + 0.50, dz + 1.38), 0.14, M["gold"])
    # tiny bow at the hood apex
    for sxx in (-1, 1):
        ptsb = [(0.0, 0.0), (sxx * 0.10, 0.14), (sxx * 0.24, 0.10), (sxx * 0.20, -0.02), (sxx * 0.24, -0.13), (sxx * 0.10, -0.14)]
        if sxx < 0:
            ptsb = ptsb[::-1]
        B.extrude_poly(f"dormer_bow{i}_{sxx}", [(u * 1.3, v * 1.3) for u, v in ptsb], 0.07, M["rose"], origin=(dx, ys + 0.52, dz + 1.52), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
    B.sphere_uv(f"dormer_bowknot{i}", (dx, ys + 0.58, dz + 1.52), (0.07, 0.06, 0.09), M["gold"], segments=10, rings=6)
    # little sill flower box
    B.box(f"dormer_box{i}", (dx, ys + 0.50, dz + 0.04), (0.78, 0.22, 0.19), M["choco"], bevel=0.04)
    for k in range(5):
        C.gumdrop(f"dormer_drop{i}_{k}", (dx - 0.30 + 0.15 * k, ys + 0.53, dz + 0.12), 0.065, [M["rose"], M["mint"], M["lemon"]][k % 3])

# ---------------------------------------------------------------------------
# The ribbon-bow pediment crowning the front roof
# ---------------------------------------------------------------------------
PED_Y = 2.07
# scrolled plinth / pediment base
B.box("ped_base", (0, PED_Y - 0.02, 11.50), (1.10, 0.34, 0.34), M["cream"], bevel=0.08, segments=2)
B.box("ped_base2", (0, PED_Y + 0.02, 11.68), (0.74, 0.30, 0.16), M["lilac"], bevel=0.06)
bow_ornament("bow_pediment", (0, PED_Y + 0.20, 12.02), 1.0, M, loop="rose", inner="lilac", edge="cream", knot="gold", tail="mint", depth=0.20)
# side curls of the pediment scroll
for sg in (-1, 1):
    pts = [(sg * 0.48, PED_Y + 0.12, 11.48), (sg * 0.62, PED_Y + 0.16, 11.58), (sg * 0.70, PED_Y + 0.18, 11.74), (sg * 0.62, PED_Y + 0.18, 11.90), (sg * 0.52, PED_Y + 0.18, 11.86), (sg * 0.50, PED_Y + 0.18, 11.74)]
    B.tube(f"ped_scroll{sg}", pts, [0.075, 0.07, 0.06, 0.052, 0.042, 0.034], 8, M["gold"], smooth=True)
    C.gumdrop(f"ped_side_pearl{sg}", (sg * 0.52, PED_Y + 0.16, 11.90), 0.10, M["mint"])

# central ridge finial: a golden thread spool wound with rose thread
SPX, SPY, SPZ = 0.0, 0.0, RIDGE_Z + 0.06
B.tube("spool_stem", [(SPX, SPY, SPZ - 0.05), (SPX, SPY, SPZ + 0.24)], 0.085, 10, M["brass"], smooth=True)
B.lathe("spool_body", [(0.0, 0.0), (0.17, 0.0), (0.17, 0.08), (0.23, 0.10), (0.23, 0.56), (0.17, 0.58), (0.17, 0.66), (0.0, 0.66)], 20, M["rose"], center=(SPX, SPY, SPZ + 0.22), smooth=True)
for zz in (0.22 + 0.08, 0.22 + 0.56):
    B.lathe(f"spool_flange{zz}", [(0.16, -0.035), (0.255, -0.025), (0.255, 0.025), (0.16, 0.035)], 20, M["cream"], center=(SPX, SPY, SPZ + zz), smooth=True)
for k in range(6):
    a = TAU * k / 6
    B.tube(f"spool_wind{k}", [(math.cos(a) * 0.225, math.sin(a) * 0.225, SPZ + 0.32 + 0.03 * j) for j in range(6)], 0.026, 6, M["cream"], smooth=True)
B.sphere_uv("spool_ball", (SPX, SPY, SPZ + 0.99), (0.14, 0.14, 0.15), M["gold"], segments=16, rings=9)
B.lathe("spool_needle", [(0.0, 0.0), (0.05, 0.0), (0.05, 0.05), (0.016, 0.10), (0.016, 0.46), (0.0, 0.50)], 10, M["brass"], center=(SPX, SPY, SPZ + 1.0), smooth=True)

# hanging spool sign on the right wall corner
sax, say = C.sign_arm("spool_arm", 2.42, 2.62, 5.06, 1.05, M["brass"], finial_mat=M["gold"])
spx, spy, spz = 2.42, 3.28, 4.40
B.lathe("hang_spool_body", [(0.0, 0.0), (0.22, 0.0), (0.24, 0.05), (0.24, 0.56), (0.22, 0.62), (0.0, 0.62)], 20, M["rose"], center=(spx, spy, spz - 0.31), smooth=True)
for dz in (-0.31, 0.31):
    B.lathe(f"hang_spool_flange{dz}", [(0.16, -0.04), (0.325, -0.03), (0.325, 0.03), (0.16, 0.04)], 22, M["cream"], center=(spx, spy, spz + dz), smooth=True)
B.ring_torus("hang_spool_ring", (spx, spy, spz + 0.40), 0.09, 0.028, M["brass"], segments=18, sides=6, axis="Y")
C.chain("hang_chain", (sax, say, 5.06), (spx, spy, spz + 0.49), M["brass"], r=0.026, links=4)
for k in range(5):
    zz = -0.22 + k * 0.11
    B.ring_torus(f"hang_spool_wind{k}", (spx, spy, spz + zz), 0.245, 0.025, M["cream"], segments=20, sides=5)

# a few decorative sugar pearls along the bay roof ridge
for k, (px, py, pz) in enumerate(((BAY_X - 0.22, BAY_Y + 0.9, 7.69), (BAY_X + 0.22, BAY_Y + 0.9, 7.69))):
    B.sphere_uv(f"bay_peak_bead{k}", (px, py, pz + 0.12), (0.075, 0.075, 0.075), M["gold"], segments=10, rings=6)

scale_xy(0.93, 0.935)
views = [
    {"name": "hero", "pos": (9.8, 20.4, 7.2), "target": (0.0, 0.3, 6.55), "lens": 36},
    {"name": "roof_detail", "pos": (8.4, 12.6, 13.2), "target": (0.0, 1.2, 9.6), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.24, 0.23, 0.26), sun_color=(1.0, 0.84, 0.69),
                      sky=(0.52, 0.56, 0.74), sun_energy=3.3, exposure=0.11, ground_z=-0.10, target_tris=62000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
