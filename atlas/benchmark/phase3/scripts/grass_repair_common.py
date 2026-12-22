"""Shared authoring helpers for the Grass Lands Phase 3 repair team.

Owns only Phase3_GrassWell / Phase3_Swamp* / Phase3_GrassRock* / Phase3_GrassBanner.
All assets are built on atlas_bench helpers, with sources, stats and renders
redirected into atlas/benchmark/phase3/.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler, noise
import atlas_bench as B

PH3 = HERE.parent
B.SOURCES = PH3 / "sources"
B.RENDERS = PH3 / "renders"
for _p in (B.SOURCES, B.RENDERS):
    _p.mkdir(parents=True, exist_ok=True)

PI = math.pi
TAU = math.tau
SWAMP_TEX = "phase3_grass_swamp"


def begin(name, seed):
    root = B.reset(name, seed)
    sc = bpy.context.scene
    sc.render.resolution_x = 1024
    sc.render.resolution_y = 768
    sc.render.resolution_percentage = 100
    return root


def swamp_pbr(name, stem, rough=0.8, normal_strength=1.0, uv_tile=1.0, **kw):
    return B.pbr(name, SWAMP_TEX, stem, rough=rough, normal_strength=normal_strength, uv_tile=uv_tile, **kw)


def finish(name, stats_extra=None):
    """Save .blend source, export GLB, write stats JSON (before any staging)."""
    stats = B.asset_stats()
    B.save_source(name)
    export_stats, glb_path = B.export_glb(name)
    export_stats["source_stats"] = stats
    if stats_extra:
        export_stats["notes"] = stats_extra
    B.write_stats(name, export_stats)
    print("EXPORT_STATS", name, export_stats["triangles"], export_stats["glb_bytes"],
          export_stats["size_xyz"], export_stats["bounds_blender_min"], export_stats["bounds_blender_max"], flush=True)
    return export_stats


def render(name, views, **kw):
    return B.stage_and_render(name, views, **kw)


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def rotate_obj(obj, rot, center=(0, 0, 0)):
    c = Vector(center)
    M = Matrix.Translation(c) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Translation(-c)
    obj.data.transform(M)
    obj.data.update()
    return obj


def stone_block(name, center, size, mat, rng, rot=(0, 0, 0), bevel=0.045, rough=0.06,
                subdiv=0, coll=None, freq=2.6, bevel_segments=2, taper=0.0):
    """Hand-shaped fieldstone: subdivided, noise-dented, bevelled cobble."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if subdiv:
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=subdiv, use_grid_fill=True)
    off = Vector((rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)))
    for v in bm.verts:
        p = v.co
        n1 = noise.noise(Vector((p.x, p.y, p.z)) * freq + off)
        n2 = noise.noise(Vector((p.x, p.y, p.z)) * freq * 2.3 + off * 0.5)
        d = 1.0 + rough * n1 + rough * 0.5 * n2
        v.co.x *= d
        v.co.y *= d
        v.co.z *= d
        if taper:
            v.co.x *= 1.0 + taper * (v.co.z / max(sz, 0.01))
            v.co.y *= 1.0 + taper * (v.co.z / max(sz, 0.01))
    if bevel > 0:
        edges = [e for e in bm.edges if e.calc_length() > 1e-5]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=bevel_segments,
                        affect="EDGES", profile=0.5, clamp_overlap=True)
    R = Euler(rot, "XYZ").to_matrix().to_4x4()
    T = Matrix.Translation(Vector(center))
    bmesh.ops.transform(bm, matrix=T @ R, verts=list(bm.verts))
    return B._finish_mesh(name, bm, mat, coll)


def cyl(name, p1, p2, radius, mat, sides=12, bevel=0.0, smooth=True, radii=None, uv_tile=None, coll=None):
    """Capped cylinder / tapered rod between two points (via B.tube)."""
    p1, p2 = Vector(p1), Vector(p2)
    steps = 2 if radii is None else len(radii)
    pts = [p1.lerp(p2, i / (steps - 1)) for i in range(steps)]
    rr = radius if radii is None else radii
    return B.tube(name, pts, rr, sides, mat, smooth=smooth, uv_tile=uv_tile, coll=coll)


