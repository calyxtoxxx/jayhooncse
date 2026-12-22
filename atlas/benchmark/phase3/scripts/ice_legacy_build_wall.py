"""Phase3_IceWallSegment -- ancient Ice Kingdom curtain-wall module.

10.6 m tangent width, thick coursed ice-ashlar wall with stepped buttresses,
pointed arrow slits, stringcourses, machicolation corbels, crenellated snowy
parapet, rune plaque, lantern sconces and crystal/icicle dressings.
Origin on the ground at wall centre; wall runs along local X (tangent),
thickness along Y, outward/front = +Y.  Height ~21.4 m.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_legacy_build_wall.py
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

NAME = "Phase3_IceWallSegment"
root = C.setup(NAME, seed=6101)
M = C.palette()
R = random.Random(6107)

B.set_collection("01_Plinth_Core")
WX = 5.30          # half tangent width (slight overlap at circular joints)
# stepped footing courses
for k, (sy, sx, zc, hh, yy, mk) in enumerate([(4.95, 10.72, 0.50, 1.00, 0.0, "basalt"), (4.72, 10.66, 1.28, 0.66, 0.0, "deep"),
                                             (4.55, 10.62, 1.80, 0.48, 0.0, "ashlar"), (4.28, 10.5, 2.16, 0.34, 0.0, "glacial")]):
    B.box(f"wall_footing_{k}", (0, yy, zc), (sx, sy, hh), M[mk], bevel=0.10, segments=2)
# massive deep-ice core between the two facing skins
B.box("wall_core", (0, 0, 10.35), (10.34, 3.42, 16.7), M["deep"], bevel=0.08, segments=1)
# low plinth ashlar blocks, front and back
for row in range(2):
    n = 9
    for k in range(n):
        w = 10.5 / n
        x = -5.25 + (k + 0.5) * w
        for sgn in (1, -1):
            B.box(f"plinth_face_{'f' if sgn > 0 else 'b'}_{row}_{k}", (x, sgn * 1.92, 2.55 + row * 0.72),
                  (w - 0.055, 0.52, 0.68), M["ashlar"] if (k + row) % 4 else M["basalt"], bevel=0.055, segments=2)

# ===========================================================================
# Individually laid ashlar / ice facing courses
# ===========================================================================
B.set_collection("02_Block_Courses")
NC, ROWS = 10, 9
Z0F, CH = 3.22, 1.59


def course_skin(label, sgn, front_y, thickness, ncols, rows, zstart, ch, bevel_seg=1, skip_fn=None):
    w = (2 * WX) / ncols
    count = 0
    for row in range(rows):
        stag = 0.5 if row % 2 else 0.0
        k0 = -1 if row % 2 else 0
        for k in range(k0, ncols + 1):
            xa = -WX + (k + stag) * w
            xb = xa + w
            aa, bb = max(-WX, xa), min(WX, xb)
            if bb - aa < 0.14:
                continue
            cxm = (aa + bb) * 0.5
            zc = zstart + (row + 0.5) * ch
            if skip_fn and skip_fn(cxm, zc, row, k):
                continue
            roll = R.random()
            if roll < 0.56:
                mk = "ashlar"
            elif roll < 0.74:
                mk = "glacial"
            elif roll < 0.92:
                mk = "deep"
            else:
                mk = "basalt"
            if (row * 7 + k * 3) % 19 == 0:
                mk = "glacial"
            yc = sgn * (front_y - thickness * 0.5)
            jitter = R.uniform(-0.022, 0.022)
            B.box(f"{label}_{row}_{k}", (cxm, yc + sgn * jitter, zc + R.uniform(-0.012, 0.012)),
                  (bb - aa - 0.06, thickness, ch - 0.065), M[mk], bevel=0.055 if bevel_seg == 1 else 0.06,
                  segments=bevel_seg, rot=(R.uniform(-0.008, 0.008), 0, R.uniform(-0.007, 0.007)))
            count += 1
    return count


# front face (outer surface y=+2.16), back face (outer y=-2.16)
course_skin("front_block", 1, 2.16, 0.50, 10, ROWS, Z0F, CH, bevel_seg=1)
course_skin("back_block", -1, 2.16, 0.50, 8, ROWS, Z0F, CH, bevel_seg=1)

# ===========================================================================
# Buttress pilasters: heavy stepped feet, sloped broken crowns
# ===========================================================================
B.set_collection("03_Buttresses")
BX_END, BX_MID = 4.72, 1.72


def buttress(label, x, width, side, tall=True):
    sgn = side
    steps = [(2.0, 1.0, 0.25, 2.15, "basalt"), (1.78, 0.85, 2.85, 2.75, "ashlar"),
             (1.48, 0.70, 5.20, 4.10, "glacial"), (1.18, 0.58, 8.55, 3.35, "ashlar"),
             (0.88, 0.46, 11.85, 3.45, "deep"), (0.64, 0.36, 15.20, 2.90, "glacial")]
    for k, (dep, ww, zc, hh, mk) in enumerate(steps):
        yc = sgn * (1.88 + dep * 0.5 - 0.10)
        B.box(f"{label}_step_{k}", (x, yc, zc), (width * ww / 1.0, dep, hh - 0.065), M[mk], bevel=0.085, segments=2,
              rot=(0, R.uniform(-0.012, 0.012), 0))
    # sloped snow-capped shoulder cap
    topz = 16.66
    yc = sgn * (1.88 + 0.64 * 0.5)
    B.box(f"{label}_cap", (x, yc + sgn * 0.03, topz + 0.18), (width * 0.42, 0.78, 0.48), M["ashlar"], bevel=0.09, segments=2, rot=(sgn * -0.34, 0, 0))
    C.snow_drift(f"{label}_snow", (x, yc + sgn * 0.12, topz + 0.50), (width * 0.34, 0.46, 0.25), 6200 + int(abs(x * 20)) + (30 if sgn > 0 else 0),
                 0.22, subdiv=2, mat=M["snow"])
    return topz


for sgn in (1, -1):
    buttress(f"buttress_end_p{'f' if sgn > 0 else 'b'}", BX_END, 0.98, sgn)
    buttress(f"buttress_end_n{'f' if sgn > 0 else 'b'}", -BX_END, 0.98, sgn)
    buttress(f"buttress_mid_p{'f' if sgn > 0 else 'b'}", BX_MID, 0.88, sgn)
    buttress(f"buttress_mid_n{'f' if sgn > 0 else 'b'}", -BX_MID, 0.88, sgn)

# carved vertical rune chains on the two front end buttresses
for sgn in (-1, 1):
    for k in range(3):
        C.rune_glyph(f"end_buttress_rune_{sgn}_{k}", (sgn * BX_END, 2.99, 8.55 + k * 0.68), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                     0.54, M["rune"] if k % 2 else M["glow_cyan"], k + (2 if sgn > 0 else 0), wfac=0.46, bar_w=0.075, bar_d=0.075)

# ===========================================================================
# Stringcourses, machicolation corbels and parapet walk
# ===========================================================================
B.set_collection("04_Stringcourse")
for si, (zc, sx, sy, hh, mk) in enumerate([(6.02, 10.62, 4.58, 0.26, "ashlar"), (6.25, 10.46, 4.34, 0.20, "deep"),
                                           (9.95, 10.68, 4.52, 0.22, "glacial"), (12.18, 10.64, 4.60, 0.28, "ashlar"),
                                           (12.43, 10.44, 4.36, 0.20, "deep"), (15.34, 10.66, 4.50, 0.22, "ashlar")]):
    B.box(f"wall_stringcourse_{si}", (0, 0, zc), (sx, sy, hh), M[mk], bevel=0.075, segments=2)
# snow pillows sitting on the wider stringcourses
for si, (zc, ys) in enumerate([(6.40, 2.08)]):
    pass
for k, xx in enumerate((-4.2, -3.1, -0.6, 0.8, 3.2, 4.1)):
    C.snow_drift(f"stringcourse_snow_{k}", (xx, 2.06, 6.44), (R.uniform(0.55, 0.95), 0.36, 0.19), 6250 + k, 0.22, subdiv=2, mat=M["snow"])
for k, xx in enumerate((-3.9, -2.4, 2.5, 3.8)):
    C.snow_drift(f"stringcourse_snow_upper_{k}", (xx, 2.03, 12.62), (R.uniform(0.55, 0.85), 0.34, 0.18), 6260 + k, 0.22, subdiv=2, mat=M["snow"])

B.set_collection("05_Machicolation_Parapet")
# corbels carry the overhanging fighting gallery
for k in range(11):
    x = -4.72 + k * 0.944
    B.box(f"machicolation_corbel_{k}", (x, 2.38, 17.92), (0.44, 1.18, 0.96), M["ashlar"] if k % 2 == 0 else M["deep"],
          bevel=0.075, segments=2, rot=(0.16, 0, 0))
    B.box(f"machicolation_corbel_support_{k}", (x, 2.18, 17.52), (0.34, 0.78, 0.54), M["glacial"] if k % 3 == 0 else M["ashlar"],
          bevel=0.07, segments=2, rot=(0.30, 0, 0))
for k in range(8):
    x = -4.2 + k * 1.2
    B.box(f"rear_corbel_{k}", (x, -2.34, 18.08), (0.46, 0.78, 0.80), M["ashlar"] if k % 2 else M["deep"], bevel=0.07, segments=2, rot=(-0.15, 0, 0))
# overhanging gallery floor + projecting lip
B.box("gallery_floor", (0, 0.34, 18.52), (10.94, 5.30, 0.46), M["ashlar"], bevel=0.085, segments=2)
B.box("gallery_lip", (0, 0.44, 18.84), (11.04, 5.56, 0.24), M["deep"], bevel=0.075, segments=2)
B.box("gallery_floor_back", (0, -0.55, 18.52), (10.86, 4.10, 0.46), M["ashlar"], bevel=0.085, segments=2)
# parapet core and individually faced parapet courses
B.box("parapet_core", (0, 0.28, 19.58), (10.68, 4.95, 1.30), M["deep"], bevel=0.08, segments=2)
for row in range(2):
    for k in range(11):
        w = 10.55 / 11
        x = -5.275 + (k + 0.5 + (0.0 if row == 0 else 0.0)) * w
        B.box(f"parapet_front_block_{row}_{k}", (x, 2.80, 19.14 + row * 0.66), (w - 0.05, 0.32, 0.60),
              M["ashlar"] if (k + row) % 4 else M["glacial"], bevel=0.05, segments=1)
        B.box(f"parapet_back_block_{row}_{k}", (x, -2.24, 19.14 + row * 0.66), (w - 0.05, 0.32, 0.60),
              M["ashlar"] if (k + row) % 5 else M["deep"], bevel=0.05, segments=1)

# crenellated merlons along front and rear parapet edges, snow-capped
for k in range(7):
    x = -4.62 + k * 1.54
    hh = 1.20 if k in (0, 2, 3, 4, 6) else 1.10
    B.box(f"merlon_front_{k}", (x, 2.62, 20.23 + hh * 0.5), (0.92, 0.78, hh), M["ashlar"] if k % 3 else M["glacial"],
          bevel=0.08, segments=2)
    C.snow_drift(f"merlon_front_snow_{k}", (x, 2.58, 20.23 + hh + 0.04), (0.56, 0.44, 0.22), 6300 + k, 0.22, subdiv=2, mat=M["snow"])
    if k in (0, 3, 6):
        C.crystal(f"merlon_front_crystal_{k}", (x + 0.12, 2.58, 20.23 + hh + 0.10), (0.12, -0.05, 0.97), 0.86 + 0.16 * (k // 3), 0.27, 5,
                  M["glacial"] if k != 3 else M["deep"], seed=6320 + k, bend=(0.16, 0, 0), twist=0.3, rough=0.2)
    # rear crenels, lower and narrower
    if k % 2 == 0 or k == 3:
        B.box(f"merlon_rear_{k}", (x, -2.02, 20.23 + 0.42), (0.94, 0.62, 0.86), M["ashlar"] if k % 4 else M["deep"], bevel=0.07, segments=2)
        if k % 4 == 0:
            C.snow_drift(f"merlon_rear_snow_{k}", (x, -2.02, 20.23 + 0.86), (0.55, 0.34, 0.19), 6350 + k, 0.22, subdiv=2, mat=M["snow"])
# snow caught along the wall-walk and in front of crenels
for k, (xx, yy, rr) in enumerate([(-4.6, 1.7, (1.3, 0.62, 0.22)), (-1.6, 1.85, (1.45, 0.55, 0.21)), (1.1, 1.8, (1.35, 0.58, 0.22)), (4.3, 1.72, (1.3, 0.64, 0.23))]):
    C.snow_drift(f"wallwalk_snow_{k}", (xx, yy, 18.99 + 0.06), rr, 6370 + k, 0.22, subdiv=2, mat=M["snow"])

# ===========================================================================
# Pointed arrow slits, rune plaque and embrasure dressings
# ===========================================================================
B.set_collection("06_Arrow_Slits")


def arrow_slit(label, cx, zc, w, h, y_face=2.17, sgn=1, glow=True):
    """Tall pointed arbalest loop with dressed stone jambs, hood and sill."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h - 0.42 * w * 2.4), (w * 0.24, h - 0.10 * w * 2.4),
           (0.0, h), (-w * 0.24, h - 0.10 * w * 2.4), (-w / 2, h - 0.42 * w * 2.4)]
    N = (0, sgn, 0)
    B.extrude_poly(f"{label}_dark", pts, 0.16, M["glass_dark"], origin=(cx, y_face + sgn * 0.035, zc), U=(1, 0, 0), V=(0, 0, 1), N=N, bevel=0.025)
    # inner glow seam and cross loop
    if glow:
        B.beam(f"{label}_glow_seam", (cx, y_face + sgn * 0.135, zc + 0.16), (cx, y_face + sgn * 0.135, zc + h - 0.35), 0.05, 0.045, M["rune"], up=N, bevel=0.01)
        B.beam(f"{label}_glow_loop", (cx - w * 0.47, y_face + sgn * 0.13, zc + h * 0.52), (cx + w * 0.47, y_face + sgn * 0.13, zc + h * 0.52), 0.09, 0.055, M["glass_dark"], up=N, bevel=0.012)

    def W2(u, v, out=0.09):
        return (cx + u, y_face + sgn * out, zc + v)
    B.beam(f"{label}_sill", W2(-w * 0.85, -0.11, 0.13), W2(w * 0.85, -0.11, 0.13), 0.26, 0.40, M["ashlar"], up=(0, 0, 1), bevel=0.05)
    for s in (-1, 1):
        B.beam(f"{label}_jamb_{s}", W2(s * (w / 2 + 0.10), -0.02, 0.13), W2(s * (w / 2 + 0.10), h - 0.42 * w * 2.4, 0.13), 0.22, 0.38, M["ashlar"], up=N, bevel=0.05)
        top_v = h - 0.42 * w * 2.4
        B.beam(f"{label}_hood_{s}", W2(s * (w / 2 + 0.17), top_v, 0.14), W2(0.0, h + 0.26, 0.14), 0.25, 0.40, M["glacial"] if s > 0 else M["ashlar"], up=N, bevel=0.055)
    C.crystal(f"{label}_hood_gem", W2(0.0, h + 0.10, 0.30), (0, sgn * 0.7, 0.72), 0.46, 0.14, 5, M["glow_cyan"], seed=abs(hash(label)) % 9973, twist=0.2, rough=0.16)
    C.snow_drift(f"{label}_snow", W2(0.0, 0.02, 0.22)[:2] + (zc - 0.02,), (w * 1.22, 0.32, 0.17), 6400 + abs(int(cx * 13 + zc * 3)) % 400, 0.22, subdiv=2, mat=M["snow"])


