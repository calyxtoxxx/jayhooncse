"""Phase3_CandyWallTower - candy confectionery bastion / turret module.

Round fluted wafer-and-frosting tower emerging from the curtain wall: stepped
wafer-marble plinth, chocolate engaged colonnettes, recessed lancet and oval
stained-glass windows, corbelled balcony with meringue balustrade, scalloped
corbelled crown, three-tier meringue / waffle-cone roof, lollipop weathervane
and warm lanterns.  Base radius <= 5.2 m, overall height ~32.2 m.

Run:  blender.exe -b -P atlas/benchmark/phase3/scripts/candy_wall_tower.py
Coordinates: origin on ground at tower centre, Z up; +Y is the front/outside
(cardinal windows at +Y, +X, -Y, -X; lanterns at the lower front/back).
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
NAME = "Phase3_CandyWallTower"
ROOT = B.reset(NAME, seed=7320)
M = C.make_materials()
SEG = 48
R0, R1 = 4.13, 3.72          # lower shaft base/top radius
U0, U1 = 3.36, 2.92          # upper shaft base/top radius
Z_L0, Z_L1 = 3.05, 12.20
Z_U0, Z_U1 = 13.15, 20.20
PA = [PI / 8.0 + k * PI / 4.0 for k in range(8)]


def clamp01(t):
    return max(0.0, min(1.0, t))


def shaft_r(z):
    t = clamp01((z - Z_L0) / (Z_L1 - Z_L0))
    return R0 + (R1 - R0) * t + 0.055 * math.sin(PI * t)


def up_r(z):
    t = clamp01((z - Z_U0) / (Z_U1 - Z_U0))
    return U0 + (U1 - U0) * t + 0.05 * math.sin(PI * t)


def low_rad(a, j, z):
    return 1.0 + 0.028 * math.cos(16 * a + 0.30) + 0.010 * math.cos(7 * a + 0.5)


def up_rad(a, j, z):
    return 1.0 + 0.040 * math.cos(16 * a + 0.60) + 0.011 * math.cos(5 * a + 0.4)


def band(name, z0, z1, n, mat, rfunc, radfn, seg=SEG, extra=0.0):
    prof = [(rfunc(z0 + (z1 - z0) * j / n) + extra, z0 + (z1 - z0) * j / n) for j in range(n + 1)]
    return B.lathe(name, prof, seg, mat, radial_fn=radfn, smooth=True)


def recessed_arch(name, a, z0, w, h, rise, glass, frame, rfunc, radfn, n=6, frame_r=0.060, hood_r=0.098, big=True):
    """Arched window on the cylindrical drum with a cocoa reveal box sitting proud of the shaft."""
    zm = z0 + (h + rise) * 0.5
    r = rfunc(zm) * radfn(a, 0, zm) + 0.03
    nx, ny = math.cos(a), math.sin(a)
    N = (nx, ny, 0.0)
    U = (-ny, nx, 0.0)
    V = (0.0, 0.0, 1.0)
    Ctr = Vector((nx * r, ny * r, z0))
    Nv = Vector(N)
    rev = C.arch_outline(w + 0.28, h + 0.06, rise + 0.14, n, bottom=True)
    B.extrude_poly(name + "_reveal", rev, 0.22, M.cocoa, origin=tuple(Ctr + Nv * 0.09), U=U, V=V, N=N, bevel=0.035)
    C.window_arch(name, tuple(Ctr), U, V, N, w, h, rise, glass, frame, M.cocoa, M, n=n, frame_r=frame_r, hood_r=hood_r,
                  glass_off=0.205, frame_off=0.285, hood_gap=0.15, hood_off=0.27, mullions=True, sill=True,
                  crest=True, jamb=True, sill_mat=M.cream)


def recessed_oval(name, a, zc, w, h, glass, frame, rfunc, radfn, n=20, frame_r=0.065):
    r = rfunc(zc) * radfn(a, 0, zc) + 0.03
    nx, ny = math.cos(a), math.sin(a)
    N = (nx, ny, 0.0)
    U = (-ny, nx, 0.0)
    V = (0.0, 0.0, 1.0)
    Ctr = Vector((nx * r, ny * r, zc))
    Nv = Vector(N)
    back = [(math.cos(TAU * k / n) * (w * 0.5 + 0.26), math.sin(TAU * k / n) * (h * 0.5 + 0.26)) for k in range(n)]
    B.extrude_poly(name + "_reveal", back, 0.20, M.cocoa, origin=tuple(Ctr + Nv * 0.08), U=U, V=V, N=N, bevel=0.03)
    C.oval_window(name, tuple(Ctr), U, V, N, w, h, glass, frame, M.cocoa, M, n=n, frame_r=frame_r, hood_gap=0.14,
                  glass_off=0.19, frame_off=0.265, hood_off=0.25, frame_sides=6, hood_sides=6, beads_n=8)


# ===========================================================================
# 1. STEPPED PLINTH WITH BUTTRESS FEET AND PIPED SKIRT
# ===========================================================================
B.set_collection("01_Plinth")
B.lathe("plinth_foot", [(0.0, 0.0), (5.08, 0.0), (5.18, 0.14), (5.18, 0.42), (5.02, 0.58), (4.96, 0.64), (0.0, 0.64)], 40, M.cocoa,
        radial_fn=lambda a, j, z: 1.0 + 0.012 * math.cos(16 * a), smooth=True)
B.lathe("plinth_dado", [(4.96, 0.62), (4.95, 0.96), (4.84, 1.06), (4.82, 2.30), (4.92, 2.44), (4.99, 2.62), (4.96, 2.64)], 40, M.ashlar,
        radial_fn=lambda a, j, z: 1.0 + 0.010 * math.cos(16 * a), smooth=True)
B.lathe("plinth_cap", [(4.80, 2.60), (5.02, 2.69), (5.13, 2.84), (5.11, 3.02), (4.90, 3.13), (4.55, 3.18), (4.10, 3.13)], 40, M.cocoa,
        radial_fn=lambda a, j, z: 1.0 + 0.014 * math.cos(16 * a), smooth=True)
# piped frosting skirt + pearls round the marble dado
C.ring_in_plane("plinth_pipe", (0, 0, 2.96), 4.97, 0.105, M.rose, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=6)
for k in range(24):
    a = TAU * k / 24
    C.bead(f"plinth_pearl_{k}", (math.cos(a) * 4.95, math.sin(a) * 4.95, 0.72), 0.12, [M.mintgloss, M.white, M.rosegloss, M.gold][k % 4], (1, 1, 1.05))
# eight chocolate buttress feet gripping the plinth
for k, a in enumerate(PA):
    ca, sa = math.cos(a), math.sin(a)
    B.box(f"plinth_foot_{k}", (ca * 4.68, sa * 4.68, 1.92), (0.90, 1.06, 2.24), M.cocoa, rot=(0, 0, a), bevel=0.09, segments=1)
    B.box(f"plinth_foot_cap_{k}", (ca * 4.70, sa * 4.70, 3.02), (1.08, 1.24, 0.20), M.cream if k % 2 else M.rose, rot=(0, 0, a), bevel=0.055, segments=1)
    C.bead(f"plinth_foot_gem_{k}", (ca * 5.14, sa * 5.14, 1.95), 0.135, M.gold, (1, 1, 1.3))

# ===========================================================================
# 2. LOWER SHAFT (fluted wafer-marble ashlar with frosting belt)
# ===========================================================================
B.set_collection("02_Lower_Shaft")
band("shaft_low_ashlar_a", 3.05, 4.86, 5, M.ashlar, shaft_r, low_rad)
band("shaft_low_rose_belt", 4.84, 5.74, 4, M.rose, shaft_r, low_rad, extra=0.035)
band("shaft_low_ashlar_b", 5.72, 11.52, 10, M.ashlar, shaft_r, low_rad)
band("shaft_low_rose_collar", 11.50, 12.22, 4, M.rose, shaft_r, low_rad, extra=0.03)
for name, zz, mat, r, rr in (("shaft_ring_a", 4.855, M.cream, 4.19, 0.080), ("shaft_ring_b", 5.735, M.cream, 4.10, 0.080),
                             ("shaft_ring_c", 11.53, M.gold, 3.966, 0.075), ("shaft_ring_d", 12.14, M.mint, 3.93, 0.090)):
    C.ring_in_plane(name, (0, 0, zz), r, rr, mat, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
# eight engaged chocolate colonnettes with piped flutes, bases and rose capitals
for k, a in enumerate(PA):
    ca, sa = math.cos(a), math.sin(a)
    zs = [3.30, 4.5, 5.82, 7.2, 8.6, 10.0, 11.3, 11.95]
    pts = [(ca * (shaft_r(z) + 0.07), sa * (shaft_r(z) + 0.07), z) for z in zs]
    B.tube(f"col_lower_{k}", pts, [0.25, 0.238, 0.228, 0.218, 0.208, 0.198, 0.188, 0.178], 8, M.cocoa, smooth=True)
    rb = shaft_r(3.10) + 0.08
    B.lathe(f"col_lower_base_{k}", [(0.30, 0.0), (0.38, 0.10), (0.30, 0.22), (0.0, 0.24)], 10, M.cream, center=(ca * rb, sa * rb, 3.02))
    rc = shaft_r(11.95) + 0.09
    B.lathe(f"col_lower_cap_{k}", [(0.0, 0.0), (0.20, 0.02), (0.29, 0.14), (0.37, 0.28), (0.28, 0.34), (0.0, 0.35)], 10, M.rose if k % 2 else M.mint, center=(ca * rc, sa * rc, 11.95))
    C.bead(f"col_lower_gold_{k}", (ca * rc, sa * rc, 12.36), 0.135, M.gold, (1, 1, 0.8))
    for sgn in (-1, 1):
        aa = a + sgn * 0.050
        pp = [(math.cos(aa) * (shaft_r(z) + 0.195), math.sin(aa) * (shaft_r(z) + 0.195), z) for z in (3.38, 5.82, 8.3, 10.7, 11.9)]
        B.tube(f"col_lower_pipe_{k}_{sgn}", pp, 0.048, 5, M.cream if k % 2 else M.mint, smooth=True)
    # piped ring under the chocolate base
    C.bead(f"col_lower_basebead_{k}", (ca * (rb + 0.28), sa * (rb + 0.28), 3.14), 0.095, M.gold if k % 2 else M.white, seg=8, rings=5)

# ===========================================================================
# 3. LOWER LANCET WINDOWS (cardinal directions, recessed stained glass)
# ===========================================================================
B.set_collection("03_Lower_Lancets")
for i, a in enumerate((0.0, PI * 0.5, PI, PI * 1.5)):
    recessed_arch(f"lancet_low_{i}", a, 6.15, 1.06, 2.05, 0.70, M.glass, M.cream, shaft_r, low_rad, n=6, frame_r=0.065, hood_r=0.10)

# ===========================================================================
# 4. CORBELLED GALLERY CORNICE & MERINGUE BALUSTRADE
# ===========================================================================
B.set_collection("04_Balcony")
# chocolate dentil blocks under the cornice
for k in range(16):
    a = TAU * k / 16
    B.box(f"balcony_dentil_{k}", (math.cos(a) * 3.93, math.sin(a) * 3.93, 12.18), (0.62, 0.56, 0.36), M.cocoa, rot=(0, 0, a), bevel=0.055, segments=1)
# flared scalloped cream cornice
B.lathe("balcony_cornice", [(3.66, 12.18), (4.02, 12.27), (4.44, 12.40), (4.68, 12.57), (4.78, 12.78), (4.66, 12.91), (4.32, 12.98), (3.95, 12.97)], 48, M.cream,
        radial_fn=lambda a, j, z: 1.0 + 0.022 * math.cos(24 * a), smooth=True)
C.ring_in_plane("balcony_pipe_rose", (0, 0, 12.61), 4.71, 0.095, M.rose, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=6)
for k in range(24):
    a = TAU * k / 24
    C.bead(f"balcony_pearl_{k}", (math.cos(a) * 4.58, math.sin(a) * 4.58, 12.96), 0.125, [M.mintgloss, M.white, M.gold, M.rosegloss][k % 4], (1, 1, 1.05))
# chocolate gallery floor
B.lathe("balcony_floor", [(4.18, 12.94), (4.74, 12.99), (4.97, 13.07), (5.00, 13.17), (4.86, 13.23), (4.18, 13.23)], 48, M.cocoa, smooth=True)
# handrail, piping and foot rail rings
C.ring_in_plane("balcony_handrail", (0, 0, 14.24), 4.74, 0.082, M.cocoa, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=6)
C.ring_in_plane("balcony_handrail_pipe", (0, 0, 14.32), 4.74, 0.050, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=5)
C.ring_in_plane("balcony_foot_rail", (0, 0, 13.315), 4.74, 0.058, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=5)
for k in range(12):
    a = TAU * k / 12 + PI / 12
    ca, sa = math.cos(a), math.sin(a)
    B.tube(f"baluster_{k}", [(ca * 4.74, sa * 4.74, 13.23), (ca * 4.74, sa * 4.74, 14.24)], 0.078, 6, M.cocoa, smooth=False)
    C.bead(f"baluster_mid_{k}", (ca * 4.74, sa * 4.74, 13.78), 0.135, M.mint if k % 2 else M.rose, (1, 1, 0.85))
    C.bead(f"baluster_fin_{k}", (ca * 4.74, sa * 4.74, 14.40), 0.12, M.gold, (1, 1, 1.05))

# ===========================================================================
# 5. UPPER FLUTED FROSTING DRUM, OVAL & LANCET WINDOWS, SWAGS
# ===========================================================================
B.set_collection("05_Upper_Shaft")
band("upper_rose_a", 13.16, 14.82, 4, M.rose, up_r, up_rad)
band("upper_mint_belt", 14.80, 15.64, 3, M.mint, up_r, up_rad, extra=0.045)
band("upper_rose_b", 15.62, 19.72, 8, M.rose, up_r, up_rad)
band("upper_cream_scroll", 19.70, 20.24, 3, M.cream, up_r, up_rad, extra=0.03)
C.ring_in_plane("upper_ring_a", (0, 0, 14.82), 3.27, 0.075, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
C.ring_in_plane("upper_ring_b", (0, 0, 15.63), 3.22, 0.075, M.gold, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
# eight candy-cane helical colonnettes engaged on the upper frosting drum
for k, a in enumerate(PA):
    ca, sa = math.cos(a), math.sin(a)
    zs = [13.30, 14.15, 15.1, 16.1, 17.15, 18.2, 19.2, 20.02]
    pts = [(ca * (up_r(z) + 0.085), sa * (up_r(z) + 0.085), z) for z in zs]
    B.tube(f"col_upper_cane_{k}", pts, [0.16, 0.155, 0.15, 0.145, 0.14, 0.135, 0.13, 0.12], 8, M.cane, smooth=True)
    rb = up_r(13.25) + 0.085
    C.dollop(f"col_upper_base_{k}", (ca * rb, sa * rb, 13.19), 0.42, M.rose if k % 2 else M.mint, seed=k, seg=10)
    rc = up_r(19.98) + 0.085
    B.lathe(f"col_upper_cap_{k}", [(0.0, 0.0), (0.15, 0.02), (0.22, 0.12), (0.27, 0.24), (0.0, 0.27)], 10, M.gold, center=(ca * rc, sa * rc, 19.97))
# cardinal oval windows
for i, a in enumerate((0.0, PI * 0.5, PI, PI * 1.5)):
    recessed_oval(f"oval_upper_{i}", a, 15.24, 1.02, 1.28, M.glass, M.cream, up_r, up_rad, n=18, frame_r=0.065)
# diagonal lancet windows with dusky glass
for i, a in enumerate((PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75)):
    recessed_arch(f"lancet_upper_{i}", a, 16.42, 0.80, 1.30, 0.55, M.glass_dark, M.cream, up_r, up_rad, n=5, frame_r=0.055, hood_r=0.088)
# piped swags draped round the mint belt between the ovals
for i, a in enumerate((PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75)):
    pts = []
    for j in range(11):
        t = j / 10.0
        aa = a + (t - 0.5) * 0.66
        zz = 15.84 - 0.62 * math.sin(PI * t) ** 0.9
        rr = up_r(zz) * up_rad(aa, 0, zz) + 0.12
        pts.append((math.cos(aa) * rr, math.sin(aa) * rr, zz))
    B.tube(f"upper_swag_{i}", pts, [0.05 + 0.028 * math.sin(PI * j / 10.0) for j in range(11)], 6, M.cream, smooth=True)
    C.bead(f"upper_swag_bead_{i}", (math.cos(a) * (up_r(15.2) + 0.19), math.sin(a) * (up_r(15.2) + 0.19), 15.23), 0.115, M.cherry, (1, 1, 1.15))

# ===========================================================================
# 6. CORBELLED CROWN, SCALLOPED FROSTING EAVE, PIPED PEARLS
# ===========================================================================
B.set_collection("06_Corbelled_Crown")
B.lathe("crown_collar", [(2.93, 19.86), (3.16, 19.98), (3.32, 20.20), (3.26, 20.44), (3.02, 20.58)], 48, M.cream,
        radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(16 * a), smooth=True)
for k in range(16):
    a = TAU * k / 16
    B.box(f"crown_corbel_{k}", (math.cos(a) * 3.30, math.sin(a) * 3.30, 20.60), (0.72, 0.44, 0.32), M.cocoa, rot=(0, 0, a), bevel=0.055, segments=1)
    C.bead(f"crown_drop_{k}", (math.cos(a) * 3.62, math.sin(a) * 3.62, 20.86), 0.115, M.mintgloss if k % 2 else M.white, (0.9, 0.9, 1.25))
B.lathe("crown_eave", [(2.94, 20.56), (3.40, 20.72), (4.08, 20.98), (4.52, 21.26), (4.72, 21.60), (4.70, 21.86), (4.46, 22.02), (4.10, 22.06), (3.62, 21.99)], 48, M.rose,
        radial_fn=lambda a, j, z: 1.0 + 0.052 * math.cos(16 * a) + 0.012 * math.cos(5 * a + 0.4), smooth=True)
C.ring_in_plane("crown_cane_rope", (0, 0, 21.56), 4.665, 0.105, M.cane, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=6)
C.ring_in_plane("crown_pipe_cream", (0, 0, 22.015), 4.40, 0.088, M.cream, U=(1, 0, 0), V=(0, 1, 0), n=44, sides=6)
for k in range(16):
    a = TAU * k / 16
    C.bead(f"crown_gumdrop_{k}", (math.cos(a) * 4.54, math.sin(a) * 4.54, 21.99), 0.19, [M.white, M.gold, M.mintgloss, M.rosegloss][k % 4], (1, 1, 1.08))
    C.bead(f"crown_gumdrop_hi_{k}", (math.cos(a + TAU / 32) * 4.66, math.sin(a + TAU / 32) * 4.66, 21.74), 0.085, M.cream, (1, 1, 1.0))

# ===========================================================================
# 7. LAYERED MERINGUE / WAFFLE-CONE ROOF (three scalloped tiers)
# ===========================================================================
B.set_collection("07_Roof_Tiers")
TIERS = [
    dict(name="roof_waffle", mat=M.wafer, lobes=8, swirl=0.82, phase=0.0, amp=0.072,
         prof=[(3.50, 21.94), (4.06, 22.10), (4.22, 22.30), (4.08, 22.62), (3.62, 23.10), (3.02, 23.68), (2.38, 24.28), (1.75, 24.88), (1.16, 25.44), (0.62, 25.96), (0.24, 26.32), (0.0, 26.48)],
         ropes=[(M.cream, 0.20), (M.mint, 3.35)]),
    dict(name="roof_rose", mat=M.rose, lobes=8, swirl=0.80, phase=0.45, amp=0.082,
         prof=[(1.80, 24.28), (2.72, 24.42), (3.42, 24.62), (3.56, 24.90), (3.34, 25.24), (2.92, 25.72), (2.40, 26.26), (1.86, 26.86), (1.34, 27.46), (0.86, 28.00), (0.45, 28.46), (0.0, 28.76)],
         ropes=[(M.cream, 0.35), (M.mint, 3.50)]),
    dict(name="roof_mint", mat=M.mint, lobes=8, swirl=0.78, phase=0.90, amp=0.088,
         prof=[(1.16, 27.24), (1.98, 27.38), (2.50, 27.56), (2.60, 27.78), (2.42, 28.06), (2.06, 28.44), (1.62, 28.90), (1.16, 29.36), (0.72, 29.78), (0.32, 30.14), (0.0, 30.36)],
         ropes=[(M.cream, 0.85), (M.rose, 4.05)]),
]
ROOF_SEG = 40
for ti, T in enumerate(TIERS):
    prof = T["prof"]
    zb = prof[0][1] + 0.10
    zt = prof[-1][1]
    lobes, swirl, phase, amp = T["lobes"], T["swirl"], T["phase"], T["amp"]

    def rf(a, j, z, zb=zb, zt=zt, lobes=lobes, swirl=swirl, phase=phase, amp=amp):
        t = clamp01((z - zb) / (zt - zb))
        return 1.0 + amp * (1.0 - t) ** 0.85 * math.cos(lobes * (a - swirl * t) + phase) + 0.018 * math.cos(3 * a + 2.0 * t)

    B.lathe(T["name"], prof, ROOF_SEG, T["mat"], radial_fn=rf, smooth=True)

    def base_r(z, prof=prof):
        for j in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[j], prof[j + 1]
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return prof[-1][0]

    # piped spiral ropes hugging the visible part of every tier
    for ri, (rmat, phs) in enumerate(T["ropes"]):
        pts, rads = [], []
        npt = 34
        for k in range(npt):
            t = 0.10 + 0.76 * k / (npt - 1)
            z = zb + (zt - zb) * t
            a = phs + t * TAU * (0.92 if ti == 0 else 0.86)
            rr = base_r(z) * rf(a, 0, z) + 0.018
            pts.append((math.cos(a) * rr, math.sin(a) * rr, z + 0.02))
            rads.append((0.105 - 0.035 * t) * (1.0 if ti == 0 else 0.92))
        B.tube(f"{T['name']}_rope_{ri}", pts, rads, 6, rmat, smooth=True)
    # piped rim ring at the widest point of the tier
    rmax, zrim = max(prof, key=lambda p: p[0])
    rmax2 = rmax * (1.0 + amp * 0.72)
    C.ring_in_plane(f"{T['name']}_rim", (0, 0, zrim + 0.02), rmax * 1.015, 0.088 if ti == 0 else 0.082, M.cream if ti != 2 else M.rose, U=(1, 0, 0), V=(0, 1, 0), n=40, sides=6)
    # alternating pearls along the rim
    nb = 16 if ti == 0 else 12
    for k in range(nb):
        a = TAU * k / nb + 0.12
        C.bead(f"{T['name']}_rimbead_{k}", (math.cos(a) * (rmax * 1.015 + 0.035), math.sin(a) * (rmax * 1.015 + 0.035), zrim + 0.045), 0.135 if ti == 0 else 0.125,
               [M.gold, M.white, M.mintgloss, M.rosegloss][(k + ti) % 4], (1, 1, 1.05))

# ===========================================================================
# 8. LOLLIPOP WEATHERVANE
# ===========================================================================
B.set_collection("08_Weathervane")
C.weathervane("tower_vane", (0, 0, 30.04), 2.15, M, s=1.06, arrow_axis=(-0.60, 0.80, 0.0), lollipop_r=0.88, lollipop_N=(0.80, 0.60, 0.0))

# ===========================================================================
# 9. WARM LANTERNS ON SCROLLED BRACKETS
# ===========================================================================
B.set_collection("09_Lanterns")
for i, a in enumerate((PI * 0.5, PI * 1.5)):
    rr = shaft_r(4.6) + 0.03
    C.lantern_bracket(f"lantern_low_{i}", (math.cos(a) * rr, math.sin(a) * rr, 4.65), (math.cos(a), math.sin(a)), M, s=0.95, drop=0.27, frame=M.gold)
for i, a in enumerate((PI * 0.25, PI * 0.75, PI * 1.25, PI * 1.75)):
    rr = up_r(15.62) * 1.05 + 0.04
    C.lantern_bracket(f"lantern_up_{i}", (math.cos(a) * rr, math.sin(a) * rr, 15.55), (math.cos(a), math.sin(a)), M, s=0.84, drop=0.26, frame=M.gold)

bpy.context.view_layer.update()

META = {
    "role": "bastion / turret module for the Candy ring wall (replaces cylinder + cone crowns)",
    "axis_convention": "origin on ground at tower centre, Z up; +Y front/outside (cardinal windows at +Y,+X,-Y,-X)",
    "base_radius_m": 5.2,
    "depth_m": 10.4,
    "overall_height_m": 32.55,
    "placement": "centre on the radius-92 m wall line at chosen intervals, replacing legacy cylinder towers; the wall module passes through the tower centre at ground",
}
VIEWS = [
    {"name": "hero", "pos": (21.0, 32.0, 18.8), "target": (0.0, 0.0, 16.2), "lens": 29, "samples": 32},
    {"name": "front_detail", "pos": (8.8, 19.5, 9.6), "target": (0.6, 2.2, 9.2), "lens": 34, "samples": 34},
    {"name": "crown_detail", "pos": (12.5, 18.0, 26.2), "target": (0.0, 0.0, 26.2), "lens": 32, "samples": 32},
]
if __name__ == "__main__":
    C.finish(NAME, VIEWS, meta=META, ground_color=(0.28, 0.20, 0.25), sky=(0.48, 0.42, 0.60), sun_energy=3.9, exposure=0.12)
