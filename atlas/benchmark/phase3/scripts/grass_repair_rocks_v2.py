"""Phase3_GrassRockA / Phase3_GrassRockB - authored mossy boulder outcrops.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/grass_repair_rocks_banner.py -- rock_a rock_b
(or import build_rock_a / build_rock_b directly).
Boulders are noise-displaced ellipsoids cut by planar chipped facets; moss is
authored as conforming blankets over the crowns rather than floating discs.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grass_repair_common import *   # noqa: F401,F403


def _mats(prefix):
    stone = swamp_pbr(f"bench_{prefix}_wet_fieldstone", "opt_stone", rough=0.80, normal_strength=0.95, uv_tile=1.0)
    moss = [B.flat(f"bench_{prefix}_moss_dark", (0.085, 0.195, 0.050), rough=0.9),
            B.flat(f"bench_{prefix}_moss_mid", (0.185, 0.325, 0.080), rough=0.9),
            B.flat(f"bench_{prefix}_moss_light", (0.36, 0.47, 0.135), rough=0.9)]
    lichen = B.flat(f"bench_{prefix}_lichen", (0.60, 0.58, 0.37), rough=0.86, double_sided=True)
    grass = [B.flat(f"bench_{prefix}_grass_a", (0.22, 0.40, 0.10), rough=0.78, double_sided=True),
             B.flat(f"bench_{prefix}_grass_b", (0.42, 0.54, 0.17), rough=0.78, double_sided=True),
             B.flat(f"bench_{prefix}_grass_straw", (0.62, 0.56, 0.28), rough=0.82, double_sided=True)]
    fern = B.flat(f"bench_{prefix}_fern", (0.20, 0.40, 0.115), rough=0.76, double_sided=True)
    return stone, moss, lichen, grass, fern


def _tuft(gmap, mats, rng, pos, n=7, hmin=0.16, hmax=0.42, spread=0.05, droop=(0.03, 0.13), width=(0.022, 0.04)):
    for b in range(n):
        a = rng.uniform(0, TAU)
        base = Vector((pos[0] + rng.uniform(-spread, spread), pos[1] + rng.uniform(-spread, spread), pos[2]))
        h = rng.uniform(hmin, hmax)
        lean = rng.uniform(0.03, 0.16)
        tip = base + Vector((math.cos(a) * lean, math.sin(a) * lean, h))
        m = mats[rng.choices(range(len(mats)), weights=[0.45, 0.38, 0.17], k=1)[0]]
        blade(gmap[m], base, tip, rng.uniform(*width), out_dir=(math.cos(a), math.sin(a), 0), droop=rng.uniform(*droop), segs=4)


def _fern(gmap, mat, rng, origin, angle, length=0.42, height=0.34, stem_mat=None, name="fern"):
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
                leaf_geo(gmap[mat], p, side * sd + Vector((0, 0, 0.20)), l, 0.05, normal=(0, 0, 1), fold=0.22, segs=2, shape="lance")
        prev = p
    if stem_mat is not None:
        B.tube(name, [pts[0], pts[3] + Vector((0, 0, 0.01)), pts[-1]], [0.011, 0.008, 0.003], 5, stem_mat)


def _dress(name, objs, moss_mats, lichen, grass_mats, fern_mat, caps, lichens, tufts, ferns, seed, tuft_ring=16, ring_r=(0.95, 1.42), ring_y=0.78):
    """Moss blankets, lichen spots, base grasses and top tufts/ferns on placed boulders."""
    B.set_collection(name + "_Moss_Lichen")
    for i, (cx, cy, rx, ry, thick, mi) in enumerate(caps):
        moss_cap(f"{name.lower()}_moss_cap_{i}", objs, cx, cy, rx, ry, moss_mats[mi % 3], thick=thick, seed=seed + i * 1.7, sink=0.014)
    lgeo = Geo()
    for i, (lx, ly, rx, ry, rz) in enumerate(lichens):
        z = rock_top(objs, lx, ly, search=0.12)
        if z < -1e8:
            continue
        tmp = Geo()
        sphere_geo(tmp, (0, 0, 0), (rx, ry, rz), segs=9, rings=4)
        for (vx, vy, vz) in tmp.verts:
            d = 1.0 + 0.18 * math.sin(vx * 40 + i) * math.sin(vy * 37 + i * 2.1)
            lgeo.verts.append((lx + vx * d, ly + vy * d, z + rz * 0.45 + vz * d))
        base = len(lgeo.verts) - len(tmp.verts)
        lgeo.faces.extend(tuple(base + q for q in f) for f in tmp.faces)
    lgeo.build(name.lower() + "_lichen_spots", lichen, smooth=True)

    B.set_collection(name + "_Grasses_Ferns")
    gmap = {grass_mats[0]: Geo(), grass_mats[1]: Geo(), grass_mats[2]: Geo(), fern_mat: Geo()}
    grng = random.Random(seed + 21)
    for i in range(tuft_ring):
        a = grng.uniform(0, TAU)
        rr = grng.uniform(*ring_r)
        px, py = math.cos(a) * rr * 0.95, math.sin(a) * rr * ring_y - 0.02
        _tuft(gmap, grass_mats, grng, (px, py, 0.0), n=grng.randint(6, 9), hmin=0.19, hmax=0.46, spread=0.055)
    for (tx, ty) in tufts:
        z = rock_top(objs, tx, ty, search=0.14)
        if z < -1e8:
            continue
        _tuft(gmap, grass_mats, grng, (tx, ty, z - 0.025), n=8, hmin=0.14, hmax=0.31, spread=0.045, droop=(0.05, 0.16), width=(0.020, 0.034))
    for k, (fx, fy, ang, ln, hg) in enumerate(ferns):
        z = rock_top(objs, fx, fy, search=0.14)
        if z < -1e8:
            continue
        _fern(gmap, fern_mat, grng, (fx, fy, z - 0.02), ang, ln, hg, stem_mat=grass_mats[0], name=f"{name.lower()}_fern_stem_{k}")
    for m, g in gmap.items():
        g.build(f"{name.lower()}_{m.name.split('_')[-1]}_geometry", m, smooth=True)


def build_rock_a():
    NAME = "Phase3_GrassRockA"
    begin(NAME, 3401)
    rng = random.Random(3401)
    prefix = "grassrocka"
    stone, moss_mats, lichen, grass_mats, fern_mat = _mats(prefix)
    B.set_collection("RockA_Boulders")
    specs = [
        ("main", (0.10, -0.06, 0.55), (1.02, 0.82, 0.80), (0.07, 0.11, 0.38), 3, 0.135, 8, 1.35),
        ("left", (-1.02, 0.36, 0.31), (0.66, 0.57, 0.48), (-0.13, 0.18, -0.30), 3, 0.14, 6, 1.55),
        ("right", (1.02, 0.36, 0.28), (0.58, 0.50, 0.42), (0.14, -0.22, 0.52), 3, 0.14, 6, 1.55),
        ("front_small", (1.04, -0.46, 0.11), (0.38, 0.32, 0.22), (0.12, 0.1, 0.8), 2, 0.13, 5, 1.7),
        ("front_low", (-0.40, 0.82, 0.11), (0.34, 0.28, 0.18), (-0.1, 0.18, 0.25), 2, 0.14, 5, 1.7),
        ("rear", (-0.25, -0.62, 0.14), (0.44, 0.34, 0.26), (0.1, 0.2, -0.5), 2, 0.14, 5, 1.6),
    ]
    objs = []
    for nm, c, radii, rot, sd, rough, chips, freq in specs:
        objs.append(boulder(f"rockA_{nm}", c, radii, stone, seed=3410 + len(objs) * 7, rot=rot, subdiv=sd, rough=rough, chips=chips, freq=freq, chip_depth=(0.66, 0.90)))
    main = objs[0]
    caps = [(0.08, -0.10, 0.57, 0.44, 0.060, 0), (0.36, 0.12, 0.30, 0.24, 0.046, 1), (-0.22, 0.18, 0.26, 0.22, 0.042, 2),
            (-1.02, 0.36, 0.40, 0.32, 0.055, 1), (-1.12, 0.24, 0.22, 0.19, 0.040, 2), (1.02, 0.36, 0.35, 0.28, 0.052, 0),
            (0.96, 0.26, 0.2, 0.17, 0.035, 1), (1.04, -0.46, 0.22, 0.18, 0.040, 2), (-0.40, 0.82, 0.21, 0.17, 0.036, 0),
            (-0.25, -0.62, 0.26, 0.19, 0.040, 1)]
    lichens = [(0.48, 0.30, 0.13, 0.09, 0.012), (-0.62, 0.40, 0.12, 0.09, 0.012), (0.62, -0.40, 0.10, 0.08, 0.010), (-0.42, 0.72, 0.11, 0.07, 0.010), (1.22, 0.10, 0.09, 0.08, 0.010)]
    tufts = [(0.38, -0.22), (-0.42, 0.20), (-1.15, 0.22), (0.96, 0.20), (0.62, 0.42), (0.06, 0.16), (-0.30, -0.52)]
    ferns = [(0.62, 0.28, 0.3, 0.42, 0.32), (-0.90, 0.50, 2.2, 0.40, 0.30), (-0.05, -0.52, 4.3, 0.38, 0.32), (-0.40, 0.84, 1.0, 0.44, 0.36), (1.04, -0.34, -0.6, 0.34, 0.26)]
    _dress("RockA", objs, moss_mats, lichen, grass_mats, fern_mat, caps, lichens, tufts, ferns, seed=3415, tuft_ring=18, ring_r=(1.02, 1.48), ring_y=0.72)
    stats = finish(NAME, {"description": "Broad moss-capped fieldstone boulder cluster (~3.3m wide) for paths, bridges and swamp edges."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (3.9, 5.3, 2.7), "target": (0.0, 0.02, 0.62), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (-2.4, 3.3, 1.8), "target": (-0.15, 0.18, 0.66), "lens": 48, "samples": 32},
    ], ground_color=(0.20, 0.29, 0.13), sky=(0.45, 0.55, 0.68), exposure=0.62)


def build_rock_b():
    NAME = "Phase3_GrassRockB"
    begin(NAME, 3421)
    rng = random.Random(3421)
    prefix = "grassrockb"
    stone, moss_mats, lichen, grass_mats, fern_mat = _mats(prefix)
    B.set_collection("RockB_Outcrop")
    specs = [
        ("monolith", (0.05, 0.06, 0.93), (0.72, 0.60, 1.04), (0.07, -0.09, 0.42), 3, 0.15, 8, 1.3),
        ("left_slab", (-0.74, 0.12, 0.55), (0.53, 0.46, 0.69), (-0.16, 0.24, -0.36), 3, 0.145, 7, 1.45),
        ("right_low", (0.88, 0.30, 0.32), (0.55, 0.45, 0.43), (0.10, -0.21, 0.62), 3, 0.14, 6, 1.55),
        ("front_low", (-0.28, 0.72, 0.18), (0.43, 0.34, 0.28), (-0.08, 0.15, 0.22), 2, 0.14, 5, 1.6),
        ("crown_slab", (0.06, -0.01, 1.90), (0.45, 0.37, 0.25), (0.15, 0.14, 0.86), 2, 0.13, 5, 1.7),
    ]
    objs = []
    for nm, c, radii, rot, sd, rough, chips, freq in specs:
        objs.append(boulder(f"rockB_{nm}", c, radii, stone, seed=3430 + len(objs) * 11, rot=rot, subdiv=sd, rough=rough, chips=chips, freq=freq, chip_depth=(0.66, 0.90)))
    caps = [(0.03, -0.02, 0.46, 0.37, 0.056, 0), (0.24, 0.15, 0.24, 0.21, 0.042, 1), (-0.74, 0.12, 0.33, 0.27, 0.050, 1),
            (-0.88, 0.06, 0.20, 0.18, 0.036, 2), (0.86, 0.30, 0.32, 0.25, 0.050, 2), (0.68, 0.25, 0.19, 0.16, 0.034, 0),
            (-0.28, 0.72, 0.24, 0.19, 0.038, 0), (0.28, -0.24, 0.18, 0.14, 0.034, 1)]
    lichens = [(0.46, 0.26, 0.12, 0.09, 0.012), (-0.40, 0.34, 0.12, 0.09, 0.011), (-0.80, 0.36, 0.10, 0.08, 0.010), (0.74, 0.38, 0.10, 0.08, 0.010), (0.06, 0.16, 0.10, 0.08, 0.010)]
    tufts = [(0.36, -0.10), (-0.20, 0.14), (0.78, 0.24), (-0.76, 0.20), (-0.52, 0.52), (1.08, 0.14), (-0.66, -0.12)]
    ferns = [(-0.86, 0.30, 2.3, 0.40, 0.34), (0.74, 0.36, 0.25, 0.40, 0.32), (0.05, -0.52, 4.4, 0.40, 0.38), (0.12, -0.38, -0.8, 0.34, 0.30), (-0.36, 0.70, 1.1, 0.42, 0.36)]
    _dress("RockB", objs, moss_mats, lichen, grass_mats, fern_mat, caps, lichens, tufts, ferns, seed=3435, tuft_ring=18, ring_r=(1.02, 1.52), ring_y=0.70)
    stats = finish(NAME, {"description": "Tall leaning mossy outcrop with chipped boulder slabs, lichen, grass tufts and ferns."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (4.3, 5.8, 3.0), "target": (0.0, 0.05, 0.96), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (-2.9, 3.4, 2.2), "target": (-0.15, 0.15, 0.92), "lens": 46, "samples": 32},
    ], ground_color=(0.20, 0.29, 0.13), sky=(0.45, 0.55, 0.68), exposure=0.62)