for si, sgn in enumerate((-1, 1)):
    arrow_slit(f"front_arrow_slit_{si}", sgn * 3.12, 8.52, 0.48, 3.42, 2.17, 1)
# smaller upper arbalest loops between corbels and stringcourse
for si, sgn in enumerate((-1, 1)):
    arrow_slit(f"front_upper_loop_{si}", sgn * 3.95, 13.20, 0.30, 1.62, 2.17, 1, glow=False)
# rear slits visible on orbit
for si, sgn in enumerate((-1, 1)):
    arrow_slit(f"rear_arrow_slit_{si}", sgn * 2.55, 8.9, 0.46, 3.1, 2.17, -1, glow=False)

# Rune plaque on the central bay (front)
B.set_collection("07_Rune_Plaque")
B.box("rune_plaque_backplate", (0.0, 2.20, 10.20), (2.02, 0.24, 2.42), M["deep"], bevel=0.08, segments=2)
B.box("rune_plaque_bronze_frame", (0.0, 2.32, 10.20), (1.82, 0.15, 2.22), M["bronze"], bevel=0.06, segments=2)
B.box("rune_plaque_inner_slate", (0.0, 2.40, 10.20), (1.58, 0.12, 1.98), M["glacial"], bevel=0.05, segments=2)
for si, sx in enumerate((-0.38, 0.38)):
    for k in range(4):
        C.rune_glyph(f"rune_plaque_glyph_{si}_{k}", (sx, 2.475, 9.42 + k * 0.52), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.45,
                     M["rune"] if (k + si) % 2 == 0 else M["glow_cyan"], k + si * 3 + 1, wfac=0.44, bar_w=0.075, bar_d=0.065)
