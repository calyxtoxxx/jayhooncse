"""ATLAS Phase 2: Phase2_CandyFountain - the Candy Kingdom soda fountain.

Run: blender.exe -b -P atlas/benchmark/phase2/scripts/candy_fountain.py
Authoring axes: X horizontal, +Y front (glTF -Z), Z up, origin at ground centre.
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

NAME = "Phase2_CandyFountain"
ROOT = B.reset(NAME, seed=4401)
bp, fl = B.pbr, B.flat
RR = random.Random(4417)
TAU = math.tau

# Budget guards: cap tessellation on tiny, distant ornament without touching the
# silhouette-critical profiles.  All helpers still author full UV-mapped meshes.
_lathe0, _tube0, _sphere0, _ring0 = B.lathe, B.tube, B.sphere_uv, B.ring_torus
B.lathe = lambda name, profile, segments, mat, *a, **k: _lathe0(name, profile, min(segments, 64), mat, *a, **k)
B.tube = lambda name, points, radii, sides, mat, *a, **k: _tube0(name, points, radii, min(sides, 7), mat, *a, **k)
B.sphere_uv = lambda name, center, scale, mat, segments=24, rings=14, *a, **k: _sphere0(name, center, scale, mat, segments=min(segments, 14), rings=min(rings, 8), *a, **k)
B.ring_torus = lambda name, center, major, minor, mat, segments=32, sides=10, *a, **k: _ring0(name, center, major, minor, mat, segments=min(segments, 44), sides=min(sides, 7), *a, **k)

# ---------------------------------------------------------------------------
# Materials (existing atlas/benchmark/textures/candy sets + new sugar marble)
# ---------------------------------------------------------------------------
wafer = bp("bench_p2f_wafer", "candy", "wafer_biscuit", rough=0.70, normal_strength=1.1, uv_tile=1.6)
cocoa = bp("bench_p2f_cocoa", "candy", "cocoa_biscuit", rough=0.72, normal_strength=1.0, uv_tile=1.4)
choco = bp("bench_p2f_chocolate", "candy", "chocolate_wood", rough=0.50, normal_strength=0.8, uv_tile=1.3)
cream = bp("bench_p2f_frosting_cream", "candy", "frosting_cream", rough=0.40, normal_strength=0.45, uv_tile=1.1)
rose = bp("bench_p2f_frosting_rose", "candy", "frosting_rose", rough=0.40, normal_strength=0.45, uv_tile=1.1)
mint = bp("bench_p2f_frosting_mint", "candy", "frosting_mint", rough=0.40, normal_strength=0.45, uv_tile=1.1)
lilac = bp("bench_p2f_frosting_lilac", "candy", "frosting_lilac", rough=0.40, normal_strength=0.45, uv_tile=1.1)
marble = bp("bench_p2f_sugar_marble", TEXFOLDER, "sugar_marble", rough=0.28, normal_strength=0.55, uv_tile=1.0)

gold = fl("bench_p2f_gold", (0.88, 0.58, 0.18), rough=0.22, metal=0.85)
brass = fl("bench_p2f_brass", (0.72, 0.46, 0.15), rough=0.27, metal=0.82)
porcelain = fl("bench_p2f_porcelain", (0.96, 0.92, 0.85), rough=0.18, coat=0.6)
pepper_red = fl("bench_p2f_peppermint_red", (0.72, 0.035, 0.07), rough=0.26, coat=0.5)
pepper_mint = fl("bench_p2f_peppermint_mint", (0.16, 0.62, 0.48), rough=0.26, coat=0.5)
pepper_lilac = fl("bench_p2f_peppermint_lilac", (0.50, 0.26, 0.72), rough=0.26, coat=0.5)
pepper_cream = fl("bench_p2f_peppermint_cream", (0.98, 0.92, 0.84), rough=0.32, coat=0.35)
cherry = fl("bench_p2f_cherry", (0.55, 0.02, 0.05), rough=0.10, coat=0.95)
cherry_blush = fl("bench_p2f_cherry_blush", (0.86, 0.10, 0.16), rough=0.15, coat=0.7)
lemon_glaze = fl("bench_p2f_lemon_gumdrop", (0.98, 0.72, 0.12), rough=0.13, coat=0.85)
orange_glaze = fl("bench_p2f_orange_gumdrop", (0.98, 0.38, 0.08), rough=0.13, coat=0.85)
berry_glaze = fl("bench_p2f_berry_gumdrop", (0.78, 0.07, 0.22), rough=0.13, coat=0.85)
mint_glaze = fl("bench_p2f_mint_gumdrop", (0.20, 0.76, 0.52), rough=0.13, coat=0.85)
jelly_rose = fl("bench_p2f_soda_rose", (0.98, 0.48, 0.58), rough=0.06, coat=1.0)
jelly_mint = fl("bench_p2f_soda_mint", (0.42, 0.90, 0.74), rough=0.06, coat=1.0)
jelly_lilac = fl("bench_p2f_soda_lilac", (0.72, 0.48, 0.92), rough=0.06, coat=1.0)
soda_foam = fl("bench_p2f_soda_foam", (1.0, 0.92, 0.88), rough=0.22, coat=0.4)
orb_glow = fl("bench_p2f_cherry_orb_glow", (0.56, 0.012, 0.035), rough=0.10, coat=1.0, emit_color=(1.0, 0.035, 0.055), emit_strength=0.95)
lantern_honey = fl("bench_p2f_lantern_honey", (1.0, 0.74, 0.36), rough=0.18, emit_color=(1.0, 0.50, 0.16), emit_strength=1.5)
lantern_rose = fl("bench_p2f_lantern_rose", (1.0, 0.52, 0.60), rough=0.18, emit_color=(1.0, 0.24, 0.34), emit_strength=1.35)

# ===========================================================================
# 1. STEPPED MARBLE PLINTH
# ===========================================================================
B.set_collection("01_Plinth")
def scallop(n, amp):
    return lambda a, j, z: 1 + amp * math.cos(n * a)

B.lathe("plinth_lower_cream", [(0.0, 0.0), (3.14, 0.0), (3.20, 0.05), (3.20, 0.16), (3.15, 0.22), (3.08, 0.24), (0.0, 0.24)], 96, cream, radial_fn=scallop(32, 0.006), smooth=True)
B.lathe("plinth_upper_marble", [(0.0, 0.24), (3.08, 0.24), (3.06, 0.29), (3.00, 0.37), (2.94, 0.42), (2.90, 0.47), (0.0, 0.47)], 96, marble, smooth=True)
# beaded rope around both plinth risers
pts = [(math.cos(TAU * k / 128) * (3.17 + 0.012 * math.cos(32 * TAU * k / 128)), math.sin(TAU * k / 128) * (3.17 + 0.012 * math.cos(32 * TAU * k / 128)), 0.095) for k in range(128)]
B.tube("plinth_rope_lower", pts, 0.060, 8, rose, smooth=True, closed=True)
pts = [(math.cos(TAU * k / 128) * (3.035 + 0.006 * math.cos(32 * TAU * k / 128)), math.sin(TAU * k / 128) * (3.035 + 0.006 * math.cos(32 * TAU * k / 128)), 0.315) for k in range(128)]
B.tube("plinth_rope_upper", pts, 0.050, 8, gold, smooth=True, closed=True)
# radial marble inlay petal insets on the step top (visible apron between basin and edge)
for k in range(16):
    a = TAU * (k + 0.5) / 16
    cx, cy = math.cos(a) * 2.905, math.sin(a) * 2.905
    B.box(f"plinth_inlay_petal_{k}", (cx, cy, 0.466), (0.34, 0.11, 0.025), rose if k % 2 else mint, rot=(0, 0, a + PI / 2), bevel=0.012, segments=2)
    B.sphere_uv(f"plinth_inlay_bead_{k}", (math.cos(a) * 2.68, math.sin(a) * 2.68, 0.468), (0.045, 0.045, 0.025), gold, segments=10, rings=6)

# ===========================================================================
# 2. LOWER BASIN - scalloped rose macaron bowl on a fluted socle
# ===========================================================================
B.set_collection("02_LowerBasin")
SOCLE = [(0.0, 0.42), (0.98, 0.42), (1.06, 0.47), (1.08, 0.54), (1.02, 0.60), (0.90, 0.66), (0.83, 0.76), (0.82, 0.84), (0.88, 0.92), (0.94, 0.98), (0.90, 1.04), (0.70, 1.04), (0.0, 1.04)]
B.lathe("socle_fluted", SOCLE, 96, rose, radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(16 * a) * (1 if 0.58 < z < 1.0 else 0.2), smooth=True)
B.ring_torus("socle_gold_foot", (0, 0, 0.475), 1.065, 0.042, gold, segments=64, sides=8)
B.ring_torus("socle_gold_neck", (0, 0, 0.985), 0.935, 0.036, gold, segments=64, sides=8)

LIP_R = 2.72
AMP = 0.04
basin_prof = [(0.66, 0.48), (0.95, 0.52), (1.30, 0.585), (1.72, 0.635), (2.12, 0.715), (2.42, 0.835), (2.62, 0.99), (2.72, 1.14), (2.78, 1.24), (2.76, 1.31), (2.68, 1.355), (2.60, 1.32), (2.52, 1.22), (2.40, 1.08), (2.15, 0.95), (1.75, 0.86), (1.35, 0.84), (1.05, 0.87), (0.68, 0.89), (0.30, 0.89)]
B.lathe("lower_bowl_macaron", basin_prof, 128, rose, radial_fn=scallop(16, AMP), smooth=True)
# cream "ganache" belt following the scalloped exterior, and a lower cream piping line
for zz, rr, minor, mat, nm in [(0.99, 2.57, 0.070, cream, "ganache_welt"), (0.60, 1.42, 0.055, cream, "foot_piping"), (1.24, 2.755, 0.075, gold, "gilt_lip_bead")]:
    pts = [(math.cos(TAU * k / 128) * rr * (1 + AMP * math.cos(16 * TAU * k / 128)) * 1.012, math.sin(TAU * k / 128) * rr * (1 + AMP * math.cos(16 * TAU * k / 128)) * 1.012, zz + 0.03 * math.cos(16 * TAU * k / 128)) for k in range(128)]
    B.tube(f"lower_{nm}", pts, minor, 8, mat, smooth=True, closed=True)
# sixteen raised fluted ribs in the scallop valleys
ribprof = basin_prof[:10]
for k in range(16):
    a = TAU * (k + 0.5) / 16
    fr = (1 + AMP * math.cos(16 * a)) * 1.015
    pts = [(math.cos(a) * r * fr, math.sin(a) * r * fr, z + 0.008) for r, z in ribprof]
    rad = [0.026, 0.038, 0.050, 0.058, 0.064, 0.068, 0.070, 0.072, 0.066, 0.044]
    B.tube(f"lower_fluted_rib_{k}", pts, rad, 8, cream, smooth=True)
# scalloped piped rim roll and inner piped border
pts = [(math.cos(TAU * k / 192) * (2.79 + 0.12 * math.cos(16 * TAU * k / 192)), math.sin(TAU * k / 192) * (2.79 + 0.12 * math.cos(16 * TAU * k / 192)), 1.355) for k in range(192)]
B.tube("lower_scalloped_rim_roll", pts, 0.094, 9, cream, smooth=True, closed=True)
pts = [(math.cos(TAU * k / 192) * (2.555 + 0.105 * math.cos(16 * TAU * k / 192)), math.sin(TAU * k / 192) * (2.555 + 0.105 * math.cos(16 * TAU * k / 192)), 1.333) for k in range(192)]
B.tube("lower_inner_piped_bead", pts, 0.048, 7, rose, smooth=True, closed=True)

# glossy rose soda with concentric ripple rings and a crown of foam at the foot
B.lathe("soda_lower", [(0.0, 1.322), (0.5, 1.318), (1.2, 1.306), (1.85, 1.286), (2.25, 1.268), (2.45, 1.252), (2.52, 1.20), (2.52, 0.98), (0.0, 0.98)], 96, jelly_rose, smooth=True)
for i, (rr, zz, minor, mat) in enumerate([(2.34, 1.262, 0.036, soda_foam), (1.96, 1.284, 0.024, jelly_rose), (1.42, 1.302, 0.026, soda_foam), (0.84, 1.315, 0.030, soda_foam), (0.47, 1.322, 0.035, jelly_rose)]):
    pts = [(math.cos(TAU * k / 72) * rr + 0.025 * math.cos(3 * TAU * k / 72), math.sin(TAU * k / 72) * rr + 0.025 * math.sin(2 * TAU * k / 72), zz + 0.007 * math.sin(5 * TAU * k / 72)) for k in range(72)]
    B.tube(f"soda_lower_ripple_{i}", pts, minor, 7, mat, smooth=True, closed=True)
# floating confections in the soda pool
for i, (rr, ang, mat, kind) in enumerate([(1.78, 0.35, lemon_glaze, "g"), (2.05, 0.95, cherry_blush, "m"), (1.98, 1.80, mint_glaze, "g"), (1.68, 2.38, cream, "m"), (2.12, 2.95, berry_glaze, "g"), (1.62, 3.55, lemon_glaze, "g"), (2.06, 4.02, lilac, "m"), (1.72, 4.70, mint_glaze, "g"), (2.02, 5.38, orange_glaze, "g"), (1.60, 5.92, cream, "m")]):
    x, y = math.cos(ang) * rr, math.sin(ang) * rr
    zz = 1.255 + (2.3 - rr) * 0.05
    if kind == "m":
        macaron(f"floating_macaron_{i}", (x, y, zz + 0.055), 0.115, mat if mat in (cream, lilac) else rose, cream if mat == lilac else lilac)
    else:
        gumdrop(f"floating_gumdrop_{i}", (x, y, zz - 0.025), 0.105, 0.17, mat)
# socle fluted skirt: little piped drops around the foot
for k in range(32):
    a = TAU * (k + 0.5) / 32
    rr = 0.915 + 0.05 * math.cos(16 * a)
    B.lathe(f"socle_dollop_{k}", [(0.0, 0.0), (0.075, 0.012), (0.088, 0.07), (0.060, 0.145), (0.020, 0.205), (0.0, 0.22)], 10, cream if k % 2 else porcelain, center=(math.cos(a) * rr, math.sin(a) * rr, 0.57))
# wafer medallions around the fluted socle (skip the plaque front)
for k in range(8):
    a = PI / 2 + TAU * (k + 1) / 9
    n = Vector((math.cos(a), math.sin(a), 0))
    c = Vector((math.cos(a) * 0.875, math.sin(a) * 0.875, 0.775))
    round_disc(f"wafer_medal_border_{k}", tuple(c), 0.205, 0.085, cocoa, normal=tuple(n), up=(0, 0, 1), sides=24, bevel=0.028)
    round_disc(f"wafer_medal_heart_{k}", tuple(c + n * 0.045), 0.155, 0.045, wafer, normal=tuple(n), up=(0, 0, 1), sides=20, bevel=0.016)
    # piped star on the wafer
    for s in range(6):
        b = a + TAU * s / 6
        tip = c + n * 0.082 + Vector((math.cos(b) * 0.118, math.sin(b) * 0.118, math.sin(b) * 0.118))
        B.tube(f"wafer_medal_star_{k}_{s}", [tuple(c + n * 0.075), tuple(tip)], [0.028, 0.012], 6, rose if k % 2 else gold, smooth=True)

# meringue swags under the lower rim, leaving the plaque bay clear
for n in range(16):
    a0, a1 = TAU * n / 16, TAU * (n + 1) / 16
    mid = (a0 + a1) / 2
    if abs(((mid - PI / 2 + PI) % TAU) - PI) < 0.36:
        continue
    piped_swag(f"lower_meringue_swag_{n}", (0, 0, 0), 2.79, a0, a1, 1.33, 1.045, 0.058, cream if n % 2 else gold, n=13, sides=8, outward=0.085)
    # piped drop at the bottom of each swag
    rr = 2.79 + 0.105
    B.sphere_uv(f"lower_swag_drop_{n}", (math.cos(mid) * rr, math.sin(mid) * rr, 1.015), (0.060, 0.060, 0.085), cherry_blush if n % 2 else porcelain, segments=10, rings=6)

# ===========================================================================
# 3. CARVED RAISED PLAQUE on the front (+Y) of the lower basin
# ===========================================================================
B.set_collection("03_Plaque")
PY = 2.905
B.extrude_poly("plaque_oval_gilt_frame", circle_pts(48, rx=1.08, rz=0.51), 0.12, gold, origin=(0, PY, 1.02), bevel=0.035, segments=3)
B.extrude_poly("plaque_oval_chocolate_field", circle_pts(48, rx=1.005, rz=0.44), 0.10, choco, origin=(0, PY + 0.056, 1.02), bevel=0.03, segments=3)
B.extrude_poly("plaque_oval_cream_welt", circle_pts(48, rx=0.955, rz=0.39), 0.045, porcelain, origin=(0, PY + 0.079, 1.02), bevel=0.012, segments=2)
# centre field slightly recessed rose-cream
B.extrude_poly("plaque_oval_rose_field", circle_pts(48, rx=0.92, rz=0.36), 0.030, rose, origin=(0, PY + 0.089, 1.02), bevel=0.012, segments=2)
lean_text("plaque_title", "CANDY", (0, PY + 0.114, 1.112), (PI / 2, 0, PI), 0.285, gold, font_path=FONT, extrude=0.042, res=2)
lean_text("plaque_subtitle", "FOUNTAIN", (0, PY + 0.113, 0.872), (PI / 2, 0, PI), 0.205, gold, font_path=FONT, extrude=0.035, res=2)
# little piped rosettes and gumdrop gems flanking the cartouche
for sx in (-1, 1):
    B.sphere_uv(f"plaque_gem_{sx}", (sx * 0.985, PY + 0.085, 1.02), (0.075, 0.05, 0.075), gold, segments=14, rings=8)
    B.sphere_uv(f"plaque_end_jewel_{sx}", (sx * 0.69, PY + 0.117, 1.02), (0.036, 0.028, 0.036), cherry_blush, segments=10, rings=6)
for sx in (-1, 1):
    for k in range(3):
        B.sphere_uv(f"plaque_pearl_{sx}_{k}", (sx * (0.30 + k * 0.065), PY + 0.114, 1.005 - k * 0.012), (0.022, 0.018, 0.022), porcelain, segments=8, rings=5)
# bracketed brackets under the oval (scrolled gilt corbels)
for sx in (-1, 1):
    pts = [(sx * 0.66, PY + 0.02, 0.56), (sx * 0.72, PY + 0.09, 0.58), (sx * 0.78, PY + 0.10, 0.64), (sx * 0.74, PY + 0.09, 0.69), (sx * 0.68, PY + 0.075, 0.67)]
    B.tube(f"plaque_scroll_corbel_{sx}", pts, [0.042, 0.05, 0.048, 0.038, 0.03], 8, gold, smooth=True)

# ===========================================================================
# 4. SIXTEEN SPIRALLING CANDY-CANE COLUMNS -> TIER TWO
# ===========================================================================
B.set_collection("04_LowerColonnade")
def spiral_column(name, ang, rbot, rmid, rtop, z0, z1, shaft_r, stripe_r, turns, shaft_mat, stripe_mat, n=22, sides=8, phase=0.0):
    pts, radii = [], []
    for i in range(n):
        t = i / (n - 1)
        r = (1 - t) ** 2 * rbot + 2 * t * (1 - t) * rmid + t * t * rtop
        pts.append(Vector((math.cos(ang) * r, math.sin(ang) * r, z0 + (z1 - z0) * t)))
        radii.append(shaft_r * (1.12 - 0.20 * t + 0.10 * math.sin(PI * t)))
    B.tube(name + "_shaft", pts, radii, sides, shaft_mat, smooth=True)
    hp, hr = [], []
    m = 46
    for i in range(m):
        t = i / (m - 1)
        rr = (1 - t) ** 2 * rbot + 2 * t * (1 - t) * rmid + t * t * rtop
        phi = phase + TAU * turns * t
        rad = Vector((math.cos(ang), math.sin(ang), 0))
        tan = Vector((-math.sin(ang), math.cos(ang), 0))
        off = (rad * math.cos(phi) + tan * math.sin(phi)) * (radii[0] * 0.97)
        fp = (z0 - z1) * (1 - t)  # interpolate radius by z for a tight wrap
        idx = t * (n - 1)
        i0 = min(int(idx), n - 2)
        rshaft = radii[i0] + (radii[i0 + 1] - radii[i0]) * (idx - i0)
        hp.append(pts[min(int(round(idx)), n - 1)] + (rad * math.cos(phi) + tan * math.sin(phi)) * (rshaft + stripe_r * 0.18))
        hr.append(stripe_r * (0.85 + 0.15 * math.sin(PI * t)))
    B.tube(name + "_spiral_stripe", hp, hr, 6, stripe_mat, smooth=True)

for k in range(16):
    a = TAU * (k + 0.5) / 16
    mat = pepper_red if k % 2 == 0 else pepper_mint
    # turned cookie foot + scroll capital where each column meets the dishes
    B.lathe(f"cane_foot_{k}", [(0.0, 0.0), (0.145, 0.0), (0.16, 0.045), (0.125, 0.095), (0.10, 0.115), (0.0, 0.115)], 14, choco, center=(math.cos(a) * 1.50, math.sin(a) * 1.50, 1.265), smooth=True)
    spiral_column(f"cane_column_{k}", a, 1.50, 1.34, 1.16, 1.38, 2.88, 0.082, 0.036, 3.1, pepper_cream, mat, phase=k * 0.7, n=18, sides=7)
    B.lathe(f"cane_capital_{k}", [(0.0, 0.0), (0.10, 0.0), (0.135, 0.045), (0.16, 0.075), (0.175, 0.125), (0.10, 0.15), (0.0, 0.15)], 14, gold if k % 2 == 0 else cream, center=(math.cos(a) * 1.16, math.sin(a) * 1.16, 2.77), smooth=True)

# ===========================================================================
# 5. TIER TWO - mint scalloped dish, lemon jelly, swags, macarons
# ===========================================================================
B.set_collection("05_TierTwo")
p2 = [(0.16, 2.795), (0.46, 2.82), (0.90, 2.89), (1.30, 2.975), (1.62, 3.075), (1.82, 3.185), (1.90, 3.27), (1.90, 3.335), (1.84, 3.385), (1.76, 3.405), (1.67, 3.35), (1.55, 3.25), (1.27, 3.165), (0.85, 3.12), (0.42, 3.115), (0.20, 3.115)]
B.lathe("tier2_bowl_mint", p2, 112, mint, radial_fn=scallop(12, 0.05), smooth=True)
pts = [(math.cos(TAU * k / 144) * 1.90 * (1 + 0.05 * math.cos(12 * TAU * k / 144)) * 1.018, math.sin(TAU * k / 144) * 1.90 * (1 + 0.05 * math.cos(12 * TAU * k / 144)) * 1.018, 3.165 + 0.045 * math.cos(12 * TAU * k / 144)) for k in range(144)]
B.tube("tier2_ganache_welt", pts, 0.056, 8, cream, smooth=True, closed=True)
for k in range(12):
    a = TAU * (k + 0.5) / 12
    fr = (1 + 0.05 * math.cos(12 * a)) * 1.02
    pts = [(math.cos(a) * r * fr, math.sin(a) * r * fr, z + 0.008) for r, z in p2[1:9]]
    B.tube(f"tier2_fluted_rib_{k}", pts, [0.024, 0.034, 0.044, 0.050, 0.054, 0.056, 0.054, 0.036], 8, cream, smooth=True)
pts = [(math.cos(TAU * k / 168) * (1.885 + 0.095 * math.cos(12 * TAU * k / 168)), math.sin(TAU * k / 168) * (1.885 + 0.095 * math.cos(12 * TAU * k / 168)), 3.39) for k in range(168)]
B.tube("tier2_scalloped_rim_roll", pts, 0.078, 9, cream, smooth=True, closed=True)
pts = [(math.cos(TAU * k / 168) * (1.675 + 0.084 * math.cos(12 * TAU * k / 168)), math.sin(TAU * k / 168) * (1.675 + 0.084 * math.cos(12 * TAU * k / 168)), 3.368) for k in range(168)]
B.tube("tier2_inner_piped_bead", pts, 0.042, 8, gold, smooth=True, closed=True)
# lemon soda jelly surface
B.lathe("soda_tier2", [(0.0, 3.292), (0.5, 3.286), (1.0, 3.27), (1.35, 3.25), (1.58, 3.23), (1.68, 3.20), (1.68, 3.06), (0.0, 3.06)], 88, lemon_glaze, smooth=True)
for i, (rr, zz, minor, mat) in enumerate([(1.48, 3.235, 0.032, soda_foam), (1.12, 3.265, 0.024, jelly_rose), (0.72, 3.283, 0.030, soda_foam), (0.40, 3.291, 0.030, jelly_lilac)]):
    pts = [(math.cos(TAU * k / 64) * rr + 0.028 * math.cos(3 * TAU * k / 64), math.sin(TAU * k / 64) * rr + 0.028 * math.sin(2 * TAU * k / 64), zz + 0.008 * math.sin(4 * TAU * k / 64)) for k in range(64)]
    B.tube(f"soda_tier2_ripple_{i}", pts, minor, 7, mat, smooth=True, closed=True)
# macarons resting on the mint rim at every scallop peak
for k in range(12):
    a = TAU * k / 12
    r = 1.885 + 0.09
    macaron(f"tier2_rim_macaron_{k}", (math.cos(a) * r, math.sin(a) * r, 3.535), 0.118, [rose, lilac, cream][k % 3], cream if k % 3 != 2 else rose)
# lemon jelly garnishes on the pool: little gumdrops and sugar stars
for k in range(6):
    a = TAU * k / 6 + 0.3
    gumdrop(f"tier2_jelly_gumdrop_{k}", (math.cos(a) * 1.12, math.sin(a) * 1.12, 3.285), 0.088, 0.145, [cherry_blush, mint_glaze, berry_glaze][k % 3])
for k in range(12):
    a = TAU * k / 12
    piped_swag(f"tier2_meringue_swag_{k}", (0, 0, 0), 1.875, a, a + TAU / 12, 3.37, 3.10, 0.050, cream if k % 2 else gold, n=11, sides=8, outward=0.085)
    mid = a + PI / 12
    B.sphere_uv(f"tier2_swag_drop_{k}", (math.cos(mid) * 1.992, math.sin(mid) * 1.992, 3.075), (0.052, 0.052, 0.074), cherry_blush if k % 2 else porcelain, segments=10, rings=6)

# ===========================================================================
# 6. TIER THREE - lilac scalloped dish on six twisted candy-cane columns
# ===========================================================================
B.set_collection("06_TierThree")
for k in range(6):
    a = TAU * k / 6 + PI / 6
    B.lathe(f"tier3_foot_{k}", [(0.0, 0.0), (0.13, 0.0), (0.14, 0.04), (0.105, 0.085), (0.085, 0.105), (0.0, 0.105)], 14, cream, center=(math.cos(a) * 0.84, math.sin(a) * 0.84, 3.26), smooth=True)
    spiral_column(f"tier3_column_{k}", a, 0.84, 0.73, 0.50, 3.36, 4.87, 0.068, 0.032, 3.8, pepper_cream, [pepper_red, pepper_lilac][k % 2], n=20, sides=8, phase=k * 0.9)
    B.lathe(f"tier3_capital_{k}", [(0.0, 0.0), (0.085, 0.0), (0.12, 0.04), (0.14, 0.07), (0.10, 0.095), (0.0, 0.10)], 14, gold, center=(math.cos(a) * 0.50, math.sin(a) * 0.50, 4.775), smooth=True)

p3 = [(0.10, 4.76), (0.32, 4.775), (0.56, 4.825), (0.79, 4.91), (0.97, 5.00), (1.075, 5.085), (1.08, 5.15), (1.02, 5.195), (0.95, 5.185), (0.88, 5.115), (0.72, 5.03), (0.45, 4.955), (0.22, 4.94)]
B.lathe("tier3_bowl_lilac", p3, 96, lilac, radial_fn=scallop(8, 0.06), smooth=True)
for k in range(8):
    a = TAU * (k + 0.5) / 8
    fr = (1 + 0.06 * math.cos(8 * a)) * 1.022
    pts = [(math.cos(a) * r * fr, math.sin(a) * r * fr, z + 0.007) for r, z in p3[1:8]]
    B.tube(f"tier3_fluted_rib_{k}", pts, [0.024, 0.033, 0.041, 0.047, 0.050, 0.048, 0.034], 8, cream, smooth=True)
pts = [(math.cos(TAU * k / 144) * (1.065 + 0.075 * math.cos(8 * TAU * k / 144)), math.sin(TAU * k / 144) * (1.065 + 0.075 * math.cos(8 * TAU * k / 144)), 5.165) for k in range(144)]
B.tube("tier3_scalloped_rim_roll", pts, 0.068, 9, cream, smooth=True, closed=True)
pts = [(math.cos(TAU * k / 112) * (0.948 + 0.063 * math.cos(8 * TAU * k / 112)), math.sin(TAU * k / 112) * (0.948 + 0.063 * math.cos(8 * TAU * k / 112)), 5.142) for k in range(112)]
B.tube("tier3_inner_piped_bead", pts, 0.036, 8, gold, smooth=True, closed=True)
pts = [(math.cos(TAU * k / 144) * 1.02 * (1 + 0.06 * math.cos(8 * TAU * k / 144)) * 1.016, math.sin(TAU * k / 144) * 1.02 * (1 + 0.06 * math.cos(8 * TAU * k / 144)) * 1.016, 4.985 + 0.035 * math.cos(8 * TAU * k / 144)) for k in range(144)]
B.tube("tier3_ganache_welt", pts, 0.044, 8, rose, smooth=True, closed=True)
B.lathe("soda_tier3", [(0.0, 5.012), (0.3, 5.008), (0.6, 4.996), (0.83, 4.978), (0.94, 4.955), (0.94, 4.88), (0.0, 4.88)], 72, jelly_lilac, smooth=True)
for i, (rr, zz, minor, mat) in enumerate([(0.77, 4.982, 0.025, soda_foam), (0.53, 5.0, 0.024, jelly_rose), (0.295, 5.01, 0.022, soda_foam)]):
    pts = [(math.cos(TAU * k / 48) * rr, math.sin(TAU * k / 48) * rr, zz + 0.007 * math.sin(4 * TAU * k / 48)) for k in range(48)]
    B.tube(f"soda_tier3_ripple_{i}", pts, minor, 7, mat, smooth=True, closed=True)
for k in range(8):
    a = TAU * k / 8 + PI / 8
    macaron(f"tier3_rim_macaron_{k}", (math.cos(a) * 1.075, math.sin(a) * 1.075, 5.285), 0.105, [rose, cream, mint, rose][k % 4], cream if k % 2 == 0 else porcelain)
    gumdrop(f"tier3_pool_gem_{k}", (math.cos(a) * 0.61, math.sin(a) * 0.61, 4.998), 0.068, 0.120, [berry_glaze, mint_glaze, lemon_glaze, cherry_blush][k % 4])
for k in range(8):
    a = TAU * k / 8
    piped_swag(f"tier3_meringue_swag_{k}", (0, 0, 0), 1.065, a, a + TAU / 8, 5.145, 4.94, 0.043, gold if k % 2 else rose, n=9, sides=8, outward=0.072)
    mid = a + PI / 8
    B.sphere_uv(f"tier3_swag_drop_{k}", (math.cos(mid) * 1.13, math.sin(mid) * 1.13, 4.925), (0.045, 0.045, 0.062), porcelain if k % 2 else cherry_blush, segments=10, rings=6)

# ===========================================================================
# 7. CENTRAL SUGAR-CREAM SWIRL, CRYSTAL CROWN AND GLOWING CHERRY ORB
# ===========================================================================
B.set_collection("07_CreamSwirl")
# ornate gold & rose collar holding the swirl
B.lathe("swirl_collar_gold", [(0.0, 0.0), (0.44, 0.0), (0.48, 0.045), (0.46, 0.085), (0.38, 0.105), (0.34, 0.15), (0.38, 0.19), (0.34, 0.22), (0.0, 0.22)], 48, gold, center=(0, 0, 5.135), smooth=True, radial_fn=lambda a, j, z: 1 + 0.055 * math.cos(12 * a))
B.lathe("swirl_collar_rose", [(0.0, 0.0), (0.47, 0.0), (0.51, 0.04), (0.48, 0.075), (0.40, 0.085), (0.0, 0.085)], 48, rose, center=(0, 0, 5.06), smooth=True, radial_fn=lambda a, j, z: 1 + 0.04 * math.cos(20 * a))
core = [(0.0, 5.20), (0.39, 5.20), (0.43, 5.26), (0.405, 5.38), (0.32, 5.52), (0.345, 5.65), (0.315, 5.80), (0.235, 5.94), (0.265, 6.07), (0.232, 6.20), (0.162, 6.33), (0.185, 6.44), (0.135, 6.56), (0.085, 6.67), (0.040, 6.745), (0.0, 6.76)]
B.lathe("cream_swirl_core", core, 80, cream, center=(0, 0, 0), smooth=True, twist=0.17, radial_fn=lambda a, j, z: 1 + 0.105 * math.cos(5 * a) + 0.03 * math.cos(10 * a))
# five piped spiral ropes hugging the twist (rose / lilac candy cream)
import numpy as np
zc = [p[1] for p in core]
rc = [p[0] for p in core]
for k in range(5):
    pts, radii = [], []
    for i in range(44):
        t = i / 43
        zz = 5.235 + (6.66 - 5.235) * t
        rr = float(np.interp(zz, zc, rc)) * 1.02
        ang = k * TAU / 5 + t * TAU * 1.62
        pts.append((math.cos(ang) * rr, math.sin(ang) * rr, zz))
        radii.append(0.079 * (1 - 0.55 * t) * (0.85 + 0.15 * math.sin(PI * t)))
    B.tube(f"cream_swirl_rope_{k}", pts, radii, 8, [rose, cream, lilac, cream, rose][k], smooth=True)
# neck ring beneath the orb
B.lathe("orb_cradle", [(0.0, 0.0), (0.12, 0.0), (0.17, 0.045), (0.215, 0.085), (0.22, 0.12), (0.15, 0.10), (0.0, 0.10)], 32, gold, center=(0, 0, 6.655), smooth=True)
for k in range(12):
    a = TAU * k / 12
    B.sphere_uv(f"orb_cradle_bead_{k}", (math.cos(a) * 0.186, math.sin(a) * 0.186, 6.752), (0.036, 0.036, 0.042), porcelain, segments=10, rings=6)

ORB = (0.0, 0.0, 7.035)
B.sphere_uv("glowing_cherry_orb", ORB, (0.345, 0.345, 0.345), orb_glow, segments=32, rings=18)
# sugar-crystal crown radiating from the orb
for k in range(16):
    a = TAU * k / 16
    upk = 0.28 if k % 2 == 0 else -0.12
    d = Vector((math.cos(a), math.sin(a), upk)).normalized()
    length = 0.38 if k % 2 == 0 else 0.25
    base = Vector(ORB) + d * 0.295
    B.crystal(f"orb_crown_ray_{k}", tuple(base), tuple(d), length, 0.065 if k % 2 == 0 else 0.05, 5, gold if k % 2 == 0 else berry_glaze, seed=7300 + k, twist=0.35, rough=0.08)
# sugar star finial at the very top
B.lathe("orb_top_cap", [(0.0, 0.0), (0.12, 0.0), (0.145, 0.04), (0.10, 0.08), (0.05, 0.10), (0.0, 0.10)], 20, gold, center=(0, 0, 7.325), smooth=True)
for k in range(6):
    a = TAU * k / 6
    B.crystal(f"orb_top_star_{k}", (math.cos(a) * 0.045, math.sin(a) * 0.045, 7.405), (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.72), 0.19, 0.045, 5, gold if k % 2 == 0 else cream, seed=7400 + k, twist=0.4, rough=0.08)
B.sphere_uv("orb_top_pearl", (0, 0, 7.50), (0.065, 0.065, 0.075), cream, segments=16, rings=10)

# ===========================================================================
# 8. FRUIT-GUMDROP FINIALS ON THE RIM + 12 HANGING LANTERNS
# ===========================================================================
B.set_collection("08_RimOrnaments")
for k, (deg, mat) in enumerate([(45, lemon_glaze), (135, orange_glaze), (225, berry_glaze), (315, mint_glaze)]):
    a = math.radians(deg)
    x, y = math.cos(a) * (2.79 + 0.12 * math.cos(16 * a)), math.sin(a) * (2.79 + 0.12 * math.cos(16 * a))
    B.lathe(f"finial_urn_{k}", [(0.0, 0.0), (0.19, 0.0), (0.20, 0.035), (0.12, 0.07), (0.085, 0.11), (0.105, 0.17), (0.155, 0.215), (0.165, 0.245), (0.13, 0.26), (0.0, 0.26)], 20, gold, center=(x, y, 1.37), smooth=True)
    B.lathe(f"finial_plateau_{k}", [(0.0, 0.0), (0.185, 0.0), (0.20, 0.025), (0.185, 0.05), (0.0, 0.05)], 20, porcelain, center=(x, y, 1.625), smooth=True)
    gumdrop(f"finial_gumdrop_{k}", (x, y, 1.672), 0.165, 0.50, mat)
    sugar_sprinkles(f"finial_sprinkle_{k}", (x, y, 1.672), 0.165, 0.50, cream if k % 2 else porcelain, count=9, seed=8100 + k)

for k in range(12):
    a = TAU * k / 12 + PI / 12
    if abs(((a - PI / 2 + PI) % TAU) - PI) < 0.16:
        continue
    rr = 2.79 + 0.12 * math.cos(16 * a)
    ca, sa = math.cos(a), math.sin(a)
    p0 = (ca * rr, sa * rr, 1.345)
    p1 = (ca * (rr + 0.18), sa * (rr + 0.18), 1.53)
    p2 = (ca * (rr + 0.35), sa * (rr + 0.35), 1.63)
    p3 = (ca * (rr + 0.44), sa * (rr + 0.44), 1.575)
    p4 = (ca * (rr + 0.45), sa * (rr + 0.45), 1.50)
    p5 = (ca * (rr + 0.43), sa * (rr + 0.43), 1.475)
    B.tube(f"lantern_bracket_{k}", [p0, p1, p2, p3, p4, p5], [0.036, 0.034, 0.032, 0.030, 0.026, 0.022], 8, brass, smooth=True)
    B.sphere_uv(f"lantern_bracket_curl_{k}", (ca * (rr + 0.415), sa * (rr + 0.415), 1.535), (0.048, 0.048, 0.048), gold, segments=12, rings=7)
    # leaf-like gilt scroll underneath the bracket
    pts = [(ca * (rr + 0.05), sa * (rr + 0.05), 1.36), (ca * (rr + 0.10), sa * (rr + 0.10), 1.43), (ca * (rr + 0.19), sa * (rr + 0.19), 1.48), (ca * (rr + 0.235), sa * (rr + 0.235), 1.455), (ca * (rr + 0.21), sa * (rr + 0.21), 1.425)]
    B.tube(f"lantern_bracket_scroll_{k}", pts, [0.026, 0.030, 0.030, 0.025, 0.018], 7, gold, smooth=True)
    lantern(f"rim_lantern_{k}", (ca * (rr + 0.43), sa * (rr + 0.43), 1.47), 0.40, 0.108, lantern_honey if k % 2 == 0 else lantern_rose, brass, gold, sides=8, drop=0.055)

# ===========================================================================
# 9. SAVE, EXPORT AND REVIEW PLATES
# ===========================================================================
finish(NAME, [
    {"name": "hero", "pos": (9.4, 13.2, 6.0), "target": (0.0, 0.0, 3.55), "lens": 40, "samples": 36},
    {"name": "plaque_detail", "pos": (0.9, 7.4, 1.65), "target": (0.0, 2.4, 1.32), "lens": 46, "samples": 36},
    {"name": "crown_detail", "pos": (3.3, 5.7, 7.25), "target": (0.0, 0.0, 6.15), "lens": 48, "samples": 36},
    {"name": "reverse", "pos": (-8.8, -12.5, 5.4), "target": (0.0, 0.0, 3.5), "lens": 40, "samples": 32},
], ground_color=(0.26, 0.19, 0.26), sun_color=(1.0, 0.82, 0.68), sun_energy=3.1, sky=(0.48, 0.38, 0.58), exposure=0.05)
