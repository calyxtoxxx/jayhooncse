"""Shared, non-invasive modelling helpers for the Phase 2 ice architecture set.

Only builds on the public helpers in atlas/benchmark/atlas_bench.py.  All
dimensions are metres in Blender space (X right, +Y front, Z up).
"""
from __future__ import annotations

import json
import math
import os
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))

import bpy
from mathutils import Vector
import atlas_bench as B

PHASE2 = HERE.parent
PHASE_SOURCES = PHASE2 / "sources"
PHASE_RENDERS = PHASE2 / "renders"
PHASE_TEX_ARCH = BENCH / "textures" / "phase2_ice_arch"
for _p in (PHASE_SOURCES, PHASE_RENDERS, PHASE_TEX_ARCH):
    _p.mkdir(parents=True, exist_ok=True)

PI, TAU = math.pi, math.tau


# ---------------------------------------------------------------------------
# Small ornaments shared by the palace, bridge and pavilion
# ---------------------------------------------------------------------------
def icicle(name, top, length, radius, lean=(0.0, 0.0), mat=None, sides=6, seed=0):
    rr = random.Random(seed)
    top = Vector(top)
    down = Vector((0.0, 0.0, -1.0))
    lv = Vector((lean[0], lean[1], 0.0))
    pts = [
        top,
        top + down * length * 0.28 + lv * 0.30,
        top + down * length * 0.66 + lv * 0.72,
        top + down * length * 0.88 + lv + Vector((rr.uniform(-0.035, 0.035), rr.uniform(-0.035, 0.035), 0)),
        top + down * length + lv + Vector((rr.uniform(-0.055, 0.055), rr.uniform(-0.055, 0.055), 0)),
    ]
    radii = [radius, radius * 0.94, radius * 0.55, radius * 0.22, 0.006]
    return B.tube(name, pts, radii, sides, mat, smooth=False, twist=rr.uniform(-0.28, 0.28))


def snow_drift(name, center, radii, seed, mat, amount=0.20, subdiv=1, cut=0.42, freq=1.15, smooth=True):
    """Wind-flattened snow pillow; `cut` is the fraction removed below centre."""
    return B.ico_blob(name, center, radii, seed, mat, subdiv=subdiv, amount=amount,
                      smooth=smooth, flat_bottom=-radii[2] * cut, freq=freq)


# ---------------------------------------------------------------------------
# Pointed-arch geometry in a local (U,V) plane
# ---------------------------------------------------------------------------
def pointed_arch(half, rise):
    """Two-circle pointed arch.  Returns (centre_x, radius, apex_angle)."""
    c = (half * half - rise * rise) / (2.0 * half)
    R = half - c
    a1 = math.atan2(rise, -c)
    return c, R, a1


def arch_x_at(z, half, spring, rise):
    """Half-width of the open arch at world height z."""
    if z <= spring:
        return half
    if z >= spring + rise:
        return 0.0
    c, R, _ = pointed_arch(half, rise)
    dz = z - spring
    return max(0.0, c + math.sqrt(max(0.0, R * R - dz * dz)))


def arch_outline(half, spring, rise, n=8):
    """CCW closed polygon of a pointed arch opening, base at v=0."""
    c, R, a1 = pointed_arch(half, rise)
    pts = [(-half, 0.0), (half, 0.0)]
    for k in range(n + 1):
        a = a1 * k / n
        pts.append((c + R * math.cos(a), spring + R * math.sin(a)))
    for k in range(n - 1, -1, -1):
        a = a1 * k / n
        pts.append((-(c + R * math.cos(a)), spring + R * math.sin(a)))
    return pts


def arch_wedge_ring(label, origin, U, V, N, half, spring, rise, add_in, add_out, n, depth,
                    mats, bevel=0.035, segments=1, rng=None, start=0.0, end=1.0):
    """Individual bevelled voussoirs for both halves of a pointed arch."""
    O, U, V, N = Vector(origin), Vector(U), Vector(V), Vector(N).normalized()
    c, R, a1 = pointed_arch(half, rise)
    rng = rng or random.Random(1)
    mats = mats if isinstance(mats, (list, tuple)) else [mats]
    made = 0
    for side in (-1, 1):
        for k in range(n):
            aa = start * a1 + (end - start) * a1 * k / n + 0.0035
            ab = start * a1 + (end - start) * a1 * (k + 1) / n - 0.0035
            ri, ro = R + add_in, R + add_out
            poly = []
            for rr, a in ((ri, aa), (ri, ab), (ro, ab), (ro, aa)):
                u = side * (c + rr * math.cos(a))
                v = spring + rr * math.sin(a)
                poly.append((u, v))
            mat = mats[(k + (1 if side > 0 else 0) + rng.randrange(max(1, len(mats)))) % len(mats)]
            B.extrude_poly(f"{label}_{side}_{k}", poly, depth, mat, origin=tuple(O),
                           U=tuple(U), V=tuple(V), N=tuple(N), bevel=bevel, segments=segments)
            made += 1
    return made


