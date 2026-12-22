"""Phase3_IceWallTower -- armoured Ice Kingdom bastion / gate-turret.

Replaces every fifth curtain-wall module.  A rounded 16-sided faceted bastion
with a projecting front (+Y) frozen gate, radial buttresses, two tiers of
lancet windows, corbelled fighting gallery, snowy crenellations, a smaller
upper turret with a crystalline roof and spire crown.  Tangent footprint stays
close to the 10.5 m arc width; body projects front to y~+7 and rear to y~-4.8.

Origin on the ground at the 10.5 m arc centre; wall runs along local X,
front outward = +Y.  Maximum height ~33 m.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_legacy_build_tower.py
"""
from __future__ import annotations
import json
import math
import random
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import bpy
from mathutils import Vector

import ice_legacy_common as C
from ice_legacy_common import B, PI, TAU

NAME = "Phase3_IceWallTower"
root = C.setup(NAME, seed=7101)
M = C.palette()
R = random.Random(7109)

TCY = 0.85           # tower axis slightly forward of the wall centreline


def r_at(z):
    knots = [(0.0, 5.48), (1.3, 5.48), (2.45, 5.32), (5.0, 5.36), (9.0, 5.28), (13.0, 5.10), (17.0, 5.00), (21.7, 4.94)]
    if z <= knots[0][0]:
        return knots[0][1]
    for i in range(len(knots) - 1):
        z0, r0 = knots[i]
        z1, r1 = knots[i + 1]
        if z0 <= z <= z1:
            f = (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * (f * f * (3 - 2 * f) * 0.4 + f * 0.6)
    return knots[-1][1]


# ===========================================================================
# STEPPED OCTAGONAL-ROUND PLINTH AND FACETED CORE
# ===========================================================================
B.set_collection("01_Plinth_Core")
B.lathe("tower_plinth_lower", [(0.0, 0.0), (5.98, 0.0), (6.06, 0.45), (5.94, 1.02), (5.74, 1.28), (5.70, 1.45), (0.0, 1.45)],
        16, M["basalt"], center=(0, TCY, 0), smooth=False, start_angle=PI / 16)
B.lathe("tower_plinth_upper", [(5.76, 1.20), (5.70, 1.96), (5.46, 2.30), (5.30, 2.48), (0.0, 2.48)],
        16, M["deep"], center=(0, TCY, 0), smooth=False, start_angle=PI / 16)
# chunky individually cut plinth blocks around the base, with snow drifts
for k in range(16):
    a = k * TAU / 16 + (TAU / 32 if k % 2 else 0.0)
    rr = 5.84 if k % 2 == 0 else 5.72
    bx, by = math.cos(a) * rr, TCY + math.sin(a) * rr
    B.box(f"tower_plinth_block_{k}", (bx, by, 0.86 + (0.10 if k % 2 else 0.0)), (2.12, 0.86, 1.22), M["ashlar"] if k % 3 else M["basalt"],
          bevel=0.11, segments=2, rot=(R.uniform(-0.02, 0.02), 0, a + PI / 2))
    if k % 2 == 0:
        C.snow_drift(f"tower_plinth_snow_{k}", (bx * 0.98, TCY + (by - TCY) * 0.98, 1.58 + (0.10 if k % 2 else 0)), (1.08, 0.62, 0.31), 7200 + k, 0.22, subdiv=2, mat=M["snow"])
# stepped ice/basalt foot outcrops (front and sides)
for k, (ang, radd, rr, hh, mk) in enumerate([(0.45, 6.15, 1.75, 1.30, "basalt"), (1.18, 6.2, 1.6, 1.25, "deep"), (1.92, 6.2, 1.7, 1.2, "basalt"),
                                             (2.72, 6.15, 1.75, 1.3, "deep"), (3.6, 6.1, 1.6, 1.2, "basalt"), (4.65, 6.2, 1.7, 1.25, "basalt"),
                                             (5.45, 6.15, 1.65, 1.2, "deep")]):
    bx, by = math.cos(ang) * radd, TCY + math.sin(ang) * radd
    B.ico_blob(f"tower_foot_boulder_{k}", (bx, by, hh * 0.38), (rr, rr * 0.9, hh), 7220 + k, M[mk], subdiv=2, amount=0.26, smooth=False, flat_bottom=-hh * 0.38)

# deep ice core of the shaft
core_prof = [(r_at(z) + 0.08, z) for z in (2.3, 5.0, 9.0, 13.0, 17.0, 21.7)]
B.lathe("tower_shaft_core", core_prof, 16, M["deep"], center=(0, TCY, 0), smooth=False, start_angle=PI / 16)

# ===========================================================================
# INDIVIDUALLY LAID BLOCK COURSES (rounded sixteen-sided shaft)
# ===========================================================================
B.set_collection("02_Block_Courses")
NB = 16
N_COURSES = 10
Z_C0, Z_C1 = 2.66, 21.66
CH = (Z_C1 - Z_C0) / N_COURSES
for cidx in range(N_COURSES):
    zc = Z_C0 + (cidx + 0.5) * CH
    rv = r_at(zc)
    stagger = 0.5 if cidx % 2 else 0.0
    for kb in range(NB):
        a = (kb + stagger) * TAU / NB
        bw = 2.0 * rv * math.tan(PI / NB) * 0.955
        dep = 0.74 + R.uniform(-0.04, 0.05)
        rcenter = rv - dep * 0.5 + R.uniform(0.012, 0.055)
        bx, by = math.cos(a) * rcenter, TCY + math.sin(a) * rcenter
        roll = R.random()
        if roll < 0.52:
            mk = "ashlar"
        elif roll < 0.68:
            mk = "glacial"
        elif roll < 0.88:
            mk = "deep"
        else:
            mk = "basalt"
        if (cidx * 5 + kb * 3) % 23 == 0:
            mk = "glacial"
        if (cidx * 3 + kb) % 31 == 0:
            mk = "basalt"
        B.box(f"tower_block_{cidx}_{kb}", (bx, by, zc + R.uniform(-0.012, 0.012)), (bw, dep, CH - 0.06), M[mk], bevel=0.06,
              segments=1, rot=(R.uniform(-0.012, 0.012), R.uniform(-0.012, 0.012), a + PI / 2))
# projecting moulded stringcourses
for si, (zs, prof, mk, seg) in enumerate([(10.08, [(-0.26, 0.42), (0.34, 0.64), (0.28, 0.88)], "ashlar", 16),
                                           (16.04, [(-0.28, 0.64), (0.28, 0.82), (0.18, 1.04)], "deep", 16),
                                           (21.54, [(-0.34, 0.64), (0.32, 0.90), (0.22, 1.12)], "glacial", 16)]):
    rr0 = r_at(zs) + 0.02
    profile = []
    for k, (dr, hh) in enumerate(prof):
        profile.append((rr0 + dr, zs + hh - 0.32))
    # small outer lip returning to the wall
    profile.append((rr0 + 0.02, zs + 1.05))
    B.lathe(f"tower_stringcourse_{si}", profile, seg, M[mk], center=(0, TCY, 0), smooth=False, start_angle=PI / seg)

# ===========================================================================
# SIX RADIAL BUTTRESSES (front + rear gates kept clear)
# ===========================================================================
B.set_collection("03_Buttresses")
BUTTRESS_ANGLES = [0.0, PI / 4, 3 * PI / 4, PI, 5 * PI / 4, 7 * PI / 4]
for bi, a in enumerate(BUTTRESS_ANGLES):
    steps = [(1.02, 1.18, 2.10, 2.75, "ashlar"), (0.88, 1.06, 4.78, 2.86, "deep"), (0.74, 0.94, 7.42, 2.50, "glacial"),
             (0.62, 0.84, 9.82, 2.42, "ashlar"), (0.50, 0.74, 12.15, 2.26, "deep")]
    for k, (dep, bw, zc, hh, mk) in enumerate(steps):
        rv = r_at(zc) + 0.05
        rc = rv + dep * 0.5 - 0.16
        B.box(f"tower_buttress_{bi}_{k}", (math.cos(a) * rc, TCY + math.sin(a) * rc, zc), (bw, dep, hh - 0.065), M[mk],
              bevel=0.085, segments=2, rot=(0, 0, a + PI / 2))
    # shoulders, snow and crystal finial
    rv_top = r_at(13.3) + 0.30
    tx, ty = math.cos(a) * rv_top, TCY + math.sin(a) * rv_top
    B.box(f"tower_buttress_cap_{bi}", (tx, ty, 13.46), (0.84, 0.68, 0.46), M["ashlar"], bevel=0.09, segments=2, rot=(0.22, 0, a + PI / 2))
    C.snow_drift(f"tower_buttress_snow_{bi}", (tx, ty, 13.76), (0.46, 0.56, 0.24), 7300 + bi, 0.22, subdiv=2, mat=M["snow"])
    if bi in (0, 1, 2, 3, 4, 5):
        C.crystal(f"tower_buttress_crystal_{bi}", (tx, ty, 13.86), (math.cos(a) * 0.18, math.sin(a) * 0.18, 0.96), 3.55 + 0.3 * (bi % 2), 0.48, 6 if bi % 2 == 0 else 5,
                  M["glacial"] if bi % 2 == 0 else M["deep"], seed=7310 + bi, bend=(math.cos(a) * 0.32, math.sin(a) * 0.32, 0), twist=0.3, rough=0.18)
        C.crystal(f"tower_buttress_crystal_small_{bi}", (tx + math.cos(a + 1.57) * 0.28, ty + math.sin(a + 1.57) * 0.28, 13.82),
                  (math.cos(a) * 0.24, math.sin(a) * 0.24, 0.94), 1.9, 0.29, 5, M["deep"] if bi % 2 == 0 else M["glacial"], seed=7320 + bi,
                  bend=(math.cos(a) * 0.2, math.sin(a) * 0.2, 0), twist=0.3, rough=0.2)
    # narrow bronze-bound rune strips on the two front-visible buttresses
    if bi in (1, 2):
        rp = r_at(8.2) + 0.74
        for k in range(3):
            C.rune_glyph(f"tower_buttress_rune_{bi}_{k}", (math.cos(a) * rp, TCY + math.sin(a) * rp, 7.0 + k * 0.72), (-math.sin(a), math.cos(a), 0), (0, 0, 1),
                         (math.cos(a), math.sin(a), 0), 0.52, M["rune"] if k % 2 else M["glow_cyan"], k + bi * 2, wfac=0.45, bar_w=0.075, bar_d=0.07)

# ===========================================================================
# PROJECTING FRONT FROZEN GATE (facing +Y) WITH STEPS, MEDALLION AND RUNES
# ===========================================================================
B.set_collection("04_Front_Frozen_Gate")
DB = 2.48
DW, DS, DH, DC = 2.05, 2.45, 5.62, 0.86
DARCH = C.pointed_arch(DW, DS, DH, DC)
DYF = TCY + r_at(5.2) * math.cos(PI / 16) + 0.08
DO = (0.0, DYF, DB)
DU, DV, DN = (1, 0, 0), (0, 0, 1), (0, 1, 0)
# broad sill and three descending steps
B.box("tower_door_sill", (0.0, DYF + 0.28, DB - 0.18), (5.35, 1.75, 0.36), M["ashlar"], bevel=0.10, segments=2)
B.box("tower_door_sill_lip", (0.0, DYF + 0.96, DB - 0.32), (5.0, 0.62, 0.24), M["deep"], bevel=0.075, segments=2)
for i in range(4):
    topz = 0.54 * (i + 1)
    yy = DYF + 1.22 + (3 - i) * 0.54 + 0.27
    B.box(f"tower_door_step_{i}", (0.0, yy, topz * 0.5), (3.92, 0.58, topz), M["ashlar"] if i % 2 == 0 else M["deep"], bevel=0.085, segments=2)
    if i in (1, 2):
        C.snow_drift(f"tower_door_step_snow_{i}", (R.choice((-1.25, 1.2)), yy + 0.03, topz + 0.04), (0.72, 0.30, 0.17), 7360 + i, 0.22, subdiv=2, mat=M["snow"])
# gate leaves, jambs, archivolt and projecting hood
outline_d = [(-DW, 0.0), (DW, 0.0)] + DARCH["curve"](1, 0.0, 9) + list(reversed(DARCH["curve"](-1, 0.0, 9)))
B.extrude_poly("tower_door_recess", outline_d, 0.16, M["glass_dark"], origin=(0, DYF + 0.05, DB), U=DU, V=DV, N=DN, bevel=0.03)
B.extrude_poly("tower_door_leaves", [(-DW + 0.11, 0.04), (DW - 0.11, 0.04)] + [(x * 0.94, z) for x, z in DARCH["curve"](1, 0.08, 9)] +
               [(x * 0.94, z) for x, z in reversed(DARCH["curve"](-1, 0.08, 9))], 0.24, M["deep"], origin=(0, DYF + 0.13, DB), U=DU, V=DV, N=DN, bevel=0.055)
# two massive dressed stone jambs and plinth blocks
for s in (-1, 1):
    B.box(f"tower_door_jamb_{s}", (s * (DW + 0.34), DYF + 0.34, DB + DS * 0.5), (0.62, 0.86, DS + 0.15), M["ashlar"], bevel=0.085, segments=2)
    B.box(f"tower_door_jamb_base_{s}", (s * (DW + 0.46), DYF + 0.44, DB + 0.36), (0.92, 1.08, 0.74), M["deep"], bevel=0.10, segments=2)
C.arch_ring("tower_door_voussoir", DARCH, 0.32, 1, 0.0, 0.42, 0.72, 9, [M["ashlar"], M["glacial"], M["ashlar"], M["deep"]], U=DU, V=DV, N=DN, origin=DO, bevel=0.06, phase=1)
C.arch_ring("tower_door_hood", DARCH, 0.42, 1, 0.47, 0.79, 0.50, 10, [M["glacial"], M["deep"], M["ashlar"]], U=DU, V=DV, N=DN, origin=DO, bevel=0.055, phase=0)
C.arch_ring("tower_door_archivolt", DARCH, 0.68, 1, 0.015, 0.20, 0.26, 9, [M["glacial"], M["glow_pale"] if False else M["deep"]], U=DU, V=DV, N=DN, origin=DO, bevel=0.045, phase=1)
# keystone crest crystal
B.extrude_poly("tower_door_keystone", [(-0.46, DH - 0.55), (0.46, DH - 0.55), (0.70, DH + 0.22), (0.40, DH + 0.95), (0.0, DH + 1.36),
                                       (-0.40, DH + 0.95), (-0.70, DH + 0.22)], 0.58, M["glacial"], origin=(0, DYF + 0.72, DB), U=DU, V=DV, N=DN, bevel=0.075, segments=2)
B.crystal("tower_door_keystone_heart", (0, DYF + 0.99, DB + DH + 0.40), (0, 1, 0), 0.56, 0.32, 6, M["glow_cyan"], seed=7401, twist=0.3, rough=0.14)
C.snow_drift("tower_door_keystone_snow", (0, DYF + 0.70, DB + DH + 1.20), (0.78, 0.36, 0.22), 7402, 0.22, subdiv=2, mat=M["snow"])
# bronze straps, studs, glowing seam, sigil rings and star
for k, vv in enumerate((0.62, 1.72, 2.82, 3.92, 4.85)):
    ww = DW * (0.86 if vv < DS else 0.62) * (1.0 if vv < 4.4 else 0.42)
    B.beam(f"tower_door_strap_{k}", (-ww, DYF + 0.395, DB + vv), (ww, DYF + 0.395, DB + vv), 0.20, 0.15, M["bronze"], up=DN, bevel=0.035)
for s in (-1, 1):
    for k, vv in enumerate((1.15, 2.25, 3.35, 4.35)):
        B.sphere_uv(f"tower_door_stud_{s}_{k}", (s * (DW - 0.36), DYF + 0.46, DB + vv), (0.115, 0.11, 0.115), M["bronze"], segments=10, rings=6)
B.beam("tower_door_glow_seam_top", (0, DYF + 0.42, DB + 4.62), (0, DYF + 0.42, DB + DS + 1.75), 0.085, 0.075, M["rune"], up=DN, bevel=0.02)
B.beam("tower_door_glow_seam_bottom", (0, DYF + 0.42, DB + 0.10), (0, DYF + 0.42, DB + 1.52), 0.085, 0.075, M["rune"], up=DN, bevel=0.02)
SIGZ = DB + 2.86
B.ring_torus("tower_door_sigil_outer", (0, DYF + 0.45, SIGZ), 0.86, 0.13, M["bronze"], segments=28, sides=8, axis="Y")
B.ring_torus("tower_door_sigil_inner", (0, DYF + 0.50, SIGZ), 0.54, 0.075, M["silver"], segments=24, sides=6, axis="Y")
for k in range(8):
    a = k * TAU / 8
    p0 = (math.cos(a) * 0.20, DYF + 0.55, SIGZ + math.sin(a) * 0.20)
    p1 = (math.cos(a) * (0.76 if k % 2 == 0 else 0.60), DYF + 0.55, SIGZ + math.sin(a) * (0.76 if k % 2 == 0 else 0.60))
    B.beam(f"tower_door_sigil_ray_{k}", p0, p1, 0.09, 0.065, M["glow_cyan"] if k % 2 == 0 else M["glow_pale"], up=(0, 1, 0), bevel=0.016)
C.crystal("tower_door_sigil_heart", (0, DYF + 0.54, SIGZ), (0, 1, 0), 0.44, 0.28, 6, M["glow_pale"], seed=7410, twist=0.3, rough=0.14)
# paired entrance lanterns and little guardian crystal clusters at the step feet
for s in (-1, 1):
    C.lantern(f"tower_door_lantern_{s}", (s * 2.98, DYF + 1.05, DB + 3.80), M, scale=1.10, arm_from=(s * 2.72, DYF + 0.45, DB + 4.45))
    B.tube(f"tower_door_lantern_scroll_{s}", [(s * 2.74, DYF + 0.46, DB + 3.28), (s * 2.80, DYF + 0.52, DB + 3.0), (s * 2.98, DYF + 0.8, DB + 2.98),
                                             (s * 3.05, DYF + 0.96, DB + 3.22), (s * 2.93, DYF + 0.86, DB + 3.44)], 0.052, 7, M["bronze"])
    C.icicle(f"tower_door_lantern_icicle_{s}", (s * 2.98, DYF + 1.05, DB + 2.98), 0.52, 0.09, (0, 0, 0), M["glacial"], 6, 7420 + s)

# ===========================================================================
# LANCET WINDOWS, RUNE BANDS AND REAR ROUNDEL
# ===========================================================================
B.set_collection("05_Lancets_Runes")


def lancet_radial(label, theta, r, zc, w, h, glass, lit=True):
    U = Vector((-math.sin(theta), math.cos(theta), 0.0))
    V = Vector((0.0, 0.0, 1.0))
    N = Vector((math.cos(theta), math.sin(theta), 0.0))
    O = Vector((N.x * r, TCY + N.y * r, zc))
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.48 * w), (w * 0.24, h - 0.12 * w), (0, h + 0.25 * w),
           (-w * 0.24, h - 0.12 * w), (-w / 2, h - 0.48 * w)]
    B.extrude_poly(f"{label}_glass", pts, 0.11, glass, origin=tuple(O + N * 0.05), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.024)

    def W2(u, v, out=0.135):
        return tuple(O + U * u + V * v + N * out)
    B.beam(f"{label}_sill", W2(-w * 0.65, -0.12, 0.13), W2(w * 0.65, -0.12, 0.13), 0.27, 0.38, M["ashlar"], up=(0, 0, 1), bevel=0.05)
    for s in (-1, 1):
        B.beam(f"{label}_jamb_{s}", W2(s * (w / 2 + 0.085), 0.0, 0.13), W2(s * (w / 2 + 0.085), h - 0.46 * w, 0.13), 0.20, 0.30, M["ashlar"], up=tuple(N), bevel=0.045)
        B.beam(f"{label}_hood_{s}", W2(s * (w / 2 + 0.14), h - 0.50 * w, 0.14), W2(0, h + 0.29 * w, 0.14), 0.22, 0.34, M["deep"], up=tuple(N), bevel=0.05)
    B.beam(f"{label}_mull_v", W2(0, 0.02, 0.14), W2(0, h - 0.08 * w, 0.14), 0.065, 0.065, M["bronze"], up=tuple(N), bevel=0.012)
    for k in range(2):
        vv = h * (0.34 + 0.28 * k)
        ww = w * (0.47 - 0.04 * k)
        B.beam(f"{label}_mull_h_{k}", W2(-ww, vv, 0.14), W2(ww, vv, 0.14), 0.055, 0.055, M["bronze"], up=(0, 0, 1), bevel=0.012)
    C.crystal(f"{label}_nose", W2(0, h + 0.24 * w, 0.25), tuple(N * 0.55 + V * 0.84), 0.50 * w + 0.22, 0.17 * w + 0.055, 5,
              M["rune"] if lit else M["glow_cyan"], seed=abs(hash(label)) % 10000, twist=0.2, rough=0.16)
    C.snow_drift(f"{label}_snow", tuple(O + N * 0.28 + V * 0.05 + U * 0.06), (w * 0.82, 0.28, 0.17), 7450 + abs(int(theta * 1000 + zc * 9)) % 300, 0.22, subdiv=2, mat=M["snow"])


