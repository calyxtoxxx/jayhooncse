"""Shared authored-geometry helpers for the Phase 3 forest / frozen-pool assets.

Everything here writes real triangle geometry into per-material batches.  Batches
carry per-vertex colour (COLOR_0) plus UVs; textured batches only use UVs.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS.parents[1]))
import atlas_bench as B  # noqa: E402

TAU = math.tau
MATS = {}
BATCHES = {}
P3 = SCRIPTS.parent
B.SOURCES = P3 / "sources"
B.RENDERS = P3 / "renders"
for _p in (B.SOURCES, B.RENDERS):
    _p.mkdir(parents=True, exist_ok=True)


def srgb(hexstr):
    """#rrggbb -> linear RGB tuple used by FLOAT_COLOR attributes."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def lerp(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def vary(col, rng, amt=0.1, warm=0.0):
    k = 1.0 + rng.uniform(-amt, amt)
    return (max(0.0, col[0] * k + warm * rng.uniform(-amt, amt)),
            max(0.0, col[1] * k), max(0.0, col[2] * k * (1 - warm * rng.uniform(0, amt))))


def vertex_material(name, rough=0.7, metal=0.0, double_sided=False, emission=None, emit_strength=0.0, coat=0.0):
    mat = B.flat(name, (1, 1, 1), rough=rough, metal=metal, double_sided=double_sided, coat=coat,
                 emit_color=emission, emit_strength=emit_strength)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-420, 180)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    MATS[name] = mat
    return mat


def register_material(name, mat):
    MATS[name] = mat
    return mat


def batch(matname, name=None, smooth=False, uv=(1.0, 1.0)):
    key = (matname, name, smooth)
    b = Batch(matname, name or matname, smooth=smooth, uv=uv)
    BATCHES[key] = b
    return b


class Batch:
    def __init__(self, matname, name, smooth=False, uv=(1.0, 1.0)):
        self.matname = matname
        self.name = name
        self.smooth = smooth
        self.uv_tile = uv
        self.verts = []
        self.cols = []
        self.uvs = []
        self.faces = []
        self.default_col = (1.0, 1.0, 1.0)

    # ---- low level -------------------------------------------------------
    def v(self, co, col=None, uv=(0.0, 0.0)):
        self.verts.append((float(co[0]), float(co[1]), float(co[2])))
        self.cols.append(tuple(col) if col is not None else self.default_col)
        self.uvs.append((float(uv[0]), float(uv[1])))
        return len(self.verts) - 1

    def poly(self, pts, cols=None, uvs=None):
        ids = []
        for i, p in enumerate(pts):
            ids.append(self.v(p, cols[i] if cols else None, uvs[i] if uvs else (0.0, 0.0)))
        self.faces.append(tuple(ids))
        return ids

    def flush(self):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        mat = MATS[self.matname]
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = self.smooth
        uv = me.uv_layers.new(name="UVMap")
        flat_uv = []
        for l in me.loops:
            flat_uv.extend(self.uvs[l.vertex_index])
        uv.data.foreach_set("uv", flat_uv)
        ca = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
        flat_col = []
        for c in self.cols:
            flat_col.extend((c[0], c[1], c[2], 1.0))
        ca.data.foreach_set("color", flat_col)
        try:
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = 0
        except Exception:
            pass
        obj = bpy.data.objects.new(self.name, me)
        B.CURRENT_COLL.objects.link(obj)
        root = bpy.data.objects.get(B.ASSET)
        if root is not None:
            obj.parent = root
        return obj


def flush_all():
    n = 0
    for b in BATCHES.values():
        if b.flush() is not None:
            n += 1
    return n


# ---------------------------------------------------------------------------
# Swept tubes
# ---------------------------------------------------------------------------
def frame_from_dir(d, hint=None):
    d = Vector(d).normalized()
    h = Vector(hint) if hint is not None else (Vector((0, 0, 1)) if abs(d.z) < 0.92 else Vector((1, 0, 0)))
    u = (h - d * h.dot(d))
    if u.length < 1e-5:
        h = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = h - d * h.dot(d)
    u.normalize()
    v = d.cross(u).normalized()
    return u, v, d