for sx in (-0.80, 0.80):
    for sz in (9.25, 11.15):
        B.sphere_uv(f"rune_plaque_stud_{sx}_{sz}", (sx, 2.43, sz), (0.085, 0.085, 0.085), M["bronze"], segments=10, rings=6)
C.snow_drift("rune_plaque_snow", (0.0, 2.28, 11.42), (0.98, 0.36, 0.21), 6450, 0.22, subdiv=2, mat=M["snow"])
for sx in (-0.92, 0.92):
    C.crystal(f"rune_plaque_finial_{sx}", (sx, 2.26, 11.35), (sx * 0.25, 0.05, 0.97), 1.15, 0.24, 5, M["glacial"], seed=6455 + int(sx * 10), bend=(sx * 0.16, 0, 0), twist=0.3, rough=0.2)

# ===========================================================================
# Lantern sconces (visual mounting points at the mid buttresses)
# ===========================================================================
B.set_collection("08_Lantern_Sconces")
SCONCES = []
for si, sgn in enumerate((-1, 1)):
    lx, ly, lz = sgn * BX_MID, 3.74, 15.08
    C.lantern(f"wall_sconce_{si}", (lx, ly, lz), M, scale=1.04, arm_from=(sgn * BX_MID, 3.00, lz + 0.72))
    # ornate iron bracket scroll under the arm
    B.tube(f"wall_sconce_scroll_{si}", [(sgn * BX_MID, 3.00, lz + 0.26), (sgn * BX_MID, 3.06, lz + 0.02), (sgn * BX_MID, 3.30, lz - 0.02),
                                       (sgn * BX_MID, 3.44, lz + 0.22), (sgn * BX_MID, 3.30, lz + 0.42), (sgn * BX_MID, 3.14, lz + 0.36)], 0.05, 7, M["bronze"])
    SCONCES.append([lx, ly, lz])