# shaft tier 1 (above the gate rune band) and tier 2
for k in range(16):
    a = k * TAU / 16
    deg = (math.degrees(a) % 360)
    # tier 1 at z~11.0, keep the front centre slightly larger as a ceremonial window
    if deg in (67.5, 112.5):
        pass
    w1, h1 = (1.00, 3.05) if deg in (56.25, 123.75) or deg % 45 in (0, 22.5) else (0.86, 2.7)
    gl = M["glass_amber"] if k in (2, 4, 6, 12) else (M["glass_cyan"] if k not in (9, 14) else M["glass_dark"])
    lancet_radial(f"tower_win_t1_f{k}", a, r_at(12.0) + 0.13, 10.95, w1, h1, gl, lit=gl is not M["glass_dark"])
for k in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 13, 14, 15):
    a = k * TAU / 16
    gl = M["glass_amber"] if k in (1, 5, 11, 15) else (M["glass_cyan"] if k not in (8, 13) else M["glass_dark"])
    lancet_radial(f"tower_win_t2_f{k}", a, r_at(18.4) + 0.13, 17.40, 0.90, 2.95, gl, lit=gl is not M["glass_dark"])

# front rune arcade above the gate
for k in range(7):
    a = PI / 2 + (k - 3) * math.radians(4.2)
    rf = r_at(9.62) + 0.15
    C.rune_glyph(f"tower_front_rune_{k}", (math.cos(a) * rf, TCY + math.sin(a) * rf, 9.55), (-math.sin(a), math.cos(a), 0), (0, 0, 1),
                 (math.cos(a), math.sin(a), 0), 0.60, [M["rune"], M["glow_cyan"], M["glow_pale"], M["glow_cyan"]][k % 4], k, wfac=0.43, bar_w=0.085, bar_d=0.075)
