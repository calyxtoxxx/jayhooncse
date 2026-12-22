"""Phase4_CandyRockCandyB - Mint Geode Crags (Blender 5.3.1).

Twin/triple jagged mint-and-rose rock-candy formation: a tall leaning mint
slab spire in the centre, a second mint-rose spire to the west, a lower broken
ridgeline to the east and a frosted rose spur in front.  On the front face a
broken-open HOLLOW GEODE forms a cleft: thick banded mint/rose outer shell,
pale opal crystal interior faces and lining crystals, berry-red sugar seams
and mint/cream frosting hoods.  +Y is the front (city side); apron reaches
z = -8.6.  Origin at ground / base centre.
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
NAME = "Phase4_CandyRockCandyB"
ROOT = L.setup_asset(NAME, seed=4402)
rng = random.Random(4402)

# ---------------------------------------------------------------------------
# Materials (10)
# ---------------------------------------------------------------------------
M = {
    "mint": L.mat_rock("cqB_mint_sugar_strata", "mint_sugar", rough=0.48, coat=0.14, coat_rough=0.26),
    "rose": L.mat_rock("cqB_rose_quartz_strata", "rose_sugar", rough=0.50, coat=0.12, coat_rough=0.28),
    "white": L.mat_rock("cqB_pristine_white_sugar", "white_sugar", rough=0.45, coat=0.12, coat_rough=0.25),
    "opal": L.mat_rock("cqB_opal_tips_translucent_look", "geode_opal", rough=0.12, coat=0.68, coat_rough=0.05,
                       emit_color=(0.90, 0.84, 1.0), emit_strength=0.12),
    "geode": L.mat_rock("cqB_geode_interior_lining", "geode_opal", rough=0.30, coat=0.45, coat_rough=0.10,
                        emit_color=(0.86, 0.78, 1.0), emit_strength=0.30),
    "berry": L.mat_rock("cqB_berry_sugar_seams", "berry_seam", rough=0.30, coat=0.38, coat_rough=0.14),
    "seam_glow": L.mat_flat("cqB_berry_seam_glow", (0.66, 0.07, 0.22), rough=0.30,
                            emit_color=(0.95, 0.12, 0.30), emit_strength=0.85, coat=0.3),
    "frost_cream": L.mat_rock("cqB_frosting_cream", "frost_cream", rough=0.86),
    "frost_mint": L.mat_rock("cqB_frosting_mint", "frost_mint", rough=0.85),
    "frost_rose": L.mat_rock("cqB_frosting_rose", "frost_rose", rough=0.84),
}
TABLE = [(2.2, "mint"), (1.5, "white"), (2.6, "rose"), (2.0, "mint"), (1.2, "white"),
         (1.8, "mint"), (2.8, "rose"), (1.6, "mint"), (1.4, "white"), (2.2, "mint")]
PAL_MINT = ["mint", "mint", "rose", "white"]
PAL_ROSE = ["rose", "mint", "white", "mint"]
PAL_SLAB = ["mint", "white", "rose", "mint"]

PROF_SLAB = [(0.00, 0.97), (0.05, 1.02), (0.11, 1.06), (0.17, 1.02), (0.22, 1.05), (0.24, 0.89),
             (0.30, 0.94), (0.37, 0.90), (0.42, 0.93), (0.44, 0.78), (0.50, 0.82), (0.57, 0.78),
             (0.62, 0.80), (0.64, 0.66), (0.70, 0.70), (0.77, 0.66), (0.82, 0.55), (0.85, 0.59),
             (0.90, 0.50), (0.94, 0.43), (0.975, 0.47), (1.00, 0.34)]
PROF_CRAG = [(0.00, 0.98), (0.065, 1.045), (0.14, 1.07), (0.215, 1.0), (0.275, 1.05), (0.30, 0.86),
             (0.36, 0.915), (0.44, 0.85), (0.495, 0.895), (0.52, 0.70), (0.60, 0.755), (0.67, 0.69),
             (0.735, 0.725), (0.76, 0.555), (0.83, 0.60), (0.90, 0.53), (1.00, 0.44)]
PROF_SMALL = [(0.00, 0.96), (0.08, 1.04), (0.17, 1.08), (0.27, 1.0), (0.36, 1.06), (0.39, 0.86),
              (0.49, 0.92), (0.585, 0.84), (0.635, 0.885), (0.665, 0.68), (0.76, 0.74), (0.84, 0.64),
              (0.89, 0.48), (0.93, 0.51), (1.00, 0.42)]
PROF_BLADE = [(0.00, 0.88), (0.16, 1.04), (0.34, 1.12), (0.50, 1.06), (0.62, 1.0), (0.74, 0.86),
              (0.86, 0.70), (0.95, 0.58), (1.00, 0.46)]

# ---------------------------------------------------------------------------
# 1. Grounded talus apron (mint-dominant breccia hill)
# ---------------------------------------------------------------------------
L.B.set_collection("B01_TalusApron")
AP = dict(center=(0.6, 0.3), ax=19.15, ay=13.9, ztop=17.2, zbot=-8.6, seg=52,
          palette=["mint", "mint", "rose", "white"], primary="mint", ridges=8, white_key="white")
mb = L.Builder()
L.make_apron(mb, AP, rng, TABLE)
mb.bake("apron_talus_geode_hill", M, coll="B01_TalusApron")
print("apron tris", mb.tri_count(), flush=True)


def front_face(info, t, dx=0.0, dy=1.0):
    rot = info["rot0"] + info["twist"] * t
    best, bk = -9.0, 0
    for k in range(info["n"]):
        a = info["angs"][k] + rot + PI / info["n"]
        s = math.cos(a) * dx + math.sin(a) * dy
        if s > best:
            best, bk = s, k
    return bk


# ---------------------------------------------------------------------------
# 2. Main spires and ridgeline
# ---------------------------------------------------------------------------
L.B.set_collection("B02_SpiresAndRidge")
spire_specs = [
    ("central_slab_spire", dict(base=(1.2, -2.0), z1=50.2, rx=5.9, ry=3.7, n=8, lean=(1.3, -0.7), twist=0.10,
                                profile=PROF_SLAB, palette=PAL_SLAB, top_style="apex", tip_mat="opal",
                                rise=3.0, apex_off=(1.2, 0.3), tilt=(-0.24, 0.08), irregular=0.16,
                                ring_jag=0.075, z_jag=0.30, rot=0.25,
                                frost_bands={5: "frost_mint", 9: "frost_cream", 13: "frost_mint", 17: "frost_cream"})),
    ("west_mint_spire", dict(base=(-8.4, 0.4), z1=44.3, rx=4.8, ry=4.3, n=8, lean=(-1.9, 0.8), twist=-0.11,
                             profile=PROF_SLAB, palette=PAL_MINT, top_style="apex", tip_mat="opal",
                             rise=2.7, apex_off=(-0.9, 0.4), tilt=(0.2, -0.1), irregular=0.19,
                             ring_jag=0.085, z_jag=0.28, rot=0.7,
                             frost_bands={5: "frost_cream", 9: "frost_mint", 13: "frost_rose", 17: "frost_cream"})),
    ("east_broken_crag", dict(base=(11.4, -1.2), z1=34.2, rx=4.6, ry=4.2, n=8, lean=(2.0, -0.8), twist=-0.12,
                              profile=PROF_CRAG, palette=PAL_ROSE, top_style="apex", tip_mat="opal",
                              rise=2.3, apex_off=(0.9, -0.4), tilt=(0.2, -0.12), irregular=0.2,
                              ring_jag=0.085, z_jag=0.28, rot=1.0, frost_bands={5: "frost_rose", 9: "frost_cream"})),
    ("far_east_ridge", dict(base=(14.6, -3.0), z1=24.2, rx=3.4, ry=3.1, n=7, lean=(2.4, -1.0), twist=-0.1,
                            profile=PROF_CRAG, palette=PAL_MINT, top_style="apex", tip_mat="white",
                            rise=2.0, apex_off=(0.7, -0.3), tilt=(0.24, -0.1), irregular=0.21,
                            ring_jag=0.09, z_jag=0.26, rot=0.3, frost_bands={5: "frost_mint", 9: "frost_rose"})),
    ("front_rose_spur", dict(base=(-7.6, 6.6), z1=26.6, rx=4.0, ry=3.5, n=8, lean=(-0.7, 2.0), twist=0.10,
                             profile=PROF_CRAG, palette=PAL_ROSE, top_style="trunc", top_mat="white",
                             tilt=(-0.16, 0.20), apex_off=(0.2, 0.3), crown=0.4, irregular=0.19,
                             ring_jag=0.08, z_jag=0.26, rot=0.5, frost_bands={5: "frost_mint", 9: "frost_cream"})),
    ("back_mint_peak", dict(base=(-2.2, -9.2), z1=37.4, rx=4.4, ry=3.9, n=8, lean=(0.3, -1.6), twist=0.09,
                            profile=PROF_SLAB, palette=PAL_MINT, top_style="apex", tip_mat="opal",
                            rise=2.5, apex_off=(0.4, 0.4), tilt=(-0.16, -0.15), irregular=0.19,
                            ring_jag=0.085, z_jag=0.28, rot=0.9, frost_bands={5: "frost_cream", 9: "frost_mint"})),
]
infos = {}
pb = L.Builder()
for nm, cfg in spire_specs:
    cfg.setdefault("z0", -8.5)
    inf = L.make_pillar(pb, cfg, rng, table=TABLE)
    infos[nm] = (cfg, inf)
pb.bake("mint_rose_spires_and_broken_ridgeline", M, coll="B02_SpiresAndRidge")
print("spires tris", pb.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 3. Hollow geode cleft on the front face (outer shell, opal interior, lining crystals)
# ---------------------------------------------------------------------------
L.B.set_collection("B03_GeodeCleft")
gd = L.Builder()
GC = dict(cx=2.6, cy=5.2, z=[5.2, 8.3, 12.0, 15.8, 19.4, 22.7, 25.7, 28.0, 29.7, 30.7],
          scale=[1.04, 1.07, 1.10, 1.10, 1.07, 1.02, 0.95, 0.85, 0.69, 0.50],
          gap=[0.54, 0.62, 0.70, 0.75, 0.76, 0.72, 0.65, 0.56, 0.45, 0.34], rx=4.05, ry=3.45,
          thick=0.24, n=17, lean=0.10)
NLEV = len(GC["z"])
NARC = GC["n"]


def geode_pts(level):
    """Return (outer_pts, inner_pts, a_start, a_end) at a vertical level."""
    z = GC["z"][level]
    sc = GC["scale"][level]
    gp = GC["gap"][level]
    cx = GC["cx"] + GC["lean"] * (z - 5.2) * 0.16
    cy = GC["cy"] + 0.05 * math.sin(z * 0.3)
    a0 = PI * 0.5 + gp
    a1 = PI * 0.5 + TAU - gp
    outer, inner = [], []
    for i in range(NARC):
        a = a0 + (a1 - a0) * i / (NARC - 1)
        # chipped, irregular outside wall
        ro = 1.0 + 0.055 * math.sin(4 * a + level * 0.8) + 0.04 * math.sin(7 * a + 0.3 * level)
        rox = GC["rx"] * sc * ro
        roy = GC["ry"] * sc * ro
        outer.append(Vector((cx + math.cos(a) * rox, cy + math.sin(a) * roy, z + 0.22 * math.sin(3 * a + level))))
        # smoother, slightly crystalline inner wall
        ri = 1.0 - GC["thick"] - 0.03 * math.sin(5 * a + level * 1.3)
        rix = GC["rx"] * sc * ri
        riy = GC["ry"] * sc * ri
        inner.append(Vector((cx + math.cos(a) * rix, cy + math.sin(a) * riy, z)))
    return outer, inner, a0, a1, cx, cy


rows = [geode_pts(j) for j in range(NLEV)]
cols = []   # (level, arc i, outer/inner) flattened index maps
oi = [[gd.add_verts([rows[j][0][i]]) for i in range(NARC)] for j in range(NLEV)]
ii = [[gd.add_verts([rows[j][1][i]]) for i in range(NARC)] for j in range(NLEV)]
uart = lambda i: (i / (NARC - 1)) * 9.5
for j in range(NLEV - 1):
    z0, z1 = GC["z"][j], GC["z"][j + 1]
    for i in range(NARC - 1):
        u0, u1 = uart(i), uart(i + 1)
        # outer wall - banded mint/rose/white strata from the world table
        midz = 0.5 * (rows[j][0][i].z + rows[j + 1][0][i].z)
        key = L.strata_mat(TABLE, midz)
        if midz > 24.5:
            key = "frost_cream" if i < NARC * 0.5 else "frost_mint"
        gd.face((oi[j][i], oi[j][i + 1], oi[j + 1][i + 1], oi[j + 1][i]), key,
                [(u0, rows[j][0][i].z / TILE_V), (u1, rows[j][0][i + 1].z / TILE_V),
                 (u1, rows[j + 1][0][i + 1].z / TILE_V), (u0, rows[j + 1][0][i].z / TILE_V)])
        # inner wall - pale opal crystal faces (finer UV scale for tight crystals)
        gd.face((ii[j][i], ii[j + 1][i], ii[j + 1][i + 1], ii[j][i + 1]), "geode",
                [(u0 * 1.6, rows[j][1][i].z / (TILE_V * 0.62)), (u0 * 1.6, rows[j + 1][1][i].z / (TILE_V * 0.62)),
                 (u1 * 1.6, rows[j + 1][1][i + 1].z / (TILE_V * 0.62)), (u1 * 1.6, rows[j][1][i + 1].z / (TILE_V * 0.62))])
    # opening lips (rim faces) at both sides of the cleft
    key_rim = L.strata_mat(TABLE, 0.5 * (z0 + z1))
    gd.face((oi[j][0], oi[j + 1][0], ii[j + 1][0], ii[j][0]), key_rim, None)
    gd.face((oi[j][NARC - 1], ii[j][NARC - 1], ii[j + 1][NARC - 1], oi[j + 1][NARC - 1]), key_rim, None)
# top and bottom annulus caps
for j, up in ((NLEV - 1, True), (0, False)):
    for i in range(NARC - 1):
        q = (oi[j][i], oi[j][i + 1], ii[j][i + 1], ii[j][i])
        key = "frost_cream" if up else "mint"
        if not up:
            q = q[::-1]
        gd.face(q, key, None)
# frosted hood on the geode crown
crown_z = GC["z"][-1]
L.make_frost(gd, GC["cx"] + GC["lean"] * (crown_z - 5.2) * 0.16 - 0.2, GC["cy"], crown_z - 0.15,
             GC["rx"] * GC["scale"][-1] * 0.63, GC["ry"] * GC["scale"][-1] * 0.68, rng, mat="frost_cream",
             lobes=6, drop=1.05, thick=1.9, n=24, skirt=0.98, crown=0.75)
# lining crystals growing inward from the opal wall
geode_count = 0
for gi in range(38):
    j = rng.randint(1, NLEV - 3)
    i = rng.randint(1, NARC - 2)
    outer, inner, a0, a1, cx, cy = rows[j]
    p = inner[i]
    zc = p.z
    ctr = Vector((cx, cy, zc))
    d = (ctr - p)
    d.z = 0
    if d.length < 1e-4:
        d = Vector((0, 0, 0))
    d.normalize()
    dirv = Vector((d.x * 0.9 + rng.uniform(-0.3, 0.3) - 0.10, d.y * 0.9 - 0.35 + rng.uniform(-0.25, 0.25), rng.uniform(0.3, 0.95)))
    dirv.normalize()
    length = rng.uniform(0.9, 2.5) * (1.3 if gi < 9 else 1.0)
    rad = length * rng.uniform(0.17, 0.25)
    # base slightly inside the geode shell wall so crystals are rooted
    base = p + Vector((d.x, d.y, 0)) * (rad * 0.5) + Vector((0, 0, -0.15))
    pal = ["geode", "geode", "white", "opal"] if gi % 3 else ["opal", "geode", "white", "geode"]
    L.make_shard(gd, base, dirv, length, rad, rng.choice([5, 6, 6]), pal, rng, broken=rng.random() < 0.18, uoff=rng.uniform(0, 3))
    geode_count += 1
gd.bake("hollow_geode_cleft_shell_and_lining_crystals", M, coll="B03_GeodeCleft")
print("geode tris", gd.tri_count(), "crystals", geode_count, flush=True)

# ---------------------------------------------------------------------------
# 4. Frosting hoods on truncated crowns + small snow pockets on the talus
# ---------------------------------------------------------------------------
L.B.set_collection("B04_FrostCaps")
fr = L.Builder()
for nm, mat, kw in (("front_rose_spur", "frost_mint", dict(scale=0.95, drop=0.85, thick=2.5, lobes=8, crown=0.9, n=26)),):
    cfg, inf = infos[nm]
    L.frost_on_trunc(fr, inf, rng, mat=mat, **kw)
for si, (pa, ps, prx, pry, pmat) in enumerate([(-0.5, 0.82, 1.8, 1.3, "frost_mint"), (-1.2, 0.86, 1.5, 1.2, "frost_cream"),
                                               (-2.2, 0.78, 1.7, 1.3, "frost_mint"), (0.3, 0.86, 1.8, 1.3, "frost_cream"),
                                               (0.9, 0.80, 1.6, 1.2, "frost_rose"), (1.8, 0.86, 1.6, 1.2, "frost_mint"),
                                               (2.7, 0.82, 1.7, 1.3, "frost_cream"), (-0.05, 0.64, 1.4, 1.0, "frost_mint"),
                                               (1.3, 0.60, 1.3, 1.0, "frost_cream"), (-1.7, 0.62, 1.4, 1.0, "frost_rose")]):
    px = AP["center"][0] + math.cos(pa) * AP["ax"] * ps
    py = AP["center"][1] + math.sin(pa) * AP["ay"] * ps
    pz = L.apron_height(px, py, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    L.make_frost(fr, px, py, pz - 0.34, prx, pry, rng, mat=pmat, lobes=5, drop=rng.uniform(0.55, 0.8),
                 thick=rng.uniform(0.6, 0.85), n=12, skirt=1.0, crown=0.24)
fr.bake("mint_cream_frost_hoods_and_talus_snow_pockets", M, coll="B04_FrostCaps")
print("frost tris", fr.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 5. Berry-red sugar seams (some softly glowing) down the spire faces
# ---------------------------------------------------------------------------
L.B.set_collection("B05_BerrySeams")
vn = L.Builder()


def vein(name, dx, dy, t_list, mat, radius, sides=5, k_off=0, stagger=0.34, jag=0.10):
    cfg, inf = infos[name]
    k = (front_face(inf, 0.5, dx, dy) + k_off) % inf["n"]
    L.pillar_face_vein(vn, inf, k, t_list, mat, radius=radius, sides=sides, stagger=stagger, jag=jag, rng=rng)


vein("central_slab_spire", 0.35, 1.0, [0.10, 0.175, 0.25, 0.33, 0.40, 0.465, 0.53, 0.60, 0.665, 0.74, 0.81, 0.89, 0.96], "seam_glow", 0.25)
vein("central_slab_spire", -0.55, 1.0, [0.12, 0.20, 0.28, 0.37, 0.45, 0.53, 0.62, 0.72, 0.83, 0.94], "berry", 0.22, k_off=-1)
vein("central_slab_spire", 1.0, 0.35, [0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90], "seam_glow", 0.19, k_off=1)
vein("west_mint_spire", 0.35, 1.0, [0.12, 0.2, 0.28, 0.365, 0.445, 0.52, 0.595, 0.675, 0.76, 0.845, 0.93], "seam_glow", 0.27)
vein("west_mint_spire", -0.65, 1.0, [0.16, 0.26, 0.35, 0.445, 0.55, 0.65, 0.76, 0.87], "berry", 0.24, k_off=-1)
vein("east_broken_crag", 0.7, 1.0, [0.16, 0.25, 0.345, 0.42, 0.50, 0.58, 0.66, 0.77, 0.90], "berry", 0.29)
vein("east_broken_crag", 1.0, 0.5, [0.20, 0.30, 0.40, 0.50, 0.60, 0.72, 0.84], "seam_glow", 0.20, k_off=1)
vein("far_east_ridge", 1.0, 0.4, [0.22, 0.32, 0.42, 0.52, 0.63, 0.75, 0.88], "berry", 0.25)
vein("front_rose_spur", 0.3, 1.0, [0.16, 0.26, 0.35, 0.44, 0.52, 0.62, 0.72, 0.84], "seam_glow", 0.23)
vein("back_mint_peak", 0.3, 1.0, [0.15, 0.25, 0.34, 0.43, 0.52, 0.61, 0.72, 0.84], "berry", 0.25, k_off=-1)
vein("west_mint_spire", 1.0, 0.2, [0.30, 0.40, 0.50, 0.60, 0.72, 0.84], "berry", 0.20, k_off=1)
vn.bake("berry_red_sugar_seams", M, coll="B05_BerrySeams")
print("vein tris", vn.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 6. Secondary crags, frosted stubs, talus blades, crystal drifts
# ---------------------------------------------------------------------------
L.B.set_collection("B06_ScreeAndShards")
secondary = [
    # base, z1, rx, ry, n, lean, style, palette, frost mat/None, tip, profile
    ((-14.6, 5.0), 23.2, 3.5, 3.1, 7, (-1.3, 0.8), "trunc", PAL_MINT, "frost_mint", "white", PROF_CRAG),
    ((16.6, 2.0), 21.4, 3.3, 2.9, 7, (1.4, 0.6), "apex", PAL_ROSE, None, "opal", PROF_CRAG),
    ((-15.2, -4.6), 20.8, 3.4, 3.0, 7, (-1.4, -0.5), "apex", PAL_MINT, None, "opal", PROF_CRAG),
    ((13.6, -7.6), 19.6, 3.2, 2.8, 6, (1.3, -0.9), "trunc", PAL_ROSE, "frost_cream", "white", PROF_CRAG),
    ((-9.4, 10.4), 18.8, 3.1, 2.7, 7, (-0.9, 1.5), "apex", PAL_MINT, None, "white", PROF_CRAG),
    ((-3.4, 12.2), 15.4, 2.9, 2.5, 6, (-0.3, 1.5), "trunc", PAL_ROSE, "frost_cream", "white", PROF_SMALL),
    ((11.6, 8.2), 14.6, 2.8, 2.4, 6, (0.8, 1.3), "trunc", PAL_MINT, "frost_rose", "white", PROF_SMALL),
    ((-12.6, 11.4), 12.6, 2.5, 2.2, 6, (-0.8, 1.3), "trunc", PAL_ROSE, "frost_mint", "white", PROF_SMALL),
    ((18.6, -4.0), 12.8, 2.6, 2.2, 6, (1.1, -0.6), "apex", PAL_MINT, None, "opal", PROF_SMALL),
    ((-8.2, -12.6), 15.8, 2.9, 2.5, 7, (-0.6, -1.2), "trunc", PAL_MINT, "frost_cream", "white", PROF_CRAG),
    ((6.0, -12.8), 16.2, 3.0, 2.6, 7, (0.5, -1.2), "apex", PAL_ROSE, None, "opal", PROF_CRAG),
    ((16.8, 8.2), 10.2, 2.2, 1.9, 5, (0.9, 1.2), "trunc", PAL_MINT, "frost_mint", "white", PROF_SMALL),
    ((-17.6, 0.4), 9.8, 2.2, 1.9, 5, (-1.0, 0.2), "trunc", PAL_ROSE, "frost_cream", "white", PROF_SMALL),
    ((-2.0, -15.2), 10.6, 2.2, 1.9, 5, (0.0, -0.9), "trunc", PAL_ROSE, "frost_mint", "white", PROF_SMALL),
]
for i, (base, z1, rx, ry, n, lean, style, pal, fmat, tip, prof) in enumerate(secondary):
    cfg = dict(base=base, z0=-8.6, z1=z1, rx=rx, ry=ry, n=n, lean=lean, twist=rng.uniform(-0.12, 0.12),
               profile=prof, palette=pal, top_style=style, tip_mat=tip, top_mat="white", rise=rng.uniform(1.1, 1.8),
               apex_off=(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)),
               tilt=(rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22)),
               irregular=0.20, ring_jag=0.085, z_jag=0.24, rot=rng.uniform(0, TAU),
               frost_bands=({5: fmat, 9: "frost_cream"} if (fmat and style == "trunc") else {5: rng.choice(["frost_mint", "frost_cream", "frost_rose"])}))
    cb = L.Builder()
    inf = L.make_pillar(cb, cfg, rng, table=TABLE)
    if fmat and style == "trunc":
        L.frost_on_trunc(cb, inf, rng, mat=fmat, scale=0.95, drop=rng.uniform(0.65, 0.9), thick=rng.uniform(1.9, 2.3),
                         lobes=rng.randint(6, 7), crown=0.8, n=24)
    cb.bake(f"secondary_geode_crag_{i:02d}", M, coll="B06_ScreeAndShards")

for bi, (ba, bs, brx, bry, bz, bl) in enumerate([(-2.72, 0.87, 4.2, 2.8, 6.8, 2.0), (-2.05, 0.90, 3.8, 2.6, 5.6, 1.8),
                                                 (-1.36, 0.89, 3.6, 2.5, 5.0, 1.6), (-0.64, 0.91, 3.6, 2.5, 4.6, 1.6),
                                                 (0.06, 0.91, 3.5, 2.4, 4.4, 1.4), (0.74, 0.90, 3.7, 2.5, 5.2, 1.7),
                                                 (1.40, 0.89, 3.9, 2.6, 5.8, 1.9), (2.05, 0.88, 4.0, 2.7, 6.2, 2.0),
                                                 (2.68, 0.86, 4.1, 2.8, 6.4, 2.0), (3.14, 0.88, 3.8, 2.6, 5.8, 1.8)]):
    bx = AP["center"][0] + math.cos(ba) * AP["ax"] * bs
    by = AP["center"][1] + math.sin(ba) * AP["ay"] * bs
    cfg = dict(base=(bx, by), z0=-6.4, z1=bz, rx=brx, ry=bry, n=7, lean=(math.cos(ba) * bl, math.sin(ba) * bl),
               twist=rng.uniform(-0.2, 0.2), profile=PROF_BLADE, palette=PAL_MINT if bi % 2 else PAL_ROSE,
               top_style="trunc", top_mat="white", tilt=(rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)),
               crown=0.25, irregular=0.22, ring_jag=0.10, z_jag=0.25, rot=rng.uniform(0, TAU),
               frost_bands={3: rng.choice(["frost_mint", "frost_cream"])})
    bcb = L.Builder()
    L.make_pillar(bcb, cfg, rng, table=TABLE)
    bcb.bake(f"talus_boulder_blade_{bi:02d}", M, coll="B06_ScreeAndShards")

shard_b = L.Builder()
clusters = [(-0.95, -0.30), (-0.72, 0.62), (-0.38, 0.86), (0.05, 0.93), (0.45, 0.86), (0.80, 0.55),
            (0.95, 0.12), (0.86, -0.42), (0.55, -0.75), (0.08, -0.90), (-0.42, -0.82), (-0.82, -0.52),
            (-0.55, 0.25), (0.32, 0.30), (0.62, -0.10), (-0.25, 0.48), (0.22, 0.62), (-0.62, 0.88),
            (0.70, 0.78), (0.12, -0.52), (-0.88, 0.08), (0.36, -0.44)]
SHARD_PALS = [["mint", "mint", "white", "opal"], ["rose", "mint", "rose", "opal"], ["white", "mint", "rose", "opal"],
              ["mint", "rose", "white", "opal"], ["rose", "rose", "mint", "opal"], ["opal", "white", "mint", "opal"]]
count = 0
for ci, (ux, uy) in enumerate(clusters):
    nsh = rng.randint(2, 4) if ci < 12 else rng.randint(2, 3)
    for si in range(nsh):
        a = math.atan2(uy / AP["ay"], ux / AP["ax"]) + rng.uniform(-0.24, 0.24)
        s = rng.uniform(0.70, 0.995) if si else rng.uniform(0.66, 0.9)
        r = s * (1.0 + 0.04 * math.sin(3 * a))
        x = AP["center"][0] + math.cos(a) * AP["ax"] * r
        y = AP["center"][1] + math.sin(a) * AP["ay"] * r
        zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
        length = rng.uniform(1.6, 4.0) * (1.4 if si == 0 else 1.0) * (0.8 + 0.4 * s)
        rad = length * rng.uniform(0.20, 0.27)
        dirv = (math.cos(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2),
                math.sin(a) * rng.uniform(0.25, 0.7) + rng.uniform(-0.2, 0.2), 1.0)
        pal = SHARD_PALS[ci % len(SHARD_PALS)]
        base = (x, y, zg - rad * 0.9 - 0.5)
        L.make_shard(shard_b, base, dirv, length, rad, rng.choice([5, 6, 6, 7]), pal, rng, broken=rng.random() < 0.30, uoff=rng.uniform(0, 4))
        count += 1
for (x, y, ln, rad, pal) in [(-10.8, 13.0, 5.6, 1.18, ["mint", "mint", "white", "opal"]),
                             (9.8, 12.8, 5.2, 1.10, ["rose", "mint", "rose", "opal"]),
                             (16.8, 7.2, 4.8, 1.02, ["mint", "white", "rose", "opal"]),
                             (-18.6, 2.2, 5.0, 1.05, ["rose", "rose", "mint", "opal"]),
                             (6.6, 13.6, 3.8, 0.92, ["white", "mint", "mint", "opal"]),
                             (-15.4, 10.2, 4.0, 0.95, ["mint", "rose", "mint", "opal"])]:
    zg = L.apron_height(x, y, AP["center"][0], AP["center"][1], AP["ax"], AP["ay"], AP["ztop"])
    a = math.atan2((y - AP["center"][1]) / AP["ay"], (x - AP["center"][0]) / AP["ax"])
    dirv = (math.cos(a) * 0.40 + rng.uniform(-0.2, 0.2), math.sin(a) * 0.40 + rng.uniform(-0.15, 0.25), 1.0)
    L.make_shard(shard_b, (x, y, zg - 1.0), dirv, ln, rad, 7, pal, rng, broken=False, uoff=rng.uniform(0, 4))
    count += 1
shard_b.bake("mint_opal_crystal_shards_and_drifts", M, coll="B06_ScreeAndShards")
print("shards", count, "tris", shard_b.tri_count(), flush=True)

# ---------------------------------------------------------------------------
# 7. Export, save source, render 1024x768 review plates
# ---------------------------------------------------------------------------
L.B.set_collection("B_Export")
views = [
    {"name": "hero", "pos": (26.0, 90.0, 38.0), "target": (0.4, 0.5, 24.5), "lens": 36, "samples": 32},
    {"name": "silhouette", "pos": (-106.0, 10.0, 33.0), "target": (0.6, 0.5, 25.5), "lens": 40, "samples": 28},
    {"name": "detail", "pos": (10.5, 35.0, 24.5), "target": (2.6, 5.4, 20.3), "lens": 40, "samples": 32},
]
if os.environ.get("CR_ONLY_HERO"):
    views = views[:1]
E = L.finish(NAME, views, render_kwargs=dict(ground_color=(0.25, 0.35, 0.26), sky=(0.43, 0.59, 0.86),
                                             sun_color=(1.0, 0.87, 0.74), sun_energy=4.0, exposure=0.22))
print("DONE", NAME, E["triangles"], E["glb_bytes"], E["materials"], flush=True)
