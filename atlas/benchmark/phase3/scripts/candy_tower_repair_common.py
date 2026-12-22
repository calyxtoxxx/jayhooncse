"""Shared construction kit for the Phase 3 Candy leaning-tower repair.

Six individually authored patisserie towers (A-F) reuse this module but each has
its own builder and its own silhouette.  All geometry is real, UV-mapped mesh
authored through bmesh/Blender Python; materials are compact JPEG texture sets
from atlas/benchmark/textures/phase3_candy_towers plus flat PBR/emissive accents.

Coordinates: X right, +Y front, Z up, origin at ground centre.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]                       # atlas/benchmark
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import atlas_bench as B                       # noqa: E402

PHASE = BENCH / "phase3"
B.SOURCES = PHASE / "sources"
B.RENDERS = PHASE / "renders"
for _p in (B.SOURCES, B.RENDERS):
    _p.mkdir(parents=True, exist_ok=True)
TEXDIR = BENCH / "textures" / "phase3_candy_towers"
PI, TAU = math.pi, math.tau


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def pbr_j(name, stem, uv_tile=1.0, rough=0.6, metal=0.0, normal_strength=1.0,
          emit_color=None, emit_strength=0.0, folder=TEXDIR):
    """Image-backed Principled material using the compact JPEG texture sets."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    base = Path(folder) / f"{stem}_basecolor.jpg"
    if not base.exists():
        raise FileNotFoundError(base)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = B._image(base)
    tex.location = (-620, 260)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    rp = Path(folder) / f"{stem}_roughness.jpg"
    if rp.exists():
        rt = nt.nodes.new("ShaderNodeTexImage")
        rt.image = B._image(rp, True)
        rt.location = (-620, -20)
        nt.links.new(rt.outputs["Color"], bsdf.inputs["Roughness"])
    npth = Path(folder) / f"{stem}_normal.jpg"
    if npth.exists():
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = B._image(npth, True)
        ntex.location = (-620, -300)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nmap.location = (-300, -300)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    mat.use_backface_culling = True
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


def flat(name, color, rough=0.6, metal=0.0, emit_color=None, emit_strength=0.0,
         alpha=1.0, double_sided=False, coat=0.0):
    return B.flat(name, color, rough=rough, metal=metal, emit_color=emit_color,
                  emit_strength=emit_strength, alpha=alpha, double_sided=double_sided, coat=coat)


def setup(name, seed):
    return B.reset(name, seed=seed)


def set_collection(name):
    return B.set_collection(name)


# ---------------------------------------------------------------------------
# Basic shape helpers
# ---------------------------------------------------------------------------
def pol(r, a, z=0.0, cx=0.0, cy=0.0):
    return (cx + r * math.cos(a), cy + r * math.sin(a), z)


def poly_factor(a, n, rot=0.0):
    """Radius multiplier for a regular n-gon whose apothem is the profile r.

    Face centres sit at angles rot + (2k+1)*pi/n.  E.g. n=4, rot=pi/4 gives a
    square facing +X/+Y/-X/-Y; n=8, rot=pi/8 likewise.
    """
    step = TAU / n
    d = ((a - rot) % step) - step * 0.5
    return 1.0 / math.cos(d)


def poly_radial(n, rot=0.0):
    return lambda a, j, z: poly_factor(a, n, rot)


def poly_ring(name, n, rot, ap, z, minor, mat, sides=8, samples=80, cx=0.0, cy=0.0):
    sides = min(sides, 6)
    samples = min(samples, 56)
    pts = []
    for k in range(samples):
        a = TAU * k / samples
        r = ap * poly_factor(a, n, rot)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return B.tube(name, pts, minor, sides, mat, smooth=True, closed=True)


def lathe(name, profile, seg, mat, center=(0, 0, 0), radial=None, twist=0.0,
          smooth=True, start_angle=0.0, uv_tile=None):
    return B.lathe(name, profile, seg, mat, center=center, radial_fn=radial, twist=twist,
                   smooth=smooth, start_angle=start_angle, uv_tile=uv_tile)


def oval_lathe(name, center, rx, ry, profile, seg, mat, radial=None, smooth=True, phase=0.0):
    """profile = [(radius_scale, z)] revolved on an ellipse rx/ry."""
    cx, cy, cz = center
    verts, faces, rings = [], [], []
    for j, (rs, zoff) in enumerate(profile):
        if rs < 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + zoff))
            continue
        ids = []
        for k in range(seg):
            a = TAU * k / seg + phase
            m = radial(a, j, zoff) if radial else 1.0
            ids.append(len(verts))
            verts.append((cx + math.cos(a) * rx * rs * m, cy + math.sin(a) * ry * rs * m, cz + zoff))
        rings.append(ids)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        for k in range(seg):
            k2 = (k + 1) % seg
            if len(r0) == 1 and len(r1) > 1:
                faces.append((r0[0], r1[k2], r1[k]))
            elif len(r1) == 1 and len(r0) > 1:
                faces.append((r0[k], r0[k2], r1[0]))
            elif len(r0) > 1 and len(r1) > 1:
                faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def bead(name, pos, rad, mat, scale=(1, 1, 1), seg=10, rings=6):
    return B.sphere_uv(name, pos, (rad * scale[0], rad * scale[1], rad * scale[2]), mat,
                       segments=seg, rings=rings)