# rear ceremonial snowflake roundel and rune fan
a_rear = -PI / 2
rb = r_at(18.9) + 0.12
BXr, BYr = math.cos(a_rear) * rb, TCY + math.sin(a_rear) * rb
B.ring_torus("tower_rear_roundel_outer", (BXr, BYr, 18.9), 1.42, 0.24, M["glacial"], segments=32, sides=8, axis="Y")
B.ring_torus("tower_rear_roundel_bronze", (BXr, BYr - 0.16, 18.9), 1.04, 0.12, M["bronze"], segments=28, sides=7, axis="Y")
for k in range(8):
    a = k * TAU / 8 + PI / 8
    p0 = (BXr + math.cos(a) * 0.25, BYr - 0.22, 18.9 + math.sin(a) * 0.25)
    p1 = (BXr + math.cos(a) * 1.02, BYr - 0.22, 18.9 + math.sin(a) * 1.02)
    B.beam(f"tower_rear_roundel_ray_{k}", p0, p1, 0.10, 0.08, M["glow_cyan"] if k % 2 else M["glow_pale"], up=(0, 1, 0), bevel=0.02)
C.crystal("tower_rear_roundel_heart", (BXr, BYr - 0.24, 18.9), (0, -1, 0), 0.62, 0.36, 6, M["glow_pale"], seed=7480, twist=0.3, rough=0.14)
for k in range(3):
    a = a_rear + (k - 1) * 0.085
    C.rune_glyph(f"tower_rear_rune_{k}", (math.cos(a) * (r_at(9.55) + 0.16), TCY + math.sin(a) * (r_at(9.55) + 0.16), 9.55), (-math.sin(a), math.cos(a), 0),
                 (0, 0, 1), (-math.cos(a), -math.sin(a), 0), 0.56, M["rune"], k + 3, wfac=0.43, bar_w=0.08, bar_d=0.07)