class Geo:
    """Accumulates raw triangles/quads for many small parts into one mesh."""

    def __init__(self):
        self.verts = []
        self.faces = []

    def v(self, p):
        self.verts.append(tuple(p))
        return len(self.verts) - 1

    def quad(self, a, b, c, d):
        i = len(self.verts)
        self.verts += [tuple(a), tuple(b), tuple(c), tuple(d)]
        self.faces.append((i, i + 1, i + 2, i + 3))

    def tri(self, a, b, c):
        i = len(self.verts)
        self.verts += [tuple(a), tuple(b), tuple(c)]
        self.faces.append((i, i + 1, i + 2))

    def build(self, name, mat, smooth=True, uv_tile=None, coll=None):
        if not self.faces:
            return None
        return B.mesh_obj(name, self.verts, self.faces, mat, smooth=smooth, uv_tile=uv_tile, coll=coll)


def parallel_frame(t):
    """Return two perpendicular unit vectors for a tangent."""
    t = Vector(t).normalized()
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    u = t.cross(ref).normalized()
    v = t.cross(u).normalized()
    return u, v


def blade(geo, base, tip, width, out_dir=None, droop=0.0, segs=5, mid_bulge=0.3):
    """Curved tapered leaf/reed blade ribbon. tip is absolute endpoint."""
    base, tip = Vector(base), Vector(tip)
    if out_dir is None:
        out_dir = Vector((tip.x - base.x, tip.y - base.y, 0))
        if out_dir.length < 1e-5:
            out_dir = Vector((1, 0, 0))
        out_dir.normalize()
    else:
        out_dir = Vector(out_dir).normalized()
    prev = None
    for i in range(segs + 1):
        t = i / segs
        p = base.lerp(tip, t)
        # arch: push out then droop at the tip
        p += out_dir * (droop * 0.55 * math.sin(PI * min(1.0, t * 1.15)))
        p.z -= droop * 0.65 * t * t
        w = width * (0.35 + 0.65 * math.sin(PI * min(1.0, 0.12 + 0.88 * t))) * (1.0 - 0.94 * t ** 1.5)
        if t > 0.999:
            w = 0.002
        side = out_dir.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        a, b = p - side * w * 0.5, p + side * w * 0.5
        if prev is not None:
            geo.quad(prev[0], prev[1], b, a)
        prev = (a, b)


def leaf_geo(geo, base, direction, length, width, normal=(0, 0, 1), fold=0.15, segs=3, shape="lance"):
    """Simple folded leaf blade (midrib V) from base along direction."""
    base = Vector(base)
    d = Vector(direction).normalized()
    n = Vector(normal)
    side = d.cross(n)
    if side.length < 1e-5:
        side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    n = side.cross(d).normalized()
    rows = []
    for i in range(segs + 1):
        t = i / segs
        if shape == "lance":
            w = width * math.sin(PI * (0.08 + 0.9 * t)) ** 0.75 * (1 - 0.25 * t)
        elif shape == "round":
            w = width * math.sin(PI * (0.04 + 0.92 * t)) ** 0.55
        else:
            w = width * (1 - t ** 2.2) ** 0.6
        if i == segs:
            w = 0.002
        p = base + d * (length * t) + n * (fold * math.sin(PI * t) * width)
        rows.append((p - side * w * 0.5, p, p + side * w * 0.5))
    for i in range(segs):
        l0, c0, r0 = rows[i]
        l1, c1, r1 = rows[i + 1]
        geo.quad(l0, c0, c1, l1)
        geo.quad(c0, r0, r1, c1)


def sphere_geo(geo, center, radii, segs=6, rings=4):
    cx, cy, cz = center
    sx, sy, sz = radii
    rows = []
    for j in range(rings + 1):
        phi = PI * j / rings
        row = []
        for k in range(segs):
            th = TAU * k / segs
            row.append(Vector((cx + sx * math.sin(phi) * math.cos(th), cy + sy * math.sin(phi) * math.sin(th), cz + sz * math.cos(phi))))
        rows.append(row)
    for j in range(rings):
        for k in range(segs):
            k2 = (k + 1) % segs
            a, b, c, d = rows[j][k], rows[j + 1][k], rows[j + 1][k2], rows[j][k2]
            if j == 0:
                geo.tri(a, b, d)
            elif j == rings - 1:
                geo.tri(a, b, d)
            else:
                geo.quad(a, b, c, d)