def dollop(name, pos, scale, mat, seg=10):
    prof = [(0.0, 0.0), (0.25, 0.015), (0.42, 0.08), (0.44, 0.17), (0.34, 0.30),
            (0.20, 0.46), (0.10, 0.60), (0.035, 0.74), (0.0, 0.80)]
    return B.lathe(name, [(r * scale, z * scale) for r, z in prof], seg, mat, center=pos)


def torus(name, center, major, minor, mat, segments=36, sides=8, axis="Z"):
    segments = min(segments, 48)
    sides = min(sides, 6)
    return B.ring_torus(name, center, major, minor, mat, segments=segments, sides=sides, axis=axis)


def ellipse_ring(name, center, rx, ry, minor, mat, segments=48, sides=8, z=None):
    cx, cy, cz = center
    if z is not None:
        cz = z
    pts = [(cx + math.cos(TAU * k / segments) * rx, cy + math.sin(TAU * k / segments) * ry, cz) for k in range(segments)]
    return B.tube(name, pts, minor, sides, mat, smooth=True, closed=True)


def star_poly(points, r_out, r_in, rot=0.0):
    pts = []
    for k in range(points * 2):
        a = rot + PI * k / points
        r = r_out if k % 2 == 0 else r_in
        pts.append((math.cos(a) * r, math.sin(a) * r))
    return pts


def star_plate(name, origin, U, V, N, points, r_out, r_in, thick, mat, rot=0.0, bevel=0.03):
    pts = star_poly(points, r_out, r_in, rot)
    return B.extrude_poly(name, pts, thick, mat, origin=origin, U=U, V=V, N=Vector(N).normalized(), bevel=bevel)


# ---------------------------------------------------------------------------
# Rings / frames / windows
# ---------------------------------------------------------------------------
def frame_ring(name, O, U, V, N, outer, inner, depth, mat, bevel=0.03, smooth=False):
    """Closed solid ring extruded along N from 0..depth, with outer/inner outlines."""
    O, U, V, N = Vector(O), Vector(U), Vector(V), Vector(N).normalized()
    n = len(outer)
    verts = []
    for pt in outer:
        verts.append(tuple(O + U * pt[0] + V * pt[1] + N * depth))
    for pt in inner:
        verts.append(tuple(O + U * pt[0] + V * pt[1] + N * depth))
    for pt in outer:
        verts.append(tuple(O + U * pt[0] + V * pt[1]))
    for pt in inner:
        verts.append(tuple(O + U * pt[0] + V * pt[1]))
    of, inf, ob, ib = 0, n, 2 * n, 3 * n
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((of + i, of + j, inf + j, inf + i))
        faces.append((ob + i, ib + i, ib + j, ob + j))
        faces.append((of + i, ob + i, ob + j, of + j))
        faces.append((inf + i, inf + j, ib + j, ib + i))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, bevel=bevel)


def rect_pts(w, h, z0=0.0):
    return [(-w / 2, z0), (w / 2, z0), (w / 2, z0 + h), (-w / 2, z0 + h)]


def arch_pts(w, h, n=8, z0=0.0):
    hw = w / 2
    spring = max(0.0, h - hw)
    pts = [(-hw, z0), (hw, z0)]
    for i in range(n + 1):
        ang = PI * i / n
        pts.append((hw * math.cos(ang), z0 + spring + hw * math.sin(ang)))
    return pts


def pointed_arch_pts(w, h, n=7, z0=0.0, ratio=0.96):
    hw = w / 2
    R = max(hw + 1e-4, w * ratio)
    c = R - hw
    rise = math.sqrt(max(0.0, R * R - c * c))
    spring = h - rise
    if spring < 0.05 * h:
        R = w * 0.56
        c = R - hw
        rise = math.sqrt(max(0.0, R * R - c * c))
        spring = h - rise
    pts = [(-hw, z0), (hw, z0)]
    th_max = math.acos(max(-1.0, min(1.0, c / R)))
    for i in range(n + 1):
        th = th_max * i / n
        pts.append((-c + R * math.cos(th), z0 + spring + R * math.sin(th)))
    for i in range(n - 1, -1, -1):
        th = th_max * i / n
        pts.append((c - R * math.cos(th), z0 + spring + R * math.sin(th)))
    return pts