# a smaller rear postern (half-height arched door)
BW, BS, BH, BC = 1.45, 1.75, 3.7, 0.55
BARCH = C.pointed_arch(BW, BS, BH, BC)
BYF = TCY - r_at(5.4) * math.cos(PI / 16) - 0.06
BO = (0.0, BYF, DB)
BN = (0, -1, 0)
outline_b = [(-BW, 0.0), (BW, 0.0)] + BARCH["curve"](-1, 0.0, 8) + list(reversed(BARCH["curve"](1, 0.0, 8)))
B.extrude_poly("tower_rear_door_recess", [(x, z) for x, z in [(-BW, 0.0), (BW, 0.0)] + BARCH["curve"](1, 0.0, 8) + list(reversed(BARCH["curve"](-1, 0.0, 8)))], 0.16, M["glass_dark"],
               origin=(0, BYF - 0.02, DB), U=(-1, 0, 0), V=DV, N=BN, bevel=0.03)
C.arch_ring("tower_rear_door_ring", BARCH, 0.28, -1, 0.0, 0.34, 0.52, 8, [M["ashlar"], M["glacial"], M["deep"]], U=(1, 0, 0), V=DV, N=BN, origin=BO, bevel=0.055, phase=2)
B.beam("tower_rear_door_seam", (0, BYF - 0.42, DB + 0.12), (0, BYF - 0.42, DB + BS + 0.5), 0.085, 0.08, M["rune"], up=BN, bevel=0.02)
for k in (1, 2):
    B.beam(f"tower_rear_door_strap_{k}", (-1.1, BYF - 0.39, DB + k * 1.25), (1.1, BYF - 0.39, DB + k * 1.25), 0.19, 0.13, M["bronze"], up=BN, bevel=0.03)