# ---------------------------------------------------------------------------
# Ashlar course facing helpers (real staggered, bevelled blocks)
# ---------------------------------------------------------------------------
def _pick(mats, row, col, rng):
    if isinstance(mats, (str,)):
        return mats
    return mats[(row * 3 + col * 2 + rng.randrange(len(mats))) % len(mats)]


def courses_y(label, y_face, x_center, face_w, z0, z1, rows, target_w, thick, mats, dir_y,
              rng, intervals=None, bevel=0.04, segments=1, jitter=0.018, gap=0.026):
    """Staggered Y-facing ashlar.  `intervals(zlo,zhi)` gives local-X filled spans."""
    ch = (z1 - z0) / rows
    a_full, b_full = -face_w / 2.0, face_w / 2.0
    for row in range(rows):
        zlo, zhi = z0 + row * ch, z0 + (row + 1) * ch
        zc = (zlo + zhi) * 0.5
        spans = intervals(zlo, zhi) if intervals else [(a_full, b_full)]
        col = 0
        for (a, b) in spans:
            if b - a < 0.08:
                continue
            full = intervals is None
            n = max(1, int(round((b - a) / target_w)))
            w = (b - a) / n
            pos = a - (0.5 * w if (full and row % 2) else 0.0)
            while pos < b - 1e-4:
                aa, bb = max(a, pos), min(b, pos + w)
                if bb - aa > 0.09:
                    cw = max(0.07, bb - aa - gap)
                    cy = y_face - dir_y * thick * 0.5 + dir_y * rng.uniform(-jitter, jitter)
                    B.box(f"{label}_{row}_{col}", (x_center + (aa + bb) * 0.5, cy, zc),
                          (cw, thick, max(0.07, ch - gap)), _pick(mats, row, col, rng),
                          bevel=bevel, segments=segments,
                          rot=(rng.uniform(-0.007, 0.007), rng.uniform(-0.009, 0.009), rng.uniform(-0.009, 0.009)))
                pos += w
                col += 1


def courses_x(label, x_face, y_center, face_w, z0, z1, rows, target_w, thick, mats, dir_x,
              rng, intervals=None, bevel=0.04, segments=1, jitter=0.018, gap=0.026):
    """Staggered X-facing ashlar.  `intervals(zlo,zhi)` gives local-Y filled spans."""
    ch = (z1 - z0) / rows
    a_full, b_full = -face_w / 2.0, face_w / 2.0
    for row in range(rows):
        zlo, zhi = z0 + row * ch, z0 + (row + 1) * ch
        zc = (zlo + zhi) * 0.5
        spans = intervals(zlo, zhi) if intervals else [(a_full, b_full)]
        col = 0
        for (a, b) in spans:
            if b - a < 0.08:
                continue
            full = intervals is None
            n = max(1, int(round((b - a) / target_w)))
            w = (b - a) / n
            pos = a - (0.5 * w if (full and row % 2) else 0.0)
            while pos < b - 1e-4:
                aa, bb = max(a, pos), min(b, pos + w)
                if bb - aa > 0.09:
                    cw = max(0.07, bb - aa - gap)
                    cx = x_face - dir_x * thick * 0.5 + dir_x * rng.uniform(-jitter, jitter)
                    B.box(f"{label}_{row}_{col}", (cx, y_center + (aa + bb) * 0.5, zc),
                          (thick, cw, max(0.07, ch - gap)), _pick(mats, row, col, rng),
                          bevel=bevel, segments=segments,
                          rot=(rng.uniform(-0.009, 0.009), rng.uniform(-0.007, 0.007), rng.uniform(-0.009, 0.009)))
                pos += w
                col += 1


