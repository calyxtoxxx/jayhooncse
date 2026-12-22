"""ATLAS Phase 2: Phase2_CandyClocktower - the Candy Kingdom town hall & clock tower.

Run: blender.exe -b -P atlas/benchmark/phase2/scripts/candy_clocktower.py
X horizontal, +Y front (glTF -Z), Z up, ground centre origin. Units metres.
"""
from __future__ import annotations
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent))
import bpy
from mathutils import Vector
import atlas_bench as B
from candy_landmark_lib import *

NAME = "Phase2_CandyClocktower"
ROOT = B.reset(NAME, seed=4507)
bp, fl = B.pbr, B.flat
RR = random.Random(4571)
TAU = math.tau

# Budget guards: cap tessellation on tiny, distant ornament; major silhouettes
# stay smooth and every element remains modelled, UV-mapped geometry.
_lathe0, _tube0, _sphere0, _ring0 = B.lathe, B.tube, B.sphere_uv, B.ring_torus
B.lathe = lambda name, profile, segments, mat, *a, **k: _lathe0(name, profile, min(segments, 48), mat, *a, **k)
B.tube = lambda name, points, radii, sides, mat, *a, **k: _tube0(name, points, radii, min(sides, 7), mat, *a, **k)
B.sphere_uv = lambda name, center, scale, mat, segments=24, rings=14, *a, **k: _sphere0(name, center, scale, mat, segments=min(segments, 14), rings=min(rings, 8), *a, **k)
B.ring_torus = lambda name, center, major, minor, mat, segments=32, sides=10, *a, **k: _ring0(name, center, major, minor, mat, segments=min(segments, 44), sides=min(sides, 7), *a, **k)

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
wafer = bp("bench_p2ct_wafer", "candy", "wafer_biscuit", rough=0.70, normal_strength=1.1, uv_tile=1.7)
cocoa = bp("bench_p2ct_cocoa", "candy", "cocoa_biscuit", rough=0.70, normal_strength=1.0, uv_tile=1.4)
choco = bp("bench_p2ct_chocolate", "candy", "chocolate_wood", rough=0.48, normal_strength=0.85, uv_tile=1.2)
cream = bp("bench_p2ct_frosting_cream", "candy", "frosting_cream", rough=0.42, normal_strength=0.5, uv_tile=1.2)
rose = bp("bench_p2ct_frosting_rose", "candy", "frosting_rose", rough=0.42, normal_strength=0.5, uv_tile=1.2)
mint = bp("bench_p2ct_frosting_mint", "candy", "frosting_mint", rough=0.42, normal_strength=0.5, uv_tile=1.2)
lilac = bp("bench_p2ct_frosting_lilac", "candy", "frosting_lilac", rough=0.42, normal_strength=0.5, uv_tile=1.2)
marble = bp("bench_p2ct_sugar_marble", TEXFOLDER, "sugar_marble", rough=0.28, normal_strength=0.55, uv_tile=1.1)

gold = fl("bench_p2ct_gold", (0.90, 0.61, 0.20), rough=0.22, metal=0.86)
brass = fl("bench_p2ct_brass", (0.76, 0.50, 0.19), rough=0.28, metal=0.84)
copper = fl("bench_p2ct_copper", (0.82, 0.37, 0.17), rough=0.28, metal=0.82)
porcelain = fl("bench_p2ct_porcelain", (0.97, 0.93, 0.86), rough=0.2, coat=0.55)
truffle = fl("bench_p2ct_dial_truffle", (0.070, 0.026, 0.022), rough=0.28, coat=0.55)
pepper_red = fl("bench_p2ct_peppermint_red", (0.76, 0.035, 0.075), rough=0.25, coat=0.5)
pepper_mint = fl("bench_p2ct_peppermint_mint", (0.16, 0.62, 0.48), rough=0.25, coat=0.5)
pepper_cream = fl("bench_p2ct_peppermint_cream", (0.98, 0.93, 0.85), rough=0.32, coat=0.3)
cherry = fl("bench_p2ct_cherry_glaze", (0.62, 0.025, 0.055), rough=0.10, coat=0.95)
berry = fl("bench_p2ct_berry_glaze", (0.78, 0.07, 0.24), rough=0.14, coat=0.85)
lemon = fl("bench_p2ct_lemon_glaze", (0.98, 0.72, 0.12), rough=0.14, coat=0.85)
mint_glaze = fl("bench_p2ct_mint_glaze", (0.18, 0.74, 0.52), rough=0.14, coat=0.85)
orange = fl("bench_p2ct_orange_glaze", (0.98, 0.40, 0.09), rough=0.14, coat=0.85)
glass_honey = fl("bench_p2ct_window_honey", (1.0, 0.72, 0.36), rough=0.16, emit_color=(1.0, 0.47, 0.15), emit_strength=1.05)
glass_rose = fl("bench_p2ct_window_rose", (1.0, 0.48, 0.58), rough=0.16, emit_color=(1.0, 0.25, 0.36), emit_strength=0.9)
glass_mint = fl("bench_p2ct_window_mint", (0.52, 0.94, 0.80), rough=0.16, emit_color=(0.26, 0.85, 0.62), emit_strength=0.7)
glass_opal = fl("bench_p2ct_window_opal", (0.86, 0.80, 1.0), rough=0.16, emit_color=(0.62, 0.46, 1.0), emit_strength=0.75)
belfry_glass = fl("bench_p2ct_belfry_glass", (1.0, 0.82, 0.56), rough=0.12, alpha=0.26, double_sided=True, emit_color=(1.0, 0.56, 0.24), emit_strength=0.45)
lantern_honey = fl("bench_p2ct_lantern_honey", (1.0, 0.74, 0.36), rough=0.18, emit_color=(1.0, 0.50, 0.16), emit_strength=1.35)
lantern_rose = fl("bench_p2ct_lantern_rose", (1.0, 0.55, 0.62), rough=0.18, emit_color=(1.0, 0.26, 0.34), emit_strength=1.2)
cloth_rose = fl("bench_p2ct_banner_rose", (0.80, 0.10, 0.22), rough=0.58, double_sided=True)
cloth_mint = fl("bench_p2ct_banner_mint", (0.10, 0.52, 0.42), rough=0.58, double_sided=True)
cloth_gold = fl("bench_p2ct_banner_gold", (0.95, 0.66, 0.20), rough=0.45, double_sided=True)
awning_red = fl("bench_p2ct_awning_red", (0.78, 0.075, 0.13), rough=0.50, double_sided=True)
awning_cream = fl("bench_p2ct_awning_cream", (0.98, 0.92, 0.81), rough=0.50, double_sided=True)
awning_mint = fl("bench_p2ct_awning_mint", (0.16, 0.55, 0.46), rough=0.50, double_sided=True)
awning_lilac = fl("bench_p2ct_awning_lilac", (0.58, 0.38, 0.72), rough=0.50, double_sided=True)
star_glow = fl("bench_p2ct_star_orb", (0.86, 0.20, 0.18), rough=0.12, coat=1.0, emit_color=(1.0, 0.22, 0.10), emit_strength=0.8)

# ===========================================================================
# reusable architectural ornament
# ===========================================================================
def civic_column(name, x, y, z0, z1, r, shaft_mat=marble, flutes=18, acc=gold):
    B.lathe(name + "_square_foot", [(0.0, 0.0), (r * 1.54, 0.0), (r * 1.54, 0.10), (r * 1.46, 0.14), (0.0, 0.14)], 4, cream, center=(x, y, z0), start_angle=PI / 4, smooth=False)
    B.lathe(name + "_base", [(0.0, 0.14), (r * 1.38, 0.14), (r * 1.42, 0.19), (r * 1.30, 0.24), (r * 1.06, 0.26), (r * 1.10, 0.31), (r * 0.98, 0.37), (0.0, 0.37)], 28, cream if shaft_mat is not marble else porcelain, center=(x, y, z0), smooth=True)
    B.ring_torus(name + "_base_ring", (x, y, z0 + 0.275), r * 1.155, 0.032, acc, segments=28, sides=8)
    zz0 = z0 + 0.37
    zz1 = z1 - 0.34
    n = 9
    prof = [(r * (0.965 + 0.04 * math.sin(PI * i / (n - 1))), zz0 + (zz1 - zz0) * i / (n - 1)) for i in range(n)]
    B.lathe(name + "_fluted_shaft", prof, 36, shaft_mat, center=(x, y, 0), smooth=True, radial_fn=lambda a, j, z: 1 + 0.048 * math.cos(flutes * a))
    # sugar-ribbon wound once around the shaft near its foot
    pts = []
    for i in range(28):
        t = i / 27
        ang = t * TAU * 1.2
        pts.append((x + math.cos(ang) * r * 1.055, y + math.sin(ang) * r * 1.055, zz0 + 0.15 + t * 0.62))
    B.tube(name + "_ribbon", pts, 0.028, 6, rose if shaft_mat is marble else rose, smooth=True)
    B.lathe(name + "_capital_neck", [(0.0, 0.0), (r * 1.02, 0.0), (r * 1.08, 0.05), (r * 1.10, 0.10), (r * 1.02, 0.13), (0.0, 0.13)], 28, acc, center=(x, y, zz1), smooth=True)
    for k in range(8):
        a = TAU * k / 8
        pts = [(x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, zz1 + 0.08), (x + math.cos(a + 0.12) * r * 1.22, y + math.sin(a + 0.12) * r * 1.22, zz1 + 0.20), (x + math.cos(a + 0.22) * r * 1.40, y + math.sin(a + 0.22) * r * 1.40, zz1 + 0.29)]
        B.tube(f"{name}_capital_curl_{k}", pts, [0.035, 0.040, 0.046], 6, acc, smooth=True)
    B.lathe(name + "_abacus", [(0.0, 0.0), (r * 1.50, 0.0), (r * 1.60, 0.035), (r * 1.60, 0.075), (r * 1.48, 0.10), (0.0, 0.10)], 4, cream, center=(x, y, z1 - 0.10), start_angle=PI / 4, smooth=False)


def arch_poly(w, h, n=16):
    spring = h - w * 0.5
    pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, spring)]
    for k in range(1, n):
        a = PI * k / n
        pts.append((math.cos(a) * w / 2, spring + math.sin(a) * w / 2))
    pts.append((-w / 2, spring))
    return pts


def P3(origin, U, V, N, u, v, n):
    return (origin[0] + U[0] * u + V[0] * v + N[0] * n, origin[1] + U[1] * u + V[1] * v + N[1] * n, origin[2] + U[2] * u + V[2] * v + N[2] * n)


def arch_window(name, origin, U, V, N, w, h, glass, frame_mat=cream, trim_mat=gold, mull_v=0, mull_hs=(), sill=True, border=0.28, tube_r=0.070, bar_mat=None):
    bar_mat = bar_mat or choco
    # raised moulded surround
    B.extrude_poly(name + "_moulded_surround", arch_poly(w + border, h + border * 0.72, 18), 0.17, frame_mat, origin=tuple(Vector(P3(origin, U, V, N, 0, -0.075, 0.075))), U=U, V=V, N=N, bevel=0.045, segments=2)
    B.extrude_poly(name + "_glass", arch_poly(w, h, 18), 0.07, glass, origin=tuple(Vector(P3(origin, U, V, N, 0, 0.025, 0.165))), U=U, V=V, N=N, bevel=0.018, segments=2)
    outline = arch_poly(w + 0.015, h + 0.015, 22)
    pts = [P3(origin, U, V, N, u, v + 0.025, 0.225) for u, v in outline]
    pts.append(pts[0])
    B.tube(name + "_piped_arch", pts, tube_r, 8, trim_mat, smooth=True)
    spring = h - w * 0.5
    # centre mullion and optional bars, clipped to the arch
    if mull_v:
        for idx, off in enumerate(mull_v):
            top = spring + math.sqrt(max(0.0, (w * 0.5 - 0.025) ** 2 - off * off)) - 0.03
            p1 = P3(origin, U, V, N, off, 0.06, 0.215)
            p2 = P3(origin, U, V, N, off, top, 0.215)
            B.beam(f"{name}_mullion_v{idx}", p1, p2, 0.072, 0.085, bar_mat, up=N, bevel=0.018, segments=1)
    for idx, hz in enumerate(mull_hs):
        if hz < spring - 0.04:
            half = w * 0.5 - 0.035
        else:
            half = math.sqrt(max(0.0, (w * 0.5 - 0.035) ** 2 - (hz - spring) ** 2))
        if half > 0.05:
            p1 = P3(origin, U, V, N, -half, hz, 0.218)
            p2 = P3(origin, U, V, N, half, hz, 0.218)
            B.beam(f"{name}_mullion_h{idx}", p1, p2, 0.072, 0.085, bar_mat, up=N, bevel=0.018, segments=1)
    if sill:
        p1 = P3(origin, U, V, N, -w / 2 - 0.18, -0.115, 0.205)
        p2 = P3(origin, U, V, N, w / 2 + 0.18, -0.115, 0.205)
        B.beam(name + "_sill", p1, p2, 0.165, 0.40, frame_mat, up=N, bevel=0.052, segments=2)
        pm = P3(origin, U, V, N, 0, 0.012, 0.42)
        B.sphere_uv(name + "_keystone_jewel", pm, (0.075, 0.075, 0.075), trim_mat, segments=12, rings=7)