# ===========================================================================
# Crystals, icicles and snow detail
# ===========================================================================
B.set_collection("09_Crystals_Icicles")


def crystal_cluster(label, base, n, scale, seed, spread=1.0):
    rr = random.Random(seed)
    bx, by, bz = base
    mats = [M["glacial"], M["deep"], M["ice_blue"], M["deep"]]
    for k in range(n):
        a = rr.uniform(0, TAU)
        rad = rr.uniform(0.0, spread) * scale
        out = Vector((math.cos(a) * rr.uniform(0.25, 0.78), math.sin(a) * rr.uniform(-0.25, 0.68), rr.uniform(0.65, 1.0))).normalized()
        ln = rr.uniform(1.45, 3.0) * scale * (1.22 if k == 0 else 1.0)
        rad2 = rr.uniform(0.20, 0.40) * scale
        C.crystal(f"{label}_{k}", (bx + math.cos(a) * rad, by + math.sin(a) * rad, bz), tuple(out), ln, rad2, 5 + (k % 2),
                  M["glow_cyan"] if k == 0 and n > 2 else mats[k % len(mats)], seed=seed + k, bend=(out.x * ln * 0.12, out.y * ln * 0.08, 0),
                  twist=rr.uniform(-0.35, 0.35), rough=0.2)


