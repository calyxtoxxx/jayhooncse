"""Phase3_GrassRockA / Phase3_GrassRockB / Phase3_GrassBanner.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/grass_repair_rocks_banner.py [rock_a|rock_b|banner]
Without an argument all three are built and rendered sequentially.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grass_repair_common import *   # noqa: F401,F403


def rock_materials(prefix):
    stone = swamp_pbr(f"bench_{prefix}_wet_fieldstone", "opt_stone", rough=0.80, normal_strength=0.95, uv_tile=1.15)
    moss_dark = B.flat(f"bench_{prefix}_moss_dark", (0.085, 0.195, 0.050), rough=0.9)
    moss_mid = B.flat(f"bench_{prefix}_moss_mid", (0.185, 0.325, 0.080), rough=0.9)
    moss_light = B.flat(f"bench_{prefix}_moss_light", (0.36, 0.47, 0.135), rough=0.9)
    lichen = B.flat(f"bench_{prefix}_lichen", (0.57, 0.56, 0.36), rough=0.86)
    grass_a = B.flat(f"bench_{prefix}_grass_a", (0.22, 0.40, 0.10), rough=0.78, double_sided=True)
    grass_b = B.flat(f"bench_{prefix}_grass_b", (0.42, 0.54, 0.17), rough=0.78, double_sided=True)
    grass_straw = B.flat(f"bench_{prefix}_grass_straw", (0.62, 0.56, 0.28), rough=0.82, double_sided=True)
    fern = B.flat(f"bench_{prefix}_fern", (0.20, 0.40, 0.115), rough=0.76, double_sided=True)
    return stone, (moss_dark, moss_mid, moss_light), lichen, (grass_a, grass_b, grass_straw), fern


def tuft(geo_map, mats, rng, pos, n=7, hmin=0.16, hmax=0.40, spread=0.05, droop=(0.03, 0.13), width=(0.022, 0.04)):
    for b in range(n):
        a = rng.uniform(0, TAU)
        base = Vector((pos[0] + rng.uniform(-spread, spread), pos[1] + rng.uniform(-spread, spread), pos[2]))
        h = rng.uniform(hmin, hmax)
        lean = rng.uniform(0.03, 0.16)
        tip = base + Vector((math.cos(a) * lean, math.sin(a) * lean, h))
        m = mats[rng.choices(range(len(mats)), weights=[0.45, 0.38, 0.17][:len(mats)], k=1)[0]]
        blade(geo_map[m], base, tip, rng.uniform(*width), out_dir=(math.cos(a), math.sin(a), 0), droop=rng.uniform(*droop), segs=4)


def fern_frond(geo_map, mat, rng, origin, angle, length=0.42, height=0.34, rachis_mat=None):
    prev = None
    pts = []
    for j in range(7):
        t = j / 6
        p = Vector(origin) + Vector((math.cos(angle) * length * t, math.sin(angle) * length * t, height * math.sin(t * 2.15) - 0.10 * t * t))
        pts.append(p)
        if prev is not None:
            d = p - prev
            side = d.cross(Vector((0, 0, 1)))
            if side.length > 1e-5:
                side.normalize()
            for sd in (-1, 1):
                l = 0.145 * math.sin(PI * min(1.0, 0.16 + t * 0.9)) + 0.02
                leaf_geo(geo_map[mat], p, side * sd + Vector((0, 0, 0.20)), l, 0.05, normal=(0, 0, 1), fold=0.22, segs=2, shape="lance")
        prev = p
    if rachis_mat is not None:
        B.tube(f"fern_rachis_{rng.randint(1, 999999)}", [pts[0], pts[3] + Vector((0, 0, 0.01)), pts[-1]], [0.011, 0.008, 0.003], 5, rachis_mat)


# ===========================================================================
# Phase3_GrassRockA — broad moss-capped boulder cluster
# ===========================================================================
def build_rock_a():
    NAME = "Phase3_GrassRockA"
    begin(NAME, 3401)
    rng = random.Random(3401)
    prefix = "grassrocka"
    stone, moss_mats, lichen, grass_mats, fern_mat = rock_materials(prefix)
    B.set_collection("RockA_Boulders")
    boulders = [
        ("main", (0.12, -0.06, 0.60), (1.98, 1.55, 1.54), (0.07, 0.11, 0.38), 0.13, 2),
        ("left", (-0.93, 0.38, 0.34), (1.28, 1.04, 0.92), (-0.13, 0.18, -0.30), 0.125, 2),
        ("right", (0.96, 0.40, 0.32), (1.12, 0.95, 0.82), (0.14, -0.22, 0.52), 0.125, 2),
        ("front_small", (0.98, -0.44, 0.16), (0.72, 0.62, 0.46), (0.12, 0.1, 0.8), 0.11, 1),
        ("front_low", (-0.42, 0.84, 0.14), (0.62, 0.52, 0.38), (-0.1, 0.18, 0.25), 0.12, 1),
    ]
    for nm, c, size, rot, rough, sd in boulders:
        stone_block(f"rockA_{nm}", c, size, stone, rng, rot=rot, bevel=0.085 if sd == 2 else 0.06, rough=rough, subdiv=sd, freq=1.25, bevel_segments=2)

    B.set_collection("RockA_Moss_Lichen")
    # moss cushions following the crown and ledges of the boulders
    moss_spots = [(0.06, -0.10, 1.335, 0.52, 0.36, 0.085), (-0.36, 0.00, 1.255, 0.32, 0.27, 0.075), (0.46, -0.22, 1.19, 0.30, 0.24, 0.07),
                  (0.34, 0.20, 1.255, 0.26, 0.22, 0.065), (0.86, 0.36, 0.715, 0.29, 0.24, 0.070), (-0.90, 0.36, 0.785, 0.34, 0.26, 0.075),
                  (-1.18, 0.25, 0.64, 0.20, 0.20, 0.06), (0.30, 0.63, 0.78, 0.20, 0.13, 0.06), (1.10, -0.32, 0.37, 0.22, 0.17, 0.055)]
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate(moss_spots):
        B.ico_blob(f"rockA_moss_{i}", (mx, my, mz), (rx_, ry_, rz_), 4100 + i, moss_mats[i % 3], subdiv=2, amount=0.27, smooth=True)
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate([(0.66, 0.42, 1.02, 0.15, 0.09, 0.10), (-0.58, -0.46, 0.92, 0.16, 0.08, 0.11), (0.44, -0.55, 0.82, 0.12, 0.08, 0.08)]):
        B.ico_blob(f"rockA_lichen_{i}", (mx, my, mz), (rx_, ry_, rz_), 4130 + i, lichen, subdiv=2, amount=0.24, smooth=True)

    B.set_collection("RockA_Grasses_Ferns")
    gmap = {grass_mats[0]: Geo(), grass_mats[1]: Geo(), grass_mats[2]: Geo(), fern_mat: Geo()}
    grng = random.Random(3415)
    for i in range(16):
        a = grng.uniform(0, TAU)
        rr = grng.uniform(0.92, 1.48)
        px, py = math.cos(a) * rr * 0.95, math.sin(a) * rr * 0.76 - 0.04
        tuft(gmap, grass_mats, grng, (px, py, 0.0), n=grng.randint(5, 8), hmin=0.17, hmax=0.42)
    # tufts tucked into crevices on top of the boulder
    for pos in [(0.37, -0.06, 1.25), (-0.22, 0.12, 1.285), (0.72, 0.30, 0.72), (-0.75, 0.42, 0.80), (-0.95, 0.06, 0.70)]:
        tuft(gmap, grass_mats, grng, pos, n=5, hmin=0.10, hmax=0.24, spread=0.04, droop=(0.04, 0.14), width=(0.018, 0.03))
    for k, (pos, ang, ln, hg) in enumerate([((0.48, 0.28, 0.74), 0.3, 0.42, 0.32), ((-0.92, 0.50, 0.80), 2.2, 0.38, 0.30), ((0.03, -0.53, 1.24), 4.2, 0.36, 0.30), ((-0.30, 0.72, 0.33), 1.0, 0.42, 0.36)]):
        fern_frond(gmap, fern_mat, grng, pos, ang, ln, hg, rachis_mat=grass_mats[0])
    for m, g in gmap.items():
        nm = m.name.split("_")[-1]
        g.build(f"rockA_{nm}_geometry", m, smooth=True)

    stats = finish(NAME, {"description": "Broad moss-capped fieldstone boulder cluster (~3m) for paths, bridges and swamp edges."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (4.0, 5.4, 2.6), "target": (0.0, 0.05, 0.68), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (-2.6, 3.2, 1.8), "target": (-0.15, 0.20, 0.72), "lens": 48, "samples": 32},
    ], ground_color=(0.20, 0.29, 0.13), sky=(0.41, 0.51, 0.64), exposure=0.3)


# ===========================================================================
# Phase3_GrassRockB — taller leaning outcrop
# ===========================================================================
def build_rock_b():
    NAME = "Phase3_GrassRockB"
    begin(NAME, 3421)
    rng = random.Random(3421)
    prefix = "grassrockb"
    stone, moss_mats, lichen, grass_mats, fern_mat = rock_materials(prefix)
    B.set_collection("RockB_Outcrop")
    boulders = [
        ("monolith", (0.10, 0.06, 0.97), (1.38, 1.12, 2.02), (0.07, -0.08, 0.43), 0.135, 2),
        ("left_slab", (-0.74, 0.14, 0.56), (0.98, 0.88, 1.32), (-0.16, 0.25, -0.36), 0.13, 2),
        ("right_low", (0.88, 0.32, 0.34), (1.02, 0.88, 0.80), (0.10, -0.21, 0.62), 0.125, 2),
        ("front_low", (-0.28, 0.74, 0.20), (0.78, 0.62, 0.48), (-0.08, 0.15, 0.22), 0.12, 1),
        ("crown_slab", (0.13, 0.02, 1.95), (0.80, 0.68, 0.42), (0.16, 0.14, 0.86), 0.12, 1),
    ]
    for nm, c, size, rot, rough, sd in boulders:
        stone_block(f"rockB_{nm}", c, size, stone, rng, rot=rot, bevel=0.085 if sd == 2 else 0.06, rough=rough, subdiv=sd, freq=1.25, bevel_segments=2)

    B.set_collection("RockB_Moss_Lichen")
    moss_spots = [(0.11, 0.00, 2.085, 0.38, 0.30, 0.075), (-0.16, 0.22, 2.00, 0.22, 0.20, 0.065), (0.34, -0.15, 1.96, 0.22, 0.20, 0.06),
                  (-0.72, 0.12, 1.14, 0.34, 0.27, 0.075), (-0.94, 0.02, 0.95, 0.20, 0.18, 0.06), (0.84, 0.30, 0.71, 0.30, 0.24, 0.070),
                  (0.48, 0.42, 0.55, 0.22, 0.17, 0.06), (-0.30, 0.60, 0.40, 0.26, 0.19, 0.06), (0.28, -0.37, 1.58, 0.14, 0.10, 0.06),
                  (-0.22, 0.36, 1.52, 0.15, 0.11, 0.055)]
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate(moss_spots):
        B.ico_blob(f"rockB_moss_{i}", (mx, my, mz), (rx_, ry_, rz_), 4200 + i, moss_mats[i % 3], subdiv=2, amount=0.27, smooth=True)
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate([(0.52, -0.22, 1.30, 0.15, 0.085, 0.12), (-0.36, -0.34, 1.05, 0.15, 0.08, 0.12), (0.62, 0.40, 0.44, 0.13, 0.08, 0.085), (-0.72, 0.52, 0.76, 0.12, 0.075, 0.09)]):
        B.ico_blob(f"rockB_lichen_{i}", (mx, my, mz), (rx_, ry_, rz_), 4230 + i, lichen, subdiv=2, amount=0.24, smooth=True)

    B.set_collection("RockB_Grasses_Ferns")
    gmap = {grass_mats[0]: Geo(), grass_mats[1]: Geo(), grass_mats[2]: Geo(), fern_mat: Geo()}
    grng = random.Random(3435)
    for i in range(17):
        a = grng.uniform(0, TAU)
        rr = grng.uniform(0.95, 1.56)
        px, py = math.cos(a) * rr * 0.95, math.sin(a) * rr * 0.72 + 0.05
        tuft(gmap, grass_mats, grng, (px, py, 0.0), n=grng.randint(5, 8), hmin=0.17, hmax=0.45)
    for pos in [(0.40, -0.05, 1.92), (-0.20, 0.14, 2.02), (0.76, 0.30, 0.70), (-0.72, 0.22, 1.12), (-0.52, 0.52, 0.43), (1.10, 0.16, 0.4)]:
        tuft(gmap, grass_mats, grng, pos, n=5, hmin=0.10, hmax=0.25, spread=0.04, droop=(0.04, 0.14), width=(0.018, 0.03))
    for k, (pos, ang, ln, hg) in enumerate([((-0.88, 0.32, 1.10), 2.3, 0.40, 0.34), ((0.72, 0.38, 0.70), 0.25, 0.40, 0.32), ((0.05, -0.52, 0.74), 4.4, 0.40, 0.38), ((0.1, -0.45, 1.9), -0.8, 0.33, 0.28), ((-0.35, 0.68, 0.42), 1.1, 0.40, 0.36)]):
        fern_frond(gmap, fern_mat, grng, pos, ang, ln, hg, rachis_mat=grass_mats[0])
    for m, g in gmap.items():
        nm = m.name.split("_")[-1]
        g.build(f"rockB_{nm}_geometry", m, smooth=True)

    stats = finish(NAME, {"description": "Tall leaning mossy outcrop with stacked slabs, lichen, grass tufts and ferns."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (4.3, 5.8, 2.9), "target": (0.0, 0.05, 0.98), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (-2.9, 3.4, 2.2), "target": (-0.15, 0.15, 0.95), "lens": 46, "samples": 32},
    ], ground_color=(0.20, 0.29, 0.13), sky=(0.41, 0.51, 0.64), exposure=0.3)


# ===========================================================================
# Phase3_GrassBanner — festival banner on a wooden pole bracket
# ===========================================================================
def build_banner():
    NAME = "Phase3_GrassBanner"
    begin(NAME, 3441)
    rng = random.Random(3441)
    bark = swamp_pbr("bench_grassbanner_pole", "opt_bark", rough=0.84, normal_strength=0.9, uv_tile=0.7)
    cloth = swamp_pbr("bench_grassbanner_green_weave", "opt_green", rough=0.86, normal_strength=0.8, uv_tile=1.12, double_sided=True)
    oak = B.flat("bench_grassbanner_oiled_oak", (0.28, 0.185, 0.10), rough=0.82)
    iron = B.flat("bench_grassbanner_forged_iron", (0.060, 0.064, 0.066), rough=0.44, metal=0.78)
    brass = B.flat("bench_grassbanner_brass", (0.74, 0.50, 0.16), rough=0.28, metal=0.86)
    gold = B.flat("bench_grassbanner_gold_thread", (0.96, 0.70, 0.16), rough=0.42, metal=0.12, double_sided=True)
    amber = B.flat("bench_grassbanner_amber", (1.0, 0.40, 0.035), rough=0.12, coat=0.6, emit_color=(1.0, 0.32, 0.02), emit_strength=0.25)
    gold_dark = B.flat("bench_grassbanner_antique_gold", (0.70, 0.44, 0.075), rough=0.46, metal=0.2)

    B.set_collection("Banner_Pole_Bracket")
    # tapered oak pole with forged iron bands and a turned brass finial
    B.tube("banner_pole", [(0, 0, -0.03), (0, 0, 0.50), (0.004, 0, 1.45), (-0.003, 0, 2.42), (0, 0, 3.30)], [0.090, 0.084, 0.078, 0.070, 0.060], 14, bark, smooth=True, uv_tile=0.7)
    for zi, zz in enumerate((0.26, 0.92, 2.44, 2.94)):
        B.ring_torus(f"banner_pole_iron_band_{zi}", (0, 0, zz), 0.092 - 0.010 * (zz / 3.0), 0.018, iron, segments=24, sides=8)
    B.lathe("banner_brass_finial", [(0.061, 0.0), (0.078, 0.025), (0.056, 0.065), (0.038, 0.105), (0.070, 0.155), (0.085, 0.215), (0.070, 0.275), (0.035, 0.315), (0.012, 0.37), (0.0, 0.405)], 14, brass, center=(0, 0, 3.30))
    B.ring_torus("banner_finial_collar", (0, 0, 3.305), 0.064, 0.019, brass, segments=24, sides=8)
    # horizontal arm with turned finial end
    B.tube("banner_arm", [(0, 0, 3.06), (0.28, 0, 3.06), (0.80, 0, 3.062), (1.30, 0, 3.060), (1.67, 0, 3.056), (1.73, 0, 3.056)], [0.066, 0.058, 0.050, 0.046, 0.043, 0.028], 12, oak, smooth=True)
    B.sphere_uv("banner_arm_finial", (1.735, 0, 3.056), (0.066, 0.066, 0.066), brass, segments=14, rings=8)
    B.ring_torus("banner_arm_collar", (1.665, 0, 3.056), 0.057, 0.018, brass, segments=20, sides=8, axis="X")
    # forged diagonal stay, scroll and arm collar
    B.tube("banner_stay_bar", [(0.050, -0.055, 2.46), (0.32, -0.085, 2.60), (0.76, -0.105, 2.835), (1.12, -0.060, 3.025)], [0.030, 0.026, 0.023, 0.022], 9, iron, smooth=True)
    B.tube("banner_stay_scroll", [(0.07, -0.02, 2.50), (0.23, -0.085, 2.57), (0.32, -0.115, 2.72), (0.29, -0.12, 2.90), (0.18, -0.11, 2.945), (0.14, -0.10, 2.865), (0.195, -0.105, 2.785)], 0.018, 8, iron, smooth=True)
    B.ring_torus("banner_stay_collar_arm", (1.12, 0, 3.05), 0.066, 0.022, iron, segments=22, sides=8, axis="X")
    B.ring_torus("banner_stay_collar_pole", (0, 0, 2.46), 0.094, 0.022, iron, segments=24, sides=8)
    # batten passing through the banner sleeve
    X0, X1, ZT, ZB = 0.235, 1.435, 3.015, 1.225
    W = X1 - X0
    XC = (X0 + X1) * 0.5
    ZBATTEN = 3.035
    B.tube("banner_batten", [(X0 - 0.09, 0.0, ZBATTEN), (XC, 0.0, ZBATTEN + 0.004), (X1 + 0.09, 0.0, ZBATTEN)], 0.034, 10, oak, smooth=True)
    for sx in (X0 - 0.10, X1 + 0.10):
        B.sphere_uv(f"banner_batten_knob_{sx:.2f}", (sx, 0.0, ZBATTEN), (0.048, 0.048, 0.048), brass, segments=12, rings=7)
    NRINGS = 5
    for k in range(NRINGS):
        rx = X0 + 0.14 + k * (W - 0.28) / (NRINGS - 1)
        B.ring_torus(f"banner_hanging_loop_{k}", (rx, 0.0, 3.045), 0.074, 0.015, iron, segments=20, sides=7, axis="X")

    # ---- folded cloth: procedural drape (swallowtail hem, growing folds) ----
    NOTCH = 0.33
    FOLD_K = TAU / 0.37

    def bottom_z(x):
        u = abs((x - XC) / (W * 0.5))
        return ZB + NOTCH * max(0.0, 1.0 - u) ** 1.15

    def fold_y(x, z):
        t = max(0.0, min(1.0, (ZT - z) / (ZT - ZB)))
        amp = 0.012 + 0.125 * t ** 1.15
        xx = x - XC
        return amp * (math.sin(FOLD_K * xx + 0.55 * t + 0.3) + 0.32 * math.sin(2.37 * FOLD_K * xx - 0.8 * t + 0.6)) - 0.01 * t

    B.set_collection("Banner_Folded_Cloth")
    cloth_geo = Geo()
    NX, NZ = 40, 24
    for j in range(NZ + 1):
        t = j / NZ
        for i in range(NX + 1):
            fx = i / NX
            x = X0 + W * fx
            z = ZT + (bottom_z(x) - ZT) * t
            y = fold_y(x, z) + 0.046 * math.sin(PI * fx * 3.0) * 0.0
            cloth_geo.verts.append((x, y, z))
    for j in range(NZ):
        for i in range(NX):
            a = j * (NX + 1) + i
            b = a + 1
            c = a + NX + 1
            d = c + 1
            cloth_geo.faces.append((a, b, d, c))
    cloth_geo.build("banner_cloth_main", cloth, smooth=True, uv_tile=1.12)

    # ---- gold woven bands: top, sides and swallowtail hem ----
    gold_geo = Geo()

    def add_band(x_at, t0, t1, offset=0.006, across=False):
        """Quad strip between fractional bottom-depth t0..t1 along x(x_at) or z bands."""
        if not across:
            for i in range(NX):
                xa = X0 + W * i / NX
                xb = X0 + W * (i + 1) / NX
                quad = []
                for (xx, t) in ((xa, t0), (xb, t0), (xb, t1), (xa, t1)):
                    z = ZT + (bottom_z(xx) - ZT) * t
                    quad.append((xx, fold_y(xx, z) + offset, z))
                gold_geo.quad(*quad)
        else:
            pass

    add_band(0.0, 0.018, 0.072, 0.006)
    add_band(0.0, 0.925, 1.0, 0.006)
    # side bands
    for side in (0, 1):
        xa = X0 + (0.004 if side == 0 else W - 0.052)
        xb = xa + 0.048
        for j in range(NZ):
            ta, tb = j / NZ, (j + 1) / NZ
            quad = []
            for (xx, t) in ((xa, ta), (xb, ta), (xb, tb), (xa, tb)):
                z = ZT + (bottom_z(xx) - ZT) * t
                quad.append((xx, fold_y(xx, z) + 0.007, z))
            gold_geo.quad(*quad)
    # fine twin pinstripes running down the middle third
    for off in (0.0, 0.045):
        xa, xb = XC - 0.022 + off, XC + 0.022 + off
        for j in range(NZ):
            ta, tb = 0.085 + 0.82 * j / NZ, 0.085 + 0.82 * (j + 1) / NZ
            quad = []
            for (xx, t) in ((xa, ta), (xb, ta), (xb, tb), (xa, tb)):
                z = ZT + (bottom_z(xx) - ZT) * t
                quad.append((xx, fold_y(xx, z) + 0.006, z))
            gold_geo.quad(*quad)
    gold_geo.build("banner_gold_woven_bands", gold, smooth=True)

    # ---- crest: amber cabochon ringed by gold oak-leaf sprigs ----
    B.set_collection("Banner_Leaf_Amber_Crest")
    ZC = 2.16
    TC = (ZT - ZC) / (ZT - ZB)
    YC = fold_y(XC, ZC) + 0.022
    disc = [(math.cos(a) * 0.128, math.sin(a) * 0.146) for a in [TAU * i / 24 for i in range(24)]]
    B.extrude_poly("banner_amber_cabochon", disc, 0.052, amber, origin=(XC, YC, ZC), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.028, segments=2)
    B.ring_torus("banner_crest_bezel", (XC, YC + 0.014, ZC), 0.140, 0.021, brass, segments=30, sides=9, axis="Y")
    B.sphere_uv("banner_amber_highlight", (XC - 0.04, YC + 0.038, ZC + 0.05), (0.034, 0.016, 0.044), B.flat("bench_grassbanner_amber_glint", (1.0, 0.82, 0.42), rough=0.1, coat=0.7), segments=12, rings=7)
    leaf_shape = [(0.0, 0.0), (0.035, 0.032), (0.085, 0.056), (0.140, 0.058), (0.185, 0.040), (0.235, 0.0), (0.185, -0.040), (0.140, -0.058), (0.085, -0.056), (0.035, -0.032)]
    sprig_angles = [24, 58, 93, 128, 152, 180 - 24, 180 - 58, 180 - 93, 180 - 128, 180 - 152]
    for k, deg in enumerate(sprig_angles):
        ang = math.radians(deg)
        ln = 1.0 if deg in (24, 58, 128, 152, 156, 122, 52, 28) else 0.82
        shape = [(a * ln, b * (1.05 if abs(deg - 90) > 20 else 0.9)) for a, b in leaf_shape]
        U = (math.cos(ang), 0.06 * math.sin(2 * ang), math.sin(ang))
        V = (-math.sin(ang), 0.0, math.cos(ang))
        ox, oz = XC + math.cos(ang) * 0.165, ZC + math.sin(ang) * 0.185
        oy = fold_y(ox, oz) + 0.020
        B.extrude_poly(f"banner_crest_leaf_{k}", shape, 0.040, gold if k % 2 else gold_dark, origin=(ox, oy, oz), U=U, V=V, N=(0, 1, 0), bevel=0.012, segments=1)
    # tiny acorn/amber drops beneath the badge
    for k, dx in enumerate((-0.085, 0.0, 0.085)):
        B.sphere_uv(f"banner_crest_drop_{k}", (XC + dx, fold_y(XC + dx, ZC - 0.24) + 0.017, ZC - 0.23 - 0.03 * (k == 1)), (0.026, 0.018, 0.040), gold, segments=10, rings=6)

    # ---- gold tassels hanging from the swallowtail tips ----
    B.set_collection("Banner_Tassels")
    for side, xx in enumerate((X0 + 0.045, X1 - 0.045)):
        zb = bottom_z(xx)
        yy = fold_y(xx, zb) + 0.004
        B.tube(f"banner_tassel_cord_{side}", [(xx, yy, zb + 0.02), (xx, yy + 0.006, zb - 0.03), (xx, yy + 0.003, zb - 0.085)], 0.010, 6, gold, smooth=True)
        B.sphere_uv(f"banner_tassel_head_{side}", (xx, yy + 0.003, zb - 0.10), (0.030, 0.030, 0.030), brass, segments=12, rings=7)
        B.lathe(f"banner_tassel_skirt_{side}", [(0.0, 0.0), (0.022, 0.0), (0.050, -0.035), (0.058, -0.17), (0.040, -0.185), (0.0, -0.18)], 12, gold, center=(xx, yy + 0.003, zb - 0.118), smooth=False)
        for k in range(3):
            B.tube(f"banner_tassel_thread_{side}_{k}", [(xx + (k - 1) * 0.032, yy + 0.003, zb - 0.28), (xx + (k - 1) * 0.05, yy + 0.012, zb - 0.33), (xx + (k - 1) * 0.042, yy + 0.006, zb - 0.365)], 0.007, 5, gold, smooth=True)

    # ---- mirrored rear crest so the emblem reads from both sides of the cloth ----
    B.set_collection("Banner_Crest_Back")
    crest_prefixes = ("banner_crest_leaf", "banner_crest_drop", "banner_amber_cabochon", "banner_amber_highlight", "banner_crest_bezel")
    root_obj = bpy.data.objects.get(B.ASSET)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.name.startswith(crest_prefixes):
            me = o.data.copy()
            for v in me.vertices:
                v.co.y = 2.0 * fold_y(v.co.x, v.co.z) - v.co.y
            me.flip_normals()
            me.update()
            ob = bpy.data.objects.new(o.name + "_back", me)
            bpy.data.collections["Banner_Crest_Back"].objects.link(ob)
            ob.parent = root_obj

    stats = finish(NAME, {"description": "Warm green/gold festival banner: double-sided folded cloth swallowtail with woven bands, leaf-and-amber crest (front and back), tassels, on a bracketed oak pole."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (1.75, 4.55, 2.35), "target": (0.72, 0.0, 2.02), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (2.25, 2.45, 2.45), "target": (0.82, 0.05, 2.09), "lens": 50, "samples": 40},
        {"name": "back", "pos": (-1.35, -4.2, 2.70), "target": (0.68, 0.0, 2.0), "lens": 46, "samples": 32},
    ], ground_color=(0.22, 0.28, 0.14), sky=(0.42, 0.52, 0.64), exposure=0.42)


if __name__ == "__main__":
    from grass_repair_rocks_v2 import build_rock_a as build_rock_a_v2, build_rock_b as build_rock_b_v2
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    todo = args or ["rock_a", "rock_b", "banner"]
    for item in todo:
        {"rock_a": build_rock_a_v2, "rock_b": build_rock_b_v2, "banner": build_banner}[item]()