def round_pts(r, z0=0.0, n=20, ry=None):
    ry = ry or r
    return [(math.cos(TAU * i / n) * r, z0 + r + math.sin(TAU * i / n) * ry * (1.0 if ry == r else 1.0)) for i in range(n)]


def circle_pts(rx, ry, cy=0.0, n=20):
    return [(math.cos(TAU * i / n) * rx, cy + math.sin(TAU * i / n) * ry) for i in range(n)]


def opening(name, px, py, zb, angle, w, h, frame_mat, glass_mat=None, kind="rect",
            border=0.18, depth=0.26, mull_mat=None, bars_v=1, bars_h=1, sill_mat=None,
            keystone_mat=None, glass_off=0.045, glass_thick=0.10, arc_n=8,
            frame_bevel=0.024, pointed_ratio=0.96, mull_size=0.085, embed=0.0,
            glass_inset=0.0):
    """Real modelled window/portal: protruding moulded casing, recessed glass
    panel, mullions inside the reveal, sill and keystone."""
    a = angle
    N = Vector((math.cos(a), math.sin(a), 0.0))
    U = Vector((-math.sin(a), math.cos(a), 0.0))
    V = Vector((0.0, 0.0, 1.0))
    O = Vector((px, py, zb)) - N * embed
    b = border
    if kind == "arch":
        inner = arch_pts(w, h, arc_n)
        outer = arch_pts(w + 2 * b, h + 2 * b, arc_n)
    elif kind == "pointed":
        inner = pointed_arch_pts(w, h, arc_n, ratio=pointed_ratio)
        outer = pointed_arch_pts(w + 2 * b, h + 2 * b, arc_n, ratio=pointed_ratio)
    elif kind == "round":
        inner = circle_pts(w / 2, h / 2, h / 2)
        outer = circle_pts(w / 2 + b, h / 2 + b, h / 2)
    else:
        inner = rect_pts(w, h)
        outer = rect_pts(w + 2 * b, h + 2 * b, -b)
    frame_ring(name + "_frame", O, U, V, N, outer, inner, depth, frame_mat, bevel=frame_bevel)
    if glass_mat is not None:
        if glass_inset > 0:
            cx = sum(p[0] for p in inner) / len(inner)
            cz = sum(p[1] for p in inner) / len(inner)
            gp = [(cx + (p[0] - cx) * (1 - glass_inset), cz + (p[1] - cz) * (1 - glass_inset)) for p in inner]
        else:
            gp = inner
        B.extrude_poly(name + "_glass", gp, glass_thick, glass_mat, origin=O + N * (glass_off + glass_thick * 0.5),
                       U=U, V=V, N=N, bevel=0.012)
        mm = mull_mat or frame_mat
        ms = mull_size
        front = depth * 0.55
        # vertical bars
        for i in range(1, bars_v + 1):
            u = -w / 2 + i * w / (bars_v + 1)
            top = h - 0.03
            if kind in ("arch", "pointed"):
                rise_zone = max(0.0, top - (h - w / 2))
                if rise_zone > 0:
                    frac = max(0.0, min(1.0, abs(u) / (w / 2)))
                    top = h - (w / 2) * (1 - math.sqrt(max(0.0, 1 - frac * frac))) - 0.04
            elif kind == "round":
                top = h / 2 + math.sqrt(max(0.0, (w / 2) ** 2 - u * u)) - 0.03
            B.beam(f"{name}_mv{i}", O + U * u + V * 0.02 + N * front, O + U * u + V * top + N * front,
                   ms, ms * 1.15, mm, up=N, bevel=ms * 0.22)
        # horizontal bars
        for i in range(1, bars_h + 1):
            z = h * i / (bars_h + 1)
            half = w / 2 - 0.03
            if kind in ("arch", "pointed") and z > h - w / 2:
                dz = z - (h - w / 2)
                half = math.sqrt(max(0.0, (w / 2) ** 2 - dz * dz)) - 0.03
            elif kind == "round":
                dz = z - h / 2
                half = math.sqrt(max(0.0, (w / 2) ** 2 - dz * dz)) - 0.03
            if half > 0.1:
                B.beam(f"{name}_mh{i}", O + U * (-half) + V * z + N * front, O + U * half + V * z + N * front,
                       ms, ms * 1.15, mm, up=N, bevel=ms * 0.22)
    if sill_mat is not None:
        B.box(name + "_sill", tuple(O + V * (-b * 0.55) + N * (depth * 0.42)),
              (w + 2 * b + 0.28, depth * 1.55, b * 0.72), sill_mat, rot=(0, 0, a), bevel=0.045, segments=1)
    if keystone_mat is not None:
        top_v = h + b * (0.65 if kind != "rect" else 1.0)
        B.box(name + "_keystone", tuple(O + V * top_v + N * (depth * 0.62)),
              (b * 1.55, depth * 0.9, b * 1.25), keystone_mat, rot=(0, 0, a), bevel=0.05, segments=1)
    return {"O": O, "N": N, "U": U, "V": V, "depth": depth, "w": w, "h": h}


