"""Phase3_CandyHouseH - Jellybean Toy Emporium.

Playful toy shop: a tall stepped Dutch gable with piped shoulders and sugar
stars, a curved lilac frosting roof, a two-tier round corner turret with a
swirled candy cap, and a giant working-looking gumball dispenser built into
the big shop window with lollipops and alphabet blocks out front.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHouseH"
ROOT = B.reset(NAME, seed=8304)

M = palette("p3h", {
    "wafer": ("ct_wafer", 0.72, 1.0),
    "choco": ("ct_choco", 0.62, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
    "lilac": ("ct_lilac", 0.60, 1.0),
    "mint": ("ct_mint", 0.55, 1.0),
}, {
    "glass": (hx("ffc677"), 0.12, 0.0, hx("ff9f45"), 1.40, 0.55),
    "glass_cool": (hx("9fe8e6"), 0.10, 0.0, hx("5fd6d2"), 0.9, 0.55),
    "brass": (hx("d8a447"), 0.28, 0.88, None, 0.0, 0.2),
    "gold": (hx("f5c95a"), 0.24, 0.82),
    "lamp": (hx("ffe3a0"), 0.3, 0.0, hx("ffbf5e"), 3.2),
    "red": (hx("e1455a"), 0.28, 0.0, None, 0.0, 0.4),
    "pink": (hx("ff9fb8"), 0.32, 0.0, None, 0.0, 0.35),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "blue": (hx("6cb9ee"), 0.30, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe26a"), 0.32, 0.0, None, 0.0, 0.35),
    "grape": (hx("a77ad8"), 0.32, 0.0, None, 0.0, 0.35),
    "orange": (hx("ff9a4d"), 0.32, 0.0, None, 0.0, 0.35),
    "icing": (hx("fff1df"), 0.42, 0.0, None, 0.0, 0.2),
    "dark": (hx("4a2730"), 0.45, 0.0),
}, lite=("wafer", "choco", "cream", "rose"))
M["globe"] = B.flat("p3h_globe", (0.80, 0.93, 1.0), rough=0.06, alpha=0.22, double_sided=True)
M["globe"].node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.65

Z0, Z1, ZG = 0.32, 4.04, 7.28


def arc_shell(name, cx, cy, r, a0, a1, z0, z1, mat, n=16, thick=0.06, cap=True, smooth=True):
    verts, faces = [], []
    for j in range(n + 1):
        a = a0 + (a1 - a0) * j / n
        for rr, zz in ((r + thick / 2, z0), (r + thick / 2, z1), (r - thick / 2, z0), (r - thick / 2, z1)):
            verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, zz))
    for j in range(n):
        a = j * 4
        b = (j + 1) * 4
        faces += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a + 1, b + 1, b + 3, a + 3), (a, a + 2, b + 2, b)]
    if cap:
        faces += [(0, 1, 3, 2), (n * 4, n * 4 + 2, n * 4 + 3, n * 4 + 1)]
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def arc_tube(name, cx, cy, r, a0, a1, z, rad, mat, n=22, sides=7):
    pts = [(cx + math.cos(a0 + (a1 - a0) * k / n) * r, cy + math.sin(a0 + (a1 - a0) * k / n) * r, z) for k in range(n + 1)]
    return B.tube(name, pts, rad, sides, mat, smooth=True)


def side_window(name, xc, sign, yc, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, frame="cream", glass="glass"):
    C.opening_window(name, (xc + sign * 0.13, yc, z0), (0, -sign, 0), (0, 0, 1), (sign, 0, 0), w, h, 0.26,
                     M[frame], M[glass], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.056, trim_mat=M[trim], trim_r=0.038, sill_mat=M[frame])


def back_window(name, yc, xw, z0, w, h, wallmat, trim="mint", arch=None, nv=1, nh=1, frame="cream"):
    C.opening_window(name, (xw, yc - 0.13, z0), (1, 0, 0), (0, 0, 1), (0, -1, 0), w, h, 0.26,
                     M[frame], M["glass"], mull_mat=M[frame], wall_mat=M[wallmat] if arch else None, arch=arch,
                     n_v=nv, n_h=nh, frame_r=0.056, trim_mat=M[trim], trim_r=0.038, sill_mat=M[frame])


# ---------------------------------------------------------------------------
# Ground storey shell
# ---------------------------------------------------------------------------
B.box("plinth", (0, -0.05, 0.16), (7.02, 5.42, 0.32), M["choco"], bevel=0.07, segments=2)
B.box("plinth_cap", (0, -0.05, 0.33), (6.92, 5.32, 0.08), M["mint"], bevel=0.035)
C.wall_x("g_front", -3.4, 3.4, 2.55, 0.26, Z0, Z1,
         [(-2.95, -2.05, 1.16, 3.16), (-1.78, 0.04, 1.04, 3.46), (0.62, 1.60, 0.44, 2.88)], M["wafer"])
C.wall_x("g_back", -3.4, 3.4, -2.70, 0.26, Z0, Z1,
         [(-2.50, -1.35, 1.18, 3.08), (-0.15, 1.00, 1.18, 3.08), (1.85, 2.75, 1.18, 3.08)], M["wafer"])
C.wall_y("g_left", -3.4, 0.26, -2.70, 2.55, Z0, Z1,
         [(-2.05, -0.95, 1.18, 3.08), (-0.15, 0.95, 1.18, 3.08), (1.35, 2.00, 1.30, 3.08)], M["wafer"])
C.wall_y("g_right", 3.4, 0.26, -2.70, 2.55, Z0, Z1,
         [(-2.10, -0.95, 1.18, 3.08), (0.25, 1.10, 1.40, 3.05)], M["wafer"])
for sx in (-3.4, 3.4):
    for sy in (-2.7, 2.55):
        B.box("g_post", (sx, sy, (Z0 + Z1) / 2), (0.40, 0.40, Z1 - Z0), M["choco"], bevel=0.06, segments=2)
        for zz in (0.54, 2.15, Z1 - 0.2):
            B.box("g_post_band", (sx, sy, zz), (0.46, 0.46, 0.11), M["mint"], bevel=0.03)
            if sy > 0 and zz == 0.54:
                B.sphere_uv("g_post_knob", (sx, sy + 0.24, zz + 0.22), (0.13, 0.13, 0.13), M["rose"] if sx < 0 else M["lemon"], segments=12, rings=7)
# ground belt cornice (also sign backing)
for zz, hh, mm, over in ((Z1, 0.22, "cream", 0.17), (Z1 - 0.13, 0.09, "choco", 0.10), (Z1 + 0.13, 0.085, "mint", 0.22)):
    B.box("belt_xf", (0, 2.55, zz), (6.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_xb", (0, -2.70, zz), (6.8 + 2 * over, 0.26 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_yl", (-3.4, -0.075, zz), (0.26 + 2 * over, 5.25 + 2 * over, hh), M[mm], bevel=0.05)
    B.box("belt_yr", (3.4, -0.075, zz), (0.26 + 2 * over, 5.25 + 2 * over, hh), M[mm], bevel=0.05)

# ground front windows + door
rect_window("candy_window", -2.50, 2.55, 1.18, 0.86, 1.94, M, frame="cream", glass="glass", trim="lemon", n_v=1, n_h=1, thick=0.26, arch="round", wall="wafer", frame_r=0.052)
rect_window("gumball_window", -0.87, 2.55, 1.06, 1.78, 2.36, M, frame="cream", glass="glass", trim="rose", n_v=2, n_h=1, thick=0.26, arch="round", wall="wafer", frame_r=0.072, trim_r=0.045)
door("toy_door", 1.11, 2.55, 0.44, 0.96, 2.40, M, arch="round", leaf="red", frame="cream", glass="glass_cool", trim="mint", wall="wafer", knob="gold")
steps("toy_steps", 1.11, 2.67, 0.44, 1.22, M["cream"], n=3, rise=0.135)
C.flower_box("candy_box", -2.50, 2.84, 0.90, 0.98, 0.28, M["choco"], [M["rose"], M["lemon"], M["mint"], M["pink"]], M["lime"], n=6)
C.awning("gumball_awn", -1.86, 0.14, 2.55, 3.22, 3.66, 3.30, 8, M["rose"], M["cream"], M["mint"], M["brass"], sag=0.075, valance_drop=0.24, scroll_xs=[-1.76, 0.04], wall_y=2.57)

# side and back ground windows
for i, yw in enumerate((-1.50, 0.40, 1.675)):
    side_window(f"g_lw{i}", -3.4, -1, yw, 1.18 if i < 2 else 1.30, 1.10 if i < 2 else 0.65, 1.88 if i < 2 else 1.76, "wafer", trim="mint" if i != 2 else "rose", arch="round" if i != 2 else None)
    if i == 0:
        side_window("g_rw0", 3.4, 1, yw, 1.18, 1.15, 1.88, "wafer", trim="mint", arch="round")
    elif i == 1:
        side_window("g_rw1", 3.4, 1, 0.68, 1.40, 0.85, 1.65, "wafer", trim="rose", arch=None)
    B.box(f"g_lbox{i}", (-3.70, yw, 0.93 if i < 2 else 1.05), (0.27, 1.16 if i < 2 else 0.76, 0.22), M["choco"], bevel=0.05)
    for k in range(7 if i < 2 else 5):
        C.gumdrop(f"g_ldrop{i}_{k}", (-3.72, yw - (0.48 if i < 2 else 0.27) + (0.96 if i < 2 else 0.54) * k / (6 if i < 2 else 4), 1.04 if i < 2 else 1.16), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"], M["pink"]][k % 4])
for i, xw in enumerate((-1.925, 0.425, 2.30)):
    back_window(f"g_bw{i}", -2.70, xw, 1.18, 1.15, 1.88, "wafer", trim="lilac", arch="round")
    B.box(f"g_bbackbox{i}", (xw, -2.97, 0.94), (1.22, 0.27, 0.22), M["choco"], bevel=0.05)
    for k in range(7):
        C.gumdrop(f"g_bdrop{i}_{k}", (xw - 0.50 + 0.167 * k, -2.99, 1.05), 0.085 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"], M["pink"]][k % 4])

# ---------------------------------------------------------------------------
# Giant gumball dispenser in front of the big shop window
# ---------------------------------------------------------------------------
GX, GY, GZ = -0.87, 2.97, 0.36
B.lathe("gumball_base", [(0.0, 0.0), (0.44, 0.0), (0.48, 0.05), (0.48, 0.12), (0.38, 0.20), (0.31, 0.30), (0.35, 0.43), (0.41, 0.50), (0.43, 0.58), (0.36, 0.62), (0.0, 0.62)], 24, M["red"], center=(GX, GY, GZ), smooth=True)
for zz, rr, mm in ((0.08, 0.495, "gold"), (0.48, 0.43, "gold"), (0.665, 0.47, "gold")):
    B.lathe(f"gumball_band{zz}", [(rr - 0.025, -0.035), (rr + 0.02, -0.022), (rr + 0.02, 0.022), (rr - 0.025, 0.035)], 24, M[mm], center=(GX, GY, GZ + zz), smooth=True)
# coin mechanism and chute
B.box("gumball_chute", (GX - 0.16, GY + 0.37, GZ + 0.34), (0.25, 0.17, 0.20), M["brass"], bevel=0.045)
B.sphere_uv("gumball_chute_bowl", (GX - 0.16, GY + 0.46, GZ + 0.29), (0.125, 0.07, 0.06), M["dark"], segments=12, rings=7)
B.lathe("gumball_coin", [(0.0, 0.0), (0.095, 0.0), (0.095, 0.045), (0.075, 0.06), (0.0, 0.06)], 16, M["gold"], center=(GX + 0.17, GY + 0.395, GZ + 0.36), smooth=True)
GCOIN = (GX + 0.17, GY + 0.34, GZ + 0.36)
# rotate lathe coin to face +Y: rebuild as front sign disc instead
B.sphere_uv("gumball_turn", (GX + 0.17, GY + 0.43, GZ + 0.385), (0.085, 0.045, 0.085), M["gold"], segments=16, rings=8)
for sg in (-1, 1):
    B.box(f"gumball_turn_arm{sg}", (GX + 0.17 + sg * 0.12, GY + 0.45, GZ + 0.385), (0.22, 0.045, 0.045), M["brass"], bevel=0.02)
B.sphere_uv("gumball_turn_knob", (GX + 0.31, GY + 0.47, GZ + 0.385), (0.06, 0.07, 0.06), M["red"], segments=12, rings=7)
# little instruction plate
B.box("gumball_plate", (GX + 0.14, GY + 0.425, GZ + 0.78), (0.34, 0.05, 0.14), M["cream"], bevel=0.035)
C.letters("gumball_plate_txt", "5¢", (GX + 0.14, GY + 0.46, GZ + 0.785), 0.105, M["choco"], extrude=0.018, target=260)
# glass globe
B.sphere_uv("gumball_globe", (GX, GY, GZ + 1.25), (0.64, 0.64, 0.64), M["globe"], segments=26, rings=16)
B.ring_torus("gumball_globe_ring", (GX, GY, GZ + 0.665), 0.455, 0.04, M["gold"], segments=24, sides=7)
# gumballs inside the globe
rng = random.Random(77)
gcols = ["rose", "lemon", "mint", "blue", "red", "grape", "orange", "pink"]
placed = []
for k in range(46):
    for attempt in range(30):
        a = rng.uniform(0, TAU)
        zz = rng.uniform(-0.46, 0.38)
        rr = math.sqrt(max(0.0, 0.48 ** 2 - zz ** 2)) * math.sqrt(rng.uniform(0.02, 1.0))
        px, py, pz = math.cos(a) * rr, math.sin(a) * rr, zz
        if all((px - q[0]) ** 2 + (py - q[1]) ** 2 + (pz - q[2]) ** 2 > 0.185 ** 2 for q in placed):
            placed.append((px, py, pz))
            B.sphere_uv(f"gumball_ball{k}", (GX + px, GY + py, GZ + 1.25 + pz), (0.108, 0.108, 0.108), M[gcols[k % len(gcols)]], segments=12, rings=7)
            break
B.sphere_uv("gumball_big_center", (GX - 0.02, GY - 0.16, GZ + 1.06), (0.20, 0.20, 0.20), M["rose"], segments=18, rings=10)
# globe cap, fluted collar and top finial
B.lathe("gumball_cap", [(0.0, 0.0), (0.40, 0.0), (0.43, 0.05), (0.38, 0.13), (0.22, 0.20), (0.16, 0.26), (0.16, 0.33), (0.20, 0.36), (0.0, 0.38)], 24, M["red"], center=(GX, GY, GZ + 1.80), smooth=True)
B.lathe("gumball_cap_band", [(0.40, -0.03), (0.45, -0.016), (0.45, 0.016), (0.40, 0.03)], 24, M["gold"], center=(GX, GY, GZ + 1.84), smooth=True)
B.sphere_uv("gumball_finial", (GX, GY, GZ + 2.23), (0.135, 0.135, 0.145), M["gold"], segments=16, rings=9)
B.tube("gumball_finial_stem", [(GX, GY, GZ + 2.12), (GX, GY, GZ + 2.17)], 0.06, 8, M["gold"], smooth=True)

# ---------------------------------------------------------------------------
# Left sidewalk toy display: giant lollipops + alphabet blocks by the door
# ---------------------------------------------------------------------------
def lollipop(name, x, y, z, h, r, head_mat, ribbon_mat="cream", spiral_mat="icing"):
    B.tube(name + "_stick", [(x, y, z), (x, y, z + h)], 0.032, 8, M["cream"], smooth=True)
    B.lathe(name + "_head", [(0.0, -0.055), (r * 0.92, -0.055), (r, -0.02), (r, 0.02), (r * 0.92, 0.055), (0.0, 0.055)], 24, M[head_mat], center=(x, y, z + h), smooth=True)
    # piped sugar spiral on the front face
    pts = []
    for k in range(30):
        t = k / 29
        a = t * TAU * 2.1
        rr = r * 0.86 * (1 - t * 0.92)
        pts.append((x + math.cos(a) * rr, y + 0.060, z + h + math.sin(a) * rr))
    B.tube(name + "_spiral", pts, 0.022, 6, M[spiral_mat], smooth=True)
    # piped sugar spiral on the back face too
    pts2 = [(px, 2 * y - py, pz) for px, py, pz in pts]
    B.tube(name + "_spiral_b", pts2, 0.020, 6, M[spiral_mat], smooth=True)
    B.sphere_uv(name + "_bow", (x - r * 0.72, y + 0.06, z + h - r * 0.55), (0.07, 0.05, 0.05), M[ribbon_mat], segments=10, rings=6)
    B.sphere_uv(name + "_bow2", (x + r * 0.72, y - 0.06, z + h - r * 0.55), (0.07, 0.05, 0.05), M[ribbon_mat], segments=10, rings=5)


for i, (lx, lh, lr, mm) in enumerate(((-3.12, 1.42, 0.175, "rose"), (-2.80, 1.68, 0.20, "lemon"), (-2.47, 1.32, 0.155, "mint"))):
    lollipop(f"lolli{i}", lx, 2.86, 0.36, lh, lr, mm, ribbon_mat="red" if i == 1 else "rose", spiral_mat="cream")
# lollipop stand bucket
B.lathe("lolli_bucket", [(0.0, 0.0), (0.36, 0.0), (0.40, 0.06), (0.42, 0.34), (0.46, 0.38), (0.46, 0.43), (0.38, 0.43), (0.0, 0.38)], 20, M["mint"], center=(-2.80, 2.88, 0.37), smooth=True)
B.lathe("lolli_bucket_band", [(0.405, -0.03), (0.445, -0.018), (0.445, 0.018), (0.405, 0.03)], 20, M["gold"], center=(-2.80, 2.88, 0.56), smooth=True)
for k in range(10):
    a = TAU * k / 10
    B.sphere_uv(f"lolli_bucket_dot{k}", (-2.80 + math.cos(a) * 0.418, 2.88 + math.sin(a) * 0.418, 0.69), (0.036, 0.036, 0.036), M[["cream", "rose", "lemon"][k % 3]], segments=8, rings=5)

# alphabet toy blocks stacked by the door
def block(name, x, y, z, s, mat, letter, textmat="cream", rot=0.0):
    B.box(name, (x, y, z + s / 2), (s, s, s), M[mat], rot=(0, 0, rot), bevel=0.028, segments=2)
    # letter on the front face (+Y)
    C.letters(name + "_letter", letter, (x + math.sin(rot) * 0, y + s / 2 + 0.006, z + s / 2), s * 0.62, M[textmat], extrude=0.012, target=120)


block("block_a", 1.98, 2.80, 0.36, 0.32, "mint", "J", rot=0.10)
block("block_b", 2.31, 2.74, 0.36, 0.28, "lemon", "B", textmat="choco", rot=-0.16)
block("block_c", 2.13, 2.80, 0.68, 0.30, "rose", "T", rot=0.28)
# a toy ball beside the blocks
B.sphere_uv("toy_ball", (2.50, 2.90, 0.50), (0.145, 0.145, 0.145), M["blue"], segments=18, rings=10)
B.ring_torus("toy_ball_stripe", (2.50, 2.90, 0.50), 0.143, 0.026, M["cream"], segments=22, sides=6, axis="Y")

# ---------------------------------------------------------------------------
# Upper storey walls
# ---------------------------------------------------------------------------
UX0, UX1, UY0, UYF = -3.25, 3.25, -2.60, 2.45
C.wall_x("u_front", UX0, UX1, UYF, 0.26, Z1, ZG,
         [(-2.42, -1.48, 5.02, 6.76), (-0.92, 0.02, 5.02, 6.76), (0.58, 1.52, 5.02, 6.76)], M["cream"])
C.wall_x("u_back", UX0, UX1, UY0, 0.26, Z1, ZG,
         [(-2.40, -1.35, 5.02, 6.72), (-0.50, 0.50, 5.02, 6.72), (1.45, 2.50, 5.02, 6.72)], M["cream"])
C.wall_y("u_left", UX0, 0.26, UY0, UYF, Z1, ZG,
         [(-2.10, -1.05, 5.02, 6.72), (-0.15, 0.90, 5.02, 6.72), (1.35, 2.06, 5.02, 6.72)], M["cream"])
C.wall_y("u_right", UX1, 0.26, UY0, 2.30, Z1, ZG,
         [(-2.10, -1.00, 5.02, 6.72), (-0.25, 0.75, 5.02, 6.72)], M["cream"])
# upper storey corner chocolate timber with gold bands
for sx, sy in ((UX0, UY0), (UX0, UYF), (UX1, UY0)):
    B.box("u_post", (sx, sy, (Z1 + ZG) / 2), (0.36, 0.36, ZG - Z1), M["choco"], bevel=0.055, segments=2)
    for zz in (Z1 + 0.36, Z1 + 1.55, ZG - 0.25):
        B.box("u_post_band", (sx, sy, zz), (0.42, 0.42, 0.12), M["rose"] if zz < Z1 + 1 else M["lemon"], bevel=0.035)

# upper front windows with striped shutters and sweet boxes
for i, xw in enumerate((-1.95, -0.45, 1.05)):
    rect_window(f"u_win{i}", xw, UYF, 5.04, 0.94, 1.68, M, frame="cream", glass="glass", trim="lilac", n_v=1, n_h=1, thick=0.26,
                arch="round", wall="cream", frame_r=0.058, shutters="rose" if i % 2 == 0 else "mint")
    C.flower_box(f"u_box{i}", xw, UYF + 0.28, 4.78, 1.06, 0.29, M["choco"], [M["rose"], M["lemon"], M["mint"], M["pink"], M["blue"]], M["lime"], n=8)
for i, yw in enumerate((-1.575, 0.375, 1.705)):
    side_window(f"u_lw{i}", UX0, -1, yw, 5.02, 1.0 if i < 2 else 0.66, 1.66 if i < 2 else 1.66, "cream", trim="lilac", arch="round" if i < 2 else None)
    B.box(f"u_lbox{i}", (UX0 - 0.29, yw, 4.76), (0.27, 1.08 if i < 2 else 0.76, 0.22), M["choco"], bevel=0.05)
    for k in range(6):
        C.gumdrop(f"u_ldrop{i}_{k}", (UX0 - 0.31, yw - (0.44 if i < 2 else 0.27) + (0.88 if i < 2 else 0.54) * k / 5, 4.87), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"], M["pink"]][k % 4])
for i, yw in enumerate((-1.55, 0.25)):
    side_window(f"u_rw{i}", UX1, 1, yw, 5.02, 1.0, 1.66, "cream", trim="lilac", arch="round")
for i, xw in enumerate((-1.875, 0.0, 1.975)):
    back_window(f"u_bw{i}", UY0, xw, 5.02, 1.0, 1.66, "cream", trim="lilac", arch="round")
    B.box(f"u_bbackbox{i}", (xw, UY0 - 0.27, 4.76), (1.08, 0.26, 0.22), M["choco"], bevel=0.05)
    for k in range(6):
        C.gumdrop(f"u_bdrop{i}_{k}", (xw - 0.44 + 0.88 * k / 5, UY0 - 0.29, 4.87), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["lemon"]][k % 3])

# frieze signboard
signboard("emporium_sign", (0.0, 2.80, 4.19), 4.85, 0.48, M, board="choco", frame="brass", text="JELLYBEAN TOY EMPORIUM", text_mat="lemon", text_size=0.265, depth=0.11, r=0.12)
for sg in (-1, 1):
    B.sphere_uv(f"sign_gem{sg}", (sg * 2.38, 2.88, 4.19), (0.095, 0.075, 0.095), M["rose"], segments=12, rings=7)

# ---------------------------------------------------------------------------
# Stepped Dutch gable (front crown)
# ---------------------------------------------------------------------------
GY, GD = 2.46, 0.36
steps = [(7.22, 8.22, 2.24, "cream", "mint"), (8.22, 9.10, 1.72, "rose", "cream"), (9.10, 10.0, 1.20, "cream", "mint"), (10.0, 10.86, 0.68, "rose", "cream")]
for i, (za, zb, hw, wm, cm) in enumerate(steps):
    B.box(f"gable_step{i}", (0, GY, (za + zb) / 2), (2 * hw, GD, zb - za + 0.02), M[wm], bevel=0.04, segments=2)
    B.box(f"gable_cap{i}", (0, GY + 0.015, zb + 0.035), (2 * hw + 0.16, GD + 0.13, 0.12), M[cm], bevel=0.04, segments=2)
    B.box(f"gable_cap_inlay{i}", (0, GY + 0.07, zb + 0.095), (2 * hw - 0.20, 0.05, 0.032), M["gold"], bevel=0.012)
    for sg in (-1, 1):
        C.gumdrop(f"gable_shoulder{i}_{sg}", (sg * (hw + 0.03), GY + 0.05, zb + 0.10), 0.115, [M["gold"], M["mint"], M["gold"], M["lemon"]][i], tall=1.25)
# triangle top
top_pts = [(-0.68, 0.0), (0.68, 0.0), (0.0, 0.76)]
B.extrude_poly("gable_top", top_pts, GD, M["lilac"], origin=(0, GY, 10.86), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04)
for sg in (-1, 1):
    B.tube(f"gable_barge{sg}", [(sg * 0.76, GY + 0.20, 10.83), (sg * 0.40, GY + 0.20, 11.24), (0.0, GY + 0.20, 11.68)], 0.075, 8, M["cream"], smooth=True)
    C.gumdrop(f"gable_top_curl{sg}", (sg * 0.76, GY + 0.20, 10.86), 0.115, M["gold"], tall=1.3)
C.gumdrop("gable_peak_finial", (0, GY + 0.05, 10.88 + 0.76), 0.17, M["gold"], tall=1.4)
star("gable_peak_star", (0, GY + 0.27, 10.88 + 0.76 + 0.38), 0.34, M["gold"], points=6, depth=0.10)
star("gable_peak_star_inner", (0, GY + 0.335, 10.88 + 0.76 + 0.38), 0.17, M["cream"], points=6, depth=0.06)


def gable_opening(name, xw, z0, w, h, wallmat, frame="cream", trim="rose", glass="glass", nv=1, nh=0):
    C.opening_window(name, (xw, GY + GD / 2, z0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w, h, 0.10, M[frame], M[glass], mull_mat=M[frame],
                     wall_mat=M[wallmat], arch="round", n_v=nv, n_h=nh, frame_r=0.045, trim_mat=M[trim], trim_r=0.034, sill_mat=M[frame], sill=True, glass_n=0.0, frame_n=0.03)


# round oculus in the second step, twin lancets in the third, small roundel in the fourth
gable_opening("gable_oculus", 0.0, 8.36, 0.56, 0.56, "rose", glass="glass_cool", nv=1)
B.ring_torus("gable_oculus_ring", (0.0, GY + GD / 2 + 0.075, 8.64), 0.31, 0.045, M["gold"], segments=22, sides=7, axis="Y")
for sg in (-1, 1):
    gable_opening(f"gable_lancet{sg}", sg * 0.47, 9.20, 0.36, 0.74, "cream", trim="rose", nv=1)
    # tiny piped arch hood over each lancet
    B.tube(f"gable_hood{sg}", [(sg * 0.47 - 0.26, GY + GD / 2 + 0.07, 9.46), (sg * 0.47 - 0.22, GY + GD / 2 + 0.08, 9.68), (sg * 0.47, GY + GD / 2 + 0.085, 9.82), (sg * 0.47 + 0.22, GY + GD / 2 + 0.08, 9.68), (sg * 0.47 + 0.26, GY + GD / 2 + 0.07, 9.46)], 0.04, 7, M["mint"], smooth=True)
gable_opening("gable_roundel", 0.0, 10.29, 0.42, 0.42, "rose", glass="glass_cool", nv=1, trim="mint")
B.sphere_uv("gable_roundel_boss", (0.0, GY + GD / 2 + 0.08, 10.50), (0.085, 0.055, 0.085), M["gold"], segments=14, rings=8)
# small golden beading up the gable steps
for i, (zz, hw) in enumerate(((7.72, 2.05), (8.66, 1.52), (9.55, 1.02), (10.43, 0.50))):
    for sg in (-1, 1):
        B.sphere_uv(f"gable_stud{i}_{sg}", (sg * hw, GY + GD / 2 + 0.035, zz), (0.05, 0.04, 0.05), M["gold"], segments=10, rings=6)

# ---------------------------------------------------------------------------
# Curved lilac main roof + chimney
# ---------------------------------------------------------------------------
MR_XC, MR_HW, RYC, RHD, REAVE, RRISE = 0.0, 3.48, -0.075, 2.94, ZG - 0.10, 2.22
rmain, zmain = C.roof_xridge("roof_main", MR_XC - MR_HW, MR_XC + MR_HW, RYC, RHD, REAVE, RRISE, M["lilac"], p=2.05, q=1.0, thick=0.18, nx=16, ny=28)
C.fish_scales("roof_scales_f", MR_XC - MR_HW + 0.26, MR_XC + MR_HW - 0.26, RYC, RHD, REAVE, RRISE, M["cream"], rows=5, cols=15, scale=0.38, p=2.05, y_sign=1, thick=0.05)
C.fish_scales("roof_scales_b", MR_XC - MR_HW + 0.26, MR_XC + MR_HW - 0.26, RYC, RHD, REAVE, RRISE, M["cream"], rows=5, cols=15, scale=0.38, p=2.05, y_sign=-1, thick=0.05)
for sg in (-1, 1):
    yy = RYC + sg * RHD
    B.tube(f"roof_eave{sg}", [(MR_XC - MR_HW + 2 * MR_HW * k / 24, yy, REAVE) for k in range(25)], 0.09, 8, M["cream"], smooth=True)
    for k in range(17):
        C.gumdrop(f"roof_eavedrop{sg}_{k}", (MR_XC - MR_HW + 0.25 + (2 * MR_HW - 0.5) * k / 16, yy + sg * 0.03, REAVE - 0.10), 0.09, [M["rose"], M["cream"], M["mint"], M["lemon"]][k % 4])
RIDGE_Z = REAVE + RRISE
B.tube("roof_ridge", [(MR_XC - MR_HW - 0.06, RYC, RIDGE_Z + 0.02), (MR_XC + MR_HW + 0.06, RYC, RIDGE_Z + 0.02)], 0.10, 10, M["cream"], smooth=True)
for k in range(13):
    xx = -MR_HW + 0.28 + (2 * MR_HW - 0.56) * k / 12
    B.sphere_uv(f"roof_ridgebead{k}", (xx, RYC, RIDGE_Z + 0.11), (0.085, 0.085, 0.08), M["rose"] if k % 2 else M["mint"], segments=10, rings=6)
C.gumdrop("roof_finial_l", (MR_XC - MR_HW - 0.04, RYC, RIDGE_Z + 0.02), 0.20, M["gold"], tall=1.6)
C.gumdrop("roof_finial_r", (MR_XC + MR_HW + 0.04, RYC, RIDGE_Z + 0.02), 0.20, M["gold"], tall=1.6)
chimney("roof_chimney", -2.15, -1.35, 7.75, 9.85, 0.70, 0.58, M, body="wafer", cap="cream", trim="rose", pots=2, pot_mat="choco")

# ---------------------------------------------------------------------------
# Two-tier round corner turret with a swirled candy cap
# ---------------------------------------------------------------------------
TX, TY, TR = 2.86, 2.34, 1.03
A0, A1 = 0.06, PI - 0.06
# ground tier apron, glazing and header
arc_shell("turret_apron_low", TX, TY, TR + 0.03, A0, A1, Z0, 1.04, M["choco"], n=20, thick=0.16)
arc_shell("turret_apron_trim", TX, TY, TR + 0.08, A0, A1, 0.98, 1.09, M["cream"], n=20, thick=0.12)
arc_shell("turret_glass_low", TX, TY, TR - 0.06, A0, A1, 1.04, 3.24, M["glass"], n=22, thick=0.05)
arc_shell("turret_header_low", TX, TY, TR + 0.04, A0, A1, 3.20, 4.08, M["cream"], n=20, thick=0.22)
for zz, rad, mm in ((1.04, 0.06, "cream"), (1.86, 0.042, "cream"), (2.58, 0.042, "cream"), (3.22, 0.06, "cream")):
    arc_tube(f"turret_lowbar_{zz}", TX, TY, TR + 0.06, A0, A1, zz, rad, M[mm], n=26)
for k in range(9):
    a = A0 + (A1 - A0) * k / 8
    px, py = TX + math.cos(a) * (TR + 0.07), TY + math.sin(a) * (TR + 0.07)
    B.tube(f"turret_lowpost{k}", [(px, py, 1.02), (px, py, 3.25)], 0.065, 9, M["cream"], smooth=True)
    if k % 2 == 0:
        B.sphere_uv(f"turret_lowcap{k}", (px, py, 3.20), (0.085, 0.085, 0.08), M["gold"], segments=12, rings=7)
        B.sphere_uv(f"turret_lowcap_mid{k}", (px, py, 2.58), (0.07, 0.07, 0.065), M["rose"], segments=10, rings=6)
# belt ring between tiers
arc_shell("turret_belt", TX, TY, TR + 0.09, 0.0, TAU, 4.04, 4.32, M["cream"], n=28, thick=0.22)
arc_tube("turret_belt_rose", TX, TY, TR + 0.22, 0.0, TAU, 4.18, 0.06, M["rose"], n=32)
for k in range(18):
    a = TAU * k / 18
    B.sphere_uv(f"turret_belt_bead{k}", (TX + math.cos(a) * (TR + 0.215), TY + math.sin(a) * (TR + 0.215), 4.30), (0.075, 0.075, 0.065), M["rose"] if k % 2 else M["mint"], segments=10, rings=6)
# upper tier: rose drum with three lit window bays
arc_shell("turret_drum_up", TX, TY, TR + 0.02, 0.0, TAU, 4.30, 7.60, M["rose"], n=30, thick=0.20)
for bi, (ba, bb) in enumerate(((0.14, 0.92), (1.08, 1.98), (2.14, 2.96))):
    arc_shell(f"turret_glass_up{bi}", TX, TY, TR + 0.15, ba, bb, 4.92, 6.82, M["glass"], n=7, thick=0.055, cap=True)
    for sg, aa in ((0, ba), (1, bb)):
        px, py = TX + math.cos(aa) * (TR + 0.17), TY + math.sin(aa) * (TR + 0.17)
        B.tube(f"turret_upjamb{bi}_{sg}", [(px, py, 4.76), (px, py, 7.0)], 0.07, 8, M["cream"], smooth=True)
    am = (ba + bb) / 2
    px, py = TX + math.cos(am) * (TR + 0.18), TY + math.sin(am) * (TR + 0.18)
    B.tube(f"turret_upmull{bi}", [(px, py, 4.90), (px, py, 6.84)], 0.045, 7, M["cream"], smooth=True)
    for zz in (5.52, 6.18):
        p1 = (TX + math.cos(ba) * (TR + 0.18), TY + math.sin(ba) * (TR + 0.18), zz)
        pm = (TX + math.cos(am) * (TR + 0.20), TY + math.sin(am) * (TR + 0.20), zz)
        p2 = (TX + math.cos(bb) * (TR + 0.18), TY + math.sin(bb) * (TR + 0.18), zz)
        B.tube(f"turret_uptransom{bi}_{zz}", [p1, pm, p2], 0.045, 7, M["cream"], smooth=True)
    arc_tube(f"turret_upsill{bi}", TX, TY, TR + 0.22, ba - 0.08, bb + 0.08, 4.84, 0.075, M["cream"], n=9)
    arc_tube(f"turret_uphead{bi}", TX, TY, TR + 0.22, ba - 0.08, bb + 0.08, 6.92, 0.075, M["cream"], n=9)
    # flower box on the sill of each bay
    for k in range(4):
        aa = ba + (bb - ba) * (k + 0.5) / 4
        px, py = TX + math.cos(aa) * (TR + 0.36), TY + math.sin(aa) * (TR + 0.36)
        C.gumdrop(f"turret_flower{bi}_{k}", (px, py, 4.80), 0.105 + 0.02 * (k % 2), [M["rose"], M["lemon"], M["mint"], M["pink"]][(k + bi) % 4])
    # decorative medallion above each bay
    B.sphere_uv(f"turret_medallion{bi}", (TX + math.cos(am) * (TR + 0.14), TY + math.sin(am) * (TR + 0.14), 7.26), (0.16, 0.16, 0.16), M["gold"] if bi != 1 else M["lemon"], segments=14, rings=8)
for k in range(12):
    a = TAU * k / 12 + 0.13
    px, py = TX + math.cos(a) * (TR + 0.14), TY + math.sin(a) * (TR + 0.14)
    B.tube(f"turret_pilaster{k}", [(px, py, 4.36), (px, py, 7.54)], 0.07, 8, M["cream"], smooth=True)
# top crown rings
arc_shell("turret_crown", TX, TY, TR + 0.12, 0.0, TAU, 7.54, 7.86, M["mint"], n=28, thick=0.26)
arc_tube("turret_crown_gold", TX, TY, TR + 0.265, 0.0, TAU, 7.70, 0.055, M["gold"], n=32)
for k in range(16):
    a = TAU * k / 16
    C.gumdrop(f"turret_crown_drop{k}", (TX + math.cos(a) * (TR + 0.27), TY + math.sin(a) * (TR + 0.27), 7.56), 0.105, [M["rose"], M["cream"], M["lemon"]][k % 3])
# swirled candy cap (stacked lathe bands)
CBZ = 7.84
capbands = [
    ("rose", [(TR + 0.30, 0.0), (TR + 0.23, 0.12), (TR + 0.02, 0.38), (TR - 0.24, 0.64), (TR - 0.52, 0.88)]),
    ("cream", [(TR - 0.24, 0.64), (TR - 0.52, 0.88), (TR - 0.72, 1.10)]),
    ("mint", [(TR - 0.52, 0.88), (TR - 0.72, 1.10), (TR - 0.86, 1.30), (TR - 0.94, 1.48), (0.04, 1.62)]),
]
for i, (mm, prof) in enumerate(capbands):
    B.lathe(f"turret_cap_band{i}", [(0.0, prof[0][1])] + prof + [(0.0, prof[-1][1])], 30, M[mm], center=(TX, TY, CBZ), smooth=True)
for k in range(8):
    a = TAU * k / 8 + 0.2
    pts = [(TX + math.cos(a + 0.42 * t * 2.2) * (TR + 0.31) * (1 - t * 0.905), TY + math.sin(a + 0.42 * t * 2.2) * (TR + 0.31) * (1 - t * 0.905), CBZ + 0.02 + 1.58 * t) for t in [j / 8 for j in range(9)]]
    B.tube(f"turret_cap_rib{k}", pts, [0.062 * (1 - 0.45 * j / 8) for j in range(9)], 7, M["icing"], smooth=True)
for zz, rr in ((0.40, TR + 0.015), (0.64, TR - 0.24)):
    B.lathe(f"turret_cap_hoop{zz}", [(rr - 0.02, -0.04), (rr + 0.045, -0.025), (rr + 0.045, 0.025), (rr - 0.02, 0.04)], 30, M["gold"], center=(TX, TY, CBZ + zz), smooth=True)
B.sphere_uv("turret_cap_finial", (TX, TY, CBZ + 1.70), (0.17, 0.17, 0.17), M["gold"], segments=16, rings=9)
star("turret_cap_star", (TX, TY + 0.02, CBZ + 2.08), 0.30, M["lemon"], points=6, depth=0.10)
B.tube("turret_cap_stem", [(TX, TY, CBZ + 1.82), (TX, TY, CBZ + 1.94)], 0.04, 7, M["gold"], smooth=True)

# lanterns by the toy door
for i, lx in enumerate((0.38, 1.84)):
    lantern(f"door_lantern{i}", lx, 3.02, 3.27, 0.38, M, scale=0.74, arm=((lx, 2.62, 3.33), (lx, 3.02, 3.30)))

# projecting star toy sign from the left upper wall
sax, say = C.sign_arm("toy_arm", -2.72, 2.47, 5.72, 0.98, M["brass"], finial_mat=M["gold"])
star("toy_arm_star_front", (-2.72, 3.02, 5.06), 0.42, M["lemon"], points=8, depth=0.11)
star("toy_arm_star_back", (-2.72, 2.90, 5.06), 0.42, M["rose"], points=8, depth=0.11)
C.chain("toy_arm_chain", (sax, say, 5.72), (-2.72, 2.96, 5.44), M["brass"], r=0.026, links=3)
B.sphere_uv("toy_arm_boss", (-2.72, 3.085, 5.06), (0.13, 0.075, 0.13), M["choco"], segments=14, rings=8)

scale_xy(0.915)
views = [
    {"name": "hero", "pos": (9.2, 18.6, 8.2), "target": (0.1, 0.4, 5.65), "lens": 36},
    {"name": "gumball_detail", "pos": (3.6, 10.6, 3.3), "target": (-0.2, 2.8, 2.25), "lens": 42},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.26, 0.24), sun_color=(1.0, 0.85, 0.70),
                      sky=(0.50, 0.60, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.10, target_tris=63000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
