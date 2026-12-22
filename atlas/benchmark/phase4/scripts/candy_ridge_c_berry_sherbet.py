"""Phase4_CandyRockCandyC - Berry Sherbet Spires (Blender 5.3.1).

A cluster of six unequal, leaning, fluted sugar-crystal spires rising from one
common broad talus base: a tall left-leaning berry/rose crown spire, a taller
east mint-rose spire, a west-leaning rose spire, a back-left broken spire and
two lower frosted spires.  Faces are prismatic with alternating ridges and
flutes, berry/rose/mint/cream strata bands, real slanted broken tops, fondant
hoods, berry glow seams and fondant/icing ledges with crystal drifts around
the foot.  +Y is the front (city side); apron reaches z = -8.0, origin at
ground / base centre.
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
NAME = "Phase4_CandyRockCandyC"
ROOT = L.setup_asset(NAME, seed=4403)
rng = random.Random(4403)

# ---------------------------------------------------------------------------
# Materials (10)
# ---------------------------------------------------------------------------
M = {
    "berrys": L.mat_rock("cqC_berry_sherbet_strata", "berry_sherbet", rough=0.46, coat=0.16, coat_rough=0.24),
    "rose": L.mat_rock("cqC_rose_quartz_strata", "rose_sugar", rough=0.50, coat=0.12, coat_rough=0.28),
    "mint": L.mat_rock("cqC_mint_sugar_strata", "mint_sugar", rough=0.48, coat=0.14, coat_rough=0.26),
    "white": L.mat_rock("cqC_cream_white_sugar", "white_sugar", rough=0.45, coat=0.12, coat_rough=0.25),
    "glass": L.mat_rock("cqC_rose_glass_tips", "rose_glass", rough=0.12, coat=0.68, coat_rough=0.05,
                        emit_color=(1.0, 0.82, 0.89), emit_strength=0.11),
    "berry": L.mat_rock("cqC_berry_sugar_seams", "berry_seam", rough=0.30, coat=0.38, coat_rough=0.14),
    "sherbet_glow": L.mat_flat("cqC_sherbet_glow_seams", (0.96, 0.40, 0.56), rough=0.28,
                               emit_color=(1.0, 0.24, 0.44), emit_strength=0.95, coat=0.3),
    "frost_cream": L.mat_rock("cqC_fondant_cream", "frost_cream", rough=0.86),
    "frost_rose": L.mat_rock("cqC_fondant_rose", "frost_rose", rough=0.84),
    "frost_mint": L.mat_rock("cqC_fondant_mint", "frost_mint", rough=0.84),
}
TABLE = [(1.8, "berrys"), (2.4, "rose"), (1.3, "white"), (1.9, "mint"), (1.5, "berrys"), (2.6, "rose"),
         (1.2, "white"), (2.2, "mint"), (2.8, "berrys"), (1.6, "rose")]
PAL_BERRY = ["berrys", "berrys", "rose", "white", "mint"]
PAL_ROSE = ["rose", "berrys", "white", "mint"]
PAL_MINT = ["mint", "berrys", "white", "rose"]
PAL_CREAM = ["berrys", "rose", "white", "mint"]

# fluted prismatic spire: long crystal shafts with a few chipped contraction steps
PROF_SPIRE = [(0.00, 0.95), (0.05, 1.02), (0.11, 1.05), (0.17, 1.03), (0.23, 1.06), (0.28, 0.99),
              (0.30, 0.86), (0.37, 0.90), (0.44, 0.87), (0.51, 0.84), (0.57, 0.78), (0.60, 0.66),
              (0.67, 0.70), (0.74, 0.66), (0.80, 0.60), (0.84, 0.50), (0.88, 0.54), (0.92, 0.46),
              (0.96, 0.38), (1.00, 0.30)]
PROF_MINOR = [(0.00, 0.94), (0.07, 1.02), (0.16, 1.06), (0.27, 1.0), (0.38, 1.04), (0.41, 0.85),
              (0.51, 0.90), (0.61, 0.83), (0.66, 0.86), (0.70, 0.68), (0.78, 0.72), (0.86, 0.62),
              (0.92, 0.50), (1.00, 0.42)]
PROF_BLADE = [(0.00, 0.88), (0.16, 1.04), (0.34, 1.12), (0.50, 1.06), (0.62, 1.0), (0.74, 0.86),
              (0.86, 0.70), (0.95, 0.58), (1.00, 0.46)]

# ---------------------------------------------------------------------------
# 1. Common broad talus base (berry sherbet breccia)
# ---------------------------------------------------------------------------
L.B.set_collection("C01_TalusApron")
AP = dict(center=(0.2, 0.3), ax=16.9, ay=11.7, ztop=13.6, zbot=-8.0, seg=48,
          palette=["berrys", "rose", "mint", "white"], primary="berrys", ridges=7, white_key="white")
mb = L.Builder()
L.make_apron(mb, AP, rng, TABLE)
mb.bake("apron_common_talus_base", M, coll="C01_TalusApron")
print("apron tris", mb.tri_count(), flush=True)


def front_face(info, t, dx=0.0, dy=1.0):
    rot = info["rot0"] + info["twist"] * t
    best, bk = -9.0, 0
    for k in range(info["n"]):
        a = info["angs"][k] + rot + PI / info["n"]
        s = math.cos(a) * dx + math.sin(a) * dy
        if s > best:
            best, bk = s, k
    return best, bk


# ---------------------------------------------------------------------------
# 2. Six unequal leaning prismatic spires
# ---------------------------------------------------------------------------
L.B.set_collection("C02_SherbetSpires")
spire_specs = [
    ("crown_berry_spire", dict(base=(-2.4, -0.6), z1=56.2, rx=3.75, ry=3.35, n=11, lean=(-2.7, 0.9), twist=0.16,
                               profile=PROF_SPIRE, palette=PAL_BERRY, top_style="apex", tip_mat="glass",
                               rise=3.0, apex_off=(-1.1, 0.3), tilt=(0.22, -0.16), irregular=0.16,
                               flute=0.115, ring_jag=0.07, z_jag=0.30, rot=0.3,
                               frost_bands={6: "frost_cream", 11: "frost_rose", 15: "frost_cream"})),
    ("east_tall_mint_spire", dict(base=(5.6, 0.2), z1=52.6, rx=3.45, ry=3.05, n=10, lean=(3.0, -0.7), twist=-0.12,
                                  profile=PROF_SPIRE, palette=PAL_MINT, top_style="apex", tip_mat="glass",
                                  rise=2.8, apex_off=(0.9, -0.3), tilt=(0.25, 0.11), irregular=0.17,
                                  flute=0.12, ring_jag=0.075, z_jag=0.28, rot=0.8,
                                  frost_bands={6: "frost_rose", 11: "frost_cream", 15: "frost_mint"})),
    ("west_leaning_rose_spire", dict(base=(-8.8, 1.6), z1=45.2, rx=3.25, ry=2.9, n=10, lean=(-3.4, 1.0), twist=-0.14,
                                     profile=PROF_SPIRE, palette=PAL_ROSE, top_style="apex", tip_mat="glass",
                                     rise=2.6, apex_off=(-0.9, 0.2), tilt=(-0.23, 0.12), irregular=0.17,
                                     flute=0.115, ring_jag=0.075, z_jag=0.28, rot=0.4,
                                     frost_bands={6: "frost_cream", 11: "frost_mint", 15: "frost_rose"})),
    ("back_left_broken_spire", dict(base=(-8.2, -4.6), z1=43.6, rx=2.95, ry=2.65, n=9, lean=(-2.0, -1.1), twist=0.12,
                                    profile=PROF_SPIRE, palette=PAL_BERRY, top_style="trunc", top_mat="white",
                                    tilt=(-0.24, -0.14), apex_off=(0.2, 0.2), crown=0.4, irregular=0.16,
                                    flute=0.12, ring_jag=0.07, z_jag=0.26, rot=0.6,
                                    frost_bands={6: "frost_rose", 11: "frost_cream", 15: "frost_mint"})),
    ("back_right_rose_spire", dict(base=(8.0, -5.0), z1=40.4, rx=2.9, ry=2.6, n=9, lean=(2.4, -1.2), twist=-0.11,
                                   profile=PROF_SPIRE, palette=PAL_CREAM, top_style="trunc", top_mat="white",
                                   tilt=(0.22, -0.18), apex_off=(-0.2, 0.2), crown=0.35, irregular=0.17,
                                   flute=0.11, ring_jag=0.075, z_jag=0.26, rot=0.25,
                                   frost_bands={6: "frost_cream", 11: "frost_rose", 15: "frost_mint"})),
    ("front_fondant_spire", dict(base=(-0.8, 6.9), z1=35.4, rx=2.8, ry=2.45, n=9, lean=(0.9, 2.6), twist=0.10,
                                 profile=PROF_SPIRE, palette=PAL_ROSE, top_style="trunc", top_mat="white",
                                 tilt=(0.20, 0.22), apex_off=(0.2, -0.2), crown=0.35, irregular=0.17,
                                 flute=0.115, ring_jag=0.075, z_jag=0.26, rot=0.5,
                                 frost_bands={6: "frost_mint", 11: "frost_cream"})),
]
infos = {}
pb = L.Builder()
for nm, cfg in spire_specs:
    cfg.setdefault("z0", -8.0)
    inf = L.make_pillar(pb, cfg, rng, table=TABLE)
    infos[nm] = (cfg, inf)
pb.bake("six_leaning_fluted_sherbet_spires", M, coll="C02_SherbetSpires")
print("spires tris", pb.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 3. Fondant hoods on cracked crowns + fondant/icing ledges around the base
# ---------------------------------------------------------------------------
L.B.set_collection("C03_FondantLedges")
fr = L.Builder()
for nm, mat, kw in (("back_left_broken_spire", "frost_rose", dict(scale=0.95, drop=0.72, thick=2.2, lobes=7, crown=0.9, n=24)),
                    ("back_right_rose_spire", "frost_mint", dict(scale=0.95, drop=0.72, thick=2.3, lobes=7, crown=0.95, n=24)),
                    ("front_fondant_spire", "frost_cream", dict(scale=0.95, drop=0.75, thick=2.4, lobes=7, crown=0.95, n=24))):
    cfg, inf = infos[nm]
    L.frost_on_trunc(fr, inf, rng, mat=mat, **kw)
# icing ledges pooled on the talus shoulders around the foot of the spires
for si, (pa, ps, prx, pry, pmat, pth, pdrop) in enumerate([
        (-1.05, 0.80, 2.9, 2.2, "frost_cream", 1.15, 1.15), (-1.75, 0.83, 2.5, 2.0, "frost_rose", 1.05, 1.05),
        (-2.45, 0.79, 2.6, 2.0, "frost_cream", 1.05, 1.0), (0.22, 0.86, 2.7, 2.1, "frost_rose", 1.05, 1.05),
        (0.78, 0.80, 2.4, 1.9, "frost_cream", 1.0, 1.0), (1.28, 0.84, 2.3, 1.8, "frost_mint", 1.0, 0.95),
        (1.95, 0.82, 2.6, 2.0, "frost_cream", 1.05, 1.0), (3.05, 0.84, 2.5, 1.9, "frost_rose", 1.0, 1.0),
        (-0.5, 0.68, 1.9, 1.5, "frost_rose", 0.85, 0.8), (0.5, 0.66, 1.8, 1.4, "frost_cream", 0.85, 0.8)]):
    px = AP["center"][0] + math.cos(pa) * AP["ax"] * ps
    py = AP["center"][1] + math.sin(pa) * AP["ay"] * ps
    pz = L.apron_height(px, py, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    L.make_frost(fr, px, py, pz - 0.38, prx, pry, rng, mat=pmat, lobes=6, drop=pdrop, thick=pth, n=18, skirt=1.0, crown=0.3)
fr.bake("fondant_crown_hoods_and_icing_base_ledges", M, coll="C03_FondantLedges")
print("frost tris", fr.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 4. Berry seams with a soft sherbet glow + dark berry tubes
# ---------------------------------------------------------------------------
L.B.set_collection("C04_BerrySeams")
vn = L.Builder()


def vein(name, dx, dy, t_list, mat, radius, sides=5, k_off=0, stagger=0.32, jag=0.09):
    cfg, inf = infos[name]
    _, k0 = front_face(inf, 0.5, dx, dy)
    k = (k0 + k_off) % inf["n"]
    L.pillar_face_vein(vn, inf, k, t_list, mat, radius=radius, sides=sides, stagger=stagger, jag=jag, rng=rng)


vein("crown_berry_spire", 0.25, 1.0, [0.10, 0.18, 0.255, 0.335, 0.415, 0.49, 0.565, 0.64, 0.715, 0.79, 0.865, 0.94], "sherbet_glow", 0.25)
vein("crown_berry_spire", -0.55, 1.0, [0.13, 0.21, 0.30, 0.39, 0.48, 0.57, 0.67, 0.78, 0.89], "berry", 0.22, k_off=-1)
vein("east_tall_mint_spire", 0.6, 1.0, [0.10, 0.18, 0.26, 0.345, 0.425, 0.50, 0.58, 0.66, 0.74, 0.83, 0.93], "sherbet_glow", 0.24)
vein("east_tall_mint_spire", 1.0, 0.3, [0.18, 0.28, 0.38, 0.48, 0.59, 0.70, 0.82], "berry", 0.22, k_off=1)
vein("west_leaning_rose_spire", 0.25, 1.0, [0.12, 0.21, 0.30, 0.385, 0.465, 0.55, 0.64, 0.73, 0.82, 0.92], "berry", 0.25)
vein("west_leaning_rose_spire", -0.7, 0.9, [0.16, 0.26, 0.36, 0.47, 0.58, 0.70, 0.84], "sherbet_glow", 0.20, k_off=-1)
vein("back_left_broken_spire", 0.25, 1.0, [0.14, 0.24, 0.34, 0.44, 0.54, 0.64, 0.74, 0.85, 0.95], "sherbet_glow", 0.22)
vein("back_right_rose_spire", 0.8, 0.8, [0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.76, 0.88], "berry", 0.23)
vein("front_fondant_spire", 0.3, 1.0, [0.14, 0.24, 0.34, 0.44, 0.54, 0.64, 0.74, 0.86, 0.95], "sherbet_glow", 0.22)
vein("east_tall_mint_spire", -0.6, 0.9, [0.32, 0.42, 0.52, 0.62, 0.74, 0.86], "berry", 0.18, k_off=-1)
vn.bake("berry_sugar_seams_soft_glow", M, coll="C04_BerrySeams")
print("vein tris", vn.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 5. Smaller satellite crystal spikes on the common base, fondant stubs, talus blades
# ---------------------------------------------------------------------------
L.B.set_collection("C05_SatellitesAndScree")
satellites = [
    # base, z1, rx, ry, n, lean, style, palette, frost mat, tip, profile, flute
    ((-13.6, 5.6), 22.0, 2.5, 2.2, 9, (-1.5, 0.9), "apex", PAL_MINT, None, "glass", PROF_MINOR, 0.11),
    ((13.4, 4.4), 19.4, 2.4, 2.1, 9, (1.4, 0.8), "trunc", PAL_ROSE, "frost_cream", "white", PROF_MINOR, 0.11),
    ((-3.6, 11.2), 15.8, 2.2, 1.9, 8, (-0.2, 1.5), "apex", PAL_BERRY, None, "glass", PROF_MINOR, 0.10),
    ((7.2, 9.4), 16.6, 2.3, 2.0, 8, (0.9, 1.3), "trunc", PAL_MINT, "frost_rose", "white", PROF_MINOR, 0.11),
    ((-12.6, -3.2), 18.2, 2.4, 2.1, 8, (-1.3, -0.5), "apex", PAL_BERRY, None, "glass", PROF_MINOR, 0.105),
    ((13.2, -4.2), 17.4, 2.3, 2.0, 8, (1.3, -0.6), "trunc", PAL_CREAM, "frost_mint", "white", PROF_MINOR, 0.11),
    ((0.6, -10.2), 19.2, 2.4, 2.1, 8, (0.2, -1.2), "apex", PAL_ROSE, None, "glass", PROF_MINOR, 0.11),
    ((-8.0, -10.2), 15.4, 2.2, 1.9, 7, (-0.7, -1.1), "trunc", PAL_MINT, "frost_cream", "white", PROF_MINOR, 0.10),
    ((9.6, -10.4), 13.8, 2.1, 1.8, 7, (0.8, -1.0), "trunc", PAL_BERRY, "frost_rose", "white", PROF_MINOR, 0.10),
    ((-16.2, 0.4), 12.2, 2.0, 1.8, 7, (-1.1, 0.2), "apex", PAL_ROSE, None, "glass", PROF_MINOR, 0.10),
    ((16.0, 0.2), 11.0, 1.9, 1.7, 7, (1.1, 0.0), "trunc", PAL_BERRY, "frost_mint", "white", PROF_MINOR, 0.10),
    ((4.8, -11.0), 12.4, 2.0, 1.8, 7, (0.5, -1.0), "trunc", PAL_ROSE, "frost_cream", "white", PROF_MINOR, 0.10),
    ((15.0, -2.4), 10.2, 1.9, 1.7, 7, (1.0, -0.2), "trunc", PAL_MINT, "frost_rose", "white", PROF_MINOR, 0.10),
    ((-15.2, 5.0), 10.4, 1.8, 1.6, 7, (-1.0, 0.6), "trunc", PAL_BERRY, "frost_rose", "white", PROF_MINOR, 0.10),
]
for i, (base, z1, rx, ry, n, lean, style, pal, fmat, tip, prof, flute) in enumerate(satellites):
    cfg = dict(base=base, z0=-8.2, z1=z1, rx=rx, ry=ry, n=n, lean=lean, twist=rng.uniform(-0.14, 0.14),
               profile=prof, palette=pal, top_style=style, tip_mat=tip, top_mat="white", rise=rng.uniform(1.0, 1.8),
               apex_off=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)),
               tilt=(rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22)),
               irregular=0.17, flute=flute, ring_jag=0.08, z_jag=0.24, rot=rng.uniform(0, TAU),
               frost_bands=({6: fmat, 11: "frost_cream"} if (fmat and style == "trunc") else {6: rng.choice(["frost_cream", "frost_rose"]), 11: "frost_mint"}))
    cb = L.Builder()
    inf = L.make_pillar(cb, cfg, rng, table=TABLE)
    if fmat and style == "trunc":
        L.frost_on_trunc(cb, inf, rng, mat=fmat, scale=0.95, drop=rng.uniform(0.55, 0.75), thick=rng.uniform(1.6, 2.0),
                         lobes=rng.randint(6, 7), crown=0.7, n=22)
    cb.bake(f"satellite_crystal_spike_{i:02d}", M, coll="C05_SatellitesAndScree")

for bi, (ba, bs, brx, bry, bz, bl) in enumerate([(-2.72, 0.86, 3.7, 2.5, 5.8, 1.9), (-2.08, 0.89, 3.4, 2.3, 4.9, 1.7),
                                                 (-1.42, 0.89, 3.2, 2.2, 4.4, 1.5), (-0.72, 0.91, 3.2, 2.2, 4.0, 1.5),
                                                 (0.04, 0.91, 3.1, 2.1, 3.8, 1.3), (0.68, 0.90, 3.3, 2.2, 4.4, 1.6),
                                                 (1.32, 0.89, 3.4, 2.3, 4.9, 1.7), (2.04, 0.88, 3.6, 2.4, 5.3, 1.8),
                                                 (2.68, 0.86, 3.6, 2.4, 5.5, 1.8), (3.14, 0.88, 3.3, 2.3, 5.0, 1.6)]):
    bx = AP["center"][0] + math.cos(ba) * AP["ax"] * bs
    by = AP["center"][1] + math.sin(ba) * AP["ay"] * bs
    cfg = dict(base=(bx, by), z0=-6.2, z1=bz, rx=brx, ry=bry, n=8, lean=(math.cos(ba) * bl, math.sin(ba) * bl),
               twist=rng.uniform(-0.2, 0.2), profile=PROF_BLADE, palette=PAL_BERRY if bi % 2 else PAL_ROSE,
               top_style="trunc", top_mat="white", tilt=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)),
               crown=0.25, irregular=0.22, ring_jag=0.10, z_jag=0.25, rot=rng.uniform(0, TAU),
               frost_bands={3: rng.choice(["frost_cream", "frost_rose"])})
    bcb = L.Builder()
    L.make_pillar(bcb, cfg, rng, table=TABLE)
    bcb.bake(f"talus_boulder_blade_{bi:02d}", M, coll="C05_SatellitesAndScree")

shard_b = L.Builder()
clusters = [(-0.95, -0.30), (-0.72, 0.62), (-0.38, 0.86), (0.05, 0.93), (0.45, 0.86), (0.80, 0.55),
            (0.95, 0.12), (0.86, -0.42), (0.55, -0.75), (0.08, -0.90), (-0.42, -0.82), (-0.82, -0.52),
            (-0.55, 0.25), (0.32, 0.30), (0.62, -0.10), (-0.25, 0.48), (0.22, 0.62), (-0.62, 0.88),
            (0.70, 0.78), (0.12, -0.52), (-0.88, 0.08), (0.36, -0.44)]
SHARD_PALS = [["berrys", "rose", "white", "glass"], ["rose", "berrys", "white", "glass"], ["mint", "berrys", "white", "glass"],
              ["berrys", "berrys", "rose", "glass"], ["white", "rose", "berrys", "glass"], ["rose", "rose", "berrys", "glass"]]
count = 0
for ci, (ux, uy) in enumerate(clusters):
    nsh = rng.randint(2, 4) if ci < 12 else rng.randint(2, 3)
    for si in range(nsh):
        a = math.atan2(uy / AP["ay"], ux / AP["ax"]) + rng.uniform(-0.24, 0.24)
        s = rng.uniform(0.72, 0.995) if si else rng.uniform(0.68, 0.9)
        r = s * (1.0 + 0.04 * math.sin(3 * a))
        x = AP["center"][0] + math.cos(a) * AP["ax"] * r
        y = AP["center"][1] + math.sin(a) * AP["ay"] * r
        zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
        length = rng.uniform(1.6, 4.0) * (1.35 if si == 0 else 1.0) * (0.8 + 0.4 * s)
        rad = length * rng.uniform(0.19, 0.26)
        dirv = (math.cos(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2),
                math.sin(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2), 1.0)
        pal = SHARD_PALS[ci % len(SHARD_PALS)]
        base = (x, y, zg - rad * 0.9 - 0.5)
        L.make_shard(shard_b, base, dirv, length, rad, rng.choice([5, 6, 6]), pal, rng, broken=rng.random() < 0.32, uoff=rng.uniform(0, 4))
        count += 1
for (x, y, ln, rad, pal) in [(-9.0, 10.6, 5.0, 1.05, ["berrys", "rose", "white", "glass"]),
                             (8.2, 10.8, 4.8, 1.02, ["mint", "berrys", "white", "glass"]),
                             (14.2, 5.2, 4.4, 0.95, ["rose", "berrys", "rose", "glass"]),
                             (-15.6, 3.8, 4.6, 0.98, ["berrys", "berrys", "rose", "glass"]),
                             (0.8, 11.8, 3.4, 0.86, ["rose", "white", "berrys", "glass"]),
                             (-12.6, -7.2, 4.0, 0.9, ["mint", "white", "rose", "glass"])]:
    zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    a = math.atan2((y - AP["center"][1]) / AP["ay"], (x - AP["center"][0]) / AP["ax"])
    dirv = (math.cos(a) * 0.40 + rng.uniform(-0.2, 0.2), math.sin(a) * 0.40 + rng.uniform(-0.15, 0.25), 1.0)
    L.make_shard(shard_b, (x, y, zg - 1.0), dirv, ln, rad, 7, pal, rng, broken=False, uoff=rng.uniform(0, 4))
    count += 1
shard_b.bake("crystal_drifts_around_the_foot", M, coll="C05_SatellitesAndScree")
print("shards", count, "tris", shard_b.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 6. Export, save source, render 1024x768 review plates
# ---------------------------------------------------------------------------
L.B.set_collection("C_Export")
views = [
    {"name": "hero", "pos": (38.0, 88.0, 41.0), "target": (-0.2, 0.2, 27.0), "lens": 35, "samples": 32},
    {"name": "silhouette", "pos": (-106.0, 8.0, 32.0), "target": (-0.8, 0.2, 27.0), "lens": 40, "samples": 28},
    {"name": "detail", "pos": (17.0, 34.0, 39.0), "target": (3.4, 2.2, 37.5), "lens": 46, "samples": 32},
]
if os.environ.get("CR_ONLY_HERO"):
    views = views[:1]
E = L.finish(NAME, views, render_kwargs=dict(ground_color=(0.26, 0.33, 0.25), sky=(0.43, 0.58, 0.86),
                                             sun_color=(1.0, 0.87, 0.75), sun_energy=4.0, exposure=0.22))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
