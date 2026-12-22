"""Ice Kingdom benchmark asset: Frostgate of the Elder Wyrm (Blender 5.3.1).

Run: blender.exe -b -P atlas/benchmark/build_ice_gatehouse.py
An ancient glacial gatehouse: coursed faceted ashlar piers and twin towers,
a deep pointed carved arch made of individual voussoirs, raised bronze
portcullis with icicle spikes, glazed lancet windows, rune frieze, heraldic
banners, bronze lanterns, crystalline crown spires, modelled icicle fringes,
rime-snow drifts and broken ice outcrops. The central passage (|Y| < 4.6,
Z up to 10 m+) is intentionally clear for walking. Local +X is the approach.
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
NAME = "Frostgate_Gatehouse"
ROOT = B.reset(NAME, seed=2203)
bp, fl = B.pbr, B.flat
R = random.Random(2291)

# ---------------------------------------------------------------------------
# Materials: AI-authored glacial ice from the local Comfy Tatami pass, plus
# registered procedural ashlar, snow and frozen bronze map sets.
# ---------------------------------------------------------------------------
ice_ai = bp("bench_gate_glacial_ice_ai", "ice", "glacial_ai", rough=0.24, metal=0.04, normal_strength=1.1, uv_tile=3.2)
ice_deep = bp("bench_gate_deep_ice", "ice", "glacial_ice", rough=0.26, metal=0.05, normal_strength=0.9, uv_tile=2.7)
ashlar = bp("bench_gate_ancient_ashlar", "ice", "ancient_ice_ashlar", rough=0.50, metal=0.02, normal_strength=1.2, uv_tile=3.4)
snow = bp("bench_gate_rime_snow", "ice", "rime_snow", rough=0.82, normal_strength=0.9, uv_tile=2.6)
bronze = bp("bench_gate_frozen_bronze", "ice", "frozen_bronze", rough=0.56, metal=0.76, normal_strength=1.0, uv_tile=2.0)
rune = fl("bench_gate_rune_glow", (0.20, 0.72, 0.95), rough=0.14, emit_color=(0.14, 0.62, 1.0), emit_strength=8.0)
rune_amber = fl("bench_gate_rune_amber", (1.0, 0.60, 0.24), rough=0.18, emit_color=(1.0, 0.42, 0.10), emit_strength=6.0)
glass_dark = fl("bench_gate_window_dark", (0.012, 0.045, 0.085), rough=0.10, metal=0.45)
glass_cyan = fl("bench_gate_window_cyan", (0.10, 0.46, 0.66), rough=0.10, emit_color=(0.10, 0.48, 0.78), emit_strength=3.6)
glass_amber = fl("bench_gate_window_amber", (0.95, 0.52, 0.20), rough=0.14, emit_color=(1.0, 0.42, 0.11), emit_strength=4.6)
crystal_glow = fl("bench_gate_heart_crystal", (0.16, 0.64, 0.84), rough=0.12, emit_color=(0.08, 0.52, 0.76), emit_strength=2.6, coat=0.7)
banner_blue = fl("bench_gate_banner_midnight", (0.028, 0.075, 0.16), rough=0.88, double_sided=True)
silver = fl("bench_gate_silver_thread", (0.58, 0.75, 0.80), rough=0.34, metal=0.58)
iron_dark = fl("bench_gate_dark_iron", (0.035, 0.05, 0.065), rough=0.48, metal=0.70)

# ===========================================================================
# PARAMETRIC SHAPE HELPERS
# ===========================================================================
# Pointed arch: two circular arcs with centres pulled inward to make a point.
W, S, H, C_ARCH = 5.6, 10.8, 16.75, 2.0
YC_ARCH = ((H * H - S * S) - ((W - C_ARCH) ** 2 - C_ARCH ** 2)) / (2 * (H - S))
R_ARCH = math.sqrt(C_ARCH ** 2 + (H - YC_ARCH) ** 2)
A_SPRING, A_APEX = math.asin((S - YC_ARCH) / R_ARCH), math.asin((H - YC_ARCH) / R_ARCH)


def arch_pt(side, a, add=0.0):
    rr = R_ARCH + add
    return side * (C_ARCH + rr * math.cos(a)), YC_ARCH + rr * math.sin(a)


def arch_half_width(z):
    if z <= S:
        return W
    if z >= H:
        return 0.0
    a = math.asin(max(-1.0, min(1.0, (z - YC_ARCH) / R_ARCH)))
    return C_ARCH + R_ARCH * math.cos(a)


def voussoir(name, side, a0, a1, add_in, add_out, depth, x_center, mat, bevel=0.055):
    pts_in0, pts_out0 = arch_pt(side, a0, add_in), arch_pt(side, a0, add_out)
    pts_in1, pts_out1 = arch_pt(side, a1, add_in), arch_pt(side, a1, add_out)
    poly = [pts_in0, pts_in1, pts_out1, pts_out0]
    # Use an interior centreline point order that remains a simple radial wedge.
    return B.extrude_poly(name, poly, depth, mat, origin=(x_center, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=bevel, segments=2)


def icicle(name, top, length, radius, lean=(0.0, 0.0), mat=None, sides=6, seed=0):
    rr = random.Random(seed)
    top = Vector(top)
    down = Vector((0, 0, -1))
    lv = Vector((lean[0], lean[1], 0))
    pts = [top, top + down * length * 0.30 + lv * 0.35, top + down * length * 0.66 + lv * 0.75,
           top + down * length * 0.88 + lv + Vector((rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), 0)),
           top + down * length + lv + Vector((rr.uniform(-0.07, 0.07), rr.uniform(-0.07, 0.07), 0))]
    radii = [radius, radius * 0.92, radius * 0.52, radius * 0.20, 0.008]
    return B.tube(name, pts, radii, sides, mat or ice_ai, smooth=False, twist=rr.uniform(-0.3, 0.3))


def ash_face_x(label, x_face, y_center, face_w, z0, z1, rows, cols, thick, mat, dir_x):
    """Staggered bevelled ashlar facing blocks on an X-facing plane."""
    ch = (z1 - z0) / rows
    for row in range(rows):
        w = face_w / cols
        stag = 0.5 * w if row % 2 else 0.0
        a = -face_w / 2 - stag
        idx = 0
        while a < face_w / 2 - 1e-3:
            b = min(a + w, face_w / 2)
            aa = max(a, -face_w / 2)
            if b - aa > 0.15:
                jitter = R.uniform(-0.025, 0.025)
                B.box(f"{label}_{row}_{idx}", (x_face - dir_x * thick * 0.5 + dir_x * jitter, y_center + (aa + b) / 2, z0 + (row + 0.5) * ch),
                      (thick, b - aa - 0.028, ch - 0.028), mat, bevel=0.05, segments=2, rot=(R.uniform(-0.012, 0.012), 0, R.uniform(-0.008, 0.008)))
            a = b
            idx += 1


def ash_face_y(label, y_face, x_center, face_w, z0, z1, rows, cols, thick, mat, dir_y):
    ch = (z1 - z0) / rows
    for row in range(rows):
        w = face_w / cols
        stag = 0.5 * w if row % 2 else 0.0
        a = -face_w / 2 - stag
        idx = 0
        while a < face_w / 2 - 1e-3:
            b = min(a + w, face_w / 2)
            aa = max(a, -face_w / 2)
            if b - aa > 0.15:
                jitter = R.uniform(-0.025, 0.025)
                B.box(f"{label}_{row}_{idx}", (x_center + (aa + b) / 2, y_face - dir_y * thick * 0.5 + dir_y * jitter, z0 + (row + 0.5) * ch),
                      (b - aa - 0.028, thick, ch - 0.028), mat, bevel=0.05, segments=2, rot=(0, 0, R.uniform(-0.01, 0.01)))
            a = b
            idx += 1


def snow_drift(name, center, radii, seed, amount=0.20, subdiv=2):
    return B.ico_blob(name, center, radii, seed, snow, subdiv=subdiv, amount=amount, smooth=True, flat_bottom=-radii[2] * 0.55, freq=1.15)


def rune_glyph(name, cx, cz, xplane, h, mat, kind=0):
    """Small angular carved glyphs laid on a front-facing X plane."""
    w = h * 0.52
    patterns = [
        [[(-w, -h / 2), (-w, h / 2), (w, h / 2), (w, -h / 2)], [(-w, 0), (w, 0)]],
        [[(-w, -h / 2), (-w, h / 2), (w, 0), (-w, -h / 2)], [(w, 0), (w, h / 2)]],
        [[(-w, h / 2), (0, -h / 2), (w, h / 2)], [(0, 0), (w * 0.7, 0)]],
        [[(-w, h / 2), (-w, -h / 2), (w, -h / 2)], [(w, -h / 2), (w, 0), (0, 0)]],
        [[(0, -h / 2), (0, h / 2)], [(-w, h * 0.15), (0, -h * 0.12), (w, h * 0.15)]],
        [[(-w, h / 2), (0, 0), (-w, -h / 2)], [(0, 0), (w, h / 2)], [(0, 0), (w, -h / 2)]],
    ]
    segs = patterns[kind % len(patterns)]
    for si, seg in enumerate(segs):
        for j in range(len(seg) - 1):
            p0, p1 = seg[j], seg[j + 1]
            B.beam(f"{name}_{si}_{j}", (xplane, cx + p0[0], cz + p0[1]), (xplane, cx + p1[0], cz + p1[1]), 0.055, 0.045, mat, up=(1, 0, 0), bevel=0.009)


# ===========================================================================
# 1. STEPPED FOUNDATIONS, BEDROCK AND SNOW
# ===========================================================================
B.set_collection("01_Foundation")
for sy in (-1, 1):
    # pier podium (three stepped ashlar courses)
    for k, (ww, dd, zz, mat) in enumerate([(5.6, 4.8, -1.0, ashlar), (5.3, 4.5, -0.1, ashlar), (4.95, 4.15, 0.85, ice_deep)]):
        B.box(f"pier_podium_{sy}_{k}", (0, sy * 8.2, zz), (ww, dd, 1.45 if k == 0 else 0.78), mat, bevel=0.10, segments=2)
    # A pair of massive worn blocks flanking each pier base
    for sx in (-1, 1):
        snow_drift(f"pier_base_snow_{sy}_{sx}", (sx * 2.7, sy * 8.7, 0.20), (1.25, 1.55, 0.66), 3100 + sy * 7 + sx, 0.24)
    # thick carved threshold shoulders outside the clear passage
    for sy2 in (-1, 1):
        B.box(f"threshold_shoulder_{sy}_{sy2}", (3.85, sy2 * 5.75, 0.04), (2.5, 0.85, 0.35), ashlar, bevel=0.11, segments=2)
# Twin tower footings
TOWERS = [(-0.8, 16.55), (-0.8, -16.55)]
R_PROFILE = [(0.8, 5.48), (5.0, 5.32), (10.0, 5.16), (15.0, 5.05), (20.0, 5.20), (24.0, 4.95), (28.0, 4.72), (31.4, 4.48)]


def tower_radius(z):
    if z <= R_PROFILE[0][0]:
        return R_PROFILE[0][1]
    for i in range(len(R_PROFILE) - 1):
        z0, r0 = R_PROFILE[i]
        z1, r1 = R_PROFILE[i + 1]
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * t
    return R_PROFILE[-1][1]


for ti, (tx, ty) in enumerate(TOWERS):
    # faceted polygonal plinth, deliberately chipped/irregular
    def plinth_radial(a, j, z):
        return 1.0 + 0.035 * math.sin(a * 5 + ti * 1.7) + 0.02 * math.cos(a * 3 + j * 0.9)
    B.lathe(f"tower_plinth_{ti}", [(6.25, -1.6), (6.35, -0.8), (6.25, -0.25), (5.95, 0.05), (5.85, 0.65), (5.55, 0.92), (5.48, 1.3), (5.25, 1.6), (0.0, 1.6)],
            12, ashlar, center=(tx, ty, 0), smooth=False, radial_fn=plinth_radial, cap_ends=False)
    for k in range(8):
        a = k * TAU / 8 + ti * 0.22 + 0.12
        sx = tx + math.cos(a) * 5.72
        sy = ty + math.sin(a) * 5.72
        B.box(f"tower_plinth_block_{ti}_{k}", (sx, sy, 0.48), (2.28, 0.8, 0.78), ashlar if k % 3 else ice_ai, bevel=0.11, segments=2, rot=(0, R.uniform(-0.035, 0.035), a + PI / 2))
        if k % 2 == 0:
            snow_drift(f"tower_plinth_snow_{ti}_{k}", (sx + math.cos(a) * 0.25, sy + math.sin(a) * 0.25, 0.88), (1.25, 0.8, 0.38), 3300 + ti * 50 + k, 0.22)
    # huge grounded ice shoulders/boulders around the outer flanks
    for k, (ang, raddist, rr, hh) in enumerate([(PI * 0.52, 5.9, 2.1, 1.5), (PI * 0.24, 6.0, 1.7, 1.3), (-0.35, 6.05, 1.9, 1.45), (PI * 1.15, 5.8, 1.8, 1.4)]):
        aa = ang + (0.12 if ti else -0.1)
        B.ico_blob(f"tower_boulder_{ti}_{k}", (tx + math.cos(aa) * raddist, ty + math.sin(aa) * raddist, hh * 0.35), (rr, rr * 0.9, hh), 3400 + ti * 20 + k, ashlar if k % 2 else ice_deep, subdiv=2, amount=0.24, smooth=False, flat_bottom=-hh * 0.35)

# ===========================================================================
# 2. PIER CORES, ASHLAR FACING, IMPOSTS AND CARVED CAPITALS
# ===========================================================================
B.set_collection("02_Gate_Piers")
for sy in (-1, 1):
    yc = sy * 8.2
    B.box(f"pier_core_{sy}", (0, yc, 5.55), (4.55, 3.85, 9.35), ice_deep, bevel=0.08, segments=2)
    ash_face_x(f"pier_front_{sy}", 2.38, yc, 3.95, 1.28, 10.4, 9, 2, 0.34, ashlar, +1)
    ash_face_x(f"pier_back_{sy}", -2.38, yc, 3.95, 1.28, 10.4, 9, 2, 0.34, ashlar, -1)
    ash_face_y(f"pier_inner_{sy}", sy * 6.16, 0.0, 4.5, 1.28, 10.4, 9, 2, 0.32, ashlar, -sy)
    ash_face_y(f"pier_outer_{sy}", sy * 10.24, 0.0, 4.5, 1.28, 10.4, 9, 2, 0.32, ashlar, sy)
    # Impost mouldings where the arch springs
    for k, (ww, dd, zz, hh) in enumerate([(5.02, 4.38, 10.30, 0.22), (5.24, 4.55, 10.50, 0.24), (5.08, 4.40, 10.72, 0.26)]):
        B.box(f"impost_{sy}_{k}", (0, yc, zz), (ww, dd, hh), ashlar if k != 1 else ice_deep, bevel=0.065, segments=2)
    # flared carved capital under the arch spring
    B.box(f"capital_neck_{sy}", (0, yc, 9.72), (4.68, 4.0, 0.34), ice_deep, bevel=0.09, segments=2)
    B.box(f"capital_abacus_{sy}", (0, yc, 10.05), (5.18, 4.5, 0.28), ashlar, bevel=0.07, segments=2)
    for k in range(5):
        yy = yc - 1.55 + k * 0.775
        B.box(f"capital_frost_curl_{sy}_{k}", (2.51, yy, 9.76 + (0.06 if k % 2 else 0)), (0.34, 0.43, 0.33), ashlar, bevel=0.10, segments=2, rot=(0.18 * (-1 if k % 2 else 1), 0, 0.1))
    # front buttress rib, built from stepped bevelled blocks
    for k, (xx, zz, ww, yy, hh) in enumerate([(2.82, 2.0, 1.30, 1.65, 1.55), (2.68, 3.6, 1.15, 1.45, 1.45), (2.55, 5.05, 1.0, 1.28, 1.35), (2.45, 6.35, 0.95, 1.15, 1.25), (2.38, 7.52, 0.86, 1.0, 1.15), (2.34, 8.62, 0.78, 0.9, 1.06)]):
        B.box(f"buttress_{sy}_{k}", (xx, yc, zz), (ww, yy, hh), ashlar if k % 2 else ice_ai, bevel=0.085, segments=2)
    # snow pillow capping the buttress shoulder
    snow_drift(f"buttress_snow_{sy}", (2.30, yc, 9.18), (0.55, 0.72, 0.27), 3500 + sy, 0.18)
    # glowing rune frieze on the front pier face, below the impost
    for k in range(5):
        rune_glyph(f"pier_rune_{sy}_{k}", yc - 1.24 + k * 0.62, 8.72, 2.585, 0.37, rune if k % 2 == 0 else crystal_glow, k + (0 if sy > 0 else 2))
    # iron-bound plaque / chain anchor on each pier front
    B.box(f"chain_anchor_plate_{sy}", (2.64, yc, 4.85), (0.16, 1.15, 0.65), bronze, bevel=0.055, segments=2)
    for k in range(3):
        B.sphere_uv(f"chain_anchor_rivet_{sy}_{k}", (2.735, yc - 0.38 + k * 0.38, 4.85), (0.065, 0.09, 0.09), bronze, segments=10, rings=6)

# ===========================================================================
# 3. POINTED ARCH: INNER VOUSSOIRS, CARVED HOOD MOULDING, KEYSTONE
# ===========================================================================
B.set_collection("03_Pointed_Arch")
half_n = 11
for side in (-1, 1):
    for k in range(half_n):
        a0 = A_SPRING + (A_APEX - A_SPRING) * k / half_n + 0.006
        a1 = A_SPRING + (A_APEX - A_SPRING) * (k + 1) / half_n - 0.006
        voussoir(f"arch_voussoir_{side}_{k}", side, a0, a1, 0.0, 1.28, 5.06, 0.0, ashlar if (k + (side > 0)) % 3 else ice_ai, 0.065)
# Outer hood: a second larger ring projects slightly and alternates cold ice blocks
for side in (-1, 1):
    for k in range(13):
        a0 = A_SPRING + (A_APEX - A_SPRING) * k / 13 + 0.005
        a1 = A_SPRING + (A_APEX - A_SPRING) * (k + 1) / 13 - 0.005
        voussoir(f"arch_hood_{side}_{k}", side, a0, a1, 1.33, 2.02, 5.68, 0.0, ice_ai if k % 2 else ashlar, 0.07)
# Solid ashlar spandrels, recessed just behind the projecting hood, fill the
# region between the curved arch extrados and the rectangular parapet. The fill
# is built as stepped, bevelled stone strips so the intersections stay clean.
ROUT_HOOD = R_ARCH + 2.02
for side in (-1, 1):
    for k in range(12):
        ya, yb = k * 0.86, (k + 1) * 0.86
        if yb <= C_ARCH + ROUT_HOOD:
            zbottom = YC_ARCH + math.sqrt(max(0.0, ROUT_HOOD ** 2 - (yb - C_ARCH) ** 2)) - 0.08
        else:
            zbottom = 10.70
        if zbottom < 19.2:
            B.box(f"spandrel_fill_{side}_{k}", (-0.55, side * (ya + yb) * 0.5, (zbottom + 19.26) * 0.5),
                  (2.92, 0.86 + 0.03, 19.26 - zbottom), ashlar, bevel=0.035, segments=1)
    for k in range(3):
        snow_drift(f"spandrel_snow_{side}_{k}", (-0.3, side * (1.1 + k * 0.18), 19.28 + 0.08 * (k % 2)), (0.78, 0.42, 0.19), 3650 + side * 4 + k, 0.2, subdiv=1)
# Keystone: carved shield, icy crest and radiating inlaid rune star
key_poly = [(-0.56, 0.0), (0.56, 0.0), (0.82, 1.25), (0.55, 1.78), (0.0, 2.10), (-0.55, 1.78), (-0.82, 1.25)]
B.extrude_poly("keystone", key_poly, 0.62, ice_ai, origin=(3.03, 0, 16.05), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.085, segments=2)
B.ring_torus("keystone_ring", (3.40, 0, 16.95), 0.45, 0.075, silver, segments=28, sides=8, axis="X")
for k in range(8):
    a = k * TAU / 8
    ln = 0.68 if k % 2 == 0 else 0.47
    p1 = Vector((3.46, 0, 16.95)) + Vector((0, math.cos(a) * 0.12, math.sin(a) * 0.12))
    p2 = Vector((3.46, 0, 16.95)) + Vector((0, math.cos(a) * ln, math.sin(a) * ln))
    B.beam(f"keystone_star_{k}", p1, p2, 0.075, 0.045, crystal_glow, up=(1, 0, 0), bevel=0.012)
    if k % 2 == 0:
        mid = p1.lerp(p2, 0.62)
        for s in (-1, 1):
            q = mid + Vector((0, s * 0.13 * math.sin(a), -s * 0.13 * math.cos(a)))
            B.beam(f"keystone_star_twig_{k}_{s}", mid, q, 0.055, 0.04, crystal_glow, up=(1, 0, 0), bevel=0.01)
B.sphere_uv("keystone_heart", (3.49, 0, 16.95), (0.10, 0.19, 0.19), crystal_glow, segments=12, rings=8)
snow_drift("arch_crest_snow", (0.7, 0.0, 19.38), (0.95, 1.35, 0.38), 3601, 0.22)

# ===========================================================================
# 4. SPANDREL CROWN, PARAPET AND MERLONS
# ===========================================================================
B.set_collection("04_Parapet")
B.box("parapet_core", (-0.55, 0, 20.55), (3.15, 19.8, 2.55), ice_deep, bevel=0.08, segments=2)
# front and back facing above the hood (z 19.25..21.8)
for dx, xf in ((1, 1.06), (-1, -2.16)):
    ash_face_x(f"parapet_face_{dx}", xf, 0, 19.4, 19.26, 21.8, 3, 11, 0.32, ashlar, dx)
B.box("parapet_cornice_a", (-0.55, 0, 21.86), (3.55, 20.2, 0.22), ashlar, bevel=0.065, segments=2)
B.box("parapet_cornice_b", (-0.55, 0, 22.08), (3.82, 20.55, 0.20), ice_deep, bevel=0.075, segments=2)
# carved rune band across the centre of the parapet
for k in range(9):
    rune_glyph(f"parapet_rune_{k}", -2.0 + k * 0.5, 20.55, 1.225, 0.42, rune if k % 2 else crystal_glow, k + 1)
# merlons with snow pillows
for k in range(11):
    yy = -9.0 + k * 1.8
    hh = 1.25 if k % 2 == 0 else 1.02
    B.box(f"merlon_{k}", (-0.55, yy, 22.16 + hh / 2), (3.02, 1.05, hh), ashlar if k % 3 else ice_ai, bevel=0.085, segments=2)
    if k % 2 == 0 or k == 5:
        snow_drift(f"merlon_snow_{k}", (-0.45, yy, 22.20 + hh), (1.35, 0.62, 0.26), 3700 + k, 0.18)
    if k % 3 == 0:
        B.crystal(f"merlon_shard_{k}", (-0.55, yy + 0.22, 22.24 + hh), (0.08, 0, 1), 1.7, 0.38, 5, ice_ai, seed=3710 + k, twist=0.3, rough=0.2)
# central gablet / crest spire over keystone
B.extrude_poly("gablet_center", [(-1.55, 0), (1.55, 0), (1.1, 1.1), (0, 2.25), (-1.1, 1.1)], 0.58, ashlar, origin=(-0.15, 0, 22.25), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.075, segments=2)
B.crystal("gablet_spire", (-0.15, 0, 23.55), (0.06, 0, 1), 8.2, 1.0, 6, ice_ai, seed=3760, bend=(0.28, 0.12, 0), twist=0.3, rough=0.18)
for s in (-1, 1):
    B.crystal(f"gablet_shard_{s}", (-0.15, s * 0.62, 23.7), (0.05, s * 0.35, 0.94), 3.7, 0.45, 5, ice_deep, seed=3765 + s, bend=(0.1, s * 0.1, 0), twist=0.25, rough=0.2)
snow_drift("gablet_snow", (-0.2, 0, 24.3), (0.95, 0.9, 0.36), 3769, 0.22)

# ===========================================================================
# 5. RAISED PORTSULLIS, CHAINS AND LOWER CARVED OPENING
# ===========================================================================
B.set_collection("05_Portcullis")
PX = 1.78
for k, yy in enumerate([-4.75, -3.75, -2.85, -1.92, -0.96, 0.0, 0.96, 1.92, 2.85, 3.75, 4.75]):
    topz = YC_ARCH + math.sqrt(max(0.1, R_ARCH ** 2 - (abs(yy) - C_ARCH) ** 2)) - 0.15 if abs(yy) >= C_ARCH else H - 0.15
    B.beam(f"portcullis_bar_{k}", (PX, yy, 9.85), (PX, yy, topz), 0.17, 0.15, bronze, up=(1, 0, 0), bevel=0.025)
    # downward bronze tooth / ice-drop on each bar
    B.crystal(f"portcullis_fang_{k}", (PX, yy, 9.9), (0, 0, -1), 0.86 + (0.18 if k % 3 == 0 else 0.0), 0.13, 6, bronze, seed=3800 + k, twist=0.2, rough=0.2)
for k, zz in enumerate((10.15, 11.45, 12.75, 14.05, 15.25)):
    w = arch_half_width(zz) - 0.22
    B.beam(f"portcullis_cross_{k}", (PX + 0.02, -w, zz), (PX + 0.02, w, zz), 0.15, 0.13, bronze, up=(0, 0, 1), bevel=0.024)
    for s in (-1, 1):
        B.sphere_uv(f"portcullis_boss_{k}_{s}", (PX + 0.11, s * (w - 0.22), zz), (0.11, 0.13, 0.13), bronze, segments=10, rings=6)
# chains from the winch plates up to the portcullis top corners (modelled links as a twisted tube)
for s in (-1, 1):
    chain_pts = [(2.71, s * 8.2, 5.15), (2.55, s * 7.7, 8.4), (2.38, s * 6.95, 11.7), (2.12, s * 5.75, 14.75), (1.88, s * 4.9, 15.75)]
    B.tube(f"portcullis_chain_{s}", chain_pts, [0.105, 0.095, 0.09, 0.085, 0.08], 7, iron_dark, smooth=False, twist=0.7)
    for k in range(6):
        t = (k + 0.5) / 6
        idx = min(len(chain_pts) - 2, int(t * (len(chain_pts) - 1)))
        p = Vector(chain_pts[idx]).lerp(Vector(chain_pts[idx + 1]), t * (len(chain_pts) - 1) - idx)
        B.ring_torus(f"chain_link_{s}_{k}", tuple(p), 0.135, 0.036, bronze, segments=14, sides=6, axis="Y" if k % 2 else "X")
# Winch drums mounted on the inner front of the arch jambs
for s in (-1, 1):
    B.beam(f"winch_axle_{s}", (2.15, s * 6.2, 10.9), (2.15, s * 5.55, 10.9), 0.34, 0.34, bronze, up=(0, 0, 1), bevel=0.06, segments=2)
    B.lathe(f"winch_drum_{s}", [(0.28, 0), (0.35, 0.06), (0.35, 0.42), (0.28, 0.50)], 12, bronze, center=(2.15, s * 5.5, 10.56), smooth=False)
# decorative icicles under the arch soffit, safely above head height
for i, (side, xx, yy) in enumerate([(1, 0.75, 2.5), (-1, 0.75, 2.5), (1, -0.6, 3.2), (-1, -0.6, 3.2), (1, 0.75, 3.85), (-1, 0.75, 3.85),
                                   (1, -0.6, 4.45), (-1, -0.6, 4.45), (1, 0.75, 4.95), (-1, 0.75, 4.95), (1, 0, 5.25), (-1, 0, 5.25)]):
    yy = side * yy
    if abs(yy) < C_ARCH:
        topz = H - 0.06
    else:
        topz = YC_ARCH + math.sqrt(max(0.1, R_ARCH ** 2 - (abs(yy) - C_ARCH) ** 2)) - 0.05
    icicle(f"soffit_icicle_{i}", (xx, yy, topz), R.uniform(0.9, 2.3), R.uniform(0.11, 0.2), (R.uniform(-0.08, 0.08), R.uniform(-0.05, 0.05)), ice_ai, 6, 3900 + i)

# ===========================================================================
# 6. TWIN TOWERS: COURSED MASONRY, WINDOWS, GALLERY, CROWN, ICICLES
# ===========================================================================
B.set_collection("06_Twin_Towers")


def tower_window(ti, tx, ty, theta, zc, scale, glass, lit=True):
    r = tower_radius(zc) + 0.06
    cx, cy = tx + math.cos(theta) * r, ty + math.sin(theta) * r
    U = Vector((-math.sin(theta), math.cos(theta), 0))
    V = Vector((0, 0, 1))
    N = Vector((math.cos(theta), math.sin(theta), 0))
    w, h = 0.92 * scale, 2.15 * scale
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.48 * scale), (w * 0.24, h - 0.12 * scale), (0, h + 0.24 * scale),
           (-w * 0.24, h - 0.12 * scale), (-w / 2, h - 0.48 * scale)]
    # glass slightly proud of the curved surface; the heavy surround bridges any curvature gap
    B.extrude_poly(f"tower_win_glass_{ti}_{theta:.2f}_{zc}", pts, 0.08, glass if lit else glass_dark, origin=tuple(Vector((cx, cy, zc)) + N * 0.035), U=U, V=V, N=N, bevel=0.025)
    # stone sill, jambs and pointed hood
    def W2(u, v, out=0.10):
        return tuple(Vector((cx, cy, zc)) + U * u + V * v + N * out)
    B.beam(f"tower_win_sill_{ti}_{theta:.2f}_{zc}", W2(-w * 0.64, -0.11, 0.10), W2(w * 0.64, -0.11, 0.10), 0.22, 0.32, ashlar, up=(0, 0, 1), bevel=0.055, segments=2)
    for s in (-1, 1):
        B.beam(f"tower_win_jamb_{ti}_{theta:.2f}_{zc}_{s}", W2(s * (w / 2 + 0.07), 0.0, 0.10), W2(s * (w / 2 + 0.07), h - 0.46 * scale, 0.10), 0.16, 0.25, ashlar, up=N, bevel=0.045, segments=2)
        B.beam(f"tower_win_hood_{ti}_{theta:.2f}_{zc}_{s}", W2(s * (w / 2 + 0.12), h - 0.50 * scale, 0.12), W2(0, h + 0.27 * scale, 0.12), 0.19, 0.30, ice_ai, up=N, bevel=0.05, segments=2)
    # slender bronze mullions
    B.beam(f"tower_win_mull_v_{ti}_{theta:.2f}_{zc}", W2(0, 0.02, 0.11), W2(0, h - 0.10 * scale, 0.11), 0.055, 0.055, bronze, up=N, bevel=0.012)
    for k in range(2):
        vv = h * (0.34 + 0.28 * k)
        ww = w * (0.47 - 0.04 * k)
        B.beam(f"tower_win_mull_h_{ti}_{theta:.2f}_{zc}_{k}", W2(-ww, vv, 0.11), W2(ww, vv, 0.11), 0.05, 0.05, bronze, up=(0, 0, 1), bevel=0.01)
    # keystone nose above the point
    B.crystal(f"tower_win_nose_{ti}_{theta:.2f}_{zc}", W2(0, h + 0.20 * scale, 0.18), tuple(N * 0.55 + V * 0.84), 0.48 * scale, 0.16 * scale, 5, rune if lit else crystal_glow, seed=int(zc * 31 + theta * 100) % 9973, twist=0.2, rough=0.15)


for ti, (tx, ty) in enumerate(TOWERS):
    # faceted translucent-looking core visible in the joints
    B.lathe(f"tower_core_{ti}", [(0.0, 1.2), (5.35, 1.2), (5.22, 8.0), (5.06, 15.0), (5.20, 20.0), (5.02, 24.0), (4.78, 28.0), (4.50, 31.45), (0.0, 31.45)],
            12, ice_deep, center=(tx, ty, 0), smooth=False, radial_fn=lambda a, j, z: 1 + 0.018 * math.sin(a * 5 + ti + j * 0.2))
    # lower shaft: individual block courses from z=1.65 to 23.0
    n_course, n_blocks = 25, 12
    z_start, z_end = 1.65, 22.95
    ch = (z_end - z_start) / n_course
    for cidx in range(n_course):
        zc = z_start + (cidx + 0.5) * ch
        rr = tower_radius(zc)
        stagger = 0.5 if cidx % 2 else 0.0
        for k in range(n_blocks):
            a = (k + stagger) * TAU / n_blocks + ti * 0.08
            bw = (TAU * rr / n_blocks) * 0.965
            dep = 0.62 + R.uniform(-0.06, 0.08)
            rcenter = rr - dep * 0.5 + R.uniform(0.01, 0.075)
            bx, by = tx + math.cos(a) * rcenter, ty + math.sin(a) * rcenter
            mat = ice_deep if (cidx * 3 + k + ti) % 7 == 0 else (ashlar if (cidx + k) % 5 == 0 else ice_ai)
            B.box(f"shaft_block_{ti}_{cidx}_{k}", (bx, by, zc), (bw, dep, ch - 0.045), mat, bevel=0.06,
                  segments=2, rot=(R.uniform(-0.018, 0.018), R.uniform(-0.018, 0.018), a + PI / 2))
    # lower string course
    B.lathe(f"tower_string_low_{ti}", [(5.10, 10.72), (5.55, 10.85), (5.56, 11.16), (5.21, 11.34)], 12, ashlar, center=(tx, ty, 0), smooth=False)
    # gallery corbels and projecting floor at z=23.0..24.25
    for k in range(12):
        a = k * TAU / 12 + (TAU / 24 if ti else 0.0)
        rr = tower_radius(22.5) - 0.08
        bx, by = tx + math.cos(a) * rr, ty + math.sin(a) * rr
        B.box(f"gallery_corbel_{ti}_{k}", (bx, by, 22.64), (0.72, 0.95, 0.92), ashlar if k % 2 else ice_deep, bevel=0.09, segments=2, rot=(0, 0, a + PI / 2))
    B.lathe(f"tower_gallery_floor_{ti}", [(4.92, 22.95), (5.65, 23.16), (6.16, 23.28), (6.20, 23.60), (5.85, 23.88), (4.90, 24.05)], 12, ashlar, center=(tx, ty, 0), smooth=False)
    # gallery parapet ring + crenel merlons
    B.lathe(f"gallery_parapet_{ti}", [(5.92, 23.78), (6.02, 23.78), (6.04, 24.22), (5.94, 24.25)], 24, ice_deep, center=(tx, ty, 0), smooth=False)
    for k in range(12):
        a = k * TAU / 12 + (TAU / 24 if ti else 0.0)
        rr = 5.97
        bx, by = tx + math.cos(a) * rr, ty + math.sin(a) * rr
        B.box(f"gallery_merlon_{ti}_{k}", (bx, by, 24.47), (1.48, 0.36, 0.82), ashlar if k % 2 else ice_ai, bevel=0.065, segments=2, rot=(0, 0, a + PI / 2))
        snow_drift(f"gallery_merlon_snow_{ti}_{k}", (bx, by, 24.86), (0.57, 0.28, 0.16), 4100 + ti * 30 + k, 0.17, subdiv=1)
    # upper shaft from z=24.05 to 31.15: 10 courses x 10 blocks, slightly narrower
    for cidx in range(10):
        zc = 24.18 + (cidx + 0.5) * 0.69
        rr = tower_radius(zc)
        stagger = 0.5 if cidx % 2 else 0.0
        for k in range(10):
            a = (k + stagger) * TAU / 10 + 0.2 + ti * 0.1
            bw = (TAU * rr / 10) * 0.964
            dep = 0.56 + R.uniform(-0.05, 0.05)
            rcenter = rr - dep * 0.5 + R.uniform(0.015, 0.06)
            bx, by = tx + math.cos(a) * rcenter, ty + math.sin(a) * rcenter
            mat = ashlar if (cidx + k) % 4 == 0 else (ice_deep if k % 6 == 0 else ice_ai)
            B.box(f"upper_block_{ti}_{cidx}_{k}", (bx, by, zc), (bw, dep, 0.646), mat, bevel=0.055, segments=2, rot=(R.uniform(-0.018, 0.018), R.uniform(-0.018, 0.018), a + PI / 2))
    # ornate crown cornice
    B.lathe(f"tower_cornice_{ti}", [(4.46, 30.95), (4.95, 31.12), (5.26, 31.36), (5.30, 31.64), (5.02, 31.88), (4.65, 32.0), (0.0, 32.0)], 12, ashlar, center=(tx, ty, 0), smooth=False)
    # wind-drifted snow shelf on the cornice, irregular lobes
    for k in range(7):
        a = k * TAU / 7 + 0.25 + ti * 0.16
        snow_drift(f"crown_snow_{ti}_{k}", (tx + math.cos(a) * 4.2, ty + math.sin(a) * 4.2, 32.03), (1.25, 0.9, 0.36), 4200 + ti * 20 + k, 0.24)
    # crystalline crown: one asymmetric mother crystal and five leaning daughters
    B.crystal(f"crown_spire_main_{ti}", (tx - 0.15, ty - 0.05, 31.82), (-0.035 + 0.035 * ti, 0.03, 1.0), 20.4 + 0.8 * ti, 4.52, 8, ice_ai, seed=4300 + ti,
              bend=(0.62 * (1 if ti == 0 else -1), 0.34, 0), twist=0.30, rough=0.14, flat=True)
    daughter_specs = [(0.25, 16.8, 2.05, 0.32, 11), (1.35, 15.3, 1.9, 0.36, 9), (2.65, 14.2, 1.75, 0.38, 8), (3.85, 15.6, 1.95, 0.35, 10), (5.15, 16.4, 2.1, 0.31, 10)]
    for k, (ang, ln, rad, lean, sides) in enumerate(daughter_specs):
        aa = ang + 0.22 * ti
        bx, by = tx + math.cos(aa) * 2.75, ty + math.sin(aa) * 2.75
        dx, dy, dz = math.cos(aa) * lean, math.sin(aa) * lean, 0.93
        B.crystal(f"crown_spire_daughter_{ti}_{k}", (bx, by, 31.95), (dx, dy, dz), ln + 0.3 * math.sin(k + ti), rad, sides, ice_ai if k % 2 else ice_deep,
                  seed=4320 + ti * 10 + k, bend=(math.cos(aa) * 0.7, math.sin(aa) * 0.7, 0), twist=0.33, rough=0.18)
        if k in (0, 2, 4):
            snow_drift(f"crown_spire_snow_{ti}_{k}", (bx + math.cos(aa) * 0.9, by + math.sin(aa) * 0.9, 33.0), (1.15, 0.75, 0.32), 4380 + ti * 10 + k, 0.24)
    # lower broken crystal outcrops growing from the plinth (front/sides only)
    for k, (ang, ln, rad, lean) in enumerate([(-0.55, 5.3, 1.15, 0.44), (-0.18, 3.9, 0.84, 0.52), (0.12, 4.6, 0.92, 0.50), (0.42, 3.1, 0.7, 0.56),
                                             (1.05, 4.4, 0.92, 0.43), (1.52, 5.5, 1.15, 0.34), (2.05, 3.7, 0.8, 0.50)]):
        aa = ang + (0.1 if ti else -0.06)
        bx, by = tx + math.cos(aa) * 5.55, ty + math.sin(aa) * 5.55
        B.crystal(f"base_crystal_{ti}_{k}", (bx, by, 0.15), (math.cos(aa) * lean, math.sin(aa) * lean, 0.94), ln, rad, 5 + (k % 2), ice_ai if k % 2 else ice_deep,
                  seed=4400 + ti * 20 + k, bend=(math.cos(aa) * 0.45, math.sin(aa) * 0.45, 0), twist=0.3, rough=0.20)
    # icicle fringes: gallery rim (36) + crown cornice rim (30)
    for k in range(36):
        a = k * TAU / 36 + 0.04 + ti * 0.07
        if k % 5 == 4:
            continue
        rr = 6.13 if k % 3 else 6.0
        top = (tx + math.cos(a) * rr, ty + math.sin(a) * rr, 23.40 + R.uniform(-0.04, 0.06))
        ln = R.uniform(0.55, 1.65) * (1.35 if k % 6 == 0 else 1.0)
        icicle(f"gallery_icicle_{ti}_{k}", top, ln, R.uniform(0.085, 0.16), (math.cos(a) * R.uniform(-0.03, 0.07), math.sin(a) * R.uniform(-0.03, 0.07)), ice_ai if k % 2 else ice_deep, 6, 4500 + ti * 60 + k)
    for k in range(30):
        a = k * TAU / 30 + 0.11 + ti * 0.09
        if k % 4 == 3:
            continue
        rr = 5.24
        top = (tx + math.cos(a) * rr, ty + math.sin(a) * rr, 31.25 + R.uniform(-0.03, 0.04))
        ln = R.uniform(0.65, 2.2) * (1.4 if k % 5 == 0 else 1.0)
        icicle(f"crown_icicle_{ti}_{k}", top, ln, R.uniform(0.09, 0.18), (math.cos(a) * R.uniform(-0.04, 0.08), math.sin(a) * R.uniform(-0.04, 0.08)), ice_ai if k % 3 else ice_deep, 6, 4550 + ti * 40 + k)
    # lancet windows around the visible faces, three tiers
    for zc, sc in ((6.4, 0.92), (14.0, 1.0), (17.5, 0.95), (26.6, 0.92), (29.35, 0.76)):
        for ang in (-0.62, -0.20, 0.20, 0.62):
            theta = ang + (0.10 if ti else -0.08)
            lit = True
            glass = glass_amber if (zc < 8 and abs(ang) > 0.3 and ti == 0) else (glass_cyan if (int(zc * 10) + int((ang + 1) * 10)) % 3 else glass_dark)
            if zc > 24 and abs(ang) > 0.4 and int(zc * 10) % 2 == 0:
                continue
            tower_window(ti, tx, ty, theta, zc, sc, glass, lit)
    # Also a few rear windows for orbit completeness
    for zc in (14.5, 26.8):
        for ang in (PI - 0.45, PI + 0.3):
            tower_window(ti, tx, ty, ang + (0.08 if ti else -0.08), zc, 0.9, glass_dark if zc > 20 else glass_cyan, False)

# ===========================================================================
# 7. CONNECTING WALLS, REMAINS AND SNOW PILES
# ===========================================================================
B.set_collection("07_Link_Walls")
for sy in (-1, 1):
    B.box(f"link_wall_core_{sy}", (-0.75, sy * 10.75, 11.75), (3.25, 2.65, 23.5), ashlar, bevel=0.09, segments=2)
    ash_face_x(f"link_wall_front_{sy}", 0.88, sy * 10.75, 2.45, 0.2, 22.5, 14, 1, 0.30, ashlar, 1)
    B.box(f"link_wall_cap_{sy}", (-0.75, sy * 10.75, 23.62), (3.6, 3.0, 0.28), ice_ai, bevel=0.09, segments=2)
    for k in range(2):
        snow_drift(f"link_wall_snow_{sy}_{k}", (-0.4, sy * (10.15 + k * 0.95), 23.76), (1.35, 0.62, 0.30), 4700 + sy * 3 + k, 0.2)
    # a small but actual outer stair/landing shelf outside the passage, kept outside the route
    for k in range(3):
        B.box(f"outer_shelf_{sy}_{k}", (5.3 + k * 0.55, sy * (12.1 + k * 0.25), 0.2 - k * 0.05), (0.92, 3.2 - k * 0.3, 0.52 - k * 0.10), ashlar, bevel=0.10, segments=2, rot=(0, 0, sy * 0.08))
        snow_drift(f"outer_shelf_snow_{sy}_{k}", (5.2 + k * 0.55, sy * (12.2 + k * 0.25), 0.61 - k * 0.07), (0.48, 1.15 - k * 0.12, 0.2), 4740 + sy * 5 + k, 0.2, subdiv=1)
# broken slabs and ice chunks embedded around the outer flanks (never in the passage)
for k, (bx, by, rr, hh, mat) in enumerate([(4.55, 21.1, 1.25, 1.05, ice_ai), (3.6, -20.5, 1.0, 0.8, ice_deep), (4.9, 18.6, 0.8, 0.62, ashlar),
                                          (4.3, -18.1, 1.15, 0.88, ice_ai), (-4.3, 20.8, 1.35, 1.1, ashlar), (-4.8, -19.9, 1.1, 0.9, ice_deep),
                                          (2.4, 22.2, 0.8, 0.6, ice_ai), (2.1, -22.3, 0.95, 0.75, ice_deep)]):
    B.ico_blob(f"broken_slab_{k}", (bx, by, hh * 0.36), (rr, rr * 0.86, hh), 4800 + k, mat, subdiv=2, amount=0.24, smooth=False, flat_bottom=-hh * 0.36)
    if k % 2 == 0:
        snow_drift(f"broken_slab_snow_{k}", (bx, by, hh * 0.67), (rr * 0.72, rr * 0.55, 0.26), 4820 + k, 0.2, subdiv=1)

# ===========================================================================
# 8. HERALDIC BANNERS, LANTERNS AND FINISHING ORNAMENT
# ===========================================================================
B.set_collection("08_Banners_Lanterns")


def banner(label, yc, top_z, width, length):
    cols, rows = 6, 15
    xbase = 3.02
    verts, faces = [], []
    for layer in (0, 1):
        for j in range(rows + 1):
            v = j / rows
            halfw = width / 2
            for i in range(cols + 1):
                u = i / cols
                w = (u - 0.5) * 2.0 * halfw
                # The bottom row rises at the centre to cut a real swallowtail
                # notch; all rows stay a regular grid, so the cloth is watertight.
                z = top_z - v * length + (0.62 * (1 - abs(u - 0.5) * 2) if j == rows else 0.0)
                wave = 0.075 * math.sin(v * 9.0 + (0.5 if layer else 0.0)) * math.sin(u * PI) + 0.035 * math.sin(v * 17 + u * 4)
                verts.append((xbase + layer * 0.042 + wave, yc + w, z))
    n_layer = (rows + 1) * (cols + 1)
    for layer in (0, 1):
        off = layer * n_layer
        for j in range(rows):
            for i in range(cols):
                a = off + j * (cols + 1) + i
                b = a + 1
                c = b + (cols + 1)
                d = a + (cols + 1)
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    # stitch the cloth edges with thickness
    for i in range(cols):
        faces.append((i, i + 1, i + 1 + n_layer, i + n_layer))
        b = rows * (cols + 1) + i
        faces.append((b + 1, b, b + n_layer, b + 1 + n_layer))
    for j in range(rows):
        a, b = j * (cols + 1), (j + 1) * (cols + 1)
        faces.append((b, a, a + n_layer, b + n_layer))
        a2, b2 = j * (cols + 1) + cols, (j + 1) * (cols + 1) + cols
        faces.append((a2, b2, b2 + n_layer, a2 + n_layer))
    B.mesh_obj(label + "_cloth", verts, faces, banner_blue, smooth=True)
    return xbase + 0.09


for bi, yc in enumerate((-3.35, 3.35)):
    top_z, ln, ww = 18.72, 5.25, 1.22
    xf = banner(f"banner_{bi}", yc, top_z, ww, ln)
    # rod and spear finials
    B.beam(f"banner_rod_{bi}", (3.03, yc - 0.76, top_z + 0.06), (3.03, yc + 0.76, top_z + 0.06), 0.09, 0.09, bronze, up=(0, 0, 1), bevel=0.022)
    for s in (-1, 1):
        B.crystal(f"banner_finial_{bi}_{s}", (3.03, yc + s * 0.76, top_z + 0.06), (0, s, 0.08), 0.72, 0.14, 6, crystal_glow, seed=4900 + bi * 2 + s, twist=0.2, rough=0.2)
    # silver stitched border: two sides and batten line
    for s in (-1, 1):
        pts = [(3.11 + 0.035 * math.sin(v * 9.0) * math.sin(0.5 * PI), yc + s * (ww / 2) * (1.0 if v < 0.72 else 1.0 - (v - 0.72) / 0.28 * 0.30), top_z - 0.10 - v * (ln - 0.30)) for v in [i / 12 for i in range(13)]]
        B.tube(f"banner_hem_{bi}_{s}", pts, 0.032, 6, silver)
    B.beam(f"banner_top_hem_{bi}", (xf, yc - ww / 2, top_z - 0.08), (xf, yc + ww / 2, top_z - 0.08), 0.045, 0.04, silver, up=(1, 0, 0), bevel=0.01)
    # silver ice-star heraldry, floating just in front of the cloth
    ec_z = top_z - ln * 0.46
    ex = xf + 0.075
    B.ring_torus(f"banner_medallion_{bi}", (ex, yc, ec_z), 0.33, 0.036, silver, segments=24, sides=6, axis="X")
    for k in range(6):
        a = k * TAU / 6 + PI / 6
        p0 = Vector((ex, yc + math.cos(a) * 0.11, ec_z + math.sin(a) * 0.11))
        p1 = Vector((ex, yc + math.cos(a) * 0.58, ec_z + math.sin(a) * 0.58))
        B.beam(f"banner_star_{bi}_{k}", p0, p1, 0.062, 0.038, silver, up=(1, 0, 0), bevel=0.012)
        mid = p0.lerp(p1, 0.66)
        for s in (-1, 1):
            q = mid + Vector((0, s * 0.14 * math.sin(a), -s * 0.14 * math.cos(a)))
            B.beam(f"banner_star_twig_{bi}_{k}_{s}", mid, q, 0.052, 0.036, silver, up=(1, 0, 0), bevel=0.01)
    B.crystal(f"banner_star_heart_{bi}", (ex, yc, ec_z), (1, 0, 0), 0.22, 0.14, 6, crystal_glow, seed=4920 + bi, twist=0.3, rough=0.2)
    # lower double-chevron charge
    for cidx, dz in enumerate((-0.95, -1.34)):
        for s in (-1, 1):
            B.beam(f"banner_chevron_{bi}_{cidx}_{s}", (ex - 0.02, yc + s * 0.42, ec_z + dz + 0.24), (ex - 0.02, yc, ec_z + dz), 0.075, 0.045, silver, up=(1, 0, 0), bevel=0.013)

# Bronze hanging lanterns on the two pier fronts
for li, sy in enumerate((-1, 1)):
    lx, ly, lz = 3.45, sy * 6.95, 8.72
    B.beam(f"gate_lantern_arm_{li}", (2.55, sy * 7.35, 9.42), (lx, ly, 9.58), 0.08, 0.10, bronze, up=(0, 0, 1), bevel=0.02)
    B.tube(f"gate_lantern_scroll_{li}", [(2.6, sy * 7.38, 9.0), (2.7, sy * 7.25, 8.75), (2.95, sy * 6.96, 8.8), (3.0, sy * 6.85, 9.1), (2.85, sy * 6.95, 9.28), (2.72, sy * 7.14, 9.22)], 0.045, 7, bronze)
    B.tube(f"gate_lantern_chain_{li}", [(lx, ly, 9.55), (lx, ly, 9.26)], 0.035, 6, iron_dark)
    B.lathe(f"gate_lantern_cap_{li}", [(0.40, 0.0), (0.32, 0.13), (0.15, 0.27), (0.08, 0.42)], 6, bronze, center=(lx, ly, 9.22), smooth=False)
    B.lathe(f"gate_lantern_glow_{li}", [(0.20, 0.0), (0.30, 0.08), (0.30, 0.52), (0.20, 0.60)], 6, glass_amber, center=(lx, ly, 8.56), smooth=False)
    B.lathe(f"gate_lantern_base_{li}", [(0.03, 0.0), (0.22, 0.06), (0.32, 0.16), (0.34, 0.24)], 6, bronze, center=(lx, ly, 8.34), smooth=False)
    B.crystal(f"gate_lantern_drop_{li}", (lx, ly, 8.34), (0, 0, -1), 0.45, 0.11, 6, bronze, seed=5000 + li, twist=0.3, rough=0.2)

# A final scatter of small crystals at the threshold shoulders and lower arch springers
B.set_collection("09_Crystal_Clusters")
for ci, (cx, cy, cz, n, seed) in enumerate([(3.25, 5.9, 0.15, 5, 5100), (3.25, -5.9, 0.15, 5, 5110), (-3.8, 11.9, 0.2, 4, 5120), (-3.8, -11.9, 0.2, 4, 5130)]):
    cr = random.Random(seed)
    for k in range(n):
        a = cr.uniform(0, TAU)
        rad = cr.uniform(0.05, 0.75)
        base = (cx + math.cos(a) * rad, cy + math.sin(a) * rad, cz)
        out = Vector((math.cos(a) * cr.uniform(0.2, 0.55), cr.uniform(-0.45, 0.45), 1.0)).normalized()
        B.crystal(f"cluster_{ci}_{k}", base, tuple(out), cr.uniform(0.65, 2.0), cr.uniform(0.16, 0.33), 5 + k % 2,
                  crystal_glow if k == 0 else (ice_ai if k % 2 else ice_deep), seed=seed + k, bend=(out.x * 0.16, out.y * 0.16, 0), twist=0.3, rough=0.22)
    snow_drift(f"cluster_snow_{ci}", (cx + 0.1, cy, cz - 0.03), (0.82, 0.72, 0.25), seed + 99, 0.22, subdiv=1)

# ===========================================================================
# 10. SAVE SOURCE, EXPORT GLB, RENDER REVIEW PLATES
# ===========================================================================
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)
B.stage_and_render(NAME, [
    {"name": "hero", "pos": (68.0, -49.0, 32.0), "target": (-0.2, 0, 26.5), "lens": 34, "samples": 42},
    {"name": "approach_detail", "pos": (19.5, -7.0, 11.0), "target": (0.5, -1.0, 12.5), "lens": 45, "samples": 42},
    {"name": "tower_crown", "pos": (15.0, 7.0, 37.0), "target": (-0.8, 12.5, 34.0), "lens": 48, "samples": 38},
    {"name": "through_arch", "pos": (28.0, 0.0, 5.8), "target": (-1.0, 0.0, 13.0), "lens": 44, "samples": 36},
], ground_color=(0.28, 0.36, 0.46), sun_color=(1.0, 0.83, 0.68), sun_energy=3.4, sky=(0.25, 0.38, 0.60), exposure=0.15, ground_z=-0.06)
