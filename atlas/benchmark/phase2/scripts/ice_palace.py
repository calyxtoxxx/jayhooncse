"""Phase 2 Ice Kingdom asset: The Rimewrought Palace (Blender 5.3.1).

Run from the repository root:
    blender.exe -b -P atlas/benchmark/phase2/scripts/ice_palace.py

An original inhabited frozen palace: an ashlar ceremonial terrace with a broad
frozen stair, a deep-set carved portal, a long gabled great hall with a steep
glazed ice roof and rose windows, arcaded side aisles, flying buttresses, an
asymmetric trio of towers (fractured crystal crown / clock-and-bell belfry /
round stair turret), heraldic banners, rune friezes, balustrades, icicles and
snow drifts.  +Y is the front, Z is up, origin is ground centre.
"""
from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import ice_arch_common as C
from ice_arch_common import B

import bpy
from mathutils import Vector

PI, TAU = math.pi, math.tau
NAME = "Phase2_IcePalace"
ROOT = B.reset(NAME, seed=2401)
R = random.Random(2417)
SKIP_RENDER = os.environ.get("ICE_SKIP_RENDER") == "1"

# Keep every ashlar block individually modelled and bevelled, but use a single
# bevel segment for box-shaped blocks: this preserves the hand-cut silhouette
# while keeping the GLB inside its 18 MB budget.
_bench_box = B.box


def _single_bevel_box(*args, **kwargs):
    if kwargs.get("segments", 1) > 1:
        kwargs["segments"] = 1
    return _bench_box(*args, **kwargs)


B.box = _single_bevel_box

# ---------------------------------------------------------------------------
# Materials (five existing ice sets + restrained flat accents)
# ---------------------------------------------------------------------------
borealis = B.pbr("palace_borealis_ice", "ice", "glacial_ai", rough=0.24, metal=0.04, normal_strength=1.1, uv_tile=3.2)
ashlar = B.pbr("palace_ancient_ashlar", "ice", "ancient_ice_ashlar", rough=0.52, metal=0.02, normal_strength=1.2, uv_tile=3.4)
glaze = B.pbr("palace_glacier_roof_ice", "ice", "glacial_ice", rough=0.23, metal=0.06, normal_strength=1.0, uv_tile=2.7)
snow = B.pbr("palace_rime_snow", "ice", "rime_snow", rough=0.84, normal_strength=0.9, uv_tile=2.6)
bronze = B.pbr("palace_frozen_bronze", "ice", "frozen_bronze", rough=0.56, metal=0.74, normal_strength=1.0, uv_tile=2.0)
stone_dark = B.flat("palace_dark_stone", (0.035, 0.065, 0.09), rough=0.62, metal=0.08)
core_dark = B.flat("palace_shadow_core", (0.012, 0.032, 0.055), rough=0.48)
rune_glow = B.flat("palace_rune_cyan", (0.14, 0.56, 0.84), rough=0.14, emit_color=(0.08, 0.48, 0.92), emit_strength=3.0)
rune_amber = B.flat("palace_rune_amber", (0.92, 0.48, 0.16), rough=0.18, emit_color=(1.0, 0.36, 0.07), emit_strength=2.8)
glass_dark = B.flat("palace_window_dark", (0.012, 0.04, 0.08), rough=0.10, metal=0.42)
glass_cyan = B.flat("palace_window_cyan", (0.035, 0.20, 0.36), rough=0.10, emit_color=(0.03, 0.29, 0.66), emit_strength=1.10)
glass_amber = B.flat("palace_window_amber", (0.62, 0.28, 0.08), rough=0.14, emit_color=(1.0, 0.31, 0.045), emit_strength=1.10)
heart_ice = B.flat("palace_heart_crystal", (0.10, 0.50, 0.76), rough=0.12, emit_color=(0.06, 0.42, 0.72), emit_strength=1.5, coat=0.7)
banner_blue = B.flat("palace_banner_midnight", (0.025, 0.07, 0.16), rough=0.88, double_sided=True)
silver = B.flat("palace_silver_thread", (0.56, 0.74, 0.80), rough=0.34, metal=0.58)
iron = B.flat("palace_dark_iron", (0.035, 0.05, 0.065), rough=0.48, metal=0.70)

ASH = [ashlar, ashlar, ashlar, borealis, stone_dark]
ASH_COOL = [ashlar, ashlar, borealis, borealis, stone_dark]
ASH_LIGHT = [ashlar, ashlar, borealis, ashlar]

# Primary plan dimensions ----------------------------------------------------
CX = -0.10
HX = 3.90
XW_L, XW_R = CX - HX, CX + HX
YF, YB = 2.85, -4.00
ZB, ZE, GH = 2.30, 14.30, 7.90
APEX = ZE + GH
GW = 4.45
TX_L, TX_R = -8.35, 7.45
TY0, TY1 = -5.30, 4.65
TX_C, TY_C = (TX_L + TX_R) * 0.5, (TY0 + TY1) * 0.5
TX_W, TY_D = TX_R - TX_L, TY1 - TY0
ARC_X = 6.05
ARC_L, ARC_R = CX - ARC_X, CX + ARC_X


# ---------------------------------------------------------------------------
# Local railing helpers
# ---------------------------------------------------------------------------
def balustrade_line(label, p0, p1, base_z, bal_mat, rail_mat, snow_mat, spacing=0.29,
                    post_mat=None, posts=True, snow_strip=True, post_scale=1.0):
    p0, p1 = Vector((p0[0], p0[1], base_z)), Vector((p1[0], p1[1], base_z))
    vec = p1 - p0
    length = vec.length
    if length < 0.2:
        return
    # base and hand rails
    B.beam(f"{label}_base_rail", tuple(p0 + Vector((0, 0, 0.10))), tuple(p1 + Vector((0, 0, 0.10))),
           0.23, 0.20, rail_mat, up=(0, 0, 1), bevel=0.04, segments=2)
    B.beam(f"{label}_hand_rail", tuple(p0 + Vector((0, 0, 0.955))), tuple(p1 + Vector((0, 0, 0.955))),
           0.24, 0.20, bal_mat, up=(0, 0, 1), bevel=0.05, segments=2)
    # turned ice balusters
    n = max(1, int(round((length - 0.30) / spacing)))
    for i in range(n):
        t = (i + 0.5) / n
        pos = p0.lerp(p1, t)
        B.lathe(f"{label}_baluster_{i}",
                [(0.070, 0.0), (0.095, 0.045), (0.055, 0.12), (0.082, 0.26), (0.060, 0.42),
                 (0.092, 0.56), (0.075, 0.63), (0.048, 0.70)],
                7, bal_mat, center=(pos.x, pos.y, base_z + 0.20), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + 0.035 * math.sin(a * 3 + j * 0.9))
    if snow_strip:
        q0, q1 = p0.lerp(p1, 0.035) + Vector((0, 0, 1.07)), p0.lerp(p1, 0.965) + Vector((0, 0, 1.07))
        B.beam(f"{label}_snow_rail", tuple(q0), tuple(q1), 0.155, 0.125, snow_mat,
               up=(0, 0, 1), bevel=0.06, segments=2)
    if posts:
        for pi, pos in ((0, p0), (1, p1)):
            B.box(f"{label}_post_{pi}", (pos.x, pos.y, base_z + 0.54), (0.28, 0.28, 1.08),
                  post_mat or rail_mat, bevel=0.045, segments=2)
            B.box(f"{label}_post_cap_{pi}", (pos.x, pos.y, base_z + 1.115), (0.37, 0.37, 0.11),
                  bal_mat, bevel=0.035, segments=2)
            B.crystal(f"{label}_post_finial_{pi}", (pos.x, pos.y, base_z + 1.15), (0, 0, 1),
                      0.50 * post_scale, 0.105 * post_scale, 6, borealis,
                      seed=3000 + int(abs(pos.x * 73 + pos.y * 29)) + pi, twist=0.3, rough=0.2)
            C.snow_drift(f"{label}_post_snow_{pi}", (pos.x, pos.y, base_z + 1.18),
                         (0.205, 0.20, 0.105), 3100 + pi + int(abs(pos.x * 11 + pos.y * 13)),
                         snow_mat, amount=0.16, subdiv=1, cut=0.28)


def turned_post(label, x, y, base_z, height, width, shaft_mat, cap_mat, finial_mat, finial_len=0.9,
                snow_mat=None, seed=0):
    """Square plinth, turned ringed shaft, ice capital and crystal finial."""
    B.box(f"{label}_plinth", (x, y, base_z + height * 0.11), (width * 1.28, width * 1.28, height * 0.22),
          cap_mat, bevel=0.045, segments=2)
    B.lathe(f"{label}_shaft", [(width * 0.42, 0.0), (width * 0.55, height * 0.08), (width * 0.48, height * 0.18),
                              (width * 0.54, height * 0.34), (width * 0.43, height * 0.50), (width * 0.50, height * 0.66),
                              (width * 0.44, height * 0.78), (width * 0.56, height * 0.86), (width * 0.58, height * 0.91),
                              (0.03, height * 0.94)], 8, shaft_mat, center=(x, y, base_z + height * 0.12), smooth=False,
            radial_fn=lambda a, j, z: 1.0 + 0.04 * math.sin(a * 4 + j * 1.7))
    cap_z = base_z + height * 0.12 + height * 0.94
    B.box(f"{label}_cap", (x, y, cap_z + 0.06), (width * 1.34, width * 1.34, 0.14), cap_mat, bevel=0.035, segments=2)
    B.crystal(f"{label}_finial", (x, y, cap_z + 0.12), (0.03, 0.02, 1), finial_len, width * 0.38, 6, finial_mat,
              seed=seed, twist=0.3, rough=0.2, bend=(0.06, 0.04, 0))
    if snow_mat is not None:
        C.snow_drift(f"{label}_snow", (x, y, cap_z + 0.17), (width * 0.75, width * 0.7, 0.13), seed + 7,
                     snow_mat, amount=0.17, subdiv=1, cut=0.25)


# ===========================================================================
# 01  CEREMONIAL TERRACE, BROAD FROZEN STAIR, BALUSTRADES AND SNOW
# ===========================================================================
B.set_collection("01_Terrace_Stairs")
B.box("terrace_core", (TX_C, TY_C, ZB * 0.5), (TX_W, TY_D, ZB), core_dark, bevel=0.06, segments=2)
front_y_face = TY1 + 0.23
back_y_face = TY0 - 0.23
C.courses_y("terrace_front", front_y_face, TX_C, TX_W, 0.0, ZB, 4, 1.02, 0.38, ASH, +1, R, bevel=0.045, segments=2)
C.courses_y("terrace_rear", back_y_face, TX_C, TX_W, 0.0, ZB, 4, 1.02, 0.38, ASH_COOL, -1, R, bevel=0.0, segments=1)
C.courses_x("terrace_left", TX_L - 0.23, TY_C, TY_D, 0.0, ZB, 4, 0.95, 0.38, ASH_COOL, -1, R, bevel=0.0, segments=1)
C.courses_x("terrace_right", TX_R + 0.23, TY_C, TY_D, 0.0, ZB, 4, 0.95, 0.38, ASH, +1, R, bevel=0.0, segments=1)

# projecting string course and dentils around the terrace crown
B.box("terrace_cornice_front", (TX_C, TY1 + 0.16, ZB + 0.08), (TX_W + 0.30, 0.60, 0.24), ashlar, bevel=0.06, segments=2)
B.box("terrace_cornice_rear", (TX_C, TY0 - 0.16, ZB + 0.08), (TX_W + 0.30, 0.60, 0.24), ashlar, bevel=0.06, segments=2)
B.box("terrace_cornice_left", (TX_L - 0.16, TY_C, ZB + 0.08), (0.56, TY_D + 0.62, 0.24), borealis, bevel=0.06, segments=2)
B.box("terrace_cornice_right", (TX_R + 0.16, TY_C, ZB + 0.08), (0.56, TY_D + 0.62, 0.24), borealis, bevel=0.06, segments=2)
for k in range(24):
    xx = TX_L + 0.42 + k * (TX_W - 0.84) / 23.0
    B.box(f"terrace_dentil_front_{k}", (xx, TY1 + 0.36, ZB - 0.10), (0.22, 0.24, 0.22),
          ashlar if k % 2 else borealis, bevel=0.035, segments=1)

# large crystal flagstones on the walkable terrace apron
slab_specs = []
for ix in range(12):
    for iy in range(2):
        slab_specs.append((TX_L + 0.46 + (ix + 0.5) * 14.58 / 12.0, 2.92 + (iy + 0.5) * 1.47 / 2.0, 1.10, 0.68))
for iy in range(5):
    slab_specs.append((-6.05, -4.86 + (iy + 0.5) * 5.70 / 5.0, 2.88, 1.07))
    slab_specs.append((5.56, -4.86 + (iy + 0.5) * 5.45 / 5.0, 2.68, 1.02))
for ix in range(11):
    slab_specs.append((TX_L + 1.40 + (ix + 0.5) * 13.25 / 11.0, -4.88, 1.13, 0.62))
for k, (sx, sy, sw, sd) in enumerate(slab_specs):
    B.box(f"terrace_flag_{k}", (sx + R.uniform(-0.025, 0.025), sy + R.uniform(-0.02, 0.02), ZB + 0.028),
          (sw - 0.035, sd - 0.035, 0.095), [ashlar, borealis, glaze, ashlar][k % 4], bevel=0.033, segments=1,
          rot=(R.uniform(-0.008, 0.008), R.uniform(-0.008, 0.008), R.uniform(-0.012, 0.012)))