def gable_courses_y(label, y_face, x_center, base_z, half_w, height, rows, target_w, thick,
                    mats, dir_y, rng, bevel=0.04, segments=1, gap=0.026, outer_trim=0.10):
    """Triangular gable masonry in the XZ plane."""
    ch = height / rows
    for row in range(rows):
        zlo, zhi = base_z + row * ch, base_z + (row + 1) * ch
        zc = (zlo + zhi) * 0.5
        hw = max(0.14, half_w * (1.0 - (zhi - base_z) / height) - outer_trim)
        n = max(1, int(round(2.0 * hw / target_w)))
        w = 2.0 * hw / n
        for col in range(n):
            aa, bb = -hw + col * w, -hw + (col + 1) * w
            cw = max(0.07, bb - aa - gap)
            cy = y_face - dir_y * thick * 0.5 + dir_y * rng.uniform(-0.014, 0.014)
            B.box(f"{label}_{row}_{col}", (x_center + (aa + bb) * 0.5, cy, zc),
                  (cw, thick, max(0.07, ch - gap)), _pick(mats, row, col, rng),
                  bevel=bevel, segments=segments,
                  rot=(rng.uniform(-0.007, 0.007), rng.uniform(-0.007, 0.007), rng.uniform(-0.008, 0.008)))


# ---------------------------------------------------------------------------
# Runes
# ---------------------------------------------------------------------------
RUNE_PATTERNS = [
    [[(-0.36, -0.50), (0.0, -0.04), (0.36, -0.50), (0.0, 0.04), (-0.36, -0.50)], [(-0.32, 0.22), (0.32, 0.22)]],
    [[(-0.36, -0.48), (0.0, 0.0), (-0.36, 0.48)], [(0.0, 0.0), (0.36, 0.42)], [(0.36, 0.42), (0.18, 0.05)]],
    [[(-0.30, -0.50), (-0.30, 0.50), (0.34, 0.50)], [(-0.30, 0.04), (0.22, 0.04)], [(0.22, -0.50), (0.22, 0.08)]],
    [[(-0.36, -0.50), (0.36, -0.50), (-0.36, 0.50), (0.36, 0.50), (-0.36, -0.50)], [(0.0, -0.50), (0.0, 0.50)]],
    [[(0.0, -0.52), (0.0, 0.52)], [(-0.36, 0.25), (0.0, 0.0), (0.36, 0.25)], [(-0.30, -0.20), (0.0, 0.02), (0.30, -0.20)]],
    [[(-0.36, -0.46), (0.36, -0.46), (0.0, 0.50), (-0.36, -0.46)], [(0.0, -0.12), (0.0, 0.05)]],
    [[(-0.38, 0.46), (-0.10, 0.46), (-0.10, -0.04), (0.12, -0.04), (0.12, -0.48), (0.38, -0.48), (0.38, 0.24)]],
    [[(0.0, -0.50), (0.0, 0.50)], [(-0.36, 0.50), (0.0, 0.12), (0.36, 0.50)], [(-0.36, -0.50), (0.0, -0.12), (0.36, -0.50)]],
]


def rune_glyph_plane(name, center, U, V, N, h, mat, kind=0, line=0.055, thick=0.05,
                     out=0.0, bevel=0.008, align=1.0):
    """Angular carved/emissive glyph laid in the U,V plane facing N."""
    C, U, V, N = Vector(center), Vector(U), Vector(V), Vector(N).normalized()
    segs = RUNE_PATTERNS[kind % len(RUNE_PATTERNS)]
    for si, seg in enumerate(segs):
        for j in range(len(seg) - 1):
            a, b = seg[j], seg[j + 1]
            p0 = C + U * (a[0] * h * align) + V * (a[1] * h) + N * out
            p1 = C + U * (b[0] * h * align) + V * (b[1] * h) + N * out
            B.beam(f"{name}_{si}_{j}", tuple(p0), tuple(p1), line, thick, mat, up=tuple(N), bevel=bevel)


def rune_frieze(prefix, center, U, V, N, count, spacing, h, mat_a, mat_b, kind0=0,
                line=0.05, thick=0.045, out=0.0, bevel=0.008):
    C, U = Vector(center), Vector(U)
    for k in range(count):
        off = (k - (count - 1) * 0.5) * spacing
        rune_glyph_plane(f"{prefix}_{k}", C + U * off, U, V, N, h, mat_a if k % 2 == 0 else mat_b,
                         kind0 + k, line=line, thick=thick, out=out, bevel=bevel)


