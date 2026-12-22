"""Phase3_CandyTowerC - Licorice Spiral Spire (Blender 5.3.1).

A genuinely twisted faceted decagonal mass alternating licorice-black and
rose-frosting facets, four broad helical ribbon ribs winding up the real
surface, two thin gilded spiral pipes, three stacked oval balconies with turned
balustrades, inset arched windows, a wavy licorice witch-hat brim and a crooked
candy-corn tiled hat (yellow / orange / cream scallop tiles) curling at the tip,
crowned by an eight-point star finial.  +Y is the front.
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
from candy_tower_repair_common import PI, TAU, Vector  # noqa: E402

B = C.B
NAME = "Phase3_CandyTowerC"
ROOT = C.setup(NAME, seed=3309)

# ---------------------------------------------------------------------------
# Materials (17)
# ---------------------------------------------------------------------------
licorice = C.pbr_j("ctC_licorice_black", "licorice", uv_tile=2.6, rough=0.40, normal_strength=0.9)
rose = C.pbr_j("ctC_frosting_rose", "frosting_rose", uv_tile=2.4, normal_strength=0.6)
cream = C.pbr_j("ctC_frosting_cream", "frosting_cream", uv_tile=2.4, normal_strength=0.6)
mint = C.pbr_j("ctC_frosting_mint", "frosting_mint", uv_tile=2.4, normal_strength=0.6)
wafer = C.pbr_j("ctC_wafer", "wafer_biscuit", uv_tile=2.6, normal_strength=1.1)
cocoa = C.pbr_j("ctC_cocoa", "cocoa_biscuit", uv_tile=2.4, normal_strength=1.0)
choco = C.pbr_j("ctC_chocolate", "chocolate_wood", uv_tile=2.0, normal_strength=0.9)
gold = C.flat("ctC_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctC_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
tile_yellow = C.flat("ctC_corn_yellow", (0.98, 0.74, 0.10), rough=0.22, coat=0.45)
tile_orange = C.flat("ctC_corn_orange", (0.96, 0.40, 0.05), rough=0.22, coat=0.45)
tile_white = C.flat("ctC_corn_white", (0.98, 0.94, 0.82), rough=0.22, coat=0.45)
glass_warm = C.flat("ctC_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=2.5)
glass_rose = C.flat("ctC_window_rose", (1.0, 0.44, 0.56), rough=0.14, emit_color=(1.0, 0.24, 0.36), emit_strength=2.2)
cherry = C.flat("ctC_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
porcelain = C.flat("ctC_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)

# ---------------------------------------------------------------------------
# Twisted geometry parameters
# ---------------------------------------------------------------------------
SIDES = 10
STEP = TAU / SIDES
BZ0, BZ1 = 2.25, 48.30
R0, R1 = 5.95, 2.55
TW = 4.15                      # total twist (radians) of the faceted mass
BULGE = 0.52
T_DOOR = 0.055
ROT0 = PI / 2 - PI / SIDES - TW * T_DOOR
RIBBON_TURNS = 1.32            # extra helical turns of the ribbons beyond the mass twist
H_ANG = RIBBON_TURNS * TAU


def body_t(z):
    return max(0.0, min(1.0, (z - BZ0) / (BZ1 - BZ0)))


def body_r(z):
    t = body_t(z)
    return R0 + (R1 - R0) * t + BULGE * math.sin(PI * t)


def body_rot(z):
    return ROT0 + TW * body_t(z)


def face_angle(k, z):
    return body_rot(z) + PI / SIDES + STEP * k


def twisted_mass(name, z0, z1, r0, r1, sides, twist, rings, mat_a, mat_b, bulge, rot0):
    verts, faces, fmat = [], [], []
    for j in range(rings + 1):
        t = j / rings
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t + bulge * math.sin(PI * t)
        ao = rot0 + twist * t
        for k in range(sides):
            a = ao + TAU * k / sides
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(rings):
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((j * sides + k, j * sides + k2, (j + 1) * sides + k2, (j + 1) * sides + k))
            fmat.append(1 if k % 2 == 1 else 0)
    faces.append(tuple(reversed(range(sides))))
    fmat.append(0)
    faces.append(tuple(rings * sides + k for k in range(sides)))
    fmat.append(1)
    obj = B.mesh_obj(name, verts, faces, mat_a, smooth=False)
    obj.data.materials.append(mat_b)
    for p, mi in zip(obj.data.polygons, fmat):
        p.material_index = mi
    return obj


# ---------------------------------------------------------------------------
# 1. Stepped wafer & licorice plinth with piped borders and stoop
# ---------------------------------------------------------------------------
C.set_collection("C01_Plinth")
for i, (R, z0, z1, mat) in enumerate([(8.78, 0.0, 0.62, wafer), (8.05, 0.62, 1.40, cocoa), (7.34, 1.40, 2.24, cream)]):
    prof = [(0.0, z0), (R - 0.04, z0), (R, z0 + 0.10), (R + 0.015, z1 - 0.14), (R - 0.05, z1), (0.0, z1)]
    B.lathe(f"plinth_tier_{i}", prof, 72, mat, smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.018 * math.cos(36 * a))
    C.torus(f"plinth_rope_{i}", (0, 0, z1 - 0.14), R + 0.035, 0.115, rose if i == 1 else choco, segments=64, sides=6)
for k in range(20):
    a = TAU * k / 20
    C.dollop(f"plinth_kiss_{k}", (7.10 * math.cos(a), 7.10 * math.sin(a), 2.23), 0.27, rose if k % 2 else cream, seg=8)
# front stoop
for i, (cy, w, ztop) in enumerate([(7.15, 3.6, 2.24), (7.75, 4.1, 1.70), (8.26, 4.4, 1.08)]):
    B.box(f"stoop_{i}", (0, cy, ztop - 0.32), (w, 0.68, 0.64), cream if i % 2 == 0 else wafer, bevel=0.07, segments=1)
    B.box(f"stoop_nose_{i}", (0, cy + 0.35, ztop - 0.04), (w + 0.06, 0.13, 0.11), rose, bevel=0.04, segments=1)

# ---------------------------------------------------------------------------
# 2. Twisted faceted licorice & rose mass
# ---------------------------------------------------------------------------
C.set_collection("C02_TwistedMass")
twisted_mass("twisted_core", BZ0, BZ1, R0, R1, SIDES, TW, 36, licorice, rose, BULGE, ROT0)
# dark licorice base drum / ruffle and the upper licorice collar
B.lathe("core_foot_ruffle", [(body_r(2.25) - 0.15, 2.22), (body_r(2.35) + 0.30, 2.34), (body_r(2.7) + 0.36, 2.62),
                             (body_r(3.05) + 0.24, 2.96), (body_r(3.3) + 0.30, 3.20), (body_r(3.55) - 0.05, 3.42)],
        56, licorice, smooth=True, start_angle=ROT0 + PI / SIDES, radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(10 * a + 0.5 * z))
C.torus("core_foot_rope", (0, 0, 3.50), body_r(3.5) + 0.24, 0.17, rose, segments=56, sides=7)
C.torus("core_foot_gold", (0, 0, 3.70), body_r(3.72) + 0.22, 0.065, gold, segments=56, sides=6)

# ---------------------------------------------------------------------------
# 3. Helical ribbon ribs and thin gilded spiral pipes
# ---------------------------------------------------------------------------
C.set_collection("C03_HelicalRibbons")
COS_H = math.cos(PI / SIDES)


def ribbon_point(z, phase, h_ang, extra=0.05):
    """Surface-following point of a helix that winds across the twisted facets."""
    t = body_t(z)
    a = ROT0 + TW * t + PI / SIDES + phase + h_ang * t
    rel = (a - (ROT0 + TW * t + PI / SIDES)) % STEP
    delta = rel - STEP * 0.5
    rr = body_r(z) * COS_H / math.cos(delta) + extra
    return (math.cos(a) * rr, math.sin(a) * rr, z), a


ribbon_specs = [(0.0, rose, 0.98, 0.36), (PI / 2, gold, 0.82, 0.30), (PI, cream, 0.98, 0.36), (3 * PI / 2, rose, 0.82, 0.32)]
for i, (ph, mat, w0, dep) in enumerate(ribbon_specs):
    pts, nrm, widths = [], [], []
    n = 46
    for j in range(n):
        s = j / (n - 1)
        z = 3.55 + (47.35 - 3.55) * s
        p, a = ribbon_point(z, ph, H_ANG, 0.06 if mat is not gold else 0.10)
        pts.append(p)
        nrm.append((math.cos(a), math.sin(a), 0.0))
        widths.append(w0 * (1.0 - 0.42 * s) * (0.55 + 0.45 * math.sin(PI * (0.08 + 0.86 * s)) ** 0.5))
    C.swept_ribbon(f"helical_ribbon_{i}", pts, nrm, w0, dep, mat, widths=widths, smooth=False, bevel=0.055)
for i, (ph, mat, rad) in enumerate([(PI / 4, gold, 0.085), (3 * PI / 4, cream, 0.075), (5 * PI / 4, mint, 0.07)]):
    pts = []
    for j in range(52):
        s = j / 51
        z = 5.2 + (46.0 - 5.2) * s
        p, a = ribbon_point(z, ph, H_ANG * 0.985, 0.16)
        pts.append(p)
    B.tube(f"spiral_pipe_{i}", pts, rad, 6, mat, smooth=True)


# ---------------------------------------------------------------------------
# 4. Stringcourse collars and three stacked oval balconies
# ---------------------------------------------------------------------------
C.set_collection("C04_Balconies")
BALCONIES = [(15.35, 7.52, 5.80, 1.02, 32, 4, cream, choco, rose),
             (27.05, 6.68, 5.02, 1.0, 28, 4, rose, gold, cream),
             (38.75, 5.72, 4.26, 0.94, 24, 4, cream, choco, rose)]
for i, (z, rx, ry, dep, n, pe, deck_m, rail_m, bal_m) in enumerate(BALCONIES):
    rr = body_r(z)
    # moulded collar clamped on the twisted shaft beneath the deck
    colprof = [(rr - 0.10, z - 0.98), (rr + 0.28, z - 0.88), (rr + 0.40, z - 0.62), (rr + 0.30, z - 0.38),
               (rr + 0.48, z - 0.20), (rr + 0.44, z + 0.08), (rr + 0.20, z + 0.24), (rr - 0.10, z + 0.30)]
    B.lathe(f"balcony_collar_{i}", colprof, 48, [licorice, cocoa, licorice][i], smooth=True,
            radial_fn=lambda a, j, zz: 1.0 + 0.035 * math.cos(10 * a))
    C.elliptical_balcony(f"oval_balcony_{i}", z, rx - dep, ry - dep, rx, ry, deck_m, rail_m, bal_m, n=n, rail_h=1.22,
                         depth=dep, post_every=pe, seg=48, phase=0.2 + i * 0.35)
    # rose pinstripe around the deck lip and gumdrop posts
    C.ellipse_ring(f"balcony_lip_{i}", (0, 0, 0), rx - 0.045, ry - 0.045, 0.07, gold if i == 1 else rose, segments=48, sides=6, z=z + 0.29)
# four curl-tailed sugar ornaments hanging from the lowest balcony deck
for k in range(8):
    a = TAU * k / 8 + 0.3
    px, py = math.cos(a) * 7.28, math.sin(a) * 5.56
    C.dollop(f"balcony_pendant_{k}", (px, py, 14.48), 0.31, [rose, cream, mint, rose][k % 4], seg=8)
    C.bead(f"balcony_pendant_bead_{k}", (px, py, 14.20), 0.16, gold, seg=9, rings=5)


# ---------------------------------------------------------------------------
# 5. Inset arched windows placed on clear facets between ribbons
# ---------------------------------------------------------------------------
C.set_collection("C05_Windows")
WINDOW_TIERS = [(7.45, 0.98, 2.25), (21.2, 0.98, 2.25), (32.9, 0.95, 2.15), (43.4, 0.92, 2.05)]
for ti, (zc, w, h) in enumerate(WINDOW_TIERS):
    t = body_t(zc)
    rib_face = int(round((H_ANG * t) / STEP))
    for q, off in enumerate([1, 3, 6, 8]):
        k = (-rib_face + off) % SIDES
        a = face_angle(k, zc)
        rr = body_r(zc) * COS_H
        px, py = math.cos(a) * rr, math.sin(a) * rr
        C.opening(f"spire_window_{ti}_{q}", px, py, zc - h / 2, a, w, h, cream if (ti + q) % 2 == 0 else porcelain,
                  glass_mat=glass_warm if (ti + q) % 3 else glass_rose, kind="arch", border=0.155, depth=0.27,
                  mull_mat=choco, bars_v=1, bars_h=1, sill_mat=gold, keystone_mat=[rose, gold][(ti + q) % 2],
                  arc_n=6, frame_bevel=0.02, embed=0.14)

# great arched portal on the +Y facet at the foot of the spire
DOOR_ZC = 4.95
DOOR_T = body_t(DOOR_ZC)
DOOR_RP = body_r(DOOR_ZC) * COS_H
portal = C.opening("licorice_portal", 0.0, DOOR_RP, 2.34, PI / 2, 2.15, 4.75, rose, glass_mat=choco, kind="arch",
                   border=0.36, depth=0.56, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=cream, keystone_mat=gold,
                   frame_bevel=0.055, arc_n=11, mull_size=0.12, glass_off=0.03, glass_thick=0.22, embed=0.18)
# licorice door with rose & cream inlays and brass ring handles
for sx in (-0.52, 0.52):
    for zc, hh in ((3.42, 1.18), (4.95, 1.34)):
        B.box(f"door_panel_{sx}_{zc}", (sx, DOOR_RP + 0.34, zc), (0.76, 0.10, hh), licorice, bevel=0.055, segments=1)
        B.box(f"door_inlay_{sx}_{zc}", (sx, DOOR_RP + 0.395, zc), (0.48, 0.06, hh * 0.62), rose if zc < 4 else cream, bevel=0.035, segments=1)
for sx in (-0.16, 0.16):
    C.torus(f"door_handle_{sx}", (sx, DOOR_RP + 0.52, 4.15), 0.17, 0.048, gold, segments=16, sides=6, axis="Y")
    C.bead(f"door_boss_{sx}", (sx, DOOR_RP + 0.50, 4.33), 0.085, gold, seg=9, rings=5)
# striped piped archivolt
for i, (rr_a, pm) in enumerate([(1.82, rose), (2.05, cream)]):
    pts = [(math.cos(PI * q / 16) * rr_a, DOOR_RP + 0.60, 6.36 + math.sin(PI * q / 16) * rr_a) for q in range(17)]
    B.tube(f"portal_pipe_{i}", pts, 0.095 if i == 0 else 0.07, 7, pm, smooth=True)
    B.beam(f"portal_jambL_{i}", (-rr_a, DOOR_RP + 0.60, 2.42), (-rr_a, DOOR_RP + 0.60, 6.36), 0.17, 0.15, pm, up=(0, 1, 0), bevel=0.04)
    B.beam(f"portal_jambR_{i}", (rr_a, DOOR_RP + 0.60, 2.42), (rr_a, DOOR_RP + 0.60, 6.36), 0.17, 0.15, pm, up=(0, 1, 0), bevel=0.04)
B.box("portal_plaque", (0, DOOR_RP + 0.40, 7.24), (1.48, 0.22, 0.82), licorice, bevel=0.13, segments=2)
C.star_plate("portal_plaque_star", (0, DOOR_RP + 0.55, 7.24), (1, 0, 0), (0, 0, 1), (0, 1, 0), 5, 0.32, 0.14, 0.10, gold, rot=PI / 2, bevel=0.025)


# ---------------------------------------------------------------------------
# 6. Wavy licorice witch-hat brim and crooked candy-corn hat
# ---------------------------------------------------------------------------
C.set_collection("C06_Brim")
BRIM_Z = 48.55
BRIM_R0, BRIM_R1 = 2.30, 8.72


def wavy_brim(name, profile, seg, mat, waves=5, amp=0.35, phase=0.4):
    """Flared brim whose rings heave up and down like a floppy witch-hat rim."""
    verts, faces, rings = [], [], []
    for j, (r, zoff) in enumerate(profile):
        s = max(0.0, (r - BRIM_R0) / (BRIM_R1 - BRIM_R0))
        ids = []
        for k in range(seg):
            a = TAU * k / seg
            zz = BRIM_Z + zoff + amp * (s ** 1.9) * math.cos(waves * a + phase) + 0.055 * (s ** 1.6) * math.cos(2 * waves * a + 0.7)
            rr = r * (1.0 + 0.018 * (s ** 2) * math.cos(waves * a + phase + 0.8))
            ids.append(len(verts))
            verts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
        rings.append(ids)
    for j in range(len(rings) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]))
    n = len(rings) - 1
    faces.append(tuple(reversed(rings[0])))
    faces.append(tuple(rings[-1]))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


brim_profile = [(2.30, 0.05), (3.1, 0.12), (4.1, 0.14), (5.2, 0.05), (6.3, -0.10), (7.3, -0.22), (8.1, -0.18), (8.55, 0.04),
                (8.74, 0.34), (8.64, 0.52), (8.25, 0.46), (7.6, 0.18), (6.5, 0.02), (5.0, 0.08), (3.4, 0.02), (2.30, -0.10)]
wavy_brim("witch_brim", brim_profile, 96, licorice, waves=5, amp=0.38, phase=0.5)
# rose piped rope following the heaving outer edge
rim_pts = []
for k in range(96):
    a = TAU * k / 96
    rr = BRIM_R1 * 1.002
    s = 1.0
    zz = BRIM_Z + 0.40 + 0.38 * math.cos(5 * a + 0.5) + 0.055 * math.cos(10 * a + 0.7)
    rim_pts.append((math.cos(a) * rr, math.sin(a) * rr, zz))
B.tube("brim_piped_edge", rim_pts, 0.17, 8, rose, smooth=True, closed=True)
# inner brim collar and foxed crown band
B.lathe("brim_crown_band", [(body_r(48.2) * 0.95, 48.05), (body_r(48.2) + 0.22, 48.20), (body_r(48.2) + 0.42, 48.48),
                            (body_r(48.2) + 0.34, 48.78), (4.42, 48.88), (4.64, 49.10), (4.36, 49.22)],
        56, licorice, smooth=True, start_angle=ROT0 + TW + PI / SIDES, radial_fn=lambda a, j, z: 1.0 + 0.035 * math.cos(10 * a + 1.5))
C.torus("brim_crown_rope", (0, 0, 49.10), 4.44, 0.17, rose, segments=56, sides=7)
C.torus("brim_crown_gold", (0, 0, 48.82), 4.52, 0.085, gold, segments=56, sides=6)
for k in range(20):
    a = TAU * k / 20
    C.dollop(f"brim_crown_drop_{k}", (math.cos(a) * 4.42, math.sin(a) * 4.42, 49.20), 0.24, rose if k % 2 else cream, seg=8)


C.set_collection("C07_CrookedHat")
HAT_Z0 = 48.86
HAT_H = 15.55
HAT_R0 = 4.38


def hat_t(s):
    return max(0.0, min(1.0, s))


def hat_center(t):
    return (2.95 * (t ** 2.5), 0.55 * (t ** 3.0))


def hat_r(t):
    return HAT_R0 * ((1.0 - t) ** 0.88) * (1.0 + 0.07 * math.sin(3.0 * PI * t))


def hat_z(t):
    return HAT_Z0 + HAT_H * (t ** 1.06)


def hat_field(u, v):
    a = TAU * u

    def P(aa, tt):
        tt = max(0.0003, min(tt, 0.9985))
        c = hat_center(tt)
        r = hat_r(tt)
        return Vector((c[0] + r * math.cos(aa), c[1] + r * math.sin(aa), hat_z(tt)))
    p = P(a, v)
    e = 1e-3
    n = (P(a + e, v) - P(a - e, v)).cross(P(a, v + e) - P(a, v - e))
    if n.length < 1e-9:
        n = Vector((math.cos(a), math.sin(a), 0.3))
    n.normalize()
    return p, n


# dark underside deck of the hat
deck_prof = []
for i in range(21):
    t = i / 20
    c = hat_center(t)
    # lathe cannot shift, so the deck is built from offset rings below
    deck_prof.append((hat_r(t) * 0.975, hat_z(t) - 0.10, c))
verts, faces, rings = [], [], []
for rr, zz, c in deck_prof:
    if rr < 1e-3:
        rings.append([len(verts)])
        verts.append((c[0], c[1], zz))
        continue
    ids = []
    for k in range(40):
        a = TAU * k / 40
        ids.append(len(verts))
        verts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), zz))
    rings.append(ids)
for j in range(len(rings) - 1):
    r_a, r_b = rings[j], rings[j + 1]
    for k in range(40):
        k2 = (k + 1) % 40
        if len(r_a) == 1 and len(r_b) > 1:
            faces.append((r_a[0], r_b[k2], r_b[k]))
        elif len(r_b) == 1 and len(r_a) > 1:
            faces.append((r_a[k], r_a[k2], r_b[0]))
        elif len(r_a) > 1 and len(r_b) > 1:
            faces.append((r_a[k], r_a[k2], r_b[k2], r_b[k]))
B.mesh_obj("crooked_hat_deck", verts, faces, licorice, smooth=True)

# twelve rows of candied scallop tiles: four yellow, four orange, four cream/white
row_mats = [tile_yellow] * 4 + [tile_orange] * 4 + [tile_white] * 4
C.tiled_field("crooked_hat_tiles", hat_field, rows=12, cols=28, mat=row_mats, lift=0.07, thick=0.14, scallop=0.64,
              stagger=True, wrap=True, v0=0.05, v1=0.985, nu=5)
# sugar-crystal ridge piping spiralling up the hat in licorice-black
for si, (ph, mat, rad) in enumerate([(0.35, licorice, 0.17), (2.45, rose, 0.13), (4.6, rose, 0.13)]):
    pts, rads = [], []
    for j in range(30):
        s = 0.06 + 0.80 * j / 29
        c = hat_center(s)
        a = ph + TAU * 1.25 * s
        rr = hat_r(s) + 0.32 - 0.12 * s
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), hat_z(s) + 0.19 + 0.15 * math.sin(PI * s)))
        rads.append(rad * (1.0 - 0.55 * j / 29))
    B.tube(f"hat_ribbon_pipe_{si}", pts, rads, 7, mat, smooth=True)

# curled witch-hat tip made of a tapering cream/gold curl
curl_pts = [(2.95, 0.55, 64.05), (3.22, 0.56, 64.95), (3.78, 0.58, 65.55), (4.45, 0.62, 65.68), (5.02, 0.68, 65.33),
            (5.28, 0.74, 64.72), (5.12, 0.80, 64.20), (4.72, 0.83, 64.02)]
curl_rads = [0.62, 0.54, 0.45, 0.36, 0.28, 0.21, 0.15, 0.10]
B.tube("witch_hat_curl", curl_pts, curl_rads, 12, cream, smooth=True)
for i, (p, r) in enumerate([(curl_pts[1], 0.56), (curl_pts[3], 0.38), (curl_pts[5], 0.23)]):
    C.torus(f"hat_curl_ring_{i}", p, r + 0.035, 0.085, gold, segments=18, sides=6)
C.bead("hat_curl_tip_orb", (4.66, 0.84, 64.00), 0.22, cherry, seg=12, rings=8)


# ---------------------------------------------------------------------------
# 7. Eight-point star finial and brass spirelet
# ---------------------------------------------------------------------------
C.set_collection("C08_StarFinial")
# brass pole rising from the curled hat crown
B.tube("star_pole", [(4.02, 0.60, 65.52), (4.02, 0.60, 67.2), (4.02, 0.60, 69.0)], [0.11, 0.075, 0.045], 8, brass, smooth=True)
C.star_plate("star_finial_main", (4.42, 0.72, 66.55), (1, 0, 0), (0, 0, 1), (0, 1, 0), 8, 1.42, 0.62, 0.24, gold, rot=PI / 8, bevel=0.055)
C.star_plate("star_finial_main_back", (4.42, 0.58, 66.55), (1, 0, 0), (0, 0, 1), (0, -1, 0), 8, 1.05, 0.46, 0.10, brass, rot=PI /8, bevel=0.035)
C.bead("star_finial_jewel", (4.42, 0.70, 66.55), 0.44, glass_rose, (1, 0.72, 1), seg=18, rings=11)
C.torus("star_finial_jewel_bezel", (4.42, 0.70, 66.55), 0.45, 0.085, gold, segments=24, sides=6, axis="Y")
# small 3D star at the pole top
C.star_plate("star_finial_small", (4.02, 0.635, 68.45), (1, 0, 0), (0, 0, 1), (0, 1, 0), 5, 0.72, 0.30, 0.18, gold, rot=PI / 2, bevel=0.04)
C.bead("star_finial_top_orb", (4.02, 0.60, 69.18), 0.18, glass_warm, seg=14, rings=9)
C.bead("star_finial_pole_collar", (4.02, 0.60, 66.0), 0.20, gold, seg=12, rings=8)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("C_Export")
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (60.0, 100.0, 34.0), "target": (0.6, 0.0, 35.8), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.24, 0.16, 0.22), sky=(0.46, 0.35, 0.52), sun_energy=3.6, exposure=0.28, sun_color=(1.0, 0.84, 0.70)))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
