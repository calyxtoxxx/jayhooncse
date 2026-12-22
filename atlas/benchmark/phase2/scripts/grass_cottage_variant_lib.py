"""Shared construction helpers for the four Phase2 Grass Cottage variants.

Everything here builds real beveled mesh geometry through atlas_bench helpers;
nothing modifies atlas_bench.py.  Materials are injected through the module
level MAT dictionary by each build script.
"""
from __future__ import annotations

import math
import random
from mathutils import Vector
import bpy
import atlas_bench as B

PI = math.pi
MAT = {}
RNG = random.Random(1)


def set_mats(m):
    MAT.clear()
    MAT.update(m)


def m(key):
    return MAT[key]


# ---------------------------------------------------------------------------
# Walls with true openings
# ---------------------------------------------------------------------------
def wall_x(name, x0, x1, y, thick, z0, z1, openings, mat, bevel=0.022, seg=1):
    cur = x0
    for i, (ox0, ox1, oz0, oz1) in enumerate(sorted(openings)):
        if ox0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", ((cur + ox0) / 2, y, (z0 + z1) / 2), (ox0 - cur, thick, z1 - z0), mat, bevel=bevel, segments=seg)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", ((ox0 + ox1) / 2, y, (z0 + oz0) / 2), (ox1 - ox0, thick, oz0 - z0), mat, bevel=bevel, segments=seg)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", ((ox0 + ox1) / 2, y, (oz1 + z1) / 2), (ox1 - ox0, thick, z1 - oz1), mat, bevel=bevel, segments=seg)
        cur = ox1
    if cur < x1 - 1e-4:
        B.box(f"{name}_pier_end", ((cur + x1) / 2, y, (z0 + z1) / 2), (x1 - cur, thick, z1 - z0), mat, bevel=bevel, segments=seg)


def wall_y(name, y0, y1, x, thick, z0, z1, openings, mat, bevel=0.022, seg=1):
    cur = y0
    for i, (oy0, oy1, oz0, oz1) in enumerate(sorted(openings)):
        if oy0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", (x, (cur + oy0) / 2, (z0 + z1) / 2), (thick, oy0 - cur, z1 - z0), mat, bevel=bevel, segments=seg)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", (x, (oy0 + oy1) / 2, (z0 + oz0) / 2), (thick, oy1 - oy0, oz0 - z0), mat, bevel=bevel, segments=seg)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", (x, (oy0 + oy1) / 2, (z0 + oz1) / 2), (thick, oy1 - oy0, z1 - oz1), mat, bevel=bevel, segments=seg)
        cur = oy1
    if cur < y1 - 1e-4:
        B.box(f"{name}_pier_end", (x, (cur + y1) / 2, (z0 + z1) / 2), (thick, y1 - cur, z1 - z0), mat, bevel=bevel, segments=seg)


# ---------------------------------------------------------------------------
# Windows
# ---------------------------------------------------------------------------
def window(axis, plane, lo, hi, z0, z1, out_dir, cols=2, rows=2, glass=None, sill=True,
           name="win", frame="oak", sill_mat="stone", hood=True, seg=1, depth=0.17):
    """Recessed multi-pane casement with lined reveal, casing, mullions and sill."""
    oak = m(frame)
    glass = glass or m("glass_warm")
    stone = m(sill_mat)
    w, h = hi - lo, z1 - z0
    cx, zm = (lo + hi) / 2, (z0 + z1) / 2
    off, cas, fd = -out_dir * depth, out_dir * 0.03, 0.09
    if axis == "y":
        B.box(name + "_pane", (cx, plane + off, zm), (w - 0.11, 0.035, h - 0.11), glass, bevel=0.008)
        B.box(name + "_rev_top", (cx, plane - out_dir * 0.045, z1 - 0.05), (w, 0.22, 0.09), oak, bevel=0.016)
        B.box(name + "_rev_bot", (cx, plane - out_dir * 0.045, z0 + 0.05), (w, 0.22, 0.09), oak, bevel=0.016)
        for k, xx in enumerate((lo + 0.05, hi - 0.05)):
            B.box(f"{name}_rev_s{k}", (xx, plane - out_dir * 0.045, zm), (0.097, 0.22, h), oak, bevel=0.016)
        for k, xx in enumerate((lo - 0.07, hi + 0.07)):
            B.box(f"{name}_case_s{k}", (xx, plane + cas, zm), (0.14, fd, h + 0.26), oak, bevel=0.024, segments=seg)
        B.box(name + "_lintel", (cx, plane + cas + 0.01, z1 + 0.10), (w + 0.36, fd + 0.03, 0.16), oak, bevel=0.028, segments=seg)
        if hood:
            B.box(name + "_hood", (cx, plane + out_dir * 0.08, z1 + 0.21), (w + 0.50, 0.24, 0.075), oak, bevel=0.024, segments=seg)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (lo + w * k / cols, plane + off + out_dir * 0.03, zm), (0.052, 0.058, h - 0.07), oak, bevel=0.011)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (cx, plane + off + out_dir * 0.03, z0 + h * k / rows), (w - 0.07, 0.058, 0.052), oak, bevel=0.011)
        if sill:
            B.box(name + "_sill", (cx, plane + out_dir * 0.09, z0 - 0.075), (w + 0.38, 0.36, 0.115), stone, bevel=0.032, segments=seg)
            B.box(name + "_sill_lip", (cx, plane + out_dir * 0.245, z0 - 0.10), (w + 0.32, 0.07, 0.075), stone, bevel=0.022, segments=seg)
    else:
        B.box(name + "_pane", (plane + off, cx, zm), (0.035, w - 0.11, h - 0.11), glass, bevel=0.008)
        B.box(name + "_rev_top", (plane - out_dir * 0.045, cx, z1 - 0.05), (0.22, w, 0.09), oak, bevel=0.016)
        B.box(name + "_rev_bot", (plane - out_dir * 0.045, cx, z0 + 0.05), (0.22, w, 0.09), oak, bevel=0.016)
        for k, yy in enumerate((lo + 0.05, hi - 0.05)):
            B.box(f"{name}_rev_s{k}", (plane - out_dir * 0.045, yy, zm), (0.22, 0.097, h), oak, bevel=0.016)
        for k, yy in enumerate((lo - 0.07, hi + 0.07)):
            B.box(f"{name}_case_s{k}", (plane + cas, yy, zm), (fd, 0.14, h + 0.26), oak, bevel=0.024, segments=seg)
        B.box(name + "_lintel", (plane + cas + 0.01, cx, z1 + 0.10), (fd + 0.03, w + 0.36, 0.16), oak, bevel=0.028, segments=seg)
        if hood:
            B.box(name + "_hood", (plane + out_dir * 0.08, cx, z1 + 0.21), (0.24, w + 0.50, 0.075), oak, bevel=0.024, segments=seg)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (plane + off + out_dir * 0.03, lo + w * k / cols, zm), (0.058, 0.052, h - 0.07), oak, bevel=0.011)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (plane + off + out_dir * 0.03, cx, z0 + h * k / rows), (0.058, w - 0.07, 0.052), oak, bevel=0.011)
        if sill:
            B.box(name + "_sill", (plane + out_dir * 0.09, cx, z0 - 0.075), (0.36, w + 0.38, 0.115), stone, bevel=0.032, segments=seg)
            B.box(name + "_sill_lip", (plane + out_dir * 0.245, cx, z0 - 0.10), (0.07, w + 0.32, 0.075), stone, bevel=0.022, segments=seg)