# ===========================================================================
# CORBELLED FIGHTING GALLERY, SNOW-CAPPED CRENELS, UPPER TURRET AND ROOF
# ===========================================================================
B.set_collection("06_Gallery_Parapet")
RT = r_at(21.7)
for k in range(16):
    a = k * TAU / 16 + PI / 16
    rc = RT - 0.25
    B.box(f"tower_corbel_{k}", (math.cos(a) * rc, TCY + math.sin(a) * rc, 21.30), (0.86, 1.32, 1.18), M["ashlar"] if k % 2 == 0 else M["deep"],
          bevel=0.085, segments=2, rot=(0, 0, a + PI / 2))
    B.box(f"tower_corbel_drop_{k}", (math.cos(a) * (rc - 0.36), TCY + math.sin(a) * (rc - 0.36), 20.88), (0.58, 0.72, 0.66), M["glacial"] if k % 3 == 0 else M["ashlar"],
          bevel=0.075, segments=2, rot=(0.20, 0, a + PI / 2))
B.lathe("tower_gallery_floor", [(RT - 0.35, 21.72), (RT + 0.86, 21.95), (RT + 1.94, 22.14), (RT + 2.10, 22.52), (RT + 1.58, 22.94), (RT - 0.28, 23.16)],
        16, M["ashlar"], center=(0, TCY, 0), smooth=False)
