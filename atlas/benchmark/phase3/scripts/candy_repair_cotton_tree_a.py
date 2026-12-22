"""Phase3_CandyCottonTreeA - Floss Willow.

Tall branching candy-floss tree: gnarled, spirally ridged cocoa trunk with
buttress roots, seven real forked branches, sixteen hand-tuned scalloped
floss clumps (rose/cream/mint/lilac) and hanging wrapped candy pods on
spun-sugar threads.
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyCottonTreeA"
ROOT = B.reset(NAME, seed=8501)

M = palette("p3ta", {
    "bark": ("ct_cocoa", 0.78, 1.0),
    "bark2": ("ct_wafer", 0.72, 1.0),
    "floss_rose": ("ct_rose", 0.62, 1.0),
    "floss_cream": ("ct_cream", 0.58, 1.0),
    "floss_mint": ("ct_mint", 0.58, 1.0),
    "floss_lilac": ("ct_lilac", 0.62, 1.0),
}, {
    "icing": (hx("fff1df"), 0.42, 0.0, None, 0.0, 0.2),
    "thread": (hx("ffd9e2"), 0.35, 0.0, None, 0.0, 0.25),
    "thread_mint": (hx("c7f1df"), 0.35, 0.0, None, 0.0, 0.25),
    "gold": (hx("f2c75c"), 0.25, 0.82),
    "red": (hx("e0485a"), 0.30, 0.0, None, 0.0, 0.35),
    "pink": (hx("ff9fb8"), 0.34, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe374"), 0.32, 0.0, None, 0.0, 0.35),
    "lime": (hx("a8dc6e"), 0.32, 0.0, None, 0.0, 0.35),
    "mint": (hx("8fe3cf"), 0.32, 0.0, None, 0.0, 0.35),
    "lilac": (hx("c7a3ec"), 0.32, 0.0, None, 0.0, 0.35),
}, lite=("bark", "bark2", "floss_rose", "floss_cream", "floss_mint", "floss_lilac"))


def trunk_axis(z):
    return (0.16 * math.sin(0.72 * z + 0.3) + 0.07 * math.sin(1.6 * z), 0.14 * math.cos(0.62 * z + 0.1) + 0.06 * math.sin(1.3 * z + 0.6), z)


def floss_clump(name, c, R, H, mat, seed=1, segs=26, rings=13, lobes=5, twist=2.6, amp=0.20, shear=(0.15, 0.05), tilt=0.0):
    """Scalloped, tapered cotton-candy tuft: a wispy spindle, not a sphere."""
    rng = random.Random(seed)
    cx, cy, cz = c
    ph1, ph2 = rng.uniform(0, TAU), rng.uniform(0, TAU)
    verts, faces = [], []
    for j in range(rings + 1):
        t = j / rings
        # flatter bottom, long taper to a soft peak
        zz = cz + H * (t - 0.5) * (0.92 + 0.08 * t)
        env = (math.sin(PI * (0.04 + 0.94 * t)) ** 0.62) * (1.0 + 0.10 * math.sin(5.0 * t + seed))
        for k in range(segs):
            th = TAU * k / segs
            lobe = 1.0 + amp * math.cos(lobes * th + twist * t * PI + ph1) + amp * 0.45 * math.cos((lobes * 2 + 1) * th - twist * 1.7 * t * PI + ph2) + 0.05 * math.sin(9 * th + 11 * t)
            rr = R * env * lobe
            pinch = 1.0 - 0.18 * t
            x = math.cos(th) * rr * pinch + shear[0] * (t - 0.3) * R
            y = math.sin(th) * rr * 0.92 * pinch + shear[1] * (t - 0.3) * R
            z = zz + tilt * x + 0.055 * R * math.cos(lobes * th + twist * t * PI + ph1) * (1 - t)
            verts.append((cx + x, cy + y, z))
    for j in range(rings):
        for k in range(segs):
            a = j * segs + k
            b = j * segs + (k + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    faces.append(tuple(reversed(range(segs))))
    faces.append(tuple(range(rings * segs, (rings + 1) * segs)))
    obj = B.mesh_obj(name, verts, faces, mat, smooth=True)
    # soften cadence: taper top ring to a wisp by merging? kept as a small cap
    return obj


# ---------------------------------------------------------------------------
# Gnarled trunk, buttress roots and spiral bark ridges
# ---------------------------------------------------------------------------
zs = [0.0, 0.25, 0.7, 1.2, 1.75, 2.3, 2.85, 3.4, 3.9, 4.35, 4.8, 5.25, 5.65]
tr = [0.62, 0.56, 0.50, 0.46, 0.43, 0.40, 0.37, 0.34, 0.30, 0.27, 0.24, 0.19, 0.11]
tp = [trunk_axis(z) for z in zs]
B.tube("trunk", tp, tr, 18, M["bark"], smooth=True)
# buttress root flares
for k in range(6):
    a = TAU * k / 6 + 0.25
    r0 = 0.92
    pts = [(math.cos(a + 0.10) * 0.30, math.sin(a + 0.10) * 0.30, 0.72), (math.cos(a + 0.06) * 0.62, math.sin(a + 0.06) * 0.62, 0.42), (math.cos(a) * 0.96, math.sin(a) * 0.96, 0.18), (math.cos(a - 0.04) * 1.30, math.sin(a - 0.04) * 1.30, 0.055), (math.cos(a - 0.08) * 1.58, math.sin(a - 0.08) * 1.58, 0.015)]
    B.tube(f"root{k}", pts, [0.26, 0.22, 0.17, 0.11, 0.045], 10, M["bark"], smooth=True)
    B.sphere_uv(f"root_bead{k}", (pts[-1][0], pts[-1][1], 0.055), (0.10, 0.10, 0.06), M["bark2"], segments=10, rings=6)
# three twisting spiral bark ropes up the trunk
for r_i in range(3):
    phase = TAU * r_i / 3
    pts, rr = [], []
    for k in range(37):
        z = 0.28 + (5.15 - 0.28) * k / 36
        t = z / 5.5
        ax = trunk_axis(z)
        rad_at = 0.58 * (1 - t) ** 0.66 + 0.03
        a = phase + z * 1.42 + 0.24 * math.sin(z * 1.7)
        rr_k = rad_at * 0.93
        pts.append((ax[0] + math.cos(a) * rr_k, ax[1] + math.sin(a) * rr_k, z))
        rr.append(0.105 * (1 - t * 0.55) * (0.8 + 0.2 * math.sin(k * 0.8 + r_i)))
    B.tube(f"bark_ridge{r_i}", pts, rr, 7, M["bark2"], smooth=True)
# swollen burl knots
for i, (bz, ba, bs) in enumerate(((1.65, 0.8, 0.16), (2.45, 2.9, 0.19), (3.25, 4.9, 0.15), (4.05, 1.9, 0.14), (0.95, 4.0, 0.15))):
    ax = trunk_axis(bz)
    rr_b = 0.45 * (1 - bz / 5.5) ** 0.62 + 0.12
    B.ico_blob(f"burl{i}", (ax[0] + math.cos(ba) * rr_b * 0.88, ax[1] + math.sin(ba) * rr_b * 0.88, bz), (bs * 1.15, bs, bs * 1.25), 90 + i, M["bark2"], subdiv=2, amount=0.17, smooth=True, freq=1.4)

# ---------------------------------------------------------------------------
# Branches
# ---------------------------------------------------------------------------
BR = [
    # azimuth, attach height, reach horizontal, tip z, tip radius, start radius
    (2.90, 3.05, 2.30, 7.35, 0.235),
    (0.35, 3.45, 2.30, 7.45, 0.250),
    (-1.38, 3.15, 2.05, 7.35, 0.225),
    (-2.55, 3.75, 2.85, 6.95, 0.240),
    (1.62, 3.70, 2.75, 7.05, 0.235),
    (0.12, 4.25, 2.15, 7.35, 0.215),
    (3.65, 4.45, 2.20, 7.30, 0.210),
]
for i, (az, hz, reach, tipz, r0) in enumerate(BR):
    p0 = Vector(trunk_axis(hz))
    dx, dy = math.cos(az), math.sin(az)
    pm = p0 + Vector((dx * reach * 0.52, dy * reach * 0.52, 1.05 + 0.15 * (i % 3)))
    p1 = Vector((dx * reach * 1.04, dy * reach * 1.04, tipz))
    pts, rad = [], []
    for k in range(11):
        t = k / 10
        p = p0 * (1 - t) ** 2 + pm * (2 * (1 - t) * t) + p1 * t * t
        # knotty wiggle
        p += Vector((0.10 * math.sin(6.3 * t + i), 0.10 * math.cos(5.1 * t + i * 1.7), 0.08 * math.sin(7.2 * t + i * 0.8))) * math.sin(PI * t)
        pts.append(tuple(p))
        rad.append(r0 * (1 - t) ** 0.82 + 0.035)
    B.tube(f"branch{i}", pts, rad, 11, M["bark"], smooth=True)
    # collar knot at branch base
    B.sphere_uv(f"branch_collar{i}", (p0.x + dx * 0.20, p0.y + dy * 0.20, hz + 0.02), (r0 * 1.25, r0 * 1.25, r0 * 1.05), M["bark"], segments=12, rings=8)
    # forks
    for fi, (ft, fang, flen, fup) in enumerate(((0.52, 0.72, 1.36, 0.85), (0.70, -0.78, 1.12, 0.70))):
        kt = min(10, int(ft * 10))
        fp = Vector(pts[kt])
        fa = az + fang
        f1 = fp + Vector((math.cos(fa) * flen, math.sin(fa) * flen, fup))
        fm = fp + Vector((math.cos(fa) * flen * 0.55, math.sin(fa) * flen * 0.55, fup * 0.82 + 0.15))
        fpts = [tuple(fp.lerp(fm, s) + (fm.lerp(f1, s) - fm) * s) for s in [k2 / 7 for k2 in range(8)]]
        B.tube(f"fork{i}_{fi}", fpts, [0.095 * (1 - s) ** 0.8 + 0.024 for s in [k2 / 7 for k2 in range(8)]], 8, M["bark"], smooth=True)
        # tiny twig
        tw0 = fp.lerp(fm, 0.6)
        tdir = fa + (0.9 if fi == 0 else -0.9)
        B.tube(f"twig{i}_{fi}", [tuple(tw0), (tw0.x + math.cos(tdir) * 0.30, tw0.y + math.sin(tdir) * 0.30, tw0.z + 0.34), (tw0.x + math.cos(tdir) * 0.44, tw0.y + math.sin(tdir) * 0.44, tw0.z + 0.74)], [0.048, 0.036, 0.018], 6, M["bark"], smooth=True)
# central leaders into the crown
for i, (az2, reach, tipz) in enumerate(((0.8, 0.9, 8.35), (3.9, 0.9, 8.25), (2.1, 0.6, 8.85))):
    p0 = Vector(trunk_axis(4.65 + 0.18 * i))
    p1 = Vector((math.cos(az2) * reach, math.sin(az2) * reach, tipz))
    pm = p0 + Vector((math.cos(az2) * reach * 0.35, math.sin(az2) * reach * 0.35, 1.20))
    pts = [tuple(p0 * (1 - t) ** 2 + pm * 2 * (1 - t) * t + p1 * t * t) for t in [k / 8 for k in range(9)]]
    B.tube(f"leader{i}", pts, [0.19 * (1 - t) ** 0.8 + 0.03 for t in [k / 8 for k in range(9)]], 10, M["bark"], smooth=True)

# ---------------------------------------------------------------------------
# Layered scalloped floss crown
# ---------------------------------------------------------------------------
CLUMPS = [
    ((0.0, -0.10, 9.08), 1.74, 1.22, "floss_rose", 0.10, 0.0),
    ((-2.05, 0.40, 8.10), 1.36, 1.06, "floss_cream", 0.16, 0.0),
    ((1.92, 0.72, 8.18), 1.40, 1.08, "floss_lilac", 0.14, 0.0),
    ((0.28, -1.88, 8.18), 1.34, 1.02, "floss_mint", 0.15, 0.0),
    ((-1.34, -1.48, 7.70), 1.28, 0.96, "floss_rose", 0.17, 0.0),
    ((1.22, -1.52, 7.58), 1.24, 0.92, "floss_cream", 0.15, 0.0),
    ((-2.66, 0.22, 7.34), 1.06, 0.90, "floss_mint", 0.16, 0.0),
    ((2.56, -0.10, 7.44), 1.06, 0.86, "floss_rose", 0.17, 0.0),
    ((0.24, 2.02, 7.78), 1.36, 1.00, "floss_mint", 0.14, 0.0),
    ((-1.24, 1.55, 7.42), 1.16, 0.90, "floss_lilac", 0.16, 0.0),
    ((1.46, 1.48, 7.54), 1.14, 0.88, "floss_cream", 0.15, 0.0),
    ((0.10, 0.45, 8.82), 1.60, 1.06, "floss_cream", 0.13, 0.0),
    ((-3.08, 0.88, 6.74), 0.90, 0.80, "floss_cream", 0.16, 0.0),
    ((3.02, 0.62, 6.84), 0.90, 0.80, "floss_mint", 0.14, 0.0),
    ((-0.88, 2.46, 6.94), 1.00, 0.85, "floss_rose", 0.15, 0.0),
    ((1.90, 2.04, 6.94), 0.95, 0.80, "floss_lilac", 0.15, 0.0),
    ((-2.25, -0.62, 8.42), 1.18, 0.94, "floss_rose", 0.14, 0.0),
    ((2.36, -0.72, 8.15), 1.12, 0.92, "floss_cream", 0.14, 0.0),
    ((0.38, 0.22, 9.38), 1.36, 1.10, "floss_lilac", 0.13, 0.0),
]
for i, (c, R, H, mat, shear, tilt) in enumerate(CLUMPS):
    floss_clump(f"floss{i:02d}", c, R, H * 1.24, M[mat], seed=31 + i, segs=28, rings=12, lobes=5 + i % 3, twist=1.45 + 0.25 * (i % 3), amp=0.145, shear=(shear * (1 if i % 2 else -1), shear * 0.6), tilt=0.0)
# smaller bridging tufts that knit the clumps into one cloud mass
rng = random.Random(9)
for i in range(14):
    a = rng.uniform(0, TAU)
    r = rng.uniform(1.1, 2.35)
    z = rng.uniform(7.35, 8.75)
    mat = ["floss_cream", "floss_rose", "floss_mint", "floss_lilac"][i % 4]
    floss_clump(f"tuft{i:02d}", (math.cos(a) * r, math.sin(a) * r * 0.9, z), rng.uniform(0.62, 0.86), rng.uniform(0.68, 0.90), M[mat], seed=210 + i, segs=20, rings=9, lobes=5, twist=1.8, amp=0.16, shear=(0.12, 0.05))

# ---------------------------------------------------------------------------
# Hanging wrapped candy pods on spun-sugar threads + wind-blown wisps
# ---------------------------------------------------------------------------
def candy_pod(name, p, s, mat, wrap="icing"):
    x, y, z = p
    B.sphere_uv(name + "_body", (x, y, z), (0.16 * s, 0.125 * s, 0.175 * s), M[mat], segments=16, rings=9)
    for sg in (-1, 1):
        B.sphere_uv(f"{name}_wrap{sg}", (x + sg * 0.165 * s, y, z + 0.015 * sg * s), (0.115 * s, 0.075 * s, 0.078 * s), M[wrap], segments=12, rings=7)
        B.tube(f"{name}_twist{sg}", [(x + sg * 0.245 * s, y, z), (x + sg * 0.30 * s, y + 0.02 * s, z + 0.06 * s * sg), (x + sg * 0.335 * s, y + 0.035 * s, z + 0.035 * s * sg)], [0.042 * s, 0.036 * s, 0.02 * s], 6, M[wrap], smooth=True)
    # sugar pearl band
    B.ring_torus(name + "_band", (x, y, z), 0.166 * s, 0.018 * s, M["gold"], segments=18, sides=6, axis="X")


pods = [
    ((-2.75, 0.70, 5.95), 1.05, "pink"), ((2.88, 0.25, 6.05), 1.10, "red"), ((-1.18, 1.80, 6.10), 0.95, "lemon"),
    ((1.62, 1.52, 5.98), 0.90, "mint"), ((-0.72, -1.96, 6.25), 1.0, "lilac"), ((2.22, -0.82, 6.40), 0.95, "pink"),
    ((0.42, 2.42, 5.92), 0.88, "red"), ((-2.92, 0.20, 5.72), 0.85, "lemon"), ((3.25, 0.55, 5.70), 0.82, "lilac"),
    ((0.88, -0.52, 6.18), 0.92, "lemon"), ((-0.22, -2.28, 5.80), 0.80, "mint"),
]
for i, (p, s, mm) in enumerate(pods):
    top = (p[0] + 0.06 * math.sin(i * 1.9), p[1] + 0.05 * math.cos(i * 1.3), p[2] + 0.75 + 0.35 * (i % 3) / 2)
    mid = (p[0] + 0.05 * math.sin(i * 2.4 + 0.6), p[1] + 0.04 * math.cos(i * 1.7), (p[2] + 0.18 + top[2]) / 2)
    B.tube(f"pod_thread{i}", [top, mid, (p[0], p[1], p[2] + 0.20)], [0.020, 0.018, 0.016], 6, M["thread" if i % 2 else "thread_mint"], smooth=True)
    B.sphere_uv(f"pod_anchor{i}", top, (0.055, 0.055, 0.07), M["icing"], segments=8, rings=5)
    B.sphere_uv(f"pod_knot{i}", (p[0], p[1], p[2] + 0.20), (0.05, 0.05, 0.045), M["gold"], segments=8, rings=5)
    candy_pod(f"pod{i}", p, s, mm, wrap="icing")
# long curling spun-sugar threads escaping from the canopy
for i, (a, r, z, mm) in enumerate(((0.6, 2.55, 7.0, "thread"), (2.4, 2.35, 6.85, "thread_mint"), (4.3, 2.5, 6.9, "thread"), (5.6, 2.2, 7.15, "thread_mint"), (3.3, 2.85, 7.25, "thread"), (1.45, 2.7, 7.05, "thread_mint"))):
    sx, sy = math.cos(a) * r, math.sin(a) * r * 0.9
    pts = [(sx + 0.16 * math.sin(1.9 * k + i), sy + 0.12 * math.cos(1.4 * k + i * 2), z - k * 0.22 + 0.10 * math.sin(k * 1.2 + i)) for k in range(9)]
    B.tube(f"spun_wisp{i}", pts, [0.034 * (1 - 0.07 * k) for k in range(9)], 6, M[mm], smooth=True)
    B.sphere_uv(f"spun_wisp_bead{i}", pts[-1], (0.065, 0.065, 0.075), M["icing"], segments=10, rings=6)
# little blossom biscuits nestled in the top fluff
for i, (c, mm) in enumerate((((-2.28, 0.64, 8.72), "pink"), ((2.05, 0.96, 8.80), "lemon"), ((0.55, -1.95, 8.62), "pink"), ((-0.95, 1.76, 8.05), "lemon"), ((2.42, -0.55, 8.36), "pink"), ((0.35, 2.35, 8.12), "lemon"))):
    C.rosette(f"blossom{i}", c, 0.24, M[mm], M["gold"], petals=6, normal=(c[0] * 0.35, c[1] * 0.35 + 0.25, 0.9))

for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.transform(Matrix.Translation((0.0, 0.0, 0.135)))
views = [
    {"name": "hero", "pos": (12.2, 17.2, 6.2), "target": (0.0, 0.0, 5.25), "lens": 40},
    {"name": "canopy_detail", "pos": (7.2, 9.4, 9.0), "target": (0.0, 0.0, 7.5), "lens": 40},
]
stats, est = finalize(NAME, views, ground_color=(0.24, 0.31, 0.19), sun_color=(1.0, 0.86, 0.72),
                      sky=(0.48, 0.60, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.04, target_tris=34200)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