# broad frozen stair: 10 individually modelled ashlar treads with a glazed runner
STAIR_W = 4.72
stair_top_y = 5.18
for k in range(10):
    t_down = 9 - k
    y_front = stair_top_y + t_down * 0.34
    z_top = 2.38 - t_down * 0.235
    y_center = (y_front + (TY1 - 0.05)) * 0.5
    depth = y_front - (TY1 - 0.05)
    B.box(f"stair_tread_{k}", (CX, y_center, z_top - 0.1175), (STAIR_W - (0.05 if k % 3 else 0.0), depth, 0.235),
          [ashlar, borealis, ashlar, glaze][k % 4], bevel=0.04, segments=2)
    # blue ice centre runner and inset glowing threshold bars
    B.box(f"stair_runner_{k}", (CX, y_center, z_top + 0.018), (1.58, depth - 0.16, 0.045),
          glaze if k % 2 else borealis, bevel=0.016, segments=1)
    if k >= 2 and k % 2 == 0:
        C.rune_glyph_plane(f"stair_rune_{k}", (CX, y_center - 0.01, z_top + 0.048), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                           0.20, rune_glow if k % 4 == 0 else rune_amber, kind=k, line=0.038, thick=0.025,
                           out=0.0, bevel=0.006)
    # snow heaped on the outer corners of alternate treads
    if k % 2 == 0 or k == 9:
        for s in (-1, 1):
            C.snow_drift(f"stair_snow_{k}_{s}", (CX + s * 2.08, y_front - 0.18, z_top + 0.055),
                         (0.29, 0.31, 0.13), 4100 + k * 3 + s, snow, amount=0.22, subdiv=1, cut=0.36)

# sloping cheek walls stepping down beside the stair
for s in (-1, 1):
    xx = CX + s * 2.60
    for j in range(5):
        y_c = 8.08 - j * 0.70
        top = 1.22 + j * 0.36
        B.box(f"stair_cheek_{s}_{j}", (xx, y_c, top * 0.5), (0.46, 0.80, top),
              ashlar if j % 2 == 0 else borealis, bevel=0.06, segments=2)
        C.snow_drift(f"stair_cheek_snow_{s}_{j}", (xx, y_c + 0.02, top + 0.04), (0.26, 0.42, 0.14),
                     4250 + j * 5 + s, snow, amount=0.2, subdiv=1, cut=0.35)
    # bottom newel with glowing lantern
    nz = 0.0
    B.box(f"stair_newel_base_{s}", (xx, 8.48, 0.42), (0.66, 0.66, 0.84), ashlar, bevel=0.06, segments=2)
    B.box(f"stair_newel_cap_{s}", (xx, 8.48, 0.92), (0.78, 0.78, 0.16), borealis, bevel=0.045, segments=2)
    for q in range(4):
        a = TAU * q / 4 + PI / 4
        C.rune_glyph_plane(f"stair_newel_rune_{s}_{q}", (xx + math.cos(a) * 0.335, 8.48 + math.sin(a) * 0.335, 0.46),
                           (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0), 0.30,
                           rune_glow, kind=q + (0 if s > 0 else 2), line=0.04, thick=0.04, out=0.0)
    C.lantern_hex(f"stair_lantern_{s}", (xx, 8.48, 1.0), 0.72, bronze, glass_amber, borealis, snow, rune_amber,
                  seed=4300 + s, snow=True)

# terrace front balustrades between stair, stair turret and belfry
balustrade_line("terrace_bal_left", (-4.08, 4.47), (CX - 2.89, 4.47), ZB + 0.12, borealis, ashlar, snow, spacing=0.29)
balustrade_line("terrace_bal_right", (CX + 2.89, 4.47), (4.92, 4.47), ZB + 0.12, borealis, ashlar, snow, spacing=0.29)

# low faceted ice outcrops and snow banks grounding the terrace
for k, (bx, by, sx, sy, hh, mat) in enumerate([
        (-8.15, 3.25, 1.35, 1.15, 0.82, borealis), (7.85, 3.75, 1.25, 1.05, 0.74, borealis),
        (-7.85, -4.65, 1.35, 0.95, 0.84, ashlar), (7.05, -4.72, 1.18, 0.95, 0.70, borealis),
        (-4.75, 4.95, 0.95, 0.72, 0.52, ashlar), (4.20, 4.98, 0.92, 0.68, 0.48, borealis)]):
    B.ico_blob(f"terrace_outcrop_{k}", (bx, by, hh * 0.42), (sx, sy, hh), 4400 + k, mat, subdiv=2, amount=0.24,
               smooth=False, flat_bottom=-hh * 0.42)
    C.snow_drift(f"terrace_outcrop_snow_{k}", (bx + 0.05, by + 0.08, hh * 0.87), (sx * 0.72, sy * 0.64, 0.25),
                 4450 + k, snow, amount=0.22, subdiv=1, cut=0.45)
for k, (sx, sy) in enumerate([(-6.25, 5.05), (5.65, 5.08), (-7.65, 4.25), (6.95, 4.72), (1.95, 8.12), (-2.9, 8.10), (-8.45, 1.55)]):
    C.snow_drift(f"terrace_apron_snow_{k}", (sx, sy, 0.28), (0.84, 0.46, 0.34), 4500 + k, snow,
                 amount=0.22, subdiv=2, cut=0.58)

# crystal outcrops framing the stair foot and rear corner
C.crystal_cluster("stair_crystal_left", (-4.05, 6.05, 0.06), 6, 4600, [borealis, glaze], size=(0.85, 2.15), radius=(0.16, 0.36),
                  glow_mat=heart_ice, snow_mat=snow)
C.crystal_cluster("stair_crystal_right", (4.15, 5.85, 0.06), 5, 4620, [borealis, glaze], size=(0.75, 1.75), radius=(0.15, 0.32),
                  glow_mat=heart_ice, snow_mat=snow)
C.crystal_cluster("rear_crystal", (-6.65, -4.12, 0.06), 4, 4640, [glaze, borealis], size=(0.6, 1.25), radius=(0.12, 0.23),
                  glow_mat=heart_ice, snow_mat=snow)

# ===========================================================================
# 02  GREAT HALL SHELL, COURSED ASHLAR, CORNICES AND GABLES
# ===========================================================================
B.set_collection("02_Great_Hall_Masonry")
B.box("hall_core", (CX, (YF + YB) * 0.5, (ZB + ZE) * 0.5), (2 * HX - 0.10, YF - YB - 0.08, ZE - ZB),
      core_dark, bevel=0.055, segments=1)
# roof prism core (gable triangle extruded along Y)
B.extrude_poly("hall_roof_core", [(-GW, 0), (GW, 0), (0, GH)], YF - YB + 0.20, core_dark,
               origin=(CX, (YF + YB) * 0.5, ZE), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))

PORTAL_HALF, PORTAL_SPRING, PORTAL_RISE = 1.32, ZB + 3.0, 3.00   # apex = 8.30, row boundary
PORTAL_HOOD_OUT = 0.98


def portal_intervals(zlo, zhi):
    a, b = -HX + 0.02, HX - 0.02
    if zlo >= PORTAL_SPRING + PORTAL_RISE - 1e-4:
        return [(a, b)]
    gap = C.arch_x_at(zhi, PORTAL_HALF, PORTAL_SPRING, PORTAL_RISE) + PORTAL_HOOD_OUT + 0.075
    gap = max(gap, 0.92)
    return [(a, -gap), (gap, b)]


FRONT_Y = YF + 0.24
BACK_Y = YB - 0.24
LEFT_X = XW_L - 0.24
RIGHT_X = XW_R + 0.24
C.courses_y("hall_front_courses", FRONT_Y, CX, 2 * HX, ZB, ZE, 16, 0.72, 0.38, ASH, +1, R,
            intervals=portal_intervals, bevel=0.042, segments=2)
C.courses_y("hall_rear_courses", BACK_Y, CX, 2 * HX, ZB, ZE, 16, 0.72, 0.38, ASH_COOL, -1, R,
            bevel=0.0, segments=1)
C.courses_x("hall_left_courses", LEFT_X, (YF + YB) * 0.5, YF - YB, ZB, ZE, 16, 0.72, 0.38, ASH, -1, R,
            bevel=0.0, segments=1)
C.courses_x("hall_right_courses", RIGHT_X, (YF + YB) * 0.5, YF - YB, ZB, ZE, 16, 0.72, 0.38, ASH_COOL, +1, R,
            bevel=0.0, segments=1)

# front / rear horizontal string courses, dentils and eaves cornices
B.box("hall_string_front", (CX, FRONT_Y + 0.03, ZB + 0.76), (2 * HX + 0.34, 0.46, 0.22), ashlar, bevel=0.055, segments=2)
B.box("hall_string_rear", (CX, BACK_Y - 0.03, ZB + 0.76), (2 * HX + 0.34, 0.46, 0.22), ashlar, bevel=0.055, segments=2)
B.box("hall_cornice_front", (CX, FRONT_Y + 0.04, ZE + 0.02), (2 * HX + 0.72, 0.92, 0.30), ashlar, bevel=0.065, segments=2)
B.box("hall_cornice_front_rim", (CX, FRONT_Y + 0.08, ZE + 0.20), (2 * HX + 0.92, 0.98, 0.14), borealis, bevel=0.04, segments=2)
B.box("hall_cornice_rear", (CX, BACK_Y - 0.04, ZE + 0.02), (2 * HX + 0.72, 0.92, 0.30), ashlar, bevel=0.065, segments=2)
for k in range(18):
    xx = CX - 4.05 + k * 8.10 / 17.0
    B.box(f"front_dentil_{k}", (xx, FRONT_Y + 0.38, ZE - 0.13), (0.23, 0.27, 0.24),
          ashlar if k % 2 else borealis, bevel=0.035, segments=1)
for s, xc in ((-1, CX - 4.44), (1, CX + 4.44)):
    B.beam(f"hall_eaves_side_{s}", (xc, YB - 0.34, ZE + 0.02), (xc, YF + 0.34, ZE + 0.02), 0.64, 0.30,
           ashlar, up=(0, 0, 1), bevel=0.06, segments=2)
    B.beam(f"hall_eaves_side_snow_{s}", (xc - s * 0.04, YB - 0.30, ZE + 0.205), (xc - s * 0.04, YF + 0.30, ZE + 0.205),
           0.30, 0.15, snow, up=(0, 0, 1), bevel=0.07, segments=2)

# gable masonry faces (triangular courses)
GABLE_MATS = [ashlar, ashlar, borealis, ashlar, glaze, stone_dark]
C.gable_courses_y("gable_front_courses", FRONT_Y + 0.02, CX, ZE + 0.12, GW, GH - 0.16, 7, 0.72, 0.38,
                  GABLE_MATS, +1, R, bevel=0.045, segments=2, outer_trim=0.08)
C.gable_courses_y("gable_rear_courses", BACK_Y - 0.02, CX, ZE + 0.12, GW, GH - 0.16, 7, 0.72, 0.38,
                  GABLE_MATS, -1, R, bevel=0.0, segments=1, outer_trim=0.08)

# front and rear rose windows
ROSE_Z = 17.66
C.rose_window("rose_front", (CX, FRONT_Y + 0.11, ROSE_Z), 1.45, +1.0, glass_cyan, ashlar, borealis, bronze,
              rune_amber, spokes=8, rng=R)
C.rose_window("rose_rear", (CX, BACK_Y - 0.11, ROSE_Z), 1.45, -1.0, glass_dark, ashlar, borealis, bronze,
              rune_glow, spokes=8, rng=R)

# raking cornices, snow strips and the roof
for s, yy in ((-1, FRONT_Y + 0.16), (1, FRONT_Y + 0.16), (-1, BACK_Y - 0.16), (1, BACK_Y - 0.16)):
    p0 = (CX + s * (GW + 0.06), yy, ZE + 0.02)
    p1 = (CX, yy, APEX + 0.14)
    B.beam(f"raking_cornice_{s}_{1 if yy > 0 else -1}", p0, p1, 0.36, 0.56, ashlar, up=(0, 1, 0), bevel=0.055, segments=2)
    q0, q1 = (p0[0] - s * 0.02, yy, p0[2] + 0.21), (p1[0], yy, p1[2] + 0.21)
    B.beam(f"raking_snow_{s}_{1 if yy > 0 else -1}", q0, q1, 0.215, 0.42, snow, up=(0, 1, 0), bevel=0.08, segments=2)

# steep glazed ice roof: 2 slopes x 8 columns x 11 rows of individually modelled tiles
th_slope = math.atan2(GH, GW)
slope_len = math.hypot(GH, GW)
for s in (-1, 1):
    for row in range(11):
        yc = -4.12 + (row + 0.5) * 7.22 / 11.0
        shift = 0.5 if row % 2 else 0.0
        for col in range(8 + (1 if row % 2 else 0)):
            t = (col + 0.5 - shift) / 8.0
            if t < 0.02 or t > 0.985:
                continue
            xx = CX + s * GW * (1.0 - t)
            zz = ZE + GH * t
            normal = Vector((s * math.sin(th_slope), 0.0, math.cos(th_slope)))
            # base on the roof plane, then lift the thick tile slightly
            cx = xx + normal.x * 0.085
            cz = zz + normal.z * 0.085
            mats_tile = [glaze, glaze, borealis, glaze, ashlar][(row * 3 + col * 5 + R.randrange(3)) % 5]
            B.box(f"roof_tile_{s}_{row}_{col}", (cx, yc, cz),
                  (slope_len / 8.0 * 1.045, 7.22 / 11.0 * 1.07, 0.13), mats_tile,
                  rot=(R.uniform(-0.018, 0.018), s * th_slope + R.uniform(-0.014, 0.014), R.uniform(-0.012, 0.012)),
                  bevel=0.04, segments=1)
    # eave fascia and snow lip
    ex = CX + s * (GW + 0.06)
    B.beam(f"roof_eave_beam_{s}", (ex, YB - 0.20, ZE + 0.05), (ex, YF + 0.20, ZE + 0.05), 0.24, 0.28,
           borealis, up=(0, 0, 1), bevel=0.05, segments=2)
    B.beam(f"roof_eave_snow_{s}", (ex - s * 0.02, YB - 0.14, ZE + 0.215), (ex - s * 0.02, YF + 0.14, ZE + 0.215),
           0.30, 0.17, snow, up=(0, 0, 1), bevel=0.07, segments=2)

