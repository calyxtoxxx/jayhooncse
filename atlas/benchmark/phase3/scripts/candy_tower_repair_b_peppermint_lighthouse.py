"""Phase3_CandyTowerB - Peppermint Lighthouse (Blender 5.3.1).

A fluted sugar-stone lighthouse: circular frosted plinth with chocolate quay
bollards and rope, tall tapering fluted shaft wrapped by sixteen helical
peppermint barber-pole ribs (integrated pilasters), a genuine exterior spiral
stair to a mid service gallery, a wide corbelled upper gallery, a glazed
twelve-post lantern room with a glowing Fresnel lens, and a ribbed candle-flame
dome with glowing flame finial and brass weathervane.  +Y is the front.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
import candy_tower_repair_common as C  # noqa: E402
from candy_tower_repair_common import PI, TAU  # noqa: E402

B = C.B
NAME = "Phase3_CandyTowerB"
ROOT = C.setup(NAME, seed=3308)

# ---------------------------------------------------------------------------
# Materials (17)
# ---------------------------------------------------------------------------
stone = C.pbr_j("ctB_sugar_stone", "frosting_cream", uv_tile=3.0, rough=0.44, normal_strength=0.8)
rose = C.pbr_j("ctB_frosting_rose", "frosting_rose", uv_tile=2.4, normal_strength=0.6)
mint = C.pbr_j("ctB_frosting_mint", "frosting_mint", uv_tile=2.4, normal_strength=0.6)
cocoa = C.pbr_j("ctB_cocoa", "cocoa_biscuit", uv_tile=2.6, normal_strength=1.0)
choco = C.pbr_j("ctB_chocolate", "chocolate_wood", uv_tile=2.0, normal_strength=0.9)
wafer = C.pbr_j("ctB_wafer", "wafer_biscuit", uv_tile=2.0, normal_strength=1.1)
pepper = C.pbr_j("ctB_peppermint_glaze", "peppermint", uv_tile=4.6, rough=0.24, normal_strength=0.9)
gold = C.flat("ctB_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctB_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
copper = C.flat("ctB_copper", (0.80, 0.40, 0.19), rough=0.27, metal=0.86)
glass_clear = C.flat("ctB_lantern_glass", (0.84, 0.95, 0.93), rough=0.06, alpha=0.26, double_sided=True,
                     emit_color=(1.0, 0.72, 0.40), emit_strength=0.25)
glass_lens = C.flat("ctB_fresnel_glow", (1.0, 0.76, 0.36), rough=0.12, emit_color=(1.0, 0.58, 0.18), emit_strength=3.8)
glass_flame = C.flat("ctB_flame_glow", (1.0, 0.70, 0.26), rough=0.15, emit_color=(1.0, 0.52, 0.16), emit_strength=4.6)
glass_warm = C.flat("ctB_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=2.5)
glass_dim = C.flat("ctB_window_dark", (0.07, 0.03, 0.04), rough=0.18, metal=0.25)
cherry = C.flat("ctB_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
porcelain = C.flat("ctB_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)
sugar_white = C.flat("ctB_sugar_white", (0.95, 0.92, 0.86), rough=0.36)
FLAKES = 16
TWIST = 0.52


# ---------------------------------------------------------------------------
# 1. Frosted circular plinth, piped kisses and chocolate bollards with rope
# ---------------------------------------------------------------------------
C.set_collection("B01_Plinth")
tiers = [(8.80, 0.0, 0.64, stone, lambda a, j, z: 1.0 + 0.012 * math.cos(28 * a)),
         (8.06, 0.64, 1.42, mint, lambda a, j, z: 1.0 + 0.018 * math.cos(32 * a)),
         (7.32, 1.42, 2.24, rose, lambda a, j, z: 1.0 + 0.020 * math.cos(40 * a))]
for i, (R, z0, z1, mat, rf) in enumerate(tiers):
    prof = [(0.0, z0), (R - 0.05, z0), (R, z0 + 0.12), (R + 0.02, z1 - 0.16), (R - 0.04, z1), (0.0, z1)]
    B.lathe(f"plinth_tier_{i}", prof, 72, mat, smooth=False, radial_fn=rf)
    C.torus(f"plinth_rope_{i}", (0, 0, z1 - 0.16), R + 0.035, 0.10 if i else 0.12, choco if i == 0 else sugar_white,
            segments=64, sides=6)
for k in range(24):
    a = TAU * k / 24
    C.dollop(f"plinth_kiss_{k}", (7.06 * math.cos(a), 7.06 * math.sin(a), 2.23), 0.26,
             [rose, sugar_white, mint][k % 3], seg=8)
# quay bollards around the front half, linked by chocolate ropes
bollards = []
for k in range(9):
    a = math.radians(-38 + k * 26)
    if abs(a - PI / 2) < 0.24:
        continue
    r = 7.68
    x, y = r * math.cos(a) * 1.005, r * math.sin(a) * 1.005
    B.lathe(f"bollard_{k}", [(0.30, 1.42), (0.34, 1.50), (0.26, 1.64), (0.22, 1.86), (0.26, 2.04), (0.34, 2.18), (0.34, 2.32), (0.20, 2.44), (0.0, 2.48)],
            14, choco, center=(x, y, 0), smooth=True)
    C.bead(f"bollard_cap_{k}", (x, y, 2.50), 0.16, gold, seg=10, rings=6)
    bollards.append((x, y))
for k in range(len(bollards) - 1):
    (x0, y0), (x1, y1) = bollards[k], bollards[k + 1]
    pts = []
    for i in range(9):
        t = i / 8
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 2.18 - 0.42 * math.sin(PI * t)))
    B.tube(f"quay_rope_{k}", pts, 0.075, 6, cocoa, smooth=True)
# front stoop on the rose terrace
for i, (cy, w, ztop) in enumerate([(7.08, 3.4, 2.24), (7.72, 3.8, 1.86)]):
    B.box(f"stoop_{i}", (0, cy, ztop - 0.19), (w, 0.72, 0.38), sugar_white if i == 0 else wafer, bevel=0.06, segments=1)
    B.box(f"stoop_nose_{i}", (0, cy + 0.36, ztop - 0.03), (w + 0.06, 0.12, 0.10), rose, bevel=0.035, segments=1)


# ---------------------------------------------------------------------------
# 2. Fluted tapering shaft + integrated peppermint rib pilasters
# ---------------------------------------------------------------------------
C.set_collection("B02_Shaft")
Z0, Z1 = 2.20, 50.0


def r_shaft(z):
    t = max(0.0, min(1.0, (z - Z0) / (Z1 - Z0)))
    return 6.14 - 2.60 * t + 0.11 * math.sin(PI * t)


def flute(a, z):
    return 1.0 + 0.050 * math.cos(FLAKES * a + TWIST * z)


def flute_ridge(a, z):
    return 1.0 + 0.050 * math.cos(FLAKES * a + TWIST * z)


prof = [(0.0, Z0 - 0.10)]
for i in range(26):
    z = Z0 + (Z1 - Z0) * i / 25
    prof.append((r_shaft(z), z))
prof.append((0.0, Z1))
B.lathe("sugar_shaft", prof, 64, stone, smooth=True, radial_fn=lambda a, j, z: flute(a, z))
# ruffle foot and collar
B.lathe("shaft_foot_ruffle", [(r_shaft(2.2) - 0.12, 2.20), (r_shaft(2.3) + 0.26, 2.30), (r_shaft(2.6) + 0.32, 2.55),
                              (r_shaft(2.9) + 0.25, 2.82), (r_shaft(3.25) + 0.32, 3.05), (r_shaft(3.4) + 0.22, 3.32), (r_shaft(3.55) - 0.05, 3.48)],
        72, rose, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.050 * math.cos(24 * a))
C.torus("shaft_foot_rope", (0, 0, 3.50), r_shaft(3.5) + 0.03, 0.17, sugar_white, segments=64, sides=8)
C.torus("shaft_foot_gold", (0, 0, 3.72), r_shaft(3.72) + 0.02, 0.065, gold, segments=64, sides=6)
# sixteen helical peppermint ribs (pilasters following the flutes)
for k in range(FLAKES):
    pts, rads = [], []
    npts = 20
    for i in range(npts):
        t = i / (npts - 1)
        z = 3.45 + (Z1 - 2.2) * t
        a = (TAU * k - TWIST * z) / FLAKES
        rr = r_shaft(z) * (1.0 + 0.050) + 0.17
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
        rads.append(0.27 - 0.10 * t + 0.025 * math.sin(PI * t))
    B.tube(f"peppermint_rib_{k}", pts, rads, 7, pepper, smooth=True)
    # gilded rib foot and top capital
    a0 = (TAU * k - TWIST * 3.6) / FLAKES
    r0 = r_shaft(3.5) * 1.05 + 0.18
    B.lathe(f"rib_foot_{k}", [(0.30, 0.0), (0.40, 0.10), (0.38, 0.34), (0.30, 0.46), (0.24, 0.52)], 10, gold,
            center=(math.cos(a0) * r0, math.sin(a0) * r0, 3.22), smooth=True)
    a1 = (TAU * k - TWIST * 48.6) / FLAKES
    r1 = r_shaft(48.6) * 1.05 + 0.16
    B.lathe(f"rib_capital_{k}", [(0.22, 0.0), (0.29, 0.08), (0.30, 0.24), (0.40, 0.34), (0.36, 0.46), (0.0, 0.50)], 10, gold,
            center=(math.cos(a1) * r1, math.sin(a1) * r1, 48.55), smooth=True)
# three frosting stringcourses with piped ropes and alternating sugar pearls
for i, (zc, band_mat, pearl_mat) in enumerate([(14.4, rose, sugar_white), (27.3, mint, gold), (39.9, cocoa, rose)]):
    r = r_shaft(zc)
    prof_b = [(r - 0.22, zc - 0.60), (r + 0.16, zc - 0.52), (r + 0.30, zc - 0.32), (r + 0.24, zc - 0.08),
              (r + 0.40, zc + 0.10), (r + 0.46, zc + 0.36), (r + 0.30, zc + 0.54), (r - 0.12, zc + 0.62)]
    B.lathe(f"shaft_stringcourse_{i}", prof_b, 64, band_mat, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(16 * a + 0.4 * j))
    C.torus(f"stringcourse_rope_{i}", (0, 0, zc + 0.08), r + 0.50, 0.125, sugar_white if i != 2 else rose, segments=64, sides=6)
    for d in range(16):
        a = TAU * d / 16 + 0.13
        C.bead(f"stringcourse_pearl_{i}_{d}", (math.cos(a) * (r + 0.46), math.sin(a) * (r + 0.46), zc + 0.52), 0.155,
               pearl_mat if d % 2 else sugar_white, (1, 1, 0.9), seg=9, rings=5)


# ---------------------------------------------------------------------------
# 3. Recessed windows set in the flute valleys
# ---------------------------------------------------------------------------
C.set_collection("B03_Windows")


def valley_angle(k, z):
    return (TAU * k + PI - TWIST * z) / FLAKES


WINDOW_TIERS = [(7.35, [1, 3, 5, 7, 9, 11, 13, 15], 0.90, 2.0, 0.16),
                (19.7, [0, 2, 4, 6, 8, 10, 12, 14], 0.88, 1.95, 0.22),
                (33.1, [1, 4, 7, 10, 13], 0.86, 1.9, 0.35),
                (44.6, [0, 3, 6, 9, 12, 15], 0.84, 1.85, 0.30)]
for ti, (zc, ks, w, h, embed) in enumerate(WINDOW_TIERS):
    for k in ks:
        a = valley_angle(k, zc)
        rr = r_shaft(zc)
        px, py = math.cos(a) * rr, math.sin(a) * rr
        C.opening(f"shaft_window_{ti}_{k}", px, py, zc - h / 2, a, w, h, cocoa, glass_mat=glass_warm, kind="arch",
                  border=0.145, depth=0.24, mull_mat=choco, bars_v=1, bars_h=0, sill_mat=porcelain,
                  keystone_mat=gold, arc_n=5, frame_bevel=0.0, embed=embed)


# ---------------------------------------------------------------------------
# 4. Ground portal with peppermint columns and a small tiled gable hood
# ---------------------------------------------------------------------------
C.set_collection("B04_Portal")
DOOR_Z = 2.24
DOOR_R = r_shaft(DOOR_Z)
portal = C.opening("lighthouse_portal", 0.0, DOOR_R, DOOR_Z, PI / 2, 2.25, 4.55, mint, glass_mat=choco, kind="arch",
                   border=0.34, depth=0.52, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=porcelain, keystone_mat=gold,
                   frame_bevel=0.055, arc_n=12, mull_size=0.115, glass_off=0.03, glass_thick=0.20, embed=0.22)
for sx in (-0.55, 0.55):
    for zc, hh in ((3.3, 1.1), (4.75, 1.3)):
        B.box(f"lighthouse_door_panel_{sx}_{zc}", (sx, DOOR_R + 0.30 + 0.14, zc), (0.78, 0.10, hh), cocoa, bevel=0.05, segments=1)
        B.box(f"lighthouse_door_inlay_{sx}_{zc}", (sx, DOOR_R + 0.30 + 0.19, zc), (0.50, 0.06, hh * 0.66), rose, bevel=0.035, segments=1)
for sx in (-0.17, 0.17):
    C.torus(f"lighthouse_handle_{sx}", (sx, DOOR_R + 0.30 + 0.31, 4.0), 0.17, 0.047, gold, segments=18, sides=8, axis="Y")
    C.bead(f"lighthouse_boss_{sx}", (sx, DOOR_R + 0.30 + 0.28, 4.18), 0.085, gold, seg=10, rings=6)
# porch columns (peppermint barber poles) on the lower mint terrace
for sx in (-1.78, 1.78):
    cy = 7.46
    c = B.tube(f"porch_column_{sx}", [(sx, cy, 1.50), (sx, cy, 3.0), (sx, cy, 5.4), (sx, cy, 7.28)], 0.24, 8, pepper, smooth=True)
    B.lathe(f"porch_col_base_{sx}", [(0.38, 0.0), (0.42, 0.12), (0.36, 0.26), (0.30, 0.40), (0.27, 0.62)], 16, gold,
            center=(sx, cy, 1.44), smooth=True)
    B.lathe(f"porch_col_cap_{sx}", [(0.28, 0.0), (0.34, 0.12), (0.32, 0.24), (0.46, 0.34), (0.50, 0.42), (0.0, 0.46)], 16, gold,
            center=(sx, cy, 7.12), smooth=True)
    C.bead(f"porch_col_bead_{sx}", (sx, cy, 7.66), 0.17, porcelain, seg=10, rings=6)
# gable hood: slightly crooked ridge from shaft to beyond the columns
Y_BACK, Y_FRONT = 5.95, 8.42
Z_EAVE, Z_RIDGE_BACK, Z_RIDGE_FRONT = 7.15, 8.92, 8.44
for s in (-1, 1):
    # uv-slope: u along Y from back to front, v up the slope from eave to ridge
    along = (0.0, Y_FRONT - Y_BACK + 0.38, 0.0)
    up = (-s * 2.55, 0.0, 1.46)
    O_s = (s * 2.55, Y_BACK - 0.38, Z_EAVE)
    upv = C.Vector((s * -2.55, 0.0, 1.62))
    nrm = upv.cross(C.Vector(along)).normalized()
    fld = C.slope_field(O_s, along, up, nrm)
    C.tiled_field(f"porch_roof_tiles_{s}", fld, rows=4, cols=5, mat=[rose, sugar_white], lift=0.065, thick=0.08,
                  scallop=0.52, stagger=False, wrap=False, v0=0.06, v1=0.95, nu=4)
    # eave bargeboard along Y
    B.beam(f"porch_slope_rake_{s}", O_s, (O_s[0], O_s[1] + along[1], O_s[2] + 0.02), 0.20, 0.22, cocoa, up=nrm, bevel=0.045)
# front gable triangle (in XZ plane) with a little sugar rose
gable = [(-2.48, Z_EAVE - 0.02), (2.48, Z_EAVE - 0.02), (2.48, Z_EAVE + 0.12), (0.0, Z_RIDGE_FRONT + 0.16), (-2.48, Z_EAVE + 0.12)]
B.extrude_poly("porch_gable_rose", gable, 0.26, rose, origin=(0.0, Y_FRONT - 0.05, 0.0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.05)
C.star_plate("porch_gable_star", (0.0, Y_FRONT + 0.10, Z_EAVE + 0.62), (1, 0, 0), (0, 0, 1), (0, 1, 0), 6, 0.44, 0.20, 0.10, gold, rot=PI / 6, bevel=0.025)
C.bead("porch_ridge_orb", (0.0, Y_FRONT + 0.06, Z_RIDGE_FRONT + 0.34), 0.23, gold, seg=12, rings=8)
# gilded anchor emblem under the gable (far lighter than extruded lettering)
B.beam("porch_anchor_shank", (0.0, Y_FRONT + 0.16, Z_EAVE + 0.12), (0.0, Y_FRONT + 0.16, Z_EAVE + 0.62), 0.10, 0.10, gold, up=(0, 1, 0), bevel=0.025)
C.torus("porch_anchor_ring", (0, Y_FRONT + 0.16, Z_EAVE + 0.68), 0.11, 0.04, gold, segments=14, sides=6, axis="Y")
B.beam("porch_anchor_arms", (-0.27, Y_FRONT + 0.16, Z_EAVE + 0.34), (0.27, Y_FRONT + 0.16, Z_EAVE + 0.34), 0.11, 0.10, gold, up=(0, 1, 0), bevel=0.025)


# ---------------------------------------------------------------------------
# 5. Exterior spiral stair to the service gallery, supports and balustrade
# ---------------------------------------------------------------------------
C.set_collection("B05_SpiralStair")
C.spiral_stair("spiral_stair", r_shaft, 9.6, 28.7, 28, phase=-0.42, width=1.32, mats={"choco": choco},
               tread_mat=cherry, rail_mat=brass, bal_mat=sugar_white, turns=1.18, rail_h=1.05, thick=0.16)
# start landing platform with scroll brackets
sa, sz = -0.42, 9.6
sx0, sy0 = math.cos(sa) * (r_shaft(sz) + 0.86), math.sin(sa) * (r_shaft(sz) + 0.86)
B.box("stair_landing", (sx0, sy0, sz - 0.10), (1.85, 1.95, 0.22), wafer, rot=(0, 0, sa), bevel=0.05, segments=1)
for s in (-1, 1):
    px, py = sx0 - math.sin(sa) * s * 0.78, sy0 + math.cos(sa) * s * 0.78
    C.rope(f"stair_landing_scroll_{s}", [(px, py, sz - 0.22), (px * 0.90, py * 0.90, sz - 0.78), (px * 0.80, py * 0.80, sz - 1.25),
                                         (px * 0.72, py * 0.72, sz - 1.02), (px * 0.74, py * 0.74, sz - 0.72), (px * 0.80, py * 0.80, sz - 0.66)],
           0.13, choco, sides=6)
# service gallery at stair head
C.balcony("service_gallery", 29.65, 4.10, 5.62, rose, choco, sugar_white, n=20, rail_h=1.12, seg=40, rail_r=0.085, center=(0, 0), underside_mat=sugar_white)
# little round-topped landing doorway on the shaft just above the stair head
DA = sa + TAU * 1.18
dr = r_shaft(30.7)
C.opening("stairhead_door", math.cos(DA) * dr, math.sin(DA) * dr, 30.25, DA, 0.95, 1.95, porcelain, glass_mat=glass_warm,
          kind="arch", border=0.15, depth=0.26, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=gold, keystone_mat=gold, arc_n=6, embed=0.25)


# ---------------------------------------------------------------------------
# 6. Wide corbelled upper gallery with brackets and turned balustrade
# ---------------------------------------------------------------------------
C.set_collection("B06_Gallery")
GZ = 49.45
C.balcony("upper_gallery", GZ, 3.30, 6.80, wafer, choco, sugar_white, n=30, rail_h=1.38, seg=48, rail_r=0.095,
          post_every=5, post_r=0.15, center=(0, 0), underside_mat=rose)
# sixteen chunky chocolate scroll brackets under the deck
for k in range(16):
    a = TAU * k / 16 + 0.12
    ca, sa_ = math.cos(a), math.sin(a)
    pts = []
    for i in range(8):
        t = i / 7
        rr = r_shaft(45.6 + 3.3 * t) + 0.10 + (6.55 - r_shaft(45.6) - 0.10) * (t ** 1.45)
        zz = 45.55 + 3.25 * (t ** 0.78)
        pts.append((ca * rr, sa_ * rr, zz))
    B.tube(f"gallery_bracket_{k}", pts, [0.22 - 0.07 * i / 7 for i in range(8)], 6, choco, smooth=True)
    C.bead(f"gallery_bracket_curl_{k}", (ca * (r_shaft(45.6) + 0.14), sa_ * (r_shaft(45.6) + 0.14), 45.42), 0.30, gold, seg=10, rings=6)
# gilded dentils and sugar pearls below the gallery deck
for k in range(32):
    a = TAU * k / 32
    rr = 5.92
    C.bead(f"gallery_pearl_{k}", (math.cos(a) * rr, math.sin(a) * rr, GZ - 0.36), 0.19, [rose, sugar_white, mint][k % 3], (1, 1, 0.9), seg=10, rings=6)


# ---------------------------------------------------------------------------
# 7. Glazed twelve-post lantern room with emissive Fresnel lens
# ---------------------------------------------------------------------------
C.set_collection("B07_Lantern")
LZ0, LZ1 = 50.05, 58.35
# lantern floor drum and moulded sill
B.lathe("lantern_floor", [(0.0, 49.7), (3.25, 49.7), (3.58, 49.86), (3.62, 50.22), (3.42, 50.50), (2.95, 50.62), (0.0, 50.62)],
        48, porcelain, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.028 * math.cos(16 * a))
C.torus("lantern_floor_rope", (0, 0, 50.12), 3.64, 0.12, gold, segments=56, sides=6)
# glowing Fresnel lens inside the lantern
lens_prof = [(0.0, 50.60), (0.95, 50.62), (1.30, 50.95), (1.55, 51.45), (1.72, 52.2), (1.88, 53.3), (1.94, 54.35), (1.82, 55.35),
             (1.56, 56.3), (1.24, 57.1), (0.86, 57.72), (0.48, 58.12), (0.0, 58.32)]
B.lathe("fresnel_lens", lens_prof, 40, glass_lens, smooth=True)
for i, (zz, rr) in enumerate([(51.35, 1.55), (52.35, 1.78), (53.35, 1.92), (54.35, 1.96), (55.35, 1.86), (56.3, 1.62), (57.15, 1.26), (57.75, 0.86)]):
    C.torus(f"fresnel_ring_{i}", (0, 0, zz), rr + 0.05, 0.095, gold if i % 2 == 0 else glass_lens, segments=40, sides=6)
B.tube("fresnel_spindle", [(0, 0, 50.55), (0, 0, 54.4), (0, 0, 58.3)], [0.20, 0.15, 0.12], 10, brass, smooth=True)
C.bead("fresnel_candle", (0, 0, 54.55), 0.74, glass_flame, (1, 1, 1.25), seg=18, rings=11)
# outer clear glazing envelope (between the twelve posts)
B.lathe("lantern_glazing", [(2.96, 50.55), (2.96, 58.18)], 48, glass_clear, smooth=True)
# twelve peppermint barber-pole posts, gilt bases, capitals and rings
for k in range(12):
    a = TAU * k / 12 + PI / 12
    px, py = math.cos(a) * 3.00, math.sin(a) * 3.00
    B.tube(f"lantern_post_{k}", [(px, py, 50.52), (px, py, 53.1), (px, py, 55.6), (px, py, 58.22)], [0.235, 0.225, 0.215, 0.205], 10, pepper, smooth=True)
    B.lathe(f"lantern_post_base_{k}", [(0.35, 0.0), (0.37, 0.12), (0.30, 0.26), (0.27, 0.42), (0.24, 0.62)], 12, gold, center=(px, py, 50.54), smooth=True)
    B.lathe(f"lantern_post_cap_{k}", [(0.22, 0.0), (0.28, 0.10), (0.26, 0.22), (0.39, 0.32), (0.43, 0.42), (0.0, 0.46)], 12, gold, center=(px, py, 57.90), smooth=True)
for i, (zz, rr, minor) in enumerate([(50.62, 3.0, 0.11), (53.05, 3.0, 0.075), (55.55, 3.0, 0.075), (58.02, 3.0, 0.11)]):
    C.torus(f"lantern_ring_{i}", (0, 0, zz), rr, minor, brass if i in (1, 2) else gold, segments=48, sides=6)
# lantern entablature and dome curb
B.lathe("lantern_entablature", [(2.62, 58.18), (3.18, 58.26), (3.44, 58.44), (3.50, 58.66), (3.28, 58.84), (2.80, 58.96), (0.0, 58.96)],
        56, rose, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.026 * math.cos(24 * a))
C.torus("lantern_entablature_rope", (0, 0, 58.58), 3.52, 0.14, sugar_white, segments=64, sides=6)
C.torus("lantern_entablature_gold", (0, 0, 58.32), 3.34, 0.075, gold, segments=64, sides=6)
for k in range(24):
    a = TAU * k / 24 + 0.06
    C.bead(f"lantern_entablature_pearl_{k}", (math.cos(a) * 3.22, math.sin(a) * 3.22, 58.86), 0.15, [rose, sugar_white, mint][k % 3], (1, 1, 0.9), seg=9, rings=5)


# ---------------------------------------------------------------------------
# 8. Ribbed candle-flame dome and glowing flame finial
# ---------------------------------------------------------------------------
C.set_collection("B08_Dome")
DZ0, DZ1 = 58.86, 67.95


def dome_r(t):
    return 3.04 * ((1.0 - t) ** 0.82) * (1.0 + 0.36 * (math.sin(PI * min(1.0, t)) ** 1.2))


def dome_z(t):
    return DZ0 + (DZ1 - DZ0) * t


def dome_radial(a, j, z):
    return 1.0 + 0.050 * math.cos(12 * a)


dprof = [(0.0, DZ0 - 0.05)]
for i in range(25):
    t = i / 24
    dprof.append((dome_r(t), dome_z(t)))
dprof.append((0.0, DZ1 + 0.03))
B.lathe("flame_dome", dprof, 72, stone, smooth=True, radial_fn=dome_radial,
        start_angle=PI / 12)
# piped mint scallops around the dome curb
for k in range(24):
    a = TAU * k / 24
    C.dollop(f"dome_curb_scallop_{k}", (math.cos(a) * 3.08, math.sin(a) * 3.08, DZ0 - 0.03), 0.27, mint if k % 2 else sugar_white, seg=8)
C.torus("dome_curb_rope", (0, 0, DZ0 + 0.12), 3.13, 0.155, mint, segments=64, sides=7)
# twelve gilded ribs following the flame profile
for k in range(12):
    a = TAU * k / 12 + PI / 12
    pts, rads = [], []
    for i in range(14):
        t = 0.025 + 0.935 * i / 13
        rr = dome_r(t) * 1.05 + 0.07
        pts.append((math.cos(a) * rr, math.sin(a) * rr, dome_z(t)))
        rads.append(0.155 - 0.095 * (i / 13) + 0.02 * math.sin(PI * i / 13))
    B.tube(f"dome_rib_{k}", pts, rads, 6, gold, smooth=True)
    C.bead(f"dome_rib_foot_{k}", (math.cos(a) * (dome_r(0.02) * 1.05 + 0.09), math.sin(a) * (dome_r(0.02) * 1.05 + 0.09), DZ0 + 0.24), 0.22, gold, seg=10, rings=6)
# horizontal sugar bands on the dome
for i, t in enumerate((0.18, 0.40, 0.62)):
    C.torus(f"dome_band_{i}", (0, 0, dome_z(t)), dome_r(t) * 1.05 + 0.03, 0.085, rose if i == 0 else mint, segments=56, sides=6, axis="Z")
# crown and glowing flame finial
B.lathe("flame_collar", [(0.34, DZ1 - 0.10), (0.52, DZ1 + 0.05), (0.55, DZ1 + 0.26), (0.40, DZ1 + 0.38), (0.30, DZ1 + 0.46)], 22, gold, smooth=True)
B.lathe("flame_finial", [(0.30, DZ1 + 0.38), (0.46, DZ1 + 0.86), (0.52, DZ1 + 1.40), (0.42, DZ1 + 2.05), (0.25, DZ1 + 2.66),
                         (0.13, DZ1 + 3.18), (0.045, DZ1 + 3.62), (0.0, DZ1 + 3.90)], 24, glass_flame, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.10 * math.cos(4 * a + 2.2 * (z - DZ1)))
C.torus("flame_finial_ring", (0, 0, DZ1 + 0.62), 0.39, 0.075, gold, segments=24, sides=6)
# brass weathervane rod and gilded fish / star on top
B.tube("vane_rod", [(0, 0, DZ1 + 3.72), (0, 0, DZ1 + 4.45), (0, 0, DZ1 + 5.25)], [0.085, 0.065, 0.04], 8, brass, smooth=True)
C.bead("vane_boss", (0, 0, DZ1 + 4.28), 0.21, gold, seg=14, rings=9)
C.star_plate("vane_star", (0, 0.02, DZ1 + 4.28), (1, 0, 0), (0, 0, 1), (0, 1, 0), 4, 0.98, 0.30, 0.11, gold, rot=PI / 4, bevel=0.03)
fish = [(-1.55, 0.0), (-0.72, 0.34), (0.32, 0.26), (0.82, 0.06), (1.46, 0.42), (1.30, 0.0), (1.46, -0.42), (0.82, -0.06), (0.32, -0.26), (-0.72, -0.34)]
B.extrude_poly("vane_sugar_fish", fish, 0.12, brass, origin=(0, -0.10, DZ1 + 4.30), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.03)
C.bead("vane_top_orb", (0, 0, DZ1 + 5.30), 0.14, gold, seg=12, rings=8)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("B_Export")
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (62.0, 101.0, 33.0), "target": (0.0, 0.0, 36.8), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.20, 0.26, 0.30), sky=(0.38, 0.43, 0.60), sun_energy=3.6, exposure=0.10, sun_color=(1.0, 0.84, 0.70)))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
