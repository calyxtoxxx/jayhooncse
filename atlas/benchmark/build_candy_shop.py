"""Candy Kingdom benchmark asset: Sugarplum Confectionery (Blender 5.3.1).

Run: blender.exe -b -P atlas/benchmark/build_candy_shop.py
A deliberately authored patisserie: baked-wafer facade, a real recessed
shop-window bay with interior shelves, tiered stands and miniature pastries, a
rounded frosting door, striped scalloped awning, raised gold shop lettering,
fluted pink upper storey with oval windows and a licorice Juliet balcony,
a spiral-piped soft-serve roof with cherry and sugar-work, and a tall
candy-cane-spiral turret with its own glazed portholes and mint crown.
Local +Y is the shop front; Z=0 is the Candy city floor.
"""
from __future__ import annotations
import json
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import atlas_bench as B

PI, TAU = math.pi, math.tau
NAME = "Sugarplum_Confectionery"
ROOT = B.reset(NAME, seed=3301)
bp, fl = B.pbr, B.flat
RR = random.Random(3391)

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
wafer = bp("bench_candy_wafer_wall", "candy", "wafer_biscuit", rough=0.70, normal_strength=1.15, uv_tile=2.0)
cocoa = bp("bench_candy_cocoa_trim", "candy", "cocoa_biscuit", rough=0.74, normal_strength=1.0, uv_tile=1.4)
choco = bp("bench_candy_chocolate_wood", "candy", "chocolate_wood", rough=0.68, normal_strength=0.95, uv_tile=1.2)
icing_cream = bp("bench_candy_frosting_cream", "candy", "frosting_cream", rough=0.44, normal_strength=0.5, uv_tile=1.1)
icing_rose = bp("bench_candy_frosting_rose", "candy", "frosting_rose", rough=0.44, normal_strength=0.5, uv_tile=1.1)
icing_mint = bp("bench_candy_frosting_mint", "candy", "frosting_mint", rough=0.44, normal_strength=0.5, uv_tile=1.1)
icing_lilac = bp("bench_candy_frosting_lilac", "candy", "frosting_lilac", rough=0.44, normal_strength=0.5, uv_tile=1.1)
thread = bp("bench_candy_sugar_thread", "candy", "sugar_thread", rough=0.20, normal_strength=0.5, uv_tile=1.1)
gummy_berry = bp("bench_candy_gummy_berry", "candy", "gummy_berry", rough=0.18, normal_strength=0.4, uv_tile=0.7)
glass_shop = fl("bench_candy_shop_glass", (0.74, 0.92, 0.94), rough=0.07, alpha=0.22, double_sided=True)
glass_warm = fl("bench_candy_window_honey", (1.0, 0.65, 0.24), rough=0.16, emit_color=(1.0, 0.42, 0.10), emit_strength=3.2)
glass_rose = fl("bench_candy_window_rose", (1.0, 0.42, 0.55), rough=0.14, emit_color=(1.0, 0.22, 0.36), emit_strength=2.8)
glass_dim = fl("bench_candy_window_dark", (0.08, 0.025, 0.05), rough=0.12, metal=0.2)
glass_back = fl("bench_candy_window_backglow", (1.0, 0.70, 0.38), rough=0.30, emit_color=(1.0, 0.48, 0.16), emit_strength=1.2)
gold = fl("bench_candy_gold_leaf", (0.86, 0.55, 0.16), rough=0.24, metal=0.82)
brass = fl("bench_candy_brass_hardware", (0.72, 0.46, 0.15), rough=0.28, metal=0.80)
cherry = fl("bench_candy_cherry_glaze", (0.48, 0.015, 0.045), rough=0.12, coat=0.9)
cherry_hi = fl("bench_candy_cherry_blush", (0.86, 0.06, 0.14), rough=0.16, coat=0.6)
porcelain = fl("bench_candy_porcelain_stand", (0.95, 0.90, 0.82), rough=0.20, coat=0.5)
chalk = fl("bench_candy_chalkboard", (0.035, 0.045, 0.038), rough=0.90)
chalk_text = fl("bench_candy_chalk_lettering", (0.92, 0.86, 0.70), rough=0.80)
cookie_tan = fl("bench_candy_biscuit_crumb", (0.62, 0.36, 0.14), rough=0.76)
berry_jam = fl("bench_candy_raspberry_jam", (0.55, 0.03, 0.12), rough=0.15, coat=0.6)
pistachio = fl("bench_candy_pistachio_cream", (0.52, 0.72, 0.36), rough=0.42)
lemon = fl("bench_candy_lemon_curd", (0.95, 0.72, 0.18), rough=0.32)
mint_leaf = fl("bench_candy_mint_leaf", (0.16, 0.50, 0.28), rough=0.62)

# ===========================================================================
# SHAPE HELPERS
# ===========================================================================
def oval_lathe(name, center, rx, ry, profile, segments, mat, radial_fn=None, smooth=True, bevel=0.0):
    cx, cy, cz = center
    verts, faces, rings = [], [], []
    for j, (rs, zoff) in enumerate(profile):
        if rs < 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + zoff))
        else:
            ids = []
            for k in range(segments):
                a = TAU * k / segments
                m = radial_fn(a, j, zoff) if radial_fn else 1.0
                ids.append(len(verts))
                verts.append((cx + math.cos(a) * rx * rs * m, cy + math.sin(a) * ry * rs * m, cz + zoff))
            rings.append(ids)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(r0) == 1 and len(r1) > 1:
                faces.append((r0[0], r1[k2], r1[k]))
            elif len(r1) == 1 and len(r0) > 1:
                faces.append((r0[k], r0[k2], r1[0]))
            elif len(r0) > 1 and len(r1) > 1:
                faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, bevel=bevel)


def ellipse_tube(name, center, rx, ry, r, mat, n=56, closed=True, radial_offset=0.0):
    cx, cy, z = center
    pts = [(cx + math.cos(TAU * k / n) * (rx + radial_offset), cy + math.sin(TAU * k / n) * (ry + radial_offset), z) for k in range(n)]
    return B.tube(name, pts, r, 8, mat, smooth=True, closed=closed)


def dollop(name, pos, scale, mat, rot=(0, 0, 0)):
    prof = [(0.0, 0.0), (0.25, 0.015), (0.42, 0.08), (0.44, 0.17), (0.34, 0.30), (0.20, 0.46), (0.10, 0.60), (0.035, 0.74), (0.0, 0.80)]
    obj = B.lathe(name, [(r * scale, z * scale) for r, z in prof], 12, mat, center=pos)
    return obj


def bead(name, pos, rad, mat, scale=(1, 1, 1)):
    return B.sphere_uv(name, pos, (rad * scale[0], rad * scale[1], rad * scale[2]), mat, segments=12, rings=7)


def ellipse_points(cx, cy, rx, ry, a, w, h, n=24):
    """Points of a squashed ellipse on a tangent plane at angle a around an oval body."""
    nx, ny = math.cos(a), math.sin(a)
    # tangent along increasing angle
    tx, ty = -nx * ry, ny * rx
    tl = math.hypot(tx, ty)
    tx, ty = tx / tl, ty / tl
    out = []
    for k in range(n):
        b = TAU * k / n
        u, v = math.cos(b) * w * 0.5, math.sin(b) * h * 0.5
        out.append((cx + nx * 0.04 + tx * u, cy + ny * 0.04 + ty * u, v))
    return out


def oval_window(name, cx, cy, rx, ry, a, zc, w, h, glass, lit=True, depth=0.07):
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -nx * ry, ny * rx
    tl = math.hypot(tx, ty)
    tx, ty = tx / tl, ty / tl
    px, py = cx + nx * rx * 0.995, cy + ny * ry * 0.995
    U, V, N = (tx, ty, 0), (0, 0, 1), (nx, ny, 0)
    pts2 = [(math.cos(TAU * k / 24) * w * 0.5, math.sin(TAU * k / 24) * h * 0.5) for k in range(24)]
    B.extrude_poly(name + "_glass", pts2, depth, glass, origin=(px + nx * 0.05, py + ny * 0.05, zc), U=U, V=V, N=N, bevel=0.015)
    # piped frosting frame - a hand-sized torus made with the swept tube helper
    ring = []
    for k in range(32):
        b = TAU * k / 32
        u, v = math.cos(b) * w * 0.58, math.sin(b) * h * 0.58
        ring.append((px + nx * 0.12 + tx * u, py + ny * 0.12 + ty * u, zc + v))
    B.tube(name + "_piped_frame", ring, 0.068, 8, icing_cream, smooth=True, closed=True)
    # chocolate mullions and a piped sill
    B.beam(name + "_mull_v", (px + nx * 0.13, py + ny * 0.13, zc - h * 0.44), (px + nx * 0.13, py + ny * 0.13, zc + h * 0.44), 0.055, 0.065, choco, up=N, bevel=0.014)
    B.beam(name + "_mull_h", (px + nx * 0.13 - tx * w * 0.44, py + ny * 0.13 - ty * w * 0.44, zc), (px + nx * 0.13 + tx * w * 0.44, py + ny * 0.13 + ty * w * 0.44, zc), 0.055, 0.065, choco, up=N, bevel=0.014)
    # little piped shells at cardinal points
    for k in range(8):
        b = TAU * k / 8
        bead(f"{name}_shell{k}", (px + nx * 0.15 + tx * math.cos(b) * w * 0.62, py + ny * 0.15 + ty * math.cos(b) * w * 0.62, zc + math.sin(b) * h * 0.62), 0.077, icing_rose if k % 2 else icing_cream, (1, 1, 0.85))