# ---------------------------------------------------------------------------
# Windows, portals and niche frames
# ---------------------------------------------------------------------------
def onion_outline(half, spring, rise, n=11, bulge=0.20, power=0.78):
    pts = [(-half, 0.0), (half, 0.0)]
    for k in range(n + 1):
        t = k / n
        u = half * ((1.0 - t) ** power) * (1.0 + bulge * math.sin(math.pi * t))
        v = spring + rise * t
        pts.append((u, v))
    for k in range(n - 1, -1, -1):
        t = k / n
        u = half * ((1.0 - t) ** power) * (1.0 + bulge * math.sin(math.pi * t))
        v = spring + rise * t
        pts.append((-u, v))
    return pts


def window_panel(label, base, U, V, N, width, rect_h, rise, glass_mat, frame_mats, trim_mat,
                 style="pointed", voussoirs=7, reveal=0.25, frame_depth=0.28, hood=True,
                 crest_mat=None, mullions=1, transoms=2, frame_bevel=0.032, segments=1,
                 rng=None, bright_trim=True):
    """Deep-framed glowing window facing N.  `base` is the sill centre on the wall plane."""
    B0, U, V, N = Vector(base), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    rng = rng or random.Random(1)
    hw = width * 0.5
    mats = frame_mats if isinstance(frame_mats, (list, tuple)) else [frame_mats]

    def P(u, v, n=0.0):
        return tuple(B0 + U * u + V * v + N * n)

    if style == "onion":
        outer = onion_outline(hw + reveal * 0.75, rect_h, rise + reveal * 0.55, n=10)
        B.extrude_poly(f"{label}_cap", outer, frame_depth, mats[0], origin=P(0, 0, 0.06),
                       U=tuple(U), V=tuple(V), N=tuple(N), bevel=frame_bevel, segments=segments)
        inner = onion_outline(hw, rect_h, rise, n=10)
        B.extrude_poly(f"{label}_glass", inner, 0.065, glass_mat, origin=P(0, 0, 0.235),
                       U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.012, segments=1)
        # raised inner border
        border = onion_outline(hw + reveal * 0.32, rect_h, rise + reveal * 0.22, n=10)
        for i in range(len(border) - 1):
            if i == 0:
                continue
            B.beam(f"{label}_rim_{i}", P(*border[i], 0.275), P(*border[i + 1], 0.275),
                   0.075, 0.07, trim_mat if bright_trim else mats[-1], up=tuple(N), bevel=0.014)
        # two jambs
        for s in (-1, 1):
            B.beam(f"{label}_jamb_{s}", P(s * (hw + reveal * 0.42), 0.0, 0.13),
                   P(s * (hw + reveal * 0.42), rect_h + 0.05, 0.13), 0.17, frame_depth, mats[1 % len(mats)],
                   up=tuple(N), bevel=frame_bevel, segments=segments)
    else:
        outline = arch_outline(hw, rect_h, rise, n=8)
        B.extrude_poly(f"{label}_glass", outline, 0.065, glass_mat, origin=P(0, 0, 0.085),
                       U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.014, segments=1)
        # inner arch ring
        arch_wedge_ring(f"{label}_arch", P(0, 0, 0.12), U, V, N, hw, rect_h, rise, 0.025, reveal,
                        voussoirs, frame_depth, mats, bevel=frame_bevel, segments=segments, rng=rng)
        if hood:
            # projecting outer hood mould, alternates stone and blue ice
            arch_wedge_ring(f"{label}_hood", P(0, 0, 0.15), U, V, N, hw, rect_h, rise, reveal + 0.035,
                            reveal + 0.185, max(5, voussoirs - 1), frame_depth * 0.72,
                            [mats[-1], mats[0]], bevel=frame_bevel, segments=segments, rng=rng)
        for s in (-1, 1):
            B.beam(f"{label}_jamb_{s}", P(s * (hw + reveal * 0.48), 0.0, 0.13),
                   P(s * (hw + reveal * 0.48), rect_h, 0.13), 0.16, frame_depth, mats[1 % len(mats)],
                   up=tuple(N), bevel=frame_bevel, segments=segments)

    # sill and proud lintel foot
    B.beam(f"{label}_sill", P(-hw - reveal * 0.75, -0.10, 0.17), P(hw + reveal * 0.75, -0.10, 0.17),
           0.25, frame_depth + 0.20, mats[0], up=tuple(V), bevel=0.045, segments=1)
    # bronze glazing bars
    mxs = [0.0] if mullions == 1 else ([-hw * 0.34, hw * 0.34] if mullions >= 2 else [])
    for mi, mx in enumerate(mxs):
        B.beam(f"{label}_mull_v_{mi}", P(mx, 0.02, 0.18), P(mx, rect_h - 0.03, 0.18),
               0.052, 0.075, trim_mat, up=tuple(N), bevel=0.011)
    for ti in range(transoms):
        vv = rect_h * (ti + 1.0) / (transoms + 1.0)
        B.beam(f"{label}_trans_{ti}", P(-hw + 0.03, vv, 0.18), P(hw - 0.03, vv, 0.18),
               0.05, 0.07, trim_mat, up=tuple(N) if False else tuple(V), bevel=0.010)
    # glowing crest nail at the crown of pointed windows
    if crest_mat is not None and style == "pointed":
        cp = B0 + V * (rect_h + rise + reveal * 0.42) + N * 0.30
        B.crystal(f"{label}_crest", tuple(cp), tuple(N * 0.55 + V * 0.84), reveal * 1.25,
                  max(0.075, reveal * 0.42), 5, crest_mat, seed=rng.randrange(9999), twist=0.2, rough=0.16)