# ---------------------------------------------------------------------------
# Sweeps: ribbons, tubes, petals
# ---------------------------------------------------------------------------
def swept_ribbon(name, pts, normals, width, depth, mat, widths=None, smooth=False,
                 bevel=0.0, side_axis=None, uv_tile=None):
    """Rectangular section sweep along pts.  `width` runs along binormal
    (tangent x normal), `depth` along the supplied normal."""
    P = [Vector(p) for p in pts]
    n = len(P)
    Ns = [Vector(v).normalized() for v in normals]
    verts, faces = [], []
    for i in range(n):
        if i == 0:
            t = (P[1] - P[0]).normalized()
        elif i == n - 1:
            t = (P[-1] - P[-2]).normalized()
        else:
            t = (P[i + 1] - P[i - 1]).normalized()
        nrm = Ns[i]
        b = t.cross(nrm)
        if b.length < 1e-6:
            b = Vector(side_axis or (1, 0, 0))
        b.normalize()
        nn = b.cross(t).normalized()
        w = widths[i] if widths else width
        for sw, sd in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
            verts.append(tuple(P[i] + b * (sw * w) + nn * (sd * depth)))
    for i in range(n - 1):
        a0, a1 = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a0 + k, a0 + k2, a1 + k2, a1 + k))
    faces.append((0, 1, 2, 3))
    e = (n - 1) * 4
    faces.append((e + 3, e + 2, e + 1, e))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, bevel=bevel, uv_tile=uv_tile)


def rope(name, pts, radius, mat, sides=8, closed=False):
    return B.tube(name, pts, radius, sides, mat, smooth=True, closed=closed)


def petal(name, angle, r0, z0, length, width, lift, curl, mat, thick=0.16, steps=9, curl_out=0.0, phase_base=0.0):
    """Lotus / meringue petal as a thick swept leaf growing radially."""
    ca, sa = math.cos(angle), math.sin(angle)
    pts, normals, widths = [], [], []
    for i in range(steps + 1):
        s = i / steps
        r = r0 + curl_out * s + length * (s ** 1.15) * 0.82
        z = z0 + lift * math.sin(s * PI * 0.62) + curl * (s ** 2.6)
        pts.append((ca * r, sa * r, z))
        # normal in radial-z plane, roughly perpendicular to the spine
        dr = length * 1.15 * (max(s, 1e-4) ** 0.15) * 0.82 + curl_out
        dz = lift * 0.62 * PI * math.cos(s * PI * 0.62) + curl * 2.6 * (max(s, 1e-4) ** 1.6)
        ln = math.hypot(dr, dz) or 1.0
        nr, nz = -dz / ln, dr / ln
        normals.append((ca * nr, sa * nr, nz))
        widths.append(width * (0.28 + 0.72 * math.sin(PI * (0.12 + 0.86 * s)) ** 0.8) * (1 - 0.22 * s))
    widths[-1] = width * 0.06
    return swept_ribbon(name, pts, normals, width, thick, mat, widths=widths, smooth=True, bevel=0.0)


def crystal(name, base, direction, length, radius, sides, mat, seed=1, bend=(0, 0, 0),
            twist=0.35, flat=True, tip_ratio=0.22, rough=0.10):
    return B.crystal(name, base, direction, length, radius, sides, mat, seed=seed, bend=bend,
                     twist=twist, flat=flat, tip_ratio=tip_ratio, rough=rough)


# ---------------------------------------------------------------------------
# Roof fields + modelled tile shingles
# ---------------------------------------------------------------------------
def radial_field(rfn, zfn, center=(0, 0, 0)):
    """Parametric roof surface: u in [0,1] goes once around; v goes up-slope.
    Returns field(u, v) -> (point, outward normal)."""
    cx, cy, cz = center

    def P(a, t):
        tt = min(max(t, 0.0002), 0.9992)
        r = rfn(tt, a)
        z = zfn(tt)
        return Vector((cx + r * math.cos(a), cy + r * math.sin(a), cz + z))

    def field(u, v):
        a = TAU * u
        p = P(a, v)
        e = 1e-3
        da = P(a + e, v) - P(a - e, v)
        dt = P(a, v + e) - P(a, v - e)
        n = da.cross(dt)
        if n.length < 1e-9:
            n = Vector((math.cos(a), math.sin(a), 0.2))
        n.normalize()
        return p, n
    return field


