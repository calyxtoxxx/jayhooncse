"""Phase4_CandyLollipopTreeB - Caramel Toffee Triple.

Three leaning twisted toffee trunks rise from one flared waffle-bark root
buttress: a tall trunk with a big pale-caramel spiral lollipop, a right trunk
forking into a triple of smaller pastel discs, and a forward trunk carrying a
frosted rose-bloom lollipop ruff.  Toffee and cocoa piping, cocoa waffle
bark bands, hanging wrapped candy drops, blossoms and ribbon fans fill the
airy gaps between the three crowns.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_lollipop_lib import *

NAME = "Phase4_CandyLollipopTreeB"
ROOT = B.reset(NAME, seed=4422)
rng = random.Random(4422)

M = palette("p4b", {
    "bark": ("ct_wafer", 0.62, 1.15),
}, {
    "caramel": {"color": "c78746", "rough": 0.26, "coat": 0.5},
    "toffee": {"color": "f2cf95", "rough": 0.24, "coat": 0.5},
    "cream": {"color": "fff0d8", "rough": 0.24, "coat": 0.5},
    "cocoa": {"color": "6a3b21", "rough": 0.34, "coat": 0.35},
    "rose": {"color": "f16d8f", "rough": 0.22, "coat": 0.55},
    "pink": {"color": "ffaec2", "rough": 0.24, "coat": 0.5},
    "mint": {"color": "8fe0c4", "rough": 0.22, "coat": 0.55},
    "lilac": {"color": "c3a4ec", "rough": 0.22, "coat": 0.55},
    "lemon": {"color": "ffd568", "rough": 0.24, "coat": 0.5},
    "gold": {"color": "f0c354", "rough": 0.20, "metal": 0.72},
    "frosting": {"color": "fff7ee", "rough": 0.30, "coat": 0.35},
})

# ---------------------------------------------------------------------------
# One flared waffle-bark root buttress with eight buttress roots
# ---------------------------------------------------------------------------
def mound_rf(a, j, z):
    return 1 + 0.16 * math.cos(6 * a + 0.9) + 0.07 * math.cos(11 * a - 0.7) + 0.035 * math.sin(3 * a + j * 0.9)


B.lathe("buttressMound", [(0.0, 1.32), (0.55, 1.24), (0.92, 1.00), (1.28, 0.72), (1.58, 0.44), (1.80, 0.24), (1.96, 0.10), (2.04, 0.0), (0.0, 0.0)],
        32, M["bark"], center=(0, 0, 0), smooth=True, radial_fn=mound_rf, uv_tile=1.15)
for k in range(8):
    a = TAU * k / 8 + 0.18 + 0.15 * math.sin(k * 2.1)
    length = 2.15 + 0.48 * math.sin(k * 1.7 + 0.4)
    wig = 0.26 * math.sin(k * 2.9 + 0.3)
    ctrl = [(math.cos(a) * 0.48, math.sin(a) * 0.48, 0.88),
            (math.cos(a + 0.14) * 1.12, math.sin(a + 0.14) * 1.12, 0.62),
            (math.cos(a + wig) * (length * 0.78), math.sin(a + wig) * (length * 0.78), 0.30),
            (math.cos(a + wig * 0.5) * length, math.sin(a + wig * 0.5) * length, 0.065)]
    pts = catmull(ctrl, 12)
    rad = linear_radii(0.40, 0.05, 12, power=0.8, bulge=0.03)
    organic_tube(f"buttress{k}", pts, rad, 10, M["bark"], ridges=5, ridge_amp=0.16, twist=0.7, phase=k * 0.7, uv_tile=1.15)
    helix_ribbon(f"buttressSwirl{k}", pts[1:], rad[1:], M["toffee"], starts=2, turns=1.05 + 0.2 * (k % 2), width=0.068, phase=k * 1.1, sides=5)
    helix_ribbon(f"buttressCocoa{k}", pts[1:], rad[1:], M["cocoa"], starts=2, turns=1.05 + 0.2 * (k % 2), width=0.048, phase=k * 1.1 + PI / 2, sides=5)
    # cocoa waffle collars
    torus_at(f"rootBand{k}", pts[4], (pts[5] - pts[3]), rad[4] * 1.03, rad[4] * 0.34, M["cocoa"], segs=12, sides=6)
    if k % 2 == 1:
        aa = a + 0.36
        gumdrop(f"rootGum{k}", (math.cos(aa) * 1.72, math.sin(aa) * 1.72, 0.06), 0.30, M[["caramel", "lemon", "rose", "mint"][(k // 2) % 4]], hscale=1.2, segs=10)

# ---------------------------------------------------------------------------
# Three leaning twisted toffee trunks
# ---------------------------------------------------------------------------
TRUNKS = {
    "tall": {
        "ctrl": [(-0.12, 0.04, 0.42), (-0.42, 0.02, 1.45), (-0.92, 0.12, 3.00), (-0.68, 0.30, 4.55),
                 (-1.36, 0.36, 6.00), (-1.05, 0.44, 7.55), (-1.44, 0.50, 9.00), (-1.46, 0.50, 10.30), (-1.50, 0.50, 11.48)],
        "n": 22, "r0": 0.60, "r1": 0.215, "sides": 14, "turn": 3.25, "phase": 0.0, "fl": 0.22,
    },
    "right": {
        "ctrl": [(0.26, 0.10, 0.42), (0.58, 0.10, 1.40), (0.88, 0.22, 2.80), (1.48, 0.40, 4.25),
                 (1.92, 0.52, 5.65), (2.34, 0.62, 7.05), (2.82, 0.70, 8.42), (3.14, 0.76, 9.42)],
        "n": 20, "r0": 0.52, "r1": 0.275, "sides": 13, "turn": 2.85, "phase": 1.1, "fl": 0.34,
    },
    "front": {
        "ctrl": [(0.00, 0.06, 0.42), (0.20, 0.32, 1.38), (0.60, 0.78, 2.65), (0.28, 1.38, 3.92),
                 (-0.06, 1.88, 5.15), (0.30, 2.28, 6.48), (0.40, 2.54, 7.62), (0.38, 2.62, 8.80), (0.37, 2.66, 9.74)],
        "n": 20, "r0": 0.49, "r1": 0.185, "sides": 13, "turn": 2.95, "phase": 2.2, "fl": 0.30,
    },
}
TP = {}
for tag, sp in TRUNKS.items():
    pts = catmull(sp["ctrl"], sp["n"])
    rad = linear_radii(sp["r0"], sp["r1"], sp["n"], power=0.88, bulge=0.03)
    rad[0] += sp["fl"]
    rad[1] += sp["fl"] * 0.5
    F = frames(pts)
    organic_tube(f"toffee_{tag}", pts, rad, sp["sides"], M["bark"], ridges=6, ridge_amp=0.105, twist=1.05, phase=float(sp["phase"]), uv_tile=1.15)
    helix_ribbon(f"toffee_{tag}_cream", pts, rad, M["toffee"], starts=3, turns=sp["turn"], width=[0.118 - 0.055 * (i / sp["n"]) for i in range(sp["n"] + 1)], phase=float(sp["phase"]), sides=6)
    helix_ribbon(f"toffee_{tag}_cocoa", pts, rad, M["cocoa"], starts=3, turns=sp["turn"], width=[0.085 - 0.040 * (i / sp["n"]) for i in range(sp["n"] + 1)], phase=float(sp["phase"]) + PI / 3, sides=5)
    TP[tag] = (pts, rad, F)
    # waffle-textured bark bands hugging each trunk
    for j, frac in enumerate((0.30, 0.50, 0.70, 0.86) if tag != "tall" else (0.24, 0.40, 0.56, 0.70, 0.83)):
        i = int(round(frac * sp["n"]))
        bandmat = [M["bark"], M["toffee"], M["bark"], M["caramel"], M["bark"]][j]
        torus_at(f"waffleBand_{tag}_{j}", pts[i], F[i][0], rad[i] * 1.035, rad[i] * (0.23 if bandmat is M["bark"] else 0.14), bandmat, segs=16, sides=7)

# swollen knots at trunk roots and at the forking joints
KNOTS = [((-0.24, 0.04, 0.58), (0.74, 0.70, 0.46), "cane"), ((0.30, 0.10, 0.58), (0.68, 0.64, 0.44), "cane"),
         ((0.02, 0.14, 0.56), (0.64, 0.66, 0.42), "cane"), ((3.14, 0.76, 9.36), (0.40, 0.39, 0.34), "joint"),
         ((-1.48, 0.50, 11.42), (0.36, 0.35, 0.30), "joint"), ((0.37, 2.66, 9.68), (0.33, 0.33, 0.28), "joint"),
         ((-1.05, 0.44, 7.55), (0.40, 0.38, 0.30), "cane")]
for i, (p, s, _t) in enumerate(KNOTS):
    sphere_at(f"knot{i}", p, 1.0, M["toffee"] if _t == "joint" else M["caramel"], segments=14, rings=8, scale=s)

# ---------------------------------------------------------------------------
# Disc specifications
# ---------------------------------------------------------------------------
# tag, center, normal, R, thick, base, stripe, rim, boss, arms, winding, roll
DISCS = [
    ("bigCaramel", (-1.70, 0.58, 11.76), (0.20, 0.79, 0.58), 2.16, 0.48, "caramel", "cream", "toffee", "gold", 3, 1.02, 0.22),
    ("triTop", (3.18, 0.96, 10.98), (0.42, 0.66, 0.58), 1.32, 0.34, "lilac", "cream", "rose", "gold", 3, 1.0, 0.4),
    ("triRight", (4.40, 0.28, 9.38), (0.78, 0.48, 0.30), 1.05, 0.30, "pink", "cream", "mint", "gold", 2, 1.15, 0.1),
    ("triFront", (2.24, 1.52, 9.55), (-0.12, 0.86, 0.38), 0.99, 0.29, "mint", "cream", "rose", "gold", 3, 1.05, 0.6),
    ("bloomCore", (0.38, 2.72, 9.92), (0.10, 0.82, 0.56), 1.50, 0.40, "rose", "cream", "frosting", "gold", 3, 1.05, 0.5),
]
DC = {}
for (tag, c, nrm, R, th, base, stripe, rim, boss, arms, wind, roll) in DISCS:
    big = R > 1.2
    swirl_disc(f"lolli_{tag}", c, nrm, R, th, M[base], M[stripe], M[rim], M[boss], arms=arms, winding=wind,
               segs=30 if big else 24, roll=roll, front=True, back=True, relief=0.95)
    DC[tag] = (Vector(c), Vector(nrm).normalized(), R, th)

# frosted petal ruff around the rose-bloom lollipop: two whorls of plump
# ellipsoid petals (no thin blade geometry that could pinch or z-fight)
Cb, Nb, Rb, Tb = DC["bloomCore"]
flower("bloomRuff", Cb + Nb * Rb * 0.03, Nb, Rb * 1.30, [M["frosting"], M["pink"], M["cream"], M["rose"]],
       M["gold"], petals=10, layers=2, roll=0.5, stretch=1.25)
_, Ub, Vb = plane_frame(Nb, 0.5)
# little frosting pearls nestled on the outer whorl
for k in range(10):
    ang = TAU * k / 10 + 0.5
    radial = Ub * math.cos(ang) + Vb * math.sin(ang)
    p = Cb + radial * (Rb * 0.96) + Nb * (Rb * 0.27)
    sphere_at(f"bloomDollop{k}", p, Rb * 0.070, M["frosting"], segments=8, rings=5, scale=(Rb * 0.085, Rb * 0.085, Rb * 0.07))

# ---------------------------------------------------------------------------
# Connecting stalks: T1→big disc (trunk itself), T2 fork → triple, T3 → bloom
# ---------------------------------------------------------------------------
# short reinforcing stalks from fork joints into each disc back
STALKS = [("triTop", "right", (3.16, 0.82, 9.52), 0.20, 0.085), ("triRight", "right", (3.22, 0.78, 9.44), 0.17, 0.07),
          ("triFront", "right", (3.05, 0.80, 9.50), 0.18, 0.075), ("bigCaramel", "tall", (-1.48, 0.50, 11.38), 0.21, 0.09),
          ("bloomCore", "front", (0.37, 2.66, 9.66), 0.19, 0.085)]
for i, (tag, tr, start, r0, r1) in enumerate(STALKS):
    C, N, R, th = DC[tag]
    end = C - N * (th * 0.25)
    start = Vector(start)
    mid = start.lerp(end, 0.52) + Vector((0.10 * (1 if i % 2 else -1), -0.12, 0.12))
    pts = catmull([start, mid, end + N * 0.12], 7)
    rad = linear_radii(r0, r1, 7, power=0.85)
    organic_tube(f"stalk_{tag}", pts, rad, 9, M["bark"], ridges=4, ridge_amp=0.11, twist=1.4, phase=i)
    helix_ribbon(f"stalk_{tag}_swirl", pts, rad, M["toffee"], starts=2, turns=1.15, width=0.058, phase=i * 0.8, sides=5)
    # decorative joint bead
    torus_at(f"stalk_{tag}_bead", end + N * 0.06, N, r1 * 1.42, r1 * 0.45, M["toffee"], segs=14, sides=6)

# ---------------------------------------------------------------------------
# Hanging wrapped candy drops + sugar pearls
# ---------------------------------------------------------------------------
def disc_bottom(C, N, R, depth=0.96):
    d = Vector((0, 0, -1))
    d = d - N * d.dot(N)
    if d.length < 1e-4:
        d = Vector((0, 1, 0))
    return C + d.normalized() * R * depth


def hang_wrapped(name, C, N, R, drop, axis, length, rad, body, wrap, cinch, sway=(0.12, 0.06)):
    start = disc_bottom(C, N, R, 0.84) - N * 0.02
    pts = []
    for k in range(7):
        t = k / 6
        pts.append(tuple(start + Vector((sway[0] * math.sin(2.1 * t) * t, sway[1] * math.sin(1.6 * t) * t, -drop * t))))
    B.tube(name + "_thread", pts, 0.024, 6, M["cream"], smooth=True)
    end = Vector(pts[-1])
    torus_at(name + "_loop", end + Vector((0, 0, -0.03)), axis, rad * 0.55, 0.028, M["gold"], segs=14, sides=6)
    wrapped_candy(name, end + Vector((0, 0, -rad * 0.95)), axis, length, rad, M[body], M[wrap], M[cinch])


C0, N0, R0, _ = DC["bigCaramel"]
hang_wrapped("wrappedA", C0, N0, R0, 0.82, (0.92, 0.25, -0.30), 0.96, 0.235, "lemon", "rose", "gold", sway=(0.16, 0.05))
hang_wrapped("wrappedB", C0, N0, R0, 0.55, (0.30, 0.90, -0.20), 0.78, 0.19, "mint", "lilac", "gold", sway=(-0.09, 0.10))
Ct, Nt, Rt, _ = DC["triTop"]
hang_wrapped("wrappedC", Ct, Nt, Rt, 0.78, (0.85, 0.30, -0.35), 0.74, 0.185, "pink", "toffee", "gold", sway=(0.10, 0.06))
Cr, Nr, Rr, _ = DC["triRight"]
hang_wrapped("wrappedD", Cr, Nr, Rr, 0.66, (0.88, -0.30, 0.10), 0.66, 0.165, "lilac", "cream", "gold", sway=(0.09, 0.08))
Cf, Nf, Rf, _ = DC["triFront"]
hang_wrapped("wrappedE", Cf, Nf, Rf, 0.62, (0.75, 0.55, -0.22), 0.64, 0.16, "lemon", "mint", "gold", sway=(-0.08, 0.10))
Cbl, Nbl, Rbl, _ = DC["bloomCore"]
hang_wrapped("wrappedF", Cbl, Nbl, Rbl, 0.62, (0.35, 0.92, -0.10), 0.68, 0.17, "rose", "cream", "gold", sway=(0.12, -0.05))

# sugar pearl strands with graduated beads
PEARL_DANGLES = [
    ((-3.28, 0.95, 9.02), 1.20, (0.14, 0.08), 0.13, ["toffee", "cream", "gold"], 3),
    ((4.92, 1.34, 8.68), 0.95, (0.10, 0.10), 0.115, ["gold", "cream", "rose"], 3),
    ((2.26, 2.22, 8.55), 1.08, (0.08, 0.12), 0.12, ["mint", "cream", "gold"], 2),
    ((-0.72, 3.02, 8.62), 0.90, (0.12, 0.06), 0.11, ["pink", "cream", "gold"], 2),
    ((3.72, -0.22, 8.52), 0.84, (0.10, 0.09), 0.11, ["mint", "cream", "gold"], 2),
]
for i, (st, drop, sway, pr, ms, nb) in enumerate(PEARL_DANGLES):
    dangle(f"pearl{i}", st, drop, sway, pr, M["cream"], [M[x] for x in ms], beads=nb)

# ---------------------------------------------------------------------------
# Blossoms, ribbon fans, gumdrops in the gaps between crowns
# ---------------------------------------------------------------------------
BLOSSOMS = [
    ((-0.95, 0.86, 8.28), (-0.10, 0.86, 0.50), 0.35, ["pink", "cream"], "gold"),
    ((-2.32, 1.42, 9.10), (-0.45, 0.78, 0.44), 0.32, ["rose", "frosting"], "gold"),
    ((2.72, 1.80, 8.38), (0.15, 0.86, 0.48), 0.31, ["lilac", "cream"], "gold"),
    ((3.72, 1.38, 8.18), (0.42, 0.78, 0.46), 0.28, ["mint", "cream"], "gold"),
    ((-1.92, 2.42, 8.30), (-0.32, 0.82, 0.48), 0.29, ["pink", "frosting"], "gold"),
    ((0.92, 3.18, 8.58), (0.10, 0.88, 0.46), 0.30, ["rose", "pink"], "frosting"),
    ((1.72, 0.92, 6.60), (0.34, 0.85, 0.40), 0.27, ["lemon", "cream"], "gold"),
]
for i, (p, n, r, ms, ce) in enumerate(BLOSSOMS):
    flower(f"blossom{i}", p, n, r, [M[x] for x in ms], M[ce], petals=6, layers=2, roll=0.28 * i)

FANS = [
    ((0.62, 0.56, 8.62), (0.55, 0.30, 0.80), 1.38, 0.115, ["toffee", "frosting", "pink", "mint"], 6),
    ((-1.95, 0.96, 9.36), (-0.62, 0.25, 0.72), 1.32, 0.11, ["toffee", "cream", "mint", "pink"], 5),
    ((-1.28, 1.28, 8.55), (-0.85, 0.25, 0.42), 1.30, 0.10, ["caramel", "lemon", "frosting", "cream"], 5),
    ((2.86, 1.04, 8.90), (0.78, 0.30, 0.48), 1.15, 0.095, ["lilac", "mint", "cream", "toffee"], 5),
    ((1.02, 2.64, 8.34), (0.82, 0.35, 0.38), 1.12, 0.095, ["toffee", "rose", "cream", "pink"], 5),
    ((-0.46, 2.86, 8.36), (-0.82, 0.38, 0.38), 1.05, 0.09, ["mint", "toffee", "cream"], 4),
    ((3.44, 0.56, 9.02), (0.52, -0.10, 0.82), 1.05, 0.09, ["toffee", "pink", "cream"], 4),
]
for i, (base, toward, ln, wd, ms, nb) in enumerate(FANS):
    ribbon_fan(f"fan{i}", base, toward, ln, [M[x] for x in ms], blades=nb, spread=1.25, width=wd, thick=0.05, bend=(0, 0.08, 0.05), steps=6)

GUMS = [
    ((-1.66, 1.24, 7.02), 0.29, "caramel"), ((1.48, 1.05, 6.42), 0.28, "lemon"), ((-0.46, 1.62, 5.46), 0.26, "rose"),
    ((3.70, 1.08, 8.26), 0.25, "mint"), ((-2.52, 0.62, 8.02), 0.27, "pink"), ((0.30, 1.10, 3.42), 0.25, "caramel"),
    ((1.08, 2.42, 8.18), 0.24, "lilac"),
]
for i, (p, r, mm) in enumerate(GUMS):
    gumdrop(f"gum{i}", p, r, M[mm], hscale=1.25, segs=10)

views = [
    {"name": "hero", "pos": (7.2, 22.2, 8.0), "target": (0.25, 0.30, 7.05), "lens": 38, "samples": 32},
    {"name": "detail", "pos": (4.9, 12.8, 9.6), "target": (0.15, 1.55, 9.85), "lens": 38, "samples": 28},
]
stats, est = finalize(NAME, views, ground_color=(0.15, 0.20, 0.11), sun_color=(1.0, 0.77, 0.54),
                      sky=(0.25, 0.35, 0.58), sun_energy=4.1, exposure=0.02, ground_z=-0.04, target_tris=36000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"], len(stats["materials"]))
