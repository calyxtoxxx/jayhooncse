"""Geometry / material / rig helpers for the Jay Marshall Lee figure build."""
from __future__ import annotations
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Quaternion
from mathutils.geometry import tessellate_polygon

TAU = math.pi * 2.0
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")


def V(x, y, z):
    return Vector((x, y, z))


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(t, a=0.0, b=1.0):
    return max(a, min(b, t))


def smoothstep(a, b, t):
    t = clamp((t - a) / (b - a)) if b != a else (0.0 if t < a else 1.0)
    return t * t * (3 - 2 * t)


def gauss(x, c, s):
    return math.exp(-0.5 * ((x - c) / s) ** 2)


def catmull(pts, n):
    """Sample a Catmull-Rom spline through pts with n samples."""
    pts = [Vector(p) for p in pts]
    if len(pts) < 3:
        return [pts[0].lerp(pts[-1], i / (n - 1)) for i in range(n)]
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    segs = len(pts) - 1
    for i in range(n):
        t = i / (n - 1) * segs
        k = min(int(t), segs - 1)
        f = t - k
        p0, p1, p2, p3 = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f))
    return out


def bezier(p0, p1, p2, p3, n):
    p0, p1, p2, p3 = Vector(p0), Vector(p1), Vector(p2), Vector(p3)
    out = []
    for i in range(n):
        t = i / (n - 1)
        s = 1 - t
        out.append(s * s * s * p0 + 3 * s * s * t * p1 + 3 * s * t * t * p2 + t * t * t * p3)
    return out


def norm_w(w):
    s = sum(w.values())
    if s <= 0:
        return {"root": 1.0}
    return {k: v / s for k, v in w.items() if v > 1e-5}


# ---------------------------------------------------------------------------
class Part:
    """Accumulates geometry for one Blender mesh object (multi-material)."""

    def __init__(self, name):
        self.name = name
        self.v = []
        self.f = []
        self.fm = []
        self.fuv = []
        self.fs = []
        self.w = []
        self.tags = []
        self.vidx = []  # optional indices into helper index arrays per vertex
        self._cur = []

    def add(self, verts, faces, mat, weights, uvs=None, tag="", smooth=True):
        base = len(self.v)
        for i, p in enumerate(verts):
            p = Vector(p)
            self.v.append(p)
            if callable(weights):
                self.w.append(norm_w(weights(p)))
            elif isinstance(weights, list):
                self.w.append(norm_w(weights[i]))
            else:
                self.w.append(norm_w(weights))
            self.tags.append(tag if isinstance(tag, str) else tag[i])
        for k, fc in enumerate(faces):
            self.f.append(tuple(base + i for i in fc))
            self.fm.append(mat)
            self.fuv.append(uvs[k] if uvs is not None else [(0.0, 0.0)] * len(fc))
            self.fs.append(smooth)
        return base

    def tri_count(self):
        return sum(len(f) - 2 for f in self.f)