def slope_field(origin, along, up, normal):
    """Planar tile slope: u runs along `along` vector (full span), v runs from
    origin along `up` vector; `normal` is the outward roof normal."""
    o, a, u, n = Vector(origin), Vector(along), Vector(up), Vector(normal).normalized()

    def field(uu, vv):
        return o + a * uu + u * vv, n
    return field


def tiled_field(name, field, rows, cols, mat, lift=0.10, thick=0.09, scallop=0.55,
                stagger=True, wrap=True, u0=0.0, u1=1.0, v0=0.035, v1=1.0, nu=5,
                vcurve=None, uclip_margin=0.0):
    """Lay closed, overlapping modelled shingle/scallop tiles on a field."""
    groups = {}
    for r in range(rows):
        mat_r = mat[r % len(mat)] if isinstance(mat, (list, tuple)) else mat
        verts, faces = groups.setdefault(mat_r, ([], []))

        def addq(a, b, c, d):
            faces.append((a, b, c, d))

        va = v0 + (v1 - v0) * r / rows
        vb = v0 + (v1 - v0) * (r + 1) / rows
        hrow = vb - va
        if wrap:
            starts = [(i + (0.5 if (stagger and r % 2) else 0.0)) / cols for i in range(cols)]
            widths = [1.0 / cols] * cols
        else:
            full = (u1 - u0) / cols
            starts, widths = [], []
            if stagger and r % 2:
                for i in range(cols + 1):
                    starts.append(u0 + (i - 0.5) * full)
                    widths.append(full)
            else:
                for i in range(cols):
                    starts.append(u0 + i * full)
                    widths.append(full)
        for start, wtile in zip(starts, widths):
            ub = start + wtile
            ua = start
            if not wrap:
                if ub <= u0 + uclip_margin * wtile or ua >= u1 - uclip_margin * wtile:
                    continue
                ua, ub = max(ua, u0), min(ub, u1)
            ob, ot, ib, it = [], [], [], []
            for j in range(nu):
                frac = j / (nu - 1)
                uu = ua + (ub - ua) * frac
                sfull = (uu - start) / wtile
                shape = 1.0 - (2.0 * sfull - 1.0) ** 2
                vb_i = va - scallop * hrow * shape
                vt_i = vb
                if vcurve is not None:
                    vt_i = vcurve(vt_i, uu)
                    vb_i = vcurve(vb_i, uu)
                pb, nb = field(uu, vb_i)
                pt, nt = field(uu, vt_i)
                lo = lift + 0.35 * lift * r / max(rows, 1)
                lo2 = lo + thick
                ob.append(len(verts)); verts.append(tuple(pb + nb * (lo2 + 0.03 * shape)))
                ot.append(len(verts)); verts.append(tuple(pt + nt * lo2))
                ib.append(len(verts)); verts.append(tuple(pb + nb * lo))
                it.append(len(verts)); verts.append(tuple(pt + nt * lo))
            for j in range(nu - 1):
                addq(ob[j], ob[j + 1], ot[j + 1], ot[j])
                addq(ib[j], it[j], it[j + 1], ib[j + 1])
                addq(ib[j], ib[j + 1], ob[j + 1], ob[j])
                addq(ot[j], ot[j + 1], it[j + 1], it[j])
            addq(ib[0], ob[0], ot[0], it[0])
            addq(ob[-1], ib[-1], it[-1], ot[-1])
    objs = []
    for i, (mat_k, (verts, faces)) in enumerate(groups.items()):
        objs.append(B.mesh_obj(f"{name}_{i}" if len(groups) > 1 else name, verts, faces, mat_k, smooth=False))
    return objs


# ---------------------------------------------------------------------------
# Balconies, railings, stairs, columns, gears
# ---------------------------------------------------------------------------
def turned_baluster(name, x, y, z0, z1, mat, r=0.095, sides=6):
    h = z1 - z0
    prof = [(r * 1.15, 0.0), (r * 1.15, h * 0.08), (r * 0.68, h * 0.18), (r * 0.74, h * 0.24),
            (r * 1.38, h * 0.37), (r * 1.22, h * 0.47), (r * 0.66, h * 0.64), (r * 0.98, h * 0.86), (r * 0.90, h)]
    return B.lathe(name, prof, sides, mat, center=(x, y, z0), smooth=True)


