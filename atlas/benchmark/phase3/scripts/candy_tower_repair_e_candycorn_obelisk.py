"""Phase3_CandyTowerE - Candy-Corn Obelisk (Blender 5.3.1).

A broad octagonal three-step plinth with eight little candy-corn corner pylons
carries a 58 m tall waisted, 24-ribbed faceted obelisk in three glazed candy-corn
zones (yellow base, orange waist, sugar-white spire).  Eight stepped fin
buttresses with gilded crests clasp the shaft, three broad candy-band helical
ribbons spiral from foot to crown, pointed lancet slit windows and rose oculi
pierce the zones, and a segmented crystal-corn crown of yellow, orange and white
shards (with a giant three-segment candy-corn central spire) tops the tower at
~77.8 m.  +Y is the front.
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
from candy_tower_repair_common import PI, TAU, Vector, poly_factor  # noqa: E402

B = C.B
NAME = "Phase3_CandyTowerE"
ROOT = C.setup(NAME, seed=3311)

# ---------------------------------------------------------------------------
# Materials (15)
# ---------------------------------------------------------------------------
cream = C.pbr_j("ctE_frosting_cream", "frosting_cream", uv_tile=2.8, normal_strength=0.7)
wafer = C.pbr_j("ctE_wafer", "wafer_biscuit", uv_tile=2.8, normal_strength=1.1)
cocoa = C.pbr_j("ctE_cocoa", "cocoa_biscuit", uv_tile=2.4, normal_strength=1.0)
choco = C.pbr_j("ctE_chocolate", "chocolate_wood", uv_tile=2.0, normal_strength=0.9)
corn_band = C.pbr_j("ctE_candycorn_band", "candycorn", uv_tile=2.4, rough=0.24, normal_strength=0.8)
yellow = C.flat("ctE_corn_yellow", (0.98, 0.72, 0.08), rough=0.22, coat=0.45)
orange = C.flat("ctE_corn_orange", (0.97, 0.39, 0.04), rough=0.22, coat=0.45)
white = C.flat("ctE_corn_white", (0.98, 0.94, 0.82), rough=0.20, coat=0.50)
gold = C.flat("ctE_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctE_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
glass_warm = C.flat("ctE_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=2.7)
glass_rose = C.flat("ctE_window_rose", (1.0, 0.44, 0.56), rough=0.14, emit_color=(1.0, 0.24, 0.36), emit_strength=2.2)
glass_dim = C.flat("ctE_window_dark", (0.07, 0.03, 0.04), rough=0.18, metal=0.25)
cherry = C.flat("ctE_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
porcelain = C.flat("ctE_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)

OCT_ROT = PI / 8
Z0, Z1 = 2.20, 57.80
BODY_PTS = [(0.00, 5.94), (0.10, 5.58), (0.20, 5.10), (0.32, 4.62), (0.44, 4.28), (0.55, 4.20),
            (0.64, 4.34), (0.72, 4.54), (0.80, 4.50), (0.88, 4.16), (0.94, 3.64), (1.00, 2.82)]
FINS = 24
RIB_TWIST = 0.25


def r_body_t(t):
    t = max(0.0, min(1.0, t))
    for (t0, r0), (t1, r1) in zip(BODY_PTS, BODY_PTS[1:]):
        if t <= t1:
            s = (t - t0) / (t1 - t0)
            s = s * s * (3 - 2 * s)
            return r0 + (r1 - r0) * s
    return BODY_PTS[-1][1]


def r_body(z):
    return r_body_t((z - Z0) / (Z1 - Z0))


def rib_shape(a, z):
    return 1.0 + 0.062 * math.cos(FINS * a + RIB_TWIST * z)


# ---------------------------------------------------------------------------
# 1. Broad octagonal stepped plinth with sugar-corn corner pylons
# ---------------------------------------------------------------------------
C.set_collection("E01_Plinth")
for i, (R, z0, z1, mat, rope) in enumerate([(8.80, 0.0, 0.68, cocoa, gold), (8.12, 0.68, 1.46, wafer, orange), (7.44, 1.46, 2.24, cream, gold)]):
    ap = R * math.cos(OCT_ROT)
    prof = [(0.0, z0), (ap - 0.04, z0), (ap, z0 + 0.12), (ap, z1 - 0.10), (ap - 0.05, z1), (0.0, z1)]
    B.lathe(f"plinth_step_{i}", prof, 64, mat, smooth=False, start_angle=OCT_ROT, radial_fn=C.poly_radial(8, OCT_ROT))
    C.poly_ring(f"plinth_rope_{i}", 8, OCT_ROT, ap + 0.035, z1 - 0.14, 0.115, rope, sides=7, samples=56)
for k in range(8):
    a = OCT_ROT + k * TAU / 8
    vx, vy = 6.92 * math.cos(a), 6.92 * math.sin(a)
    B.box(f"pylon_plinth_{k}", (vx, vy, 2.42), (1.06, 1.06, 0.38), choco, rot=(0, 0, a), bevel=0.06, segments=1)
    B.box(f"pylon_plinth_top_{k}", (vx, vy, 2.66), (0.92, 0.92, 0.14), gold, rot=(0, 0, a), bevel=0.045, segments=1)
    # three stacked glossy candy-corn bands, like a little obelisk pylon
    for bi, (zb, zt, rm, mat) in enumerate([(2.72, 3.78, 0.40, yellow), (3.78, 4.62, 0.31, orange), (4.62, 5.30, 0.21, white)]):
        B.lathe(f"pylon_band_{k}_{bi}", [(rm * 0.92, zb), (rm, zb + 0.06), (rm * (0.95 - 0.04 * bi), zt - 0.05), (rm * 0.82, zt)], 8,
                mat, center=(vx, vy, 0), smooth=False, start_angle=PI / 8)
        if bi < 2:
            C.torus(f"pylon_ring_{k}_{bi}", (vx, vy, zt), rm * 0.98, 0.045, gold, segments=14, sides=5)
    C.bead(f"pylon_tip_{k}", (vx, vy, 5.40), 0.17, gold, seg=10, rings=6)
# corner sugar kisses along the top step edges between the pylons
for k in range(8):
    a2 = OCT_ROT + (k + 0.5) * TAU / 8
    rr = 7.44 * math.cos(OCT_ROT) * 0.94
    C.dollop(f"plinth_kiss_{k}", (rr * math.cos(a2), rr * math.sin(a2), 2.23), 0.26, [orange, white, yellow][k % 3], seg=7)
# front stoop
for i, (cy, w, ztop) in enumerate([(7.22, 4.0, 2.24), (7.80, 4.5, 1.62), (8.28, 4.8, 1.02)]):
    B.box(f"stoop_{i}", (0, cy, ztop - 0.30), (w, 0.68, 0.60), cream if i % 2 == 0 else wafer, bevel=0.07, segments=1)
    B.box(f"stoop_nose_{i}", (0, cy + 0.35, ztop - 0.04), (w + 0.06, 0.13, 0.11), [gold, orange, gold][i], bevel=0.04, segments=1)

# ---------------------------------------------------------------------------
# 2. Ribbed, faceted, waisted three-zone shaft
# ---------------------------------------------------------------------------
C.set_collection("E02_Shaft")
ZONES = [(Z0, 22.50, yellow), (22.50, 42.50, orange), (42.50, Z1, white)]
for zi, (za, zb, mat) in enumerate(ZONES):
    prof = []
    n = 15
    for i in range(n + 1):
        z = za + (zb - za) * i / n
        prof.append((r_body(z) - (0.02 if i == 0 else 0.0), z))
    B.lathe(f"obelisk_zone_{zi}", prof, 72, mat, smooth=True, radial_fn=lambda a, j, z: rib_shape(a, z))
# sixteen gilded rib crests following the 24 ribs up the whole shaft
for k in range(16):
    pts, rads = [], []
    n = 26
    for i in range(n):
        s = i / (n - 1)
        z = 3.15 + (56.9 - 3.15) * s
        a = (TAU * k - RIB_TWIST * z) / FINS
        rr = r_body(z) * (1.0 + 0.062) + 0.035
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
        rads.append(0.115 - 0.035 * s)
    B.tube(f"rib_crest_{k}", pts, rads, 6, gold, smooth=True)
# zone collars: gilded moulded rings with sugar rope piping
for i, (zc, main_mat, rope_mat, wide) in enumerate([(22.50, gold, porcelain, 0.46), (32.05, porcelain, gold, 0.36), (42.50, gold, porcelain, 0.46), (56.95, porcelain, gold, 0.55)]):
    r = r_body(zc)
    prof = [(r - 0.16, zc - wide - 0.12), (r + 0.22, zc - wide), (r + 0.36, zc - wide * 0.55), (r + 0.28, zc - 0.10),
            (r + 0.50, zc), (r + 0.62, zc + wide * 0.35), (r + 0.52, zc + wide * 0.8), (r + 0.20, zc + wide + 0.08), (r - 0.14, zc + wide + 0.14)]
    B.lathe(f"zone_collar_{i}", prof, 80, main_mat, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.050 * math.cos(FINS * a + 0.22 * j))
    C.torus(f"zone_collar_rope_{i}", (0, 0, zc + wide * 0.38), r + 0.63, 0.135, rope_mat, segments=64, sides=7)
    for d in range(16):
        a = TAU * d / 16 + PI / 16
        C.bead(f"zone_collar_bead_{i}_{d}", (math.cos(a) * (r + 0.58), math.sin(a) * (r + 0.58), zc + wide * 0.86), 0.14,
               [orange, white, yellow][(d + i) % 3], (1, 1, 0.9), seg=7, rings=4)

# ---------------------------------------------------------------------------
# 3. Spiral candy-corn banding ribbons + gilded fillet spirals
# ---------------------------------------------------------------------------
C.set_collection("E03_SpiralBands")
BAND_TURNS = 1.12
for i in range(3):
    ph = TAU * i / 3
    pts, nrm, widths = [], [], []
    n = 62
    for j in range(n):
        s = j / (n - 1)
        z = 3.25 + (56.2 - 3.25) * s
        a = ph + TAU * BAND_TURNS * s
        rr = r_body(z) * (1.0 + 0.062) + 0.10
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
        nrm.append((math.cos(a), math.sin(a), 0.0))
        widths.append(1.34 * (1.0 - 0.52 * s) * (0.60 + 0.40 * math.sin(PI * (0.08 + 0.86 * s)) ** 0.5))
    C.swept_ribbon(f"candy_corn_band_{i}", pts, nrm, 1.34, 0.34, corn_band, widths=widths, smooth=False, bevel=0.055)
for i in range(3):
    ph = TAU * (i + 0.5) / 3
    pts = []
    for j in range(64):
        s = j / 63
        z = 4.2 + (55.4 - 4.2) * s
        a = ph + TAU * BAND_TURNS * s
        rr = r_body(z) * (1.0 + 0.062) + 0.17
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
    B.tube(f"band_fillet_{i}", pts, 0.095, 6, gold, smooth=True)


# ---------------------------------------------------------------------------
# 4. Eight stepped fin buttresses with gilt crests and caps
# ---------------------------------------------------------------------------
C.set_collection("E04_FinButtresses")


def fin_stage(name, ang, za, zb, p_bot, p_top, mat, thick=0.74, n=9):
    ca, sa = math.cos(ang), math.sin(ang)
    U = (ca, sa, 0.0)
    N = (-sa, ca, 0.0)
    pts_out = []
    for i in range(n + 1):
        s = i / n
        z = za + (zb - za) * s
        rho = r_body(min(z, Z1)) + p_bot + (p_top - p_bot) * (s ** 1.25)
        pts_out.append((rho, z))
    pts_in = []
    for i in range(n, -1, -1):
        s = i / n
        z = za + (zb - za) * s
        rho = r_body(min(z, Z1)) - 0.80
        pts_in.append((rho, z))
    poly = pts_out + pts_in
    obj = B.extrude_poly(name, poly, thick, mat, origin=(0, 0, 0), U=U, V=(0, 0, 1), N=N, bevel=0.055, segments=1)
    # gilded crest following the outer fin edge
    crest = [(rho * ca, rho * sa, z + 0.03) for rho, z in pts_out]
    B.tube(name + "_crest", crest, 0.10, 6, gold, smooth=True)
    # cream/gold set-off cap at the top of the stage
    rho_t = pts_out[-1][0]
    B.box(name + "_cap", (ca * rho_t, sa * rho_t, zb + 0.07), (thick + 0.28, 0.42, 0.26), porcelain if mat is not orange else cream,
          rot=(0, 0, ang), bevel=0.07, segments=1)
    C.bead(name + "_capbead", (ca * (rho_t + 0.08), sa * (rho_t + 0.08), zb + 0.16), 0.18, gold, seg=9, rings=5)
    return obj


for j in range(8):
    ang = PI / 8 + j * PI / 4
    fin_stage(f"fin_{j}_lower", ang, 2.10, 22.40, 1.42, 0.20, yellow)
    fin_stage(f"fin_{j}_middle", ang, 22.46, 42.40, 1.05, 0.18, orange)
    fin_stage(f"fin_{j}_upper", ang, 42.46, 47.90, 0.66, 0.04, white, thick=0.62, n=6)
    # bottom plinth foot for each fin
    B.box(f"fin_foot_{j}", (math.cos(ang) * 6.95, math.sin(ang) * 6.95, 2.36), (1.25, 1.55, 0.44), choco, rot=(0, 0, ang), bevel=0.07, segments=1)


# ---------------------------------------------------------------------------
# 5. Slit lancet windows, rose oculi and grand pointed portal
# ---------------------------------------------------------------------------
C.set_collection("E05_Windows")


def add_window(tag, ang, zc, w, h, frame=porcelain, glass=None, border=0.15, kind="pointed", depth=0.28):
    rr = r_body(zc) * 1.060
    rr2 = r_body(zc - h / 2) * 1.060
    px, py = math.cos(ang) * max(rr, rr2), math.sin(ang) * max(rr, rr2)
    return C.opening(tag, px, py, zc - h / 2, ang, w, h, frame, glass_mat=glass or glass_warm, kind=kind,
                     border=border, depth=depth, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=gold, keystone_mat=gold,
                     arc_n=4, frame_bevel=0.016, embed=0.20, pointed_ratio=0.94)


# yellow zone
for q in range(8):
    add_window(f"window_yellow_{q}", PI / 2 + q * PI / 4, 12.6, 0.72, 3.9, frame=porcelain, glass=glass_warm)
for q in range(4):
    add_window(f"window_low_{q}", PI / 4 + q * PI / 2, 19.3, 0.60, 2.9, frame=cream, glass=glass_warm)
# orange zone
for q in range(4):
    add_window(f"window_orange_hi_{q}", PI / 2 + q * PI / 2, 39.0, 0.66, 3.7, frame=porcelain, glass=glass_warm)
for q in range(4):
    add_window(f"window_orange_lo_{q}", PI / 4 + q * PI / 2, 28.2, 0.66, 3.9, frame=porcelain, glass=glass_warm)
for q in range(4):
    add_window(f"window_orange_mid_{q}", PI / 2 + q * PI / 2, 27.4, 0.52, 2.6, frame=gold, glass=glass_warm, border=0.12)
# sugar-white zone
for q in range(4):
    add_window(f"window_white_lo_{q}", PI / 4 + q * PI / 2, 46.6, 0.58, 3.0, frame=gold, glass=glass_warm, border=0.13)
for q in range(4):
    add_window(f"window_white_hi_{q}", PI / 2 + q * PI / 2, 52.7, 0.54, 2.9, frame=gold, glass=glass_warm, border=0.13)
# rose oculi in the waist and near the crown
for q, ang in enumerate([PI / 2, 0.0, PI, -PI / 2]):
    rr = r_body(35.2) * 1.062
    C.opening(f"oculus_waist_{q}", math.cos(ang) * rr, math.sin(ang) * rr, 34.35, ang, 1.56, 1.56, gold, glass_mat=glass_rose,
              kind="round", border=0.17, depth=0.28, mull_mat=choco, bars_v=1, bars_h=1, sill_mat=None, keystone_mat=gold,
              arc_n=6, frame_bevel=0.02, embed=0.12)
for q, ang in enumerate([PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4]):
    rr = r_body(55.2) * 1.060
    C.opening(f"oculus_crown_{q}", math.cos(ang) * rr, math.sin(ang) * rr, 54.6, ang, 0.95, 0.95, porcelain, glass_mat=glass_warm,
              kind="round", border=0.13, depth=0.24, mull_mat=choco, bars_v=1, bars_h=0, arc_n=4, frame_bevel=0.012, embed=0.12)

# grand front portal: chevron candy-corn arch layers around a pointed chocolate door
C.set_collection("E06_Portal")
DOOR_AP = r_body(4.95) * 1.060
PW, PH, PZB, PB = 2.42, 5.05, 2.22, 0.36
pa = PI / 2
Np = Vector((0, 1, 0))
Up = Vector((-1, 0, 0))
for layer, (off, thick, mat, dep) in enumerate([(PB, 0.17, orange, 0.44), (PB + 0.17, 0.16, gold, 0.39), (PB + 0.33, 0.17, white, 0.34)]):
    inner = C.pointed_arch_pts(PW + 2 * (off + 0.01), PH + 2 * (off + 0.01), 8, ratio=0.94)
    outer = C.pointed_arch_pts(PW + 2 * (off + thick), PH + 2 * (off + thick), 8, ratio=0.94)
    C.frame_ring(f"portal_chevron_{layer}", (0, DOOR_AP + 0.02, PZB), Up, (0, 0, 1), Np, outer, inner, dep, mat, bevel=0.032)
C.opening("grand_portal", 0.0, DOOR_AP, PZB, pa, PW, PH, porcelain, glass_mat=choco, kind="pointed", border=PB, depth=0.58,
          mull_mat=choco, bars_v=1, bars_h=2, sill_mat=gold, keystone_mat=orange, arc_n=8, frame_bevel=0.05, mull_size=0.12,
          glass_off=0.03, glass_thick=0.20, embed=0.02, pointed_ratio=0.94)
for sx in (-0.56, 0.56):
    for zc, hh in ((3.32, 1.22), (4.80, 1.34)):
        B.box(f"e_door_panel_{sx}_{zc}", (sx, DOOR_AP + 0.32, zc), (0.82, 0.10, hh), cocoa, bevel=0.05, segments=1)
        B.box(f"e_door_inlay_{sx}_{zc}", (sx, DOOR_AP + 0.375, zc), (0.54, 0.06, hh * 0.64), [yellow, orange][zc > 4], bevel=0.035, segments=1)
for sx in (-0.18, 0.18):
    C.torus(f"e_door_handle_{sx}", (sx, DOOR_AP + 0.49, 4.0), 0.17, 0.047, gold, segments=16, sides=6, axis="Y")
    C.bead(f"e_door_boss_{sx}", (sx, DOOR_AP + 0.47, 4.18), 0.085, gold, seg=9, rings=5)
C.bead("portal_keystone_crystal", (0.0, DOOR_AP + 0.62, PZB + PH + PB + 0.32), 0.34, orange, (0.82, 0.82, 1.35), seg=12, rings=8)
C.torus("portal_keystone_bezel", (0.0, DOOR_AP + 0.60, PZB + PH + PB + 0.32), 0.35, 0.075, gold, segments=18, sides=6, axis="Y")


# ---------------------------------------------------------------------------
# 7. Segmented crystal-corn crown and central three-segment obelisk spire
# ---------------------------------------------------------------------------
C.set_collection("E07_CrystalCrown")
CROWN_Z = 57.86
B.lathe("crown_gold_foot", [(2.35, CROWN_Z - 0.10), (2.95, CROWN_Z + 0.08), (3.20, CROWN_Z + 0.34), (3.10, CROWN_Z + 0.56), (2.72, CROWN_Z + 0.72), (2.30, CROWN_Z + 0.76)],
        48, gold, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(16 * a))
C.torus("crown_foot_rope", (0, 0, CROWN_Z + 0.34), 3.24, 0.135, porcelain, segments=56, sides=6)
for k in range(16):
    a = TAU * k / 16
    C.bead(f"crown_foot_jewel_{k}", (math.cos(a) * 3.00, math.sin(a) * 3.00, CROWN_Z + 0.70), 0.19, [glass_warm, orange, glass_rose, white][k % 4], (1, 1, 1.1), seg=8, rings=5)


def crystal_stack(name, base, direction, total_len, radius, mat, segs=2, sides=5, bend=(0, 0, 0), twist=0.35, seed=1):
    """A segmented crystal shard: stacked faceted pieces with gold collars."""
    base = Vector(base)
    d = Vector(direction).normalized()
    bendv = Vector(bend)
    cur = base.copy()
    seg_len = total_len / segs
    for s in range(segs):
        f = 1.0 - 0.24 * s
        dd = (d + bendv * ((s + 0.4) / segs) * 0.55).normalized()
        C.crystal(f"{name}_seg{s}", tuple(cur), tuple(dd), seg_len * (1.06 if s == segs - 1 else 1.0), radius * f, sides, mat,
                  seed=seed + s * 7, bend=tuple(bendv * (0.20 if s == segs - 1 else 0.05)), twist=twist, tip_ratio=0.22, rough=0.08)
        # advance to the next segment base
        cur = Vector(cur) + dd * (seg_len * 0.46)
        if s < segs - 1:
            nxt = (d + bendv * ((s + 1.4) / segs) * 0.55).normalized()
            C.torus(f"{name}_collar{s}", tuple(cur), radius * f * 0.86, radius * 0.13, gold, segments=14, sides=5,
                    axis="Z") if abs(dd.z) > 0.95 else C.bead(f"{name}_collar{s}", tuple(cur), radius * f * 0.92, gold, seg=10, rings=6)


# outer ring: 10 yellow shards splayed outward
for k in range(10):
    a = TAU * k / 10 + 0.16
    base = (math.cos(a) * 2.10, math.sin(a) * 2.10, CROWN_Z + 0.25)
    direction = (math.cos(a) * 0.50, math.sin(a) * 0.50, 1.0)
    bend = (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.25)
    crystal_stack(f"crystal_yellow_{k}", base, direction, 7.3 + 0.5 * math.sin(k * 2.1), 0.62, yellow, segs=2, sides=5,
                  bend=bend, twist=0.32, seed=8800 + k)
# middle ring: 8 orange shards
for k in range(8):
    a = TAU * k / 8 + 0.55
    base = (math.cos(a) * 1.42, math.sin(a) * 1.42, CROWN_Z + 0.42)
    direction = (math.cos(a) * 0.27, math.sin(a) * 0.27, 1.0)
    bend = (math.cos(a) * 0.32, math.sin(a) * 0.32, 0.18)
    crystal_stack(f"crystal_orange_{k}", base, direction, 9.8 + 0.6 * math.cos(k * 1.7), 0.60, orange, segs=2, sides=5,
                  bend=bend, twist=0.30, seed=8850 + k)
# inner ring: 6 sugar-white shards
for k in range(6):
    a = TAU * k / 6 + 0.2
    base = (math.cos(a) * 0.76, math.sin(a) * 0.76, CROWN_Z + 0.52)
    direction = (math.cos(a) * 0.13, math.sin(a) * 0.13, 1.0)
    bend = (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.10)
    crystal_stack(f"crystal_white_{k}", base, direction, 12.0 + 0.5 * math.sin(k * 2.3), 0.52, white, segs=2, sides=6,
                  bend=bend, twist=0.28, seed=8900 + k)
# central giant candy-corn obelisk spire: yellow -> orange -> white
spire_base = Vector((0.0, 0.0, CROWN_Z + 0.20))
C.crystal("spire_yellow", tuple(spire_base), (0.012, 0.006, 1.0), 7.0, 1.02, 6, yellow, seed=8960, bend=(0.03, 0.0, 0.0), twist=0.34, tip_ratio=0.16, rough=0.05)
C.torus("spire_collar_low", (0.02, 0.01, CROWN_Z + 3.42), 0.89, 0.14, gold, segments=24, sides=6)
C.crystal("spire_orange", (0.02, 0.01, CROWN_Z + 3.36), (0.016, 0.008, 1.0), 7.2, 0.74, 6, orange, seed=8961, bend=(0.16, 0.05, 0.0), twist=0.34, tip_ratio=0.16, rough=0.05)
C.torus("spire_collar_mid", (0.075, 0.03, CROWN_Z + 6.76), 0.62, 0.115, gold, segments=22, sides=6)
C.crystal("spire_white", (0.075, 0.03, CROWN_Z + 6.70), (0.05, 0.02, 1.0), 7.1, 0.52, 6, white, seed=8962, bend=(0.42, 0.12, 0.0), twist=0.36, tip_ratio=0.16, rough=0.05)
C.bead("spire_tip_jewel", (0.58, 0.18, CROWN_Z + 13.35), 0.20, glass_warm, seg=12, rings=8)
C.bead("spire_tip_bead", (0.64, 0.21, CROWN_Z + 13.72), 0.14, gold, seg=10, rings=6)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("E_Export")
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (62.0, 104.0, 34.0), "target": (0.0, 0.0, 38.6), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.32, 0.22, 0.22), sky=(0.55, 0.42, 0.55), sun_energy=3.6, exposure=0.22, sun_color=(1.0, 0.86, 0.72)))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
