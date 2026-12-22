"""Phase3_CandyCottonTreeB - Lollipop Bouquet Tree.

Leaning multi-trunk candy tree: five curved cocoa-brown trunks fan out from a
root mound with spiral icing ribbons, carrying eleven flat hand-swirled
lollipop discs, an understory of scalloped pastel floss tufts, big gumdrops
and sugar blossoms.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyCottonTreeB"
ROOT = B.reset(NAME, seed=8502)

M = palette("p3tb", {
    "bark": ("ct_cocoa", 0.78, 1.0),
    "floss_rose": ("ct_rose", 0.62, 1.0),
    "floss_cream": ("ct_cream", 0.58, 1.0),
    "floss_mint": ("ct_mint", 0.58, 1.0),
    "floss_lilac": ("ct_lilac", 0.62, 1.0),
}, {
    "icing": (hx("fff1df"), 0.40, 0.0, None, 0.0, 0.3),
    "rose": (hx("ef5d86"), 0.20, 0.0, None, 0.0, 0.65),
    "lemon": (hx("ffd84d"), 0.20, 0.0, None, 0.0, 0.65),
    "mint": (hx("69d9b6"), 0.20, 0.0, None, 0.0, 0.65),
    "lilac": (hx("b48be8"), 0.20, 0.0, None, 0.0, 0.65),
    "blue": (hx("5fb9f0"), 0.20, 0.0, None, 0.0, 0.65),
    "orange": (hx("ff9c55"), 0.20, 0.0, None, 0.0, 0.65),
    "red": (hx("e0485a"), 0.25, 0.0, None, 0.0, 0.5),
    "pink": (hx("ff9fb8"), 0.25, 0.0, None, 0.0, 0.5),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "cream": (hx("fff1df"), 0.36, 0.0, None, 0.0, 0.45),
}, lite=("bark", "floss_rose", "floss_cream", "floss_mint", "floss_lilac"))


def floss_tuft(name, c, R, H, mat, seed=1, segs=22, rings=10, lobes=5, twist=2.5, amp=0.21, shear=(0.12, 0.05)):
    rng = random.Random(seed)
    cx, cy, cz = c
    p1, p2 = rng.uniform(0, TAU), rng.uniform(0, TAU)
    verts, faces = [], []
    for j in range(rings + 1):
        t = j / rings
        zz = cz + H * (t - 0.5)
        env = math.sin(PI * (0.04 + 0.94 * t)) ** 0.62 * (1 + 0.10 * math.sin(5 * t + seed))
        for k in range(segs):
            th = TAU * k / segs
            lobe = 1 + amp * math.cos(lobes * th + twist * t * PI + p1) + amp * 0.45 * math.cos((lobes * 2 + 1) * th - 1.7 * twist * t * PI + p2) + 0.05 * math.sin(9 * th + 11 * t)
            rr = R * env * lobe
            x = math.cos(th) * rr * (1 - 0.16 * t) + shear[0] * (t - 0.3) * R
            y = math.sin(th) * rr * 0.92 * (1 - 0.16 * t) + shear[1] * (t - 0.3) * R
            z = zz + 0.055 * R * math.cos(lobes * th + twist * t * PI + p1) * (1 - t)
            verts.append((cx + x, cy + y, z))
    for j in range(rings):
        for k in range(segs):
            a = j * segs + k
            b = j * segs + (k + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    faces.append(tuple(reversed(range(segs))))
    faces.append(tuple(range(rings * segs, (rings + 1) * segs)))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


# ---------------------------------------------------------------------------
# Root mound and buttress roots
# ---------------------------------------------------------------------------
B.lathe("root_mound", [(0.0, 0.0), (1.06, 0.0), (1.00, 0.10), (0.82, 0.24), (0.55, 0.36), (0.0, 0.42)], 22, M["bark"], center=(0, 0, 0), smooth=True)
for k in range(7):
    a = TAU * k / 7 + 0.3
    pts = [(math.cos(a) * 0.38, math.sin(a) * 0.38, 0.46), (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.30), (math.cos(a + 0.08) * 1.10, math.sin(a + 0.08) * 1.10, 0.13), (math.cos(a + 0.12) * 1.42, math.sin(a + 0.12) * 1.42, 0.03)]
    B.tube(f"root{k}", pts, [0.24, 0.19, 0.12, 0.04], 9, M["bark"], smooth=True)

# five leaning trunks: (base x,y, tip x,y,z, r0, r1, ribbon material)
TRUNKS = [
    ((0.08, -0.06, 0.20), (-2.62, -0.62, 6.35), 0.34, 0.100, "rose"),
    ((-0.12, 0.10, 0.20), (2.58, 0.48, 6.55), 0.35, 0.100, "lemon"),
    ((0.12, 0.18, 0.20), (0.40, 2.58, 5.55), 0.25, 0.080, "icing"),
    ((-0.12, -0.15, 0.20), (-0.40, -2.48, 6.10), 0.27, 0.085, "mint"),
    ((0.0, 0.0, 0.22), (0.16, 0.18, 8.95), 0.39, 0.085, "lilac"),
]


def trunk_pt(P0, P1, t, k=0.0):
    """Curved trunk path as a cubic Bezier that first rises then leans to the tip."""
    P0, P1 = Vector(P0), Vector(P1)
    C1 = P0 + Vector((P1.x * 0.10, P1.y * 0.10, (P1.z - P0.z) * 0.46))
    C2 = Vector((P1.x * 0.64 + 0.12 * math.sin(k * 2.7), P1.y * 0.64 + 0.10 * math.cos(k * 1.9), P1.z - 0.58))
    return P0 * (1 - t) ** 3 + C1 * 3 * (1 - t) ** 2 * t + C2 * 3 * (1 - t) * t * t + P1 * t ** 3


for i, (b, tip, r0, r1, ribmat) in enumerate(TRUNKS):
    n = 15
    pts, rad = [], []
    for k in range(n + 1):
        t = k / n
        p = trunk_pt(b, tip, t, i)
        pts.append(tuple(p))
        rad.append(r0 * (1 - t) ** 0.86 + r1 * (1 - 0.3 * t))
    B.tube(f"trunk{i}", pts, rad, 13, M["bark"], smooth=True)
    # spiral icing ribbon wound around trunk
    turns = 2.8 + (0.5 if i == 4 else 0.0) + 0.25 * (i % 2)
    rp, rr = [], []
    for k in range(61):
        t = 0.06 + 0.88 * k / 60
        p = trunk_pt(b, tip, t, i)
        pn = trunk_pt(b, tip, min(1.0, t + 0.01), i)
        tang = (pn - p).normalized()
        # horizontal side vector
        side = Vector((-tang.y, tang.x, 0.0))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = tang.cross(side).normalized()
        a = turns * TAU * (k / 60) + i * 1.3
        r_at = r0 * (1 - t) ** 0.86 + r1 * (1 - 0.3 * t)
        rp.append(tuple(p + side * math.cos(a) * r_at * 1.00 + up * math.sin(a) * r_at * 1.00))
        rr.append(0.070 * (1 - 0.34 * t))
    B.tube(f"cane_ribbon{i}", rp, rr, 7, M[ribmat], smooth=True)
    # swollen collar at the root
    B.sphere_uv(f"trunk_collar{i}", (b[0], b[1], 0.34), (r0 * 1.38, r0 * 1.38, r0 * 1.05), M["bark"], segments=14, rings=8)

# ---------------------------------------------------------------------------
# Lollipop discs: lathe candy discs rotated to face along their outward normal
# ---------------------------------------------------------------------------
ZUP = Vector((0, 0, 1))


def lollipop(name, center, normal, r, thick, mat, spiral_mat, turns=2.7, segs=24, spiral_pts=40, knob=True):
    C0 = Vector(center)
    N = Vector(normal).normalized()
    obj = B.lathe(name + "_disc", [(0.0, -thick / 2), (r * 0.93, -thick / 2), (r, -thick * 0.28), (r, thick * 0.28), (r * 0.93, thick / 2), (0.0, thick / 2)], segs, M[mat], center=(0, 0, 0), smooth=False)
    R = ZUP.rotation_difference(N).to_matrix().to_4x4()
    obj.data.transform(Matrix.Translation(C0) @ R)
    obj.data.update()
    U = N.cross(Vector((0, 1, 0.001))).normalized() if abs(N.y) < 0.98 else N.cross(Vector((1, 0, 0))).normalized()
    V = N.cross(U).normalized()
    for sg in (-1, 1):
        pts, rad = [], []
        for k in range(spiral_pts + 1):
            t = k / spiral_pts
            a = t * turns * TAU + (0.4 if sg > 0 else 2.4)
            rr = r * 0.88 * (1 - t * 0.94) + 0.02
            pts.append(tuple(C0 + (U * math.cos(a) + V * math.sin(a)) * rr + N * sg * (thick * 0.5 + 0.042)))
            rad.append(0.040 * r * (1 - 0.42 * t) + 0.007)
        B.tube(f"{name}_swirl{sg}", pts, rad, 7, M[spiral_mat], smooth=True)
    # rim piping
    B.ring_torus(name + "_rim", (0, 0, 0), r, thick * 0.30, M[spiral_mat], segments=segs, sides=7, axis="Z").data.transform(Matrix.Translation(C0) @ R)
    if knob:
        B.sphere_uv(name + "_knob", tuple(C0 + N * (thick * 0.5 + 0.085)), (0.11, 0.11, 0.11), M["gold"], segments=12, rings=7)


for i in range(14):
    o = bpy.data.objects.get(f"lollipop_{i}_rim")
    if o is not None:
        o.data.update()

# NOTE: B.ring_torus returns a mesh built at the origin with the given radii, so the transform above works.
DISCS = [
    # name, center, normal, radius, thick, disc material, spiral material
    ("top", (0.18, 0.22, 9.12), (0.20, 0.30, 0.93), 1.46, 0.20, "rose", "icing"),
    ("left", (-2.72, -0.62, 6.92), (-0.62, -0.06, 0.78), 1.20, 0.18, "lemon", "rose"),
    ("right", (2.70, 0.40, 7.08), (0.64, 0.16, 0.75), 1.24, 0.18, "mint", "lilac"),
    ("front", (0.45, 2.72, 6.05), (0.16, 0.74, 0.65), 1.00, 0.16, "lilac", "icing"),
    ("back", (-0.46, -2.68, 6.62), (-0.14, -0.74, 0.65), 1.06, 0.17, "orange", "icing"),
    ("mid_left", (-1.90, 1.28, 7.62), (-0.52, 0.50, 0.69), 0.90, 0.15, "blue", "lemon"),
    ("mid_right", (1.42, -1.36, 7.68), (0.42, -0.54, 0.72), 0.88, 0.15, "pink", "mint"),
    ("low_left", (-2.42, 1.54, 5.72), (-0.60, 0.46, 0.65), 0.74, 0.14, "red", "icing"),
    ("low_right", (2.34, -1.38, 6.02), (0.56, -0.44, 0.70), 0.76, 0.14, "rose", "cream"),
    ("center_low", (0.30, 0.78, 8.02), (0.24, 0.48, 0.84), 0.86, 0.15, "lemon", "mint"),
    ("low_front", (-1.18, 2.18, 5.55), (-0.34, 0.62, 0.70), 0.70, 0.13, "mint", "rose"),
]
for i, (tag, c, nrm, r, th, mat, sp) in enumerate(DISCS):
    lollipop(f"lollipop_{i}_{tag}", c, nrm, r, th, mat, sp, turns=1.65 + 0.18 * (i % 3), segs=24 if r > 0.8 else 20, spiral_pts=38 if r > 0.8 else 30)

# short stalk connectors under the outer discs
for i, (tag, c, nrm, r, th, mat, sp) in enumerate(DISCS):
    if tag in ("top",):
        continue
    cc = Vector(c)
    # small sugar knob cluster where disc meets stalk
    for k in range(3):
        a = TAU * k / 3 + i * 1.1
        off = Vector((math.cos(a) * r * 0.42, math.sin(a) * r * 0.42, -r * 0.28))
        B.sphere_uv(f"lolli_cradle_{i}_{k}", tuple(cc + off), (r * 0.22, r * 0.22, r * 0.20), M["bark"], segments=12, rings=7)

# ---------------------------------------------------------------------------
# Cotton-floss understory tufts + gumdrop buds + blossoms
# ---------------------------------------------------------------------------
TUFL = [
    ((0.10, 0.18, 8.45), 1.52, 1.06, "floss_lilac", 0.11),
    ((-1.95, 0.25, 7.15), 1.22, 0.92, "floss_cream", 0.14),
    ((1.95, -0.20, 7.20), 1.22, 0.92, "floss_rose", 0.13),
    ((0.35, 1.92, 6.50), 1.02, 0.82, "floss_mint", 0.13),
    ((-0.35, -1.85, 6.95), 1.05, 0.84, "floss_cream", 0.12),
    ((-1.50, 1.20, 7.05), 0.95, 0.78, "floss_mint", 0.14),
    ((1.42, -1.28, 7.15), 0.96, 0.80, "floss_lilac", 0.13),
    ((0.28, 0.22, 8.94), 1.28, 0.92, "floss_cream", 0.11),
    ((-2.55, 1.12, 6.10), 0.80, 0.68, "floss_rose", 0.14),
    ((2.48, -1.02, 6.30), 0.80, 0.68, "floss_mint", 0.14),
]
for i, (c, R, H, mat, sh) in enumerate(TUFL):
    floss_tuft(f"floss_tuft{i}", c, R, H, M[mat], seed=70 + i, lobes=5 + i % 2, twist=2.4 + 0.3 * (i % 3), shear=(sh * (1 if i % 2 else -1), sh * 0.6))


def loaf_gumdrop(name, pos, r, mat, hscale=1.10):
    x, y, z = pos
    B.lathe(name, [(0.0, 0.0), (r * 0.84, 0.0), (r * 1.02, r * 0.28), (r * 1.00, r * 0.55), (r * 0.86, r * 0.92), (r * 0.56, r * 1.30), (0.0, r * 1.68 * hscale)], 12, M[mat], center=(x, y, z), smooth=True)


GUMS = [
    ((-2.92, 0.98, 5.76), 0.32, "red"), ((2.86, -0.92, 6.10), 0.31, "lemon"), ((-1.92, 2.52, 5.56), 0.26, "mint"),
    ((1.42, 2.42, 5.48), 0.25, "lilac"), ((1.98, -2.02, 5.86), 0.30, "orange"), ((-1.22, -2.22, 6.12), 0.28, "pink"),
    ((0.72, 0.96, 8.80), 0.26, "red"), ((-0.80, 0.70, 8.52), 0.24, "lemon"), ((0.92, -0.55, 8.42), 0.25, "mint"),
    ((-0.92, -0.72, 8.82), 0.27, "rose"), ((1.02, 0.72, 5.02), 0.20, "lemon"), ((-1.02, -0.62, 4.66), 0.21, "mint"),
    ((0.25, -1.24, 5.08), 0.22, "red"), ((0.0, 0.42, 4.50), 0.19, "orange"),
]
for i, (p, r, mm) in enumerate(GUMS):
    loaf_gumdrop(f"gumdrop{i}", p, r, mm, hscale=1.25)
# gumdrop ring around the root mound
for i in range(9):
    a = TAU * i / 9 + 0.2
    rr = 1.22 if i % 2 == 0 else 1.42
    loaf_gumdrop(f"root_gum{i}", (math.cos(a) * rr, math.sin(a) * rr, 0.06), 0.24 + 0.05 * (i % 2), ["red", "mint", "lemon", "lilac", "orange", "pink"][i % 6], hscale=1.1)

# sugar blossoms scattered over the floss
BLOSSOMS = [
    ((-2.28, 0.72, 7.52), 0.25, "pink"), ((2.18, 0.22, 7.62), 0.25, "lemon"), ((0.68, 2.02, 6.98), 0.22, "orange"),
    ((-0.78, -1.78, 7.36), 0.22, "lemon"), ((-1.84, 1.48, 7.46), 0.22, "pink"), ((1.78, -1.48, 7.50), 0.22, "blue"),
    ((0.55, 0.55, 9.16), 0.25, "orange"), ((-0.62, 0.15, 9.02), 0.23, "pink"), ((1.48, 0.72, 8.62), 0.22, "red"),
    ((-1.42, -0.38, 8.58), 0.22, "lemon"),
]
for i, (p, r, mm) in enumerate(BLOSSOMS):
    C.rosette(f"blossom{i}", p, r, M[mm], M["gold"], petals=6, normal=(p[0] * 0.18, p[1] * 0.18 + 0.12, 0.95))
# dangling sugar threads with little gumball drops from the outer discs
for i, (x0, y0, z0, ln, mm) in enumerate(((-3.05, -0.25, 6.30, 1.05, "red"), (3.02, 0.32, 6.42, 0.95, "mint"), (0.65, 2.75, 5.55, 0.85, "lemon"), (-0.62, -2.72, 5.95, 1.15, "lilac"))):
    pts = [(x0 + 0.09 * math.sin(2.0 * k + i), y0 + 0.06 * math.cos(1.5 * k + i), z0 - ln * k / 6) for k in range(7)]
    B.tube(f"dangle_thread{i}", pts, 0.022, 6, M["icing"], smooth=True)
    B.sphere_uv(f"dangle_ball{i}", pts[-1], (0.13, 0.13, 0.135), M[mm], segments=14, rings=8)
    B.ring_torus(f"dangle_ring{i}", pts[-1], 0.13, 0.028, M["icing"], segments=16, sides=6, axis="Z")

scale_xy(1.10, 1.0)
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.transform(Matrix.Translation((0.0, 0.0, 0.075)))
views = [
    {"name": "hero", "pos": (11.8, 17.8, 6.6), "target": (0.0, 0.0, 5.05), "lens": 40},
    {"name": "canopy_detail", "pos": (7.4, 9.8, 9.8), "target": (0.0, 0.1, 7.6), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.31, 0.19), sun_color=(1.0, 0.86, 0.72),
                      sky=(0.48, 0.60, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.04, target_tris=29000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
