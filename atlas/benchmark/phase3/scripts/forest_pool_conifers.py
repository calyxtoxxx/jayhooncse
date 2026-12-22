"""Phase 3 forest repair: procedurally authored organic conifers.

Builds Phase3_GrassFirA (tall blue-green drooping spruce/fir, hanging cones)
and Phase3_GrassFirB (broad alpine fir with golden-green tips, snow dusting and
pale lichen).  Every needle is real folded blade geometry; trunks, roots and
whorled boughs are swept tubes.  Outputs .blend, stats and GLBs to the
benchmark folders, plus 1024x768 Cycles hero/detail renders.

Run: blender.exe -b -P forest_pool_conifers.py -- [A|B|both] [render]
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from forest_pool_common import *  # noqa: F401,F403
import forest_pool_common as F

V = Vector
PI = math.pi


SPEC_A = dict(
    name="Phase3_GrassFirA", seed=3101, H=14.6, height=14.7, r0=0.345, taper=0.86,
    trunk_sides=14, trunk_rings=34, flare=0.22, zc=2.9, Lmax=3.30, tiers=11,
    whorl=[4, 4, 4, 4, 3, 4, 3, 3, 3, 3, 2], droop=0.40, rise=0.085,
    twig_pairs=4, twig_span=0.235, blade_len=(0.21, 0.39), blade_w=(0.030, 0.060),
    rosettes=5, fan=5, lean=(0.22, -0.10), snow=False, cones=True, lichen=False,
    roots=8, cone_count=24,
    pal=dict(base=srgb("#12332f"), mid=srgb("#25554f"), tip=srgb("#4c8f88"), tip2=srgb("#6aaba6"), tip3=srgb("#3b7886")),
)
SPEC_B = dict(
    name="Phase3_GrassFirB", seed=3217, H=11.7, height=11.85, r0=0.36, taper=0.80,
    trunk_sides=16, trunk_rings=32, flare=0.26, zc=1.25, Lmax=3.95, tiers=10,
    whorl=[4, 4, 4, 4, 4, 3, 3, 3, 3, 2], droop=0.31, rise=0.13,
    twig_pairs=5, twig_span=0.25, blade_len=(0.23, 0.42), blade_w=(0.034, 0.068),
    rosettes=4, fan=5, lean=(-0.16, 0.14), snow=True, cones=False, lichen=True,
    roots=9, cone_count=0,
    pal=dict(base=srgb("#17321d"), mid=srgb("#3e5c2b"), tip=srgb("#9aa043"), tip2=srgb("#c5b05a"), tip3=srgb("#7d9238")),
)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Conifer:
    def __init__(self, sp):
        self.sp = sp
        self.rng = random.Random(sp["seed"])
        self.H = sp["H"]
        self.lean = V((sp["lean"][0], sp["lean"][1], 0.0))
        self.phase = self.rng.uniform(0, TAU)
        self.pal = sp["pal"]

    # -- trunk centreline ---------------------------------------------------
    def axis(self, z):
        H = self.H
        t = max(z, 0.0) / H
        x = self.lean.x * t ** 1.25 + 0.11 * math.sin(z * 0.52 + self.phase) * t + 0.055 * math.sin(z * 1.35 + self.phase * 2) * t
        y = self.lean.y * t ** 1.20 + 0.085 * math.sin(z * 0.45 + self.phase * 1.7) * t + 0.04 * math.sin(z * 1.21 + self.phase) * t
        return V((x, y, z))

    def radius(self, z):
        sp = self.sp
        H = self.H
        zz = max(z, 0.0)
        base = sp["r0"] * max(0.02, 1.0 - zz / (H + 0.05)) ** sp["taper"]
        flare = sp["flare"] * math.exp(-zz / 0.42)
        butt = 1.0 + 0.105 * math.cos(5 * 0.0 + zz * 0.0) * 0.0
        gn = 1.0 + 0.055 * math.sin(zz * 2.3 + self.phase) + 0.035 * math.sin(zz * 6.1 + self.phase * 2.3)
        # old pruning knots: local swellings
        for kz, ka in getattr(self, "knots", []):
            gn += 0.16 * math.exp(-((zz - kz) / 0.16) ** 2)
        return base * gn + flare

    def point_surface(self, z, angle, lift=0.0):
        c = self.axis(z)
        r = self.radius(z) + lift
        return c + V((math.cos(angle) * r, math.sin(angle) * r, 0.0))

    # -- build --------------------------------------------------------------
    def build(self, render=True):
        sp = self.sp
        name = sp["name"]
        root = B.reset(name, seed=sp["seed"])
        F.BATCHES.clear()
        F.register_material("fp_fir_bark", B.pbr("fp_fir_bark", "phase2_grass_trees", "bark_pine", rough=0.92, normal_strength=1.0, uv_tile=1.3))
        F.register_material("fp_fir_needles", F.vertex_material("fp_fir_needles", rough=0.66, double_sided=True, coat=0.06))
        F.register_material("fp_snow_dust", F.vertex_material("fp_snow_dust", rough=0.48, double_sided=True, coat=0.2))
        F.register_material("fp_fir_accent", F.vertex_material("fp_fir_accent", rough=0.74, double_sided=False))
        F.register_material("fp_fir_lichen", F.vertex_material("fp_fir_lichen", rough=0.93, double_sided=True))
        rng = self.rng
        B.set_collection("01_Trunk_Roots")
        self.knots = [(1.55 + rng.uniform(0.0, 0.7), 0.0), (3.4 + rng.uniform(0, 1.2), 0.0)] if not sp["cones"] else [(2.8 + rng.uniform(0, 0.8), 0.0)]
        trunk = F.batch("fp_fir_bark", "Trunk", smooth=True, uv=(1.25, 1.45))
        # rings with dense sampling near ground and a buried base
        zs = [-0.14, -0.03, 0.08, 0.20, 0.36, 0.56]
        zcur = 0.78
        while zcur < self.H:
            zs.append(zcur)
            zcur += 0.36 if zcur < self.H * 0.55 else 0.30
        zs.append(self.H + 0.02)
        pts, rad = [], []
        for z in zs:
            c = self.axis(z)
            r = self.radius(z) * (1.22 if z < 0.1 else 1.0)
            pts.append(c)
            rad.append(max(0.012, r))
        def flute(a, i, n):
            z = zs[i]
            return 1.0 + (0.115 * math.cos(5 * a + 0.5 * math.sin(z * 0.9 + self.phase)) * math.exp(-max(z, 0) / 1.45)
                          + 0.03 * math.sin(3 * a + z * 2.1 + self.phase))
        F.add_tube(trunk, pts, rad, sp["trunk_sides"], closed=False, cap=True, uv_tile=(1.25, 1.45), radial=flute, twist=0.025)
        # roots
        roots = F.batch("fp_fir_bark", "Buttress_Roots", smooth=True, uv=(1.1, 1.2))
        nroots = sp["roots"]
        for i in range(nroots):
            a = TAU * i / nroots + rng.uniform(-0.25, 0.25) + self.phase * 0.3
            z0 = rng.uniform(0.48, 0.92)
            c0 = self.axis(z0)
            r_start = self.radius(z0) * 0.68
            length = rng.uniform(1.05, 1.85)
            sway = rng.uniform(-0.28, 0.28)
            ctrl = []
            for t, zz in ((0.0, z0), (0.28, z0 * 0.55), (0.62, 0.17), (0.88, 0.035), (1.0, -0.07)):
                rr = r_start + (length - r_start) * t
                aa = a + sway * t * t
                z = zz + 0.045 * math.sin(t * 7.0 + i)
                ctrl.append(c0 + V((math.cos(aa) * rr - math.cos(a) * r_start, math.sin(aa) * rr - math.sin(a) * r_start, z - z0)))
            ctrl[-1].z = -0.075
            rr = [0.20 * (1 - t) ** 0.85 + 0.025 for t in (0.0, 0.27, 0.55, 0.8, 1.0)]
            F.add_tube(roots, ctrl, rr, 6, closed=False, cap=True, uv_tile=(1.0, 1.1),
                       radial=lambda aa, jj, nn: 1.0 + 0.12 * math.sin(3 * aa + jj * 1.3 + i))
        # fallen bark plates / mossy collar lumps
        # ---------------- branches & twigs ----------------------------------
        B.set_collection("02_Boughs")
        branches = F.batch("fp_fir_bark", "Whorled_Boughs", smooth=True, uv=(0.9, 0.95))
        twigs = F.batch("fp_fir_bark", "Feather_Twigs", smooth=True, uv=(0.5, 0.5))
        needles = F.batch("fp_fir_needles", "Folded_Needle_Sprays", smooth=False)
        snow = F.batch("fp_snow_dust", "Snow_Dust_Clumps", smooth=True)
        accents = F.batch("fp_fir_accent", "Hanging_Pinecones" if sp["cones"] else "Bark_Accents", smooth=True)
        lichen = F.batch("fp_fir_lichen", "Lichen_Crusts", smooth=True)
        pal = self.pal
        self.branches = []
        self.twig_tips = []
        H = self.H
        zc = sp["zc"]
        tiers = sp["tiers"]
        golden = [srgb("#c2a84a"), srgb("#d8bd62"), srgb("#a8a24a"), srgb("#e2c977")]
        snowcols = [srgb("#e8f1f4"), srgb("#cfe0e8"), srgb("#f6fafb"), srgb("#b9d5e2")]
        for ti in range(tiers):
            u = (ti + 0.18 * rng.random()) / (tiers - 1)
            zt = zc + (H - 0.86 - zc) * (u ** 1.04) + rng.uniform(-0.14, 0.14)
            n = sp["whorl"][min(ti, len(sp["whorl"]) - 1)]
            if rng.random() < 0.12 and ti not in (0, tiers - 1):
                n = max(2, n - 1)
            azoff = rng.uniform(0, TAU)
            for bi in range(n):
                az = azoff + TAU * bi / n + rng.uniform(-0.22, 0.22)
                # asymmetry: one side of each tier abbreviated
                uu = max(0.0, min(1.0, (zt - zc) / (H - zc)))
                Lbase = sp["Lmax"] * max(0.0, 1.0 - 0.90 * uu) ** 1.10 * (0.80 + 0.20 * smoothstep(0.0, 0.10, uu))
                L = Lbase * rng.uniform(0.70, 1.14) * (0.94 + 0.06 * math.cos(az * 2 + 0.8))
                if L < 0.35:
                    continue
                self.make_branch(ti, uu, zt, az, L, branches, twigs, needles, snow, accents, lichen, golden, snowcols, rng)
        # ------------------------- leader plume ----------------------------
        # short ascending sprays clothing the young leader so it never ends in a bare spike
        for li, (dz, rad_len, ncount) in enumerate([(0.88, 0.60, 9), (0.70, 0.52, 9), (0.52, 0.43, 8), (0.34, 0.34, 7), (0.18, 0.26, 6), (0.06, 0.21, 5)]):
            z = H - dz
            c = self.axis(z)
            for kk in range(ncount):
                az = TAU * kk / ncount + li * 0.61 + rng.uniform(-0.2, 0.2)
                rad = V((math.cos(az), math.sin(az), 0.0))
                side = V((-math.sin(az), math.cos(az), 0.0))
                nrm = (V((0, 0, 1)) * 0.72 + rad * 0.45).normalized()
                ln = rad_len * rng.uniform(0.78, 1.18)
                dv = (rad * 0.78 + V((0, 0, 0.78 - li * 0.075)) + side * rng.uniform(-0.28, 0.28)).normalized()
                if li >= 4:
                    dv = (dv * 0.7 + V((0, 0, 0.55))).normalized()
                lf = 0.52 + 0.35 * rng.random()
                cb = vary(lerp(pal["base"], pal["mid"], lf * 0.6), rng, 0.12)
                cm = vary(lerp(pal["mid"], pal["tip"], 0.3 + lf * 0.55), rng, 0.14)
                ct = vary(rng.choice([pal["tip"], pal["tip2"], pal["tip3"]]), rng, 0.15)
                if sp["snow"] and rng.random() < 0.35:
                    ct = lerp(ct, rng.choice(golden), rng.uniform(0.2, 0.75))
                base = c + rad * (0.035 + 0.02 * li) + V((0, 0, rng.uniform(-0.03, 0.03)))
                F.add_blade(needles, base, dv, nrm, ln, rng.uniform(0.042, 0.072) * (1.0 if not sp["snow"] else 1.12), cb, cm, ct, fold=0.015, droop=ln * 0.16, curve=rng.uniform(-0.12, 0.12), tri=True)
        # ----------------------------- lichen on trunk ----------------------
        if sp["lichen"]:
            lcols = [srgb("#8fa58e"), srgb("#a9b9a4"), srgb("#b7c3a0"), srgb("#7f9985"), srgb("#c5cdb1"), srgb("#98b0a5")]
            for i in range(98):
                z = rng.uniform(0.25, 7.8 if i < 88 else H - 2.0)
                a = rng.uniform(0, TAU)
                c = self.point_surface(z, a, lift=0.012)
                nrm = V((math.cos(a), math.sin(a), 0.08)).normalized()
                rad = rng.uniform(0.06, 0.24) * (1.15 if z < 2 else 0.8)
                self.lichen_patch(lichen, c, nrm, rad, rng.choice(lcols), rng)
            # a few pale lichen tufts dangling under boughs
            for i in range(34):
                br = rng.choice(self.branches) if self.branches else None
                if br is None:
                    break
                P, T = br
                idx = rng.randrange(1, len(P) - 1)
                base = P[idx] + V((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), -0.02))
                for j in range(3):
                    col = rng.choice(lcols)
                    F.add_blade(lichen, base + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), 0)), V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), -1.0)), V((0.3, 0.8, 0.1)), rng.uniform(0.18, 0.42), rng.uniform(0.045, 0.09), lerp(col, (0.1, 0.1, 0.07), 0.3), col, lerp(col, (0.1, 0.12, 0.1), 0.35), fold=0.006, droop=0.0, curve=rng.uniform(-0.1, 0.1), tri=True)
        # --------------------------- save / export ---------------------------
        B.set_collection("99_Export")
        F.flush_all()
        st = B.asset_stats()
        st["source_stats"] = {k: st[k] for k in ("triangles", "vertices", "bounds_blender_min", "bounds_blender_max", "size_xyz")}
        print("SOURCE_TRIS", name, st["triangles"], st["size_xyz"], flush=True)
        B.save_source(name)
        exp, out = B.export_glb(name)
        exp["source_stats"] = st["source_stats"]
        exp["design"] = "Authored organic conifer; folded needle blade sprays, swept boughs, root flares."
        B.write_stats(name, exp)
        print("EXPORT", name, exp["triangles"], exp["glb_bytes"], exp["size_xyz"], flush=True)
        if render:
            self.render(exp)
        return exp

    def make_branch(self, ti, uu, zt, az, L, branches, twigs, needles, snow, accents, lichen, golden, snowcols, rng):
        sp = self.sp
        pal = self.pal
        radial = V((math.cos(az), math.sin(az), 0.0))
        tang = V((-math.sin(az), math.cos(az), 0.0))
        o = self.point_surface(zt, az, lift=-0.03)
        sweep = rng.uniform(-0.20, 0.20)
        rise = sp["rise"] * rng.uniform(0.75, 1.25)
        droop = sp["droop"] * rng.uniform(0.72, 1.22)
        nseg = 7
        P = []
        for i in range(nseg):
            t = i / (nseg - 1)
            rr = L * t
            z = zt + L * (rise * math.sin(t * PI * 0.72) - droop * t ** 2.05) + 0.05 * math.sin(t * 9 + az * 3)
            p = self.axis(zt) + radial * (self.radius(zt) * 0.80 + rr) + tang * (L * sweep * t ** 1.5) + V((0, 0, z - zt))
            p += V((math.cos(az + 1.57), math.sin(az + 1.57), 0)) * (0.07 * math.sin(t * 11 + zt)) * t
            P.append(p)
        rb = [0.020 + 0.024 * L * (1 - i / (nseg - 1)) ** 0.85 for i in range(nseg)]
        rb[0] *= 1.25
        col = lerp(srgb("#3b2b20"), (1, 1, 1), 0.0)
        F.add_tube(branches, P, rb, 5, cols=[srgb("#4a3527")] * nseg, cap=True, uv_tile=(0.8, 0.8))
        self.branches.append((P, tang))
        # sample twig nodes along smooth branch
        smooth = F.catmull(P, 1)
        def at(t):
            f = t * (len(P) - 1)
            i = min(len(P) - 2, int(f))
            return P[i].lerp(P[i + 1], f - i)
        twig_nodes = []
        for k in range(sp["twig_pairs"]):
            t = 0.16 + (k + rng.uniform(0.15, 0.85)) / sp["twig_pairs"] * 0.76
            for s in (-1, 1):
                if rng.random() < 0.06:
                    continue
                twig_nodes.append((t, s))
        # terminal + sub-terminal twigs for the tip
        twig_nodes.append((1.0, 0.0))
        for t, s in twig_nodes:
            base = at(t)
            ft = min(len(P) - 1, int(t * (len(P) - 1)) + 1)
            bt = (P[ft] - P[ft - 1]).normalized()
            shape = (0.52 + 0.62 * math.sin(PI * min(1.0, t * 0.93 + 0.055)))
            Lt = L * sp["twig_span"] * shape * rng.uniform(0.78, 1.18)
            if s == 0:
                d0 = (bt + radial * 0.20 + V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.10))).normalized()
            else:
                d0 = (bt * 0.50 + tang * (s * 0.82) + radial * 0.24 + V((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 0.03))).normalized()
            sag = rng.uniform(0.10, 0.24) * (1.0 + 0.4 * (1 - uu))
            TP = [base]
            for j in range(1, 4):
                tj = j / 3.0
                TP.append(base + d0 * (Lt * tj) + V((0, 0, -sag * Lt * tj ** 1.9)) + tang * (rng.uniform(-0.05, 0.05) * tj))
            RT = [0.017 * (1 - j / 3.0) ** 0.75 + 0.0045 for j in range(4)]
            RT[0] *= 1.15
            F.add_tube(twigs, TP, RT, 3, cols=[srgb("#4d4a2e")] * 4, cap=False)
            if rng.random() < 0.07:
                continue
            # ---------------- foliage on this twig -------------------------
            # Each twig carries nodes of fan-shaped needle rosettes.  Every needle is
            # an individually oriented keeled diamond blade (real geometry, no cards).
            nro = sp.get("rosettes", 4)
            fan = sp.get("fan", 5)
            fan_angles = [-1.02, -0.52, 0.0, 0.52, 1.02]
            nodes = []
            for q in range(nro):
                tt = 0.08 + (q + 0.45 + rng.uniform(-0.18, 0.18)) / nro * 0.80
                tt = max(0.05, min(0.97, tt))
                fj = tt * 3.0
                ji = min(2, int(fj))
                pos = TP[ji].lerp(TP[ji + 1], fj - ji)
                tdir = (TP[ji + 1] - TP[ji]).normalized()
                nodes.append((tt, pos, tdir, False))
            nodes.append((1.0, TP[-1], (TP[-1] - TP[-2]).normalized(), True))
            for tt, pos, tdir, is_tip in nodes:
                # normal facing mostly up/outward with randomness
                nrm = (V((0, 0, 1)) * 0.64 + radial * 0.34 + tang * rng.uniform(-0.30, 0.30) + V((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), 0))).normalized()
                side = tdir.cross(nrm)
                if side.length < 1e-4:
                    side = tang.copy()
                side.normalize()
                if rng.random() < 0.5:
                    side = -side
                for kk in range(fan):
                    ang = fan_angles[kk % len(fan_angles)] * rng.uniform(0.72, 1.20)
                    if is_tip:
                        ang *= 0.72
                    dv0 = (tdir * math.cos(ang) + side * math.sin(ang)).normalized()
                    # needles hang slightly, strongest at the outer end of the twig
                    dv = (dv0 + V((0, 0, -rng.uniform(0.10, 0.34) * (0.5 + 0.5 * tt) - 0.08 * abs(ang)))).normalized()
                    ln = rng.uniform(*sp["blade_len"]) * (0.78 + 0.30 * shape) * (0.93 if abs(ang) < 0.1 else 1.0)
                    wd = rng.uniform(*sp["blade_w"]) * (0.86 + 0.22 * shape)
                    light_f = 0.16 + 0.38 * rng.random() + 0.20 * uu + 0.12 * tt
                    cb = vary(lerp(pal["base"], pal["mid"], light_f * 0.55), rng, 0.12)
                    cm = vary(lerp(pal["mid"], pal["tip"], 0.22 + light_f * 0.68), rng, 0.15, 0.04)
                    tip_choices = [pal["tip"]] * 5 + [pal["tip2"]] * 2 + [pal["tip3"]] * 3
                    ct = vary(rng.choice(tip_choices), rng, 0.16, 0.06)
                    if sp["snow"]:
                        # golden-green new growth toward branch ends, with occasional rime tips
                        gf = 0.22 + 0.62 * uu + 0.25 * tt + rng.uniform(-0.22, 0.22)
                        if rng.random() < 0.56:
                            ct = lerp(ct, rng.choice(golden), max(0.0, min(0.9, gf)))
                        if rng.random() < 0.085:
                            ct = lerp(ct, rng.choice(snowcols), rng.uniform(0.45, 0.88))
                            cm = lerp(cm, srgb("#c1d4bd"), 0.28)
                    off = pos + nrm * rng.uniform(0.0, 0.028) + side * rng.uniform(-0.025, 0.025)
                    F.add_blade(needles, off, dv, nrm, ln, wd, cb, cm, ct, fold=0.0, droop=ln * rng.uniform(0.05, 0.16), curve=rng.uniform(-0.13, 0.13), tri=True)
            # ---------------- snow dusting on this twig ---------------------
            if sp["snow"] and rng.random() < 0.40 and Lt > 0.45:
                # fat soft snow pillows riding the upper side of twig sections
                for q in range(rng.randint(1, 2)):
                    t0 = rng.uniform(0.08, 0.62)
                    t1 = min(0.97, t0 + rng.uniform(0.16, 0.36))
                    pts_s = []
                    for m in range(4):
                        tq = t0 + (t1 - t0) * m / 3
                        fj = tq * 3
                        ji = min(2, int(fj))
                        pt = TP[ji].lerp(TP[ji + 1], fj - ji)
                        pts_s.append(pt + V((rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), 0.028 + 0.02 * math.sin(m * PI / 3))))
                    rads = [rng.uniform(0.035, 0.065) * math.sin(m * PI / 3) ** 0.6 + 0.012 for m in range(4)]
                    c0 = srgb("#e7f0f5") if rng.random() < 0.7 else srgb("#d4e4ee")
                    scols = [lerp(srgb("#a8c4d4"), c0, v) for v in (0.45, 0.92, 1.0, 0.82)]
                    F.add_tube(snow, pts_s, rads, 5, cols=scols, cap=True,
                               radial=lambda a, j, n: 1.0 + 0.16 * math.sin(a * 3 + j * 1.7))
            # occasional twig lichen on B
            if sp["lichen"] and rng.random() < 0.10:
                pts_l = [TP[1], TP[2]]
                F.add_tube(lichen, pts_l, [0.027, 0.018], 5, cols=[srgb("#9eb2a1"), srgb("#b6c5ad")], cap=True)
        # --------------------------- pinecones -----------------------------
        if sp["cones"] and ti < 8 and rng.random() < 0.63:
            tt = rng.uniform(0.26, 0.68)
            pos = at(tt)
            # hang from underside of bough, slightly toward tip
            base = pos + V((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), -0.02))
            dv = V((radial.x * 0.25 + rng.uniform(-0.2, 0.2), radial.y * 0.25 + rng.uniform(-0.2, 0.2), -1.0)).normalized()
            self.pinecone(accents, base, dv, rng.uniform(0.16, 0.25), rng.uniform(0.045, 0.072), rng)

    def pinecone(self, tub, base, direction, length, radius, rng):
        u, v, d = F.frame_from_dir(direction)
        sides = 8
        rings = []
        cols = [srgb("#5e4428"), srgb("#7c5b34"), srgb("#8f6b3e"), srgb("#6d4d2c"), srgb("#4a3220"), srgb("#3a281a"), srgb("#2c1e14")]
        ts = [0.0, 0.10, 0.28, 0.50, 0.72, 0.90, 1.0]
        rs = [0.15, 0.62, 0.96, 1.08, 0.92, 0.58, 0.12]
        phase = rng.uniform(0, 1)
        for j, (t, rk) in enumerate(zip(ts, rs)):
            ring = []
            for k in range(sides):
                a = TAU * k / sides + (0.5 * j % 2) * PI / sides
                # overlapping scales: each second ring offset, scale tips flare out at lower ring edge
                r = radius * rk * (1 + 0.17 * math.sin(k * 2.3 + j * 1.9 + phase))
                p = base + d * (length * t) + (u * math.cos(a) + v * math.sin(a) * 0.92) * r + v * (-0.02 * t)
                # downward droop of scales
                p += d * (0.012 * math.sin(k * 1.7 + j * 1.1 + phase))
                col = vary(cols[j], rng, 0.14)
                ring.append(tub.v(p, col, (k / sides, t)))
            rings.append(ring)
        for j in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                tub.faces.append((rings[j][k], rings[j][k2], rings[j + 1][k2], rings[j + 1][k]))
        # stems/pedicel
        stem0 = base - d * 0.035
        stem1 = base + d * (length * 0.06)
        F.add_tube(tub, [stem0, stem1], [0.018, 0.012], 4, cols=[srgb("#3e2a1b")] * 2, cap=True)

    def lichen_patch(self, tub, c, nrm, radius, col, rng):
        # irregular slightly raised crust disc in tangent plane
        n = Vector(nrm).normalized()
        u, v, _ = F.frame_from_dir(n)
        k = rng.randint(7, 11)
        pts = []
        for i in range(k):
            a = TAU * i / k
            rr = radius * (0.72 + 0.38 * math.sin(i * 2.7 + rng.random()))
            pts.append(c + u * math.cos(a) * rr + v * math.sin(a) * rr * 0.8)
        ctr = tub.v(c + n * radius * 0.18, lerp(col, (1, 1, 1), 0.25), (0.5, 0.5))
        ids = []
        for i, p in enumerate(pts):
            cc = vary(col, rng, 0.12)
            ids.append(tub.v(p + n * radius * 0.05, cc, (0.5 + 0.5 * math.cos(TAU * i / k), 0.5 + 0.5 * math.sin(TAU * i / k))))
        for i in range(k):
            tub.faces.append((ctr, ids[i], ids[(i + 1) % k]))
            # slightly domed underside rim to give thickness when seen edge on
            mid = tub.v((pts[i] + pts[(i + 1) % k]) * 0.5 + n * radius * 0.10, lerp(col, (0.2, 0.22, 0.2), 0.25), (0.5, 0.5))
            tub.faces.append((ctr, mid, ids[(i + 1) % k]))
            tub.faces.append((ctr, ids[i], mid))

    def render(self, exp):
        name = self.sp["name"]
        scene = bpy.context.scene
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        if self.sp["cones"]:
            views = [
                {"name": "hero", "pos": (15.0, -23.0, 8.2), "target": (0.15, 0.0, 7.0), "lens": 45, "samples": 28},
                {"name": "detail", "pos": (5.2, -8.2, 4.6), "target": (0.35, 0.0, 5.4), "lens": 48, "samples": 24},
            ]
            ground = (0.085, 0.13, 0.075)
            sky = (0.32, 0.43, 0.58)
        else:
            views = [
                {"name": "hero", "pos": (12.0, -18.6, 6.4), "target": (0.0, 0.0, 5.7), "lens": 45, "samples": 28},
                {"name": "detail", "pos": (4.4, -7.2, 3.3), "target": (0.0, 0.0, 2.9), "lens": 48, "samples": 24},
            ]
            ground = (0.16, 0.19, 0.14)
            sky = (0.45, 0.53, 0.63)
        B.stage_and_render(name, views, ground_color=ground, sky=sky, sun_color=(1.0, 0.86, 0.70), sun_energy=3.0, exposure=0.35)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = argv[0] if argv else "both"
    do_render = "render" in argv or not argv
    for tag, sp in (("A", SPEC_A), ("B", SPEC_B)):
        if which in (tag, "both"):
            Conifer(sp).build(render=do_render)