# ---------------------------------------------------------------------------
def loft(part, rings, sides, mat, weights, cap_start=True, cap_end=True, tag="",
         uv_scale=(1.0, 1.0), uv_offset=(0.0, 0.0), smooth=True, v_range=None, u_range=(0.0, 1.0)):
    """Loft closed rings. Each ring: dict(c, x, y, rx, ry, [shape]) or tuple(cx,cy,cz,rx,ry).
    Shape fn(angle)->(dx,dy) multiplier. UV: u across [u_range], v along ring length."""
    R = []
    for r in rings:
        if isinstance(r, dict):
            R.append(dict(c=Vector(r["c"]), x=Vector(r.get("x", (1, 0, 0))).normalized(),
                          y=Vector(r.get("y", (0, 1, 0))).normalized(), rx=r["rx"], ry=r["ry"], shape=r.get("shape")))
        else:
            cx, cy, cz, rx, ry = r
            R.append(dict(c=Vector((cx, cy, cz)), x=Vector((1, 0, 0)), y=Vector((0, 1, 0)), rx=rx, ry=ry, shape=None))
    verts = []
    for r in R:
        for j in range(sides):
            a = TAU * j / sides
            dx, dy = math.cos(a), math.sin(a)
            if r["shape"]:
                dx, dy = r["shape"](a, dx, dy)
            verts.append(r["c"] + r["x"] * (r["rx"] * dx) + r["y"] * (r["ry"] * dy))
    # v coords by cumulative center distance
    dist = [0.0]
    for i in range(1, len(R)):
        dist.append(dist[-1] + (R[i]["c"] - R[i - 1]["c"]).length)
    tot = dist[-1] if dist[-1] > 1e-9 else 1.0
    vr = v_range if v_range is not None else (uv_offset[1], uv_offset[1] + uv_scale[1])
    u0 = uv_offset[0]
    us = u_range
    vuv = [vr[0] + (vr[1] - vr[0]) * (d / tot) for d in dist]
    faces = []
    uvs = []
    for i in range(len(R) - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))
            ua = u0 + (us[0] + (us[1] - us[0]) * j / sides) * uv_scale[0]
            ub = u0 + (us[0] + (us[1] - us[0]) * (j + 1) / sides) * uv_scale[0]
            uvs.append([(ua, vuv[i]), (ub, vuv[i]), (ub, vuv[i + 1]), (ua, vuv[i + 1])])
    nv = len(verts)
    if cap_start:
        c0 = R[0]["c"]
        verts.append(c0)
        ci = nv
        nv += 1
        for j in range(sides):
            a = j
            b = (j + 1) % sides
            faces.append((ci, b, a))
            ua = u0 + (us[0] + (us[1] - us[0]) * (j + .5) / sides) * uv_scale[0]
            uvs.append([(u0 + .5 * uv_scale[0], vuv[0]), (u0 + (us[0] + (us[1] - us[0]) * (j + 1) / sides) * uv_scale[0], vuv[0]),
                        (u0 + (us[0] + (us[1] - us[0]) * j / sides) * uv_scale[0], vuv[0])])
    if cap_end:
        c1 = R[-1]["c"]
        verts.append(c1)
        ci = nv
        nv += 1
        base = (len(R) - 1) * sides
        for j in range(sides):
            a = base + j
            b = base + (j + 1) % sides
            faces.append((ci, a, b))
            uvs.append([(u0 + .5 * uv_scale[0], vuv[-1]), (u0 + (us[0] + (us[1] - us[0]) * j / sides) * uv_scale[0], vuv[-1]),
                        (u0 + (us[0] + (us[1] - us[0]) * (j + 1) / sides) * uv_scale[0], vuv[-1])])
    return part.add(verts, faces, mat, weights, uvs, tag, smooth)


def frame_from_dir(d, hint=Vector((0, 0, 1))):
    d = Vector(d).normalized()
    if abs(d.dot(hint)) > 0.97:
        hint = Vector((1, 0, 0))
    x = hint.cross(d).normalized()
    y = d.cross(x).normalized()
    return x, y