def rose_window(label, center, radius, y_dir, glass_mat, stone_mat, ice_mat, trim_mat, gem_mat,
                spokes=8, rng=None):
    """Glowing wheel/rose window in the XZ plane, front +Y or back -Y."""
    C = Vector(center)
    N = Vector((0.0, y_dir, 0.0))
    n = 20
    pts = [(math.cos(TAU * i / n) * radius, math.sin(TAU * i / n) * radius) for i in range(n)]
    B.extrude_poly(f"{label}_glass", pts, 0.09, glass_mat, origin=tuple(C + N * 0.08),
                   U=(1, 0, 0), V=(0, 0, 1), N=tuple(N), bevel=0.018, segments=1)
    # deep ashlar / ice moulded rings
    B.ring_torus(f"{label}_ring_outer", tuple(C + N * 0.19), radius + 0.17, 0.23, stone_mat,
                 segments=28, sides=10, axis="Y")
    B.ring_torus(f"{label}_ring_inner", tuple(C + N * 0.26), radius - 0.02, 0.095, ice_mat,
                 segments=28, sides=8, axis="Y")
    B.ring_torus(f"{label}_ring_hub", tuple(C + N * 0.24), radius * 0.27, 0.085, trim_mat,
                 segments=20, sides=8, axis="Y")
    # radiating stone tracery, real beams in the XZ plane
    for k in range(spokes):
        a = TAU * k / spokes + 0.12
        r0, r1 = radius * 0.27, radius - 0.03
        p0 = C + Vector((math.cos(a) * r0, 0, math.sin(a) * r0)) + N * 0.25
        p1 = C + Vector((math.cos(a) * r1, 0, math.sin(a) * r1)) + N * 0.25
        B.beam(f"{label}_spoke_{k}", tuple(p0), tuple(p1), 0.115, 0.17, ice_mat if k % 2 else stone_mat,
               up=tuple(N), bevel=0.024, segments=1)
        # split tip creating a petal fork
        am = a + TAU / (spokes * 2.0)
        rm = radius * 0.62
        pm = C + Vector((math.cos(a) * rm, 0, math.sin(a) * rm)) + N * 0.25
        for s in (-1, 1):
            at = a + s * TAU / (spokes * 2.0) * 0.55
            pt = C + Vector((math.cos(at) * radius * 0.84, 0, math.sin(at) * radius * 0.84)) + N * 0.25
            B.beam(f"{label}_petal_{k}_{s}", tuple(pm), tuple(pt), 0.075, 0.15, ice_mat,
                   up=tuple(N), bevel=0.02, segments=1)
        # amber / cyan gem studs outside the stone ring
        if k % 2 == 0:
            a2 = a + TAU / (spokes * 2.0)
            gp = C + Vector((math.cos(a2) * (radius + 0.17), 0, math.sin(a2) * (radius + 0.17))) + N * 0.38
            B.crystal(f"{label}_stud_{k}", tuple(gp), tuple(N), 0.19, 0.105, 6, gem_mat,
                      seed=(rng or random.Random(2)).randrange(9999), twist=0.2, rough=0.15)
    # keystone blocks around the outer stone ring
    for k in range(12):
        a = TAU * k / 12 + TAU / 24
        pos = C + Vector((math.cos(a) * (radius + 0.17), 0, math.sin(a) * (radius + 0.17))) + N * 0.16
        B.box(f"{label}_block_{k}", tuple(pos), (0.34, 0.30, 0.26), stone_mat if k % 2 else ice_mat,
              rot=(0, -a, 0), bevel=0.045, segments=1)
    # central crystal bloom
    B.crystal(f"{label}_heart", tuple(C + N * 0.30), tuple(N), 0.34, radius * 0.20, 8, gem_mat,
              seed=(rng or random.Random(3)).randrange(9999), twist=0.35, rough=0.12)


