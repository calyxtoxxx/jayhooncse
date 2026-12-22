"""Phase 2 Ice Kingdom companion asset: The Frostspire Garden Pavilion.

Run from the repository root:
    blender.exe -b -P atlas/benchmark/phase2/scripts/ice_pavilion.py

A small open courtyard pavilion (~4.7 m across the plinth, ~5.6 m to the finial):
an octagonal inlaid floor on a stepped circular dais, six fluted ice columns,
six pointed open arches, a rune-cut vaulted entablature with a hanging amber
crystal, a low curved balustrade enclosing the rear bays, and a blue-ice onion
dome wearing a thick scalloped mantle of frosted snow.  +Y is the open entrance,
Z is up, origin is ground centre.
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
NAME = "Phase2_IcePavilion"
ROOT = B.reset(NAME, seed=2801)
R = random.Random(2819)
SKIP_RENDER = os.environ.get("ICE_SKIP_RENDER") == "1"

_bench_box = B.box


def _single_bevel_box(*args, **kwargs):
    if kwargs.get("segments", 1) > 1:
        kwargs["segments"] = 1
    return _bench_box(*args, **kwargs)


B.box = _single_bevel_box

# ---------------------------------------------------------------------------
# Materials: existing ice sets, with double-sided PBR for the open vault/dome
# so the underside reads correctly in real-time viewers with backface culling.
# ---------------------------------------------------------------------------
borealis = B.pbr("pav_borealis_ice", "ice", "glacial_ai", rough=0.24, metal=0.04, normal_strength=1.1, uv_tile=2.8, double_sided=True)
ashlar = B.pbr("pav_ancient_ashlar", "ice", "ancient_ice_ashlar", rough=0.52, metal=0.02, normal_strength=1.2, uv_tile=3.0, double_sided=True)
glaze = B.pbr("pav_glacier_ice", "ice", "glacial_ice", rough=0.23, metal=0.06, normal_strength=1.0, uv_tile=2.4, double_sided=True)
snow = B.pbr("pav_rime_snow", "ice", "rime_snow", rough=0.84, normal_strength=0.9, uv_tile=2.2, double_sided=True)
bronze = B.pbr("pav_frozen_bronze", "ice", "frozen_bronze", rough=0.56, metal=0.74, normal_strength=1.0, uv_tile=1.8)
runes_cyan = B.flat("pav_rune_cyan", (0.14, 0.56, 0.84), rough=0.14, emit_color=(0.08, 0.48, 0.92), emit_strength=3.0)
runes_amber = B.flat("pav_rune_amber", (0.92, 0.48, 0.16), rough=0.18, emit_color=(1.0, 0.36, 0.07), emit_strength=2.8)
heart_ice = B.flat("pav_heart_crystal", (0.10, 0.50, 0.76), rough=0.12, emit_color=(0.06, 0.42, 0.72), emit_strength=1.5, coat=0.7)
lantern_amber = B.flat("pav_lantern_amber", (0.62, 0.27, 0.075), rough=0.14, emit_color=(1.0, 0.30, 0.04), emit_strength=1.2)
silver = B.flat("pav_silver_thread", (0.56, 0.74, 0.80), rough=0.34, metal=0.58)
core_ice = B.flat("pav_deep_ice", (0.018, 0.050, 0.085), rough=0.42, metal=0.10, coat=0.25)

ASH = [ashlar, ashlar, borealis, ashlar, core_ice]
ICE = [glaze, borealis, glaze, ashlar]

# Plan constants -------------------------------------------------------------
PLAT_TOP = 0.42
BASE_Z = 0.475
COL_R = 1.60
COL_ANGLES = [k * PI / 3.0 for k in range(6)]
RC = COL_R * math.cos(PI / 6.0)
ARCH_HALF = COL_R * math.sin(PI / 6.0) - 0.235
ARCH_SPRING = 2.13
ARCH_RISE = 0.53
DOME_Z = 3.02


# ===========================================================================
# 01  STEPPED DAIS, ENTRANCE STEPS AND OCTAGONAL INLAID FLOOR
# ===========================================================================
B.set_collection("01_Dais_and_Floor")
B.lathe("dais_lower_step", [(2.28, 0.0), (2.33, 0.06), (2.31, 0.15), (2.16, 0.21), (0.0, 0.21)], 16, ashlar,
        smooth=False, start_angle=PI / 16.0, radial_fn=lambda a, j, z: 1.0 + 0.012 * math.sin(a * 7 + j * 1.9))
B.lathe("dais_upper_step", [(2.06, 0.20), (2.11, 0.24), (2.09, 0.34), (1.93, 0.42), (0.0, 0.42)], 16, borealis,
        smooth=False, start_angle=PI / 16.0, radial_fn=lambda a, j, z: 1.0 + 0.012 * math.sin(a * 7 + j * 1.9))
# rim moulding and bronze inlay around the dais
B.lathe("dais_lower_rim", [(2.27, 0.15), (2.36, 0.17), (2.36, 0.23), (2.24, 0.26)], 16, borealis,
        smooth=False, start_angle=PI / 16.0)
B.ring_torus("dais_bronze_band", (0, 0, 0.36), 2.085, 0.032, bronze, segments=36, sides=6, axis="Z")

# two low front steps into the open front bay
B.box("entry_step_low", (0.0, 2.25, 0.095), (1.72, 0.62, 0.19), ashlar, bevel=0.045, segments=2)
B.box("entry_step_upper", (0.0, 1.99, 0.265), (1.58, 0.52, 0.17), borealis, bevel=0.04, segments=2)
B.box("entry_landing_edge", (0.0, 1.73, 0.36), (1.46, 0.22, 0.12), ashlar, bevel=0.035, segments=2)
for k in range(3):
    C.rune_glyph_plane(f"entry_rune_{k}", (-0.44 + k * 0.44, 2.255, 0.26), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.17,
                       [runes_cyan, runes_amber, runes_cyan][k], kind=k + 3, line=0.03, thick=0.03, out=0.0)

# eight individually cut radial flagstone wedges with a glowing rune medallion
for k in range(8):
    a0, a1 = k * TAU / 8.0 + 0.022, (k + 1) * TAU / 8.0 - 0.022
    r0, r1 = 0.25, 1.84
    n_arc = 4
    pts = []
    for j in range(n_arc + 1):
        a = a0 + (a1 - a0) * j / n_arc
        pts.append((math.cos(a) * r0, math.sin(a) * r0))
    for j in range(n_arc, -1, -1):
        a = a0 + (a1 - a0) * j / n_arc
        pts.append((math.cos(a) * r1, math.sin(a) * r1))
    B.extrude_poly(f"floor_wedge_{k}", pts, 0.07, [glaze, borealis, ashlar, glaze, borealis, glaze, borealis, ashlar][k],
                   origin=(0, 0, 0.405), U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1), bevel=0.03, segments=2)
B.lathe("floor_medallion", [(0.36, 0.07), (0.38, 0.07), (0.36, 0.0), (0.0, 0.0)], 16, ashlar, center=(0, 0, 0.405),
        smooth=False, start_angle=PI / 16.0)
B.ring_torus("floor_medallion_ring", (0, 0, 0.482), 0.26, 0.034, bronze, segments=24, sides=6, axis="Z")
B.ring_torus("floor_medallion_inner", (0, 0, 0.482), 0.10, 0.026, silver, segments=16, sides=6, axis="Z")
for k in range(8):
    a = TAU * k / 8.0 + PI / 8.0
    B.beam(f"floor_compass_ray_{k}", (math.cos(a) * 0.11, math.sin(a) * 0.11, 0.487), (math.cos(a) * 0.235, math.sin(a) * 0.235, 0.487),
           0.038, 0.028, runes_cyan if k % 2 == 0 else runes_amber, up=(0, 0, 1), bevel=0.008)
B.crystal("floor_compass_gem", (0, 0, 0.48), (0.02, 0.01, 1), 0.16, 0.10, 8, heart_ice, seed=5101, twist=0.3, rough=0.14)

# ===========================================================================
# 02  SIX FLUTED ICE COLUMNS, BASES, COLLARS AND CARVED CAPITALS
# ===========================================================================
B.set_collection("02_Columns")
for k, a in enumerate(COL_ANGLES):
    px, py = math.cos(a) * COL_R, math.sin(a) * COL_R
    n = Vector((math.cos(a), math.sin(a), 0.0))
    t = Vector((-math.sin(a), math.cos(a), 0.0))
    B.box(f"column_plinth_{k}", (px, py, BASE_Z + 0.085), (0.46, 0.46, 0.17), ashlar if k % 2 else borealis,
          rot=(0, 0, a), bevel=0.045, segments=2)
    B.box(f"column_plinth_cap_{k}", (px, py, BASE_Z + 0.185), (0.40, 0.40, 0.05), borealis, rot=(0, 0, a), bevel=0.025, segments=2)
    C.rune_glyph_plane(f"column_plinth_rune_{k}", (px + n.x * 0.238, py + n.y * 0.238, BASE_Z + 0.09), tuple(t), (0, 0, 1),
                       tuple(n), 0.14, runes_cyan if k % 2 == 0 else runes_amber, kind=k + 1, line=0.03, thick=0.03, out=0.0)
    shaft_base = BASE_Z + 0.20
    B.lathe(f"column_shaft_{k}",
            [(0.205, 0.0), (0.255, 0.07), (0.195, 0.17), (0.172, 0.35), (0.158, 1.00), (0.185, 1.21),
             (0.235, 1.33), (0.252, 1.38), (0.182, 1.415), (0.0, 1.435)],
            10, glaze if k % 2 == 0 else borealis, center=(px, py, shaft_base), smooth=False,
            radial_fn=lambda a2, j, z: 1.0 + 0.075 * math.cos(a2 * 8 + j * 0.10))
    B.ring_torus(f"column_bronze_collar_{k}", (px, py, shaft_base + 0.86), 0.188, 0.034, bronze, segments=18, sides=6, axis="Z")
    B.box(f"column_abacus_{k}", (px, py, 2.20), (0.50, 0.50, 0.16), ashlar if k % 2 == 0 else borealis,
          rot=(0, 0, a), bevel=0.04, segments=2)
    B.box(f"column_neck_ring_{k}", (px, py, 2.105), (0.31, 0.31, 0.07), borealis, rot=(0, 0, a), bevel=0.025, segments=2)
    if k in (1, 2, 4, 5):
        C.snow_drift(f"column_cap_snow_{k}", (px, py, 2.285), (0.27, 0.25, 0.09), 5200 + k, snow,
                     amount=0.18, subdiv=1, cut=0.34)
    else:
        B.crystal(f"column_cap_ice_{k}", (px, py, 2.275), (0.0, 0.0, 1), 0.26, 0.075, 5,
                  runes_amber if k == 3 else heart_ice, seed=5210 + k, twist=0.28, rough=0.18)


# ===========================================================================
# 03  SIX OPEN POINTED ARCHES WITH HOOD MOULDINGS AND KEYSTONE GEMS
# ===========================================================================
B.set_collection("03_Arches")
for k in range(6):
    theta = PI / 6.0 + k * PI / 3.0
    n = Vector((math.cos(theta), math.sin(theta), 0.0))
    t = Vector((-math.sin(theta), math.cos(theta), 0.0))
    origin = (n.x * RC, n.y * RC, 0.0)
    C.arch_wedge_ring(f"pavilion_arch_{k}_ring", origin, tuple(t), (0, 0, 1), tuple(n), ARCH_HALF, ARCH_SPRING, ARCH_RISE,
                      0.0, 0.16, 5, 0.24, [borealis, ashlar, glaze, borealis], bevel=0.03, segments=2, rng=R)
    C.arch_wedge_ring(f"pavilion_arch_{k}_hood", (n.x * (RC + 0.02), n.y * (RC + 0.02), 0.0), tuple(t), (0, 0, 1), tuple(n),
                      ARCH_HALF, ARCH_SPRING, ARCH_RISE, 0.18, 0.28, 4, 0.15, [glaze, borealis, ashlar], bevel=0.028,
                      segments=1, rng=R)
    if k in (0, 2, 4):
        # small crystal drops at the crown of the side / rear arches, clear of the floor
        gz = ARCH_SPRING + ARCH_RISE + 0.34
        B.ring_torus(f"arch_keystone_ring_{k}", (n.x * (RC + 0.14), n.y * (RC + 0.14), gz), 0.105, 0.028, bronze,
                     segments=14, sides=6, axis="X" if abs(t.x) > 0.5 else "Z")
        B.crystal(f"arch_keystone_gem_{k}", (n.x * (RC + 0.15), n.y * (RC + 0.15), gz), (n.x * 0.82, n.y * 0.82, 0.57),
                  0.30, 0.09, 6, runes_cyan if k % 4 == 0 else runes_amber, seed=5300 + k, twist=0.28, rough=0.16)

# ===========================================================================
# 04  RUNE-CUT VAULTED ENTABLATURE, RIBS, HANGING CRYSTAL AND BALUSTRADES
# ===========================================================================
B.set_collection("04_Entablature_and_Balustrade")
B.lathe("pavilion_entablature", [(1.44, 2.46), (1.84, 2.49), (2.03, 2.58), (2.09, 2.72), (2.07, 2.88), (1.92, 2.98),
                                 (1.66, 3.04), (0.0, 3.04)], 12, ashlar, smooth=False, start_angle=PI / 12.0)
B.lathe("pavilion_entablature_ice_band", [(2.045, 2.585), (2.105, 2.615), (2.105, 2.755), (2.045, 2.785)], 12, borealis,
        smooth=False, start_angle=PI / 12.0)
B.ring_torus("pavilion_entablature_bronze", (0, 0, 2.60), 2.075, 0.036, bronze, segments=32, sides=6, axis="Z")

# underside ribs of the shallow ice vault (visible looking up between the columns)
for k in range(12):
    a = k * PI / 6.0 + PI / 12.0
    rr0, rr1 = 0.30, 1.42
    p0 = (math.cos(a) * rr0, math.sin(a) * rr0, 2.99)
    p1 = (math.cos(a) * rr1, math.sin(a) * rr1, 2.53)
    B.beam(f"vault_rib_{k}", p0, p1, 0.105, 0.085, borealis if k % 2 else ashlar, up=(0, 0, 1), bevel=0.022, segments=1)
    if k % 2 == 0:
        C.rune_glyph_plane(f"vault_rib_rune_{k}", (math.cos(a) * 0.84, math.sin(a) * 0.84, 2.775),
                           (-math.sin(a), math.cos(a), 0), (-0.42 * math.cos(a), -0.42 * math.sin(a), 0.90),
                           (0.21 * math.cos(a), 0.21 * math.sin(a), 0.975), 0.20, runes_cyan if k % 4 == 0 else runes_amber,
                           kind=k + 2, line=0.036, thick=0.03, out=0.0)
B.ring_torus("vault_hub_ring", (0, 0, 2.97), 0.28, 0.045, bronze, segments=22, sides=6, axis="Z")
B.lathe("vault_hub", [(0.29, 3.0), (0.28, 2.97), (0.15, 2.92), (0.0, 2.91)], 12, borealis, smooth=False)

# hanging amber ice lantern on a bronze chain at the centre of the vault
B.tube("pendant_chain", [(0, 0, 2.93), (0.03, 0.0, 2.80), (0.0, 0.02, 2.68)], 0.032, 6, bronze, smooth=False)
B.lathe("pendant_cap", [(0.06, 0.0), (0.21, 0.05), (0.25, 0.13), (0.20, 0.20), (0.12, 0.22)], 8, bronze,
        center=(0, 0, 2.48), smooth=False)
B.crystal("pendant_crystal", (0, 0, 2.52), (0, 0, -1), 0.46, 0.165, 8, lantern_amber, seed=5400, twist=0.4, rough=0.14,
          bend=(0.04, 0.03, 0), tip_ratio=0.28)
B.ring_torus("pendant_cage_ring", (0, 0, 2.27), 0.165, 0.032, bronze, segments=18, sides=6, axis="Z")
for k in range(4):
    a = k * TAU / 4 + PI / 4
    B.beam(f"pendant_rib_{k}", (math.cos(a) * 0.215, math.sin(a) * 0.215, 2.50), (math.cos(a) * 0.155, math.sin(a) * 0.155, 2.27),
           0.035, 0.035, bronze, up=(math.cos(a), math.sin(a), 0), bevel=0.008)
# small snow on the outer eave of the entablature
for k, a in enumerate((PI * 0.17, PI * 0.50, PI * 0.83, PI * 1.17, PI * 1.50, PI * 1.83)):
    C.snow_drift(f"entablature_eave_snow_{k}", (math.cos(a) * 1.93, math.sin(a) * 1.93, 3.02), (0.40, 0.33, 0.14),
                 5450 + k, snow, amount=0.22, subdiv=1, cut=0.42)

# rune frieze on the six faces of the entablature
for k in range(6):
    theta = PI / 6.0 + k * PI / 3.0
    n = Vector((math.cos(theta), math.sin(theta), 0.0))
    t = Vector((-math.sin(theta), math.cos(theta), 0.0))
    C.rune_glyph_plane(f"entablature_rune_{k}", (n.x * 2.085, n.y * 2.085, 2.735), tuple(t), (0, 0, 1), tuple(n), 0.245,
                       runes_cyan if k % 2 == 0 else runes_amber, kind=k + 1, line=0.042, thick=0.038, out=0.0)

# low curved balustrade enclosing the three rear bays (front three bays fully open)
BAL_R = 1.50
for bay in (3, 4, 5):
    a0, a1 = bay * PI / 3.0, (bay + 1) * PI / 3.0
    nseg = 5
    for si in range(nseg):
        aa = a0 + (a1 - a0) * si / nseg
        ab = a0 + (a1 - a0) * (si + 1) / nseg
        pa = Vector((math.cos(aa) * BAL_R, math.sin(aa) * BAL_R, 0.0))
        pb = Vector((math.cos(ab) * BAL_R, math.sin(ab) * BAL_R, 0.0))
        B.beam(f"rear_bal_base_{bay}_{si}", (pa.x, pa.y, BASE_Z + 0.085), (pb.x, pb.y, BASE_Z + 0.085), 0.17, 0.17,
               ashlar if (si + bay) % 2 else borealis, up=(0, 0, 1), bevel=0.035, segments=1)
        B.beam(f"rear_bal_rail_{bay}_{si}", (pa.x, pa.y, BASE_Z + 0.68), (pb.x, pb.y, BASE_Z + 0.68), 0.20, 0.15,
               borealis if (si + bay) % 2 else ashlar, up=(0, 0, 1), bevel=0.04, segments=2)
        B.beam(f"rear_bal_snow_{bay}_{si}", (pa.x * 0.985, pa.y * 0.985, BASE_Z + 0.785),
               (pb.x * 0.985, pb.y * 0.985, BASE_Z + 0.785), 0.125, 0.095, snow, up=(0, 0, 1), bevel=0.045, segments=1)
    for j in range(7):
        a = a0 + (a1 - a0) * (j + 0.5) / 7.0
        px, py = math.cos(a) * BAL_R, math.sin(a) * BAL_R
        B.lathe(f"rear_baluster_{bay}_{j}",
                [(0.062, 0.0), (0.085, 0.04), (0.05, 0.105), (0.076, 0.205), (0.056, 0.305), (0.08, 0.39), (0.06, 0.43), (0.04, 0.45)],
                7, borealis if (j + bay) % 2 else ashlar, center=(px, py, BASE_Z + 0.165), smooth=False,
                radial_fn=lambda a2, jj, z: 1.0 + 0.04 * math.sin(a2 * 3 + jj * 1.1))
    # a tiny snow pillow tucked into the balustrade curve
    am = (a0 + a1) * 0.5
    C.snow_drift(f"rear_bal_snow_lobe_{bay}", (math.cos(am) * BAL_R, math.sin(am) * BAL_R, BASE_Z + 0.845),
                 (0.27, 0.19, 0.09), 5500 + bay, snow, amount=0.2, subdiv=1, cut=0.4)

# ===========================================================================
# 05  ONION DOME: BLUE-ICE LOWER BULB, FROSTED SNOW MANTLE, RIBS AND FINIAL
# ===========================================================================
B.set_collection("05_Onion_Dome")
B.lathe("dome_drum", [(1.82, 3.02), (1.92, 3.06), (1.96, 3.13), (1.90, 3.20), (0.0, 3.20)], 12, ashlar,
        center=(0, 0, 0), smooth=False, start_angle=PI / 12.0)
DOME_PROFILE = [(1.80, 0.0), (1.88, 0.16), (1.915, 0.38), (1.86, 0.60), (1.674, 0.80), (1.414, 0.98), (1.19, 1.10),
                (1.283, 1.24), (1.153, 1.42), (0.874, 1.62), (0.539, 1.80), (0.232, 1.93), (0.0, 2.02)]
B.lathe("onion_dome_ice", DOME_PROFILE, 12, glaze, center=(0, 0, DOME_Z), smooth=False, start_angle=PI / 12.0,
        radial_fn=lambda a, j, z: 1.0 + 0.028 * math.sin(a * 6 + j * 0.85))
FROST_PROFILE = [(1.70, 0.86), (1.45, 1.00), (1.22, 1.11), (1.32, 1.24), (1.19, 1.44), (0.91, 1.64), (0.57, 1.83),
                 (0.25, 1.96), (0.0, 2.05)]
B.lathe("onion_dome_frost", FROST_PROFILE, 12, snow, center=(0, 0, DOME_Z), smooth=False, start_angle=PI / 12.0,
        radial_fn=lambda a, j, z: 1.0 + 0.055 * math.sin(a * 6 + j * 1.2) + 0.018 * math.cos(a * 3 - j * 0.7))
# meridian ice ribs on the lower bulb, sitting proud of the glaze
for k in range(6):
    a = PI / 12.0 + k * PI / 3.0
    n = Vector((math.cos(a), math.sin(a), 0.0))
    rib_specs = [(1.80, 3.22, 1.90, 3.43), (1.90, 3.43, 1.84, 3.68), (1.84, 3.68, 1.62, 3.89),
                 (1.62, 3.89, 1.37, 4.06), (1.37, 4.06, 1.21, 4.15)]
    for j, (ra, za, rb, zb) in enumerate(rib_specs):
        B.beam(f"dome_rib_{k}_{j}", (n.x * (ra + 0.06), n.y * (ra + 0.06), za),
               (n.x * (rb + 0.06), n.y * (rb + 0.06), zb), 0.115, 0.085, glaze if j % 2 == 0 else borealis,
               up=tuple(n), bevel=0.026, segments=1)
for k in range(6):
    a = k * PI / 3.0
    C.snow_drift(f"dome_frost_roll_{k}", (math.cos(a) * 1.02, math.sin(a) * 1.02, DOME_Z + 1.23),
                 (0.43, 0.33, 0.20), 5600 + k, snow, amount=0.22, subdiv=2, cut=0.42)
B.ring_torus("dome_base_bronze_band", (0, 0, DOME_Z + 0.13), 1.91, 0.038, bronze, segments=30, sides=6, axis="Z")

# finial: bronze collar and glowing spear crystal
top_z = DOME_Z + 2.02
B.ring_torus("dome_finial_collar", (0, 0, top_z + 0.01), 0.22, 0.06, bronze, segments=18, sides=7, axis="Z")
B.crystal("dome_finial_crystal", (0, 0, top_z + 0.01), (0.015, 0.01, 1), 0.62, 0.14, 6, glaze, seed=5650, twist=0.3,
          rough=0.16, bend=(0.03, 0.02, 0))
C.snow_drift("dome_finial_snow", (0.04, 0.02, top_z + 0.06), (0.29, 0.28, 0.13), 5655, snow, amount=0.2, subdiv=1, cut=0.36)

# icicle fringe under the outer eave, skipping the open front entrance axis
for k in range(24):
    a = k * TAU / 24.0 + 0.07
    if abs(((a - PI / 2 + PI) % TAU) - PI) < 0.34 or k % 7 == 5:
        continue
    rr = 2.065
    C.icicle(f"pavilion_eave_icicle_{k}", (math.cos(a) * rr, math.sin(a) * rr, 2.585 + R.uniform(-0.02, 0.02)),
             R.uniform(0.20, 0.55), R.uniform(0.045, 0.085), (math.cos(a) * R.uniform(0.01, 0.04), math.sin(a) * R.uniform(0.01, 0.04)),
             glaze if k % 3 else borealis, 5, 5700 + k)

# ===========================================================================
# 06  GROUND SNOW, SMALL CRYSTAL CLUSTERS AND FROSTED BASE DETAIL
# ===========================================================================
B.set_collection("06_Ground_Snow")
for k, a in enumerate((PI * 0.12, PI * 0.40, PI * 0.66, PI * 0.92, PI * 1.23, PI * 1.52, PI * 1.80)):
    rr = 2.02
    C.snow_drift(f"pavilion_base_snow_{k}", (math.cos(a) * rr, math.sin(a) * rr, 0.26), (0.36, 0.30, 0.22),
                 5800 + k, snow, amount=0.24, subdiv=2, cut=0.55)
for s in (-1, 1):
    C.snow_drift(f"entry_snow_{s}", (s * 0.98, 2.18, 0.13), (0.35, 0.27, 0.16), 5830 + s, snow,
                 amount=0.22, subdiv=1, cut=0.52)
C.crystal_cluster("pavilion_crystal_front_right", (1.92, 0.98, 0.04), 3, 5850, [glaze, borealis], size=(0.25, 0.58),
                  radius=(0.06, 0.115), glow_mat=heart_ice, snow_mat=None, snow=False)
C.crystal_cluster("pavilion_crystal_front_left", (-1.94, 0.94, 0.04), 3, 5865, [borealis, ashlar], size=(0.22, 0.50),
                  radius=(0.055, 0.105), glow_mat=heart_ice, snow_mat=None, snow=False)

# ===========================================================================
# 07  SMALL SPANDREL / BASE ACCENTS
# ===========================================================================
B.set_collection("07_Finishing_Accents")
# four bronze-and-crystal snowflake bosses on the outer dome bulb, facing the four quarters
for k, a in enumerate((PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75)):
    n = Vector((math.cos(a), math.sin(a), 0.0))
    c = Vector((n.x * 1.86, n.y * 1.86, DOME_Z + 0.48))
    B.ring_torus(f"dome_rosette_ring_{k}", tuple(c + n * 0.03), 0.19, 0.032, bronze, segments=18, sides=6, axis="Z")
    for j in range(6):
        aj = j * TAU / 6 + PI / 6
        b0 = c + n * 0.06 + Vector((-n.y * math.cos(aj) * 0.06, n.x * math.cos(aj) * 0.06, math.sin(aj) * 0.06))
        b1 = c + n * 0.06 + Vector((-n.y * math.cos(aj) * 0.17, n.x * math.cos(aj) * 0.17, math.sin(aj) * 0.17))
        B.beam(f"dome_rosette_arm_{k}_{j}", tuple(b0), tuple(b1), 0.034, 0.032, silver, up=tuple(n), bevel=0.007)
    B.crystal(f"dome_rosette_gem_{k}", tuple(c + n * 0.07), tuple(n), 0.14, 0.075, 6, runes_cyan if k % 2 == 0 else runes_amber,
              seed=5900 + k, twist=0.25, rough=0.15)

# clamp to the ground plane
for _o in bpy.data.objects:
    if _o.type == "MESH":
        for _v in _o.data.vertices:
            if _v.co.z < 0.0:
                _v.co.z = 0.0

# ===========================================================================
# SAVE SOURCE, EXPORT GLB, RENDER REVIEW PLATES
# ===========================================================================
VIEWS = [
    {"name": "hero", "pos": (7.2, 8.6, 4.4), "target": (0.0, 0.0, 2.75), "lens": 40, "samples": 36},
    {"name": "entrance_detail", "pos": (3.2, 7.2, 2.8), "target": (0.0, 0.45, 2.65), "lens": 38, "samples": 34},
]
RENDER_KW = dict(ground_color=(0.24, 0.33, 0.43), sun_color=(1.0, 0.86, 0.73), sun_energy=3.1,
                 sky=(0.22, 0.35, 0.55), exposure=0.18, ground_z=-0.04)

if os.environ.get("ICE_FAST_PREVIEW") == "1":
    VIEWS = [dict(VIEWS[0], samples=14)]

EXP = C.finish_asset(NAME, VIEWS, render_kwargs=RENDER_KW, resolution=(1024, 768), skip_render=SKIP_RENDER,
                     export_textures=True)