RP = RT + 1.80
B.lathe("tower_gallery_parapet", [(RP - 0.13, 22.82), (RP + 0.14, 22.82), (RP + 0.15, 23.82), (RP - 0.12, 23.86)], 32, M["deep"], center=(0, TCY, 0), smooth=False)
B.lathe("tower_gallery_trim", [(RP - 0.20, 23.78), (RP + 0.23, 23.78), (RP + 0.23, 23.96), (RP - 0.20, 23.96)], 32, M["ashlar"], center=(0, TCY, 0), smooth=False)
rngm = random.Random(7500)
for k in range(16):
    a = k * TAU / 16
    bx, by = math.cos(a) * RP, TCY + math.sin(a) * RP
    hh = 1.04 if k % 4 != 2 else 0.90
    B.box(f"tower_merlon_{k}", (bx, by, 23.96 + hh * 0.5), (1.36, 0.54, hh), M["ashlar"] if k % 2 == 0 else M["glacial"], bevel=0.075, segments=2, rot=(0, 0, a + PI / 2))
    C.snow_drift(f"tower_merlon_snow_{k}", (bx * 1.01, TCY + (by - TCY) * 1.01, 23.96 + hh + 0.04), (0.78, 0.34, 0.19), 7520 + k, 0.20, subdiv=2, mat=M["snow"])
    # carved rune cartouches on the front five merlons
    if k in (3, 4, 5, 6, 7):
        C.rune_glyph(f"tower_merlon_rune_{k}", (math.cos(a) * (RP + 0.30), TCY + math.sin(a) * (RP + 0.30), 23.96 + hh * 0.52), (-math.sin(a), math.cos(a), 0), (0, 0, 1),
                     (math.cos(a), math.sin(a), 0), 0.50, M["rune"] if k % 2 else M["glow_cyan"], k, wfac=0.46, bar_w=0.08, bar_d=0.075)
    if k in (2, 4, 7, 9, 12, 14):
        C.crystal(f"tower_merlon_crystal_{k}", (bx + math.cos(a) * 0.10, by + math.sin(a) * 0.10, 23.96 + hh + 0.08), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.97), 2.3 + 0.4 * (k % 3), 0.36, 5,
                  M["glacial"] if k % 2 else M["deep"], seed=7550 + k, bend=(math.cos(a) * 0.22, math.sin(a) * 0.22, 0), twist=0.3, rough=0.2)
# icy fringe under the gallery lip
for k in range(32):
    a = k * TAU / 32 + 0.04
    if k % 7 == 5:
        continue
    rg = RT + 2.02 if k % 3 else RT + 1.83
    top = (math.cos(a) * rg, TCY + math.sin(a) * rg, 22.43 + rngm.uniform(-0.06, 0.05))
    C.icicle(f"tower_gallery_icicle_{k}", top, rngm.uniform(0.50, 1.55) * (1.45 if k % 9 == 0 else 1.0), rngm.uniform(0.08, 0.155),
             (math.cos(a) * rngm.uniform(-0.03, 0.05), math.sin(a) * rngm.uniform(-0.03, 0.05)), M["glacial"] if k % 2 else M["deep"], 6, 7580 + k)
