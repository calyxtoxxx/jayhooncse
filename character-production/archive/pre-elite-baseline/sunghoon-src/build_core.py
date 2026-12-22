"""Core procedural modelling helpers for the Sunghoon / Prince Gumball figure.

The generator is fully original and standalone.  Blender coordinates: +Z up,
character faces -Y, character's left is +X.  Units are metres.
"""
from __future__ import annotations

import math, os, random, sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix, Euler

ROOT = Path(__file__).resolve().parent
TEX = ROOT / "textures"
OUT = ROOT.parent / "out"
OUT.mkdir(parents=True, exist_ok=True)
PI = math.pi

# ---------------------------------------------------------------------------
# vector / interpolation helpers
# ---------------------------------------------------------------------------
def V(p):
    return Vector(p)


def lerp(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(x * (1 - t) + y * t for x, y in zip(a, b))
    return a * (1 - t) + b * t


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def gauss(x, c, w):
    return math.exp(-((x - c) / w) ** 2)


def interp_keys(keys, x):
    """Piecewise-smooth interpolation of [(x, value-or-tuple), ...]."""
    if x <= keys[0][0]:
        return keys[0][1]
    if x >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= x <= b[0]:
            t = smooth((x - a[0]) / (b[0] - a[0]))
            if isinstance(a[1], (tuple, list)):
                return tuple(lerp(u, v, t) for u, v in zip(a[1], b[1]))
            return lerp(a[1], b[1], t)
    return keys[-1][1]


def catmull(points, samples_per_seg=7, closed=False):
    """Catmull-Rom interpolation through 3D control points."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    out = []
    segs = n if closed else n - 1
    for s in range(segs):
        p0 = pts[(s - 1) % n] if closed or s > 0 else pts[0] * 2 - pts[1]
        p1 = pts[s]
        p2 = pts[(s + 1) % n]
        p3 = pts[(s + 2) % n] if closed or s + 2 < n else pts[-1] * 2 - pts[-2]
        for k in range(samples_per_seg):
            t = k / samples_per_seg
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(pts[-1])
    else:
        out.append(out[0])
    return out


def resample_polyline(points, n):
    pts = [Vector(p) for p in points]
    d = [0.0]
    for i in range(1, len(pts)):
        d.append(d[-1] + (pts[i] - pts[i - 1]).length)
    total = d[-1]
    out = []
    for k in range(n):
        x = total * k / (n - 1)
        j = 0
        while j < len(pts) - 2 and d[j + 1] < x:
            j += 1
        t = (x - d[j]) / max(1e-9, d[j + 1] - d[j])
        out.append(pts[j].lerp(pts[j + 1], t))
    return out


# ---------------------------------------------------------------------------
# Mesh builder
# ---------------------------------------------------------------------------
class MB:
    """Accumulates geometry, material ids, per-corner UVs and skin weights."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.weights = []
        self.parts = []
        self.faces = []
        self.fmat = []
        self.fuv = []

    def add_vertices(self, pts, part, w):
        base = len(self.verts)
        for i, p in enumerate(pts):
            p = Vector(p)
            self.verts.append((p.x, p.y, p.z))
            if callable(w):
                wt = w(p, i)
            elif isinstance(w, str):
                wt = {w: 1.0}
            elif isinstance(w, dict):
                wt = w
            else:
                wt = w[i]
            self.weights.append(wt)
            self.parts.append(part)
        return base

    def face(self, ids, mat, uvs=None):
        self.faces.append(tuple(ids))
        self.fmat.append(mat)
        self.fuv.append(uvs if uvs is not None else [(0.0, 0.0)] * len(ids))

    def grid(self, rows, mat, part, w, u_tiles=1.0, v_len=0.25, close=True,
             cap_start=False, cap_end=False, flip=False, wrows=None, radial_jitter=None,
             uv_offset=(0.0, 0.0)):
        """rows: list of rows (each a list of points, all same length).
        For closed loops columns should span 2pi without repeating the seam.
        u_tiles: texture repeats around the full loop.  v_len: metres per V repeat.
        """
        nr, ns = len(rows), len(rows[0])
        rowvs = []
        acc = 0.0
        for i in range(nr):
            if i:
                acc += (Vector(rows[i][ns // 4]) - Vector(rows[i - 1][ns // 4])).length
            rowvs.append(acc / v_len)
        bases = []
        for i in range(nr):
            ww = wrows[i] if wrows is not None else w
            bases.append(self.add_vertices(rows[i], part, ww))
        span = u_tiles if close else u_tiles * ns / max(1, ns - 1)
        nc = ns if close else ns - 1
        for i in range(nr - 1):
            for j in range(nc):
                j2 = (j + 1) % ns
                a, b = bases[i] + j, bases[i] + j2
                c, d = bases[i + 1] + j2, bases[i + 1] + j
                u0 = uv_offset[0] + span * j / (ns if close else ns - 1)
                u1 = uv_offset[0] + span * (j + 1) / (ns if close else ns - 1)
                v0 = uv_offset[1] + rowvs[i]
                v1 = uv_offset[1] + rowvs[i + 1]
                if flip:
                    self.face((a, d, c, b), mat, [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
                else:
                    self.face((a, b, c, d), mat, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        for cap, idx, sign in ((cap_start, 0, -1 if not flip else 1), (cap_end, nr - 1, 1 if not flip else -1)):
            if not cap:
                continue
            ring = rows[idx]
            cen = sum((Vector(p) for p in ring), Vector()) / ns
            ww = wrows[idx] if wrows is not None else w
            cb = self.add_vertices([cen], part, ww)
            ids = list(range(bases[idx], bases[idx] + ns))
            us = [0.5 + 0.45 * math.cos(2 * PI * k / ns) for k in range(ns)]
            vs = [0.5 + 0.45 * math.sin(2 * PI * k / ns) for k in range(ns)]
            for j in range(ns):
                j2 = (j + 1) % ns
                if sign > 0:
                    self.face((cb, ids[j], ids[j2]), mat, [(0.5, 0.5), (us[j], vs[j]), (us[j2], vs[j2])])
                else:
                    self.face((cb, ids[j2], ids[j]), mat, [(0.5, 0.5), (us[j2], vs[j2]), (us[j], vs[j])])
        return bases

    def tri_count(self):
        return sum(len(f) - 2 for f in self.faces)


# ---------------------------------------------------------------------------
# Primitive builders
# ---------------------------------------------------------------------------
def orb(mb, center, radii, mat, part, w, seg=24, rings=14, rot=None, u_tiles=1.0, v_len=0.16):
    c = Vector(center)
    if isinstance(radii, (int, float)):
        radii = (radii, radii, radii)
    # lightweight tessellation for tiny ornaments / pearls
    if seg <= 24 and rings <= 12:
        seg, rings = min(seg, 10), min(rings, 8)
    elif seg <= 28 and rings <= 18:
        seg, rings = min(seg, 20), min(rings, 12)
    rx, ry, rz = radii
    R = Euler(rot, 'XYZ').to_matrix() if rot is not None else Matrix.Identity(3)
    rows = []
    for i in range(rings + 1):
        phi = -PI / 2 + PI * i / rings
        rr = max(0.00015, math.cos(phi))
        row = []
        for j in range(seg):
            th = 2 * PI * j / seg
            p = Vector((rx * rr * math.cos(th), ry * rr * math.sin(th), rz * math.sin(phi)))
            row.append(c + R @ p)
        rows.append(row)
    mb.grid(rows, mat, part, w, u_tiles=u_tiles, v_len=v_len, cap_start=False, cap_end=False)


def round_rect_ring(cx, cy, cz, rx, ry, n=32, exp=2.6, rot=0.0):
    row = []
    for j in range(n):
        a = 2 * PI * j / n + rot
        ca, sa = math.cos(a), math.sin(a)
        x = rx * math.copysign(abs(ca) ** (2 / exp), ca)
        y = ry * math.copysign(abs(sa) ** (2 / exp), sa)
        row.append(Vector((cx + x, cy + y, cz)))
    return row


def vloft(mb, rings, mat, part, w, n=32, exp=2.0, u_tiles=1.0, v_len=0.25,
          cap_start=True, cap_end=True, rot=0.0):
    """rings: [(z, rx, ry, cx, cy), ...]"""
    rows = []
    for (z, rx, ry, cx, cy) in rings:
        if exp == 2.0:
            rows.append([Vector((cx + rx * math.cos(2 * PI * j / n + rot), cy + ry * math.sin(2 * PI * j / n + rot), z)) for j in range(n)])
        else:
            rows.append(round_rect_ring(cx, cy, z, rx, ry, n, exp, rot))
    return mb.grid(rows, mat, part, w, u_tiles=u_tiles, v_len=v_len, cap_start=cap_start, cap_end=cap_end)


def frames(points, hint=(0, -1, 0)):
    pts = [Vector(p) for p in points]
    hint = Vector(hint).normalized()
    out = []
    n = len(pts)
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        h = hint
        if abs(t.dot(h)) > 0.96:
            h = Vector((1, 0, 0))
        u = h.cross(t)
        if u.length < 1e-6:
            u = Vector((1, 0, 0))
        u.normalize()
        v = t.cross(u).normalized()
        out.append((p.copy(), t, u, v))
    return out


def sweep(mb, points, radii, mat, part, w, sides=16, hint=(0, -1, 0), u_tiles=1.0,
          v_len=0.15, cap_start=True, cap_end=True, twist=0.0, profile=None):
    """Sweep an elliptical section along a polyline.
    radii: list of (ru, rv) or floats, one per point.
    profile(angle, i, n) optional radial multiplier.
    """
    pts = [Vector(p) for p in points]
    if sides <= 8:
        sides = 6
    elif sides == 10:
        sides = 8
    fr = frames(pts, hint)
    rows = []
    npt = len(pts)
    for i, (p, t, u, v) in enumerate(fr):
        r = radii[i] if isinstance(radii, (list, tuple)) else radii
        if isinstance(r, (int, float)):
            ru = rv = float(r)
        else:
            ru, rv = r
        row = []
        for j in range(sides):
            a = 2 * PI * j / sides + twist * i / max(1, npt - 1)
            m = profile(a, i, npt) if profile else 1.0
            row.append(p + u * (ru * m * math.cos(a)) + v * (rv * m * math.sin(a)))
        rows.append(row)
    return mb.grid(rows, mat, part, w, u_tiles=u_tiles, v_len=v_len, cap_start=cap_start, cap_end=cap_end)


def tube(mb, pts, rad, mat, part, w, sides=8, hint=(0, -1, 0), samples=7, u_tiles=1.0, v_len=0.08,
         taper_ends=False, closed=False, radii=None):
    if isinstance(pts[0], (int, float)):
        pts = [pts[i:i + 3] for i in range(0, len(pts), 3)]
    if sides <= 8:
        sides = 6
    elif sides == 10:
        sides = 8
    if closed:
        if samples <= 2:
            samples = 1
        cps = catmull(pts, samples, closed=True)
        if radii is None:
            rlist = [rad] * len(cps)
        else:
            rr = list(radii) + [radii[0]]
            rr2 = []
            for k in range(len(rr) - 1):
                for s in range(samples):
                    rr2.append(lerp(rr[k], rr[k + 1], s / samples))
            rr2.append(rr[0])
            rlist = rr2
        return sweep(mb, cps, rlist, mat, part, w, sides=sides, hint=hint, u_tiles=u_tiles, v_len=v_len, cap_start=False, cap_end=False)
    cps = catmull(pts, samples) if len(pts) > 2 else [Vector(p) for p in pts]
    base_radii = radii if radii is not None else (rad if isinstance(rad, (list, tuple)) else None)
    if base_radii is not None:
        # resample radii linearly along control points
        rlist = []
        for i in range(len(cps)):
            t = i / max(1, len(cps) - 1) * (len(base_radii) - 1)
            a = int(t); b = min(a + 1, len(base_radii) - 1)
            rlist.append(lerp(base_radii[a], base_radii[b], t - a))
    else:
        rlist = [rad] * len(cps)
    if taper_ends:
        env = [0.16 + 0.84 * max(0.0, math.sin(PI * i / max(1, len(cps) - 1))) ** 0.55 for i in range(len(cps))]
        rlist = [tuple(v * e for v in r) if isinstance(r, (list, tuple)) else r * e for r, e in zip(rlist, env)]
    return sweep(mb, cps, rlist, mat, part, w, sides=sides, hint=hint, u_tiles=u_tiles, v_len=v_len)


def torus(mb, center, R, r, mat, part, w, rot=None, axis='Z', seg=40, sides=10, squash=(1, 1), u_tiles=1.0, v_len=0.12, rprof=None):
    c = Vector(center)
    if sides > 8:
        sides = 8
    if seg > 32:
        seg = 32
    elif seg >= 24:
        seg = int(seg * 0.78)
    Rm = Euler(rot, 'XYZ').to_matrix() if rot is not None else Matrix.Identity(3)
    rows = []
    for i in range(seg):
        a = 2 * PI * i / seg
        pitch = 2 * PI * i / seg
        rr = rprof(pitch) if rprof else r
        row = []
        # ring in local XY plane, swept along local Z-tube
        for j in range(sides):
            b = 2 * PI * j / sides
            p = Vector(((R + rr * math.cos(b)) * math.cos(a) * squash[0], (R + rr * math.cos(b)) * math.sin(a) * squash[1], rr * math.sin(b)))
            if axis == 'X':
                p = Vector((p.z, p.x, p.y))
            elif axis == 'Y':
                p = Vector((p.x, p.z, p.y))
            row.append(c + Rm @ p)
        rows.append(row)
    rows.append(rows[0])
    return mb.grid(rows, mat, part, w, u_tiles=u_tiles, v_len=v_len)


def gem(mb, center, rx, ry, rz, mat, part, w, sides=10, rot=None, crown_h=0.5, table=0.42, pavilion=0.75, u_tiles=1.0):
    """Faceted oval gem: girdle at centre z, crown up, pavilion down."""
    c = Vector(center)
    if sides <= 10:
        sides = 8
    Rm = Euler(rot, 'XYZ').to_matrix() if rot is not None else Matrix.Identity(3)
    rows = []
    # pavilion tip, pavilion girdle, crown girdle, table ring (for faceted shoulders)
    for zf, rf in ((-rz * pavilion, 0.035), (-rz * 0.42, 0.66), (0.0, 1.0), (rz * crown_h * 0.72, 0.82), (rz * crown_h, table)):
        rows.append([c + Rm @ Vector((rx * rf * math.cos(2 * PI * j / sides + (PI / sides if zf < 0 else 0)), ry * rf * math.sin(2 * PI * j / sides + (PI / sides if zf < 0 else 0)), zf)) for j in range(sides)])
    # custom grid with caps
    nr, ns = len(rows), sides
    bases = []
    for i, row in enumerate(rows):
        bases.append(mb.add_vertices(row, part, w))
    for i in range(nr - 1):
        for j in range(ns):
            j2 = (j + 1) % ns
            a, b = bases[i] + j, bases[i] + j2
            cc, d = bases[i + 1] + j2, bases[i + 1] + j
            mb.face((a, b, cc, d), mat, [(j / ns * u_tiles, i / nr * 0.5), ((j + 1) / ns * u_tiles, i / nr * 0.5), ((j + 1) / ns * u_tiles, (i + 1) / nr * 0.5), (j / ns * u_tiles, (i + 1) / nr * 0.5)])
    # caps
    mb.face(tuple(bases[0] + j for j in range(ns - 1, -1, -1)), mat)
    mb.face(tuple(bases[-1] + j for j in range(ns)), mat)


def box_poly(mb, pts, thick, normal, mat, part, w, u_tiles=1.0, v_len=0.12):
    """Extrude a convex/concave planar polygon (local points) along normal."""
    pts = [Vector(p) for p in pts]
    n = Vector(normal).normalized() * (thick / 2)
    A = [p + n for p in pts]
    B = [p - n for p in pts]
    ba = mb.add_vertices(A, part, w)
    bb = mb.add_vertices(B, part, w)
    k = len(pts)
    # front and back fan around centroid
    cen = sum(pts, Vector()) / k
    ca = mb.add_vertices([cen + n], part, w)
    cb = mb.add_vertices([cen - n], part, w)
    for j in range(k):
        j2 = (j + 1) % k
        mb.face((ca, ba + j, ba + j2), mat, [(0.5, 0.5), (0.5 + pts[j].x * 4, 0.5 + pts[j].y * 4), (0.5 + pts[j2].x * 4, 0.5 + pts[j2].y * 4)])
        mb.face((cb, bb + j2, bb + j), mat, [(0.5, 0.5), (0.5 + pts[j2].x * 4, 0.5 + pts[j2].y * 4), (0.5 + pts[j].x * 4, 0.5 + pts[j].y * 4)])
        u0, u1 = j / k * u_tiles, (j + 1) / k * u_tiles
        mb.face((ba + j, bb + j, bb + j2, ba + j2), mat, [(u0, 0), (u0, thick / v_len), (u1, thick / v_len), (u1, 0)])


# ---------------------------------------------------------------------------
# Blender object / material construction
# ---------------------------------------------------------------------------
_MATS = {}


def tex_mat(name, stem, metallic=0.0, normal_strength=1.0, coat=0.0, rough_mul=1.0, base=None):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic
    if coat:
        try:
            bsdf.inputs["Coat Weight"].default_value = coat
            bsdf.inputs["Coat Roughness"].default_value = 0.08
        except Exception:
            pass
    def img(suffix, ncolor=False):
        p = TEX / f"{stem}_{suffix}.jpg"
        im = bpy.data.images.load(str(p), check_existing=True)
        if ncolor:
            im.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        n.interpolation = 'Linear'
        return n
    tb = img("base")
    nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"])
    if (TEX / f"{stem}_normal.jpg").exists():
        tn = img("normal", True)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if (TEX / f"{stem}_rough.jpg").exists():
        tr = img("rough", True)
        mr = nt.nodes.new("ShaderNodeMath")
        mr.operation = 'MULTIPLY'
        mr.inputs[1].default_value = rough_mul
        nt.links.new(tr.outputs["Color"], mr.inputs[0])
        nt.links.new(mr.outputs[0], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = 0.45
    _MATS[name] = m
    return m


def solid_mat(name, rgb, rough=0.45, metallic=0.0, coat=0.0, emission=None, alpha=1.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if coat:
        try:
            b.inputs["Coat Weight"].default_value = coat
            b.inputs["Coat Roughness"].default_value = 0.04
        except Exception:
            pass
    if emission:
        try:
            b.inputs["Emission Color"].default_value = (*emission, 1.0)
            b.inputs["Emission Strength"].default_value = 1.4
        except Exception:
            pass
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'DITHERED'
    _MATS[name] = m
    return m


def make_materials():
    M = {}
    M["skin"] = tex_mat("Skin_Porcelain", "skin", normal_strength=0.22, coat=0.08, rough_mul=1.04)
    M["hair"] = tex_mat("Hair_Espresso", "hair", normal_strength=0.65, coat=0.03, rough_mul=1.48)
    # Tatami image-to-PBR brocade swatch (crown motif), converted to violet for the yoke.
    M["tunic"] = tex_mat("Tunic_RaspberryBrocade", "tunic_tatami", normal_strength=0.85, coat=0.05, rough_mul=1.10)
    M["purple"] = tex_mat("Yoke_VioletBrocade", "yoke_tatami", normal_strength=0.85, coat=0.05, rough_mul=1.08)
    M["puff"] = tex_mat("Sleeves_PinkSatin", "puff_satin", normal_strength=0.65, coat=0.08, rough_mul=1.10)
    M["magenta"] = tex_mat("Leather_Magenta", "magenta_leather", normal_strength=0.7, coat=0.14)
    M["indigo"] = tex_mat("Leather_IndigoViolet", "indigo_leather", normal_strength=0.55, coat=0.42)
    M["gold"] = tex_mat("Gold_ChasedFiligree", "gold", metallic=1.0, normal_strength=0.8)
    M["iris"] = tex_mat("Eyes_HazelBrownIris", "iris", rough_mul=0.55, coat=0.5)
    # solid support materials
    M["lip"] = solid_mat("Lips_SoftRose", (0.33, 0.125, 0.135), 0.36, coat=0.25)
    M["lip_dark"] = solid_mat("Mouth_Inner", (0.055, 0.012, 0.018), 0.55)
    M["eye_white"] = solid_mat("Eyes_ScleraWarm", (0.66, 0.62, 0.57), 0.18, coat=0.42)
    M["pupil"] = solid_mat("Eyes_Pupil", (0.008, 0.006, 0.009), 0.10, coat=0.7)
    M["lash"] = solid_mat("Lashes_Espresso", (0.018, 0.011, 0.014), 0.45)
    M["brow"] = solid_mat("Brows_Espresso", (0.032, 0.022, 0.020), 0.55)
    M["mole"] = solid_mat("BeautyMarks_WarmBrown", (0.095, 0.040, 0.027), 0.58)
    M["ear_inner"] = solid_mat("Ear_InnerWarm", (0.55, 0.30, 0.26), 0.55)
    M["nail"] = solid_mat("Nails_Natural", (0.58, 0.37, 0.30), 0.26, coat=0.35)
    M["glint"] = solid_mat("Eyes_Catchlight", (1.0, 0.97, 0.92), 0.05, emission=(1.0, 0.96, 0.9))
    M["gem"] = solid_mat("Jewel_Sapphire", (0.018, 0.10, 0.52), 0.07, metallic=0.18, coat=0.85)
    M["gem_lite"] = solid_mat("Jewel_AquaHighlight", (0.10, 0.36, 0.86), 0.06, metallic=0.12, coat=0.9)
    M["pearl"] = solid_mat("Pearl_Freshwater", (0.93, 0.88, 0.82), 0.13, coat=0.65)
    M["sole"] = solid_mat("Boot_SoleDarkPlum", (0.027, 0.017, 0.048), 0.38)
    M["heel"] = solid_mat("Boot_HeelLacquered", (0.050, 0.032, 0.10), 0.22, coat=0.45)
    M["lining"] = solid_mat("Lining_Raspberry", (0.22, 0.015, 0.075), 0.55)
    M["enamel"] = solid_mat("Scepter_IndigoEnamel", (0.035, 0.025, 0.13), 0.12, coat=0.75)
    M["ribbon"] = tex_mat("Ribbon_MagentaGrosgrain", "magenta_leather", normal_strength=0.4, rough_mul=1.35)
    _MATS.update(M)
    return M


def build_object(mb, arm, solidify=0.0, subsurf=0, weights_smooth=False):
    me = bpy.data.meshes.new(mb.name + "_Mesh")
    me.from_pydata(mb.verts, [], mb.faces)
    me.update()
    ob = bpy.data.objects.new(mb.name, me)
    bpy.context.collection.objects.link(ob)
    mats = sorted(set(mb.fmat))
    mi = {k: i for i, k in enumerate(mats)}
    for k in mats:
        me.materials.append(_MATS[k])
    for p, k in zip(me.polygons, mb.fmat):
        p.material_index = mi[k]
        p.use_smooth = True
    uvl = me.uv_layers.new(name="UVMap")
    for p, uvs in zip(me.polygons, mb.fuv):
        for k, li in enumerate(p.loop_indices):
            uvl.data[li].uv = uvs[k] if k < len(uvs) else (0, 0)
    # vertex groups
    vgs = {}
    for i, wd in enumerate(mb.weights):
        items = sorted(wd.items(), key=lambda kv: -kv[1])[:4]
        tot = sum(max(0.0, x[1]) for x in items) or 1.0
        for b, val in items:
            if val <= 1e-5:
                continue
            vg = vgs.get(b)
            if vg is None:
                vg = ob.vertex_groups.new(name=b)
                vgs[b] = vg
            vg.add([i], val / tot, 'REPLACE')
    if solidify:
        mod = ob.modifiers.new("ClothThickness", 'SOLIDIFY')
        mod.thickness = solidify
        mod.offset = -1.0
        mod.use_rim = True
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.select_set(False)
    if subsurf:
        mod = ob.modifiers.new("SculptSubdivision", 'SUBSURF')
        mod.levels = subsurf
        mod.render_levels = subsurf
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        bpy.ops.object.modifier_apply(modifier=mod.name)
        ob.select_set(False)
    if arm is not None:
        ob.parent = arm
        mod = ob.modifiers.new("Armature", 'ARMATURE')
        mod.object = arm
        mod.use_vertex_groups = True
    return ob
