"""Phase3_SwampReeds / Phase3_SwampLilies / Phase3_SwampLog.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/grass_repair_swamp_plants.py [reeds|lilies|log]
Without an argument all three are built and rendered sequentially.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grass_repair_common import *   # noqa: F401,F403


# ===========================================================================
# Phase3_SwampReeds
# ===========================================================================
def build_reeds():
    NAME = "Phase3_SwampReeds"
    begin(NAME, 3301)
    rng = random.Random(3301)
    blade_dark = B.flat("bench_swampreeds_blade_dark", (0.105, 0.25, 0.065), rough=0.72, double_sided=True)
    blade_mid = B.flat("bench_swampreeds_blade_mid", (0.21, 0.37, 0.095), rough=0.72, double_sided=True)
    blade_light = B.flat("bench_swampreeds_blade_light", (0.40, 0.51, 0.17), rough=0.74, double_sided=True)
    blade_straw = B.flat("bench_swampreeds_blade_straw", (0.60, 0.52, 0.27), rough=0.80, double_sided=True)
    stem_mat = B.flat("bench_swampreeds_stem", (0.26, 0.36, 0.12), rough=0.84, double_sided=True)
    head_mat = B.flat("bench_swampreeds_cattail", (0.21, 0.115, 0.055), rough=0.93)
    head_tip = B.flat("bench_swampreeds_cattail_tip", (0.42, 0.31, 0.17), rough=0.9)
    sword_mat = B.flat("bench_swampreeds_iris_leaf", (0.24, 0.40, 0.20), rough=0.74, double_sided=True)
    iris_violet = B.flat("bench_swampreeds_iris_violet", (0.37, 0.25, 0.68), rough=0.58, double_sided=True)
    iris_purple = B.flat("bench_swampreeds_iris_purple", (0.55, 0.38, 0.82), rough=0.58, double_sided=True)
    iris_deep = B.flat("bench_swampreeds_iris_deep", (0.23, 0.16, 0.50), rough=0.6, double_sided=True)
    iris_gold = B.flat("bench_swampreeds_iris_gold", (1.0, 0.74, 0.16), rough=0.55)

    geos = {m: Geo() for m in (blade_dark, blade_mid, blade_light, blade_straw, stem_mat, head_mat, head_tip, sword_mat)}
    petal_geos = {m: Geo() for m in (iris_violet, iris_purple, iris_deep, iris_gold)}

    def pick_blade():
        r = rng.random()
        if r < 0.34:
            return blade_mid
        if r < 0.58:
            return blade_dark
        if r < 0.84:
            return blade_light
        return blade_straw

    # main clump: 30 reed stems with 3-5 arching blades each
    for si in range(30):
        ang0 = rng.uniform(0, TAU)
        rad0 = 0.50 * math.sqrt(rng.random())
        bx, by = math.cos(ang0) * rad0, math.sin(ang0) * rad0
        h = rng.uniform(0.82, 1.80)
        lean_a = ang0 + rng.uniform(-0.8, 0.8)
        lean = Vector((math.cos(lean_a), math.sin(lean_a), 0)) * rng.uniform(0.05, 0.30)
        base = Vector((bx, by, 0.0))
        tip = base + lean + Vector((0, 0, h))
        mid = base.lerp(tip, 0.5) + Vector((lean.x * 0.20, lean.y * 0.20, 0))
        # slender stem as a narrow ribbon (double-sided)
        blade(geos[stem_mat], base, tip, 0.022, out_dir=(math.cos(lean_a), math.sin(lean_a), 0), droop=0.0, segs=4)
        for bi in range(rng.randint(3, 5)):
            t = rng.uniform(0.08, 0.42)
            b0 = base.lerp(tip, t) + Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
            a = rng.uniform(0, TAU)
            outd = Vector((math.cos(a), math.sin(a), 0))
            length = rng.uniform(0.34, 0.78) * (0.65 + 0.35 * h / 1.8)
            tipp = Vector((b0.x + lean.x * 0.5 + outd.x * rng.uniform(0.15, 0.48), b0.y + lean.y * 0.5 + outd.y * rng.uniform(0.15, 0.48), b0.z + length))
            w = rng.uniform(0.028, 0.048) * (1.0 if h > 1.1 else 0.82)
            blade(geos[pick_blade()], b0, tipp, w, out_dir=outd, droop=rng.uniform(0.10, 0.38), segs=5)
        # cattail heads on the taller stems
        if si % 3 == 0 and h > 1.05:
            hp = tip - lean * 0.06 - Vector((0, 0, rng.uniform(0.11, 0.2)))
            tilt_x, tilt_y = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
            sphere_geo(geos[head_mat], (hp.x, hp.y, hp.z), (0.041, 0.041, rng.uniform(0.135, 0.17)), segs=9, rings=6)
            sphere_geo(geos[head_tip], (hp.x + tilt_x * 0.2, hp.y + tilt_y * 0.2, hp.z + 0.20), (0.010, 0.010, 0.075), segs=6, rings=4)
        if si % 4 == 1:
            # narrow seed plume (straw)
            for k in range(5):
                a = rng.uniform(0, TAU)
                b0 = tip - Vector((0, 0, 0.03))
                tipp = b0 + Vector((math.cos(a) * 0.10, math.sin(a) * 0.10, 0.16 + rng.uniform(0, 0.09)))
                blade(geos[blade_straw], b0, tipp, 0.018, out_dir=(math.cos(a), math.sin(a), 0), droop=0.03, segs=3)

    # iris accents: sword leaves and violet/gold blooms on shorter stalks
    for fi in range(5):
        a = TAU * fi / 5 + 0.5
        rr = rng.uniform(0.18, 0.40)
        fx, fy = math.cos(a) * rr, math.sin(a) * rr
        fh = rng.uniform(0.58, 0.94)
        ft = Vector((fx + rng.uniform(-0.06, 0.06), fy + rng.uniform(-0.06, 0.06), fh))
        base = Vector((fx, fy, 0.0))
        for k in range(3):
            aa = a + (k - 1) * 0.55 + rng.uniform(-0.15, 0.15)
            tip = Vector((fx + math.cos(aa) * rng.uniform(0.18, 0.34), fy + math.sin(aa) * rng.uniform(0.18, 0.34), rng.uniform(0.48, 0.82)))
            blade(geos[sword_mat], base + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0)), tip, rng.uniform(0.035, 0.052), out_dir=(math.cos(aa), math.sin(aa), 0), droop=rng.uniform(0.03, 0.12), segs=5)
        blade(geos[stem_mat], base, ft, 0.020, out_dir=(math.cos(a), math.sin(a), 0), droop=0.0, segs=4)
        # three drooping falls, three upright standards, gold signal ridge
        for k in range(3):
            pa = fi * 0.9 + k * TAU / 3
            d = Vector((math.cos(pa), math.sin(pa), -0.28))
            leaf_geo(petal_geos[iris_violet], ft + Vector((0, 0, -0.01)), d, rng.uniform(0.15, 0.19), 0.085, normal=(0, 0, 1), fold=0.38, segs=3, shape="round")
            d2 = Vector((math.cos(pa + 0.55), math.sin(pa + 0.55), 0.95))
            leaf_geo(petal_geos[iris_purple], ft + Vector((0, 0, 0.0)), d2, rng.uniform(0.12, 0.15), 0.060, normal=(-math.sin(pa), math.cos(pa), 0), fold=0.3, segs=3, shape="lance")
            d3 = Vector((math.cos(pa + 1.05), math.sin(pa + 1.05), 0.2))
            leaf_geo(petal_geos[iris_deep], ft + Vector((0, 0, -0.02)), d3, rng.uniform(0.10, 0.13), 0.050, normal=(0, 0, 1), fold=0.35, segs=2, shape="lance")
        sphere_geo(petal_geos[iris_gold], (ft.x, ft.y, ft.z + 0.012), (0.028, 0.028, 0.026), segs=8, rings=4)

    B.set_collection("Reeds_Blades_Stems")
    for i, (m, g) in enumerate(geos.items()):
        g.build(f"reeds_{m.name.split('_')[-1]}_{i}", m, smooth=True)
    B.set_collection("Reeds_Iris_Blooms")
    for i, (m, g) in enumerate(petal_geos.items()):
        g.build(f"reeds_{m.name.split('_')[-1]}_{i}", m, smooth=True)

    stats = finish(NAME, {"description": "Authored reed/cattail clump (0.8-1.8 m) with iris accents; origin at root base, instance around the marsh pool."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (2.10, 3.05, 1.42), "target": (0.0, 0.0, 0.80), "lens": 46, "samples": 36},
        {"name": "detail", "pos": (-1.2, 2.4, 1.55), "target": (0.0, 0.0, 0.92), "lens": 46, "samples": 32},
    ], ground_color=(0.13, 0.22, 0.13), sky=(0.42, 0.52, 0.62), exposure=0.35, ground_z=-0.01)


# ===========================================================================
# Phase3_SwampLilies
# ===========================================================================
def build_lilies():
    NAME = "Phase3_SwampLilies"
    begin(NAME, 3311)
    rng = random.Random(3311)
    pad_dark = B.flat("bench_swamplily_pad_dark", (0.055, 0.19, 0.085), rough=0.42, double_sided=True)
    pad_mid = B.flat("bench_swamplily_pad_mid", (0.095, 0.275, 0.075), rough=0.40, double_sided=True)
    pad_light = B.flat("bench_swamplily_pad_light", (0.215, 0.40, 0.105), rough=0.44, double_sided=True)
    pad_under = B.flat("bench_swamplily_pad_under", (0.16, 0.17, 0.10), rough=0.6, double_sided=True)
    vein_mat = B.flat("bench_swamplily_vein", (0.34, 0.50, 0.18), rough=0.5, double_sided=True)
    pink = B.flat("bench_swamplily_petal_pink", (0.96, 0.48, 0.63), rough=0.46, double_sided=True)
    pale = B.flat("bench_swamplily_petal_pale", (1.0, 0.84, 0.87), rough=0.44, double_sided=True)
    rose = B.flat("bench_swamplily_petal_rose", (0.88, 0.28, 0.46), rough=0.46, double_sided=True)
    stamen = B.flat("bench_swamplily_stamen", (1.0, 0.72, 0.12), rough=0.55, double_sided=True)
    stem_mat = B.flat("bench_swamplily_stem", (0.24, 0.36, 0.13), rough=0.7, double_sided=True)
    pod_mat = B.flat("bench_swamplily_seedpod", (0.26, 0.34, 0.12), rough=0.7)
    pod_top = B.flat("bench_swamplily_seedpod_disc", (0.50, 0.43, 0.20), rough=0.78)
    seed_mat = B.flat("bench_swamplily_seed", (0.14, 0.11, 0.045), rough=0.6)
    frog_green = B.flat("bench_swamplily_frog_green", (0.22, 0.46, 0.13), rough=0.42)
    frog_dark = B.flat("bench_swamplily_frog_dark", (0.085, 0.23, 0.075), rough=0.48)
    frog_belly = B.flat("bench_swamplily_frog_belly", (0.76, 0.78, 0.46), rough=0.5)
    eye_gold = B.flat("bench_swamplily_frog_eye", (0.95, 0.76, 0.10), rough=0.2, coat=0.4)
    pupil = B.flat("bench_swamplily_frog_pupil", (0.015, 0.015, 0.012), rough=0.12, coat=0.5)
    slate_flat = B.flat("bench_swamplily_pad_bite", (0.25, 0.22, 0.12), rough=0.7)

    B.set_collection("Lily_Pads")
    top_geos = {pad_dark: Geo(), pad_mid: Geo(), pad_light: Geo()}
    under_geo, vein_geo = Geo(), Geo()

    def surface_z(f, wob, phase, cup=0.02):
        return 0.008 + cup * f * f + wob * f * f * math.sin(3.0 * 1.0 + phase)

    def make_pad(cx, cy, r, rot, mat_key, phase, wob, cup, nseg=24):
        notch = rng.uniform(0.17, 0.26)
        a0 = rot + notch * 0.5
        a1 = rot + TAU - notch * 0.5
        zc = 0.010 + rng.uniform(-0.002, 0.003)
        geo = top_geos[mat_key]
        start = len(geo.verts)
        geo.verts.append((cx, cy, zc))
        rings = (0.42, 0.78, 0.975)
        for ri, f in enumerate(rings):
            for k in range(nseg + 1):
                a = a0 + (a1 - a0) * k / nseg
                rr = r * f * (1.0 + 0.035 * math.sin(5 * a + phase))
                zz = zc + cup * f * f + wob * f * f * math.sin(3 * a + phase) + 0.006 * f * math.sin(7 * a + phase * 1.7)
                geo.verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, zz))
        m = nseg + 1
        for k in range(nseg):
            geo.faces.append((start, start + 1 + k, start + 2 + k))
        for ri in range(len(rings) - 1):
            o0 = start + 1 + ri * m
            o1 = o0 + m
            for k in range(nseg):
                geo.faces.append((o0 + k, o1 + k, o1 + k + 1, o0 + k + 1))
        # underside outer band and rim wall (explicit local indices per pad)
        def rim(f, zoff):
            row = []
            for k in range(nseg + 1):
                a = a0 + (a1 - a0) * k / nseg
                rr = r * f * (1.0 + 0.035 * math.sin(5 * a + phase))
                zz = zc + zoff + cup * f * f + wob * f * f * math.sin(3 * a + phase) + 0.006 * f * math.sin(7 * a + phase * 1.7)
                row.append(len(under_geo.verts))
                under_geo.verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, zz))
            return row
        wall_top = rim(0.975, 0.0)
        under_rim = rim(0.975, -0.014)
        under_in = rim(0.60, -0.014)
        under_c = len(under_geo.verts)
        under_geo.verts.append((cx, cy, zc - 0.016))
        for k in range(nseg):
            under_geo.faces.append((wall_top[k], wall_top[k + 1], under_rim[k + 1], under_rim[k]))
            under_geo.faces.append((under_rim[k], under_rim[k + 1], under_in[k + 1], under_in[k]))
            under_geo.faces.append((under_in[k + 1], under_in[k], under_c))
        # radial veins as slim raised ribbons
        for vk in range(11):
            if vk == 0:
                va = rot + PI + rng.uniform(-0.06, 0.06)
                sp = 0.035
            else:
                side = 1 if vk % 2 else -1
                idx = (vk + 1) // 2
                va = rot + PI + side * idx * 0.26 + rng.uniform(-0.03, 0.03)
                sp = 0.030
            v0 = 0.10 * r
            v1 = 0.935 * r
            wv = 0.010 * (r / 0.3)
            dv = Vector((math.cos(va), math.sin(va), 0))
            sv = Vector((-math.sin(va), math.cos(va), 0))
            def vz(f, extra=0.0):
                a = va
                rr = r * f * (1.0 + 0.035 * math.sin(5 * a + phase))
                return zc + cup * f * f + wob * f * f * math.sin(3 * a + phase) + 0.006 * f * math.sin(7 * a + phase * 1.7) + 0.006 + extra
            c0 = Vector((cx, cy, 0)) + dv * v0
            c1 = Vector((cx, cy, 0)) + dv * v1
            a0p = Vector((c0.x, c0.y, vz(v0 / r) - 0.002))
            b0p = Vector((c0.x, c0.y, vz(v0 / r))) + sv * wv
            c0p = Vector((c0.x, c0.y, vz(v0 / r))) - sv * wv
            a1p = Vector((c1.x, c1.y, vz(v1 / r)))
            b1p = a1p + sv * wv * 0.25
            c1p = a1p - sv * wv * 0.25
            vein_geo.tri(a0p, b0p, b1p)
            vein_geo.tri(a0p, b1p, a1p)
            vein_geo.tri(a0p, a1p, c1p)
            vein_geo.tri(a0p, c1p, c0p)

    pads = [(-0.10, 0.05, 0.43, pad_mid), (0.52, 0.42, 0.36, pad_dark), (-0.68, 0.34, 0.34, pad_light), (0.26, -0.62, 0.38, pad_mid),
            (-0.42, -0.52, 0.31, pad_dark), (1.04, -0.22, 0.30, pad_light), (-1.10, -0.14, 0.29, pad_mid), (0.88, 0.92, 0.25, pad_dark),
            (-0.86, 0.98, 0.24, pad_mid), (-0.20, -1.06, 0.23, pad_light), (1.18, 0.42, 0.19, pad_mid), (-1.28, 0.48, 0.18, pad_dark), (0.46, 1.16, 0.17, pad_light)]
    for i, (px, py, rr, m) in enumerate(pads):
        make_pad(px, py, rr, rng.uniform(0, TAU), m, rng.uniform(0, TAU), rng.uniform(0.014, 0.034), rng.uniform(0.012, 0.038))
    for i, (m, g) in enumerate(top_geos.items()):
        g.build(f"lily_pads_top_{i}", m, smooth=True)
    under_geo.build("lily_pads_underside", pad_under, smooth=True)
    vein_geo.build("lily_pad_veins", vein_mat, smooth=True)

    # ---- raised blooms, buds and seed pod ----
    B.set_collection("Waterlily_Blooms")
    petals = {pink: Geo(), pale: Geo(), rose: Geo()}
    stamens = Geo()
    stems = Geo()
    pod_geo, pod_top_geo, seed_geo = Geo(), Geo(), Geo()
    BRNG = random.Random(3319)

    def bloom(cx, cy, base_z, scale=1.0, seedmix=0):
        # outer drooping whorl
        for k in range(9):
            a = k * TAU / 9 + 0.17 * seedmix
            d = Vector((math.cos(a), math.sin(a), 0.22 + 0.05 * math.sin(k * 2.1 + seedmix)))
            leaf_geo(petals[[pink, rose, pink, pale][k % 4] if seedmix % 2 else [pink, pale, pink, rose][k % 4]], (cx, cy, base_z + 0.015 * scale), d, 0.215 * scale, 0.085 * scale, normal=(0, 0, 1), fold=0.30, segs=3, shape="lance")
        for k in range(8):
            a = k * TAU / 8 + 0.3 + 0.1 * seedmix
            d = Vector((math.cos(a), math.sin(a), 0.72 + 0.08 * math.sin(k * 1.7)))
            leaf_geo(petals[[pale, pink, rose, pink][k % 4]], (cx, cy, base_z + 0.02 * scale), d, 0.175 * scale, 0.070 * scale, normal=(-math.sin(a), math.cos(a), 0), fold=0.36, segs=3, shape="lance")
        for k in range(6):
            a = k * TAU / 6 + 0.55
            d = Vector((math.cos(a) * 0.7, math.sin(a) * 0.7, 1.15))
            leaf_geo(petals[[rose, pale, pink][k % 3]], (cx, cy, base_z + 0.025 * scale), d, 0.135 * scale, 0.055 * scale, normal=(-math.sin(a), math.cos(a), 0), fold=0.42, segs=3, shape="lance")
        # stamens: crown of slender golden filaments + anthers
        for k in range(16):
            a = k * TAU / 16 + 0.12 * seedmix
            rr = 0.026 + 0.012 * (k % 3) / 2.0
            p0 = Vector((cx + math.cos(a) * rr, cy + math.sin(a) * rr, base_z + 0.045 * scale))
            p1 = p0 + Vector((math.cos(a) * 0.04, math.sin(a) * 0.04, 0.075 + 0.018 * (k % 2))) * scale
            leaf_geo(stamens, p0, p1 - p0, 0.045 * scale, 0.014 * scale, normal=(0, 0, 1), fold=0.1, segs=2, shape="lance")
            sphere_geo(stamens, (p1.x, p1.y, p1.z), (0.011 * scale, 0.011 * scale, 0.016 * scale), segs=6, rings=3)

    # open bloom 1 (hero) on pad at -0.10,0.05; stalk from water
    b1 = (-0.12, 0.10, 0.155)
    B.tube("lily_stalk_bloom1", [(b1[0] + 0.03, b1[1] - 0.04, -0.01), (b1[0] + 0.012, b1[1] - 0.015, 0.06), (b1[0], b1[1], b1[2] - 0.005)], [0.024, 0.021, 0.020], 7, stem_mat, smooth=True)
    bloom(b1[0], b1[1], b1[2], scale=1.08, seedmix=0)
    # open bloom 2 on the right-hand pad
    b2 = (0.56, 0.46, 0.135)
    B.tube("lily_stalk_bloom2", [(b2[0] - 0.02, b2[1] - 0.03, -0.01), (b2[0] - 0.008, b2[1] - 0.01, 0.055), (b2[0], b2[1], b2[2] - 0.005)], [0.021, 0.019, 0.018], 7, stem_mat, smooth=True)
    bloom(b2[0], b2[1], b2[2], scale=0.86, seedmix=1)
    # smaller open bloom 3 at back-left
    b3 = (-0.66, 0.36, 0.105)
    bloom(b3[0], b3[1], b3[2], scale=0.66, seedmix=2)

    # folded buds on slender curved stalks
    buds = [(-0.38, -0.44, 0.15, 1.0), (0.96, 0.88, 0.125, 0.9), (-0.84, 0.96, 0.11, 0.82)]
    for bi, (bx, by, bz, sc) in enumerate(buds):
        B.tube(f"lily_stalk_bud{bi}", [(bx + 0.03, by - 0.04, -0.01), (bx + 0.012, by - 0.015, bz * 0.55), (bx, by, bz)], [0.015, 0.013, 0.012], 6, stem_mat, smooth=True)
        for k in range(6):
            a = k * TAU / 6 + bi * 0.4
            d = Vector((math.cos(a) * 0.34, math.sin(a) * 0.34, 1.0))
            leaf_geo(petals[[rose, pink, pink, pale, pink, rose][k]], (bx, by, bz), d, 0.165 * sc, 0.082 * sc, normal=(-math.sin(a), math.cos(a), 0), fold=0.48, segs=4, shape="lance")
        for k in range(3):
            a = k * TAU / 3 + 0.3
            d = Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, 0.25))
            leaf_geo(petals[rose], (bx, by, bz - 0.005), d, 0.145 * sc, 0.060 * sc, normal=(0, 0, 1), fold=0.36, segs=3, shape="lance")
        sphere_geo(pod_geo, (bx, by, bz + 0.012 * sc), (0.022 * sc, 0.022 * sc, 0.028 * sc), segs=7, rings=4)

    # seed pod (developing fruit) on the front-left pad cluster
    px, py, pz = 0.28, -0.60, 0.085
    B.tube("lily_stalk_seedpod", [(px + 0.04, py + 0.02, -0.01), (px + 0.015, py + 0.006, 0.045), (px, py, pz - 0.02)], [0.021, 0.019, 0.022], 7, stem_mat, smooth=True)
    sphere_geo(pod_geo, (px, py, pz), (0.088, 0.088, 0.070), segs=12, rings=6)
    # flat disc top with seed pockets
    disc_z = pz + 0.056
    nd = 14
    ci = len(pod_top_geo.verts)
    pod_top_geo.verts.append((px, py, disc_z + 0.008))
    for k in range(nd + 1):
        a = TAU * k / nd
        pod_top_geo.verts.append((px + math.cos(a) * 0.080, py + math.sin(a) * 0.080, disc_z))
    for k in range(nd):
        pod_top_geo.faces.append((ci, ci + 1 + k, ci + 2 + k))
    for k in range(8):
        a = k * TAU / 8
        if k % 2 == 0:
            sphere_geo(seed_geo, (px + math.cos(a) * 0.042, py + math.sin(a) * 0.042, disc_z + 0.006), (0.014, 0.014, 0.012), segs=6, rings=3)
    for k in range(5):
        a = k * TAU / 5 + 0.3
        d = Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 0.42))
        leaf_geo(petals[rose], (px, py, pz - 0.01), d, 0.12, 0.058, normal=(0, 0, 1), fold=0.3, segs=2, shape="lance")

    for i, (m, g) in enumerate(petals.items()):
        g.build(f"lily_petals_{i}", m, smooth=True)
    stamens.build("lily_stamens", stamen, smooth=True)
    pod_geo.build("lily_seedpod_body", pod_mat, smooth=True)
    pod_top_geo.build("lily_seedpod_disc", pod_top, smooth=True)
    seed_geo.build("lily_seedpod_seeds", seed_mat, smooth=True)

    # ---- little frog sitting on the front-left pad ----
    B.set_collection("Pond_Frog")
    fpos = (-0.50, -0.50, 0.036)
    fgeos = {"green": Geo(), "belly": Geo(), "dark": Geo(), "eye": Geo(), "pupil": Geo()}
    frog_geo(fgeos, fpos, yaw=0.42, s=1.02)
    for i, (k, g) in enumerate(fgeos.items()):
        m = {"green": frog_green, "belly": frog_belly, "dark": frog_dark, "eye": eye_gold, "pupil": pupil}[k]
        g.build(f"pond_frog_{k}", m, smooth=True)

    stats = finish(NAME, {"description": "Authored floating water-lily group: notched veined pads, raised pink blooms, buds, seed pod, sitting frog."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (1.65, 2.55, 1.72), "target": (0.0, 0.0, 0.08), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (-0.95, 1.72, 0.86), "target": (-0.10, 0.02, 0.12), "lens": 52, "samples": 40},
    ], ground_color=(0.045, 0.115, 0.105), sky=(0.42, 0.52, 0.62), exposure=0.38, ground_z=-0.035)


# ===========================================================================
# Phase3_SwampLog
# ===========================================================================
def build_log():
    NAME = "Phase3_SwampLog"
    begin(NAME, 3321)
    rng = random.Random(3321)
    bark = swamp_pbr("bench_swamplog_bark", "opt_bark", rough=0.86, normal_strength=0.9, uv_tile=1.05)
    moss_dark = B.flat("bench_swamplog_moss_dark", (0.085, 0.185, 0.050), rough=0.9)
    moss_mid = B.flat("bench_swamplog_moss_mid", (0.16, 0.29, 0.075), rough=0.9)
    moss_light = B.flat("bench_swamplog_moss_light", (0.28, 0.41, 0.115), rough=0.9)
    bracket_a = B.flat("bench_swamplog_fungus_amber", (0.76, 0.40, 0.13), rough=0.72)
    bracket_b = B.flat("bench_swamplog_fungus_cinnamon", (0.58, 0.28, 0.095), rough=0.76)
    bracket_rim = B.flat("bench_swamplog_fungus_rim", (0.96, 0.88, 0.72), rough=0.66)
    hollow = B.flat("bench_swamplog_hollow", (0.028, 0.022, 0.016), rough=0.95)
    reed_green = B.flat("bench_swamplog_reed_green", (0.16, 0.31, 0.09), rough=0.8, double_sided=True)
    reed_light = B.flat("bench_swamplog_reed_light", (0.36, 0.48, 0.16), rough=0.8, double_sided=True)
    reed_brown = B.flat("bench_swamplog_cattail", (0.23, 0.13, 0.065), rough=0.9)
    fern_mat = B.flat("bench_swamplog_fern", (0.21, 0.40, 0.12), rough=0.76, double_sided=True)
    frog_green = B.flat("bench_swamplog_frog_green", (0.27, 0.44, 0.12), rough=0.46)
    frog_dark = B.flat("bench_swamplog_frog_dark", (0.10, 0.23, 0.08), rough=0.5)
    frog_belly = B.flat("bench_swamplog_frog_belly", (0.78, 0.74, 0.42), rough=0.52)
    eye_gold = B.flat("bench_swamplog_frog_eye", (0.95, 0.76, 0.10), rough=0.2, coat=0.4)
    pupil = B.flat("bench_swamplog_frog_pupil", (0.015, 0.015, 0.012), rough=0.12, coat=0.5)

    B.set_collection("Fallen_Log_Snag")
    # main leaning trunk, slightly bowed and tapering toward a broken right end
    trunk = [(-1.52, 0.10, 0.315), (-1.28, 0.07, 0.34), (-0.92, 0.03, 0.352), (-0.48, 0.0, 0.342), (-0.05, -0.02, 0.325),
             (0.38, -0.04, 0.305), (0.78, -0.07, 0.275), (1.12, -0.09, 0.238), (1.38, -0.10, 0.205), (1.50, -0.10, 0.19)]
    trad = [0.285, 0.335, 0.35, 0.345, 0.33, 0.31, 0.285, 0.25, 0.215, 0.19]
    B.tube("log_trunk", trunk, trad, 18, bark, smooth=True, uv_tile=1.15)
    # broken hollow end (dark cavity with a pale sapwood lip behind it)
    B.sphere_uv("log_broken_hollow", (1.512, -0.10, 0.192), (0.022, 0.155, 0.135), hollow, segments=18, rings=8)
    B.ring_torus("log_hollow_lip", (1.50, -0.10, 0.19), 0.185, 0.032, bark, segments=22, sides=8, axis="X")
    # root flare at the left end and several gnarly root spurs
    B.tube("log_root_flare", [(-1.48, 0.10, 0.31), (-1.60, 0.12, 0.32), (-1.72, 0.15, 0.30)], [0.28, 0.31, 0.25], 16, bark, smooth=True, uv_tile=1.0)
    spurs = [
        ([( -1.55, 0.10, 0.42), (-1.70, 0.14, 0.66), (-1.78, 0.20, 0.88), (-1.74, 0.27, 1.04), (-1.80, 0.34, 1.15)], [0.165, 0.13, 0.095, 0.062, 0.035]),
        ([(-1.48, -0.04, 0.40), (-1.58, -0.24, 0.62), (-1.66, -0.42, 0.76), (-1.78, -0.58, 0.82)], [0.145, 0.11, 0.075, 0.035]),
        ([(-1.45, 0.18, 0.20), (-1.66, 0.36, 0.14), (-1.85, 0.52, 0.09), (-1.98, 0.62, 0.055)], [0.145, 0.115, 0.075, 0.03]),
        ([(-1.50, 0.0, 0.22), (-1.58, -0.25, 0.12), (-1.66, -0.46, 0.06), (-1.70, -0.62, 0.035)], [0.125, 0.095, 0.06, 0.028]),
        ([(-0.28, -0.02, 0.59), (-0.36, 0.02, 0.80), (-0.42, 0.08, 0.95), (-0.40, 0.16, 1.07)], [0.085, 0.062, 0.042, 0.022]),
        ([(0.36, -0.04, 0.56), (0.43, 0.02, 0.70), (0.56, 0.09, 0.79)], [0.070, 0.048, 0.022]),
    ]
    for i, (pts, rad) in enumerate(spurs):
        B.tube(f"log_root_spur_{i}", pts, rad, 11 if i < 4 else 9, bark, smooth=True, uv_tile=0.8)
    # a broken knot stub on the back of the trunk
    B.tube("log_knot_stub", [(-0.78, 0.02, 0.45), (-0.82, -0.18, 0.56), (-0.80, -0.35, 0.60)], [0.10, 0.078, 0.05], 10, bark, smooth=True, uv_tile=0.6)

    B.set_collection("Log_Moss_Fungi")
    moss_mats = [moss_dark, moss_mid, moss_light]
    moss_geo = {m: Geo() for m in moss_mats}
    mrng = random.Random(3328)

    def add_blob(geo, c, radii, seed, amount=0.28, segs=8, rings=6):
        tmp = Geo()
        sphere_geo(tmp, (0, 0, 0), (1, 1, 1), segs=segs, rings=rings)
        # perturb with deterministic sin-field for organic lumpy cushions
        for (vx, vy, vz) in tmp.verts:
            d = 1.0 + amount * (math.sin(vx * 3.1 + seed * 1.7) * math.cos(vy * 2.7 + seed * 0.9) + 0.5 * math.sin(vz * 4.3 + seed))
            geo.verts.append((c[0] + vx * d * radii[0], c[1] + vy * d * radii[1], c[2] + vz * d * radii[2]))
        base_i = len(geo.verts) - len(tmp.verts)
        geo.faces.extend(tuple(base_i + i for i in f) for f in tmp.faces)

    moss_spots = [(-1.20, 0.09, 0.585, 0.28, 0.22, 0.060), (-0.78, 0.04, 0.630, 0.33, 0.25, 0.070), (-0.30, 0.0, 0.632, 0.30, 0.25, 0.060),
                  (0.18, -0.04, 0.592, 0.34, 0.23, 0.065), (0.62, -0.08, 0.527, 0.28, 0.20, 0.055), (1.02, -0.10, 0.465, 0.24, 0.17, 0.048),
                  (1.30, -0.11, 0.405, 0.18, 0.14, 0.040), (-1.62, -0.25, 0.69, 0.13, 0.14, 0.045), (-1.66, 0.16, 0.70, 0.12, 0.13, 0.048),
                  (-1.66, 0.42, 0.16, 0.17, 0.13, 0.04), (-0.30, 0.02, 0.80, 0.075, 0.08, 0.035)]
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate(moss_spots):
        m = moss_mats[i % 3]
        B.ico_blob(f"log_moss_cushion_{i}", (mx, my, mz), (rx_, ry_, rz_), 31 + i, m, subdiv=3, amount=0.22, smooth=True)
    # small moss drapes on the trunk sides
    for i, (mx, my, mz, rx_, ry_, rz_) in enumerate([(-0.55, 0.27, 0.40, 0.20, 0.075, 0.14), (0.42, 0.23, 0.37, 0.17, 0.075, 0.11), (0.96, 0.15, 0.31, 0.15, 0.06, 0.09)]):
        B.ico_blob(f"log_moss_drape_{i}", (mx, my, mz), (rx_, ry_, rz_), 71 + i, moss_mats[(i + 1) % 2], subdiv=3, amount=0.22, smooth=True)

    # bracket fungi shelves along the front-facing flank
    fungus_geos = {bracket_a: Geo(), bracket_b: Geo(), bracket_rim: Geo()}

    def bracket(x, y, z, rx, ry, rz, mat, cap=True):
        tilt = mrng.uniform(-0.12, 0.12)
        tmp = Geo()
        sphere_geo(tmp, (0, 0, 0), (rx, ry, rz), segs=12, rings=6)
        ca, sa = math.cos(tilt), math.sin(tilt)
        for (vx, vy, vz) in tmp.verts:
            # flatten underside: squash lower half
            if vz < 0:
                vz *= 0.42
            # droop the outer edge slightly
            vz -= 0.055 * (vy / max(ry, 1e-4)) ** 2 * ry * 2.0
            vy2 = vx * sa + vy * ca
            vx2 = vx * ca - vy * sa
            fungus_geos[mat].verts.append((x + vx2, y + vy2, z + vz))
        base_i = len(fungus_geos[mat].verts) - len(tmp.verts)
        fungus_geos[mat].faces.extend(tuple(base_i + i for i in f) for f in tmp.faces)

    shelves = [(-0.64, 0.49, 0.125, 0.085, 0.036, bracket_a), (-0.62, 0.435, 0.105, 0.072, 0.030, bracket_b),
               (-0.18, 0.57, 0.135, 0.090, 0.038, bracket_a), (-0.16, 0.515, 0.118, 0.078, 0.033, bracket_b), (-0.15, 0.462, 0.100, 0.064, 0.028, bracket_a),
               (0.26, 0.51, 0.110, 0.078, 0.032, bracket_b), (0.27, 0.455, 0.096, 0.065, 0.028, bracket_a),
               (0.80, 0.43, 0.105, 0.080, 0.033, bracket_a), (0.82, 0.378, 0.090, 0.062, 0.027, bracket_b),
               (1.16, 0.26, 0.085, 0.062, 0.026, bracket_a), (-1.02, 0.40, 0.115, 0.080, 0.032, bracket_b)]
    for i, (fx, fz, rx_, ry_, rz_, mat) in enumerate(shelves):
        # find bark surface at x by interpolating trunk stations
        ysurf = 0.0
        for (a, b) in zip(trunk[:-1], trunk[1:]):
            if a[0] <= fx <= b[0]:
                t = (fx - a[0]) / (b[0] - a[0])
                cy = a[1] * (1 - t) + b[1] * t
                rr = traded = None
                i0 = trunk.index(a)
                ra = trad[i0] * (1 - t) + trad[min(i0 + 1, len(trad) - 1)] * t
                ysurf = cy + ra * 0.80
                break
        bracket(fx, ysurf + ry_ * 0.55, fz, rx_, ry_, rz_, mat)
        # pale underside growth ring
        bracket(fx, ysurf + ry_ * 0.50, fz - rz_ * 0.62, rx_ * 0.80, ry_ * 0.72, rz_ * 0.24, bracket_rim, cap=False)
    for m, g in fungus_geos.items():
        name = {bracket_a: "fungus_amber", bracket_b: "fungus_cinnamon", bracket_rim: "fungus_pale_rim"}[m]
        g.build(name, m, smooth=True)
    for i, (m, g) in enumerate(moss_geo.items()):
        g.build(f"log_moss_{i}", m, smooth=True)

    # marsh grasses, cattails and fern fronds sprouting around the root snag
    B.set_collection("Log_Edge_Plants")
    grng = random.Random(3335)
    reed_geos = {reed_green: Geo(), reed_light: Geo(), fern_mat: Geo()}
    heads = Geo()
    clumps = [(-1.55, -0.10, 0.65, 12), (-1.72, 0.42, 0.52, 9), (-1.30, -0.42, 0.45, 8), (1.18, 0.22, 0.42, 8), (0.52, -0.30, 0.36, 7), (-0.25, -0.32, 0.40, 7), (1.36, -0.12, 0.34, 6)]
    for ci, (cx, cy, top, ns) in enumerate(clumps):
        for s in range(ns):
            bx, by = cx + grng.uniform(-0.20, 0.20), cy + grng.uniform(-0.16, 0.16)
            bz = 0.0
            hh = grng.uniform(0.36, 0.86)
            a = grng.uniform(0, TAU)
            b0 = Vector((bx, by, 0.0))
            tip = b0 + Vector((math.cos(a) * grng.uniform(0.12, 0.30) + (cx - bx) * 0.25, math.sin(a) * grng.uniform(0.12, 0.30) + (cy - by) * 0.25, hh))
            m = reed_green if (ci + s) % 3 else reed_light
            blade(reed_geos[m], b0, tip, grng.uniform(0.026, 0.045), out_dir=(math.cos(a), math.sin(a), 0), droop=grng.uniform(0.08, 0.28), segs=5)
            if s % 3 == 0:
                B.tube(f"log_reed_stalk_{ci}_{s}", [b0, b0.lerp(tip, 0.55), tip + Vector((0, 0, 0.08))], [0.010, 0.008, 0.005], 5, reed_green)
                hp = tip.lerp(b0, 0.20) + Vector((0, 0, 0.05))
                sphere_geo(heads, (hp.x, hp.y, hp.z), (0.030, 0.030, 0.105), segs=7, rings=5)
        # fern fronds arching over the moss
        for fk in range(2):
            aa = grng.uniform(0, TAU)
            fb = Vector((cx + grng.uniform(-0.1, 0.1), cy + grng.uniform(-0.08, 0.08), 0.04))
            # rachis as 5 segments curving outward and down
            prev = None
            for j in range(6):
                t = j / 5
                p = fb + Vector((math.cos(aa) * 0.34 * t, math.sin(aa) * 0.34 * t, 0.42 * math.sin(t * 2.1)))
                if prev is not None:
                    # pinnae pairs along the rachis
                    d = p - prev
                    side = d.cross(Vector((0, 0, 1)))
                    if side.length > 1e-5:
                        side.normalize()
                    for sd in (-1, 1):
                        l = 0.12 * math.sin(PI * min(1.0, 0.18 + t * 0.9)) + 0.02
                        leaf_geo(reed_geos[fern_mat], p, side * sd + Vector((0, 0, 0.18)), l, 0.045, normal=(0, 0, 1), fold=0.22, segs=2, shape="lance")
                prev = p
            B.tube(f"log_fern_rachis_{ci}_{fk}", [fb, fb.lerp(prev, 0.5) + Vector((0, 0, 0.06)), prev], [0.012, 0.009, 0.004], 5, reed_green)
    for m, g in reed_geos.items():
        nm = {reed_green: "log_reeds_dark", reed_light: "log_reeds_light", fern_mat: "log_fern_fronds"}[m]
        g.build(nm, m, smooth=True)
    heads.build("log_cattail_heads", reed_brown, smooth=True)

    # frog perched on the mossy crown of the old log
    B.set_collection("Log_Frog")
    fgeos = {"green": Geo(), "belly": Geo(), "dark": Geo(), "eye": Geo(), "pupil": Geo()}
    frog_geo(fgeos, (0.03, -0.075, 0.590), yaw=0.22, s=1.08)
    for k, g in fgeos.items():
        m = {"green": frog_green, "belly": frog_belly, "dark": frog_dark, "eye": eye_gold, "pupil": pupil}[k]
        g.build(f"log_frog_{k}", m, smooth=True)

    stats = finish(NAME, {"description": "Mossy fallen log and root snag with bracket fungi, marsh reeds, fern fronds and a frog."})
    print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
    render(NAME, [
        {"name": "hero", "pos": (2.85, 3.95, 1.72), "target": (-0.08, 0.0, 0.40), "lens": 46, "samples": 40},
        {"name": "detail", "pos": (0.55, 2.65, 1.25), "target": (-0.05, 0.10, 0.42), "lens": 50, "samples": 36},
    ], ground_color=(0.12, 0.21, 0.12), sky=(0.45, 0.55, 0.66), exposure=0.48, ground_z=-0.01)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    todo = args or ["reeds", "lilies", "log"]
    for item in todo:
        {"reeds": build_reeds, "lilies": build_lilies, "log": build_log}[item]()