def add_tube(tub, pts, radii, sides=6, cols=None, cap=True, closed=False, hint=None, uv_tile=None, radial=None, twist=0.0, cap_cols=None):
    """Parallel-transport tube with per-ring colour, cylindrical UVs."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    if len(radii) == 1:
        radii = radii * n
    if cols is None:
        cols = [tub.default_col] * n
    elif isinstance(cols, tuple) and len(cols) == 3 and isinstance(cols[0], (int, float)):
        cols = [cols] * n
    tang = []
    for i in range(n):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        tang.append(t)
    nrm = Vector(hint) if hint is not None else (Vector((0, 0, 1)) if abs(tang[0].z) < 0.92 else Vector((1, 0, 0)))
    nrm = (nrm - tang[0] * nrm.dot(tang[0]))
    if nrm.length < 1e-5:
        nrm = Vector((1, 0, 0)) - tang[0] * tang[0].x
    nrm.normalize()
    ut, vt = uv_tile or (1.0, 1.0)
    avg_r = max(0.02, sum(radii) / n)
    arc = 0.0
    rings = []
    for i in range(n):
        if i > 0:
            arc += (pts[i] - pts[i - 1]).length
            nrm = nrm - tang[i] * nrm.dot(tang[i])
            if nrm.length < 1e-5:
                nrm = Vector((1, 0, 0)) - tang[i] * tang[i].x
            nrm.normalize()
        binrm = tang[i].cross(nrm).normalized()
        ring = []
        for k in range(sides):
            a = TAU * k / sides + twist * i
            rr = radii[i] * (radial(a, i, n) if radial else 1.0)
            p = pts[i] + (nrm * math.cos(a) + binrm * math.sin(a)) * rr
            uv = (k / sides * TAU * avg_r / ut, arc / vt)
            ring.append(tub.v(p, cols[i], uv))
        rings.append(ring)
    for i in range(n if closed else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            k2 = (k + 1) % sides
            tub.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    if cap and not closed:
        for ring, cc, fl in ((rings[0], cols[0], True), (rings[-1], cols[-1], False)):
            c = Vector((0, 0, 0))
            for idx in ring:
                c += Vector(tub.verts[idx])
            c /= len(ring)
            ci = tub.v(c, cap_cols or cc, (0.5, 0.5))
            for k in range(sides):
                k2 = (k + 1) % sides
                tub.faces.append((ring[k], ring[k2], ci) if fl else (ring[k2], ring[k], ci))
    return rings


def catmull(pts, samples_per=4):
    """Smooth Catmull-Rom resample of control points."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[i + 1]
        p3 = P[min(i + 2, len(P) - 1)]
        for s in range(samples_per):
            t = s / samples_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return out


# ---------------------------------------------------------------------------
# Chamfered prisms / beams (jetty planks, joists, frames); box-mapped UVs grain along axis
# ---------------------------------------------------------------------------
def chamfer_profile(width, height, c):
    w, h = width * 0.5, height * 0.5
    c = min(c, w * 0.48, h * 0.48)
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