def balcony(name, z, r_in, r_out, deck_mat, rail_mat, baluster_mat=None, n=24,
            rail_h=1.25, center=(0, 0), seg=40, rail_r=0.095, post_every=0, post_r=0.13,
            corbel=True, underside_mat=None, bal_profile="turned"):
    """Corbelled circular balcony with deck slab, top/mid rails and balusters."""
    cx, cy = center
    baluster_mat = baluster_mat or rail_mat
    # deck slab as closed revolved solid
    prof = [(r_in - 0.12, -0.62), (r_in + 0.10, -0.68), (r_out - 0.22, -0.38), (r_out * 0.985, -0.12),
            (r_out, 0.02), (r_out, 0.16), (r_out - 0.08, 0.24), (r_in, 0.24)]
    if corbel:
        prof = [(r_in, -0.42), (r_in + 0.2, -0.52), (r_out - 0.35, -0.25), (r_out * 0.98, -0.05),
                (r_out, 0.06), (r_out, 0.20), (r_out - 0.10, 0.27), (r_in, 0.27)]
    B.lathe(name + "_deck", prof, seg, deck_mat, center=(cx, cy, z), smooth=False,
            radial_fn=lambda a, j, zz: 1.0 + (0.032 * math.cos(16 * a) if j >= 3 else 0.0))
    rr = r_out - 0.14
    torus(name + "_toprail", (cx, cy, z + 0.27 + rail_h), rr, rail_r, rail_mat, segments=min(seg, 48), sides=6)
    torus(name + "_midrail", (cx, cy, z + 0.27 + rail_h * 0.52), rr, rail_r * 0.62, rail_mat, segments=seg, sides=6)
    if corbel:
        torus(name + "_corbelrope", (cx, cy, z - 0.30), r_out - 0.36, 0.11, underside_mat or rail_mat, segments=seg, sides=6)
    for b in range(n):
        a = TAU * b / n
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        if post_every and b % post_every == 0:
            B.lathe(f"{name}_post{b}", [(post_r * 1.25, 0.0), (post_r * 1.25, 0.30), (post_r * 0.9, 0.42),
                                         (post_r, 0.7), (post_r, rail_h + 0.25), (post_r * 1.35, rail_h + 0.38),
                                         (post_r * 1.35, rail_h + 0.55), (0.0, rail_h + 0.66)],
                    8, rail_mat, center=(x, y, z + 0.24), smooth=True)
            bead(f"{name}_postbead{b}", (x, y, z + 0.24 + rail_h + 0.74), post_r * 1.55, baluster_mat, seg=10, rings=6)
        else:
            if bal_profile == "pipe":
                B.tube(f"{name}_bal{b}", [(x, y, z + 0.27), (x, y, z + 0.27 + rail_h * 0.5), (x, y, z + 0.27 + rail_h)],
                       [rail_r * 0.6, rail_r * 0.72, rail_r * 0.6], 6, baluster_mat, smooth=True, cap=False)
            else:
                turned_baluster(f"{name}_bal{b}", x, y, z + 0.26, z + 0.26 + rail_h, baluster_mat, r=rail_r * 0.85, sides=6)


def elliptical_balcony(name, z, rx_in, ry_in, rx_out, ry_out, deck_mat, rail_mat, baluster_mat,
                       n=28, rail_h=1.25, center=(0, 0), depth=0.85, post_every=0, seg=56, phase=0.4):
    """Oval cantilevered balcony on an elliptical plan."""
    cx, cy = center
    deck_prof = [(0.80, -0.50), (0.96, -0.56), (1.0, -0.28), (1.0, 0.02), (0.99, 0.20), (0.955, 0.27), (0.86, 0.27)]
    oval_lathe(name + "_deck", (cx, cy, z), rx_out, ry_out, deck_prof, seg, deck_mat, smooth=False,
               radial=lambda a, j, zz: 1.0 + (0.035 * math.cos(14 * a) if j >= 2 else 0.0))
    rxr, ryr = rx_out - 0.16, ry_out - 0.16
    ellipse_ring(name + "_toprail", (cx, cy, 0), rxr, ryr, 0.105, rail_mat, segments=min(seg, 48), sides=6, z=z + 0.27 + rail_h)
    ellipse_ring(name + "_midrail", (cx, cy, 0), rxr, ryr, 0.060, rail_mat, segments=seg, sides=6, z=z + 0.27 + rail_h * 0.52)
    ellipse_ring(name + "_rope", (cx, cy, 0), rx_out - 0.30, ry_out - 0.30, 0.115, deck_mat, segments=seg, sides=6, z=z - 0.31)
    for b in range(n):
        a = TAU * b / n
        x, y = cx + math.cos(a) * rxr, cy + math.sin(a) * ryr
        if post_every and b % post_every == 0:
            B.lathe(f"{name}_post{b}", [(0.16, 0), (0.16, 0.3), (0.11, 0.45), (0.12, rail_h + 0.2), (0.18, rail_h + 0.36), (0.0, rail_h + 0.5)],
                    8, rail_mat, center=(x, y, z + 0.25), smooth=True)
            bead(f"{name}_postbead{b}", (x, y, z + 0.25 + rail_h + 0.56), 0.19, baluster_mat, seg=10, rings=6)
        else:
            turned_baluster(f"{name}_bal{b}", x, y, z + 0.25, z + 0.25 + rail_h, baluster_mat, r=0.085, sides=6)