def awning(name, cx, ywall, ztop, width, depth, drop, nstripes, matA, matB, segs=7, flap=0.09):
    sw = width / nstripes
    for k in range(nstripes):
        mat = matA if k % 2 == 0 else matB
        x0, x1 = cx - width / 2 + k * sw, cx - width / 2 + (k + 1) * sw
        verts, faces = [], []
        for j in range(segs + 1):
            t = j / segs
            yy = ywall + depth * math.sin(t * PI / 2)
            zz = ztop - drop * (1 - math.cos(t * PI / 2))
            verts += [(x0, yy, zz), (x1, yy, zz)]
        for j in range(segs):
            a = j * 2
            faces.append((a, a + 1, a + 3, a + 2))
        B.mesh_obj(f"{name}_stripe_{k}", verts, faces, mat, smooth=False)
        # half-round scalloped valance at the outer edge
        ey = ywall + depth
        ez = ztop - drop
        poly = [(-sw / 2 - 0.004, 0.0), (sw / 2 + 0.004, 0.0)]
        for j in range(1, 10):
            a = PI * j / 10
            poly.append((math.cos(a) * sw / 2, -flap * math.sin(a)))
        B.extrude_poly(f"{name}_valance_{k}", poly, 0.026, mat, origin=(0.5 * (x0 + x1), ey + 0.018, ez + 0.012), bevel=0.008)
    # two gilt support rods under the canopy, anchored to the wall
    for sx in (-1, 1):
        xx = cx + sx * width * 0.36
        pts = []
        for j in range(6):
            t = j / 5
            pts.append((xx, ywall + depth * 0.985 * t, ztop - drop * (1 - math.cos(t * PI / 2)) - 0.04))
        B.tube(f"{name}_stay_{sx}", pts, 0.030, 6, gold, smooth=True)