def add_prism(tub, p0, p1, width, height, chamfer=0.02, col=None, uv_tile=(1.0, 1.0), up=None, cap=True, col_end=None, uv_offset=(0.0, 0.0), warp=0.0, rng=None):
    p0, p1 = Vector(p0), Vector(p1)
    axis = p1 - p0
    L = axis.length
    if L < 1e-7:
        return
    ax = axis / L
    upv = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(ax.z) < 0.97 else Vector((0, 1, 0)))
    vax = (upv - ax * upv.dot(ax)).normalized()
    uax = vax.cross(ax).normalized()
    prof = chamfer_profile(width, height, chamfer)
    ut, vt = uv_tile
    perim = [0.0]
    for i in range(len(prof)):
        a, b = prof[i], prof[(i + 1) % len(prof)]
        perim.append(perim[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    # rings at both ends
    rings = []
    for j, (p, cc) in enumerate(((p0, col), (p1, col_end or col))):
        ring = []
        for k, (a, b) in enumerate(prof):
            # optional slight twist/warp at far end
            hh = warp * math.sin(j * 2.1 + k * 0.9) if (warp and rng is not None) else 0.0
            pt = p + uax * a + vax * (b + hh)
            ring.append(tub.v(pt, cc, (perim[k] / ut + uv_offset[0], j * L / vt + uv_offset[1])))
        rings.append(ring)
    m = len(prof)
    for j in range(2):
        pass
    for k in range(m):
        k2 = (k + 1) % m
        # duplicate seam vertex with proper uv not required for textured wood; perimeter wraps continuously
        tub.faces.append((rings[0][k], rings[0][k2], rings[1][k2], rings[1][k]))
    if cap:
        for ring, cc, j in ((rings[0], col, 0), (rings[1], col_end or col, 1)):
            # end cap as fan with separate vertices for flat uv
            ctr = Vector((0, 0, 0))
            for idx in ring:
                ctr += Vector(tub.verts[idx])
            ctr /= m
            ids = []
            for a, b in prof:
                ids.append(tub.v(ctr + uax * a + vax * b, cc, (a / ut + uv_offset[0], b / vt + uv_offset[1])))
            ci = tub.v(ctr, cc, (0.5, 0.5))
            for k in range(m):
                k2 = (k + 1) % m
                tub.faces.append((ids[k], ids[k2], ci) if j == 1 else (ids[k2], ids[k], ci))


def add_box(tub, center, size, col=None, rot=(0, 0, 0), chamfer=0.01, uv_tile=(1.0, 1.0), uv_offset=(0.0, 0.0)):
    sx, sy, sz = size
    R = Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X")
    c = Vector(center)
    half = Vector((sx, sy, sz)) * 0.5
    # prism along local Z for vertical boxes? general: use Z axis with up=(0,1,0), width=sx, height=sy
    p0 = c + R @ Vector((0, 0, -sz * 0.5))
    p1 = c + R @ Vector((0, 0, sz * 0.5))
    add_prism(tub, p0, p1, sx, sy, chamfer, col, uv_tile, up=R @ Vector((0, 1, 0)), uv_offset=uv_offset)


# ---------------------------------------------------------------------------
# Lathed shapes, spheres, tori
# ---------------------------------------------------------------------------
def add_lathe(tub, profile, segments, center, cols=None, start=0.0, radial=None, uv_tile=(1.0, 1.0), cap_bottom=False, cap_top=False, twist=0.0):
    cx, cy, cz = center
    rings = []
    for j, (r, z) in enumerate(profile):
        col = cols[j] if cols else tub.default_col
        if r < 1e-6:
            rings.append([tub.v((cx, cy, cz + z), col, (0.5, z / uv_tile[1]))])
        else:
            ring = []
            for k in range(segments):
                a = start + TAU * k / segments + twist * j
                rr = r * (radial(a, j, z) if radial else 1.0)
                ring.append(tub.v((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + z), col, (k / segments * uv_tile[0], z / uv_tile[1])))
            rings.append(ring)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        if len(r0) == 1 and len(r1) == 1:
            continue
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(r0) == 1:
                tub.faces.append((r0[0], r1[k2], r1[k]))
            elif len(r1) == 1:
                tub.faces.append((r0[k], r0[k2], r1[0]))
            else:
                tub.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    if cap_bottom and len(rings[0]) > 1:
        cc = cols[0] if cols else tub.default_col
        c = tub.v((cx, cy, cz + profile[0][1]), cc, (0.5, 0.5))
        for k in range(segments):
            tub.faces.append((rings[0][(k + 1) % segments], rings[0][k], c))
    if cap_top and len(rings[-1]) > 1:
        cc = cols[-1] if cols else tub.default_col
        c = tub.v((cx, cy, cz + profile[-1][1]), cc, (0.5, 0.5))
        for k in range(segments):
            tub.faces.append((rings[-1][k], rings[-1][(k + 1) % segments], c))


def add_ellipsoid(tub, center, radii, col, seg=8, rings=5, col_top=None, jitter=0.0, rng=None):
    cx, cy, cz = center
    rx, ry, rz = radii
    prof = []
    cols = []
    for j in range(rings + 1):
        phi = math.pi * j / rings
        rr = math.sin(phi)
        zz = math.cos(phi)
        prof.append((max(rr, 0.0), zz * rz))
        t = j / rings
        cols.append(lerp(col_top or col, col, t))
    add_lathe(tub, prof, seg, (cx, cy, cz - 0.0), cols=cols, start=0.0, twist=0.0)
    return
    # (lathe profile is bottom->top consistent with colors passed)


def add_torus(tub, center, major, minor, col, segs=16, sides=6, axis="Z", arc=TAU, start=0.0, col_end=None, tilt=None):
    cx, cy, cz = center
    pts, cols = [], []
    n = segs
    closed = abs(arc - TAU) < 1e-5
    for i in range(n + (0 if closed else 1)):
        a = start + arc * i / n
        if axis == "Z":
            p = Vector((math.cos(a) * major, math.sin(a) * major, 0.0))
        elif axis == "Y":
            p = Vector((math.cos(a) * major, 0.0, math.sin(a) * major))
        else:
            p = Vector((0.0, math.cos(a) * major, math.sin(a) * major))
        pts.append(Vector((cx, cy, cz)) + p)
        cc = col if col_end is None else lerp(col, col_end, i / n)
        cols.append(cc)
    add_tube(tub, pts, minor, sides, cols=cols, cap=False, closed=closed)


def add_blade(tub, base, direction, normal, length, width, col_base, col_mid, col_tip, fold=0.012, droop=0.0, curve=0.0, sidevec=None, tri=False):
    """Folded lanceolate needle / willow leaf. 6 tris with midrib, or 2 tris flat."""
    base = Vector(base)
    d = Vector(direction).normalized()
    n = Vector(normal)
    n = n - d * n.dot(d)
    if n.length < 1e-5:
        n = Vector((0, 0, 1)) - d * d.z
    n.normalize()
    side = Vector(sidevec) if sidevec is not None else d.cross(n).normalized()
    if tri:
        b = base
        m = base + d * (length * 0.45) + side * curve * length
        l = m + side * width * 0.5
        r = m - side * width * 0.5
        tip = base + d * length + side * curve * length * 1.8 - n * droop
        ids = [tub.v(b, col_base, (0.5, 0.0)), tub.v(l, col_mid, (0.0, 0.45)), tub.v(r, col_mid, (1.0, 0.45)), tub.v(tip, col_tip, (0.5, 1.0))]
        tub.faces.extend([(ids[0], ids[1], ids[3]), (ids[0], ids[3], ids[2])])
        return
    # rows: base left / ridge / right; mid row; tip
    M0 = base + n * fold
    L0 = base + side * width * 0.20 - n * fold * 0.2
    R0 = base - side * width * 0.20 - n * fold * 0.2
    c = base + d * (length * 0.44) + side * curve * length * 1.0 + n * (droop * 0.25)
    M1 = c + n * fold * 1.4
    L1 = c + side * width * 0.5 - n * fold * 0.45
    R1 = c - side * width * 0.5 - n * fold * 0.45
    T = base + d * length + side * curve * length * 2.1 - n * droop
    ids = [
        tub.v(L0, col_base, (0.0, 0.0)), tub.v(M0, lerp(col_base, col_mid, 0.6), (0.5, 0.0)), tub.v(R0, col_base, (1.0, 0.0)),
        tub.v(L1, col_mid, (0.0, 0.44)), tub.v(M1, lerp(col_mid, col_tip, 0.45), (0.5, 0.44)), tub.v(R1, col_mid, (1.0, 0.44)),
        tub.v(T, col_tip, (0.5, 1.0)),
    ]
    tub.faces.extend([(ids[0], ids[1], ids[4], ids[3]), (ids[1], ids[2], ids[5], ids[4]),
                      (ids[3], ids[4], ids[6]), (ids[4], ids[5], ids[6])])
