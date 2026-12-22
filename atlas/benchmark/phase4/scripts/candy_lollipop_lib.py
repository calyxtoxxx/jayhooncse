"""Shared authored-construction helpers for the Phase 4 lollipop avenue trees.

Owned by the Candy avenue-tree repair team.  Only writes Phase4_CandyLollipop*
sources / stats / GLBs in the phase4 folders and the benchmark export folder.
"""
from __future__ import annotations

import json
import math
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P4 = HERE.parent
BENCH = P4.parent
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
import atlas_bench as B

PI, TAU = math.pi, math.tau
ZUP = Vector((0, 0, 1))
P4_TEX = "phase4/textures/phase4_candy_lollipop"


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def pbr_lite(name, stem, rough=0.7, uv_tile=1.0, folder="phase2_candy_variants"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    path = B.TEX / folder / f"{stem}_basecolor.png"
    if not path.exists():
        raise FileNotFoundError(path)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = B._image(path)
    tex.location = (-620, 260)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


def hx(h):
    return B.hexrgb(h)


def flat(name, color, rough=0.25, metal=0.0, coat=0.5, coat_rough=0.10,
         double_sided=False, emit=None, emit_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emit is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    mat.use_backface_culling = not double_sided
    B.MATS[name] = mat
    B.UV_SCALE[name] = 1.0
    return mat


def palette(prefix, lite_specs, flat_specs):
    """lite_specs {key: (stem, rough, uv_tile)}; flat_specs {key: kwargs dict}."""
    M = {}
    for key, spec in lite_specs.items():
        M[key] = pbr_lite(f"{prefix}_{key}", spec[0], rough=spec[1], uv_tile=spec[2] if len(spec) > 2 else 1.0)
    for key, kw in flat_specs.items():
        kw = dict(kw)
        col = kw.pop("color")
        M[key] = flat(f"{prefix}_{key}", hx(col) if isinstance(col, str) else col, **kw)
    return M


# ---------------------------------------------------------------------------
# Curves / frames
# ---------------------------------------------------------------------------
def catmull(ctrl, n):
    """Uniform Catmull-Rom through control points, n+1 samples."""
    P = [Vector(p) for p in ctrl]
    ext = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    segs = len(P) - 1
    for i in range(n + 1):
        u = i / n * segs
        k = min(int(u), segs - 1)
        f = u - k
        p0, p1, p2, p3 = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f +
                          (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f))
    return out


def frames(pts):
    """Parallel-transport frames (tangent, normal, binormal) along a polyline."""
    P = [Vector(p) for p in pts]
    n = len(P)
    T = []
    for i in range(n):
        if i == 0:
            t = P[1] - P[0]
        elif i == n - 1:
            t = P[-1] - P[-2]
        else:
            t = P[i + 1] - P[i - 1]
        T.append(t.normalized())
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.92 else Vector((1, 0, 0))
    N = (ref - T[0] * ref.dot(T[0])).normalized()
    F = []
    for i in range(n):
        if i > 0:
            N = N - T[i] * N.dot(T[i])
            if N.length < 1e-5:
                ref = Vector((1, 0, 0)) if abs(T[i].x) < 0.9 else Vector((0, 1, 0))
                N = ref - T[i] * ref.dot(T[i])
            N.normalize()
        F.append((T[i], N.copy(), T[i].cross(N).normalized()))
    return F


def linear_radii(r0, r1, n, flare=0.0, power=1.0, bulge=0.0):
    out = []
    for i in range(n + 1):
        t = i / n
        r = r1 + (r0 - r1) * (1 - t) ** power + flare * (1 - t) ** 5 + bulge * math.sin(PI * t)
        out.append(r)
    return out


# ---------------------------------------------------------------------------
# Organic sweeps
# ---------------------------------------------------------------------------
def organic_tube(name, pts, radii, sides, mat, ridges=5, ridge_amp=0.10,
                 phase=0.0, twist=0.9, oval=1.0, smooth=True, uv_tile=None,
                 taper_tip=False):
    """Swept tube with spiral radial ridging (gnarled bark / twisted candy)."""
    P = [Vector(p) for p in pts]
    n = len(P)
    if isinstance(radii, (int, float)):
        radii = [float(radii)] * n
    F = frames(P)
    verts, faces = [], []
    for i in range(n):
        t = i / (n - 1)
        T, Nn, Bn = F[i]
        for k in range(sides):
            a = TAU * k / sides
            rr = radii[i] * (1 + ridge_amp * math.cos(ridges * a + phase + twist * i) *
                             (0.65 + 0.35 * math.sin(1.7 * i + phase * 0.7)) +
                             0.035 * math.cos((ridges * 2 + 1) * a - 0.6 * twist * i + phase))
            verts.append(tuple(P[i] + Nn * (math.cos(a) * rr) + Bn * (math.sin(a) * rr * oval)))
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
    # rounded caps
    cA = len(verts)
    verts.append(tuple(P[0] - F[0][0] * radii[0] * 0.45))
    cB = len(verts)
    if taper_tip:
        verts.append(tuple(P[-1] + F[-1][0] * radii[-1] * 1.2))
    else:
        verts.append(tuple(P[-1] + F[-1][0] * radii[-1] * 0.45))
    for k in range(sides):
        k2 = (k + 1) % sides
        faces.append(((n - 1) * sides + k, (n - 1) * sides + k2, cB))
        faces.append((k2, k, cA))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, uv_tile=uv_tile)