def build_banner(name, x, y, ztop, width, height, cloth, trim, notch=0.32, cols=6, rows=16, emblem=True, pole=True):
    verts, faces = [], []
    for j in range(rows):
        t = j / (rows - 1)
        for i in range(cols):
            u = -1 + 2 * i / (cols - 1)
            zz = ztop - height * (1 - notch * (1 - abs(u))) * t
            yy = y + 0.045 * math.sin(u * 2.1 + t * 4.6) * t + 0.020 * math.sin(t * 8 + u) * t
            verts.append((x + u * width / 2 * (1.0 - 0.08 * t), yy, zz))
    for j in range(rows - 1):
        for i in range(cols - 1):
            a = j * cols + i
            faces.append((a, a + 1, a + cols + 1, a + cols))
    B.mesh_obj(name + "_cloth", verts, faces, cloth, smooth=True)
    # gilded edge piping and swallow-tail trim
    for side in (-1, 1):
        pts = [verts[j * cols + (0 if side < 0 else cols - 1)] for j in range(rows)]
        pts = [(px, py + 0.028, pz) for px, py, pz in pts]
        B.tube(f"{name}_edge_{side}", pts, 0.028, 6, trim, smooth=True)
    bottom = [verts[(rows - 1) * cols + i] for i in range(cols)]
    mid = verts[(rows - 1) * cols + cols // 2]
    pts = [(px, py + 0.028, pz) for px, py, pz in bottom[:cols // 2 + 1]] + [(mid[0], mid[1] + 0.032, mid[2] + 0.035)]
    B.tube(name + "_trim_left", pts, 0.028, 6, trim, smooth=True)
    pts = [(px, py + 0.028, pz) for px, py, pz in bottom[cols // 2:]]
    B.tube(name + "_trim_right", pts, 0.028, 6, trim, smooth=True)
    if pole:
        B.tube(name + "_rod", [(x - width * 0.68, y + 0.025, ztop + 0.02), (x + width * 0.68, y + 0.025, ztop + 0.02)], 0.044, 8, gold, smooth=True)
        for sx in (-1, 1):
            B.sphere_uv(f"{name}_rod_finial_{sx}", (x + sx * width * 0.71, y + 0.025, ztop + 0.02), (0.075, 0.075, 0.075), trim, segments=12, rings=7)
    # tassels at the two tails
    for sx in (-1, 1):
        tx, ty, tz = verts[(rows - 1) * cols + (0 if sx < 0 else cols - 1)]
        B.lathe(f"{name}_tassel_{sx}", [(0.0, 0.0), (0.046, -0.02), (0.060, -0.07), (0.068, -0.16), (0.045, -0.20), (0.0, -0.205)], 10, trim, center=(tx, ty + 0.02, tz - 0.02), smooth=True)
    if emblem:
        ez = ztop - height * 0.34
        round_disc(name + "_emblem", (x, y + 0.065, ez), width * 0.30, 0.035, trim, normal=(0, 1, 0), sides=20, bevel=0.015)
        round_disc(name + "_emblem_inlay", (x, y + 0.092, ez), width * 0.215, 0.022, cloth, normal=(0, 1, 0), sides=16, bevel=0.010)
        B.sphere_uv(name + "_emblem_bud", (x, y + 0.115, ez), (width * 0.095, 0.04, width * 0.095), trim, segments=12, rings=7)


def baluster(name, x, y, z0, h, mat, r=0.062):
    prof = [(0.0, 0.0), (r * 1.15, 0.0), (r * 1.15, h * 0.08), (r * 0.78, h * 0.12), (r * 0.56, h * 0.24), (r * 0.82, h * 0.40), (r * 1.05, h * 0.55), (r * 0.82, h * 0.70), (r * 0.48, h * 0.82), (r * 0.70, h * 0.90), (r * 0.88, h * 0.95), (r * 0.88, h)]
    B.lathe(name, prof, 10, mat, center=(x, y, z0), smooth=True)


def gear_outline(radius, teeth, tooth_h):
    pts = []
    step = TAU / teeth
    for i in range(teeth):
        a = i * step
        for rr, aa in [(radius - tooth_h, a - step * 0.50), (radius - tooth_h, a - step * 0.25), (radius, a - step * 0.20), (radius, a + step * 0.20), (radius - tooth_h, a + step * 0.25)]:
            pts.append((rr * math.cos(aa), rr * math.sin(aa)))
    return pts


# ===========================================================================
# 1. PODIUM, STAIRS AND INLAID APRON
# ===========================================================================
B.set_collection("01_Podium")
B.box("podium_plinth_marble", (0, -0.02, 0.105), (9.30, 6.72, 0.21), marble, bevel=0.075, segments=3)
B.box("podium_upper_cream", (0, -0.02, 0.305), (9.05, 6.48, 0.155), cream, bevel=0.065, segments=2)
# wide ceremonial stair, three treads
for i, (w, d, top, yy) in enumerate([(3.75, 0.62, 0.285, 3.525), (3.42, 0.56, 0.19, 3.845), (3.10, 0.52, 0.095, 4.15)]):
    B.box(f"entrance_step_{i}", (0, yy, top * 0.5), (w, d, top), marble if i == 0 else cream, bevel=0.055, segments=2)
    B.tube(f"entrance_step_nosing_{i}", [(-w / 2 + 0.14, yy + d / 2 - 0.018, top - 0.045), (w / 2 - 0.14, yy + d / 2 - 0.018, top - 0.045)], 0.032, 7, gold, smooth=True)
# rose stair runner inlaid down the centre of the steps
for i, (top, yy, d) in enumerate([(0.285, 3.525, 0.62), (0.19, 3.845, 0.56), (0.095, 4.15, 0.52)]):
    B.box(f"stair_carpet_{i}", (0, yy + d * 0.28, top + 0.012), (1.30, d * 0.46, 0.025), rose, bevel=0.012, segments=2)
    B.box(f"stair_carpet_edge_{i}", (0, yy + d * 0.52, top + 0.008), (1.34, 0.07, 0.035), gold, bevel=0.014)
# podium front apron: repeating coloured glazed diamonds and gold studs
for k in range(14):
    xx = -4.15 + k * 0.64
    if abs(xx) < 1.95:
        continue
    B.box(f"apron_diamond_{k}", (xx, 3.235, 0.305), (0.18, 0.055, 0.18), [rose, mint, lilac, lemon][k % 4], rot=(0, PI / 4, 0), bevel=0.022, segments=2)
    B.sphere_uv(f"apron_stud_{k}", (xx + 0.30, 3.238, 0.305), (0.038, 0.028, 0.038), gold, segments=10, rings=6)
# newel posts with sugar-ball finials
for sx in (-1, 1):
    xx = sx * 1.94
    B.lathe(f"stair_newel_{sx}", [(0.0, 0.0), (0.20, 0.0), (0.215, 0.09), (0.16, 0.16), (0.135, 0.35), (0.11, 0.82), (0.17, 0.90), (0.18, 0.97), (0.14, 1.02), (0.0, 1.02)], 20, brass, center=(xx, 3.63, 0.0), smooth=True, radial_fn=lambda a, j, z: 1 + 0.06 * math.cos(12 * a))
    B.ring_torus(f"stair_newel_ring_{sx}", (xx, 3.63, 0.82), 0.125, 0.035, gold, segments=24, sides=8)
    B.sphere_uv(f"stair_newel_sugar_{sx}", (xx, 3.63, 1.17), (0.16, 0.16, 0.17), [rose, mint_glaze][0 if sx < 0 else 1], segments=20, rings=12)
    B.sphere_uv(f"stair_newel_cap_{sx}", (xx, 3.63, 1.34), (0.055, 0.055, 0.065), gold, segments=12, rings=7)

# ===========================================================================
# 2. MAIN HALL MASSING
# ===========================================================================
B.set_collection("02_MainHall")
B.box("hall_core", (0, -0.34, 3.745), (4.92, 5.30, 6.73), wafer, bevel=0.06, segments=2)
# front skin left/right of the arched portal
B.box("facade_pier_left", (-1.675, 2.745, 3.74), (1.57, 0.32, 6.72), wafer, bevel=0.035, segments=2)
B.box("facade_pier_right", (1.675, 2.745, 3.74), (1.57, 0.32, 6.72), wafer, bevel=0.035, segments=2)
B.box("facade_lintel", (0, 2.745, 5.395), (1.78, 0.32, 3.88), wafer, bevel=0.035, segments=2)
# spandrels filling the corners above the semicircular arch
_SR, _ST = 0.875, 1.065
_sp_base = [(0.0, _ST), (_SR, _ST), (_SR, 0.0)]
for _k in range(1, 12):
    _a = (PI / 2) * _k / 12
    _sp_base.append((_SR * math.cos(_a), _SR * math.sin(_a)))
for sx in (-1, 1):
    # corner fillets between the arch extrados and the rectangular portal opening
    sp = [(sx * x, z) for x, z in _sp_base]
    B.extrude_poly(f"portal_spandrel_{sx}", sp, 0.32, wafer, origin=(0, 2.745, 2.39), bevel=0.0)
# chocolate rusticated base course and cornice
B.box("hall_base_chocolate", (0, 2.77, 0.60), (5.01, 0.36, 0.44), choco, bevel=0.055, segments=2)
B.box("hall_upper_band_cocoa", (0, 2.78, 6.745), (5.04, 0.40, 0.26), cocoa, bevel=0.065, segments=2)
B.box("hall_cornice_lower_rose", (0, 2.70, 6.945), (5.26, 5.72, 0.19), rose, bevel=0.070, segments=2)
B.box("hall_cornice_upper_cream", (0, 2.66, 7.115), (5.42, 5.90, 0.18), cream, bevel=0.085, segments=3)
B.box("hall_cornice_gold_fillet", (0, 2.81, 7.015), (5.24, 0.20, 0.055), gold, bevel=0.025, segments=2)
# piped meringue pearl row under the cornice
for k in range(23):
    xx = -2.40 + k * (4.80 / 22)
    B.sphere_uv(f"hall_cornice_pearl_{k}", (xx, 2.955, 6.925), (0.066, 0.055, 0.058), porcelain if k % 2 == 0 else gold, segments=10, rings=6)
# hipped candy-cookie roof behind the parapet
rv = [(-2.58, -3.02, 7.16), (2.58, -3.02, 7.16), (2.58, 2.86, 7.16), (-2.58, 2.86, 7.16), (0.0, -1.75, 9.12), (0.0, 1.15, 9.12)]
rf = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)]
B.mesh_obj("hall_hipped_cookie_roof", rv, rf, cocoa, smooth=False)
B.tube("hall_roof_ridge_gold", [(0, -1.75, 9.165), (0, 1.15, 9.165)], 0.065, 8, gold, smooth=True)
for sx in (-1, 1):
    zig = [(sx * 2.60, -2.9 + j * 0.50, 7.20 + 0.03) for j in range(12)]
    B.tube(f"hall_eave_piped_rose_{sx}", zig, 0.075, 8, cream, smooth=True)
# colossal fluted sugar-marble columns on rose-gold bases
for sx in (-1, 1):
    civic_column(f"hall_colossal_column_{sx}", sx * 2.16, 3.05, 0.40, 6.96, 0.215, marble, flutes=18, acc=gold)
# deep-walnut outer pilasters with gilt capitals framing the columns
for sx in (-1, 1):
    B.box(f"hall_pilaster_{sx}", (sx * 2.46, 2.95, 3.72), (0.20, 0.24, 6.45), cocoa, bevel=0.035, segments=2)
    for zz in (0.98, 3.72, 6.44):
        B.box(f"hall_pilaster_band_{sx}_{zz}", (sx * 2.46, 3.05, zz), (0.25, 0.11, 0.11), gold, bevel=0.03, segments=2)

# ---------------------------------------------------------------------------
# Grand arched entrance: recessed double doors, fanlight and piped archivolt
# ---------------------------------------------------------------------------
B.set_collection("03_Entrance")
SPRING = 2.39
DR = 0.875
# warm recessed narthex behind the doors (in the opening)
B.box("narthex_shadow", (0, 2.248, 2.02), (1.76, 0.08, 3.36), choco, bevel=0.01)
B.box("narthex_transom_glow", (0, 2.20, 3.02), (1.56, 0.04, 0.92), glass_honey, bevel=0.01)
# moulded archivolt layers around the opening (cream, rose, gold)
for rr, minor, mat, yy, nm in [(1.025, 0.115, cream, 2.95, "outer_piped_arch"), (0.925, 0.050, gold, 3.015, "gold_arch"), (0.89, 0.036, rose, 3.05, "rose_arch")]:
    pts = [(-rr, yy, SPRING + 0.02)]
    pts += [(math.cos(a) * rr, yy, SPRING + 0.02 + math.sin(a) * rr) for a in [PI - PI * k / 24 for k in range(25)]]
    pts.append((rr, yy, 0.36))
    B.tube(f"portal_{nm}", pts, minor, 10, mat, smooth=True)
# jamb colonnettes of twisted peppermint
for sx in (-1, 1):
    xx = sx * 1.125
    B.lathe(f"portal_jamb_base_{sx}", [(0.0, 0.0), (0.175, 0.0), (0.19, 0.07), (0.15, 0.12), (0.125, 0.17), (0.0, 0.17)], 20, gold, center=(xx, 2.99, 0.36), smooth=True)
    B.lathe(f"portal_jamb_shaft_{sx}", [(0.112, 0.0), (0.108, 0.8), (0.104, 1.8), (0.108, 2.0)], 18, pepper_cream, center=(xx, 2.99, 0.53), smooth=True, radial_fn=lambda a, j, z: 1 + 0.07 * math.cos(6 * a), twist=0.12)
    pts = []
    for j in range(64):
        t = j / 63
        aa = t * TAU * 5.5
        pts.append((xx + math.cos(aa) * 0.112, 2.99 + math.sin(aa) * 0.112, 0.55 + t * 1.94))
    B.tube(f"portal_jamb_candy_stripe_{sx}", pts, 0.029, 6, pepper_red, smooth=True)
    B.lathe(f"portal_jamb_capital_{sx}", [(0.0, 0.0), (0.10, 0.0), (0.13, 0.055), (0.175, 0.10), (0.185, 0.16), (0.11, 0.18), (0.0, 0.18)], 20, gold, center=(xx, 2.99, 2.40), smooth=True)
    # square plinth blocks at the foot
    B.box(f"portal_plinth_{sx}", (xx, 2.99, 0.49), (0.40, 0.40, 0.30), cocoa, bevel=0.06, segments=2)
# keystone sugar-crest with gumdrop jewel
B.box("portal_keystone", (0, 3.045, 3.42), (0.34, 0.26, 0.46), cream, bevel=0.08, segments=3)
round_disc("portal_keystone_medallion", (0, 3.185, 3.43), 0.125, 0.06, gold, normal=(0, 1, 0), sides=20, bevel=0.028)
B.sphere_uv("portal_keystone_jewel", (0, 3.23, 3.43), (0.07, 0.055, 0.085), glass_rose, segments=14, rings=9)
# double doors, each a walnut leaf with raised rose/mint panels
for sx in (-1, 1):
    cx = sx * 0.421
    leaf_pts = [(-0.405, 0.0), (0.405, 0.0), (0.405, 2.01), (-0.405, 2.01)]
    B.extrude_poly(f"door_leaf_{sx}", leaf_pts, 0.15, choco, origin=(cx, 2.485, 0.385), bevel=0.045, segments=2)
    # arched top panel following the fanlight centre (upper quarter circle)
    top_inner = []
    for k in range(9):
        a = PI * k / 8
        top_inner.append((math.cos(a) * 0.33, 2.10 + math.sin(a) * 0.33))
    B.extrude_poly(f"door_arched_crown_{sx}", [(-0.33, 2.05)] + top_inner, 0.04, rose if sx > 0 else mint, origin=(cx, 2.565, 0.385), bevel=0.025, segments=2)
    for k, (zz, hh, ww, mat) in enumerate([(0.22, 0.62, 0.64, rose if sx > 0 else mint), (0.98, 0.86, 0.64, mint if sx > 0 else rose)]):
        B.box(f"door_panel_{sx}_{k}", (cx, 2.572, 0.385 + zz + hh * 0.5), (ww, 0.055, hh), mat, bevel=0.080, segments=3)
        B.box(f"door_panel_inset_{sx}_{k}", (cx, 2.606, 0.385 + zz + hh * 0.5), (ww - 0.13, 0.032, hh - 0.13), choco, bevel=0.06, segments=2)
        B.box(f"door_panel_mirror_{sx}_{k}", (cx, 2.626, 0.385 + zz + hh * 0.5), (ww - 0.25, 0.022, hh - 0.26), rose if sx > 0 else mint, bevel=0.095, segments=3)
    # studs at the four corners of each panel
    for k in range(4):
        B.sphere_uv(f"door_stud_{sx}_{k}", (cx + (-1 if k % 2 else 1) * 0.35, 2.615, 0.385 + (0.55 if k < 2 else 1.76)), (0.035, 0.03, 0.035), gold, segments=10, rings=6)
    # centre astragal and gilt handles
    B.tube(f"door_centre_astragal_{sx}", [(sx * 0.025, 2.61, 0.40), (sx * 0.025, 2.61, 2.27)], 0.036, 8, gold, smooth=True)
    hx = sx * 0.12
    B.box(f"door_escutcheon_{sx}", (hx, 2.625, 1.29), (0.105, 0.045, 0.34), gold, bevel=0.035, segments=2)
    pts = [(hx, 2.655, 1.40), (hx, 2.73, 1.395), (hx, 2.755, 1.34), (hx, 2.73, 1.28), (hx, 2.675, 1.24), (hx + 0.0, 2.67, 1.29)]
    B.tube(f"door_pull_handle_{sx}", pts, 0.034, 8, gold, smooth=True)
    B.sphere_uv(f"door_pull_knob_{sx}", (hx, 2.675, 1.24), (0.046, 0.046, 0.046), glass_rose, segments=12, rings=7)
    # decorative strap hinges
    for hz in (0.62, 1.88):
        B.beam(f"door_hinge_{sx}_{hz}", (sx * 0.78, 2.61, hz), (sx * 0.54, 2.61, hz), 0.055, 0.045, gold, up=(0, 1, 0), bevel=0.018)
        B.sphere_uv(f"door_hinge_pin_{sx}_{hz}", (sx * 0.79, 2.615, hz), (0.04, 0.04, 0.06), gold, segments=10, rings=6)
    B.box(f"door_kickplate_{sx}", (cx, 2.578, 0.505), (0.72, 0.045, 0.16), brass, bevel=0.025, segments=2)
# radial fanlight mullions and arched glass field above the doors
fan = [(-0.86, 0.0), (0.86, 0.0)] + [(math.cos(a) * 0.86, math.sin(a) * 0.86) for a in [PI * k / 24 for k in range(1, 24)]]
B.extrude_poly("fanlight_glass", fan, 0.05, glass_rose, origin=(0, 2.53, SPRING), bevel=0.016, segments=2)
for k, deg in enumerate([22, 45, 68, 90, 112, 135, 158]):
    a = math.radians(deg)
    B.beam(f"fanlight_ray_{k}", (0, 2.585, SPRING + 0.09), (math.cos(a) * 0.83, 2.585, SPRING + math.sin(a) * 0.83), 0.05, 0.065, gold, up=(0, 1, 0), bevel=0.016)
B.ring_torus("fanlight_hub", (0, 2.59, SPRING + 0.06), 0.14, 0.055, gold, segments=24, sides=8, axis="Y")
B.sphere_uv("fanlight_hub_jewel", (0, 2.63, SPRING + 0.06), (0.085, 0.065, 0.085), glass_honey, segments=14, rings=9)
for k, deg in enumerate([35, 66, 114, 145]):
    a = math.radians(deg)
    B.sphere_uv(f"fanlight_star_{k}", (math.cos(a) * 0.64, 2.625, SPRING + math.sin(a) * 0.64), (0.055, 0.03, 0.075), gold, segments=10, rings=6)

# ---------------------------------------------------------------------------
# Windows and awnings on the main facade
# ---------------------------------------------------------------------------
B.set_collection("04_FacadeWindows")
for sx in (-1, 1):
    arch_window(f"hall_ground_window_{sx}", (sx * 1.53, 2.905, 1.46), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.54, 1.82, glass_honey, mull_v=[0.0], mull_hs=[0.74, 1.30, 1.62], trim_mat=cream, border=0.24, tube_r=0.058)
    awning(f"hall_small_awning_{sx}", sx * 1.53, 2.925, 3.37, 0.98, 0.50, 0.29, 6, awning_red if sx < 0 else awning_lilac, awning_cream, segs=6, flap=0.065)
    # scalloped rose sill boxes / flower troughs beneath these windows
    B.box(f"hall_window_trough_{sx}", (sx * 1.53, 3.00, 1.27), (0.86, 0.36, 0.17), rose, bevel=0.065, segments=3)
    for k in range(3):
        B.sphere_uv(f"hall_trough_candy_{sx}_{k}", (sx * 1.53 - 0.24 + k * 0.24, 3.06, 1.39), (0.085, 0.085, 0.085), [lemon, berry, mint_glaze][k], segments=12, rings=8)

# ---------------------------------------------------------------------------
# Balcony with turned balustrade, gilt corbels and French-door window
# ---------------------------------------------------------------------------
B.set_collection("05_Balcony")
B.box("balcony_slab", (0, 3.255, 3.655), (3.52, 0.90, 0.18), cream, bevel=0.055, segments=2)
B.box("balcony_gilt_fascia", (0, 3.66, 3.625), (3.56, 0.15, 0.18), cocoa, bevel=0.045, segments=2)
B.tube("balcony_gilt_bead", [(-1.70, 3.735, 3.625), (1.70, 3.735, 3.625)], 0.036, 8, gold, smooth=True)
lean_text("balcony_inscription", "CIVIC HALL", (0, 3.744, 3.63), (PI / 2, 0, PI), 0.135, gold, font_path=FONT, extrude=0.016, res=2)
# scroll brackets under the balcony
for k, bx in enumerate((-1.52, -0.76, 0.0, 0.76, 1.52)):
    pts = [(bx, 2.92, 3.08), (bx, 3.04, 3.12), (bx, 3.18, 3.24), (bx, 3.27, 3.42), (bx, 3.36, 3.58), (bx, 3.49, 3.565), (bx, 3.55, 3.52), (bx, 3.50, 3.48)]
    B.tube(f"balcony_scroll_corbel_{k}", pts, [0.085, 0.090, 0.085, 0.075, 0.068, 0.060, 0.052, 0.040], 9, choco if k % 2 else cocoa, smooth=True)
    B.sphere_uv(f"balcony_corbel_bead_{k}", (bx, 3.38, 3.535), (0.055, 0.07, 0.055), gold, segments=10, rings=6)
# balustrade along front and returns
ZB = 3.745
bh = 0.55
for k in range(15):
    baluster(f"balcony_baluster_front_{k}", -1.61 + k * 0.23, 3.615, ZB, bh, porcelain if k % 2 else cream, r=0.068)
for sx in (-1, 1):
    for k in range(4):
        baluster(f"balcony_baluster_side_{sx}_{k}", sx * 1.695, 3.58 - k * 0.225, ZB, bh, porcelain, r=0.062)
    B.box(f"balcony_newel_post_{sx}", (sx * 1.695, 3.618, 3.955), (0.20, 0.20, 0.57), cream, bevel=0.055, segments=2)
    B.lathe(f"balcony_newel_urn_{sx}", [(0.0, 0.0), (0.105, 0.0), (0.11, 0.045), (0.065, 0.08), (0.07, 0.13), (0.125, 0.18), (0.135, 0.235), (0.10, 0.28), (0.0, 0.285)], 20, gold, center=(sx * 1.695, 3.618, 4.235), smooth=True)
    B.sphere_uv(f"balcony_newel_berry_{sx}", (sx * 1.695, 3.618, 4.555), (0.085, 0.085, 0.095), berry if sx < 0 else lemon, segments=14, rings=9)
    B.box(f"balcony_side_rail_bottom_{sx}", (sx * 1.695, 3.245, 3.79), (0.15, 0.76, 0.085), cream, bevel=0.03, segments=2)
    B.box(f"balcony_side_rail_top_{sx}", (sx * 1.695, 3.245, 4.325), (0.17, 0.76, 0.095), gold, bevel=0.036, segments=2)
B.box("balcony_rail_bottom", (0, 3.615, 3.80), (3.43, 0.17, 0.085), cream, bevel=0.03, segments=2)
B.box("balcony_rail_top", (0, 3.615, 4.325), (3.56, 0.20, 0.105), cream, bevel=0.045, segments=3)
B.tube("balcony_handrail_gilt", [(-1.76, 3.615, 4.392), (1.76, 3.615, 4.392)], 0.034, 8, gold, smooth=True)
# piped rose swags draped along the top rail
for k in range(6):
    a0 = -1.62 + k * 0.54
    pts = [(a0 + 0.54 * t, 3.725 + 0.035 * math.sin(PI * t), 4.34 - 0.14 * math.sin(PI * t)) for t in [j / 10 for j in range(11)]]
    B.tube(f"balcony_garland_{k}", pts, [0.034 + 0.012 * math.sin(PI * j / 10) for j in range(11)], 7, rose if k % 2 == 0 else cream, smooth=True)
    B.sphere_uv(f"balcony_garland_bud_{k}", (a0 + 0.27, 3.76, 4.185), (0.052, 0.052, 0.062), gold if k % 2 else berry, segments=10, rings=6)
# arched French window opening onto the balcony
arch_window("balcony_french_window", (0, 2.905, 3.775), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.12, 2.42, glass_honey, frame_mat=cream, trim_mat=gold, mull_v=[-0.185, 0.185], mull_hs=[0.55, 1.08, 1.65, 1.93], border=0.28, tube_r=0.085, bar_mat=gold)
B.tube("french_window_veranda_pole", [(-0.74, 3.07, 6.25), (0.74, 3.07, 6.25)], 0.045, 8, gold, smooth=True)

# scalloped striped canopy above the balcony window
awning("balcony_canopy", 0.0, 3.06, 6.53, 1.72, 0.62, 0.36, 9, awning_red, awning_cream, segs=7, flap=0.085)

# candy banners flanking the balcony window
B.set_collection("06_Banners")
for sx in (-1, 1):
    build_banner(f"hall_banner_{sx}", sx * 1.55, 2.985, 6.42, 0.50, 1.74, cloth_mint if sx < 0 else cloth_rose, cloth_gold, notch=0.36)
    # little gold finials on the wall above the poles

# ===========================================================================
# 3. UNEQUAL SIDE PAVILIONS
# ===========================================================================
B.set_collection("07_LeftPavilion")
LX, LY, LF = -3.44, -0.02, 3.18
LW, LD = 2.24, 6.40
LTOP = 7.52
B.box("left_pavilion_body", (LX, LY, 0.37 + (LTOP - 0.37) / 2), (LW, LD, LTOP - 0.37), rose, bevel=0.075, segments=2)
B.box("left_pavilion_plinth", (LX, LY, 0.61), (LW + 0.12, LD + 0.12, 0.46), choco, bevel=0.07, segments=2)
# cream quoins on the front corners
for sx in (-1, 1):
    for k in range(12):
        zz = 1.05 + k * 0.53
        B.box(f"left_quoin_{sx}_{k}", (LX + sx * (LW / 2 - 0.09), LF + 0.035, zz), (0.40 if k % 2 else 0.32, 0.18, 0.29), cream, bevel=0.045, segments=2)
# left pavilion layered cornice
for nm, zz, w, d, h, mat, bev in [("lower", LTOP - 0.02, LW + 0.22, LD + 0.22, 0.18, cocoa, 0.06), ("rose", LTOP + 0.14, LW + 0.44, LD + 0.44, 0.18, cream, 0.075), ("top", LTOP + 0.30, LW + 0.64, LD + 0.64, 0.15, rose, 0.065)]:
    B.box(f"left_cornice_{nm}", (LX, LY, zz), (w, d, h), mat, bevel=bev, segments=3 if nm == "rose" else 2)
B.box("left_cornice_gold_bead", (LX, LY + 0.03, LTOP + 0.225), (LW + 0.512, LD + 0.512, 0.05), gold, bevel=0.022, segments=2)
# windows: warm honey below, rose above
arch_window("left_ground_window", (LX, LF + 0.025, 1.42), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.18, 2.04, glass_honey, frame_mat=cream, trim_mat=gold, mull_v=[-0.20, 0.20], mull_hs=[0.72, 1.10, 1.49, 1.66], border=0.32, tube_r=0.088)
B.box("left_ground_trough", (LX, LF + 0.30, 1.265), (1.62, 0.42, 0.20), mint, bevel=0.075, segments=3)
for k in range(5):
    B.sphere_uv(f"left_trough_bonbon_{k}", (LX - 0.56 + k * 0.28, LF + 0.39, 1.42), (0.105, 0.105, 0.105), [berry, lemon, mint_glaze, orange, cherry][k], segments=14, rings=8)
arch_window("left_upper_window", (LX, LF + 0.025, 4.22), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.12, 1.98, glass_rose, frame_mat=cream, trim_mat=gold, mull_v=[-0.19, 0.19], mull_hs=[0.70, 1.08, 1.46, 1.62], border=0.30, tube_r=0.084)
awning("left_pavilion_awning", LX, LF + 0.05, 3.62, 1.72, 0.82, 0.48, 9, awning_mint, awning_cream, segs=8, flap=0.085)
# small rose window medallion in the gable of the dome drum
round_disc("left_gable_medallion_frame", (LX, LF + 0.30, 7.17), 0.30, 0.10, gold, normal=(0, 1, 0), sides=28, bevel=0.035)
round_disc("left_gable_medallion_glass", (LX, LF + 0.355, 7.17), 0.225, 0.055, glass_mint, normal=(0, 1, 0), sides=24, bevel=0.022)
for k in range(8):
    a = TAU * k / 8
    B.sphere_uv(f"left_gable_medallion_bead_{k}", (LX + math.cos(a) * 0.33, LF + 0.36, 7.17 + math.sin(a) * 0.33), (0.043, 0.035, 0.043), cream, segments=10, rings=6)

# ---------- Left pavilion: fluted mint meringue dome with piped ribs -------
B.set_collection("08_LeftDome")
DZ = 7.95
dome_prof = [(1.03, 0.0), (1.10, 0.06), (1.14, 0.20), (1.15, 0.36), (1.09, 0.58), (0.96, 0.82), (0.79, 1.04), (0.60, 1.23), (0.42, 1.38), (0.27, 1.50), (0.16, 1.60), (0.075, 1.70), (0.0, 1.76)]
B.lathe("left_dome_mint", dome_prof, 80, mint, center=(LX, LY, DZ), smooth=True, radial_fn=lambda a, j, z: 1 + 0.028 * math.cos(12 * a))
B.ring_torus("left_dome_gold_eave", (LX, LY, DZ + 0.075), 1.115, 0.060, gold, segments=80, sides=10)
B.ring_torus("left_dome_gold_ring", (LX, LY, DZ + 0.76), 0.975, 0.036, gold, segments=72, sides=8)
for k in range(12):
    a = TAU * k / 12 + 0.12
    pts, radii = [], []
    for j in range(22):
        t = j / 21
        idx = min(int(t * (len(dome_prof) - 1)), len(dome_prof) - 2)
        f = t * (len(dome_prof) - 1) - idx
        r = dome_prof[idx][0] + (dome_prof[idx + 1][0] - dome_prof[idx][0]) * f
        z = dome_prof[idx][1] + (dome_prof[idx + 1][1] - dome_prof[idx][1]) * f
        pts.append((LX + math.cos(a) * r * 1.055, LY + math.sin(a) * r * 1.055, DZ + z + 0.012))
        radii.append(0.060 * (1 - 0.48 * t) + 0.014)
    B.tube(f"left_dome_piped_rib_{k}", pts, radii, 8, cream, smooth=True)
# cream rosette around the finial foot
for k in range(8):
    a = TAU * k / 8
    B.sphere_uv(f"left_dome_rosette_{k}", (LX + math.cos(a) * 0.23, LY + math.sin(a) * 0.23, DZ + 1.52), (0.086, 0.086, 0.072), rose if k % 2 else porcelain, segments=12, rings=7)
B.lathe("left_dome_finial_stem", [(0.0, 0.0), (0.15, 0.02), (0.17, 0.10), (0.09, 0.17), (0.075, 0.30), (0.14, 0.36), (0.15, 0.42), (0.11, 0.48), (0.06, 0.51), (0.0, 0.52)], 24, gold, center=(LX, LY, DZ + 1.70), smooth=True)
B.sphere_uv("left_dome_cherry_finial", (LX, LY, DZ + 2.38), (0.205, 0.205, 0.215), cherry, segments=26, rings=15)
# curved cherry stalk with a tiny sugar leaf
pts = [(LX, LY, DZ + 2.57), (LX + 0.025, LY + 0.015, DZ + 2.70), (LX + 0.12, LY + 0.03, DZ + 2.80), (LX + 0.20, LY + 0.04, DZ + 2.79)]
B.tube("left_dome_cherry_stalk", pts, [0.036, 0.030, 0.026, 0.018], 8, gold, smooth=True)
B.sphere_uv("left_dome_cherry_leaf", (LX + 0.17, LY + 0.05, DZ + 2.80), (0.15, 0.05, 0.070), mint_glaze, segments=14, rings=8)

# ---------- Right pavilion: narrower, taller lilac walls + peppermint spire -
B.set_collection("09_RightPavilion")
RX, RY, RF = 3.44, -0.02, 3.05
RW, RD = 2.06, 6.15
RTOP = 8.32
B.box("right_pavilion_body", (RX, RY, 0.37 + (RTOP - 0.37) / 2), (RW, RD, RTOP - 0.37), lilac, bevel=0.075, segments=2)
B.box("right_pavilion_plinth", (RX, RY, 0.61), (RW + 0.12, RD + 0.12, 0.46), choco, bevel=0.07, segments=2)
for sx in (-1, 1):
    for k in range(14):
        zz = 1.05 + k * 0.53
        B.box(f"right_quoin_{sx}_{k}", (RX + sx * (RW / 2 - 0.09), RF + 0.035, zz), (0.38 if k % 2 else 0.30, 0.18, 0.29), cream, bevel=0.045, segments=2)
for nm, zz, w, d, h, mat, bev in [("lower", RTOP - 0.02, RW + 0.22, RD + 0.22, 0.18, cocoa, 0.06), ("cream", RTOP + 0.14, RW + 0.44, RD + 0.44, 0.18, cream, 0.075), ("top", RTOP + 0.30, RW + 0.64, RD + 0.64, 0.15, rose, 0.065)]:
    B.box(f"right_cornice_{nm}", (RX, RY, zz), (w, d, h), mat, bevel=bev, segments=3 if nm == "cream" else 2)
B.box("right_cornice_gold_bead", (RX, RY + 0.03, RTOP + 0.225), (RW + 0.512, RD + 0.512, 0.05), gold, bevel=0.022, segments=2)
arch_window("right_ground_window", (RX, RF + 0.025, 1.42), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.12, 2.12, glass_rose, frame_mat=cream, trim_mat=gold, mull_v=[-0.19, 0.19], mull_hs=[0.72, 1.10, 1.48, 1.74], border=0.31, tube_r=0.086)
B.box("right_ground_trough", (RX, RF + 0.30, 1.265), (1.54, 0.42, 0.20), rose, bevel=0.075, segments=3)
for k in range(5):
    B.sphere_uv(f"right_trough_bonbon_{k}", (RX - 0.54 + k * 0.27, RF + 0.39, 1.42), (0.10, 0.10, 0.10), [mint_glaze, orange, berry, lemon, cherry][k], segments=14, rings=8)
arch_window("right_upper_window", (RX, RF + 0.025, 4.46), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.02, 2.02, glass_mint, frame_mat=cream, trim_mat=gold, mull_v=[-0.17, 0.17], mull_hs=[0.70, 1.08, 1.46, 1.68], border=0.29, tube_r=0.082)
awning("right_pavilion_awning", RX, RF + 0.05, 3.68, 1.62, 0.80, 0.47, 9, awning_lilac, awning_cream, segs=8, flap=0.085)
# upper oval oculus above the second window
round_disc("right_upper_oculus_frame", (RX, RF + 0.06, 7.17), 0.31, 0.12, cream, normal=(0, 1, 0), sides=28, bevel=0.04)
round_disc("right_upper_oculus_glass", (RX, RF + 0.125, 7.17), 0.215, 0.06, glass_opal, normal=(0, 1, 0), sides=24, bevel=0.022)
B.ring_torus("right_upper_oculus_gilt", (RX, RF + 0.16, 7.17), 0.215, 0.032, gold, segments=32, sides=8, axis="Y")
# side elevation pilasters and windows on the visible east face
for yy in (-2.25, -0.75, 0.75, 2.25):
    B.box(f"right_side_pilaster_{yy}", (RX + RW / 2 + 0.025, yy, 4.30), (0.16, 0.28, 7.1), cream, bevel=0.055, segments=2)
    B.box(f"right_side_pilaster_cap_{yy}", (RX + RW / 2 + 0.045, yy, 7.86), (0.22, 0.38, 0.20), gold, bevel=0.05, segments=2)
for i, yy in enumerate((-1.5, 1.5)):
    for j, (zb, ww, hh, gl, frm) in enumerate([(1.55, 0.76, 1.95, glass_honey, cream), (4.52, 0.80, 2.08, glass_rose, cream)]):
        arch_window(f"right_east_window_{i}_{j}", (RX + RW / 2, yy, zb), (0, 1, 0), (0, 0, 1), (1, 0, 0), ww, hh, gl, frame_mat=frm, trim_mat=gold, mull_v=[0.0], mull_hs=[0.72, 1.22, 1.56], border=0.25, tube_r=0.066)
# outer west face of the left pavilion gets the same treatment for the reverse plate
for yy in (-2.25, 0.0, 2.25):
    B.box(f"left_side_pilaster_{yy}", (LX - LW / 2 - 0.025, yy, 3.90), (0.16, 0.28, 6.36), cream, bevel=0.055, segments=2)
    B.box(f"left_side_pilaster_cap_{yy}", (LX - LW / 2 - 0.045, yy, 7.06), (0.22, 0.38, 0.20), gold, bevel=0.05, segments=2)
for i, yy in enumerate((-1.5, 1.5)):
    for j, (zb, ww, hh, gl) in enumerate([(1.55, 0.76, 1.95, glass_honey), (4.42, 0.80, 2.08, glass_mint)]):
        arch_window(f"left_west_window_{i}_{j}", (LX - LW / 2, yy, zb), (0, -1, 0), (0, 0, 1), (-1, 0, 0), ww, hh, gl, frame_mat=cream, trim_mat=gold, mull_v=[0.0], mull_hs=[0.72, 1.22, 1.56], border=0.25, tube_r=0.066)

# ---------- Right pavilion: peppermint soft-serve spire and gilt finial -------
B.set_collection("10_RightSpire")
SZ = 8.66
sp_prof = [(1.11, 0.0), (1.10, 0.10), (1.03, 0.24), (0.90, 0.50), (0.74, 0.82), (0.59, 1.14), (0.46, 1.44), (0.34, 1.74), (0.24, 2.02), (0.155, 2.28), (0.09, 2.48), (0.04, 2.64), (0.0, 2.72)]
B.lathe("right_spire_cream_core", sp_prof, 64, pepper_cream, center=(RX, RY, SZ), smooth=True, radial_fn=lambda a, j, z: 1 + 0.025 * math.cos(8 * a), twist=0.035)
B.ring_torus("right_spire_eave_ring", (RX, RY, SZ + 0.045), 1.125, 0.060, gold, segments=72, sides=10)
B.ring_torus("right_spire_mid_ring", (RX, RY, SZ + 0.88), 0.765, 0.038, gold, segments=64, sides=8)
for k in range(8):
    a0 = TAU * k / 8
    pts, radii = [], []
    for j in range(44):
        t = j / 43
        idx = min(int(t * (len(sp_prof) - 1)), len(sp_prof) - 2)
        f = t * (len(sp_prof) - 1) - idx
        r = sp_prof[idx][0] + (sp_prof[idx + 1][0] - sp_prof[idx][0]) * f
        z = sp_prof[idx][1] + (sp_prof[idx + 1][1] - sp_prof[idx][1]) * f
        ang = a0 + t * TAU * 0.92
        pts.append((RX + math.cos(ang) * r * 1.03, RY + math.sin(ang) * r * 1.03, SZ + z + 0.012))
        radii.append(0.086 * (1 - 0.72 * t) + 0.018)
    B.tube(f"right_spire_peppermint_ribbon_{k}", pts, radii, 8, pepper_red if k % 2 == 0 else rose, smooth=True)
# gold stage on the spire apex carrying a sugar star
FIN = SZ + 2.68
B.lathe("right_spire_finial_gold", [(0.0, 0.0), (0.10, 0.01), (0.14, 0.07), (0.075, 0.13), (0.055, 0.28), (0.11, 0.35), (0.12, 0.40), (0.085, 0.45), (0.045, 0.48), (0.0, 0.49)], 24, gold, center=(RX, RY, FIN), smooth=True)
STZ = FIN + 0.61
for k in range(8):
    a = TAU * k / 8
    r1, r2 = 0.105, 0.37 if k % 2 == 0 else 0.28
    B.crystal(f"right_spire_star_ray_{k}", (RX + math.cos(a) * r1, RY + math.sin(a) * r1, STZ), (math.cos(a), math.sin(a), 0.05), r2 - r1, 0.065, 5, gold if k % 2 == 0 else rose, seed=5900 + k, twist=0.3, rough=0.09)
B.sphere_uv("right_spire_star_heart", (RX, RY, STZ), (0.135, 0.135, 0.135), glass_rose, segments=20, rings=12)
B.lathe("right_spire_needle", [(0.055, 0.0), (0.045, 0.12), (0.028, 0.30), (0.012, 0.46), (0.0, 0.52)], 12, gold, center=(RX, RY, STZ + 0.10), smooth=True)
B.sphere_uv("right_spire_needle_pearl", (RX, RY, STZ + 0.33), (0.05, 0.05, 0.05), cream, segments=12, rings=7)

# lantern-like corner urns on the pavilion cornices
for nm, xx, yy, zz, mat in [("left_front", LX, LY + LD / 2 + 0.26, LTOP + 0.36, lemon), ("right_front", RX, RY + RD / 2 + 0.26, RTOP + 0.36, berry)]:
    B.lathe(f"{nm}_parapet_urn", [(0.0, 0.0), (0.155, 0.0), (0.165, 0.04), (0.085, 0.085), (0.07, 0.13), (0.115, 0.17), (0.145, 0.205), (0.15, 0.24), (0.11, 0.26), (0.0, 0.26)], 20, gold, center=(xx, yy, zz), smooth=True)
    gumdrop(f"{nm}_parapet_gumdrop", (xx, yy, zz + 0.25), 0.115, 0.30, mat)
    sugar_sprinkles(f"{nm}_parapet_sprinkles", (xx, yy, zz + 0.25), 0.115, 0.30, cream, count=6, seed=hash(nm) % 9973)

# ===========================================================================
# 4. CENTRAL CLOCK TOWER
# ===========================================================================
TY = -0.15
B.set_collection("11_ClockTower_Shaft")
# wide pedestal emerging from the roof
B.box("tower_pedestal", (0, TY, 8.00), (2.66, 2.66, 1.62), wafer, bevel=0.09, segments=2)
for sx in (-1, 1):
    for sy in (-1, 1):
        B.box(f"tower_pedestal_corner_{sx}_{sy}", (sx * 1.24, TY + sy * 1.24, 8.00), (0.26, 0.26, 1.50), cream, bevel=0.06, segments=2)
        B.sphere_uv(f"tower_pedestal_corner_bead_{sx}_{sy}", (sx * 1.24, TY + sy * 1.24, 8.47), (0.12, 0.12, 0.09), gold, segments=12, rings=7)
B.box("tower_pedestal_cornice_low", (0, TY, 8.78), (2.98, 2.98, 0.22), cream, bevel=0.085, segments=3)
B.box("tower_pedestal_cornice_gold", (0, TY, 8.665), (2.82, 2.82, 0.055), gold, bevel=0.025, segments=2)
# second stage (rose) carrying the exposed movement and inscription
S2H = 3.36
S2Z0 = 8.94
B.box("tower_second_stage", (0, TY, S2Z0 + S2H / 2), (2.34, 2.34, S2H), rose, bevel=0.075, segments=2)
S2F = TY + 1.17
for sx in (-1, 1):
    for sy in (-1, 1):
        civic_column(f"tower_stage2_colonnette_{sx}_{sy}", sx * 1.075, TY + sy * 1.075, S2Z0, S2Z0 + S2H + 0.09, 0.118, cream, flutes=14, acc=gold)
B.box("tower_cornice_after_stage2_a", (0, TY, 12.345), (2.80, 2.80, 0.20), cream, bevel=0.075, segments=3)
B.box("tower_cornice_after_stage2_b", (0, TY, 12.475), (2.66, 2.66, 0.09), gold, bevel=0.035, segments=2)
# mid-stage front panel frames around the clockwork
B.box("movement_backplate_panel", (0, S2F + 0.012, 10.54), (1.72, 0.08, 1.82), cream, bevel=0.065, segments=3)
B.box("movement_backplate_panel_inset", (0, S2F + 0.045, 10.54), (1.58, 0.055, 1.68), cocoa, bevel=0.05, segments=2)
for sx in (-1, 1):
    B.sphere_uv(f"movement_panel_rosette_{sx}", (sx * 0.68, S2F + 0.085, 9.84), (0.07, 0.042, 0.07), gold, segments=12, rings=7)
    B.sphere_uv(f"movement_panel_rosette_top_{sx}", (sx * 0.68, S2F + 0.085, 11.24), (0.07, 0.042, 0.07), gold, segments=12, rings=7)
# gilt building inscription below the clockwork
lean_text("tower_inscription", "CANDY TOWN HALL", (0, S2F + 0.045, 9.39), (PI / 2, 0, PI), 0.214, gold, font_path=FONT, extrude=0.032, res=2)
B.tube("tower_inscription_rule_l", [(-0.92, S2F + 0.04, 9.25), (-0.60, S2F + 0.04, 9.25)], 0.024, 6, gold, smooth=True)
B.tube("tower_inscription_rule_r", [(0.60, S2F + 0.04, 9.25), (0.92, S2F + 0.04, 9.25)], 0.024, 6, gold, smooth=True)
B.sphere_uv("tower_inscription_bud_l", (-0.965, S2F + 0.04, 9.25), (0.05, 0.036, 0.065), porcelain, segments=10, rings=6)
B.sphere_uv("tower_inscription_bud_r", (0.965, S2F + 0.04, 9.25), (0.05, 0.036, 0.065), porcelain, segments=10, rings=6)

# ---------- exposed confectionery clockwork (real toothed brass wheels) ------
B.set_collection("12_Clockwork")
GZ = 10.59
GY = S2F + 0.105
round_disc("clockwork_well_dark", (0, GY, GZ), 0.595, 0.05, choco, normal=(0, 1, 0), sides=40, bevel=0.03)
B.ring_torus("clockwork_bezel_outer", (0, GY + 0.04, GZ), 0.605, 0.060, gold, segments=64, sides=10, axis="Y")
B.ring_torus("clockwork_bezel_inner", (0, GY + 0.045, GZ), 0.515, 0.026, porcelain, segments=56, sides=8, axis="Y")
# radial painted rays on the movement well behind the wheels
for k in range(12):
    a = TAU * k / 12
    B.box(f"clockwork_well_ray_{k}", (math.cos(a) * 0.36, GY + 0.034, GZ + math.sin(a) * 0.36), (0.026, 0.028, 0.21), brass, rot=(0, -a + PI / 2, 0), bevel=0.012)

def clock_gear(name, cx, cz, radius, teeth, thick, mat, front_y, hub_mat=gold, spokes=5):
    pts = gear_outline(radius, teeth, min(0.085, radius * 0.22))
    # crisp, unbevelled tooth profile: concave gear outlines must not be bevelled
    B.extrude_poly(name + "_teeth", pts, thick, mat, origin=(cx, front_y, cz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
    fy = front_y + thick * 0.5
    # raised rim, pierced-look web and boss
    B.ring_torus(name + "_rim", (cx, fy + 0.012, cz), radius * 0.70, radius * 0.075, hub_mat, segments=36, sides=8, axis="Y")
    B.ring_torus(name + "_inner_rim", (cx, fy + 0.016, cz), radius * 0.38, radius * 0.052, hub_mat, segments=28, sides=8, axis="Y")
    for k in range(spokes):
        a = TAU * k / spokes + 0.3
        p1 = (cx + math.cos(a) * radius * 0.24, fy + 0.022, cz + math.sin(a) * radius * 0.24)
        p2 = (cx + math.cos(a) * radius * 0.68, fy + 0.022, cz + math.sin(a) * radius * 0.68)
        B.beam(f"{name}_spoke_{k}", p1, p2, radius * 0.115, 0.040, hub_mat, up=(0, 1, 0), bevel=radius * 0.03, segments=1)
        # round lightening apertures between spokes
        a2 = a + PI / spokes
        round_disc(f"{name}_aperture_{k}", (cx + math.cos(a2) * radius * 0.54, fy + 0.012, cz + math.sin(a2) * radius * 0.54), radius * 0.105, 0.022, truffle, normal=(0, 1, 0), sides=14, bevel=0.008)
    round_disc(name + "_boss", (cx, fy + 0.04, cz), radius * 0.23, 0.075, hub_mat, normal=(0, 1, 0), sides=20, bevel=0.03)
    B.sphere_uv(name + "_jewel", (cx, fy + 0.095, cz), (radius * 0.115, radius * 0.07, radius * 0.115), glass_rose if mat is gold else glass_honey, segments=14, rings=8)
    # axle square pin
    B.box(name + "_axle", (cx, fy + 0.095, cz), (radius * 0.085, 0.07, radius * 0.085), mat, rot=(0, PI / 4, 0), bevel=radius * 0.014, segments=1)

clock_gear("clockwork_wheel_large", -0.13, GZ - 0.04, 0.365, 18, 0.060, gold, GY + 0.045, hub_mat=brass)
clock_gear("clockwork_wheel_medium", 0.255, GZ + 0.155, 0.195, 11, 0.068, copper, GY + 0.11, hub_mat=gold, spokes=4)
clock_gear("clockwork_wheel_small", 0.235, GZ - 0.235, 0.155, 10, 0.064, gold, GY + 0.14, hub_mat=copper, spokes=4)
clock_gear("clockwork_pinion", -0.375, GZ - 0.305, 0.105, 8, 0.060, copper, GY + 0.10, hub_mat=gold, spokes=3)
# pendulum rod and strawberry-bob hanging from the large wheel
PEND_X = -0.13
B.tube("clockwork_pendulum_rod", [(PEND_X, GY + 0.025, GZ - 0.24), (PEND_X, GY + 0.025, 9.38)], 0.025, 7, brass, smooth=True)
round_disc("clockwork_pendulum_bob_gold", (PEND_X, GY + 0.04, 9.44), 0.155, 0.072, gold, normal=(0, 1, 0), sides=32, bevel=0.035)
B.sphere_uv("clockwork_pendulum_bob_jewel", (PEND_X, GY + 0.088, 9.44), (0.095, 0.05, 0.095), cherry, segments=18, rings=10)
B.ring_torus("clockwork_pendulum_bob_ring", (PEND_X, GY + 0.07, 9.44), 0.115, 0.022, porcelain, segments=28, sides=8, axis="Y")
# escapement anchor bridge above the small wheels
pts = [(-0.42, GY + 0.19, GZ + 0.39), (-0.30, GY + 0.21, GZ + 0.52), (0.06, GY + 0.21, GZ + 0.545), (0.37, GY + 0.17, GZ + 0.42)]
B.tube("clockwork_anchor_bridge", pts, [0.036, 0.046, 0.046, 0.034], 8, gold, smooth=True)
for i, (xx, zz) in enumerate([(-0.42, GZ + 0.39), (0.37, GZ + 0.42), (0.06, GZ + 0.545)]):
    B.sphere_uv(f"clockwork_anchor_pin_{i}", (xx, GY + 0.195, zz), (0.042, 0.036, 0.048), porcelain, segments=10, rings=6)

# ---------- third stage: chocolate-dial clock chamber ----------------------
B.set_collection("13_ClockChamber")
S3Z0 = 12.52
S3H = 3.76
B.box("clock_chamber_body", (0, TY, S3Z0 + S3H / 2), (2.46, 2.46, S3H), cream, bevel=0.085, segments=2)
S3F = TY + 1.23
for sx in (-1, 1):
    for sy in (-1, 1):
        # engaged cocoa corner colonnettes with gilt caps
        xx, yy = sx * 1.16, TY + sy * 1.16
        B.box(f"clock_chamber_corner_pier_{sx}_{sy}", (xx, yy, S3Z0 + S3H / 2), (0.19, 0.19, S3H + 0.06), choco, bevel=0.045, segments=2)
        for zz in (S3Z0 + 0.15, S3Z0 + S3H - 0.15):
            B.box(f"clock_chamber_corner_band_{sx}_{sy}_{zz}", (xx, yy, zz), (0.25, 0.25, 0.13), gold, bevel=0.04, segments=2)
for sx in (-1, 1):
    # fluted side pilasters framing the dial and rose sugar swags
    B.box(f"clock_chamber_side_pilaster_{sx}", (sx * 1.105, S3F + 0.015, S3Z0 + S3H / 2), (0.14, 0.11, S3H - 0.16), porcelain, bevel=0.04, segments=2)
# top and bottom gold fillets of the clock storey
for zz, hh, mat in [(S3Z0 + 0.04, 0.13, gold), (S3Z0 + S3H - 0.04, 0.13, gold), (S3Z0 + 0.18, 0.055, rose), (S3Z0 + S3H - 0.18, 0.055, rose)]:
    B.box(f"clock_chamber_fillet_{zz}_{hh}", (0, TY, zz), (2.58, 2.58, hh), mat, bevel=0.035, segments=2)
CZ = 14.14
YT = S3F + 0.025
# face backing ring, truffle dial and raised gilt bezel
round_disc("clock_dial_backing", (0, S3F + 0.045, CZ), 1.16, 0.10, cocoa, normal=(0, 1, 0), sides=72, bevel=0.035)
round_disc("clock_dial_porcelain_fillet", (0, S3F + 0.102, CZ), 1.085, 0.055, porcelain, normal=(0, 1, 0), sides=72, bevel=0.022)
round_disc("clock_dial_truffle_face", (0, S3F + 0.132, CZ), 1.015, 0.050, truffle, normal=(0, 1, 0), sides=72, bevel=0.018)
B.ring_torus("clock_bezel_gold_outer", (0, S3F + 0.175, CZ), 1.155, 0.086, gold, segments=96, sides=12, axis="Y")
B.ring_torus("clock_bezel_gold_inner", (0, S3F + 0.168, CZ), 0.845, 0.024, gold, segments=96, sides=8, axis="Y")
B.ring_torus("clock_bezel_rose_chapter", (0, S3F + 0.164, CZ), 0.745, 0.022, rose, segments=96, sides=8, axis="Y")
# beaded outer bezel: 36 alternated sugar pearls & rose jewels
for k in range(36):
    a = TAU * k / 36
    rr = 1.238
    mat = porcelain if k % 2 else (gold if k % 6 else glass_rose)
    B.sphere_uv(f"clock_bezel_pearl_{k}", (math.cos(a) * rr, S3F + 0.15, CZ + math.sin(a) * rr), (0.060, 0.048, 0.060), mat, segments=12, rings=7)
# minute / five-minute track
YTICK = S3F + 0.166
for k in range(60):
    a = TAU * k / 60
    major = k % 5 == 0
    rr = 0.918 if major else 0.928
    L = 0.130 if major else 0.058
    W = 0.040 if major else 0.017
    B.box(f"clock_tick_{k}", (math.sin(a) * rr, YTICK, CZ + math.cos(a) * rr), (W, 0.032, L), gold if major else porcelain, rot=(0, a, 0), bevel=0.008 if major else 0.003, segments=1)
# finely drawn concentric guilloche rings in the dial field
for rr, mm, mat in [(0.805, 0.011, gold), (0.475, 0.010, rose), (0.415, 0.008, gold)]:
    B.ring_torus(f"clock_dial_ring_{rr}", (0, S3F + 0.162, CZ), rr, mm, mat, segments=80, sides=6, axis="Y")
# twelve raised gilt Roman numerals, upright and readable from +Y
ROMAN = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
NR = 0.635
YTXT = S3F + 0.17
for k, label in enumerate(ROMAN):
    a = TAU * k / 12
    size = 0.168 if len(label) <= 2 else (0.146 if len(label) == 3 else 0.132)
    obj = lean_text(f"clock_numeral_{k:02d}", label, (math.sin(a) * NR, YTXT, CZ + math.cos(a) * NR), (PI / 2, 0, PI), size, gold, font_path=FONT, extrude=0.030, res=2)
# sugar stars in the quarters between numerals
for k in range(12):
    a = TAU * (k + 0.5) / 12
    r = 0.635 if k % 2 == 0 else 0.56
    B.sphere_uv(f"clock_dial_star_{k}", (math.sin(a) * r, S3F + 0.17, CZ + math.cos(a) * r), (0.028, 0.018, 0.042 if k % 2 == 0 else 0.028), porcelain if k % 2 else glass_rose, segments=8, rings=5)
# crown emblem with sugar-star above the XII
for k in range(8):
    a = TAU * k / 8
    B.sphere_uv(f"clock_dial_rosette_{k}", (math.sin(PI / 12) * 0, S3F + 0.168, CZ), (0.0, 0.0, 0.0), gold, segments=4, rings=2) if k == 0 else None


def clock_hand(name, angle, length, mat, base_y, width=1.0, style="minute"):
    U = (math.cos(angle), 0, -math.sin(angle))
    V = (math.sin(angle), 0, math.cos(angle))
    N = (0, 1, 0)
    if style == "minute":
        out = [(-0.050, -0.20), (-0.078, -0.12), (-0.035, -0.04), (-0.042, 0.0), (-0.058, 0.22), (-0.024, 0.27), (-0.070, length * 0.62), (-0.125, length * 0.71), (-0.062, length * 0.78), (-0.020, length * 0.955), (0.0, length), (0.020, length * 0.955), (0.062, length * 0.78), (0.125, length * 0.71), (0.070, length * 0.62), (0.024, 0.27), (0.058, 0.22), (0.042, 0.0), (0.035, -0.04), (0.078, -0.12), (0.050, -0.20), (0.0, -0.27)]
    else:
        out = [(-0.072, -0.22), (-0.092, -0.12), (-0.048, -0.03), (-0.074, 0.04), (-0.098, 0.22), (-0.062, 0.29), (-0.115, length * 0.56), (-0.165, length * 0.66), (-0.095, length * 0.72), (-0.034, length * 0.93), (0.0, length), (0.034, length * 0.93), (0.095, length * 0.72), (0.165, length * 0.66), (0.115, length * 0.56), (0.062, 0.29), (0.098, 0.22), (0.074, 0.04), (0.048, -0.03), (0.092, -0.12), (0.072, -0.22), (0.0, -0.29)]
    pts = [(u * width, v) for u, v in out]
    B.extrude_poly(name, pts, 0.060, mat, origin=(0, base_y, CZ), U=U, V=V, N=N, bevel=0.022, segments=2)
    # gilded inner inlay ridge following the radial stem
    pts2 = [(-0.017, 0.14), (-0.010, length * 0.56), (0.0, length * 0.69), (0.010, length * 0.56), (0.017, 0.14), (0.0, 0.10)]
    B.extrude_poly(name + "_inlay", pts2, 0.028, porcelain if mat is gold else gold, origin=(0, base_y + 0.032, CZ), U=U, V=V, N=N, bevel=0.008, segments=2)

# 10:10 - the traditional welcoming time. Angles clockwise from twelve.
MIN_ANGLE = math.radians(60.0)
HOUR_ANGLE = math.radians(305.0)
HAND_Y = S3F + 0.185
clock_hand("clock_hand_minute", MIN_ANGLE, 0.755, gold, HAND_Y + 0.035, width=1.0, style="minute")
clock_hand("clock_hand_hour", HOUR_ANGLE, 0.525, gold, HAND_Y + 0.085, width=1.04, style="hour")
# centre cap and sugar jewel
B.ring_torus("clock_hand_boss_gold", (0, HAND_Y + 0.185, CZ), 0.165, 0.032, gold, segments=36, sides=8, axis="Y")
B.sphere_uv("clock_hand_boss_rose", (0, HAND_Y + 0.198, CZ), (0.080, 0.045, 0.080), cherry, segments=20, rings=12)
B.ring_torus("clock_hand_boss_ring", (0, HAND_Y + 0.185, CZ), 0.125, 0.028, porcelain, segments=32, sides=8, axis="Y")
for k in range(8):
    a = TAU * k / 8
    B.sphere_uv(f"clock_hand_boss_bead_{k}", (math.cos(a) * 0.155, HAND_Y + 0.172, CZ + math.sin(a) * 0.155), (0.026, 0.022, 0.026), gold, segments=8, rings=5)
# maker's small brass cartouche on the dial below the centre
round_disc("clock_dial_cartouche", (0, S3F + 0.175, CZ - 0.31), 0.0, 0.0, gold, normal=(0, 1, 0), sides=8) if False else None
B.box("clock_dial_cartouche", (0, S3F + 0.178, CZ - 0.285), (0.36, 0.034, 0.085), gold, bevel=0.026, segments=2)
lean_text("clock_dial_cartouche_text", "SWEETS & CO", (0, S3F + 0.201, CZ - 0.285), (PI / 2, 0, PI), 0.061, choco, font_path=FONT, extrude=0.010, res=1)

# candy banners hanging either side of the clockwork on the rose stage
for sx in (-1, 1):
    build_banner(f"tower_banner_{sx}", sx * 0.925, S2F + 0.045, 12.20, 0.34, 1.27, cloth_mint if sx < 0 else cloth_gold, cloth_gold if sx < 0 else cloth_mint, notch=0.28, cols=5, rows=12, emblem=True)

# ---------- belfry: terrace, balustrade, octagonal glazed lantern ----------
B.set_collection("14_Belfry")
EBZ = 16.30
B.box("belfry_terrace_cream", (0, TY, EBZ + 0.045), (2.94, 2.94, 0.22), cream, bevel=0.09, segments=3)
B.box("belfry_terrace_rose", (0, TY, EBZ + 0.175), (2.72, 2.72, 0.10), rose, bevel=0.045, segments=2)
B.box("belfry_terrace_gold_bead", (0, TY, EBZ + 0.115), (2.982, 2.982, 0.050), gold, bevel=0.022, segments=2)
B.set_collection("15_BelfryBalustrade")
BZ = EBZ + 0.225
for k in range(11):
    baluster(f"belfry_front_baluster_{k}", -1.24 + k * 0.248, TY + 1.30, BZ, 0.36, porcelain if k % 2 else cream, r=0.060)
B.box("belfry_front_rail_base", (0, TY + 1.30, BZ + 0.035), (2.74, 0.17, 0.075), cream, bevel=0.03, segments=2)
B.box("belfry_front_rail_top", (0, TY + 1.30, BZ + 0.395), (2.80, 0.19, 0.085), gold, bevel=0.038, segments=2)
for sx in (-1, 1):
    for k in range(4):
        baluster(f"belfry_side_baluster_{sx}_{k}", sx * 1.30, TY + 1.06 - 0.245 * (k + 1), BZ, 0.36, porcelain, r=0.058)
    B.box(f"belfry_side_rail_base_{sx}", (sx * 1.30, TY, BZ + 0.035), (0.17, 2.74, 0.075), cream, bevel=0.03, segments=2)
    B.box(f"belfry_side_rail_top_{sx}", (sx * 1.30, TY, BZ + 0.395), (0.19, 2.80, 0.085), gold, bevel=0.038, segments=2)
    B.box(f"belfry_back_rail_base_{sx}", (sx * 0.29, TY - 1.30, BZ + 0.035), (0.62, 0.17, 0.075), cream, bevel=0.03, segments=2)
    B.box(f"belfry_back_rail_top_{sx}", (sx * 0.29, TY - 1.30, BZ + 0.395), (0.62, 0.19, 0.085), gold, bevel=0.038, segments=2)
for sx in (-1, 1):
    for sy in (-1, 1):
        B.lathe(f"belfry_corner_post_{sx}_{sy}", [(0.0, 0.0), (0.115, 0.0), (0.12, 0.05), (0.085, 0.085), (0.070, 0.24), (0.085, 0.32), (0.125, 0.39), (0.12, 0.455), (0.0, 0.48)], 16, porcelain, center=(sx * 1.30, TY + sy * 1.30, BZ), smooth=True)
        B.sphere_uv(f"belfry_corner_gumdrop_{sx}_{sy}", (sx * 1.30, TY + sy * 1.30, BZ + 0.535), (0.105, 0.105, 0.125), [lemon, berry, mint_glaze, orange][(sx + 1) + (sy + 1) // 2], segments=16, rings=9)

# octagonal lantern, radius 1.02, from z=16.62 to 19.0
BFZ0 = 16.62
BFZ1 = 18.94
B.set_collection("16_BelfryLantern")
OCT_R = 1.01
OCT_A = PI / 8
# translucent honey glass drum (seen between the 8 freed columns)
B.lathe("belfry_glass_drum", [(0.0, BFZ0 + 0.02), (0.86, BFZ0 + 0.02), (0.86, BFZ1 - 0.04), (0.0, BFZ1 - 0.04)], 8, belfry_glass, center=(0, TY, 0), smooth=False, start_angle=OCT_A)
B.lathe("belfry_gold_floor", [(0.0, 0.0), (0.93, 0.0), (0.95, 0.055), (0.86, 0.09), (0.0, 0.09)], 8, gold, center=(0, TY, BFZ0 - 0.015), smooth=False, start_angle=OCT_A)
for k in range(8):
    a = OCT_A + k * TAU / 8
    xx, yy = math.cos(a) * OCT_R, TY + math.sin(a) * OCT_R
    # slim sugar-marble shafts with gold bases and chocolate capitals
    B.lathe(f"belfry_col_base_{k}", [(0.0, 0.0), (0.145, 0.0), (0.155, 0.045), (0.10, 0.095), (0.085, 0.13), (0.0, 0.13)], 16, gold, center=(xx, yy, BFZ0), smooth=True)
    B.lathe(f"belfry_col_shaft_{k}", [(0.0, 0.0), (0.082, 0.0), (0.074, 0.55), (0.076, 1.2), (0.084, 1.85), (0.092, 1.99), (0.0, 1.99)], 18, porcelain, center=(xx, yy, BFZ0 + 0.125), smooth=True, radial_fn=lambda a, j, z: 1 + 0.06 * math.cos(8 * a))
    B.lathe(f"belfry_col_capital_{k}", [(0.0, 0.0), (0.092, 0.0), (0.10, 0.065), (0.15, 0.105), (0.16, 0.165), (0.085, 0.19), (0.0, 0.19)], 16, choco, center=(xx, yy, BFZ1 - 0.32), smooth=True)
    # little sugar-crystal drops on the capitals
    B.sphere_uv(f"belfry_col_bud_{k}", (xx, yy, BFZ1 - 0.085), (0.060, 0.060, 0.070), gold, segments=12, rings=7)
# octagonal arch-lintel ring beams
def oct_ring(radius, z):
    return [(math.cos(OCT_A + k * TAU / 8) * radius, TY + math.sin(OCT_A + k * TAU / 8) * radius, z) for k in range(8)]
B.tube("belfry_lintel_lower", oct_ring(OCT_R, BFZ1 - 0.08), 0.085, 8, cream, smooth=False, closed=True)
B.tube("belfry_lintel_gold", oct_ring(OCT_R, BFZ0 + 0.20), 0.040, 8, gold, smooth=False, closed=True)
# gilded ogee arches over the four front cardinal panels, with sugar-star keystones
for k in range(8):
    a = OCT_A + (k + 0.5) * TAU / 8
    mx, my = math.cos(a) * 0.87, TY + math.sin(a) * 0.87
    if math.sin(a) > -0.45:
        pts = [(math.cos(a) * 0.87 - math.sin(a) * 0.235, TY + math.sin(a) * 0.87 + math.cos(a) * 0.235, BFZ0 + 0.52), (mx - math.sin(a) * 0.16, my + math.cos(a) * 0.16, BFZ0 + 1.26), (mx - math.sin(a) * 0.075, my + math.cos(a) * 0.075, BFZ0 + 1.69), (mx, my, BFZ0 + 1.82), (mx + math.sin(a) * 0.075, my - math.cos(a) * 0.075, BFZ0 + 1.69), (mx + math.sin(a) * 0.16, my - math.cos(a) * 0.16, BFZ0 + 1.26), (math.cos(a) * 0.87 + math.sin(a) * 0.235, TY + math.sin(a) * 0.87 - math.cos(a) * 0.235, BFZ0 + 0.52)]
        B.tube(f"belfry_ogee_arch_{k}", pts, 0.036, 7, gold, smooth=True)
        B.sphere_uv(f"belfry_arch_star_{k}", (mx, my, BFZ0 + 1.82), (0.074, 0.074, 0.090), cream, segments=12, rings=7)

# the great bell, yoke, clapper and bell rope inside
B.set_collection("17_BelfryBell")
BELL_C = (0.0, TY, 17.02)
bell_prof = [(0.0, 0.0), (0.365, 0.0), (0.375, 0.018), (0.355, 0.042), (0.318, 0.072), (0.305, 0.115), (0.280, 0.20), (0.245, 0.30), (0.200, 0.40), (0.150, 0.48), (0.105, 0.535), (0.075, 0.57), (0.068, 0.62), (0.10, 0.65), (0.11, 0.70), (0.07, 0.74), (0.0, 0.76)]
B.lathe("belfry_great_bell", bell_prof, 40, gold, center=BELL_C, smooth=True)
for zz, rr, mm, mat in [(0.045, 0.364, 0.022, brass), (0.17, 0.301, 0.022, brass), (0.42, 0.185, 0.019, cream)]:
    B.ring_torus(f"belfry_bell_band_{zz}", (0, TY, BELL_C[2] + zz), rr, mm, mat, segments=40, sides=8)
B.sphere_uv("belfry_bell_clapper", (0, TY, BELL_C[2] + 0.12), (0.075, 0.075, 0.085), choco, segments=14, rings=8)
B.tube("belfry_bell_clapper_rod", [(0, TY, BELL_C[2] + 0.14), (0, TY, BELL_C[2] + 0.66)], 0.027, 7, choco, smooth=True)
# timber yoke across the top, with gilt end caps
YKZ = BELL_C[2] + 0.765
B.box("belfry_bell_yoke", (0, TY, YKZ), (1.46, 0.19, 0.17), choco, bevel=0.055, segments=2)
for sx in (-1, 1):
    B.sphere_uv(f"belfry_yoke_cap_{sx}", (sx * 0.75, TY, YKZ), (0.085, 0.10, 0.11), gold, segments=14, rings=8)
B.box("belfry_bell_crown_strap", (0, TY, YKZ - 0.10), (0.24, 0.25, 0.12), brass, bevel=0.035, segments=2)
B.tube("belfry_bell_hanger", [(0, TY, YKZ + 0.05), (0, TY, BFZ1 - 0.02)], 0.030, 7, brass, smooth=True)
# bell rope hanging down and gently knotted
pts = [(0.45, TY, YKZ - 0.03), (0.44, TY, 17.55), (0.40, TY + 0.03, 17.0), (0.36, TY + 0.05, 16.65)]
B.tube("belfry_bell_rope", pts, 0.024, 6, cloth_gold, smooth=True)
for k in range(3):
    B.sphere_uv(f"belfry_bell_rope_knot_{k}", (0.397 + k * 0.008, TY + 0.035, 16.98 - k * 0.055), (0.042, 0.042, 0.046), gold, segments=10, rings=6)

# ---------- eaves and the great piped meringue onion dome ----------
B.set_collection("18_TowerDome")
EVZ = 19.02
B.lathe("tower_eaves_octagonal_cream", [(0.0, 0.0), (1.44, 0.0), (1.44, 0.085), (1.34, 0.15), (1.18, 0.20), (0.0, 0.25)], 8, cream, center=(0, TY, EVZ), smooth=False, start_angle=OCT_A)
B.lathe("tower_eaves_gold_cornice", [(1.23, 0.0), (1.47, 0.0), (1.49, 0.06), (1.44, 0.10), (1.22, 0.105)], 48, gold, center=(0, TY, EVZ - 0.025), smooth=True)
B.ring_torus("tower_eaves_pearl_row", (0, TY, EVZ + 0.015), 1.455, 0.047, porcelain, segments=64, sides=8)
DOME_Z = EVZ + 0.185
dome2 = [(1.10, 0.0), (1.20, 0.06), (1.27, 0.20), (1.30, 0.36), (1.28, 0.54), (1.20, 0.74), (1.08, 0.94), (0.94, 1.13), (0.79, 1.31), (0.63, 1.48), (0.49, 1.64), (0.36, 1.80), (0.25, 1.97), (0.17, 2.16), (0.105, 2.36), (0.064, 2.56), (0.030, 2.76), (0.0, 2.96)]
B.lathe("tower_onion_dome_cream", dome2, 80, cream, center=(0, TY, DOME_Z), smooth=True, radial_fn=lambda a, j, z: 1 + 0.040 * math.cos(12 * a), twist=0.028)
B.ring_torus("tower_dome_base_gold", (0, TY, DOME_Z + 0.065), 1.225, 0.055, gold, segments=80, sides=10)
# twelve plump piped sugar ropes climbing the dome in candy stripes
for k in range(12):
    a0 = TAU * k / 12
    pts, radii = [], []
    for j in range(30):
        t = j / 29
        idx = min(int(t * (len(dome2) - 1)), len(dome2) - 2)
        f = t * (len(dome2) - 1) - idx
        r = dome2[idx][0] + (dome2[idx + 1][0] - dome2[idx][0]) * f
        z = dome2[idx][1] + (dome2[idx + 1][1] - dome2[idx][1]) * f
        a = a0 + t * 1.2
        pts.append((math.cos(a) * r * 1.055, TY + math.sin(a) * r * 1.055, DOME_Z + z + 0.012))
        radii.append(0.072 * (1 - 0.55 * t) + 0.012)
    B.tube(f"tower_dome_piped_rib_{k}", pts, radii, 8, rose if k % 2 == 0 else porcelain, smooth=True)
# gold band around the widest point, studded with candy jewels
B.ring_torus("tower_dome_gold_band", (0, TY, DOME_Z + 0.415), 1.318, 0.040, gold, segments=88, sides=8)
for k in range(24):
    a = TAU * k / 24
    B.sphere_uv(f"tower_dome_band_jewel_{k}", (math.cos(a) * 1.34, TY + math.sin(a) * 1.34, DOME_Z + 0.415), (0.058, 0.058, 0.068), [lemon, mint_glaze, berry, porcelain][k % 4], segments=12, rings=7)
# meringue rosette ring around the lantern
for k in range(8):
    a = TAU * k / 8
    B.lathe(f"tower_dome_rosette_{k}", [(0.0, 0.0), (0.11, 0.02), (0.135, 0.10), (0.10, 0.19), (0.045, 0.27), (0.018, 0.30), (0.0, 0.325)], 12, rose if k % 2 else cream, center=(math.cos(a + PI / 8) * 0.52, TY + math.sin(a + PI / 8) * 0.52, DOME_Z + 1.60), smooth=True)
# sugar-star finial, star-topped needle spire
TOPZ = DOME_Z + 2.96
B.lathe("tower_finial_collar", [(0.0, 0.0), (0.12, 0.0), (0.135, 0.035), (0.11, 0.075), (0.075, 0.10), (0.10, 0.14), (0.115, 0.185), (0.065, 0.225), (0.0, 0.23)], 26, gold, center=(0, TY, TOPZ - 0.035), smooth=True)
STARZ = TOPZ + 0.45
for k in range(16):
    a = TAU * k / 16
    r1 = 0.105
    r2 = 0.46 if k % 2 == 0 else 0.29
    B.crystal(f"tower_finial_star_ray_{k}", (math.cos(a) * r1, TY + math.sin(a) * r1, STARZ), (math.cos(a) * 0.94, math.sin(a) * 0.94, 0.24 if k % 2 == 0 else -0.03), r2 - r1, 0.074 if k % 2 == 0 else 0.052, 5, gold if k % 2 == 0 else rose, seed=8800 + k, twist=0.35, rough=0.09)
B.sphere_uv("tower_finial_star_heart", (0, TY, STARZ), (0.185, 0.185, 0.185), star_glow, segments=24, rings=14)
B.lathe("tower_finial_needle", [(0.082, 0.0), (0.060, 0.13), (0.040, 0.33), (0.022, 0.57), (0.010, 0.78), (0.0, 0.94)], 16, gold, center=(0, TY, STARZ + 0.12), smooth=True)
B.sphere_uv("tower_finial_needle_pearl", (0, TY, STARZ + 0.74), (0.070, 0.070, 0.078), rose, segments=16, rings=9)

# ===========================================================================
# 5. STREET LANTERNS ON THE PODIUM CORNERS
# ===========================================================================
B.set_collection("19_Lanterns")
for sx in (-1, 1):
    px, py = sx * 4.12, 3.10
    B.box(f"street_lantern_plinth_{sx}", (px, py, 0.47), (0.52, 0.52, 0.16), cream, bevel=0.06, segments=2)
    B.lathe(f"street_lantern_post_{sx}", [(0.0, 0.0), (0.19, 0.0), (0.20, 0.075), (0.14, 0.13), (0.105, 0.25), (0.085, 0.65), (0.075, 1.55), (0.095, 1.62), (0.13, 1.68), (0.105, 1.74), (0.075, 1.80), (0.065, 2.26), (0.12, 2.32), (0.125, 2.37), (0.0, 2.37)], 18, cream if True else rose, center=(px, py, 0.52), smooth=True, radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(10 * a))
    for zz in (0.74, 1.50, 2.16, 2.80):
        B.ring_torus(f"street_lantern_post_gold_{sx}_{zz}", (px, py, zz), 0.095 if zz > 1.0 else 0.13, 0.032, gold, segments=24, sides=8)
    # outward-scrolling bracket toward the stair / street centre
    hx = px - sx * 0.38
    pts = [(px, py, 2.61), (px - sx * 0.09, py, 2.86), (px - sx * 0.22, py, 2.99), (hx + sx * 0.04, py, 3.02), (hx, py, 2.965), (hx, py, 2.93)]
    B.tube(f"street_lantern_bracket_{sx}", pts, [0.045, 0.042, 0.038, 0.035, 0.03, 0.026], 8, brass, smooth=True)
    # small scroll beneath
    pts2 = [(px - sx * 0.06, py, 2.47), (px - sx * 0.12, py, 2.60), (px - sx * 0.23, py, 2.65), (px - sx * 0.30, py, 2.60), (px - sx * 0.285, py, 2.55)]
    B.tube(f"street_lantern_scroll_{sx}", pts2, [0.028, 0.035, 0.036, 0.030, 0.024], 7, gold, smooth=True)
    B.sphere_uv(f"street_lantern_post_finial_{sx}", (px, py, 3.56), (0.135, 0.135, 0.16), lemon if sx < 0 else berry, segments=20, rings=12)
    lantern(f"street_lantern_{sx}", (hx, py, 2.93), 0.54, 0.155, lantern_honey if sx < 0 else lantern_rose, brass, gold, sides=8, drop=0.07)

# ===========================================================================
# 6. SAVE, EXPORT AND REVIEW PLATES
# ===========================================================================
finish(NAME, [
    {"name": "hero", "pos": (13.8, 32.5, 13.2), "target": (0.25, 0.0, 10.55), "lens": 36, "samples": 36},
    {"name": "clockface_detail", "pos": (1.4, 9.0, 14.6), "target": (0.0, 1.2, 14.28), "lens": 52, "samples": 36},
    {"name": "entrance_detail", "pos": (3.2, 11.6, 3.1), "target": (0.0, 2.6, 2.75), "lens": 41, "samples": 34},
    {"name": "clockwork_detail", "pos": (1.1, 5.2, 10.65), "target": (0.0, 1.06, 10.55), "lens": 52, "samples": 34},
], ground_color=(0.20, 0.25, 0.24), sun_color=(1.0, 0.83, 0.68), sun_energy=3.15, sky=(0.44, 0.42, 0.62), exposure=0.05)