def torus_geo(geo, center, axis, major, minor, seg=12, sides=5, arc=TAU, start=0.0):
    """Accumulated torus (for bands, knots, coil loops)."""
    c = Vector(center)
    ax = Vector(axis).normalized()
    u, v = parallel_frame(ax)
    pts = []
    n = seg + (0 if abs(arc - TAU) < 1e-6 else 1)
    for i in range(n):
        a = start + arc * i / seg
        pts.append((u * math.cos(a) + v * math.sin(a), c + (u * math.cos(a) + v * math.sin(a)) * major))
    rings = []
    for i in range(n):
        radial, p = pts[i]
        row = []
        for k in range(sides):
            b = TAU * k / sides
            row.append(p + radial * (minor * math.cos(b)) + ax * (minor * math.sin(b)))
        rings.append(row)
    for i in range(seg if abs(arc - TAU) < 1e-6 else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            k2 = (k + 1) % sides
            geo.quad(r0[k], r1[k], r1[k2], r0[k2])


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))


def boulder(name, center, radii, mat, seed, rot=(0.0, 0.0, 0.0), subdiv=3, rough=0.14, chips=6,
            freq=1.35, coll=None, chip_depth=(0.68, 0.92), smooth=True, uv_tile=None):
    """Natural boulder: noisy ellipsoid cut by several chipped planar facets."""
    rng = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    off = Vector((rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(-30, 30)))
    for v in bm.verts:
        p = v.co.copy()
        n1 = noise.noise(p * freq + off)
        n2 = noise.noise(p * freq * 2.3 + off * 0.6)
        n3 = noise.noise(p * freq * 0.55 + off * 1.7)
        v.co = p * (1.0 + rough * n1 + rough * 0.45 * n2 + rough * 0.5 * n3)
    for v in bm.verts:
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
    for i in range(chips):
        theta = rng.uniform(0, TAU)
        nz = rng.uniform(-0.28, 0.82)
        hxy = math.sqrt(max(0.0, 1 - nz * nz))
        n = Vector((math.cos(theta) * hxy, math.sin(theta) * hxy, nz)).normalized()
        support = math.sqrt((radii[0] * n.x) ** 2 + (radii[1] * n.y) ** 2 + (radii[2] * n.z) ** 2)
        d = support * rng.uniform(*chip_depth)
        depth = rng.uniform(0.86, 1.0)
        for v in bm.verts:
            s = v.co.dot(n)
            if s > d:
                v.co -= n * ((s - d) * depth)
    R = Euler(rot, "XYZ").to_matrix().to_4x4()
    c = Vector(center)
    for v in bm.verts:
        v.co = R @ v.co + c
    bm.normal_update()
    return B._finish_mesh(name, bm, mat, coll, smooth=smooth, uv_tile=uv_tile)


def rock_top(objs, x, y, search=0.15, below=None):
    best = below if below is not None else -1e9
    s2 = search * search
    for o in objs:
        for v in o.data.vertices:
            dx, dy = v.co.x - x, v.co.y - y
            if dx * dx + dy * dy <= s2 and v.co.z > best:
                best = v.co.z
    return best