def surface_radii(pts, radii, F, t, ridges=0, ridge_amp=0.0, twist=0.0, phase=0.0):
    """Radius of the ridged trunk surface at param t for angle lookup."""
    n = len(pts) - 1
    x = max(0.0, min(1.0, t)) * n
    i = min(int(x), n - 1)
    f = x - i
    return radii[i] * (1 - f) + radii[i + 1] * f


def helix_ribbon(name, pts, radii, mat, starts=4, turns=3.0, width=0.075, phase=0.0,
                 sides=6, sink=1.10, twist_wobble=0.0, taper=0.35, smooth=True):
    """Raised candy-cane / toffee piping wound around a trunk polyline."""
    P = [Vector(p) for p in pts]
    n = len(P)
    F = frames(P)
    for s in range(starts):
        sp, sr = [], []
        for i in range(n):
            t = i / (n - 1)
            a = phase + TAU * s / starts + TAU * turns * t + twist_wobble * math.sin(TAU * 1.3 * t + s)
            T, Nn, Bn = F[i]
            rr = radii[i] * sink
            sp.append(tuple(P[i] + Nn * (math.cos(a) * rr) + Bn * (math.sin(a) * rr)))
            w = width * (1 - taper * t) if not isinstance(width, (list, tuple)) else width[min(i, len(width) - 1)]
            sr.append(w)
        B.tube(f"{name}_h{s}", sp, sr, sides, mat, smooth=smooth)


# ---------------------------------------------------------------------------
# Oriented primitives
# ---------------------------------------------------------------------------
def plane_frame(N, roll=0.0):
    N = Vector(N).normalized()
    ref = ZUP if abs(N.z) < 0.9 else Vector((0, 1, 0))
    U = ref.cross(N).normalized()
    if U.length < 1e-4:
        U = Vector((1, 0, 0))
    V = N.cross(U).normalized()
    c, s = math.cos(roll), math.sin(roll)
    return N, U * c + V * s, V * c - U * s


def torus_at(name, C, N, R, r, mat, segs=32, sides=8, roll=0.0, U=None, V=None):
    N, U0, V0 = plane_frame(N, roll)
    if U is not None:
        U, V = Vector(U), Vector(V)
    else:
        U, V = U0, V0
    C = Vector(C)
    verts, faces = [], []
    for i in range(segs):
        a = TAU * i / segs
        rad = U * math.cos(a) + V * math.sin(a)
        for j in range(sides):
            b = TAU * j / sides
            verts.append(tuple(C + rad * (R + r * math.cos(b)) + N * (r * math.sin(b))))
    for i in range(segs):
        i2 = (i + 1) % segs
        for j in range(sides):
            j2 = (j + 1) % sides
            faces.append((i * sides + j, i2 * sides + j, i2 * sides + j2, i * sides + j2))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