def macaron(name, pos, r=0.11, top=None, fill=None, rot=0.0):
    top = top or icing_rose
    fill = fill or icing_cream
    x, y, z = pos
    for k, sz in enumerate((-0.038, 0.038)):
        B.lathe(f"{name}_shell{k}", [(0.0, 0.035), (r * 0.55, 0.030), (r * 0.88, 0.018), (r, 0.0), (r * 0.92, -0.012), (r * 0.55, -0.024), (0.0, -0.027)], 16, top, center=(x, y, z + sz))
    B.lathe(name + "_cream", [(0.0, -0.026), (r * 0.88, -0.018), (r * 0.95, 0.0), (r * 0.88, 0.018), (0.0, 0.026)], 16, fill, center=(x, y, z))


def cupcake(name, pos, r=0.13, icing=None, top=True):
    icing = icing or icing_rose
    x, y, z = pos
    B.lathe(name + "_wrapper", [(0.0, 0.0), (r * 0.72, 0.0), (r * 0.95, 0.07), (r, 0.16), (r * 0.95, 0.18), (0.0, 0.18)], 20, choco, center=(x, y, z), radial_fn=lambda a, j, zz: 1 + 0.07 * math.cos(10 * a))
    B.lathe(name + "_cake", [(0.0, 0.168), (r * 0.96, 0.168), (r * 1.03, 0.20), (0.0, 0.21)], 18, cookie_tan, center=(x, y, z))
    # piped spiral swirl built as a continuous soft-serve rope
    pts, rad = [], []
    for k in range(34):
        t = k / 33
        ang = t * TAU * 1.45
        rr = r * (1.02 - 0.94 * t)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr, z + 0.21 + 0.28 * t))
        rad.append(r * (0.42 - 0.23 * t))
    B.tube(name + "_swirl", pts, rad, 10, icing, smooth=True)
    if top:
        B.sphere_uv(name + "_cherry", (x, y, z + 0.51), (r * 0.36, r * 0.36, r * 0.36), cherry, segments=14, rings=9)


def layer_cake(name, pos, r=0.30, height=0.38, icing=None, stripe=None):
    icing, stripe = icing or icing_rose, stripe or icing_cream
    x, y, z = pos
    B.lathe(name + "_base", [(0.0, 0.0), (r, 0.0), (r, height * 0.30), (r * 1.015, height * 0.30), (r * 1.015, height * 0.44), (r, height * 0.44), (r, height * 0.72), (r * 1.02, height * 0.72), (r * 1.02, height * 0.86), (r, height * 0.86), (r * 0.98, height), (0.0, height)], 28, icing, center=(x, y, z), smooth=True)
    # piped cream belt at the middle and top
    B.ring_torus(name + "_belt", (x, y, z + height * 0.37), r * 1.01, 0.036, stripe, segments=28, sides=8)
    B.ring_torus(name + "_top_rope", (x, y, z + height + 0.015), r * 0.92, 0.045, stripe, segments=28, sides=8)
    # glossy drips over the upper edge, each a small teardrop solid
    for k in range(10):
        a = k * TAU / 10
        B.sphere_uv(f"{name}_drip{k}", (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, z + height * 0.88 - (0.06 if k % 3 == 0 else 0.02)), (0.06, 0.06, 0.10 if k % 3 == 0 else 0.07), stripe, segments=12, rings=8)
    # cherries and swirls crown
    for k in range(7):
        a = k * TAU / 7
        rad = r * 0.60
        cx, cy = x + math.cos(a) * rad, y + math.sin(a) * rad
        B.sphere_uv(f"{name}_berry{k}", (cx, cy, z + height + 0.10), (0.085, 0.085, 0.085), cherry_hi, segments=14, rings=9)
        B.lathe(f"{name}_kiss{k}", [(0.0, 0.0), (0.10, 0.02), (0.12, 0.09), (0.06, 0.19), (0.015, 0.20), (0.0, 0.20)], 12, stripe, center=(x + math.cos(a + 0.45) * rad * 0.8, y + math.sin(a + 0.45) * rad * 0.8, z + height + 0.01))
    B.sphere_uv(name + "_crown_cherry", (x, y, z + height + 0.22), (0.12, 0.12, 0.12), cherry, segments=16, rings=10)


def cake_stand(name, pos, height=0.36, r=0.36, mat=None):
    mat = mat or porcelain
    x, y, z = pos
    B.lathe(name, [(0.0, 0.0), (r * 0.55, 0.0), (r * 0.66, 0.035), (r * 0.26, 0.075), (r * 0.13, 0.10), (r * 0.12, height * 0.80), (r * 0.25, height * 0.90), (r, height), (r * 1.02, height + 0.024), (0.0, height + 0.024)], 24, mat, center=(x, y, z), smooth=True)
    return z + height + 0.024


def jar(name, pos, r=0.12, h=0.34, lid=None, contents=None):
    lid, contents = lid or gold, contents or gummy_berry
    x, y, z = pos
    B.lathe(name + "_glass", [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.04), (r, h * 0.78), (r * 1.06, h * 0.84), (r * 1.06, h), (0.0, h)], 20, glass_shop, center=(x, y, z))
    B.lathe(name + "_candy", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, h * 0.70), (0.0, h * 0.75)], 18, contents, center=(x, y, z + 0.015))
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.12, 0.0), (r * 1.12, 0.06), (r * 0.85, 0.085), (r * 0.2, 0.10), (0.0, 0.13)], 20, lid, center=(x, y, z + h))


# ===========================================================================
# 1. MACARON PLATFORM
# ===========================================================================
B.set_collection("01_Platform")
B.box("platform_base", (0, -0.05, -0.07), (8.0, 6.3, 0.36), icing_rose, bevel=0.17, segments=3)
B.box("platform_cream", (0, -0.05, 0.225), (7.72, 6.02, 0.24), icing_cream, bevel=0.12, segments=3)
B.box("platform_mint_lip", (0, -0.05, 0.14), (7.9, 6.2, 0.14), icing_mint, bevel=0.08, segments=2)
# piped border of alternating meringue kisses around the visible three sides
k = 0
for x in [(-3.65 + i * 0.365) for i in range(21)]:
    dollop(f"base_kiss_f{k}", (x, 3.03, 0.34), 0.19, icing_cream if k % 2 else icing_mint)
    k += 1
for sx in (-1, 1):
    for y in [(-2.6 + i * 0.42) for i in range(13)]:
        dollop(f"base_kiss_s{sx}_{k}", (sx * 3.77, y, 0.34), 0.17, icing_rose if k % 2 else icing_cream)
        k += 1

# ===========================================================================
# 2. GROUND STOREY: TRUE WALL OPENINGS AND INTERIOR DISPLAY BAY
# ===========================================================================
B.set_collection("02_Shopfront")
GF0, GF1 = 0.34, 3.74
front_y, wall_t = 2.70, 0.28
FRONT_X0, FRONT_X1 = -3.68, 3.68
win_open = (-3.18, -0.46, 1.04, 2.96)
door_open = (0.26, 1.52, 0.46, 2.94)


def wall_x_open(name, x0, x1, y, thick, z0, z1, openings, mat):
    cur = x0
    for i, (a, b, c, d) in enumerate(sorted(openings)):
        if a > cur + 1e-4:
            B.box(f"{name}_pier{i}", ((cur + a) / 2, y, (z0 + z1) / 2), (a - cur, thick, z1 - z0), mat, bevel=0.035, segments=2)
        if c > z0 + 1e-4:
            B.box(f"{name}_below{i}", ((a + b) / 2, y, (z0 + c) / 2), (b - a, thick, c - z0), mat, bevel=0.035, segments=2)
        if d < z1 - 1e-4:
            B.box(f"{name}_above{i}", ((a + b) / 2, y, (d + z1) / 2), (b - a, thick, z1 - d), mat, bevel=0.035, segments=2)
        cur = b
    if cur < x1 - 1e-4:
        B.box(f"{name}_pier_end", ((cur + x1) / 2, y, (z0 + z1) / 2), (x1 - cur, thick, z1 - z0), mat, bevel=0.035, segments=2)


wall_x_open("gf_front", FRONT_X0, FRONT_X1, front_y, wall_t, GF0, GF1, [win_open, door_open], wafer)
B.box("gf_back", (0, -2.62, (GF0 + GF1) / 2), (7.36, 0.28, GF1 - GF0), wafer, bevel=0.06, segments=2)
for sx in (-1, 1):
    B.box(f"gf_side_{sx}", (sx * 3.54, -0.05, (GF0 + GF1) / 2), (0.28, 5.45, GF1 - GF0), wafer, bevel=0.06, segments=2)
