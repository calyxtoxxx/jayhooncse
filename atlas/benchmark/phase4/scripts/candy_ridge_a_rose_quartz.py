"""Phase4_CandyRockCandyA - Rose Quartz Sugar Massif (Blender 5.3.1).

Broad jagged rock-candy massif: a rugged rose/pink/white sugar-quartz mound
with an asymmetric main summit, a leaning east shoulder, a cream-frosted west
buttress, a glaciated front spur, knife-like back-row peaks, broken frosted
stubs, crystal shard drifts, berry-red seams and subtle glowing blush veins.
+Y is the front (city side).  Origin at ground / base centre; apron reaches
z = -8.2 so the formation is grounded in terrain.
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
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import candy_ridge_lib as L  # noqa: E402
from candy_ridge_lib import PI, TAU, TILE_U, TILE_V  # noqa: E402

B = L.B
NAME = "Phase4_CandyRockCandyA"
ROOT = L.setup_asset(NAME, seed=4401)
rng = random.Random(4401)

# ---------------------------------------------------------------------------
# Materials (10)
# ---------------------------------------------------------------------------
M = {
    "rose": L.mat_rock("cqA_rose_sugar_strata", "rose_sugar", rough=0.50, coat=0.12, coat_rough=0.28),
    "pink": L.mat_rock("cqA_pink_quartz_strata", "pink_quartz", rough=0.48, coat=0.12, coat_rough=0.28),
    "white": L.mat_rock("cqA_pristine_white_sugar", "white_sugar", rough=0.45, coat=0.12, coat_rough=0.25),
    "glass": L.mat_rock("cqA_rose_glass_tips", "rose_glass", rough=0.13, coat=0.65, coat_rough=0.06,
                        emit_color=(1.0, 0.82, 0.88), emit_strength=0.10),
    "mint": L.mat_rock("cqA_mint_accent", "mint_sugar", rough=0.50, coat=0.12, coat_rough=0.25),
    "berry": L.mat_rock("cqA_berry_sugar_seams", "berry_seam", rough=0.30, coat=0.38, coat_rough=0.14),
    "frost_cream": L.mat_rock("cqA_frosting_cream", "frost_cream", rough=0.86),
    "frost_rose": L.mat_rock("cqA_frosting_rose", "frost_rose", rough=0.84),
    "frost_mint": L.mat_rock("cqA_frosting_mint", "frost_mint", rough=0.84),
    "blush": L.mat_flat("cqA_blush_glow_veins", (0.98, 0.52, 0.65), rough=0.32,
                        emit_color=(1.0, 0.33, 0.52), emit_strength=1.15, coat=0.25),
}
TABLE = [(2.4, "rose"), (1.5, "white"), (2.8, "pink"), (1.9, "rose"), (1.2, "white"),
         (2.2, "pink"), (3.0, "rose"), (1.6, "pink")]
PAL_ROSE = ["rose", "pink", "white"]
PAL_PINK = ["pink", "rose", "white"]

# Tall massif pillars: irregular shoulders with chunky step ledges, slimmer crown
PROF_MASSIF = [(0.00, 0.98), (0.055, 1.035), (0.12, 1.06), (0.19, 1.005), (0.255, 1.045), (0.275, 0.875),
               (0.33, 0.92), (0.40, 0.86), (0.45, 0.905), (0.47, 0.72), (0.545, 0.775), (0.615, 0.72),
               (0.665, 0.755), (0.685, 0.57), (0.755, 0.615), (0.815, 0.56), (0.86, 0.43), (0.905, 0.475),
               (0.95, 0.36), (0.978, 0.385), (1.00, 0.30)]
# Lower buttress pillars: broader waist, stronger asymmetric shelf
PROF_BUTTRESS = [(0.00, 0.98), (0.065, 1.045), (0.14, 1.07), (0.215, 1.0), (0.275, 1.05), (0.30, 0.86),
                 (0.36, 0.915), (0.44, 0.85), (0.495, 0.895), (0.52, 0.70), (0.60, 0.755), (0.67, 0.69),
                 (0.735, 0.725), (0.76, 0.555), (0.83, 0.60), (0.90, 0.53), (1.00, 0.44)]
# Compact frosted stubs
PROF_SMALL = [(0.00, 0.96), (0.08, 1.04), (0.17, 1.08), (0.27, 1.0), (0.36, 1.06), (0.39, 0.86),
              (0.49, 0.92), (0.585, 0.84), (0.635, 0.885), (0.665, 0.68), (0.76, 0.74), (0.84, 0.64),
              (0.89, 0.48), (0.93, 0.51), (1.00, 0.42)]

# ---------------------------------------------------------------------------
# 1. Grounded talus apron / rugged rose-quartz hill body
# ---------------------------------------------------------------------------
L.B.set_collection("A01_TalusApron")
AP = dict(center=(0.0, 0.4), ax=21.6, ay=15.9, ztop=19.0, zbot=-8.2, seg=54,
          palette=["rose", "pink", "white"], primary="rose", ridges=8)
mb = L.Builder()
ap_info = L.make_apron(mb, AP, rng, TABLE)
mb.bake("apron_talus_massif_rose", M, coll="A01_TalusApron")
print("apron tris", mb.tri_count(), flush=True)


def front_face(info, t, dx=0.0, dy=1.0):
    """Side index of the pillar whose outward face normal best matches (dx,dy)."""
    rot = info["rot0"] + info["twist"] * t
    best, bk = -9.0, 0
    for k in range(info["n"]):
        a = info["angs"][k] + rot + PI / info["n"]
        s = math.cos(a) * dx + math.sin(a) * dy
        if s > best:
            best, bk = s, k
    return bk


# ---------------------------------------------------------------------------
# 2. Summit cluster: interlocking crystalline quartz pillars
# ---------------------------------------------------------------------------
L.B.set_collection("A02_SummitCluster")
summit_specs = [
    ("main_summit", dict(base=(-4.4, 1.4), z1=42.2, rx=6.9, ry=6.0, n=10, lean=(-2.2, 1.1), twist=0.12,
                         profile=PROF_MASSIF, palette=PAL_ROSE, top_style="apex", tip_mat="glass",
                         rise=2.5, apex_off=(-1.1, -0.6), tilt=(0.21, -0.12), irregular=0.19,
                         ring_jag=0.085, z_jag=0.30, rot=0.35, frost_bands={5: "frost_cream", 9: "frost_rose", 13: "frost_cream"})),
    ("east_shoulder", dict(base=(4.6, -1.2), z1=35.9, rx=5.9, ry=5.0, n=9, lean=(1.8, -0.9), twist=-0.10,
                           profile=PROF_MASSIF, palette=PAL_PINK, top_style="apex", tip_mat="glass",
                           rise=2.1, apex_off=(0.9, -0.5), tilt=(-0.22, 0.10), irregular=0.19,
                           ring_jag=0.08, z_jag=0.28, rot=0.7, frost_bands={5: "frost_rose", 9: "frost_cream", 13: "frost_rose"})),
    ("west_frost_buttress", dict(base=(-13.4, -1.8), z1=30.6, rx=5.3, ry=4.5, n=8, lean=(-2.0, -0.4), twist=0.10,
                                 profile=PROF_MASSIF, palette=PAL_ROSE, top_style="trunc", top_mat="white",
                                 tilt=(-0.24, 0.14), apex_off=(0.3, 0.2), crown=0.4, irregular=0.18,
                                 ring_jag=0.08, z_jag=0.28, rot=0.2, frost_bands={5: "frost_rose", 9: "frost_cream"})),
    ("east_lower_crag", dict(base=(11.6, 2.0), z1=26.6, rx=4.9, ry=4.2, n=8, lean=(1.6, 0.5), twist=-0.10,
                             profile=PROF_BUTTRESS, palette=PAL_ROSE, top_style="apex", tip_mat="glass",
                             rise=1.9, apex_off=(0.7, 0.3), tilt=(0.15, 0.13), irregular=0.20,
                             ring_jag=0.085, z_jag=0.28, rot=1.1, frost_bands={5: "frost_cream", 9: "frost_rose"})),
    ("front_glacier_spur", dict(base=(-0.8, 8.6), z1=21.8, rx=4.9, ry=4.1, n=8, lean=(0.8, 2.2), twist=0.08,
                                profile=PROF_BUTTRESS, palette=PAL_PINK, top_style="trunc", top_mat="white",
                                tilt=(0.20, 0.15), apex_off=(-0.2, 0.3), crown=0.35, irregular=0.19,
                                ring_jag=0.08, z_jag=0.26, rot=0.55, frost_bands={5: "frost_rose"})),
    ("back_high_peak", dict(base=(1.4, -8.6), z1=32.4, rx=5.0, ry=4.3, n=8, lean=(0.5, -1.8), twist=0.09,
                            profile=PROF_MASSIF, palette=PAL_PINK, top_style="apex", tip_mat="glass",
                            rise=2.2, apex_off=(0.4, 0.4), tilt=(-0.16, -0.16), irregular=0.19,
                            ring_jag=0.08, z_jag=0.28, rot=0.9, frost_bands={5: "frost_cream", 9: "frost_rose"})),
    ("back_west_peak", dict(base=(-9.8, -8.8), z1=26.0, rx=4.4, ry=3.9, n=7, lean=(-1.3, -1.3), twist=-0.08,
                            profile=PROF_BUTTRESS, palette=PAL_ROSE, top_style="apex", tip_mat="white",
                            rise=1.8, apex_off=(-0.4, 0.2), tilt=(0.12, -0.14), irregular=0.2,
                            ring_jag=0.085, z_jag=0.28, rot=0.4, frost_bands={5: "frost_rose"})),
]
infos = {}
pillar_b = L.Builder()
for nm, cfg in summit_specs:
    cfg.setdefault("z0", -8.4)
    inf = L.make_pillar(pillar_b, cfg, rng, table=TABLE)
    infos[nm] = (cfg, inf)
pillar_b.bake("summit_interlocking_quartz_pillars", M, coll="A02_SummitCluster")
print("summit pillar tris", pillar_b.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 3. Frosting: thick dollop caps on truncated crowns + snow pooled in ledges
# ---------------------------------------------------------------------------
L.B.set_collection("A03_FrostCaps")
fr = L.Builder()


def cap(name, mat="frost_cream", **kw):
    cfg, inf = infos[name]
    return L.frost_on_trunc(fr, inf, rng, mat=mat, **kw)


cap("west_frost_buttress", mat="frost_cream", scale=0.95, drop=0.85, thick=2.6, lobes=7, crown=0.95, n=26)
cap("front_glacier_spur", mat="frost_rose", scale=0.95, drop=0.8, thick=2.2, lobes=7, crown=0.85, n=24)
# low snow pockets nestled on the rugged talus shoulders
for si, (pa, ps, prx, pry, pmat) in enumerate([(-0.55, 0.80, 1.9, 1.4, "frost_cream"), (-1.15, 0.86, 1.6, 1.2, "frost_rose"),
                                               (-2.3, 0.76, 1.7, 1.3, "frost_cream"), (0.35, 0.86, 1.9, 1.4, "frost_cream"),
                                               (0.95, 0.79, 1.6, 1.2, "frost_rose"), (1.9, 0.87, 1.6, 1.2, "frost_mint"),
                                               (2.75, 0.82, 1.8, 1.3, "frost_cream"), (-0.05, 0.62, 1.4, 1.1, "frost_rose"),
                                               (1.35, 0.58, 1.3, 1.0, "frost_cream"), (-1.7, 0.60, 1.3, 1.0, "frost_cream")]):
    px = AP["center"][0] + math.cos(pa) * AP["ax"] * ps
    py = AP["center"][1] + math.sin(pa) * AP["ay"] * ps
    pz = L.apron_height(px, py, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    L.make_frost(fr, px, py, pz - 0.34, prx, pry, rng, mat=pmat, lobes=5, drop=rng.uniform(0.55, 0.8),
                 thick=rng.uniform(0.6, 0.85), n=12, skirt=1.0, crown=0.24)
fr.bake("frosting_crown_caps_and_talus_snow_pockets", M, coll="A03_FrostCaps")
print("frost tris", fr.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 4. Subtle glowing blush veins + berry-red sugar seams down pillar faces
# ---------------------------------------------------------------------------
L.B.set_collection("A04_SugarVeins")
vn = L.Builder()
F = infos


def vein(name, dx, dy, t_list, mat, radius, sides=5, k_off=0, stagger=0.34, jag=0.10):
    cfg, inf = F[name]
    k = (front_face(inf, 0.5, dx, dy) + k_off) % inf["n"]
    L.pillar_face_vein(vn, inf, k, t_list, mat, radius=radius, sides=sides, stagger=stagger, jag=jag, rng=rng)


vein("main_summit", 0.25, 1.0, [0.12, 0.20, 0.27, 0.345, 0.405, 0.465, 0.535, 0.605, 0.675, 0.75, 0.82, 0.90, 0.965], "blush", 0.28)
vein("main_summit", 0.25, 1.0, [0.33, 0.40, 0.465, 0.535, 0.605], "blush", 0.17, k_off=1)
vein("front_glacier_spur", 0.45, 1.0, [0.15, 0.25, 0.345, 0.41, 0.47, 0.545, 0.62, 0.70, 0.78, 0.86, 0.95], "blush", 0.25)
vein("east_shoulder", 0.8, 1.0, [0.15, 0.24, 0.32, 0.375, 0.44, 0.51, 0.585, 0.66, 0.75, 0.84, 0.94], "blush", 0.23, k_off=-1)
vein("east_lower_crag", 1.0, 0.5, [0.18, 0.27, 0.345, 0.42, 0.50, 0.575, 0.65, 0.77, 0.92], "berry", 0.31)
vein("east_lower_crag", 1.0, 0.5, [0.55, 0.635, 0.74, 0.86], "berry", 0.19, k_off=1)
vein("west_frost_buttress", -0.8, 1.0, [0.17, 0.26, 0.34, 0.415, 0.49, 0.57, 0.65, 0.73, 0.88], "berry", 0.32)
vein("main_summit", -0.5, 1.0, [0.16, 0.23, 0.30, 0.38, 0.47, 0.57, 0.68, 0.80, 0.90], "berry", 0.26, k_off=-1)
vein("back_high_peak", 0.4, 1.0, [0.16, 0.25, 0.33, 0.41, 0.49, 0.58, 0.68, 0.80], "blush", 0.21, k_off=-1)
vein("back_west_peak", -0.6, 1.0, [0.18, 0.28, 0.36, 0.445, 0.53, 0.62, 0.72], "berry", 0.25)
vein("east_shoulder", -0.2, 1.0, [0.16, 0.25, 0.33, 0.41, 0.52, 0.63, 0.74], "berry", 0.24, k_off=1)
vein("front_glacier_spur", -0.6, 1.0, [0.42, 0.50, 0.57, 0.66, 0.76], "berry", 0.22, k_off=-1)
vn.bake("blush_veins_and_berry_seams", M, coll="A04_SugarVeins")
print("vein tris", vn.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 5. Broken secondary pillars, frosted stubs and crystal drifts
# ---------------------------------------------------------------------------
L.B.set_collection("A05_ScreeAndShards")
secondary = [
    # base, z1, rx, ry, n, lean, style, palette, frost mat/None, tip, profile
    ((-14.5, 4.0), 25.4, 3.8, 3.3, 7, (-1.4, 0.8), "trunc", PAL_ROSE, "frost_mint", "white", PROF_BUTTRESS),
    ((14.8, -3.6), 25.8, 3.7, 3.3, 7, (1.4, -0.7), "apex", PAL_PINK, None, "glass", PROF_BUTTRESS),
    ((-16.6, -5.0), 21.4, 3.5, 3.0, 7, (-1.5, -0.5), "trunc", PAL_ROSE, "frost_cream", "white", PROF_BUTTRESS),
    ((16.8, 4.6), 22.0, 3.4, 2.9, 6, (1.3, 0.8), "apex", PAL_PINK, None, "glass", PROF_BUTTRESS),
    ((8.4, 9.6), 20.6, 3.3, 2.8, 6, (0.8, 1.4), "trunc", PAL_ROSE, "frost_cream", "white", PROF_BUTTRESS),
    ((-8.4, 10.6), 19.8, 3.3, 2.9, 7, (-0.9, 1.6), "apex", PAL_PINK, None, "white", PROF_BUTTRESS),
    ((-4.6, -13.6), 18.4, 3.3, 2.9, 7, (-0.5, -1.3), "trunc", PAL_PINK, "frost_rose", "white", PROF_BUTTRESS),
    ((4.6, -13.8), 17.6, 2.9, 2.6, 6, (0.6, -1.1), "apex", PAL_ROSE, None, "white", PROF_BUTTRESS),
    ((14.2, -9.8), 17.4, 3.1, 2.7, 7, (1.0, -1.2), "apex", PAL_ROSE, None, "glass", PROF_BUTTRESS),
    ((0.8, 12.8), 17.4, 3.0, 2.6, 6, (0.4, 1.4), "trunc", PAL_PINK, "frost_rose", "white", PROF_BUTTRESS),
    ((-19.0, -2.2), 14.2, 3.0, 2.6, 6, (-1.2, -0.4), "trunc", PAL_ROSE, "frost_cream", "white", PROF_SMALL),
    ((19.4, 0.4), 13.8, 2.9, 2.5, 6, (1.1, 0.3), "apex", PAL_PINK, None, "glass", PROF_SMALL),
    ((-12.2, 11.8), 12.6, 2.6, 2.3, 6, (-0.8, 1.4), "trunc", PAL_ROSE, "frost_rose", "white", PROF_SMALL),
    ((11.8, 12.2), 12.0, 2.5, 2.2, 6, (0.9, 1.3), "trunc", PAL_PINK, "frost_cream", "white", PROF_SMALL),
    ((18.8, -8.6), 11.0, 2.3, 2.0, 5, (0.9, -0.8), "trunc", PAL_ROSE, "frost_mint", "white", PROF_SMALL),
    ((-19.2, -8.8), 10.8, 2.3, 2.0, 5, (-0.8, -0.7), "trunc", PAL_PINK, "frost_cream", "white", PROF_SMALL),
]
for i, (base, z1, rx, ry, n, lean, style, pal, fmat, tip, prof) in enumerate(secondary):
    cfg = dict(base=base, z0=-8.6, z1=z1, rx=rx, ry=ry, n=n, lean=lean, twist=rng.uniform(-0.12, 0.12),
               profile=prof, palette=pal, top_style=style, tip_mat=tip, top_mat="white", rise=rng.uniform(1.1, 1.9),
               apex_off=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)),
               tilt=(rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22)),
               irregular=0.21, ring_jag=0.085, z_jag=0.24, rot=rng.uniform(0, TAU),
               frost_bands=({5: fmat, 9: "frost_cream"} if (fmat and style == "trunc") else {5: rng.choice(["frost_cream", "frost_rose"])}))
    cb = L.Builder()
    inf = L.make_pillar(cb, cfg, rng, table=TABLE)
    if fmat and style == "trunc":
        L.frost_on_trunc(cb, inf, rng, mat=fmat, scale=0.95, drop=rng.uniform(0.65, 0.9), thick=rng.uniform(1.9, 2.3),
                         lobes=rng.randint(6, 7), crown=0.8, n=24)
    cb.bake(f"secondary_frosted_crag_{i:02d}", M, coll="A05_ScreeAndShards")

# --- low angular talus blades / boulder fins heaped around the foot (grounded, leaning outward)
PROF_BLADE = [(0.00, 0.88), (0.16, 1.04), (0.34, 1.12), (0.50, 1.06), (0.62, 1.0), (0.74, 0.86),
              (0.86, 0.70), (0.95, 0.58), (1.00, 0.46)]
for bi, (ba, bs, brx, bry, bz, bl) in enumerate([(-2.72, 0.86, 4.4, 2.9, 7.2, 2.2), (-2.05, 0.90, 4.0, 2.7, 6.0, 1.9),
                                                 (-1.42, 0.88, 3.7, 2.5, 5.4, 1.7), (-0.72, 0.90, 3.8, 2.6, 5.0, 1.8),
                                                 (0.02, 0.91, 3.6, 2.5, 4.8, 1.5), (0.66, 0.90, 3.8, 2.6, 5.6, 1.9),
                                                 (1.32, 0.89, 4.0, 2.7, 6.0, 2.0), (2.02, 0.88, 4.2, 2.8, 6.6, 2.1),
                                                 (2.66, 0.86, 4.2, 2.8, 6.8, 2.1), (3.14, 0.88, 3.9, 2.7, 6.2, 1.8)]):
    bx = AP["center"][0] + math.cos(ba) * AP["ax"] * bs
    by = AP["center"][1] + math.sin(ba) * AP["ay"] * bs
    cfg = dict(base=(bx, by), z0=-6.5, z1=bz, rx=brx, ry=bry, n=7, lean=(math.cos(ba) * bl, math.sin(ba) * bl),
               twist=rng.uniform(-0.2, 0.2), profile=PROF_BLADE, palette=PAL_ROSE if bi % 2 else PAL_PINK,
               top_style="trunc", top_mat="white", tilt=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)),
               crown=0.25, irregular=0.22, ring_jag=0.10, z_jag=0.25, rot=rng.uniform(0, TAU))
    bcb = L.Builder()
    binf = L.make_pillar(bcb, cfg, rng, table=TABLE)
    bcb.bake(f"talus_boulder_blade_{bi:02d}", M, coll="A05_ScreeAndShards")

# --- crystal shards scattered as drifts around the talus skirt and hill flanks
shard_b = L.Builder()
clusters = [(-0.95, -0.30), (-0.72, 0.62), (-0.38, 0.86), (0.05, 0.93), (0.45, 0.86), (0.80, 0.55),
            (0.95, 0.12), (0.86, -0.42), (0.55, -0.75), (0.08, -0.90), (-0.42, -0.82), (-0.82, -0.52),
            (-0.55, 0.25), (0.32, 0.30), (0.62, -0.10), (-0.25, 0.48), (0.22, 0.62), (-0.62, 0.88),
            (0.70, 0.78), (0.12, -0.52), (-0.88, 0.08), (0.36, -0.44)]
SHARD_PALS = [["rose", "pink", "rose", "glass"], ["pink", "rose", "white", "glass"], ["white", "pink", "rose", "glass"],
              ["pink", "white", "rose", "glass"], ["rose", "rose", "pink", "glass"], ["mint", "white", "mint", "glass"]]
count = 0
for ci, (ux, uy) in enumerate(clusters):
    nsh = rng.randint(3, 5) if ci < 12 else rng.randint(2, 4)
    for si in range(nsh):
        a = math.atan2(uy / AP["ay"], ux / AP["ax"]) + rng.uniform(-0.24, 0.24)
        s = rng.uniform(0.70, 0.995) if si else rng.uniform(0.66, 0.9)
        r = s * (1.0 + 0.04 * math.sin(3 * a))
        x = AP["center"][0] + math.cos(a) * AP["ax"] * r
        y = AP["center"][1] + math.sin(a) * AP["ay"] * r
        zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
        length = rng.uniform(1.8, 4.4) * (1.4 if si == 0 else 1.0) * (0.8 + 0.4 * s)
        rad = length * rng.uniform(0.20, 0.27)
        dirv = (math.cos(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2),
                math.sin(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2), 1.0)
        pal = SHARD_PALS[ci % len(SHARD_PALS)]
        if pal[0] == "mint" and rng.random() < 0.55:
            pal = ["rose", "pink", "rose", "glass"]
        base = (x, y, zg - rad * 0.9 - 0.5)
        L.make_shard(shard_b, base, dirv, length, rad, rng.choice([5, 6, 6, 7]), pal, rng, broken=rng.random() < 0.30, uoff=rng.uniform(0, 4))
        count += 1
# a few bold grounded hero shards on the front apron
for (x, y, ln, rad, pal) in [(-10.5, 13.8, 6.4, 1.30, ["rose", "pink", "white", "glass"]),
                             (8.8, 14.2, 5.8, 1.20, ["pink", "rose", "white", "glass"]),
                             (15.8, 9.0, 5.4, 1.10, ["mint", "white", "mint", "glass"]),
                             (-19.6, 1.0, 5.6, 1.15, ["pink", "white", "pink", "glass"]),
                             (0.8, 15.2, 4.4, 1.00, ["white", "pink", "rose", "glass"]),
                             (-14.8, 12.8, 4.6, 1.00, ["white", "pink", "rose", "glass"])]:
    zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    a = math.atan2((y - AP["center"][1]) / AP["ay"], (x - AP["center"][0]) / AP["ax"])
    dirv = (math.cos(a) * 0.40 + rng.uniform(-0.2, 0.2), math.sin(a) * 0.40 + rng.uniform(-0.15, 0.25), 1.0)
    L.make_shard(shard_b, (x, y, zg - 1.0), dirv, ln, rad, 7, pal, rng, broken=False, uoff=rng.uniform(0, 4))
    count += 1
shard_b.bake("crystal_shards_and_drifts", M, coll="A05_ScreeAndShards")
print("shards", count, "tris", shard_b.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 6. Export, save source, render 1024x768 review plates
# ---------------------------------------------------------------------------
L.B.set_collection("A_Export")
views = [
    {"name": "hero", "pos": (42.0, 86.0, 37.0), "target": (-0.8, 0.5, 20.5), "lens": 38, "samples": 32},
    {"name": "silhouette", "pos": (-104.0, 12.0, 30.0), "target": (-1.0, 0.5, 20.0), "lens": 46, "samples": 28},
    {"name": "detail", "pos": (17.0, 38.0, 33.0), "target": (-2.5, 3.5, 26.0), "lens": 44, "samples": 32},
]
if os.environ.get("CR_ONLY_HERO"):
    views = views[:1]
E = L.finish(NAME, views, render_kwargs=dict(ground_color=(0.27, 0.36, 0.23), sky=(0.42, 0.58, 0.86),
                                             sun_color=(1.0, 0.87, 0.74), sun_energy=4.0, exposure=0.22))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