def ellipsoid(name, C, U, V, N, scale, mat, segments=10, rings=6, smooth=True):
    """Oriented UV ellipsoid: radii along U, V, N."""
    C, U, V, N = Vector(C), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    su, sv, sn = scale
    verts = [tuple(C + N * sn)]
    for j in range(1, rings):
        ph = PI * j / rings
        for k in range(segments):
            th = TAU * k / segments
            verts.append(tuple(C + U * (su * math.sin(ph) * math.cos(th)) + V * (sv * math.sin(ph) * math.sin(th)) + N * (sn * math.cos(ph))))
    bot = len(verts)
    verts.append(tuple(C - N * sn))
    faces = []
    for k in range(segments):
        faces.append((0, 1 + k, 1 + (k + 1) % segments))
    for j in range(rings - 2):
        a = 1 + j * segments
        b = a + segments
        for k in range(segments):
            k2 = (k + 1) % segments
            faces.append((a + k, b + k, b + k2, a + k2))
    a = 1 + (rings - 2) * segments
    for k in range(segments):
        faces.append((a + k, bot, a + (k + 1) % segments))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def sphere_at(name, C, r, mat, segments=10, rings=6, scale=None):
    sc = scale or (r, r, r)
    return ellipsoid(name, C, (1, 0, 0), (0, 1, 0), (0, 0, 1), sc, mat, segments=segments, rings=rings)


def gumdrop(name, pos, r, mat, hscale=1.25, segs=12):
    x, y, z = pos
    prof = [(0.0, 0.0), (r * 0.80, 0.0), (r * 0.98, r * 0.20), (r * 1.02, r * 0.48), (r * 0.92, r * 0.86),
            (r * 0.68, r * 1.22), (r * 0.34, r * 1.52), (0.0, r * 1.68 * hscale)]
    return B.lathe(name, prof, segs, mat, center=(x, y, z), smooth=True)


# ---------------------------------------------------------------------------
# Hand-pulled swirled lollipop discs
# ---------------------------------------------------------------------------
def swirl_disc(name, center, normal, R, thick, base, stripe, rim, boss=None,
               arms=3, winding=1.05, segs=32, roll=0.0, front=True, back=True,
               relief=1.0, rim_scale=0.30, beads=0, bead_mat=None):
    """Lens-profiled candy disc with a thick rounded rim torus and raised
    multi-arm spiral ridges on both faces.  Local axis = normal."""
    C = Vector(center)
    N, U, V = plane_frame(normal, roll)
    Rb = R * 0.945

    def half(zrho):
        return thick * 0.5 * (0.80 * math.sqrt(max(0.0, 1 - zrho * zrho)) + 0.20 * (1 - zrho ** 10))

    rings = [0.10, 0.21, 0.33, 0.45, 0.57, 0.68, 0.78, 0.86, 0.92, 0.97, 1.0]
    # --- lens body (front + back skins sharing the rim edge) ---
    verts, faces = [], []
    for sgn in (1, -1):
        base_i = len(verts)
        verts.append(tuple(C + N * sgn * half(0.0)))
        for rho in rings:
            for k in range(segs):
                a = TAU * k / segs
                # shallow radial fluting baked into the candy glass
                fl = 0.014 * R * relief * math.cos(arms * a + roll - winding * TAU * rho) * rho * (1 - rho)
                p = C + (U * math.cos(a) + V * math.sin(a)) * (Rb * rho) + N * sgn * (half(rho) + fl)
                verts.append(tuple(p))
        for k in range(segs):
            k2 = (k + 1) % segs
            a, b = base_i + 1 + k, base_i + 1 + k2
            faces.append((base_i, a, b) if sgn > 0 else (base_i, b, a))
        for j in range(len(rings) - 1):
            a0 = base_i + 1 + j * segs
            b0 = a0 + segs
            for k in range(segs):
                k2 = (k + 1) % segs
                q = (a0 + k, b0 + k, b0 + k2, a0 + k2)
                faces.append(q if sgn > 0 else tuple(reversed(q)))
    # weld the two rim loops by index (front loop end == back loop end)
    nf = 1 + len(rings) * segs
    f_rim = 1 + (len(rings) - 1) * segs
    b_rim = nf + 1 + (len(rings) - 1) * segs
    for k in range(segs):
        k2 = (k + 1) % segs
        faces.append((f_rim + k, b_rim + k, b_rim + k2, f_rim + k2))
    obj = B.mesh_obj(name + "_lens", verts, faces, base, smooth=True)

    # --- thick rolled rim torus ---
    rmin = max(thick * rim_scale, R * 0.042)
    torus_at(name + "_rim", C, N, R * 0.955, rmin, rim, segs=max(28, segs), sides=8, U=U, V=V)

    # --- raised hand-pulled spiral ribbons on each face ---
    rr = R * 0.083 * relief
    sides = 6
    for sgn, enabled, ph in ((1, front, 0.0), (-1, back, 0.35)):
        if not enabled:
            continue
        for k in range(arms):
            sp, sr = [], []
            steps = 24
            for i in range(steps + 1):
                s = i / steps
                rho = 0.045 + 0.925 * s
                ang = roll + TAU * k / arms + ph + winding * TAU * s
                wprof = (0.34 + 0.66 * min(1.0, s * 5.5)) * (0.72 + 0.28 * math.sin(PI * min(1.0, 0.08 + 0.9 * s)))
                h = half(rho)
                p = C + (U * math.cos(ang) + V * math.sin(ang)) * (Rb * rho) + N * sgn * (h + rr * wprof * 0.42)
                sp.append(tuple(p))
                sr.append(rr * wprof)
            B.tube(f"{name}_rib{sgn}_{k}", sp, sr, sides, stripe, smooth=True)

    # --- centre boss ---
    if boss is not None:
        br = R * 0.135
        sphere_at(name + "_boss", C + N * (half(0.0) + br * 0.45), br, boss, segments=12, rings=7, scale=(br, br, br * 0.9))
    # --- dotted sugar pearls around the rim ---
    if beads and bead_mat is not None:
        for k in range(beads):
            a = TAU * k / beads + roll
            p = C + (U * math.cos(a) + V * math.sin(a)) * (R * 0.995) + N * (rmin * 0.55)
            sphere_at(f"{name}_bead{k}", p, R * 0.036, bead_mat, segments=8, rings=5)
    return obj