def moss_cap(name, objs, cx, cy, rx, ry, mat, thick=0.05, nseg=24, rings=(0.30, 0.54, 0.76, 0.92, 1.0), seed=1.0, sink=0.012):
    """Organic moss blanket conforming to the top surface of one or more boulders."""
    verts, faces = [], []
    base_z = rock_top(objs, cx, cy, search=0.2)
    if base_z < -1e8:
        base_z = 0.0
    verts.append((cx, cy, base_z + thick))
    for ri, f in enumerate(rings):
        for k in range(nseg):
            a = TAU * k / nseg
            wob = 1.0 + 0.13 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + seed * 2.1)
            x = cx + math.cos(a) * rx * f * wob
            y = cy + math.sin(a) * ry * f * wob
            z = rock_top(objs, x, y, search=0.16, below=base_z - 0.09)
            # the cushion sits on the crown: never let it hang down the vertical flanks
            z = max(base_z - 0.065, min(z, base_z + thick * 0.55))
            bump = thick * max(0.0, 1.0 - f * f) ** 0.8 + 0.006 * math.sin(a * 4.0 + seed) * f + 0.003 * math.sin(a * 9.0 + ri)
            verts.append((x, y, z + bump - sink * f))
    m = nseg
    for k in range(nseg):
        faces.append((0, 1 + k, 1 + (k + 1) % m))
    for ri in range(len(rings) - 1):
        o0 = 1 + ri * m
        o1 = o0 + m
        for k in range(nseg):
            k2 = (k + 1) % m
            faces.append((o0 + k, o1 + k, o1 + k2, o0 + k2))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


def frog_geo(geos, pos, yaw=0.0, s=1.0):
    """Small sculpted sitting frog. geos: dict of Geo keyed by 'green','belly','dark','eye','pupil'.
    pos is the ground contact under the frog; yaw rotates about Z (0 faces +X)."""
    c, sn = math.cos(yaw), math.sin(yaw)
    bx, by, bz = pos

    def P(x, y, z):
        return (bx + (x * c - y * sn) * s, by + (x * sn + y * c) * s, bz + z * s)

    def blob(key, x, y, z, rx, ry, rz, segs=8, rings=5, rot=None):
        # sphere with optional yaw-aligned flattening (rot rotates local x/y)
        cx, cy, cz = P(x, y, z)
        if rot is None:
            sphere_geo(geos[key], (cx, cy, cz), (rx * s, ry * s, rz * s), segs=segs, rings=rings)
        else:
            tmp = Geo()
            sphere_geo(tmp, (0, 0, 0), (rx * s, ry * s, rz * s), segs=segs, rings=rings)
            a = yaw + rot
            ca, sa = math.cos(a), math.sin(a)
            for (vx, vy, vz) in tmp.verts:
                geos[key].verts.append((cx + vx * ca - vy * sa, cy + vx * sa + vy * ca, cz + vz))
            base_i = len(geos[key].verts) - len(tmp.verts)
            geos[key].faces.extend(tuple(base_i + i for i in f) for f in tmp.faces)

    # body, head, belly, legs
    blob("green", -0.02, 0.0, 0.060, 0.092, 0.105, 0.064, segs=10, rings=6)
    blob("green", 0.078, 0.0, 0.072, 0.070, 0.084, 0.052, segs=10, rings=6)
    blob("belly", 0.055, 0.0, 0.036, 0.075, 0.078, 0.036, segs=9, rings=5)
    for side in (-1, 1):
        # eye mounds with gold irises and dark pupils
        blob("green", 0.105, side * 0.050, 0.108, 0.030, 0.030, 0.029, segs=8, rings=5)
        blob("eye", 0.115, side * 0.053, 0.126, 0.024, 0.024, 0.023, segs=8, rings=5)
        blob("pupil", 0.134, side * 0.057, 0.131, 0.011, 0.013, 0.014, segs=7, rings=4)
        # folded hind haunch, thigh and foot
        blob("dark", -0.058, side * 0.088, 0.045, 0.066, 0.040, 0.040, segs=9, rings=5, rot=side * 0.35)
        blob("green", -0.020, side * 0.112, 0.026, 0.058, 0.028, 0.024, segs=8, rings=5, rot=-side * 0.35)
        blob("green", 0.038, side * 0.128, 0.014, 0.048, 0.022, 0.014, segs=8, rings=4, rot=-side * 0.55)
        # front leg and hand
        blob("green", 0.104, side * 0.062, 0.028, 0.024, 0.022, 0.046, segs=8, rings=5)
        blob("green", 0.128, side * 0.068, 0.010, 0.038, 0.026, 0.012, segs=8, rings=4)
        # nostril and mouth line dots
        blob("pupil", 0.146, side * 0.016, 0.094, 0.005, 0.005, 0.004, segs=6, rings=3)
    # throat patch
    blob("belly", 0.112, 0.0, 0.042, 0.030, 0.052, 0.033, segs=8, rings=4)