# snow pillows on wall-walk visible between merlons
for k in range(16):
    a = k * TAU / 16 + PI / 16
    C.snow_drift(f"tower_wallwalk_snow_{k}", (math.cos(a) * (RP - 0.30), TCY + math.sin(a) * (RP - 0.30), 23.08), (0.72, 0.38, 0.18), 7620 + k, 0.22, subdiv=2, mat=M["snow"])

B.set_collection("07_Upper_Turret_Roof")
# upper armoured drum: eight-sided deep core + five courses of eight blocks
TZ0, TZ1 = 23.15, 27.42
B.lathe("tower_turret_core", [(3.68, TZ0), (3.60, 24.8), (3.42, 26.4), (3.28, TZ1)], 8, M["deep"], center=(0, TCY, 0), smooth=False, start_angle=PI / 8)
for cidx in range(4):
    zc = TZ0 + (cidx + 0.5) * ((TZ1 - TZ0 - 0.1) / 4)
    rv = 3.72 - 0.105 * (cidx + 0.5)
    for kb in range(8):
        a = kb * TAU / 8
        bw = 2.0 * rv * math.tan(PI / 8) * 0.945
        dep = 0.72
        rc = rv - dep * 0.5 + rngm.uniform(0.01, 0.04)
        B.box(f"tower_turret_block_{cidx}_{kb}", (math.cos(a) * rc, TCY + math.sin(a) * rc, zc + rngm.uniform(-0.01, 0.01)), (bw, dep, (TZ1 - TZ0 - 0.1) / 4 - 0.06),
              M["ashlar"] if (cidx + kb) % 3 == 0 else (M["deep"] if kb % 4 == 0 else M["glacial"]), bevel=0.06, segments=1, rot=(0, 0, a + PI / 2))
# turret lancets, one per octagon face
for kb in range(8):
    a = kb * TAU / 8 + PI / 8
    # window plane centered on the octagon face (between vertices used by blocks)
    # blocks are centred at a=kb*pi/4; place windows on those same faces
    a = kb * TAU / 8
    gl = M["glass_amber"] if kb in (0, 2, 4, 6) else (M["glass_cyan"] if kb not in (3, 7) else M["glass_dark"])
    lancet_radial(f"tower_turret_win_{kb}", a, 3.63 - 0.02 * kb, 24.36, 0.84, 2.28, gl, lit=gl is not M["glass_dark"])
# eave ring and roof
B.lathe("tower_roof_eave", [(3.08, 27.24), (3.80, 27.46), (4.03, 27.74), (3.96, 28.04), (3.38, 28.18)], 8, M["ashlar"], center=(0, TCY, 0), smooth=False, start_angle=PI / 8)
B.lathe("tower_roof", [(3.36, 28.0), (4.08, 28.30), (4.10, 28.68), (3.54, 29.32), (2.94, 29.92), (2.22, 30.42), (1.34, 30.96), (0.0, 31.45)],
        8, M["deep"], center=(0, TCY, 0), smooth=False, start_angle=PI / 8)
# snow mantling the roof eave
for k in range(8):
    a = k * TAU / 8 + PI / 8
    C.snow_drift(f"tower_roof_snow_{k}", (math.cos(a) * 3.46, TCY + math.sin(a) * 3.46, 28.72), (1.03, 0.60, 0.28), 7660 + k, 0.24, subdiv=2, mat=M["snow"])
# eave icicles
for k in range(24):
    a = k * TAU / 24 + 0.07
    if k % 5 == 4:
        continue
    top = (math.cos(a) * 3.88, TCY + math.sin(a) * 3.88, 27.54 + rngm.uniform(-0.04, 0.04))
    C.icicle(f"tower_eave_icicle_{k}", top, rngm.uniform(0.55, 1.85) * (1.5 if k % 7 == 0 else 1.0), rngm.uniform(0.08, 0.155),
             (math.cos(a) * rngm.uniform(-0.03, 0.07), math.sin(a) * rngm.uniform(-0.03, 0.07)), M["glacial"] if k % 3 else M["deep"], 6, 7690 + k)
# spire crown: tall asymmetric mother crystal + leaning daughters, capped to <=32.9 m
C.crystal("tower_spire_main", (0.02, TCY, 30.82), (0.035, 0.03, 0.998), 2.02, 1.24, 7, M["glacial"], seed=7710, bend=(0.26, 0.10, 0), twist=0.3, rough=0.15)
for k, (a, ln, rad, lean) in enumerate([(0.25, 2.45, 0.66, 0.34), (1.45, 2.05, 0.58, 0.36), (2.75, 2.25, 0.62, 0.35), (4.05, 2.1, 0.58, 0.36), (5.2, 2.3, 0.62, 0.34)]):
    base = (math.cos(a) * 1.38, TCY + math.sin(a) * 1.38, 29.80)
    C.crystal(f"tower_spire_daughter_{k}", base, (math.cos(a) * lean, math.sin(a) * lean, 0.94), ln, rad, 6, M["deep"] if k % 2 else M["glacial"],
              seed=7720 + k, bend=(math.cos(a) * 0.30, math.sin(a) * 0.30, 0), twist=0.3, rough=0.19)
