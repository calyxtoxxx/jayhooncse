"""Grass Lands benchmark asset: Hearthglow Cottage (Blender 5.3.1).

Run: blender.exe -b -P atlas/benchmark/build_grass_cottage.py
A two-storey jettied half-timbered cottage with modelled fieldstone plinth,
true wall openings and deep window reveals, individually modelled roof slates,
dormer, bracketed porch with its own slate roof, ruby plank door with forged
ironwork, coursed stone chimney, copper gutter/water butt, flower boxes, ivy
and a hanging lantern. Local coordinates: +Y is the front, Z is up.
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

PI = math.pi
NAME = "Hearthglow_Cottage"
ROOT = B.reset(NAME, seed=1107)
bp, fl = B.pbr, B.flat

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
plaster = bp("bench_cottage_limewash", "cottage", "plaster_limewash", rough=0.86, normal_strength=0.65, uv_tile=2.2)
oak = bp("bench_cottage_oak", "cottage", "oak_heartwood", rough=0.82, normal_strength=0.9, uv_tile=1.5)
ruby = bp("bench_cottage_ruby_door", "cottage", "door_ruby_oak", rough=0.62, normal_strength=0.8, uv_tile=1.2)
slate_a = bp("bench_cottage_slate", "cottage", "slate_weathered", rough=0.78, normal_strength=0.85, uv_tile=1.0)
slate_b = bp("bench_cottage_slate_brown", "cottage", "slate_moss", rough=0.80, normal_strength=0.85, uv_tile=1.0)
slate_moss = bp("bench_cottage_slate_lichen", "cottage", "slate_moss", rough=0.83, normal_strength=0.85, uv_tile=1.0)
stone = bp("bench_cottage_fieldstone", "cottage", "fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=2.3)
iron = fl("bench_cottage_forged_iron", (0.055, 0.06, 0.065), rough=0.42, metal=0.78)
brass = fl("bench_cottage_brass", (0.68, 0.43, 0.14), rough=0.26, metal=0.85)
copper = fl("bench_cottage_aged_copper", (0.25, 0.42, 0.34), rough=0.42, metal=0.68)
glass_warm = fl("bench_cottage_window_glow", (1.0, 0.67, 0.26), rough=0.18, emit_color=(1.0, 0.46, 0.14), emit_strength=4.2)
glass_upper = fl("bench_cottage_window_honey", (1.0, 0.72, 0.34), rough=0.16, emit_color=(1.0, 0.52, 0.18), emit_strength=5.2)
glass_dark = fl("bench_cottage_window_dark", (0.035, 0.045, 0.052), rough=0.12, metal=0.15)
lantern_glass = fl("bench_cottage_lantern_glass", (1.0, 0.75, 0.38), rough=0.14, emit_color=(1.0, 0.52, 0.16), emit_strength=9.0)
terracotta = fl("bench_cottage_terracotta", (0.55, 0.22, 0.12), rough=0.78)
soil = fl("bench_cottage_potting_soil", (0.085, 0.058, 0.037), rough=0.96)
ivy_green = fl("bench_cottage_ivy", (0.18, 0.36, 0.13), rough=0.74)
ivy_light = fl("bench_cottage_ivy_light", (0.35, 0.52, 0.20), rough=0.72)
stem_mat = fl("bench_cottage_stem", (0.20, 0.38, 0.15), rough=0.8)
flower_coral = fl("bench_cottage_flower_coral", (0.92, 0.30, 0.28), rough=0.62)
flower_cream = fl("bench_cottage_flower_cream", (1.0, 0.86, 0.62), rough=0.64)
flower_gold = fl("bench_cottage_flower_gold", (1.0, 0.68, 0.16), rough=0.6)
flower_pink = fl("bench_cottage_flower_pink", (0.94, 0.48, 0.62), rough=0.62)
flower_center = fl("bench_cottage_flower_center", (0.48, 0.27, 0.05), rough=0.7)
water_mat = fl("bench_cottage_water_butt", (0.08, 0.18, 0.22), rough=0.10, metal=0.1)
rng = random.Random(1177)


def wall_x(name, x0, x1, y, thick, z0, z1, openings, mat):
    """Wall along X with true rectangular openings (X,Z)."""
    cur = x0
    for i, (ox0, ox1, oz0, oz1) in enumerate(sorted(openings)):
        if ox0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", ((cur + ox0) / 2, y, (z0 + z1) / 2), (ox0 - cur, thick, z1 - z0), mat, bevel=0.022, segments=2)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", ((ox0 + ox1) / 2, y, (z0 + oz0) / 2), (ox1 - ox0, thick, oz0 - z0), mat, bevel=0.022, segments=2)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", ((ox0 + ox1) / 2, y, (oz1 + z1) / 2), (ox1 - ox0, thick, z1 - oz1), mat, bevel=0.022, segments=2)
        cur = ox1
    if cur < x1 - 1e-4:
        B.box(f"{name}_pier_end", ((cur + x1) / 2, y, (z0 + z1) / 2), (x1 - cur, thick, z1 - z0), mat, bevel=0.022, segments=2)


def wall_y(name, y0, y1, x, thick, z0, z1, openings, mat):
    """Wall along Y with openings in (Y,Z)."""
    cur = y0
    for i, (oy0, oy1, oz0, oz1) in enumerate(sorted(openings)):
        if oy0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", (x, (cur + oy0) / 2, (z0 + z1) / 2), (thick, oy0 - cur, z1 - z0), mat, bevel=0.022, segments=2)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", (x, (oy0 + oy1) / 2, (z0 + oz0) / 2), (thick, oy1 - oy0, oz0 - z0), mat, bevel=0.022, segments=2)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", (x, (oy0 + oy1) / 2, (oz1 + z1) / 2), (thick, oy1 - oy0, z1 - oz1), mat, bevel=0.022, segments=2)
        cur = oy1
    if cur < y1 - 1e-4:
        B.box(f"{name}_pier_end", (x, (cur + y1) / 2, (z0 + z1) / 2), (thick, y1 - cur, z1 - z0), mat, bevel=0.022, segments=2)


def window(axis, plane, lo, hi, z0, z1, out_dir, cols=2, rows=2, glass=None, sill=True, name="win", upper=False):
    """Recessed multi-pane casement: glass 17 cm inside the wall face, lined reveal, casing, mullions, sill."""
    glass = glass or (glass_upper if upper else glass_warm)
    w, h = hi - lo, z1 - z0
    cx, zm = (lo + hi) / 2, (z0 + z1) / 2
    off, cas, fd = -out_dir * 0.17, out_dir * 0.035, 0.095
    if axis == "y":
        B.box(name + "_pane", (cx, plane + off, zm), (w - 0.14, 0.035, h - 0.14), glass, bevel=0.008)
        B.box(name + "_rev_top", (cx, plane - out_dir * 0.06, z1 - 0.055), (w, 0.25, 0.10), oak, bevel=0.018)
        B.box(name + "_rev_bot", (cx, plane - out_dir * 0.06, z0 + 0.055), (w, 0.25, 0.10), oak, bevel=0.018)
        for k, xx in enumerate((lo + 0.055, hi - 0.055)):
            B.box(f"{name}_rev_s{k}", (xx, plane - out_dir * 0.06, zm), (0.11, 0.25, h), oak, bevel=0.018)
        for k, xx in enumerate((lo - 0.075, hi + 0.075)):
            B.box(f"{name}_case_s{k}", (xx, plane + cas, zm), (0.15, fd, h + 0.30), oak, bevel=0.025, segments=2)
        B.box(name + "_lintel", (cx, plane + cas + 0.01, z1 + 0.105), (w + 0.40, fd + 0.035, 0.18), oak, bevel=0.03, segments=2)
        B.box(name + "_hood", (cx, plane + out_dir * 0.085, z1 + 0.225), (w + 0.56, 0.26, 0.085), oak, bevel=0.025, segments=2)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (lo + w * k / cols, plane + off + out_dir * 0.035, zm), (0.058, 0.06, h - 0.08), oak, bevel=0.012)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (cx, plane + off + out_dir * 0.035, z0 + h * k / rows), (w - 0.08, 0.06, 0.058), oak, bevel=0.012)
        if sill:
            B.box(name + "_sill", (cx, plane + out_dir * 0.10, z0 - 0.085), (w + 0.42, 0.40, 0.13), stone, bevel=0.035, segments=2)
            B.box(name + "_sill_lip", (cx, plane + out_dir * 0.265, z0 - 0.11), (w + 0.36, 0.08, 0.08), stone, bevel=0.025, segments=2)
    else:
        B.box(name + "_pane", (plane + off, cx, zm), (0.035, w - 0.14, h - 0.14), glass, bevel=0.008)
        B.box(name + "_rev_top", (plane - out_dir * 0.06, cx, z1 - 0.055), (0.25, w, 0.10), oak, bevel=0.018)
        B.box(name + "_rev_bot", (plane - out_dir * 0.06, cx, z0 + 0.055), (0.25, w, 0.10), oak, bevel=0.018)
        for k, yy in enumerate((lo + 0.055, hi - 0.055)):
            B.box(f"{name}_rev_s{k}", (plane - out_dir * 0.06, yy, zm), (0.25, 0.11, h), oak, bevel=0.018)
        for k, yy in enumerate((lo - 0.075, hi + 0.075)):
            B.box(f"{name}_case_s{k}", (plane + cas, yy, zm), (fd, 0.15, h + 0.30), oak, bevel=0.025, segments=2)
        B.box(name + "_lintel", (plane + cas + 0.01, cx, z1 + 0.105), (fd + 0.035, w + 0.40, 0.18), oak, bevel=0.03, segments=2)
        B.box(name + "_hood", (plane + out_dir * 0.085, cx, z1 + 0.225), (0.26, w + 0.56, 0.085), oak, bevel=0.025, segments=2)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (plane + off + out_dir * 0.035, lo + w * k / cols, zm), (0.06, 0.058, h - 0.08), oak, bevel=0.012)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (plane + off + out_dir * 0.035, cx, z0 + h * k / rows), (0.06, w - 0.08, 0.058), oak, bevel=0.012)
        if sill:
            B.box(name + "_sill", (plane + out_dir * 0.10, cx, z0 - 0.085), (0.40, w + 0.42, 0.13), stone, bevel=0.035, segments=2)
            B.box(name + "_sill_lip", (plane + out_dir * 0.265, cx, z0 - 0.11), (0.08, w + 0.36, 0.08), stone, bevel=0.025, segments=2)


def shingle_plane(label, eave_center, U, upslope, width, length, row_step, col_w, tile_len, materials, seed, thickness=0.036):
    """Every roof slate is its own chamfered slab; overlapping rows create real shadow depth."""
    r = random.Random(seed)
    U, up = Vector(U).normalized(), Vector(upslope).normalized()
    N = U.cross(up).normalized()
    E = Vector(eave_center)
    accum = {m: [[], []] for m in materials}
    for row in range(int(math.ceil((length + 0.05) / row_step))):
        base_v = -0.05 + row * row_step
        stag = 0.5 * col_w if row % 2 else 0.0
        for c in range(int(math.ceil(width / col_w)) + 2):
            u = -width / 2 + (c + 0.5) * col_w + stag + r.uniform(-0.026, 0.026)
            if u < -width / 2 + 0.08 or u > width / 2 - 0.08:
                continue
            lt, ww = tile_len * r.uniform(0.90, 1.05), col_w * r.uniform(0.91, 1.03)
            v0 = base_v + r.uniform(-0.018, 0.018)
            if v0 + lt > length + 0.12:
                lt = max(0.18, length + 0.12 - v0)
            cl = 0.05 * r.uniform(0.7, 1.25)
            poly = [(-ww / 2, 0), (ww / 2, 0), (ww / 2, lt - cl), (ww / 2 - cl, lt), (-ww / 2 + cl, lt), (-ww / 2, lt - cl)]
            m = r.choices(materials, weights=[0.58, 0.24, 0.18], k=1)[0]
            verts, faces = accum[m]
            start = len(verts)
            tilt = r.uniform(-0.025, 0.025)
            for k, nudge in ((0.0, 0.005), (thickness, 0.0)):
                for (uu, vv) in poly:
                    verts.append(tuple(E + U * (u + uu) + up * (v0 + vv + nudge) + N * (0.025 + k + (vv / max(lt, 0.01)) * tilt)))
            n = len(poly)
            faces.append(tuple(start + i for i in range(n - 1, -1, -1)))
            faces.append(tuple(start + n + i for i in range(n)))
            for i in range(n):
                j = (i + 1) % n
                faces.append((start + i, start + j, start + n + j, start + n + i))
    for i, (m, (vv, ff)) in enumerate(accum.items()):
        if vv:
            B.mesh_obj(f"{label}_slates_{i}", vv, ff, m)


def flowerbox(name, x, y, z, width, seed, upper=False):
    r = random.Random(seed)
    B.box(name + "_trough", (x, y + 0.19, z), (width, 0.30, 0.24), oak, bevel=0.035, segments=2)
    B.box(name + "_soil", (x, y + 0.20, z + 0.115), (width - 0.12, 0.22, 0.035), soil, bevel=0.01)
    B.box(name + "_rim", (x, y + 0.33, z + 0.07), (width + 0.05, 0.055, 0.10), oak, bevel=0.018)
    for sx in (-1, 1):
        B.beam(name + f"_bracket{sx}", (x + sx * width * 0.34, y + 0.02, z - 0.36), (x + sx * width * 0.34, y + 0.30, z - 0.10), 0.07, 0.07, oak, bevel=0.016)
    blooms = [flower_coral, flower_cream, flower_gold, flower_pink, flower_coral, flower_cream]
    n = max(5, int(width / 0.16))
    for k in range(n):
        fx = x + (k - (n - 1) / 2) * (width - 0.2) / max(1, n - 1) + r.uniform(-0.035, 0.035)
        base = Vector((fx, y + 0.24 + r.uniform(-0.04, 0.05), z + 0.13))
        tip = base + Vector((r.uniform(-0.07, 0.07), r.uniform(0.0, 0.07), r.uniform(0.20, 0.40) + (0.04 if upper else 0)))
        B.tube(name + f"_stem{k}", [base, base.lerp(tip, 0.52), tip], [0.013, 0.010, 0.006], 5, stem_mat)
        for li in range(2):
            leaf_at = base.lerp(tip, 0.35 + 0.22 * li)
            side = -1 if (k + li) % 2 else 1
            B.sphere_uv(name + f"_leaf{k}_{li}", leaf_at + Vector((side * 0.055, 0.012, 0.01)), (0.065, 0.022, 0.032), ivy_light if li else ivy_green, segments=8, rings=5)
        for pk in range(5):
            a = pk * math.tau / 5 + r.uniform(-0.1, 0.1)
            B.sphere_uv(name + f"_petal{k}_{pk}", tip + Vector((math.cos(a) * 0.07, 0.02, math.sin(a) * 0.065)), (0.056, 0.024, 0.05), blooms[k % len(blooms)], segments=8, rings=5)
        B.sphere_uv(name + f"_heart{k}", tip + Vector((0, 0.045, 0.006)), (0.038, 0.03, 0.038), flower_center, segments=8, rings=5)


# ===========================================================================
# 1. FIELD-STONE FOUNDATION
# ===========================================================================
B.set_collection("01_Foundation")
B.box("foundation_core", (0, 0, (-4.25 + 0.58) / 2), (6.96, 5.98, 4.83), stone, bevel=0.08, segments=2)
for course in range(2):
    zz, hh = 0.04 + course * 0.30, 0.32
    for side in (-1, 1):
        x = -3.55
        while x < 3.55:
            ww = rng.uniform(0.36, 0.64)
            if x + ww > 3.58:
                ww = 3.58 - x
            if ww < 0.12:
                break
            B.box(f"plinth_{course}_{side}_{x:.2f}", (x + ww / 2, side * 2.98 + rng.uniform(-0.025, 0.025), zz), (ww - 0.026, 0.25, hh + rng.uniform(-0.025, 0.025)), stone, bevel=0.045, segments=2, rot=(0, 0, rng.uniform(-0.012, 0.012)))
            x += ww
    for side in (-1, 1):
        y = -2.95 + (0.31 if course else 0.0)
        while y < 2.95:
            ww = rng.uniform(0.34, 0.62)
            if y + ww > 3.0:
                ww = 3.0 - y
            if ww < 0.12:
                break
            B.box(f"plinth_s_{course}_{side}_{y:.2f}", (side * 3.49 + rng.uniform(-0.025, 0.025), y + ww / 2, zz), (0.25, ww - 0.026, hh + rng.uniform(-0.025, 0.025)), stone, bevel=0.045, segments=2, rot=(0, 0, rng.uniform(-0.012, 0.012)))
            y += ww
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(2):
            B.box(f"quoin_{sx}_{sy}_{k}", (sx * (3.38 - k * 0.04), sy * (2.90 - k * 0.04), 0.19 + k * 0.30), (0.48, 0.46, 0.29), stone, bevel=0.065, segments=2)

# ===========================================================================
# 2. GROUND-FLOOR WALLS AND WINDOWS
# ===========================================================================
B.set_collection("02_Ground_Walls")
GF0, GF1 = 0.58, 3.15
front_y, back_y, side_x = 2.76, -2.76, 3.28
front_open = [(1.15, 2.30, 0.73, 2.86), (-2.55, -0.75, 1.24, 2.55)]
back_open = [(-1.95, -0.60, 1.30, 2.50), (0.95, 2.10, 1.45, 2.45)]
wall_x("gf_front", -3.40, 3.40, front_y, 0.24, GF0, GF1, front_open, plaster)
wall_x("gf_back", -3.40, 3.40, back_y, 0.24, GF0, GF1, back_open, plaster)
wall_y("gf_left", -2.88, 2.88, -side_x, 0.24, GF0, GF1, [(-0.75, 0.55, 1.35, 2.50)], plaster)
wall_y("gf_right", -2.88, 2.88, side_x, 0.24, GF0, GF1, [(-1.80, -0.50, 1.40, 2.45)], plaster)
window("y", front_y, -2.55, -0.75, 1.24, 2.55, +1, cols=3, rows=2, glass=glass_warm, name="gf_bay")
window("y", back_y, -1.95, -0.60, 1.30, 2.50, -1, cols=2, rows=2, glass=glass_warm, name="gf_back_a")
window("y", back_y, 0.95, 2.10, 1.45, 2.45, -1, cols=1, rows=2, glass=glass_warm, name="gf_back_b")
window("x", -side_x, -0.75, 0.55, 1.35, 2.50, -1, cols=2, rows=2, glass=glass_warm, name="gf_left")
window("x", side_x, -1.80, -0.50, 1.40, 2.45, +1, cols=2, rows=2, glass=glass_warm, name="gf_right")

# ===========================================================================
# 3. RUBY DOOR, THRESHOLD AND GABLED PORCH
# ===========================================================================
B.set_collection("03_Door_Porch")
B.box("door_case_l", (1.06, front_y + 0.055, 1.79), (0.16, 0.16, 2.28), oak, bevel=0.03, segments=2)
B.box("door_case_r", (2.39, front_y + 0.055, 1.79), (0.16, 0.16, 2.28), oak, bevel=0.03, segments=2)
B.box("door_case_top", (1.725, front_y + 0.07, 2.97), (1.68, 0.21, 0.20), oak, bevel=0.04, segments=2)
B.extrude_poly("door_pediment", [(-0.90, 0), (0.90, 0), (0.64, 0.22), (0, 0.38), (-0.64, 0.22)], 0.16, oak, origin=(1.725, front_y + 0.09, 3.07), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.025)
B.extrude_poly("door_pediment_inset", [(-0.60, 0), (0.60, 0), (0, 0.24)], 0.08, brass, origin=(1.725, front_y + 0.18, 3.10), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.015)
B.box("door_reveal_l", (1.205, front_y - 0.06, 1.79), (0.10, 0.26, 2.15), oak, bevel=0.018, segments=2)
B.box("door_reveal_r", (2.245, front_y - 0.06, 1.79), (0.10, 0.26, 2.15), oak, bevel=0.018, segments=2)
B.box("door_reveal_top", (1.725, front_y - 0.06, 2.82), (1.0, 0.26, 0.10), oak, bevel=0.018, segments=2)
B.box("door_transom", (1.725, front_y - 0.045, 2.72), (0.93, 0.04, 0.23), glass_upper, bevel=0.01)
for k in range(3):
    B.box(f"transom_bar{k}", (1.48 + k * 0.24, front_y + 0.0, 2.72), (0.045, 0.055, 0.25), oak, bevel=0.01)
B.box("transom_sill", (1.725, front_y + 0.01, 2.59), (1.0, 0.085, 0.065), oak, bevel=0.018)
door_bottom, door_top = 0.72, 2.585
plank_h, plank_w = door_top - door_bottom, 0.194
for k in range(5):
    px = 1.24 + k * (plank_w + 0.008)
    B.box(f"door_plank{k}", (px, front_y - 0.095, (door_bottom + door_top) / 2), (plank_w, 0.085, plank_h), ruby, bevel=0.018, segments=2)
    B.box(f"door_panel_up{k}", (px, front_y - 0.047, 1.94), (plank_w - 0.064, 0.035, 0.64), ruby, bevel=0.022, segments=2)
    B.box(f"door_panel_lo{k}", (px, front_y - 0.047, 1.10), (plank_w - 0.064, 0.035, 0.48), ruby, bevel=0.022, segments=2)
for hi, zz in enumerate((1.05, 2.28)):
    B.box(f"strap_hinge{hi}", (1.61, front_y - 0.006, zz), (0.86, 0.04, 0.075), iron, bevel=0.012)
    B.extrude_poly(f"hinge_spear{hi}", [(0, -0.065), (0.22, 0), (0, 0.065)], 0.045, iron, origin=(1.98, front_y - 0.006, zz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.01)
    for rv in range(5):
        B.sphere_uv(f"hinge_rivet{hi}_{rv}", (1.26 + rv * 0.16, front_y + 0.018, zz), (0.026, 0.02, 0.026), iron, segments=8, rings=5)
B.sphere_uv("door_knob_boss", (2.075, front_y - 0.02, 1.56), (0.085, 0.04, 0.085), brass, segments=16, rings=8)
B.ring_torus("door_knob_ring", (2.075, front_y + 0.045, 1.50), 0.085, 0.021, brass, segments=20, sides=8, axis="Y")
B.box("door_letter_slot", (1.725, front_y - 0.028, 1.55), (0.28, 0.035, 0.07), brass, bevel=0.018)
B.box("door_letter_inset", (1.725, front_y - 0.006, 1.55), (0.21, 0.02, 0.025), iron, bevel=0.006)
B.box("door_step_top", (1.725, front_y + 0.28, 0.605), (1.62, 0.60, 0.17), stone, bevel=0.055, segments=2)
B.box("door_step_lower", (1.725, front_y + 0.64, 0.455), (1.94, 0.58, 0.13), stone, bevel=0.055, segments=2)
B.box("door_step_foot", (1.725, front_y + 0.92, 0.035), (2.22, 0.50, 0.10), stone, bevel=0.045, segments=2)
for i, (px, py) in enumerate(((0.92, 3.94), (2.54, 3.94))):
    B.box(f"porch_post{i}", (px, py, 1.75), (0.17, 0.17, 2.78), oak, bevel=0.03, segments=2)
    B.box(f"porch_post_base{i}", (px, py, 0.22), (0.32, 0.32, 0.32), stone, bevel=0.055, segments=2)
    B.box(f"porch_post_capital{i}", (px, py, 3.03), (0.25, 0.24, 0.12), oak, bevel=0.025, segments=2)
    B.beam(f"porch_brace_l{i}", (px - 0.47, py, 2.68), (px - 0.08, py, 2.31), 0.10, 0.10, oak, bevel=0.022)
    B.beam(f"porch_brace_r{i}", (px + 0.47, py, 2.68), (px + 0.08, py, 2.31), 0.10, 0.10, oak, bevel=0.022)
B.box("porch_tie_beam", (1.73, 3.94, 3.10), (2.02, 0.19, 0.18), oak, bevel=0.03, segments=2)
B.box("porch_wall_plate", (1.73, 3.14, 3.18), (1.96, 0.14, 0.12), oak, bevel=0.025, segments=2)
B.beam("porch_kingpost", (1.73, 4.12, 3.15), (1.73, 4.12, 3.70), 0.13, 0.15, oak, bevel=0.024)
for i, (xx, eave_x) in enumerate(((1.33, 0.90), (2.13, 2.56))):
    B.beam(f"porch_rafter{i}", (xx, 3.08, 3.70 - abs(xx - 1.73) * 0.70), (eave_x, 4.20, 2.95), 0.12, 0.15, oak, bevel=0.022)
for yy in (3.08, 4.20):
    B.box(f"porch_barge_{yy}", (1.725, yy, 3.35), (2.02, 0.10, 0.15), oak, bevel=0.025)
    for s in (-1, 1):
        B.beam(f"porch_barge_slant_{yy}_{s}", (1.725, yy, 3.70), (1.725 + s * 0.93, yy, 2.95), 0.13, 0.11, oak, bevel=0.025)
    B.box(f"porch_barge_finial_{yy}", (1.725, yy, 3.75), (0.20, 0.15, 0.24), oak, bevel=0.04, rot=(0, PI / 4, 0))
shingle_plane("porch_roof_r", (2.56, 3.63, 2.94), (0, 1, 0), (-0.80, 0, 0.60), 1.12, 1.01, 0.25, 0.27, 0.34, [slate_a, slate_b, slate_moss], 401)
shingle_plane("porch_roof_l", (0.90, 3.63, 2.94), (0, -1, 0), (0.80, 0, 0.60), 1.12, 1.01, 0.25, 0.27, 0.34, [slate_a, slate_b, slate_moss], 402)
B.extrude_poly("porch_gable_triangle", [(-0.83, 0), (0.83, 0), (0, 0.57)], 0.12, oak, origin=(1.725, 4.085, 3.07), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.02)
B.box("house_plaque", (1.73, 4.065, 3.08), (1.34, 0.075, 0.31), oak, bevel=0.035, segments=2)
B.text_mesh("house_plaque_text", "Hearthglow", (1.73, 4.115, 3.075), (PI / 2, 0, PI), 0.205, brass, font_path=r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf", extrude=0.018, bevel=0.006)

# ===========================================================================
# 4. JETTY AND UPPER STOREY (half-timber framing on all four faces)
# ===========================================================================
B.set_collection("04_Upper_Storey")
UF0, UF1 = 3.15, 5.55
ux, uyf, uyb = 3.52, 3.10, -2.90
B.box("jetty_floor_deck", (0, 0.07, 3.145), (7.16, 6.16, 0.22), oak, bevel=0.035, segments=2)
B.box("bressummer_front", (0, 3.135, 3.14), (7.25, 0.20, 0.27), oak, bevel=0.035, segments=2)
for sx in (-1, 1):
    B.box(f"bressummer_side{sx}", (sx * 3.55, 0.1, 3.14), (0.20, 6.14, 0.27), oak, bevel=0.035, segments=2)
for k in range(9):
    B.box(f"jetty_joist_end{k}", (-3.35 + k * 0.838, 3.19, 3.16), (0.12, 0.28, 0.17), oak, bevel=0.025)
for k in range(5):
    xx = -3.2 + k * 1.6
    B.beam(f"jetty_corbel{k}", (xx, 2.83, 2.90), (xx, 3.23, 3.18), 0.16, 0.17, oak, bevel=0.028)
    B.box(f"jetty_corbel_cap{k}", (xx, 3.22, 3.11), (0.24, 0.12, 0.16), oak, bevel=0.025)
for s in (-1, 1):
    for yy in (-2.15, -0.65, 0.85, 2.25):
        B.beam(f"jetty_side_corbel{s}_{yy}", (s * 3.34, yy, 2.90), (s * 3.69, yy, 3.18), 0.16, 0.17, oak, bevel=0.028)
upper_front_open = [(0.55, 1.85, 4.00, 5.06), (2.20, 2.92, 4.06, 5.02)]
upper_back_open = [(-2.35, -1.15, 4.00, 5.06), (1.05, 2.20, 4.00, 5.06)]
wall_x("uf_front", -ux, ux, uyf, 0.23, UF0, UF1, upper_front_open, plaster)
wall_x("uf_back", -ux, ux, uyb, 0.23, UF0, UF1, upper_back_open, plaster)
wall_y("uf_left", -2.87, 2.87, -ux, 0.23, UF0, UF1, [(-0.55, 0.77, 4.03, 5.06)], plaster)
wall_y("uf_right", -2.87, 2.87, ux, 0.23, UF0, UF1, [(-1.35, -0.03, 4.03, 5.06)], plaster)
window("y", uyf, 0.55, 1.85, 4.00, 5.06, +1, cols=2, rows=2, glass=glass_upper, name="uf_front_a", upper=True)
window("y", uyf, 2.20, 2.92, 4.06, 5.02, +1, cols=1, rows=2, glass=glass_upper, name="uf_front_b", upper=True)
window("y", uyb, -2.35, -1.15, 4.00, 5.06, -1, cols=2, rows=2, glass=glass_warm, name="uf_back_a", upper=True)
window("y", uyb, 1.05, 2.20, 4.00, 5.06, -1, cols=2, rows=2, glass=glass_warm, name="uf_back_b", upper=True)
window("x", -ux, -0.55, 0.77, 4.03, 5.06, -1, cols=2, rows=2, glass=glass_upper, name="uf_left_w", upper=True)
window("x", ux, -1.35, -0.03, 4.03, 5.06, +1, cols=2, rows=2, glass=glass_upper, name="uf_right_w", upper=True)
for sx in (-1, 1):
    B.box(f"uf_post_corner{sx}", (sx * 3.39, 3.16, 4.35), (0.20, 0.13, 2.34), oak, bevel=0.026, segments=2)
for zz, hh in ((3.29, 0.22), (5.44, 0.23), (4.47, 0.14)):
    B.box(f"uf_front_rail_{zz}", (0, 3.165, zz), (6.82, 0.13, hh), oak, bevel=0.026, segments=2)
    B.box(f"uf_back_rail_{zz}", (0, uyb - 0.025, zz), (6.82, 0.125, hh), oak, bevel=0.025, segments=2)
for xx in (-0.07, 0.36, 1.97, 3.08):
    B.box(f"uf_front_stud_{xx}", (xx, 3.17, 4.4), (0.17, 0.135, 2.08), oak, bevel=0.024, segments=2)
for xx in (-0.2, 0.45, 2.68, 3.05):
    B.box(f"uf_back_stud_{xx}", (xx, uyb - 0.03, 4.4), (0.16, 0.12, 2.06), oak, bevel=0.022)
for sx in (-1, 1):
    B.beam(f"uf_front_brace{sx}", (sx * 3.24, 3.18, 3.50), (sx * 2.18, 3.18, 4.44), 0.12, 0.12, oak, bevel=0.022)
    B.beam(f"uf_front_brace_hi{sx}", (sx * 3.24, 3.18, 5.31), (sx * 2.20, 3.18, 4.48), 0.11, 0.12, oak, bevel=0.022)
    B.box(f"uf_back_post{sx}", (sx * 3.39, uyb - 0.02, 4.35), (0.20, 0.13, 2.34), oak, bevel=0.026, segments=2)
    B.beam(f"uf_back_brace{sx}", (sx * 3.22, uyb - 0.06, 3.55), (sx * 2.42, uyb - 0.06, 4.4), 0.11, 0.11, oak, bevel=0.022)
    for zz in (3.44, 5.16):
        for k in range(3):
            B.sphere_uv(f"peg_front_{sx}_{zz}_{k}", (sx * (3.30 + k * 0.09), 3.235, zz - k * 0.09), (0.035, 0.03, 0.035), oak, segments=8, rings=5)
    xx, outward = sx * (ux + 0.01), sx * 0.065
    for yy in (-2.82, 2.82, -1.78, 1.5):
        B.box(f"uf_side_stud_{sx}_{yy}", (xx + outward, yy, 4.35), (0.13, 0.18, 2.30), oak, bevel=0.024, segments=2)
    for zz, hh in ((3.29, 0.22), (5.44, 0.23), (4.48, 0.14)):
        B.box(f"uf_side_rail_{sx}_{zz}", (xx + outward, 0, zz), (0.13, 5.72, hh), oak, bevel=0.024, segments=2)
    B.beam(f"uf_side_brace_a{sx}", (xx + outward, -2.72, 3.55), (xx + outward, -1.88, 4.42), 0.11, 0.12, oak, bevel=0.022)
    B.beam(f"uf_side_brace_b{sx}", (xx + outward, 2.74, 5.28), (xx + outward, 1.62, 4.55), 0.11, 0.12, oak, bevel=0.022)
for sx in (-1, 1):
    B.box(f"gf_post_front{sx}", (sx * 3.19, front_y + 0.02, 1.86), (0.19, 0.14, 2.50), oak, bevel=0.025, segments=2)
    B.box(f"gf_post_back{sx}", (sx * 3.19, back_y - 0.02, 1.86), (0.19, 0.14, 2.50), oak, bevel=0.025, segments=2)
    B.beam(f"gf_front_brace{sx}", (sx * 3.06, front_y + 0.08, 2.40), (sx * 2.74, front_y + 0.08, 2.99), 0.12, 0.11, oak, bevel=0.022)
    B.beam(f"gf_side_brace{sx}", (sx * side_x, 2.58, 2.42), (sx * side_x, 1.55, 3.02), 0.11, 0.11, oak, bevel=0.022)
for sy in (-1, 1):
    B.box(f"gf_rail_front_{sy}", (0, sy * 2.78, 2.90), (6.6, 0.13, 0.17), oak, bevel=0.025, segments=2)
    B.box(f"gf_rail_bottom_{sy}", (0, sy * 2.79, 0.68), (6.6, 0.13, 0.18), oak, bevel=0.025, segments=2)
for sx in (-1, 1):
    B.box(f"gf_side_rail_top{sx}", (sx * side_x, 0, 2.90), (0.13, 5.58, 0.17), oak, bevel=0.025, segments=2)
    B.box(f"gf_side_rail_bottom{sx}", (sx * side_x, 0, 0.68), (0.13, 5.58, 0.18), oak, bevel=0.025, segments=2)

# ===========================================================================
# 5. GABLES, MAIN ROOF, DORMER
# ===========================================================================
B.set_collection("05_Roof")
for sx in (-1, 1):
    B.extrude_poly(f"gable_triangle{sx}", [(0, 0), (6.10, 0), (3.05, 2.96)], 0.24, plaster, origin=(sx * 3.40, 3.05, 5.55), U=(0, -1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
    xo = sx * 3.55
    B.box(f"gable_collar{sx}", (xo, 0, 6.36), (0.13, 4.6, 0.19), oak, bevel=0.025, segments=2)
    B.box(f"gable_king{sx}", (xo, 0, 6.84), (0.13, 0.19, 1.55), oak, bevel=0.025, segments=2)
    for s in (-1, 1):
        B.beam(f"gable_brace{sx}_{s}", (xo, s * 2.25, 5.63), (xo, s * 0.10, 6.33), 0.13, 0.15, oak, bevel=0.025)
        B.beam(f"gable_brace_low{sx}_{s}", (xo, s * 2.85, 5.74), (xo, s * 1.35, 6.33), 0.11, 0.13, oak, bevel=0.022)
    B.ring_torus(f"oculus_frame{sx}", (xo, 0, 6.80), 0.43, 0.075, oak, segments=24, sides=8, axis="X")
    disc = [(0.37 * math.cos(a), 0.37 * math.sin(a)) for a in [i * math.tau / 24 for i in range(24)]]
    B.extrude_poly(f"oculus_glass{sx}", disc, 0.045, glass_dark, origin=(xo + sx * 0.015, 0, 6.80), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0))
    B.box(f"oculus_mull_v{sx}", (xo + sx * 0.055, 0, 6.80), (0.075, 0.06, 0.76), oak, bevel=0.012)
    B.box(f"oculus_mull_h{sx}", (xo + sx * 0.055, 0, 6.80), (0.075, 0.76, 0.06), oak, bevel=0.012)
    for s in (-1, 1):
        B.beam(f"bargeboard{sx}_{s}", (sx * 4.27, s * 4.18, 5.48), (sx * 4.27, 0, 8.58), 0.14, 0.27, oak, bevel=0.03)
        B.box(f"barge_pendant{sx}_{s}", (sx * 4.27, s * 4.18, 5.34), (0.12, 0.26, 0.26), oak, bevel=0.06, rot=(PI / 4, 0, 0))
for s in (-1, 1):
    B.box(f"roof_deck{s}", (0, s * 2.075 - s * 0.085, 6.965 - 0.115), (8.50, 0.20, 5.10), oak, rot=(s * 0.953, 0, 0), bevel=0.025)
    B.box(f"fascia{s}", (0, s * 4.18, 5.48), (8.58, 0.10, 0.23), oak, bevel=0.026)
    B.box(f"gutter_bracket_rail{s}", (0, s * 4.10, 5.53), (8.45, 0.11, 0.10), oak, bevel=0.02)
    for k in range(13):
        xx = -4.05 + k * 0.675
        B.beam(f"rafter{s}_{k}", (xx, s * 2.70, 5.73 + 0.70 * 1.45), (xx, s * 4.13, 5.66), 0.11, 0.16, oak, bevel=0.022)
B.box("ridge_beam", (0, 0, 8.40), (8.6, 0.22, 0.22), oak, bevel=0.035, segments=2)
for sx in (-1, 1):
    B.extrude_poly(f"ridge_finial{sx}", [(0, 0), (0.14, 0.25), (0.06, 0.46), (0.20, 0.70), (0.045, 0.62), (0, 0.86), (-0.045, 0.62), (-0.20, 0.70), (-0.06, 0.46), (-0.14, 0.25)], 0.16, oak, origin=(sx * 4.26, 0, 8.50), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.025)
ridge_profile = [(-math.cos(a) * 0.19, 8.56 + math.sin(a) * 0.19) for a in [PI * i / 10 for i in range(11)]]
ridge_profile = ridge_profile + [(0.15, 8.47), (-0.15, 8.47)]
for k in range(12):
    x0 = -4.30 + k * 0.718
    B.extrude_profile_x(f"ridge_cap{k}", [(y, z + (0.012 if k % 2 else 0)) for y, z in ridge_profile], x0 - 0.01, x0 + 0.66, slate_moss, bevel=0.022)
shingle_plane("main_roof_front", (0, 4.16, 5.55), (1, 0, 0), (0, -0.815, 0.58), 8.52, 5.12, 0.42, 0.44, 0.52, [slate_a, slate_b, slate_moss], 501)
shingle_plane("main_roof_back", (0, -4.16, 5.55), (1, 0, 0), (0, 0.815, 0.58), 8.52, 5.12, 0.42, 0.44, 0.52, [slate_a, slate_b, slate_moss], 502)
B.box("ridge_vent_back", (2.4, 0.02, 8.54), (0.62, 0.42, 0.28), oak, bevel=0.04, segments=2)
for k in range(5):
    B.box(f"ridge_vent_louver{k}", (2.4, 0.24, 8.45 + k * 0.045), (0.52, 0.06, 0.035), slate_a, rot=(0.5, 0, 0), bevel=0.008)
# Dormer with its own window, roof fields and flower box
DX0, DX1, DYC, DZ0, DZ1 = -2.25, -0.35, 3.40, 5.32, 7.08
wall_x("dormer_front", DX0, DX1, DYC, 0.19, DZ0, DZ1, [(-1.68, -0.82, 5.95, 7.0)], plaster)
window("y", DYC, -1.68, -0.82, 5.95, 7.00, +1, cols=2, rows=2, glass=glass_upper, name="dormer_win", upper=True)
for s, xx in ((0, DX0 + 0.05), (1, DX1 - 0.05)):
    B.extrude_poly(f"dormer_cheek{s}", [(0, 0), (0.9, 0), (0.14, 1.28)], 0.18, plaster, origin=(xx, 2.62, 6.12), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
for xx in (DX0 + 0.06, DX1 - 0.06):
    B.box(f"dormer_post_{xx}", (xx, 3.48, 6.22), (0.15, 0.12, 1.72), oak, bevel=0.024, segments=2)
B.box("dormer_front_plate", (-1.30, 3.50, 7.06), (2.0, 0.13, 0.17), oak, bevel=0.024, segments=2)
shingle_plane("dormer_roof_r", (-0.22, 3.16, 7.12), (0, 1, 0), (-0.805, 0, 0.594), 1.34, 1.17, 0.27, 0.26, 0.34, [slate_a, slate_b, slate_moss], 601)
shingle_plane("dormer_roof_l", (-2.38, 3.16, 7.12), (0, -1, 0), (0.805, 0, 0.594), 1.34, 1.17, 0.27, 0.26, 0.34, [slate_a, slate_b, slate_moss], 602)
for yy in (3.77, 2.63):
    B.box(f"dormer_barge_tie{yy}", (-1.30, yy, 7.60), (2.36, 0.09, 0.14), oak, bevel=0.024)
    for s in (-1, 1):
        B.beam(f"dormer_barge{yy}_{s}", (-1.30, yy, 7.99), (-1.30 + s * 1.16, yy, 7.15), 0.12, 0.11, oak, bevel=0.025)
    B.box(f"dormer_finial{yy}", (-1.30, yy, 8.04), (0.18, 0.15, 0.28), oak, bevel=0.04, rot=(0, PI / 4, 0))
B.box("dormer_collar", (-1.30, 3.54, 7.10), (1.95, 0.13, 0.14), oak, bevel=0.022)
flowerbox("dormer_flowerbox", -1.25, DYC + 0.10, 5.78, 1.05, 781, upper=True)
flowerbox("front_flowerbox", 1.2, uyf + 0.11, 3.71, 1.48, 782, upper=True)

# ===========================================================================
# 6. COURSED STONE CHIMNEY
# ===========================================================================
B.set_collection("06_Chimney")
cx, cy = 2.52, -0.62
B.box("chimney_core", (cx, cy, 7.25), (0.78, 0.72, 4.25), stone, bevel=0.04)
for cidx in range(13):
    zc, ww, dd = 5.05 + (cidx + 0.5) * 0.34, 0.98 - max(0, cidx - 5) * 0.022, 0.90 - max(0, cidx - 5) * 0.018
    for sy in (-1, 1):
        if cidx % 2 == 0:
            B.box(f"chimney_fb_{cidx}_{sy}_a", (cx - ww * 0.21, cy + sy * dd * 0.415, zc), (ww * 0.46, 0.17, 0.318), stone, bevel=0.035, segments=2)
            B.box(f"chimney_fb_{cidx}_{sy}_b", (cx + ww * 0.22, cy + sy * dd * 0.415, zc), (ww * 0.50, 0.17, 0.318), stone, bevel=0.035, segments=2)
        else:
            B.box(f"chimney_fb_mid_{cidx}_{sy}", (cx, cy + sy * dd * 0.415, zc), (ww - 0.02, 0.17, 0.318), stone, bevel=0.04, segments=2)
    for sx in (-1, 1):
        B.box(f"chimney_side_{cidx}_{sx}", (cx + sx * ww * 0.415, cy, zc), (0.17, dd - 0.10, 0.318), stone, bevel=0.035, segments=2)
B.box("chimney_corbel_a", (cx, cy, 9.49), (0.98, 0.92, 0.16), stone, bevel=0.045, segments=2)
B.box("chimney_corbel_b", (cx, cy, 9.62), (1.12, 1.04, 0.13), stone, bevel=0.04, segments=2)
B.box("chimney_cap", (cx, cy, 9.755), (1.20, 1.10, 0.14), stone, bevel=0.05, segments=2)
for i, dy in enumerate((-0.22, 0.22)):
    px, py, pz = cx + (0.12 if i == 0 else -0.10), cy + dy, 9.83
    B.lathe(f"chimney_pot{i}", [(0.115, 0), (0.14, 0.05), (0.14, 0.10), (0.115, 0.16), (0.11, 0.38), (0.14, 0.46), (0.16, 0.50), (0.12, 0.50)], 18, terracotta, center=(px, py, pz))
    B.lathe(f"chimney_pot_inner{i}", [(0.0, 0.50), (0.108, 0.50), (0.05, 0.495)], 18, glass_dark, center=(px, py, pz))

# ===========================================================================
# 7. COPPER GUTTERS, DOWNSPOUT AND WATER BUTT
# ===========================================================================
B.set_collection("07_Gutters_Water")
gutter_profile = [(-0.125, 0.035), (-0.085, -0.075), (0.0, -0.125), (0.085, -0.075), (0.125, 0.035), (0.098, 0.035), (0.060, -0.053), (0.0, -0.083), (-0.060, -0.053), (-0.098, 0.035)]
for s in (-1, 1):
    B.extrude_profile_x(f"copper_gutter{s}", [(s * 4.23 + y, 5.49 + z) for y, z in gutter_profile], -4.23, 4.23, copper, bevel=0.008)
    for k in range(9):
        xx = -3.95 + k * 0.98
        B.beam(f"gutter_hanger{s}_{k}", (xx, s * 4.17, 5.63), (xx, s * 4.39, 5.41), 0.04, 0.075, iron, bevel=0.01)
sp_x, sp_y = -4.02, 4.25
sp_pts = [(sp_x, sp_y, 5.39), (sp_x, sp_y + 0.02, 4.9), (sp_x - 0.10, sp_y + 0.04, 4.18), (sp_x - 0.25, sp_y - 0.22, 3.55), (sp_x - 0.29, sp_y - 0.72, 2.45), (sp_x - 0.30, sp_y - 1.02, 2.12), (sp_x - 0.30, sp_y - 1.12, 1.86)]
B.tube("copper_downspout", sp_pts, 0.058, 10, copper)
for i in range(4):
    px, py, pz = sp_pts[1 + i]
    B.ring_torus(f"downspout_strap{i}", (px - 0.005, py, pz - 0.13), 0.065, 0.018, iron, segments=14, sides=6)
B.lathe("water_butt_body", [(0.30, 0.0), (0.35, 0.10), (0.39, 0.46), (0.37, 0.86), (0.31, 1.10), (0.30, 1.14)], 20, oak, center=(-3.86, 3.20, 0.0))
for zz, rr in ((0.22, 0.352), (0.56, 0.388), (0.96, 0.348)):
    B.ring_torus(f"water_butt_hoop_{zz}", (-3.86, 3.20, zz), rr, 0.032, iron, segments=28, sides=8)
B.lathe("water_butt_lid", [(0.0, 1.145), (0.30, 1.145), (0.33, 1.19), (0.31, 1.23), (0.12, 1.25), (0.0, 1.25)], 24, oak, center=(-3.86, 3.20, 0.0))
for k in range(16):
    a = k * math.tau / 16
    B.box(f"butt_stave{k}", (-3.86 + math.cos(a) * 0.365, 3.20 + math.sin(a) * 0.365, 0.57), (0.028, 0.028, 0.98), oak, rot=(0, 0, a), bevel=0.01)

# ===========================================================================
# 8. FLOWER BOXES, HANGING LANTERN, IVY
# ===========================================================================
B.set_collection("08_Dressing_Organic")
flowerbox("ground_bay_flowerbox", -1.65, front_y + 0.20, 1.03, 1.70, 783)
lx, ly, lz = 3.03, 3.72, 2.43
B.beam("lantern_bracket_arm", (2.72, 3.15, 2.55), (3.03, 3.72, 2.66), 0.045, 0.055, iron, bevel=0.012)
B.tube("lantern_bracket_scroll", [(2.76, 3.17, 2.30), (2.82, 3.29, 2.18), (2.94, 3.49, 2.24), (2.99, 3.56, 2.40), (2.92, 3.54, 2.54), (2.82, 3.42, 2.51), (2.82, 3.32, 2.40)], 0.025, 7, iron)
B.tube("lantern_chain", [(lx, ly, 2.64), (lx, ly, 2.48)], 0.022, 6, iron)
B.lathe("lantern_cap", [(0.40, 0.0), (0.32, 0.10), (0.12, 0.19), (0.06, 0.28), (0.03, 0.36)], 12, iron, center=(lx, ly, lz + 0.20), smooth=False)
B.lathe("lantern_glow", [(0.17, 0.02), (0.27, 0.07), (0.27, 0.39), (0.17, 0.44)], 6, lantern_glass, center=(lx, ly, lz - 0.22), smooth=False)
B.lathe("lantern_base", [(0.02, 0.0), (0.25, 0.04), (0.28, 0.10), (0.24, 0.14)], 6, iron, center=(lx, ly, lz - 0.38), smooth=False)
for k in range(6):
    a = k * math.tau / 6
    B.beam(f"lantern_bar{k}", (lx + math.cos(a) * 0.26, ly + math.sin(a) * 0.26, lz - 0.40), (lx + math.cos(a) * 0.26, ly + math.sin(a) * 0.26, lz + 0.32), 0.028, 0.028, iron, bevel=0.008)
ivy_main = [(-3.22, 2.89, 0.45), (-3.36, 2.91, 1.2), (-3.20, 2.93, 1.95), (-3.44, 3.19, 2.72), (-3.55, 3.21, 3.45), (-3.42, 3.19, 4.12), (-3.57, 3.21, 4.82), (-3.46, 3.17, 5.42), (-3.62, 3.00, 5.95), (-3.64, 2.55, 6.35)]
B.tube("ivy_main_stem", ivy_main, [0.050, 0.044, 0.040, 0.035, 0.031, 0.028, 0.025, 0.021, 0.018, 0.012], 7, stem_mat)
branches = [
    [(-3.34, 2.92, 1.5), (-2.95, 2.95, 1.82), (-2.67, 2.92, 2.20), (-2.50, 2.92, 2.58)],
    [(-3.36, 3.20, 3.05), (-3.00, 3.21, 3.22), (-2.82, 3.19, 3.56), (-2.56, 3.19, 3.82)],
    [(-3.52, 3.20, 4.25), (-3.88, 3.12, 4.56), (-4.02, 2.92, 4.92)],
    [(-3.46, 3.18, 5.12), (-3.05, 3.18, 5.26), (-2.82, 3.15, 5.50)],
    [(-3.62, 3.01, 5.85), (-3.89, 2.76, 6.06)],
]
leaf_pts = []
for bi, br in enumerate(branches):
    B.tube(f"ivy_branch{bi}", br, [0.028, 0.023, 0.018, 0.011], 6, stem_mat)
    for j in range(5):
        t = (j + 0.6) / 5.2
        k = min(len(br) - 2, int(t * (len(br) - 1)))
        leaf_pts.append((Vector(br[k]).lerp(Vector(br[k + 1]), t * (len(br) - 1) - k), bi, j))
for j, p in enumerate(ivy_main[1:]):
    for s in (-1, 1):
        leaf_pts.append((Vector(p) + Vector((s * 0.09, 0.02, 0.05)), 9, j))
lr = random.Random(792)
for n, (p, bi, j) in enumerate(leaf_pts):
    sx, sz = lr.choice([-1, 1]), lr.choice([-1, 1])
    pts = [(-0.105, 0.0), (-0.05, 0.055), (0.0, 0.125), (0.055, 0.07), (0.11, 0.0), (0.04, -0.055), (0.0, -0.03), (-0.065, -0.06)]
    B.extrude_poly(f"ivy_leaf{n}", pts, 0.018, ivy_green if (n + bi) % 3 else ivy_light, origin=(p.x, p.y + 0.04, p.z), U=(0.78 * sx, 0.25, -0.52 * sz), V=(-0.34 * sx, 0.1, 0.86 * sz), N=(0.15, 1.0, 0.1), bevel=0.006)
# irregular paving slabs from the porch step
B.set_collection("09_Paving")
for i, (px, py, ww, dd, aa) in enumerate([(1.72, 4.36, 0.68, 0.48, 0.04), (2.42, 4.58, 0.45, 0.38, -0.12), (1.12, 4.66, 0.42, 0.35, 0.25), (1.86, 4.96, 0.55, 0.38, 0.08), (2.38, 5.23, 0.44, 0.34, -0.25), (1.32, 5.33, 0.46, 0.34, 0.18)]):
    pts = [(-ww * 0.46, -dd * 0.36), (-ww * 0.13, -dd * 0.52), (ww * 0.36, -dd * 0.40), (ww * 0.51, dd * 0.06), (ww * 0.24, dd * 0.48), (-ww * 0.23, dd * 0.43), (-ww * 0.52, dd * 0.1)]
    B.extrude_poly(f"paving_slab{i}", pts, 0.07, stone, origin=(px, py, 0.035), U=(math.cos(aa), math.sin(aa), 0), V=(-math.sin(aa), math.cos(aa), 0), N=(0, 0, 1), bevel=0.025)

# ===========================================================================
# 9. SAVE SOURCE, EXPORT GLB, RENDER REVIEW PLATES
# ===========================================================================
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)
B.stage_and_render(NAME, [
    {"name": "hero", "pos": (11.8, 16.2, 8.0), "target": (0, 0.6, 4.25), "lens": 43, "samples": 40},
    {"name": "front_detail", "pos": (5.2, 11.6, 4.2), "target": (0.45, 1.7, 3.55), "lens": 48, "samples": 40},
    {"name": "side_craft", "pos": (-13.0, 6.5, 6.0), "target": (-0.5, 0.1, 4.15), "lens": 46, "samples": 36},
], ground_color=(0.18, 0.25, 0.12), sky=(0.38, 0.48, 0.65), exposure=0.15)