# ---------------------------------------------------------------------------
# Ribbons, leaves, fans, blossoms, wrapped candies
# ---------------------------------------------------------------------------
def _assemble_blade(name, verts, faces, steps, mat, smooth=True):
    # per ring 6 verts: left top, right top, left bottom, right bottom, spine top, spine bottom
    for i in range(steps):
        a, b = i * 6, (i + 1) * 6
        # top: left-top, spine-top, right-top (indices within ring 0,4,1)
        faces.append((a + 0, b + 0, b + 4, a + 4))
        faces.append((a + 4, b + 4, b + 1, a + 1))
        # bottom: left-bottom(2), spine-bottom(3), right-bottom(5)
        faces.append((a + 2, b + 2, b + 3, a + 3))
        faces.append((a + 3, b + 3, b + 5, a + 5))
        # outer edges
        faces.append((a + 0, b + 0, b + 2, a + 2))
        faces.append((a + 1, b + 1, b + 5, a + 5))
    # end caps
    faces.append((0, 4, 1, 3, 5, 2))
    e = steps * 6
    faces.append((e + 0, e + 2, e + 5, e + 3, e + 1, e + 4))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def blade(name, base, length, width, mat, direction=(0, 0, 1), side=(1, 0, 0),
          bend=(0, 0, 0), wave=0.10, twist=0.0, steps=7, thick=0.045, smooth=True):
    """Curved thick ribbon blade. Vertex layout per ring:
    0 L-top, 1 R-top, 2 L-bottom, 3 R-bottom, 4 spine-top, 5 spine-bottom."""
    base = Vector(base)
    D = Vector(direction).normalized()
    S = Vector(side)
    S = S - D * S.dot(D)
    if S.length < 1e-5:
        S = D.cross(Vector((0, 1, 0)))
    S.normalize()
    Bv = D.cross(S).normalized()
    bend = Vector(bend)
    verts = []
    for i in range(steps + 1):
        t = i / steps
        prof = math.sin(PI * (0.05 + 0.90 * t)) ** 0.72
        w = width * prof
        c = base + D * (length * t) + bend * (t * t) + Bv * (wave * width * math.sin(TAU * 1.15 * t + 0.4) * t)
        ss = S * math.cos(twist * t) + Bv * math.sin(twist * t)
        nn = Bv * math.cos(twist * t) - S * math.sin(twist * t)
        th = thick * (0.45 + 0.55 * prof)
        verts += [tuple(c - ss * w), tuple(c + ss * w), tuple(c - ss * w * 0.86 - nn * th),
                  tuple(c + ss * w * 0.86 - nn * th), tuple(c + nn * th * 1.25), tuple(c - nn * th * 0.75)]
    return _assemble_blade(name, verts, [], steps, mat, smooth)