C.snow_drift("tower_roof_crown_snow", (0.2, TCY - 0.1, 29.72), (1.55, 1.35, 0.42), 7740, 0.24, subdiv=2, mat=M["snow"])

# ===========================================================================
# HANGING GALLERY LANTERNS + GUARDIAN CRYSTAL CLUSTERS
# ===========================================================================
B.set_collection("08_Lanterns_Crystals")
for k, a in enumerate((PI / 2 - 0.46, PI / 2 + 0.46, PI / 2 - 0.93, PI / 2 + 0.93, -PI / 2)):
    rg = RT + 2.34
    lx, ly, lz = math.cos(a) * rg, TCY + math.sin(a) * rg, 20.82
    C.lantern(f"tower_gallery_lantern_{k}", (lx, ly, lz), M, scale=1.16, arm_from=(math.cos(a) * (RT + 0.65), TCY + math.sin(a) * (RT + 0.65), lz + 0.80))


def crystal_cluster(label, base, n, scale, seed, spread=1.0):
    rr = random.Random(seed)
    bx, by, bz = base
    mats = [M["glacial"], M["deep"], M["ice_blue"], M["deep"]]
    for k in range(n):
        a = rr.uniform(0, TAU)
        rad = rr.uniform(0.0, spread) * scale
        out = Vector((math.cos(a) * rr.uniform(0.25, 0.78), math.sin(a) * rr.uniform(0.25, 0.78), rr.uniform(0.65, 1.0))).normalized()
        ln = rr.uniform(1.5, 3.2) * scale * (1.24 if k == 0 else 1.0)
        rad2 = rr.uniform(0.21, 0.42) * scale
        C.crystal(f"{label}_{k}", (bx + math.cos(a) * rad, by + math.sin(a) * rad, bz), tuple(out), ln, rad2, 5 + (k % 2),
                  M["glow_cyan"] if k == 0 and n > 2 else mats[k % len(mats)], seed=seed + k, bend=(out.x * ln * 0.12, out.y * ln * 0.10, 0), twist=rr.uniform(-0.35, 0.35), rough=0.2)


for k, (a, dist, sc, sp) in enumerate([(0.62, 6.25, 1.28, 1.25), (2.45, 6.25, 1.18, 1.2), (3.75, 6.2, 1.16, 1.25), (5.4, 6.22, 1.25, 1.2),
                                       (1.22, 6.35, 1.35, 1.2), (2.02, 6.4, 1.05, 1.0)]):
    bx, by = math.cos(a) * dist, TCY + math.sin(a) * dist
    crystal_cluster(f"tower_guardian_crystals_{k}", (bx, by, 0.28), 4 if k < 4 else 3, sc, 7780 + k * 11, spread=sp)
    C.snow_drift(f"tower_guardian_snow_{k}", (bx * 0.95, TCY + (by - TCY) * 0.95, 0.17), (1.25, 1.0, 0.36), 7810 + k, 0.24, subdiv=2, mat=M["snow"])

# ===========================================================================
# SAVE, EXPORT, STATS, RENDERS
# ===========================================================================
VIEWS = [
    {"name": "hero", "pos": (23.0, 40.0, 18.0), "target": (0.0, 0.8, 15.8), "lens": 34, "samples": 26},
    {"name": "front", "pos": (0.0, 48.0, 18.0), "target": (0.0, 0.8, 16.5), "lens": 36, "samples": 24},
    {"name": "rear", "pos": (-20.0, -40.0, 18.0), "target": (0.0, 0.5, 15.8), "lens": 34, "samples": 22},
]
stats = C.finish(NAME, VIEWS, render_kwargs=dict(ground_color=(0.31, 0.39, 0.49), sun_color=(1.0, 0.83, 0.69),
                                                sun_energy=3.6, sky=(0.24, 0.37, 0.60), exposure=0.20, ground_z=-0.06, ground_size=320))
p = Path(B.SOURCES) / f"{NAME}_stats.json"
data = json.loads(p.read_text(encoding="utf-8"))
data["integration"] = {
    "role": "curtain_wall_tower_bastion", "bank_radius_m": 104.0, "bank_segment_period": 5,
    "nominal_arc_width_m": round(2 * PI * 104.0 / 60.0, 3), "local_tangent_width_m": round(2 * 5.98, 3),
    "front_axis": "+Y", "axis_offset_y_m": TCY, "door_floor_z_m": DB, "door_threshold_y_m": round(DYF, 3),
    "height_note": "roof crown crystals cap near z=32.8 m; shaft wall-walk at 23 m; gallery radius ~7.0 m",
    "joint_note": "use as every fifth module on the R=104 m bank, replacing a segment; slight overlap hides joints, front projects to y~+7.0, rear to y~-5.2",
}
p.write_text(json.dumps(data, indent=2), encoding="utf-8")
print("TOWER_FINAL", {k: stats[k] for k in ("asset", "triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "size_xyz")}, flush=True)
