"""Phase3_CandyTowerF - Soda Bottle Gables (Blender 5.3.1).

A whimsical soda-fountain civic hall: two gabled frosted wings (rose and mint)
with steep modelled scallop-tile roofs, crooked wafer chimneys, round gable
oculi and inset arched windows flank a central green soda-bottle tower.  The
bottle has a cream label with raised gold FIZZ lettering, a shoulder and neck
carrying an exposed brass gear-train, two large gear-backed clock dials (front
and right), two balustraded galleries, a crimped copper crown-cap cornice and a
tilted clear-glass soda bottle with emerald pop, striped label and bendy straw
as the finial.  A gabled, tiled, columned porch shelters the arched front door.
+Y is the front.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import bpy  # noqa: E402
from mathutils import Euler  # noqa: E402
import candy_tower_repair_common as C  # noqa: E402
from candy_tower_repair_common import PI, TAU, Vector  # noqa: E402

B = C.B
NAME = "Phase3_CandyTowerF"
ROOT = C.setup(NAME, seed=3312)

# ---------------------------------------------------------------------------
# Materials (17)
# ---------------------------------------------------------------------------
wafer = C.pbr_j("ctF_wafer", "wafer_biscuit", uv_tile=2.8, normal_strength=1.1)
cocoa = C.pbr_j("ctF_cocoa", "cocoa_biscuit", uv_tile=2.4, normal_strength=1.0)
choco = C.pbr_j("ctF_chocolate", "chocolate_wood", uv_tile=2.0, normal_strength=0.9)
cream = C.pbr_j("ctF_frosting_cream", "frosting_cream", uv_tile=2.6, normal_strength=0.65)
rose = C.pbr_j("ctF_frosting_rose", "frosting_rose", uv_tile=2.4, normal_strength=0.6)
mint = C.pbr_j("ctF_frosting_mint", "frosting_mint", uv_tile=2.4, normal_strength=0.6)
lilac = C.pbr_j("ctF_frosting_lilac", "frosting_lilac", uv_tile=2.4, normal_strength=0.6)
soda = C.flat("ctF_soda_bottle_emerald", (0.06, 0.44, 0.31), rough=0.10, coat=0.9)
soda_pop = C.flat("ctF_soda_pop", (0.10, 0.62, 0.36), rough=0.12, coat=0.8, emit_color=(0.10, 0.55, 0.30), emit_strength=0.35)
soda_clear = C.flat("ctF_bottle_glass_clear", (0.74, 0.95, 0.88), rough=0.05, alpha=0.30, double_sided=True)
soda_hi = C.flat("ctF_soda_lip_glaze", (0.30, 0.76, 0.58), rough=0.12, coat=0.85)
copper = C.flat("ctF_copper_cap", (0.82, 0.42, 0.24), rough=0.28, metal=0.85)
gold = C.flat("ctF_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctF_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
glass_warm = C.flat("ctF_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=2.6)
glass_rose = C.flat("ctF_window_rose", (1.0, 0.44, 0.56), rough=0.14, emit_color=(1.0, 0.24, 0.36), emit_strength=2.2)
cherry = C.flat("ctF_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
porcelain = C.flat("ctF_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)

# ---------------------------------------------------------------------------
# 1. Round stepped patisserie plinth
# ---------------------------------------------------------------------------
C.set_collection("F01_Plinth")
for i, (R, z0, z1, mat, rope) in enumerate([(8.80, 0.0, 0.62, cream, choco), (8.08, 0.62, 1.38, rose, gold), (7.42, 1.38, 2.08, mint, cream)]):
    B.lathe(f"plinth_tier_{i}", [(0.0, z0), (R - 0.05, z0), (R, z0 + 0.12), (R + 0.02, z1 - 0.16), (R - 0.05, z1), (0.0, z1)],
            72, mat, smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.018 * math.cos(36 * a))
    C.torus(f"plinth_rope_{i}", (0, 0, z1 - 0.15), R + 0.035, 0.115, rope, segments=64, sides=6)
for k in range(20):
    a = TAU * k / 20
    if abs(a - PI / 2) < 0.42 and k in (5,):
        continue
    C.dollop(f"plinth_kiss_{k}", (7.16 * math.cos(a), 7.16 * math.sin(a), 2.07), 0.26, [lilac, cream, rose][k % 3], seg=6)

# ---------------------------------------------------------------------------
# 2. Central soda-bottle tower: frosted body, emerald shoulder, neck and lip
# ---------------------------------------------------------------------------
C.set_collection("F02_BottleTower")
LOWER = [(1.96, 3.30), (2.15, 3.58), (2.6, 3.72), (4.0, 3.76), (9.0, 3.75), (15.0, 3.72), (19.5, 3.65), (22.4, 3.50)]
B.lathe("bottle_lower_body", [(r, z) for z, r in LOWER], 72, mint, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.020 * math.cos(24 * a) + 0.006 * math.cos(48 * a))
UPPER = [(3.52, 22.3), (3.36, 23.6), (3.05, 25.0), (2.70, 26.6), (2.42, 28.2), (2.28, 29.6), (2.24, 31.2), (2.24, 35.5),
         (2.23, 40.0), (2.23, 41.8), (2.30, 43.2), (2.52, 44.4), (2.84, 45.1), (2.90, 45.8), (2.88, 46.4), (2.72, 46.85), (2.54, 47.0)]
B.lathe("bottle_upper_emerald", UPPER, 72, soda, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.012 * math.cos(24 * a))
# decorative gold / rose bands on shoulder and neck
for i, (zz, rr, minor, mat) in enumerate([(22.55, 3.56, 0.15, gold), (24.9, 3.12, 0.11, rose), (27.5, 2.66, 0.095, gold),
                                           (31.3, 2.27, 0.095, gold), (42.6, 2.27, 0.11, rose), (45.15, 2.89, 0.12, gold)]):
    C.torus(f"bottle_band_{i}", (0, 0, zz), rr, minor, mat, segments=56, sides=6)
# cream soda label wrapped around the body with raised gold pinstripes
lab = [(3.62, 13.90), (3.79, 14.12), (3.81, 14.40), (3.81, 19.00), (3.77, 19.22), (3.60, 19.42)]
B.lathe("bottle_label", lab, 72, cream, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.008 * math.cos(24 * a))
C.torus("label_rope_top", (0, 0, 19.05), 3.82, 0.105, gold, segments=64, sides=6)
C.torus("label_rope_bottom", (0, 0, 14.18), 3.82, 0.105, gold, segments=64, sides=6)
C.torus("label_pin_mid", (0, 0, 15.33), 3.825, 0.045, rose, segments=64, sides=5)
C.torus("label_pin_mid2", (0, 0, 17.95), 3.825, 0.045, rose, segments=64, sides=5)

# raised geometric "FIZZ" lettering on the label (beams, no fonts)
LY = 3.86
LH, LW, LG = 1.86, 0.80, 0.155


def letter_beam(tag, p1, p2):
    B.beam(tag, (p1[0], LY, 16.66 + p1[1]), (p2[0], LY, 16.66 + p2[1]), LG, 0.15, gold, up=(0, 1, 0), bevel=0.04)


# F at x -2.45..-1.40
fx = -2.04
letter_beam("fizz_F_stem", (fx, -LH / 2), (fx, LH / 2))
letter_beam("fizz_F_top", (fx, LH / 2), (fx + LW, LH / 2))
letter_beam("fizz_F_mid", (fx, 0.10), (fx + LW * 0.78, 0.10))
# I at x -0.85
ix = -0.64
letter_beam("fizz_I_stem", (ix, -LH / 2), (ix, LH / 2))
letter_beam("fizz_I_top", (ix - 0.26, LH / 2), (ix + 0.26, LH / 2))
letter_beam("fizz_I_bottom", (ix - 0.26, -LH / 2), (ix + 0.26, -LH / 2))
# Z at x 0.05..1.10
zx = -0.04
letter_beam("fizz_Z1_top", (zx, LH / 2), (zx + LW, LH / 2))
letter_beam("fizz_Z1_diag", (zx + LW, LH / 2), (zx, -LH / 2))
letter_beam("fizz_Z1_bottom", (zx, -LH / 2), (zx + LW, -LH / 2))
# Z at x 1.50..2.55
zx = 1.04
letter_beam("fizz_Z2_top", (zx, LH / 2), (zx + LW, LH / 2))
letter_beam("fizz_Z2_diag", (zx + LW, LH / 2), (zx, -LH / 2))
letter_beam("fizz_Z2_bottom", (zx, -LH / 2), (zx + LW, -LH / 2))
for k, (bx, bz, ang) in enumerate([(-1.86, 14.62, -0.50), (1.86, 14.62, 0.50), (-1.86, 18.65, -0.50), (1.86, 18.65, 0.50)]):
    rr = 3.81
    px, py = math.sin(ang) * rr, math.cos(ang) * rr
    C.star_plate(f"fizz_star_plate_{k}", (px, py + 0.03, bz), (-math.cos(ang), math.sin(ang), 0), (0, 0, 1), (math.sin(ang), math.cos(ang), 0),
                 5, 0.25, 0.105, 0.09, gold, rot=PI / 2, bevel=0.02)

# ---------------------------------------------------------------------------
# 3. Two gabled frosted wings with steep tiled roofs, chimneys and windows
# ---------------------------------------------------------------------------
WING_X = 4.95
WING_HW, WING_HD = 2.175, 3.50
WING_EAVE, WING_RIDGE = 13.40, 20.55


def wing(tag, xc, body, roof_mats, oculus_glass, chim_tilt):
    C.set_collection(f"F03_Wing_{tag}")
    # main box, base course, quoins, stringcourse, cornice
    B.box(f"wing_{tag}_body", (xc, 0, 7.70), (WING_HW * 2, WING_HD * 2, 11.45), body, bevel=0.16, segments=2)
    B.box(f"wing_{tag}_base", (xc, 0, 2.42), (WING_HW * 2 + 0.20, WING_HD * 2 + 0.20, 0.72), cocoa, bevel=0.10, segments=1)
    B.box(f"wing_{tag}_base_rope", (xc, 0, 2.85), (WING_HW * 2 + 0.26, WING_HD * 2 + 0.26, 0.16), cream, bevel=0.06, segments=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(f"wing_{tag}_quoin_{sx}_{sy}", (xc + sx * WING_HW, sy * WING_HD, 7.75), (0.44, 0.44, 11.25), cream, bevel=0.065, segments=1)
    # stringcourse at mid height
    B.box(f"wing_{tag}_string_front", (xc, WING_HD + 0.05, 8.55), (WING_HW * 2 + 0.30, 0.26, 0.36), gold if tag == "right" else porcelain, bevel=0.06, segments=1)
    B.box(f"wing_{tag}_string_back", (xc, -WING_HD - 0.05, 8.55), (WING_HW * 2 + 0.30, 0.26, 0.36), cocoa, bevel=0.06, segments=1)
    for sx in (-1, 1):
        B.box(f"wing_{tag}_string_side_{sx}", (xc + sx * (WING_HW + 0.05), 0, 8.55), (0.26, WING_HD * 2 + 0.30, 0.36), gold if tag == "right" else porcelain, bevel=0.06, segments=1)
    # eave cornice blocks
    B.box(f"wing_{tag}_cornice_front", (xc, WING_HD + 0.08, 13.24), (WING_HW * 2 + 0.42, 0.38, 0.44), cream, bevel=0.08, segments=1)
    B.box(f"wing_{tag}_cornice_back", (xc, -WING_HD - 0.08, 13.24), (WING_HW * 2 + 0.42, 0.38, 0.44), cream, bevel=0.08, segments=1)
    for sx in (-1, 1):
        B.box(f"wing_{tag}_cornice_side_{sx}", (xc + sx * (WING_HW + 0.08), 0, 13.24), (0.38, WING_HD * 2 + 0.42, 0.44), cocoa, bevel=0.08, segments=1)
    # gable triangles front and back
    apex = WING_RIDGE - 0.08
    tri = [(xc - WING_HW, 13.48), (xc + WING_HW, 13.48), (xc, apex)]
    for sy, yy in ((1, WING_HD), (-1, -WING_HD)):
        B.extrude_poly(f"wing_{tag}_gable_{sy}", tri, 0.32, body, origin=(0, yy, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055)
    # steep gable roof: ridge along Y, two tiled slopes
    eave_z = 13.16
    eave_off = WING_HW + 0.50
    ridge_z = WING_RIDGE + 0.10
    for s in (-1, 1):
        along = (0.0, WING_HD * 2 + 0.92, 0.0)
        up = (-s * eave_off, 0.0, ridge_z - eave_z)
        O_s = (xc + s * eave_off, -(WING_HD + 0.46), eave_z)
        nrm = Vector(along).cross(Vector(up)) * s
        nrm.normalize()
        fld = C.slope_field(O_s, along, up, nrm)
        C.tiled_field(f"wing_{tag}_tiles_{s}", fld, rows=7, cols=10, mat=roof_mats, lift=0.075, thick=0.11, scallop=0.56,
                      stagger=False, wrap=False, v0=0.085, v1=0.985, nu=5)
        # bargeboards on front and back gable rakes
        for yy in (WING_HD + 0.50, -(WING_HD + 0.50)):
            B.beam(f"wing_{tag}_barge_{s}_{yy:.1f}", (xc + s * eave_off, yy, eave_z - 0.02), (xc, yy, ridge_z),
                   0.24, 0.26, cream if tag == "right" else porcelain, up=nrm, bevel=0.05)
    C.rope(f"wing_{tag}_ridge", [(xc, -(WING_HD + 0.56), ridge_z + 0.10), (xc, WING_HD + 0.56, ridge_z + 0.10)], 0.19, gold, sides=8)
    for sy in (-1, 1):
        C.bead(f"wing_{tag}_ridge_bead_{sy}", (xc, sy * (WING_HD + 0.62), ridge_z + 0.16), 0.27, gold, seg=12, rings=8)
    # gable oculus (front) and rear round light
    C.opening(f"wing_{tag}_oculus_front", xc, WING_HD + 0.17, 13.44 + 0.45, PI / 2, 1.26, 1.26, cream, glass_mat=oculus_glass, kind="round",
              border=0.17, depth=0.24, mull_mat=choco, bars_v=1, bars_h=1, keystone_mat=gold, arc_n=6, frame_bevel=0.02, embed=0.08)
    C.opening(f"wing_{tag}_oculus_back", xc, -(WING_HD + 0.17), 13.44 + 0.45, -PI / 2, 1.05, 1.05, cocoa, glass_mat=glass_warm, kind="round",
              border=0.15, depth=0.22, mull_mat=choco, bars_v=1, bars_h=1, arc_n=5, frame_bevel=0.016, embed=0.08)
    # front facade windows: lower pair and upper pair
    for sx in (-1, 1):
        wx = xc + sx * 0.99
        C.opening(f"wing_{tag}_win_low_{sx}", wx, WING_HD, 4.65, PI / 2, 1.08, 2.75, porcelain, glass_mat=glass_warm, kind="arch",
                  border=0.155, depth=0.28, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=gold, keystone_mat=gold, arc_n=5, frame_bevel=0.0, embed=0.0)
        C.opening(f"wing_{tag}_win_high_{sx}", wx, WING_HD, 10.55, PI / 2, 1.04, 2.35, porcelain if tag == "right" else gold, glass_mat=glass_rose if tag == "left" else glass_warm,
                  kind="arch", border=0.15, depth=0.26, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=cream, keystone_mat=gold, arc_n=5, frame_bevel=0.0, embed=0.0)
    # outer side elevation windows (on x = xc + outer*... )
    outer = 1 if tag == "right" else -1
    sox = xc + outer * (WING_HW)
    sang = 0.0 if outer == 1 else PI
    for sy in (-1.62, 1.62):
        C.opening(f"wing_{tag}_win_side_low_{sy}", sox, sy, 4.75, sang, 1.0, 2.65, porcelain, glass_mat=glass_warm, kind="arch",
                  border=0.15, depth=0.26, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=gold, keystone_mat=gold, arc_n=5, frame_bevel=0.0)
    C.opening(f"wing_{tag}_win_side_high", sox, 0.0, 10.55, sang, 1.05, 2.35, gold if outer == -1 else porcelain, glass_mat=glass_rose if outer == -1 else glass_warm,
              kind="arch", border=0.15, depth=0.26, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=cream, keystone_mat=gold, arc_n=5, frame_bevel=0.0)
    # crooked wafer chimney rising out of the roof slope toward the rear
    cy = -1.75
    cxs = xc + outer * 1.22
    zr = eave_z + (ridge_z - eave_z) * (1.0 - 1.22 / eave_off)
    B.box(f"wing_{tag}_chimney_lo", (cxs, cy, zr + 1.55), (0.98, 0.98, 3.3), wafer, rot=(0.04, chim_tilt, 0.05), bevel=0.09, segments=2)
    B.box(f"wing_{tag}_chimney_hi", (cxs - outer * 0.16, cy, zr + 3.45), (0.74, 0.74, 1.55), wafer, rot=(-0.05, -chim_tilt * 1.3, -0.04), bevel=0.08, segments=1)
    B.box(f"wing_{tag}_chimney_cap", (cxs - outer * 0.30, cy, zr + 4.30), (1.04, 1.04, 0.28), cocoa, rot=(-0.05, -chim_tilt * 1.3, -0.04), bevel=0.09, segments=2)
    C.bead(f"wing_{tag}_chimney_orb", (cxs - outer * 0.32, cy, zr + 4.55), 0.19, gold, seg=10, rings=6)
    # gable-peak sugar rosette
    C.dollop(f"wing_{tag}_gable_kiss", (xc, WING_HD + 0.34, apex - 0.18), 0.32, cream, seg=8)


wing("left", -WING_X, rose, [mint, cream], glass_rose, 0.13)
wing("right", WING_X, mint, [rose, cream], glass_warm, -0.14)

# ---------------------------------------------------------------------------
# 4. Clockwork: exposed gears and two gear-backed dials on the bottle neck
# ---------------------------------------------------------------------------
C.set_collection("F04_Clockwork")


def make_clock(prefix, cx, cy, cz, angle, R, hour_deg, min_deg, teeth):
    N = Vector((math.cos(angle), math.sin(angle), 0.0))
    Rv = Vector((-math.sin(angle), math.cos(angle), 0.0))
    Z = Vector((0, 0, 1))
    O = Vector((cx, cy, cz))
    C.gear_wheel(prefix + "_gear", (cx, cy, cz), angle, R * 1.11, teeth, 0.24, brass, hub_mat=gold, spokes=5,
                 tooth_depth=0.19, rim_w=R * 0.15, hub_r=R * 0.12)
    B.extrude_poly(prefix + "_dial", C.circle_pts(R, R, 0.0, 36), 0.16, porcelain, origin=O + N * 0.27, U=Rv, V=Z, N=N, bevel=0.032)
    ring = [tuple(O + N * 0.39 + Rv * (math.cos(TAU * k / 40) * R * 1.025) + Z * (math.sin(TAU * k / 40) * R * 1.025)) for k in range(40)]
    B.tube(prefix + "_bezel", ring, R * 0.082, 7, gold, smooth=True, closed=True)
    inner = [tuple(O + N * 0.37 + Rv * (math.cos(TAU * k / 32) * R * 0.67) + Z * (math.sin(TAU * k / 32) * R * 0.67)) for k in range(32)]
    B.tube(prefix + "_chapter_ring", inner, R * 0.022, 5, gold, smooth=True, closed=True)
    for k in range(12):
        phi = TAU * k / 12
        dirv = Rv * math.sin(phi) + Z * math.cos(phi)
        r1 = R * (0.74 if k % 3 == 0 else 0.81)
        r2 = R * 0.935
        B.beam(f"{prefix}_tick_{k}", tuple(O + N * 0.39 + dirv * r1), tuple(O + N * 0.39 + dirv * r2),
               R * (0.085 if k % 3 == 0 else 0.050), 0.07, gold, up=N, bevel=0.016)
        if k % 3 != 0:
            C.bead(f"{prefix}_dot_{k}", tuple(O + N * 0.395 + dirv * (R * 0.745)), R * 0.042, gold, (1, 1, 0.8), seg=7, rings=4)
    for hn, phi_d, L, w, tail, mat in ((prefix + "_hour", hour_deg, R * 0.56, R * 0.135, 0.26, choco),
                                       (prefix + "_minute", min_deg, R * 0.88, R * 0.095, 0.30, choco)):
        phi = math.radians(phi_d)
        dv = Rv * math.sin(phi) + Z * math.cos(phi)
        sv = Rv * math.cos(phi) - Z * math.sin(phi)
        pts = [(0.0, -w * 0.40), (L * 0.20, -w * 0.56), (L * 0.72, -w * 0.30), (L, 0.0), (L * 0.72, w * 0.30),
               (L * 0.20, w * 0.56), (0.0, w * 0.40), (-tail * L, 0.0)]
        B.extrude_poly(hn, pts, 0.085, mat, origin=O + N * 0.45, U=dv, V=sv, N=N, bevel=0.026)
    B.extrude_poly(prefix + "_boss", C.circle_pts(R * 0.12, R * 0.12, 0.0, 14), 0.17, gold, origin=O + N * 0.56, U=Rv, V=Z, N=N, bevel=0.035)
    C.bead(prefix + "_boss_bead", tuple(O + N * 0.66), R * 0.064, cherry, seg=10, rings=6)


make_clock("clock_front", 0.0, 2.27 + 0.00, 36.55, PI / 2, 2.56, 305.0, 60.0, 30)
make_clock("clock_right", 2.26, -0.15, 36.55, 0.0, 1.72, 122.0, 300.0, 22)
# exposed auxiliary gears under and beside the dials
C.gear_wheel("exposed_gear_front_L", (-1.98, 2.20, 31.55), PI / 2, 0.78, 15, 0.22, brass, hub_mat=gold, spokes=4, tooth_depth=0.16, rim_w=0.20, hub_r=0.16)
C.gear_wheel("exposed_gear_front_R", (1.72, 2.17, 31.10), PI / 2, 0.60, 12, 0.22, copper, hub_mat=gold, spokes=4, tooth_depth=0.14, rim_w=0.16, hub_r=0.14)
C.gear_wheel("exposed_gear_side", (2.29, 1.62, 31.62), 0.0, 0.64, 13, 0.22, brass, hub_mat=gold, spokes=4, tooth_depth=0.15, rim_w=0.17, hub_r=0.15)


# ---------------------------------------------------------------------------
# 5. Two galleries around the neck and the crimped crown-cap cornice
# ---------------------------------------------------------------------------
C.set_collection("F05_Galleries")
C.balcony("neck_lower_gallery", 30.28, 1.92, 3.72, wafer, choco, cream, n=26, rail_h=1.14, seg=48, rail_r=0.085,
          post_every=4, post_r=0.14, center=(0, 0), underside_mat=rose)
for k in range(8):
    a = TAU * k / 8 + 0.2
    pts = []
    for i in range(9):
        t = i / 8
        rr = 2.32 + 1.30 * t
        zz = 28.55 - 0.32 * (1 - t) + 1.50 * t
        pts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
    B.tube(f"neck_gallery_scroll_{k}", pts, 0.16, 7, choco, smooth=True)
    C.bead(f"neck_gallery_scrollbead_{k}", (math.cos(a) * 2.42, math.sin(a) * 2.42, 28.30), 0.23, gold, seg=9, rings=5)
C.balcony("neck_upper_gallery", 43.55, 1.86, 3.40, rose, gold, cream, n=22, rail_h=1.06, seg=48, rail_r=0.085,
          post_every=4, post_r=0.13, center=(0, 0), underside_mat=lilac)
# giant crimped copper crown-cap cornice
CAP_BASE = 46.35
capprof = [(2.55, CAP_BASE), (3.06, CAP_BASE + 0.22), (3.26, CAP_BASE + 0.50), (3.28, CAP_BASE + 0.84), (2.92, CAP_BASE + 1.04),
           (2.40, CAP_BASE + 1.22), (1.86, CAP_BASE + 1.40), (1.44, CAP_BASE + 1.55), (1.28, CAP_BASE + 1.80), (1.22, CAP_BASE + 2.05)]
B.lathe("crown_cap_cornice", capprof, 84, copper, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.072 * math.cos(21 * a) * max(0.0, min(1.0, (CAP_BASE + 1.05 - z) / 0.85)))
C.torus("crown_cap_rope", (0, 0, CAP_BASE + 0.30), 3.14, 0.145, gold, segments=62, sides=7)
for k in range(21):
    a = TAU * k / 21
    C.bead(f"crown_cap_rivet_{k}", (math.cos(a) * 3.29, math.sin(a) * 3.29, CAP_BASE + 0.76), 0.13, gold, seg=7, rings=4)

# ---------------------------------------------------------------------------
# 6. Tilted clear-glass soda-bottle finial with pop, label, mini cap and straw
# ---------------------------------------------------------------------------
C.set_collection("F06_BottleFinial")
MINI_LOC = Vector((0.0, 0.0, CAP_BASE + 2.02))
MINI_ROT = Euler((math.radians(-7.0), math.radians(17.0), 0.0), "XYZ")
Rmini = MINI_ROT.to_matrix()


def mini_place(obj):
    obj.rotation_euler = MINI_ROT
    obj.location = MINI_LOC
    return obj


mb_prof = [(0.0, 0.0), (1.02, 0.0), (1.20, 0.16), (1.28, 0.48), (1.28, 2.62), (1.23, 2.98), (1.05, 3.36), (0.76, 3.78),
           (0.55, 4.10), (0.50, 4.42), (0.50, 5.72), (0.63, 5.90), (0.68, 6.08), (0.63, 6.26), (0.50, 6.38), (0.40, 6.44)]
mini_place(B.lathe("finial_bottle_glass", mb_prof, 36, soda_clear, smooth=True))
mini_place(B.lathe("finial_bottle_pop", [(0.0, 0.14), (1.04, 0.16), (1.17, 0.38), (1.18, 2.55), (1.12, 2.95), (0.86, 3.30), (0.0, 3.38)], 32, soda_pop, smooth=True))
# bright bubbles inside the pop
for k, (bx, by, bz, br) in enumerate([(0.55, 0.82, 0.85, 0.13), (-0.72, 0.60, 1.55, 0.10), (0.30, 0.94, 2.15, 0.08), (-0.42, 0.90, 2.55, 0.11)]):
    mini_place(C.bead(f"finial_bubble_{k}", (bx, by, bz), br, soda_hi, seg=8, rings=5))
# curled cream label and gold pinstripes on the mini bottle
mini_place(B.lathe("finial_label", [(1.29, 0.86), (1.345, 0.92), (1.345, 2.04), (1.29, 2.10)], 32, cream, smooth=True))
mini_place(C.torus("finial_label_top", (0, 0, 2.06), 1.35, 0.045, gold, segments=28, sides=5))
mini_place(C.torus("finial_label_bot", (0, 0, 0.90), 1.35, 0.045, gold, segments=28, sides=5))
mini_place(C.torus("finial_label_stripe", (0, 0, 1.48), 1.35, 0.07, rose, segments=28, sides=5))
# tiny crimped crown cap on the finial bottle
mini_place(B.lathe("finial_cap", [(0.68, 6.38), (0.78, 6.50), (0.80, 6.74), (0.72, 6.90), (0.42, 7.02), (0.0, 7.04)], 44, copper, smooth=True,
                   radial_fn=lambda a, j, z: 1.0 + 0.085 * math.cos(14 * a) * max(0.0, min(1.0, (6.80 - z) / 0.42))))
mini_place(C.torus("finial_cap_ring", (0, 0, 6.74), 0.82, 0.045, gold, segments=28, sides=5))
# bendy cherry-red straw poking out of the bottle mouth and curving over
straw_local = []
for i in range(15):
    s = i / 14
    sx_ = 0.14 + 0.10 * math.sin(PI * s) + 2.15 * (s ** 2.4) - 0.2 * (s ** 6)
    sz = 6.86 + 3.15 * s - 1.35 * (s ** 3.2)
    sy_ = -0.18 - 0.25 * math.sin(PI * s) + 0.25 * s
    straw_local.append(MINI_LOC + Rmini @ Vector((sx_, sy_, sz)))
B.tube("finial_bendy_straw", [tuple(p) for p in straw_local], 0.15, 9, cherry, smooth=True)
# white spiral stripe rings along the straw
for i in (3, 5, 7, 9, 11, 13):
    p = straw_local[i]
    d = (straw_local[min(i + 1, 14)] - straw_local[i - 1]).normalized()
    q = p + d * 0.02
    C.bead(f"finial_straw_stripe_{i}", tuple(q), 0.158, porcelain, (1.0, 1.0, 0.42), seg=9, rings=5)
C.bead("finial_cherry", tuple(straw_local[-1]), 0.34, cherry, seg=16, rings=10)
B.tube("finial_cherry_stem", [tuple(straw_local[-1]), tuple(straw_local[-1] + Vector((0.22, 0.02, 0.42))), tuple(straw_local[-1] + Vector((0.40, 0.05, 0.62)))],
       [0.06, 0.045, 0.03], 6, choco, smooth=True)
# mint leaf on the cherry
leaf_pts = [tuple(straw_local[-1] + Vector((0.22, 0.05, 0.52))), tuple(straw_local[-1] + Vector((0.55, 0.08, 0.62))), tuple(straw_local[-1] + Vector((0.86, 0.10, 0.52)))]
B.tube("finial_cherry_leaf", leaf_pts, [0.05, 0.15, 0.025], 6, mint, smooth=True)


# ---------------------------------------------------------------------------
# 7. Gabled, columned and tiled porch with front steps and arched door
# ---------------------------------------------------------------------------
C.set_collection("F07_Porch")
PORCH_TOP = 2.34
B.box("porch_floor", (0, 5.35, 2.16), (5.1, 3.85, 0.36), wafer, bevel=0.10, segments=2)
B.box("porch_floor_rope", (0, 5.35, 2.31), (5.22, 3.96, 0.13), rose, bevel=0.055, segments=1)
for i, (cy, w, ztop) in enumerate([(7.22, 3.7, 2.08), (7.80, 4.2, 1.55), (8.28, 4.5, 0.98)]):
    B.box(f"porch_step_{i}", (0, cy, ztop - 0.25), (w, 0.68, 0.50), cream if i % 2 == 0 else lilac, bevel=0.07, segments=1)
    B.box(f"porch_step_nose_{i}", (0, cy + 0.35, ztop - 0.035), (w + 0.06, 0.13, 0.10), gold if i != 1 else rose, bevel=0.04, segments=1)
# two turned front columns, gold capitals, porcelain bases
for sx in (-1.95, 1.95):
    C.column(f"porch_column_{sx}", sx, 6.48, PORCH_TOP, 7.62, 0.27, cream, cap_mat=gold, base_mat=porcelain, flutes=10, seg=14, radial_amp=0.06)
    C.bead(f"porch_column_bead_{sx}", (sx, 6.48, 7.98), 0.17, rose, seg=10, rings=6)
    B.box(f"porch_pilaster_{sx}", (sx, 4.05, 5.0), (0.46, 0.40, 5.3), porcelain, bevel=0.07, segments=1)
    B.box(f"porch_pilaster_cap_{sx}", (sx, 4.05, 7.55), (0.62, 0.54, 0.36), gold, bevel=0.06, segments=1)
# porch beam and gable roof
B.box("porch_entablature", (0, 5.20, 7.70), (5.4, 4.15, 0.42), cocoa, bevel=0.10, segments=2)
B.box("porch_ceiling", (0, 5.15, 7.50), (4.9, 3.7, 0.20), choco, bevel=0.04, segments=1)
PY_BACK, PY_FRONT = 3.15, 7.55
PE_Z, PR_Z = 7.48, 10.72
for s in (-1, 1):
    along = (0.0, PY_FRONT - PY_BACK, 0.12)
    up = (-s * 2.86, 0.42, PR_Z - PE_Z + 0.55)
    O_s = (s * 2.86, PY_BACK - 0.15, PE_Z)
    nrm = Vector(along).cross(Vector(up)) * s
    nrm.normalize()
    fld = C.slope_field(O_s, along, up, nrm)
    C.tiled_field(f"porch_tiles_{s}", fld, rows=5, cols=5, mat=[rose, cream], lift=0.07, thick=0.10, scallop=0.54, stagger=False,
                  wrap=False, v0=0.085, v1=0.98, nu=5)
    for yy, yoff in ((PY_BACK - 0.15, 0.0), (PY_FRONT + 0.02, 0.42)):
        B.beam(f"porch_barge_{s}_{yy:.1f}", (s * 2.86, yy, PE_Z + 0.02), (0.0, yy + 0.42, PR_Z + 0.56), 0.22, 0.24, cream, up=nrm, bevel=0.05)
    # scroll brackets at the eave corners
    C.rope(f"porch_eave_scroll_{s}", [(s * 2.78, 6.45, 7.44), (s * 2.45, 6.45, 7.18), (s * 2.12, 6.45, 7.22), (s * 2.04, 6.45, 7.42), (s * 2.20, 6.45, 7.52)],
           0.115, choco, sides=6)
# front gable triangle and its little oculus + golden star
gtri = [(-2.66, PE_Z + 0.08), (2.66, PE_Z + 0.08), (0.0, PR_Z + 0.50)]
B.extrude_poly("porch_gable", gtri, 0.30, rose, origin=(0, PY_FRONT + 0.05, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.05)
C.opening("porch_gable_window", 0, PY_FRONT + 0.205, PE_Z + 0.38, PI / 2, 0.95, 0.95, gold, glass_mat=glass_warm, kind="round",
          border=0.14, depth=0.22, mull_mat=choco, bars_v=1, bars_h=1, arc_n=5, frame_bevel=0.018, embed=0.06)
C.star_plate("porch_gable_star", (0, PY_FRONT + 0.265, PE_Z + 2.32), (1, 0, 0), (0, 0, 1), (0, 1, 0), 8, 0.48, 0.21, 0.11, gold, rot=PI / 8, bevel=0.025)
C.rope("porch_ridge", [(0, PY_BACK, PR_Z + 0.60), (0, 5.6, PR_Z + 0.58), (0, PY_FRONT + 0.45, PR_Z + 0.58)], 0.19, gold, sides=8)
C.bead("porch_ridge_front_bead", (0, PY_FRONT + 0.47, PR_Z + 0.64), 0.30, gold, seg=12, rings=8)
C.dollop("porch_apex_kiss", (0, PY_FRONT + 0.38, PR_Z + 0.24), 0.26, cream, seg=8)
# arched double door from the porch into the bottle base
DOOR_AP = 3.68
portal = C.opening("soda_portal", 0.0, DOOR_AP, PORCH_TOP, PI / 2, 2.25, 4.75, porcelain, glass_mat=choco, kind="arch",
                   border=0.34, depth=0.52, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=gold, keystone_mat=gold,
                   frame_bevel=0.05, arc_n=11, mull_size=0.115, glass_off=0.03, glass_thick=0.20, embed=0.10)
for sx in (-0.53, 0.53):
    for zc, hh in ((3.45, 1.12), (4.92, 1.30)):
        B.box(f"soda_door_panel_{sx}_{zc}", (sx, DOOR_AP + 0.30, zc), (0.78, 0.10, hh), cocoa, bevel=0.05, segments=1)
        B.box(f"soda_door_inlay_{sx}_{zc}", (sx, DOOR_AP + 0.355, zc), (0.50, 0.06, hh * 0.64), mint if zc < 4 else rose, bevel=0.035, segments=1)
for sx in (-0.17, 0.17):
    C.torus(f"soda_door_handle_{sx}", (sx, DOOR_AP + 0.47, 4.12), 0.16, 0.046, gold, segments=16, sides=6, axis="Y")
    C.bead(f"soda_door_boss_{sx}", (sx, DOOR_AP + 0.45, 4.29), 0.085, gold, seg=9, rings=5)
C.star_plate("soda_door_fanlight_star", (0.0, DOOR_AP + 0.56, PORCH_TOP + 4.40), (1, 0, 0), (0, 0, 1), (0, 1, 0), 6, 0.46, 0.20, 0.10, gold, rot=PI / 6, bevel=0.025)
# glowing carriage lanterns flanking the portal on the bottle
for sx in (-2.55, 2.55):
    C.torus(f"porch_sconce_bracket_{sx}", (sx * 0.97, DOOR_AP + 0.22, 6.35), 0.22, 0.06, brass, segments=16, sides=6, axis="Y")
    C.bead(f"porch_sconce_globe_{sx}", (sx * 1.06, DOOR_AP + 0.34, 6.15), 0.25, glass_warm, (1, 1, 1.15), seg=10, rings=6)
    B.lathe(f"porch_sconce_cap_{sx}", [(0.0, 0.38), (0.10, 0.32), (0.24, 0.18), (0.28, 0.06), (0.20, 0.02)], 10, gold,
            center=(sx * 1.06, DOOR_AP + 0.34, 6.15), smooth=True)

# small upper-body bottle windows above the label, between the wings' roofs
for ang, zc, w, h, gl in [(0.42, 26.0, 0.72, 1.46, glass_warm), (PI - 0.42, 26.0, 0.72, 1.46, glass_rose)]:
    zi = 25.0 if zc > 20 else 17.6
    rr = (3.05 - (zc - 25.0) * 1.34) if zc > 20 else 3.67
    C.opening(f"bottle_small_window_{ang:.2f}", math.cos(ang) * rr, math.sin(ang) * rr, zc - h / 2, ang, w, h, gold, glass_mat=gl,
              kind="arch", border=0.13, depth=0.24, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=porcelain, keystone_mat=gold,
              arc_n=4, frame_bevel=0.0, embed=0.28)
# round portholes on the neck at the four cardinal points
for q, ang in enumerate([PI / 2, 0.0, PI, -PI / 2]):
    rr = 2.26
    C.opening(f"neck_porthole_{q}", math.cos(ang) * rr, math.sin(ang) * rr, 40.0, ang, 0.74, 0.74, gold, glass_mat=[glass_warm, glass_warm, glass_rose, glass_warm][q],
              kind="round", border=0.12, depth=0.23, mull_mat=choco, bars_v=1, bars_h=1, arc_n=4, frame_bevel=0.012, embed=0.10)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("F_Export")
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (54.0, 92.0, 31.0), "target": (0.0, 0.0, 29.8), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.20, 0.27, 0.26), sky=(0.42, 0.48, 0.58), sun_energy=3.6, exposure=0.30, sun_color=(1.0, 0.86, 0.72)))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