def spiral_stair(name, r_fn, z0, z1, steps, phase, width, mats, tread_mat, rail_mat, bal_mat,
                 turns=1.0, inner_drop=0.0, rail_h=1.05, center=(0, 0), thick=0.16, outer_shift=0.85):
    """Exterior helical stair hugging an axisymmetric tower. r_fn(z) is the wall radius."""
    cx, cy = center
    for i in range(steps):
        t = i / (steps - 1)
        z = z0 + (z1 - z0) * t
        a = phase + TAU * turns * t
        rw = r_fn(z)
        r_mid = rw + 0.10 + width * 0.5
        cx_t = cx + math.cos(a) * r_mid
        cy_t = cy + math.sin(a) * r_mid
        B.box(f"{name}_tread{i}", (cx_t, cy_t, z), (width, 0.62, thick), tread_mat, rot=(0, 0, a), bevel=0.035, segments=1)
        # chocolate stringer bracket reaching back into the wall
        if i % 2 == 0:
            B.beam(f"{name}_bracket{i}", (cx + math.cos(a) * (rw - 0.05), cy + math.sin(a) * (rw - 0.05), z - 0.38 - inner_drop * 0.2),
                   (cx + math.cos(a) * (r_mid + width * 0.28), cy + math.sin(a) * (r_mid + width * 0.28), z - 0.16),
                   0.16, 0.20, mats["choco"], up=(0, 0, 1), bevel=0.03)
        # outer baluster + rail post
        if i % 3 == 0:
            r_out = rw + 0.10 + width + outer_shift * 0.35
            px, py = cx + math.cos(a) * (rw + 0.10 + width + 0.28), cy + math.sin(a) * (rw + 0.10 + width + 0.28)
            B.tube(f"{name}_post{i}", [(px, py, z + 0.08), (px, py, z + thick + rail_h)], [0.075, 0.065], 7, bal_mat, smooth=True)
            bead(f"{name}_postbead{i}", (px, py, z + thick + rail_h + 0.08), 0.105, rail_mat, seg=8, rings=5)
    # helical handrail following the outer edge
    pts = []
    npt = max(24, steps * 2)
    for k in range(npt):
        t = k / (npt - 1)
        z = z0 + (z1 - z0) * t
        a = phase + TAU * turns * t
        rr = r_fn(z) + 0.10 + width + 0.28
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + thick + rail_h))
    B.tube(name + "_handrail", pts, 0.085, 8, rail_mat, smooth=True)
    pts2 = []
    for k in range(npt):
        t = k / (npt - 1)
        z = z0 + (z1 - z0) * t
        a = phase + TAU * turns * t
        rr = r_fn(z) + 0.10 + width * 0.5
        pts2.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z - 0.11))
    B.tube(name + "_stringer", pts2, 0.13, 7, mats["choco"], smooth=True)


def column(name, cx, cy, z0, z1, r, mat, cap_mat=None, base_mat=None, flutes=10, seg=16,
           twist=0.0, radial_amp=0.05, smooth=True):
    """Turned entasis column with base and capital."""
    h = z1 - z0
    prof = []
    n = 10
    for i in range(n + 1):
        t = i / n
        rr = r * (0.87 + 0.13 * math.sin(PI * (0.12 + 0.72 * t)) - 0.10 * t ** 2)
        prof.append((rr, z0 + h * t))
    col = B.lathe(name, prof, seg, mat, center=(cx, cy, 0), smooth=smooth,
                  radial_fn=lambda a, j, zz: 1.0 + radial_amp * math.cos(flutes * a + twist * zz))
    cap_mat = cap_mat or mat
    base_mat = base_mat or cap_mat
    B.lathe(name + "_base", [(r * 1.42, z0 - 0.16), (r * 1.42, z0 + 0.10), (r * 1.25, z0 + 0.22), (r * 1.28, z0 + 0.38), (r * 1.05, z0 + 0.52), (r * 0.90, z0 + 0.62)],
            20, base_mat, center=(cx, cy, 0), smooth=True)
    B.lathe(name + "_cap", [(r * 0.90, z1 - 0.55), (r * 1.08, z1 - 0.45), (r * 1.28, z1 - 0.30), (r * 1.28, z1 - 0.12), (r * 1.60, z1 - 0.02), (r * 1.68, z1 + 0.14), (r * 1.45, z1 + 0.22), (0.0, z1 + 0.22)],
            20, cap_mat, center=(cx, cy, 0), smooth=True)
    return col


