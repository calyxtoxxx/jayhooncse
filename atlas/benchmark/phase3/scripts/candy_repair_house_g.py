"""Phase3_CandyHouseG - Marzipan Inn & Tea Garden.

Wide two-storey inn with a full-width covered veranda, two projecting
frosting gables, a striped main roof, a marzipan teapot ridge finial, brick
wafer chimney, hanging lanterns and tea-garden tubs.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHouseG"
ROOT = B.reset(NAME, seed=8303)

M = palette("p3g", {
    "wafer": ("ct_wafer", 0.72, 1.0),
    "choco": ("ct_choco", 0.62, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
    "mint": ("ct_mint", 0.55, 1.0),
    "lilac": ("ct_lilac", 0.60, 1.0),
}, {
    "glass": (hx("ffc677"), 0.12, 0.0, hx("ff9f45"), 1.40, 0.55),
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
    "tea": (hx("b5652e"), 0.28, 0.0, None, 0.0, 0.4),
    "ink": (hx("5a2e35"), 0.5, 0.0),
}, lite=("wafer", "choco", "cream", "lilac"))

Z0, Z1, ZG = 0.34, 3.82, 6.84


def side_window(name, xc, sign, yc, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, frame="cream"):
    C.opening_window(name, (xc + sign * 0.13, yc, z0), (0, -sign, 0), (0, 0, 1), (sign, 0, 0), w, h, 0.26,
                     M[frame], M["glass"], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.058, trim_mat=M[trim], trim_r=0.040, sill_mat=M[frame])


def back_window(name, yc, xw, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, frame="cream"):
    C.opening_window(name, (xw, yc - 0.13, z0), (1, 0, 0), (0, 0, 1), (0, -1, 0), w, h, 0.26,
                     M[frame], M["glass"], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.058, trim_mat=M[trim], trim_r=0.040, sill_mat=M[frame])


# ---------------------------------------------------------------------------
# Ground storey shell
# ---------------------------------------------------------------------------
B.box("plinth", (0, -0.1, 0.17), (7.86, 5.46, 0.34), M["choco"], bevel=0.08, segments=2)
B.box("plinth_cap", (0, -0.1, 0.35), (7.74, 5.34, 0.09), M["cream"], bevel=0.04)
C.wall_x("g_front", -3.8, 3.8, 2.50, 0.26, Z0, Z1,
         [(-3.08, -2.02, 0.70, 3.04), (-1.72, -0.50, 1.24, 3.12), (0.92, 2.88, 1.22, 3.12)], M["wafer"])
C.wall_x("g_back", -3.8, 3.8, -2.70, 0.26, Z0, Z1,
         [(-2.85, -1.65, 1.20, 3.05), (-0.55, 0.65, 1.20, 3.05), (1.70, 2.90, 1.20, 3.05)], M["wafer"])
C.wall_y("g_left", -3.8, 0.26, -2.70, 2.50, Z0, Z1,
         [(-2.20, -1.05, 1.20, 3.05), (-0.35, 0.80, 1.20, 3.05), (1.35, 2.10, 1.35, 3.05)], M["wafer"])
C.wall_y("g_right", 3.8, 0.26, -2.70, 2.50, Z0, Z1,
         [(-2.20, -1.05, 1.20, 3.05), (-0.35, 0.80, 1.20, 3.05), (1.30, 2.15, 1.35, 3.05)], M["wafer"])

# corner timber posts
for sx in (-3.8, 3.8):
    for sy in (-2.7, 2.5):
        B.box("g_post", (sx, sy, (Z0 + Z1) / 2), (0.40, 0.40, Z1 - Z0), M["choco"], bevel=0.06, segments=2)
        for zz in (0.56, 2.05, Z1 - 0.22):
            B.box("g_post_band", (sx, sy, zz), (0.46, 0.46, 0.11), M["cream"], bevel=0.03)
# storey belt
for zz, hh, mm, over in ((Z1, 0.22, "cream", 0.16), (Z1 - 0.14, 0.09, "choco", 0.10)):
    B.box("belt_xf", (0, 2.50, zz), (7.6 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_xb", (0, -2.70, zz), (7.6 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_yl", (-3.8, -0.1, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_yr", (3.8, -0.1, zz), (0.26 + 2 * over, 5.2 + 2 * over, hh), M[mm], bevel=0.05)

# ground front door and shop windows
door("inn_door", -2.55, 2.50, 0.70, 1.06, 2.34, M, arch="round", leaf="choco", frame="cream", glass="glass", trim="rose", wall="wafer", knob="brass")
rect_window("tap_window", -1.11, 2.50, 1.26, 1.22, 1.84, M, frame="cream", glass="glass", trim="mint", n_v=1, n_h=1, thick=0.26, arch="round", wall="wafer", frame_r=0.060)
rect_window("tearoom_window", 1.90, 2.50, 1.24, 1.86, 1.88, M, frame="cream", glass="glass", trim="rose", n_v=3, n_h=1, thick=0.26, frame_r=0.062)
# stained-glass transom roundels on the tea-room window
for k in range(3):
    xg = 1.90 - 0.62 + k * 0.62
    B.sphere_uv(f"transom_gem{k}", (xg, 2.66, 2.70), (0.135, 0.05, 0.135), M[["rose", "mint", "lemon"][k]], segments=16, rings=8)
C.flower_box("tap_box", -1.11, 2.78, 0.98, 1.30, 0.30, M["choco"], [M["rose"], M["pink"], M["mint"], M["lemon"], M["lilac"]], M["lime"], n=8)
C.flower_box("tearoom_box", 1.90, 2.78, 0.96, 1.98, 0.30, M["choco"], [M["rose"], M["pink"], M["mint"], M["lemon"], M["lilac"], M["blue"]], M["lime"], n=11)

# side and back ground windows
for i, yw in enumerate((-1.625, 0.225, 1.725)):
    side_window(f"g_lw{i}", -3.8, -1, yw, 1.20, 1.15 if i < 2 else 0.75, 1.82, "wafer", trim="mint" if i != 2 else "rose", arch="round" if i != 2 else None, frame="cream")
    side_window(f"g_rw{i}", 3.8, 1, yw, 1.20, 1.15 if i < 2 else 0.85, 1.82, "wafer", trim="mint" if i != 2 else "rose", arch="round" if i != 2 else None, frame="cream")
for i, xw in enumerate((-2.25, 0.05, 2.30)):
    back_window(f"g_bw{i}", -2.70, xw, 1.20, 1.20, 1.82, "wafer", trim="lilac", arch="round")
    B.box(f"g_backbox{i}", (xw, -2.97, 0.97), (1.28, 0.27, 0.22), M["choco"], bevel=0.05)
    for k in range(7):
        C.gumdrop(f"g_backdrop{i}_{k}", (xw - 0.54 + 0.18 * k, -2.99, 1.08), 0.085 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"], M["pink"]][k % 4])

# ---------------------------------------------------------------------------
# Upper storey: main volume + two projecting front wings
# ---------------------------------------------------------------------------
WX0, WX1, WY = -3.8, 3.8, 3.12       # upper front wing plane
LW0, LW1 = -3.72, -0.38               # left wing span
RW0, RW1 = 0.58, 3.72                 # right wing span
# main front wall at y=2.50 (center bay only visible; full wall behind wings)
C.wall_x("u_main_front", -3.8, 3.8, 2.50, 0.26, Z1, ZG, [(-0.24, 0.44, 4.98, 6.28)], M["cream"])
C.wall_x("u_back", -3.8, 3.8, -2.70, 0.26, Z1, ZG,
         [(-3.05, -1.90, 4.98, 6.58), (-0.58, 0.58, 4.90, 6.58), (1.90, 3.05, 4.98, 6.58)], M["cream"])
C.wall_y("u_left", -3.8, 0.26, -2.70, 2.50, Z1, ZG,
         [(-2.35, -1.20, 4.98, 6.58), (-0.30, 0.85, 4.98, 6.58), (1.30, 2.30, 4.98, 6.58)], M["cream"])
C.wall_y("u_right", 3.8, 0.26, -2.70, 2.50, Z1, ZG,
         [(-2.35, -1.20, 4.98, 6.58), (-0.30, 0.85, 4.98, 6.58), (1.30, 2.30, 4.98, 6.58)], M["cream"])
# wing front walls
C.wall_x("u_lwing_front", LW0, LW1, WY, 0.26, Z1, ZG, [(-2.72, -1.62, 4.86, 6.48)], M["cream"])
C.wall_x("u_rwing_front", RW0, RW1, WY, 0.26, Z1, ZG, [(0.98, 1.98, 4.86, 6.48), (2.46, 3.36, 4.90, 6.48)], M["cream"])
# wing return side walls
C.wall_y("u_lwing_side_l", LW0, 0.26, 2.50, WY - 0.13, Z1, ZG, [], M["cream"])
C.wall_y("u_lwing_side_r", LW1, 0.26, 2.50, WY - 0.13, Z1, ZG, [], M["cream"])
C.wall_y("u_rwing_side_l", RW0, 0.26, 2.50, WY - 0.13, Z1, ZG, [], M["cream"])
C.wall_y("u_rwing_side_r", RW1, 0.26, 2.50, WY - 0.13, Z1, ZG, [], M["cream"])
# wing gable triangles above ZG up to roof peak
EAVE_G, RISE_G = ZG - 0.06, 2.58
for tag, xc, hw, wallmat in (("l", (LW0 + LW1) / 2, (LW1 - LW0) / 2, "rose"), ("r", (RW0 + RW1) / 2, (RW1 - RW0) / 2, "lilac")):
    tri = [(-hw - 0.02, 0.0), (hw + 0.02, 0.0), (0.0, RISE_G + 0.04)]
    B.extrude_poly(f"gable_wall_{tag}", tri, 0.24, M[wallmat], origin=(xc, WY, EAVE_G), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
    # round attic oculus (lit) with piped surround in the gable triangle
    oz = EAVE_G + RISE_G * 0.38
    C.opening_window(f"gable_oculus_{tag}", (xc, WY + 0.13, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.56, 0.56, 0.14,
                     M["cream"], M["glass"], mull_mat=M["cream"], wall_mat=M["lilac"] if tag == "l" else M["rose"], arch="round", n_v=1, n_h=0, frame_r=0.046, trim_mat=M["gold"], trim_r=0.04, sill_mat=M["cream"], sill=False)
    # oculus spandrel is square w=0.56,h=0.56 with arch spring at 0.28 -> full semicircle
    for k in range(8):
        a = TAU * k / 8 + 0.2
        B.sphere_uv(f"gable_pearl_{tag}_{k}", (xc + math.cos(a) * 0.38, WY + 0.18, oz + 0.30 + math.sin(a) * 0.38), (0.05, 0.04, 0.05), M["cream"], segments=8, rings=5)
    # timber cross-bracing in the gable
    for sg in (-1, 1):
        B.tube(f"gable_barge_{tag}_{sg}", [(xc + sg * hw, WY + 0.16, EAVE_G + 0.02), (xc + sg * hw * 0.55, WY + 0.16, EAVE_G + RISE_G * 0.48), (xc, WY + 0.16, EAVE_G + RISE_G - 0.04)] if False else [(xc + sg * hw * 0.95, WY + 0.16, EAVE_G + 0.10), (xc + sg * hw * 0.5, WY + 0.16, EAVE_G + RISE_G * 0.57)], 0.055, 7, M["choco"], smooth=True)

# continuous choco timber framing on upper storey
for sx in (-3.8, 3.8):
    for sy in (-2.7, 2.5):
        B.box("u_post", (sx, sy, (Z1 + ZG) / 2), (0.36, 0.36, ZG - Z1), M["choco"], bevel=0.055, segments=2)
        for zz in (Z1 + 0.35, Z1 + 1.55, ZG - 0.30):
            B.box("u_post_band", (sx, sy, zz), (0.42, 0.42, 0.12), M["mint"], bevel=0.035)
for xp, yp in ((LW0, WY), (LW1 - 0.02, WY), (RW0 + 0.02, WY), (RW1, WY)):
    B.box("wing_post", (xp, yp, (Z1 + ZG) / 2), (0.28, 0.30, ZG - Z1), M["choco"], bevel=0.05, segments=2)
    for zz in (Z1 + 0.4, Z1 + 1.55, ZG - 0.3):
        B.box("wing_post_band", (xp, yp, zz), (0.34, 0.36, 0.11), M["cream"], bevel=0.03)
# horizontal timber bands on wing fronts
for yy in (WY + 0.05,):
    for (a, b) in ((LW0, LW1), (RW0, RW1)):
        B.box("wing_crossbeam", ((a + b) / 2, yy, Z1 + 0.44), (b - a, 0.13, 0.16), M["choco"], bevel=0.04)
        B.box("wing_crossbeam2", ((a + b) / 2, yy, ZG - 0.34), (b - a, 0.13, 0.14), M["choco"], bevel=0.04)

# upper windows: left wing, right wing, center niche, sides, back
rect_window("u_lwin", -2.17, WY, 4.88, 1.04, 1.62, M, frame="cream", glass="glass", trim="mint", n_v=1, n_h=1, thick=0.26, arch="round", wall="cream", frame_r=0.060)
C.flower_box("u_lwin_box", -2.17, WY + 0.28, 4.60, 1.14, 0.29, M["choco"], [M["rose"], M["lemon"], M["pink"], M["mint"]], M["lime"], n=8)
for i, (xw, ww) in enumerate(((1.48, 0.96), (2.91, 0.86))):
    rect_window(f"u_rwin{i}", xw, WY, 4.90, ww, 1.58, M, frame="cream", glass="glass", trim="mint", n_v=1, n_h=1, thick=0.26, arch="round", wall="cream", frame_r=0.056)
    C.flower_box(f"u_rwin_box{i}", xw, WY + 0.28, 4.62, ww + 0.10, 0.29, M["choco"], [M["rose"], M["lemon"], M["pink"], M["mint"]], M["lime"], n=7)
rect_window("u_center_win", 0.10, 2.50, 5.00, 0.60, 1.26, M, frame="cream", glass="glass", trim="rose", n_v=1, n_h=1, thick=0.26, arch="round", wall="cream", frame_r=0.050, trim_r=0.034)
for i, yw in enumerate((-1.775, 1.80)):
    side_window(f"u_lw{i}", -3.8, -1, yw, 4.98, 1.15, 1.60, "cream", trim="mint", arch="round")
    side_window(f"u_rw{i}", 3.8, 1, yw, 4.98, 1.15, 1.60, "cream", trim="mint", arch="round")
    for sx, tag in ((-1, "l"), (1, "r")):
        B.box(f"u_sidebox_{tag}{i}", (sx * 4.08, yw, 4.72), (0.28, 1.28, 0.23), M["choco"], bevel=0.05)
        for k in range(7):
            C.gumdrop(f"u_sidedrop_{tag}{i}_{k}", (sx * 4.10, yw - 0.52 + k * 1.04 / 6, 4.84), 0.085 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"], M["pink"]][k % 4])
for i, xw in enumerate((-2.47, 0.0, 2.47)):
    if i == 1:
        continue
    back_window(f"u_bw{i}", -2.70, xw, 4.98, 1.15, 1.60, "cream", trim="lilac", arch="round")
    B.box(f"u_backbox{i}", (xw, -2.97, 4.72), (1.26, 0.27, 0.22), M["choco"], bevel=0.05)
    for k in range(7):
        C.gumdrop(f"u_backdrop{i}_{k}", (xw - 0.52 + 0.17 * k, -2.99, 4.84), 0.085 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"]][k % 3])

# ---------------------------------------------------------------------------
# Roofs: main rose barrel roof + two mint projecting gables
# ---------------------------------------------------------------------------
MR_XC, MR_HW = 0.0, 4.08
RYC, RHD, REAVE, RRISE = -0.10, 3.02, ZG - 0.06, 2.52
rmain, zmain = C.roof_xridge("roof_main", MR_XC - MR_HW, MR_XC + MR_HW, RYC, RHD, REAVE, RRISE, M["rose"], p=2.1, q=1.0, thick=0.18, nx=18, ny=30)
C.fish_scales("main_scales_f", MR_XC - MR_HW + 0.28, MR_XC + MR_HW - 0.28, RYC, RHD, REAVE, RRISE, M["cream"], rows=6, cols=17, scale=0.38, p=2.1, y_sign=1, thick=0.05)
C.fish_scales("main_scales_b", MR_XC - MR_HW + 0.28, MR_XC + MR_HW - 0.28, RYC, RHD, REAVE, RRISE, M["cream"], rows=6, cols=17, scale=0.38, p=2.1, y_sign=-1, thick=0.05)
for sg in (-1, 1):
    yy = RYC + sg * RHD
    B.tube(f"main_eave{sg}", [(MR_XC - MR_HW + 2 * MR_HW * k / 26, yy, REAVE) for k in range(27)], 0.095, 8, M["cream"], smooth=True)
    for k in range(19):
        C.gumdrop(f"main_eavedrop{sg}_{k}", (MR_XC - MR_HW + 0.25 + (2 * MR_HW - 0.5) * k / 18, yy + sg * 0.03, REAVE - 0.10), 0.09, [M["rose"], M["cream"], M["mint"]][k % 3])
RIDGE_MAIN = REAVE + RRISE
B.tube("main_ridge", [(MR_XC - MR_HW - 0.08, RYC, RIDGE_MAIN + 0.02), (MR_XC + MR_HW + 0.08, RYC, RIDGE_MAIN + 0.02)], 0.105, 10, M["cream"], smooth=True)
for sg in (-1, 1):
    C.gumdrop(f"main_finial{sg}", (sg * (MR_HW + 0.04), RYC, RIDGE_MAIN + 0.04), 0.20, M["gold"], tall=1.6)

for tag, xc, hw, y0, y1, mat in (("l", (LW0 + LW1) / 2, 1.86, 1.05, 3.36, "mint"), ("r", (RW0 + RW1) / 2, 1.76, 1.15, 3.36, "mint")):
    gr, zg = C.roof_yridge(f"gable_roof_{tag}", xc, hw, y0, y1, EAVE_G, RISE_G, M[mat], p=2.15, q=1.0, thick=0.17, nx=24, ny=18)
    # scalloped shingles running along both slopes
    for side_sg in (-1, 1):
        rows, cols, sc = 5, 7, 0.30
        for r in range(rows):
            t = (r + 0.55) / rows
            # x along slope from ridge outward
            for c in range(cols + (r % 2)):
                yy = y0 + 0.32 + (y1 - y0 - 0.52) * (c + 0.52 - 0.5 * (r % 2)) / cols
                xx = xc + side_sg * hw * t
                zz = zg(xx)
                # slope normal
                x2 = xx + side_sg * 0.01
                dzdx = (zg(x2) - zz) / 0.01
                tx, tz = 1.0, dzdx
                tl = math.hypot(tx, tz)
                tx, tz = tx / tl, tz / tl
                nx, nz = -tz * side_sg, tx * side_sg
                if nz < 0:
                    nx, nz = -nx, -nz
                N = Vector((nx, 0, nz))
                U = Vector((0, 1, 0))
                V = N.cross(U)
                if V.z < 0:
                    V = -V
                pts = [(-sc * 0.5, 0.0), (sc * 0.5, 0.0)] + [(math.cos(PI * k / 4) * sc * 0.5, -math.sin(PI * k / 4) * sc * 0.78) for k in range(5)]
                B.extrude_poly(f"gable_scale_{tag}_{side_sg}_{r}_{c}", pts, 0.045, M["cream"], origin=tuple(Vector((xx, yy, zz)) + N * 0.05), U=tuple(U), V=tuple(V), N=tuple(N))
    # piped hip/verge edges + front eave drop
    for sg in (-1, 1):
        B.tube(f"gable_verge_{tag}_{sg}", [(xc + sg * hw, y1, EAVE_G + 0.04), (xc + sg * hw * 0.72, y1, zg(xc + sg * hw * 0.72) + 0.05), (xc + sg * hw * 0.36, y1, zg(xc + sg * hw * 0.36) + 0.05), (xc, y1, EAVE_G + RISE_G + 0.06)], 0.085, 8, M["cream"], smooth=True)
        B.tube(f"gable_eave_{tag}_{sg}", [(xc + sg * hw, y0, EAVE_G + 0.02), (xc + sg * hw, y1, EAVE_G + 0.02)], 0.085, 8, M["cream"], smooth=True)
        for k in range(6):
            C.gumdrop(f"gable_eavedrop_{tag}_{sg}_{k}", (xc + sg * hw, y1 - 0.2 - k * 0.36, EAVE_G - 0.10), 0.085, [M["rose"], M["cream"], M["lilac"]][k % 3])
    # ridge rope from peak back to main roof
    B.tube(f"gable_ridge_{tag}", [(xc, y0 + 0.15, EAVE_G + RISE_G + 0.04), (xc, y1, EAVE_G + RISE_G + 0.04)], 0.095, 10, M["cream"], smooth=True)
    # gable peak ornaments: star on a gold sugar peak
    C.gumdrop(f"gable_peak_{tag}", (xc, y1 - 0.02, EAVE_G + RISE_G + 0.06), 0.24, M["gold"], tall=1.5)
    star(f"gable_star_{tag}", (xc, y1 + 0.06, EAVE_G + RISE_G + 0.62), 0.30, M["gold"], points=6, depth=0.11)

# chimney on the rear right roof slope
chimney("chimney", 2.55, -1.40, 7.70, 10.30, 0.84, 0.68, M, body="wafer", cap="cream", trim="rose", pots=2, pot_mat="choco")

# ---------------------------------------------------------------------------
# Marzipan teapot finial on the main ridge
# ---------------------------------------------------------------------------
TPX, TPY, TPZ = 0.0, RYC, RIDGE_MAIN + 0.03
B.box("teapot_tray", (TPX, TPY, TPZ + 0.10), (1.50, 0.95, 0.16), M["brass"], bevel=0.07, segments=2)
prof = [(0.0, 0.0), (0.34, 0.0), (0.46, 0.10), (0.56, 0.34), (0.56, 0.58), (0.46, 0.82), (0.28, 0.96), (0.24, 1.02), (0.24, 1.07), (0.0, 1.10)]
B.lathe("teapot_body", prof, 26, M["mint"], center=(TPX, TPY, TPZ + 0.16), smooth=True)
B.lathe("teapot_lid", [(0.0, 0.0), (0.31, 0.0), (0.30, 0.06), (0.16, 0.14), (0.07, 0.17), (0.065, 0.24), (0.13, 0.30), (0.11, 0.36), (0.0, 0.39)], 20, M["cream"], center=(TPX, TPY, TPZ + 1.24), smooth=True)
B.sphere_uv("teapot_knob", (TPX, TPY, TPZ + 1.68), (0.09, 0.09, 0.09), M["gold"], segments=14, rings=8)
B.tube("teapot_spout", [(TPX + 0.44, TPY + 0.05, TPZ + 0.56), (TPX + 0.78, TPY + 0.10, TPZ + 0.64), (TPX + 0.96, TPY + 0.14, TPZ + 0.88), (TPX + 1.05, TPY + 0.16, TPZ + 1.14)], [0.150, 0.110, 0.080, 0.060], 12, M["mint"], smooth=True)
B.ring_torus("teapot_lip", (TPX + 1.05, TPY + 0.16, TPZ + 1.15), 0.062, 0.018, M["gold"], segments=16, sides=6, axis="Z")
B.ring_torus("teapot_handle", (TPX - 0.72, TPY, TPZ + 0.74), 0.37, 0.070, M["mint"], segments=24, sides=8, axis="Y")
# shawl-marzipan rose dots around the teapot belly (only the forward hemisphere to save tris)
for k in range(11):
    a = -0.25 + PI * (k + 0.5) / 11
    rr = 0.56
    px, py = TPX + math.cos(a) * rr * 0.985, TPY + math.sin(a) * rr * 0.985
    B.sphere_uv(f"teapot_dot{k}", (px, py, TPZ + 0.62), (0.085, 0.085, 0.085), M["rose"] if k % 2 else M["lilac"], segments=10, rings=6)
for k in range(8):
    a = -0.2 + PI * (k + 0.5) / 8
    B.sphere_uv(f"teapot_dot_hi{k}", (TPX + math.cos(a) * 0.455, TPY + math.sin(a) * 0.455, TPZ + 0.93), (0.062, 0.062, 0.045), M["rose"], segments=8, rings=5)
# rising sugar-steam curls from the spout
for i, (dx, dz, s) in enumerate(((0.10, 0.35, 0.09), (0.25, 0.70, 0.075), (0.12, 1.03, 0.06))):
    pts = [(TPX + 1.05 + dx * k / 5 + 0.06 * math.sin(k * 1.6 + i), TPY + 0.16, TPZ + 1.22 + dz * k / 5) for k in range(6)]
    B.tube(f"teapot_steam{i}", pts, [s * (1 - 0.12 * k) for k in range(6)], 7, M["icing"], smooth=True)

# ---------------------------------------------------------------------------
# Covered veranda: raised deck, steps, posts, fretwork, lean-to roof
# ---------------------------------------------------------------------------
DKZ = 0.70
B.box("veranda_slab", (0, 3.02, 0.52), (7.40, 1.00, 0.36), M["choco"], bevel=0.07, segments=2)
B.box("veranda_deck", (0, 3.02, DKZ - 0.035), (7.46, 1.04, 0.09), M["cream"], bevel=0.04)
# floorboard grooves (thin choco strips along Y)
for k in range(23):
    xx = -3.55 + 7.1 * k / 22
    B.box("deck_groove", (xx, 3.03, DKZ + 0.012), (0.025, 0.96, 0.022), M["choco"], bevel=0.008)
# front steps tucked under the deck edge
B.box("veranda_step_hi", (0.04, 3.49, 0.575), (2.55, 0.46, 0.17), M["cream"], bevel=0.05, segments=2)
B.box("veranda_step_lo", (0.04, 3.63, 0.405), (2.85, 0.46, 0.17), M["cream"], bevel=0.05, segments=2)
B.box("veranda_step_foot", (0.04, 3.66, 0.335), (2.95, 0.52, 0.10), M["choco"], bevel=0.04)
for sg in (-1, 1):
    xx = 0.04 + sg * 1.56
    B.tube(f"stair_cheek{sg}", [(xx, 3.26, DKZ + 0.06), (xx, 3.58, 0.685), (xx, 3.86, 0.40), (xx, 3.88, 0.22)], [0.075, 0.075, 0.07, 0.06], 8, M["rose"], smooth=True)
    B.sphere_uv(f"stair_newel{sg}", (xx, 3.32, DKZ + 0.36), (0.115, 0.115, 0.125), M["gold"], segments=14, rings=8)
    turned_post(f"stair_post{sg}", xx, 3.32, DKZ, DKZ + 0.30, 0.075, M, body="cream", stripe="rose", spiral=False)

# veranda posts
POST_X = (-3.54, -2.30, -1.02, 0.76, 2.04, 3.54)
for i, px in enumerate(POST_X):
    turned_post(f"porch_post{i}", px, 3.36, DKZ, 3.36, 0.085, M, body="cream", stripe="rose" if i % 2 == 0 else "mint", spiral=True)
    B.sphere_uv(f"porch_post_cap{i}", (px, 3.36, 3.40), (0.11, 0.11, 0.11), M["gold"], segments=12, rings=7)
# front veranda beam & fretwork brackets
B.box("porch_beam", (0, 3.36, 3.44), (7.34, 0.22, 0.20), M["cream"], bevel=0.055, segments=2)
B.box("porch_beam_trim", (0, 3.47, 3.44), (7.20, 0.07, 0.075), M["rose"], bevel=0.025)
for i in range(len(POST_X) - 1):
    xa, xb = POST_X[i], POST_X[i + 1]
    w = xb - xa
    # pierced arcade of sugar-cake fretwork hung between posts
    n = 1
    if i in (0, 1, 3, 4):
        pts = []
        for k in range(13):
            t = k / 12
            xx = xa + 0.16 + (w - 0.32) * t
            zz = 3.20 - 0.24 * math.sin(PI * t)
            pts.append((xx, 3.345, zz))
        B.tube(f"porch_arcade{i}", pts, 0.042, 7, M["rose"], smooth=True)
        B.sphere_uv(f"porch_arcade_bead{i}", ((xa + xb) / 2, 3.345, 2.96), (0.085, 0.07, 0.095), M["gold"], segments=12, rings=7)
    # pierced corner brackets
    for sg, xx in ((-1, xa + 0.12), (1, xb - 0.12)):
        B.tube(f"porch_bracket{i}_{sg}", [(xx, 3.33, 3.20), (xx + sg * 0.03, 3.33, 3.08), (xx + sg * 0.16, 3.33, 3.05), (xx + sg * 0.24, 3.33, 3.14), (xx + sg * 0.16, 3.33, 3.16)], [0.05, 0.048, 0.042, 0.036, 0.03], 7, M["mint"], smooth=True)

# veranda railing between posts (centre bay stays open for the stairs)
for i, (a, b) in enumerate(((-3.50, -2.36), (-2.24, -1.08), (0.82, 1.98), (2.10, 3.50))):
    railing(f"porch_rail{i}", (a, 3.36), (b, 3.36), DKZ + 0.03, 0.78, M, rail="cream", baluster="rose" if i % 2 == 0 else "mint", r_top=0.060)
for sg, xx in ((-1, -3.54), (1, 3.54)):
    railing(f"porch_side_rail{sg}", (xx, 2.68), (xx, 3.30), DKZ + 0.03, 0.78, M, rail="cream", baluster="mint", r_top=0.060, n=3)

# lean-to veranda roof (sloping sagging slab, cream underside, rose top)
def veranda_roof():
    xs = [(-3.74) + 7.48 * i / 14 for i in range(15)]
    ys = [2.40 + 1.26 * j / 7 for j in range(8)]
    def zt(x, y):
        t = (y - 2.40) / 1.26
        return 4.16 - 0.52 * t - 0.10 * math.sin(PI * t) + 0.02 * math.cos(PI * (x + 3.74) / 0.53)
    verts, faces = [], []
    nx, ny = len(xs), len(ys)
    for layer in (0, 1):
        for x in xs:
            for y in ys:
                verts.append((x, y, zt(x, y) - (0.12 if layer else 0.0)))
    L = nx * ny
    for layer in (0, 1):
        off = layer * L
        for i in range(nx - 1):
            for j in range(ny - 1):
                a = off + i * ny + j
                b = off + (i + 1) * ny + j
                c = off + (i + 1) * ny + j + 1
                d = off + i * ny + j + 1
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
        for i in range(nx - 1):
            for j in (0, ny - 1):
                a = off + i * ny + j
                b = off + (i + 1) * ny + j
                faces.append((a, b, b + 0, a + 0) if False else (a, b, b + (L if layer == 0 else -L), a + (L if layer == 0 else -L)))
        for j in range(ny - 1):
            for i in (0, nx - 1):
                a = off + i * ny + j
                b = off + i * ny + j + 1
                faces.append((a, b, b + (L if layer == 0 else -L), a + (L if layer == 0 else -L)))
    return B.mesh_obj("veranda_roof", verts, faces, M["rose"], smooth=True)
veranda_roof()
# candy-stripe ribs across the veranda roof
for i in range(15):
    xx = -3.70 + 7.40 * i / 14
    pts = [(xx, 2.42 + 1.22 * k / 10, 4.19 - 0.52 * k / 10 - 0.10 * math.sin(PI * k / 10) + 0.02 * math.cos(PI * (xx + 3.74) / 0.53)) for k in range(11)]
    B.tube(f"veranda_rib{i}", pts, 0.042, 7, M["cream"] if i % 2 == 0 else M["mint"], smooth=True)
# front scalloped icing valance
scallop_eave("veranda_valance", -3.72, 3.72, 3.625, 3.66, 18, 0.26, M["cream"], thick=0.07, r=0.095)
B.tube("veranda_front_roll", [(-3.74, 3.62, 3.68), (3.74, 3.62, 3.68)], 0.085, 9, M["mint"], smooth=True)
for sg in (-1, 1):
    B.tube(f"veranda_side_roll{sg}", [(sg * 3.73, 2.42, 4.16), (sg * 3.73, 3.03, 3.92), (sg * 3.73, 3.62, 3.68)], 0.08, 9, M["mint"], smooth=True)

# hanging lanterns (under veranda beam, clear of the sign)
for i, lx in enumerate((-3.08, -1.74, 1.58, 3.08)):
    lantern(f"porch_lantern{i}", lx, 3.36, 3.34, 0.42, M, scale=0.82)
    C.chain(f"lantern_drop{i}", (lx, 3.36, 3.36), (lx, 3.36, 3.24), M["brass"], r=0.026, links=2)
# wall lanterns either side of the inn door
for i, lx in enumerate((-3.30, -1.86)):
    lantern(f"door_lantern{i}", lx, 2.86, 2.78, 0.34, M, scale=0.72, arm=((lx, 2.56, 2.84), (lx, 2.86, 2.82)))

# veranda signboard on the beam
signboard("inn_sign", (0.0, 3.565, 3.44), 3.10, 0.36, M, board="choco", frame="brass",
          text="MARZIPAN INN  Â·  TEA GARDEN", text_mat="gold", text_size=0.185, depth=0.10, r=0.085)
for sg in (-1, 1):
    B.sphere_uv(f"inn_sign_bead{sg}", (sg * 1.50, 3.63, 3.44), (0.065, 0.055, 0.065), M["gold"], segments=10, rings=6)

# ---------------------------------------------------------------------------
# Tea-garden dressing: tub planters, menu board, cups on a tray
# ---------------------------------------------------------------------------
def tea_tub(name, x, y, z, s=1.0, blooms=("rose", "lemon", "pink")):
    B.lathe(name + "_staves", [(0.0, 0.0), (0.24 * s, 0.0), (0.32 * s, 0.14 * s), (0.35 * s, 0.44 * s), (0.39 * s, 0.48 * s), (0.39 * s, 0.54 * s), (0.32 * s, 0.54 * s), (0.0, 0.48 * s)], 16, M["choco"], center=(x, y, z), smooth=True)
    for zz in (0.13 * s, 0.40 * s):
        B.lathe(name + f"_hoop{zz}", [(0.28 * s + zz * 0.14, -0.03), (0.34 * s + zz * 0.14, -0.02), (0.34 * s + zz * 0.14, 0.025), (0.28 * s + zz * 0.14, 0.035)], 16, M["brass"], center=(x, y, z + zz), smooth=True)
    # rounded gumdrop topiary bush with blossoms
    B.ico_blob(name + "_bush", (x, y, z + 0.48 * s + 0.25 * s), (0.38 * s, 0.38 * s, 0.34 * s), 51 + int(x * 10), M["mint"], subdiv=2, amount=0.13, smooth=True, freq=1.3)
    for k in range(7):
        a = TAU * k / 7 + 0.3
        zz = z + 0.48 * s + 0.25 * s + 0.12 * s * math.sin(k * 2.1)
        B.sphere_uv(f"{name}_bloom{k}", (x + math.cos(a) * 0.33 * s, y + math.sin(a) * 0.33 * s, zz), (0.085 * s, 0.085 * s, 0.08 * s), M[blooms[k % len(blooms)]], segments=10, rings=6)


for i, (tx, ty, s) in enumerate(((-3.12, 3.06, 0.92), (3.12, 3.06, 0.92), (-3.06, 2.86, 0.72), (3.06, 2.86, 0.72))):
    if i >= 2:
        continue
    tea_tub(f"tea_tub{i}", tx, ty, DKZ + 0.01, s=s)

# tea table setting on the right end of the veranda
TTX, TTY = 2.88, 2.93
B.lathe("tea_table_top", [(0.0, 0.0), (0.27, 0.0), (0.29, 0.025), (0.27, 0.05), (0.0, 0.05)], 18, M["cream"], center=(TTX, TTY, DKZ + 0.58), smooth=True)
B.lathe("tea_table_ped", [(0.0, 0.0), (0.17, 0.0), (0.18, 0.04), (0.06, 0.09), (0.05, 0.40), (0.10, 0.50), (0.0, 0.56)], 12, M["brass"], center=(TTX, TTY, DKZ), smooth=True)
B.lathe("tea_pot", [(0.0, 0.0), (0.10, 0.0), (0.145, 0.07), (0.14, 0.15), (0.08, 0.20), (0.075, 0.22), (0.0, 0.225)], 14, M["rose"], center=(TTX - 0.02, TTY, DKZ + 0.63), smooth=True)
B.sphere_uv("tea_pot_knob", (TTX - 0.02, TTY, DKZ + 0.88), (0.032, 0.032, 0.032), M["gold"], segments=10, rings=6)
B.tube("tea_pot_spout", [(TTX + 0.12, TTY, DKZ + 0.70), (TTX + 0.20, TTY, DKZ + 0.76), (TTX + 0.23, TTY, DKZ + 0.82)], [0.036, 0.026, 0.020], 7, M["rose"], smooth=True)
for i, (dx, dy) in enumerate(((0.18, 0.10), (-0.17, -0.10))):
    B.lathe(f"tea_cup{i}", [(0.0, 0.0), (0.055, 0.0), (0.075, 0.03), (0.082, 0.09), (0.068, 0.09), (0.060, 0.025), (0.0, 0.01)], 12, M["cream"], center=(TTX + dx, TTY + dy, DKZ + 0.63), smooth=True)
    B.lathe(f"tea_saucer{i}", [(0.0, 0.0), (0.10, 0.0), (0.115, 0.015), (0.0, 0.012)], 12, M["mint"], center=(TTX + dx, TTY + dy, DKZ + 0.63 - 0.004), smooth=True)
    B.sphere_uv(f"tea_cup_tea{i}", (TTX + dx, TTY + dy, DKZ + 0.63 + 0.07), (0.059, 0.059, 0.012), M["tea"], segments=12, rings=6)

# A-frame menu board beside the stairs
MFX, MFY = 1.80, 3.16
for sg in (-1, 1):
    B.tube(f"menu_leg{sg}", [(MFX + sg * 0.22, MFY - 0.14, DKZ), (MFX + sg * 0.20, MFY + 0.03, DKZ + 0.98)], 0.045, 7, M["choco"], smooth=True)
    B.tube(f"menu_leg_back{sg}", [(MFX + sg * 0.22, MFY - 0.37, DKZ), (MFX + sg * 0.20, MFY + 0.03, DKZ + 0.98)], 0.04, 7, M["choco"], smooth=True)
B.box("menu_board", (MFX, MFY, DKZ + 0.62), (0.52, 0.055, 0.62), M["choco"], rot=(math.radians(-11), 0, 0), bevel=0.035)
B.box("menu_paper", (MFX, MFY + 0.045, DKZ + 0.64), (0.42, 0.025, 0.48), M["cream"], rot=(math.radians(-11), 0, 0), bevel=0.012)
for k in range(4):
    B.box(f"menu_line{k}", (MFX - 0.04 + (k % 2) * 0.03, MFY + 0.064 + k * 0.018, DKZ + 0.80 - k * 0.10), (0.30 - 0.04 * (k % 2), 0.012, 0.025), M["rose"] if k % 2 else M["brass"], rot=(math.radians(-11), 0, 0), bevel=0.004)
C.rosette("menu_rose", (MFX, MFY + 0.10, DKZ + 0.675), 0.085, M["rose"], M["gold"], petals=6, normal=(0, 0.98, 0.2))

scale_xy(0.895)
views = [
    {"name": "hero", "pos": (10.0, 19.2, 7.2), "target": (0.0, 0.15, 5.15), "lens": 36},
    {"name": "porch_detail", "pos": (7.8, 12.6, 5.9), "target": (0.1, 2.7, 3.7), "lens": 38},
]
stats, est = finalize(NAME, views, ground_color=(0.24, 0.29, 0.21), sun_color=(1.0, 0.85, 0.69),
                      sky=(0.51, 0.60, 0.76), sun_energy=3.3, exposure=0.11, ground_z=-0.10, target_tris=63000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