def ribbon_fan(name, base, toward, length, mats, blades=6, spread=1.15, width=0.16,
               thick=0.05, bend=(0, 0, 0), wave=0.12, steps=6, twist_alt=0.35):
    """Fan of leaf-like ribbon blades radiating from a stem node."""
    base = Vector(base)
    D = Vector(toward).normalized()
    ref = Vector((0, 0, 1)) if abs(D.z) < 0.9 else Vector((1, 0, 0))
    S = ref.cross(D).normalized()
    U = D.cross(S).normalized()
    for k in range(blades):
        f = (k / (blades - 1) - 0.5) * 2.0 if blades > 1 else 0.0
        ang = f * spread * 0.5
        dirn = D * math.cos(ang) + S * math.sin(ang)
        side = -D * math.sin(ang) + S * math.cos(ang)
        ln = length * (0.72 + 0.28 * math.cos(f * 1.45))
        blade(f"{name}_b{k}", base + S * (f * 0.05 * length), ln, width * (0.85 + 0.2 * math.cos(f)), mats[k % len(mats)],
              direction=dirn, side=side, bend=Vector(bend) * (1 - 0.25 * abs(f)), wave=wave * (1 if k % 2 else -1),
              twist=twist_alt * (1 if k % 2 else -1), steps=steps, thick=thick)


def flower(name, C, N, R, petal_mats, center_mat, petals=6, layers=2, roll=0.0, stretch=1.18):
    """Layered candy blossom: tilted petal ellipsoids around a sugar pearl."""
    C = Vector(C)
    Nn, U, V = plane_frame(N, roll)
    for layer in range(layers):
        npet = petals if layer == 0 else max(4, petals - 1)
        for k in range(npet):
            a = TAU * k / npet + layer * (PI / npet) + roll
            radial = U * math.cos(a) + V * math.sin(a)
            tang = -U * math.sin(a) + V * math.cos(a)
            rr = R * (0.60 - 0.20 * layer)
            p = C + radial * (rr * 0.60) + Nn * (layer * R * 0.16 - R * 0.05)
            tilt = 0.42 - 0.25 * layer
            axis = radial * math.cos(tilt) + Nn * math.sin(tilt)
            thick = Nn * math.cos(tilt) - radial * math.sin(tilt)
            mat = petal_mats[(k + layer) % len(petal_mats)]
            ellipsoid(f"{name}_p{layer}_{k}", p, tang, axis, thick,
                      (R * 0.36 * (1 - 0.14 * layer), R * 0.62 * stretch * (1 - 0.18 * layer), R * 0.13),
                      mat, segments=8, rings=5)
    sphere_at(name + "_pearl", C + Nn * R * 0.21, R * 0.20, center_mat, segments=10, rings=6)


def wrapped_candy(name, C, axis, length, rad, body_mat, wrap_mat, cinch_mat=None, segs=10):
    """Hard candy drop with ruffled twisted wrapper ends."""
    C = Vector(C)
    N = Vector(axis).normalized()
    ref = ZUP if abs(N.z) < 0.9 else Vector((0, 1, 0))
    U = ref.cross(N).normalized()
    V = N.cross(U).normalized()
    ellipsoid(name + "_body", C, U, V, N, (rad, rad, length * 0.30), body_mat, segments=segs, rings=7)
    for sgn in (-1, 1):
        verts, faces = [], []
        prof = [(0.0, length * 0.25, 0.62), (0.0, length * 0.34, 0.48), (0.0, length * 0.44, 0.80), (0.0, length * 0.52, 0.98)]
        rows = 4
        for j, (_, x, rr) in enumerate(prof):
            for k in range(segs):
                a = TAU * k / segs + 0.2 * sgn
                ruffle = 1 + (0.16 + 0.10 * j) * math.cos(3 * a + 1.2 * j + sgn) + 0.05 * math.cos(5 * a)
                verts.append(tuple(C + N * (sgn * x) + U * (math.cos(a) * rad * rr * ruffle) + V * (math.sin(a) * rad * rr * ruffle * 0.74)))
        for j in range(rows - 1):
            for k in range(segs):
                k2 = (k + 1) % segs
                q = (j * segs + k, j * segs + k2, (j + 1) * segs + k2, (j + 1) * segs + k)
                faces.append(q if sgn > 0 else tuple(reversed(q)))
        c0, c1 = len(verts), len(verts) + 1
        verts.append(tuple(C + N * sgn * length * 0.21))
        verts.append(tuple(C + N * sgn * length * 0.535))
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((c0, k2, k) if sgn > 0 else (c0, k, k2))
            faces.append(((rows - 1) * segs + k, (rows - 1) * segs + k2, c1) if sgn > 0 else ((rows - 1) * segs + k2, (rows - 1) * segs + k, c1))
        B.mesh_obj(f"{name}_wrap{sgn}", verts, faces, wrap_mat, smooth=True)
        torus_at(f"{name}_cinch{sgn}", C + N * (sgn * length * 0.265), N, rad * 0.64, rad * 0.085, cinch_mat or wrap_mat, segs=12, sides=6, U=U, V=V)