# ---------------------------------------------------------------------------
# Banners, lanterns, snow-capped rail posts
# ---------------------------------------------------------------------------
def banner_front(label, xc, y_plane, top_z, width, length, cloth_mat, trim_mat, gem_mat, rod_mat,
                 facing=1.0, cols=5, rows=12, seed=0, chevrons=2):
    rr = random.Random(seed)
    notch = width * 0.54
    thick = 0.052
    verts, faces = [], []
    for layer in (0, 1):
        for j in range(rows + 1):
            v = j / rows
            for i in range(cols + 1):
                u = i / cols
                z = top_z - v * length + (notch * (1.0 - abs(2.0 * u - 1.0)) if j == rows else 0.0)
                wave = 0.065 * math.sin(v * 8.2 + u * 1.6 + 0.3 * layer) * math.sin(u * PI)
                wave += 0.028 * math.sin(v * 15.0 + u * 4.0)
                y = y_plane + facing * (0.025 + layer * thick + wave)
                verts.append((xc + (u - 0.5) * width, y, z))
    nl = (rows + 1) * (cols + 1)
    for layer in (0, 1):
        off = layer * nl
        for j in range(rows):
            for i in range(cols):
                a = off + j * (cols + 1) + i
                b = a + 1
                c = b + (cols + 1)
                d = a + (cols + 1)
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    for i in range(cols):
        faces.append((i, i + 1, i + 1 + nl, i + nl))
        b = rows * (cols + 1) + i
        faces.append((b + 1, b, b + nl, b + 1 + nl))
    for j in range(rows):
        a, b = j * (cols + 1), (j + 1) * (cols + 1)
        faces.append((b, a, a + nl, b + nl))
        a2, b2 = j * (cols + 1) + cols, (j + 1) * (cols + 1) + cols
        faces.append((a2, b2, b2 + nl, a2 + nl))
    B.mesh_obj(f"{label}_cloth", verts, faces, cloth_mat, smooth=True)

    def F(u, v, extra=0.0):
        z = top_z - v * length + (notch * (1.0 - abs(2.0 * u - 1.0)) if v >= 0.999 else 0.0)
        wv = 0.065 * math.sin(v * 8.2 + u * 1.6) * math.sin(u * PI) + 0.028 * math.sin(v * 15.0 + u * 4.0)
        return Vector((xc + (u - 0.5) * width, y_plane + facing * (0.025 + thick + extra + wv), z))

    # silver hem tubes down both edges and across the swallow-tail
    for s, u in ((-1, 0.0), (1, 1.0)):
        pts = [F(u, j / 12.0, 0.024) for j in range(13)]
        B.tube(f"{label}_hem_{s}", pts, 0.029, 6, trim_mat)
    B.tube(f"{label}_hem_tail", [F(i / 12.0, 1.0, 0.024) for i in range(13)], 0.03, 6, trim_mat)
    B.beam(f"{label}_hem_top", tuple(F(0.0, 0.02, 0.03)), tuple(F(1.0, 0.02, 0.03)),
           0.055, 0.055, trim_mat, up=(0, 0, 1), bevel=0.012)
    # mounting rod + crystal spear finials
    rod_y = y_plane + facing * 0.045
    rod_z = top_z + 0.07
    B.beam(f"{label}_rod", (xc - width * 0.5 - 0.18, rod_y, rod_z), (xc + width * 0.5 + 0.18, rod_y, rod_z),
           0.095, 0.095, rod_mat, up=(0, 0, 1), bevel=0.022)
    for s in (-1, 1):
        B.crystal(f"{label}_finial_{s}", (xc + s * (width * 0.5 + 0.18), rod_y, rod_z), (s, 0.0, 0.08),
                  0.42, 0.115, 6, gem_mat, seed=seed * 7 + s + 20, twist=0.22, rough=0.18)

    # silver snow-star heraldry floating just proud of the cloth
    ec = Vector((xc, y_plane + facing * (0.165 + 0.068), top_z - length * 0.43))
    er = width * 0.30
    B.ring_torus(f"{label}_star_ring", tuple(ec), er * 0.60, 0.033, trim_mat, segments=22, sides=6, axis="Y")
    for k in range(6):
        a = TAU * k / 6 + PI / 6
        p0 = ec + Vector((math.cos(a) * er * 0.22, 0.012, math.sin(a) * er * 0.22))
        p1 = ec + Vector((math.cos(a) * er, 0.012, math.sin(a) * er))
        B.beam(f"{label}_star_arm_{k}", tuple(p0), tuple(p1), 0.058, 0.04, trim_mat,
               up=(0, 1, 0), bevel=0.011)
        mid = p0.lerp(p1, 0.64)
        for s in (-1, 1):
            q = mid + Vector((-math.sin(a), 0, math.cos(a))) * (er * 0.24 * s)
            B.beam(f"{label}_star_twig_{k}_{s}", tuple(mid), tuple(q), 0.046, 0.035, trim_mat,
                   up=(0, 1, 0), bevel=0.009)
    B.crystal(f"{label}_heart", tuple(ec + Vector((0, facing * 0.025, 0))), (0, facing, 0),
              er * 0.34, er * 0.26, 6, gem_mat, seed=seed * 9 + 5, twist=0.3, rough=0.16)
    for ci in range(chevrons):
        zz = ec.z - length * (0.20 + 0.065 * ci)
        for s in (-1, 1):
            B.beam(f"{label}_chevron_{ci}_{s}", (xc, ec.y, zz), (xc + s * width * 0.31, ec.y, zz + width * 0.20),
                   0.062, 0.04, trim_mat, up=(0, 1, 0), bevel=0.011)
    return ec