# ridge beam, snow cap and heraldic ice fins
B.beam("roof_ridge_beam", (CX, YB - 0.24, APEX + 0.10), (CX, YF + 0.24, APEX + 0.10), 0.38, 0.34,
       borealis, up=(0, 0, 1), bevel=0.06, segments=2)
B.beam("roof_ridge_snow", (CX, YB - 0.13, APEX + 0.34), (CX, YF + 0.10, APEX + 0.34), 0.46, 0.22,
       snow, up=(0, 0, 1), bevel=0.085, segments=2)
for k in range(8):
    yy = -3.55 + k * 0.88
    B.extrude_poly(f"ridge_crest_{k}", [(-0.36, 0.0), (0.36, 0.0), (0.12, 0.52), (-0.02, 0.72), (-0.13, 0.46)], 0.16,
                   glaze if k % 2 else borealis, origin=(CX, yy, APEX + 0.26), U=(0, 1, 0), V=(0, 0, 1),
                   N=(1, 0, 0), bevel=0.028, segments=1)
for k, yy in enumerate([-3.4, -1.65, 0.15, 1.9, 2.72]):
    C.snow_drift(f"ridge_snow_{k}", (CX + (0.16 if k % 2 else -0.12), yy, APEX + 0.42), (0.36, 0.72, 0.15),
                 5050 + k, snow, amount=0.2, subdiv=1, cut=0.3)

# central crystal fleche over the front gable
B.ring_torus("gable_fleche_collar", (CX, FRONT_Y + 0.16, APEX + 0.18), 0.54, 0.10, bronze, segments=18, sides=7, axis="Z")
B.crystal("gable_fleche", (CX, FRONT_Y + 0.16, APEX + 0.16), (-0.03, 0.03, 1), 4.05, 0.60, 6, glaze,
          seed=5120, bend=(0.16, 0.08, 0), twist=0.3, rough=0.18)
for s in (-1, 1):
    B.crystal(f"gable_fleche_side_{s}", (CX + s * 0.42, FRONT_Y + 0.16, APEX + 0.20), (s * 0.28, 0.05, 0.95), 2.25, 0.33,
              5, borealis, seed=5123 + s, bend=(s * 0.14, 0.05, 0), twist=0.28, rough=0.2)
C.snow_drift("gable_fleche_snow", (CX - 0.05, FRONT_Y + 0.22, APEX + 0.34), (0.82, 0.52, 0.20), 5130, snow,
             amount=0.22, subdiv=1, cut=0.36)

# rear gable fleche (smaller) and corner spires
B.crystal("rear_fleche", (CX, BACK_Y - 0.12, APEX + 0.05), (0.03, -0.03, 1), 2.4, 0.35, 6, glaze,
          seed=5140, bend=(0.08, -0.07, 0), twist=0.3, rough=0.18)
for s in (-1, 1):
    B.crystal(f"rear_corner_spire_{s}", (CX + s * 3.96, BACK_Y - 0.06, ZE + 0.26), (s * 0.08, 0, 1), 2.1, 0.30, 6, borealis,
              seed=5145 + s, twist=0.3, rough=0.2)

# icicle fringes: both eaves, the front raking gable and rear gable
for s in (-1, 1):
    ex = CX + s * (GW + 0.13)
    for k in range(19):
        if k % 6 == 4:
            continue
        yy = -3.95 + k * 7.02 / 18.0
        C.icicle(f"eave_icicle_{s}_{k}", (ex + R.uniform(-0.03, 0.03), yy, ZE - 0.09),
                 R.uniform(0.36, 1.12) * (1.35 if k % 5 == 0 else 1.0), R.uniform(0.06, 0.115),
                 (s * R.uniform(0.0, 0.07), R.uniform(-0.04, 0.04)), glaze if k % 2 else borealis, 6, 5200 + s * 40 + k)
    for k in range(9):
        t = 0.10 + k * 0.096
        xx = CX + s * GW * (1.0 - t)
        zz = ZE + GH * t + 0.02
        if k % 5 == 3:
            continue
        C.icicle(f"rake_icicle_front_{s}_{k}", (xx, FRONT_Y + 0.42, zz),
                 R.uniform(0.35, 0.95), R.uniform(0.06, 0.10),
                 (R.uniform(-0.05, 0.03), R.uniform(0.02, 0.08)), borealis, 6, 5300 + s * 20 + k)

# ===========================================================================
# 03  DEEP-SET CARVED PORTAL, DOORS, FANLIGHT AND GABLET CREST
# ===========================================================================
B.set_collection("03_Carved_Portal")
PORTAL_Y = FRONT_Y + 0.10
portal_base = (CX, PORTAL_Y, 0.0)
# three real voussoir rings, each joint cut individually
C.arch_wedge_ring("portal_ring_inner", portal_base, (1, 0, 0), (0, 0, 1), (0, 1, 0), PORTAL_HALF, PORTAL_SPRING, PORTAL_RISE,
                  0.0, 0.34, 8, 0.58, [ashlar, borealis, ashlar], bevel=0.048, segments=2, rng=R)
C.arch_wedge_ring("portal_ring_mid", (CX, PORTAL_Y + 0.07, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0), PORTAL_HALF, PORTAL_SPRING,
                  PORTAL_RISE, 0.40, 0.70, 8, 0.48, [borealis, ashlar, ashlar], bevel=0.045, segments=2, rng=R)
C.arch_wedge_ring("portal_ring_hood", (CX, PORTAL_Y + 0.13, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0), PORTAL_HALF, PORTAL_SPRING,
                  PORTAL_RISE, 0.77, 0.98, 10, 0.38, [ashlar, glaze, borealis, ashlar], bevel=0.042, segments=1, rng=R)
