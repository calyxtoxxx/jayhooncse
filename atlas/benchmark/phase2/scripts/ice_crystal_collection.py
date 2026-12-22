"""ATLAS Phase 2 - Ice Kingdom crystalline formation collection (5 assets).

Run: blender.exe -b -P ice_crystal_collection.py -- [SpireA SpireB Arch Cluster Geode]
Each asset is reset, authored, saved as an editable .blend, exported as GLB
and rendered as a 1024x768 review plate.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import ice_relic_lib as L
import atlas_bench as B

PI, TAU = math.pi, math.tau
M = None


def begin(name, seed):
    global M
    B.reset(name, seed=seed)
    M = L.make_materials()
    return bpy.data.objects.get(name)


# ===========================================================================
# 1. Phase2_IceCrystalSpireA - tall asymmetric crown of intergrown crystals
# ===========================================================================
def build_spire_a():
    name = "Phase2_IceCrystalSpireA"
    begin(name, 2201)
    B.set_collection("01_Bedrock_Snow")
    L.boulder("spireA_core_boulder", (0.0, -0.10, 0.30), (2.15, 1.75, 0.72), 3101, M["stone"], subdiv=4, amount=0.2, flat_bottom=-0.32)
    L.boulder("spireA_side_boulder_L", (-1.80, 0.48, 0.18), (1.05, 0.88, 0.48), 3102, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.2)
    L.boulder("spireA_side_boulder_R", (1.78, 0.36, 0.16), (1.0, 0.82, 0.44), 3103, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.18)
    L.boulder("spireA_side_boulder_B", (0.3, -1.28, 0.15), (1.05, 0.70, 0.40), 3104, M["stone"], subdiv=3, amount=0.22, flat_bottom=-0.17)
    drifts = [((1.22, 1.05, 0.20), (1.30, 0.86, 0.34), 3110),
              ((-1.52, 0.88, 0.18), (1.05, 0.72, 0.27), 3111),
              ((-1.42, -0.58, 0.44), (1.05, 0.88, 0.34), 3112),
              ((0.72, -1.18, 0.20), (1.35, 0.74, 0.30), 3113),
              ((1.98, -0.42, 0.15), (0.72, 0.66, 0.24), 3114),
              ((-0.38, 1.40, 0.14), (0.92, 0.56, 0.22), 3115),
              ((0.20, 0.15, 0.78), (1.22, 1.08, 0.34), 3116)]
    for i, (c, r, s) in enumerate(drifts):
        L.snow_drift(f"spireA_snow_{i}", c, r, s, 0.2, subdiv=3)

    B.set_collection("02_Intergrown_Crystals")
    # label, base, direction, length, radius, sides, material, bend, seed, opts
    main = [
        ("heart", (-0.10, -0.05, 0.10), (0.03, 0.0, 1.0), 10.52, 1.28, 7, "glacier", (0.85, -0.18, 0.0), 2210, {"twist": 0.28, "rough": 0.13, "tip": 0.22}),
        ("left_buttress", (-1.05, 0.10, 0.08), (-0.30, 0.04, 0.954), 6.9, 0.95, 6, "ice", (-0.55, 0.05, 0.0), 2211, {"twist": 0.3, "rough": 0.15}),
        ("front_right", (0.72, 0.52, 0.08), (0.34, 0.20, 0.918), 5.8, 0.82, 5, "glacier", (0.42, 0.22, 0.0), 2212, {"twist": 0.34, "rough": 0.17}),
        ("rear_tower", (0.42, -0.70, 0.08), (0.14, -0.30, 0.943), 7.35, 0.90, 6, "ice", (0.30, -0.35, 0.0), 2213, {"twist": 0.27, "rough": 0.15}),
        ("left_front", (-0.62, 0.78, 0.08), (-0.36, 0.30, 0.88), 3.75, 0.56, 6, "aurora", (-0.25, 0.18, 0.0), 2214, {"twist": 0.36, "rough": 0.18}),
        ("right_flank", (1.42, -0.22, 0.08), (0.52, -0.02, 0.854), 4.35, 0.60, 5, "glacier", (0.50, 0.12, 0.0), 2215, {"twist": 0.32, "rough": 0.18}),
        ("rear_left", (-0.95, -0.62, 0.08), (-0.30, -0.36, 0.88), 4.95, 0.66, 6, "glacier", (-0.30, -0.28, 0.0), 2216, {"twist": 0.3, "rough": 0.17}),
        ("front_low", (0.10, 1.02, 0.05), (0.05, 0.44, 0.896), 2.55, 0.42, 5, "ice", (0.08, 0.26, 0.0), 2217, {"twist": 0.34, "rough": 0.19}),
        ("right_front_small", (1.18, 0.62, 0.06), (0.44, 0.42, 0.79), 3.05, 0.44, 6, "aurora", (0.28, 0.20, 0.0), 2218, {"twist": 0.33, "rough": 0.19}),
    ]
    for label, base, d, ln, rad, sides, mat, bend, seed, opts in main:
        L.prism(f"spireA_crystal_{label}", base, d, ln, rad, sides, M[mat], seed=seed, bend=bend, **opts)

    B.set_collection("03_Growth_Buds")
    rr = random.Random(2249)
    buds = []
    for k in range(22):
        a = k * TAU / 22 + rr.uniform(-0.12, 0.12)
        r = rr.uniform(0.72, 1.92)
        bx, by = math.cos(a) * r, math.sin(a) * r * 0.82
        lean = rr.uniform(0.18, 0.56)
        d = (math.cos(a) * lean, math.sin(a) * lean * 0.85, 1.0)
        ln = rr.uniform(0.55, 1.85) * (1.0 if k % 3 else 1.25)
        rad = rr.uniform(0.13, 0.29)
        mat = ["glacier", "aurora", "ice", "glacier", "glow"][k % 5]
        bend = (math.cos(a) * ln * 0.10, math.sin(a) * ln * 0.08, 0.0)
        L.prism(f"spireA_bud_{k:02d}", (bx, by, 0.12 + rr.uniform(0, .32)), d, ln, rad, 5 + (k % 2), M[mat],
                seed=2260 + k, bend=bend, twist=rr.uniform(0.24, 0.4), rough=0.19)
    # internal glow seams: thin luminous slivers rising in the joints at the base
    for k, (b, d, ln, rad) in enumerate([((-0.28, 0.40, 0.10), (-0.06, 0.12, 1.0), 2.45, 0.135),
                                         ((0.42, 0.12, 0.10), (0.10, 0.04, 1.0), 1.85, 0.105),
                                         ((-0.58, -0.12, 0.14), (-0.14, -0.04, 1.0), 1.55, 0.11),
                                         ((0.92, -0.42, 0.12), (0.22, -0.12, 1.0), 1.35, 0.09)]):
        L.prism(f"spireA_glow_seam_{k}", b, d, ln, rad, 4, M["glow"] if k % 2 == 0 else M["ember"],
                seed=2290 + k, twist=0.2, rough=0.12, tip=0.3)

    return L.finish(name, [
        {"name": "hero", "pos": (12.5, -19.0, 8.6), "target": (0.25, 0.0, 5.25), "lens": 43, "samples": 32},
    ], ground_color=(0.16, 0.21, 0.27), sun_color=(1.0, 0.84, 0.72), sun_energy=3.4,
        sky=(0.24, 0.34, 0.50), exposure=0.25)


# ===========================================================================
# 2. Phase2_IceCrystalSpireB - low, wide layered ridge of bladed shards
# ===========================================================================
def slab(name, center, rx, ry, h, sides, mat, seed, amount=0.10):
    def radial(a, j, z):
        return 1.0 + amount * math.sin(3 * a + seed * 0.7) + amount * 0.55 * math.sin(7 * a + seed * 1.9 + j)
    obj = B.lathe(name, [(0.90, 0.0), (1.0, h * 0.22), (0.97, h * 0.60), (0.88, h * 0.88), (0.72, h), (0.0, h + 0.02)],
                  sides, mat, center=center, smooth=False, radial_fn=radial, start_angle=seed * 0.37)
    for v in obj.data.vertices:
        v.co.x = center[0] + (v.co.x - center[0]) * rx
        v.co.y = center[1] + (v.co.y - center[1]) * ry
    obj.data.update()
    return obj


def build_spire_b():
    name = "Phase2_IceCrystalSpireB"
    begin(name, 2301)
    B.set_collection("01_Strata_Slabs")
    slabs = [("s0", (0.05, 0.10, -0.03), 4.75, 1.62, 0.58, 14, "stone", 2310),
             ("s1", (-0.25, -0.22, 0.36), 3.85, 1.30, 0.56, 12, "stone", 2311),
             ("s2", (0.40, -0.42, 0.74), 2.95, 1.02, 0.50, 11, "ice", 2312),
             ("s3", (-1.65, -0.34, 0.98), 1.55, 0.80, 0.40, 9, "stone", 2313),
             ("s4", (1.80, -0.48, 0.92), 1.40, 0.72, 0.38, 9, "ice", 2314)]
    for label, c, rx, ry, h, sides, mat, seed in slabs:
        slab(f"spireB_slab_{label}", c, rx, ry, h, sides, M[mat], seed)

    B.set_collection("02_Ridge_Blades")
    # (x, y, z, dir, length, radius, width_u, depth_v, sides, mat, bend, seed)
    blades = [
        (-4.45, 0.15, 0.12, (-0.38, -0.05, 0.92), 2.35, 0.80, 1.10, 0.56, 6, "glacier", (-0.22, 0.0, 0.0), 2320),
        (-3.65, 0.06, 0.12, (-0.28, -0.04, 0.958), 3.25, 0.88, 1.12, 0.58, 6, "ice", (-0.22, -0.05, 0.0), 2321),
        (-2.75, 0.02, 0.10, (-0.17, -0.07, 0.98), 4.05, 0.96, 1.18, 0.60, 7, "glacier", (-0.12, -0.05, 0.0), 2322),
        (-1.82, -0.12, 0.10, (-0.12, -0.10, 0.985), 4.85, 1.00, 1.22, 0.58, 7, "ice", (-0.10, -0.08, 0.0), 2323),
        (-0.88, -0.22, 0.10, (-0.06, -0.14, 0.987), 4.25, 0.92, 1.15, 0.60, 6, "glacier", (0.04, -0.10, 0.0), 2324),
        (0.05, -0.28, 0.10, (0.02, -0.16, 0.985), 4.60, 1.00, 1.25, 0.60, 7, "ice", (0.04, -0.12, 0.0), 2325),
        (1.22, -0.08, 0.08, (0.18, -0.08, 0.98), 6.02, 1.08, 1.24, 0.62, 7, "glacier", (0.22, -0.08, 0.0), 2326),
        (2.35, -0.18, 0.10, (0.12, -0.18, 0.975), 4.50, 0.93, 1.20, 0.58, 6, "ice", (0.16, -0.10, 0.0), 2327),
        (3.25, -0.05, 0.12, (0.22, -0.12, 0.965), 3.42, 0.86, 1.12, 0.56, 6, "glacier", (0.20, -0.06, 0.0), 2328),
        (3.98, 0.08, 0.12, (0.32, -0.06, 0.945), 2.65, 0.78, 1.05, 0.55, 6, "ice", (0.22, 0.0, 0.0), 2329),
        (4.58, 0.20, 0.12, (0.42, 0.0, 0.905), 1.78, 0.62, 1.00, 0.58, 5, "glacier", (0.20, 0.02, 0.0), 2330),
        (-0.35, 0.38, 0.30, (-0.05, 0.22, 0.975), 2.70, 0.60, 1.00, 0.55, 6, "aurora", (-0.08, 0.12, 0.0), 2331),
        (1.95, 0.42, 0.28, (0.14, 0.28, 0.95), 2.20, 0.56, 1.00, 0.55, 5, "glacier", (0.10, 0.14, 0.0), 2332),
        (-2.28, 0.36, 0.28, (-0.15, 0.25, 0.955), 2.32, 0.54, 1.00, 0.55, 6, "ice", (-0.1, 0.12, 0.0), 2333),
        (3.0, 0.32, 0.30, (0.20, 0.24, 0.95), 1.95, 0.47, 1.00, 0.55, 5, "aurora", (0.12, 0.1, 0.0), 2334),
    ]
    for k, (x, y, z, d, ln, rad, su, sv, sides, mat, bend, seed) in enumerate(blades):
        L.prism(f"spireB_blade_{k:02d}", (x, y, z), d, ln, rad, sides, M[mat], seed=seed, bend=bend,
                twist=0.20, rough=0.15, scale_u=su, scale_v=sv, u_hint=(1, 0, 0), tip=0.26)

    B.set_collection("03_Snow_Ledges")
    drifts = [((-2.75, 0.72, 0.48), (1.20, 0.62, 0.24), 2340, 2),
              ((2.65, 0.82, 0.46), (1.15, 0.58, 0.22), 2341, 2),
              ((0.20, 0.90, 0.48), (1.25, 0.52, 0.22), 2342, 2),
              ((-0.45, -0.42, 1.06), (1.35, 0.68, 0.24), 2343, 2),
              ((1.70, -0.62, 1.04), (1.05, 0.58, 0.22), 2344, 2),
              ((-2.45, -0.98, 0.82), (1.15, 0.58, 0.22), 2345, 2),
              ((3.55, -0.45, 0.76), (0.88, 0.50, 0.20), 2346, 2),
              ((-3.75, 0.42, 0.34), (1.10, 0.65, 0.22), 2347, 2),
              ((4.10, 0.25, 0.30), (0.85, 0.55, 0.20), 2348, 2),
              ((0.4, -1.45, 0.30), (1.65, 0.60, 0.26), 2349, 2),
              ((-1.6, 1.35, 0.28), (1.25, 0.44, 0.20), 2350, 2),
              ((2.2, 1.38, 0.28), (1.15, 0.40, 0.18), 2351, 2)]
    for i, (c, r, s, sub) in enumerate(drifts):
        L.snow_drift(f"spireB_snow_{i:02d}", c, r, s, 0.2, subdiv=sub)

    B.set_collection("04_Front_Buds")
    rr = random.Random(2360)
    for k in range(16):
        x = -3.9 + k * 0.52 + rr.uniform(-0.15, 0.15)
        y = rr.uniform(0.58, 1.0)
        z = rr.uniform(0.18, 0.46)
        lean = rr.uniform(0.22, 0.55)
        ln = rr.uniform(0.42, 1.15)
        rad = rr.uniform(0.10, 0.22)
        mat = ["glacier", "aurora", "ice", "glacier", "glow"][k % 5]
        L.prism(f"spireB_bud_{k:02d}", (x, y, z), (rr.uniform(-0.25, 0.25) + lean * 0.3, lean, 1.0), ln, rad, 5 + k % 2,
                M[mat], seed=2361 + k, bend=(0.06, lean * 0.18, 0.0), twist=0.3, rough=0.2)

    B.set_collection("05_Overhang_Icicles")
    L.boulder("spireB_rock_overhang", (3.02, 0.42, 1.42), (1.18, 0.56, 0.30), 2375, M["stone"], subdiv=3, amount=0.17, flat_bottom=-0.2)
    L.snow_drift("spireB_overhang_snow", (2.98, 0.46, 1.66), (0.88, 0.43, 0.19), 2376, 0.2, subdiv=2)
    for k in range(9):
        x = 2.10 + k * 0.225 + rr.uniform(-0.04, 0.04)
        y = 0.58 + rr.uniform(-0.12, 0.22)
        L.icicle(f"spireB_icicle_{k}", (x, y, 1.42), rr.uniform(0.36, 0.82) * (1.2 if k in (2, 5) else 1.0),
                 rr.uniform(0.055, 0.095), (rr.uniform(-0.04, 0.04), rr.uniform(-0.02, 0.04)), M["ice"] if k % 2 else M["glacier"], 6, 2380 + k)

    return L.finish(name, [
        {"name": "hero", "pos": (7.2, -17.5, 6.2), "target": (0.1, 0.0, 2.85), "lens": 42, "samples": 32},
    ], ground_color=(0.16, 0.21, 0.27), sun_color=(1.0, 0.84, 0.72), sun_energy=3.3,
        sky=(0.24, 0.34, 0.50), exposure=0.25)


# ===========================================================================
# 3. Phase2_IceCrystalArch - natural rock-ice arch on truncated pillars
# ===========================================================================
def build_arch():
    name = "Phase2_IceCrystalArch"
    begin(name, 2401)
    AI, BI = 3.4, 5.80     # opening semi-axis X, apex Z
    AO, BO = 5.30, 7.95    # outer stone envelope
    ZS = 3.50              # springline
    th_s = math.asin(ZS / BI)
    th_e = PI - th_s
    N = 13
    B.set_collection("01_Rock_Ice_Voussoirs")
    rr = random.Random(2415)
    mats = ["stone", "ice", "stone", "glacier", "stone", "ice", "stone", "aurora",
            "stone", "glacier", "stone", "ice", "stone"]
    # 1a. continuous load-bearing arch barrel behind the facing blocks. It spans
    # the full inner-to-outer ellipse so the ring can never read as separate
    # floating wedges; the bevelled voussoirs are individual facing blocks.
    CM = 36
    D_CORE = 1.06
    cv, cf = [], []
    for j in range(CM + 1):
        th = th_s + (th_e - th_s) * j / CM
        pts = [(AI * math.cos(th), D_CORE, BI * math.sin(th)),
               (AO * math.cos(th), D_CORE, BO * math.sin(th)),
               (AO * math.cos(th), -D_CORE, BO * math.sin(th)),
               (AI * math.cos(th), -D_CORE, BI * math.sin(th))]
        cv.extend(pts)
    for j in range(CM):
        a, b = j * 4, (j + 1) * 4
        for e in range(4):
            e2 = (e + 1) % 4
            cf.append((a + e, a + e2, b + e2, b + e))
    cf.append((0, 1, 2, 3))
    cf.append((CM * 4 + 3, CM * 4 + 2, CM * 4 + 1, CM * 4 + 0))
    B.mesh_obj("arch_barrel_core", cv, cf, M["stone"], smooth=False)
    # 1b. individually bevelled facing voussoirs, tight joints over the core.
    for k in range(N):
        t0 = th_s + (th_e - th_s) * k / N + 0.0015
        t1 = th_s + (th_e - th_s) * (k + 1) / N - 0.0015
        def P(th, outer):
            a, b = (AO, BO) if outer else (AI, BI)
            n = (1.0 + 0.018 * math.sin(k * 2.1 + 1.7)) if outer else 1.0
            return (a * math.cos(th) * n, b * math.sin(th) * n)
        p_in0, p_in1 = P(t0, False), P(t1, False)
        p_out1, p_out0 = P(t1, True), P(t0, True)
        poly = [p_in0, p_in1, p_out1, p_out0]
        depth = 2.34 + rr.uniform(-0.10, 0.12)
        yoff = rr.uniform(-0.07, 0.07)
        B.extrude_poly(f"arch_voussoir_{k:02d}", poly, depth, M[mats[k]], origin=(0, yoff, 0),
                       U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055, segments=1)

    B.set_collection("02_Truncated_Pillars")
    def pillar(tag, x, y, d, ln, rad, sides, mat, seed, bend=(0.12, 0.04, 0.0), slant=(0.25, 0.12)):
        L.broken_prism(f"arch_pillar_{tag}", (x, y, -0.05), d, ln, rad, sides, M[mat], seed=seed, bend=bend,
                       slant=slant, twist=0.24, rough=0.15)
    # left pillar cluster
    pillar("L1", -3.95, 0.05, (-0.035, 0.02, 1.0), 4.42, 0.92, 6, "ice", 2420, slant=(0.22, 0.10))
    pillar("L2", -4.78, -0.28, (-0.10, -0.04, 1.0), 3.78, 0.70, 6, "glacier", 2421, slant=(-0.2, 0.15))
    pillar("L3", -3.62, 0.40, (0.09, 0.14, 1.0), 3.55, 0.64, 5, "ice", 2422, slant=(0.28, -0.1))
    pillar("L4", -4.32, -0.62, (-0.06, -0.16, 1.0), 4.05, 0.66, 6, "stone", 2423, slant=(0.18, -0.2))
    pillar("L5", -4.48, 0.54, (-0.02, 0.16, 1.0), 3.92, 0.60, 5, "glacier", 2424, slant=(-0.22, -0.14))
    # right pillar cluster (deliberately different heights / side buds)
    pillar("R1", 3.98, -0.02, (0.04, 0.0, 1.0), 4.28, 0.96, 6, "ice", 2430, bend=(-0.12, 0.04, 0.0), slant=(0.3, 0.08))
    pillar("R2", 4.82, 0.26, (0.11, 0.04, 1.0), 3.78, 0.74, 6, "glacier", 2431, bend=(0.12, 0.02, 0.0), slant=(-0.24, -0.12))
    pillar("R3", 3.58, 0.45, (-0.07, 0.14, 1.0), 3.70, 0.66, 5, "stone", 2432, bend=(-0.1, 0.04, 0.0), slant=(0.22, -0.16))
    pillar("R4", 4.20, -0.62, (0.05, -0.17, 1.0), 4.30, 0.70, 6, "ice", 2433, bend=(-0.08, 0.0, 0.0), slant=(0.16, 0.22))
    pillar("R5", 4.62, 0.68, (0.02, 0.16, 1.0), 3.18, 0.55, 5, "aurora", 2434, bend=(0.08, 0.04, 0.0), slant=(-0.2, -0.1))

    B.set_collection("03_Boulders_Snow")
    L.boulder("arch_boulder_L_front", (-4.05, 1.02, 0.34), (1.10, 0.74, 0.58), 2440, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.34)
    L.boulder("arch_boulder_L_outer", (-5.28, 0.18, 0.32), (0.86, 0.82, 0.60), 2441, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.32)
    L.boulder("arch_boulder_R_front", (4.15, 1.05, 0.32), (1.05, 0.72, 0.55), 2442, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.32)
    L.boulder("arch_boulder_R_outer", (5.32, -0.12, 0.30), (0.84, 0.86, 0.58), 2443, M["glacier"], subdiv=3, amount=0.24, flat_bottom=-0.3)
    L.boulder("arch_boulder_L_back", (-4.45, -0.95, 0.30), (1.12, 0.66, 0.52), 2444, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.3)
    L.boulder("arch_boulder_R_back", (4.35, -0.92, 0.28), (1.0, 0.66, 0.48), 2445, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.28)
    for k, (x, y, r) in enumerate([(-4.25, 1.25, 0.0), (-5.22, 0.32, 0.0), (4.20, 1.28, 0.0), (5.24, 0.16, 0.0),
                                   (-4.35, -1.05, 0.0), (4.40, -1.02, 0.0), (-2.95, 1.42, 0.0), (2.92, 1.46, 0.0)]):
        side = -1 if x < 0 else 1
        rad = 0.72 if abs(x) > 5 else 0.9
        L.snow_drift(f"arch_ground_snow_{k}", (x + side * 0.12, y, 0.19),
                     (rad if abs(x) > 5 else rad * 0.85, 0.62, 0.27), 2450 + k, 0.2, subdiv=2)

    B.set_collection("04_Crown_Crystals")
    # crystals intergrown into the arch crown, mostly on the right shoulder
    crown = [("peak", (3.48, -0.08, 5.92), (0.50, 0.02, 0.94), 1.65, 0.46, 6, "glacier", (0.25, 0.0, 0.0), 2460),
             ("peak_b", (2.65, 0.15, 6.82), (0.16, 0.06, 1.0), 1.05, 0.30, 6, "ice", (0.12, 0.02, 0.0), 2461),
             ("peak_c", (3.15, -0.42, 6.48), (0.32, -0.2, 1.0), 0.95, 0.27, 5, "aurora", (0.14, -0.08, 0.0), 2462),
             ("left_a", (-3.55, 0.10, 5.84), (-0.46, 0.0, 0.95), 1.25, 0.36, 6, "glacier", (-0.2, 0.02, 0.0), 2463),
             ("left_b", (-2.55, -0.12, 6.88), (-0.07, -0.06, 1.0), 0.82, 0.24, 5, "ice", (-0.04, 0.0, 0.0), 2464),
             ("left_c", (-4.12, 0.28, 4.88), (-0.38, 0.05, 0.96), 0.72, 0.22, 5, "glacier", (-0.1, 0.0, 0.0), 2465)]
    for label, b, d, ln, rad, sides, mat, bend, seed in crown:
        L.prism(f"arch_crown_{label}", b, d, ln, rad, sides, M[mat], seed=seed, bend=bend, twist=0.3, rough=0.17, tip=0.26)

    B.set_collection("05_Crown_Snow")
    # snow pillows seat directly on the continuous outer ellipse of the arch ring
    for k, th in enumerate([0.76, 0.98, 1.22, 1.47, 1.72, 1.97, 2.21, 2.38]):
        x, z = AO * math.cos(th), BO * math.sin(th)
        L.snow_drift(f"arch_crown_snow_{k}", (x * 0.955, 0.02 + 0.08 * math.sin(k * 2.3), z - 0.03),
                     (0.92, 1.0, 0.32), 2470 + k, 0.2, subdiv=2)

    B.set_collection("06_Icicle_Fringe")
    ri = random.Random(2488)
    count = 26
    for k in range(count):
        th = th_s + 0.16 + (th_e - th_s - 0.32) * k / (count - 1)
        # two staggered rows at front and back soffit edges
        for row, yy in enumerate((1.02, -1.02)):
            if (k + row) % 2 and row == 0 and k % 3 == 0:
                continue
            x, z = AI * math.cos(th), BI * math.sin(th)
            yy2 = yy + ri.uniform(-0.08, 0.08)
            # only every other back-row icicle for tri economy, slightly shorter
            if row == 1 and k % 2:
                continue
            ln = ri.uniform(0.32, 1.02) * (1.22 if k % 5 == 0 else 1.0) * (0.82 if row else 1.0)
            L.icicle(f"arch_icicle_{row}_{k:02d}", (x * 0.995, yy2, z - 0.015), ln, ri.uniform(0.055, 0.115),
                     (ri.uniform(-0.04, 0.04), ri.uniform(-0.03, 0.03)), M["ice"] if (k + row) % 2 else M["glacier"], 6, 2490 + k * 2 + row)

    B.set_collection("07_Glow_Seams_Buds")
    rr = random.Random(2499)
    for k in range(18):
        side = -1 if k % 2 else 1
        x = side * rr.uniform(2.95, 5.35)
        y = rr.uniform(0.55, 1.25) * (1 if k % 3 else -1)
        ln = rr.uniform(0.55, 1.45)
        L.prism(f"arch_bud_{k:02d}", (x, y, rr.uniform(0.05, 0.38)), (side * rr.uniform(0.1, 0.45), rr.uniform(-0.25, 0.3), 1.0),
                ln, rr.uniform(0.13, 0.27), 5 + k % 2, M[["glacier", "aurora", "ice", "glow", "ice", "glacier"][k % 6]],
                seed=2500 + k, bend=(side * ln * 0.12, 0.0, 0.0), twist=0.32, rough=0.19)
    for k, (b, d, ln, rad) in enumerate([((2.88, 1.06, 0.12), (-0.08, 0.06, 1.0), 2.15, 0.115),
                                         ((-2.92, 1.05, 0.12), (0.09, 0.08, 1.0), 1.85, 0.11),
                                         ((-3.08, -1.04, 0.12), (0.04, -0.05, 1.0), 1.55, 0.10)]):
        L.prism(f"arch_glow_seam_{k}", b, d, ln, rad, 4, M["glow"], seed=2520 + k, twist=0.2, rough=0.12)

    return L.finish(name, [
        {"name": "hero", "pos": (8.8, -19.5, 6.2), "target": (0.0, 0.0, 4.05), "lens": 40, "samples": 32},
    ], ground_color=(0.18, 0.23, 0.29), sun_color=(1.0, 0.85, 0.73), sun_energy=3.4,
        sky=(0.25, 0.35, 0.51), exposure=0.25)


# ===========================================================================
# 4. Phase2_IceCrystalCluster - ground cluster of varied shards on snow
# ===========================================================================
def build_cluster():
    name = "Phase2_IceCrystalCluster"
    begin(name, 2501)
    B.set_collection("01_Snow_Mound_Bedrock")
    L.snow_drift("cluster_snow_main", (0.0, -0.05, 0.10), (1.72, 1.48, 0.46), 2510, 0.2, subdiv=4)
    for k, (c, r, s) in enumerate([((1.18, 0.68, 0.10), (0.85, 0.72, 0.28), 2511), ((-1.28, 0.52, 0.09), (0.82, 0.68, 0.26), 2512),
                                   ((0.38, -1.20, 0.10), (0.98, 0.68, 0.26), 2513), ((-1.05, -0.78, 0.10), (0.74, 0.62, 0.24), 2514),
                                   ((1.42, -0.55, 0.08), (0.62, 0.58, 0.22), 2515), ((-0.42, 1.38, 0.08), (0.78, 0.48, 0.20), 2516)]):
        L.snow_drift(f"cluster_snow_{k}", c, r, s, 0.2, subdiv=3)
    for k, (c, r, s) in enumerate([((-1.52, 1.02, 0.15), (0.46, 0.38, 0.29), 2520), ((1.68, 0.42, 0.13), (0.38, 0.34, 0.25), 2521),
                                   ((1.05, -1.28, 0.13), (0.50, 0.36, 0.25), 2522), ((-1.62, -0.30, 0.12), (0.36, 0.34, 0.22), 2523),
                                   ((0.15, 1.66, 0.10), (0.34, 0.30, 0.20), 2524)]):
        L.boulder(f"cluster_pebble_{k}", c, r, s, M["stone"] if k % 2 else M["glacier"], subdiv=3, amount=0.24, flat_bottom=-0.12)

    B.set_collection("02_Shard_Rosette")
    rr = random.Random(2540)
    # (base xy, dir, len, rad, sides, mat, bend, seed, broken)
    hero = [((0.02, 0.05), (0.11, 0.07, 1.0), 2.98, 0.43, 7, "glacier", (0.14, 0.08, 0.0), 2541, False),
            ((-0.42, 0.18), (-0.34, 0.10, 0.93), 2.38, 0.37, 6, "ice", (-0.22, 0.06, 0.0), 2542, False),
            ((0.48, 0.30), (0.42, 0.22, 0.88), 2.12, 0.34, 6, "glacier", (0.20, 0.12, 0.0), 2543, False),
            ((0.18, -0.48), (0.16, -0.36, 0.92), 2.52, 0.35, 7, "ice", (0.10, -0.18, 0.0), 2544, False),
            ((-0.52, -0.38), (-0.40, -0.30, 0.865), 1.95, 0.31, 5, "aurora", (-0.16, -0.12, 0.0), 2545, False),
            ((0.76, -0.18), (0.55, -0.10, 0.83), 1.62, 0.29, 6, "glacier", (0.22, -0.02, 0.0), 2546, False),
            ((-0.18, 0.62), (-0.12, 0.48, 0.87), 1.72, 0.30, 6, "ice", (-0.06, 0.2, 0.0), 2547, False),
            ((-0.95, -0.08), (-0.52, 0.0, 0.85), 1.28, 0.25, 5, "ice", (-0.2, 0.02, 0.0), 2548, True),
            ((0.92, 0.55), (0.50, 0.36, 0.79), 1.15, 0.23, 5, "glacier", (0.16, 0.1, 0.0), 2549, True)]
    for k, ((x, y), d, ln, rad, sides, mat, bend, seed, broken) in enumerate(hero):
        fn = L.broken_prism if broken else L.prism
        kw = dict(twist=rr.uniform(0.24, 0.38), rough=rr.uniform(0.15, 0.2), tip=0.27)
        if broken:
            kw["slant"] = (0.4, 0.2)
        fn(f"cluster_hero_{k}", (x, y, 0.10), d, ln, rad, sides, M[mat], seed=seed, bend=bend, **kw)
    # 18 secondary varied shards, ring-distributed with jitter, lengths .45-1.5
    for k in range(18):
        a = k * TAU / 18 + rr.uniform(-0.16, 0.16)
        r = rr.uniform(0.34, 1.16)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.9
        lean = rr.uniform(0.16, 0.62) * (0.55 + r * 0.5)
        d = (math.cos(a) * lean, math.sin(a) * lean * 0.9, 1.0)
        ln = rr.uniform(0.42, 1.28) * (1.25 if k % 5 == 0 else 1.0)
        rad = rr.uniform(0.085, 0.205) * (1.15 if ln > 1.0 else 1.0)
        mat = ["glacier", "aurora", "ice", "glacier", "ice", "glow"][k % 6]
        bend = (math.cos(a) * ln * 0.12, math.sin(a) * ln * 0.10, 0.0)
        if k in (3, 8, 13):
            L.broken_prism(f"cluster_shard_{k:02d}", (x, y, 0.10), d, ln, rad, 5 + k % 2, M[mat], seed=2561 + k,
                           bend=bend, slant=(rr.uniform(-0.4, 0.4), rr.uniform(-0.3, 0.3)), twist=0.3, rough=0.19)
        else:
            L.prism(f"cluster_shard_{k:02d}", (x, y, 0.10), d, ln, rad, 5 + k % 2, M[mat], seed=2561 + k,
                    bend=bend, twist=rr.uniform(0.24, 0.4), rough=0.19, tip=0.28)
    # inner glow slivers
    for k, ((x, y), d, ln, rad) in enumerate([((-0.14, 0.10), (0.0, 0.02, 1.0), 1.35, 0.09),
                                              ((0.22, -0.12), (0.06, -0.04, 1.0), 1.05, 0.075)]):
        L.prism(f"cluster_glow_{k}", (x, y, 0.12), d, ln, rad, 4, M["glow"], seed=2590 + k, twist=0.22, rough=0.12)

    return L.finish(name, [
        {"name": "hero", "pos": (3.3, -5.3, 2.35), "target": (0.0, 0.0, 1.40), "lens": 42, "samples": 36},
    ], ground_color=(0.18, 0.23, 0.29), sun_color=(1.0, 0.85, 0.73), sun_energy=3.4,
        sky=(0.25, 0.35, 0.51), exposure=0.25)


# ===========================================================================
# 5. Phase2_IceGeode - broken hollow geode with crystal lined interior
# ===========================================================================
def geode_shell(name, center, radii, axis, phi0, in_scale=(0.74, 0.70, 0.72), n_az=28, n_phi=10, mat=None, seed=0):
    axis = Vector(axis).normalized()
    e1 = Vector((1, 0, 0))
    e1 = (e1 - axis * e1.dot(axis)).normalized()
    e2 = axis.cross(e1).normalized()
    c = Vector(center)
    Rx, Ry, Rz = radii
    rng = random.Random(seed)

    def rim(psi):
        return phi0 + 0.105 * math.sin(3 * psi + seed * 0.7) + 0.06 * math.sin(7 * psi + seed) + 0.035 * math.sin(11 * psi + seed * 0.3)

    def dirv(psi, phi):
        return axis * math.cos(phi) + (e1 * math.cos(psi) + e2 * math.sin(psi)) * math.sin(phi)

    def outer(psi, phi):
        d = dirv(psi, phi)
        lump = 1.0 + 0.075 * math.sin(3 * psi + 5 * phi + seed) + 0.05 * math.sin(5 * psi - 3 * phi + seed * 1.3) + 0.032 * math.sin(9 * psi + 2 * phi)
        return (c.x + d.x * Rx * lump, c.y + d.y * Ry * lump, c.z + d.z * Rz * lump)

    def inner(psi, phi):
        d = dirv(psi, phi)
        lump = 1.0 + 0.045 * math.sin(4 * psi + 6 * phi + seed * 0.9) + 0.03 * math.sin(7 * psi - 4 * phi)
        return (c.x + d.x * Rx * in_scale[0] * lump, c.z * 0 + c.z + 0, 0) if False else (
            c.x + d.x * Rx * in_scale[0] * lump, c.y + d.y * Ry * in_scale[1] * lump, c.z + d.z * Rz * in_scale[2] * lump)

    verts, faces = [], []
    outer_rings, inner_rings = [], []
    for j in range(n_phi):
        orow, irow = [], []
        for a in range(n_az):
            psi = TAU * a / n_az
            phi = rim(psi) + (PI - rim(psi)) * j / n_phi
            orow.append(len(verts)); verts.append(outer(psi, phi))
            irow.append(len(verts)); verts.append(inner(psi, phi))
        outer_rings.append(orow); inner_rings.append(irow)
    opole = len(verts); verts.append(outer(0, PI))
    ipole = len(verts); verts.append(inner(0, PI))
    for j in range(n_phi - 1):
        for a in range(n_az):
            a2 = (a + 1) % n_az
            faces.append((outer_rings[j][a], outer_rings[j + 1][a], outer_rings[j + 1][a2], outer_rings[j][a2]))
            faces.append((inner_rings[j][a], inner_rings[j][a2], inner_rings[j + 1][a2], inner_rings[j + 1][a]))
    for a in range(n_az):
        a2 = (a + 1) % n_az
        faces.append((outer_rings[-1][a], opole, outer_rings[-1][a2]))
        faces.append((inner_rings[-1][a], inner_rings[-1][a2], ipole))
        faces.append((outer_rings[0][a], outer_rings[0][a2], inner_rings[0][a2], inner_rings[0][a]))
    obj = B.mesh_obj(name, verts, faces, mat, smooth=False)
    return obj, rim, outer, inner, dirv, axis, e1, e2


def build_geode():
    name = "Phase2_IceGeode"
    begin(name, 2601)
    C = Vector((0.0, 0.0, 1.15))
    RX, RY, RZ = 1.80, 1.42, 1.22
    AX = Vector((0.06, 0.935, 0.35)).normalized()
    PHI0 = math.radians(56.0)
    B.set_collection("01_Hollow_Rind")
    shell, rim, outer, inner, dirv, axis, e1, e2 = geode_shell("geode_hollow_rind", C, (RX, RY, RZ), AX, PHI0, mat=M["stone"], seed=2602, n_az=30, n_phi=11)

    B.set_collection("02_Interior_Crystal_Lining")
    rr = random.Random(2615)
    lining = []
    # stratified rings of inward crystals: denser near the rim, reaching the deep cavity
    for k in range(46):
        psi = (k * 2.399963 + rr.uniform(-0.12, 0.12)) % TAU
        r0 = rim(psi)
        f = 0.07 + 0.90 * ((k * 0.6180339) % 1.0)
        phi = r0 + 0.10 + f * (2.82 - r0)
        phi = min(phi, 2.90)
        d = dirv(psi, phi)
        lump = 1.0 + 0.045 * math.sin(4 * psi + 6 * phi + 2602 * 0.9) + 0.03 * math.sin(7 * psi - 4 * phi)
        q = Vector((C.x + d.x * RX * 0.74 * lump, C.y + d.y * RY * 0.70 * lump, C.z + d.z * RZ * 0.72 * lump))
        inward = (-d + axis * 0.30)
        inward.normalize()
        ln = rr.uniform(0.34, 0.88) * (1.2 if f > 0.5 else 0.95)
        rad = rr.uniform(0.065, 0.145) * (1.2 if k % 5 == 0 else 1.0)
        mat = ["aurora", "glacier", "ice", "aurora", "glacier", "glow"][k % 6]
        L.prism(f"geode_lining_{k:02d}", tuple(q - inward * 0.03), tuple(inward), ln, rad, 5 + k % 2, M[mat],
                seed=2620 + k, bend=(d.x * 0.05, d.y * 0.05, 0.0), twist=rr.uniform(0.2, 0.38), rough=0.17, tip=0.3)
        lining.append((q, inward))
    # a central cluster rooted at the deep pole pointing out of the mouth
    pole = Vector((C.x - axis.x * RX * 0.74 * 0.94, C.y - axis.y * RY * 0.70 * 0.94, C.z - axis.z * RZ * 0.72 * 0.94))
    for k, (off, d, ln, rad, mat) in enumerate([((0, 0, 0), (0.02, 0.52, 0.85), 0.92, 0.16, "glow"),
                                                 ((-0.22, 0, 0.08), (-0.34, 0.5, 0.8), 0.72, 0.12, "aurora"),
                                                 ((0.22, 0.05, 0.02), (0.38, 0.48, 0.79), 0.78, 0.125, "glacier"),
                                                 ((0.02, 0.08, -0.24), (0.08, 0.62, 0.5), 0.62, 0.11, "aurora"),
                                                 ((0.0, 0.02, 0.26), (0.04, 0.42, 0.9), 0.6, 0.10, "ice")]):
        L.prism(f"geode_heart_{k}", tuple(pole + Vector(off)), d, ln, rad, 6, M[mat], seed=2670 + k,
                twist=0.3, rough=0.16, tip=0.28)

    B.set_collection("03_Outer_Growth")
    for k in range(16):
        psi = k * TAU / 16 + rr.uniform(-0.1, 0.1)
        # bottom lip (around psi=pi/2) gets no outward crystals
        if 0.42 < (psi % TAU) < 2.72:
            continue
        r0 = rim(psi)
        phi = r0 - 0.035
        d = dirv(psi, phi)
        lump = 1.0 + 0.075 * math.sin(3 * psi + 5 * phi + 2602) + 0.05 * math.sin(5 * psi - 3 * phi + 2602 * 1.3) + 0.032 * math.sin(9 * psi + 2 * phi)
        base = Vector((C.x + d.x * RX * lump * 0.985, C.y + d.y * RY * lump * 0.985, C.z + d.z * RZ * lump * 0.985))
        outdir = (d * 1.0 + axis * 0.28)
        ln = rr.uniform(0.42, 0.98) * (1.25 if psi > 4.0 or psi < 0.4 else 0.9)
        rad = rr.uniform(0.10, 0.21)
        mat = ["glacier", "ice", "aurora", "glacier"][k % 4]
        L.prism(f"geode_outer_rim_{k:02d}", tuple(base), tuple(outdir), ln, rad, 5 + k % 2, M[mat], seed=2640 + k,
                bend=(d.x * 0.08, d.y * 0.08, 0.03), twist=rr.uniform(0.24, 0.38), rough=0.18)
    # larger spire growths on the natural dome, clear of the opening
    for k, (base, d, ln, rad, mat, bend, seed) in enumerate([((0.62, -0.28, 2.03), (0.34, -0.06, 0.94), 0.86, 0.23, "glacier", (0.12, 0.0, 0.0), 2660),
                                                              ((-0.82, -0.22, 1.93), (-0.38, -0.05, 0.92), 0.72, 0.20, "ice", (-0.12, 0.0, 0.0), 2661),
                                                              ((-0.28, -0.78, 1.96), (-0.14, -0.36, 0.92), 0.62, 0.18, "aurora", (-0.04, -0.1, 0.0), 2662)]):
        L.prism(f"geode_dome_spire_{k}", base, d, ln, rad, 6, M[mat], seed=seed, bend=bend, twist=0.32, rough=0.17)

    B.set_collection("04_Snow_Cap_Base")
    # snow cap resting on the stone crown
    for k, (c, r, s) in enumerate([((-0.36, -0.22, 2.24), (1.06, 0.92, 0.34), 2680),
                                   ((0.56, -0.22, 2.13), (0.74, 0.70, 0.27), 2681),
                                   ((-1.03, 0.05, 1.98), (0.59, 0.66, 0.24), 2682),
                                   ((0.25, -0.86, 1.96), (0.76, 0.58, 0.23), 2683)]):
        L.snow_drift(f"geode_snowcap_{k}", c, r, s, 0.19, subdiv=3)
    for k, (c, r, s) in enumerate([((1.42, 1.06, 0.14), (0.86, 0.60, 0.24), 2690), ((-1.45, 0.98, 0.14), (0.82, 0.58, 0.23), 2691),
                                   ((0.05, 1.62, 0.10), (1.08, 0.44, 0.18), 2692), ((0.75, -1.18, 0.14), (0.96, 0.56, 0.23), 2693),
                                   ((-1.12, -0.72, 0.13), (0.76, 0.52, 0.22), 2694)]):
        L.snow_drift(f"geode_ground_snow_{k}", c, r, s, 0.2, subdiv=3)
    for k, (c, r, mat) in enumerate([((-1.62, 0.62, 0.16), (0.48, 0.42, 0.33), "stone"), ((1.56, 0.78, 0.15), (0.42, 0.38, 0.29), "stone"),
                                        ((1.62, -0.55, 0.15), (0.46, 0.40, 0.30), "glacier"), ((-1.38, -0.88, 0.16), (0.40, 0.36, 0.27), "stone"),
                                        ((-0.72, 1.50, 0.14), (0.36, 0.32, 0.25), "glacier"), ((0.64, 1.52, 0.14), (0.40, 0.33, 0.26), "stone")]):
        L.boulder(f"geode_pebble_{k}", c, r, 2696 + k, M[mat], subdiv=3, amount=0.24, flat_bottom=-0.15)

    return L.finish(name, [
        {"name": "hero", "pos": (4.5, 6.3, 2.65), "target": (0.05, 0.20, 1.32), "lens": 43, "samples": 36},
        {"name": "interior", "pos": (1.30, 3.75, 1.95), "target": (0.0, 0.35, 1.38), "lens": 48, "samples": 36},
    ], ground_color=(0.16, 0.21, 0.27), sun_color=(1.0, 0.85, 0.74), sun_energy=3.5,
        sky=(0.25, 0.35, 0.52), exposure=0.38)


BUILDERS = {"SpireA": build_spire_a, "SpireB": build_spire_b, "Arch": build_arch, "Cluster": build_cluster, "Geode": build_geode}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(BUILDERS)
    for a in args:
        print("=== BUILD", a, flush=True)
        st = BUILDERS[a]()
        print("=== DONE", st["asset"], st["triangles"], st["vertices"], st["glb_bytes"], flush=True)
