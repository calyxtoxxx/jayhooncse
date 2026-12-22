"""Phase3_CandyTowerA - Wafer Bell Tower (Blender 5.3.1).

Square wafer-biscuit bell tower on a three-step octagonal plinth, four stepped
corner buttresses, an open octagonal belfry with eight arch rings and a real
hanging copper bell, grand arched portal, modelled rose-window and lancets,
steep octagonal tiled spire with four gabled dormers, corner sleigh bells,
sugar-spiral finial and an arrow weathervane.  +Y is the front.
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
from candy_tower_repair_common import PI, TAU, pol, poly_factor  # noqa: E402

B = C.B
NAME = "Phase3_CandyTowerA"
ROOT = C.setup(NAME, seed=3307)

# ---------------------------------------------------------------------------
# Materials (16)
# ---------------------------------------------------------------------------
wafer = C.pbr_j("ctA_wafer_stone", "wafer_biscuit", uv_tile=3.2, normal_strength=1.25)
wafer_trim = C.pbr_j("ctA_wafer_cut", "wafer_biscuit", uv_tile=1.5, normal_strength=1.0)
cocoa = C.pbr_j("ctA_cocoa_trim", "cocoa_biscuit", uv_tile=2.6, normal_strength=1.0)
choco = C.pbr_j("ctA_chocolate", "chocolate_wood", uv_tile=2.1, normal_strength=0.9)
cream = C.pbr_j("ctA_frosting_cream", "frosting_cream", uv_tile=2.4, normal_strength=0.6)
rose = C.pbr_j("ctA_frosting_rose", "frosting_rose", uv_tile=2.4, normal_strength=0.6)
mint = C.pbr_j("ctA_frosting_mint", "frosting_mint", uv_tile=2.4, normal_strength=0.6)
copper = C.flat("ctA_copper_bell", (0.95, 0.50, 0.22), rough=0.30, metal=0.40, emit_color=(1.0, 0.42, 0.12), emit_strength=1.05)
gold = C.flat("ctA_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctA_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
glass_warm = C.flat("ctA_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=2.6)
glass_rose = C.flat("ctA_window_rose", (1.0, 0.44, 0.56), rough=0.14, emit_color=(1.0, 0.24, 0.36), emit_strength=2.3)
glass_dim = C.flat("ctA_window_dark", (0.07, 0.03, 0.04), rough=0.18, metal=0.25)
cherry = C.flat("ctA_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
porcelain = C.flat("ctA_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)

OCT_ROT = PI / 8
SQ_ROT = PI / 4


def ring_pts(n, rot, ap, z, samples=80):
    out = []
    for k in range(samples):
        a = TAU * k / samples
        r = ap * poly_factor(a, n, rot)
        out.append((r * math.cos(a), r * math.sin(a), z))
    return out


def poly_ring(name, n, rot, ap, z, minor, mat, sides=8, samples=80):
    return B.tube(name, ring_pts(n, rot, ap, z, samples), minor, sides, mat, smooth=True, closed=True)


# ---------------------------------------------------------------------------
# 1. Stepped octagonal patisserie plinth
# ---------------------------------------------------------------------------
C.set_collection("A01_Plinth")
steps = [(8.80, 0.00, 0.58, cream), (8.16, 0.58, 1.36, wafer_trim), (7.48, 1.36, 2.16, rose)]
for i, (R, z0, z1, mat) in enumerate(steps):
    ap = R * math.cos(OCT_ROT)
    prof = [(0.0, z0), (ap - 0.03, z0), (ap, z0 + 0.10), (ap, z1 - 0.08), (ap - 0.04, z1), (0.0, z1)]
    B.lathe(f"plinth_step_{i}", prof, 64, mat, smooth=False, start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
    C.poly_ring(f"plinth_rope_{i}", 8, OCT_ROT, ap + 0.035, z1 - 0.12, 0.10, cream if i != 0 else cocoa, sides=6)
# piped meringue kisses around the top step corners and edges
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    R = 7.48 * 0.985
    C.dollop(f"plinth_kiss_{k}", (R * math.cos(a), R * math.sin(a), 2.15), 0.34, cream if k % 2 else mint)
    a2 = OCT_ROT + (k + 0.5) * TAU / 8
    rr = 7.48 * math.cos(OCT_ROT) * 0.955
    C.dollop(f"plinth_kiss_mid_{k}", (rr * math.cos(a2), rr * math.sin(a2), 2.15), 0.25, rose)
# low stoop at the front door (descends outward through the octagonal steps)
for i, (cy, w, ztop) in enumerate([(7.22, 4.1, 2.15), (7.78, 4.5, 1.55), (8.24, 4.8, 0.95)]):
    B.box(f"front_stoop_{i}", (0, cy, ztop - 0.4), (w, 0.64, 0.80), cream if i % 2 == 0 else wafer_trim, bevel=0.07, segments=2)
    B.box(f"front_stoop_nose_{i}", (0, cy + 0.36, ztop - 0.045), (w + 0.08, 0.14, 0.13), rose if i % 2 == 0 else cocoa, bevel=0.045, segments=2)


# ---------------------------------------------------------------------------
# 2. Battering square wafer-stone shaft
# ---------------------------------------------------------------------------
C.set_collection("A02_Shaft")
SHAFT_PROFILE = [(2.14, 5.86), (3.0, 5.86), (10.0, 5.74), (15.0, 5.64), (22.0, 5.44), (29.45, 5.16)]


def ap_shaft(z):
    for (z0, a0), (z1, a1) in zip(SHAFT_PROFILE, SHAFT_PROFILE[1:]):
        if z <= z1:
            return a0 + (a1 - a0) * max(0.0, min(1.0, (z - z0) / (z1 - z0)))
    return SHAFT_PROFILE[-1][1]


B.lathe("wafer_shaft", [(a, z) for z, a in SHAFT_PROFILE], 48, wafer, smooth=False,
        start_angle=SQ_ROT, radial_fn=C.poly_radial(4, SQ_ROT))
# plinth-level cocoa base course wrapping the foot of the shaft
B.lathe("shaft_base_course", [(5.88, 2.14), (6.04, 2.22), (6.04, 2.72), (5.96, 2.88), (5.86, 2.90)], 48, cocoa, smooth=False,
        start_angle=SQ_ROT, radial_fn=C.poly_radial(4, SQ_ROT))
# corner pilasters (two stacked drums each) at the four square corners
for k in range(4):
    ang = PI / 4 + k * PI / 2
    for seg_i, (z0, z1) in enumerate([(2.35, 15.3), (15.5, 29.55)]):
        za, zb_ = z0, z1
        ca, cb = ap_shaft(za) * math.sqrt(2), ap_shaft(zb_) * math.sqrt(2)
        cen_r = (ca + cb) * 0.5 - 0.18
        length = zb_ - za
        B.box(f"corner_pilaster_{k}_{seg_i}", (cen_r * math.cos(ang), cen_r * math.sin(ang), (za + zb_) * 0.5),
              (1.05, 1.05, length), cream, rot=(0, 0, ang), bevel=0.07, segments=1)
        B.box(f"corner_pilaster_base_{k}_{seg_i}", ((cen_r + 0.04) * math.cos(ang), (cen_r + 0.04) * math.sin(ang), za + 0.28),
              (1.28, 1.28, 0.56), rose, rot=(0, 0, ang), bevel=0.07, segments=1)
        B.box(f"corner_pilaster_cap_{k}_{seg_i}", ((cen_r + 0.04) * math.cos(ang), (cen_r + 0.04) * math.sin(ang), zb_ - 0.26),
              (1.30, 1.30, 0.52), rose, rot=(0, 0, ang), bevel=0.07, segments=1)

# mid-height chocolate stringcourse with dentil blocks and piped sugar ropes
MZ = 15.05
MA = ap_shaft(MZ)
B.lathe("shaft_stringcourse", [(MA - 0.04, MZ - 0.42), (MA + 0.20, MZ - 0.34), (MA + 0.30, MZ - 0.16),
                               (MA + 0.24, MZ + 0.02), (MA + 0.44, MZ + 0.14), (MA + 0.50, MZ + 0.32),
                               (MA + 0.28, MZ + 0.46), (MA + 0.04, MZ + 0.50)], 48, cocoa, smooth=False,
        start_angle=SQ_ROT, radial_fn=C.poly_radial(4, SQ_ROT))
C.poly_ring("stringcourse_rope_high", 4, SQ_ROT, MA + 0.38, MZ + 0.47, 0.125, cream, sides=8)
C.poly_ring("stringcourse_rope_low", 4, SQ_ROT, MA + 0.36, MZ - 0.27, 0.085, rose, sides=6)
for k in range(4):
    fa = k * PI / 2
    N = (math.cos(fa), math.sin(fa))
    half = MA - 0.62
    n_d = 11
    for d in range(n_d):
        t = -half + (2 * half) * (d + 0.5) / n_d
        px = N[0] * (MA + 0.36) - math.sin(fa) * t
        py = N[1] * (MA + 0.36) + math.cos(fa) * t
        B.box(f"stringcourse_dentil_{k}_{d}", (px, py, MZ - 0.45), (0.40, 0.34, 0.38), cream if d % 2 else wafer_trim,
              rot=(0, 0, fa), bevel=0.055, segments=1)

# great cornice turning square into octagon
CZ = 29.85
CA = ap_shaft(CZ)
B.lathe("shaft_great_cornice", [(CA - 0.08, CZ - 0.50), (CA + 0.26, CZ - 0.38), (CA + 0.40, CZ - 0.18),
                                (CA + 0.30, CZ + 0.02), (CA + 0.62, CZ + 0.16), (CA + 0.92, CZ + 0.34),
                                (CA + 1.00, CZ + 0.60), (CA + 0.84, CZ + 0.82), (CA + 0.40, CZ + 0.96), (0.0, CZ + 0.96)],
        48, cocoa, smooth=False, start_angle=SQ_ROT, radial_fn=C.poly_radial(4, SQ_ROT))
C.poly_ring("great_cornice_rope", 4, SQ_ROT, CA + 0.88, CZ + 0.72, 0.16, cream, sides=8)
C.poly_ring("great_cornice_rope2", 4, SQ_ROT, CA + 0.93, CZ + 0.42, 0.10, gold, sides=6)
for k in range(4):
    fa = k * PI / 2
    for d in range(9):
        t = -(CA - 0.6) + (2 * (CA - 0.6)) * (d + 0.5) / 9
        px = math.cos(fa) * (CA + 0.86) - math.sin(fa) * t
        py = math.sin(fa) * (CA + 0.86) + math.cos(fa) * t
        C.bead(f"great_cornice_bead_{k}_{d}", (px, py, CZ + 0.88), 0.20, [rose, mint, cream][(d + k) % 3], (1, 1, 0.9), seg=10, rings=6)


# ---------------------------------------------------------------------------
# 3. Stepped corner buttresses with wafer pinnacles
# ---------------------------------------------------------------------------
C.set_collection("A03_Buttresses")
for k in range(4):
    ang = PI / 4 + k * PI / 2
    dirv = (math.cos(ang), math.sin(ang))
    stages = [(2.15, 9.6, 1.15, 1.55, wafer), (9.6, 17.2, 0.92, 1.22, wafer_trim),
              (17.2, 24.0, 0.72, 0.95, wafer), (24.0, 29.3, 0.55, 0.72, wafer_trim)]
    for s_i, (z0, z1, half_w, protrude, mat) in enumerate(stages):
        # offset of the buttress centre beyond the corner line
        zc = 0.5 * (z0 + z1)
        corner = ap_shaft(zc) * math.sqrt(2)
        off = corner - 0.44 + protrude * 0.34
        B.box(f"buttress_{k}_{s_i}", (dirv[0] * off, dirv[1] * off, zc), (half_w * 2, protrude, z1 - z0), mat,
              rot=(0, 0, ang), bevel=0.09, segments=1)
        # heavy cocoa weather-sill / set-off cap
        cap_off = corner - 0.44 + protrude * 0.40
        B.box(f"buttress_cap_{k}_{s_i}", (dirv[0] * cap_off, dirv[1] * cap_off, z1 - 0.02),
              (half_w * 2 + 0.34, protrude + 0.28, 0.34), cocoa, rot=(0, 0, ang), bevel=0.10, segments=2)
        B.box(f"buttress_shoulder_{k}_{s_i}", (dirv[0] * (cap_off - 0.02), dirv[1] * (cap_off - 0.02), z1 + 0.20),
              (half_w * 2 + 0.12, protrude + 0.12, 0.22), cream, rot=(0, 0, ang), bevel=0.08, segments=1)
    # wafer pinnacle on top of each corner buttress
    top_r = ap_shaft(29.3) * math.sqrt(2) - 0.44 + 0.72 * 0.34
    px, py = dirv[0] * top_r, dirv[1] * top_r
    B.lathe(f"buttress_pinnacle_{k}", [(0.52, 29.3), (0.62, 29.55), (0.58, 29.8), (0.46, 29.95), (0.52, 30.15),
                                       (0.42, 30.6), (0.26, 31.3), (0.10, 31.95), (0.0, 32.25)], 14, wafer_trim,
            center=(px, py, 0), radial_fn=lambda a, j, z: 1 + 0.10 * math.cos(8 * a), smooth=False)
    C.bead(f"buttress_pinnacle_orb_{k}", (px, py, 32.38), 0.22, gold, seg=12, rings=8)


# ---------------------------------------------------------------------------
# 4. Windows and grand arch portal
# ---------------------------------------------------------------------------
C.set_collection("A04_Openings")


def face_point(angle, z, tangent=0.0):
    ap = ap_shaft(z)
    ca, sa = math.cos(angle), math.sin(angle)
    return (ca * ap - sa * tangent, sa * ap + ca * tangent)


def add_window(tag, face_angle, zc, tangent, w, h, kind="arch", frame=cream, glass=None, border=0.17, depth=0.30, bars_v=1, bars_h=1):
    px, py = face_point(face_angle, zc, tangent)
    zb = zc - h * 0.5 if kind != "round" else zc - w * 0.5
    return C.opening(tag, px, py, zb, face_angle, w, h, frame, glass_mat=glass or glass_warm, kind=kind,
                     border=border, depth=depth, mull_mat=choco, bars_v=bars_v, bars_h=bars_h,
                     sill_mat=frame, keystone_mat=porcelain if frame is not porcelain else gold, arc_n=10)


# front (+Y): two tiers of lancets and a rose window
for i, t in enumerate((-2.68, 2.68)):
    add_window(f"front_lower_{i}", PI / 2, 8.85, t, 1.5, 4.7, frame=cream, glass=glass_warm)
for i, t in enumerate((-2.36, 2.36)):
    add_window(f"front_upper_{i}", PI / 2, 18.65, t, 1.52, 5.6, frame=rose, glass=glass_warm)
add_window("front_rose", PI / 2, 26.15, 0.0, 3.0, 3.0, kind="round", frame=cream, glass=glass_rose, bars_v=1, bars_h=1)
# right (+X)
for i, t in enumerate((-2.62, 2.62)):
    add_window(f"right_lower_{i}", 0.0, 8.85, t, 1.5, 4.7, frame=mint, glass=glass_warm)
for i, t in enumerate((-2.32, 2.32)):
    add_window(f"right_upper_{i}", 0.0, 18.65, t, 1.52, 5.6, frame=cream, glass=glass_rose if i == 0 else glass_warm)
add_window("right_rose", 0.0, 26.05, 0.0, 2.55, 2.55, kind="round", frame=cream, glass=glass_rose)
# back (-Y)
add_window("back_lower", -PI / 2, 8.9, 0.0, 1.9, 4.9, frame=rose, glass=glass_warm)
for i, t in enumerate((-2.34, 2.34)):
    add_window(f"back_upper_{i}", -PI / 2, 18.65, t, 1.5, 5.4, frame=cream, glass=glass_warm)
add_window("back_rose", -PI / 2, 26.05, 0.0, 2.5, 2.5, kind="round", frame=cream, glass=glass_warm)
# left (-X)
for i, t in enumerate((-2.62, 2.62)):
    add_window(f"left_lower_{i}", PI, 8.85, t, 1.5, 4.7, frame=cream, glass=glass_warm)
for i, t in enumerate((-2.32, 2.32)):
    add_window(f"left_upper_{i}", PI, 18.65, t, 1.52, 5.6, frame=mint, glass=glass_warm)
add_window("left_rose", PI, 26.05, 0.0, 2.5, 2.5, kind="round", frame=cream, glass=glass_rose)

# grand base portal (front +Y)
DOOR_AP = ap_shaft(2.2)
portal = C.opening("front_portal", 0.0, DOOR_AP, 2.16, PI / 2, 2.75, 5.15, porcelain, glass_mat=choco, kind="arch",
                   border=0.44, depth=0.62, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=cream, keystone_mat=gold,
                   frame_bevel=0.06, arc_n=12, mull_size=0.13, glass_off=0.03, glass_thick=0.22)
# carved door panels and gilded ring handles
for sx in (-0.68, 0.68):
    for zc, hh in ((3.25, 1.25), (4.85, 1.45)):
        B.box(f"door_panel_{sx}_{zc}", (sx, DOOR_AP + 0.27, zc), (0.92, 0.10, hh), cocoa, bevel=0.055, segments=2)
        B.box(f"door_panel_inlay_{sx}_{zc}", (sx, DOOR_AP + 0.325, zc), (0.62, 0.06, hh * 0.68), rose, bevel=0.04, segments=2)
for sx in (-0.20, 0.20):
    C.torus(f"door_handle_{sx}", (sx, DOOR_AP + 0.43, 4.05), 0.19, 0.052, gold, segments=18, sides=8, axis="Y")
    C.bead(f"door_handle_boss_{sx}", (sx, DOOR_AP + 0.40, 4.25), 0.09, gold, seg=10, rings=6)
# piped cream archivolts over the portal
for i, rr in enumerate((2.05, 2.32)):
    pts = []
    for k in range(19):
        ang = PI * k / 18
        pts.append((math.cos(ang) * rr, DOOR_AP + 0.67, 7.30 + math.sin(ang) * rr))
    B.tube(f"portal_archivolt_pipe_{i}", pts, 0.095 if i == 0 else 0.075, 7, cream if i == 0 else rose, smooth=True)
    B.beam(f"portal_archivolt_jambL_{i}", (-rr, DOOR_AP + 0.67, 2.25), (-rr, DOOR_AP + 0.67, 7.30), 0.19 if i == 0 else 0.15, 0.16, cream if i == 0 else rose, up=(0, 1, 0), bevel=0.04)
    B.beam(f"portal_archivolt_jambR_{i}", (rr, DOOR_AP + 0.67, 2.25), (rr, DOOR_AP + 0.67, 7.30), 0.19 if i == 0 else 0.15, 0.16, cream if i == 0 else rose, up=(0, 1, 0), bevel=0.04)
# shield plaque above the portal keystone
B.box("portal_plaque", (0, DOOR_AP + 0.42, 8.28), (1.55, 0.22, 0.86), choco, bevel=0.12, segments=2)
C.star_plate("portal_plaque_star", (0.0, DOOR_AP + 0.57, 8.28), (1, 0, 0), (0, 0, 1), (0, 1, 0), 6, 0.34, 0.15, 0.10, gold, rot=PI / 6, bevel=0.025)


# ---------------------------------------------------------------------------
# 5. Open octagonal belfry with arch rings, inner chamber and bell
# ---------------------------------------------------------------------------
C.set_collection("A05_Belfry")
BZ0, BZ1 = 31.05, 42.55
AP_FACE = 5.82
# rose-frosted octagonal terrace slab
B.lathe("belfry_terrace", [(0.0, 30.62), (5.95, 30.62), (6.50, 30.80), (6.58, 31.04), (6.38, 31.22), (5.70, 31.26), (0.0, 31.26)],
        48, rose, smooth=False, start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
C.poly_ring("belfry_terrace_rope", 8, OCT_ROT, 6.46, 31.12, 0.17, cream, sides=8)
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    C.dollop(f"belfry_terrace_kiss_{k}", (6.30 * math.cos(a), 6.30 * math.sin(a), 31.2), 0.24, mint if k % 2 else cream)
# low waist drum with cocoa shadow reveal
B.lathe("belfry_drum", [(AP_FACE - 0.10, 31.20), (AP_FACE + 0.08, 31.28), (AP_FACE + 0.08, 31.78), (AP_FACE - 0.10, 31.90)],
        64, cocoa, smooth=False, start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
C.poly_ring("belfry_drum_rope", 8, OCT_ROT, AP_FACE + 0.10, 31.62, 0.12, cream, sides=6)
# eight wafer piers on the octagon vertices
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    rv = AP_FACE / math.cos(OCT_ROT)
    pcx, pcy = math.cos(a) * (rv - 0.28), math.sin(a) * (rv - 0.28)
    B.box(f"belfry_pier_{k}", (pcx, pcy, 37.05), (0.96, 1.22, 11.45), wafer, rot=(0, 0, a), bevel=0.075, segments=1)
    # engaged cocoa shafts + piping on each pier
    for s in (-1, 1):
        tx, ty = -math.sin(a) * s * 0.34, math.cos(a) * s * 0.34
        B.tube(f"belfry_pier_shaft_{k}_{s}", [(pcx + tx + math.cos(a) * 0.52, pcy + ty + math.sin(a) * 0.52, 32.25),
                                               (pcx + tx + math.cos(a) * 0.48, pcy + ty + math.sin(a) * 0.48, 37.2),
                                               (pcx + tx + math.cos(a) * 0.52, pcy + ty + math.sin(a) * 0.52, 41.9)],
               [0.11, 0.10, 0.11], 7, cocoa, smooth=True)
    B.box(f"belfry_pier_base_{k}", (pcx, pcy, 32.02), (1.30, 1.60, 1.05), cocoa, rot=(0, 0, a), bevel=0.09, segments=2)
    B.box(f"belfry_pier_cap_{k}", (pcx, pcy, 42.42), (1.34, 1.66, 0.75), cream, rot=(0, 0, a), bevel=0.09, segments=2)
    C.bead(f"belfry_pier_bead_{k}", (pcx + math.cos(a) * 0.34, pcy + math.sin(a) * 0.34, 43.02), 0.22, gold, seg=10, rings=6)
# eight big arch rings (open bays, no glass) in lighter wafer
for k in range(8):
    fa = PI / 8 + OCT_ROT + k * PI / 4          # face centres 45,90,135...
    px, py = math.cos(fa) * AP_FACE, math.sin(fa) * AP_FACE
    C.opening(f"belfry_arch_{k}", px, py, 31.42, fa, 3.42, 10.60, wafer_trim, glass_mat=None, kind="arch",
              border=0.58, depth=0.98, sill_mat=None, keystone_mat=cream, frame_bevel=0.05, arc_n=8)
# inner dark shadow screen on the rear half only, so the open bays stay open
# and the copper bell reads against the dark chocolate backdrop
scr_rings = [(3.14, 31.0), (3.14, 39.0), (2.62, 43.6), (0.0, 44.55)]
sv, sf = [], []
ns = 18
for (rr, zz) in scr_rings:
    for i in range(ns + 1):
        aa = math.radians(188.0 + (346.0 - 188.0) * i / ns)
        sv.append((rr * math.cos(aa), rr * math.sin(aa), zz))
for j in range(len(scr_rings) - 1):
    for i in range(ns):
        a0 = j * (ns + 1) + i
        b0 = (j + 1) * (ns + 1) + i
        sf.append((a0, a0 + 1, b0 + 1, b0))
B.mesh_obj("belfry_rear_screen", sv, sf, choco, smooth=True)
B.lathe("belfry_chamber_floor", [(0.0, 31.12), (4.4, 31.12), (4.42, 31.24), (0.0, 31.24)], 32, cocoa, smooth=False,
        start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
# the bell: turned copper profile with raised brass sound-bows, crown, yoke, clapper and pull rope
BELL = [(0.0, 41.78), (0.30, 41.74), (0.62, 41.48), (0.90, 41.00), (1.10, 40.30), (1.26, 39.40), (1.48, 38.50),
        (1.86, 37.60), (2.22, 37.10), (2.42, 36.97), (2.45, 36.82), (2.30, 36.71), (2.04, 36.88), (1.74, 37.42),
        (1.48, 38.24), (1.24, 39.22), (1.02, 40.12), (0.74, 40.72), (0.42, 41.00), (0.0, 41.06)]
B.lathe("bell_body", BELL, 44, copper, smooth=True)
for i, (mz, mr, mr_minor) in enumerate([(38.52, 1.50, 0.075), (37.62, 1.88, 0.07), (36.86, 2.42, 0.085)]):
    C.torus(f"bell_sound_bow_{i}", (0, 0, mz), mr, mr_minor, brass, segments=44, sides=8)
C.torus("bell_crown_loop", (0, 0, 41.93), 0.30, 0.095, gold, segments=20, sides=8, axis="Y")
# clapper + rope
B.tube("bell_clapper_rod", [(0, 0, 41.2), (0, 0, 36.35)], [0.13, 0.15], 10, brass, smooth=True)
C.bead("bell_clapper_ball", (0, 0, 36.15), 0.36, brass, seg=16, rings=10)
rope_pts = [(0.0, 0.30, 36.0), (0.06, 0.48, 35.0), (0.14, 0.56, 33.8), (0.10, 0.50, 32.6), (0.02, 0.42, 31.65)]
B.tube("bell_pull_rope", rope_pts, 0.105, 8, cream, smooth=True)
for i, (rx, ry, rz) in enumerate([(0.07, 0.51, 34.9), (0.12, 0.54, 33.4), (0.08, 0.49, 32.2)]):
    C.bead(f"bell_rope_knot_{i}", (rx, ry, rz), 0.15, cream, (1.25, 1.25, 0.8), seg=10, rings=6)
# chocolate bell yoke on brass trunnions
B.beam("bell_yoke_x", (-2.85, 0.0, 42.30), (2.85, 0.0, 42.30), 0.52, 0.60, choco, up=(0, 0, 1), bevel=0.07)
B.beam("bell_yoke_y", (0.0, -2.2, 42.30), (0.0, 2.2, 42.30), 0.46, 0.46, choco, up=(0, 0, 1), bevel=0.07)
B.tube("bell_trunnion", [(-3.05, 0, 42.30), (3.05, 0, 42.30)], 0.14, 10, brass, smooth=True)
for sx in (-0.52, 0.52):
    B.tube(f"bell_hanger_{sx}", [(sx, 0, 42.30), (sx * 0.55, 0, 41.85)], [0.085, 0.085], 8, brass, smooth=True)
# ring of warm votive lanterns around the bell so the chamber reads at night
for k in range(6):
    a = TAU * k / 6 + 0.25
    C.bead(f"belfry_lantern_glow_{k}", (math.cos(a) * 3.08, math.sin(a) * 3.08, 38.55 + 0.5 * math.sin(2 * a)), 0.21, glass_warm, (1, 1, 1.25), seg=8, rings=5)
# top octagonal entablature cornice
TA = 5.92
B.lathe("belfry_top_entablature", [(TA - 0.42, 42.55), (TA + 0.06, 42.62), (TA + 0.22, 42.84), (TA + 0.14, 43.06),
                                   (TA - 0.10, 43.18), (TA + 0.34, 43.38), (TA + 0.72, 43.66), (TA + 0.78, 43.96),
                                   (TA + 0.50, 44.16), (TA + 0.02, 44.26), (0.0, 44.26)], 48, wafer_trim, smooth=False,
        start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
C.poly_ring("belfry_top_rope_cream", 8, OCT_ROT, TA + 0.80, 43.82, 0.19, cream, sides=8)
C.poly_ring("belfry_top_rope_gold", 8, OCT_ROT, TA + 0.72, 43.45, 0.095, gold, sides=6)
for k in range(24):
    a = TAU * k / 24
    rr = (TA + 0.20) * poly_factor(a, 8, OCT_ROT)
    C.bead(f"belfry_entablature_bead_{k}", (math.cos(a) * rr, math.sin(a) * rr, 43.02), 0.165,
           [rose, cream, mint][k % 3], (1, 1, 0.9), seg=10, rings=6)


# ---------------------------------------------------------------------------
# 6. Steep octagonal hipped tile roof
# ---------------------------------------------------------------------------
C.set_collection("A06_Roof")
ROOF_Z0, ROOF_Z1 = 44.20, 60.45
EAVE_AP = 7.42


def roof_rap(t):
    return EAVE_AP * ((1.0 - t) ** 0.90)


def roof_z(t):
    return ROOF_Z0 + (ROOF_Z1 - ROOF_Z0) * (t ** 1.12)


# dark chocolate roof deck beneath the tiles
shell = [(roof_rap(i / 26) * 0.985, roof_z(i / 26) - 0.03) for i in range(27)]
B.lathe("roof_deck", [(EAVE_AP * 0.985, ROOF_Z0 - 0.20)] + shell, 48, choco, smooth=False,
        start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
# eave fascia and hanging gutter rope
eave_ap = roof_rap(0.015)
B.lathe("roof_eave_fascia", [(EAVE_AP * 0.97, ROOF_Z0 - 0.30), (EAVE_AP + 0.03, ROOF_Z0 - 0.18), (EAVE_AP + 0.06, ROOF_Z0 + 0.02),
                             (EAVE_AP * 0.97, ROOF_Z0 + 0.12)], 48, cocoa, smooth=False,
        start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
C.poly_ring("roof_eave_rope", 8, OCT_ROT, EAVE_AP + 0.09, ROOF_Z0 + 0.02, 0.16, cream, sides=8)
C.poly_ring("roof_eave_gold_bead", 8, OCT_ROT, EAVE_AP + 0.05, ROOF_Z0 - 0.17, 0.085, gold, sides=6)
field = C.radial_field(lambda t, a: roof_rap(t) * poly_factor(a, 8, OCT_ROT), roof_z)
C.tiled_field("roof_tiles", field, rows=11, cols=26, mat=[rose, rose, cream], lift=0.06, thick=0.14, scallop=0.62,
              stagger=True, wrap=True, v0=0.045, v1=1.0, nu=5)
# cream ridge rolls along each of the 8 hips
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    pts, rads = [], []
    for i in range(20):
        t = 0.02 + 0.95 * i / 19
        rr = roof_rap(t) / math.cos(OCT_ROT) + 0.16
        pts.append((math.cos(a) * rr, math.sin(a) * rr, roof_z(t) + 0.20))
        rads.append(0.21 - 0.10 * (i / 19))
    B.tube(f"roof_hip_roll_{k}", pts, rads, 8, cream, smooth=True)
    C.bead(f"roof_hip_eave_bead_{k}", (math.cos(a) * (EAVE_AP / math.cos(OCT_ROT) + 0.16), math.sin(a) * (EAVE_AP / math.cos(OCT_ROT) + 0.16), ROOF_Z0 + 0.20),
           0.30, gold, seg=12, rings=8)


# sleigh bells hanging at the eave corners
C.set_collection("A06b_EaveBells")
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    rr = EAVE_AP / math.cos(OCT_ROT) + 0.40
    bx, by, bz = math.cos(a) * rr, math.sin(a) * rr, ROOF_Z0 - 0.42
    B.tube(f"eave_bell_hanger_{k}", [(bx, by, bz + 0.55), (bx, by, bz + 0.26)], [0.07, 0.06], 7, brass, smooth=True)
    C.torus(f"eave_bell_loop_{k}", (bx, by, bz + 0.24), 0.12, 0.045, brass, segments=10, sides=5, axis="Y")
    B.lathe(f"eave_bell_{k}", [(0.0, 0.14), (0.12, 0.12), (0.22, 0.02), (0.28, -0.18), (0.38, -0.36), (0.47, -0.43),
                               (0.45, -0.50), (0.36, -0.42), (0.20, -0.16), (0.0, 0.14)], 14, copper,
            center=(bx, by, bz), smooth=True)
    C.bead(f"eave_bell_clapper_{k}", (bx, by, bz - 0.52), 0.09, brass, seg=8, rings=5)


# ---------------------------------------------------------------------------
# 7. Four gabled tiled dormers on the cardinal faces
# ---------------------------------------------------------------------------
C.set_collection("A07_Dormers")
for di, ang in enumerate([PI / 2, 0.0, PI, -PI / 2]):
    Nr = (math.cos(ang), math.sin(ang), 0.0)
    Tn = (-math.sin(ang), math.cos(ang), 0.0)
    zbase, ztop = 50.05, 52.80
    a_face = EAVE_AP * poly_factor(ang, 8, OCT_ROT)

    def r_face_at(z):
        t = max(0.0, min(0.999, ((z - ROOF_Z0) / (ROOF_Z1 - ROOF_Z0)) ** (1.0 / 1.12)))
        return roof_rap(t)

    r_front = r_face_at(zbase) + 0.92
    r_back = r_face_at(ztop) - 0.90
    rc, depth = (r_front + r_back) * 0.5, r_front - r_back
    zc = (zbase + ztop) * 0.5
    B.box(f"dormer_body_{di}", (Nr[0] * rc, Nr[1] * rc, zc), (2.16, depth, ztop - zbase), wafer_trim, rot=(0, 0, ang), bevel=0.08, segments=2)
    # pilasters at the dormer cheeks
    for s in (-1, 1):
        cpx = Nr[0] * (r_front - 0.04) + Tn[0] * s * 1.02
        cpy = Nr[1] * (r_front - 0.04) + Tn[1] * s * 1.02
        B.box(f"dormer_cheek_{di}_{s}", (cpx, cpy, zc + 0.05), (0.26, 0.34, ztop - zbase + 0.1), cocoa, rot=(0, 0, ang), bevel=0.05)
    C.opening(f"dormer_window_{di}", Nr[0] * r_front, Nr[1] * r_front, zbase + 0.42, ang, 1.06, 1.72, cream, glass_mat=glass_warm,
              kind="arch", border=0.14, depth=0.22, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=cocoa, keystone_mat=gold, arc_n=6, frame_bevel=0.022)
    # gable triangle in rose frosting
    O_g = (Nr[0] * (r_front + 0.02), Nr[1] * (r_front + 0.02), 0.0)
    tri = [(-1.05, ztop - 0.02), (1.05, ztop - 0.02), (0.0, ztop + 1.42)]
    B.extrude_poly(f"dormer_gable_{di}", tri, 0.24, rose, origin=O_g, U=Tn, V=(0, 0, 1), N=Nr, bevel=0.045)
    C.torus(f"dormer_gable_oculus_{di}", (Nr[0] * (r_front + 0.16), Nr[1] * (r_front + 0.16), ztop + 0.50), 0.25, 0.075, gold, segments=20, sides=8, axis="Y")
    # two tiled roof slopes of the little gable
    r_ext = r_front + 0.55
    zr, ze = ztop + 1.50, ztop - 0.24
    for s in (-1, 1):
        along = (Nr[0] * (r_ext - r_back), Nr[1] * (r_ext - r_back), 0.0)
        up = (Tn[0] * s * 1.30, Tn[1] * s * 1.30, zr - ze)
        O_s = (Tn[0] * s * 1.30 + Nr[0] * r_back, Tn[1] * s * 1.30 + Nr[1] * r_back, ze)
        normal = C.Vector(up).cross(C.Vector(along)).normalized()
        fld = C.slope_field(O_s, along, up, normal)
        C.tiled_field(f"dormer_tiles_{di}_{s}", fld, rows=3, cols=4, mat=[cream, rose], lift=0.085, thick=0.085,
                      scallop=0.52, stagger=False, wrap=False, v0=0.05, v1=0.95, nu=4)
        # bargeboard under the slope
        B.beam(f"dormer_bargeboard_{di}_{s}", O_s, (O_s[0] + up[0], O_s[1] + up[1], O_s[2] + up[2] + 0.02),
               0.20, 0.24, cream, up=normal, bevel=0.045)
    C.rope(f"dormer_ridge_{di}", [(Nr[0] * r_back, Nr[1] * r_back, zr + 0.10), (Nr[0] * r_ext, Nr[1] * r_ext, zr + 0.10)], 0.13, gold, sides=8)
    C.bead(f"dormer_ridge_finial_{di}", (Nr[0] * (r_ext - 0.02), Nr[1] * (r_ext - 0.02), zr + 0.22), 0.24, gold, seg=12, rings=8)
    C.dollop(f"dormer_keystone_{di}", (Nr[0] * (r_front + 0.30), Nr[1] * (r_front + 0.30), ztop + 0.0), 0.22, cream, seg=8)


# ---------------------------------------------------------------------------
# 8. Sugar-spiral finial, gold orb and arrow weathervane
# ---------------------------------------------------------------------------
C.set_collection("A08_Finial")
B.lathe("finial_collar", [(1.05, 60.30), (1.22, 60.48), (1.22, 60.72), (0.88, 60.90), (0.62, 61.06), (0.62, 61.28),
                          (0.86, 61.44), (0.86, 61.62), (0.50, 61.80), (0.30, 61.86)], 28, gold, smooth=True)
B.lathe("finial_meringue_spire", [(0.42, 61.72), (0.50, 62.06), (0.46, 62.6), (0.42, 63.25), (0.36, 64.0), (0.28, 64.75),
                                  (0.20, 65.45), (0.12, 66.05), (0.05, 66.55), (0.0, 66.85)], 22, cream, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.17 * math.cos(5 * a + 1.55 * (z - 62.0)) * min(1.0, max(0.0, (66.8 - z) / 4.0)))
C.torus("finial_spire_ring", (0, 0, 62.10), 0.51, 0.095, gold, segments=24, sides=8)
C.bead("finial_gold_orb", (0, 0, 67.15), 0.36, gold, seg=18, rings=11)
# weathervane rod
B.tube("weathervane_rod", [(0, 0, 67.30), (0, 0, 69.0), (0, 0, 70.7)], [0.085, 0.065, 0.045], 8, brass, smooth=True)
C.bead("weathervane_collar", (0, 0, 68.85), 0.13, brass, seg=12, rings=8)
C.bead("weathervane_top", (0, 0, 70.78), 0.15, gold, seg=12, rings=8)
# four-point sugar star + arrow vane in the XZ plane, facing front
C.star_plate("weathervane_star", (0, 0.0, 69.55), (1, 0, 0), (0, 0, 1), (0, 1, 0), 4, 1.05, 0.34, 0.12, gold, rot=PI / 4, bevel=0.035)
arrow = [(-1.55, 0.0), (-0.95, 0.20), (0.62, 0.20), (0.62, 0.36), (1.62, 0.0), (0.62, -0.36), (0.62, -0.20), (-0.95, -0.20)]
B.extrude_poly("weathervane_arrow", arrow, 0.13, brass, origin=(0, -0.12, 69.55), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035)
C.bead("weathervane_star_boss", (0, 0.10, 69.55), 0.21, copper, seg=14, rings=9)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("A_Export")
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (57.0, 95.0, 30.0), "target": (0.0, 0.0, 35.6), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.36, 0.22, 0.27), sky=(0.55, 0.41, 0.60), sun_energy=3.6, exposure=0.34))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
