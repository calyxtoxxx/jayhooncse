"""Phase3_CandyGate - authored candy-cane / wafer royal gateway for Candy Kingdom.

Replacement for the legacy gateway at Candy local (-100, 0).  Origin at ground
level in the centre of the passage; the road/passage runs along local X and the
gate is bilaterally symmetric about the X=0 and Z=0 planes, so its two fronts
face +X (outer approach) and -X (city side).  Two tall ribbon-wrapped gate
towers stand at Z = +/-11.5 m; a segmental elliptical arch of individually
modelled voussoirs spans between them (intrados half-span 9.30 m, springing at
z=13.0 m, crown soffit at z=23.55 m).  Guardian sugar-soldier statues on wafer
plinths stand at X=-13, Z=+/-22 m, exactly replacing the old gumball colliders.

Run:  blender.exe -b -P atlas/benchmark/phase3/scripts/candy_wall_gate.py
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import candy_wall_common as C

B = C.B
PI, TAU = math.pi, math.tau
NAME = "Phase3_CandyGate"
ROOT = B.reset(NAME, seed=7330)
M = C.make_materials()
RRAND = __import__("random").Random(7331)

# ---------------------------------------------------------------------------
# Key dimensions
# ---------------------------------------------------------------------------
GZ = 11.5                 # tower centres at (x=0, y=+/-11.5)
SPRING_Z = 13.0           # arch springing height
A_SPAN = 9.30             # intrados half-span along Z
B_RISE = 10.55            # intrados rise (crown soffit = 23.55 m)
RING_D = 1.90             # radial depth of voussoir ring
A_OUT = A_SPAN + RING_D
B_OUT = B_RISE + RING_D
WALL_TOP = 28.36          # top of spandrel / underside of cornice zone
TSEG = 36
T_TOP = 31.20
T_BASE = 2.20
DIAG = [PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75]


def clamp01(t):
    return max(0.0, min(1.0, t))


def tr(z):
    """Gate tower shaft radius at height z."""
    t = clamp01((z - T_BASE) / (T_TOP - T_BASE))
    return 2.09 - 0.23 * t + 0.035 * math.sin(PI * t)


def trad(a, j, z):
    return 1.0 + 0.035 * math.cos(12 * a + 0.4) + 0.012 * math.cos(5 * a + 0.2)


# ===========================================================================
# TOWER BUILDERS
# ===========================================================================
def tband(name, cz, z0, z1, n, mat, extra=0.0):
    prof = [(tr(z0 + (z1 - z0) * j / n) + extra, z0 + (z1 - z0) * j / n) for j in range(n + 1)]
    return B.lathe(name, prof, TSEG, mat, center=(0, cz, 0), radial_fn=trad, smooth=True)


def tw_arch(name, cz, a, z0, w, h, rise, glass, frame, n=5, frame_r=0.052, hood_r=0.085):
    zm = z0 + (h + rise) * 0.5
    r = tr(zm) * trad(a, 0, zm) + 0.03
    nx, ny = math.cos(a), math.sin(a)
    N = (nx, ny, 0.0)
    U = (-ny, nx, 0.0)
    V = (0.0, 0.0, 1.0)
    Ctr = Vector((nx * r, cz + ny * r, z0))
    Nv = Vector(N)
    rev = C.arch_outline(w + 0.24, h + 0.06, rise + 0.12, n, bottom=True)
    B.extrude_poly(name + "_reveal", rev, 0.20, M.cocoa, origin=tuple(Ctr + Nv * 0.085), U=U, V=V, N=N, bevel=0.028)
    C.window_arch(name, tuple(Ctr), U, V, N, w, h, rise, glass, frame, M.cocoa, M, n=n, frame_r=frame_r, hood_r=hood_r,
                  glass_off=0.195, frame_off=0.265, hood_gap=0.14, hood_off=0.255, mullions=True, sill=True,
                  crest=True, jamb=True, sill_mat=M.cream)


def tw_oval(name, cz, a, zc, w, h, glass, frame, n=18, frame_r=0.058):
    r = tr(zc) * trad(a, 0, zc) + 0.03
    nx, ny = math.cos(a), math.sin(a)
    N = (nx, ny, 0.0)
    U = (-ny, nx, 0.0)
    V = (0.0, 0.0, 1.0)
    Ctr = Vector((nx * r, cz + ny * r, zc))
    Nv = Vector(N)
    back = [(math.cos(TAU * k / n) * (w * 0.5 + 0.24), math.sin(TAU * k / n) * (h * 0.5 + 0.24)) for k in range(n)]
    B.extrude_poly(name + "_reveal", back, 0.20, M.cocoa, origin=tuple(Ctr + Nv * 0.08), U=U, V=V, N=N, bevel=0.028)
    C.oval_window(name, tuple(Ctr), U, V, N, w, h, glass, frame, M.cocoa, M, n=n, frame_r=frame_r, hood_gap=0.13,
                  glass_off=0.19, frame_off=0.265, hood_off=0.25, frame_sides=6, hood_sides=6, beads_n=6)


def tower_plinth(tag, cz):
    B.lathe(tag + "_foot", [(0.0, 0.0), (2.42, 0.0), (2.53, 0.14), (2.53, 0.42), (2.40, 0.55), (2.34, 0.60), (0.0, 0.60)], 32, M.cocoa,
            center=(0, cz, 0), radial_fn=lambda a, j, z: 1.0 + 0.012 * math.cos(12 * a), smooth=True)
    B.lathe(tag + "_dado", [(2.36, 0.58), (2.35, 0.90), (2.27, 1.00), (2.25, 1.78), (2.34, 1.90), (2.42, 2.04), (2.39, 2.08)], 32, M.ashlar,
            center=(0, cz, 0), radial_fn=lambda a, j, z: 1.0 + 0.010 * math.cos(12 * a), smooth=True)
    B.lathe(tag + "_cap", [(2.26, 2.04), (2.42, 2.12), (2.50, 2.26), (2.48, 2.44), (2.30, 2.54), (2.10, 2.58), (1.80, 2.52)], 32, M.cocoa,
            center=(0, cz, 0), radial_fn=lambda a, j, z: 1.0 + 0.015 * math.cos(12 * a), smooth=True)
    C.ring_in_plane(tag + "_cane_ring", (0, cz, 2.32), 2.43, 0.070, M.cane, U=(1, 0, 0), V=(0, 1, 0), n=36, sides=6)
    C.ring_in_plane(tag + "_gold_ring", (0, cz, 0.64), 2.42, 0.065, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=32, sides=5)
    for k in range(12):
        a = TAU * k / 12 + PI / 12
        C.bead(tag + f"_pearl{k}", (math.cos(a) * 2.41, cz + math.sin(a) * 2.41, 0.70), 0.10, [M.mintgloss, M.white, M.rosegloss, M.gold][k % 4], (1, 1, 1.05))
    for k, a in enumerate(DIAG):
        ca, sa = math.cos(a), math.sin(a)
        B.box(tag + f"_foot{k}", (ca * 2.27, cz + sa * 2.27, 1.42), (0.48, 0.62, 1.62), M.cocoa, rot=(0, 0, a), bevel=0.075, segments=1)
        B.box(tag + f"_footcap{k}", (ca * 2.27, cz + sa * 2.27, 2.24), (0.62, 0.78, 0.16), M.cream, rot=(0, 0, a), bevel=0.05, segments=1)
        C.bead(tag + f"_footgem{k}", (ca * 2.53, cz + sa * 2.53, 1.46), 0.11, M.gold, (1, 1, 1.3))


def tower_shaft(tag, cz):
    bands = [
        (tag + "_sh_ashlar_a", 2.20, 7.40, 7, M.ashlar, 0.0),
        (tag + "_sh_rose_a", 7.38, 8.52, 3, M.rose, 0.045),
        (tag + "_sh_ashlar_b", 8.50, 13.20, 7, M.ashlar, 0.0),
        (tag + "_sh_mint", 13.18, 14.22, 3, M.mint, 0.045),
        (tag + "_sh_rose_b", 14.20, 18.00, 6, M.rose, 0.0),
        (tag + "_sh_cream", 17.98, 18.92, 3, M.cream, 0.04),
        (tag + "_sh_ashlar_c", 18.90, 25.00, 8, M.ashlar, 0.0),
        (tag + "_sh_rose_c", 24.98, 25.92, 3, M.rose, 0.045),
        (tag + "_sh_cream_top", 25.90, 31.22, 8, M.cream, 0.0),
    ]
    for (nm, z0, z1, n, mat, extra) in bands:
        tband(nm, cz, z0, z1, n, mat, extra)
    # piped ropes at the band joints
    for k, (zz, mat, rr) in enumerate([(7.39, M.cream, 0.062), (8.51, M.gold, 0.055), (13.19, M.cream, 0.062), (14.21, M.gold, 0.055),
                                       (18.0, M.cream, 0.060), (18.91, M.cream, 0.058), (24.99, M.cream, 0.062), (25.91, M.gold, 0.055)]):
        C.ring_in_plane(tag + f"_joint{k}", (0, cz, zz), tr(zz) + 0.085, rr, mat, U=(1, 0, 0), V=(0, 1, 0), n=32, sides=5)


def tower_columns(tag, cz):
    """Four cream-stone colonnettes wrapped in helical peppermint ribbon."""
    zs = [2.30, 4.4, 6.6, 8.8, 10.9, 13.0, 15.2, 17.4, 19.6, 21.8, 24.0, 26.2, 28.4, 30.8]
    for k, a in enumerate(DIAG):
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * (tr(z) + 0.17), cz + sa * (tr(z) + 0.17), z) for z in zs]
        radii = [0.215 - 0.004 * j for j in range(len(zs))]
        B.tube(tag + f"_col{k}", pts, radii, 8, M.marble, smooth=True)
        # turned chocolate base + cream collar
        rb = tr(2.28) + 0.17
        B.lathe(tag + f"_colbase{k}", [(0.0, 0.0), (0.32, 0.02), (0.34, 0.14), (0.27, 0.30), (0.22, 0.40), (0.0, 0.42)], 10, M.cocoa,
                center=(ca * rb, cz + sa * rb, 2.12))
        C.bead(tag + f"_colbasegem{k}", (ca * (rb + 0.30), cz + sa * (rb + 0.30), 2.24), 0.10, M.gold, (1, 1, 1.15))
        # mid collar and gilded capital
        rm = tr(25.45) + 0.17
        B.lathe(tag + f"_colmcollar{k}", [(0.22, 0.0), (0.31, 0.06), (0.31, 0.16), (0.23, 0.22), (0.0, 0.23)], 10, M.cream, center=(ca * rm, cz + sa * rm, 25.35))
        rt = tr(30.85) + 0.17
        B.lathe(tag + f"_colcap{k}", [(0.0, 0.0), (0.21, 0.02), (0.27, 0.14), (0.35, 0.32), (0.26, 0.40), (0.0, 0.42)], 10, M.cream,
                center=(ca * rt, cz + sa * rt, 30.78))
        C.bead(tag + f"_colgold{k}", (ca * rt, cz + sa * rt, 31.25), 0.13, M.gold, (1, 1, 0.8))
        # helical candy-cane ribbon wrapping this colonnette (peppermint texture)
        npt = 82
        hz0, hz1 = 2.62, 30.55
        turns = 15.0
        pts, rads = [], []
        for j in range(npt):
            t = j / (npt - 1)
            z = hz0 + (hz1 - hz0) * t
            ang = a + 2.6 + turns * TAU * t
            rc = tr(z) + 0.17
            cx, cy = ca * rc, cz + sa * rc
            hr = 0.255
            pts.append((cx + math.cos(ang) * hr, cy + math.sin(ang) * hr, z))
            rads.append(0.105 - 0.022 * t)
        B.tube(tag + f"_ribbon{k}", pts, rads, 6, M.cane, smooth=True)


def tower_windows(tag, cz):
    for wi, a in enumerate((0.0, PI * 0.5, PI, PI * 1.5)):
        warm = (wi in (0, 2))
        gl = M.glass if warm else M.glass_dark
        tw_arch(tag + f"_w_low_{wi}", cz, a, 3.48, 0.76, 1.92, 0.55, gl, M.cream, n=5, frame_r=0.050, hood_r=0.080)
        tw_arch(tag + f"_w_mid_{wi}", cz, a, 9.02, 0.84, 1.92, 0.58, gl, M.cream, n=5, frame_r=0.052, hood_r=0.082)
        tw_arch(tag + f"_w_rose_{wi}", cz, a, 14.58, 0.86, 1.62, 0.60, gl, M.cream, n=5, frame_r=0.050, hood_r=0.080)
        tw_arch(tag + f"_w_high_{wi}", cz, a, 19.68, 0.88, 2.55, 0.66, gl, M.cream, n=5, frame_r=0.054, hood_r=0.086)
        tw_oval(tag + f"_w_oval_{wi}", cz, a, 27.88, 0.92, 1.30, gl, M.cream, n=18, frame_r=0.058)


def tower_balcony(tag, cz, zf, rf, rail_h, npost=12, nseg=36):
    rsh = tr(zf) + 0.03
    rr = rf - 0.17
    B.lathe(tag + "_corbel", [(rsh - 0.10, zf - 0.66), (rsh + 0.14, zf - 0.50), (rf - 0.20, zf - 0.30), (rf - 0.03, zf - 0.14), (rf + 0.02, zf - 0.02), (rsh - 0.05, zf - 0.02)], nseg, M.cocoa,
            center=(0, cz, 0), smooth=True)
    B.lathe(tag + "_floor", [(rsh - 0.05, zf - 0.03), (rf - 0.06, zf), (rf + 0.04, zf + 0.08), (rf - 0.02, zf + 0.17), (rsh - 0.05, zf + 0.17)], nseg, M.cream,
            center=(0, cz, 0), smooth=True)
    C.ring_in_plane(tag + "_rail", (0, cz, zf + rail_h), rr, 0.068, M.cocoa, U=(1, 0, 0), V=(0, 1, 0), n=nseg, sides=6)
    C.ring_in_plane(tag + "_pipe", (0, cz, zf + rail_h + 0.07), rr, 0.042, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=nseg, sides=5)
    C.ring_in_plane(tag + "_foot", (0, cz, zf + 0.25), rr, 0.048, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=nseg, sides=5)
    for k in range(npost):
        a = TAU * k / npost + PI / npost
        x, y = math.cos(a) * rr, cz + math.sin(a) * rr
        B.tube(tag + f"_post{k}", [(x, y, zf + 0.17), (x, y, zf + rail_h)], 0.055, 6, M.cream if k % 2 else M.cocoa, smooth=False)
        C.bead(tag + f"_pmid{k}", (x, y, zf + 0.17 + rail_h * 0.48), 0.105, M.mint if k % 2 else M.rose, (1, 1, 0.85))
        C.bead(tag + f"_pfin{k}", (x, y, zf + rail_h + 0.13), 0.10, M.gold, (1, 1, 1.05))
    nd = 12
    for k in range(nd):
        a = TAU * k / nd
        B.box(tag + f"_dent{k}", (math.cos(a) * (rsh + 0.02), cz + math.sin(a) * (rsh + 0.02), zf - 0.54), (0.40, 0.32, 0.32), M.cocoa, rot=(0, 0, a), bevel=0.0)


def tower_crown(tag, cz, phase):
    B.lathe(tag + "_crown_collar", [(1.82, 30.92), (2.04, 31.04), (2.26, 31.24), (2.24, 31.48), (2.02, 31.62)], 36, M.cream,
            center=(0, cz, 0), radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(12 * a) + 0.012 * math.cos(5 * a), smooth=True)
    for k in range(12):
        a = TAU * k / 12
        B.box(tag + f"_crowncorbel{k}", (math.cos(a) * 2.16, cz + math.sin(a) * 2.16, 31.38), (0.58, 0.36, 0.28), M.cocoa, rot=(0, 0, a), bevel=0.0)
        C.bead(tag + f"_crowndrop{k}", (math.cos(a) * 2.40, cz + math.sin(a) * 2.40, 31.60), 0.105, M.mintgloss if k % 2 else M.white, (0.9, 0.9, 1.25))
    B.lathe(tag + "_crown_eave", [(1.84, 31.52), (2.34, 31.70), (2.90, 32.00), (3.22, 32.40), (3.30, 32.80), (3.16, 33.08), (2.82, 33.22), (2.42, 33.20), (2.02, 33.06)], 40, M.mint,
            center=(0, cz, 0), radial_fn=lambda a, j, z: 1.0 + 0.055 * math.cos(12 * a + 0.3) + 0.014 * math.cos(5 * a), smooth=True)
    C.ring_in_plane(tag + "_eave_cane", (0, cz, 32.73), 3.255, 0.085, M.cane, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
    C.ring_in_plane(tag + "_eave_pipe", (0, cz, 33.18), 2.94, 0.078, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
    for k in range(12):
        a = TAU * k / 12 + TAU / 24
        C.bead(tag + f"_eave_gum{k}", (math.cos(a) * 3.05, cz + math.sin(a) * 3.05, 33.13), 0.15, [M.white, M.gold, M.rosegloss, M.mintgloss][k % 4], (1, 1, 1.08))

    # --- three-tier onion-meringue crown ---
    tiers = [
        (tag + "_crown_t1", M.rose, 0.085, 8, 1.10, phase + 0.0, [(1.95, 32.92), (2.48, 33.08), (2.86, 33.32), (3.00, 33.62), (2.88, 33.98), (2.54, 34.40), (2.10, 34.85), (1.68, 35.30), (1.28, 35.75), (0.93, 36.18), (0.60, 36.58), (0.30, 36.90), (0.0, 37.10)],
         [(M.cream, 0.9), (M.mint, 4.0)], 12),
        (tag + "_crown_t2", M.cream, 0.092, 8, 1.08, phase + 0.5, [(0.86, 36.32), (1.56, 36.46), (1.98, 36.66), (2.12, 36.95), (2.02, 37.30), (1.74, 37.72), (1.38, 38.16), (1.00, 38.62), (0.66, 39.05), (0.36, 39.44), (0.14, 39.72), (0.0, 39.88)],
         [(M.rose, 0.7), (M.mint, 3.7)], 10),
        (tag + "_crown_t3", M.rose, 0.095, 8, 1.05, phase + 1.0, [(0.46, 39.22), (1.02, 39.36), (1.40, 39.56), (1.50, 39.82), (1.40, 40.12), (1.14, 40.48), (0.84, 40.86), (0.54, 41.22), (0.28, 41.56), (0.10, 41.82), (0.0, 42.0)],
         [(M.cream, 0.4), (M.mint, 3.4)], 8),
    ]
    for (nm, mat, amp, lobes, swirl, ph, prof, ropes, nbeads) in tiers:
        zb = prof[0][1] + 0.12
        zt = prof[-1][1]

        def rf(a, j, z, zb=zb, zt=zt, lobes=lobes, swirl=swirl, ph=ph, amp=amp):
            t = clamp01((z - zb) / (zt - zb))
            return 1.0 + amp * (1.0 - t) ** 0.85 * math.cos(lobes * (a - swirl * t) + ph) + 0.018 * math.cos(3 * a + 2.0 * t)

        B.lathe(nm, prof, 36, mat, center=(0, cz, 0), radial_fn=rf, smooth=True)

        def base_r(z, prof=prof):
            for j in range(len(prof) - 1):
                (r0, z0), (r1, z1) = prof[j], prof[j + 1]
                if z0 <= z <= z1 and z1 > z0:
                    return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
            return prof[-1][0]

        for ri, (rmat, phs) in enumerate(ropes):
            pts, rads = [], []
            npt = 28
            for k in range(npt):
                t = 0.12 + 0.74 * k / (npt - 1)
                z = zb + (zt - zb) * t
                a = phs + t * TAU * 0.86
                rr = base_r(z) * rf(a, 0, z) + 0.018
                pts.append((math.cos(a) * rr, cz + math.sin(a) * rr, z + 0.015))
                rads.append(0.088 - 0.030 * t)
            B.tube(f"{nm}_rope_{ri}", pts, rads, 6, rmat, smooth=True)
        rmax, zrim = max(prof, key=lambda p: p[0])
        C.ring_in_plane(nm + "_rim", (0, cz, zrim + 0.015), rmax * 1.01, 0.072, M.cream if mat is not M.cream else M.rose, U=(1, 0, 0), V=(0, 1, 0), n=32, sides=5)
        for k in range(nbeads):
            a = TAU * k / nbeads + 0.2
            C.bead(f"{nm}_bead_{k}", (math.cos(a) * (rmax * 1.015 + 0.045), cz + math.sin(a) * (rmax * 1.015 + 0.045), zrim + 0.04), 0.118,
                   [M.gold, M.white, M.mintgloss, M.rosegloss][(k + len(nm)) % 4], (1, 1, 1.05))


def tower_lanterns(tag, cz):
    for i, a in enumerate((0.0, PI)):
        rr = tr(9.95) * trad(a, 0, 9.95) + 0.04
        C.lantern_bracket(f"{tag}_lantern_{i}", (math.cos(a) * rr, cz + math.sin(a) * rr, 10.05), (math.cos(a), math.sin(a)), M, s=0.82, drop=0.25, frame=M.gold)


def build_tower(cz, tag, phase):
    tower_plinth(tag, cz)
    tower_shaft(tag, cz)
    tower_columns(tag, cz)
    tower_windows(tag, cz)
    tower_balcony(tag + "_bal_low", cz, 12.22, 2.88, 1.05, npost=12, nseg=36)
    tower_balcony(tag + "_bal_high", cz, 24.42, 2.58, 0.92, npost=12, nseg=36)
    tower_crown(tag, cz, phase)
    tower_lanterns(tag, cz)
    C.weathervane(tag + "_vane", (0, cz, 41.88), 3.35, M, s=1.10, arrow_axis=(0.0, 1.0, 0.0), lollipop_r=0.66, lollipop_N=(1.0, 0.0, 0.0))


# ===========================================================================
# BUILD: TOWERS
# ===========================================================================
B.set_collection("01_Gate_Towers")
build_tower(+GZ, "tower_south", 0.0)
build_tower(-GZ, "tower_north", 0.35)


# ===========================================================================
# ARCH: SPANDREL WALL, VOUSSOIRS, KEYSTONE, CREST, TITLE PLAQUE
# ===========================================================================
B.set_collection("02_Arch_Spandrel")
NE = 26
extrados = [(A_OUT * math.cos(PI - PI * k / NE), SPRING_Z + B_OUT * math.sin(PI - PI * k / NE)) for k in range(NE + 1)]
sp_poly = [(-11.60, SPRING_Z)] + extrados + [(11.60, SPRING_Z), (11.60, WALL_TOP), (-11.60, WALL_TOP)]
B.extrude_poly("spandrel_wall", sp_poly, 2.50, M.ashlar, origin=(0, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.0)

B.set_collection("03_Voussoirs")
NV = 25
VMATS = [M.cream, M.rose, M.marble, M.mint, M.wafer, M.rose, M.cream, M.marble]


def ell(th, extra=0.0):
    return ((A_SPAN + extra) * math.cos(th), SPRING_Z + (B_RISE + extra) * math.sin(th))


for j in range(NV):
    if j == NV // 2:
        continue  # keystone handled below
    t0, t1 = PI * j / NV, PI * (j + 1) / NV
    poly = [ell(t0), ell(t1), ell(t1, RING_D), ell(t0, RING_D)]
    mat = VMATS[j % len(VMATS)]
    B.extrude_poly(f"voussoir_{j:02d}", poly, 2.98, mat, origin=(0, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.058, segments=1)

# keystone (projecting chocolate wedge)
KEY = [(-0.32, 23.46), (0.32, 23.46), (0.62, 24.35), (0.86, 26.10), (0.55, 26.36), (0.0, 26.54), (-0.55, 26.36), (-0.86, 26.10), (-0.62, 24.35)]
B.extrude_poly("keystone", KEY, 3.34, M.cocoa, origin=(0, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.075, segments=1)

# icing piping along intrados and extrados on both faces
B.set_collection("04_Arch_Icing")
for sx in (1, -1):
    pts = [(sx * 1.525, (A_SPAN - 0.085) * math.cos(PI * k / 30), SPRING_Z + (B_RISE - 0.085) * math.sin(PI * k / 30)) for k in range(31)]
    B.tube(f"arch_intrados_pipe_{sx}", pts, 0.095, 6, M.cream, smooth=True)
    pts = [(sx * 1.535, (A_SPAN - 0.24) * math.cos(PI * k / 26), SPRING_Z + (B_RISE - 0.24) * math.sin(PI * k / 26)) for k in range(27)]
    B.tube(f"arch_rose_pipe_{sx}", pts, 0.062, 5, M.rose, smooth=True)
    pts = [(sx * 1.425, (A_OUT + 0.03) * math.cos(PI * k / 26), SPRING_Z + (B_OUT + 0.03) * math.sin(PI * k / 26)) for k in range(27)]
    B.tube(f"arch_extrados_pipe_{sx}", pts, 0.085, 5, M.cream, smooth=True)
    # gilded / pearl bosses on every voussoir joint
    for j in range(NV + 1):
        th = PI * j / NV
        if abs(th - PI * 0.5) < 1e-6:
            continue  # hidden by the keystone
        C.bead(f"arch_boss_{sx}_{j}", (sx * 1.505, (A_SPAN + RING_D * 0.5) * math.cos(th), SPRING_Z + (B_RISE + RING_D * 0.5) * math.sin(th)), 0.108,
               M.gold if j % 2 else M.white, (1, 1, 1.12))
# gilded ribs on the arch soffit (coffered pulled-sugar ceiling)
for xo in (-0.78, 0.0, 0.78):
    pts = [(xo, (A_SPAN - 0.03) * math.cos(PI * k / 24), SPRING_Z + (B_RISE - 0.03) * math.sin(PI * k / 24)) for k in range(25)]
    B.tube(f"arch_soffit_rib_{xo}", pts, 0.070, 5, M.gold if xo == 0.0 else M.cream, smooth=True)
# springer corbels where the arch lands against the tower shafts
for sz in (1, -1):
    B.box(f"springer_block_{sz}", (0, sz * 9.38, SPRING_Z - 0.05), (3.38, 1.02, 1.10), M.cocoa, bevel=0.095, segments=1)
    B.box(f"springer_cream_{sz}", (0, sz * 9.38, SPRING_Z - 0.68), (3.52, 1.14, 0.20), M.cream, bevel=0.055, segments=1)
    for sx in (1, -1):
        C.bead(f"springer_gem_{sz}_{sx}", (sx * 1.70, sz * 9.05, SPRING_Z - 0.05), 0.15, M.gold, (0.5, 1, 1.3))
        C.bead(f"springer_pearl_{sz}_{sx}", (sx * 1.70, sz * 9.72, SPRING_Z - 0.05), 0.115, M.white, (0.5, 1, 1.0))

# keystone crest: pulled-sugar medallion + gold crown + cherry tips on both faces
B.set_collection("05_Keystone_Crest")
for sx in (1, -1):
    C.lollipop(f"crest_medallion_{sx}", (sx * 1.72, 0.0, 24.98), 0.56, 0.13, (sx, 0, 0), M, disc_mat=M.gold, swirl_mat=M.cherry, rim_mat=M.white,
               seg=22, turns=1.45, npt=20, swirl_sides=5, beadring=False, ring_n=20, ring_sides=5)
    crown_poly = [(-0.46, 0.0), (0.46, 0.0), (0.46, 0.16), (0.36, 0.56), (0.21, 0.26), (0.0, 0.66), (-0.21, 0.26), (-0.36, 0.56), (-0.46, 0.16)]
    cxo, czo = sx * 1.70, 25.69
    B.extrude_poly(f"crest_crown_{sx}", crown_poly, 0.16, M.gold, origin=(cxo, 0, czo), U=(0, sx, 0), V=(0, 0, 1), N=(sx, 0, 0), bevel=0.035, segments=1)
    for (cu, cv, rr) in ((-0.36, 0.60, 0.075), (0.0, 0.70, 0.085), (0.36, 0.60, 0.075)):
        C.bead(f"crest_crown_gem_{sx}_{cu}", (sx * 1.805, sx * cu, czo + cv), rr, M.cherry, (0.7, 1, 1.15))
    C.bead(f"crest_crown_bandgem_{sx}", (sx * 1.80, 0.0, czo + 0.10), 0.10, M.cherry, (0.6, 1, 1))

# title plaque with raised gold "CANDY" lettering on both faces
B.set_collection("06_Title_Plaque")
text_ok = True
for sx in (1, -1):
    B.box(f"title_plaque_{sx}", (sx * 1.33, 0, 27.20), (0.16, 4.70, 1.50), M.rose, bevel=0.08, segments=1)
    border = [(sx * 1.43, -2.08, 26.64), (sx * 1.43, 2.08, 26.64), (sx * 1.43, 2.08, 27.76), (sx * 1.43, -2.08, 27.76), (sx * 1.43, -2.08, 26.64)]
    B.tube(f"title_border_{sx}", border, 0.052, 5, M.cream, smooth=True)
    for yy in (-2.08, 2.08):
        for zz in (26.64, 27.76):
            C.bead(f"title_corner_{sx}_{yy}_{zz}", (sx * 1.46, yy, zz), 0.095, M.gold, (0.7, 1, 1))
    try:
        # flat-extruded (un-bevelled) glyphs keep the gold lettering crisp at ~10x fewer triangles
        B.text_mesh(f"title_CANDY_{sx}", "CANDY", (sx * 1.432, 0.0, 27.155), (PI / 2, 0, sx * PI / 2), 0.92, M.gold, font_path=C.FONT, extrude=0.065, bevel=0.0)
    except Exception as exc:  # pragma: no cover - font fallback
        text_ok = False
        print("TEXT FALLBACK", exc, flush=True)

# ===========================================================================
# CORNICE, PARAPET, MERLONS, BALUSTRADES
# ===========================================================================
B.set_collection("07_Arch_Cornice")
B.box("arch_cornice_choco", (0, 0, 28.47), (3.12, 23.15, 0.36), M.cocoa, bevel=0.07, segments=1)
B.box("arch_cornice_cream", (0, 0, 28.82), (3.52, 23.45, 0.34), M.cream, bevel=0.10, segments=1)
B.box("arch_cornice_rose", (0, 0, 29.07), (3.36, 23.25, 0.16), M.rose, bevel=0.055, segments=1)
for sx in (1, -1):
    B.tube(f"arch_cornice_pipe_{sx}", [(sx * 1.775, -11.55, 28.82), (sx * 1.79, -5.8, 28.82), (sx * 1.795, 0.0, 28.82), (sx * 1.79, 5.8, 28.82), (sx * 1.775, 11.55, 28.82)], 0.085, 6, M.cream, smooth=True)
    for k in range(25):
        yk = -11.05 + k * 22.10 / 24
        C.bead(f"arch_cornice_pearl_{sx}_{k}", (sx * 1.68, yk, 29.19), 0.105, [M.white, M.gold, M.mintgloss, M.rosegloss][k % 4], (1, 1, 1.05))
    # scrolled corbels along the cornice
    for k in range(15):
        yk = -10.15 + k * 20.30 / 14
        pts = [(sx * 1.26, yk, 28.32), (sx * 1.50, yk, 28.25), (sx * 1.68, yk, 28.08), (sx * 1.60, yk, 27.98), (sx * 1.53, yk, 28.05)]
        B.tube(f"arch_corbel_{sx}_{k}", pts, [0.085, 0.075, 0.060, 0.050, 0.036], 5, M.cocoa, smooth=True)
        C.bead(f"arch_corbel_tip_{sx}_{k}", (sx * 1.66, yk, 27.92), 0.075, M.gold if k % 2 else M.cherry)

B.set_collection("08_Parapet_Merlons")
B.box("parapet_band", (0, 0, 29.76), (2.20, 22.9, 1.12), M.marble, bevel=0.06, segments=1)
for sx in (1, -1):
    B.tube(f"parapet_pipe_{sx}", [(sx * 1.125, -11.3, 30.16), (sx * 1.13, -5.6, 30.16), (sx * 1.13, 0.0, 30.16), (sx * 1.13, 5.6, 30.16), (sx * 1.125, 11.3, 30.16)], 0.058, 5, M.cream, smooth=True)
PARA_Z0 = 30.34
MZ = [3.46 * (i - 3) for i in range(7)]
MW = [1.55, 1.55, 1.55, 1.92, 1.55, 1.55, 1.55]
MH = [2.35, 2.35, 2.35, 2.98, 2.35, 2.35, 2.35]
for i, mz in enumerate(MZ):
    mw, mh = MW[i], MH[i]
    central = (i == 3)
    body_mat = M.marble if central else (M.marble if i % 2 == 0 else M.wafer)
    zc = PARA_Z0 + mh * 0.5
    top = PARA_Z0 + mh
    B.box(f"parapet_merlon_{i}", (0, mz, zc), (2.0, mw, mh), body_mat, bevel=0.075, segments=1)
    B.box(f"merlon_cap_cocoa_{i}", (0, mz, top + 0.08), (2.22, mw + 0.20, 0.16), M.cocoa, bevel=0.05, segments=1)
    B.box(f"merlon_cap_glaze_{i}", (0, mz, top + 0.21), (2.30, mw + 0.27, 0.12), M.rosegloss if i % 2 else M.mintgloss, bevel=0.05, segments=1)
    B.box(f"merlon_cap_cream_{i}", (0, mz, top + 0.30), (2.06, mw + 0.06, 0.09), M.cream, bevel=0.04, segments=1)
    topc = top + 0.345
    C.dollop(f"merlon_finial_{i}", (0, mz, topc), 0.72 if central else 0.58, [M.rose, M.mint, M.rose, M.cream, M.rose, M.mint, M.rose][i], seed=i * 1.4, seg=12)
    hfin = (0.72 if central else 0.58) * 0.80
    C.bead(f"merlon_finial_collar_{i}", (0, mz, topc + hfin + 0.02), 0.13 if central else 0.105, M.gold, (1, 1, 0.72))
    C.bead(f"merlon_finial_cherry_{i}", (0, mz, topc + hfin + (0.23 if central else 0.185)), 0.155 if central else 0.125, M.cherry, (1, 1, 1))
    for sx in (1, -1):
        zc2 = PARA_Z0 + mh * 0.53
        B.box(f"merlon_frame_{i}_{sx}", (sx * 1.01, mz, zc2), (0.14, mw * 0.72, mh * 0.60), M.cocoa, bevel=0.055, segments=1)
        B.box(f"merlon_medal_{i}_{sx}", (sx * 1.075, mz, zc2), (0.075, mw * 0.46, mh * 0.38), [M.rose, M.mint, M.cream][i % 3], bevel=0.06, segments=1)
        C.bead(f"merlon_gem_{i}_{sx}", (sx * 1.12, mz, zc2), 0.11, M.gold, (0.55, 1.0, 1.2))
        C.bead(f"merlon_capgem_{i}_{sx}", (sx * 1.04, mz, top + 0.075), 0.085, M.gold if (i + sx) % 2 else M.white)

# meringue balustrades in the six crenels
for i in range(6):
    gc = 0.5 * (MZ[i] + MZ[i + 1])
    gap = (MZ[i + 1] - MZ[i]) - 0.5 * (MW[i] + MW[i + 1]) - 0.10
    B.box(f"crenel_base_{i}", (0, gc, PARA_Z0 + 0.08), (1.52, gap, 0.12), M.cream, bevel=0.04, segments=1)
    B.box(f"crenel_rail_{i}", (0, gc, PARA_Z0 + 0.86), (1.64, gap + 0.02, 0.12), M.cocoa, bevel=0.045, segments=1)
    for sx in (1, -1):
        B.tube(f"crenel_pipe_{i}_{sx}", [(sx * 0.83, gc - gap * 0.5 + 0.06, PARA_Z0 + 0.935), (sx * 0.83, gc, PARA_Z0 + 0.935), (sx * 0.83, gc + gap * 0.5 - 0.06, PARA_Z0 + 0.935)], 0.045, 5, M.cream, smooth=True)
        for k, dy in enumerate((-gap * 0.27, gap * 0.27)):
            C.kiss(f"crenel_kiss_{i}_{sx}_{k}", (sx * 0.40, gc + dy, PARA_Z0 + 0.145), 0.48, [M.mint, M.rose, M.cream][(i + k) % 3], seed=i + k * 1.3, seg=8)
        for dy in (-gap * 0.5 + 0.02, gap * 0.5 - 0.02):
            C.bead(f"crenel_fin_{i}_{sx}_{dy}", (sx * 0.76, gc + dy, PARA_Z0 + 0.985), 0.075, M.gold, (1, 1, 1.1))

# ===========================================================================
# HERRALDIC BANNERS, ARCH LANTERNS
# ===========================================================================
B.set_collection("09_Banners")


def banner(name, sx, zc, top_z, width, length, main_mat, accent_mat, M):
    x0 = sx * 1.405
    nx, ny = 5, 10

    def pos(u, v, layer=0.0):
        zb = top_z - length - 0.34 * (1.0 - abs(2.0 * u - 1.0))
        z = top_z + (zb - top_z) * v
        x = x0 + sx * (0.060 * math.sin(TAU * 1.05 * v + 1.7 * u + 0.5) + 0.045 * v * v) + layer * 0.022
        y = zc + (u - 0.5) * width * (1.0 - 0.06 * v)
        return (x, y, z)

    verts, faces = [], []
    for layer in (-1, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                verts.append(pos(i / nx, j / ny, layer))
    per = (nx + 1) * (ny + 1)
    for li in range(2):
        off = li * per
        for j in range(ny):
            for i in range(nx):
                a = off + j * (nx + 1) + i
                b = a + 1
                c = b + (nx + 1)
                d = a + (nx + 1)
                faces.append((a, b, c, d) if li == 0 else (a, d, c, b))
    # edge stitching between the two cloth layers
    for j in range(ny):
        for i in (0, nx):
            a = j * (nx + 1) + i
            b = (j + 1) * (nx + 1) + i
            faces.append((a, b, b + per, a + per))
    for i in range(nx):
        a = i
        b = i + 1
        faces.append((a, b, b + per, a + per))
        a = ny * (nx + 1) + i
        b = a + 1
        faces.append((a, a + per, b + per, b))
    B.mesh_obj(name + "_cloth", verts, faces, main_mat, smooth=True)
    # gold rod + finials
    B.tube(name + "_rod", [(x0 + sx * 0.015, zc - width * 0.5 - 0.20, top_z + 0.02), (x0 + sx * 0.015, zc, top_z + 0.02), (x0 + sx * 0.015, zc + width * 0.5 + 0.20, top_z + 0.02)], 0.062, 6, M.gold, smooth=True)
    for dy in (-width * 0.5 - 0.22, width * 0.5 + 0.22):
        C.bead(f"{name}_rodend_{dy}", (x0 + sx * 0.015, zc + dy, top_z + 0.02), 0.095, M.gold, (1, 1, 1.1))
    # gold edge trim
    for u in (0.015, 0.985):
        pts = [pos(u, j / 8.0, 0.0) for j in range(9)]
        pts = [(p[0] + sx * 0.032, p[1], p[2]) for p in pts]
        B.tube(f"{name}_sidetrim_{u}", pts, 0.036, 5, accent_mat, smooth=True)
    pts = [pos(i / 8.0, 1.0, 0.0) for i in range(9)]
    pts = [(p[0] + sx * 0.032, p[1], p[2]) for p in pts]
    B.tube(name + "_bottomtrim", pts, 0.038, 5, accent_mat, smooth=True)
    # central gold star emblem (both sides) + acorn finials at the lower corners
    ex = x0 + sx * 0.145
    C.bead(name + "_emblem", (ex, zc, top_z - 1.55), 0.25, M.gold, (0.32, 1.0, 1.0))
    C.bead(name + "_emblem_gem", (ex + sx * 0.04, zc, top_z - 1.55), 0.12, M.cherry, (0.5, 1.0, 1.0))
    for dy, dz in ((-0.50, 0.34), (0.0, 0.62), (0.50, 0.34)):
        C.bead(f"{name}_star_{dy}", (x0 + sx * 0.115, zc + dy, top_z - 1.55 + dz), 0.070, M.gold, (0.45, 1.0, 1.0))
    for u in (0.02, 0.98):
        p = pos(u, 1.0, 0.0)
        B.tube(f"{name}_tassel_{u}", [(p[0] + sx * 0.03, p[1], p[2]), (p[0] + sx * 0.06, p[1], p[2] - 0.26)], 0.030, 5, M.gold, smooth=True)
        C.bead(f"{name}_tasselbead_{u}", (p[0] + sx * 0.07, p[1], p[2] - 0.32), 0.085, M.gold, (1, 1, 1.35))


for sx in (1, -1):
    banner(f"banner_rose_{sx}", sx, 6.08, 29.0, 1.42, 3.50, M.rose, M.gold, M)
    banner(f"banner_mint_{sx}", sx, -6.08, 29.0, 1.42, 3.50, M.mint, M.gold, M)

B.set_collection("10_Arch_Lanterns")
for sx in (1, -1):
    for i, yl in enumerate((-8.0, -4.45, 4.45, 8.0)):
        B.tube(f"arch_lantern_chain_{sx}_{i}", [(sx * 1.86, yl, 28.30), (sx * 1.86, yl, 28.02)], 0.026, 5, M.gold, smooth=True)
        C.lantern(f"arch_lantern_{sx}_{i}", (sx * 1.86, yl, 28.02), 0.95, M, frame=M.gold)

# ===========================================================================
# GUARDIANS: SUGAR-SOLDIER STATUES ON WAFER PLINTHS AT X=-13, Z=+/-22
# ===========================================================================
B.set_collection("11_Guardians")


def guardian(tag, gx, gz, os, coat, hat, plume):
    """Sugar-plum soldier facing -X (toward the city / approaching traffic)."""
    # ---- stepped dodecagonal wafer plinth ----
    B.lathe(tag + "_plinth_foot", [(0.0, 0.0), (1.96, 0.0), (2.04, 0.12), (2.04, 0.38), (1.88, 0.52), (1.84, 0.58)], 12, M.cocoa, center=(gx, gz, 0),
            radial_fn=lambda a, j, z: 1.0 + 0.015 * math.cos(6 * a), smooth=True)
    B.lathe(tag + "_plinth_dado", [(1.80, 0.56), (1.78, 1.25), (1.66, 1.38)], 12, M.ashlar, center=(gx, gz, 0), smooth=True)
    B.lathe(tag + "_plinth_cap", [(1.68, 1.36), (1.86, 1.48), (1.92, 1.64), (1.88, 1.84), (1.74, 1.98), (1.50, 2.04), (0.0, 2.04)], 12, M.cocoa, center=(gx, gz, 0), smooth=True)
    C.ring_in_plane(tag + "_plinth_band", (gx, gz, 1.66), 1.905, 0.075, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=16, sides=6)
    C.ring_in_plane(tag + "_plinth_band2", (gx, gz, 1.50), 1.855, 0.045, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=16, sides=5)
    for k in range(8):
        a = TAU * k / 8 + PI / 8
        C.bead(tag + f"_plinth_pearl{k}", (gx + math.cos(a) * 1.885, gz + math.sin(a) * 1.885, 1.70), 0.085, [M.mintgloss, M.white, M.rosegloss, M.gold][k % 4], (1, 1, 1.05))

    # ---- boots, stockings, flared coat skirt ----
    for sg in (-1, 1):
        B.box(tag + f"_boot{sg}", (gx - 0.18, gz + sg * 0.34, 2.27), (0.86, 0.42, 0.44), M.cocoa, bevel=0.14, segments=1)
        C.bead(tag + f"_toecap{sg}", (gx - 0.58, gz + sg * 0.34, 2.27), 0.17, M.gold, (1.0, 1.05, 0.95))
        B.lathe(tag + f"_leg{sg}", [(0.0, 2.44), (0.20, 2.45), (0.21, 2.62), (0.18, 2.86), (0.0, 2.88)], 10, M.cream, center=(gx - 0.06, gz + sg * 0.34, 0))
    B.lathe(tag + "_skirt", [(0.0, 2.70), (0.62, 2.72), (0.80, 2.84), (0.87, 3.05), (0.82, 3.40), (0.72, 3.72), (0.70, 3.82)], 14, coat, center=(gx, gz, 0),
            radial_fn=lambda a, j, z: 1.0 + 0.032 * math.cos(8 * a + 0.4), smooth=True)
    C.ring_in_plane(tag + "_hem_gold", (gx, gz, 3.02), 0.862, 0.055, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=18, sides=5)
    C.ring_in_plane(tag + "_hem_cream", (gx, gz, 2.84), 0.787, 0.060, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=18, sides=5)
    # front placket, gold buttons, frogged braid
    B.box(tag + "_placket", (gx - 0.795, gz, 3.32), (0.075, 0.22, 0.62), M.cream, bevel=0.03, segments=1)
    for zz in (3.12, 3.32, 3.52):
        C.bead(tag + f"_button{zz}", (gx - 0.845, gz, zz), 0.072, M.gold, (0.6, 1, 1))
    for sg in (-1, 1):
        pts = [(gx - 0.78, gz + sg * 0.10, 3.58), (gx - 0.72, gz + sg * 0.36, 3.54), (gx - 0.56, gz + sg * 0.62, 3.44)]
        B.tube(tag + f"_frog{sg}", pts, 0.042, 5, M.gold, smooth=True)
    # belt
    B.lathe(tag + "_belt", [(0.70, 3.70), (0.80, 3.76), (0.80, 3.92), (0.70, 3.98)], 14, M.cocoa, center=(gx, gz, 0), smooth=True)
    C.bead(tag + "_buckle", (gx - 0.79, gz, 3.84), 0.14, M.gold, (0.42, 1.25, 1.0))

    # ---- torso / coat ----
    B.lathe(tag + "_torso", [(0.70, 3.82), (0.745, 3.96), (0.775, 4.20), (0.72, 4.44), (0.58, 4.62), (0.36, 4.74), (0.0, 4.77)], 14, coat, center=(gx, gz, 0), smooth=True)
    C.ring_in_plane(tag + "_collar", (gx, gz, 4.63), 0.56, 0.075, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=16, sides=5)
    for bi, zz in enumerate((4.48, 4.24)):
        pts = [(gx - 0.62, gz - 0.44, zz + 0.05), (gx - 0.73, gz - 0.20, zz - 0.03), (gx - 0.775, gz, zz - 0.06), (gx - 0.73, gz + 0.20, zz - 0.03), (gx - 0.62, gz + 0.44, zz + 0.05)]
        B.tube(tag + f"_braid{bi}", pts, 0.040, 5, M.gold if bi == 0 else M.cream, smooth=True)
        for yy in (-0.44, 0.44):
            C.bead(tag + f"_braidbead{bi}_{yy}", (gx - 0.64, gz + yy, zz + 0.05), 0.062, M.gold)

    # ---- epaulettes ----
    for sg in (-1, 1):
        C.bead(tag + f"_epaulette{sg}", (gx + 0.01, gz + sg * 0.68, 4.62), 0.24, M.gold if sg == os else M.cream, (1.0, 0.90, 0.52))
        for d in (-0.16, 0.0, 0.16):
            C.bead(tag + f"_epaulette_fringe{sg}_{d}", (gx - 0.02, gz + sg * 0.72 + d * 0.6, 4.47 - 0.025 * (d == 0)), 0.062, M.gold)

    # ---- outer arm gripping the candy-cane halberd ----
    ys = gz + os * 0.95
    sh = (gx, gz + os * 0.72, 4.54)
    B.tube(tag + "_arm_spear", [sh, (gx + 0.05, gz + os * 0.98, 4.20), (gx - 0.22, ys, 4.12), (gx - 0.44, ys, 4.13)], [0.17, 0.16, 0.145, 0.13], 7, M.cream, smooth=True)
    C.ring_in_plane(tag + "_cuff_spear", (gx - 0.32, ys, 4.125), 0.145, 0.045, M.gold, U=(0, 1, 0), V=(0, 0, 1), n=12, sides=5)
    C.bead(tag + "_hand_spear", (gx - 0.50, ys, 4.13), 0.185, M.cream, (1.05, 0.95, 0.95))
    sx0 = gx - 0.50
    cane_pts = [(sx0, ys, 2.08), (sx0, ys, 3.4), (sx0, ys, 4.8), (sx0, ys, 6.42)]
    cane_rad = [0.105, 0.105, 0.10, 0.10]
    for k in range(1, 9):
        ang = 1.15 * PI * k / 8
        cane_pts.append((sx0 - 0.30 + 0.30 * math.cos(ang), ys, 6.72 + 0.30 * math.sin(ang)))
        cane_rad.append(0.10 - 0.012 * k / 8)
    B.tube(tag + "_candy_cane_halberd", cane_pts, cane_rad, 7, M.cane, smooth=True)
    C.bead(tag + "_cane_ferrule_low", (sx0, ys, 2.20), 0.15, M.gold, (1, 1, 0.55))
    C.bead(tag + "_cane_ferrule_mid", (sx0, ys, 6.42), 0.145, M.gold, (1, 1, 0.50))
    C.bead(tag + "_cane_hook_tip", (cane_pts[-1][0], ys, cane_pts[-1][2]), 0.105, M.gold, (1, 1, 1.1))

    # ---- inner arm bearing the peppermint shield ----
    yi = gz - os * 0.70
    B.tube(tag + "_arm_shield", [(gx, gz - os * 0.72, 4.54), (gx - 0.26, gz - os * 0.90, 4.24), (gx - 0.55, gz - os * 0.68, 3.99), (gx - 0.66, gz - os * 0.56, 3.95)], [0.17, 0.16, 0.145, 0.13], 7, M.cream, smooth=True)
    C.bead(tag + "_hand_shield", (gx - 0.67, gz - os * 0.53, 3.95), 0.18, M.cream, (1, 1, 0.95))
    Nsh = Vector((-0.94, 0.0, -os * 0.34)).normalized()
    C.lollipop(tag + "_shield", (gx - 0.82, gz - os * 0.50, 3.92), 0.62, 0.13, tuple(Nsh), M, disc_mat=M.cream, swirl_mat=M.rosegloss, rim_mat=M.gold,
               seg=20, turns=1.65, npt=20, swirl_sides=5, beadring=False, ring_n=18, ring_sides=5)
    C.bead(tag + "_shield_boss", (gx - 0.82 + Nsh.x * 0.13, gz - os * 0.50, 3.92 + Nsh.z * 0.13), 0.125, M.gold, (0.6, 1, 1))

    # ---- meringue head, eyes, cherry nose, cheeks, curled chocolate moustache ----
    hx = gx - 0.03
    C.bead(tag + "_head", (hx, gz, 5.08), 0.50, M.cream, (1.06, 1.0, 1.05), seg=16, rings=10)
    for sg in (-1, 1):
        C.bead(tag + f"_eye{sg}", (hx - 0.475, gz + sg * 0.185, 5.165), 0.062, M.iron, (1, 0.9, 1.1))
        C.bead(tag + f"_eye_hi{sg}", (hx - 0.525, gz + sg * 0.185 - 0.018, 5.185), 0.026, M.white)
        C.bead(tag + f"_cheek{sg}", (hx - 0.44, gz + sg * 0.315, 4.975), 0.092, M.rosegloss, (0.55, 1.0, 0.78))
        pts = [(hx - 0.535, gz + sg * 0.045, 4.995), (hx - 0.555, gz + sg * 0.19, 4.955), (hx - 0.505, gz + sg * 0.33, 4.97), (hx - 0.42, gz + sg * 0.40, 5.04)]
        B.tube(tag + f"_moustache{sg}", pts, [0.042, 0.062, 0.052, 0.028], 6, M.cocoa, smooth=True)
    C.bead(tag + "_nose", (hx - 0.52, gz, 5.05), 0.085, M.cherry, (1.15, 1.0, 1.0))
    C.bead(tag + "_mouth", (hx - 0.505, gz, 4.90), 0.055, M.cherry, (0.5, 1.35, 0.72))

    # ---- nutcracker shako hat, meringue plume, cherry top ----
    HX = hx
    B.lathe(tag + "_hatband", [(0.50, 5.49), (0.575, 5.545), (0.60, 5.65), (0.60, 5.83), (0.52, 5.92)], 14, M.cocoa, center=(HX, gz, 0), smooth=True)
    B.lathe(tag + "_shako", [(0.50, 5.89), (0.55, 6.03), (0.57, 6.36), (0.56, 6.68), (0.50, 6.86), (0.0, 6.90)], 14, hat, center=(HX, gz, 0),
            radial_fn=lambda a, j, z: 1.0 + 0.028 * math.cos(9 * a + 0.3), smooth=True)
    C.ring_in_plane(tag + "_hat_goldband", (HX, gz, 5.86), 0.603, 0.045, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=16, sides=5)
    C.ring_in_plane(tag + "_hat_brim", (HX, gz, 5.93), 0.585, 0.060, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=16, sides=5)
    C.bead(tag + "_hat_buckle", (HX - 0.625, gz, 5.735), 0.13, M.gold, (0.36, 1.15, 1.0))
    for sg in (-1, 1):
        pts = [(HX + math.cos(PI + sg * 0.40) * 0.555, gz + math.sin(PI + sg * 0.40) * 0.555, 5.98), (HX + math.cos(PI + sg * 0.36) * 0.572, gz + math.sin(PI + sg * 0.36) * 0.572, 6.35),
               (HX + math.cos(PI + sg * 0.30) * 0.555, gz + math.sin(PI + sg * 0.30) * 0.555, 6.78)]
        B.tube(tag + f"_hat_braid{sg}", pts, 0.042, 5, M.gold if sg == -1 else M.cream, smooth=True)
    C.dollop(tag + "_hat_swirl", (HX, gz, 6.84), 0.95, M.cream, seed=1.3 + os, seg=12)
    C.bead(tag + "_hat_collar", (HX, gz, 6.86), 0.50, M.gold, (1, 1, 0.20))
    C.bead(tag + "_hat_cherry", (HX, gz, 7.65), 0.135, M.cherry, (1, 1, 1.05))
    # plume curling up from the outer side of the hat
    plume_pts = [(HX + 0.12, gz + os * 0.48, 6.45), (HX + 0.40, gz + os * 0.71, 6.95), (HX + 0.61, gz + os * 0.82, 7.48), (HX + 0.68, gz + os * 0.80, 7.95), (HX + 0.52, gz + os * 0.74, 8.22)]
    B.tube(tag + "_plume", plume_pts, [0.15, 0.14, 0.11, 0.075, 0.03], 6, plume, smooth=True)
    C.bead(tag + "_plume_bead", (HX + 0.26, gz + os * 0.60, 6.73), 0.13, M.gold, (1, 1, 1.0))
    C.bead(tag + "_plume_leaf", (HX + 0.60, gz + os * 0.83, 7.58), 0.11, M.leaf, (0.6, 1.0, 1.7))


guardian("guardian_south", -13.0, +22.0, +1, M.rose, M.mint, M.rosegloss)
guardian("guardian_north", -13.0, -22.0, -1, M.mint, M.rose, M.rosegloss)

bpy.context.view_layer.update()

# ===========================================================================
# FINISH
# ===========================================================================
META = {
    "role": "replacement Candy Kingdom gateway at Candy local (-100, 0)",
    "axis_convention": "origin on ground at passage centre; passage/road along local X; the two faces at +X and -X are detailed identically (twin fronts); towers at Z=+/-11.5; guardians at X=-13, Z=+/-22",
    "placement_in_candy": "translate to Candy local (-100, 0, 0) with YAW 0 so local axes equal Candy axes. Guardians then sit exactly at Candy (-113, +/-22) on the existing radius-6.3 colliders. Because both faces are identical and equally ornate, the outer approach (world -X side) still sees a full baroque front. Do NOT rotate: yaw pi would move the statues to (-87, -/+22) and off their colliders.",
    "tower_centres_z": [+11.5, -11.5],
    "tower_height_m": 45.35,
    "three_ds_bounds_x": [-15.071, 3.52],
    "three_ds_bounds_y": [-24.009, 24.009],
    "three_ds_bounds_z": [0.0, 45.349],
    "arch_intrados_half_span_m": A_SPAN,
    "arch_springing_z_m": SPRING_Z,
    "arch_crown_soffit_z_m": round(SPRING_Z + B_RISE, 3),
    "arch_soffit_at_absZ_5_m": round(SPRING_Z + B_RISE * math.sqrt(1 - (5.0 / A_SPAN) ** 2), 3),
    "clear_ground_gap_between_plinths_m": round(2 * (GZ - 2.56), 2),
    "clear_gap_between_shafts_m": round(2 * (GZ - tr(13.0)), 2),
    "central_15m_reserved_corridor": "Z in [-7.5, +7.5] is free of all mesh below the soffit and above it all the way up (no banner or lantern enters it)",
    "guardian_positions_rel_gate": [[-13.0, 22.0], [-13.0, -22.0]],
    "title_text_created": text_ok,
}
VIEWS = [
    {"name": "hero", "pos": (74.0, 27.0, 26.0), "target": (-3.5, 0.0, 21.0), "lens": 34, "samples": 32},
    {"name": "front_elevation", "pos": (50.0, 18.0, 22.5), "target": (0.0, 0.0, 24.5), "lens": 30.5, "samples": 32},
    {"name": "front_detail", "pos": (22.0, 7.0, 15.5), "target": (0.0, 2.5, 15.0), "lens": 30, "samples": 34},
    {"name": "crown_detail", "pos": (24.0, 22.0, 38.0), "target": (0.0, 10.0, 38.0), "lens": 42, "samples": 32},
    {"name": "guardians", "pos": (-24.2, 15.5, 5.4), "target": (-13.0, 22.0, 4.55), "lens": 36, "samples": 34},
]
if __name__ == "__main__":
    C.finish(NAME, VIEWS, meta=META, ground_color=(0.28, 0.20, 0.24), sky=(0.48, 0.42, 0.60), sun_energy=3.9, exposure=0.12, ground_size=400.0)