def round_window(axis, plane, c, zc, r, out_dir, glass=None, name="round", frame="oak", stone_ring=True, spokes=True):
    """Circular oculus / porthole with stepped ring, deep glass and cross mullions."""
    oak = m(frame)
    stone = m("stone")
    glass = glass or m("glass_warm")
    if axis == "y":
        y = plane + out_dir * 0.035
        if stone_ring:
            B.ring_torus(name + "_stone_ring", (c, plane + out_dir * 0.045, zc), r + 0.075, 0.10, stone, segments=18, sides=6, axis="Y")
        B.ring_torus(name + "_frame", (c, y + out_dir * 0.02, zc), r + 0.005, 0.062, oak, segments=18, sides=6, axis="Y")
        disc = [((r - 0.03) * math.cos(a), (r - 0.03) * math.sin(a)) for a in [i * math.tau / 28 for i in range(28)]]
        B.extrude_poly(name + "_glass", disc, 0.035, glass, origin=(c, plane + out_dir * 0.012, zc), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.004)
        if spokes:
            yy = plane + out_dir * 0.058
            B.box(name + "_mv", (c, yy, zc), (0.052, 0.06, 2 * (r - 0.035)), oak, bevel=0.011)
            B.box(name + "_mh", (c, yy, zc), (2 * (r - 0.035), 0.06, 0.052), oak, bevel=0.011)
        if stone_ring:
            B.box(name + "_sill", (c, plane + out_dir * 0.12, zc - r - 0.20), (r * 1.75, 0.36, 0.12), stone, bevel=0.035)
    else:
        x = plane + out_dir * 0.035
        if stone_ring:
            B.ring_torus(name + "_stone_ring", (plane + out_dir * 0.045, c, zc), r + 0.075, 0.10, stone, segments=18, sides=6, axis="X")
        B.ring_torus(name + "_frame", (x + out_dir * 0.02, c, zc), r + 0.005, 0.062, oak, segments=18, sides=6, axis="X")
        disc = [((r - 0.03) * math.cos(a), (r - 0.03) * math.sin(a)) for a in [i * math.tau / 28 for i in range(28)]]
        B.extrude_poly(name + "_glass", disc, 0.035, glass, origin=(plane + out_dir * 0.012, c, zc), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), bevel=0.004)
        if spokes:
            xx = plane + out_dir * 0.058
            B.box(name + "_mv", (xx, c, zc), (0.06, 0.052, 2 * (r - 0.035)), oak, bevel=0.011)
            B.box(name + "_mh", (xx, c, zc), (0.06, 2 * (r - 0.035), 0.052), oak, bevel=0.011)
        if stone_ring:
            B.box(name + "_sill", (plane + out_dir * 0.12, c, zc - r - 0.20), (0.36, r * 1.75, 0.12), stone, bevel=0.035)


