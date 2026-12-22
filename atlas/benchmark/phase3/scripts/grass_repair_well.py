"""Phase3_GrassWell - handcrafted village well (Blender 5.3.1).

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/grass_repair_well.py
Full replacement for the primitive stone-ball well: three staggered courses of
individually shaped fieldstones around a mortar core, capstone coping, shaped
oak posts on stone feet, twin tie beams, knee braces, iron straps/pegs, windlass
drum and crank, coiled + hanging rope, stave bucket, slate gable roof with
individual slates, rafters, purlins, bargeboards and finials.
Local coords: +Y front, Z up, origin at ground centre.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grass_repair_common import *   # noqa: F401,F403  (B, Geo, helpers, begin, finish, render)

NAME = "Phase3_GrassWell"
begin(NAME, 3101)
rng = random.Random(3101)

# ---------------------------------------------------------------------------
# Materials (reuse the benchmark cottage sets + new swamp/rope/water sets)
# ---------------------------------------------------------------------------
stone = swamp_pbr("bench_grasswell_fieldstone", "opt_fieldstone", rough=0.93, normal_strength=1.15, uv_tile=2.3)
coping = swamp_pbr("bench_grasswell_coping", "opt_stone", rough=0.82, normal_strength=0.9, uv_tile=1.15)
oak = swamp_pbr("bench_grasswell_oak", "opt_oak", rough=0.82, normal_strength=0.9, uv_tile=1.5)
slate_a = swamp_pbr("bench_grasswell_slate", "opt_slate", rough=0.78, normal_strength=0.85, uv_tile=1.0)
slate_b = swamp_pbr("bench_grasswell_slate_brown", "opt_slate", rough=0.80, normal_strength=0.85, uv_tile=1.0)
slate_moss = swamp_pbr("bench_grasswell_slate_lichen", "opt_slate_moss", rough=0.83, normal_strength=0.85, uv_tile=1.0)
rope = swamp_pbr("bench_grasswell_rope", "opt_rope", rough=0.86, normal_strength=0.9, uv_tile=0.24)
water = swamp_pbr("bench_grasswell_water", "opt_water", rough=0.06, normal_strength=0.45, uv_tile=1.7)
moss = swamp_pbr("bench_grasswell_moss", "opt_moss", rough=0.9, normal_strength=0.8, uv_tile=0.6)
bark = swamp_pbr("bench_grasswell_dark_oak", "opt_bark", rough=0.85, normal_strength=0.8, uv_tile=0.8)
iron = B.flat("bench_grasswell_forged_iron", (0.052, 0.056, 0.06), rough=0.42, metal=0.78)
brass = B.flat("bench_grasswell_brass", (0.72, 0.48, 0.16), rough=0.3, metal=0.85)
mortar = B.flat("bench_grasswell_lime_mortar", (0.30, 0.275, 0.235), rough=0.95)
shaft = B.flat("bench_grasswell_wet_shaft", (0.075, 0.085, 0.08), rough=0.75)
leaf_dark = B.flat("bench_grasswell_ivy_dark", (0.10, 0.26, 0.075), rough=0.74, double_sided=True)
leaf_light = B.flat("bench_grasswell_ivy_light", (0.28, 0.47, 0.15), rough=0.72, double_sided=True)
grass_a = B.flat("bench_grasswell_grass_a", (0.25, 0.43, 0.12), rough=0.78, double_sided=True)
grass_b = B.flat("bench_grasswell_grass_b", (0.42, 0.55, 0.18), rough=0.78, double_sided=True)
stem = B.flat("bench_grasswell_stem", (0.17, 0.32, 0.10), rough=0.8)
flower_coral = B.flat("bench_grasswell_flower_coral", (0.93, 0.28, 0.22), rough=0.62, double_sided=True)
flower_cream = B.flat("bench_grasswell_flower_cream", (1.0, 0.87, 0.62), rough=0.64, double_sided=True)
flower_gold = B.flat("bench_grasswell_flower_gold", (1.0, 0.66, 0.14), rough=0.6, double_sided=True)
flower_pink = B.flat("bench_grasswell_flower_pink", (0.93, 0.45, 0.60), rough=0.62, double_sided=True)
flower_center = B.flat("bench_grasswell_flower_center", (0.50, 0.28, 0.045), rough=0.7)
glass_warm = B.flat("bench_grasswell_lantern_glass", (1.0, 0.72, 0.34), rough=0.15, emit_color=(1.0, 0.5, 0.16), emit_strength=7.0)

# ===========================================================================
# 1. STONE RING: mortar core, wet shaft, three courses of shaped fieldstone
# ===========================================================================
B.set_collection("01_Fieldstone_Ring")
R_IN = 1.76
# stepped mortar core (outer face sits behind the outer stone faces)
B.lathe("ring_mortar_core", [(2.58, 0.0), (2.58, 0.08), (2.53, 0.25), (2.51, 0.50), (2.46, 0.69), (1.80, 0.69), (1.79, 0.62), (1.79, 0.015)],
        56, mortar, smooth=False, uv_tile=1.6)
# dark wet shaft liner below the stone wall
B.lathe("ring_wet_shaft", [(1.795, 0.70), (1.79, 0.50), (1.80, 0.02)], 48, shaft, smooth=True)
# water surface at z=0.02 (about 0.86 m below the rim)
wgeo = Geo()
NSEG = 48
R_WATER = 1.78
wgeo.v((0, 0, 0.02))
for k in range(NSEG + 1):
    a = TAU * k / NSEG
    wgeo.v((math.cos(a) * R_WATER, math.sin(a) * R_WATER, 0.02))
for k in range(NSEG):
    wgeo.faces.append((0, 1 + k, 2 + k))
wgeo.build("well_water_surface", water, smooth=True, uv_tile=1.7)

courses = [
    # z centre, height, count, outer radius, angular phase, turnaround
    (0.130, 0.26, 20, 2.70, 0.00, 0.06),
    (0.385, 0.25, 21, 2.64, 0.5, 0.055),
    (0.630, 0.25, 19, 2.57, 0.13, 0.05),
]
for ci, (zc, hh, n, rout, phase, bulge) in enumerate(courses):
    rmid = (R_IN + rout) * 0.5
    radial = rout - R_IN
    circ = TAU * rmid / n
    for i in range(n):
        ang = phase * TAU / n + i * TAU / n + rng.uniform(-0.028, 0.028)
        tang = circ - rng.uniform(0.025, 0.06)
        rad = radial + rng.uniform(-0.03, 0.05) + (bulge if rng.random() < 0.35 else 0.0)
        vert = hh + rng.uniform(-0.022, 0.022)
        rr = rmid + rng.uniform(-0.022, 0.03)
        c = (math.cos(ang) * rr, math.sin(ang) * rr, zc + rng.uniform(-0.012, 0.012))
        stone_block(f"ring_stone_c{ci}_{i:02d}", c, (tang, rad, vert), stone, rng,
                    rot=(rng.uniform(-0.03, 0.03), rng.uniform(-0.04, 0.04), ang + PI / 2 + rng.uniform(-0.03, 0.03)),
                    bevel=0.058, rough=0.075, subdiv=0, freq=2.2)

# coping: sixteen independently shaped capstones, inner lip overhanging the shaft
B.set_collection("02_Coping")
NCAP = 16
for i in range(NCAP):
    ang = (i + 0.5) * TAU / NCAP + rng.uniform(-0.018, 0.018)
    r_out = 2.80 + rng.uniform(-0.045, 0.035)
    r_in = 1.65 + rng.uniform(-0.025, 0.03)
    rm = (r_in + r_out) * 0.5
    tang = TAU * rm / NCAP - rng.uniform(0.03, 0.055)
    c = (math.cos(ang) * rm, math.sin(ang) * rm, 0.80 + rng.uniform(-0.012, 0.016))
    stone_block(f"coping_capstone_{i:02d}", c, (tang, r_out - r_in, 0.15 + rng.uniform(-0.012, 0.018)), coping, rng,
                rot=(rng.uniform(-0.025, 0.025), rng.uniform(-0.035, 0.035), ang + PI / 2 + rng.uniform(-0.028, 0.028)),
                bevel=0.05, rough=0.055, subdiv=0, freq=1.9)
# bucket ledge: broad dressed slab resting on the front coping
stone_block("bucket_ledge_slab", (0.36, 2.02, 0.935), (1.16, 0.70, 0.12), coping, rng, rot=(0.025, -0.01, 0.03), bevel=0.045, rough=0.035, subdiv=0)
stone_block("bucket_ledge_corbel", (0.36, 1.90, 0.83), (0.78, 0.42, 0.12), coping, rng, rot=(0, 0, -0.02), bevel=0.04, rough=0.04, subdiv=0)

# ===========================================================================
# 2. TIMBER STAND: stone feet, shaped oak posts, straps, braces, tie beams
# ===========================================================================
B.set_collection("03_Timber_Stand")
PX, POST_Y = 2.38, 0.0
for sx in (-1, 1):
    stone_block(f"post_foot_block_{sx}", (sx * PX, POST_Y, 0.155), (0.68, 0.84, 0.31), coping, rng, bevel=0.05, rough=0.05, subdiv=1)
    B.box(f"post_iron_shoe_{sx}", (sx * PX, POST_Y, 0.345), (0.44, 0.44, 0.085), iron, bevel=0.02)
    prof = [(0.205, 0.30), (0.205, 0.41), (0.180, 0.48), (0.170, 1.05), (0.176, 1.78), (0.164, 2.65),
            (0.176, 3.15), (0.164, 3.92), (0.198, 4.02), (0.198, 4.21), (0.150, 4.28), (0.150, 4.40)]
    B.lathe(f"post_shaped_{sx}", prof, 8, oak, center=(sx * PX, POST_Y, 0), smooth=False, twist=PI / 8, uv_tile=1.4)
    # forged iron straps with rivets around the posts
    for zi, zz in zip((0, 1), (0.46, 3.97)):
        B.ring_torus(f"post_iron_strap_{sx}_{zi}", (sx * PX, POST_Y, zz), 0.207 if zi == 0 else 0.206, 0.026, iron, segments=28, sides=8)
        for k in range(4):
            a = PI / 4 + k * PI / 2
            B.sphere_uv(f"post_strap_rivet_{sx}_{zi}_{k}", (sx * PX + math.cos(a) * 0.224, POST_Y + math.sin(a) * 0.224, zz), (0.03, 0.03, 0.03), iron, segments=8, rings=5)
    # axle bearing strap on top of the post
    B.box(f"post_bearing_plate_{sx}", (sx * PX, POST_Y, 3.245), (0.30, 0.46, 0.12), iron, bevel=0.025)
# twin tie beams carried by the posts
for sy in (-1, 1):
    B.box(f"tie_beam_{'front' if sy > 0 else 'back'}", (0, sy * 0.32, 4.38), (5.86, 0.19, 0.31), oak, bevel=0.04, segments=2)
    for sx in (-1, 1):
        # shaped beam-end corbels & knee braces
        B.beam(f"knee_brace_{sx}_{sy}", (sx * 2.20, sy * 0.32, 3.72), (sx * 1.52, sy * 0.32, 4.24), 0.115, 0.14, oak, bevel=0.025)
        B.box(f"tie_end_block_{sx}_{sy}", (sx * 2.84, sy * 0.32, 4.38), (0.30, 0.26, 0.37), oak, bevel=0.04, rot=(0, 0, sy * 0.0))
        # oak pegs through the joints
        for zz in (4.36, 4.10):
            cyl(f"tie_peg_{sx}_{sy}_{zz}", (sx * 2.34, sy * 0.435, zz), (sx * 2.34, sy * 0.47, zz), 0.032, bark, sides=8)
        cyl(f"brace_peg_{sx}_{sy}", (sx * 2.12, sy * (0.32 + 0.085), 3.82), (sx * 2.12, sy * (0.32 + 0.105), 3.82), 0.03, bark, sides=8)
# king post + struts under the ridge
B.box("king_post", (0, 0, 5.10), (0.17, 0.22, 1.20), oak, bevel=0.03, segments=2)
for sy in (-1, 1):
    B.beam(f"king_strut_{sy}", (0, sy * 1.05, 4.50), (0, sy * 0.12, 5.86), 0.12, 0.13, oak, bevel=0.025)

# ===========================================================================
# 3. WINDLASS, CRANK, ROPE AND OAK BUCKET
# ===========================================================================
B.set_collection("04_Windlass_Rope_Bucket")
AZ = 3.24
cyl("windlass_iron_axle", (-2.72, 0, AZ), (2.90, 0, AZ), 0.072, iron, sides=14)
for xx in (-2.58, 2.58):
    cyl(f"axle_bearing_collar_{xx}", (xx - 0.045, 0, AZ), (xx + 0.045, 0, AZ), 0.118, iron, sides=16)
drum_pts = [(-0.88, 0, AZ), (-0.82, 0, AZ), (-0.74, 0, AZ), (-0.62, 0, AZ), (-0.45, 0, AZ), (-0.10, 0, AZ),
            (0.22, 0, AZ), (0.55, 0, AZ), (0.68, 0, AZ), (0.80, 0, AZ), (0.88, 0, AZ)]
drum_r = [0.19, 0.365, 0.365, 0.285, 0.258, 0.252, 0.252, 0.258, 0.285, 0.365, 0.19]
B.tube("windlass_drum", drum_pts, drum_r, 22, oak, smooth=True, uv_tile=1.2)
for xx in (-0.82, -0.70, 0.70, 0.82):
    cyl(f"drum_iron_hoop_{xx}", (xx - 0.028, 0, AZ), (xx + 0.028, 0, AZ), 0.371 if abs(xx) > 0.75 else 0.292, iron, sides=24)
# helical rope coils wound on the drum (front tangent point at +Y)
coil = []
TURNS = 7
for i in range(TURNS * 24 + 1):
    t = i / 24.0
    a = TAU * t
    xx = 0.165 + t * (0.475 / TURNS)
    rr = 0.252 + 0.043 + 0.006 * math.sin(t * 6.0)
    coil.append((xx, math.cos(a) * rr, AZ + math.sin(a) * rr))
B.tube("windlass_rope_coil", coil, 0.035, 8, rope, smooth=True, uv_tile=0.22)
# hanging rope from drum front tangent down to the bucket handle
hang = [(0.42, 0.292, AZ - 0.288), (0.421, 0.302, 2.80), (0.416, 0.300, 2.55), (0.424, 0.302, 2.28),
        (0.419, 0.300, 2.02), (0.421, 0.296, 1.84), (0.420, 0.288, 1.70), (0.420, 0.282, 1.635)]
B.tube("well_rope_hanging", hang, 0.036, 9, rope, smooth=True, uv_tile=0.22)
B.sphere_uv("well_rope_knot", (0.42, 0.282, 1.635), (0.062, 0.062, 0.05), rope, segments=10, rings=6)
# bucket: coopered staves as a lathed shell, iron bands, rope bail
BX, BY, BZ = 0.42, 0.28, 0.975
bucket_prof = [(0.0, 0.0), (0.215, 0.0), (0.238, 0.025), (0.262, 0.20), (0.286, 0.385), (0.294, 0.405),
               (0.276, 0.405), (0.268, 0.39), (0.247, 0.20), (0.222, 0.05), (0.0, 0.04)]
B.lathe("bucket_stave_shell", bucket_prof, 18, oak, center=(BX, BY, BZ), smooth=False, uv_tile=0.42, twist=0.0)
for zi, (zz, rr) in enumerate(((0.085, 0.252), (0.215, 0.272), (0.365, 0.289))):
    B.ring_torus(f"bucket_iron_band_{zi}", (BX, BY, BZ + zz), rr, 0.019, iron, segments=28, sides=8)
for k in range(18):
    a = k * TAU / 18
    B.box(f"bucket_stave_seam_{k}", (BX + math.cos(a) * 0.273, BY + math.sin(a) * 0.273, BZ + 0.20), (0.012, 0.014, 0.36), bark,
          rot=(0, 0.085, a + PI / 2), bevel=0.003)
# rope bail handle
bail = []
for i in range(19):
    a = PI * i / 18
    bail.append((BX + math.cos(a) * 0.288, BY, BZ + 0.405 + math.sin(a) * 0.255))
B.tube("bucket_rope_handle", bail, 0.029, 8, rope, smooth=True, uv_tile=0.22)
for sx in (-1, 1):
    B.sphere_uv(f"bucket_handle_knot_{sx}", (BX + sx * 0.29, BY, BZ + 0.40), (0.05, 0.043, 0.045), rope, segments=10, rings=6)
# hand crank on the right (+X) axle end
B.beam("crank_arm", (2.835, 0.0, AZ), (2.835, 0.075, 2.70), 0.075, 0.056, iron, up=(1, 0, 0), bevel=0.018)
cyl("crank_hub", (2.77, 0, AZ), (2.90, 0, AZ), 0.135, iron, sides=18)
cyl("crank_pivot_boss", (2.80, 0.075, 2.70), (2.90, 0.075, 2.70), 0.075, iron, sides=14)
cyl("crank_handle_iron", (2.835, 0.075, 2.70), (3.005, 0.075, 2.70), 0.036, iron, sides=12)
cyl("crank_handle_grip", (2.885, 0.075, 2.70), (2.995, 0.075, 2.70), 0.052, oak, sides=14, radii=[0.045, 0.056, 0.056, 0.045])

# ===========================================================================
# 4. ROOF: deck, rafters, purlins, gable frames, bargeboards, finials, slates
# ===========================================================================
B.set_collection("05_Timber_Roof_Frame")
EAVE_Y, EAVE_Z, RIDGE_Z = 2.58, 4.52, 6.07
SLOPE = RIDGE_Z - EAVE_Z
THETA = math.atan2(SLOPE, EAVE_Y)
COS, SIN = math.cos(THETA), math.sin(THETA)
UPSLOPE_LEN = math.hypot(SLOPE, EAVE_Y)
for s in (-1, 1):
    B.box(f"roof_deck_{s}", (0, s * EAVE_Y * 0.5, (EAVE_Z + RIDGE_Z) * 0.5 - 0.058), (6.06, 0.085, UPSLOPE_LEN + 0.04), oak, rot=(s * (PI / 2 - THETA), 0, 0), bevel=0.02)
    for i, xx in enumerate((-2.66, -1.60, -0.54, 0.54, 1.60, 2.66)):
        B.beam(f"rafter_{s}_{i}", (xx, s * (EAVE_Y - 0.02), EAVE_Z - 0.035), (xx, s * 0.03, RIDGE_Z - 0.03), 0.108, 0.155, oak, bevel=0.022)
    for i, yy in enumerate((1.25, 2.34)):
        zz = RIDGE_Z - SLOPE * (yy / EAVE_Y) - 0.115
        B.box(f"purlin_{s}_{i}", (0, s * yy, zz), (5.76, 0.12, 0.145), oak, bevel=0.024)
    B.box(f"fascia_{s}", (0, s * (EAVE_Y + 0.015), EAVE_Z - 0.02), (6.08, 0.085, 0.20), oak, bevel=0.025)
B.box("ridge_beam", (0, 0, RIDGE_Z - 0.085), (5.86, 0.17, 0.21), oak, bevel=0.03, segments=2)
for sx in (-1, 1):
    # open timber gable frames
    B.box(f"gable_collar_{sx}", (sx * 2.72, 0, 4.70), (0.145, 4.05, 0.19), oak, bevel=0.03, segments=2)
    B.box(f"gable_king_{sx}", (sx * 2.72, 0, 5.32), (0.13, 0.18, 1.10), oak, bevel=0.028)
    for s in (-1, 1):
        B.beam(f"gable_strut_{sx}_{s}", (sx * 2.72, s * 1.66, 4.80), (sx * 2.72, s * 0.10, 5.74), 0.115, 0.13, oak, bevel=0.024)
        B.beam(f"gable_low_strut_{sx}_{s}", (sx * 2.72, s * 2.30, 4.72), (sx * 2.72, s * 1.35, 5.15), 0.10, 0.115, oak, bevel=0.022)
        # bargeboards along both slopes, with pendant blocks at the eaves
        B.beam(f"bargeboard_{sx}_{s}", (sx * 3.02, s * (EAVE_Y + 0.03), EAVE_Z - 0.13), (sx * 3.02, 0, RIDGE_Z + 0.045), 0.09, 0.25, oak, bevel=0.03)
        B.box(f"barge_pendant_{sx}_{s}", (sx * 3.02, s * (EAVE_Y - 0.12), EAVE_Z - 0.15), (0.115, 0.20, 0.20), oak, bevel=0.045, rot=(PI / 4, 0, 0))
        B.box(f"barge_eave_block_{sx}_{s}", (sx * 3.02, s * (EAVE_Y + 0.0), EAVE_Z - 0.045), (0.13, 0.30, 0.11), oak, bevel=0.03)
    # carved oak finials at the ridge ends
    fin = [(0, 0), (0.14, 0.25), (0.06, 0.46), (0.20, 0.70), (0.045, 0.62), (0, 0.86), (-0.045, 0.62), (-0.20, 0.70), (-0.06, 0.46), (-0.14, 0.25)]
    fin = [(a * 0.50, b * 0.52) for a, b in fin]
    B.extrude_poly(f"ridge_finial_{sx}", fin, 0.14, oak, origin=(sx * 3.02, 0, RIDGE_Z - 0.02), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.022)
    B.box(f"finial_collar_{sx}", (sx * 3.02, 0, RIDGE_Z - 0.01), (0.13, 0.23, 0.085), iron, bevel=0.022, rot=(0, 0, 0))

B.set_collection("06_Slate_Roof")
roof_geos = {slate_a: Geo(), slate_b: Geo(), slate_moss: Geo()}
srng = random.Random(3199)
WIDTH, LENGTH = 6.10, UPSLOPE_LEN + 0.06
ROW_STEP, COL_W, TILE_LEN, THICK = 0.268, 0.284, 0.455, 0.040
mats_weights = [0.54, 0.27, 0.19]
for s in (-1, 1):
    U = Vector((1, 0, 0))
    up = Vector((0, -s * COS, SIN))
    Nrm = Vector((0, s * SIN, COS))
    E = Vector((0, s * (EAVE_Y + 0.035), EAVE_Z + 0.008))
    nrows = int(math.ceil((LENGTH + 0.06) / ROW_STEP))
    for row in range(nrows):
        base_v = -0.045 + row * ROW_STEP
        stag = 0.5 * COL_W if row % 2 else 0.0
        for c in range(int(math.ceil(WIDTH / COL_W)) + 2):
            u = -WIDTH / 2 + (c + 0.5) * COL_W + stag + srng.uniform(-0.022, 0.022)
            if u < -WIDTH / 2 + 0.075 or u > WIDTH / 2 - 0.075:
                continue
            lt = TILE_LEN * srng.uniform(0.90, 1.06)
            ww = COL_W * srng.uniform(0.925, 1.035)
            v0 = base_v + srng.uniform(-0.016, 0.016)
            if v0 + lt > LENGTH + 0.11:
                lt = max(0.18, LENGTH + 0.11 - v0)
            cl = 0.052 * srng.uniform(0.7, 1.25)
            poly = [(-ww / 2, 0), (ww / 2, 0), (ww / 2, lt - cl), (ww / 2 - cl, lt), (-ww / 2 + cl, lt), (-ww / 2, lt - cl)]
            m = srng.choices([slate_a, slate_b, slate_moss], weights=mats_weights, k=1)[0]
            # lichen/moss concentrates toward the eaves and the ridge
            if row < 2 and srng.random() < 0.35:
                m = slate_moss
            geo = roof_geos[m]
            start = len(geo.verts)
            tilt = srng.uniform(-0.03, 0.03)
            for k, lift in ((0.0, 0.004), (THICK, 0.0)):
                for (uu, vv) in poly:
                    geo.verts.append(tuple(E + U * (u + uu) + up * (v0 + vv + lift) + Nrm * (0.030 + k + (0.0 if k == 0.0 else 0.0) + (vv / max(lt, 0.01)) * tilt)))
            n = len(poly)
            geo.faces.append(tuple(start + i for i in range(n - 1, -1, -1)))
            geo.faces.append(tuple(start + n + i for i in range(n)))
            for i in range(n):
                j = (i + 1) % n
                geo.faces.append((start + i, start + j, start + n + j, start + n + i))
for i, (m, geo) in enumerate(roof_geos.items()):
    geo.build(f"roof_slates_{i}", m, smooth=False, uv_tile=1.0)

# ridge caps: individually modelled mossy half-round tiles
ridge_profile = [(-0.215 * math.cos(a), RIDGE_Z + 0.055 + 0.245 * math.sin(a)) for a in [PI * j / 10 for j in range(11)]]
ridge_profile += [(0.205, RIDGE_Z + 0.015), (-0.205, RIDGE_Z + 0.015)]
for k in range(12):
    x0 = -3.01 + k * 0.505
    B.extrude_profile_x(f"ridge_cap_{k:02d}", [(y, z + (0.010 if k % 2 else 0.0)) for y, z in ridge_profile], x0 - 0.012, x0 + 0.49, slate_moss, bevel=0.022)

# ===========================================================================
# 5. LANTERN under the front tie beam (warm welcome light)
# ===========================================================================
B.set_collection("07_Lantern_Moss_Ivy")
LX, LY, LZ = -2.05, 0.52, 4.02
B.box("lantern_hanger", (LX, 0.34, 4.215), (0.045, 0.42, 0.045), iron, bevel=0.01)
B.tube("lantern_hook", [(LX, LY, 4.20), (LX, LY, 4.12), (LX, LY, 3.96), (LX, LY, 3.86)], [0.018, 0.018, 0.018, 0.028], 6, iron)
B.lathe("lantern_hood", [(0.025, 0.36), (0.075, 0.27), (0.125, 0.20), (0.25, 0.12), (0.27, 0.06), (0.20, 0.0)], 6, iron, center=(LX, LY, LZ - 0.02), smooth=False)
B.lathe("lantern_glass", [(0.115, 0.0), (0.185, 0.06), (0.185, 0.30), (0.115, 0.36)], 6, glass_warm, center=(LX, LY, LZ - 0.22), smooth=False)
B.lathe("lantern_base", [(0.02, 0.0), (0.215, 0.035), (0.235, 0.085), (0.18, 0.13)], 6, iron, center=(LX, LY, LZ - 0.36), smooth=False)
for k in range(6):
    a = k * TAU / 6 + PI / 6
    B.beam(f"lantern_bar_{k}", (LX + math.cos(a) * 0.192, LY + math.sin(a) * 0.192, LZ - 0.365), (LX + math.cos(a) * 0.192, LY + math.sin(a) * 0.192, LZ + 0.075), 0.024, 0.024, iron, bevel=0.006)

# moss cushions on coping, stone feet and ridge
mrng = random.Random(3155)
for i in range(12):
    a = mrng.uniform(0.2, PI - 0.2) if i < 8 else mrng.uniform(PI + 0.2, TAU - 0.2)
    rr = mrng.uniform(1.92, 2.68)
    if abs(rr - 2.2) < 0.25 and abs(math.sin(a) * rr - 2.0) < 0.5:
        continue
    B.ico_blob(f"coping_moss_{i}", (math.cos(a) * rr, math.sin(a) * rr, 0.885), (mrng.uniform(0.16, 0.36), mrng.uniform(0.14, 0.32), mrng.uniform(0.035, 0.07)),
               mrng.randint(1, 9999), moss, subdiv=2, amount=0.24, smooth=True)
for i, (mx, my, mz, sx_, sy_, sz_) in enumerate([(-2.40, 0.10, 0.31, 0.24, 0.28, 0.06), (2.42, -0.12, 0.315, 0.22, 0.26, 0.06),
                                                (-2.70, 0.02, 4.22, 0.16, 0.18, 0.05), (2.66, 0.02, 4.23, 0.15, 0.17, 0.055),
                                                (1.0, 0.0, RIDGE_Z + 0.265, 0.28, 0.19, 0.055), (-1.35, 0.03, RIDGE_Z + 0.265, 0.24, 0.17, 0.05),
                                                (-0.3, 2.55, EAVE_Z + 0.14, 0.26, 0.2, 0.05), (1.8, 2.50, EAVE_Z + 0.16, 0.22, 0.2, 0.05)]):
    B.ico_blob(f"moss_cushion_{i}", (mx, my, mz), (sx_, sy_, sz_), 4500 + i, moss, subdiv=2, amount=0.28, smooth=True)

# ivy climbing the right-hand post and spilling over the front tie beam
ivy_pts = [(2.565, 0.07, 0.325), (2.60, 0.03, 0.52), (2.57, -0.09, 0.78), (2.595, 0.02, 1.02), (2.555, 0.12, 1.30),
           (2.59, 0.03, 1.58), (2.565, -0.07, 1.88), (2.59, 0.05, 2.18), (2.56, 0.13, 2.46), (2.585, 0.02, 2.76),
           (2.565, -0.06, 3.05), (2.59, 0.07, 3.34), (2.56, 0.12, 3.62), (2.585, 0.03, 3.90), (2.58, 0.12, 4.14), (2.42, 0.38, 4.32), (1.90, 0.43, 4.42), (1.38, 0.44, 4.46)]
ivy_rad = [0.034, 0.032, 0.031, 0.030, 0.029, 0.028, 0.027, 0.026, 0.025, 0.024, 0.023, 0.022, 0.020, 0.018, 0.016, 0.014, 0.012, 0.008]
B.tube("ivy_main_stem", ivy_pts, ivy_rad, 7, stem, smooth=True)
ivy_branches = [
    [(2.595, 0.02, 1.02), (2.73, 0.08, 1.22), (2.74, 0.04, 1.46), (2.68, -0.04, 1.66)],
    [(2.57, -0.07, 1.88), (2.43, -0.10, 2.05), (2.40, 0.02, 2.26)],
    [(2.59, 0.05, 2.18), (2.75, 0.02, 2.38), (2.77, 0.08, 2.58), (2.70, 0.14, 2.71)],
    [(2.565, 0.13, 2.46), (2.42, 0.22, 2.64), (2.38, 0.24, 2.86)],
    [(2.585, 0.03, 3.25), (2.74, -0.03, 3.46), (2.76, 0.05, 3.66)],
    [(2.58, 0.12, 4.14), (2.64, 0.28, 4.34), (2.60, 0.46, 4.50), (2.45, 0.60, 4.58)],
    [(2.20, 0.42, 4.36), (2.18, 0.46, 4.24), (2.02, 0.50, 4.18), (1.92, 0.54, 4.05)],
    [(1.90, 0.43, 4.42), (1.80, 0.46, 4.28), (1.62, 0.48, 4.20)],
]
irng = random.Random(3177)
leaf_specs = []
for bi, br in enumerate(ivy_branches):
    B.tube(f"ivy_branch_{bi}", br, [0.018, 0.015, 0.011, 0.007][:len(br)] if len(br) <= 4 else [0.018] + [0.014] * (len(br) - 2) + [0.006], 6, stem, smooth=True)
    for j in range(max(2, len(br) * 2)):
        t = (j + 0.4) / (max(2, len(br) * 2))
        k = min(len(br) - 2, int(t * (len(br) - 1)))
        p = Vector(br[k]).lerp(Vector(br[k + 1]), t * (len(br) - 1) - k)
        leaf_specs.append(Vector((min(p.x, 2.64), p.y, p.z)))
for j, p in enumerate(ivy_pts):
    for sdir in (-1, 1):
        for q in range(3):
            leaf_specs.append(Vector(p) + Vector((sdir * (0.06 + 0.05 * q), 0.035 * (1 if q % 2 else -1), -0.04 + 0.045 * q)))
ivy_leaf_pts = [(-0.10, 0.0), (-0.07, 0.06), (-0.015, 0.035), (0.0, 0.115), (0.02, 0.035), (0.075, 0.06), (0.10, 0.0), (0.05, -0.055), (0.0, -0.035), (-0.05, -0.055)]
for n, p in enumerate(leaf_specs):
    # keep leaves on the outside of the right post
    if p.x < 2.48 and p.z < 4.15:
        p = Vector((2.56 + abs(p.x - 2.56), p.y, p.z))
    sdir = irng.choice((-1, 1))
    p.x = min(p.x, 2.64)
    sz = irng.uniform(0.75, 1.25)
    B.extrude_poly(f"ivy_leaf_{n:03d}", [(a * sz, b * sz) for a, b in ivy_leaf_pts], 0.016, leaf_dark if (n + len(leaf_specs)) % 4 else leaf_light,
                   origin=p, U=(0.82 * sdir, 0.32, 0.30 * irng.choice((-1, 1))), V=(-0.25 * sdir, 0.12, 0.88), N=(0.15 * sdir, 1.0, 0.2), bevel=0.0)
# a few trailing ivy leaves off the eave near the right-hand corner
for n in range(9):
    p = Vector((2.75 + irng.uniform(-0.10, 0.05), 2.28 + irng.uniform(-0.2, 0.24), 4.49 - n * 0.055 + irng.uniform(-0.04, 0.04)))
    sz = irng.uniform(0.7, 1.05)
    B.extrude_poly(f"ivy_eave_leaf_{n}", [(a * sz, b * sz) for a, b in ivy_leaf_pts], 0.016, leaf_dark if n % 3 else leaf_light,
                   origin=p, U=(0.85, -0.2, -0.45), V=(0.2, 0.1, 0.9), N=(0.2, 1.0, 0.25), bevel=0.0)

# ===========================================================================
# 6. BASE PLANTING: grass tufts and cottage-garden flowers on the front arcs
# ===========================================================================
B.set_collection("08_Base_Planting")
prng = random.Random(3188)
g_a, g_b = Geo(), Geo()
for clump in range(34):
    ang = prng.uniform(-0.25, PI + 0.25)
    rr = prng.uniform(2.735, 2.86)
    bx, by = math.cos(ang) * rr, math.sin(ang) * rr
    for b in range(prng.randint(3, 6)):
        a2 = ang + prng.uniform(-0.5, 0.5)
        base = Vector((bx + prng.uniform(-0.06, 0.06), by + prng.uniform(-0.06, 0.06), 0.0))
        h = prng.uniform(0.16, 0.42)
        lean = Vector((math.cos(a2), math.sin(a2), 0)) * prng.uniform(0.03, 0.16)
        tip = base + lean + Vector((0, 0, h))
        blade(g_a if prng.random() < 0.55 else g_b, base, tip, prng.uniform(0.032, 0.055), out_dir=(math.cos(a2), math.sin(a2), 0), droop=prng.uniform(0.03, 0.14), segs=4)
g_a.build("base_grass_dark", grass_a, smooth=True)
g_b.build("base_grass_light", grass_b, smooth=True)

f_rng = random.Random(3191)
petal_geos = {flower_coral: Geo(), flower_cream: Geo(), flower_gold: Geo(), flower_pink: Geo()}
center_geo = Geo()
leafgeo = Geo()
positions = [(-2.2, 1.72), (-1.55, 2.24), (-0.72, 2.58), (1.38, 2.38), (2.10, 1.86), (2.50, 1.26), (-2.55, 0.9), (2.62, 0.45),
             (-1.05, 2.68), (1.72, 2.16), (-2.40, -0.35), (2.45, -0.85), (0.05, 2.72)]
for fi, (fx, fy) in enumerate(positions):
    rr = math.hypot(fx, fy)
    if rr > 2.84:
        fx, fy = fx * 2.84 / rr, fy * 2.84 / rr
    h = f_rng.uniform(0.24, 0.46)
    base = Vector((fx, fy, 0.0))
    tip = base + Vector((f_rng.uniform(-0.07, 0.07), f_rng.uniform(-0.07, 0.07), h))
    B.tube(f"flower_stem_{fi:02d}", [base, base.lerp(tip, 0.5) + Vector((f_rng.uniform(-0.02, 0.02), 0.01, 0)), tip], [0.014, 0.011, 0.008], 6, stem)
    for li in range(3):
        la = fi * 1.7 + li * 2.1
        d = Vector((math.cos(la), math.sin(la), 0.45))
        leaf_geo(leafgeo, base.lerp(tip, 0.22 + 0.14 * li), d, f_rng.uniform(0.10, 0.16), 0.055, normal=(0, 0, 1), shape="lance")
    pmat = [flower_coral, flower_cream, flower_gold, flower_pink, flower_coral, flower_cream][fi % 6]
    npet = 5 if fi % 3 else 6
    rad = f_rng.uniform(0.075, 0.115)
    phase = f_rng.uniform(0, TAU)
    for pk in range(npet):
        pa = phase + TAU * pk / npet
        d = Vector((math.cos(pa), math.sin(pa), 0.28))
        leaf_geo(petal_geos[pmat], tip + Vector((0, 0, 0.004)), d, rad, rad * 0.78, normal=(0, 0, 1), fold=0.32, shape="round", segs=2)
    sphere_geo(center_geo, tip + Vector((0, 0, 0.024)), (rad * 0.30, rad * 0.30, rad * 0.24), segs=7, rings=4)
leafgeo.build("flower_leaves", leaf_dark, smooth=True)
for i, (m, geo) in enumerate(petal_geos.items()):
    geo.build(f"flower_petals_{i}", m, smooth=True)
center_geo.build("flower_centres", flower_center, smooth=True)

# ===========================================================================
# 7. EXPORT + 1024x768 REVIEW PLATES
# ===========================================================================
stats = finish(NAME, {"description": "Handcrafted fieldstone village well with slate gable roof, windlass, bucket and ivy."})
print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
render(NAME, [
    {"name": "hero", "pos": (8.9, 11.4, 6.3), "target": (0.0, 0.25, 2.95), "lens": 40, "samples": 40},
    {"name": "detail_front", "pos": (-1.2, 9.2, 3.4), "target": (0.1, 0.6, 2.45), "lens": 46, "samples": 40},
    {"name": "detail_gable", "pos": (9.4, 3.2, 5.1), "target": (0.2, 0.1, 3.3), "lens": 46, "samples": 36},
], ground_color=(0.20, 0.27, 0.13), sky=(0.40, 0.50, 0.64), exposure=0.2)