# dark recess backing and closed carved ice doors
B.extrude_poly("portal_recess", C.arch_outline(PORTAL_HALF + 0.02, PORTAL_SPRING - ZB, PORTAL_RISE, 10), 0.10, core_dark,
               origin=(CX, 2.925, ZB), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
DOOR_TOP = PORTAL_SPRING
for i, lx in enumerate((-0.92, -0.31, 0.31, 0.92)):
    B.box(f"portal_door_leaf_{i}", (CX + lx, 3.055, (ZB + 0.10 + DOOR_TOP) * 0.5),
          (0.585, 0.10, DOOR_TOP - ZB - 0.12), glaze if i % 2 else borealis, bevel=0.038, segments=2)
    for j, pz in enumerate((3.08, 4.26, 5.12)):
        if pz + 0.42 > DOOR_TOP:
            continue
        B.box(f"portal_door_panel_{i}_{j}", (CX + lx, 3.118, pz + 0.42), (0.40, 0.065, 0.76),
              borealis if i % 2 == 0 else glaze, bevel=0.04, segments=2)
        B.box(f"portal_door_panel_inset_{i}_{j}", (CX + lx, 3.155, pz + 0.42), (0.255, 0.035, 0.55),
              glass_dark, bevel=0.028, segments=1)
# bronze straps, central seam, hinge plates and studs
for j, bz in enumerate((2.78, 3.68, 4.56, 5.20)):
    B.box(f"portal_door_strap_{j}", (CX, 3.135, bz), (2.52, 0.115, 0.13), bronze, bevel=0.028, segments=2)
for s in (-1, 1):
    B.box(f"portal_door_stile_{s}", (CX + s * 1.235, 3.14, (ZB + DOOR_TOP) * 0.5), (0.10, 0.17, DOOR_TOP - ZB - 0.06),
          bronze, bevel=0.028, segments=2)
    for zz in (3.18, 4.20, 5.02):
        B.ring_torus(f"portal_door_ring_{s}_{zz:.1f}", (CX + s * 0.60, 3.20, zz), 0.095, 0.026, bronze, segments=14, sides=6, axis="Y")
B.box("portal_door_center_stile", (CX, 3.15, (ZB + DOOR_TOP) * 0.5), (0.115, 0.19, DOOR_TOP - ZB - 0.04), bronze,
      bevel=0.03, segments=2)
C.rune_frieze("portal_seam_rune", (CX, 3.255, 3.95), (0, 1, 0), (0, 0, 1), (0, 1, 0), 4, 0.67, 0.33, rune_glow, rune_amber,
              kind0=1, line=0.038, thick=0.03, out=0.0)
for i, lx in enumerate((-1.06, -0.61, -0.17, 0.17, 0.61, 1.06)):
    for zz in (3.22, 4.08, 4.95):
        B.sphere_uv(f"portal_door_stud_{i}_{zz:.1f}", (CX + lx, 3.225, zz), (0.048, 0.045, 0.048), bronze, segments=8, rings=5)

# glowing pointed fanlight above the door
fan_pts = [(PORTAL_HALF, PORTAL_SPRING - 0.03)]
cc, rr, a1 = C.pointed_arch(PORTAL_HALF, PORTAL_RISE)
for k in range(0, 11):
    a = a1 * k / 10.0
    fan_pts.append((cc + rr * math.cos(a), PORTAL_SPRING + rr * math.sin(a) - 0.03))
for k in range(9, -1, -1):
    a = a1 * k / 10.0
    fan_pts.append((-(cc + rr * math.cos(a)), PORTAL_SPRING + rr * math.sin(a) - 0.03))
B.extrude_poly("portal_fanlight", fan_pts, 0.085, glass_cyan, origin=(CX, 3.015, 0.0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
hub = Vector((CX, 3.105, PORTAL_SPRING + 0.10))
for k in range(7):
    a = a1 * (0.06 + 0.88 * k / 6.0)
    ep = Vector((CX + cc + (rr - 0.08) * math.cos(a), 3.105, PORTAL_SPRING + (rr - 0.08) * math.sin(a) - 0.04))
    B.beam(f"portal_fan_ray_r_{k}", tuple(hub), tuple(ep), 0.06, 0.075, bronze, up=(0, 1, 0), bevel=0.012)
    B.beam(f"portal_fan_ray_l_{k}", tuple(hub), (-ep.x + 2 * CX, ep.y, ep.z), 0.06, 0.075, bronze, up=(0, 1, 0), bevel=0.012)
B.beam("portal_fan_transom", (CX - 1.34, 3.11, PORTAL_SPRING - 0.02), (CX + 1.34, 3.11, PORTAL_SPRING - 0.02),
       0.13, 0.18, bronze, up=(0, 0, 1), bevel=0.03, segments=2)
B.crystal("portal_fan_hub", tuple(hub), (0, 1, 0), 0.32, 0.19, 8, rune_amber, seed=5400, twist=0.3, rough=0.14)

# paired fluted colonnettes with bronze collars and carved capitals
for s in (-1, 1):
    for ci, (off, rad, yy) in enumerate(((PORTAL_HALF + 0.18, 0.145, 3.26), (PORTAL_HALF + 0.58, 0.135, 3.35))):
        px = CX + s * off
        B.lathe(f"portal_colonnette_{s}_{ci}", [(0.18, 0.0), (0.215, 0.10), (0.17, 0.24), (rad, 0.40), (rad * 0.94, 2.32),
                                               (rad * 1.22, 2.54), (0.20, 2.68), (0.205, 2.82), (0.0, 2.85)],
                10, ashlar if ci == 0 else borealis, center=(px, yy, ZB + 0.09), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + 0.055 * math.cos(a * 6))
        B.box(f"portal_colonnette_abacus_{s}_{ci}", (px, yy, PORTAL_SPRING + 0.02), (0.43, 0.43, 0.21),
              ashlar, bevel=0.04, segments=2)
        B.ring_torus(f"portal_colonnette_collar_{s}_{ci}", (px, yy, ZB + 1.95), rad + 0.015, 0.032, bronze,
                     segments=14, sides=6, axis="Z")
        B.crystal(f"portal_colonnette_cap_jewel_{s}_{ci}", (px, yy, PORTAL_SPRING + 0.12), (0, 0.1, 1), 0.42, 0.10, 6,
                  rune_glow if ci == 0 else heart_ice, seed=5420 + s * 3 + ci, twist=0.3, rough=0.18)

# portal gablet crest, keystone gem and snow
B.extrude_poly("portal_crest_shield", [(-0.46, 0.0), (0.46, 0.0), (0.33, 0.34), (0.0, 0.76), (-0.33, 0.34)], 0.30,
               borealis, origin=(CX, PORTAL_Y + 0.26, PORTAL_SPRING + PORTAL_RISE + PORTAL_HOOD_OUT + 0.02),
               U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.04, segments=2)
B.crystal("portal_crest_jewel", (CX, PORTAL_Y + 0.44, PORTAL_SPRING + PORTAL_RISE + PORTAL_HOOD_OUT + 0.38),
          (0.0, 0.72, 0.69), 0.56, 0.155, 6, rune_amber, seed=5431, twist=0.3, rough=0.16)
C.snow_drift("portal_crest_snow", (CX + 0.30, PORTAL_Y + 0.27, PORTAL_SPRING + PORTAL_RISE + PORTAL_HOOD_OUT * 0.84),
             (0.42, 0.24, 0.16), 5435, snow, amount=0.2, subdiv=1, cut=0.36)

# ===========================================================================
# 04  FROSTED BALCONY, BALUSTRADE, FRONT WINDOWS, BUTTRESSES AND BANNERS
# ===========================================================================
B.set_collection("04_Frontispiece_Balcony")
BAL_Z = 10.13
B.box("balcony_floor", (CX, 3.68, BAL_Z), (4.58, 1.30, 0.26), ashlar, bevel=0.06, segments=2)
B.box("balcony_floor_rim", (CX, 4.335, BAL_Z + 0.02), (4.72, 0.18, 0.20), borealis, bevel=0.04, segments=2)
# carved scroll corbels under the balcony
for k in range(7):
    xx = CX - 1.95 + k * 3.90 / 6.0
    B.extrude_poly(f"balcony_scroll_{k}", [(-0.20, 0.0), (0.52, 0.0), (0.52, 0.14), (0.20, 0.28), (0.04, 0.54), (-0.14, 0.54),
                                          (-0.14, 0.24), (-0.20, 0.18)], 0.25, ashlar if k % 2 else borealis,
                   origin=(xx, 3.62, BAL_Z - 0.72), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.035, segments=1)
B.beam("balcony_corbel_cornice", (CX - 2.20, 3.62, BAL_Z - 0.76), (CX + 2.20, 3.62, BAL_Z - 0.76), 0.32, 0.22,
       ashlar, up=(0, 0, 1), bevel=0.045, segments=2)
balustrade_line("balcony_bal_front", (CX - 2.18, 4.26), (CX + 2.18, 4.26), BAL_Z + 0.13, borealis, ashlar, snow, spacing=0.275)
for s in (-1, 1):
    balustrade_line(f"balcony_bal_side_{s}", (CX + s * 2.18, 3.16), (CX + s * 2.18, 4.26), BAL_Z + 0.13, borealis, ashlar, snow,
                    spacing=0.275, posts=False)
# icicle drop under the balcony edge
for k in range(15):
    if k % 5 == 3:
        continue
    xx = CX - 2.05 + k * 4.10 / 14.0
    C.icicle(f"balcony_icicle_{k}", (xx, 4.33 + R.uniform(-0.02, 0.03), BAL_Z - 0.10),
             R.uniform(0.24, 0.70), R.uniform(0.045, 0.078), (R.uniform(-0.03, 0.03), R.uniform(0.02, 0.07)),
             glaze if k % 2 else borealis, 6, 5500 + k)

# warmly inhabited balcony windows
FRONT_WIN_BASE_Y = FRONT_Y + 0.155
C.window_panel("balcony_center_window", (CX, FRONT_WIN_BASE_Y, 10.68), (1, 0, 0), (0, 0, 1), (0, 1, 0), 1.14, 1.90, 1.02,
               glass_amber, [ashlar, borealis], bronze, style="pointed", voussoirs=7, reveal=0.26, hood=True,
               crest_mat=rune_amber, mullions=1, transoms=2, segments=2, rng=R)
for s in (-1, 1):
    C.window_panel(f"balcony_side_window_{s}", (CX + s * 1.56, FRONT_WIN_BASE_Y, 10.68), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   0.56, 1.84, 0.76, glass_cyan, [ashlar, borealis], bronze, style="pointed", voussoirs=5, reveal=0.19,
                   hood=True, crest_mat=None if s < 0 else rune_glow, mullions=0, transoms=2, frame_bevel=0.027, rng=R)

# lower and upper lancets flanking the portal
for s in (-1, 1):
    C.window_panel(f"front_lancet_low_{s}", (CX + s * 2.73, FRONT_WIN_BASE_Y, 5.42), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   0.72, 2.26, 0.88, glass_amber if s > 0 else glass_cyan, [ashlar, borealis], bronze, style="pointed",
                   voussoirs=6, reveal=0.22, hood=True, crest_mat=rune_amber if s > 0 else rune_glow, mullions=1, transoms=2, rng=R)
    C.window_panel(f"front_lancet_high_{s}", (CX + s * 2.73, FRONT_WIN_BASE_Y, 11.24), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   0.66, 1.58, 0.68, glass_cyan if s < 0 else glass_dark, [ashlar, borealis], bronze, style="pointed",
                   voussoirs=5, reveal=0.19, hood=False, crest_mat=rune_glow if s < 0 else None, mullions=0, transoms=1,
                   frame_bevel=0.028, rng=R)

# stepped front buttress pilasters with rune plaques and snow caps
for s in (-1, 1):
    bx = CX + s * 3.62
    for j, (zc, wx, wy, hh, mat) in enumerate([(3.62, 0.98, 0.54, 2.56, ashlar), (6.28, 0.86, 0.48, 2.50, borealis),
                                               (8.68, 0.78, 0.44, 2.24, ashlar), (10.82, 0.70, 0.42, 2.00, borealis),
                                               (12.90, 0.62, 0.38, 2.10, ashlar)]):
        B.box(f"front_buttress_{s}_{j}", (bx, 3.26 + (0.54 - wy) * 0.30, zc), (wx, wy, hh), mat, bevel=0.06, segments=2)
    C.snow_drift(f"front_buttress_snow_{s}", (bx, 3.28, 13.98), (0.35, 0.27, 0.15), 5600 + s, snow, amount=0.22,
                 subdiv=1, cut=0.35)
    # rune plaque on the lower buttress face
    for k in range(3):
        C.rune_glyph_plane(f"front_buttress_rune_{s}_{k}", (bx, 3.565, 4.20 + k * 0.72), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                           0.38, rune_glow if k % 2 == 0 else rune_amber, kind=k + (0 if s > 0 else 3), line=0.048,
                           thick=0.045, out=0.0)
    # high crystal spire on each buttress cap
    B.crystal(f"front_buttress_spire_{s}", (bx, 3.30, 14.12), (s * 0.05, 0.02, 1), 2.75, 0.28, 6, glaze if s > 0 else borealis,
              seed=5620 + s, bend=(s * 0.08, 0.03, 0), twist=0.3, rough=0.2)
    for q in (-1, 1):
        B.crystal(f"front_buttress_spire_side_{s}_{q}", (bx + q * 0.22, 3.31, 14.10), (q * 0.25, 0.02, 0.97), 1.35, 0.17, 5,
                  borealis if s > 0 else glaze, seed=5625 + s * 2 + q, twist=0.3, rough=0.2)

# heraldic swallow-tail banners hanging in front of the buttresses
for s in (-1, 1):
    C.banner_front(f"palace_banner_{s}", CX + s * 3.60, FRONT_Y + 0.66, 12.06, 0.88, 5.05, banner_blue, silver, heart_ice,
                   bronze, facing=1.0, cols=5, rows=12, seed=5700 + s, chevrons=2)
    C.snow_drift(f"banner_rod_snow_{s}", (CX + s * 3.34, FRONT_Y + 0.72, 12.21), (0.33, 0.15, 0.10),
                 5710 + s, snow, amount=0.18, subdiv=1, cut=0.36)

# ===========================================================================
# 05  ARCADE BAYS, LEAN-TO AISLE ROOFS, WALL BUTTRESSES AND FLYING BUTTRESSES
# ===========================================================================
B.set_collection("05_Aisles_Flyers")


def side_xy(s, x_from_center):
    return CX + s * x_from_center


# arcade piers and pointed arches, two rear bays per side (towers occupy the front bays)
ARC_PIER_Y = [-3.26, -1.51, 0.24]
for s, ax in ((-1, ARC_L), (1, ARC_R)):
    for pi, py in enumerate(ARC_PIER_Y):
        B.box(f"arcade_pier_base_{s}_{pi}", (ax, py, ZB + 0.20), (0.74, 0.74, 0.40), ashlar, bevel=0.055, segments=2)
        B.lathe(f"arcade_pier_shaft_{s}_{pi}", [(0.34, 0.0), (0.37, 0.16), (0.29, 0.36), (0.26, 3.0), (0.32, 3.28),
                                               (0.36, 3.40), (0.36, 3.58), (0.0, 3.60)], 10, borealis if pi == 1 else ashlar,
                center=(ax, py, ZB + 0.41), smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.06 * math.cos(a * 8))
        B.box(f"arcade_pier_abacus_{s}_{pi}", (ax, py, ZB + 4.10), (0.78, 0.78, 0.20), ashlar, bevel=0.045, segments=2)
        B.ring_torus(f"arcade_pier_band_{s}_{pi}", (ax, py, ZB + 1.80), 0.30, 0.045, bronze, segments=16, sides=6, axis="Z")
        C.snow_drift(f"arcade_pier_snow_{s}_{pi}", (ax, py, ZB + 4.25), (0.41, 0.40, 0.19), 5800 + s * 9 + pi, snow,
                     amount=0.2, subdiv=1, cut=0.36)
        if pi == 1:
            B.crystal(f"arcade_pier_crown_{s}_{pi}", (ax, py, ZB + 4.24), (0.02, 0.02, 1), 1.42, 0.21, 6, glaze,
                      seed=5810 + s, twist=0.3, rough=0.2)
    for bi in range(2):
        y_mid = (ARC_PIER_Y[bi] + ARC_PIER_Y[bi + 1]) * 0.5
        half = (ARC_PIER_Y[bi + 1] - ARC_PIER_Y[bi]) * 0.5 - 0.37
        spring = ZB + 4.22
        rise = 0.95
        C.arch_wedge_ring(f"arcade_arch_{s}_{bi}", (ax, y_mid, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), half, spring, rise,
                          0.0, 0.33, 6, 0.46, [ashlar, borealis, ashlar], bevel=0.042, segments=2, rng=R)
        C.arch_wedge_ring(f"arcade_hood_{s}_{bi}", (ax, y_mid, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0), half, spring, rise,
                          0.355, 0.49, 5, 0.30, [glaze, borealis], bevel=0.035, segments=1, rng=R)
        # small glowing keystone gem at each bay
        apex_z = spring + rise + 0.54
        B.crystal(f"arcade_keystone_gem_{s}_{bi}", (ax + s * 0.02, y_mid, apex_z - 0.10), (0, 0, 1), 0.42, 0.17, 6,
                  rune_glow if (bi + (s > 0)) % 2 else rune_amber, seed=5820 + s * 3 + bi, twist=0.3, rough=0.18)

    # lean-to glazed ice aisle roof over the two arcade bays
    y_roof = -1.51
    p_in = Vector((CX + s * 4.10, y_roof, 9.36))
    p_out = Vector((ax + s * 0.46, y_roof, 7.56))
    B.beam(f"aisle_roof_slab_{s}", tuple(p_in), tuple(p_out), 0.24, 4.54, glaze, up=(0, 1, 0), bevel=0.055, segments=2)
    n_slope = Vector((p_out.x - p_in.x, 0.0, p_out.z - p_in.z)).normalized()
    nrm = Vector((s * abs(n_slope.z), 0.0, abs(n_slope.x)))  # upward-facing roof normal
    for rrow in range(7):
        yy = -3.56 + rrow * 0.68
        shift = 0.5 if rrow % 2 else 0.0
        for ccol in range(4 + (1 if rrow % 2 else 0)):
            t = (ccol + 0.5 - shift) / 4.0
            if t < 0.04 or t > 0.97:
                continue
            pos = p_in.lerp(p_out, t) + nrm * 0.10 + Vector((0, yy - y_roof, 0))
            angle = math.atan2(abs(p_out.z - p_in.z), abs(p_out.x - p_in.x))
            B.box(f"aisle_tile_{s}_{rrow}_{ccol}", tuple(pos), (0.76, 0.67, 0.11),
                  [glaze, borealis, glaze, ashlar][(rrow + ccol + s) % 4],
                  rot=(R.uniform(-0.015, 0.015), s * angle + R.uniform(-0.012, 0.012), R.uniform(-0.015, 0.015)),
                  bevel=0.035, segments=1)
    snow0 = p_in.lerp(p_out, 0.06) + nrm * 0.24
    snow1 = p_in.lerp(p_out, 0.96) + nrm * 0.24
    B.beam(f"aisle_roof_snow_{s}", tuple(snow0), tuple(snow1), 0.27, 4.35, snow, up=(0, 1, 0), bevel=0.085, segments=2)
    for k in range(4):
        yy = -3.40 + k * 1.22
        C.snow_drift(f"aisle_snow_lobe_{s}_{k}", (p_in.x + (p_out.x - p_in.x) * 0.72, yy, p_in.z + (p_out.z - p_in.z) * 0.72 + 0.33),
                     (0.56, 0.68, 0.16), 5900 + s * 5 + k, snow, amount=0.22, subdiv=1, cut=0.42)
    # icicles beneath the aisle eaves
    for k in range(11):
        if k % 4 == 3:
            continue
        yy = -3.55 + k * 4.15 / 10.0
        top = (p_out.x + s * 0.02, yy, p_out.z - 0.04)
        C.icicle(f"aisle_icicle_{s}_{k}", top, R.uniform(0.35, 0.95), R.uniform(0.055, 0.10),
                 (s * R.uniform(0.0, 0.06), R.uniform(-0.03, 0.04)), glaze if k % 2 else borealis, 6, 5950 + s * 20 + k)

# upper wall buttresses between the hall's side lancets
BUTT_Y = [-2.25, -0.35, 1.45]
for s in (-1, 1):
    for bi, yy in enumerate(BUTT_Y):
        bx = CX + s * (HX + 0.55)
        for j, (zc, wx, hh, mat) in enumerate([(10.15, 0.68, 2.22, ashlar), (12.04, 0.62, 1.52, borealis), (13.40, 0.60, 1.24, ashlar)]):
            B.box(f"wall_buttress_{s}_{bi}_{j}", (bx - s * j * 0.015, yy, zc), (wx, 0.72 - j * 0.08, hh), mat,
                  bevel=0.055, segments=2)
        C.snow_drift(f"wall_buttress_snow_{s}_{bi}", (bx, yy, 14.08), (0.40, 0.35, 0.17), 6000 + s * 11 + bi, snow,
                     amount=0.22, subdiv=1, cut=0.36)
        B.crystal(f"wall_buttress_spire_{s}_{bi}", (bx, yy, 14.15), (s * 0.04, 0.02, 1), 1.35, 0.19, 6, borealis if bi % 2 else glaze,
                  seed=6010 + s * 7 + bi, twist=0.3, rough=0.2)

# outer flyer piers, curved flyers with snow, and bronze ties
FLYERS = [(-1, -2.25), (-1, -0.35), (-1, 1.45), (1, -2.25), (1, -0.35)]
for s, yy in FLYERS:
    px = CX + s * 6.82
    B.box(f"flyer_pier_base_{s}_{yy:.2f}", (px, yy, ZB + 0.26), (0.88, 0.88, 0.52), ashlar, bevel=0.06, segments=2)
    for j, (zc, ww, hh, mat) in enumerate([(4.10, 0.64, 2.50, ashlar), (5.95, 0.60, 1.30, borealis), (7.42, 0.58, 1.70, ashlar),
                                           (8.80, 0.54, 1.06, borealis)]):
        B.box(f"flyer_pier_shaft_{s}_{yy:.2f}_{j}", (px - s * j * 0.010, yy, zc), (ww, ww, hh), mat, bevel=0.055, segments=2)
    for j, (zc, ww, hh, mat) in enumerate([(9.48, 0.76, 0.22, ashlar), (9.68, 0.84, 0.20, borealis)]):
        B.box(f"flyer_pier_cap_{s}_{yy:.2f}_{j}", (px, yy, zc), (ww, ww, hh), mat, bevel=0.045, segments=2)
    C.snow_drift(f"flyer_pier_snow_{s}_{yy:.2f}", (px, yy, 9.83), (0.48, 0.45, 0.22), 6100 + int((yy + 4) * 31 + s * 7),
                 snow, amount=0.22, subdiv=2, cut=0.35)
    B.crystal(f"flyer_pier_pinnacle_{s}_{yy:.2f}", (px, yy, 9.86), (s * 0.06, 0.03, 1), 2.15, 0.28, 6,
              glaze if yy < 0 else borealis, seed=6120 + int((yy + 4) * 37 + s * 9), bend=(s * 0.09, 0.04, 0), twist=0.3, rough=0.2)
    # curved flyer rib from pier cap to the wall buttress
    ts = [k / 6.0 for k in range(7)]
    pts = [Vector((CX + s * (6.72 - 2.20 * t), yy, 9.57 + 2.96 * (t ** 1.62))) for t in ts]
    for k in range(6):
        B.beam(f"flyer_rib_{s}_{yy:.2f}_{k}", tuple(pts[k]), tuple(pts[k + 1]), 0.28, 0.48,
               [ashlar, ashlar, borealis, ashlar, borealis, ashlar][k], up=(0, 1, 0), bevel=0.05, segments=2)
        q0, q1 = pts[k] + Vector((0, 0, 0.18)), pts[k + 1] + Vector((0, 0, 0.18))
        B.beam(f"flyer_snow_{s}_{yy:.2f}_{k}", tuple(q0), tuple(q1), 0.18, 0.38, snow, up=(0, 1, 0), bevel=0.07, segments=1)
    # thin bronze tie from pier to wall
    B.beam(f"flyer_tie_{s}_{yy:.2f}", (px - s * 0.10, yy, 8.95), (CX + s * 4.42, yy, 11.25), 0.075, 0.085, bronze,
           up=(0, 1, 0), bevel=0.016)
    B.sphere_uv(f"flyer_tie_boss_{s}_{yy:.2f}", (px - s * 0.22, yy, 9.22), (0.13, 0.15, 0.15), bronze, segments=10, rings=6)

# hall side lancet windows between the buttresses
SIDE_WIN_Y = [-3.05, -1.30, 0.55]
for s in (-1, 1):
    for wi, yy in enumerate(SIDE_WIN_Y):
        gmat = [glass_cyan, glass_amber, glass_cyan][wi] if s < 0 else [glass_dark, glass_cyan, glass_amber][wi]
        base = (CX + s * (HX + 0.39), yy, 9.42)
        U = (0, 1, 0)
        N = (s, 0, 0)
        C.window_panel(f"hall_side_window_{s}_{wi}", base, U, (0, 0, 1), N, 0.86, 2.55, 1.14, gmat,
                       [ashlar, borealis], bronze, style="pointed", voussoirs=7, reveal=0.25, hood=False,
                       crest_mat=rune_amber if gmat == glass_amber else (rune_glow if gmat != glass_dark else None),
                       mullions=1, transoms=2, rng=R)

# ===========================================================================
# 06  REAR APSE (round/polygonal chapel bulge with conical glazed roof)
# ===========================================================================
B.set_collection("06_Rear_Apse")
APX, APY, APR, APZ = CX, -3.80, 1.72, 8.72
B.lathe("apse_core", [(APR, ZB), (APR, APZ - 0.20), (APR + 0.12, APZ - 0.08), (APR + 0.12, APZ), (0.0, APZ)], 12, core_dark,
        center=(APX, APY, 0), smooth=False)
for row in range(9):
    zlo = ZB + 0.10 + row * 0.675
    zc = zlo + 0.675 * 0.5
    for k in range(-3, 4):
        ang = -PI / 2 + (k + (0.5 if row % 2 else 0.0)) * TAU / 12
        if abs(ang + PI / 2) > 1.45:
            continue
        rr = APR - 0.02
        B.box(f"apse_block_{row}_{k}", (APX + math.cos(ang) * rr, APY + math.sin(ang) * rr, zc),
              (0.84, 0.30, 0.64), ASH[(row * 3 + k * 2 + R.randrange(4)) % len(ASH)], bevel=0.04, segments=1,
              rot=(R.uniform(-0.01, 0.01), R.uniform(-0.01, 0.01), ang + PI / 2))
B.lathe("apse_cornice", [(APR - 0.06, APZ - 0.18), (APR + 0.22, APZ - 0.06), (APR + 0.28, APZ + 0.08), (APR + 0.18, APZ + 0.22),
                        (APR - 0.12, APZ + 0.28), (0.0, APZ + 0.28)], 12, ashlar, center=(APX, APY, 0), smooth=False,
        start_angle=TAU / 24)
B.lathe("apse_roof", [(APR + 0.28, APZ + 0.25), (APR + 0.32, APZ + 0.48), (APR * 0.88, APZ + 1.14), (APR * 0.58, APZ + 1.82),
                     (APR * 0.24, APZ + 2.50), (0.0, APZ + 2.98)], 12, glaze, center=(APX, APY, 0), smooth=False,
        start_angle=TAU / 24)
B.crystal("apse_finial", (APX, APY, APZ + 2.88), (0.02, -0.02, 1), 1.55, 0.20, 6, borealis, seed=6200, twist=0.3, rough=0.2)
for k, ang in enumerate([-PI * 0.80, -PI * 0.66, -PI / 2, -PI * 0.34, -PI * 0.20]):
    C.snow_drift(f"apse_snow_{k}", (APX + math.cos(ang) * (APR - 0.04), APY + math.sin(ang) * (APR - 0.04), APZ + 0.36),
                 (0.40, 0.26, 0.16), 6210 + k, snow, amount=0.22, subdiv=1, cut=0.42,
                 )
    if k % 2 == 0:
        C.icicle(f"apse_icicle_{k}", (APX + math.cos(ang) * (APR + 0.25), APY + math.sin(ang) * (APR + 0.25), APZ + 0.04),
                 R.uniform(0.45, 0.95), R.uniform(0.055, 0.09), (math.cos(ang) * 0.03, math.sin(ang) * 0.03), borealis, 6, 6220 + k)
for wi, da in enumerate((-0.62, 0.0, 0.62)):
    ang = -PI / 2 + da
    n = (math.cos(ang), math.sin(ang), 0.0)
    t = (-math.sin(ang), math.cos(ang), 0.0)
    base = (APX + n[0] * (APR + 0.16), APY + n[1] * (APR + 0.16), 5.15)
    C.window_panel(f"apse_window_{wi}", base, t, (0, 0, 1), n, 0.58, 1.66, 0.66,
                   [glass_amber, glass_cyan, glass_dark][wi], [ashlar, borealis], bronze, style="pointed", voussoirs=5,
                   reveal=0.19, hood=False, crest_mat=rune_amber if wi == 0 else (rune_glow if wi == 1 else None),
                   mullions=0, transoms=1, frame_bevel=0.027, rng=R)
# rear wall flanking lancets
for s in (-1, 1):
    C.window_panel(f"rear_lancet_{s}", (CX + s * 2.78, BACK_Y - 0.15, 5.42), (1, 0, 0), (0, 0, 1), (0, -1, 0), 0.72, 2.26, 0.88,
                   glass_cyan if s < 0 else glass_dark, [ashlar, borealis], bronze, style="pointed", voussoirs=6,
                   reveal=0.22, hood=False, crest_mat=rune_glow if s < 0 else None, mullions=1, transoms=2, rng=R)

# ===========================================================================
# 07  ROUND STAIR TURRET (left-front)
# ===========================================================================
B.set_collection("07_Stair_Turret")
STX, STY = -5.48, 2.92
ST_R0, ST_TOP = 1.50, 20.15


def st_r(z):
    return 1.50 - 0.0102 * z


B.lathe("stair_turret_core", [(1.47, 0.0), (1.46, 0.8), (st_r(8) - 0.05, 8.0), (st_r(16) - 0.05, 16.0), (st_r(ST_TOP) - 0.05, ST_TOP),
                            (0.0, ST_TOP)], 12, core_dark, center=(STX, STY, 0), smooth=False)
B.lathe("stair_turret_plinth", [(1.86, 0.0), (1.94, 0.25), (1.90, 0.62), (1.78, 0.82), (1.72, 1.30), (1.58, 1.60), (0.0, 1.60)],
        12, ashlar, center=(STX, STY, 0), smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.02 * math.sin(a * 5 + j * 2.0))
for k in range(12):
    a = k * TAU / 12 + 0.13
    B.box(f"stair_turret_base_block_{k}", (STX + math.cos(a) * 1.80, STY + math.sin(a) * 1.80, 0.48), (0.94, 0.40, 0.70),
          ashlar if k % 3 else borealis, bevel=0.06, segments=2, rot=(0, 0, a + PI / 2))
    if k % 2 == 0:
        C.snow_drift(f"stair_turret_base_snow_{k}", (STX + math.cos(a) * 1.93, STY + math.sin(a) * 1.93, 0.86),
                     (0.44, 0.28, 0.17), 6400 + k, snow, amount=0.2, subdiv=1, cut=0.4)
for row in range(20):
    zlo = 1.62 + row * 0.9215
    zc = zlo + 0.46075
    rr = st_r(zc)
    for k in range(12):
        a = (k + (0.5 if row % 2 else 0.0)) * TAU / 12 + 0.08
        bw = TAU * rr / 12.0 * 0.955
        mat = ASH[(row * 3 + k * 2 + R.randrange(4)) % len(ASH)]
        B.box(f"stair_turret_block_{row}_{k}", (STX + math.cos(a) * (rr - 0.11), STY + math.sin(a) * (rr - 0.11), zc),
              (bw, 0.30, 0.875), mat, bevel=0.0, segments=1,
              rot=(R.uniform(-0.012, 0.012), R.uniform(-0.012, 0.012), a + PI / 2))

# ring mouldings and bronze bands
for zc, mat in ((5.65, ashlar), (11.15, borealis), (16.55, ashlar), (19.70, ashlar)):
    rr = st_r(zc)
    B.lathe(f"stair_turret_moulding_{zc:.2f}", [(rr - 0.16, zc - 0.22), (rr + 0.07, zc - 0.10), (rr + 0.17, zc + 0.04),
                                              (rr + 0.07, zc + 0.18), (rr - 0.15, zc + 0.26)], 12, mat,
            center=(STX, STY, 0), smooth=False, start_angle=TAU / 24)
for zc in (8.45, 13.85, 18.10):
    rr = st_r(zc)
    B.ring_torus(f"stair_turret_bronze_band_{zc:.2f}", (STX, STY, zc), rr + 0.12, 0.048, bronze, segments=24, sides=6, axis="Z")

# spiral arrow-slit windows climbing the shaft
for k in range(11):
    zc = 6.20 + k * 1.22
    theta = PI / 2 + (-1.05 + k * 0.19)
    n = Vector((math.cos(theta), math.sin(theta), 0.0))
    t = Vector((-math.sin(theta), math.cos(theta), 0.0))
    rr = st_r(zc - 0.55) + 0.05
    base = (STX + n.x * rr, STY + n.y * rr, zc)
    gmat = [glass_amber, glass_cyan, glass_dark, glass_cyan, glass_amber][k % 5]
    C.window_panel(f"stair_turret_slit_{k}", base, tuple(t), (0, 0, 1), tuple(n), 0.29, 0.90, 0.36, gmat,
                   [ashlar, borealis], bronze, style="pointed", voussoirs=4, reveal=0.145, frame_depth=0.23, hood=False,
                   crest_mat=None, mullions=0, transoms=0, frame_bevel=0.025, rng=R)

# corbelled gallery, merlons, eave snow and the steep faceted roof
for k in range(12):
    a = (k + 0.5) * TAU / 12
    B.box(f"stair_turret_corbel_{k}", (STX + math.cos(a) * 1.44, STY + math.sin(a) * 1.44, 19.74), (0.60, 0.68, 0.72),
          ashlar if k % 2 else borealis, bevel=0.055, segments=2, rot=(0, 0, a + PI / 2))
B.lathe("stair_turret_gallery", [(1.18, 20.02), (1.68, 20.17), (1.99, 20.34), (2.00, 20.57), (1.82, 20.75), (1.10, 20.86), (0.0, 20.86)],
        12, ashlar, center=(STX, STY, 0), smooth=False)
B.lathe("stair_turret_parapet", [(1.83, 20.66), (1.96, 20.66), (1.96, 21.07), (1.84, 21.07)], 12, borealis,
        center=(STX, STY, 0), smooth=False)
for k in range(8):
    a = k * TAU / 8 + 0.19
    B.box(f"stair_turret_merlon_{k}", (STX + math.cos(a) * 1.90, STY + math.sin(a) * 1.90, 21.25), (0.80, 0.24, 0.46),
          ashlar if k % 2 else borealis, bevel=0.045, segments=1, rot=(0, 0, a + PI / 2))
    if k % 2 == 0:
        C.snow_drift(f"stair_turret_merlon_snow_{k}", (STX + math.cos(a) * 1.90, STY + math.sin(a) * 1.90, 21.50),
                     (0.34, 0.19, 0.13), 6500 + k, snow, amount=0.18, subdiv=1, cut=0.34)
B.lathe("stair_turret_roof", [(1.93, 20.84), (2.04, 21.12), (1.86, 21.48), (1.40, 22.24), (1.06, 22.94), (0.64, 23.88), (0.22, 24.86),
                             (0.0, 25.42)], 12, glaze, center=(STX, STY, 0), smooth=False,
        radial_fn=lambda a, j, z: 1.0 + 0.025 * math.sin(a * 4 + j * 1.1))
for zc, rr in ((21.35, 1.92), (22.52, 1.53), (23.82, 0.95)):
    B.lathe(f"stair_turret_roof_band_{zc:.1f}", [(rr - 0.09, zc - 0.09), (rr + 0.08, zc), (rr - 0.09, zc + 0.09)], 12, borealis,
            center=(STX, STY, 0), smooth=False)
B.crystal("stair_turret_finial", (STX, STY, 25.28), (0.04, 0.02, 1), 1.58, 0.22, 6, borealis, seed=6540, twist=0.3, rough=0.2,
          bend=(0.08, 0.04, 0))
for k, a in enumerate([PI * 0.32, PI * 0.55, PI * 0.78, PI * 1.05, PI * 1.30]):
    C.snow_drift(f"stair_turret_roof_snow_{k}", (STX + math.cos(a) * 1.78, STY + math.sin(a) * 1.78, 21.22),
                 (0.55, 0.40, 0.22), 6550 + k, snow, amount=0.22, subdiv=2, cut=0.4)
for k in range(26):
    a = k * TAU / 26 + 0.07
    if k % 6 == 5:
        continue
    rr = 2.00 if k % 2 else 1.92
    C.icicle(f"stair_turret_gallery_icicle_{k}", (STX + math.cos(a) * rr, STY + math.sin(a) * rr, 20.49 + R.uniform(-0.03, 0.03)),
             R.uniform(0.40, 1.22) * (1.3 if k % 7 == 0 else 1.0), R.uniform(0.07, 0.135),
             (math.cos(a) * R.uniform(-0.03, 0.07), math.sin(a) * R.uniform(-0.03, 0.07)), glaze if k % 3 else borealis, 6, 6600 + k)
for k in range(18):
    a = k * TAU / 18 + 0.16
    if k % 5 == 4:
        continue
    C.icicle(f"stair_turret_eave_icicle_{k}", (STX + math.cos(a) * 2.02, STY + math.sin(a) * 2.02, 20.99),
             R.uniform(0.35, 0.95), R.uniform(0.065, 0.11), (math.cos(a) * 0.05, math.sin(a) * 0.05), borealis, 6, 6700 + k)

# ===========================================================================
# 08  CLOCK AND BELL BELFRY (right-front octagonal tower)
# ===========================================================================
B.set_collection("08_Belfry_Clock_Tower")
BTX, BTY = 7.20, 1.88
BT_R0, BT_SHAFT_TOP = 2.04, 21.78
BT_FACE = PI / 8.0


def bt_r(z):
    return 2.04 - 0.0125 * z


def bt_ap(z):
    return bt_r(z) * math.cos(BT_FACE)


def bt_face_frame(theta, z, out=0.04):
    n = Vector((math.cos(theta), math.sin(theta), 0.0))
    t = Vector((-math.sin(theta), math.cos(theta), 0.0))
    ap = bt_ap(z) + out
    return Vector((BTX + n.x * ap, BTY + n.y * ap, z)), t, n


# eight-sided core and stepped plinth, rotated so a flat face looks to +Y
B.lathe("belfry_core", [(bt_r(0.0) * 0.94, 0.0), (bt_r(6) * 0.94, 6.0), (bt_r(14) * 0.94, 14.0), (bt_r(BT_SHAFT_TOP) * 0.94, BT_SHAFT_TOP),
                       (0.0, BT_SHAFT_TOP)], 8, core_dark, center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)
B.lathe("belfry_plinth", [(2.36, 0.0), (2.46, 0.25), (2.40, 0.64), (2.27, 0.84), (2.20, 1.32), (2.06, 1.58), (0.0, 1.58)],
        8, ashlar, center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE,
        radial_fn=lambda a, j, z: 1.0 + 0.015 * math.sin(a * 5 + j * 1.7))
for k in range(8):
    a = k * PI / 4.0
    n = Vector((math.cos(a), math.sin(a), 0.0))
    t = Vector((-math.sin(a), math.cos(a), 0.0))
    for q in (-1, 1):
        B.box(f"belfry_base_block_{k}_{q}", (BTX + n.x * 2.18 + t.x * q * 0.55, BTY + n.y * 2.18 + t.y * q * 0.55, 0.48),
              (1.02, 0.44, 0.74), ashlar if (k + q) % 2 else borealis, bevel=0.06, segments=2, rot=(0, 0, a + PI / 2))
    if k in (0, 1, 2, 3, 4):
        C.snow_drift(f"belfry_base_snow_{k}", (BTX + n.x * 2.36, BTY + n.y * 2.36, 0.86), (0.65, 0.33, 0.18),
                     6800 + k, snow, amount=0.2, subdiv=1, cut=0.4)

# flat face-aligned ashlar courses on all eight octagon faces
for row in range(19):
    zlo = 1.60 + row * 1.0595
    zc = zlo + 0.52975
    rr = bt_r(zc)
    ap = rr * math.cos(BT_FACE)
    fhw = rr * math.sin(BT_FACE)
    for k in range(8):
        a = k * PI / 4.0
        n = Vector((math.cos(a), math.sin(a), 0.0))
        t = Vector((-math.sin(a), math.cos(a), 0.0))
        for q in (-1, 1):
            off = q * fhw * 0.5
            jit = R.uniform(-0.016, 0.016)
            mat = ASH[(row * 3 + k * 2 + q + R.randrange(4)) % len(ASH)]
            B.box(f"belfry_face_block_{row}_{k}_{q}", (BTX + n.x * (ap - 0.105 + jit) + t.x * off,
                                                       BTY + n.y * (ap - 0.105 + jit) + t.y * off, zc),
                  (fhw - 0.035, 0.27, 1.010), mat, bevel=0.0, segments=1,
                  rot=(R.uniform(-0.01, 0.01), R.uniform(-0.01, 0.01), a + PI / 2))
    # eight chamfer/buttress ribs on the octagon corners
    if row % 4 == 0:
        for k in range(8):
            a = k * PI / 4.0 + BT_FACE
            n = Vector((math.cos(a), math.sin(a), 0.0))
            B.box(f"belfry_corner_rib_{row}_{k}", (BTX + n.x * (bt_r(zc + 1.8) + 0.02), BTY + n.y * (bt_r(zc + 1.8) + 0.02), zc + 1.70),
                  (0.36, 0.40, 3.80), ashlar if (row + k) % 3 else borealis, bevel=0.05, segments=2, rot=(0, 0, a + PI / 2))

# string courses around the octagonal shaft
for zc, mat in ((5.65, ashlar), (11.20, borealis), (16.85, ashlar), (21.55, ashlar)):
    rr = bt_r(zc)
    B.lathe(f"belfry_course_{zc:.2f}", [(rr - 0.13, zc - 0.25), (rr + 0.08, zc - 0.10), (rr + 0.19, zc + 0.05),
                                      (rr + 0.08, zc + 0.20), (rr - 0.14, zc + 0.26)], 8, mat,
            center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)

# tower lancets on visible faces
BT_WINDOWS = [(PI / 2, 8.10, glass_amber), (PI / 2, 14.15, glass_cyan), (PI / 4, 10.15, glass_cyan),
              (PI / 4, 16.05, glass_dark), (0.0, 12.45, glass_amber), (3 * PI / 4, 10.75, glass_cyan)]
for wi, (theta, bz, gmat) in enumerate(BT_WINDOWS):
    base, t, n = bt_face_frame(theta, bz, out=0.055)
    C.window_panel(f"belfry_window_{wi}", tuple(base), tuple(t), (0, 0, 1), tuple(n), 0.72, 2.16, 0.86, gmat,
                   [ashlar, borealis], bronze, style="pointed", voussoirs=6, reveal=0.22, frame_depth=0.27, hood=False,
                   crest_mat=rune_amber if gmat == glass_amber else (rune_glow if gmat != glass_dark else None),
                   mullions=1, transoms=2, rng=R)

# clock stage: projecting stone plate, pediment, dial, numerals and hands
CLK_Z = 19.25
CLK_BASE, CLK_T, CLK_N = bt_face_frame(PI / 2, CLK_Z, out=0.16)
CLK_Y = CLK_BASE.y + 0.14
B.box("clock_stone_plate", (BTX, CLK_Y - 0.06, CLK_Z), (2.72, 0.34, 2.72), ashlar, bevel=0.07, segments=2)
B.box("clock_plate_frame_top", (BTX, CLK_Y + 0.05, CLK_Z + 1.38), (3.02, 0.52, 0.22), borealis, bevel=0.055, segments=2)
B.box("clock_plate_frame_bot", (BTX, CLK_Y + 0.05, CLK_Z - 1.38), (3.02, 0.58, 0.24), ashlar, bevel=0.055, segments=2)
for s in (-1, 1):
    B.box(f"clock_plate_side_{s}", (BTX + s * 1.38, CLK_Y + 0.03, CLK_Z), (0.24, 0.50, 2.86), borealis, bevel=0.05, segments=2)
    B.crystal(f"clock_plate_pinnacle_{s}", (BTX + s * 1.37, CLK_Y + 0.06, CLK_Z + 1.48), (s * 0.10, 0.02, 1), 1.25, 0.18, 6, glaze,
              seed=7000 + s, twist=0.3, rough=0.2)
# curved pediment over the dial
B.extrude_poly("clock_pediment", [(-1.30, 0.0), (1.30, 0.0), (1.04, 0.30), (0.46, 0.42), (0.0, 0.74), (-0.46, 0.42), (-1.04, 0.30)],
               0.32, borealis, origin=(BTX, CLK_Y + 0.06, CLK_Z + 1.49), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.045, segments=2)
B.crystal("clock_pediment_gem", (BTX, CLK_Y + 0.24, CLK_Z + 1.80), (0, 0.7, 0.7), 0.46, 0.17, 8, rune_glow, seed=7010, twist=0.3, rough=0.14)
C.snow_drift("clock_pediment_snow", (BTX - 0.32, CLK_Y + 0.10, CLK_Z + 1.56), (0.55, 0.26, 0.15), 7015, snow,
             amount=0.2, subdiv=1, cut=0.36)

DISK_Y = CLK_Y + 0.18
disk_pts = [(math.cos(TAU * i / 20) * 1.08, math.sin(TAU * i / 20) * 1.08) for i in range(20)]
B.extrude_poly("clock_dial", disk_pts, 0.10, glass_dark, origin=(BTX, DISK_Y, CLK_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0),
               bevel=0.02, segments=1)
B.extrude_poly("clock_dial_inner_glaze", [(math.cos(TAU * i / 20) * 0.82, math.sin(TAU * i / 20) * 0.82) for i in range(20)],
               0.045, glass_cyan, origin=(BTX, DISK_Y + 0.075, CLK_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
B.ring_torus("clock_bezel_outer", (BTX, DISK_Y + 0.11, CLK_Z), 1.11, 0.135, bronze, segments=28, sides=8, axis="Y")
B.ring_torus("clock_bezel_ice", (BTX, DISK_Y + 0.16, CLK_Z), 0.955, 0.060, borealis, segments=28, sides=7, axis="Y")
B.ring_torus("clock_bezel_inner", (BTX, DISK_Y + 0.17, CLK_Z), 0.30, 0.055, silver, segments=20, sides=7, axis="Y")
for k in range(12):
    a = TAU * k / 12.0
    px = BTX + math.cos(a) * 0.885
    pz = CLK_Z + math.sin(a) * 0.885
    mat = rune_amber if k % 3 == 0 else silver
    B.box(f"clock_hour_mark_{k}", (px, DISK_Y + 0.19, pz), (0.105 if k % 3 == 0 else 0.075, 0.075, 0.27 if k % 3 == 0 else 0.17),
          mat, rot=(0, -a + PI / 2, 0), bevel=0.022, segments=1)
    # small ice studs in the outer ring between the hours
    if k % 2 == 0:
        a2 = a + PI / 12.0
        B.crystal(f"clock_stud_{k}", (BTX + math.cos(a2) * 1.08, DISK_Y + 0.20, CLK_Z + math.sin(a2) * 1.08),
                  (0, 1, 0), 0.16, 0.11, 6, rune_glow, seed=7030 + k, twist=0.25, rough=0.16)


def clock_hand(label, angle, length, width, tail, y):
    d = Vector((math.cos(angle), 0.0, math.sin(angle)))
    p0 = Vector((BTX, y, CLK_Z)) - d * tail
    p1 = Vector((BTX, y, CLK_Z)) + d * length
    B.beam(label, tuple(p0), tuple(p1), width, 0.075, bronze, up=(0, 1, 0), bevel=0.024, segments=2)
    # spear point and counterweight
    tip = Vector((BTX, y, CLK_Z)) + d * (length + 0.15)
    B.crystal(f"{label}_tip", tuple(p1), tuple(d), 0.28, width * 0.90, 5, bronze, seed=7060, twist=0.1, rough=0.15)
    B.sphere_uv(f"{label}_counter", tuple(p0), (0.09, 0.06, 0.09), bronze, segments=10, rings=6)


clock_hand("clock_hand_hour", math.radians(125.0), 0.52, 0.135, 0.18, DISK_Y + 0.255)
clock_hand("clock_hand_minute", math.radians(14.0), 0.82, 0.085, 0.20, DISK_Y + 0.34)
B.crystal("clock_hand_boss", (BTX, DISK_Y + 0.30, CLK_Z), (0, 1, 0), 0.28, 0.18, 8, rune_amber, seed=7070, twist=0.3, rough=0.14)
# icicles fringing the little clock canopy
for k in range(9):
    if k % 4 == 3:
        continue
    xx = BTX - 1.34 + k * 2.68 / 8.0
    C.icicle(f"clock_canopy_icicle_{k}", (xx, CLK_Y + 0.30, CLK_Z - 1.48), R.uniform(0.22, 0.56), R.uniform(0.045, 0.075),
             (R.uniform(-0.02, 0.02), R.uniform(0.02, 0.06)), glaze if k % 2 else borealis, 6, 7080 + k)

# ---- open belfry stage: eight columns, eight pointed arches and a bronze bell
BEL_Z0 = 22.34
B.lathe("belfry_stage_floor", [(1.62, 22.26), (2.12, 22.38), (2.24, 22.58), (1.96, 22.74), (0.0, 22.76)], 8, ashlar,
        center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)
B.lathe("belfry_stage_floor_rim", [(2.05, 22.56), (2.26, 22.62), (2.26, 22.82), (2.05, 22.90)], 8, borealis,
        center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)
COL_R = 1.60
COL_Z = 22.70
COL_H = 3.38
for k in range(8):
    a = BT_FACE + k * PI / 4.0
    px, py = BTX + math.cos(a) * COL_R, BTY + math.sin(a) * COL_R
    B.lathe(f"belfry_column_{k}", [(0.21, 0.0), (0.24, 0.13), (0.18, 0.28), (0.15, 0.45), (0.145, 2.86), (0.18, 3.06),
                                  (0.26, 3.19), (0.27, 3.32), (0.20, 3.38), (0.0, 3.40)], 8, ashlar if k % 2 else borealis,
            center=(px, py, COL_Z), smooth=False, start_angle=BT_FACE)
    B.ring_torus(f"belfry_column_collar_{k}", (px, py, COL_Z + 1.56), 0.19, 0.038, bronze, segments=12, sides=6, axis="Z")
# eight pointed arches springing between the columns
ARCH_Z0 = 25.48
for k in range(8):
    a = k * PI / 4.0
    n = Vector((math.cos(a), math.sin(a), 0.0))
    t = Vector((-math.sin(a), math.cos(a), 0.0))
    ap = COL_R * math.cos(BT_FACE)
    origin = Vector((BTX + n.x * ap, BTY + n.y * ap, 0.0))
    C.arch_wedge_ring(f"belfry_arch_{k}", tuple(origin), tuple(t), (0, 0, 1), tuple(n), 0.47, ARCH_Z0, 0.86,
                      0.0, 0.20, 4, 0.27, [ashlar, borealis, ashlar], bevel=0.035, segments=1, rng=R)
    C.arch_wedge_ring(f"belfry_arch_hood_{k}", tuple(origin + n * 0.02), tuple(t), (0, 0, 1), tuple(n), 0.47, ARCH_Z0, 0.86,
                      0.215, 0.31, 4, 0.18, [glaze, borealis], bevel=0.03, segments=1, rng=R)
    # small snow caps on alternate capitals
    if k % 2 == 0:
        B.crystal(f"belfry_arch_keystone_{k}", (origin.x + n.x * 0.16, origin.y + n.y * 0.16, ARCH_Z0 + 0.86 + 0.27),
                  (n.x * 0.35, n.y * 0.35, 0.94), 0.42, 0.13, 5, rune_glow if k % 4 == 0 else borealis,
                  seed=7200 + k, twist=0.28, rough=0.18)

# bronze bell hanging inside the open lantern
B.beam("bell_yoke_beam", (BTX - 1.30, BTY, 26.15), (BTX + 1.30, BTY, 26.15), 0.20, 0.24, bronze, up=(0, 0, 1), bevel=0.04, segments=2)
B.beam("bell_yoke_cross", (BTX, BTY - 1.15, 26.17), (BTX, BTY + 1.15, 26.17), 0.17, 0.20, bronze, up=(0, 0, 1), bevel=0.035, segments=2)
B.tube("bell_hanger", [(BTX, BTY, 26.14), (BTX, BTY, 25.82), (BTX - 0.11, BTY, 25.64), (BTX - 0.25, BTY, 25.57), (BTX + 0.02, BTY, 25.61),
                      (BTX + 0.25, BTY, 25.57), (BTX + 0.11, BTY, 25.64), (BTX, BTY, 25.82)], 0.075, 8, bronze, smooth=False)
B.lathe("bell_bronze", [(0.13, 0.0), (0.24, 0.10), (0.33, 0.30), (0.42, 0.58), (0.47, 0.86), (0.56, 0.94), (0.61, 1.02),
                        (0.55, 1.08), (0.48, 0.98), (0.40, 0.64), (0.31, 0.35), (0.19, 0.18), (0.0, 0.14)], 14, bronze,
        center=(BTX, BTY, 24.62), smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.025 * math.sin(a * 8 + j * 0.8))
B.ring_torus("bell_mouth_ring", (BTX, BTY, 25.61), 0.61, 0.05, bronze, segments=20, sides=7, axis="Z")
B.ring_torus("bell_waist_ring", (BTX, BTY, 25.25), 0.455, 0.035, silver, segments=20, sides=6, axis="Z")
B.tube("bell_clapper", [(BTX, BTY, 25.10), (BTX, BTY, 24.86), (BTX, BTY, 24.62)], [0.07, 0.085, 0.10], 8, iron, smooth=False)
B.sphere_uv("bell_clapper_ball", (BTX, BTY, 24.52), (0.17, 0.17, 0.19), bronze, segments=12, rings=8)
C.rune_frieze("bell_rune_band", (BTX, BTY - 0.561, 25.15), (1, 0, 0), (0, 0, 1), (0, -1, 0), 3, 0.31, 0.22,
              rune_amber, rune_glow, kind0=3, line=0.033, thick=0.035, out=0.0)

# entablature, snow lobes and the faceted onion-west spire roof
B.lathe("belfry_entablature", [(1.62, 26.22), (1.96, 26.34), (2.16, 26.52), (2.22, 26.78), (2.04, 26.98), (1.70, 27.08),
                              (0.0, 27.12)], 8, ashlar, center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)
B.lathe("belfry_entablature_band", [(2.08, 26.76), (2.26, 26.82), (2.26, 27.00), (2.06, 27.06)], 8, borealis,
        center=(BTX, BTY, 0), smooth=False, start_angle=BT_FACE)
for k in range(8):
    a = k * PI / 4.0
    C.snow_drift(f"belfry_eave_snow_{k}", (BTX + math.cos(a) * 1.92, BTY + math.sin(a) * 1.92, 27.14), (0.62, 0.43, 0.22),
                 7300 + k, snow, amount=0.22, subdiv=2, cut=0.4)

SPIRE_PROFILE = [(1.84, 0.0), (2.12, 0.42), (2.08, 0.84), (1.78, 1.34), (1.34, 1.82), (1.30, 2.14), (1.46, 2.46), (1.26, 2.98),
                 (0.88, 3.76), (0.48, 4.58), (0.19, 5.30), (0.0, 5.86)]
B.lathe("belfry_spire", SPIRE_PROFILE, 8, glaze, center=(BTX, BTY, 27.04), smooth=False, start_angle=BT_FACE,
        radial_fn=lambda a, j, z: 1.0 + 0.018 * math.sin(a * 3 + j * 0.9))
for k in range(8):
    a = BT_FACE + k * PI / 4.0
    n = Vector((math.cos(a), math.sin(a), 0.0))
    pts = [Vector((BTX + n.x * (rr + 0.045), BTY + n.y * (rr + 0.045), 27.04 + zz)) for rr, zz in SPIRE_PROFILE[:-1]]
    for si in range(len(pts) - 1):
        B.beam(f"belfry_spire_rib_{k}_{si}", tuple(pts[si]), tuple(pts[si + 1]), 0.12, 0.10, borealis,
               up=tuple(n), bevel=0.025, segments=1)
for k, a in enumerate([PI * 0.30, PI * 0.52, PI * 0.75, PI * 1.00, PI * 1.28]):
    C.snow_drift(f"belfry_spire_snow_{k}", (BTX + math.cos(a) * 1.70, BTY + math.sin(a) * 1.70, 27.89),
                 (0.66, 0.48, 0.24), 7350 + k, snow, amount=0.22, subdiv=2, cut=0.42)
B.ring_torus("belfry_finial_collar", (BTX, BTY, 32.92), 0.28, 0.085, bronze, segments=16, sides=7, axis="Z")
B.crystal("belfry_finial", (BTX, BTY, 32.86), (-0.03, 0.02, 1), 2.46, 0.27, 6, borealis, seed=7370, twist=0.3, rough=0.18,
          bend=(0.10, 0.05, 0))
for s in (-1, 1):
    B.crystal(f"belfry_finial_shard_{s}", (BTX + s * 0.15, BTY, 32.88), (s * 0.25, 0.02, 0.97), 1.30, 0.155, 5, glaze,
              seed=7374 + s, twist=0.28, rough=0.2)
# icicle skirt around the belfry eaves
for k in range(28):
    a = k * TAU / 28 + 0.06
    if k % 6 == 5:
        continue
    rr = 2.12 if k % 2 else 2.03
    C.icicle(f"belfry_icicle_{k}", (BTX + math.cos(a) * rr, BTY + math.sin(a) * rr, 26.77 + R.uniform(-0.03, 0.03)),
             R.uniform(0.42, 1.32) * (1.35 if k % 7 == 0 else 1.0), R.uniform(0.07, 0.14),
             (math.cos(a) * R.uniform(-0.03, 0.08), math.sin(a) * R.uniform(-0.03, 0.08)), glaze if k % 3 else borealis, 6, 7400 + k)

# ===========================================================================
# 09  FRACTURED CRYSTAL CROWN TOWER (left-rear)
# ===========================================================================
B.set_collection("09_Crystal_Crown_Tower")
CTX, CTY = -8.15, -1.85
CT_R0, CT_SHAFT_TOP = 1.98, 26.10


def ct_r(z):
    return 1.98 - 0.0045 * z


CT_RB = 14
B.lathe("crystal_tower_core", [(1.92, 0.0), (1.90, 0.9), (ct_r(8) - 0.04, 8.0), (ct_r(18) - 0.04, 18.0), (ct_r(CT_SHAFT_TOP) - 0.04, CT_SHAFT_TOP),
                              (0.0, CT_SHAFT_TOP)], 12, core_dark, center=(CTX, CTY, 0), smooth=False)
B.lathe("crystal_tower_plinth", [(2.30, 0.0), (2.42, 0.26), (2.36, 0.66), (2.20, 0.86), (2.15, 1.34), (2.04, 1.95), (1.98, 2.24),
                                 (0.0, 2.24)], 12, ashlar, center=(CTX, CTY, 0), smooth=False,
        radial_fn=lambda a, j, z: 1.0 + 0.022 * math.sin(a * 5 + j * 2.3))
for k in range(12):
    a = k * TAU / 12 + 0.18
    B.box(f"crystal_tower_base_block_{k}", (CTX + math.cos(a) * 2.18, CTY + math.sin(a) * 2.18, 0.55), (1.12, 0.44, 0.82),
          ashlar if k % 3 else borealis, bevel=0.065, segments=2, rot=(0, 0, a + PI / 2))
    if k in (0, 1, 2, 3, 4, 5, 10, 11):
        C.snow_drift(f"crystal_tower_base_snow_{k}", (CTX + math.cos(a) * 2.36, CTY + math.sin(a) * 2.36, 0.98),
                     (0.56, 0.32, 0.21), 7500 + k, snow, amount=0.2, subdiv=1, cut=0.42)
for row in range(19):
    zlo = 2.28 + row * 1.2542
    zc = zlo + 0.6271
    rr = ct_r(zc)
    for k in range(CT_RB):
        a = (k + (0.5 if row % 2 else 0.0)) * TAU / CT_RB + 0.11
        bw = TAU * rr / CT_RB * 0.955
        mat = ASH[(row * 3 + k * 2 + R.randrange(4)) % len(ASH)]
        B.box(f"crystal_tower_block_{row}_{k}", (CTX + math.cos(a) * (rr - 0.105), CTY + math.sin(a) * (rr - 0.105), zc),
              (bw, 0.30, 1.196), mat, bevel=0.0, segments=1,
              rot=(R.uniform(-0.012, 0.012), R.uniform(-0.012, 0.012), a + PI / 2))

# deep moulded string courses, bronze bands and rune frieze
for zc, mat in ((5.42, ashlar), (10.15, borealis), (15.05, ashlar), (20.02, borealis), (24.62, ashlar)):
    rr = ct_r(zc)
    B.lathe(f"crystal_tower_moulding_{zc:.2f}", [(rr - 0.16, zc - 0.24), (rr + 0.09, zc - 0.10), (rr + 0.19, zc + 0.06),
                                               (rr + 0.09, zc + 0.22), (rr - 0.15, zc + 0.29)], 12, mat,
            center=(CTX, CTY, 0), smooth=False)
    if zc in (10.15, 20.02):
        for k in range(12):
            a = (k + 0.5) * TAU / 12
            n = Vector((math.cos(a), math.sin(a), 0.0))
            t = Vector((-math.sin(a), math.cos(a), 0.0))
            if abs(a - PI / 2) < 0.7 or abs(a) < 0.65 or abs(a - PI) < 0.65:
                C.rune_glyph_plane(f"crystal_tower_frieze_{zc:.1f}_{k}", (CTX + n.x * (rr + 0.205), CTY + n.y * (rr + 0.205), zc + 0.06),
                                   tuple(t), (0, 0, 1), tuple(n), 0.35, rune_glow if k % 2 else rune_amber, kind=k + int(zc),
                                   line=0.045, thick=0.04, out=0.0)
for zc in (7.85, 12.60, 17.55, 22.38):
    rr = ct_r(zc)
    B.ring_torus(f"crystal_tower_bronze_band_{zc:.2f}", (CTX, CTY, zc), rr + 0.15, 0.050, bronze, segments=28, sides=6, axis="Z")

# crown tower lancets
CT_WINDOWS = [(PI / 2, 7.75, glass_amber), (PI / 2, 14.35, glass_cyan), (PI / 2, 20.75, glass_cyan),
              (PI / 4, 10.90, glass_cyan), (PI / 4, 17.70, glass_dark), (3 * PI / 4, 10.90, glass_cyan),
              (3 * PI / 4, 17.70, glass_amber), (0.10, 9.05, glass_dark), (0.10, 16.05, glass_cyan),
              (PI - 0.14, 12.65, glass_cyan), (PI - 0.14, 19.50, glass_dark)]
for wi, (theta, bz, gmat) in enumerate(CT_WINDOWS):
    n = Vector((math.cos(theta), math.sin(theta), 0.0))
    t = Vector((-math.sin(theta), math.cos(theta), 0.0))
    rr = ct_r(bz - 1.0) + 0.06
    base = (CTX + n.x * rr, CTY + n.y * rr, bz)
    C.window_panel(f"crystal_tower_window_{wi}", base, tuple(t), (0, 0, 1), tuple(n), 0.78, 2.28, 0.92, gmat,
                   [ashlar, borealis], bronze, style="pointed", voussoirs=6, reveal=0.23, frame_depth=0.27, hood=False,
                   crest_mat=rune_amber if gmat == glass_amber else (rune_glow if gmat != glass_dark else None),
                   mullions=1, transoms=2, rng=R)

# crown gallery: corbels, snow-covered parapet, merlons and stepped crystal bed
for k in range(14):
    a = (k + 0.5) * TAU / 14
    B.box(f"crystal_tower_corbel_{k}", (CTX + math.cos(a) * 1.80, CTY + math.sin(a) * 1.80, 25.95), (0.68, 0.72, 0.78),
          ashlar if k % 2 else borealis, bevel=0.055, segments=2, rot=(0, 0, a + PI / 2))
B.lathe("crystal_tower_gallery", [(1.48, 26.26), (2.02, 26.42), (2.38, 26.58), (2.44, 26.84), (2.22, 27.08), (1.56, 27.24),
                                  (0.0, 27.26)], 14, ashlar, center=(CTX, CTY, 0), smooth=False)
B.lathe("crystal_tower_parapet", [(2.16, 26.86), (2.30, 26.86), (2.30, 27.42), (2.18, 27.42)], 14, borealis,
        center=(CTX, CTY, 0), smooth=False)
for k in range(12):
    a = k * TAU / 12 + 0.11
    B.box(f"crystal_tower_merlon_{k}", (CTX + math.cos(a) * 2.23, CTY + math.sin(a) * 2.23, 27.62), (1.02, 0.27, 0.52),
          ashlar if k % 2 else borealis, bevel=0.045, segments=1, rot=(0, 0, a + PI / 2))
    if k % 2 == 0 or k in (1, 3, 8):
        C.snow_drift(f"crystal_tower_merlon_snow_{k}", (CTX + math.cos(a) * 2.18, CTY + math.sin(a) * 2.18, 27.88),
                     (0.48, 0.23, 0.14), 7600 + k, snow, amount=0.2, subdiv=1, cut=0.36)
    if k % 3 == 0:
        C.icicle(f"crystal_tower_merlon_icicle_{k}", (CTX + math.cos(a) * 2.30, CTY + math.sin(a) * 2.30, 26.93),
                 R.uniform(0.50, 1.15), 0.09, (math.cos(a) * 0.05, math.sin(a) * 0.05), glaze, 6, 7640 + k)
# snow-draped crystal bed
B.lathe("crystal_tower_seat", [(1.66, 27.24), (1.86, 27.36), (1.80, 27.54), (1.34, 27.70), (0.0, 27.74)], 12, borealis,
        center=(CTX, CTY, 0), smooth=False)
for k, a in enumerate([PI * 0.15, PI * 0.42, PI * 0.66, PI * 0.92, PI * 1.20, PI * 1.48]):
    C.snow_drift(f"crystal_tower_seat_snow_{k}", (CTX + math.cos(a) * 1.35, CTY + math.sin(a) * 1.35, 27.70),
                 (0.64, 0.45, 0.24), 7670 + k, snow, amount=0.22, subdiv=2, cut=0.42)

# the fractured crystal crown: a tall leaning mother crystal and seven daughters
B.crystal("crystal_crown_mother", (CTX - 0.06, CTY - 0.04, 27.62), (-0.045, 0.025, 1.0), 8.28, 1.56, 7, glaze,
          seed=7700, bend=(0.34, 0.20, 0), twist=0.30, rough=0.15, tip_ratio=0.24)
DAUGHTERS = [(0.20, 5.85, 0.67, 0.27, 6), (1.02, 6.42, 0.74, 0.25, 6), (1.82, 5.30, 0.62, 0.30, 5),
             (2.58, 6.05, 0.71, 0.25, 6), (3.38, 5.55, 0.64, 0.28, 5), (4.12, 6.22, 0.72, 0.25, 6),
             (4.90, 5.02, 0.60, 0.31, 5), (5.68, 5.82, 0.68, 0.26, 6)]
for k, (ang, ln, rad, lean, sides) in enumerate(DAUGHTERS):
    aa = ang + 0.10
    bx, by = CTX + math.cos(aa) * 1.05, CTY + math.sin(aa) * 1.05
    B.crystal(f"crystal_crown_daughter_{k}", (bx, by, 27.58), (math.cos(aa) * lean, math.sin(aa) * lean, 0.95), ln, rad, sides,
              glaze if k % 2 else borealis, seed=7710 + k, bend=(math.cos(aa) * 0.40, math.sin(aa) * 0.40, 0), twist=0.33, rough=0.18)
    if k in (0, 2, 5):
        C.snow_drift(f"crystal_crown_daughter_snow_{k}", (bx + math.cos(aa) * 0.45, by + math.sin(aa) * 0.45, 27.95),
                     (0.64, 0.46, 0.20), 7730 + k, snow, amount=0.22, subdiv=1, cut=0.42)
# small broken crystal shoots at the foot of the gallery, visible from the front-left
for k, (ang, ln, rad) in enumerate([(PI * 0.70, 2.35, 0.32), (PI * 0.59, 1.82, 0.26), (PI * 0.84, 2.62, 0.36)]):
    B.crystal(f"crystal_tower_gallery_shoot_{k}", (CTX + math.cos(ang) * 1.72, CTY + math.sin(ang) * 1.72, 27.34),
              (math.cos(ang) * 0.36, math.sin(ang) * 0.36, 0.93), ln, rad, 5, glaze if k % 2 else borealis,
              seed=7750 + k, bend=(math.cos(ang) * 0.18, math.sin(ang) * 0.18, 0), twist=0.3, rough=0.2)
# gallery icicle fringe
for k in range(32):
    a = k * TAU / 32 + 0.05
    if k % 6 == 5:
        continue
    rr = 2.43 if k % 2 else 2.34
    C.icicle(f"crystal_tower_icicle_{k}", (CTX + math.cos(a) * rr, CTY + math.sin(a) * rr, 26.73 + R.uniform(-0.03, 0.03)),
             R.uniform(0.42, 1.35) * (1.35 if k % 7 == 0 else 1.0), R.uniform(0.07, 0.14),
             (math.cos(a) * R.uniform(-0.03, 0.08), math.sin(a) * R.uniform(-0.03, 0.08)), glaze if k % 3 else borealis, 6, 7800 + k)

# low clustered crystals around the crystal tower's foot (front and outer side)
for ci, (ang, dist, n, seed, sz) in enumerate([(PI * 0.30, 2.75, 5, 7860, (0.8, 2.0)), (PI * 0.72, 2.78, 6, 7880, (0.9, 2.3)),
                                               (PI * 0.02, 2.75, 4, 7900, (0.7, 1.7))]):
    C.crystal_cluster(f"crystal_tower_foot_cluster_{ci}", (CTX + math.cos(ang) * dist, CTY + math.sin(ang) * dist, 0.05),
                      n, seed, [glaze, borealis], size=sz, radius=(0.17, 0.36), glow_mat=heart_ice, snow_mat=snow)

# ===========================================================================
# 10  EXTRA FRONT / TERRACE SNOW AND SMALL DETAIL
# ===========================================================================
B.set_collection("10_Snow_and_Finishing")
# terrace front snow lobes outside the balustrades
for k, (sx, sy, sxr, syr, szr) in enumerate([(-4.55, 4.35, 0.52, 0.36, 0.20), (4.86, 4.30, 0.53, 0.35, 0.20),
                                              (-6.85, 4.26, 0.85, 0.48, 0.26), (6.45, 4.20, 0.66, 0.40, 0.22)]):
    C.snow_drift(f"terrace_bal_snow_{k}", (sx, sy, ZB + 0.43), (sxr, syr, szr), 8000 + k, snow, amount=0.22, subdiv=2, cut=0.42)
# a few long snow caps on front cornices, placed around ornament
for k, sx in enumerate([-3.35, -1.92, -0.45, 1.22, 2.62, 3.43]):
    C.snow_drift(f"front_eave_snow_{k}", (CX + sx, FRONT_Y + 0.33, ZE + 0.37), (0.58, 0.31, 0.15),
                 8020 + k, snow, amount=0.22, subdiv=1, cut=0.36)
# snow on the terrace rear cornice, plus small rune-inscribed bronze plaques on the front apron
for k, sx in enumerate([-6.2, -3.2, 0.0, 3.0, 6.3]):
    C.snow_drift(f"rear_eave_snow_{k}", (CX + sx, BACK_Y - 0.35, ZE + 0.36), (0.78, 0.30, 0.16),
                 8050 + k, snow, amount=0.22, subdiv=1, cut=0.38)
# glowing rune border set into the top landing between the balcony and the portal
for k in range(7):
    C.rune_glyph_plane(f"landing_rune_{k}", (CX - 1.68 + k * 0.56, 4.02, ZB + 0.088), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                       0.26, rune_glow if k % 2 == 0 else rune_amber, kind=k + 2, line=0.038, thick=0.028, out=0.0)

# ===========================================================================
# SAVE SOURCE, EXPORT GLB, RENDER REVIEW PLATES
# ===========================================================================
VIEWS = [
    {"name": "hero", "pos": (-19.0, 51.0, 20.5), "target": (0.2, 0.8, 17.6), "lens": 36, "samples": 36},
    {"name": "portal_detail", "pos": (5.8, 21.5, 10.6), "target": (0.0, 2.6, 8.9), "lens": 38, "samples": 34},
    {"name": "crystal_crown", "pos": (-28.0, 26.0, 28.0), "target": (-4.5, -0.3, 24.4), "lens": 37, "samples": 34},
    {"name": "rear_orbit", "pos": (-28.5, -45.0, 22.5), "target": (-0.2, -0.4, 18.1), "lens": 33.5, "samples": 34},
]
RENDER_KW = dict(ground_color=(0.23, 0.31, 0.40), sun_color=(1.0, 0.86, 0.73), sun_energy=3.1,
                 sky=(0.22, 0.35, 0.55), exposure=0.18, ground_z=-0.04)

if os.environ.get("ICE_FAST_PREVIEW") == "1":
    VIEWS = [dict(VIEWS[0], samples=14)]
elif os.environ.get("ICE_ONLY_VIEW"):
    _only = os.environ["ICE_ONLY_VIEW"].split(",")
    VIEWS = [v for v in VIEWS if v["name"] in _only]

# Keep the model strictly on its ground plane (z >= 0).
for _o in bpy.data.objects:
    if _o.type == "MESH":
        for _v in _o.data.vertices:
            if _v.co.z < 0.0:
                _v.co.z = 0.0

EXP = C.finish_asset(NAME, VIEWS, render_kwargs=RENDER_KW, resolution=(1024, 768), skip_render=SKIP_RENDER,
                     export_textures=True)
