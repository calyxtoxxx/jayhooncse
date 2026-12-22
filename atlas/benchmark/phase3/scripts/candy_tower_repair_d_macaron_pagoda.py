"""Phase3_CandyTowerD - Macaron Pagoda (Blender 5.3.1).

Five diminishing pastel macaron-shell pavilion tiers (rose, mint, lilac, cream,
rose) with frilled macaron feet, engaged fluted columns, arched lantern-lit
windows, wrap-around balustraded terraces, upturned eight-cornered pagoda eaves
covered in modelled scallop tiles, thirty-two hanging gilt lanterns, and a
rounded lotus-petal / meringue-swirl cap.  +Y is the front.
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
NAME = "Phase3_CandyTowerD"
ROOT = C.setup(NAME, seed=3310)

# ---------------------------------------------------------------------------
# Materials (15)
# ---------------------------------------------------------------------------
cream = C.pbr_j("ctD_frosting_cream", "frosting_cream", uv_tile=2.4, normal_strength=0.6)
rose = C.pbr_j("ctD_frosting_rose", "frosting_rose", uv_tile=2.4, normal_strength=0.6)
mint = C.pbr_j("ctD_frosting_mint", "frosting_mint", uv_tile=2.4, normal_strength=0.6)
lilac = C.pbr_j("ctD_frosting_lilac", "frosting_lilac", uv_tile=2.4, normal_strength=0.6)
wafer = C.pbr_j("ctD_wafer", "wafer_biscuit", uv_tile=2.4, normal_strength=1.1)
cocoa = C.pbr_j("ctD_cocoa", "cocoa_biscuit", uv_tile=2.4, normal_strength=1.0)
choco = C.pbr_j("ctD_chocolate", "chocolate_wood", uv_tile=2.0, normal_strength=0.9)
cherry = C.flat("ctD_cherry_glaze", (0.62, 0.03, 0.07), rough=0.14, coat=0.7)
gold = C.flat("ctD_gold_leaf", (0.90, 0.60, 0.20), rough=0.24, metal=0.82)
brass = C.flat("ctD_brass", (0.72, 0.46, 0.15), rough=0.30, metal=0.80)
glass_warm = C.flat("ctD_window_honey", (1.0, 0.66, 0.26), rough=0.15, emit_color=(1.0, 0.44, 0.12), emit_strength=2.7)
glass_rose = C.flat("ctD_window_rose", (1.0, 0.44, 0.56), rough=0.14, emit_color=(1.0, 0.25, 0.38), emit_strength=2.3)
glass_lantern = C.flat("ctD_lantern_glow", (1.0, 0.70, 0.32), rough=0.16, emit_color=(1.0, 0.50, 0.16), emit_strength=3.4)
glass_dim = C.flat("ctD_window_dark", (0.07, 0.03, 0.04), rough=0.18, metal=0.25)
porcelain = C.flat("ctD_porcelain", (0.95, 0.90, 0.82), rough=0.22, coat=0.35)

# ---------------------------------------------------------------------------
# 1. Stepped macaron plinth
# ---------------------------------------------------------------------------
C.set_collection("D01_Plinth")
plinth = [(8.80, 0.0, 0.64, cream), (8.08, 0.64, 1.38, rose), (7.36, 1.38, 2.08, mint)]
for i, (R, z0, z1, mat) in enumerate(plinth):
    prof = [(0.0, z0), (R - 0.05, z0), (R, z0 + 0.12), (R + 0.02, z1 - 0.16), (R - 0.05, z1), (0.0, z1)]
    B.lathe(f"plinth_tier_{i}", prof, 72, mat, smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.020 * math.cos(36 * a))
    C.torus(f"plinth_rope_{i}", (0, 0, z1 - 0.16), R + 0.035, 0.12, gold if i == 0 else (lilac if i == 1 else cream), segments=64, sides=6)
for k in range(20):
    a = TAU * k / 20
    C.dollop(f"plinth_kiss_{k}", (7.12 * math.cos(a), 7.12 * math.sin(a), 2.07), 0.27, [lilac, cream, rose][k % 3], seg=6)
for i, (cy, w, ztop) in enumerate([(7.15, 4.0, 2.08), (7.74, 4.5, 1.57), (8.25, 4.9, 1.02)]):
    B.box(f"stoop_{i}", (0, cy, ztop - 0.29), (w, 0.68, 0.58), cream if i % 2 == 0 else lilac, bevel=0.07, segments=1)
    B.box(f"stoop_nose_{i}", (0, cy + 0.35, ztop - 0.04), (w + 0.06, 0.13, 0.11), rose if i % 2 == 0 else gold, bevel=0.04, segments=1)

# ---------------------------------------------------------------------------
# Tier definitions: 5 diminishing pavilion storeys
# ---------------------------------------------------------------------------
# (base, top, wall_r, eave_R, z_eave, z_inner, r_inner, body_mat, roofA, roofB, upturn, n_columns, windows)
TIERS = [
    dict(base=1.85, top=12.20, r=6.35, eave=8.45, ze=11.65, zi=14.85, ri=5.46, body=rose, ra=mint, rb=cream, up=1.05, ncol=12, win=True, hw=1.28, hh=3.05, wz=5.2),
    dict(base=14.65, top=22.60, r=5.46, eave=7.66, ze=22.05, zi=25.15, ri=4.58, body=mint, ra=rose, rb=cream, up=0.95, ncol=12, win=True, hw=1.12, hh=2.70, wz=3.95),
    dict(base=24.95, top=31.50, r=4.58, eave=6.62, ze=30.95, zi=33.95, ri=3.78, body=lilac, ra=cream, rb=rose, up=0.86, ncol=8, win=True, hw=0.98, hh=2.30, wz=3.25),
    dict(base=33.75, top=39.40, r=3.78, eave=5.62, ze=38.85, zi=41.70, ri=3.02, body=cream, ra=mint, rb=rose, up=0.76, ncol=8, win=True, hw=0.86, hh=2.00, wz=2.80),
    dict(base=41.50, top=46.10, r=3.02, eave=4.72, ze=45.55, zi=48.25, ri=1.55, body=rose, ra=lilac, rb=cream, up=0.66, ncol=6, win=True, hw=0.80, hh=1.82, wz=2.35),
]
PHASE = PI / 8
UP_POW = 3.0


def up_shape(a):
    return max(0.0, math.cos(8.0 * (a - PHASE))) ** 6


# ---------------------------------------------------------------------------
# 2. Body shells, frilled macaron feet and engaged columns per tier
# ---------------------------------------------------------------------------
for ti, T in enumerate(TIERS):
    C.set_collection(f"D02_Tier{ti + 1}")
    base, top, r = T["base"], T["top"], T["r"]
    H = top - base
    prof = [(0.0, base - 0.25), (r * 0.905, base - 0.20), (r * 0.965, base + 0.06), (r * 0.998, base + 0.42),
            (r * 1.0, base + 0.95), (r * 0.995, base + H * 0.45), (r * 0.972, base + H * 0.78),
            (r * 0.94, top - 0.35), (r * 0.87, top + 0.02), (0.0, top + 0.05)]
    B.lathe(f"tier{ti + 1}_shell", prof, 56, T["body"], smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.010 * math.cos(24 * a))
    # frilled macaron foot (ruffled cream) and piped rope
    ruf = [(r * 0.90, base - 0.24), (r * 1.00, base - 0.12), (r * 1.045, base + 0.14), (r * 1.05, base + 0.38),
           (r * 1.00, base + 0.54), (r * 0.94, base + 0.62)]
    B.lathe(f"tier{ti + 1}_macaron_foot", ruf, 72, T["rb"] if ti not in (1, 3) else T["body"], smooth=True,
            radial_fn=lambda a, j, z: 1.0 + 0.040 * math.cos(28 * a + 0.12 * j))
    C.torus(f"tier{ti + 1}_foot_rope", (0, 0, base + 0.66), r + 0.025, 0.115, cream if T["body"] is not cream else rose, segments=64, sides=6)
    # engaged fluted sugar columns
    nc = T["ncol"]
    for k in range(nc):
        a = TAU * k / nc + (PI / nc if ti % 2 else 0.0) + 0.06
        cx, cy = math.cos(a) * (r + 0.02), math.sin(a) * (r + 0.02)
        z0, z1 = base + 0.75, top - 0.58
        col_levels = [(0.0, z0 - 0.40), (0.36, z0 - 0.36), (0.34, z0 - 0.04), (0.32, z0 + (z1 - z0) * 0.5),
                      (0.29, z1 - 0.28), (0.32, z1 + 0.03), (0.42, z1 + 0.20), (0.30, z1 + 0.34), (0.0, z1 + 0.36)]
        B.lathe(f"tier{ti + 1}_column_{k}", col_levels, 8, cream, center=(cx, cy, 0), smooth=True,
                radial_fn=lambda a_, j, z: 1.0 + 0.080 * math.cos(8 * a_))
        C.bead(f"tier{ti + 1}_column_bead_{k}", (cx, cy, z1 + 0.48), 0.12, gold, seg=7, rings=4)
    # windows in the gaps between columns
    if T["win"]:
        for k in (range(0, nc, 2) if nc == 12 else range(nc)):
            a = TAU * k / nc + (PI / nc if ti % 2 else 0.0) + 0.06 + PI / nc
            px, py = math.cos(a) * (r - 0.01), math.sin(a) * (r - 0.01)
            zc = base + T["wz"]
            C.opening(f"tier{ti + 1}_window_{k}", px, py, zc - T["hh"] / 2, a, T["hw"], T["hh"], porcelain,
                      glass_mat=(glass_rose if (k + ti) % 4 == 0 else glass_warm), kind="arch", border=0.14, depth=0.25,
                      mull_mat=choco, bars_v=1, bars_h=0, sill_mat=(gold if ti % 2 else T["rb"]), keystone_mat=gold,
                      arc_n=4, frame_bevel=0.0, embed=0.22)
    # balcony terrace on the storeys above the first
    if ti > 0:
        rz = base + 0.24
        rin = r - 0.05
        rout = r + 0.98
        oval_prof = [(rin, -0.34), (r + 0.25, -0.40), (rout - 0.18, -0.22), (rout, -0.04), (rout, 0.13), (rout - 0.14, 0.20), (rin, 0.20)]
        B.lathe(f"tier{ti + 1}_terrace_deck", oval_prof, 56, cream if ti % 2 else T["rb"], center=(0, 0, rz), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + (0.026 * math.cos(24 * a) if j >= 3 else 0.0))
        rr = rout - 0.16
        C.torus(f"tier{ti + 1}_rail_top", (0, 0, rz + 0.23 + 1.08), rr, 0.095, gold, segments=48, sides=6)
        C.torus(f"tier{ti + 1}_rail_mid", (0, 0, rz + 0.23 + 0.54), rr, 0.060, porcelain, segments=48, sides=6)
        C.torus(f"tier{ti + 1}_rail_bottom", (0, 0, rz + 0.27), rr, 0.075, T["ra"], segments=48, sides=6)
        nb = 22 + ti * 2
        for b in range(nb):
            a = TAU * b / nb + 0.13
            x, y = math.cos(a) * rr, math.sin(a) * rr
            if b % 5 == 0:
                B.lathe(f"tier{ti + 1}_rail_post_{b}", [(0.19, 0.0), (0.20, 0.28), (0.12, 0.44), (0.115, 1.08), (0.18, 1.22), (0.20, 1.34), (0.0, 1.44)],
                        8, gold, center=(x, y, rz + 0.23), smooth=True)
                C.bead(f"tier{ti + 1}_rail_postbead_{b}", (x, y, rz + 1.84), 0.16, T["ra"], seg=9, rings=5)
            else:
                C.turned_baluster(f"tier{ti + 1}_baluster_{b}", x, y, rz + 0.25, rz + 0.25 + 1.08, cream if ti % 2 else porcelain, r=0.085, sides=6)


# ---------------------------------------------------------------------------
# 3. Pagoda roofs: dark deck shell, upturned scallop tiles, ridge piping
# ---------------------------------------------------------------------------
def roof_field(T):
    r_in, R = T["ri"], T["eave"]
    z_in, z_e = T["zi"], T["ze"]
    up = T["up"]
    base_f = C.radial_field(lambda t, a: r_in + (R - r_in) * (t ** 0.92), lambda t: z_in - (z_in - z_e) * (t ** 1.55))

    def field(u, v):
        p, n = base_f(u, v)
        a = TAU * u
        lift = up * up_shape(a) * (max(0.0, (v - 0.15) / 0.85) ** UP_POW)
        return p + Vector((0, 0, lift)), -n
    return field


def roof_shell(name, T, seg=40, rings=8, mat=None):
    r_in, R, z_in, z_e, up = T["ri"], T["eave"], T["zi"], T["ze"], T["up"]
    verts, faces = [], []
    for j in range(rings + 1):
        t = j / rings
        r = r_in + (R - r_in) * (t ** 0.92)
        z = z_in - (z_in - z_e) * (t ** 1.55) - 0.06
        for k in range(seg):
            a = TAU * k / seg
            lift = up * up_shape(a) * (t ** UP_POW)
            verts.append((r * math.cos(a), r * math.sin(a), z + lift))
    for j in range(rings):
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((j * seg + k, j * seg + k2, (j + 1) * seg + k2, (j + 1) * seg + k))
    faces.append(tuple(reversed(range(seg))))
    faces.append(tuple(rings * seg + k for k in range(seg)))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


def add_lantern(tag, x, y, z_tip, drop=1.02, s=1.0):
    zc = z_tip - drop - 0.62 * s
    B.tube(tag + "_chain", [(x, y, z_tip + 0.02), (x, y, zc + 0.58 * s)], 0.05, 5, choco, smooth=True)
    B.lathe(tag + "_cap", [(0.0, 0.62 * s), (0.09 * s, 0.55 * s), (0.20 * s, 0.44 * s), (0.36 * s, 0.32 * s), (0.38 * s, 0.22 * s), (0.28 * s, 0.16 * s)],
            8, gold, center=(x, y, zc), smooth=True)
    C.bead(tag + "_globe", (x, y, zc), 0.31 * s, glass_lantern, (1.0, 1.0, 1.16), seg=8, rings=5)
    B.lathe(tag + "_cup", [(0.28 * s, 0.14 * s), (0.34 * s, 0.06 * s), (0.24 * s, -0.02 * s), (0.12 * s, -0.10 * s), (0.09 * s, -0.20 * s), (0.0, -0.22 * s)],
            8, gold, center=(x, y, zc), smooth=True)
    B.tube(tag + "_tassel", [(x, y, zc - 0.20 * s), (x, y, zc - 0.62 * s)], [0.06 * s, 0.075 * s], 6, cherry, smooth=True)
    C.bead(tag + "_tassel_bead", (x, y, zc - 0.68 * s), 0.10 * s, cherry, seg=7, rings=4)


for ti, T in enumerate(TIERS):
    C.set_collection(f"D03_Roof{ti + 1}")
    field = roof_field(T)
    roof_shell(f"tier{ti + 1}_roof_deck", T, seg=40, rings=8, mat=choco)
    # smooth upturned eave lip (slightly darker frosting) + gold piping along its edge
    rim_pts = []
    for k in range(56):
        a = TAU * k / 56
        rr = T["eave"] + 0.035
        rim_pts.append((math.cos(a) * rr, math.sin(a) * rr, T["ze"] + T["up"] * up_shape(a) - 0.02))
    B.tube(f"tier{ti + 1}_eave_piping", rim_pts, 0.135, 6, gold, smooth=True, closed=True)
    rows = 4
    mats = [T["ra"], T["rb"], T["ra"], T["rb"]]
    C.tiled_field(f"tier{ti + 1}_scallop_tiles", field, rows=rows, cols=18, mat=mats, lift=0.055, thick=0.125, scallop=0.60,
                  stagger=True, wrap=True, v0=0.165, v1=0.992, nu=5)
    # eighth hip beads and eave corner pearls; lanterns hang from the upturned corner tips
    for j in range(8):
        a = PHASE + j * PI / 4
        x, y = math.cos(a) * (T["eave"] + 0.06), math.sin(a) * (T["eave"] + 0.06)
        z = T["ze"] + T["up"] * up_shape(a) + 0.03
        if j % 2 == 0:
            add_lantern(f"tier{ti + 1}_lantern_{j}", x, y, z, drop=0.70, s=1.05 if ti == 0 else 0.92)
        else:
            C.bead(f"tier{ti + 1}_eave_pearl_{j}", (x, y, z + 0.08), 0.25, T["ra"] if j % 4 else gold, seg=8, rings=5)
    # gold collar where the next tier emerges from the roof
    C.torus(f"tier{ti + 1}_roof_collar", (0, 0, T["zi"] + 0.02), T["ri"] + 0.06, 0.11, gold, segments=48, sides=6)


# ---------------------------------------------------------------------------
# 4. Ground floor portal (front) and side doorway (+X)
# ---------------------------------------------------------------------------
C.set_collection("D04_Portals")
T1 = TIERS[0]
DR = T1["r"] * 0.997
portal = C.opening("pagoda_front_portal", 0.0, DR, 2.08, PI / 2, 2.55, 5.0, porcelain, glass_mat=choco, kind="arch",
                   border=0.36, depth=0.55, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=gold, keystone_mat=gold,
                   frame_bevel=0.055, arc_n=12, mull_size=0.12, glass_off=0.03, glass_thick=0.22, embed=0.20)
for sx in (-0.61, 0.61):
    for zc, hh in ((3.25, 1.25), (4.82, 1.45)):
        B.box(f"pagoda_door_panel_{sx}_{zc}", (sx, DR + 0.325, zc), (0.92, 0.10, hh), cocoa, bevel=0.055, segments=1)
        B.box(f"pagoda_door_inlay_{sx}_{zc}", (sx, DR + 0.38, zc), (0.60, 0.06, hh * 0.66), T1["body"], bevel=0.035, segments=1)
for sx in (-0.19, 0.19):
    C.torus(f"pagoda_handle_{sx}", (sx, DR + 0.50, 4.05), 0.18, 0.048, gold, segments=16, sides=6, axis="Y")
    C.bead(f"pagoda_boss_{sx}", (sx, DR + 0.48, 4.24), 0.09, gold, seg=9, rings=5)
C.star_plate("pagoda_front_medallion", (0.0, DR + 0.63, 7.68), (1, 0, 0), (0, 0, 1), (0, 1, 0), 8, 0.50, 0.22, 0.10, gold, rot=PI / 8, bevel=0.025)
# side portal on +X
sportal = C.opening("pagoda_side_portal", DR, 0.0, 2.08, 0.0, 1.95, 4.25, mint, glass_mat=choco, kind="arch",
                    border=0.30, depth=0.48, mull_mat=choco, bars_v=1, bars_h=2, sill_mat=porcelain, keystone_mat=gold,
                    frame_bevel=0.045, arc_n=10, mull_size=0.105, glass_off=0.03, glass_thick=0.20, embed=0.20)
for sy in (-0.46, 0.46):
    B.box(f"side_door_panel_{sy}", (DR + 0.29, sy, 4.0), (0.10, 0.70, 2.62), cocoa, bevel=0.05, segments=1)
    B.box(f"side_door_inlay_{sy}", (DR + 0.345, sy, 4.0), (0.06, 0.44, 1.72), mint, bevel=0.03, segments=1)
    C.torus(f"side_handle_{sy}", (DR + 0.46, sy * 0.22, 4.0), 0.16, 0.045, gold, segments=16, sides=6, axis="X")


# ---------------------------------------------------------------------------
# 5. Rounded lotus-meringue cap
# ---------------------------------------------------------------------------
C.set_collection("D05_LotusCap")
CAP_Z = TIERS[4]["zi"]
B.lathe("lotus_seed_drum", [(0.0, CAP_Z - 0.35), (1.72, CAP_Z - 0.30), (1.98, CAP_Z - 0.05), (1.98, CAP_Z + 0.30), (1.72, CAP_Z + 0.55), (1.22, CAP_Z + 0.72), (0.0, CAP_Z + 0.72)],
        40, rose, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.035 * math.cos(16 * a))
C.torus("lotus_seed_rope", (0, 0, CAP_Z + 0.05), 2.0, 0.15, gold, segments=48, sides=6)
for k in range(16):
    a = TAU * k / 16
    C.bead(f"lotus_seed_pearl_{k}", (math.cos(a) * 1.96, math.sin(a) * 1.96, CAP_Z + 0.42), 0.16, cream if k % 2 else gold, (1, 1, 0.9), seg=7, rings=4)
# three overlapping rings of thick petals
for k in range(10):
    a = TAU * k / 10 + 0.10
    C.petal(f"lotus_outer_petal_{k}", a, 1.30, CAP_Z + 0.18, 3.15, 1.62, 1.95, 1.55, rose, thick=0.24, steps=9, curl_out=0.80)
for k in range(10):
    a = TAU * k / 10 + 0.10 + PI / 10
    C.petal(f"lotus_middle_petal_{k}", a, 0.90, CAP_Z + 0.62, 2.45, 1.38, 2.30, 1.75, mint, thick=0.22, steps=8, curl_out=0.45)
for k in range(8):
    a = TAU * k / 8 + 0.22
    C.petal(f"lotus_inner_petal_{k}", a, 0.52, CAP_Z + 1.05, 1.70, 1.12, 2.35, 1.55, cream, thick=0.20, steps=8, curl_out=0.20)
for k in range(6):
    a = TAU * k / 6 + 0.55
    C.petal(f"lotus_heart_petal_{k}", a, 0.28, CAP_Z + 1.42, 0.95, 0.80, 2.25, 1.30, rose, thick=0.17, steps=7, curl_out=0.08)
# meringue swirl bud
SW0 = CAP_Z + 1.95
swirl_prof = [(0.0, SW0 - 0.30), (0.98, SW0 - 0.24), (1.22, SW0 + 0.05), (1.30, SW0 + 0.55), (1.22, SW0 + 1.15), (1.05, SW0 + 1.80),
              (0.86, SW0 + 2.45), (0.66, SW0 + 3.15), (0.46, SW0 + 3.85), (0.30, SW0 + 4.45), (0.16, SW0 + 4.98), (0.06, SW0 + 5.35), (0.0, SW0 + 5.55)]
B.lathe("meringue_swirl_bud", swirl_prof, 40, cream, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.15 * math.cos(5 * a + 1.35 * (z - SW0)) * max(0.15, min(1.0, (SW0 + 5.5 - z) / 3.6)))
for i, (dz, rr, mat) in enumerate([(0.52, 1.30, rose), (1.74, 1.06, lilac), (2.46, 0.86, rose)]):
    C.torus(f"meringue_swirl_rope_{i}", (0, 0, SW0 + dz), rr + 0.06, 0.10, mat, segments=28, sides=6)
# crown: gold ring, gilded orb, cherry and needle
C.torus("cap_crown_ring", (0, 0, SW0 + 5.28), 0.23, 0.085, gold, segments=20, sides=6)
C.bead("cap_gold_orb", (0, 0, SW0 + 5.82), 0.36, gold, seg=16, rings=10)
C.bead("cap_cherry", (0, 0, SW0 + 6.36), 0.26, cherry, seg=14, rings=9)
B.tube("cap_needle", [(0, 0, SW0 + 6.52), (0, 0, SW0 + 7.25), (0, 0, SW0 + 7.95)], [0.085, 0.05, 0.018], 8, gold, smooth=True)
C.bead("cap_top_bead", (0, 0, SW0 + 7.45), 0.13, gold, seg=10, rings=6)

# ---------------------------------------------------------------------------
# Export, save, render
# ---------------------------------------------------------------------------
C.set_collection("D_Export")
print("Predicted tower height:", SW0 + 7.95 + 0.05, flush=True)
E = C.finish_and_render(NAME, [
    {"name": "hero", "pos": (54.0, 92.0, 31.0), "target": (0.0, 0.0, 31.0), "lens": 36, "samples": 24},
], render_kwargs=dict(ground_color=(0.34, 0.24, 0.28), sky=(0.56, 0.45, 0.62), sun_energy=3.5, exposure=0.18, sun_color=(1.0, 0.86, 0.74)))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