def tube(part, pts, radii, sides, mat, weights, hint=None, aspect=1.0, mat_fn=None,
         tag="", uv_scale=(1.0, 1.0), cap_start=True, cap_end=True, smooth=True, twist=0.0,
         groove=0.0, groove_freq=3):
    """Sweep an (optionally grooved / elliptical) tube along a polyline with parallel transport."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    if hint is None:
        hint = Vector((0, 0, 1))
    tang = []
    for i in range(n):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        tang.append(t.normalized())
    x, y = frame_from_dir(tang[0], Vector(hint))
    frames = [(x, y)]
    for i in range(1, n):
        t0, t1 = tang[i - 1], tang[i]
        v = t0.cross(t1)
        if v.length > 1e-7:
            q = Quaternion(v.normalized(), t0.angle(t1))
            x = q @ x
            y = q @ y
        frames.append((x, y))
    verts = []
    for i in range(n):
        x, y = frames[i]
        if twist:
            ang = twist * i / (n - 1)
            x, y = x * math.cos(ang) + y * math.sin(ang), -x * math.sin(ang) + y * math.cos(ang)
        r = radii[i]
        for j in range(sides):
            a = TAU * j / sides
            g = 1.0 + groove * math.cos(groove_freq * a + 0.6 * math.sin(2.2 * i / n * TAU))
            verts.append(pts[i] + x * (r * g * math.cos(a)) + y * (r * g * aspect * math.sin(a)))
    dist = [0.0]
    for i in range(1, n):
        dist.append(dist[-1] + (pts[i] - pts[i - 1]).length)
    tot = max(dist[-1], 1e-9)
    faces, uvs = [], []
    for i in range(n - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))
            ua = j / sides * uv_scale[0]
            ub = (j + 1) / sides * uv_scale[0]
            va = dist[i] / tot * uv_scale[1]
            vb = dist[i + 1] / tot * uv_scale[1]
            uvs.append([(ua, va), (ub, va), (ub, vb), (ua, vb)])
            if mat_fn is not None:
                mid = mat_fn(i / (n - 1), j / sides)
                if mid:
                    pass
    nv = len(verts)
    if cap_start:
        verts.append(pts[0])
        for j in range(sides):
            faces.append((nv, (j + 1) % sides, j))
            uvs.append([(0, 0), (0, 0), (0, 0)])
    if cap_end:
        verts.append(pts[-1])
        base = (n - 1) * sides
        for j in range(sides):
            faces.append((nv, base + j, base + (j + 1) % sides))
            uvs.append([(0, 1), (0, 1), (0, 1)])
    return part.add(verts, faces, mat, weights, uvs, tag, smooth)


def uv_sphere(part, center, radii, mat, weights, segs=24, rings=14, tag="", rot=None, uv_scale=(1.0, 1.0)):
    center = Vector(center)
    if not isinstance(radii, (list, tuple)):
        radii = (radii, radii, radii)
    rx, ry, rz = radii
    verts = []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(segs):
            ph = TAU * j / segs
            p = Vector((rx * math.sin(th) * math.cos(ph), ry * math.sin(th) * math.sin(ph), rz * math.cos(th)))
            if rot is not None:
                p = rot @ p
            verts.append(center + p)
    faces, uvs = [], []
    for i in range(rings):
        for j in range(segs):
            a = i * segs + j
            b = i * segs + (j + 1) % segs
            c = (i + 1) * segs + (j + 1) % segs
            d = (i + 1) * segs + j
            if i == 0:
                faces.append((a, d, c))
                uvs.append([((j + .5) / segs * uv_scale[0], 1 - i / rings * uv_scale[1]), ((j + 1) / segs * uv_scale[0], 1 - (i + 1) / rings * uv_scale[1]), ((j + .5) / segs * uv_scale[0], 1 - (i + 1) / rings * uv_scale[1])])
            elif i == rings - 1:
                faces.append((a, b, d))
                uvs.append([((j + .5) / segs * uv_scale[0], 1 - (i + 1) / rings * uv_scale[1]), ((j + 1) / segs * uv_scale[0], 1 - i / rings * uv_scale[1]), (j / segs * uv_scale[0], 1 - i / rings * uv_scale[1])])
            else:
                faces.append((a, d, c, b))
                uvs.append([(j / segs * uv_scale[0], 1 - i / rings * uv_scale[1]), (j / segs * uv_scale[0], 1 - (i + 1) / rings * uv_scale[1]),
                            ((j + 1) / segs * uv_scale[0], 1 - (i + 1) / rings * uv_scale[1]), ((j + 1) / segs * uv_scale[0], 1 - i / rings * uv_scale[1])])
    return part.add(verts, faces, mat, weights, uvs, tag)


def torus(part, center, R, r, mat, weights, normal=Vector((0, 0, 1)), major=28, minor=10, tag="", arc=TAU, start=0.0,
          uv_scale=(1.0, 1.0), aspect=1.0):
    normal = Vector(normal).normalized()
    x, y = frame_from_dir(normal, Vector((0, 0, 1)) if abs(normal.z) < .9 else Vector((1, 0, 0)))
    center = Vector(center)
    closed = abs(arc - TAU) < 1e-6
    nmaj = major if closed else major + 1
    verts = []
    for i in range(nmaj):
        a = start + arc * i / major
        c = center + x * (R * math.cos(a)) + y * (R * math.sin(a))
        rad = x * math.cos(a) + y * math.sin(a)
        for j in range(minor):
            b = TAU * j / minor
            verts.append(c + rad * (r * math.cos(b)) + normal * (r * aspect * math.sin(b)))
    faces, uvs = [], []
    for i in range(major if closed else major):
        for j in range(minor):
            a = i * minor + j
            b = i * minor + (j + 1) % minor
            c = ((i + 1) % nmaj) * minor + (j + 1) % minor
            d = ((i + 1) % nmaj) * minor + j
            faces.append((a, b, c, d))
            uvs.append([(i / major * uv_scale[0], j / minor * uv_scale[1]), (i / major * uv_scale[0], (j + 1) / minor * uv_scale[1]),
                        ((i + 1) / major * uv_scale[0], (j + 1) / minor * uv_scale[1]), ((i + 1) / major * uv_scale[0], j / minor * uv_scale[1])])
    return part.add(verts, faces, mat, weights, uvs, tag)


def extrude_poly(part, outline, depth, mat, weights, matrix=None, tag="", bevel=0.0, bevel_rings=2,
                 uv_scale=(0.5, 0.5), smooth=False, side_mat=None, center_uv=True):
    """Extrude a 2-D outline (list of (x, z), CCW) along local Y. Front = -Y. Optional rounded bevel."""
    if matrix is None:
        matrix = Matrix.Identity(4)
    pts = [Vector((p[0], 0, p[1])) for p in outline]
    n = len(pts)
    cx = sum(p.x for p in pts) / n
    cz = sum(p.z for p in pts) / n
    maxr = max(math.hypot(p.x - cx, p.z - cz) for p in pts) or 1.0
    hy = depth * 0.5
    # profile: list of (scale, y)
    prof = []
    if bevel > 0:
        for k in range(bevel_rings, 0, -1):
            t = k / bevel_rings
            prof.append((1.0 - bevel / maxr * (1 - math.sqrt(max(0.0, 1 - (1 - t) ** 2))) * 0.999, -hy - bevel + bevel * t if False else -hy + bevel * (1 - math.sqrt(max(0.0, 1 - (1 - t) ** 2)))))
        # simpler quarter-round: y from -hy to -hy+bevel
        prof = []
        for k in range(bevel_rings):
            a = (k / bevel_rings) * (math.pi / 2)
            prof.append((1.0 - (bevel / maxr) * (1 - math.sin(a)), -hy + bevel * (1 - math.cos(a))))
        # top side mirrored
        top = []
        for k in range(bevel_rings):
            a = (k / bevel_rings) * (math.pi / 2)
            top.append((1.0 - (bevel / maxr) * (1 - math.cos(a)), hy - bevel + bevel * math.sin(a)))
        prof = prof + top
    else:
        prof = [(1.0, -hy), (1.0, hy)]
    verts = []
    for (s, y) in prof:
        for p in pts:
            lp = Vector((cx + (p.x - cx) * s, y, cz + (p.z - cz) * s))
            verts.append(matrix @ lp)
    faces = []
    uvs = []
    fm = []
    # rim bands between consecutive profiles
    for k in range(len(prof) - 1):
        for j in range(n):
            a = k * n + j
            b = k * n + (j + 1) % n
            c = (k + 1) * n + (j + 1) % n
            d = (k + 1) * n + j
            faces.append((a, d, c, b))
            uv = []
            for idx in (a, d, c, b):
                lp = matrix.inverted() @ verts[idx]
                uv.append((lp.x * uv_scale[0] + .5, lp.z * uv_scale[1] + .5))
            uvs.append(uv)
            fm.append(side_mat or mat)
    # caps via tessellation of inset outline (2D x,z)
    tris = tessellate_polygon([[Vector((cx + (p.x - cx) * prof[0][0], cz + (p.z - cz) * prof[0][0], 0)) for p in pts]])
    # tessellate_polygon returns triangles indexing the flattened input
    f0 = len(faces)
    for t in tris:
        faces.append((0 * n + t[0], 0 * n + t[1], 0 * n + t[2]))
        uvs.append([((cx + (pts[i].x - cx) * prof[0][0]) * uv_scale[0] + .5, (cz + (pts[i].z - cz) * prof[0][0]) * uv_scale[1] + .5) for i in (t[0], t[1], t[2])])
        fm.append(mat)
    k = len(prof) - 1
    for t in tris:
        faces.append((k * n + t[0], k * n + t[2], k * n + t[1]))
        uvs.append([((cx + (pts[i].x - cx) * prof[k][0]) * uv_scale[0] + .5, (cz + (pts[i].z - cz) * prof[k][0]) * uv_scale[1] + .5) for i in (t[0], t[2], t[1])])
        fm.append(mat)
    # add with per-face materials
    base = len(part.v)
    for i, p in enumerate(verts):
        part.v.append(Vector(p))
        part.w.append(norm_w(weights(p) if callable(weights) else weights))
        part.tags.append(tag)
    for fc, uv, m in zip(faces, uvs, fm):
        part.f.append(tuple(base + i for i in fc))
        part.fm.append(m)
        part.fuv.append(uv)
        part.fs.append(smooth)
    return base


def disc(part, center, normal, rx, ry, mat, weights, sides=20, tag="", dome=0.0, uv_scale=(1.0, 1.0), rings=3):
    """Flat or slightly domed elliptical disc facing normal."""
    center = Vector(center)
    n = Vector(normal).normalized()
    x, y = frame_from_dir(n, Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0)))
    verts = []
    for i in range(rings + 1):
        rr = i / rings
        zoff = dome * (1 - rr * rr)
        for j in range(sides):
            a = TAU * j / sides
            verts.append(center + x * (rx * rr * math.cos(a)) + y * (ry * rr * math.sin(a)) + n * zoff)
    faces, uvs = [], []
    for i in range(rings):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            if i == 0:
                faces.append((a, c, d))
                uvs.append([(.5 * uv_scale[0], .5 * uv_scale[1]), ((.5 + (1 / rings) * .5 * math.cos(TAU * (j + 1) / sides)) * uv_scale[0], (.5 + (1 / rings) * .5 * math.sin(TAU * (j + 1) / sides)) * uv_scale[1]), ((.5 + (1 / rings) * .5 * math.cos(TAU * j / sides)) * uv_scale[0], (.5 + (1 / rings) * .5 * math.sin(TAU * j / sides)) * uv_scale[1])])
            else:
                faces.append((a, d, c, b))
                uvs.append([((.5 + i / rings * .5 * math.cos(TAU * j / sides)) * uv_scale[0], (.5 + i / rings * .5 * math.sin(TAU * j / sides)) * uv_scale[1]),
                            ((.5 + (i + 1) / rings * .5 * math.cos(TAU * j / sides)) * uv_scale[0], (.5 + (i + 1) / rings * .5 * math.sin(TAU * j / sides)) * uv_scale[1]),
                            ((.5 + (i + 1) / rings * .5 * math.cos(TAU * (j + 1) / sides)) * uv_scale[0], (.5 + (i + 1) / rings * .5 * math.sin(TAU * (j + 1) / sides)) * uv_scale[1]),
                            ((.5 + i / rings * .5 * math.cos(TAU * (j + 1) / sides)) * uv_scale[0], (.5 + i / rings * .5 * math.sin(TAU * (j + 1) / sides)) * uv_scale[1])])
    return part.add(verts, faces, mat, weights, uvs, tag)


def box(part, center, size, mat, weights, rot=None, tag="", bevel=0.0, smooth=False, uv_scale=(1, 1)):
    sx, sy, sz = size[0] * .5, size[1] * .5, size[2] * .5
    outline = [(-sx, -sz), (sx, -sz), (sx, sz), (-sx, sz)]
    # extrude along local Y with depth=size[1]
    if bevel > 0:
        # polygon bevel in XZ only; use extrude bevel with depth reduced so total thickness is size[1]
        b = min(bevel, sx * .45, sz * .45)
        M = Matrix.Translation(Vector(center))
        if rot is not None:
            M = M @ rot
        return extrude_poly(part, [(-sx + b, -sz + b), (sx - b, -sz + b), (sx - b, sz - b), (-sx + b, sz - b)], size[1] - 2 * b if size[1] > 2 * b + 1e-4 else size[1] * .5, mat, weights, M, tag, bevel=min(b, size[1] * .45), bevel_rings=2, smooth=True)
    verts = []
    for yy in (-sy, sy):
        for (xx, zz) in outline:
            p = Vector((xx, yy, zz))
            if rot is not None:
                p = rot @ p
            verts.append(Vector(center) + p)
    faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]
    uvs = [[(0, 0), (uv_scale[0], 0), (uv_scale[0], uv_scale[1]), (0, uv_scale[1])]] * 6
    return part.add(verts, faces, mat, weights, uvs, tag, smooth)


# ---------------------------------------------------------------------------
# Blender material library
# ---------------------------------------------------------------------------
def load_img(fn, noncolor=False):
    img = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True)
    if noncolor:
        img.colorspace_settings.name = "Non-Color"
    return img


def make_mat(name, base=(.8, .8, .8), rough=.5, metal=0.0, tex=None, normal=None, nstrength=1.0, rough_tex=None,
             sss=0.0, sss_radius=None, coat=0.0, sheen=0.0, alpha=1.0, emission=None, emission_strength=0.0, spec=0.5):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = .08
    if sheen and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = .4
    if sss and "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        bsdf.inputs["Subsurface Radius"].default_value = sss_radius or (1.0, .35, .2)
        bsdf.inputs["Subsurface Scale"].default_value = 0.012
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if tex:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = load_img(tex)
        tn.location = (-520, 280)
        nt.links.new(tn.outputs["Color"], bsdf.inputs["Base Color"])
    if normal:
        nn = nt.nodes.new("ShaderNodeTexImage")
        nn.image = load_img(normal, True)
        nn.location = (-760, -200)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-380, -200)
        nm.inputs["Strength"].default_value = nstrength
        nt.links.new(nn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if rough_tex:
        rn = nt.nodes.new("ShaderNodeTexImage")
        rn.image = load_img(rough_tex, True)
        rn.location = (-760, 40)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-480, 40)
        nt.links.new(rn.outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    return m


def build_materials():
    M = {}
    M["Skin"] = make_mat("Jay_Skin", base=(0.86, .63, .51), rough=.46, tex="skin_base.jpg", normal="skin_normal.jpg", nstrength=.35, sss=.22, sss_radius=(1.0, .38, .22), coat=.06, spec=.42)
    M["SkinEar"] = make_mat("Jay_SkinEar", base=(0.84, .52, .43), rough=.48, tex="skin_base.jpg", normal="skin_normal.jpg", nstrength=.3, sss=.3, sss_radius=(1.0, .3, .18))
    M["Lips"] = make_mat("Jay_Lips", base=(0.72, .37, .35), rough=.36, sss=.25, sss_radius=(1.0, .25, .2), coat=.22)
    M["LipLine"] = make_mat("Jay_LipLine", base=(0.20, .065, .06), rough=.5)
    M["EyeWhite"] = make_mat("Jay_EyeWhite", base=(0.90, .90, .92), rough=.16, coat=.5)
    M["Iris"] = make_mat("Jay_Iris", base=(0.075, .035, .018), rough=.10, coat=.8)
    M["IrisInner"] = make_mat("Jay_IrisInner", base=(0.20, .095, .040), rough=.12, coat=.8)
    M["Pupil"] = make_mat("Jay_Pupil", base=(0.004, .003, .003), rough=.08, coat=.8)
    M["Highlight"] = make_mat("Jay_EyeHighlight", base=(1, 1, 1), rough=.1, emission=(1, 1, 1), emission_strength=2.2)
    M["Lash"] = make_mat("Jay_Lash", base=(0.025, .018, .016), rough=.5)
    M["Brow"] = make_mat("Jay_Brow", base=(0.045, .030, .024), rough=.55)
    M["Fang"] = make_mat("Jay_Fang", base=(.93, .90, .82), rough=.2, coat=.4)
    M["HairA"] = make_mat("Jay_HairA", base=(.020, .015, .015), rough=.50, tex="hair_base.jpg", normal="hair_normal.jpg", nstrength=.55, rough_tex="hair_rough.jpg", spec=.25)
    M["HairB"] = make_mat("Jay_HairB", base=(.034, .023, .019), rough=.52, tex="hair_base.jpg", normal="hair_normal.jpg", nstrength=.50, rough_tex="hair_rough.jpg", spec=.22)
    M["HairC"] = make_mat("Jay_HairC", base=(.010, .008, .009), rough=.48, tex="hair_base.jpg", normal="hair_normal.jpg", nstrength=.60, rough_tex="hair_rough.jpg", spec=.28)
    M["Plaid"] = make_mat("Jay_PlaidTwill", base=(.55, .07, .06), rough=.78, tex="tatami_plaid_base.jpg", normal="tatami_plaid_normal.jpg", nstrength=.9, rough_tex="tatami_plaid_rough.jpg", sheen=.08)
    M["PlaidDark"] = make_mat("Jay_PlaidTrim", base=(.20, .025, .03), rough=.8, sheen=.2)
    M["PlaidSeam"] = make_mat("Jay_PlaidSeam", base=(.32, .035, .04), rough=.8)
    M["Nail"] = make_mat("Jay_Nail", base=(.88, .67, .59), rough=.24, coat=.35, sss=.12, sss_radius=(1.0, .4, .3))
    M["MouthInterior"] = make_mat("Jay_MouthInterior", base=(.10, .025, .025), rough=.65)
    M["Denim"] = make_mat("Jay_FadedDenim", base=(.15, .25, .42), rough=.82, tex="denim_base.jpg", normal="denim_normal.jpg", nstrength=1.0, rough_tex="denim_rough.jpg", sheen=.10)
    M["DenimDark"] = make_mat("Jay_DenimDark", base=(.07, .115, .22), rough=.85, tex="denim_base.jpg", normal="denim_normal.jpg", nstrength=.8, sheen=.25)
    M["ThreadGold"] = make_mat("Jay_StitchOchre", base=(.72, .50, .20), rough=.7)
    M["ThreadBlue"] = make_mat("Jay_StitchBlue", base=(.42, .50, .63), rough=.75)
    M["DenimRivet"] = make_mat("Jay_Rivet", base=(.62, .43, .22), rough=.3, metal=.9)
    M["Button"] = make_mat("Jay_Button", base=(.32, .055, .045), rough=.22, coat=.4)
    M["ButtonHole"] = make_mat("Jay_ButtonThread", base=(.05, .03, .03), rough=.6)
    M["SneakerWhite"] = make_mat("Jay_LeatherWhite", base=(.86, .83, .77), rough=.42, normal="leather_normal.jpg", nstrength=.45, rough_tex="leather_rough.jpg", coat=.12)
    M["SneakerRed"] = make_mat("Jay_LeatherRed", base=(.52, .045, .055), rough=.38, normal="leather_normal.jpg", nstrength=.5, rough_tex="leather_rough.jpg", coat=.18)
    M["SneakerGrey"] = make_mat("Jay_LeatherGrey", base=(.24, .24, .26), rough=.5, normal="leather_normal.jpg", nstrength=.55, rough_tex="leather_rough.jpg")
    M["SneakerDark"] = make_mat("Jay_LeatherCharcoal", base=(.055, .055, .065), rough=.5, normal="leather_normal.jpg", nstrength=.5, rough_tex="leather_rough.jpg")
    M["Rubber"] = make_mat("Jay_SoleRubber", base=(.82, .79, .72), rough=.62, normal="leather_normal.jpg", nstrength=.25)
    M["Gum"] = make_mat("Jay_SoleGum", base=(.36, .22, .13), rough=.55)
    M["Lace"] = make_mat("Jay_Lace", base=(.88, .86, .80), rough=.8, sheen=.3)
    M["Sock"] = make_mat("Jay_Sock", base=(.06, .055, .06), rough=.9)
    M["Wood"] = make_mat("Jay_CrimsonWood", base=(.25, .03, .035), rough=.30, tex="wood_base.jpg", normal="wood_normal.jpg", nstrength=.7, rough_tex="wood_rough.jpg", coat=.65)
    M["WoodDark"] = make_mat("Jay_CharcoalWood", base=(.035, .028, .03), rough=.42, tex="wood_base.jpg", normal="wood_normal.jpg", nstrength=.5, coat=.4)
    M["Pearl"] = make_mat("Jay_PearlPickguard", base=(.84, .76, .6), rough=.2, tex="pearl_base.jpg", rough_tex="pearl_rough.jpg", coat=.55)
    M["NeckWood"] = make_mat("Jay_NeckMahogany", base=(.13, .045, .032), rough=.4, tex="wood_base.jpg", normal="wood_normal.jpg", nstrength=.4, coat=.35)
    M["Fretboard"] = make_mat("Jay_Ebony", base=(.022, .018, .02), rough=.36, normal="leather_normal.jpg", nstrength=.3, coat=.2)
    M["Fret"] = make_mat("Jay_FretNickel", base=(.78, .76, .72), rough=.22, metal=1.0)
    M["String"] = make_mat("Jay_StringBronze", base=(.82, .66, .38), rough=.25, metal=1.0)
    M["StringBronze"] = M["String"]
    M["StringSteel"] = make_mat("Jay_StringSteel", base=(.74, .75, .78), rough=.22, metal=1.0)
    M["Chrome"] = make_mat("Jay_Chrome", base=(.82, .82, .84), rough=.12, metal=1.0)
    M["BlackMetal"] = make_mat("Jay_BlackNickel", base=(.055, .055, .06), rough=.28, metal=.95)
    M["CreamPlastic"] = make_mat("Jay_CreamPlastic", base=(.86, .80, .66), rough=.28, coat=.3)
    M["CrimsonPlastic"] = make_mat("Jay_CrimsonPlastic", base=(.42, .025, .04), rough=.25, coat=.45)
    M["Silver"] = make_mat("Jay_Silver", base=(.86, .86, .88), rough=.14, metal=1.0)
    M["Strap"] = make_mat("Jay_WovenStrap", base=(.2, .04, .04), rough=.72, tex="strap_base.jpg", normal="strap_normal.jpg", nstrength=.9, sheen=.3)
    M["StrapBack"] = make_mat("Jay_StrapLeather", base=(.045, .03, .03), rough=.6, normal="leather_normal.jpg", nstrength=.5)
    M["BeltLeather"] = make_mat("Jay_BeltLeather", base=(.035, .026, .024), rough=.42, normal="leather_normal.jpg", nstrength=.35, coat=.15)
    M["PickCream"] = make_mat("Jay_Pickcelluloid", base=(.85, .78, .64), rough=.2, coat=.4)
    return M


# ---------------------------------------------------------------------------
def finalize(part, M, armature=None, uv_exists=True):
    me = bpy.data.meshes.new(part.name)
    me.from_pydata([tuple(v) for v in part.v], [], part.f)
    me.update(calc_edges=True)
    try:
        bm = bmesh.new()
        bm.from_mesh(me)
        loose = [v for v in bm.verts if not v.link_faces]
        if loose:
            bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.update()
    except Exception as ex:
        print("normal recalc skipped:", ex)
    ob = bpy.data.objects.new(part.name, me)
    bpy.context.scene.collection.objects.link(ob)
    mats = []
    midx = {}
    for m in part.fm:
        if m not in midx:
            midx[m] = len(mats)
            mats.append(m)
    for m in mats:
        me.materials.append(M[m])
    for i, p in enumerate(me.polygons):
        p.material_index = midx[part.fm[i]]
        p.use_smooth = part.fs[i]
    if uv_exists:
        uvl = me.uv_layers.new(name="UVMap")
        for i, p in enumerate(me.polygons):
            uvs = part.fuv[i]
            for k, li in enumerate(p.loop_indices):
                uv = uvs[k] if k < len(uvs) else (0.0, 0.0)
                try:
                    uvl.data[li].uv = (float(uv[0]), float(uv[1]))
                except Exception as ex:
                    if i < 5:
                        print("BAD UV", part.name, i, k, repr(uv), type(uv))
                    uvl.data[li].uv = (0.0, 0.0)
    # vertex groups
    groups = {}
    for i, w in enumerate(part.w):
        # guarantee limb weights match the side of the body the vertex belongs to
        px = part.v[i].x
        if abs(px) > 0.004:
            bad = ".L" if px < 0 else ".R"
            good = ".R" if px < 0 else ".L"
            if any(k.endswith(bad) for k in w):
                w2 = {}
                for k, val in w.items():
                    k2 = k[:-2] + good if k.endswith(bad) else k
                    w2[k2] = w2.get(k2, 0.0) + val
                w = w2
        for b, val in w.items():
            if val <= 1e-5:
                continue
            if b not in groups:
                groups[b] = ob.vertex_groups.new(name=b)
            groups[b].add([i], val, "REPLACE")
    if armature is not None:
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = armature
        mod.use_vertex_groups = True
        ob.parent = armature
    return ob
