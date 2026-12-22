"""Phase3_CandyHouseE - Fizz & Fable Soda Shop.

Narrow corner shop: bow-front curved glass dispensary, striped sculpted bottle
roof sign, mint frosting roof, wrap-around rooftop terrace with railing.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyHouseE"
ROOT = B.reset(NAME, seed=8301)

M = palette("p3e", {
    "wafer": ("ct_wafer", 0.72, 1.0),
    "choco": ("ct_choco", 0.62, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
    "mint": ("ct_mint", 0.55, 1.0),
}, {
    "glass": (hx("ffc069"), 0.12, 0.0, hx("ff9a3c"), 1.55, 0.55),
    "glass_cool": (hx("9fe8d8"), 0.10, 0.0, hx("62d9c0"), 0.85, 0.55),
    "brass": (hx("d8a447"), 0.28, 0.88, None, 0.0, 0.2),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "lamp": (hx("ffe3a0"), 0.3, 0.0, hx("ffbf5e"), 3.2),
    "red": (hx("e0485a"), 0.30, 0.0, None, 0.0, 0.35),
    "pink": (hx("ff9fb8"), 0.34, 0.0, None, 0.0, 0.35),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "blue": (hx("72b9ef"), 0.30, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe374"), 0.32, 0.0, None, 0.0, 0.35),
    "grape": (hx("a77ad8"), 0.32, 0.0, None, 0.0, 0.35),
    "icing": (hx("fff1df"), 0.42, 0.0, None, 0.0, 0.2),
    "ink": (hx("5a2e35"), 0.5, 0.0),
})

Z0, ZG, ZU, ZR = 0.30, 4.05, 4.20, 7.62


def rotx(rot, x, y):
    return (x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot))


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


def arc_tube(name, cx, cy, r, a0, a1, z, rad, mat, n=24, sides=7):
    pts = [(cx + math.cos(a0 + (a1 - a0) * k / n) * r, cy + math.sin(a0 + (a1 - a0) * k / n) * r, z) for k in range(n + 1)]
    return B.tube(name, pts, rad, sides, mat, smooth=True)


# ---------------------------------------------------------------------------
# Ground storey walls (real punched openings)
# ---------------------------------------------------------------------------
B.box("plinth", (0, 0.05, 0.15), (6.72, 5.9, 0.30), M["cream"], bevel=0.07, segments=2)
B.box("plinth_choco", (0, 0.05, 0.07), (6.82, 6.0, 0.14), M["choco"], bevel=0.05)

# front (y = +2.85) : arched door, arched soda window, wide bow opening
C.wall_x("gf_front", -3.2, 3.2, 2.85, 0.28, Z0, ZG,
         [(-2.80, -1.74, 0.42, 2.80), (-1.58, -0.46, 1.02, 3.22), (-0.10, 2.56, 0.62, 3.50)], M["wafer"])
# back
C.wall_x("gf_back", -3.2, 3.2, -2.8, 0.28, Z0, ZG,
         [(-2.55, -1.45, 1.20, 3.20), (1.30, 2.40, 1.20, 3.20)], M["wafer"])
# left side (x = -3.2), two arched windows
C.wall_y("gf_left", -3.2, 0.28, -2.8, 2.85, Z0, ZG,
         [(-1.95, -0.80, 1.20, 3.20), (0.75, 1.90, 1.20, 3.20)], M["wafer"])
# right side (x = +3.2): one window at rear, bow covers front
C.wall_y("gf_right", 3.2, 0.28, -2.8, 2.85, Z0, ZG,
         [(-2.05, -0.85, 1.20, 3.20), (0.05, 0.85, 1.45, 3.15)], M["wafer"])
# corner / storey string course
for (cx, cy, sx, sy) in ((0, 2.85, 6.7, 0.36), (0, -2.8, 6.7, 0.36)):
    B.box("gf_band", (cx, cy, ZG + 0.02), (sx, sy, 0.22), M["cream"], bevel=0.06)
for sx in (-3.2, 3.2):
    B.box("gf_side_band", (sx, 0.025, ZG + 0.02), (0.36, 5.8, 0.22), M["cream"], bevel=0.06)
# chocolate corner pilasters
for sx in (-3.2, 3.2):
    for sy in (-2.8, 2.85):
        B.box("corner_post", (sx, sy, (Z0 + ZG) / 2), (0.44, 0.44, ZG - Z0), M["choco"], bevel=0.06, segments=2)
        for zz in (0.55, 2.2, ZG - 0.18):
            B.box("corner_band", (sx, sy, zz), (0.50, 0.50, 0.11), M["brass"], bevel=0.03)
        C.gumdrop("corner_drop", (sx, sy + (0.26 if sy > 0 else -0.02), 0.30), 0.17, M["rose"] if sx < 0 else M["mint"])

# ---------------------------------------------------------------------------
# Door, steps, ground windows
# ---------------------------------------------------------------------------
door("front_door", -2.27, 2.85, 0.44, 1.0, 2.36, M, arch="round", leaf="choco", frame="cream",
     glass="glass", trim="rose", wall="wafer")
steps("door_steps", -2.27, 2.97, 0.42, 1.25, M["cream"], n=3, rise=0.135)
rect_window("soda_win", -1.02, 2.85, 1.04, 1.06, 2.16, M, frame="cream", glass="glass", trim="mint",
            n_v=1, n_h=1, thick=0.28, arch="round", wall="wafer", frame_r=0.062)
C.flower_box("soda_win_box", -1.02, 3.12, 0.80, 1.20, 0.28, M["choco"], [M["rose"], M["red"], M["mint"], M["pink"]], M["lime"], n=8)


def side_win(name, xc, sign, yc, z0, w, h, wall_mat, arch=None):
    origin = (xc + sign * 0.14, yc, z0)
    U = (0, -sign, 0)
    N = (sign, 0, 0)
    C.opening_window(name, origin, U, (0, 0, 1), N, w, h, 0.28, M["cream"], M["glass"], mull_mat=M["cream"],
                     wall_mat=M[wall_mat] if arch else None, arch=arch, n_v=1, n_h=1, frame_r=0.058,
                     trim_mat=M["mint"], trim_r=0.04, sill_mat=M["cream"], sill=True)


side_win("gf_l_win0", -3.2, -1, -1.375, 1.20, 1.12, 2.0, "wafer", arch="round")
side_win("gf_l_win1", -3.2, -1, 1.325, 1.20, 1.12, 2.0, "wafer", arch="round")
side_win("gf_r_win0", 3.2, 1, -1.45, 1.20, 1.16, 2.0, "wafer", arch="round")
side_win("gf_r_win1", 3.2, 1, 0.45, 1.45, 0.78, 1.66, "wafer", None)
side_win("gf_b_win0", 0, 1, 0, 0, 0, 0, "wafer") if False else None
# back windows
for i, xw in enumerate((-2.0, 1.85)):
    C.opening_window(f"gf_back_win{i}", (xw, -2.8 + 0.14, 1.2), (-1, 0, 0), (0, 0, 1), (0, -1, 0), 1.1, 2.0, 0.28,
                     M["cream"], M["glass"], mull_mat=M["cream"], wall_mat=M["wafer"], arch="round", n_v=1, n_h=1,
                     frame_r=0.058, trim_mat=M["mint"], trim_r=0.04, sill_mat=M["cream"])

# ---------------------------------------------------------------------------
# Curved glass bow front (centre 1.25, 2.85), r=1.32, half-circle toward +Y
# ---------------------------------------------------------------------------
BX, BY, BR = 1.25, 2.85, 1.32
a0, a1 = 0.0, PI
# lower dado drum
arc_shell("bow_dado", BX, BY, BR + 0.03, a0, a1, 0.42, 1.00, M["choco"], n=22, thick=0.16)
arc_shell("bow_dado_trim", BX, BY, BR + 0.08, a0, a1, 0.92, 1.04, M["cream"], n=22, thick=0.12)
arc_shell("bow_dado_base", BX, BY, BR + 0.09, a0, a1, 0.40, 0.52, M["cream"], n=22, thick=0.14)
# glass drum
arc_shell("bow_glass", BX, BY, BR, a0, a1, 1.04, 3.44, M["glass"], n=22, thick=0.045)
# horizontal brass glazing bars
for zz in (1.04, 1.84, 2.66, 3.44):
    arc_tube(f"bow_bar_{zz}", BX, BY, BR + 0.05, a0, a1, zz, 0.055 if zz in (1.04, 3.44) else 0.038, M["cream"], n=34, sides=8)
# vertical mullions (fixed casements) + every other one with brass capitals
nb = 10
for k in range(nb + 1):
    a = a0 + (a1 - a0) * k / nb
    px, py = BX + math.cos(a) * (BR + 0.05), BY + math.sin(a) * (BR + 0.05)
    B.tube(f"bow_post{k}", [(px, py, 1.02), (px, py, 3.46)], 0.062, 10, M["cream"], smooth=True)
    if k % 2 == 0:
        B.sphere_uv(f"bow_cap{k}", (px, py, 3.52), (0.095, 0.095, 0.085), M["brass"], segments=12, rings=7)
        B.sphere_uv(f"bow_capb{k}", (px, py, 2.66), (0.078, 0.078, 0.07), M["brass"], segments=12, rings=7)
# vertical tube handles on door-like centre panels
for a in (PI / 2 - 0.52, PI / 2 + 0.52):
    px, py = BX + math.cos(a) * (BR + 0.13), BY + math.sin(a) * (BR + 0.13)
    B.tube("bow_handle", [(px, py, 1.58), (px, py, 2.18)], 0.036, 8, M["brass"], smooth=True)
    for zz in (1.60, 2.16):
        B.tube("bow_handle_stud", [(BX + math.cos(a) * (BR + 0.01), BY + math.sin(a) * (BR + 0.01), zz), (px, py, zz)], 0.03, 7, M["brass"], smooth=True)
# scalloped striped canopy valance around the head of the bow
seg = 14
for k in range(seg):
    aa = a0 + (a1 - a0) * k / seg
    ab = a0 + (a1 - a0) * (k + 1) / seg
    am = (aa + ab) / 2
    mat = M["rose"] if k % 2 == 0 else M["cream"]
    mat2 = M["mint"] if k % 3 == 0 else mat
    vs = []
    for dz, rr in ((0.0, BR + 0.11), (-0.24, BR + 0.12), (-0.40, BR + 0.19)):
        for a in (aa, am, ab):
            d = 0.0 if dz > -0.3 else 0.0
            rr2 = rr if a != am else rr + (0.05 if dz < -0.3 else 0.015)
            vs.append((BX + math.cos(a) * rr2, BY + math.sin(a) * rr2, 3.62 + dz + (-0.08 if a == am and dz < -0.3 else 0) + (0.07 if a != am and dz < -0.3 else 0)))
    fs = [(0, 1, 4, 3), (1, 2, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2)]
    # double-sided: duplicate reversed
    fs2 = [tuple(reversed(f)) for f in fs]
    vs += [(x, y - 0.0, z) for x, y, z in vs]
    fs2 = [tuple(i + 9 for i in f) for f in fs2]
    B.mesh_obj(f"bow_valance{k}", vs, fs + fs2, mat2, smooth=True)
    B.sphere_uv(f"bow_val_bead{k}", (BX + math.cos(am) * (BR + 0.22), BY + math.sin(am) * (BR + 0.22), 3.13), (0.075, 0.075, 0.075), M["gold"], segments=10, rings=6)
# canopy fascia above the glass (up to roof deck)
arc_shell("bow_fascia", BX, BY, BR + 0.10, a0, a1, 3.52, 4.12, M["cream"], n=22, thick=0.22)
arc_tube("bow_fascia_top", BX, BY, BR + 0.24, a0, a1, 4.10, 0.07, M["mint"], n=34)
arc_tube("bow_fascia_mid", BX, BY, BR + 0.215, a0, a1, 3.80, 0.055, M["rose"], n=34)
B.extrude_poly("bow_deck", [(BR + 0.22, 0.0)] + [(math.cos(a) * (BR + 0.22), math.sin(a) * (BR + 0.22)) for a in [PI * k / 24 for k in range(1, 24)]] + [(-(BR + 0.22), 0.0)],
               0.18, M["cream"], origin=(BX, BY, 4.11), U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1), bevel=0.045)
# champagne-bottle silhouette crest over bow
C.gumdrop("bow_crest", (BX, BY + BR + 0.10, 3.73), 0.22, M["gold"])
B.tube("bow_crest_spout", [(BX, BY + BR + 0.08, 3.80), (BX + 0.05, BY + BR + 0.30, 3.98), (BX + 0.10, BY + BR + 0.38, 4.08)], [0.075, 0.06, 0.04], 8, M["gold"], smooth=True)

# ---------------------------------------------------------------------------
# Upper storey walls: set back, leaving the roof terrace
# ---------------------------------------------------------------------------
UX0, UX1, UY0, UY1 = -2.55, 2.0, -2.55, 1.55
C.wall_x("uf_front", UX0, UX1, UY1, 0.26, ZU, ZR, [(-2.20, -1.25, 5.02, 6.94), (-0.28, 0.72, 5.02, 6.94)], M["rose"])
C.wall_x("uf_back", UX0, UX1, UY0, 0.26, ZU, ZR, [(-1.85, -0.85, 5.12, 6.86), (0.25, 1.25, 5.12, 6.86)], M["rose"])
C.wall_y("uf_left", UX0, 0.26, UY0, UY1, ZU, ZR, [(-1.95, -0.90, 5.12, 6.86), (0.10, 1.05, 5.12, 6.86)], M["rose"])
C.wall_y("uf_right", UX1, 0.26, UY0, UY1, ZU, ZR, [(-1.95, -0.90, 5.12, 6.86), (0.10, 1.05, 5.12, 6.86)], M["rose"])
# crown ceiling + frieze closes the attic under the curved roof shell
B.box("uf_ceiling", ((UX0 + UX1) / 2, (UY0 + UY1) / 2, ZR - 0.02), ((UX1 - UX0) + 0.22, (UY1 - UY0) + 0.22, 0.20), M["choco"], bevel=0.04)
B.box("uf_crown", ((UX0 + UX1) / 2, (UY0 + UY1) / 2, ZR + 0.11), ((UX1 - UX0) + 0.46, (UY1 - UY0) + 0.46, 0.34), M["cream"], bevel=0.08, segments=2)
B.box("uf_crown_band", ((UX0 + UX1) / 2, (UY0 + UY1) / 2, ZR + 0.30), ((UX1 - UX0) + 0.56, (UY1 - UY0) + 0.56, 0.10), M["mint"], bevel=0.03)

# curved plaster corner trim on upper storey
for sx, sy in ((UX0, UY0), (UX0, UY1), (UX1, UY0), (UX1, UY1)):
    B.box("uf_quoin", (sx, sy, (ZU + ZR) / 2), (0.34, 0.34, ZR - ZU), M["cream"], bevel=0.065, segments=2)
    for zz in (ZU + 0.35, ZU + 1.45, ZU + 2.55, ZR - 0.22):
        B.box("uf_quoin_band", (sx, sy, zz), (0.40, 0.40, 0.13), M["mint"], bevel=0.035)
# sill course
for (cx, cy, sx, sy) in ((UX0 + 0.26, UY1, 1.2, 0.3),):
    pass

# upper front arched windows + flower boxes
for i, (xw, ww) in enumerate(((-1.725, 1.0), (0.22, 1.0))):
    rect_window(f"uf_win{i}", xw, UY1, 5.04, ww, 1.90, M, frame="cream", glass="glass", trim="mint",
                n_v=1, n_h=1, thick=0.26, arch="round", wall="rose", frame_r=0.06)
    C.flower_box(f"uf_box{i}", xw, UY1 + 0.27, 4.80, 1.14, 0.28, M["choco"], [M["rose"], M["red"], M["mint"], M["pink"], M["blue"]], M["lime"], n=8)


def upper_side(name, xc, sign, yc, z0, w, h, arch=None, box=True):
    origin = (xc + sign * 0.13, yc, z0)
    C.opening_window(name, origin, (0, -sign, 0), (0, 0, 1), (sign, 0, 0), w, h, 0.26, M["cream"], M["glass"],
                     mull_mat=M["cream"], wall_mat=M["rose"] if arch else None, arch=arch, n_v=1, n_h=1,
                     frame_r=0.058, trim_mat=M["mint"], trim_r=0.04, sill_mat=M["cream"])
    if box:
        xs = xc + sign * 0.28
        B.box(name + "_box", (xc + sign * 0.30, yc, z0 - 0.25), (0.26, w * 1.12, 0.22), M["choco"], bevel=0.045)
        for k in range(6):
            yy = yc - w * 0.45 + w * 0.9 * k / 5
            C.gumdrop(f"{name}_drop{k}", (xc + sign * 0.34, yy, z0 - 0.15), 0.08 + 0.02 * (k % 2), [M["rose"], M["mint"], M["blue"], M["pink"]][k % 4])
            B.sphere_uv(f"{name}_leaf{k}", (xc + sign * 0.36, yy + 0.06, z0 - 0.05), (0.05, 0.075, 0.045), M["lime"], segments=8, rings=5)


for i, yw in enumerate((-1.425, 0.575)):
    upper_side(f"uf_l_win{i}", UX0, -1, yw, 5.12, 1.0, 1.72, arch="round" if i == 0 else None)
    upper_side(f"uf_r_win{i}", UX1, 1, yw, 5.12, 1.0, 1.72, arch="round" if i == 0 else None)
for i, xw in enumerate((-1.35, 0.75)):
    C.opening_window(f"uf_b_win{i}", (xw, UY0 - 0.13, 5.12), (1, 0, 0), (0, 0, 1), (0, -1, 0), 1.0, 1.72, 0.26,
                     M["cream"], M["glass"], mull_mat=M["cream"], wall_mat=M["rose"] if i == 0 else None,
                     arch="round" if i == 0 else None, n_v=1, n_h=1, frame_r=0.058, trim_mat=M["mint"], trim_r=0.04, sill_mat=M["cream"])

# ---------------------------------------------------------------------------
# Upper roof: mint frosting barrel with cream scalloped shingles
# ---------------------------------------------------------------------------
RYC = (UY0 + UY1) / 2
RX0, RX1, RHD, RRISE = UX0 - 0.32, UX1 + 0.32, (UY1 - UY0) / 2 + 0.42, 1.34
obj, zs = C.roof_xridge("roof_main", RX0, RX1, RYC, RHD, ZR - 0.06, RRISE, M["mint"], p=2.1, q=1.0, thick=0.18, nx=16, ny=30)
C.fish_scales("roof_scales_f", RX0 + 0.22, RX1 - 0.22, RYC, RHD, ZR - 0.06, RRISE, M["cream"], rows=4, cols=11, scale=0.40, p=2.1, y_sign=1, thick=0.05)
C.fish_scales("roof_scales_b", RX0 + 0.22, RX1 - 0.22, RYC, RHD, ZR - 0.06, RRISE, M["rose"], rows=4, cols=11, scale=0.40, p=2.1, y_sign=-1, thick=0.05)
# piped eaves and ridge rope
for sgn in (-1, 1):
    B.tube(f"roof_eave_{sgn}", [(RX0 + (RX1 - RX0) * k / 24, RYC + sgn * RHD, ZR - 0.07) for k in range(25)], 0.095, 9, M["cream"], smooth=True)
    for k in range(17):
        xx = RX0 + 0.25 + (RX1 - RX0 - 0.5) * k / 16
        C.gumdrop(f"eave_drop_{sgn}_{k}", (xx, RYC + sgn * (RHD + 0.02), ZR - 0.15), 0.095, [M["rose"], M["cream"], M["mint"]][k % 3])
B.tube("roof_ridge_rope", [(RX0 - 0.06, RYC, ZR - 0.06 + RRISE + 0.02), (RX1 + 0.06, RYC, ZR - 0.06 + RRISE + 0.02)], 0.10, 10, M["cream"], smooth=True)
for sgn in (-1, 1):
    C.gumdrop(f"ridge_finial_{sgn}", (RX0 - 0.05 if sgn < 0 else RX1 + 0.05, RYC, ZR - 0.05 + RRISE + 0.08), 0.21, M["gold"] if False else M["rose"], tall=1.6)
for k in range(9):
    xx = RX0 + 0.5 + (RX1 - RX0 - 1.0) * k / 8
    B.sphere_uv(f"ridge_bead{k}", (xx, RYC, ZR - 0.05 + RRISE + 0.11), (0.085, 0.085, 0.08), M["cream"] if k % 2 else M["mint"], segments=10, rings=6)

# front dormer with arched window
DX, DW, DZ = -0.45, 1.0, 6.92
B.box("dormer_body", (DX, 0.10, DZ + 0.18), (DW + 0.26, 1.35, 1.25), M["cream"], bevel=0.06, segments=2)
B.extrude_poly("dormer_face", [(-DW / 2, 0), (DW / 2, 0), (DW / 2, 0.94), (0, 1.30), (-DW / 2, 0.94)], 0.12, M["mint"], origin=(DX, 0.10 + 0.70, DZ + 0.42), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04)
rect_window("dormer_win", DX, 0.80, DZ + 0.56, 0.66, 0.84, M, frame="cream", glass="glass", trim="rose", n_v=1, n_h=1, thick=0.14, arch="round", wall="mint", frame_r=0.048, trim_r=0.032)
B.tube("dormer_arch_trim", [(DX - 0.48, 0.86, DZ + 0.66), (DX - 0.44, 0.88, DZ + 1.10), (DX, 0.90, DZ + 1.43), (DX + 0.44, 0.88, DZ + 1.10), (DX + 0.48, 0.86, DZ + 0.66)], 0.055, 8, M["rose"], smooth=True)
C.gumdrop("dormer_knob", (DX, 0.90, DZ + 1.48), 0.15, M["gold"])

# ---------------------------------------------------------------------------
# Roof terrace: deck, balustrade, seating, planters and lanterns
# ---------------------------------------------------------------------------
B.box("roof_deck", (0.0, 0.02, 4.13), (6.86, 6.08, 0.16), M["cream"], bevel=0.05)
B.box("roof_deck_inset", (0.0, 0.02, 4.215), (6.3, 5.55, 0.025), M["choco"], bevel=0.01)
# terrace perimeter post-and-baluster rail (around the whole roof, set just outside deck edge)
TZ = 4.23
RH = 0.92
rail_pts = [(-3.37, -2.92), (3.37, -2.92), (3.37, 2.95), (-3.37, 2.95)]
for i in range(4):
    p, q = rail_pts[i], rail_pts[(i + 1) % 4]
    # leave no gap for the upper storey block: rear/side rails run continuously
    railing(f"rail_{i}", p, q, TZ, RH, M, rail="cream", baluster="rose", r_top=0.068)
# corner newel posts with gold streetlamp finials
for i, p in enumerate(rail_pts):
    turned_post(f"newel_{i}", p[0], p[1], TZ, TZ + 1.22, 0.095, M, body="cream", stripe="mint", spiral=True)
    B.sphere_uv(f"newel_ball_{i}", (p[0], p[1], TZ + 1.32), (0.13, 0.13, 0.14), M["gold"], segments=14, rings=8)
# curved bow terrace balustrade
for k in range(13):
    a = a0 + (a1 - a0) * k / 12
    px, py = BX + math.cos(a) * (BR + 0.16), BY + math.sin(a) * (BR + 0.16)
    if k in (0, 12):
        continue
    turned_post(f"bow_bal_post{k}", px, py, 4.22, 4.22 + RH + 0.10, 0.055, M, body="cream", stripe="rose", spiral=False)
    B.sphere_uv(f"bow_bal_ball{k}", (px, py, 4.22 + RH + 0.18), (0.07, 0.07, 0.07), M["rose"] if k % 2 else M["gold"], segments=10, rings=6)
arc_tube("bow_rail_top", BX, BY, BR + 0.16, a0, a1, 4.22 + RH + 0.05, 0.06, M["cream"], n=30)
arc_tube("bow_rail_bot", BX, BY, BR + 0.16, a0, a1, 4.38, 0.045, M["cream"], n=30)
# cafe table + two chairs on the right-hand terrace
tx, ty, tz = 2.72, 0.55, 4.23
B.lathe("table_top", [(0.0, 0.0), (0.42, 0.0), (0.44, 0.035), (0.42, 0.075), (0.0, 0.075)], 20, M["cream"], center=(tx, ty, tz + 0.72), smooth=True)
B.lathe("table_ped", [(0.0, 0.0), (0.23, 0.0), (0.24, 0.045), (0.08, 0.10), (0.06, 0.34), (0.09, 0.42), (0.05, 0.56), (0.15, 0.68), (0.0, 0.70)], 14, M["brass"], center=(tx, ty, tz), smooth=True)
B.lathe("table_sundae", [(0.0, 0.0), (0.06, 0.0), (0.07, 0.04), (0.03, 0.08), (0.04, 0.16), (0.11, 0.22), (0.105, 0.28), (0.06, 0.31), (0.0, 0.32)], 14, M["pink"], center=(tx, ty, tz + 0.80), smooth=True)
B.sphere_uv("table_cherry", (tx, ty, tz + 1.16), (0.06, 0.06, 0.06), M["red"], segments=12, rings=7)
for ci, (cx, cy, rot) in enumerate(((tx - 0.58, ty - 0.05, 0.0), (tx + 0.05, ty - 0.62, PI / 2))):
    B.lathe(f"chair_seat{ci}", [(0.0, 0.0), (0.23, 0.0), (0.25, 0.04), (0.24, 0.08), (0.0, 0.08)], 16, M["mint"], center=(cx, cy, tz + 0.44), smooth=True)
    for lx, ly in ((-0.18, -0.18), (0.18, -0.18), (0.18, 0.18), (-0.18, 0.18)):
        B.tube(f"chair_leg{ci}", [(cx + lx, cy + ly, tz), (cx + lx * 0.9, cy + ly * 0.9, tz + 0.44)], 0.028, 7, M["brass"], smooth=True)
    # back on the side away from table (toward +x relative local)
    for k in (-1, 1):
        B.tube(f"chair_back_post{ci}{k}", [(cx + rotx(rot, 0.2, k * 0.17)[0], cy + rotx(rot, 0.2, k * 0.17)[1], tz + 0.48), (cx + rotx(rot, 0.23, k * 0.17)[0], cy + rotx(rot, 0.23, k * 0.17)[1], tz + 0.95)], 0.028, 7, M["brass"], smooth=True)
    for j, zz in enumerate((0.62, 0.80, 0.94)):
        pa, pb = rotx(rot, 0.21, -0.17), rotx(rot, 0.21, 0.17)
        B.tube(f"chair_slat{ci}{j}", [(cx + pa[0], cy + pa[1], tz + zz), (cx + pb[0], cy + pb[1], tz + zz)], 0.034, 7, M["rose"] if j == 1 else M["cream"], smooth=True)

# terrace planters (cocoa barrel tubs with candy blooms)
for pi, (px, py) in enumerate(((-2.9, 2.3), (-2.85, 0.9), (1.35, 2.55), (-0.55, 2.6))):
    if abs(px - UX0) < 0.5 and py < 1.7:
        continue
    B.lathe(f"tub_{pi}", [(0.0, 0.0), (0.24, 0.0), (0.32, 0.14), (0.34, 0.36), (0.38, 0.40), (0.38, 0.46), (0.32, 0.46), (0.0, 0.40)], 16, M["choco"], center=(px, py, TZ), smooth=True)
    for hi, (a, tilt) in enumerate(((0.4, 0.05), (-0.6, 0.08), (1.8, 0.07))):
        bx, by, bz = px + math.cos(a) * 0.09, py + math.sin(a) * 0.09, TZ + 0.40 + hi * 0.07
        h = 0.62 - hi * 0.08
        B.tube(f"tub_stem{pi}_{hi}", [(bx, by, bz), (bx + math.cos(a) * 0.06, by + math.sin(a) * 0.06, bz + h * 0.5), (bx + math.cos(a) * 0.15, by + math.sin(a) * 0.15, bz + h)], [0.028, 0.024, 0.02], 6, M["lime"], smooth=True)
        fx, fy, fz = bx + math.cos(a) * 0.15, by + math.sin(a) * 0.15, bz + h
        C.rosette(f"tub_flower{pi}_{hi}", (fx, fy, fz), 0.105, M[["rose", "pink", "mint", "lemon"][(pi + hi) % 4]], M["lemon"], petals=6, normal=(math.cos(a), math.sin(a), 0.25))

# hanging lanterns on terrace newel posts
for i, (lx, ly, lz) in enumerate(((-3.37, 2.95, TZ + 1.42), (3.37, 2.95, TZ + 1.42))):
    lantern(f"terrace_lantern{i}", lx, ly, lz, 0.58, M, scale=0.82)
# lanterns either side of the soda window (wall brackets)
for i, lx in enumerate((-2.95, -0.42)):
    lantern(f"shop_lantern{i}", lx, 3.38, 3.35, 0.40, M, scale=0.78, arm=((lx, 3.02, 3.42), (lx, 3.38, 3.40)))

# ---------------------------------------------------------------------------
# Signage: upper frieze, door plaque, hanging roundel, striped roof bottle
# ---------------------------------------------------------------------------
signboard("fizz_frieze", (-0.275, UY1 + 0.22, 7.24), 3.95, 0.56, M, board="choco", frame="brass",
          text="FIZZ & FABLE", text_mat="gold", text_size=0.34, depth=0.12, r=0.14)
for s in (-1, 1):
    scroll_bracket(f"frieze_scroll{s}", -0.275 + s * 1.93, UY1 + 0.30, 7.2, 0.10, 0.36, M["brass"], side=s * 0.6)
signboard("door_plaque", (-2.27, 3.14, 3.10), 1.55, 0.40, M, board="mint", frame="brass", text="SODA SHOP", text_mat="cream", text_size=0.20, depth=0.09, r=0.11)
# projecting roundel sign on the left corner (reads from front and street)
sax, say = C.sign_arm("roundel_arm", -3.02, 2.87, 4.72, 0.92, M["brass"], finial_mat=M["gold"])
ptx, pty, ptz = -3.02, 3.53, 4.02
for s in (-1, 1):
    B.sphere_uv(f"roundel_disc{s}", (ptx, pty + s * 0.055, ptz), (0.44, 0.075, 0.44), M["mint"] if s > 0 else M["cream"], segments=16, rings=8)
    B.ring_torus(f"roundel_ring{s}", (ptx, pty + s * 0.115, ptz), 0.44, 0.042, M["brass"], segments=22, sides=6, axis="Y")
C.chain("roundel_chain", (sax, say, 4.72), (ptx, pty, ptz + 0.44), M["brass"], r=0.028, links=4)
pt = C.letters("roundel_txt", "F&F", (ptx, pty + 0.14, ptz + 0.03), 0.30, M["choco"], extrude=0.025, target=500)
pt2 = C.letters("roundel_txt_b", "F&F", (ptx, pty - 0.07, ptz + 0.03), 0.30, M["choco"], extrude=0.025, target=500)
pt2.rotation_euler = (0, 0, 0)
# fix back text orientation: rotate about Z by PI and rewrite mesh
for o in (pt2,):
    o.data.transform(Matrix.Rotation(PI, 4, "Z")) if False else None
# bottle silhouette icon (small embossed soda bottle) above lettering
B.lathe("roundel_bottle", [(0.0, 0.0), (0.075, 0.0), (0.085, 0.05), (0.085, 0.20), (0.045, 0.30), (0.035, 0.43), (0.05, 0.45), (0.0, 0.45)], 12, M["rose"], center=(ptx, pty + 0.13, ptz + 0.24), smooth=True)

# striped roof bottle sculpture
BX2, BY2 = -0.28, RYC
bz = ZR - 0.04 + RRISE - 0.30
# saddle cradle
for i, dy in enumerate((-0.42, 0.42)):
    B.tube(f"bottle_saddle{i}", [(BX2 - 0.85, BY2 + dy, ZR - 0.04 + RRISE - 0.12 - dy * dy / (RHD * 1.4)), (BX2, BY2 + dy, bz - 0.06), (BX2 + 0.85, BY2 + dy, ZR - 0.04 + RRISE - 0.12 - dy * dy / (RHD * 1.4))], 0.075, 8, M["brass"], smooth=True)
B.box("bottle_base", (BX2, BY2, bz + 0.95), (1.55, 1.55, 0.16), M["brass"], bevel=0.05)
bands = [
    ("rose", [(0.52, -0.02), (0.58, 0.04), (0.58, 0.14), (0.68, 0.26), (0.74, 0.40)]),
    ("cream", [(0.74, 0.40), (0.74, 0.84)]),
    ("mint", [(0.74, 0.84), (0.74, 1.26)]),
    ("rose", [(0.74, 1.26), (0.74, 1.68)]),
    ("cream", [(0.74, 1.68), (0.74, 1.94)]),
    ("mint", [(0.74, 1.94), (0.72, 2.08), (0.64, 2.26), (0.50, 2.44), (0.34, 2.58), (0.26, 2.70), (0.25, 2.84)]),
    ("cream", [(0.25, 2.84), (0.25, 3.26), (0.35, 3.28), (0.35, 3.42), (0.26, 3.44)]),
]
for i, (m, prof) in enumerate(bands):
    B.lathe(f"bottle_band{i}", [(0.0, prof[0][1])] + prof + [(0.0, prof[-1][1])], 24, M[m], center=(BX2, BY2, bz), smooth=True)
for zz in (0.40, 0.84, 1.26, 1.68, 1.94, 2.84):
    B.lathe(f"bottle_hoop_{zz}", [(0.752, -0.035), (0.785, -0.022), (0.785, 0.022), (0.752, 0.035)], 22, M["gold"], center=(BX2, BY2, bz + zz), smooth=True)
B.lathe("bottle_cap", [(0.0, 0.0), (0.31, 0.0), (0.31, 0.14), (0.25, 0.21), (0.14, 0.25), (0.0, 0.27)], 24, M["gold"], center=(BX2, BY2, bz + 3.42), smooth=True)
# crown-cap crimps
for k in range(9):
    a = TAU * k / 9
    B.sphere_uv(f"bottle_crimp{k}", (BX2 + math.cos(a) * 0.30, BY2 + math.sin(a) * 0.30, bz + 3.48), (0.055, 0.055, 0.06), M["gold"], segments=8, rings=5)
# big label on the front of the bottle
signboard("bottle_label", (BX2, BY2 + 0.80, bz + 1.43), 1.14, 0.94, M, board="cream", frame="brass", lines=[("FIZZ", 0.30), ("& FABLE", 0.19)], text_mat="choco", depth=0.07, r=0.16)
signboard("bottle_label_back", (BX2, BY2 - 0.80, bz + 1.43), 1.08, 0.88, M, board="cream", frame="brass", lines=[("SODA", 0.26), ("No. 7", 0.20)], text_mat="choco", depth=0.07, r=0.16)
# little bubbles / rising gumdrops around the bottle shoulder
for k, (dx, dy, dz, rr, mm) in enumerate(((0.88, 0.20, 2.35, 0.11, "pink"), (0.98, -0.10, 2.70, 0.075, "gold"), (0.78, 0.35, 2.86, 0.065, "blue"), (-0.86, 0.22, 2.52, 0.10, "lemon"), (-0.96, 0.02, 2.86, 0.07, "gold"))):
    B.sphere_uv(f"bottle_bubble{k}", (BX2 + dx, BY2 + dy, bz + dz), (rr, rr, rr), M[mm], segments=14, rings=8)
B.tube("bottle_bubble_wire", [(BX2 + 0.66, BY2 + 0.22, bz + 2.10), (BX2 + 0.86, BY2 + 0.22, bz + 2.30), (BX2 + 0.94, BY2 + 0.08, bz + 2.64), (BX2 + 0.80, BY2 + 0.28, bz + 2.86)], [0.032, 0.028, 0.024, 0.020], 6, M["brass"], smooth=True)
B.tube("bottle_bubble_wire_b", [(BX2 - 0.64, BY2 + 0.22, bz + 2.12), (BX2 - 0.84, BY2 + 0.22, bz + 2.42), (BX2 - 0.92, BY2 + 0.06, bz + 2.80)], [0.032, 0.026, 0.020], 6, M["brass"], smooth=True)

# upper storey small side signboards: vertical blade "SODA" near front-right corner
B.box("blade_board", (UX1 + 0.52, 1.50, 6.42), (0.90, 0.10, 0.78), M["mint"], bevel=0.06)
B.tube("blade_border", [(UX1 + 0.06, 1.53, 6.04), (UX1 + 0.97, 1.53, 6.04), (UX1 + 0.97, 1.53, 6.80), (UX1 + 0.06, 1.53, 6.80), (UX1 + 0.06, 1.53, 6.04)], 0.04, 8, M["brass"], smooth=True)
C.letters("blade_txt", "SODA", (UX1 + 0.52, 1.56, 6.44), 0.25, M["cream"], extrude=0.025, target=1000)
for zz in (6.2, 6.62):
    B.tube("blade_hanger", [(UX1 + 0.02, 1.50, zz), (UX1 + 0.20, 1.50, zz)], 0.035, 7, M["brass"], smooth=True)

# window display silhouettes: soda bottles on the inner sill of the big window
for k, (bx, mm) in enumerate(((-1.34, "rose"), (-1.05, "mint"), (-0.76, "lemon"))):
    B.lathe(f"win_bottle{k}", [(0.0, 0.0), (0.085, 0.0), (0.095, 0.06), (0.095, 0.24), (0.05, 0.36), (0.04, 0.52), (0.058, 0.55), (0.0, 0.56)], 12, M[mm], center=(bx, 2.83, 1.12), smooth=True)

scale_xy(0.89)
views = [
    {"name": "hero", "pos": (11.6, 19.8, 7.4), "target": (0.05, 0.35, 6.05), "lens": 36},
    {"name": "terrace_detail", "pos": (9.8, 11.4, 13.8), "target": (0.3, 1.0, 5.4), "lens": 36},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.27, 0.24), sun_color=(1.0, 0.84, 0.68),
                      sky=(0.50, 0.58, 0.74), sun_energy=3.3, exposure=0.10, ground_z=-0.10, target_tris=62000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