def lantern_hex(label, base, scale, bronze, glow_mat, ice_mat, snow_mat, finial_mat,
                seed=0, snow=True):
    """Six-sided crystal lantern; base at the centre of its bronze tray."""
    x, y, z = base
    def S(profile):
        return [(r * scale, h * scale) for r, h in profile]
    B.lathe(f"{label}_tray", S([(0.05, 0.0), (0.29, 0.04), (0.36, 0.13), (0.31, 0.22), (0.22, 0.27)]),
            6, bronze, center=(x, y, z), smooth=False, cap_ends=True)
    B.lathe(f"{label}_crystal", S([(0.15, 0.0), (0.25, 0.10), (0.25, 0.54), (0.17, 0.72), (0.04, 0.86)]),
            6, glow_mat, center=(x, y, z + 0.22 * scale), smooth=False, cap_ends=True)
    for k in range(6):
        a = TAU * k / 6
        px, py = x + math.cos(a) * 0.256 * scale, y + math.sin(a) * 0.256 * scale
        B.beam(f"{label}_rib_{k}", (px, py, z + 0.40 * scale), (px, py, z + 1.04 * scale),
               0.045 * scale, 0.045 * scale, bronze,
               up=(math.cos(a), math.sin(a), 0), bevel=0.011)
    B.lathe(f"{label}_cap", S([(0.36, 0.94), (0.42, 1.02), (0.34, 1.14), (0.19, 1.28), (0.10, 1.40), (0.05, 1.45)]),
            6, bronze, center=(x, y, z), smooth=False, cap_ends=True)
    B.lathe(f"{label}_cap_rim", S([(0.38, 0.96), (0.43, 1.02), (0.32, 1.15)]), 6, ice_mat,
            center=(x, y, z), smooth=False)
    B.crystal(f"{label}_finial", (x, y, z + 1.40 * scale), (0, 0, 1), 0.92 * scale, 0.15 * scale, 6, finial_mat,
              seed=seed, twist=0.3, rough=0.18, bend=(0.06 * scale, 0.03 * scale, 0))
    if snow:
        snow_drift(f"{label}_snow", (x, y, z + 1.06 * scale), (0.35 * scale, 0.33 * scale, 0.15 * scale), seed + 17, snow_mat,
                   amount=0.16, subdiv=1, cut=0.35)


