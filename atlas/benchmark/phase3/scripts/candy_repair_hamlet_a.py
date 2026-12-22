"""Phase3_CandyHamletA - Macaron Cottage.

Compact storybook cottage with wafer walls, chocolate timber framing, a big
ruffled pink macaron dome roof with cream filling, arched door under a striped
hood, lit mullioned windows, flower boxes and a wafer chimney.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHamletA"
ROOT = B.reset(NAME, seed=8401)

M = palette("p3ha", {
    "wafer": ("ct_wafer", 0.72, 1.0),
    "choco": ("ct_choco", 0.62, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
    "mint": ("ct_mint", 0.55, 1.0),
}, {
    "glass": (hx("ffc677"), 0.12, 0.0, hx("ff9d45"), 1.55, 0.55),
    "brass": (hx("d8a447"), 0.28, 0.88, None, 0.0, 0.2),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "lamp": (hx("ffe3a0"), 0.3, 0.0, hx("ffbf5e"), 3.2),
    "red": (hx("e0485a"), 0.30, 0.0, None, 0.0, 0.35),
    "pink": (hx("ff9fb8"), 0.34, 0.0, None, 0.0, 0.35),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe374"), 0.32, 0.0, None, 0.0, 0.35),
    "icing": (hx("fff1df"), 0.42, 0.0, None, 0.0, 0.2),
    "ink": (hx("5a2e35"), 0.5, 0.0),
}, lite=("wafer", "choco", "cream"))

W = 2.72          # half width
D = 2.62          # half depth
Z0, ZW = 0.28, 3.42


def front_win(name, x, z0, w, h, trim="mint"):
    rect_window(name, x, D, z0, w, h, M, frame="cream", glass="glass", trim=trim, n_v=1, n_h=1, thick=0.26, arch="round", wall="wafer", frame_r=0.058, trim_r=0.038)


def side_win(name, xc, sign, yw, z0, w, h, trim="mint"):
    C.opening_window(name, (xc + sign * 0.13, yw, z0), (0, -sign, 0), (0, 0, 1), (sign, 0, 0), w, h, 0.26, M["cream"], M["glass"],
                     mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1, frame_r=0.054, trim_mat=M[trim], trim_r=0.036, sill_mat=M["cream"])


# ---------------------------------------------------------------------------
# Plinth and walls
# ---------------------------------------------------------------------------
B.box("plinth", (0, 0, 0.15), (W * 2 + 0.26, D * 2 + 0.26, 0.30), M["choco"], bevel=0.06, segments=2)
B.box("plinth_course", (0, 0, 0.30), (W * 2 + 0.16, D * 2 + 0.16, 0.08), M["cream"], bevel=0.03)
C.wall_x("front", -W, W, D, 0.26, Z0, ZW, [(-1.02, 0.10, 0.42, 2.60), (0.86, 1.86, 1.06, 2.36), (-2.30, -1.46, 1.06, 2.30)], M["wafer"])
C.wall_x("back", -W, W, -D, 0.26, Z0, ZW, [(-1.70, -0.72, 1.06, 2.36), (0.72, 1.70, 1.06, 2.36)], M["wafer"])
C.wall_y("left", -W, 0.26, -D, D, Z0, ZW, [(-0.62, 0.38, 1.06, 2.36)], M["wafer"])
C.wall_y("right", W, 0.26, -D, D, Z0, ZW, [(-0.62, 0.38, 1.06, 2.36)], M["wafer"])
# top wall plate
B.box("wall_plate", (0, 0, ZW - 0.02), (W * 2 + 0.06, D * 2 + 0.06, 0.16), M["choco"], bevel=0.04)

# chocolate corner timbers with biscuit pegs
for sx in (-W, W):
    for sy in (-D, D):
        B.box("corner_post", (sx, sy, (Z0 + ZW) / 2), (0.32, 0.32, ZW - Z0), M["choco"], bevel=0.055, segments=2)
        for zz in (0.66, 1.62, 2.55, ZW - 0.30):
            B.box("corner_band", (sx, sy, zz), (0.37, 0.37, 0.10), M["cream"], bevel=0.03)
        for zz in (0.98, 2.10):
            C.gumdrop("corner_peg", (sx, sy + (0.165 if sy > 0 else -0.165), zz), 0.06, M["brass"])
# horizontal mid rail wrapping around the walls
for zz, hh in ((1.02, 0.12), (0.92, 0.07)):
    B.box("rail_front", (0, D, zz), (W * 2 - 0.3, 0.32, hh), M["choco"], bevel=0.035)
    B.box("rail_back", (0, -D, zz), (W * 2 - 0.3, 0.32, hh), M["choco"], bevel=0.035)
    B.box("rail_left", (-W, 0, zz), (0.32, D * 2 - 0.3, hh), M["choco"], bevel=0.035)
    B.box("rail_right", (W, 0, zz), (0.32, D * 2 - 0.3, hh), M["choco"], bevel=0.035)

# arched door and striped hood
door("cottage_door", -0.46, D, 0.42, 0.98, 2.16, M, arch="round", leaf="choco", frame="cream", glass="glass", trim="rose", wall="wafer", knob="brass")
steps("door_steps", -0.46, D + 0.12, 0.42, 1.16, M["cream"], n=3, rise=0.135, tread=0.28, depth=1.2)
C.awning("door_awning", -1.04, 0.12, D, D + 0.66, 2.72, 2.42, 5, M["rose"], M["cream"], M["mint"], M["brass"], sag=0.075, valance_drop=0.19, scroll_xs=[-0.96, 0.04], wall_y=D + 0.02)

# front windows + flower boxes + shutters
front_win("big_win", 1.36, 1.08, 1.0, 1.28, trim="mint")
front_win("small_win", -1.88, 1.08, 0.84, 1.22, trim="rose")
for xc, ww, mats in ((1.36, 1.0, ["rose", "lemon", "pink", "mint", "red"]), (-1.88, 0.84, ["rose", "lemon", "mint", "pink"])):
    C.flower_box(f"win_box_{xc}", xc, D + 0.26, 0.82, ww + 0.12, 0.28, M["choco"], [M[m] for m in mats], M["lime"], n=7)
    for k in range(3):
        B.sphere_uv(f"win_leaf_{xc}_{k}", (xc - ww * 0.3 + ww * 0.3 * k, D + 0.32, 0.92), (0.075, 0.055, 0.04), M["lime"], segments=8, rings=5)
# little heart-like plaque above door
signboard("door_plaque", (-0.46, D + 0.20, 3.02), 1.32, 0.32, M, board="mint", frame="brass", text="MACARON", text_mat="cream", text_size=0.18, depth=0.085, r=0.10)

# side & rear lit windows
for tag, sx, xc in (("l", -1, -W), ("r", 1, W)):
    side_win(f"side_win_{tag}", xc, sx, -0.12, 1.08, 0.98, 1.26, trim="mint" if sx < 0 else "rose")
    B.box(f"side_box_{tag}", (xc + sx * 0.27, -0.12, 0.84), (0.26, 1.10, 0.21), M["choco"], bevel=0.045)
    for k in range(6):
        C.gumdrop(f"side_drop_{tag}_{k}", (xc + sx * 0.29, -0.58 + 0.92 * k / 5, 0.95), 0.075 + 0.018 * (k % 2), [M["rose"], M["lemon"], M["mint"], M["pink"]][k % 4])
for i, xw in enumerate((-1.21, 1.21)):
    C.opening_window(f"back_win{i}", (xw, -D + 0.13, 1.08), (-1, 0, 0), (0, 0, 1), (0, -1, 0), 0.92, 1.24, 0.26, M["cream"], M["glass"],
                     mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1, frame_r=0.054, trim_mat=M["mint"], trim_r=0.036, sill_mat=M["cream"])
    B.box(f"back_box{i}", (xw, -D - 0.26, 0.84), (1.02, 0.25, 0.20), M["choco"], bevel=0.045)
    for k in range(6):
        C.gumdrop(f"back_drop{i}_{k}", (xw - 0.42 + 0.84 * k / 5, -D - 0.28, 0.94), 0.075 + 0.018 * (k % 2), [M["rose"], M["lemon"], M["mint"]][k % 3])

# window lanterns either side of door
for i, lx in enumerate((-1.12, 0.22)):
    lantern(f"door_lantern{i}", lx, D + 0.34, 2.76, 0.34, M, scale=0.68, arm=((lx, D + 0.02, 2.82), (lx, D + 0.34, 2.80)))

# ---------------------------------------------------------------------------
# Macaron dome roof: ruffled pink shells with a piped cream filling ring
# ---------------------------------------------------------------------------
R = 2.83
B.lathe("dome_skirt", [(R + 0.06, 3.385), (R + 0.11, 3.42), (R + 0.11, 3.51), (R + 0.02, 3.55)], 40, M["cream"], center=(0, 0, 0), smooth=True)


def ruffle(a, j, z):
    return 1.0 + 0.032 * math.cos(16 * a) * max(0.0, 1.0 - (z - 3.55) / 0.9)


lower = [(0.0, 3.54), (R - 0.34, 3.54), (R - 0.05, 3.555), (R + 0.02, 3.61), (R - 0.01, 3.72), (R - 0.10, 3.84), (R - 0.22, 3.96), (R - 0.37, 4.04)]
B.lathe("macaron_bottom_shell", lower, 48, M["rose"], center=(0, 0, 0), smooth=True, radial_fn=ruffle)
fill = [(R - 0.44, 3.98), (R - 0.27, 3.97), (R - 0.19, 4.02), (R - 0.16, 4.10), (R - 0.20, 4.17), (R - 0.29, 4.21), (R - 0.45, 4.20)]
B.lathe("macaron_filling", fill, 48, M["cream"], center=(0, 0, 0), smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.022 * math.cos(24 * a))
upper = [(0.0, 4.18), (R - 0.44, 4.18), (R - 0.23, 4.19), (R - 0.07, 4.25), (R + 0.01, 4.36), (R + 0.005, 4.47), (R - 0.06, 4.62), (R - 0.20, 4.86), (R - 0.46, 5.18), (R - 0.86, 5.58), (R - 1.34, 5.98), (R - 1.84, 6.32), (R - 2.22, 6.56), (R - 2.50, 6.70), (R - 2.63, 6.80), (R - 2.67, 6.86)]
B.lathe("macaron_top_shell", upper, 48, M["rose"], center=(0, 0, 0), smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.03 * math.cos(16 * a) * max(0.0, 1.0 - (z - 4.2) / 0.75))
# piped ribs down the dome
for k in range(12):
    a = TAU * k / 12 + PI / 12
    pts = []
    for rr, zz in ((R - 0.07, 4.28), (R - 0.015, 4.40), (R - 0.03, 4.52), (R - 0.14, 4.76), (R - 0.36, 5.02), (R - 0.72, 5.40), (R - 1.12, 5.78), (R - 1.55, 6.14), (R - 2.0, 6.46), (R - 2.32, 6.66)):
        pts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
    B.tube(f"dome_rib{k}", pts, [0.042, 0.046, 0.046, 0.044, 0.042, 0.040, 0.038, 0.036, 0.034, 0.03], 7, M["cream"], smooth=True)
# pearl beads around filling ring and eave
for k in range(28):
    a = TAU * k / 28
    rr = R - 0.155
    B.sphere_uv(f"fill_pearl{k}", (math.cos(a) * rr, math.sin(a) * rr, 4.095), (0.075, 0.075, 0.075), M["icing"], segments=10, rings=6)
for k in range(32):
    a = TAU * k / 32
    rr = R + 0.105
    C.gumdrop(f"eave_drop{k}", (math.cos(a) * rr, math.sin(a) * rr, 3.35), 0.085, [M["rose"], M["cream"], M["mint"]][k % 3])
# finial: cherry on a gold sugar crown
B.lathe("dome_crown", [(0.0, 0.0), (0.22, 0.0), (0.25, 0.05), (0.18, 0.14), (0.09, 0.20), (0.06, 0.28), (0.0, 0.30)], 18, M["gold"], center=(0, 0, 6.83), smooth=True)
B.sphere_uv("dome_cherry", (0, 0, 7.28), (0.21, 0.21, 0.20), M["red"], segments=20, rings=10)
B.tube("dome_stem", [(0.0, 0.0, 7.44), (0.04, 0.0, 7.58), (0.13, 0.02, 7.68)], [0.035, 0.028, 0.02], 7, M["choco"], smooth=True)
B.sphere_uv("dome_leaf", (0.17, 0.03, 7.64), (0.12, 0.05, 0.035), M["lime"], segments=10, rings=6)

# chimney with striped wafer stack and two pots
chimney("dome_chimney", 1.48, -0.62, 4.72, 6.86, 0.64, 0.54, M, body="wafer", cap="cream", trim="rose", pots=2, pot_mat="choco")
B.box("chimney_flash", (1.48, -0.62, 4.78), (0.98, 0.86, 0.14), M["choco"], rot=(0, 0.20, 0.0), bevel=0.045)

# sugar daisies dotted on the dome sides
for k, (aa, zz, rr, mm, s) in enumerate(((0.45, 5.05, 2.33, "cream", 0.11), (2.25, 5.28, 2.04, "lemon", 0.10), (3.55, 5.10, 2.26, "mint", 0.10), (4.75, 5.38, 1.92, "cream", 0.095), (5.6, 4.95, 2.42, "pink", 0.105))):
    px, py = math.cos(aa) * rr, math.sin(aa) * rr
    # approximate dome surface normal (mostly radial with upward tilt)
    C.rosette(f"dome_daisy{k}", (px, py, zz), s, M[mm], M["gold"], petals=6, normal=(math.cos(aa) * 0.8, math.sin(aa) * 0.8, 0.6))

scale_xy(0.96, 0.985)
views = [
    {"name": "hero", "pos": (6.8, 12.6, 4.9), "target": (0.0, 0.35, 3.65), "lens": 40},
    {"name": "roof_detail", "pos": (6.0, 8.4, 8.6), "target": (0.2, 0.0, 5.1), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.31, 0.21), sun_color=(1.0, 0.84, 0.68),
                      sky=(0.50, 0.61, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.10, target_tris=30000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