def gear_wheel(name, center, angle, r_out, teeth, thick, mat, hub_mat=None, spokes=5,
               tooth_depth=0.18, rim_w=0.32, hub_r=0.30):
    """Toothed clock gear standing in the vertical plane facing angle."""
    cx, cy, cz = center
    hub_mat = hub_mat or mat
    N = Vector((math.cos(angle), math.sin(angle), 0.0))
    U = Vector((-math.sin(angle), math.cos(angle), 0.0))
    V = Vector((0, 0, 1))
    O = Vector((cx, cy, cz))
    r_in = r_out - rim_w
    frame_ring(name + "_rim", O, U, V, N, circle_pts(r_out, r_out), circle_pts(r_in, r_in), thick, mat, bevel=0.03)
    for k in range(teeth):
        a = TAU * k / teeth
        rad = Vector((math.cos(a), math.sin(a), 0.0))
        # tooth box in gear local frame
        c = O + U * (math.cos(a) * (r_out + tooth_depth * 0.32)) + V * (math.sin(a) * (r_out + tooth_depth * 0.32))
        B.box(f"{name}_tooth{k}", tuple(c), (tooth_depth, thick * 0.92, TAU * r_out / teeth * 0.56), mat,
              rot=(0, 0, angle), bevel=0.025)
    for k in range(spokes):
        a = PI * 2 * k / spokes + 0.2
        p1 = O + U * (math.cos(a) * hub_r * 0.6) + V * (math.sin(a) * hub_r * 0.6) + N * (thick * 0.5)
        p2 = O + U * (math.cos(a) * r_in * 0.98) + V * (math.sin(a) * r_in * 0.98) + N * (thick * 0.5)
        B.beam(f"{name}_spoke{k}", p1, p2, 0.22, thick * 0.68, mat, up=N, bevel=0.035)
    B.extrude_poly(name + "_hub", circle_pts(hub_r, hub_r, 0.0, 14), thick * 1.5, hub_mat, origin=O + N * thick, U=U, V=V, N=N, bevel=0.04)
    B.extrude_poly(name + "_axle", circle_pts(hub_r * 0.38, hub_r * 0.38, 0.0, 10), thick * 2.4, mat, origin=O + N * thick, U=U, V=V, N=N, bevel=0.03)


def diamond_hand(name, center, angle, points_deg, length, width, thick, mat, tail=0.24, n_pts=12):
    """Clock hand lying in the vertical dial plane facing angle; points_deg is
    clockwise from 12."""
    cx, cy, cz = center
    N = Vector((math.cos(angle), math.sin(angle), 0.0))
    phi = math.radians(points_deg)
    U = Vector((math.sin(phi) * math.cos(angle + PI / 2) * -1.0, 0, 0))
    # right vector on the dial facing N (viewer right)
    R = Vector((-math.sin(angle), math.cos(angle), 0.0))    # = -Uworld from opening
    Z = Vector((0, 0, 1))
    dirv = (R * -1.0) * math.sin(phi) + Z * math.cos(phi)   # clockwise from 12 as seen by viewer
    # viewer right for a plane facing N is (-sin(a), cos(a)); clockwise from 12 goes toward viewer right
    dirv = R * math.sin(phi) + Z * math.cos(phi)
    side = R * math.cos(phi) - Z * math.sin(phi)
    O = Vector((cx, cy, cz)) + N * 0.06
    pts = [(0.0, -width * 0.36), (length * 0.20, -width * 0.52), (length * 0.72, -width * 0.32), (length, 0.0),
           (length * 0.72, width * 0.32), (length * 0.20, width * 0.52), (0.0, width * 0.36), (-tail * length, 0.0)]
    return B.extrude_poly(name, pts, thick, mat, origin=O, U=dirv, V=side, N=N, bevel=0.035)


# ---------------------------------------------------------------------------
# Finishing: stats, editable .blend, GLB export, hero render
# ---------------------------------------------------------------------------
def finish_and_render(name, views, render_kwargs=None):
    stats = B.asset_stats()
    print("SOURCE_STATS " + json.dumps(stats), flush=True)
    B.save_source(name)
    exp, glb = B.export_glb(name)
    exp["source_stats"] = stats
    exp["tri_budget_ok"] = 35000 <= exp["triangles"] <= 95000
    exp["mat_budget_ok"] = len(exp["materials"]) <= 20
    exp["glb_budget_ok"] = exp["glb_bytes"] <= 9 * 1024 * 1024
    (B.SOURCES / f"{name}_stats.json").write_text(json.dumps(exp, indent=2), encoding="utf-8")
    print("EXPORT_STATS " + json.dumps(exp), flush=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    kw = dict(ground_color=(0.30, 0.19, 0.23), sun_color=(1.0, 0.84, 0.68), sun_energy=3.3,
              sky=(0.48, 0.38, 0.58), exposure=0.15, ground_z=-0.04)
    if render_kwargs:
        kw.update(render_kwargs)
    B.stage_and_render(name, views, **kw)
    return exp
