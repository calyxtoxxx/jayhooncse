"""Phase3_CandyHamletB - Peppermint Gable Cottage.

A compact steep-gabled storybook cottage: tall mint frosting roof with cream
scalloped shingles and piped sugar icicles, wafer gable with chocolate timber
and lit attic windows, rounded glass bay with a swirled candy cap, and a
striped peppermint porch with candy-cane columns sheltering the arched door.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHamletB"
ROOT = B.reset(NAME, seed=8402)

M = palette("p3hb", {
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
}, lite=("wafer", "choco", "cream", "rose"))

W, D, Z0, ZE, RISE, HD = 2.65, 2.55, 0.28, 3.45, 3.35, 2.96
PEAK = ZE + RISE


def arc_shell(name, cx, cy, r, a0, a1, z0, z1, mat, n=16, thick=0.06, cap=True):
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
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


def arc_tube(name, cx, cy, r, a0, a1, z, rad, mat, n=20, sides=7):
    pts = [(cx + math.cos(a0 + (a1 - a0) * k / n) * r, cy + math.sin(a0 + (a1 - a0) * k / n) * r, z) for k in range(n + 1)]
    return B.tube(name, pts, rad, sides, mat, smooth=True)


# ---------------------------------------------------------------------------
# Walls
# ---------------------------------------------------------------------------
B.box("plinth", (0, 0, 0.14), (W * 2 + 0.26, D * 2 + 0.26, 0.28), M["choco"], bevel=0.06, segments=2)
B.box("plinth_course", (0, 0, 0.285), (W * 2 + 0.16, D * 2 + 0.16, 0.075), M["cream"], bevel=0.03)
C.wall_x("front", -W, W, D, 0.26, Z0, ZE, [(-2.20, -0.50, 0.70, 3.04), (0.66, 1.66, 0.42, 2.55)], M["wafer"])
C.wall_x("back", -W, W, -D, 0.26, Z0, ZE, [(-1.72, -0.74, 1.02, 2.36), (0.74, 1.72, 1.02, 2.36)], M["wafer"])
C.wall_y("left", -W, 0.26, -D, D, Z0, ZE, [(-1.55, -0.55, 1.02, 2.36)], M["wafer"])
C.wall_y("right", W, 0.26, -D, D, Z0, ZE, [(-1.55, -0.55, 1.02, 2.36)], M["wafer"])
# front gable wall triangle
tri = [(-W, 0.0), (W, 0.0), (0.0, RISE - 0.10)]
B.extrude_poly("gable_wall", tri, 0.26, M["wafer"], origin=(0, D, ZE), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
B.box("wall_plate", (0, 0, ZE - 0.02), (W * 2 + 0.08, D * 2 + 0.08, 0.16), M["choco"], bevel=0.04)

# chocolate corner posts and belts
for sx in (-W, W):
    for sy in (-D, D):
        B.box("corner_post", (sx, sy, (Z0 + ZE) / 2), (0.32, 0.32, ZE - Z0), M["choco"], bevel=0.055, segments=2)
        for zz in (0.66, 1.64, 2.55, ZE - 0.30):
            B.box("corner_band", (sx, sy, zz), (0.37, 0.37, 0.10), M["cream"], bevel=0.03)
for zz, hh in ((1.00, 0.12), (0.90, 0.07)):
    B.box("rail_front_r", (1.75, D, zz), (1.45, 0.32, hh), M["choco"], bevel=0.035)
    B.box("rail_back", (0, -D, zz), (W * 2 - 0.3, 0.32, hh), M["choco"], bevel=0.035)
    B.box("rail_left", (-W, 0, zz), (0.32, D * 2 - 0.3, hh), M["choco"], bevel=0.035)
    B.box("rail_right", (W, 0, zz), (0.32, D * 2 - 0.3, hh), M["choco"], bevel=0.035)

# gable chocolate timbering and lit attic openings
B.tube("gable_king", [(0, D + 0.16, ZE + 0.08), (0, D + 0.16, PEAK - 0.62)], 0.075, 8, M["choco"], smooth=True)
for sg in (-1, 1):
    B.tube(f"gable_brace{sg}", [(sg * 2.35, D + 0.16, ZE + 0.14), (sg * 1.45, D + 0.16, ZE + 0.88), (sg * 0.10, D + 0.16, ZE + 1.78)], 0.055, 7, M["choco"], smooth=True)
    B.tube(f"gable_collar{sg}", [(sg * 0.08, D + 0.17, ZE + 1.90), (sg * 1.35, D + 0.17, ZE + 1.90)], 0.06, 8, M["choco"], smooth=True)
B.box("gable_sillbeam", (0, D + 0.16, ZE + 0.10), (W * 2 - 0.36, 0.15, 0.15), M["choco"], bevel=0.04)
# attic lancet window
C.opening_window("attic_win", (0.0, D + 0.13, 4.18), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.74, 1.08, 0.26, M["cream"], M["glass"],
                 mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1, frame_r=0.055, trim_mat=M["mint"], trim_r=0.038, sill_mat=M["cream"])
C.flower_box("attic_box", 0.0, D + 0.27, 3.92, 0.86, 0.27, M["choco"], [M["rose"], M["lemon"], M["pink"], M["mint"]], M["lime"], n=7)
# round attic oculus above the collar
C.opening_window("attic_oculus", (0.0, D + 0.13, 5.50), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.48, 0.48, 0.26, M["gold"], M["glass"],
                 mull_mat=M["gold"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=0, frame_r=0.04, trim_mat=M["rose"], trim_r=0.035, sill_mat=M["cream"], sill=False)

# side and back lit windows with flower boxes
for tag, sx, xc in (("l", -1, -W), ("r", 1, W)):
    yw = -1.05
    C.opening_window(f"side_win_{tag}", (xc + sx * 0.13, yw, 1.04), (0, -sx, 0), (0, 0, 1), (sx, 0, 0), 1.0, 1.32, 0.26, M["cream"], M["glass"],
                     mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1, frame_r=0.055, trim_mat=M["mint"] if sx < 0 else M["rose"], trim_r=0.038, sill_mat=M["cream"])
    B.box(f"side_box_{tag}", (xc + sx * 0.28, yw, 0.82), (0.27, 1.14, 0.22), M["choco"], bevel=0.048)
    for k in range(6):
        C.gumdrop(f"side_drop_{tag}_{k}", (xc + sx * 0.30, yw - 0.46 + 0.92 * k / 5, 0.93), 0.08 + 0.02 * (k % 2), [M["rose"], M["lemon"], M["mint"], M["pink"]][k % 4])
        B.sphere_uv(f"side_leaf_{tag}_{k}", (xc + sx * 0.32, yw - 0.40 + 0.92 * k / 5, 1.02), (0.05, 0.07, 0.045), M["lime"], segments=8, rings=5)
for i, xw in enumerate((-1.23, 1.23)):
    C.opening_window(f"back_win{i}", (xw, -D + 0.13, 1.04), (-1, 0, 0), (0, 0, 1), (0, -1, 0), 0.94, 1.30, 0.26, M["cream"], M["glass"],
                     mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1, frame_r=0.055, trim_mat=M["rose"], trim_r=0.038, sill_mat=M["cream"])
    B.box(f"back_box{i}", (xw, -D - 0.27, 0.82), (1.04, 0.26, 0.21), M["choco"], bevel=0.045)
    for k in range(6):
        C.gumdrop(f"back_drop{i}_{k}", (xw - 0.42 + 0.84 * k / 5, -D - 0.29, 0.93), 0.08 + 0.02 * (k % 2), [M["rose"], M["lemon"], M["mint"]][k % 3])

# ---------------------------------------------------------------------------
# Steep mint frosting roof with piped scalloped shingles and sugar icicles
# ---------------------------------------------------------------------------
ROOF, zg = C.roof_yridge("roof_steep", 0.0, HD, -2.88, 2.82, ZE, RISE, M["mint"], p=2.05, q=1.0, thick=0.17, nx=28, ny=22, smooth=True)


def add_scales(tag, y0, y1, rows=7, cols=10, sc=0.36):
    for side_sg in (-1, 1):
        for r in range(rows):
            t = (r + 0.5) / rows
            for c in range(cols + (r % 2)):
                yy = y0 + 0.18 + (y1 - y0 - 0.36) * (c + 0.52 - 0.5 * (r % 2)) / cols
                xx = side_sg * HD * t
                zz = zg(xx)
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
                pts = [(-sc * 0.5, 0.0), (sc * 0.5, 0.0)] + [(math.cos(PI * k / 4) * sc * 0.5, -math.sin(PI * k / 4) * sc * 0.80) for k in range(5)]
                B.extrude_poly(f"scale_{tag}_{side_sg}_{r}_{c}", pts, 0.048, M["cream"], origin=tuple(Vector((xx, yy, zz)) + N * 0.055), U=tuple(U), V=tuple(V), N=tuple(N))


add_scales("all", -2.88, 2.82, rows=7, cols=10, sc=0.36)
# piped ridge, bargeboards and sugar icicles on the front gable verge
for sg in (-1, 1):
    B.tube(f"barge_roof{sg}", [(sg * (HD + 0.05), 2.86, ZE + 0.03), (sg * HD * 0.72, 2.86, zg(sg * HD * 0.72) + 0.06), (sg * HD * 0.38, 2.86, zg(sg * HD * 0.38) + 0.06), (0, 2.86, PEAK + 0.08)], 0.10, 9, M["cream"], smooth=True)
    # eave rolls along both sides
    B.tube(f"eave_roll{sg}", [(sg * HD, -2.9 + 5.76 * k / 22, ZE + 0.02) for k in range(23)], 0.10, 9, M["cream"], smooth=True)
    for k in range(15):
        yy = -2.80 + 5.5 * k / 14
        C.gumdrop(f"eave_drop_{sg}_{k}", (sg * (HD + 0.02), yy, ZE - 0.10), 0.10, [M["rose"], M["cream"], M["mint"], M["lemon"]][k % 4])
    # icicle drips hanging from the front bargeboard
    for k in range(7):
        tt = 0.12 + k * 0.115
        xx = sg * HD * tt
        zz = zg(xx)
        length = 0.28 + 0.18 * ((k * 3) % 4) / 3.0
        C.gumdrop(f"icicle_{sg}_{k}", (xx, 2.92, zz - 0.06 - length), 0.085, M["icing"], tall=1.0 / 0.085 * 0.11 + 1.2)
B.tube("ridge_roll", [(0, -2.92, PEAK + 0.05), (0, 2.88, PEAK + 0.05)], 0.105, 10, M["cream"], smooth=True)
for k in range(15):
    yy = -2.82 + 5.6 * k / 14
    B.sphere_uv(f"ridge_bead{k}", (0, yy, PEAK + 0.15), (0.09, 0.09, 0.085), M["rose"] if k % 2 else M["cream"], segments=10, rings=6)
C.gumdrop("ridge_finial_front", (0, 2.88, PEAK + 0.06), 0.19, M["gold"], tall=1.6)
C.gumdrop("ridge_finial_back", (0, -2.90, PEAK + 0.06), 0.19, M["gold"], tall=1.6)
star("gable_star", (0, 2.98, PEAK + 0.66), 0.28, M["gold"], points=6, depth=0.10)

# ---------------------------------------------------------------------------
# Rounded glass bay on the left front with a swirled candy cone cap
# ---------------------------------------------------------------------------
BX, BY, BR = -1.35, D, 0.92
A0, A1 = 0.05, PI - 0.05
B.lathe("bay_base", [(0.0, 0.0), (BR + 0.10, 0.0), (BR + 0.11, 0.12), (BR + 0.06, 0.20), (BR - 0.02, 0.24)], 24, M["choco"], center=(BX, BY, 0.34), smooth=True)
arc_shell("bay_dado", BX, BY, BR + 0.02, A0, A1, 0.56, 0.88, M["choco"], n=20, thick=0.14)
arc_shell("bay_dado_trim", BX, BY, BR + 0.06, A0 - 0.02, A1 + 0.02, 0.82, 0.94, M["cream"], n=20, thick=0.12)
arc_shell("bay_glass", BX, BY, BR - 0.02, A0, A1, 0.90, 2.86, M["glass"], n=24, thick=0.045)
for zz, rad in ((0.90, 0.060), (1.88, 0.042), (2.86, 0.060)):
    arc_tube(f"bay_bar_{zz}", BX, BY, BR + 0.05, A0, A1, zz, rad, M["cream"], n=26)
for k in range(8):
    a = A0 + (A1 - A0) * k / 7
    px, py = BX + math.cos(a) * (BR + 0.05), BY + math.sin(a) * (BR + 0.05)
    B.tube(f"bay_post{k}", [(px, py, 0.88), (px, py, 2.90)], 0.060, 9, M["cream"], smooth=True)
    if k % 2 == 0:
        B.sphere_uv(f"bay_post_cap{k}", (px, py, 1.88), (0.075, 0.075, 0.07), M["brass"], segments=12, rings=7)
        B.sphere_uv(f"bay_post_base{k}", (px, py, 0.93), (0.085, 0.085, 0.08), M["brass"], segments=12, rings=7)
arc_shell("bay_header", BX, BY, BR + 0.04, A0 - 0.03, A1 + 0.03, 2.86, 3.14, M["cream"], n=22, thick=0.17)
arc_tube("bay_header_rose", BX, BY, BR + 0.10, A0 - 0.06, A1 + 0.06, 2.99, 0.055, M["rose"], n=26)
for k in range(11):
    a = A0 - 0.06 + (A1 - A0 + 0.12) * k / 10
    C.gumdrop(f"bay_header_drop{k}", (BX + math.cos(a) * (BR + 0.17), BY + math.sin(a) * (BR + 0.17), 3.08), 0.085, [M["rose"], M["cream"], M["lemon"]][k % 3])
# stacked swirled cone cap
CBZ = 3.11
cb = [
    ("rose", [(BR + 0.22, 0.0), (BR + 0.25, 0.07), (BR + 0.18, 0.21), (BR + 0.02, 0.38), (BR - 0.14, 0.52)]),
    ("cream", [(BR + 0.02, 0.38), (BR - 0.14, 0.52), (BR - 0.30, 0.66)]),
    ("mint", [(BR - 0.14, 0.52), (BR - 0.30, 0.66), (BR - 0.48, 0.82), (BR - 0.62, 0.98), (BR - 0.68, 1.10), (0.04, 1.24)]),
]
for i, (mm, prof) in enumerate(cb):
    B.lathe(f"bay_cap_band{i}", [(0.0, prof[0][1])] + prof + [(0.0, prof[-1][1])], 28, M[mm], center=(BX, BY, CBZ), smooth=True)
for k in range(8):
    a = TAU * k / 8 + 0.25
    pts = [(BX + math.cos(a + 0.46 * t * 2.1) * (BR + 0.24) * (1 - t * 0.90), BY + math.sin(a + 0.46 * t * 2.1) * (BR + 0.24) * (1 - t * 0.90), CBZ + 0.03 + 1.20 * t) for t in [j / 8 for j in range(9)]]
    B.tube(f"bay_cap_rib{k}", pts, [0.060 * (1 - 0.42 * j / 8) for j in range(9)], 7, M["icing"], smooth=True)
B.lathe("bay_cap_hoop", [(BR + 0.07, -0.035), (BR + 0.135, -0.022), (BR + 0.135, 0.022), (BR + 0.07, 0.035)], 28, M["gold"], center=(BX, BY, CBZ + 0.38), smooth=True)
B.sphere_uv("bay_cap_ball", (BX, BY, CBZ + 1.36), (0.17, 0.17, 0.17), M["gold"], segments=16, rings=9)
C.gumdrop("bay_cap_drop", (BX, BY, CBZ + 1.48), 0.13, M["rose"], tall=1.5)

# ---------------------------------------------------------------------------
# Peppermint porch: deck, striped posts, gabled candy roof, railings, lantern
# ---------------------------------------------------------------------------
PX = 1.15
DK = 0.52
B.box("porch_deck", (PX, 3.00, DK - 0.09), (1.94, 1.02, 0.18), M["choco"], bevel=0.055, segments=2)
B.box("porch_deck_top", (PX, 3.00, DK - 0.012), (1.98, 1.06, 0.055), M["cream"], bevel=0.028)
for k in range(7):
    B.box("porch_deck_stripe", (PX - 0.84 + 1.68 * k / 6, 3.0, DK + 0.018), (0.085, 1.0, 0.016), M["red"] if k % 2 == 0 else M["mint"])
B.box("porch_step_hi", (PX, 3.595, 0.41), (1.46, 0.34, 0.16), M["cream"], bevel=0.045, segments=2)
B.box("porch_step_hi_cap", (PX, 3.595, 0.495), (1.40, 0.29, 0.028), M["red"], bevel=0.012)
B.box("porch_step_lo", (PX, 3.795, 0.265), (1.66, 0.34, 0.16), M["cream"], bevel=0.045, segments=2)
B.box("porch_step_lo_cap", (PX, 3.795, 0.35), (1.60, 0.29, 0.028), M["mint"], bevel=0.012)
for sg in (-1, 1):
    xx = PX + sg * 0.86
    B.tube(f"porch_step_cheek{sg}", [(xx, 2.62, DK + 0.07), (xx, 3.44, DK + 0.07), (xx, 3.55, 0.52), (xx, 3.72, 0.33), (xx, 3.90, 0.20)], [0.07, 0.07, 0.065, 0.06, 0.05], 8, M["rose"], smooth=True)
    B.sphere_uv(f"porch_step_ball{sg}", (xx, 3.48, DK + 0.15), (0.095, 0.095, 0.10), M["gold"], segments=14, rings=8)
# candy-cane columns
for i, px in enumerate((PX - 0.74, PX + 0.74)):
    turned_post(f"cane_post{i}", px, 3.42, DK, 2.96, 0.088, M, body="cream", stripe="red", spiral=True)
    B.sphere_uv(f"cane_post_cap{i}", (px, 3.42, 2.98), (0.12, 0.12, 0.115), M["gold"], segments=14, rings=8)
# beam and arched fretwork
B.box("porch_beam", (PX, 3.42, 3.04), (1.94, 0.21, 0.18), M["cream"], bevel=0.05, segments=2)
B.box("porch_beam_trim", (PX, 3.53, 3.04), (1.86, 0.055, 0.065), M["red"], bevel=0.022)
pts = []
for k in range(13):
    t = k / 12
    pts.append((PX - 0.60 + 1.20 * t, 3.43, 2.74 - 0.20 * math.sin(PI * t)))
B.tube("porch_arch", pts, 0.048, 8, M["red"], smooth=True)
B.sphere_uv("porch_arch_bead", (PX, 3.43, 2.52), (0.085, 0.07, 0.10), M["gold"], segments=12, rings=7)
# striped gable roof (5 stripes per slope)
RZ, EW, EZ, PY0, PY1 = 3.80, 1.05, 3.08, 2.48, 3.68
for sgn in (-1, 1):
    for k in range(5):
        a, b = k / 5.0, (k + 1) / 5.0
        mat = M["red"] if k % 2 == 0 else M["cream"]
        va = (PX + sgn * EW * a, RZ - (RZ - EZ) * a)
        vb = (PX + sgn * EW * b, RZ - (RZ - EZ) * b)
        vs = []
        for yy in (PY0, PY1):
            vs += [(va[0], yy, va[1]), (vb[0], yy, vb[1]), (vb[0], yy, vb[1] - 0.10), (va[0], yy, va[1] - 0.10)]
        fs = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        B.mesh_obj(f"porch_roof_{sgn}_{k}", vs, fs, mat, bevel=0.025)
    B.tube(f"porch_eave_roll{sgn}", [(PX + sgn * (EW + 0.02), PY0, EZ + 0.02), (PX + sgn * (EW + 0.02), PY1 + 0.02, EZ + 0.02)], 0.065, 8, M["cream"], smooth=True)
    for k in range(5):
        yy = PY0 + 0.15 + (PY1 - PY0 - 0.2) * k / 4
        C.gumdrop(f"porch_eave_drop{sgn}_{k}", (PX + sgn * (EW + 0.025), yy, EZ - 0.07), 0.075, [M["cream"], M["mint"], M["rose"]][k % 3])
B.tube("porch_ridge_roll", [(PX, PY0 - 0.02, RZ + 0.035), (PX, PY1 + 0.05, RZ + 0.035)], 0.075, 9, M["cream"], smooth=True)
B.sphere_uv("porch_ridge_knob", (PX, PY1 + 0.06, RZ + 0.08), (0.09, 0.09, 0.09), M["gold"], segments=14, rings=8)
# porch pediment triangle with swirled mint medallion
gp = [(-EW + 0.10, 0.0), (EW - 0.10, 0.0), (0.0, RZ - EZ - 0.12)]
B.extrude_poly("porch_pediment", gp, 0.10, M["mint"], origin=(PX, PY1 - 0.07, EZ + 0.02), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04)
for k in range(3):
    B.lathe(f"porch_medallion{k}", [(0.0, 0.0), (0.19 - k * 0.055, 0.0), (0.19 - k * 0.055, 0.05), (0.0, 0.05)], 20, M[["red", "cream", "rose"][k]], center=(PX, PY1 - 0.01 + k * 0.035, EZ + 0.25), smooth=True) if False else None
B.sphere_uv("porch_medallion", (PX, PY1 + 0.035, EZ + 0.29), (0.20, 0.065, 0.20), M["rose"], segments=20, rings=10)
B.ring_torus("porch_medallion_ring", (PX, PY1 + 0.09, EZ + 0.29), 0.205, 0.04, M["cream"], segments=22, sides=7, axis="Y")
B.sphere_uv("porch_medallion_heart", (PX, PY1 + 0.105, EZ + 0.29), (0.075, 0.04, 0.075), M["gold"], segments=14, rings=8)
B.tube("porch_medallion_swirl", [(PX + math.cos(a) * 0.15 * (1 - a / 14), PY1 + 0.11, EZ + 0.29 + math.sin(a) * 0.15 * (1 - a / 14)) for a in [k * 0.45 for k in range(15)]], 0.022, 6, M["cream"], smooth=True)
# side railings and lantern
railing("porch_rail_l", (PX - 0.72, 2.66), (PX - 0.72, 3.34), DK + 0.02, 0.76, M, rail="cream", baluster="red", r_top=0.058, n=4, bead="gold")
railing("porch_rail_r", (PX + 0.72, 2.66), (PX + 0.72, 3.34), DK + 0.02, 0.76, M, rail="cream", baluster="mint", r_top=0.058, n=4, bead="gold")
lantern("porch_lantern", PX, 3.05, 3.22, 0.36, M, scale=0.76)
C.chain("porch_lantern_chain", (PX, 3.05, 3.30), (PX, 3.05, 3.16), M["brass"], r=0.026, links=2)

# arched front door with peppermint trim, steps and knob hardware
door("front_door", PX, D, 0.44, 0.98, 2.12, M, arch="round", leaf="rose", frame="cream", glass="glass", trim="mint", wall="wafer", knob="gold", panels=2)

# potted peppermint topiary at the right porch corner
B.lathe("mint_pot", [(0.0, 0.0), (0.17, 0.0), (0.20, 0.05), (0.24, 0.30), (0.27, 0.34), (0.27, 0.39), (0.21, 0.39), (0.0, 0.33)], 16, M["choco"], center=(2.42, 2.88, 0.30), smooth=True)
B.ico_blob("mint_bush", (2.42, 2.88, 0.88), (0.28, 0.28, 0.30), 23, M["mint"], subdiv=2, amount=0.14, smooth=True, freq=1.4)
for k in range(6):
    a = TAU * k / 6
    B.sphere_uv(f"mint_bloom{k}", (2.42 + math.cos(a) * 0.24, 2.88 + math.sin(a) * 0.24, 0.92 + 0.07 * math.sin(2 * a)), (0.075, 0.075, 0.07), M["red"] if k % 2 else M["cream"], segments=10, rings=6)

# chimney on the right rear roof slope
chimney("gable_chimney", 1.72, -0.75, 5.00, 7.10, 0.64, 0.55, M, body="wafer", cap="cream", trim="red", pots=2, pot_mat="mint")
B.box("chimney_flash", (1.72, -0.75, 5.10), (0.94, 0.82, 0.13), M["choco"], rot=(0, 0.24, 0.0), bevel=0.04)

scale_xy(0.95, 0.985)
views = [
    {"name": "hero", "pos": (6.9, 13.2, 5.3), "target": (0.0, 0.25, 3.75), "lens": 40},
    {"name": "porch_detail", "pos": (5.4, 8.4, 4.6), "target": (0.65, 2.2, 2.35), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.24, 0.30, 0.22), sun_color=(1.0, 0.85, 0.69),
                      sky=(0.50, 0.61, 0.79), sun_energy=3.3, exposure=0.11, ground_z=-0.10, target_tris=30000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
