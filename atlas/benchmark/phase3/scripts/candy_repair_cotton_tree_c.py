"""Phase3_CandyCottonTreeC - Waffle Soft-Serve Tree.

Caramel/waffle tree: a stout twisted toffee trunk glazed with caramel sauce,
eight licorice branches with spiral ridges, eleven tilted fluted wafer-swirl
cones filled with soft-serve peaks, sugar blossoms and licorice whip tendrils.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyCottonTreeC"
ROOT = B.reset(NAME, seed=8503)

M = palette("p3tc", {
    "toffee": ("ct_cocoa", 0.72, 1.0),
    "wafer": ("ct_wafer", 0.70, 1.0),
    "cream": ("ct_cream", 0.55, 1.0),
    "rose": ("ct_rose", 0.58, 1.0),
}, {
    "licorice": (hx("2e1a22"), 0.30, 0.0, None, 0.0, 0.45),
    "licorice_hi": (hx("51303c"), 0.34, 0.0, None, 0.0, 0.35),
    "caramel": (hx("d98a3c"), 0.16, 0.0, None, 0.0, 0.65),
    "caramel_light": (hx("f0b766"), 0.22, 0.0, None, 0.0, 0.55),
    "vanilla": (hx("fff1df"), 0.36, 0.0, None, 0.0, 0.35),
    "mint": (hx("96e3cc"), 0.32, 0.0, None, 0.0, 0.4),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "red": (hx("e0485a"), 0.27, 0.0, None, 0.0, 0.45),
    "pink": (hx("ff9fb8"), 0.30, 0.0, None, 0.0, 0.4),
    "lemon": (hx("ffe374"), 0.30, 0.0, None, 0.0, 0.4),
    "icing": (hx("fff1df"), 0.40, 0.0, None, 0.0, 0.25),
}, lite=("toffee", "wafer", "cream", "rose"))


def trunk_axis(z):
    return (0.20 * math.sin(0.62 * z + 0.2) + 0.07 * math.sin(1.5 * z), 0.16 * math.cos(0.58 * z + 0.3) + 0.06 * math.sin(1.2 * z + 0.5), z)


ZUP = Vector((0, 0, 1))


def xform(obj, center, axis):
    N = Vector(axis).normalized()
    R = ZUP.rotation_difference(N).to_matrix().to_4x4()
    obj.data.transform(Matrix.Translation(Vector(center)) @ R)
    obj.data.update()
    return R


# ---------------------------------------------------------------------------
# Caramel puddle, roots and trunk
# ---------------------------------------------------------------------------
B.lathe("caramel_puddle", [(0.0, 0.0), (1.34, 0.0), (1.30, 0.035), (1.12, 0.075), (0.78, 0.105), (0.42, 0.075), (0.0, 0.06)], 26, M["caramel"], center=(0, 0, 0), smooth=True)
for k in range(3):
    a = 0.5 + k * 2.2
    B.sphere_uv(f"sauce_lobe{k}", (math.cos(a) * 1.18, math.sin(a) * 1.18, 0.04), (0.32, 0.22, 0.045), M["caramel"], segments=16, rings=8)
B.lathe("root_collar", [(0.0, 0.0), (0.98, 0.0), (0.92, 0.12), (0.72, 0.28), (0.46, 0.42), (0.0, 0.44)], 20, M["toffee"], center=(0, 0, 0.03), smooth=True)
zs = [0.0, 0.32, 0.8, 1.3, 1.85, 2.4, 2.95, 3.45, 3.9, 4.3, 4.7, 5.05]
tr = [0.66, 0.61, 0.56, 0.52, 0.48, 0.44, 0.40, 0.36, 0.32, 0.28, 0.23, 0.16]
B.tube("trunk", [trunk_axis(z) for z in zs], tr, 18, M["toffee"], smooth=True)
for k in range(6):
    a = TAU * k / 6 + 0.4
    pts = [(math.cos(a + 0.10) * 0.36, math.sin(a + 0.10) * 0.36, 0.78), (math.cos(a + 0.05) * 0.68, math.sin(a + 0.05) * 0.68, 0.46), (math.cos(a) * 1.04, math.sin(a) * 1.04, 0.22), (math.cos(a - 0.04) * 1.42, math.sin(a - 0.04) * 1.42, 0.08), (math.cos(a - 0.08) * 1.76, math.sin(a - 0.08) * 1.76, 0.025)]
    B.tube(f"licorice_root{k}", pts, [0.25, 0.21, 0.16, 0.10, 0.04], 9, M["licorice"], smooth=True)
    # spiral ridge on each root
    rp = []
    for j in range(11):
        t = j / 10
        c = Vector(pts[min(3, int(t * 4))]).lerp(Vector(pts[min(4, int(t * 4) + 1)]), t * 4 - min(3, int(t * 4)))
        rp.append((c.x, c.y, c.z + 0.055 * (1 - t) + 0.04 * math.sin(t * 14 + k)))
    B.tube(f"licorice_root_ridge{k}", rp, [0.055 * (1 - 0.6 * j / 10) for j in range(11)], 6, M["licorice_hi"], smooth=True)
# wafer spiral bark ridges
for r_i in range(4):
    phase = TAU * r_i / 4 + 0.3
    pts, rr = [], []
    for k in range(35):
        z = 0.32 + (4.85 - 0.32) * k / 34
        t = z / 5.05
        ax = trunk_axis(z)
        rad_at = 0.655 * (1 - t) ** 0.70 + 0.03
        a = phase + z * 1.55 + 0.22 * math.sin(z * 1.6)
        pts.append((ax[0] + math.cos(a) * rad_at * 0.94, ax[1] + math.sin(a) * rad_at * 0.94, z))
        rr.append(0.11 * (1 - t * 0.50) * (0.8 + 0.2 * math.sin(k * 0.9 + r_i)))
    B.tube(f"wafer_ridge{r_i}", pts, rr, 7, M["wafer"], smooth=True)
# burnt sugar burls
for i, (bz, ba, bs) in enumerate(((1.35, 0.9, 0.18), (2.30, 3.2, 0.20), (3.15, 5.1, 0.17), (4.0, 1.6, 0.15), (0.8, 4.4, 0.15))):
    ax = trunk_axis(bz)
    rr_b = 0.50 * (1 - bz / 5.05) ** 0.70 + 0.13
    B.ico_blob(f"burl{i}", (ax[0] + math.cos(ba) * rr_b * 0.88, ax[1] + math.sin(ba) * rr_b * 0.88, bz), (bs * 1.2, bs, bs * 1.2), 140 + i, M["toffee"], subdiv=2, amount=0.16, smooth=True, freq=1.4)
# dripping caramel glaze running down the bark
for i, (a, ztop, zend, sag) in enumerate(((0.5, 3.55, 1.05, 0.11), (1.8, 4.05, 1.55, 0.085), (3.05, 3.15, 0.72, 0.13), (4.2, 3.85, 1.2, 0.09), (5.4, 2.75, 1.3, 0.10), (2.45, 4.45, 2.45, 0.075))):
    pts, rr = [], []
    for k in range(23):
        t = k / 22
        z = ztop + (zend - ztop) * t
        ax = trunk_axis(z)
        rad_at = 0.655 * (1 - z / 5.05) ** 0.70 + 0.055
        aa = a + 0.38 * math.sin(t * 4.2 + i) * t
        drop = 1.0 + 0.22 * math.sin(t * 13 + i)
        pts.append((ax[0] + math.cos(aa) * rad_at, ax[1] + math.sin(aa) * rad_at, z))
        rr.append(sag * (0.40 + 0.60 * math.sin(PI * (0.06 + 0.88 * t)) ** 0.8) * drop)
    B.tube(f"caramel_drip{i}", pts, rr, 9, M["caramel"], smooth=True)
    B.sphere_uv(f"caramel_drop{i}", (pts[-1][0], pts[-1][1], pts[-1][2] - 0.06), (sag * 1.05, sag * 1.05, sag * 1.35), M["caramel_light"], segments=12, rings=7)

# ---------------------------------------------------------------------------
# Licorice branches with twisted whip ridges
# ---------------------------------------------------------------------------
BR = [
    # attach z, tip xyz, start radius
    (3.15, (-2.42, 0.42, 6.18), 0.235),
    (3.42, (2.42, 0.45, 6.22), 0.240),
    (3.05, (0.42, 2.48, 5.90), 0.220),
    (3.60, (-0.40, -2.46, 6.08), 0.225),
    (3.88, (-1.64, 1.52, 6.62), 0.200),
    (3.74, (1.62, -1.46, 6.74), 0.205),
    (4.18, (1.74, 1.50, 5.60), 0.175),
    (4.02, (-1.72, -1.48, 5.72), 0.180),
    (4.50, (1.36, 0.20, 7.82), 0.165),
    (4.58, (-1.20, 0.46, 7.72), 0.160),
    (4.66, (0.10, 0.0, 7.12), 0.235),
]


def bez(P0, Pm, P1, t):
    return P0 * (1 - t) ** 2 + Pm * 2 * (1 - t) * t + P1 * t * t


for i, (hz, tip, r0) in enumerate(BR):
    p0 = Vector(trunk_axis(hz))
    p1 = Vector(tip)
    pm = p0 + Vector(((p1.x - p0.x) * 0.52, (p1.y - p0.y) * 0.52, (p1.z - p0.z) * 0.55 + 0.30))
    pts, rad = [], []
    for k in range(13):
        t = k / 12
        p = bez(p0, pm, p1, t) + Vector((0.075 * math.sin(6.5 * t + i), 0.075 * math.cos(5.2 * t + i * 1.6), 0.06 * math.sin(7.0 * t + i * 0.7))) * math.sin(PI * t)
        pts.append(tuple(p))
        rad.append(r0 * (1 - t) ** 0.80 + 0.045)
    B.tube(f"licorice_branch{i}", pts, rad, 11, M["licorice"], smooth=True)
    B.sphere_uv(f"branch_burl{i}", (p0.x + (p1.x - p0.x) * 0.06, p0.y + (p1.y - p0.y) * 0.06, hz + 0.04), (r0 * 1.3, r0 * 1.3, r0 * 1.1), M["toffee"], segments=14, rings=8)
    # licorice whip spiral wound up the branch
    turns = 4.5
    wpts, wrad = [], []
    for k in range(61):
        t = 0.08 + 0.88 * k / 60
        p = bez(p0, pm, p1, t)
        pn = bez(p0, pm, p1, min(1.0, t + 0.01))
        tang = (pn - p).normalized()
        side = tang.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(tang).normalized()
        a = turns * TAU * k / 60 + i * 1.1
        rt = r0 * (1 - t) ** 0.80 + 0.045
        wpts.append(tuple(p + side * math.cos(a) * rt * 0.92 + up * math.sin(a) * rt * 0.92))
        wrad.append(0.050 * (1 - 0.30 * t) * (1.0 if i < 6 else 0.8))
    B.tube(f"licorice_ridge{i}", wpts, wrad, 6, M["licorice_hi"], smooth=True)
    # forked twig with a curl
    ft = 0.58
    fp = Vector(pts[int(ft * 12)])
    dirv = (p1 - p0)
    sidev = Vector((-dirv.y, dirv.x, 0.0)).normalized() * (1 if i % 2 == 0 else -1)
    f1 = fp + dirv * 0.26 + sidev * 0.42 + Vector((0, 0, 0.36))
    fpts = [tuple(fp), tuple(fp.lerp(fp + dirv * 0.15 + sidev * 0.14 + Vector((0, 0, 0.15)), 0.5)), tuple(fp + dirv * 0.20 + sidev * 0.28 + Vector((0, 0, 0.34))), tuple(f1), tuple(f1 + sidev * 0.10 + Vector((0, 0, 0.18))), tuple(f1 + sidev * 0.03 + Vector((0, 0, 0.28)))]
    B.tube(f"licorice_fork{i}", fpts, [0.085, 0.072, 0.060, 0.048, 0.036, 0.022], 8, M["licorice"], smooth=True)
    B.sphere_uv(f"fork_bead{i}", fpts[-1], (0.060, 0.060, 0.065), M["caramel"], segments=10, rings=6)

# ---------------------------------------------------------------------------
# Eleven fluted wafer swirl cones filled with soft-serve peaks
# ---------------------------------------------------------------------------
CONES = [
    # name, base center, axis, R, H, cone material, swirl material, turns
    ("center", (0.10, 0.02, 7.02), (0.05, 0.08, 1.0), 1.34, 2.72, "wafer", "cream", 2.2),
    ("left", (-2.48, 0.42, 6.10), (-0.26, 0.08, 0.96), 1.05, 2.30, "toffee", "rose", 2.0),
    ("right", (2.48, 0.46, 6.16), (0.24, 0.10, 0.96), 1.06, 2.28, "wafer", "mint", 2.3),
    ("front", (0.42, 2.50, 5.90), (0.08, 0.28, 0.95), 0.98, 2.06, "toffee", "vanilla", 1.9),
    ("back", (-0.40, -2.48, 6.02), (-0.08, -0.28, 0.95), 1.00, 2.10, "wafer", "rose", 2.1),
    ("leftfront", (-1.66, 1.56, 6.72), (-0.20, 0.18, 0.96), 0.86, 1.82, "wafer", "caramel", 2.0),
    ("rightback", (1.66, -1.50, 6.82), (0.20, -0.18, 0.96), 0.88, 1.86, "toffee", "vanilla", 2.2),
    ("rightfront", (1.78, 1.54, 5.62), (0.22, 0.22, 0.94), 0.72, 1.52, "wafer", "mint", 1.8),
    ("leftback", (-1.76, -1.52, 5.72), (-0.22, -0.20, 0.95), 0.74, 1.54, "toffee", "rose", 2.0),
    ("topright", (1.42, 0.26, 7.90), (0.16, 0.04, 0.98), 0.64, 1.36, "wafer", "caramel", 1.7),
    ("topleft", (-1.26, 0.50, 7.84), (-0.14, 0.06, 0.98), 0.62, 1.32, "toffee", "cream", 1.9),
]


def swirl_cone(name, base, axis, R, H, cone_mat, swirl_mat, turns=2.1):
    # outer waffle cone with flutes tapering to the tip, hollow mouth and thick rolled rim
    prof = [(0.0, 0.0), (R * 0.07, H * 0.035), (R * 0.24, H * 0.17), (R * 0.46, H * 0.37), (R * 0.68, H * 0.58), (R * 0.86, H * 0.78), (R * 0.97, H * 0.93), (R, H), (R * 0.965, H * 1.04), (R * 0.90, H * 1.035), (R * 0.86, H * 0.95), (R * 0.86, H * 0.83), (R * 0.50, H * 0.72), (0.0, H * 0.68)]
    nfl = 11
    cone = B.lathe(name + "_cone", prof, 30, M[cone_mat], center=(0, 0, 0), smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.072 * math.cos(nfl * a + turns * 1.15 * TAU * (z / H)) * (0.25 + 0.75 * min(1.0, z / H)))
    Rm = xform(cone, base, axis)
    # rolled wafer rim
    rim = B.ring_torus(name + "_rim", (0, 0, H * 0.995), R * 0.975, R * 0.072, M[swirl_mat], segments=30, sides=7, axis="Z")
    xform(rim, base, axis)
    # piped sugar spiral around the outside
    pts, rad = [], []
    for k in range(49):
        t = k / 48
        rr = R * (0.055 + 0.935 * t ** 1.08)
        a = turns * TAU * t + 0.3
        pts.append((math.cos(a) * rr, math.sin(a) * rr, H * (t * 0.985 + 0.015)))
        rad.append(R * (0.040 * (1 - 0.30 * t)))
    sp = B.tube(name + "_spiral", pts, rad, 6, M["icing"] if cone_mat == "toffee" else M["caramel_light"], smooth=True)
    xform(sp, base, axis)
    # soft-serve swirl crown inside the cone mouth
    peak = C.sugar_peak(name + "_swirl", (0, 0, H * 0.74), R * 0.63, H * 0.66, M[swirl_mat], twist=2.3 + 0.3 * (len(name) % 2), segs=16, levels=10)
    xform(peak, base, axis)
    # second twist band on the soft-serve
    rb = B.lathe(name + "_swirl_band", [(0.0, 0.0), (R * 0.64, 0.0), (R * 0.66, H * 0.035), (R * 0.58, H * 0.06), (0.0, H * 0.06)], 24, M["icing"] if swirl_mat != "vanilla" else M["caramel_light"], center=(0, 0, H * 0.76), smooth=True)
    xform(rb, base, axis)
    # crown cherry / caramel pearl
    tip_world = Vector(base) + Vector(axis).normalized() * (H * 1.40 + 0.05)
    B.sphere_uv(name + "_cherry", tuple(tip_world), (R * 0.115, R * 0.115, R * 0.125), M[["red", "gold", "caramel"][len(name) % 3]], segments=14, rings=8)
    # wafer grid strips pressed on the lower cone (two crossing helical ribbons)
    for w, phase in enumerate((0.0, 2.15)):
        gp = []
        for k in range(33):
            t = 0.05 + 0.82 * k / 32
            rr = R * (0.055 + 0.935 * t ** 1.08) * 1.015
            a = (turns * 1.15 * TAU * t + 0.3 + phase) * (1 if w == 0 else -1)
            gp.append((math.cos(a) * rr, math.sin(a) * rr, H * t))
        g = B.tube(f"{name}_grid{w}", gp, R * 0.022, 5, M["caramel_light"] if cone_mat == "toffee" else M["icing"], smooth=True)
        xform(g, base, axis)
    return tip_world


for i, (tag, base, axis, R, H, cm, sm, turns) in enumerate(CONES):
    swirl_cone(f"cone_{i}_{tag}", base, axis, R, H, cm, sm, turns)

# little wafer curls / cones tucked around the trunk crotch
for i, (pos, ax, R, H, cm, sm) in enumerate((( (0.9, 1.05, 4.62), (0.5, 0.5, 0.72), 0.42, 0.95, "wafer", "caramel"), ((-1.05, -0.85, 4.48), (-0.5, -0.45, 0.74), 0.40, 0.90, "toffee", "vanilla"), ((1.15, -0.85, 4.38), (0.52, -0.42, 0.74), 0.37, 0.86, "wafer", "rose"), ((-1.12, 0.98, 4.52), (-0.50, 0.45, 0.74), 0.38, 0.88, "toffee", "cream"), ((-0.05, -1.36, 4.32), (-0.08, -0.62, 0.78), 0.36, 0.82, "wafer", "mint"))):
    swirl_cone(f"smallcone{i}", pos, ax, R, H, cm, sm, 1.7 + 0.2 * (i % 2))

# ---------------------------------------------------------------------------
# Sugar blossoms and licorice whip tendrils with caramel drops
# ---------------------------------------------------------------------------
BLOSSOMS = [
    ((-2.98, 0.72, 7.78), 0.25, "pink", (-0.6, 0.2, 0.75)), ((3.00, 0.80, 7.82), 0.25, "lemon", (0.6, 0.2, 0.75)),
    ((0.72, 2.94, 7.26), 0.23, "red", (0.2, 0.6, 0.75)), ((-0.64, -2.92, 7.38), 0.23, "pink", (-0.2, -0.6, 0.75)),
    ((-2.08, 1.88, 7.82), 0.22, "lemon", (-0.45, 0.42, 0.78)), ((2.10, -1.82, 7.94), 0.22, "pink", (0.45, -0.42, 0.78)),
    ((2.22, 1.92, 6.48), 0.21, "red", (0.48, 0.44, 0.76)), ((-2.22, -1.84, 6.58), 0.21, "lemon", (-0.48, -0.42, 0.76)),
    ((0.38, 0.52, 10.28), 0.25, "pink", (0.15, 0.25, 0.95)), ((-1.32, 0.60, 9.88), 0.21, "red", (-0.15, 0.10, 0.97)),
    ((1.58, 0.22, 9.76), 0.21, "lemon", (0.2, 0.05, 0.97)), ((0.62, -0.78, 9.55), 0.20, "pink", (0.22, -0.25, 0.95)),
]
for i, (p, r, mm, nrm) in enumerate(BLOSSOMS):
    C.rosette(f"blossom{i}", p, r, M[mm], M["gold"], petals=6 + (i % 2), normal=nrm)
# hanging licorice whip curls under the outer cones
for i, (p, s, mat) in enumerate((( (-2.92, 0.35, 6.14), 1.0, "caramel"), ((2.94, 0.40, 6.20), 0.95, "red"), ((0.50, 2.94, 5.92), 0.92, "gold"), ((-0.52, -2.92, 6.04), 1.0, "caramel"), ((2.22, 1.92, 5.66), 0.85, "mint"))):
    pts = [(p[0] + 0.05 * math.sin(k * 0.9 + i), p[1] + 0.04 * math.cos(k * 1.1 + i), p[2] - k * 0.21) for k in range(7)]
    pts += [(p[0] + 0.11 * math.sin(1.3 * k + i), p[1] + 0.06 * math.cos(k + i), p[2] - 1.26 - k * 0.07) for k in range(1, 7)]
    B.tube(f"whip_curl{i}", pts, [0.050 * (1 - 0.065 * k) for k in range(len(pts))], 7, M["licorice_hi"], smooth=True)
    B.sphere_uv(f"whip_drop{i}", pts[-1], (0.105 * s, 0.105 * s, 0.12 * s), M[mat], segments=14, rings=8)
    B.sphere_uv(f"whip_bead{i}", (pts[0][0], pts[0][1], pts[0][2] + 0.02), (0.065, 0.065, 0.07), M["caramel"], segments=10, rings=6)
# caramelized sugar crumbs and toffee gumdrops at the foot
for i in range(10):
    a = TAU * i / 10 + 0.35
    rr = 1.36 if i % 2 == 0 else 1.58
    x, y = math.cos(a) * rr, math.sin(a) * rr
    r = 0.16 + 0.05 * (i % 3)
    B.lathe(f"crumb{i}", [(0.0, 0.0), (r * 0.86, 0.0), (r, r * 0.34), (r * 0.86, r * 0.80), (r * 0.45, r * 1.24), (0.0, r * 1.40)], 11, M[["caramel", "caramel_light", "vanilla", "toffee"][i % 4]], center=(x, y, 0.045), smooth=True)

# re-seat the tree so its lowest root touches z=0 and scale slightly for canopy radius
minz = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices)
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.transform(Matrix.Translation((0, 0, -minz)))
scale_xy(1.02, 1.0)
views = [
    {"name": "hero", "pos": (12.8, 18.4, 6.6), "target": (0.0, 0.0, 5.35), "lens": 40},
    {"name": "canopy_detail", "pos": (7.2, 10.2, 9.6), "target": (0.0, 0.1, 7.8), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.29, 0.20), sun_color=(1.0, 0.85, 0.70),
                      sky=(0.48, 0.59, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.04, target_tris=34500)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