# buttress-top crystal finials
for sgn in (-1, 1):
    C.crystal(f"end_buttress_crystal_{sgn}", (sgn * BX_END, 2.62, 16.92), (sgn * 0.05, 0.02, 0.998), 3.35, 0.46, 6, M["glacial"], seed=6500 + sgn, bend=(sgn * 0.26, 0.08, 0), twist=0.3, rough=0.18)
    C.crystal(f"end_buttress_crystal_daughter_{sgn}", (sgn * (BX_END + 0.22), 2.52, 16.98), (sgn * 0.28, 0.02, 0.95), 1.95, 0.28, 5, M["deep"], seed=6504 + sgn, bend=(sgn * 0.18, 0, 0), twist=0.3, rough=0.2)
    C.crystal(f"mid_buttress_crystal_{sgn}", (sgn * BX_MID, 2.60, 16.82), (sgn * -0.04, 0.03, 0.998), 2.65, 0.38, 5, M["deep"] if sgn > 0 else M["glacial"], seed=6508 + sgn, bend=(sgn * -0.2, 0.06, 0), twist=0.3, rough=0.2)
# clusters at the foot of the front buttresses and back corners
for k, (bx, by, bz, sc, sp) in enumerate([(-3.42, 2.70, 0.25, 0.92, 0.72), (3.48, 2.62, 0.30, 0.98, 0.76), (0.2, 2.72, 0.05, 0.68, 0.55),
                                          (-4.62, -2.85, 0.18, 0.88, 0.78), (4.66, -2.72, 0.2, 0.86, 0.78), (-2.4, 2.82, 0.08, 0.62, 0.62)]):
    crystal_cluster(f"wall_foot_crystals_{k}", (bx, by, bz), 4 if k in (0, 1) else 3, sc, 6520 + k * 9, spread=sp)