def dangle(name, start, drop, sway, pearl_r, thread_mat, pearl_mats, beads=1, segs=6):
    """Sugar thread with a terminal pearl and optional smaller beads."""
    S = Vector(start)
    pts = []
    for k in range(8):
        t = k / 7
        pts.append(tuple(S + Vector((sway[0] * math.sin(2.2 * t + 0.4) * t, sway[1] * math.sin(1.7 * t) * t, -drop * t))))
    B.tube(name + "_thread", pts, 0.022, segs, thread_mat, smooth=True)
    end = Vector(pts[-1])
    sphere_at(name + "_drop", end - Vector((0, 0, pearl_r * 0.8)), pearl_r, pearl_mats[0], segments=12, rings=7)
    torus_at(name + "_cap", end + Vector((0, 0, pearl_r * 0.02)), (0, 0, 1), pearl_r * 0.55, pearl_r * 0.16, pearl_mats[-1], segs=14, sides=6)
    for b in range(beads - 1):
        t = 0.45 + 0.22 * b
        p = Vector(pts[int(round(t * 7))])
        sphere_at(f"{name}_mid{b}", p, pearl_r * 0.55, pearl_mats[(b + 1) % len(pearl_mats)], segments=10, rings=6)


# ---------------------------------------------------------------------------
# Finalisation: phase4-local sources / renders, benchmark GLBs
# ---------------------------------------------------------------------------
def finalize(NAME, views, ground_color=(0.25, 0.31, 0.19), sun_color=(1.0, 0.86, 0.72),
             sky=(0.48, 0.60, 0.78), sun_energy=3.3, exposure=0.11, ground_z=-0.04,
             samples=24, target_tris=None, render=True):
    B.SOURCES = P4 / "sources"
    B.RENDERS = P4 / "renders"
    B.SOURCES.mkdir(parents=True, exist_ok=True)
    B.RENDERS.mkdir(parents=True, exist_ok=True)
    stats = B.asset_stats()
    if target_tris and stats["triangles"] > target_tris:
        B._join_by_material(NAME)
        ratio = max(0.05, target_tris / float(stats["triangles"]))
        for o in list(bpy.context.scene.objects):
            if o.type != "MESH":
                continue
            bpy.context.view_layer.objects.active = o
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            mod = o.modifiers.new("atlas_budget", "DECIMATE")
            mod.decimate_type = "COLLAPSE"
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier=mod.name)
        print("DECIMATED", stats["triangles"], "->", round(stats["triangles"] * ratio), flush=True)
        stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    by_mat = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data:
            mn = o.data.materials[0].name if o.data.materials and o.data.materials[0] else "none"
            o.data.calc_loop_triangles()
            by_mat[mn] = by_mat.get(mn, 0) + len(o.data.loop_triangles)
    print("TRIS BY MATERIAL", json.dumps(sorted(by_mat.items(), key=lambda kv: -kv[1]), indent=0), flush=True)
    src = B.save_source(NAME)
    print("SAVED", src, flush=True)
    export_stats, glb_path = B.export_glb(NAME)
    export_stats["source_stats"] = stats
    B.write_stats(NAME, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    if not render or os.environ.get("CR_SKIP_RENDER"):
        print("rendering skipped", flush=True)
        return stats, export_stats
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    for v in views:
        v.setdefault("samples", samples)
    B.stage_and_render(NAME, views, ground_color=ground_color, sun_color=sun_color, sky=sky,
                       sun_energy=sun_energy, exposure=exposure, ground_z=ground_z)
    return stats, export_stats
