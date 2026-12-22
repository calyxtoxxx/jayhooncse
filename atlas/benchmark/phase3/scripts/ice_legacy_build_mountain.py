"""Phase3_IceMountain -- the Hollow Crown, an ancient carved mountain-castle.

Replaces the primitive cone mountain at Ice local (-14,-6).  Asset-local +X is
the portal direction, Y is lateral, Z up and the origin is on the ground at the
centre.  The great cave-mouth is centred on Y=0 with its landing floor at
Z=40.0 and threshold plane at X=+26.0; placing the asset at (-14,-6) therefore
puts the threshold at Ice X=+12.0 and the landing at height 40, matching the
existing stair/landing sheet and the X~11.6 cave-threshold collider.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_legacy_build_mountain.py
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import bpy
import bmesh
from mathutils import Vector, noise

import ice_legacy_common as C
from ice_legacy_common import B, PI, TAU

NAME = "Phase3_IceMountain"
root = C.setup(NAME, seed=3310)
M = C.palette()
R = random.Random(3317)

# ---------------------------------------------------------------------------
# Raw faceted geometry accumulator (one output object per material)
# ---------------------------------------------------------------------------


class Raw:
    __slots__ = ("verts", "faces")

    def __init__(self):
        self.verts = []
        self.faces = []

    def add_verts(self, pts):
        start = len(self.verts)
        self.verts.extend(tuple(p) for p in pts)
        return list(range(start, len(self.verts)))

    def quad(self, a, b, c, d):
        self.faces.append((a, b, c, d))

    def tri(self, a, b, c):
        self.faces.append((a, b, c))


def raw_mesh(name, raw, mat, smooth=False, tile=None):
    if not raw.faces:
        return None
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in raw.verts]
    bm.verts.ensure_lookup_table()
    for f in raw.faces:
        try:
            bm.faces.new([bv[i] for i in f])
        except ValueError:
            pass
    bm.normal_update()
    return B._finish_mesh(name, bm, mat, None, smooth=smooth, uv_tile=tile)


def profile(t, knots):
    if t <= knots[0][0]:
        return knots[0][1]
    for i in range(len(knots) - 1):
        t0, s0 = knots[i]
        t1, s1 = knots[i + 1]
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0)
            f = f * f * (3 - 2 * f) * 0.45 + f * 0.55
            return s0 + (s1 - s0) * f
    return knots[-1][1]


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------------------
# Procedural crag surfaces: lofted, noise-ridged, gullied, faceted, multi-material
# ---------------------------------------------------------------------------
MAIN_KNOTS = [(0.0, 1.0), (0.06, 0.995), (0.11, 0.935), (0.16, 0.955), (0.21, 0.855), (0.27, 0.878),
              (0.33, 0.785), (0.40, 0.812), (0.46, 0.72), (0.53, 0.75), (0.60, 0.64), (0.67, 0.675),
              (0.74, 0.545), (0.81, 0.52), (0.88, 0.40), (0.93, 0.30), (0.97, 0.185), (1.0, 0.035)]
SEC_KNOTS_A = [(0.0, 1.0), (0.10, 0.97), (0.16, 0.99), (0.24, 0.83), (0.31, 0.875), (0.40, 0.74),
               (0.48, 0.79), (0.57, 0.64), (0.65, 0.675), (0.74, 0.50), (0.82, 0.43), (0.90, 0.29),
               (0.96, 0.16), (1.0, 0.035)]
SEC_KNOTS_B = [(0.0, 1.0), (0.09, 0.985), (0.15, 0.93), (0.21, 0.97), (0.28, 0.82), (0.35, 0.86),
               (0.43, 0.71), (0.50, 0.76), (0.59, 0.60), (0.66, 0.64), (0.75, 0.47), (0.83, 0.42),
               (0.91, 0.27), (0.97, 0.14), (1.0, 0.04)]
BROW_KNOTS = [(0.0, 1.0), (0.18, 0.95), (0.34, 0.84), (0.52, 0.70), (0.68, 0.53), (0.84, 0.34), (1.0, 0.05)]


def make_crag_surface(label, cx, cy, rx, ry, z0, height, seed, knots, ntheta, nz, rough=0.21,
                      summit_shift=(0.0, 0.0), twist=0.0, roy=None, n_gullies=7, gully_strength=1.0,
                      snow_bias=0.0, portal_hole=False, zjitter=0.018):
    """Return (pos(theta,t), drop_face_test) for a rugged lofted crag."""
    rr = random.Random(seed)
    ph = seed * 0.713 + 1.7
    gullies = [(rr.uniform(0, TAU), rr.uniform(0.045, 0.105), rr.uniform(0.06, 0.15) * gully_strength) for _ in range(n_gullies)]
    sx, sy = summit_shift
    roy = roy or ry

    def pos(theta, t):
        s = profile(t, knots)
        th = theta + twist * t * math.sin(1.3 + ph * 0.1)
        ct, st = math.cos(th), math.sin(th)
        n1 = noise.noise(Vector((ct * 1.65 + ph, st * 1.65 + ph * 0.37, t * height * 0.082 + ph * 0.5)))
        n2 = noise.noise(Vector((ct * 3.8 + ph * 1.9, st * 3.8 - ph * 0.4, t * height * 0.145 + ph)))
        ridged = 1.0 - abs(n2)
        factor = 1.0 + rough * (0.60 * n1 + 0.42 * (ridged * 2.0 - 1.0))
        g = 0.0
        for ga, gw, gd in gullies:
            d = ((th - ga + PI) % TAU) - PI
            g += gd * math.exp(-(d / gw) ** 2)
        factor *= 1.0 - g * (0.28 + 0.72 * math.sin(PI * min(1.0, max(0.0, t * 1.15)))) * (1.0 if t > 0.04 else 0.25)
        x = cx + sx * t * t + ct * rx * s * factor
        y = cy + sy * t * t + st * roy * s * factor
        z = z0 + height * t
        z += height * zjitter * math.sin(PI * t) * noise.noise(Vector((ct * 2.6 + ph * 0.2, st * 2.6, t * 7.3 + ph)))
        return Vector((x, y, z))

    def in_portal_void(p):
        return portal_hole and p.x > 3.5 and abs(p.y) < 11.9 and 39.3 < p.z < 67.3

    grid = [[pos(TAU * i / ntheta, j / nz) for i in range(ntheta)] for j in range(nz + 1)]
    bufs = {k: Raw() for k in ("basalt", "glacial", "deep", "snow")}
    for j in range(nz):
        t = (j + 0.5) / nz
        for i in range(ntheta):
            i2 = (i + 1) % ntheta
            p00, p01, p10, p11 = grid[j][i], grid[j][i2], grid[j + 1][i], grid[j + 1][i2]
            # skip collapsed top quads, handle fan separately
            cen = (p00 + p01 + p10 + p11) * 0.25
            if in_portal_void(cen):
                continue
            n = (p01 - p00).cross(p10 - p00)
            if n.length < 1e-6:
                n = (p11 - p01).cross(p10 - p01)
            n.normalize()
            nz_f = n.z
            th = TAU * (i + 0.5) / ntheta
            m = 0.5 * (math.sin(th * 3.0 + ph) + math.sin(z0 + cen.z * 0.17 + th * 2.0 - ph))
            # coherent low-frequency mineral zones rather than per-facet speckle
            zone = noise.noise(Vector((cen.x * 0.052 + ph * 0.7, cen.y * 0.052 - ph * 0.2, cen.z * 0.043 + ph * 0.4)))
            zone += 0.30 * math.sin(th * 2.0 + t * 9.0 + ph)
            # material zoning: rock faces, blue glacial ice ribs, snowfields on ledges
            snow_score = noise.noise(Vector((cen.x * 0.105 + ph, cen.y * 0.105 - ph * 0.3, cen.z * 0.085 + ph * 0.2)))
            snow_score += 0.18 * math.sin(th * 5.0 + cen.z * 0.11 + ph) + snow_bias
            key = "basalt"
            rel_top = (cen.z - z0) / max(1.0, height)
            if nz_f > 0.60 and (rel_top > 0.30 or snow_score > 0.15):
                key = "snow"
            elif nz_f > 0.34 and snow_score > 0.27 - 0.38 * max(0.0, rel_top - 0.5):
                key = "snow"
            elif nz_f < 0.31 and (zone > 0.06 or rel_top > 0.80):
                key = "deep"
            elif zone > 0.34 or (rel_top > 0.52 and zone > 0.02) or (rel_top > 0.74 and m > -0.05):
                key = "glacial"
            elif nz_f < 0.17:
                key = "basalt"
            elif zone > 0.22 and nz_f > 0.30:
                key = "deep"
            if rel_top > 0.90 and nz_f > 0.15:
                key = "snow"
            buf = bufs[key]
            a, b, c, d = buf.add_verts((p00, p01, p11, p10))
            buf.quad(a, b, c, d)
    # summit cap fan
    tip = pos(0.0, 1.0) + Vector((sx * 0.12, sy * 0.12, 0.6))
    buf = bufs["snow"]
    for i in range(ntheta):
        i2 = (i + 1) % ntheta
        a, b, c = buf.add_verts((grid[nz][i], grid[nz][i2], tip))
        buf.tri(a, b, c)
    for key, buf in bufs.items():
        raw_mesh(f"crag_{label}_{key}", buf, M[key], smooth=False, tile={"basalt": 16.0, "glacial": 15.0, "deep": 14.0, "snow": 13.0}[key])
    return pos, grid


B.set_collection("01_Crown_Massif")
POS_MAIN, GRID_MAIN = make_crag_surface("crown", -5.0, 0.0, 37.6, 37.4, 0.0, 100.5, 3311, MAIN_KNOTS, 152, 84,
                                        rough=0.225, summit_shift=(-2.5, 0.8), twist=0.38, n_gullies=8,
                                        portal_hole=True, snow_bias=0.02)

B.set_collection("02_Ridge_Peaks")
POS_W, _ = make_crag_surface("west_crown", -25.0, 3.5, 21.5, 24.5, 0.0, 93.0, 3321, SEC_KNOTS_A, 80, 42,
                             rough=0.21, summit_shift=(-3.0, 1.5), twist=-0.3, snow_bias=0.04)
POS_SW, _ = make_crag_surface("southwest_horn", -20.0, -19.0, 18.5, 16.5, 0.0, 81.0, 3323, SEC_KNOTS_B, 72, 38,
                              rough=0.215, summit_shift=(-2.2, -1.4), twist=0.25, snow_bias=0.0)
POS_NW, _ = make_crag_surface("northwest_horn", -19.0, 20.0, 17.5, 16.0, 0.0, 83.0, 3325, SEC_KNOTS_A, 72, 38,
                              rough=0.215, summit_shift=(-2.0, 1.5), twist=-0.25, snow_bias=0.03)
POS_N, _ = make_crag_surface("north_shoulder", 3.0, 15.5, 19.0, 13.0, 0.0, 74.0, 3327, SEC_KNOTS_B, 72, 36,
                             rough=0.20, summit_shift=(0.6, -1.2), twist=0.2, snow_bias=0.06)
POS_S, _ = make_crag_surface("south_shoulder", -3.0, -25.5, 20.0, 14.5, 0.0, 72.0, 3329, SEC_KNOTS_A, 72, 36,
                             rough=0.20, summit_shift=(-0.5, -2.5), twist=-0.2, snow_bias=0.0)
POS_NE, _ = make_crag_surface("northeast_crag", 4.0, 24.0, 12.0, 10.5, 0.0, 61.0, 3331, SEC_KNOTS_B, 52, 26,
                              rough=0.19, summit_shift=(1.0, 1.2), twist=0.2, n_gullies=5, snow_bias=0.03)
POS_SE, _ = make_crag_surface("southeast_crag", 4.0, -24.5, 12.0, 10.5, 0.0, 58.0, 3333, SEC_KNOTS_A, 52, 26,
                              rough=0.19, summit_shift=(1.0, -1.2), twist=-0.2, n_gullies=5, snow_bias=-0.02)
B.set_collection("03_Portal_Brow")
POS_BROW, _ = make_crag_surface("east_brow", 14.0, 0.0, 10.4, 17.2, 66.6, 31.5, 3341, BROW_KNOTS, 72, 20,
                                rough=0.165, summit_shift=(-1.0, 0.2), twist=0.16, n_gullies=4, gully_strength=0.7,
                                snow_bias=0.16, zjitter=0.014)

# ---------------------------------------------------------------------------
# Rock fins, strata slabs and snow pillows
# ---------------------------------------------------------------------------
B.set_collection("04_Fins_Strata")


def rock_fin(name, pts, spread, thick, mat, seed=1):
    rr = random.Random(seed)
    raw = Raw()
    left_b, right_b, ridge = [], [], []
    n = len(pts)
    for k, p in enumerate(pts):
        p = Vector(p)
        if k == 0:
            d = Vector(pts[1]) - p
        elif k == n - 1:
            d = p - Vector(pts[k - 1])
        else:
            d = Vector(pts[k + 1]) - Vector(pts[k - 1])
        d.z = 0
        if d.length < 1e-4:
            d = Vector((1, 0, 0))
        d.normalize()
        perp = Vector((-d.y, d.x, 0))
        w = spread * (0.72 + 0.28 * math.sin(PI * k / max(1, n - 1)))
        base = Vector((p.x, p.y, p.z - w * 0.72 - rr.uniform(0.2, 0.9)))
        left_b.append(base + perp * w)
        right_b.append(base - perp * w * rr.uniform(0.82, 1.12))
        ridge.append(p + Vector((0, 0, rr.uniform(-0.25, 0.35))))
    idx = {}
    for key, arr in (("l", left_b), ("r", right_b), ("t", ridge)):
        idx[key] = raw.add_verts(arr)
    # top ridge has thickness: two lines separated by thick/2
    top_a, top_b = [], []
    for k, p in enumerate(pts):
        d = Vector(pts[min(n - 1, k + 1)]) - Vector(pts[max(0, k - 1)])
        d.z = 0
        if d.length < 1e-4:
            d = Vector((1, 0, 0))
        d.normalize()
        perp = Vector((-d.y, d.x, 0))
        top_a.append(Vector(p) + perp * thick * 0.5 + Vector((0, 0, rr.uniform(-0.2, 0.3))))
        top_b.append(Vector(p) - perp * thick * 0.5 + Vector((0, 0, rr.uniform(-0.2, 0.3))))
    ia, ib = raw.add_verts(top_a), raw.add_verts(top_b)
    for k in range(n - 1):
        # left flank, right flank, top saddle
        raw.quad(idx["l"][k], ia[k], ia[k + 1], idx["l"][k + 1])
        raw.quad(idx["r"][k + 1], ib[k + 1], ib[k], idx["r"][k])
        raw.quad(ia[k], ib[k], ib[k + 1], ia[k + 1])
        if k % 3 == 1:
            # broken facet: split one quad with a chipped triangular face
            m0 = (Vector(left_b[k]) + Vector(ridge[k]) + Vector(left_b[k + 1]) + Vector(ridge[k + 1])) * 0.25
            raw.quad(idx["l"][k], ia[k], ia[k + 1], idx["l"][k + 1])
    # close ends
    raw.tri(idx["l"][0], idx["r"][0], ia[0])
    raw.tri(idx["l"][0], ia[0], ib[0])
    raw.tri(idx["l"][0], ib[0], idx["r"][0])
    raw.tri(idx["l"][-1], ia[-1], idx["r"][-1])
    raw.tri(idx["l"][-1], ib[-1], ia[-1])
    raw.tri(idx["r"][-1], ib[-1], ib[-1])
    raw_mesh(name, raw, mat, smooth=False, tile=10.0)


FIN_SPECS = [
    # theta, t_hi, t_lo, spread, thick, mat
    (0.34, 0.80, 0.30, 3.6, 1.1, "basalt"), (0.55, 0.86, 0.36, 4.2, 1.3, "deep"),
    (0.78, 0.74, 0.22, 3.8, 1.2, "basalt"), (1.02, 0.88, 0.34, 4.6, 1.2, "deep"),
    (1.24, 0.80, 0.26, 3.4, 1.0, "basalt"), (1.48, 0.90, 0.42, 4.4, 1.2, "glacial"),
    (1.74, 0.82, 0.30, 4.0, 1.2, "basalt"), (2.02, 0.86, 0.36, 4.3, 1.3, "deep"),
    (2.36, 0.77, 0.24, 3.6, 1.1, "basalt"), (2.75, 0.84, 0.32, 4.8, 1.3, "glacial"),
    (3.15, 0.74, 0.28, 3.8, 1.2, "basalt"), (3.58, 0.86, 0.36, 4.6, 1.2, "deep"),
    (4.02, 0.79, 0.30, 4.0, 1.1, "basalt"), (4.45, 0.82, 0.32, 4.2, 1.2, "glacial"),
    (4.92, 0.77, 0.24, 3.8, 1.1, "basalt"), (5.36, 0.84, 0.34, 4.2, 1.2, "deep"),
    (5.78, 0.72, 0.24, 3.4, 1.0, "basalt"),
]
for fi, (th, thi, tlo, spread, thick, mk) in enumerate(FIN_SPECS):
    rr = random.Random(3400 + fi)
    pts = []
    npts = 8
    for k in range(npts):
        t = thi + (tlo - thi) * k / (npts - 1)
        # fins bend around gullies so they read as ridges rather than spokes
        thk = th + 0.09 * math.sin(k * 1.4 + fi) + 0.05 * k * 0.5
        p = POS_MAIN(thk, t)
        out = Vector((p.x + 5.0, p.y, 0))
        if out.length > 1e-4:
            out.normalize()
        p = p + out * (0.35 + rr.uniform(-0.15, 0.35))
        pts.append(p)
    rock_fin(f"crown_fin_{fi}", pts, spread, thick, M[mk], seed=3410 + fi)

# snow pillows tucked into the main + secondary ledges (oriented outward)
SNOW_SPECS = []
for k in range(20):
    rr = random.Random(3500 + k)
    th = rr.uniform(0, TAU)
    if abs(((th + PI) % TAU) - PI) < 0.28:
        th += 0.55
    t = rr.choice([0.165, 0.275, 0.405, 0.535, 0.675, 0.745, 0.815])
    p = POS_MAIN(th, t)
    out = Vector((p.x + 5.0, p.y, 0))
    if out.length > 1e-4:
        out.normalize()
    SNOW_SPECS.append((p - out * rr.uniform(0.9, 2.0) + Vector((0, 0, rr.uniform(0.15, 0.65))),
                       (rr.uniform(1.8, 3.9), rr.uniform(1.3, 2.6), rr.uniform(0.45, 0.95)), th))
B.set_collection("05_Snowfields")
for k, (cen, radii, th) in enumerate(SNOW_SPECS):
    ob = C.snow_drift(f"crown_ledge_snow_{k}", tuple(cen), radii, 3510 + k, 0.24, subdiv=2, mat=M["snow"])
    ob.rotation_euler[2] = th + PI * 0.5

for (label, posf, specs) in (
        ("west_crown", POS_W, [(1.2, 0.67, 3.2), (2.6, 0.74, 3.8), (4.3, 0.70, 3.1), (5.5, 0.76, 2.8)]),
        ("southwest_horn", POS_SW, [(0.4, 0.72, 2.8), (2.2, 0.66, 3.0), (4.8, 0.70, 2.6)]),
        ("northwest_horn", POS_NW, [(0.9, 0.62, 3.0), (3.1, 0.68, 2.8), (5.2, 0.63, 2.9)]),
        ("north_shoulder", POS_N, [(1.5, 0.72, 3.0), (3.8, 0.68, 2.8), (5.3, 0.62, 2.5)]),
        ("south_shoulder", POS_S, [(1.8, 0.68, 3.0), (3.5, 0.73, 2.6), (5.8, 0.66, 2.8)])):
    for k, (th, t, rad) in enumerate(specs):
        p = posf(th, t)
        cen = (p.x * 0.97, p.y * 0.97, p.z + 0.25)
        ob = C.snow_drift(f"{label}_snowpad_{k}", cen, (rad, rad * 0.72, rad * 0.25), 3600 + k, 0.24, subdiv=2, mat=M["snow"])
        ob.rotation_euler[2] = th

# strata slabs: broken tabular ice-rock ledges protruding from the flanks
B.set_collection("04_Fins_Strata")
SLAB_SPECS = [(0.45, 0.33, 4.8, 1.7, 0.55, "deep"), (0.95, 0.47, 4.2, 1.4, 0.5, "glacial"),
              (1.35, 0.28, 4.6, 1.5, 0.48, "basalt"), (1.85, 0.52, 5.0, 1.8, 0.6, "deep"),
              (2.35, 0.36, 4.8, 1.5, 0.52, "glacial"), (2.95, 0.46, 4.4, 1.4, 0.55, "basalt"),
              (3.45, 0.30, 4.8, 1.6, 0.55, "deep"), (4.10, 0.55, 5.2, 1.7, 0.58, "glacial"),
              (4.65, 0.36, 4.5, 1.5, 0.5, "deep"), (5.25, 0.50, 4.8, 1.8, 0.55, "basalt"),
              (5.75, 0.30, 4.2, 1.4, 0.5, "glacial")]
for si, (th, t, ln, wd, ht, mk) in enumerate(SLAB_SPECS):
    rr = random.Random(3700 + si)
    p = POS_MAIN(th, t)
    out = Vector((p.x + 5.0, p.y, 0))
    out.normalize()
    tan = Vector((-out.y, out.x, 0))
    # wedge-shaped broken strata shelf, slightly pitched outward
    raw = Raw()
    c = p - out * rr.uniform(0.6, 1.3) + Vector((0, 0, -0.4))
    yaw = 0.0
    A = c + tan * (ln * 0.5) + out * (wd * 0.45) + Vector((0, 0, 0.15))
    Bp = c - tan * (ln * 0.5) + out * (wd * 0.35) + Vector((0, 0, 0.3))
    Cc = c - tan * (ln * 0.38) - out * (wd * 0.6) + Vector((0, 0, -0.35))
    D = c + tan * (ln * 0.42) - out * (wd * 0.55) + Vector((0, 0, -0.45))
    E = c + tan * (ln * 0.05) + out * (wd * 0.7) + Vector((0, 0, 0.85)) + Vector((rr.uniform(-0.4, 0.4), rr.uniform(-0.4, 0.4), 0))
    top = raw.add_verts((A + Vector((0, 0, ht)), Bp + Vector((0, 0, ht)), Cc + Vector((0, 0, ht * 0.7)), D + Vector((0, 0, ht)), E))
    bot = raw.add_verts((A - Vector((0, 0, ht * 0.5)), Bp - Vector((0, 0, ht * 0.5)), Cc - Vector((0, 0, ht * 0.6)), D - Vector((0, 0, ht * 0.5)), E - Vector((0, 0, ht * 0.45))))
    raw.tri(top[0], top[1], top[4]); raw.tri(top[1], top[2], top[4]); raw.tri(top[2], top[3], top[4]); raw.tri(top[3], top[0], top[4])
    raw.tri(bot[0], bot[4], bot[1]); raw.tri(bot[1], bot[4], bot[2]); raw.tri(bot[2], bot[4], bot[3]); raw.tri(bot[3], bot[4], bot[0])
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        raw.quad(top[a], bot[a], bot[b], top[b])
    raw_mesh(f"crown_strata_slab_{si}", raw, M[mk], smooth=False, tile=7.5)


# ---------------------------------------------------------------------------
# Crystal spires and ice clusters
# ---------------------------------------------------------------------------
B.set_collection("06_Crystal_Spires")


def crystal_cluster(label, base, n, scale, seed, spread=1.1, mats=None, up_bias=1.0, first_glow=True):
    rr = random.Random(seed)
    mats = mats or [M["glacial"], M["deep"], M["ice_blue"], M["glow_cyan"]]
    bx, by, bz = base
    for k in range(n):
        a = rr.uniform(0, TAU)
        rad = rr.uniform(0.0, spread) * scale
        out = Vector((math.cos(a) * rr.uniform(0.18, 0.72), math.sin(a) * rr.uniform(0.18, 0.72), up_bias * rr.uniform(0.7, 1.0))).normalized()
        ln = rr.uniform(1.6, 3.8) * scale * (1.25 if k == 0 else 1.0)
        rrad = rr.uniform(0.20, 0.44) * scale
        mat = M["glow_cyan"] if (first_glow and k == 0 and n > 1) else mats[k % len(mats)]
        C.crystal(f"{label}_{k}", (bx + math.cos(a) * rad, by + math.sin(a) * rad, bz), tuple(out), ln, rrad, 5 + (k % 3),
                  mat, seed=seed + k, bend=(out.x * ln * 0.10, out.y * ln * 0.10, 0), twist=rr.uniform(-0.35, 0.35), rough=0.2)


# summit crowns
C.crystal("summit_spire_main", (-8.0, 0.9, 99.6), (-0.10, 0.05, 0.99), 15.2, 2.55, 7, M["glacial"], seed=3801,
          bend=(-0.55, 0.25, 0), twist=0.28, rough=0.17)
for k, (dx, dy, ln, rad, lean) in enumerate([(-3.6, -1.8, 10.5, 1.35, (-0.22, -0.15)), (-3.2, 3.2, 9.2, 1.15, (-0.18, 0.22)),
                                             (0.6, -3.3, 8.8, 1.05, (0.10, -0.25)), (1.0, 2.6, 10.0, 1.25, (0.22, 0.14)),
                                             (-1.5, -0.8, 9.4, 0.95, (-0.10, 0.0))]):
    C.crystal(f"summit_crown_{k}", (-7.5 + dx, 0.6 + dy, 98.0), (lean[0], lean[1], 0.95), ln, rad, 6,
              M["deep"] if k % 2 else M["glacial"], seed=3810 + k, bend=(lean[0] * 1.5, lean[1] * 1.5, 0), twist=0.3, rough=0.2)
C.snow_drift("summit_snow_saddle", (-10.0, 2.0, 97.4), (4.6, 4.0, 1.1), 3820, 0.24, subdiv=2, mat=M["snow"])

# secondary peak crowns
for label, posf, th, t, z_ofs, specs in (
        ("west", POS_W, 3.3, 0.985, 0.0, [(0, 0, 10.5, 1.8), (1.5, -1.0, 6.8, 1.0), (-1.2, 1.4, 7.5, 1.05), (0.6, 1.7, 5.2, 0.8)]),
        ("sw", POS_SW, 4.2, 0.98, 0.0, [(0, 0, 8.2, 1.45), (1.2, 0.5, 5.4, 0.85), (-1.0, -0.8, 6.0, 0.9)]),
        ("nw", POS_NW, 2.3, 0.98, 0.0, [(0, 0, 8.8, 1.5), (1.1, 0.8, 5.8, 0.9), (-1.0, -0.6, 5.2, 0.8)]),
        ("north", POS_N, 1.5, 0.975, 0.0, [(0, 0, 6.8, 1.2), (0.9, 0.6, 4.6, 0.75), (-0.9, 0.4, 4.0, 0.65)]),
        ("south", POS_S, 4.7, 0.975, 0.0, [(0, 0, 6.6, 1.2), (0.8, -0.6, 4.4, 0.72), (-0.8, -0.5, 4.2, 0.7)])):
    p = posf(th, t)
    for k, (dx, dy, ln, rad) in enumerate(specs):
        base = Vector((p.x + dx, p.y + dy, p.z - 1.6 - k * 0.2))
        C.crystal(f"{label}_peak_crystal_{k}", tuple(base), (dx * 0.08 + (0.08 if k % 2 else -0.06), dy * 0.08, 0.97), ln, rad, 6,
                  M["glacial"] if k % 2 == 0 else M["deep"], seed=3840 + k + int(th * 10), bend=(dx * 0.20, dy * 0.20, 0), twist=0.3, rough=0.19)

# flank clusters (placed on the surface, leaning outward)
CLUSTERS = [(POS_MAIN, [(0.42, 0.67, 3.4), (0.86, 0.58, 3.7), (0.93, 0.31, 3.1), (1.25, 0.60, 3.5), (1.62, 0.47, 3.8),
                        (2.10, 0.58, 3.2), (2.62, 0.42, 3.6), (3.02, 0.61, 3.3), (3.72, 0.49, 3.6), (4.32, 0.60, 3.2),
                        (4.86, 0.44, 3.4), (5.40, 0.57, 3.8), (5.86, 0.38, 3.0)]),
            (POS_BROW, [(0.55, 0.58, 3.0), (1.25, 0.42, 3.2), (2.1, 0.55, 2.8), (3.9, 0.48, 3.0), (5.15, 0.58, 3.1), (5.95, 0.39, 2.6)]),
            (POS_W, [(1.4, 0.53, 3.2), (3.0, 0.48, 3.5), (4.6, 0.57, 3.1)]),
            (POS_S, [(2.0, 0.50, 3.2), (4.3, 0.44, 3.0)]), (POS_N, [(2.4, 0.52, 3.0)]),
            (POS_SW, [(1.2, 0.48, 3.0), (3.3, 0.44, 3.2)]), (POS_NW, [(2.2, 0.50, 3.0)]),
            (POS_SE, [(1.2, 0.58, 2.8), (4.7, 0.45, 2.6)]), (POS_NE, [(2.9, 0.56, 2.6)])]
ci = 0
for posf, specs in CLUSTERS:
    for (th, t, sc) in specs:
        p = posf(th, t)
        out = Vector((p.x if posf is not POS_BROW else p.x - 10.0, p.y, 0))
        if out.length < 0.1:
            out = Vector((1, 0, 0))
        out.normalize()
        base = p - out * 0.35 + Vector((0, 0, 0.4))
        crystal_cluster(f"flank_cluster_{ci}", tuple(base), 3 + ci % 3, sc * 0.55, 3900 + ci * 7, spread=1.2,
                        mats=[M["glacial"], M["deep"], M["ice_blue"]], first_glow=(ci % 4 == 0))
        ci += 1

print("MASS_DONE", len(bpy.data.objects), flush=True)

# ===========================================================================
# ARCHITECTURE 1 -- THE GREAT CARVED PORTAL (threshold plane X=+26, floor Z=40)
# ===========================================================================
FZ = 40.0          # landing / threshold floor height in asset-local metres
PX = 26.0          # threshold plane in asset-local X
PW, PS, PH, PC = 7.2, 11.2, 25.6, 2.8
ARCH = C.pointed_arch(PW, PS, PH, PC)
XF = 25.9          # centre plane of the spandrel masonry

B.set_collection("07_Portal_Jambs_Arch")
# Jamb courses either side of the opening (vertical until the springing line)
for side in (-1, 1):
    zc = FZ
    ch = (PS + 0.35) / 9.0
    for row in range(9):
        for col in range(2):
            cy = side * (PW + 0.04 + (col + 0.5) * 2.25)
            B.box(f"jamb_block_{'p' if side > 0 else 'n'}_{row}_{col}", (26.25, cy, zc + (row + 0.5) * ch),
                  (2.9, 2.2, ch - 0.055), M["ashlar"] if (row + col + (side > 0)) % 3 else M["glacial"],
                  bevel=0.075, segments=1, rot=(R.uniform(-0.012, 0.012), 0, R.uniform(-0.006, 0.006)))
    # stepped plinth blocks outside the clear opening
    for col in range(2):
        cy = side * (PW + 0.42 + (col + 0.5) * 2.3)
        B.box(f"jamb_plinth_{'p' if side > 0 else 'n'}_{col}", (26.65, cy, FZ + 0.56),
              (3.65, 2.22, 1.12), M["deep"] if col == 0 else M["ashlar"], bevel=0.10, segments=2)
    # bronze-bound threshold cheeks
    B.box(f"threshold_cheek_{'p' if side > 0 else 'n'}", (PX - 0.55, side * (PW + 0.34), FZ + 0.34),
          (2.2, 0.62, 0.68), M["bronze"], bevel=0.08, segments=2)
    # glowing runes carved into the inner jamb reveals (face into the portal)
    ny = -side
    for k in range(6):
        C.rune_glyph(f"jamb_rune_{'p' if side > 0 else 'n'}_{k}", (26.18, side * (PW + 0.055), FZ + 3.6 + k * 1.22),
                     (1, 0, 0), (0, 0, 1), (0, ny, 0), 0.82, M["rune"] if k % 2 == 0 else M["glow_cyan"], k + (0 if side > 0 else 3),
                     wfac=0.46, bar_w=0.12, bar_d=0.07)

# Inner ring and projecting outer hood of carved voussoirs
C.arch_ring("portal_voussoir", ARCH, 26.95, 1, 0.0, 1.38, 3.1, 13,
            [M["ashlar"], M["glacial"], M["ashlar"], M["deep"]], origin=(0, 0, FZ), bevel=0.075, phase=1, segments=1)
C.arch_ring("portal_hood", ARCH, 27.55, 1, 1.46, 2.52, 2.35, 15,
            [M["glacial"], M["deep"], M["ashlar"]], origin=(0, 0, FZ), bevel=0.075, phase=0, segments=1)
# Continuous inner archivolt lip of dark ice
C.arch_ring("portal_archivolt", ARCH, 28.33, 1, 0.02, 0.42, 0.42, 13,
            [M["glacial"], M["deep"]], origin=(0, 0, FZ), bevel=0.05, phase=0, segments=1)

# Spandrel masonry courses (individually bevelled blocks) above / around the arch
B.set_collection("07_Portal_Spandrel")
Z_S0, Z_S1, DZ = 50.25, 83.2, 0.835
n_rows = int(round((Z_S1 - Z_S0) / DZ))
for row in range(n_rows):
    z0 = Z_S0 + row * DZ
    zc = z0 + DZ * 0.5
    vrel = zc - FZ
    spans = []
    if zc < FZ + PH + 0.12:
        inner = ARCH["half_width"](vrel, 2.56) + 0.06
        for side in (-1, 1):
            a0 = max(inner, 0.0)
            a1 = 23.9
            if a1 - a0 > 0.35:
                spans.append((side * a0, side * a1))
    else:
        for side in (-1, 1):
            spans.append((side * 0.0, side * 23.9))
    for (ya, yb) in spans:
        if ya > yb:
            ya, yb = yb, ya
        width = yb - ya
        nsub = max(1, int(round(width / 4.85)))
        cuts = [ya + width * k / nsub for k in range(nsub + 1)]
        for k in range(1, nsub):
            cuts[k] += R.uniform(-0.17, 0.17)
        for k in range(nsub):
            a, b = cuts[k] + 0.028, cuts[k + 1] - 0.028
            if b - a < 0.12:
                continue
            roll = R.random()
            mk = "ashlar" if roll < 0.56 else ("glacial" if roll < 0.80 else ("deep" if roll < 0.95 else "basalt"))
            B.box(f"spandrel_r{row}_k{k}_{'p' if (a + b) > 0 else 'n'}", (XF + R.uniform(-0.03, 0.03), (a + b) * 0.5, zc),
                  (2.45, b - a, DZ - 0.07), M[mk], bevel=0.055, segments=1,
                  rot=(0, R.uniform(-0.012, 0.012), 0))
    # narrow dark recess line occasionally broken by a sill course
# dark backing webs behind the spandrel, split around the portal void so the
# arch stays completely open above the springing line (no wall inside the mouth)
B.box("spandrel_backing_web_left", (24.84, -18.0, 67.2), (0.55, 12.0, 33.8), M["deep"], bevel=0.0, segments=1)
B.box("spandrel_backing_web_right", (24.84, 18.0, 67.2), (0.55, 12.0, 33.8), M["deep"], bevel=0.0, segments=1)
B.box("spandrel_backing_web_top", (24.84, 0.0, 76.2), (0.55, 24.0, 15.8), M["deep"], bevel=0.0, segments=1)
# rear-facing masonry buttresses that turn the facade into a thick keep wall
# when the mountain is orbited from behind (they sit clear of the tunnel void)
for pi, (py, pz, ph, pw) in enumerate([(-20.8, 66.5, 37.0, 1.9), (-12.8, 65.5, 35.0, 1.8), (12.8, 65.5, 35.0, 1.8),
                                       (20.8, 66.5, 37.0, 1.9), (0.0, 77.5, 12.0, 2.4)]):
    for k in range(3):
        hh = ph / 3.0
        B.box(f"keep_rear_buttress_{pi}_{k}", (24.05 - k * 0.10, py, pz - ph * 0.5 + (k + 0.5) * hh),
              (1.35 + k * 0.10, pw, hh - 0.08), M["ashlar"] if (k + pi) % 2 else M["glacial"], bevel=0.09, segments=1)
    C.snow_drift(f"keep_rear_buttress_snow_{pi}", (24.0, py, pz + 0.10), (0.82, pw * 0.52, 0.28), 4260 + pi, 0.22, subdiv=1, mat=M["snow"])

# Keystone, crest and inlaid rune star
KEY = [(-1.05, PH - 1.25), (1.05, PH - 1.25), (1.58, PH + 0.95), (0.86, PH + 2.65), (0.0, PH + 3.35),
       (-0.86, PH + 2.65), (-1.58, PH + 0.95)]
B.extrude_poly("portal_keystone", KEY, 1.05, M["glacial"], origin=(27.95, 0, FZ), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.09, segments=2)
B.ring_torus("keystone_ring_outer", (28.56, 0, FZ + PH + 1.95), 0.72, 0.11, M["silver"], segments=28, sides=7, axis="X")
B.ring_torus("keystone_ring_inner", (28.60, 0, FZ + PH + 1.95), 0.38, 0.075, M["bronze"], segments=22, sides=6, axis="X")
for k in range(8):
    a = k * TAU / 8
    ln = 1.18 if k % 2 == 0 else 0.72
    p0 = Vector((28.62, math.cos(a) * 0.18, FZ + PH + 1.95 + math.sin(a) * 0.18))
    p1 = Vector((28.62, math.cos(a) * ln, FZ + PH + 1.95 + math.sin(a) * ln))
    B.beam(f"keystone_star_{k}", tuple(p0), tuple(p1), 0.075, 0.055, M["glow_cyan"] if k % 2 == 0 else M["rune"], up=(1, 0, 0), bevel=0.012)
B.crystal("keystone_heart", (28.64, 0, FZ + PH + 1.95), (1, 0, 0), 0.62, 0.32, 6, M["glow_cyan"], seed=4001, twist=0.3, rough=0.15)
# a little frozen crown over the keystone
C.snow_drift("keystone_snow", (27.9, 0, FZ + PH + 3.22), (1.15, 1.25, 0.42), 4002, 0.22, subdiv=2, mat=M["snow"])
for s in (-1, 1):
    C.crystal(f"keystone_side_crystal_{s}", (27.9, s * 1.25, FZ + PH + 3.05), (0.05, s * 0.35, 0.94), 2.3, 0.34, 5, M["glacial"], seed=4005 + s, bend=(0.1, s * 0.2, 0), twist=0.3, rough=0.2)

# Icicle fringe under the projecting hood + snow lying on the hood shoulder
for k in range(30):
    side = 1 if k % 2 == 0 else -1
    a = ARCH["A0"] + (ARCH["A1"] - ARCH["A0"]) * (0.03 + 0.94 * ((k // 2) / 14.0))
    vy, vz = ARCH["point"](side, a, 2.34)
    top = (28.30, vy, FZ + vz - 0.04)
    ln = R.uniform(0.55, 1.7) * (1.55 if k % 7 == 0 else 1.0)
    C.icicle(f"portal_hood_icicle_{k}", top, ln, R.uniform(0.075, 0.15), (R.uniform(-0.04, 0.04), R.uniform(-0.04, 0.04)),
             M["glacial"] if k % 3 else M["deep"], 6, 4010 + k)
for side in (-1, 1):
    for k, a in enumerate((ARCH["A0"] + 0.10, ARCH["A0"] + 0.42, ARCH["A0"] + 0.76, ARCH["A0"] + 1.05)):
        vy, vz = ARCH["point"](side, a, 2.52)
        C.snow_drift(f"portal_hood_snow_{'p' if side > 0 else 'n'}_{k}", (27.35 + (2.0 if k < 2 else 0.8), vy * 0.93, FZ + vz + 0.05),
                     (1.15, 0.72, 0.30), 4030 + k + (10 if side > 0 else 0), 0.22, subdiv=2, mat=M["snow"])

# Glowing rune frieze across the arch crown just above the keystone (readable from the landing)
C.rune_band("portal_crown_runes", (27.24, 0, 75.35), (0, 1, 0), (0, 0, 1), (1, 0, 0), 9, 0.98, 0.72,
            [M["rune"], M["glow_cyan"], M["glow_pale"]], phase=2, bar_w=0.10, bar_d=0.08)
B.box("portal_crown_rune_backplate", (27.12, 0, 75.35), (0.28, 10.2, 1.25), M["deep"], bevel=0.06, segments=2)
for s in (-1, 1):
    B.box(f"portal_crown_rune_finial_{s}", (27.26, s * 5.25, 75.35), (0.38, 0.45, 1.55), M["bronze"], bevel=0.08, segments=2)

# Tower banners hanging on the jamb fronts either side of the arch
for side in (-1, 1):
    C.banner_x(f"portal_banner_{'p' if side > 0 else 'n'}", 27.74, side * 8.72, 49.25, 0.96, 5.05, M, dx=1, rows=14, cols=4)
    # bronze wall hooks for the banner rod
    for s in (-1, 1):
        B.beam(f"portal_banner_hook_{'p' if side > 0 else 'n'}_{s}", (27.5, side * 8.72 + s * 0.55, 49.32), (27.92, side * 8.72 + s * 0.55, 49.32), 0.09, 0.09, M["bronze"], up=(0, 0, 1), bevel=0.02)
    # warming lantern under each jamb base shoulder, kept outside the clear opening
    C.lantern(f"portal_jamb_lantern_{'p' if side > 0 else 'n'}", (29.05, side * (PW + 1.72), 49.2), M, scale=1.28,
              arm_from=(27.4, side * (PW + 1.72), 50.25))

# ===========================================================================
# ROSE WINDOW, CORNICE, RUNE FRIEZE AND CARVED GABLE
# ===========================================================================
B.set_collection("08_Rose_Window_Gable")
RX, RY, RZ = 28.16, 0.0, 73.55
ROSE_R = 4.38
rose_poly = [(RY + math.cos(TAU * k / 24) * ROSE_R, RZ + math.sin(TAU * k / 24) * ROSE_R) for k in range(24)]
B.extrude_poly("rose_dark_recess", rose_poly, 0.34, M["glass_dark"], origin=(RX, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.03)
rose_back = [(RY + math.cos(TAU * k / 24) * (ROSE_R - 0.16), RZ + math.sin(TAU * k / 24) * (ROSE_R - 0.16)) for k in range(24)]
B.extrude_poly("rose_stone_backplate", rose_back, 0.30, M["ashlar"], origin=(RX - 0.16, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.04)
B.ring_torus("rose_outer_ring", (RX + 0.48, RY, RZ), ROSE_R, 0.42, M["ashlar"], segments=36, sides=8, axis="X")
B.ring_torus("rose_outer_ring_silver", (RX + 0.76, RY, RZ), ROSE_R - 0.15, 0.12, M["silver"], segments=36, sides=6, axis="X")
B.ring_torus("rose_petal_ring", (RX + 0.36, RY, RZ), 2.68, 0.18, M["ashlar"], segments=32, sides=7, axis="X")
B.ring_torus("rose_hub_ring", (RX + 0.42, RY, RZ), 1.27, 0.24, M["glacial"], segments=28, sides=8, axis="X")
for k in range(12):
    a = k * TAU / 12 + PI / 12
    dy, dz = math.cos(a), math.sin(a)
    p0 = (RX + 0.45, RY + dy * 1.28, RZ + dz * 1.28)
    p1 = (RX + 0.45, RY + dy * (ROSE_R - 0.28), RZ + dz * (ROSE_R - 0.28))
    B.beam(f"rose_spoke_{k}", p0, p1, 0.24, 0.32, M["ashlar"] if k % 3 else M["glacial"], up=(1, 0, 0), bevel=0.04)
    # glowing inlaid crystal petals within each outer bay
    a2 = a + TAU / 24
    # a kite-shaped glowing glass lozenge between the petal ring and outer ring
    c0 = (RX + 0.25, RY + math.cos(a2) * 3.72, RZ + math.sin(a2) * 3.72)
    tang = (-math.sin(a2), math.cos(a2))
    radv = (math.cos(a2), math.sin(a2))
    pts = [(-0.43, 0.0), (0.0, -0.48), (0.43, 0.0), (0.0, 0.48)]
    poly = [(c0[1] + tang[0] * u + radv[0] * v, c0[2] + tang[1] * u + radv[1] * v) for u, v in pts]
    B.extrude_poly(f"rose_glass_petal_{k}", poly, 0.10, M["glow_cyan"] if k % 3 else M["glow_pale"], origin=(RX + 0.22, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.025)
    # inner radial crystal shard
    base = (RX + 0.36, RY + math.cos(a2) * 1.48, RZ + math.sin(a2) * 1.48)
    direction = (0.04, math.cos(a2), math.sin(a2))
    C.crystal(f"rose_inner_shard_{k}", base, direction, 1.28, 0.22, 4, M["glow_cyan"] if k % 2 else M["glow_pale"], seed=4110 + k, twist=0.3, rough=0.12)
# central sunburst hub
hub_poly = [(RY + math.cos(TAU * k / 16) * 0.98, RZ + math.sin(TAU * k / 16) * 0.98) for k in range(16)]
B.extrude_poly("rose_hub_disc", hub_poly, 0.30, M["ashlar"], origin=(RX + 0.5, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.05)
B.ring_torus("rose_hub_bezel", (RX + 0.68, RY, RZ), 0.92, 0.12, M["bronze"], segments=24, sides=7, axis="X")
B.sphere_uv("rose_hub_orb", (RX + 0.70, RY, RZ), (0.20, 0.72, 0.72), M["glow_cyan"], segments=18, rings=10)
C.crystal("rose_hub_heart", (RX + 0.72, RY, RZ), (1, 0, 0), 1.18, 0.44, 6, M["glow_pale"], seed=4140, twist=0.3, rough=0.12)
# rays engraved around the hub
for k in range(16):
    a = k * TAU / 16
    p0 = (RX + 0.69, RY + math.cos(a) * 1.04, RZ + math.sin(a) * 1.04)
    p1 = (RX + 0.66, RY + math.cos(a) * 1.22, RZ + math.sin(a) * 1.22)
    B.beam(f"rose_hub_ray_{k}", p0, p1, 0.075, 0.07, M["glacial"] if k % 2 else M["silver"], up=(1, 0, 0), bevel=0.015)
# snow caught on the lower shoulder of the rose surround and the sill below it
for k, (yy, zz, rr) in enumerate([(-3.15, 69.65, 1.25), (3.25, 69.62, 1.3), (-1.4, 68.98, 1.45), (1.35, 68.95, 1.4), (0.0, 68.86, 1.65)]):
    C.snow_drift(f"rose_sill_snow_{k}", (RX + 0.2, yy, zz), (rr, rr * 0.78, 0.34), 4150 + k, 0.22, subdiv=2, mat=M["snow"])
B.box("rose_sill_cornice", (RX - 0.15, 0, 68.58), (1.45, 9.9, 0.55), M["ashlar"], bevel=0.10, segments=2)
for s in (-1, 1):
    C.crystal(f"rose_sill_finial_{s}", (RX + 0.25, s * 5.05, 68.86), (0.08, s * 0.22, 0.97), 2.0, 0.32, 5, M["glacial"], seed=4160 + s, twist=0.3, rough=0.2)

# Grand stringcourse under the gable
for k, (xcent, yy, zz, thick, hh, mk) in enumerate([(26.8, 0, 81.35, 3.5, 0.40, "glacial"), (27.3, 0, 81.73, 4.1, 0.36, "ashlar"),
                                                      (27.05, 0, 82.06, 3.25, 0.34, "deep")]):
    B.box(f"portal_grand_cornice_{k}", (xcent, yy, zz), (thick, 49.0, hh), M[mk], bevel=0.085, segments=2)
for s in (-1, 0, 1):
    for k, yy in enumerate((-14.0, -7.0, 0.0, 7.0, 14.0)):
        C.snow_drift(f"portal_cornice_snow_{s+1}_{k}", (27.9 + 0.02 * (s + 1), yy + s * 0.4, 82.26), (1.35, 2.45 + (0.4 if k in (1, 3) else 0), 0.34), 4170 + k + 7 * (s + 1), 0.22, subdiv=2, mat=M["snow"])

# Carved gablet with runes, crest and crystal spire
GABLE = [(-15.0, 0.0), (15.0, 0.0), (13.2, 1.95), (8.2, 4.75), (3.5, 8.75), (0.0, 11.8),
         (-3.5, 8.75), (-8.2, 4.75), (-13.2, 1.95)]
B.extrude_poly("portal_gable", GABLE, 2.75, M["ashlar"], origin=(27.05, 0, 82.25), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.085, segments=2)
GABLE_IN = [(-13.0, 0.32), (13.0, 0.32), (11.45, 1.95), (7.05, 4.42), (2.8, 8.05), (0.0, 10.55),
            (-2.8, 8.05), (-7.05, 4.42), (-11.45, 1.95)]
B.extrude_poly("portal_gable_inlay", GABLE_IN, 0.36, M["deep"], origin=(28.42, 0, 82.25), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.06, segments=2)
C.rune_band("gable_rune_band", (28.64, 0, 84.18), (0, 1, 0), (0, 0, 1), (1, 0, 0), 15, 1.22, 0.86,
            [M["rune"], M["glow_cyan"], M["glow_pale"], M["glow_cyan"]], phase=1, bar_w=0.115, bar_d=0.085)
# gable apex crest roundel
GX, GZ = 28.62, 91.62
B.ring_torus("gable_crest_ring", (GX, 0, GZ), 1.42, 0.27, M["glacial"], segments=30, sides=8, axis="X")
B.ring_torus("gable_crest_ring_silver", (GX + 0.2, 0, GZ), 1.03, 0.11, M["silver"], segments=26, sides=6, axis="X")
for k in range(8):
    a = k * TAU / 8 + PI / 8
    p0 = (GX + 0.18, math.cos(a) * 0.28, GZ + math.sin(a) * 0.28)
    p1 = (GX + 0.18, math.cos(a) * 1.05, GZ + math.sin(a) * 1.05)
    B.beam(f"gable_crest_star_{k}", p0, p1, 0.10, 0.08, M["glow_cyan"], up=(1, 0, 0), bevel=0.02)
C.crystal("gable_crest_heart", (GX + 0.16, 0, GZ), (1, 0, 0), 0.86, 0.42, 6, M["glow_pale"], seed=4201, twist=0.3, rough=0.12)
# gable spire (main facade spire)
C.crystal("gable_spire_main", (27.15, 0.0, 93.55), (0.035, 0.0, 0.995), 16.6, 2.08, 7, M["glacial"], seed=4210,
          bend=(0.42, 0.10, 0), twist=0.3, rough=0.16)
for k, (dx, ln, rad, lean) in enumerate([(-1.9, 8.8, 0.95, -0.32), (1.85, 9.4, 1.02, 0.32), (-0.7, 6.6, 0.72, -0.10), (0.75, 6.2, 0.68, 0.12)]):
    C.crystal(f"gable_spire_daughter_{k}", (27.15 + dx, 0.15 * (k - 1.5), 94.0), (lean, 0.05 * (1 if k % 2 else -1), 0.94), ln, rad, 6,
              M["deep"] if k % 2 else M["glacial"], seed=4220 + k, bend=(lean * 1.1, 0.08, 0), twist=0.3, rough=0.19)
for s in (-1, 1):
    for k, (yy, vv) in enumerate([(0.8, 10.9), (3.4, 9.15), (6.0, 6.65), (9.6, 4.15), (12.4, 2.05)]):
        zz = 82.25 + vv
        xx = 27.05 + (2.75 * 0.5 if True else 0)
        C.snow_drift(f"gable_slope_snow_{'p' if s > 0 else 'n'}_{k}", (27.35 + (0.65 if k < 2 else 0.1), s * yy, zz + 0.30),
                     (1.25 if k < 2 else 0.95, 1.25 if k < 2 else 1.05, 0.36), 4240 + k + (10 if s > 0 else 0), 0.22, subdiv=2, mat=M["snow"])

print("FACADE_DONE", len(bpy.data.objects), flush=True)

# ===========================================================================
# WARDEN SPIRES -- octagonal carved towers flanking the great portal
# ===========================================================================
B.set_collection("09_Warden_Towers")
TW_X, TW_Y = 27.45, 15.45
TW_Z0, TW_Z1 = 14.0, 79.0
TW_R0, TW_R1 = 6.05, 4.72
RT = TW_R1


def tw_radius(z):
    t = max(0.0, min(1.0, (z - TW_Z0) / (TW_Z1 + 2.0 - TW_Z0)))
    return TW_R0 + (TW_R1 - TW_R0) * t


def lancet_radial(label, tx, ty, theta, r, zc, w, h, glass, lit=True, phase=0.0):
    U = Vector((-math.sin(theta), math.cos(theta), 0.0))
    V = Vector((0.0, 0.0, 1.0))
    N = Vector((math.cos(theta), math.sin(theta), 0.0))
    O = Vector((tx + N.x * r, ty + N.y * r, zc))
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.48 * w), (w * 0.24, h - 0.12 * w), (0, h + 0.24 * w),
           (-w * 0.24, h - 0.12 * w), (-w / 2, h - 0.48 * w)]
    B.extrude_poly(f"{label}_glass", pts, 0.10, glass, origin=tuple(O + N * 0.04), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.022)

    def W2(u, v, out=0.11):
        return tuple(O + U * u + V * v + N * out)
    B.beam(f"{label}_sill", W2(-w * 0.64, -0.11, 0.12), W2(w * 0.64, -0.11, 0.12), 0.24, 0.34, M["ashlar"], up=(0, 0, 1), bevel=0.045)
    for s in (-1, 1):
        B.beam(f"{label}_jamb_{s}", W2(s * (w / 2 + 0.075), 0.0, 0.11), W2(s * (w / 2 + 0.075), h - 0.46 * w, 0.11), 0.18, 0.27, M["ashlar"], up=tuple(N), bevel=0.04)
        B.beam(f"{label}_hood_{s}", W2(s * (w / 2 + 0.13), h - 0.50 * w, 0.12), W2(0, h + 0.28 * w, 0.12), 0.20, 0.31, M["deep"], up=tuple(N), bevel=0.045)
    B.beam(f"{label}_mull_v", W2(0, 0.02, 0.115), W2(0, h - 0.08 * w, 0.115), 0.06, 0.06, M["bronze"], up=tuple(N), bevel=0.012)
    for k in range(2):
        vv = h * (0.34 + 0.28 * k)
        ww = w * (0.47 - 0.04 * k)
        B.beam(f"{label}_mull_h_{k}", W2(-ww, vv, 0.115), W2(ww, vv, 0.115), 0.055, 0.055, M["bronze"], up=(0, 0, 1), bevel=0.012)
    # glowing crystal nose at the point of the lancet
    C.crystal(f"{label}_nose", W2(0, h + 0.22 * w, 0.22), tuple(N * 0.55 + V * 0.84), 0.50 * w + 0.2, 0.17 * w + 0.05, 5,
              M["rune"] if lit else M["glow_cyan"], seed=abs(hash(label)) % 10000, twist=0.2, rough=0.16)


for ti, ty in enumerate((TW_Y, -TW_Y)):
    tx = TW_X
    lab = "W" if ty > 0 else "N"
    rr = random.Random(4300 + ti * 31)
    # deep ice core, octagon faces aligned with block centres
    core_prof = [(tw_radius(10) + 0.25, 9.0), (tw_radius(22) + 0.15, 22.0), (tw_radius(40) + 0.10, 40.0),
                 (tw_radius(58) + 0.10, 58.0), (tw_radius(72) + 0.06, 72.0), (RT + 0.06, TW_Z1)]
    B.lathe(f"tower_{lab}_core", core_prof, 8, M["deep"], center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    # wall passes: 17 courses of eight individually cut faceted blocks
    n_course, n_blocks = 14, 8
    z_start, z_end = 17.2, 79.0
    ch = (z_end - z_start) / n_course
    for cidx in range(n_course):
        zc = z_start + (cidx + 0.5) * ch
        rv = tw_radius(zc)
        for kb in range(n_blocks):
            a = kb * TAU / n_blocks + rr.uniform(-0.012, 0.012)
            bw = 2.0 * rv * math.tan(PI / 8) * 0.955
            dep = 1.06 + rr.uniform(-0.05, 0.06)
            rcenter = rv - dep * 0.5 + rr.uniform(0.012, 0.062)
            bx, by = tx + math.cos(a) * rcenter, ty + math.sin(a) * rcenter
            roll = rr.random()
            if (cidx * 3 + kb + ti) % 9 == 0:
                mk = "deep"
            elif roll < 0.50:
                mk = "ashlar"
            elif roll < 0.80:
                mk = "glacial"
            elif roll < 0.93:
                mk = "deep"
            else:
                mk = "basalt"
            B.box(f"tower_{lab}_block_{cidx}_{kb}", (bx, by, zc), (bw, dep, ch - 0.055), M[mk], bevel=0.065,
                  segments=1, rot=(rr.uniform(-0.014, 0.014), rr.uniform(-0.014, 0.014), a + PI / 2))
    # string courses
    for si, (zs, mk, pj) in enumerate(((31.5, "ashlar", 0.55), (48.8, "deep", 0.70), (65.4, "ashlar", 0.62))):
        rs = tw_radius(zs) + 0.02
        B.lathe(f"tower_{lab}_string_{si}", [(rs - 0.15, zs - 0.46), (rs + pj, zs - 0.30), (rs + pj + 0.15, zs - 0.04),
                                            (rs + pj + 0.08, zs + 0.20), (rs + 0.25, zs + 0.40)], 8, M[mk],
                center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    # stepped buttress ribs around the shaft
    for bi in range(6):
        a = bi * TAU / 6 + (0.18 if ti else -0.10)
        for k in range(6):
            zc = 21.5 + k * 6.3
            rv = tw_radius(zc) + 0.10 - k * 0.02
            dep = 1.55 - k * 0.11
            bw = 1.16 - k * 0.075
            rcenter = rv + 0.25 - dep * 0.5
            B.box(f"tower_{lab}_buttress_{bi}_{k}", (tx + math.cos(a) * rcenter, ty + math.sin(a) * rcenter, zc),
                  (bw, dep, 6.12), M["ashlar"] if (k + bi) % 2 == 0 else M["glacial"], bevel=0.08, segments=1, rot=(0, 0, a + PI / 2))
        # snow on the shoulder of the final buttress step
        rv_top = tw_radius(54.0) + 0.15
        C.snow_drift(f"tower_{lab}_buttress_snow_{bi}", (tx + math.cos(a) * rv_top, ty + math.sin(a) * rv_top, 54.95),
                     (0.62, 0.92, 0.24), 4320 + bi + ti * 10, 0.2, subdiv=1, mat=M["snow"])
    # glacis / plinth skirt disappearing into the mountain flank
    B.lathe(f"tower_{lab}_plinth", [(tw_radius(14) + 1.25, 12.5), (tw_radius(14) + 1.45, 15.0), (tw_radius(14) + 0.9, 17.8),
                                    (tw_radius(18) + 0.35, 19.6), (tw_radius(19), 19.9)], 8, M["basalt"],
            center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    # corbels + armoured gallery
    for k in range(16):
        a = k * TAU / 16 + PI / 16
        rc = RT - 0.12
        B.box(f"tower_{lab}_corbel_{k}", (tx + math.cos(a) * rc, ty + math.sin(a) * rc, 78.15), (0.80, 1.20, 1.20),
              M["deep"] if k % 2 else M["ashlar"], bevel=0.09, segments=1, rot=(0, 0, a + PI / 2))
    B.lathe(f"tower_{lab}_gallery_floor", [(RT - 0.25, 78.68), (RT + 1.05, 78.94), (RT + 2.02, 79.16), (RT + 2.10, 79.56),
                                           (RT + 1.58, 79.96), (RT - 0.20, 80.16)], 16, M["ashlar"], center=(tx, ty, 0), smooth=False)
    RP = RT + 1.74
    B.lathe(f"tower_{lab}_gallery_parapet", [(RP - 0.12, 79.82), (RP + 0.13, 79.82), (RP + 0.14, 80.68), (RP - 0.11, 80.72)],
            24, M["deep"], center=(tx, ty, 0), smooth=False)
    for k in range(12):
        a = k * TAU / 12 + (TAU / 24 if ti else 0.0)
        bx, by = tx + math.cos(a) * RP, ty + math.sin(a) * RP
        B.box(f"tower_{lab}_merlon_{k}", (bx, by, 80.72 + 0.46), (1.42, 0.50, 0.92), M["ashlar"] if k % 2 else M["glacial"],
              bevel=0.07, segments=1, rot=(0, 0, a + PI / 2))
        C.snow_drift(f"tower_{lab}_merlon_snow_{k}", (bx + math.cos(a) * 0.04, by + math.sin(a) * 0.04, 81.67),
                     (0.78, 0.34, 0.17), 4360 + k + ti * 20, 0.18, subdiv=1, mat=M["snow"])
    # thin band of runes on three gallery merlons
    for k in (0, 1, 11):
        a = k * TAU / 12 + (TAU / 24 if ti else 0.0)
        C.rune_glyph(f"tower_{lab}_merlon_rune_{k}", (tx + math.cos(a) * (RP + 0.26), ty + math.sin(a) * (RP + 0.26), 81.18),
                     (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0), 0.44, M["rune"], k + 2, wfac=0.5)
    # upper turret and crystalline roof
    B.lathe(f"tower_{lab}_turret_core", [(3.38, 80.0), (3.30, 83.0), (3.08, 87.8)], 8, M["deep"], center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    for cidx in range(4):
        zc = 80.45 + (cidx + 0.5) * 1.85
        rv = 3.42 - 0.085 * (cidx + 0.5)
        for kb in range(8):
            a = kb * TAU / 8
            bw = 2.0 * rv * math.tan(PI / 8) * 0.94
            dep = 0.72
            rcenter = rv - dep * 0.5 + rr.uniform(0.01, 0.04)
            B.box(f"tower_{lab}_turret_block_{cidx}_{kb}", (tx + math.cos(a) * rcenter, ty + math.sin(a) * rcenter, zc),
                  (bw, dep, 1.80), M["ashlar"] if (cidx + kb) % 3 == 0 else (M["deep"] if kb % 4 == 0 else M["glacial"]),
                  bevel=0.055, segments=1, rot=(0, 0, a + PI / 2))
    B.lathe(f"tower_{lab}_roof_eave", [(3.10, 87.45), (3.72, 87.68), (3.90, 87.96), (3.84, 88.25), (3.35, 88.38)], 8, M["ashlar"],
            center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    B.lathe(f"tower_{lab}_roof", [(3.38, 88.20), (4.02, 88.52), (4.02, 88.92), (3.42, 89.65), (2.86, 91.1), (2.14, 93.2),
                                  (1.34, 95.65), (0.56, 97.35), (0.0, 98.0)], 8, M["deep"], center=(tx, ty, 0), smooth=False, start_angle=PI / 8)
    for k in range(8):
        a = k * TAU / 8 + PI / 8
        C.snow_drift(f"tower_{lab}_roof_snow_{k}", (tx + math.cos(a) * 3.38, ty + math.sin(a) * 3.38, 88.93),
                     (1.05, 0.58, 0.27), 4390 + k + ti * 20, 0.22, subdiv=2, mat=M["snow"])
    # crown spire cluster
    C.crystal(f"tower_{lab}_spire_main", (tx, ty, 97.2), (0.035 * (1 if ti == 0 else -1), 0.03, 0.998), 15.6, 1.62, 7, M["glacial"],
              seed=4410 + ti, bend=(0.42 * (1 if ti else -1), 0.16, 0), twist=0.3, rough=0.15)
    for k, (a, ln, rad, lean) in enumerate([(0.3, 8.6, 0.85, 0.30), (1.5, 7.6, 0.76, 0.33), (2.8, 6.8, 0.72, 0.34),
                                             (4.1, 8.2, 0.82, 0.31), (5.25, 7.0, 0.74, 0.32)]):
        aa = a + 0.3 * ti
        base = (tx + math.cos(aa) * 1.45, ty + math.sin(aa) * 1.45, 97.95)
        C.crystal(f"tower_{lab}_spire_daughter_{k}", base, (math.cos(aa) * lean, math.sin(aa) * lean, 0.94), ln, rad, 6,
                  M["deep"] if k % 2 else M["glacial"], seed=4420 + ti * 10 + k, bend=(math.cos(aa) * 0.6, math.sin(aa) * 0.6, 0), twist=0.3, rough=0.19)
    # icicle fringes on the two galleries
    for k in range(26):
        a = k * TAU / 26 + 0.05 + ti * 0.08
        if k % 6 == 5:
            continue
        rg = RT + 2.02 if k % 3 else RT + 1.85
        top = (tx + math.cos(a) * rg, ty + math.sin(a) * rg, 79.45 + rr.uniform(-0.06, 0.05))
        C.icicle(f"tower_{lab}_gallery_icicle_{k}", top, rr.uniform(0.55, 1.65) * (1.4 if k % 7 == 0 else 1.0), rr.uniform(0.085, 0.155),
                 (math.cos(a) * rr.uniform(-0.03, 0.05), math.sin(a) * rr.uniform(-0.03, 0.05)), M["glacial"] if k % 2 else M["deep"], 6, 4460 + k + ti * 40)
    for k in range(22):
        a = k * TAU / 22 + 0.1 + ti * 0.07
        if k % 5 == 4:
            continue
        top = (tx + math.cos(a) * 3.84, ty + math.sin(a) * 3.84, 87.62 + rr.uniform(-0.04, 0.04))
        C.icicle(f"tower_{lab}_eave_icicle_{k}", top, rr.uniform(0.55, 1.9) * (1.5 if k % 6 == 0 else 1.0), rr.uniform(0.08, 0.15),
                 (math.cos(a) * rr.uniform(-0.03, 0.07), math.sin(a) * rr.uniform(-0.03, 0.07)), M["glacial"] if k % 3 else M["deep"], 6, 4520 + k + ti * 40)
    # lancet windows on the octagon shaft, five tiers, mostly lit
    tiers = [(29.6, 0.80, 2.15), (46.2, 0.88, 2.50), (63.2, 0.84, 2.30)]
    for tidx, (zc, ww, hh) in enumerate(tiers):
        for kb in range(8):
            if (kb * 3 + tidx * 2 + ti) % 3 == 0:
                continue
            if tidx == 3 and kb == 0:
                continue  # banner space on the east face
            a = kb * TAU / 8
            rface = tw_radius(zc + hh * 0.4) + 0.13
            glass = M["glass_amber"] if ((kb + tidx * 2 + ti) % 7 == 0) else (M["glass_cyan"] if ((kb + tidx + ti) % 4 != 1) else M["glass_dark"])
            lancet_radial(f"tower_{lab}_win_t{tidx}_f{kb}", tx, ty, a, rface, zc, ww, hh, glass, lit=glass is not M["glass_dark"])
    # turret lancets
    for kb in range(8):
        if (kb + ti) % 4 == 3:
            continue
        a = kb * TAU / 8
        glass = M["glass_amber"] if kb in (0, 2, 6) else (M["glass_cyan"] if kb % 2 else M["glass_dark"])
        if (kb + ti) % 3 == 0:
            glass = M["glass_cyan"]
        lancet_radial(f"tower_{lab}_win_turret_f{kb}", tx, ty, a, 3.36 - 0.03 * kb, 82.05, 0.86, 2.95, glass, lit=glass is not M["glass_dark"])
    # glowing rune cartouches on east + front faces at z=49.2 (above string)
    for kb in (0, 2 if ty > 0 else 6):
        a = kb * TAU / 8
        rface = tw_radius(49.2) + 0.58
        B.box(f"tower_{lab}_rune_plaque_{kb}", (tx + math.cos(a) * (rface + 0.09), ty + math.sin(a) * (rface + 0.09), 49.25),
              (2.75, 0.22, 1.08), M["deep"], bevel=0.06, segments=2, rot=(0, 0, a + PI / 2))
        C.rune_band(f"tower_{lab}_rune_row_{kb}", (tx + math.cos(a) * (rface + 0.24), ty + math.sin(a) * (rface + 0.24), 49.25),
                    (-math.sin(a), math.cos(a), 0), (0, 0, 1), (math.cos(a), math.sin(a), 0), 3, 0.76, 0.58,
                    [M["rune"], M["glow_cyan"], M["glow_pale"]], phase=kb, bar_w=0.085, bar_d=0.07)
    # heraldic banner on the east face below the gallery
    br = tw_radius(68.0) + 0.14
    C.banner_x(f"tower_{lab}_banner", tx + br, ty, 72.35, 1.10, 6.35, M, dx=1, rows=15, cols=4)
    for s in (-1, 1):
        B.beam(f"tower_{lab}_banner_hook_{s}", (tx + br - 0.28, ty + s * 0.62, 72.42), (tx + br + 0.16, ty + s * 0.62, 72.42), 0.085, 0.085, M["bronze"], up=(0, 0, 1), bevel=0.02)
    # hanging lantern from the east gallery edge
    C.lantern(f"tower_{lab}_lantern", (tx + RT + 2.25, ty - 1.1, 77.1), M, scale=1.22, arm_from=(tx + RT + 0.4, ty - 1.1, 78.15))
    C.lantern(f"tower_{lab}_lantern_side", (tx + 1.4, ty + (RT + 2.25 if ty > 0 else -(RT + 2.25)), 77.1), M, scale=1.05,
              arm_from=(tx + 1.4, ty + (RT + 0.4 if ty > 0 else -(RT + 0.4)), 78.15))

print("TOWERS_DONE", len(bpy.data.objects), flush=True)

# ===========================================================================
# HOLLOW PORTAL: deep dark vaulted recess behind the X=26 threshold
# ===========================================================================
B.set_collection("10_Hollow_Portal_Recess")
TUN_XS = [25.95, 24.4, 21.8, 18.8, 15.6, 12.6, 9.4, 6.2]
TUN_HW = [7.95, 8.25, 8.25, 8.05, 7.85, 7.6, 7.35, 7.1]
TUN_SPRING = 51.2


def tun_apex(x):
    return 63.6 + 1.95 * smoothstep(6.2, 25.95, x)


tun_raw = Raw()
us = [-1.0, -0.86, -0.68, -0.46, -0.22, 0.0, 0.22, 0.46, 0.68, 0.86, 1.0]
for ix, x in enumerate(TUN_XS):
    hw = TUN_HW[ix]
    ap = tun_apex(x)
    pts = [(x, -hw, FZ), (x, -hw, TUN_SPRING)]
    for u in us[1:-1]:
        pts.append((x, u * hw, TUN_SPRING + (ap - TUN_SPRING) * (1.0 - abs(u) ** 1.55)))
    pts.append((x, hw, TUN_SPRING))
    pts.append((x, hw, FZ))
    tun_raw.add_verts(pts)
nsec = len(us) + 2
for ix in range(len(TUN_XS) - 1):
    a0 = ix * nsec
    b0 = (ix + 1) * nsec
    for k in range(nsec - 1):
        tun_raw.quad(a0 + k, b0 + k, b0 + k + 1, a0 + k + 1)
xback = TUN_XS[-1]
raw_mesh("portal_tunnel_shell", tun_raw, M["cave"], smooth=False)
# a second copy of the back ring closed with triangles to seal the view
back_raw = Raw()
hw = TUN_HW[-1]
ap = tun_apex(xback)
ring_pts = [(xback, -hw, FZ), (xback, -hw, TUN_SPRING)]
for u in us[1:-1]:
    ring_pts.append((xback, u * hw, TUN_SPRING + (ap - TUN_SPRING) * (1.0 - abs(u) ** 1.55)))
ring_pts += [(xback, hw, TUN_SPRING), (xback, hw, FZ)]
ci_back = len(ring_pts)
ring_pts.append((xback, 0.0, (FZ + ap) * 0.5))
ids = back_raw.add_verts(ring_pts)
for k in range(nsec - 1):
    back_raw.tri(ids[k], ids[ci_back], ids[k + 1])
back_raw.tri(ids[0], ids[nsec - 2], ids[ci_back])
raw_mesh("portal_tunnel_backwall", back_raw, M["cave"], smooth=False)

# vault ribs at intervals (dressed ashlar / blue ice)
for ri, (xr, mk) in enumerate(((22.6, "ashlar"), (18.6, "glacial"), (10.2, "ashlar"), (7.4, "deep"))):
    ixf = 0
    # interpolate width/apex
    for j in range(len(TUN_XS) - 1):
        if TUN_XS[j + 1] <= xr <= TUN_XS[j]:
            f = (TUN_XS[j] - xr) / (TUN_XS[j] - TUN_XS[j + 1])
            hwr = TUN_HW[j] + (TUN_HW[j + 1] - TUN_HW[j]) * f
            break
    apr = tun_apex(xr)
    rib_pts = [(xr, -(hwr - 0.2), FZ + 0.05), (xr, -(hwr - 0.2), TUN_SPRING)]
    for u in us[1:-1]:
        uu = u * 0.955
        rib_pts.append((xr, uu * hwr, 0.25 + TUN_SPRING + (apr - TUN_SPRING) * (1.0 - abs(uu) ** 1.55) - 0.1))
    rib_pts += [(xr, (hwr - 0.2), TUN_SPRING), (xr, (hwr - 0.2), FZ + 0.05)]
    B.tube(f"portal_tunnel_rib_{ri}", rib_pts, 0.27, 7, M[mk], smooth=False)
    for s in (-1, 1):
        B.box(f"portal_tunnel_pier_{ri}_{s}", (xr, s * (hwr - 0.35), FZ + 2.3), (0.78, 0.85, 4.6), M["ashlar"] if mk != "ashlar" else M["deep"], bevel=0.11, segments=2)
        B.box(f"portal_tunnel_pier_cap_{ri}_{s}", (xr, s * (hwr - 0.42), TUN_SPRING - 0.25), (1.05, 1.08, 0.36), M["glacial"], bevel=0.08, segments=2)

# threshold apron flush at exactly Z=40.0 and inner floor slabs
B.box("portal_threshold_apron", (25.175, 0.0, FZ - 0.21), (1.65, 15.86, 0.42), M["ashlar"], bevel=0.05, segments=2)
B.box("portal_threshold_nosing", (25.175, 0.0, FZ - 0.30), (1.98, 16.24, 0.14), M["deep"], bevel=0.04, segments=1)
rows_x = [6.25, 7.9, 9.8, 11.8, 13.9, 16.0, 18.1, 20.2, 22.0, 23.55]
for r in range(len(rows_x) - 1):
    xa, xb = rows_x[r], rows_x[r + 1]
    ncol = 4
    for cidx in range(ncol):
        ya = -7.6 + 15.2 * cidx / ncol
        yb = -7.6 + 15.2 * (cidx + 1) / ncol
        mk = "ashlar" if (r + cidx) % 4 else "deep"
        if r == len(rows_x) - 2:
            mk = "ashlar"
        B.box(f"portal_floor_slab_{r}_{cidx}", ((xa + xb) * 0.5, (ya + yb) * 0.5, FZ - 0.20), (xb - xa - 0.045, yb - ya - 0.045, 0.40),
              M[mk], bevel=0.04, segments=1)
# floor under threshold base hidden below, close dark seam
B.box("portal_floor_dark_bed", (14.85, 0.0, FZ - 0.46), (18.4, 16.2, 0.25), M["cave"], bevel=0.0)

# inner frozen great gate at X=13.1 (two leaves, bands, runes, central sigil)
GATE_X = 13.1
for s in (-1, 1):
    B.box(f"inner_gate_leaf_{'p' if s > 0 else 'n'}", (GATE_X + 0.08 * s, s * 2.86, FZ + 8.35), (0.55, 5.55, 16.55), M["deep"], bevel=0.10, segments=2)
    # vertical bronze studs / bands across each leaf
    for k in range(4):
        B.box(f"inner_gate_band_{'p' if s > 0 else 'n'}_{k}", (GATE_X + 0.39, s * 2.86, FZ + 1.7 + k * 4.05), (0.16, 5.45, 0.38), M["bronze"], bevel=0.055, segments=2)
    for k in range(5):
        for col in (-1.35, 1.35):
            B.sphere_uv(f"inner_gate_stud_{'p' if s > 0 else 'n'}_{k}_{col}", (GATE_X + 0.48, s * (2.86 + col * 0.95), FZ + 2.9 + k * 2.85),
                        (0.10, 0.12, 0.12), M["bronze"], segments=8, rings=5)
    # leaf runes
    for k in range(5):
        C.rune_glyph(f"inner_gate_rune_{'p' if s > 0 else 'n'}_{k}", (GATE_X + 0.38, s * (0.72 + k * 0.66), FZ + 8.2),
                     (0, s, 0), (0, 0, 1), (1, 0, 0), 0.82, M["rune"] if k % 2 else M["glow_cyan"], k + (1 if s > 0 else 0),
                     wfac=0.42, bar_w=0.11, bar_d=0.08)
B.ring_torus("inner_gate_sigil_ring", (GATE_X + 0.47, 0.0, FZ + 8.3), 1.05, 0.17, M["bronze"], segments=28, sides=8, axis="X")
B.ring_torus("inner_gate_sigil_ring_inner", (GATE_X + 0.54, 0.0, FZ + 8.3), 0.65, 0.085, M["glacial"], segments=22, sides=6, axis="X")
for k in range(8):
    a = k * TAU / 8
    p0 = (GATE_X + 0.58, math.cos(a) * 0.24, FZ + 8.3 + math.sin(a) * 0.24)
    p1 = (GATE_X + 0.58, math.cos(a) * 0.92, FZ + 8.3 + math.sin(a) * 0.92)
    B.beam(f"inner_gate_sigil_ray_{k}", p0, p1, 0.09, 0.07, M["glow_cyan"], up=(1, 0, 0), bevel=0.016)
C.crystal("inner_gate_sigil_heart", (GATE_X + 0.58, 0, FZ + 8.3), (1, 0, 0), 0.52, 0.30, 6, M["glow_pale"], seed=4701, twist=0.3, rough=0.14)
# lintel block over gate
B.box("inner_gate_lintel", (GATE_X + 0.1, 0, FZ + 17.15), (1.3, 12.4, 1.25), M["ashlar"], bevel=0.12, segments=2)
for s in (-1, 1):
    B.box(f"inner_gate_jamb_{'p' if s > 0 else 'n'}", (GATE_X + 0.1, s * 6.0, FZ + 8.4), (1.4, 1.25, 16.8), M["ashlar"], bevel=0.11, segments=2)
    # ice stalactites hanging from lintel corners
    C.icicle(f"inner_gate_icicle_{'p' if s > 0 else 'n'}_0", (GATE_X + 0.55, s * 5.2, FZ + 16.56), 2.2, 0.17, (0, 0, 0), M["glacial"], 6, 4710 + s)
    C.icicle(f"inner_gate_icicle_{'p' if s > 0 else 'n'}_1", (GATE_X + 0.55, s * 3.4, FZ + 16.56), 1.35, 0.13, (0, 0, 0), M["deep"], 6, 4720 + s)

# interior hanging lanterns (emissive; no runtime lights embedded)
for li, (lx, ly, lz, sc) in enumerate(((21.6, 5.85, 49.65, 1.30), (21.6, -5.85, 49.65, 1.30))):
    C.lantern(f"portal_interior_lantern_{li}", (lx, ly, lz), M, scale=sc, arm_from=(lx, math.copysign(8.1, ly), lz + 0.82))
    B.beam(f"portal_interior_lantern_brace_{li}", (lx, math.copysign(8.1, ly), lz + 0.25), (lx, math.copysign(6.6, ly), lz + 0.95), 0.08, 0.09, M["bronze"], up=(0, 0, 1), bevel=0.02)
# icicle curtains near the entrance soffit
for k in range(20):
    side = 1 if k % 2 == 0 else -1
    xx = 24.9 - (k // 2) * 0.38
    # roof height at y=±4.2
    hwx = 8.1
    zz = TUN_SPRING + (tun_apex(xx) - TUN_SPRING) * (1.0 - (4.2 / hwx) ** 1.55) - 0.25
    C.icicle(f"portal_soffit_icicle_{k}", (xx, side * R.uniform(2.2, 5.8), zz), R.uniform(0.7, 2.0), R.uniform(0.09, 0.17),
             (R.uniform(-0.04, 0.04), R.uniform(-0.04, 0.04)), M["glacial"] if k % 3 else M["deep"], 6, 4760 + k)

print("TUNNEL_DONE", len(bpy.data.objects), flush=True)


# ===========================================================================
# FORTIFIED FLANK HALLS with arcades, buttresses, lancets, balcony, runes
# ===========================================================================
def build_hall(label, sgn, x0, x1, Yp, nbays, z0, ztop, seed, balcony=True, banner_bays=None, rune_phase=0):
    rr = random.Random(seed)
    width = x1 - x0
    Yf = Yp + sgn * 0.38
    # recessed dark core
    B.box(f"{label}_core", ((x0 + x1) * 0.5, Yp - sgn * 2.0, (z0 + ztop) * 0.5), (width + 0.55, 4.8, ztop - z0 + 0.2), M["deep"], bevel=0.08, segments=1)
    # ashlar facing blocks (nine courses)
    nrows, ncols = 9, nbays * 2
    ch = (ztop - z0) / nrows
    cw = width / ncols
    for row in range(nrows):
        stagger = 0.0
        for col in range(ncols):
            cx = x0 + (col + 0.5 + stagger) * cw
            if cx > x1 - 0.08:
                continue
            roll = rr.random()
            mk = "ashlar" if roll < 0.66 else ("glacial" if roll < 0.86 else ("deep" if roll < 0.95 else "basalt"))
            B.box(f"{label}_ashlar_{row}_{col}", (cx + rr.uniform(-0.02, 0.02), Yp + sgn * 0.18, z0 + (row + 0.5) * ch),
                  (cw - 0.06, 0.40, ch - 0.06), M[mk], bevel=0.055, segments=1,
                  rot=(rr.uniform(-0.008, 0.008), 0, rr.uniform(-0.008, 0.008)))
    # heavy plinth band
    for b in range(nbays):
        cx = x0 + (b + 0.5) * width / nbays
        bw = width / nbays
        mk = "ashlar" if b % 2 else "deep"
        B.box(f"{label}_plinth_{b}", (cx, Yf + sgn * 0.22, z0 + 1.25), (bw - 0.12, 0.70, 2.5), M[mk], bevel=0.11, segments=2)
        B.box(f"{label}_plinth_cap_{b}", (cx, Yf + sgn * 0.34, z0 + 2.62), (bw - 0.06, 0.94, 0.24), M["glacial"], bevel=0.07, segments=2)
    bounds = [x0 + width * k / nbays for k in range(nbays + 1)]
    centers = [(bounds[k] + bounds[k + 1]) * 0.5 for k in range(nbays)]
    bayw = width / nbays
    # arcade level
    AZ = z0 + 6.7
    W_a, S_a, H_a, C_a = bayw * 0.355, 2.5, 5.15, bayw * 0.13
    arch_a = C.pointed_arch(W_a, S_a, H_a, C_a)
    for b, xc in enumerate(centers):
        # glowing/glazed backdrop
        gl = M["glass_amber"] if (b + (0 if sgn > 0 else 1)) % 3 == 0 else (M["glass_cyan"] if (b + rune_phase) % 4 == 1 else M["glass_dark"])
        outline = [(-W_a, 0.0), (W_a, 0.0)] + arch_a["curve"](1, 0.0, 8) + list(reversed(arch_a["curve"](-1, 0.0, 8)))
        B.extrude_poly(f"{label}_arcade_glass_{b}", outline, 0.14, gl, origin=(xc, Yf + sgn * 0.10, AZ), U=(1, 0, 0), V=(0, 0, 1), N=(0, sgn, 0), bevel=0.025)
        C.arch_ring(f"{label}_arcade_ring_{b}", arch_a, 0.34, sgn, 0.0, 0.38, 0.58, 7, [M["ashlar"], M["glacial"], M["ashlar"], M["deep"]],
                    U=(1, 0, 0), V=(0, 0, 1), N=(0, sgn, 0), origin=(xc, Yf, AZ), bevel=0.055, phase=b, segments=1)
        C.arch_ring(f"{label}_arcade_hood_{b}", arch_a, 0.40, sgn, 0.43, 0.76, 0.35, 8, [M["glacial"], M["deep"], M["ashlar"]],
                    U=(1, 0, 0), V=(0, 0, 1), N=(0, sgn, 0), origin=(xc, Yf, AZ), bevel=0.05, phase=b + 1, segments=1)
        # slender bronze mullions in the opening + imposts
        B.beam(f"{label}_arcade_mull_{b}", (xc, Yf + sgn * 0.38, AZ + 0.05), (xc, Yf + sgn * 0.38, AZ + H_a - 0.2), 0.075, 0.075, M["bronze"], up=(0, sgn, 0), bevel=0.015)
        for s in (-1, 1):
            B.beam(f"{label}_arcade_transom_{b}_{s}", (xc + s * W_a * 0.52, Yf + sgn * 0.38, AZ + S_a + 0.35), (xc, Yf + sgn * 0.38, AZ + S_a + 0.35), 0.06, 0.06, M["bronze"], up=(0, sgn, 0), bevel=0.012)
            B.box(f"{label}_impost_{b}_{s}", (xc + s * (W_a + 0.34), Yf + sgn * 0.44, AZ + S_a - 0.05), (0.56, 0.72, 0.26), M["ashlar"], bevel=0.06, segments=2)
        # rune frieze plaque above each arch
        zrun = AZ + H_a + 0.95
        B.box(f"{label}_rune_plaque_{b}", (xc, Yf + sgn * 0.22, zrun), (bayw * 0.72, 0.20, 0.96), M["deep"], bevel=0.055, segments=2)
        C.rune_band(f"{label}_runes_{b}", (xc, Yf + sgn * 0.34, zrun), (1, 0, 0), (0, 0, 1), (0, sgn, 0), 3, bayw * 0.20, 0.62,
                    [M["rune"], M["glow_cyan"], M["glow_pale"]], phase=b + rune_phase, bar_w=0.09, bar_d=0.075)
    # upper level: lancet windows / central balcony doorway
    door_bay = nbays // 2 if balcony else -1
    ZL = AZ + H_a + 1.95
    for b, xc in enumerate(centers):
        if b == door_bay:
            continue
        gl = M["glass_cyan"] if (b + rune_phase) % 3 else M["glass_amber"]
        if (b + rune_phase) % 5 == 4:
            gl = M["glass_dark"]
        C.lancet_window_y(f"{label}_lancet_{b}", xc, Yf + sgn * 0.42, ZL, bayw * 0.30, 4.75, gl, M, ny=sgn)
    if balcony:
        xc = centers[door_bay]
        zbal = ZL - 0.42
        # balcony floor, corbels
        B.box(f"{label}_balcony_slab", (xc, Yp + sgn * 1.56, zbal - 0.2), (bayw * 0.97, 2.5, 0.42), M["ashlar"], bevel=0.09, segments=2)
        B.box(f"{label}_balcony_edge", (xc, Yp + sgn * 2.82, zbal - 0.16), (bayw * 1.0, 0.16, 0.5), M["deep"], bevel=0.05, segments=2)
        for k, dx in enumerate((-bayw * 0.36, -bayw * 0.12, bayw * 0.12, bayw * 0.36)):
            B.box(f"{label}_balcony_corbel_{k}", (xc + dx, Yp + sgn * 1.02, zbal - 0.62), (0.52, 1.55, 0.72), M["deep"] if k % 2 else M["glacial"], bevel=0.09, segments=2, rot=(sgn * 0.18, 0, 0))
        # balustrade
        rails_y = Yp + sgn * 2.79
        nposts = 9
        for k in range(nposts):
            px = xc - bayw * 0.46 + bayw * 0.92 * k / (nposts - 1)
            B.box(f"{label}_balcony_post_{k}", (px, rails_y, zbal + 0.52), (0.24, 0.26, 1.08), M["ashlar"] if k % 2 else M["deep"], bevel=0.045, segments=2)
            if k % 2 == 0:
                C.snow_drift(f"{label}_balcony_post_snow_{k}", (px, rails_y, zbal + 1.08), (0.23, 0.24, 0.12), seed + k, 0.18, subdiv=1, mat=M["snow"])
        B.box(f"{label}_balcony_rail", (xc, rails_y, zbal + 1.12), (bayw * 0.96, 0.34, 0.22), M["glacial"], bevel=0.065, segments=2)
        for s in (-1, 1):
            B.box(f"{label}_balcony_side_rail_{s}", (xc + s * bayw * 0.455, Yp + sgn * 1.62, zbal + 1.12), (0.28, 2.34, 0.22), M["glacial"], bevel=0.06, segments=2)
            for k in range(3):
                B.box(f"{label}_balcony_side_post_{s}_{k}", (xc + s * bayw * 0.455, Yp + sgn * (0.72 + k * 0.78), zbal + 0.52), (0.26, 0.26, 1.04), M["deep"], bevel=0.045, segments=2)
        # balcony doorway (bronze-bound frozen double door under a pointed head)
        Wd, Sd, Hd, Cd = bayw * 0.185, 2.75, 4.95, bayw * 0.07
        arch_d = C.pointed_arch(Wd, Sd, Hd, Cd)
        ZD = zbal + 0.02
        outline_d = [(-Wd, 0), (Wd, 0)] + arch_d["curve"](1, 0.0, 7) + list(reversed(arch_d["curve"](-1, 0.0, 7)))
        B.extrude_poly(f"{label}_door_leaves", outline_d, 0.22, M["deep"], origin=(xc, Yf + sgn * 0.44, ZD), U=(1, 0, 0), V=(0, 0, 1), N=(0, sgn, 0), bevel=0.05)
        C.arch_ring(f"{label}_door_ring", arch_d, 0.52, sgn, 0.0, 0.40, 0.68, 7, [M["glacial"], M["deep"], M["ashlar"], M["glacial"]],
                    U=(1, 0, 0), V=(0, 0, 1), N=(0, sgn, 0), origin=(xc, Yf, ZD), bevel=0.055, phase=2, segments=1)
        # bronze straps, studs, glowing seam
        for k, zz in enumerate((0.75, 2.0, 3.25)):
            B.beam(f"{label}_door_strap_{k}", (xc - Wd * 0.9, Yf + sgn * 0.61, ZD + zz), (xc + Wd * 0.9, Yf + sgn * 0.61, ZD + zz), 0.2, 0.14, M["bronze"], up=(0, sgn, 0), bevel=0.035)
        B.beam(f"{label}_door_seam", (xc, Yf + sgn * 0.64, ZD + 0.12), (xc, Yf + sgn * 0.64, ZD + Sd + 1.5), 0.10, 0.10, M["rune"], up=(0, sgn, 0), bevel=0.02)
        for s in (-1, 1):
            B.sphere_uv(f"{label}_door_knob_{s}", (xc + s * 0.30, Yf + sgn * 0.66, ZD + 2.45), (0.13, 0.13, 0.16), M["bronze"], segments=10, rings=6)
        C.crystal(f"{label}_door_crest", (xc, Yf + sgn * 0.62, ZD + Sd + 1.72), (0, sgn * 0.55, 0.84), 0.9, 0.30, 5, M["glow_cyan"], seed=seed + 55, twist=0.25, rough=0.16)
        # snow on balcony slab corners and rail
        C.snow_drift(f"{label}_balcony_snow_left", (xc - bayw * 0.36, rails_y, zbal + 1.23), (0.75, 0.26, 0.16), seed + 71, 0.2, subdiv=1, mat=M["snow"])
        C.snow_drift(f"{label}_balcony_snow_right", (xc + bayw * 0.30, rails_y, zbal + 1.23), (0.62, 0.24, 0.15), seed + 72, 0.2, subdiv=1, mat=M["snow"])
    # buttresses at every bay boundary
    for bi, xb in enumerate(bounds):
        nsteps = 5
        bh = (ztop + 1.3 - (z0 - 0.4)) / nsteps
        for k in range(nsteps):
            dep = 1.48 - k * 0.125
            bw = 1.15 - k * 0.07
            zc = (z0 - 0.4) + (k + 0.5) * bh
            B.box(f"{label}_buttress_{bi}_{k}", (xb, Yp + sgn * (0.30 + dep * 0.5), zc), (bw, dep, bh - 0.06),
                  M["ashlar"] if (k + bi) % 2 == 0 else (M["glacial"] if k % 2 else M["deep"]), bevel=0.085, segments=1)
        top_dep = 1.48 - (nsteps - 1) * 0.125
        top_y = Yp + sgn * (0.30 + top_dep * 0.5)
        C.snow_drift(f"{label}_buttress_snow_{bi}", (xb, top_y, ztop + 1.3 + 0.04), (0.62, 0.56, 0.30), seed + 80 + bi, 0.20, subdiv=2, mat=M["snow"])
        if bi % 2 == 0:
            C.crystal(f"{label}_buttress_crystal_{bi}", (xb, top_y - sgn * 0.12, ztop + 1.42), (rr.uniform(-0.12, 0.12), sgn * 0.12, 0.97),
                      rr.uniform(1.7, 2.9), rr.uniform(0.26, 0.38), 5, M["deep"] if bi % 4 == 0 else M["glacial"], seed=seed + 90 + bi, bend=(0.15, 0, 0), twist=0.3, rough=0.2)
    # banners on selected buttress fronts
    if banner_bays is None:
        banner_bays = [1, nbays - 2] if nbays >= 4 else [1]
    for bb in banner_bays:
        xb = bounds[bb]
        yb = Yp + sgn * (0.30 + 1.48 + 0.10)
        C.banner_y(f"{label}_banner_{bb}", xb, yb, ztop - 2.3, 0.90, 6.5, M, dy=sgn, rows=15, cols=4)
        for s in (-1, 1):
            B.beam(f"{label}_banner_hook_{bb}_{s}", (xb + s * 0.52, yb - sgn * 0.22, ztop - 2.24), (xb + s * 0.52, yb + sgn * 0.16, ztop - 2.24), 0.085, 0.085, M["bronze"], up=(0, 0, 1), bevel=0.02)
    # lanterns on the buttresses flanking the central bay
    lantern_bounds = [nbays // 2, nbays // 2 + 1]
    for lb in lantern_bounds:
        if 0 <= lb < len(bounds):
            xb = bounds[lb]
            lz = AZ + H_a + 2.5
            C.lantern(f"{label}_lantern_{lb}", (xb, Yf + sgn * 2.55, lz), M, scale=1.22, arm_from=(xb, Yf + sgn * 1.42, lz + 0.78))
    # cornice + parapet + merlons
    B.box(f"{label}_cornice_a", ((x0 + x1) * 0.5, Yp + sgn * 0.42, ztop + 0.12), (width + 1.1, 1.55, 0.34), M["ashlar"], bevel=0.085, segments=2)
    B.box(f"{label}_cornice_b", ((x0 + x1) * 0.5, Yp + sgn * 0.56, ztop + 0.45), (width + 1.45, 1.85, 0.32), M["deep"], bevel=0.09, segments=2)
    B.box(f"{label}_parapet_core", ((x0 + x1) * 0.5, Yp + sgn * 0.22, ztop + 1.08), (width + 0.9, 0.86, 0.95), M["deep"], bevel=0.07, segments=2)
    C.merlon_row_y(f"{label}_parapet", Yp + sgn * 0.54, x0 - 0.62, x1 + 0.62, ztop + 1.55, nbays * 2 + 1, M["ashlar"], M,
                   thick=0.78, h=1.22, wfrac=0.57, snow=True, seed=seed + 110)
    for k in range(nbays):
        sx = x0 + (k + 0.5) * bayw
        C.snow_drift(f"{label}_cornice_snow_{k}", (sx, Yp + sgn * 0.86, ztop + 0.66), (bayw * 0.30, 0.64, 0.25), seed + 130 + k, 0.22, subdiv=2, mat=M["snow"])
    # roof snowfield
    for k in range(nbays):
        sx = x0 + (k + 0.5) * (width / nbays)
        C.snow_drift(f"{label}_roof_snow_{k}", (sx + rr.uniform(-0.3, 0.3), Yp - sgn * 1.15, ztop + 1.65), (bayw * 0.44, 1.65, 0.52), seed + 150 + k, 0.25, subdiv=2, mat=M["snow"])
    # icicle fringe under the cornice between buttresses
    for b, xc in enumerate(centers):
        for k in range(5):
            px = xc + (k - 2) * bayw * 0.14 + rr.uniform(-0.08, 0.08)
            top = (px, Yf + sgn * 1.32, ztop - 0.12)
            C.icicle(f"{label}_cornice_icicle_{b}_{k}", top, rr.uniform(0.4, 1.35), rr.uniform(0.075, 0.13), (0, sgn * rr.uniform(-0.03, 0.05), 0),
                     M["glacial"] if k % 2 else M["deep"], 6, seed + 170 + b * 8 + k)
    # side end walls: quick ashlar courses facing the two ends
    for sx, ex in ((-1, x0 - 0.26), (1, x1 + 0.26)):
        for row in range(7):
            for col in range(2):
                B.box(f"{label}_endwall_{sx}_{row}_{col}", (ex, Yp - sgn * 0.2 - (col + 0.5) * 1.15 + (0 if sgn > 0 else 0), z0 + 1.0 + (row + 0.5) * ((ztop - z0) / 7)),
                      (0.42, 1.10, (ztop - z0) / 7 - 0.06), M["ashlar"] if (row + col) % 3 else M["glacial"], bevel=0.05, segments=1)
        C.icicle(f"{label}_corner_icicle_{sx}", (ex + sx * 0.22, Yp + sgn * 0.85, ztop - 0.15), 1.9, 0.15, (0, 0, 0), M["glacial"], 6, seed + 190 + sx)


B.set_collection("11_South_Hall_Arcade")
build_hall("south_hall", 1, -12.0, 13.2, 36.0, 5, 7.2, 36.1, 4801, balcony=True, banner_bays=[1, 4], rune_phase=1)
# The north flank is intentionally left as a sheer ice-rock face so the
# mountain retains a strong two-peak silhouette from the rear; the single
# terraced South Hall carries the arcade, balcony and heraldry.

print("HALLS_DONE", len(bpy.data.objects), flush=True)

# ===========================================================================
# SOUTHEAST FROZEN POSTERN -- lower fortified outwork with gate and stair
# ===========================================================================
B.set_collection("13_Southeast_Postern")
GXc = 26.1          # core front plane
GYc = 27.0          # gate centre in Y
GB = 4.2            # gate floor height
GT = 24.6           # parapet datum
GW, GS, GH, GC = 2.3, 5.9, 11.25, 0.95
GARCH = C.pointed_arch(GW, GS, GH, GC)
rrp = random.Random(4901)
# massive body embedded back into the southeast crag
B.box("postern_body", (GXc - 5.1, GYc, (GB + 1.0 + GT) * 0.5), (10.4, 11.3, GT - 3.2), M["deep"], bevel=0.10, segments=1)
B.box("postern_body_plinth", (GXc - 5.4, GYc, 3.9), (11.7, 12.2, 4.2), M["basalt"], bevel=0.12, segments=1)
# individual ashlar facing blocks on the east face
nrows_p, ncols_p = 8, 5
chp = (GT - 3.4) / nrows_p
cwp = 11.3 / ncols_p
for row in range(nrows_p):
    for col in range(ncols_p):
        xcol = GYc - 5.65 + (col + 0.5) * cwp
        roll = rrp.random()
        mk = "ashlar" if roll < 0.64 else ("glacial" if roll < 0.84 else ("deep" if roll < 0.94 else "basalt"))
        if (row + col) % 11 == 0:
            mk = "ashlar"
        B.box(f"postern_ashlar_{row}_{col}", (GXc + 0.18, xcol + rrp.uniform(-0.02, 0.02), 3.4 + (row + 0.5) * chp),
              (0.42, cwp - 0.06, chp - 0.06), M[mk], bevel=0.06, segments=1)
# jamb blocks and plinths either side of gate opening
for side in (-1, 1):
    B.box(f"postern_jamb_plinth_{'p' if side > 0 else 'n'}", (GXc + 0.40, GYc + side * (GW + 0.52), GB + 0.48), (0.98, 1.04, 1.05), M["deep"], bevel=0.10, segments=2)
# gate glass and frozen portcullis
outline_g = [(-GW, 0.0), (GW, 0.0)] + GARCH["curve"](1, 0.0, 8) + list(reversed(GARCH["curve"](-1, 0.0, 8)))
B.extrude_poly("postern_gate_recess", outline_g, 0.14, M["glass_dark"], origin=(GXc + 0.41, GYc, GB), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.03)
C.arch_ring("postern_voussoir", GARCH, 0.92, 1, 0.0, 0.58, 0.86, 9, [M["ashlar"], M["glacial"], M["ashlar"], M["deep"]],
            U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), origin=(GXc, 0, GB), bevel=0.06, phase=1, segments=1)
C.arch_ring("postern_hood", GARCH, 1.04, 1, 0.64, 1.04, 0.62, 10, [M["glacial"], M["deep"], M["ashlar"]],
            U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), origin=(GXc, 0, GB), bevel=0.055, phase=0, segments=1)
for k, yy in enumerate([-2.06 + 0.515 * i for i in range(9)]):
    topv = GARCH["half_width"](0.0)  # W
    if abs(yy) < GW - 0.1:
        # height of arch curve at this offset
        add = 0.0
        # invert: y = -C + R cos(a) -> a = acos((y+C)/R)
        a = math.acos(max(-1.0, min(1.0, (abs(yy) + GC) / GARCH["R"])))
        vtop = GARCH["YC"] + GARCH["R"] * math.sin(a) - 0.26
    else:
        vtop = GS
    vtop = max(GS + 0.5, vtop)
    B.beam(f"postern_portcullis_vbar_{k}", (GXc + 0.79, GYc + yy, GB + 0.05), (GXc + 0.79, GYc + yy, GB + vtop), 0.17, 0.16,
           M["bronze"] if k % 3 else M["iron"], up=(1, 0, 0), bevel=0.03)
    C.crystal(f"postern_portcullis_fang_{k}", (GXc + 0.79, GYc + yy, GB + 0.08), (0, 0, -1), 0.62 + (0.16 if k % 3 == 0 else 0), 0.115, 6, M["bronze"], seed=4910 + k, twist=0.2, rough=0.2)
for k, vv in enumerate((2.2, 4.25, 6.3, 8.35)):
    ww = GARCH["half_width"](vv) - 0.2
    B.beam(f"postern_portcullis_hbar_{k}", (GXc + 0.83, GYc - ww, GB + vv), (GXc + 0.83, GYc + ww, GB + vv), 0.15, 0.14, M["bronze"], up=(0, 0, 1), bevel=0.026)
# keystone with glowing star
B.extrude_poly("postern_keystone", [(-0.52, GH - 0.6), (0.52, GH - 0.6), (0.80, GH + 0.35), (0.42, GH + 1.25), (0.0, GH + 1.65),
                                    (-0.42, GH + 1.25), (-0.80, GH + 0.35)], 0.62, M["glacial"], origin=(GXc + 0.86, GYc, GB), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.07, segments=2)
B.crystal("postern_keystone_heart", (GXc + 1.2, GYc, GB + GH + 0.52), (1, 0, 0), 0.55, 0.30, 6, M["glow_cyan"], seed=4940, twist=0.3, rough=0.15)
# stair flight descending east from the portcullis
for i in range(7):
    top_z = GB - (6 - i) * 0.60
    cx = GXc + 0.42 + (6 - i) * 0.56 + 0.28
    B.box(f"postern_stair_{i}", (cx, GYc, max(0.25, top_z * 0.5 + 0.05)), (0.58, 4.78, max(0.5, top_z - 0.0)), M["ashlar"] if i % 2 else M["deep"], bevel=0.075, segments=2)
    if i in (0, 2, 4):
        C.snow_drift(f"postern_stair_snow_{i}", (cx + 0.04, GYc - 1.55 + i * 0.33, top_z + 0.06), (0.36, 1.18, 0.19), 4950 + i, 0.22, subdiv=1, mat=M["snow"])
# facade buttresses at either side of the gate
for sbi, side in enumerate((-1, 1)):
    xb = GYc + side * 5.05
    nst = 5
    for k in range(nst):
        dep = 1.25 - k * 0.11
        zc = 1.45 + (k + 0.5) * ((GT + 0.8 - 1.45) / nst)
        B.box(f"postern_buttress_{sbi}_{k}", (GXc + 0.40 + dep * 0.5, xb, zc), (dep, 1.16 - k * 0.07, (GT + 0.8 - 1.45) / nst - 0.06),
              M["ashlar"] if k % 2 == 0 else M["glacial"], bevel=0.08, segments=1)
    C.snow_drift(f"postern_buttress_snow_{sbi}", (GXc + 0.72, xb, GT + 0.84), (0.56, 0.58, 0.28), 4960 + sbi, 0.2, subdiv=2, mat=M["snow"])
    C.crystal(f"postern_buttress_crystal_{sbi}", (GXc + 0.70, xb - side * 0.1, GT + 0.98), (0.08, side * 0.1, 0.98), 2.5, 0.36, 5, M["glacial"], seed=4965 + sbi, bend=(0.12, 0, 0), twist=0.3, rough=0.2)
# rune plaque above arch, banners, lantern
B.box("postern_rune_plaque", (GXc + 0.44, GYc, 18.55), (0.24, 5.1, 1.04), M["deep"], bevel=0.06, segments=2)
C.rune_band("postern_runes", (GXc + 0.58, GYc, 18.55), (0, 1, 0), (0, 0, 1), (1, 0, 0), 5, 0.88, 0.68, [M["rune"], M["glow_cyan"], M["glow_pale"]], phase=2, bar_w=0.10, bar_d=0.075)
for s in (-1, 1):
    C.banner_x(f"postern_banner_{'p' if s > 0 else 'n'}", GXc + 0.48, GYc + s * 3.86, 20.95, 0.82, 5.1, M, dx=1, rows=14, cols=4, wave_amp=0.05)
    B.beam(f"postern_banner_hook_{'p' if s > 0 else 'n'}", (GXc + 0.42, GYc + s * 3.43, 21.02), (GXc + 0.62, GYc + s * 3.43, 21.02), 0.075, 0.075, M["bronze"], up=(0, 0, 1), bevel=0.02)
C.lantern("postern_lantern", (GXc + 1.42, GYc, 20.75), M, scale=1.10, arm_from=(GXc + 0.42, GYc, 21.45))
# cornice, parapet, merlons, snow
B.box("postern_cornice_a", (GXc + 0.18, GYc, GT + 0.10), (2.45, 12.5, 0.34), M["ashlar"], bevel=0.085, segments=2)
B.box("postern_cornice_b", (GXc + 0.10, GYc, GT + 0.44), (2.85, 12.9, 0.32), M["deep"], bevel=0.09, segments=2)
B.box("postern_parapet_core", (GXc - 0.42, GYc, GT + 1.02), (1.0, 12.05, 0.88), M["glacial"], bevel=0.07, segments=2)
C.merlon_row_x("postern_parapet", GXc - 0.42, GYc - 5.65, GYc + 5.65, GT + 1.46, 7, M["ashlar"], M, thick=0.88, h=1.08, wfrac=0.57, snow=True)
for k in range(4):
    C.snow_drift(f"postern_roof_snow_{k}", (GXc - 2.0 - k * 0.9, GYc - 3.3 + k * 2.2, GT + 1.52), (1.75, 2.2, 0.55), 4970 + k, 0.24, subdiv=2, mat=M["snow"])
# crystal clusters at the foot of the postern
crystal_cluster("postern_foot_crystals_p", (GXc + 1.25, GYc + 5.95, 0.35), 4, 1.75, 4980, spread=1.5, mats=[M["glacial"], M["deep"], M["ice_blue"]])
crystal_cluster("postern_foot_crystals_n", (GXc + 1.35, GYc - 5.95, 0.30), 3, 1.45, 4985, spread=1.4, mats=[M["glacial"], M["deep"], M["ice_blue"]])
# flanking low guard walls extending from the postern to the mountain
for s, side in enumerate((-1, 1)):
    yb = GYc + side * 6.2
    for k in range(4):
        B.box(f"postern_wing_wall_{s}_{k}", (GXc - 1.4 - k * 2.25, yb + side * k * 0.38, 3.4 + (0.2 if k % 2 else 0)), (2.3, 1.25, 6.4 - k * 0.35),
              M["ashlar"] if k % 2 else M["deep"], bevel=0.09, segments=1, rot=(0, 0, side * 0.10))
        C.merlon_row_x(f"postern_wing_merl_{s}_{k}", GXc - 1.4 - k * 2.25, yb + side * k * 0.38 - 0.48, yb + side * k * 0.38 + 0.48, 6.65 - k * 0.35 + 0.2, 1, M["ashlar"], M, thick=0.95, h=0.95, wfrac=0.9, snow=False)
        if k % 2 == 0:
            C.snow_drift(f"postern_wing_snow_{s}_{k}", (GXc - 1.4 - k * 2.25, yb + side * k * 0.38, 7.65 - k * 0.35 + 0.2), (0.62, 0.62, 0.26), 4990 + k + s * 5, 0.22, subdiv=1, mat=M["snow"])

print("POSTERN_DONE", len(bpy.data.objects), flush=True)

# ===========================================================================
# WEST WATCHER'S DOOR (rear orbit interest, half-buried in the west crown)
# ===========================================================================
B.set_collection("14_West_Watchers_Door")
wp = POS_W(PI, 0.37)
w_base_z = wp.z - 0.4
WD_W, WD_S, WD_H, WD_C = 1.55, 2.05, 4.3, 0.62
WARCH = C.pointed_arch(WD_W, WD_S, WD_H, WD_C)
# facing -X: U=-Y so that the arch stays upright and N=(-1,0,0)
WO = (wp.x - 0.7, wp.y, w_base_z)
WU, WV, WN = (0, -1, 0), (0, 0, 1), (-1, 0, 0)
B.box("west_door_surround", (wp.x - 0.35, wp.y, w_base_z + 3.2), (2.6, 5.8, 8.6), M["ashlar"], bevel=0.12, segments=2, rot=(0, 0.06, 0))
B.box("west_door_surround_cap", (wp.x - 0.25, wp.y, w_base_z + 7.55), (3.2, 6.3, 0.55), M["deep"], bevel=0.10, segments=2, rot=(0, 0.06, 0))
outline_w = [(-WD_W, 0.0), (WD_W, 0.0)] + WARCH["curve"](1, 0.0, 8) + list(reversed(WARCH["curve"](-1, 0.0, 8)))
B.extrude_poly("west_door_gate", outline_w, 0.30, M["deep"], origin=(WO[0] - 0.05, WO[1], WO[2]), U=WU, V=WV, N=WN, bevel=0.06)
C.arch_ring("west_door_ring", WARCH, 0.42, 1, 0.0, 0.42, 0.64, 8, [M["glacial"], M["deep"], M["ashlar"]], U=WU, V=WV, N=WN, origin=WO, bevel=0.06, phase=2, segments=1)
for k, zz in enumerate((0.55, 1.75, 2.95)):
    B.beam(f"west_door_strap_{k}", (WO[0] - 0.4, WO[1] - 1.35, WO[2] + zz), (WO[0] - 0.4, WO[1] + 1.35, WO[2] + zz), 0.18, 0.12, M["bronze"], up=WN, bevel=0.03)
B.beam("west_door_seam", (WO[0] - 0.42, WO[1], WO[2] + 0.15), (WO[0] - 0.42, WO[1], WO[2] + WD_S + 0.6), 0.09, 0.09, M["rune"], up=WN, bevel=0.02)
C.lantern("west_door_lantern", (wp.x - 1.75, wp.y + 2.45, w_base_z + 4.3), M, scale=1.0, arm_from=(wp.x - 1.5, wp.y + 2.45, w_base_z + 4.9))
C.snow_drift("west_door_snow", (wp.x - 0.15, wp.y, w_base_z + 7.88), (1.85, 2.75, 0.42), 5010, 0.24, subdiv=2, mat=M["snow"])
crystal_cluster("west_door_crystals", (wp.x - 1.1, wp.y - 2.3, w_base_z - 0.1), 3, 1.6, 5015, spread=1.0, mats=[M["glacial"], M["deep"], M["ice_blue"]])

# ===========================================================================
# FOOT OUTCROPS, ICE SHARDS, SNOW APRONS -- gently ground the footprint
# ===========================================================================
B.set_collection("15_Foot_Outcrops")
FOOT = [(-41.5, 9.0, 6.2, 5.4, 5.0, "basalt"), (-39.0, -12.0, 5.6, 5.2, 4.6, "basalt"), (-31.0, 24.0, 5.2, 5.8, 4.2, "deep"),
        (-34.5, -23.5, 5.4, 5.0, 4.1, "basalt"), (31.5, 17.5, 4.6, 5.2, 3.9, "basalt"), (30.5, -18.0, 4.9, 5.8, 4.0, "deep"),
        (8.0, 37.0, 5.6, 5.4, 4.2, "basalt"), (9.0, -37.5, 5.8, 5.6, 4.3, "basalt"), (-17.0, 36.0, 5.4, 5.2, 4.1, "deep"),
        (-18.0, -36.5, 5.6, 5.4, 4.2, "basalt"), (22.5, 34.0, 4.4, 4.8, 3.5, "basalt"), (-6.0, 40.5, 5.2, 4.4, 3.4, "basalt")]
for fi, (fx, fy, rx, ry, hh, mk) in enumerate(FOOT):
    ob = B.ico_blob(f"foot_outcrop_{fi}", (fx, fy, hh * 0.30), (rx, ry, hh), 5100 + fi * 3, M[mk], subdiv=2, amount=0.30, smooth=False, flat_bottom=-hh * 0.30, freq=1.5)
    ob.rotation_euler[2] = R.uniform(0, TAU)
    if fi % 2 == 0 or mk == "deep":
        C.snow_drift(f"foot_outcrop_snow_{fi}", (fx + R.uniform(-0.6, 0.6), fy + R.uniform(-0.6, 0.6), hh * 1.00), (rx * 0.68, ry * 0.62, 0.55), 5130 + fi, 0.24, subdiv=2, mat=M["snow"])
    if fi % 3 == 0:
        crystal_cluster(f"foot_cluster_{fi}", (fx + rx * 0.35, fy - ry * 0.2, hh * 0.85), 3, 1.35, 5150 + fi * 7, spread=1.2, mats=[M["glacial"], M["deep"], M["ice_blue"]])
# low snow aprons around the mountain foot (soft drifts)
for si, (th, dist, rr) in enumerate([(0.55, 40.5, 4.6), (0.95, 40.8, 4.0), (1.35, 39.5, 4.5), (1.8, 38.9, 4.2), (2.25, 39.2, 4.8),
                                     (2.75, 40.0, 4.4), (3.15, 41.0, 4.6), (3.65, 40.2, 4.3), (4.15, 39.0, 4.6), (4.65, 39.4, 4.2),
                                     (5.15, 40.3, 4.5), (5.67, 40.6, 4.0), (6.02, 39.4, 3.5), (-0.25, 39.2, 3.8)]):
    fx, fy = math.cos(th) * dist - 1.0, math.sin(th) * dist
    ob = C.snow_drift(f"foot_snow_apron_{si}", (fx, fy, 0.35), (rr, rr * 0.72, 0.72), 5200 + si, 0.26, subdiv=2, mat=M["snow"])
    ob.rotation_euler[2] = th + PI * 0.5
# broken ice shards around the east foot near the postern approach
for k, (sx, sy, sc) in enumerate([(35.5, 9.0, 1.4), (36.5, 3.0, 1.05), (34.2, -8.5, 1.25), (33.0, 22.5, 1.2), (30.5, 36.0, 1.3), (25.0, 39.0, 1.1)]):
    crystal_cluster(f"east_foot_shards_{k}", (sx, sy, 0.1), 4, sc, 5240 + k * 5, spread=1.6, mats=[M["glacial"], M["deep"], M["ice_blue"], M["ice_blue"]], first_glow=False)

print("ASSEMBLY_DONE objects=", len(bpy.data.objects), "tris(pre)=", sum(len(o.data.loop_triangles) if hasattr(o.data, 'loop_triangles') else 0 for o in bpy.data.objects if o.type == 'MESH'), flush=True)

# ===========================================================================
# SAVE SOURCE, EXPORT, STATS AND REVIEW RENDERS
# ===========================================================================
VIEWS = [
    {"name": "hero", "pos": (123.0, 118.0, 70.0), "target": (-3.0, 2.0, 50.0), "lens": 33, "samples": 26},
    {"name": "portal", "pos": (88.0, 12.0, 55.0), "target": (23.5, 0.0, 60.0), "lens": 36, "samples": 26},
    {"name": "flank", "pos": (95.0, 132.0, 52.0), "target": (-2.0, 18.0, 36.0), "lens": 38, "samples": 24},
    {"name": "rear", "pos": (-118.0, -108.0, 86.0), "target": (-5.0, 0.0, 47.0), "lens": 30, "samples": 22},
]
stats = C.finish(NAME, VIEWS, render_kwargs=dict(ground_color=(0.31, 0.39, 0.49), sun_color=(1.0, 0.82, 0.68),
                                                sun_energy=3.5, sky=(0.22, 0.35, 0.60), exposure=0.24, ground_z=-0.12, ground_size=420))
print("FINAL", {k: stats[k] for k in ("asset", "triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "size_xyz")}, flush=True)