# icicles under the machicolation lip and stringcourses
for k in range(22):
    x = -4.7 + k * 0.448 + R.uniform(-0.07, 0.07)
    if k % 7 == 3:
        continue
    front = k % 3 != 0
    top = (x, 3.14 if front else -2.76, 18.74 + R.uniform(-0.03, 0.03))
    ln = R.uniform(0.42, 1.35) * (1.55 if k % 8 == 0 else 1.0)
    C.icicle(f"wall_machicolation_icicle_{k}", top, ln, R.uniform(0.07, 0.135), (R.uniform(-0.03, 0.03), R.uniform(-0.02, 0.03)),
             M["glacial"] if k % 3 else M["deep"], 6, 6560 + k)
for k in range(9):
    x = -4.4 + k * 1.08 + R.uniform(-0.1, 0.1)
    top = (x, 2.88, 6.44 + R.uniform(-0.02, 0.02)) if k % 2 == 0 else (x, 2.98, 12.66 + R.uniform(-0.02, 0.02))
    C.icicle(f"wall_stringcourse_icicle_{k}", top, R.uniform(0.35, 0.95), R.uniform(0.06, 0.11), (R.uniform(-0.02, 0.02), 0.0, 0),
             M["deep"] if k % 2 else M["glacial"], 6, 6590 + k)