# chocolate ground rails and corner pilasters
B.box("gf_baseboard_front", (0, 2.875, 0.552), (7.46, 0.20, 0.30), choco, bevel=0.055, segments=2)
B.box("gf_beam_front", (0, 2.90, 3.68), (7.60, 0.36, 0.28), choco, bevel=0.075, segments=3)
for sx in (-1, 1):
    B.box(f"gf_corner_post_{sx}", (sx * 3.55, 2.92, (GF0 + GF1) / 2), (0.29, 0.29, GF1 - GF0 + 0.16), choco, bevel=0.065, segments=2)
    B.box(f"gf_baseboard_side_{sx}", (sx * 3.725, -0.05, 0.552), (0.19, 5.5, 0.30), choco, bevel=0.055, segments=2)
    B.box(f"gf_side_band_{sx}", (sx * 3.74, -0.05, 1.42), (0.16, 5.45, 0.15), choco, bevel=0.04, segments=2)
    B.box(f"gf_upper_side_band_{sx}", (sx * 3.74, -0.05, 3.45), (0.16, 5.45, 0.15), choco, bevel=0.04, segments=2)
# display window surround: deep chocolate reveal, piped columns and scalloped hood
lo, hi, z0, z1 = win_open
B.box("shopwin_reveal_top", ((lo + hi) / 2, front_y - 0.04, z1 - 0.06), (hi - lo + 0.1, 0.40, 0.13), choco, bevel=0.035, segments=2)
B.box("shopwin_reveal_bot", ((lo + hi) / 2, front_y - 0.04, z0 + 0.06), (hi - lo + 0.1, 0.40, 0.13), choco, bevel=0.035, segments=2)
for xx in (lo + 0.06, hi - 0.06):
    B.box(f"shopwin_reveal_s_{xx}", (xx, front_y - 0.04, (z0 + z1) / 2), (0.13, 0.40, z1 - z0), choco, bevel=0.035, segments=2)
B.box("shopwin_outer_trim_top", ((lo + hi) / 2, front_y + 0.21, z1 + 0.15), (hi - lo + 0.5, 0.30, 0.20), icing_cream, bevel=0.085, segments=3)
for xx in (lo - 0.155, hi + 0.155):
    B.box(f"shopwin_outer_col_{xx}", (xx, front_y + 0.17, (z0 + z1) / 2 + 0.04), (0.24, 0.24, z1 - z0 + 0.25), icing_cream, bevel=0.085, segments=3, rot=(0, 0, 0.02 if xx > 0 else -0.02))
# piped sugar-spiral columns flanking the bay
for ci, xx in enumerate((lo - 0.24, hi + 0.24)):
    B.lathe(f"piped_col_{ci}", [(0.0, 0.0), (0.18, 0.0), (0.19, 0.06), (0.15, 0.12), (0.18, 0.18), (0.15, 0.24)], 14, icing_rose, center=(xx, front_y + 0.28, z0 - 0.12), smooth=True)
    pts = [(xx + math.cos(t * TAU * 2.4) * 0.105, front_y + 0.28 + math.sin(t * TAU * 2.4) * 0.105, z0 + 0.0 + t * (z1 - z0 + 0.28)) for t in [k / 70 for k in range(71)]]
    B.tube(f"piped_col_rope_{ci}", pts, 0.075, 8, icing_cream, smooth=True)
    dollop(f"piped_col_cap_{ci}", (xx, front_y + 0.28, z1 + 0.20), 0.27, icing_mint)
# glass: transparent sheet in the recess, split by chocolate mullions, plus a fanlight above the door
B.box("shopwin_glass", ((lo + hi) / 2, 2.67, (z0 + z1) / 2), (hi - lo - 0.20, 0.035, z1 - z0 - 0.20), glass_shop, bevel=0.012)
for ci, xx in enumerate((lo + (hi - lo) / 3, lo + 2 * (hi - lo) / 3)):
    B.box(f"shopwin_mullion_{ci}", (xx, 2.735, (z0 + z1) / 2), (0.085, 0.12, z1 - z0), choco, bevel=0.028, segments=2)
B.box("shopwin_transom", ((lo + hi) / 2, 2.735, z1 - 0.50), (hi - lo, 0.12, 0.085), choco, bevel=0.028, segments=2)
# meringue swag garland over the bay window (three overlapping arcs)
for gi, (x0, x1) in enumerate(((lo, lo + (hi - lo) * 0.52), (lo + (hi - lo) * 0.48, hi), (lo - 0.10, hi + 0.10))):
    pts = []
    for k in range(21):
        t = k / 20
        xx = x0 + (x1 - x0) * t
        pts.append((xx, front_y + 0.33 + 0.04 * gi, z1 + 0.27 - 0.26 * math.sin(PI * t) + 0.13 * gi))
    B.tube(f"shopwin_swag_{gi}", pts, 0.060 - 0.01 * gi, 8, [icing_rose, icing_mint, icing_cream][gi], smooth=True)
    for t in (0.25, 0.5, 0.75):
        xx = x0 + (x1 - x0) * t
        bead(f"shopwin_swag_bead_{gi}_{t}", (xx, front_y + 0.36 + 0.04 * gi, z1 + 0.27 - 0.26 * math.sin(PI * t) + 0.11 * gi), 0.072, icing_cream)

# interior bay: back-lit rear panel, shelf tiers, displayed miniature patisserie
B.box("bay_interior_back", (-1.70, 2.06, 2.02), (3.04, 0.12, 2.20), glass_back, bevel=0.02)
for sx in (-1, 1):
    B.box(f"bay_interior_side_{sx}", (-1.82 + sx * 1.49, 2.25, 2.0), (0.10, 0.85, 2.25), wafer, bevel=0.025)
B.box("bay_interior_floor", (-1.82, 2.30, 1.00), (3.08, 0.90, 0.12), choco, bevel=0.03)
B.box("bay_interior_sill", (-1.82, 2.63, 1.08), (3.0, 0.44, 0.09), cocoa, bevel=0.035, segments=2)
# tiered window plinth and pedestals
B.box("bay_tier_low", (-1.82, 2.42, 1.115), (2.82, 0.50, 0.09), icing_lilac, bevel=0.045, segments=2)
B.box("bay_tier_mid", (-1.82, 2.28, 1.19), (2.30, 0.38, 0.09), icing_cream, bevel=0.045, segments=2)
stand_z = cake_stand("bay_cake_stand", (-2.45, 2.39, 1.16), height=0.36, r=0.36)
layer_cake("bay_hero_cake", (-2.45, 2.39, stand_z), r=0.27, height=0.34, icing=icing_rose, stripe=icing_cream)
for i, (mx, mz_off, topm) in enumerate([(-1.78, 0.08, icing_rose), (-1.62, 0.14, icing_mint), (-1.46, 0.08, icing_lilac)]):
    # macaron tower: three stacked shells with cream fillings
    for k in range(2):
        macaron(f"bay_mac_stack_{i}_{k}", (mx, 2.30, 1.26 + mz_off + k * 0.105), 0.105, topm, icing_cream)
    macaron(f"bay_mac_loose_{i}", (mx + 0.20, 2.40, 1.22), 0.095, [icing_mint, icing_lilac, icing_rose][i], icing_cream)
cupcake("bay_cupcake_a", (-1.02, 2.41, 1.16), 0.125, icing_mint)
cupcake("bay_cupcake_b", (-0.78, 2.36, 1.16), 0.12, icing_rose, top=False)
jar("bay_jar_a", (-0.82, 2.19, 1.22), 0.09, 0.27, lid=gold, contents=gummy_berry)
jar("bay_jar_b", (-0.64, 2.20, 1.22), 0.075, 0.23, lid=brass, contents=icing_mint)