def crystal_cluster(prefix, center, count, seed, mats, size=(0.7, 1.9), radius=(0.14, 0.31),
                    lean=0.42, glow_mat=None, snow_mat=None, snow=True):
    rr = random.Random(seed)
    cx, cy, cz = center
    for k in range(count):
        a = rr.uniform(0, TAU)
        rad = rr.uniform(0.03, 0.58)
        base = (cx + math.cos(a) * rad, cy + math.sin(a) * rad, cz)
        out = Vector((math.cos(a) * rr.uniform(0.12, lean), math.sin(a) * rr.uniform(0.12, lean), 1.0)).normalized()
        mat = glow_mat if (glow_mat is not None and k == 0) else mats[k % len(mats)]
        B.crystal(f"{prefix}_{k}", base, tuple(out), rr.uniform(*size), rr.uniform(*radius), 5 + (k % 2),
                  mat, seed=seed + k * 3, bend=(out.x * 0.16, out.y * 0.16, 0), twist=0.3, rough=0.22)
    if snow and snow_mat is not None:
        snow_drift(f"{prefix}_snow", (cx, cy, cz + 0.02), (0.72, 0.65, 0.23), seed + 91, snow_mat,
                   amount=0.2, subdiv=1, cut=0.5)


# ---------------------------------------------------------------------------
# Save / export / render and record provenance copies
# ---------------------------------------------------------------------------
def swap_export_textures(tex_dir=None):
    """Temporarily relink PBR image nodes to compact JPEG derivatives for GLB export.

    The editable .blend has already been saved with the original 1024 px ice
    textures; only the GLB uses these <=1024 px derivatives stored in the unique
    phase2_ice_arch texture directory.  Returns a restore mapping.
    """
    tex_dir = Path(tex_dir or PHASE_TEX_ARCH)
    restored = []
    for mat in B.MATS.values():
        if not mat.use_nodes:
            continue
        for node in mat.node_tree.nodes:
            if node.type != "TEX_IMAGE" or node.image is None:
                continue
            src = bpy.path.abspath(node.image.filepath)
            name = Path(src).name
            role = "basecolor"
            for link in node.outputs["Color"].links:
                if link.to_node.type == "NORMAL_MAP":
                    role = "normal"
                elif link.to_socket.name == "Roughness":
                    role = "roughness"
            suffix = f"_{role}.png"
            if not name.endswith(suffix):
                continue
            stem = name[: -len(suffix)]
            px = 256 if role == "roughness" else 1024
            jpg = tex_dir / f"{stem}_{role}_{px}.jpg"
            if not jpg.exists():
                raise FileNotFoundError(jpg)
            old_img = node.image
            new_img = bpy.data.images.load(str(jpg), check_existing=True)
            if role != "basecolor":
                new_img.colorspace_settings.name = "Non-Color"
            restored.append((node, old_img))
            node.image = new_img
    return restored


def restore_export_textures(restored):
    for node, old_img in restored:
        node.image = old_img


def finish_asset(name, views, render_kwargs=None, resolution=(1024, 768), skip_render=False,
                 export_textures=False):
    src_stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(src_stats), flush=True)
    B.save_source(name)
    restored = swap_export_textures() if export_textures else []
    exp_stats, glb_path = B.export_glb(name)
    if restored:
        restore_export_textures(restored)
    exp_stats["source_stats"] = src_stats
    B.write_stats(name, exp_stats)
    shutil.copy2(B.SOURCES / f"{name}.blend", PHASE_SOURCES / f"{name}.blend")
    shutil.copy2(B.SOURCES / f"{name}_stats.json", PHASE_SOURCES / f"{name}_stats.json")
    print("EXPORT STATS", json.dumps(exp_stats), flush=True)
    print("EXPORT GLB", str(glb_path), "bytes", glb_path.stat().st_size, flush=True)
    if not skip_render:
        B.RENDERS = PHASE_RENDERS
        scene = bpy.context.scene
        scene.render.resolution_x, scene.render.resolution_y = resolution
        scene.render.resolution_percentage = 100
        B.stage_and_render(name, views, **(render_kwargs or {}))
    return exp_stats