# hanging icicles under the two arrow-slit sills
for k, (xx, zz) in enumerate([(-3.12, 8.36), (3.12, 8.36), (-3.95, 13.08), (3.95, 13.08)]):
    C.icicle(f"wall_slit_sill_icicle_{k}", (xx, 2.30, zz - 0.02), 0.62 if k < 2 else 0.38, 0.085, (0, 0, 0), M["glacial"], 6, 6610 + k)
# snow caught on buttress step shoulders: small drifts on the third steps
for bi, (bx, sgn) in enumerate([(-BX_END, 1), (BX_END, 1), (-BX_MID, 1), (BX_MID, 1)]):
    C.snow_drift(f"buttress_step_snow_{bi}", (bx, sgn * 3.04, 7.43), (0.56, 0.34, 0.20), 6630 + bi, 0.22, subdiv=2, mat=M["snow"])

# ===========================================================================
# SAVE, EXPORT, STATS, RENDERS
# ===========================================================================
B.set_collection("10_End_Quoins")
# Full-thickness end quoin caps close the 6-degree wedge joint on the R=104 m
# bank: the module is 11.04 m wide tangent and overlaps the 10.887 m chord
# pitch of a 60-segment ring by ~0.15 m, so neighbours never show a gap.
for sgn in (-1, 1):
    for k, (zc, mk) in enumerate(((5.70, "deep"), (12.95, "glacial"))):
        B.box(f"wall_end_quoin_{sgn}_{k}", (sgn * 5.40, 0.0, zc), (0.24, 4.42, 7.20), M[mk], bevel=0.06, segments=2)

VIEWS = [
    {"name": "hero", "pos": (17.0, 32.0, 13.6), "target": (0.0, 0.5, 11.1), "lens": 34, "samples": 26},
    {"name": "front", "pos": (0.0, 39.0, 11.8), "target": (0.0, 0.4, 11.2), "lens": 40, "samples": 24},
    {"name": "rear", "pos": (-16.5, -32.0, 13.0), "target": (0.0, 0.3, 11.0), "lens": 36, "samples": 22},
]
stats = C.finish(NAME, VIEWS, render_kwargs=dict(ground_color=(0.31, 0.39, 0.49), sun_color=(1.0, 0.83, 0.69),
                                                sun_energy=3.6, sky=(0.24, 0.37, 0.60), exposure=0.20, ground_z=-0.06, ground_size=300))
# append integration metadata (sconce mounting points, nominal radius/bank arc)
p = Path(B.SOURCES) / f"{NAME}_stats.json"
data = json.loads(p.read_text(encoding="utf-8"))
data["integration"] = {
    "role": "curtain_wall_segment", "bank_radius_m": 104.0, "bank_segment_count": 60,
    "nominal_arc_width_m": round(2 * PI * 104.0 / 60.0, 3), "chord_pitch_at_r104_m": round(2 * 104.0 * math.sin(PI / 60.0), 3),
    "local_tangent_width_m": 11.04,
    "front_axis": "+Y", "lantern_sconce_mounts_local": SCONCES,
    "lantern_sconce_emissive": "amber sealed lanterns included; mounts are the lantern hang centres",
    "joint_note": "full-thickness end quoin caps reach X=+-5.52 (11.04 m wide), overlapping the 10.887 m chord pitch of a 60-segment R=104 m ring by ~0.15 m; modules stay flat/tangent (6 degree turn per joint)",
}
p.write_text(json.dumps(data, indent=2), encoding="utf-8")
print("WALL_FINAL", {k: stats[k] for k in ("asset", "triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "size_xyz")}, flush=True)