# door: ruby-rose? We use a real rounded-top chocolate door with frosted inset and rose glass
B.box("door_reveal_l", (door_open[0] + 0.06, front_y - 0.04, (door_open[2] + door_open[3]) / 2), (0.12, 0.40, door_open[3] - door_open[2]), choco, bevel=0.035, segments=2)
B.box("door_reveal_r", (door_open[1] - 0.06, front_y - 0.04, (door_open[2] + door_open[3]) / 2), (0.12, 0.40, door_open[3] - door_open[2]), choco, bevel=0.035, segments=2)
B.box("door_reveal_top", ((door_open[0] + door_open[1]) / 2, front_y - 0.04, door_open[3] - 0.06), (door_open[1] - door_open[0], 0.40, 0.12), choco, bevel=0.035, segments=2)
DX, DW, DZ0 = (door_open[0] + door_open[1]) / 2, door_open[1] - door_open[0] - 0.20, 0.51
door_pts = [(-DW / 2, 0), (DW / 2, 0), (DW / 2, 1.76), (DW * 0.39, 2.02), (0, 2.18), (-DW * 0.39, 2.02), (-DW / 2, 1.76)]
B.extrude_poly("door_leaf_base", door_pts, 0.16, choco, origin=(DX, front_y - 0.06, DZ0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055, segments=2)
# inset frosted panels, bevelled and raised
for k, (px, pz, pw, ph) in enumerate([(DX - 0.256, DZ0 + 0.46, 0.37, 0.58), (DX + 0.256, DZ0 + 0.46, 0.37, 0.58),
                                       (DX - 0.256, DZ0 + 1.26, 0.37, 0.56), (DX + 0.256, DZ0 + 1.26, 0.37, 0.56)]):
    B.box(f"door_panel_{k}", (px, front_y + 0.028, pz), (pw, 0.045, ph), icing_cream if k % 2 else icing_mint, bevel=0.075, segments=3)
    B.box(f"door_panel_inset_{k}", (px, front_y + 0.058, pz), (pw - 0.12, 0.035, ph - 0.13), icing_rose if k % 2 else icing_cream, bevel=0.055, segments=3)
# oval rose-glass window in the door
oval = [(math.cos(TAU * k / 24) * 0.31, math.sin(TAU * k / 24) * 0.46) for k in range(24)]
B.extrude_poly("door_oval_glass", oval, 0.055, glass_rose, origin=(DX, front_y + 0.075, DZ0 + 1.24), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
ring = [(DX + math.cos(TAU * k / 28) * 0.35, front_y + 0.105, DZ0 + 1.24 + math.sin(TAU * k / 28) * 0.50) for k in range(28)]
B.tube("door_oval_frame", ring, 0.060, 8, icing_cream, smooth=True, closed=True)
for k in [-1, 0, 1]:
    B.box(f"door_oval_mull_v{k}", (DX + k * 0.13, front_y + 0.11, DZ0 + 1.24), (0.04, 0.055, 0.78 if k == 0 else 0.60), choco, bevel=0.012)
B.box("door_oval_mull_h", (DX, front_y + 0.11, DZ0 + 1.24), (0.60, 0.055, 0.04), choco, bevel=0.012)
# brass knob + ring, peppermint corner studs, kick plate
B.sphere_uv("door_knob_boss", (DX + 0.38, front_y + 0.075, DZ0 + 1.0), (0.085, 0.035, 0.085), brass, segments=14, rings=8)
B.ring_torus("door_knob_ring", (DX + 0.38, front_y + 0.135, DZ0 + 0.94), 0.085, 0.022, brass, segments=20, sides=8, axis="Y")
B.box("door_kickplate", (DX, front_y + 0.045, DZ0 + 0.12), (DW - 0.10, 0.065, 0.18), brass, bevel=0.03, segments=2)
for sx in (-1, 1):
    for zz in (DZ0 + 0.18, DZ0 + 1.68):
        B.sphere_uv(f"door_stud_{sx}_{zz}", (DX + sx * (DW / 2 - 0.075), front_y + 0.075, zz), (0.058, 0.035, 0.058), glass_rose, segments=12, rings=7)
# fanlight and piped arch over door
fan_poly = [(-0.55, 0.0), (0.55, 0.0)] + [(0.55 * math.cos(PI * k / 16), 0.36 * math.sin(PI * k / 16)) for k in range(1, 16)]
B.extrude_poly("door_fanlight_base", fan_poly, 0.06, glass_warm, origin=(DX, front_y + 0.01, DZ0 + 2.18), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
fan_pts = []
for k in range(25):
    a = PI * k / 24
    fan_pts.append((DX + math.cos(a) * 0.66, front_y + 0.22, 2.88 + math.sin(a) * 0.41))
B.tube("door_piped_arch_outer", fan_pts, 0.130, 9, icing_cream, smooth=True)
fan_pts2 = []
for k in range(25):
    a = PI * k / 24
    fan_pts2.append((DX + math.cos(a) * 0.63, front_y + 0.27, 2.87 + math.sin(a) * 0.28))
B.tube("door_piped_arch_inner", fan_pts2, 0.074, 8, icing_rose, smooth=True)
for k in range(7):
    a = PI * k / 6
    B.beam(f"door_fan_ray_{k}", (DX, 2.92, 2.89), (DX + math.cos(a) * 0.58, 2.92, 2.89 + math.sin(a) * 0.33), 0.035, 0.035, gold, up=(0, 1, 0), bevel=0.008)
for ci, xx in enumerate((door_open[0] - 0.17, door_open[1] + 0.17)):
    B.lathe(f"door_piped_col_base_{ci}", [(0.0, 0.0), (0.18, 0.0), (0.22, 0.08), (0.15, 0.15)], 14, icing_mint, center=(xx, front_y + 0.26, GF0), smooth=True)
    pts = [(xx + math.cos(t * TAU * 2.0) * 0.10, front_y + 0.26 + math.sin(t * TAU * 2.0) * 0.10, GF0 + 0.16 + 0.64 * t) for t in [k / 44 for k in range(45)]]
    B.tube(f"door_piped_col_twist_{ci}", pts, 0.068, 8, icing_cream, smooth=True)
    dollop(f"door_piped_col_cap_{ci}", (xx, front_y + 0.26, GF0 + 0.80), 0.25, icing_rose)
# three wafer steps at the door, slightly worn/rounded
for k, (ww, dd, zz, yy) in enumerate([(1.62, 0.64, 0.22, 3.08), (1.90, 0.58, 0.12, 3.42), (2.18, 0.50, 0.035, 3.74)]):
    B.box(f"door_step_{k}", (DX, yy, zz), (ww, dd, 0.20 if k == 0 else 0.14), icing_cream if k % 2 == 0 else cocoa, bevel=0.07, segments=3)
    for j in range(7):
        bead(f"door_step_rosette_{k}_{j}", (DX - ww * 0.43 + j * ww * 0.86 / 6, yy - 0.02, zz + 0.085), 0.046, icing_rose if j % 2 == 0 else gold)

# ===========================================================================
# 3. SCALLOPED STRIPE AWNING WITH SCALLOPED VALANCE AND PIPING
# ===========================================================================
B.set_collection("03_Awning")
AW_X0, AW_X1, AW_N = -3.46, 1.88, 8
stripe_w = (AW_X1 - AW_X0) / AW_N
y_att, y_front, z_att, z_front = 2.92, 4.02, 3.07, 2.72
for si in range(AW_N):
    xa, xb = AW_X0 + si * stripe_w, AW_X0 + (si + 1) * stripe_w
    mat = icing_rose if si % 2 == 0 else icing_cream
    verts, faces = [], []
    nv = 7
    for layer in (0, 1):
        for j in range(nv + 1):
            t = j / nv
            yy = y_att + (y_front - y_att) * t
            zz = z_att + (z_front - z_att) * t - 0.075 * math.sin(PI * t)
            for i in range(3):
                xx = xa + (xb - xa) * i / 2
                # cloth belly sags slightly in the centre of each stripe
                z2 = zz - 0.024 * math.sin(PI * i / 2) * math.sin(PI * t) - (0.022 if layer else 0.0)
                y2 = yy + (0.025 if layer else 0.0) * math.sin(PI * i / 2)
                verts.append((xx, y2, z2))
    layer_n = (nv + 1) * 3
    for layer in (0, 1):
        off = layer * layer_n
        for j in range(nv):
            for i in range(2):
                a = off + j * 3 + i
                b, c, d = a + 1, a + 4, a + 3
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    # stitch the four edges
    for i in range(2):
        a, b = i, i + 1
        faces.append((a, b, b + layer_n, a + layer_n))
        a2, b2 = nv * 3 + i, nv * 3 + i + 1
        faces.append((a2 + 1, a2, a2 + layer_n, b2 + layer_n))
    for j in range(nv):
        a, b = j * 3, (j + 1) * 3
        faces.append((b, a, a + layer_n, b + layer_n))
        a2, b2 = j * 3 + 2, (j + 1) * 3 + 2
        faces.append((a2, b2, b2 + layer_n, a2 + layer_n))
    B.mesh_obj(f"awning_stripe_{si}", verts, faces, mat, smooth=True)
    # hanging scalloped valance lobe at the outer edge
    xc = (xa + xb) / 2
    r = stripe_w / 2
    pts = [(-r, 0.0)] + [(-math.cos(PI * k / 12) * r, -math.sin(PI * k / 12) * 0.30) for k in range(13)] + [(r, 0.0)]
    B.extrude_poly(f"awning_valance_{si}", pts, 0.055, mat, origin=(xc, y_front + 0.005, z_front - 0.07), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018, segments=2)
# chocolate support rods along the stripe seams
for si in range(AW_N + 1):
    xx = AW_X0 + si * stripe_w
    B.tube(f"awning_rib_{si}", [(xx, y_att, z_att - 0.035), (xx, (y_att + y_front) / 2, (z_att + z_front) / 2 - 0.085), (xx, y_front, z_front - 0.045)], 0.038, 7, choco, smooth=True)
# cream piping along leading edge and up the two sides
B.tube("awning_front_piping", [(AW_X0 + (AW_X1 - AW_X0) * t, y_front + 0.055, z_front + 0.06 - 0.06 * t * (1 - t)) for t in [k / 64 for k in range(65)]], 0.060, 8, icing_cream, smooth=True)
for sx, xx in ((-1, AW_X0), (1, AW_X1)):
    B.tube(f"awning_side_piping_{sx}", [(xx, y_att + (y_front - y_att) * t, z_att + (z_front - z_att) * t + 0.05) for t in [k / 12 for k in range(13)]], 0.058, 8, icing_cream, smooth=True)
# curled chocolate scroll brackets under the awning
for bi, xx in enumerate((-3.26, -1.62, 0.05, 1.68)):
    pts = [(xx, 2.90, 2.45), (xx, 3.04, 2.38), (xx, 3.25, 2.43), (xx, 3.48, 2.55), (xx, 3.68, 2.74), (xx, 3.84, 2.71), (xx, 3.77, 2.57), (xx, 3.62, 2.57), (xx, 3.56, 2.66)]
    B.tube(f"awning_scroll_{bi}", pts, [0.072, 0.07, 0.065, 0.06, 0.056, 0.05, 0.045, 0.04, 0.032], 9, choco, smooth=True)
    B.box(f"awning_bracket_plate_{bi}", (xx, 2.915, 2.48), (0.16, 0.09, 0.30), choco, bevel=0.035, segments=2)

# ===========================================================================
# 4. SCALLOPED SHOP SIGN AND HAND-LETTERED CHALKBOARD
# ===========================================================================
B.set_collection("04_Signage")
SIGN_C = (DX - 1.55, 3.16, 3.50)
sign_pts = [(-2.28, -0.43), (-2.10, -0.54), (-1.82, -0.52), (-1.55, -0.58), (-1.28, -0.52), (-1.00, -0.54), (-0.72, -0.48),
            (-0.48, -0.56), (-0.20, -0.51), (0.20, -0.56), (0.48, -0.48), (0.72, -0.54), (1.00, -0.52), (1.28, -0.58), (1.55, -0.52),
            (1.82, -0.54), (2.10, -0.48), (2.28, -0.40), (2.44, -0.12), (2.28, 0.18), (2.08, 0.42), (1.72, 0.46), (1.28, 0.42), (0.82, 0.48),
            (0.36, 0.43), (0.0, 0.50), (-0.36, 0.43), (-0.82, 0.48), (-1.28, 0.42), (-1.72, 0.46), (-2.08, 0.42), (-2.28, 0.18), (-2.44, -0.12)]
# split the broad top into rounded lobes using a smooth trigonometric outline instead of a straight top
sign_pts = []
for k in range(72):
    a = TAU * k / 72
    # superellipse with a gentle scalloped edge to read as piped cookie board
    rx, rz = 2.42, 0.47
    w = math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)) * rx
    h = math.copysign(abs(math.sin(a)) ** 0.70, math.sin(a)) * rz + 0.048 * math.cos(12 * a) * (abs(math.sin(a)) ** 1.5)
    sign_pts.append((w, h))
B.extrude_poly("shop_sign_board", sign_pts, 0.15, cocoa, origin=SIGN_C, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055, segments=3)
# piped icing border following the scalloped contour, plus bead accents
border = [(SIGN_C[0] + w * 0.955, SIGN_C[1] + 0.105, SIGN_C[2] + h * 0.90) for w, h in sign_pts]
B.tube("shop_sign_piping", border, 0.052, 8, icing_cream, smooth=True, closed=True)
for k in range(0, 72, 4):
    w, h = sign_pts[k]
    bead(f"shop_sign_bead_{k}", (SIGN_C[0] + w * 0.99, SIGN_C[1] + 0.115, SIGN_C[2] + h * 0.96), 0.050, icing_rose if (k // 4) % 2 else icing_mint)
# raised gold letters, Georgia from the project font folder, facing +Y
B.text_mesh("shop_sign_title", "SUGARPLUM", (SIGN_C[0], SIGN_C[1] + 0.11, SIGN_C[2] + 0.055), (PI / 2, 0, PI), 0.62, gold,
            font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf", extrude=0.036, bevel=0.012)
B.text_mesh("shop_sign_subtitle", "C O N F E C T I O N E R Y", (SIGN_C[0], SIGN_C[1] + 0.10, SIGN_C[2] - 0.285), (PI / 2, 0, PI), 0.155, icing_cream,
            font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf", extrude=0.020, bevel=0.006)
for sx in (-1, 1):
    # small gilded vertical separators and bracket bolts
    for zz in (-0.12, 0.03):
        bead(f"sign_rivet_{sx}_{zz}", (SIGN_C[0] + sx * 2.28, SIGN_C[1] + 0.115, SIGN_C[2] + zz), 0.055, gold)
    B.box(f"sign_bracket_{sx}", (SIGN_C[0] + sx * 2.1, SIGN_C[1] - 0.10, SIGN_C[2] - 0.43), (0.18, 0.15, 0.44), choco, bevel=0.04, segments=2)
# A-frame chalkboard to the left of the display bay, facing the street
BX, BY = -3.14, 3.26
for k, ang in enumerate((-0.17, 0.17)):
    B.box(f"menu_board_{k}", (BX, BY + (0.04 if k == 0 else -0.04), 0.59), (0.66, 0.075, 1.04), choco, bevel=0.055, segments=2, rot=(ang, 0, 0))
B.box("menu_board_slate", (BX, BY + 0.10, 0.64), (0.52, 0.028, 0.76), chalk, bevel=0.035, segments=2, rot=(-0.17, 0, 0))
B.text_mesh("menu_title", "FRESH", (BX, BY + 0.145, 0.87), (PI / 2, 0, PI), 0.145, chalk_text, font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf", extrude=0.010, bevel=0.003)
B.text_mesh("menu_item1", "MACARONS", (BX, BY + 0.125, 0.71), (PI / 2, 0, PI), 0.098, chalk_text, font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf", extrude=0.008, bevel=0.003)
B.text_mesh("menu_item2", "daily", (BX, BY + 0.105, 0.58), (PI / 2, 0, PI), 0.125, chalk_text, font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia-Italic.ttf", extrude=0.010, bevel=0.003)
B.box("menu_tray", (BX, BY + 0.02, 1.09), (0.72, 0.24, 0.07), cocoa, bevel=0.035, segments=2)
macaron("menu_sample_a", (BX - 0.18, BY + 0.035, 1.16), 0.085, icing_rose, icing_cream)
macaron("menu_sample_b", (BX + 0.02, BY + 0.02, 1.16), 0.085, icing_mint, icing_cream)
macaron("menu_sample_c", (BX + 0.20, BY + 0.03, 1.16), 0.080, icing_lilac, icing_cream)

# ===========================================================================
# 5. FLUTED UPPER STOREY, OVAL WINDOWS, JULIET BALCONY
# ===========================================================================
B.set_collection("05_Upper_Storey")
UCX, UCY = -0.55, -0.12
URX, URY = 3.52, 2.78
# rounded lower band (cream), fluted pink meringue drum, cream top band
oval_lathe("upper_cream_skirt", (UCX, UCY, 0), URX, URY, [(0.82, 3.72), (0.92, 3.80), (0.97, 3.91), (0.985, 4.10), (0.975, 4.22)], 40, icing_cream, radial_fn=lambda a, j, z: 1 + 0.025 * math.cos(20 * a), smooth=True)
oval_lathe("upper_pink_drum", (UCX, UCY, 0), URX, URY, [(0.965, 4.12), (0.99, 4.28), (1.025, 4.55), (1.045, 5.05), (1.04, 5.6), (1.02, 6.3), (0.985, 6.85), (0.955, 7.12), (0.92, 7.26)], 64, icing_rose,
           radial_fn=lambda a, j, z: 1 + 0.035 * math.cos(22 * a + 0.25 * j) + 0.012 * math.cos(7 * a + 0.4), smooth=True)
oval_lathe("upper_cream_band", (UCX, UCY, 0), URX, URY, [(0.92, 7.14), (0.965, 7.23), (0.975, 7.40), (0.96, 7.55), (0.94, 7.62)], 40, icing_cream, radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(22 * a), smooth=True)
for j, (zz, mat, rr) in enumerate(((4.12, icing_cream, 0.045), (4.70, icing_mint, 0.044), (6.35, icing_cream, 0.044), (7.20, icing_rose, 0.046))):
    ellipse_tube(f"upper_piping_ring_{j}", (UCX, UCY, zz), URX * (0.995 if j < 2 else 1.01), URY * (0.995 if j < 2 else 1.01), rr, mat, n=64)
# vertical piped swags / shell ribs on the visible front half of the drum
for k in range(15):
    a = 0.18 + (PI - 0.36) * k / 14
    pts = []
    for j in range(15):
        t = j / 14
        zz = 4.23 + t * 2.92
        rs = 1.035 + 0.014 * math.sin(PI * t)
        pts.append((UCX + math.cos(a) * URX * rs, UCY + math.sin(a) * URY * rs, zz))
    B.tube(f"upper_piped_rib_{k}", pts, 0.048, 7, icing_cream if k % 2 == 0 else icing_mint, smooth=True)
# oval windows around the visible half + two side windows for orbiting visitors
for k, (deg, zc, w, h, glass) in enumerate([(38, 5.42, 0.95, 1.35, glass_rose), (62, 5.42, 0.95, 1.35, glass_warm), (90, 5.18, 1.15, 1.62, glass_warm),
                                            (118, 5.42, 0.95, 1.35, glass_warm), (142, 5.42, 0.95, 1.35, glass_rose), (205, 5.42, 0.95, 1.35, glass_dim),
                                            (335, 5.42, 0.95, 1.35, glass_dim)]):
    oval_window(f"upper_oval_win_{k}", UCX, UCY, URX, URY, math.radians(deg), zc, w, h, glass, lit=glass is not glass_dim)
# half-turn chocolate pilasters framing the central window/balcony
for k, deg in enumerate((74, 106)):
    a = math.radians(deg)
    for j in range(38):
        t = j / 37
        zz = 4.25 + 2.95 * t
        a2 = a + 0.11 * t
        rad_scale = 1.055
        xx = UCX + math.cos(a2) * URX * rad_scale
        yy = UCY + math.sin(a2) * URY * rad_scale
        B.sphere_uv(f"pilaster_bead_{k}_{j}", (xx, yy, zz), (0.10, 0.10, 0.105), choco if j % 3 else cocoa, segments=10, rings=6)
    dollop(f"pilaster_capital_{k}", (UCX + math.cos(a) * URX * 1.075, UCY + math.sin(a) * URY * 1.075, 7.1), 0.28, icing_mint)
# Juliet balcony on the central front bay (window 90 deg)
BALY = UCY + URY * 1.01 + 0.02   # around y=2.68
BALZ = 4.02
B.box("balcony_floor", (UCX, BALY + 0.34, BALZ), (2.26, 0.94, 0.17), choco, bevel=0.075, segments=3)
B.box("balcony_floor_top", (UCX, BALY + 0.34, BALZ + 0.092), (2.04, 0.74, 0.045), icing_cream, bevel=0.035, segments=2)
# decorative corbels and piped trim under balcony
for sx in (-1, 1):
    pts = [(UCX + sx * 0.88, BALY + 0.04, BALZ - 0.10), (UCX + sx * 0.88, BALY + 0.22, BALZ - 0.34), (UCX + sx * 0.88, BALY + 0.46, BALZ - 0.48), (UCX + sx * 0.88, BALY + 0.65, BALZ - 0.40), (UCX + sx * 0.88, BALY + 0.58, BALZ - 0.26), (UCX + sx * 0.88, BALY + 0.45, BALZ - 0.26)]
    B.tube(f"balcony_corbel_{sx}", pts, 0.075, 8, choco, smooth=True)
    B.box(f"balcony_end_post_{sx}", (UCX + sx * 1.06, BALY + 0.70, BALZ + 0.57), (0.11, 0.11, 1.08), choco, bevel=0.035, segments=2)
    B.sphere_uv(f"balcony_newel_{sx}", (UCX + sx * 1.06, BALY + 0.70, BALZ + 1.18), (0.15, 0.15, 0.16), gold, segments=14, rings=8)
# handrail and S-curled licorice balusters
B.beam("balcony_handrail_front", (UCX - 1.08, BALY + 0.70, BALZ + 1.11), (UCX + 1.08, BALY + 0.70, BALZ + 1.11), 0.115, 0.105, choco, up=(0, 0, 1), bevel=0.04, segments=2)
B.tube("balcony_piping_top", [(UCX - 1.08 + 2.16 * t, BALY + 0.70, BALZ + 1.185) for t in [k / 20 for k in range(21)]], 0.040, 7, icing_cream, smooth=True)
for s in (-1, 1):
    B.beam(f"balcony_handrail_side_{s}", (UCX + s * 1.06, BALY + 0.18, BALZ + 1.11), (UCX + s * 1.06, BALY + 0.70, BALZ + 1.11), 0.10, 0.10, choco, up=(0, 0, 1), bevel=0.035, segments=2)
for k in range(9):
    xx = UCX - 0.92 + k * 0.23
    pts = [(xx, BALY + 0.68, BALZ + 0.10), (xx, BALY + 0.68, BALZ + 0.30), (xx + 0.075 * math.sin(k * 1.8), BALY + 0.68, BALZ + 0.48), (xx, BALY + 0.68, BALZ + 0.68), (xx - 0.065 * math.sin(k * 1.8), BALY + 0.68, BALZ + 0.86), (xx, BALY + 0.68, BALZ + 1.07)]
    B.tube(f"balcony_spindal_{k}", pts, 0.050, 7, choco, smooth=True)
    B.sphere_uv(f"balcony_spindal_bead_{k}", (xx, BALY + 0.68, BALZ + 0.58), (0.075, 0.075, 0.085), icing_cream if k % 2 else icing_mint, segments=10, rings=6)
# two flower boxes hanging from balcony
for sx in (-1, 1):
    B.box(f"balcony_planter_{sx}", (UCX + sx * 0.64, BALY + 0.83, BALZ + 0.92), (0.62, 0.25, 0.22), cocoa, bevel=0.055, segments=2)
    for k in range(5):
        xx = UCX + sx * 0.64 + (k - 2) * 0.115
        bead(f"balcony_gumdrop_{sx}_{k}", (xx, BALY + 0.86, BALZ + 1.06 + 0.035 * (k % 2)), 0.085, [icing_rose, icing_mint, icing_lilac, icing_cream, gummy_berry][k], (1, 1, 1.1))
        # tiny mint leaves
        B.sphere_uv(f"balcony_leaf_{sx}_{k}", (xx + sx * 0.04, BALY + 0.86, BALZ + 1.12), (0.065, 0.035, 0.025), mint_leaf, segments=8, rings=5)

# ===========================================================================
# 6. SPIRAL-PIPED MERINGUE ROOF, PIPED ROPES, CHERRY FINIAL
# ===========================================================================
B.set_collection("06_Meringue_Roof")
ROOF_C = (UCX, UCY)
ROOF_RX, ROOF_RY = 4.04, 3.26
ROOF_Z, ROOF_H = 7.12, 5.45


def roof_radius(t, a):
    # soft-serve silhouette: flared base, billowing mid-body, pointed yet rounded tip
    base = (1.0 - t ** 1.62) ** 0.72
    lobes = 1.0 + (0.115 * (1.0 - t) ** 0.8 + 0.02) * math.cos(7 * (a - 0.90 * t) + 0.25 * math.sin(3 * t))
    return max(0.035, base * lobes)


def roof_xyz(t, a):
    r = roof_radius(t, a)
    return (ROOF_C[0] + math.cos(a) * ROOF_RX * r, ROOF_C[1] + math.sin(a) * ROOF_RY * r, ROOF_Z + ROOF_H * t + 0.07 * math.sin(7 * a + 1.2) * (1 - t) ** 2.2)


SEG, LEV = 84, 22
verts, faces = [], []
for j in range(LEV + 1):
    t = j / LEV
    for k in range(SEG):
        verts.append(roof_xyz(t, TAU * k / SEG))
for j in range(LEV):
    for k in range(SEG):
        a = j * SEG + k
        b = j * SEG + (k + 1) % SEG
        c = (j + 1) * SEG + (k + 1) % SEG
        d = (j + 1) * SEG + k
        faces.append((a, b, c, d))
# close tip
tip = len(verts)
verts.append((ROOF_C[0], ROOF_C[1], ROOF_Z + ROOF_H + 0.03))
for k in range(SEG):
    faces.append((LEV * SEG + k, LEV * SEG + (k + 1) % SEG, tip))
B.mesh_obj("meringue_swirl_roof", verts, faces, icing_rose, smooth=True)
# raised swirl pipes wrapping the roof (three ropes: cream, mint, cream)
for ri, (phase, mat, rr) in enumerate(((0.25, icing_cream, 0.085), (2.35, icing_mint, 0.070), (4.45, icing_cream, 0.080))):
    pts, rads = [], []
    for k in range(86):
        t = 0.035 + 0.81 * k / 85
        a = phase + t * TAU * 1.05
        x, y, z = roof_xyz(t, a)
        # offset slightly along the local horizontal radial to sit proud of the surface
        rx, ry = x - ROOF_C[0], y - ROOF_C[1]
        l = math.hypot(rx, ry) or 1.0
        pts.append((x + rx / l * 0.045, y + ry / l * 0.045, z + 0.035))
        rads.append(rr * (1.0 - 0.38 * t))
    B.tube(f"roof_swirl_rope_{ri}", pts, rads, 8, mat, smooth=True)
# scalloped eaves: piped cream rim and alternating mint/rose beads
rim_pts = []
for k in range(SEG):
    a = TAU * k / SEG
    x, y, z = roof_xyz(0.004, a)
    rim_pts.append((x, y, z + 0.012))
B.tube("roof_eave_piping", rim_pts, 0.105, 9, icing_cream, smooth=True, closed=True)
for k in range(42):
    a = TAU * k / 42
    x, y, z = roof_xyz(0.0, a)
    bead(f"roof_eave_bead_{k}", (x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, z - 0.015), 0.112, icing_mint if k % 3 else icing_rose, (1.0, 1.0, 0.80))
# crooked stem and glossy cherry on the peak
B.sphere_uv("roof_cherry", (ROOF_C[0] + 0.03, ROOF_C[1], ROOF_Z + ROOF_H + 0.52), (0.53, 0.53, 0.50), cherry, segments=28, rings=18)
B.sphere_uv("roof_cherry_highlight", (ROOF_C[0] - 0.18, ROOF_C[1] + 0.20, ROOF_Z + ROOF_H + 0.80), (0.28, 0.22, 0.17), cherry_hi, segments=18, rings=10)
B.tube("cherry_stem", [(ROOF_C[0] + 0.05, ROOF_C[1] - 0.02, ROOF_Z + ROOF_H + 0.97), (ROOF_C[0] + 0.13, ROOF_C[1] - 0.06, ROOF_Z + ROOF_H + 1.22), (ROOF_C[0] + 0.34, ROOF_C[1] - 0.16, ROOF_Z + ROOF_H + 1.45), (ROOF_C[0] + 0.58, ROOF_C[1] - 0.22, ROOF_Z + ROOF_H + 1.52)], [0.060, 0.052, 0.040, 0.026], 8, mint_leaf, smooth=True)
B.sphere_uv("cherry_leaf", (ROOF_C[0] + 0.46, ROOF_C[1] - 0.16, ROOF_Z + ROOF_H + 1.40), (0.30, 0.12, 0.045), mint_leaf, segments=14, rings=8)

# ===========================================================================
# 7. CANDY-CANE SPIRAL TURRET WITH PIPED CROWN
# ===========================================================================
B.set_collection("07_Candy_Turret")
TX, TY = 2.88, -0.98
TZ0, TZ1 = 0.34, 14.95
TR0, TR1 = 1.04, 0.80


def turret_r(z):
    t = max(0.0, min(1.0, (z - TZ0) / (TZ1 - TZ0)))
    return TR0 + (TR1 - TR0) * t + 0.035 * math.sin(PI * t)


def turret_radial(a, j, z):
    return 1.0 + 0.028 * math.cos(5 * a + 0.9 * z) + 0.012 * math.cos(11 * a)
# base piping (stacked meringue rings, deliberately varied diameters)
for k, (zz, rr, hh, mat) in enumerate([(TZ0 - 0.08, 1.25, 0.24, icing_mint), (TZ0 + 0.15, 1.30, 0.18, icing_cream), (TZ0 + 0.33, 1.17, 0.19, icing_rose),
                                       (TZ0 + 0.52, 1.12, 0.14, icing_cream)]):
    B.lathe(f"turret_base_ring_{k}", [(0.0, 0.0), (rr, 0.0), (rr * 1.04, hh * 0.35), (rr, hh * 0.72), (rr * 0.86, hh), (0.0, hh)], 28, mat, center=(TX, TY, zz), radial_fn=lambda a, j, z: 1 + 0.030 * math.cos(18 * a))
# tall striped shaft: white sugar core with four real raised helical candy ribbons
prof = [(0.0, TZ0 + 0.55)] + [(turret_r(TZ0 + 0.55 + (TZ1 - (TZ0 + 0.55)) * j / 16), TZ0 + 0.55 + (TZ1 - (TZ0 + 0.55)) * j / 16) for j in range(17)] + [(0.0, TZ1)]
B.lathe("turret_shaft", [(r, z) for r, z in prof], 28, icing_cream, center=(TX, TY, 0), radial_fn=turret_radial, smooth=True)
for ri, (phase, mat, rr) in enumerate(((0.0, thread, 0.080), (PI / 2, thread, 0.080), (PI, thread, 0.078), (3 * PI / 2, thread, 0.078))):
    pts, rads = [], []
    for k in range(150):
        t = k / 149
        z = TZ0 + 0.70 + t * (TZ1 - TZ0 - 0.75)
        a = phase + 0.64 * (z - TZ0) + 0.08 * math.sin(z * 0.6)
        rr0 = turret_r(z) * turret_radial(a, 0, z) + 0.020
        pts.append((TX + math.cos(a) * rr0, TY + math.sin(a) * rr0, z))
        rads.append(rr * (0.83 + 0.17 * t))
    B.tube(f"turret_candy_ribbon_{ri}", pts, rads, 9, mat, smooth=True, closed=False, uv_tile=0.74)
# fine mint sugar piping spiralling between the red ribbons
pts = []
for k in range(150):
    t = k / 149
    z = TZ0 + 0.78 + t * (TZ1 - TZ0 - 0.86)
    a = 0.77 + 0.64 * (z - TZ0)
    rr0 = turret_r(z) * turret_radial(a, 0, z) + 0.060
    pts.append((TX + math.cos(a) * rr0, TY + math.sin(a) * rr0, z))
B.tube("turret_mint_sugar_pipe", pts, 0.034, 7, icing_mint, smooth=True)
# sugar collar rings along the shaft
for k, (zz, mat) in enumerate(((4.55, icing_rose), (8.05, icing_cream), (11.65, icing_mint))):
    rr0 = turret_r(zz) + 0.02
    B.lathe(f"turret_collar_{k}", [(rr0 * 0.92, -0.10), (rr0 * 1.10, -0.04), (rr0 * 1.15, 0.06), (rr0 * 1.08, 0.17), (rr0 * 0.94, 0.22)], 28, mat, center=(TX, TY, zz), radial_fn=lambda a, j, z: 1 + 0.052 * math.cos(18 * a))
    for b in range(16):
        a = TAU * b / 16
        bead(f"turret_collar_bead_{k}_{b}", (TX + math.cos(a) * (rr0 * 1.11), TY + math.sin(a) * (rr0 * 1.11), zz + 0.09), 0.085, icing_cream if b % 2 else icing_mint, (1, 1, 0.85))
# porthole windows looking toward the street and side
for k, (deg, zz) in enumerate(((68, 6.85), (112, 10.1), (20, 12.4), (160, 12.4), (100, 13.0))):
    a = math.radians(deg)
    rr0 = turret_r(zz)
    px, py = TX + math.cos(a) * rr0, TY + math.sin(a) * rr0
    nx, ny = math.cos(a), math.sin(a)
    tx, ty = -math.sin(a), math.cos(a)
    U, V, N = (tx, ty, 0), (0, 0, 1), (nx, ny, 0)
    w, h = (0.46, 0.62) if k < 3 else (0.36, 0.44)
    pts = [(math.cos(TAU * q / 24) * w, math.sin(TAU * q / 24) * h) for q in range(24)]
    B.extrude_poly(f"turret_port_glass_{k}", pts, 0.07, glass_warm if k % 2 == 0 else glass_rose, origin=(px + nx * 0.035, py + ny * 0.035, zz), U=U, V=V, N=N, bevel=0.02)
    ring = [(px + nx * 0.09 + tx * math.cos(TAU * q / 28) * (w + 0.08) * 1.06, py + ny * 0.09 + ty * math.cos(TAU * q / 28) * (w + 0.08) * 1.06, zz + math.sin(TAU * q / 28) * (h + 0.08) * 1.06) for q in range(28)]
    B.tube(f"turret_port_frame_{k}", ring, 0.062, 8, icing_cream, smooth=True, closed=True)
    B.beam(f"turret_port_v_{k}", (px + nx * 0.11, py + ny * 0.11, zz - h * 0.88), (px + nx * 0.11, py + ny * 0.11, zz + h * 0.88), 0.045, 0.055, choco, up=N, bevel=0.012)
    B.beam(f"turret_port_h_{k}", (px + nx * 0.11 - tx * w * 0.88, py + ny * 0.11 - ty * w * 0.88, zz), (px + nx * 0.11 + tx * w * 0.88, py + ny * 0.11 + ty * w * 0.88, zz), 0.045, 0.055, choco, up=N, bevel=0.012)
# turret balcony ring below the top collar, with little gumdrop jewels
B.lathe("turret_balcony_ring", [(0.86, 7.60), (1.12, 7.72), (1.34, 7.88), (1.35, 8.02), (1.20, 8.10), (0.88, 8.16)], 28, icing_cream, center=(TX, TY, 0), radial_fn=lambda a, j, z: 1 + 0.035 * math.cos(16 * a))
for b in range(14):
    a = TAU * b / 14
    bead(f"turret_balcony_jewel_{b}", (TX + math.cos(a) * 1.30, TY + math.sin(a) * 1.30, 8.07), 0.10, [icing_rose, icing_mint, icing_lilac][b % 3], (1, 1, 1.15))
# flared mint crown, multiloop swirl finial, and glowing sugar star
B.lathe("turret_crown_flare", [(0.76, 14.70), (1.04, 14.86), (1.22, 15.10), (1.30, 15.34), (1.22, 15.48), (0.97, 15.36), (0.80, 15.25)], 28, icing_mint, center=(TX, TY, 0), radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(12 * a))
oval_lathe("turret_crown_swirl", (TX, TY, 0), 1.22, 1.22, [(0.95, 15.32), (1.02, 15.52), (1.0, 15.76), (0.86, 16.08), (0.64, 16.36), (0.40, 16.60), (0.20, 16.80), (0.08, 16.96), (0.0, 17.10)], 44, icing_mint, radial_fn=lambda a, j, z: 1 + (0.12 * max(0.0, 1 - (z - 15.3) / 1.85)) * math.cos(5 * (a - 0.6 * (z - 15.3))), smooth=True)
for k, mat in enumerate((icing_rose, icing_cream, icing_rose)):
    pts = []
    for j in range(46):
        t = j / 45
        zz = 15.46 + 1.42 * t
        aa = k * TAU / 3 + 2.4 * t
        rr0 = 1.10 * ((1 - t ** 1.3) ** 0.72) + 0.04
        pts.append((TX + math.cos(aa) * rr0, TY + math.sin(aa) * rr0, zz))
    B.tube(f"turret_crown_pipe_{k}", pts, [0.088 * (1 - 0.45 * j / 45) for j in range(46)], 8, mat, smooth=True)
# six-point sugar star and glowing orb on the turret peak
STARZ = 17.52
B.sphere_uv("turret_star_orb", (TX, TY, STARZ), (0.37, 0.37, 0.37), glass_warm, segments=22, rings=13)
for k in range(8):
    a = k * TAU / 8
    rr1, rr2 = 0.40, 0.62 if k % 2 == 0 else 0.50
    B.crystal(f"turret_star_ray_{k}", (TX + math.cos(a) * rr1, TY + math.sin(a) * rr1, STARZ), (math.cos(a) * 0.93, math.sin(a) * 0.93, 0.12), rr2 - rr1, 0.085, 5, gold if k % 2 == 0 else icing_cream, seed=5600 + k, twist=0.25, rough=0.16)
B.lathe("turret_needle", [(0.11, 17.78), (0.07, 17.95), (0.035, 18.18), (0.012, 18.52), (0.0, 18.62)], 12, icing_cream, center=(TX, TY, 0), smooth=True)
B.sphere_uv("turret_needle_bead", (TX, TY, 18.30), (0.11, 0.11, 0.11), cherry_hi, segments=14, rings=9)

# ===========================================================================
# 8. FORECOURT: TOPIARY PLANTERS, OUTSIDE SILL TREATS, BISTRO CHAIR
# ===========================================================================
B.set_collection("08_Forecourt")
for pi, (px, py, scale, topmat) in enumerate([(0.02, 3.38, 0.92, icing_mint), (1.78, 3.38, 0.92, icing_rose)]):
    # striped wafer planter: stacked fluted meringue rings with chocolate foot
    B.lathe(f"planter_foot_{pi}", [(0.0, 0.0), (0.30 * scale, 0.0), (0.36 * scale, 0.07), (0.32 * scale, 0.13), (0.0, 0.13)], 20, choco, center=(px, py, 0.36), smooth=False)
    for k in range(3):
        B.lathe(f"planter_ring_{pi}_{k}", [(0.0, 0.0), (0.30 * scale - k * 0.01, 0.0), (0.38 * scale, 0.15), (0.36 * scale, 0.26), (0.31 * scale, 0.30), (0.0, 0.30)], 24, [icing_mint, icing_cream, icing_rose][k], center=(px, py, 0.47 + k * 0.25), radial_fn=lambda a, j, z: 1 + 0.04 * math.cos(18 * a), smooth=True)
    B.lathe(f"planter_soil_{pi}", [(0.0, 0.0), (0.28 * scale, 0.0), (0.28 * scale, 0.02), (0.0, 0.02)], 18, choco, center=(px, py, 1.19), smooth=True)
    # cotton-candy topiary: curved chocolate stem, clustered swirled sugar clouds, little stars
    B.tube(f"topiary_stem_{pi}", [(px, py, 1.20), (px + 0.03, py - 0.02, 1.55), (px - 0.04, py, 1.88)], [0.065, 0.05, 0.04], 8, choco, smooth=True)
    for k, (dx, dy, dz, rr) in enumerate([(0, 0, 2.12, 0.36), (-0.24, 0.02, 2.00, 0.26), (0.22, -0.04, 2.02, 0.28), (0.06, 0.18, 1.96, 0.24), (-0.06, -0.17, 2.22, 0.23)]):
        B.ico_blob(f"topiary_cloud_{pi}_{k}", (px + dx * scale, py + dy * scale, dz), (rr * 1.05, rr * 0.90, rr), 5700 + pi * 10 + k, topmat if k % 2 == 0 else icing_lilac, subdiv=2, amount=0.15, smooth=True, freq=2.4)
    for k in range(5):
        a = TAU * k / 5 + pi
        B.sphere_uv(f"topiary_sugar_star_{pi}_{k}", (px + math.cos(a) * 0.37 * scale, py + math.sin(a) * 0.37 * scale, 2.05 + 0.08 * math.sin(a * 2)), (0.085, 0.07, 0.085), gold if k % 2 else icing_cream, segments=12, rings=7)
# outside window sill: little tasting platter of macarons and a cupcake, visible to passers-by
B.box("tasting_shelf", (-1.56, 3.02, 0.95), (2.25, 0.34, 0.09), porcelain, bevel=0.04, segments=3)
for k, (mx, mat) in enumerate([(-2.36, icing_rose), (-2.10, icing_mint), (-1.84, icing_lilac), (-1.58, icing_cream), (-1.32, icing_rose)]):
    macaron(f"tasting_mac_{k}", (mx, 3.04 + 0.02 * (k % 2), 1.095), 0.09, mat, icing_cream)
cupcake("tasting_cupcake", (-0.84, 3.03, 1.00), 0.115, icing_mint)
B.tube("tasting_cupcake_stem", [(-0.84, 3.03, 1.47), (-0.88, 3.02, 1.58), (-0.83, 3.02, 1.66)], [0.022, 0.018, 0.012], 7, choco, smooth=True)
B.sphere_uv("tasting_cupcake_bud", (-0.83, 3.02, 1.69), (0.055, 0.055, 0.065), cherry_hi, segments=12, rings=7)
# one swirl-backed bistro chair at the right corner, turned toward the door
CHX, CHY = 2.36, 3.12
B.lathe("bistro_seat", [(0.0, 0.0), (0.34, 0.0), (0.36, 0.035), (0.33, 0.09), (0.0, 0.09)], 24, icing_mint, center=(CHX, CHY, 0.62), radial_fn=lambda a, j, z: 1 + 0.045 * math.cos(10 * a), smooth=True)
for a in (0.65, 2.49, 3.79, 5.63):
    px, py = CHX + math.cos(a) * 0.28, CHY + math.sin(a) * 0.28
    B.tube(f"bistro_leg_{a}", [(px, py, 0.64), (px + math.cos(a) * 0.04, py + math.sin(a) * 0.04, 0.40), (px + math.cos(a) * 0.12, py + math.sin(a) * 0.12, 0.06)], [0.048, 0.039, 0.032], 8, choco, smooth=True)
    if a > 3.0:
        pts = [(px, py, 0.66), (px, py, 0.95), (px - math.cos(a) * 0.045, py - math.sin(a) * 0.045, 1.15), (px - math.cos(a) * 0.11, py - math.sin(a) * 0.11, 1.34), (px - math.cos(a) * 0.23, py - math.sin(a) * 0.23, 1.44)]
        B.tube(f"bistro_back_{a}", pts, [0.048, 0.045, 0.042, 0.040, 0.036], 8, choco, smooth=True)
        B.sphere_uv(f"bistro_back_bud_{a}", (px - math.cos(a) * 0.23, py - math.sin(a) * 0.23, 1.47), (0.075, 0.075, 0.075), gold, segments=12, rings=7)
B.tube("bistro_back_top", [(CHX + 0.28 * math.cos(3.79), CHY + 0.28 * math.sin(3.79), 1.18), (CHX + 0.11 * math.cos(4.4), CHY + 0.11 * math.sin(4.4), 1.40), (CHX + 0.12 * math.cos(4.85), CHY + 0.12 * math.sin(4.85), 1.43), (CHX + 0.25 * math.cos(5.63), CHY + 0.25 * math.sin(5.63), 1.20)], [0.060, 0.052, 0.052, 0.060], 8, icing_cream, smooth=True)
B.tube("bistro_back_mid", [(CHX + 0.30 * math.cos(3.79), CHY + 0.30 * math.sin(3.79), 0.96), (CHX + 0.12 * math.cos(4.3), CHY + 0.12 * math.sin(4.3), 1.13), (CHX + 0.25 * math.cos(5.63), CHY + 0.25 * math.sin(5.63), 0.98)], [0.048, 0.040, 0.048], 8, choco, smooth=True)

# ===========================================================================
# 9. SAVE SOURCE, EXPORT, RENDER REVIEW PLATES
# ===========================================================================
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)
B.stage_and_render(NAME, [
    {"name": "hero", "pos": (14.8, 23.2, 12.0), "target": (0.1, 0.0, 8.2), "lens": 36, "samples": 42},
    {"name": "shopfront_detail", "pos": (2.3, 10.7, 3.7), "target": (-0.7, 2.3, 2.7), "lens": 45, "samples": 44},
    {"name": "turret_crown", "pos": (11.8, 11.4, 15.7), "target": (1.6, -0.7, 13.7), "lens": 42, "samples": 38},
    {"name": "display_closeup", "pos": (-2.0, 5.4, 2.1), "target": (-1.8, 2.4, 1.7), "lens": 50, "samples": 44},
], ground_color=(0.36, 0.20, 0.25), sun_color=(1.0, 0.84, 0.67), sun_energy=3.2, sky=(0.50, 0.36, 0.56), exposure=0.15, ground_z=-0.20)