def arched_window(axis, plane, lo, hi, z_sill, z_spring, out_dir, cols=2, rows=2, glass=None,
                  name="arch", frame="oak", wall_mat="plaster", wall_thick=0.24, spandrel_mat=None):
    """Round-headed stone-framed window: true wall opening, arched glass fan, spandrel infill."""
    oak = m(frame)
    stone = m("stone")
    glass = glass or m("glass_warm")
    w = hi - lo
    r = w / 2
    cx = (lo + hi) / 2
    z_top = z_spring + r
    if axis != "y":
        raise NotImplementedError
    # spandrels filling the rectangular wall gap above the arch, both faces
    arc = [(cx + r * math.cos(a), z_spring + r * math.sin(a)) for a in [PI * i / 10 for i in range(11)]]
    poly = [(lo, z_spring), (lo, z_top), (hi, z_top), (hi, z_spring)] + arc[1:-1]
    B.extrude_poly(name + "_spandrel", poly, wall_thick, spandrel_mat or m(wall_mat), origin=(0, plane, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012, segments=1)
    # lower rectangular lights
    B.box(name + "_pane_lo", (cx, plane - out_dir * 0.15, (z_sill + z_spring) / 2), (w - 0.16, 0.035, z_spring - z_sill - 0.10), glass, bevel=0.008)
    disc = [((r - 0.055) * math.cos(a), (r - 0.055) * math.sin(a)) for a in [PI * i / 16 for i in range(17)]]
    B.extrude_poly(name + "_fan_glass", disc, 0.035, glass, origin=(cx, plane - out_dir * 0.15, z_spring), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.006)
    # reveals
    B.box(name + "_rev_bot", (cx, plane - out_dir * 0.04, z_sill + 0.05), (w, 0.23, 0.09), oak, bevel=0.016)
    for k, xx in enumerate((lo + 0.055, hi - 0.055)):
        B.box(f"{name}_rev_s{k}", (xx, plane - out_dir * 0.04, (z_sill + z_spring) / 2), (0.10, 0.23, z_spring - z_sill), oak, bevel=0.016)
    # casing and arch ring
    for k, xx in enumerate((lo - 0.075, hi + 0.075)):
        B.box(f"{name}_case_s{k}", (xx, plane + out_dir * 0.03, (z_sill + z_spring) / 2), (0.15, 0.095, z_spring - z_sill + 0.10), oak, bevel=0.026)
        B.box(f"{name}_case_jamb{k}", (xx, plane + out_dir * 0.09, (z_sill + z_spring) / 2), (0.15, 0.15, z_spring - z_sill + 0.10), stone, bevel=0.03)
    pts = [(cx + (r + 0.075) * math.cos(a), plane + out_dir * 0.085, z_spring + (r + 0.075) * math.sin(a)) for a in [PI * i / 16 for i in range(17)]]
    B.tube(name + "_voussoir_ring", pts, 0.115, 8, stone)
    pts2 = [(cx + (r - 0.01) * math.cos(a), plane + out_dir * 0.05, z_spring + (r - 0.01) * math.sin(a)) for a in [PI * i / 16 for i in range(17)]]
    B.tube(name + "_arch_oak", pts2, 0.055, 7, oak)
    # mullions
    yy = plane - out_dir * 0.115
    for k in range(1, cols):
        xx = lo + w * k / cols
        B.box(f"{name}_mull_v_lo{k}", (xx, yy, (z_sill + z_spring) / 2), (0.055, 0.06, z_spring - z_sill - 0.08), oak, bevel=0.011)
    for k in range(1, rows):
        zz = z_sill + (z_spring - z_sill) * k / rows
        B.box(f"{name}_mull_h_lo{k}", (cx, yy, zz), (w - 0.10, 0.06, 0.055), oak, bevel=0.011)
    B.box(name + "_transom", (cx, yy, z_spring), (w - 0.05, 0.065, 0.065), oak, bevel=0.012)
    B.box(name + "_fan_mv", (cx, yy, z_spring + r * 0.5), (0.052, 0.06, r - 0.03), oak, bevel=0.011)
    for s in (-1, 1):
        a = PI * 0.75 if s < 0 else PI * 0.25
        B.beam(f"{name}_fan_spoke{s}", (cx, yy, z_spring), (cx + (r - 0.04) * math.cos(a), yy, z_spring + (r - 0.04) * math.sin(a)), 0.048, 0.06, oak, bevel=0.01)
    # sill
    B.box(name + "_sill", (cx, plane + out_dir * 0.115, z_sill - 0.085), (w + 0.44, 0.38, 0.13), stone, bevel=0.035, segments=1)
    B.box(name + "_sill_lip", (cx, plane + out_dir * 0.275, z_sill - 0.11), (w + 0.38, 0.075, 0.08), stone, bevel=0.024)


# ---------------------------------------------------------------------------
# Roofing
# ---------------------------------------------------------------------------
def shingle_plane(label, eave_center, U, upslope, width, length, row_step, col_w, tile_len,
                  materials, seed, thickness=0.034, weights=None, gap=0.012, name_prefix=None, start_pad=0.05):
    """Dense overlapping rows of individually modelled chamfered slates."""
    r = random.Random(seed)
    U, up = Vector(U).normalized(), Vector(upslope).normalized()
    N = U.cross(up).normalized()
    if N.z < 0:
        N = -N
    E = Vector(eave_center)
    accum = {mm: [[], []] for mm in materials}
    weights = weights or ([0.56, 0.25, 0.19] if len(materials) == 3 else [1.0 / len(materials)] * len(materials))
    rows = int(math.ceil((length - start_pad + 0.03) / row_step))
    for row in range(rows):
        base_v = start_pad * 0 + row * row_step
        stag = 0.5 * col_w if row % 2 else 0.0
        for c in range(int(math.ceil(width / col_w)) + 2):
            u = -width / 2 + (c + 0.5) * col_w + stag + r.uniform(-0.02, 0.02)
            if u < -width / 2 + 0.06 or u > width / 2 - 0.06:
                continue
            lt, ww = tile_len * r.uniform(0.90, 1.05), min(col_w - gap, col_w * r.uniform(0.90, 1.02))
            v0 = base_v + r.uniform(-0.015, 0.015)
            if v0 + lt > length + 0.10:
                lt = max(0.16, length + 0.10 - v0)
            cl = 0.05 * r.uniform(0.7, 1.25)
            poly = [(-ww / 2, 0), (ww / 2, 0), (ww / 2, lt - cl), (ww / 2 - cl, lt), (-ww / 2 + cl, lt), (-ww / 2, lt - cl)]
            mm = r.choices(materials, weights=weights, k=1)[0]
            verts, faces = accum[mm]
            start = len(verts)
            tilt = r.uniform(-0.022, 0.022)
            for k, nudge in ((0.0, 0.004), (thickness, 0.0)):
                for (uu, vv) in poly:
                    verts.append(tuple(E + U * (u + uu) + up * (v0 + vv + nudge) + N * (0.018 + k + (vv / max(lt, 0.01)) * tilt)))
            n = len(poly)
            faces.append(tuple(start + i for i in range(n - 1, -1, -1)))
            faces.append(tuple(start + n + i for i in range(n)))
            for i in range(n):
                j = (i + 1) % n
                faces.append((start + i, start + j, start + n + j, start + n + i))
    for i, (mm, (vv, ff)) in enumerate(accum.items()):
        if vv:
            B.mesh_obj(f"{name_prefix or label}_slates_{i}", vv, ff, mm)


def scale_plane(label, eave_center, U, upslope, width, length, tile_w, tile_h, mat, seed=1, thick=0.035,
                gap=0.014, cut=0.0, name_suffix=""):
    """Fish-scale / scalloped tiles: each tile a chamfered overlapping plate with rounded lower edge."""
    r = random.Random(seed)
    U, up = Vector(U).normalized(), Vector(upslope).normalized()
    N = U.cross(up).normalized()
    if N.z < 0:
        N = -N
    E = Vector(eave_center)
    verts, faces = [], []
    rows = int(math.ceil(length / tile_h)) + 1
    for row in range(rows):
        base_v = row * tile_h - tile_h * 0.25
        stag = 0.5 * tile_w if row % 2 else 0.0
        for c in range(int(math.ceil(width / tile_w)) + 2):
            u = -width / 2 + (c + 0.5) * tile_w + stag
            if u - tile_w * 0.45 < -width / 2 or u + tile_w * 0.45 > width / 2:
                continue
            v0 = base_v + r.uniform(-0.012, 0.012)
            v1 = min(length + 0.04, v0 + tile_h * r.uniform(1.30, 1.45))
            ww = tile_w * 0.47
            poly = []
            n_arc = 5
            for k in range(n_arc + 1):
                a = PI * k / n_arc
                poly.append((math.cos(a) * ww, math.sin(a) * ww * 0.46))
            poly = [(-ww, v1), (ww, v1)] + poly
            start = len(verts)
            for k, nudge in ((0.0, 0.0), (thick, 0.0)):
                for (uu, vv) in poly:
                    verts.append(tuple(E + U * (u + uu) + up * (v0 + vv + nudge) + N * (0.02 + k)))
            n = len(poly)
            faces.append(tuple(start + i for i in range(n - 1, -1, -1)))
            faces.append(tuple(start + n + i for i in range(n)))
            for i in range(n):
                j = (i + 1) % n
                faces.append((start + i, start + j, start + n + j, start + n + i))
    if verts:
        B.mesh_obj(f"{label}_scales{name_suffix}", verts, faces, mat)


def thatch_plane(label, eave_center, U, upslope, width, length, row_step=0.46, tile_len=0.68,
                 mat=None, seed=1, cols_per_m=1.7, thickness=0.15, name_suffix=""):
    """Layered thatch courses: each row is a bulging, scalloped-edge rounded bundle."""
    mat = mat or m("thatch")
    r = random.Random(seed)
    U, up = Vector(U).normalized(), Vector(upslope).normalized()
    N = U.cross(up).normalized()
    if N.z < 0:
        N = -N
    E = Vector(eave_center)
    verts, faces = [], []
    cols = max(2, int(round(width * cols_per_m)))
    # profile of a thatch bundle in (v, n): thick rounded butt at bottom, thin at top
    prof = [(0.0, 0.30), (0.022, 0.68), (0.075, 0.94), (0.17, 1.00), (0.36, 0.86), (0.62, 0.62), (1.0, 0.30)]
    rows = int(math.ceil((length + 0.02) / row_step))
    for row in range(rows):
        v0 = row * row_step
        v_end = min(length + 0.02, v0 + tile_len)
        tl = v_end - v0
        if tl < 0.10:
            continue
        phase = r.uniform(0, math.tau)
        stag = 0.5 / cols_per_m if row % 2 else 0.0
        u_edges = [-width / 2 + i * width / cols + stag * 0 for i in range(cols + 1)]
        # wavy lower edge: shift v0 by per-column amounts, clipped by row spacing
        wave = []
        for i in range(cols + 1):
            wv = 0.035 * math.sin(i * 1.9 + phase) + 0.018 * math.sin(i * 0.8 + row)
            wave.append(wv)
        top_start = len(verts)
        ns = len(prof)
        for i, uu in enumerate(u_edges):
            dv = wave[i] * min(1.0, abs(uu) / (width * 0.2 + 1e-5)) if abs(uu) < width * 0.19 else wave[i]
            thick_j = thickness * (0.85 + 0.25 * math.sin(i * 1.37 + phase))
            for (vv, nn) in prof:
                vv2 = v0 + dv + vv * tl
                vv2 = min(vv2, length + 0.10)
                p = E + U * uu + up * vv2 + N * (0.02 + nn * thick_j)
                verts.append(tuple(p))
        for i in range(cols):
            for j in range(ns - 1):
                a = top_start + i * ns + j
                b = top_start + (i + 1) * ns + j
                faces.append((a, a + 1, b + 1, b))
        # bottom sheet (two points per column at butt and top) for closed silhouette
        b_start = len(verts)
        for i, uu in enumerate(u_edges):
            dv = wave[i]
            thick_j = thickness * (0.85 + 0.25 * math.sin(i * 1.37 + phase))
            for (vv, nn) in ((0.0, 0.02), (1.0, 0.02)):
                vv2 = min(v0 + dv + vv * tl, length + 0.10)
                verts.append(tuple(E + U * uu + up * vv2 + N * (0.02 + nn * thick_j)))
        for i in range(cols):
            a = b_start + i * 2
            b = b_start + (i + 1) * 2
            faces.append((a, b, b + 1, a + 1))
        # end caps
        for (ti, bi, flip) in ((0, b_start, False), (cols, b_start + cols * 2, True)):
            for j in range(ns - 1):
                tv0 = top_start + ti * ns + j
                tv1 = top_start + ti * ns + j + 1
                bv0, bv1 = bi, bi + 1
                if j == ns - 2:
                    faces.append((tv0, tv1, bv1, bv0))
                elif j == 0:
                    faces.append((tv0, tv1, bv1, bv0))
        # lower butt underside tying top profile to bottom at butt
        for i in range(cols):
            a_t = top_start + i * ns
            b_t = top_start + (i + 1) * ns
            a_b = b_start + i * 2
            b_b = b_start + (i + 1) * 2
            faces.append((a_b, b_b, b_t, a_t))
            a_t2 = top_start + i * ns + ns - 1
            b_t2 = top_start + (i + 1) * ns + ns - 1
            a_b2 = b_start + i * 2 + 1
            b_b2 = b_start + (i + 1) * 2 + 1
            faces.append((a_t2, b_t2, b_b2, a_b2))
    if verts:
        B.mesh_obj(f"{label}_thatch{name_suffix}", verts, faces, mat)


def gutter_x(name, x0, x1, y, z, out_dir, mat=None, hangers=5, iron=None):
    """Half-round gutter running along X at the eave."""
    mat = mat or m("copper")
    iron = iron or m("iron")
    prof = [(-0.115, 0.045), (-0.078, -0.060), (0.0, -0.105), (0.078, -0.060), (0.115, 0.045),
            (0.090, 0.045), (0.056, -0.042), (0.0, -0.068), (-0.056, -0.042), (-0.090, 0.045)]
    B.extrude_profile_x(name, [(y + out_dir * p, z + q) for p, q in prof], x0, x1, mat, bevel=0.007)
    for k in range(hangers):
        xx = x0 + (k + 0.5) * (x1 - x0) / hangers
        B.beam(f"{name}_hanger{k}", (xx, y - out_dir * 0.02, z + 0.16), (xx, y + out_dir * 0.14, z - 0.06), 0.035, 0.065, iron, bevel=0.009)


def gutter_y(name, y0, y1, x, z, out_dir, mat=None, hangers=5, iron=None):
    """Half-round gutter running along Y at a gable-side eave."""
    mat = mat or m("copper")
    iron = iron or m("iron")
    prof = [(-0.115, 0.045), (-0.078, -0.060), (0.0, -0.105), (0.078, -0.060), (0.115, 0.045),
            (0.090, 0.045), (0.056, -0.042), (0.0, -0.068), (-0.056, -0.042), (-0.090, 0.045)]
    verts = [(x + out_dir * p, y0, z + q) for p, q in prof] + [(x + out_dir * p, y1, z + q) for p, q in prof]
    n = len(prof)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    B.mesh_obj(name, verts, faces, mat, bevel=0.007)
    for k in range(hangers):
        yy = y0 + (k + 0.5) * (y1 - y0) / hangers
        B.beam(f"{name}_hanger{k}", (x - out_dir * 0.02, yy, z + 0.16), (x + out_dir * 0.14, yy, z - 0.06), 0.035, 0.065, iron, bevel=0.009)


# ---------------------------------------------------------------------------
# Door
# ---------------------------------------------------------------------------
def door_front(name, cx, y, z0, w, h, out_dir=1, glass_transom=False, mat_key="door", knob_side=1):
    """Paneled recessed oak door with raised panels, forged strap hinges, brass hardware, stone steps."""
    oak = m("oak")
    dmat = m(mat_key)
    iron = m("iron")
    brass = m("brass")
    yin = y - out_dir * 0.105
    # casing
    B.box(name + "_case_l", (cx - w / 2 - 0.085, y + out_dir * 0.05, z0 + h / 2 + 0.04), (0.17, 0.17, h + 0.16), oak, bevel=0.032, segments=1)
    B.box(name + "_case_r", (cx + w / 2 + 0.085, y + out_dir * 0.05, z0 + h / 2 + 0.04), (0.17, 0.17, h + 0.16), oak, bevel=0.032, segments=1)
    B.box(name + "_case_top", (cx, y + out_dir * 0.07, z0 + h + 0.085), (w + 0.50, 0.23, 0.21), oak, bevel=0.04, segments=2)
    # pediment-like carved lintel block
    B.extrude_poly(name + "_lintel_crown", [(-w * 0.58, 0), (w * 0.58, 0), (w * 0.45, 0.14), (0, 0.23), (-w * 0.45, 0.14)], 0.13, oak,
                   origin=(cx, y + out_dir * 0.11, z0 + h + 0.19), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.024)
    # jamb reveal
    for k, sx in enumerate((-1, 1)):
        B.box(f"{name}_rev_s{k}", (cx + sx * (w / 2 - 0.045), y - out_dir * 0.045, z0 + h / 2), (0.09, 0.25, h), oak, bevel=0.016)
    B.box(name + "_rev_top", (cx, y - out_dir * 0.045, z0 + h - 0.05), (w, 0.25, 0.095), oak, bevel=0.016)
    # door leaf: stiles, rails, recessed panels
    leaf_bot, leaf_top = z0 + 0.015, z0 + h - 0.04
    # backing core
    B.box(name + "_core", (cx, yin, (leaf_bot + leaf_top) / 2), (w - 0.10, 0.055, leaf_top - leaf_bot), dmat, bevel=0.012)
    stile = 0.115
    for k, sx in enumerate((-1, 1)):
        B.box(f"{name}_stile{k}", (cx + sx * (w / 2 - 0.10 - stile / 2), yin + out_dir * 0.045, (leaf_bot + leaf_top) / 2), (stile, 0.065, leaf_top - leaf_bot), dmat, bevel=0.02, segments=1)
    rail_zs = [leaf_bot + 0.085, leaf_bot + (leaf_top - leaf_bot) * 0.46, leaf_top - 0.09]
    for k, zz in enumerate(rail_zs):
        B.box(f"{name}_rail{k}", (cx, yin + out_dir * 0.045, zz), (w - 0.20, 0.065, 0.155), dmat, bevel=0.02, segments=1)
    # panels: raised fielded panels in two columns x two rows
    inner_w = w - 0.20 - 2 * stile
    for row_i, (zb, zt) in enumerate(((rail_zs[0] + 0.08, rail_zs[1] - 0.08), (rail_zs[1] + 0.08, rail_zs[2] - 0.08))):
        for col_i, sx in enumerate((-1, 1)):
            px = cx + sx * (inner_w / 4 + 0.01)
            B.box(f"{name}_panel{row_i}_{col_i}", (px, yin + out_dir * 0.015, (zb + zt) / 2), (inner_w / 2 - 0.035, 0.035, zt - zb), dmat, bevel=0.018, segments=1)
            B.box(f"{name}_field{row_i}_{col_i}", (px, yin + out_dir * 0.036, (zb + zt) / 2), (inner_w / 2 - 0.12, 0.022, zt - zb - 0.10), dmat, bevel=0.014, segments=1)
    # ironwork: strap hinges with spear tips and rivets
    hinge_side = -knob_side
    for hi, zz in enumerate((leaf_bot + 0.20, leaf_bot + (leaf_top - leaf_bot) * 0.72)):
        hx = cx + hinge_side * (w / 2 - 0.14 - 0.28)
        B.box(f"{name}_strap{hi}", (hx, yin + out_dir * 0.084, zz), (0.56, 0.036, 0.07), iron, bevel=0.011)
        tip_x = hx - hinge_side * 0.36
        B.extrude_poly(f"{name}_strap_tip{hi}", [(-0.13, -0.075), (0.0, -0.042), (0.17, 0.0), (0.0, 0.042), (-0.13, 0.075)], 0.04, iron,
                       origin=(tip_x, yin + out_dir * 0.084, zz), U=(hinge_side, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.009)
        for rv in range(4):
            B.sphere_uv(f"{name}_rivet{hi}_{rv}", (hx + hinge_side * (-0.22 + rv * 0.145), yin + out_dir * 0.108, zz), (0.024, 0.017, 0.024), iron, segments=8, rings=4)
        B.box(f"{name}_pintle{hi}", (cx + hinge_side * (w / 2 - 0.11), yin + out_dir * 0.09, zz), (0.09, 0.045, 0.12), iron, bevel=0.014)
    # brass ring pull, escutcheon and studs
    kx = cx + knob_side * (w / 2 - 0.185)
    kz = leaf_bot + (leaf_top - leaf_bot) * 0.50
    B.box(name + "_escutcheon", (kx, yin + out_dir * 0.083, kz + 0.04), (0.095, 0.03, 0.22), brass, bevel=0.022)
    B.sphere_uv(name + "_knob_boss", (kx, yin + out_dir * 0.11, kz + 0.10), (0.06, 0.032, 0.06), brass, segments=12, rings=6)
    B.ring_torus(name + "_knob_ring", (kx, yin + out_dir * 0.14, kz - 0.035), 0.07, 0.017, brass, segments=18, sides=7, axis="Y")
    B.box(name + "_letter_slot", (cx, yin + out_dir * 0.082, leaf_bot + (leaf_top - leaf_bot) * 0.56), (0.25, 0.03, 0.062), brass, bevel=0.016)
    B.box(name + "_letter_inset", (cx, yin + out_dir * 0.10, leaf_bot + (leaf_top - leaf_bot) * 0.56), (0.18, 0.018, 0.024), iron, bevel=0.005)
    # optional glazed transom above the leaf, inside the head
    if glass_transom:
        pass
    # stone steps (top step at interior floor, lower step down to ground)
    B.box(name + "_threshold", (cx, y + out_dir * 0.12, z0 - 0.025), (w + 0.34, 0.42, 0.11), m("stone"), bevel=0.035)
    B.box(name + "_step_top", (cx, y + out_dir * 0.40, z0 - 0.19), (w + 0.56, 0.50, 0.23), m("stone"), bevel=0.05, segments=2)
    B.box(name + "_step_lower", (cx, y + out_dir * 0.80, z0 - 0.38), (w + 0.82, 0.52, 0.22), m("stone"), bevel=0.05, segments=2)
    B.box(name + "_step_foot", (cx, y + out_dir * 1.15, 0.035), (w + 1.0, 0.46, 0.09), m("stone"), bevel=0.04)


# ---------------------------------------------------------------------------
# Chimney
# ---------------------------------------------------------------------------
def chimney(name, cx, cy, z_bot, z_top, w, d, pot_count=2, pot_radius=0.12, courses=True, stone_key="stone", pot_mat_key="terracotta", course_step=0.33):
    """Coursed chimney stack with corbelled cap and terracotta pots."""
    stone = m(stone_key)
    terracotta = m(pot_mat_key)
    dark = m("dark")
    core_h = z_top - z_bot
    B.box(name + "_core", (cx, cy, z_bot + core_h / 2), (w - 0.10, d - 0.10, core_h), stone, bevel=0.035)
    if courses:
        n = max(4, int(core_h / course_step))
        step = core_h / n
        for c in range(n):
            zc = z_bot + (c + 0.5) * step
            for sy in (-1, 1):
                if c % 2 == 0:
                    B.box(f"{name}_fb_{c}_{sy}_a", (cx - w * 0.21, cy + sy * d * 0.42, zc), (w * 0.47, 0.14, step - 0.02), stone, bevel=0.032)
                    B.box(f"{name}_fb_{c}_{sy}_b", (cx + w * 0.22, cy + sy * d * 0.42, zc), (w * 0.51, 0.14, step - 0.02), stone, bevel=0.032)
                else:
                    B.box(f"{name}_fb_{c}_{sy}", (cx, cy + sy * d * 0.42, zc), (w, 0.14, step - 0.02), stone, bevel=0.036)
            for sx in (-1, 1):
                B.box(f"{name}_side_{c}_{sx}", (cx + sx * w * 0.42, cy, zc), (0.14, d - 0.12, step - 0.02), stone, bevel=0.032)
    # string course, corbels and cap
    B.box(name + "_corbel_a", (cx, cy, z_top - 0.26), (w + 0.10, d + 0.08, 0.13), stone, bevel=0.04)
    B.box(name + "_corbel_b", (cx, cy, z_top - 0.13), (w + 0.26, d + 0.22, 0.13), stone, bevel=0.04)
    B.box(name + "_cap", (cx, cy, z_top + 0.015), (w + 0.34, d + 0.30, 0.14), stone, bevel=0.05, segments=2)
    B.box(name + "_cap_pitch", (cx, cy, z_top + 0.10), (w + 0.18, d + 0.16, 0.08), stone, bevel=0.035)
    base_z = z_top + 0.13
    for i in range(pot_count):
        if pot_count == 1:
            px, py = cx, cy
        elif pot_count == 2:
            px, py = cx, cy + (-d * 0.22 + i * d * 0.44)
        elif d > w:
            px, py = cx, cy + (-d * 0.29 + i * d * 0.29)
        else:
            px, py = cx + (-w * 0.29 + i * w * 0.29), cy
        pr = pot_radius
        B.lathe(f"{name}_pot{i}", [(pr * 0.82, 0), (pr, 0.045), (pr, 0.09), (pr * 0.82, 0.15), (pr * 0.78, 0.36), (pr, 0.44), (pr * 1.14, 0.48), (pr * 0.87, 0.48)], 16, terracotta, center=(px, py, base_z))
        B.lathe(f"{name}_pot_inner{i}", [(0.0, 0.48), (pr * 0.76, 0.48), (pr * 0.36, 0.470)], 16, dark, center=(px, py, base_z))
        # little clay collar
        B.ring_torus(f"{name}_pot_collar{i}", (px, py, base_z + 0.20), pr * 0.86, 0.018, terracotta, segments=16, sides=6)


# ---------------------------------------------------------------------------
# Flower / herb boxes and foliage
# ---------------------------------------------------------------------------
def bloom(name, tip, r, petal_mat, center_mat, petals=5, size=1.0, seg=7, rings=4, facing=1):
    """Small daisy-like flower made of individual elliptical petals around a boss."""
    rr = r.uniform(0, math.tau)
    for pk in range(petals):
        a = pk * math.tau / petals + rr
        px = tip.x + math.cos(a) * 0.062 * size
        pz = tip.z + math.sin(a) * 0.058 * size
        B.sphere_uv(f"{name}_p{pk}", (px, tip.y + 0.012 * facing, pz), (0.045 * size, 0.020 * size, 0.038 * size), petal_mat, segments=seg, rings=rings)
    B.sphere_uv(name + "_c", (tip.x, tip.y + 0.032 * facing, tip.z), (0.030 * size, 0.026 * size, 0.030 * size), center_mat, segments=seg, rings=rings)


def flowerbox(name, x, y, z, width, seed, kind="flowers", depth=0.28, wood_key="oak", facing=1, height=0.23, side_brackets=True):
    """Oak window trough with iron/wood brackets, soil, stems, leaves and blossoms or herbs/grasses."""
    r = random.Random(seed)
    oak = m(wood_key)
    soil = m("soil")
    stem = m("stem")
    green = m("leaf")
    green2 = m("leaf2")
    yc = y + facing * (depth / 2 + 0.02)
    B.box(name + "_trough", (x, yc, z), (width, depth, height), oak, bevel=0.032, segments=1)
    B.box(name + "_soil", (x, yc, z + height / 2 + 0.004), (width - 0.09, depth - 0.07, 0.035), soil, bevel=0.01)
    B.box(name + "_front_board", (x, yc + facing * (depth / 2 + 0.008), z + 0.025), (width + 0.045, 0.045, height * 0.58), oak, bevel=0.016)
    for k, sx in enumerate((-0.34, 0.0, 0.34)):
        B.box(f"{name}_strap{k}", (x + sx * width, yc + facing * (depth / 2 + 0.038), z + 0.02), (0.045, 0.022, height * 0.78), m("iron"), bevel=0.009)
        for b in (-1, 1):
            B.sphere_uv(f"{name}_stud{k}_{b}", (x + sx * width, yc + facing * (depth / 2 + 0.055), z + 0.02 + b * height * 0.285), (0.016, 0.012, 0.016), m("iron"), segments=7, rings=4)
    if side_brackets:
        for sx in (-1, 1):
            bx = x + sx * width * 0.34
            B.beam(f"{name}_brk{sx}", (bx, y + facing * 0.015, z - 0.34), (bx, yc + facing * depth * 0.30, z - height * 0.40), 0.065, 0.065, oak, bevel=0.014)
            B.beam(f"{name}_brk_web{sx}", (bx, y + facing * 0.03, z - 0.15), (bx, yc + facing * depth * 0.14, z - 0.27), 0.045, 0.05, oak, bevel=0.011)
    top = z + height / 2 + 0.02
    n = max(4, int(width / 0.19))
    petals_keys = ("flower_a", "flower_b", "flower_c", "flower_d")
    for k in range(n):
        fx = x + (k - (n - 1) / 2) * (width - 0.22) / max(1, n - 1) + r.uniform(-0.03, 0.03)
        base = Vector((fx, yc + r.uniform(-depth * 0.18, depth * 0.16), top))
        if kind == "flowers":
            hgt = r.uniform(0.17, 0.36) * (0.78 if k % 3 == 0 else 1.0)
            tip = base + Vector((r.uniform(-0.075, 0.075), facing * r.uniform(0.02, 0.08), hgt))
            B.tube(f"{name}_stem{k}", [base, base.lerp(tip, 0.55), tip], [0.012, 0.009, 0.006], 5, stem)
            for li in range(2):
                at = base.lerp(tip, 0.32 + 0.24 * li)
                s = -1 if (k + li) % 2 else 1
                B.sphere_uv(f"{name}_leaf{k}_{li}", at + Vector((s * 0.052, facing * 0.012, 0.008)), (0.066, 0.024, 0.033), green2 if li else green, segments=6, rings=3)
            blm = m(petals_keys[(k + seed) % 4])
            bloom(f"{name}_bloom{k}", tip, r, blm, m("flower_c"), petals=5, size=r.uniform(0.90, 1.16), seg=6, rings=3, facing=facing)
        elif kind == "herbs":
            # bushy herb clump: several paired leaf pairs and a slim flower spike
            hgt = r.uniform(0.20, 0.38)
            tip = base + Vector((r.uniform(-0.06, 0.06), facing * r.uniform(0.0, 0.07), hgt))
            B.tube(f"{name}_hstem{k}", [base, base.lerp(tip, 0.5), tip], [0.011, 0.009, 0.005], 5, stem)
            for li in range(4):
                at = base.lerp(tip, 0.22 + 0.19 * li)
                s = -1 if (k + li) % 2 else 1
                for side in (-1, 1):
                    B.sphere_uv(f"{name}_hleaf{k}_{li}_{side}", at + Vector((side * 0.048, facing * 0.012, 0.012)), (0.058, 0.022, 0.030), green if (side + li) % 2 else green2, segments=5, rings=3)
            B.sphere_uv(f"{name}_hbud{k}", tip, (0.034, 0.030, 0.062), m(petals_keys[(k + seed) % 4]), segments=6, rings=3)
        else:  # grasses / lavender
            for bi in range(3):
                tip = base + Vector((r.uniform(-0.12, 0.12), facing * r.uniform(0.0, 0.07), r.uniform(0.24, 0.44)))
                B.tube(f"{name}_grain{k}_{bi}", [base + Vector(((bi - 1) * 0.025, 0, 0)), base.lerp(tip, 0.5), tip], [0.010, 0.008, 0.004], 4, stem)
                B.sphere_uv(f"{name}_grainhead{k}_{bi}", tip + Vector((0, 0, -0.015)), (0.022, 0.022, 0.085), m(petals_keys[(k + bi + seed) % 4]), segments=6, rings=4)


def hanging_basket(name, x, y, z, seed, arm_from=(0, 0, 0), basket_mat_key="iron"):
    """Wrought iron bracket with chain, woven-look bowl and trailing foliage."""
    r = random.Random(seed)
    iron = m("iron")
    B.beam(name + "_arm", arm_from, (x, y, z + 0.42), 0.045, 0.05, iron, bevel=0.011)
    B.tube(name + "_scroll", [arm_from, (arm_from[0] + 0.04, arm_from[1] + 0.10, arm_from[2] - 0.15), (x - 0.10, y - 0.04, z + 0.10), (x, y, z + 0.22)], 0.022, 6, iron)
    B.tube(name + "_chain", [(x, y, z + 0.42), (x, y, z + 0.22)], 0.018, 6, iron)
    B.lathe(name + "_bowl", [(0.0, -0.20), (0.12, -0.19), (0.20, -0.10), (0.22, 0.0), (0.24, 0.055), (0.20, 0.055), (0.19, 0.0)], 14, m("terracotta") if basket_mat_key == "terracotta" else m("oak"), center=(x, y, z + 0.02))
    for k in range(9):
        a = k * math.tau / 9 + r.uniform(-0.15, 0.15)
        rr = r.uniform(0.10, 0.25)
        p0 = Vector((x + math.cos(a) * 0.10, y + math.sin(a) * 0.10, z + 0.09))
        p1 = Vector((x + math.cos(a) * rr, y + math.sin(a) * rr, z + r.uniform(0.05, 0.24)))
        pend = Vector((p1.x + r.uniform(-0.05, 0.05), p1.y + r.uniform(-0.05, 0.05), z - r.uniform(0.10, 0.38)))
        B.tube(f"{name}_trail{k}", [p0, p1, p1.lerp(pend, 0.55), pend], [0.014, 0.012, 0.010, 0.006], 5, m("stem"))
        for li, t in enumerate((0.45, 0.75, 1.0)):
            at = p1.lerp(pend, t) if t > 0.1 else p1
            B.sphere_uv(f"{name}_tleaf{k}_{li}", at + Vector((0.02 * (-1) ** li, 0.015, 0)), (0.060, 0.030, 0.040), m("leaf2") if li % 2 else m("leaf"), segments=6, rings=4)
        if k % 2 == 0:
            bloom(f"{name}_bbloom{k}", p1 + Vector((0, 0, 0.02)), r, m(("flower_a", "flower_b", "flower_c", "flower_d")[k % 4]), m("flower_c"), petals=5, size=0.9, seg=6, rings=4, facing=1)


# ---------------------------------------------------------------------------
# Stone skirt / foundation blocks
# ---------------------------------------------------------------------------
def foundation(name, x0, x1, y0, y1, z_bottom, z_top, core_mat_key="stone", block_len=(0.38, 0.66), course_h=0.30, top_courses=2, bevel=0.045):
    """Stone rubble core with individually beveled face blocks and quoin stacks.
    The core reaches z_bottom (below grade) for sloped terrain; face blocks wrap the visible storey."""
    stone = m(core_mat_key)
    r = RNG
    B.box(name + "_core", ((x0 + x1) / 2, (y0 + y1) / 2, (z_bottom + z_top) / 2), (x1 - x0 - 0.08, y1 - y0 - 0.08, z_top - z_bottom), stone, bevel=0.06, segments=1)
    # face blocks from just above ground to z_top; below grade the core continues as a clean stone skirt
    n_courses = max(1, int(round((z_top - 0.04) / course_h)))
    ch = (z_top - 0.04) / n_courses
    for course in range(n_courses):
        zz = 0.04 + (course + 0.5) * ch
        half = ch / 2
        for side in (-1, 1):
            x = x0 - 0.02
            while x < x1 + 0.02:
                ww = r.uniform(*block_len)
                if x + ww > x1 + 0.04:
                    ww = x1 + 0.04 - x
                if ww < 0.12:
                    break
                B.box(f"{name}_fr_{course}_{side}_{x:.1f}", (x + ww / 2, side * (y1 - 0.085) + r.uniform(-0.016, 0.016), zz), (ww - 0.022, 0.22, ch + r.uniform(-0.02, 0.02)), stone, bevel=bevel, rot=(0, 0, r.uniform(-0.012, 0.012)))
                x += ww
        for side in (-1, 1):
            y = y0 - 0.02 + (ch / 2 if course % 2 else 0.0)
            if y > y1:
                continue
            while y < y1 + 0.02:
                ww = r.uniform(*block_len)
                if y + ww > y1 + 0.04:
                    ww = y1 + 0.04 - y
                if ww < 0.12:
                    break
                B.box(f"{name}_fs_{course}_{side}_{y:.1f}", (side * (x1 - 0.085) + r.uniform(-0.016, 0.016), y + ww / 2, zz), (0.22, ww - 0.022, ch + r.uniform(-0.02, 0.02)), stone, bevel=bevel, rot=(0, 0, r.uniform(-0.012, 0.012)))
                y += ww
    # bevelled ground-line belt course
    for side in (-1, 1):
        B.box(f"{name}_belt_y{side}", ((x0 + x1) / 2, side * (y1 - 0.03), 0.02), (x1 - x0 + 0.14, 0.32, 0.14), stone, bevel=0.04)
        B.box(f"{name}_belt_x{side}", (side * (x1 - 0.03), (y0 + y1) / 2, 0.02), (0.32, y1 - y0 + 0.14, 0.14), stone, bevel=0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for k in range(max(2, n_courses)):
                B.box(f"{name}_quoin_{sx}_{sy}_{k}", (sx * (x1 - 0.16 - (k % 2) * 0.035), sy * (y1 - 0.17 - (k % 2) * 0.03), 0.04 + (k + 0.5) * ch * 0.98), (0.50, 0.48, ch * 0.94), stone, bevel=0.058)


# ---------------------------------------------------------------------------
# Finish
# ---------------------------------------------------------------------------
def finish(asset, views, out_dir, seed_note=""):
    """Save editable .blend to phase2/sources, export GLB, render 1024x768 previews."""
    import json
    import shutil
    from pathlib import Path
    phase2 = Path(__file__).resolve().parent.parent
    sources = phase2 / "sources"
    renders = phase2 / "renders"
    sources.mkdir(parents=True, exist_ok=True)
    renders.mkdir(parents=True, exist_ok=True)
    B.SOURCES = sources
    B.RENDERS = renders
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 32
    pre = B.asset_stats()
    print("SOURCE STATS", json.dumps(pre), flush=True)
    B.save_source(asset)
    est, glb = B.export_glb(asset)
    est["source_stats"] = pre
    est["glb_mb"] = round(glb.stat().st_size / (1024 * 1024), 3)
    est["phase"] = "phase2_grass_variants"
    B.write_stats(asset, est)
    print("EXPORT STATS", json.dumps(est), flush=True)
    B.stage_and_render(asset, views, ground_color=(0.20, 0.29, 0.13), sky=(0.36, 0.46, 0.64), exposure=0.12)
    for v in views:
        src = renders / f"{asset}_{v['name']}.png"
        print("render", src, src.exists(), flush=True)
    return est
