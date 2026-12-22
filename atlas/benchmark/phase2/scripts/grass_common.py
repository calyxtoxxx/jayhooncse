"""Shared construction helpers for the Phase 2 Grass building scripts.

Only geometry/material helpers live here; each build script owns its design,
resets the ATLAS bench, saves its own source/GLB and renders its own plates.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE2 = HERE.parent
BENCH = PHASE2.parent
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import bpy
from mathutils import Vector, Matrix
import atlas_bench as B

# Route bench outputs / texture lookup into our phase2 folders only.
B.TEX = PHASE2 / "textures"
B.SOURCES = PHASE2 / "sources"
B.RENDERS = PHASE2 / "renders"
for _p in (B.SOURCES, B.RENDERS, B.EXPORTS):
    _p.mkdir(parents=True, exist_ok=True)
PI = math.pi
FONT = r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf"
TEXFOLDER = "phase2_grass_build"


def wall_x(name, x0, x1, y, thick, z0, z1, openings, mat, bevel=0.022):
    cur = x0
    for i, (ox0, ox1, oz0, oz1) in enumerate(sorted(openings)):
        if ox0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", ((cur + ox0) / 2, y, (z0 + z1) / 2), (ox0 - cur, thick, z1 - z0), mat, bevel=bevel, segments=1)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", ((ox0 + ox1) / 2, y, (z0 + oz0) / 2), (ox1 - ox0, thick, oz0 - z0), mat, bevel=bevel, segments=1)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", ((ox0 + ox1) / 2, y, (oz1 + z1) / 2), (ox1 - ox0, thick, z1 - oz1), mat, bevel=bevel, segments=1)
        cur = ox1
    if cur < x1 - 1e-4:
        B.box(f"{name}_pier_end", ((cur + x1) / 2, y, (z0 + z1) / 2), (x1 - cur, thick, z1 - z0), mat, bevel=bevel, segments=1)


def wall_y(name, y0, y1, x, thick, z0, z1, openings, mat, bevel=0.022):
    cur = y0
    for i, (oy0, oy1, oz0, oz1) in enumerate(sorted(openings)):
        if oy0 > cur + 1e-4:
            B.box(f"{name}_pier{i}", (x, (cur + oy0) / 2, (z0 + z1) / 2), (thick, oy0 - cur, z1 - z0), mat, bevel=bevel, segments=1)
        if oz0 > z0 + 1e-4:
            B.box(f"{name}_below{i}", (x, (oy0 + oy1) / 2, (z0 + oz0) / 2), (thick, oy1 - oy0, oz0 - z0), mat, bevel=bevel, segments=1)
        if oz1 < z1 - 1e-4:
            B.box(f"{name}_above{i}", (x, (oy0 + oy1) / 2, (oz1 + z1) / 2), (thick, oy1 - oy0, z1 - oz1), mat, bevel=bevel, segments=1)
        cur = oy1
    if cur < y1 - 1e-4:
        B.box(f"{name}_pier_end", (x, (cur + y1) / 2, (z0 + z1) / 2), (thick, y1 - cur, z1 - z0), mat, bevel=bevel, segments=1)


def window(axis, plane, lo, hi, z0, z1, out_dir, frame, stone, glass, cols=2, rows=2,
           name="win", sill=True, cas=0.035, fd=0.095, recess=0.17, bars=None,
           shutters=None, hood=True):
    """Recessed paned casement with true reveals, casing, mullions and stone sill."""
    w, h = hi - lo, z1 - z0
    cx, zm = (lo + hi) / 2, (z0 + z1) / 2
    off = -out_dir * recess
    if axis == "y":
        B.box(name + "_pane", (cx, plane + off, zm), (w - 0.12, 0.035, h - 0.12), glass, bevel=0.008)
        B.box(name + "_rev_top", (cx, plane - out_dir * 0.06, z1 - 0.05), (w, 0.25, 0.10), frame, bevel=0.018)
        B.box(name + "_rev_bot", (cx, plane - out_dir * 0.06, z0 + 0.05), (w, 0.25, 0.10), frame, bevel=0.018)
        for k, xx in enumerate((lo + 0.05, hi - 0.05)):
            B.box(f"{name}_rev_s{k}", (xx, plane - out_dir * 0.06, zm), (0.10, 0.25, h), frame, bevel=0.018)
        for k, xx in enumerate((lo - 0.07, hi + 0.07)):
            B.box(f"{name}_case_s{k}", (xx, plane + cas, zm), (0.135, fd, h + 0.26), frame, bevel=0.022)
        B.box(name + "_lintel", (cx, plane + cas + 0.005, z1 + 0.10), (w + 0.38, fd + 0.035, 0.17), frame, bevel=0.026)
        if hood:
            B.box(name + "_hood", (cx, plane + out_dir * 0.085, z1 + 0.215), (w + 0.55, 0.27, 0.08), frame, bevel=0.022)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (lo + w * k / cols, plane + off + out_dir * 0.035, zm), (0.056, 0.06, h - 0.07), frame, bevel=0.011)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (cx, plane + off + out_dir * 0.035, z0 + h * k / rows), (w - 0.07, 0.06, 0.05), frame, bevel=0.011)
        if sill:
            B.box(name + "_sill", (cx, plane + out_dir * 0.10, z0 - 0.08), (w + 0.40, 0.40, 0.125), stone, bevel=0.032, segments=2)
            B.box(name + "_sill_lip", (cx, plane + out_dir * 0.265, z0 - 0.105), (w + 0.34, 0.08, 0.075), stone, bevel=0.022)
    else:
        B.box(name + "_pane", (plane + off, cx, zm), (0.035, w - 0.12, h - 0.12), glass, bevel=0.008)
        B.box(name + "_rev_top", (plane - out_dir * 0.06, cx, z1 - 0.05), (0.25, w, 0.10), frame, bevel=0.018)
        B.box(name + "_rev_bot", (plane - out_dir * 0.06, cx, z0 + 0.05), (0.25, w, 0.10), frame, bevel=0.018)
        for k, yy in enumerate((lo + 0.05, hi - 0.05)):
            B.box(f"{name}_rev_s{k}", (plane - out_dir * 0.06, yy, zm), (0.25, 0.10, h), frame, bevel=0.018)
        for k, yy in enumerate((lo - 0.07, hi + 0.07)):
            B.box(f"{name}_case_s{k}", (plane + cas, yy, zm), (fd, 0.135, h + 0.26), frame, bevel=0.022)
        B.box(name + "_lintel", (plane + cas + 0.005, cx, z1 + 0.10), (fd + 0.035, w + 0.38, 0.17), frame, bevel=0.026)
        if hood:
            B.box(name + "_hood", (plane + out_dir * 0.085, cx, z1 + 0.215), (0.27, w + 0.55, 0.08), frame, bevel=0.022)
        for k in range(1, cols):
            B.box(f"{name}_mull_v{k}", (plane + off + out_dir * 0.035, lo + w * k / cols, zm), (0.06, 0.056, h - 0.07), frame, bevel=0.011)
        for k in range(1, rows):
            B.box(f"{name}_mull_h{k}", (plane + off + out_dir * 0.035, cx, z0 + h * k / rows), (0.06, w - 0.07, 0.05), frame, bevel=0.011)
        if sill:
            B.box(name + "_sill", (plane + out_dir * 0.10, cx, z0 - 0.08), (0.40, w + 0.40, 0.125), stone, bevel=0.032, segments=2)
            B.box(name + "_sill_lip", (plane + out_dir * 0.265, cx, z0 - 0.105), (0.08, w + 0.34, 0.075), stone, bevel=0.022)


def shingle_plane(label, eave_center, U, upslope, width, length, row_step, col_w, tile_len,
                  materials, seed, thickness=0.034, weights=None, stagger_rows=True):
    """Every roof slate is its own chamfered slab in overlapping staggered courses."""
    r = random.Random(seed)
    U, up = Vector(U).normalized(), Vector(upslope).normalized()
    N = U.cross(up).normalized()
    # Slates always sit on the weather side of the sheathing: make N point up/out.
    if N.z < 0:
        N = -N
    E = Vector(eave_center)
    accum = {m: [[], []] for m in materials}
    weights = weights or ([0.58, 0.24, 0.18] if len(materials) == 3 else [1.0 / len(materials)] * len(materials))
    rows = int(math.ceil((length + 0.05) / row_step))
    for row in range(rows):
        base_v = -0.05 + row * row_step
        stag = 0.5 * col_w if (row % 2 and stagger_rows) else 0.0
        for c in range(int(math.ceil(width / col_w)) + 2):
            u = -width / 2 + (c + 0.5) * col_w + stag + r.uniform(-0.026, 0.026)
            if u < -width / 2 + 0.08 or u > width / 2 - 0.08:
                continue
            lt, ww = tile_len * r.uniform(0.90, 1.05), col_w * r.uniform(0.91, 1.03)
            v0 = base_v + r.uniform(-0.018, 0.018)
            if v0 + lt > length + 0.12:
                lt = max(0.18, length + 0.12 - v0)
            cl = 0.05 * r.uniform(0.7, 1.25)
            poly = [(-ww / 2, 0), (ww / 2, 0), (ww / 2, lt - cl), (ww / 2 - cl, lt), (-ww / 2 + cl, lt), (-ww / 2, lt - cl)]
            m = r.choices(materials, weights=weights, k=1)[0]
            verts, faces = accum[m]
            start = len(verts)
            tilt = r.uniform(-0.025, 0.025)
            for k, nudge in ((0.0, 0.005), (thickness, 0.0)):
                for (uu, vv) in poly:
                    verts.append(tuple(E + U * (u + uu) + up * (v0 + vv + nudge) + N * (0.025 + k + (vv / max(lt, 0.01)) * tilt)))
            n = len(poly)
            faces.append(tuple(start + i for i in range(n - 1, -1, -1)))
            faces.append(tuple(start + n + i for i in range(n)))
            for i in range(n):
                jj = (i + 1) % n
                faces.append((start + i, start + jj, start + n + jj, start + n + i))
    for i, (m, (vv, ff)) in enumerate(accum.items()):
        if vv:
            B.mesh_obj(f"{label}_slates_{i}", vv, ff, m)


def stone_courses(prefix, x0, x1, y0, y1, z0, z1, stone, courses=2, thick=0.25, rng=None, block=(0.34, 0.64), bevel=0.045):
    """Rubble/ashlar plinth courses wrapped round the four sides of a rectangle."""
    rng = rng or random.Random(7)
    ch = (z1 - z0) / courses
    n = 0
    for course in range(courses):
        zz = z0 + (course + 0.5) * ch
        for sy in (1, -1):
            yy = (y1 + 0.045 - thick * 0.5) if sy > 0 else (y0 - 0.045 + thick * 0.5)
            x = x0 - 0.06
            first = True
            while x < x1 + 0.03:
                ww = rng.uniform(*block)
                if first and (course + (sy > 0)) % 2:
                    ww *= 0.55
                first = False
                if x + ww > x1 - 0.16:
                    ww = x1 + 0.06 - x
                B.box(f"{prefix}_fb_{course}_{sy}_{n}", (x + ww / 2, yy, zz),
                      (ww - 0.024, thick, ch + rng.uniform(-0.018, 0.018)), stone, bevel=bevel, segments=1,
                      rot=(0, 0, rng.uniform(-0.01, 0.01)))
                x += ww
                n += 1
        for sx in (1, -1):
            xx = (x1 + 0.045 - thick * 0.5) if sx > 0 else (x0 - 0.045 + thick * 0.5)
            y = y0 + 0.02
            first = True
            while y < y1 - 0.02:
                ww = rng.uniform(*block)
                if first and (course + (sx > 0)) % 2 == 0:
                    ww *= 0.6
                first = False
                if y + ww > y1 - 0.16:
                    ww = y1 - y
                B.box(f"{prefix}_sb_{course}_{sx}_{n}", (xx, y + ww / 2, zz),
                      (thick, ww - 0.024, ch + rng.uniform(-0.018, 0.018)), stone, bevel=bevel, segments=1,
                      rot=(0, 0, rng.uniform(-0.01, 0.01)))
                y += ww
                n += 1


def barrel(name, x, y, z0, h, r, oak, iron, lid=True, hoops=3, sides=20, water=None, tilt=0.0):
    """Bulging coopered barrel with forged hoops and a lid."""
    prof = [(r * 0.80, 0.0), (r * 0.92, h * 0.12), (r * 1.02, h * 0.36), (r * 1.03, h * 0.52),
            (r * 0.97, h * 0.78), (r * 0.86, h * 0.93), (r * 0.80, h)]
    B.lathe(f"{name}_body", prof, sides, oak, center=(x, y, z0), smooth=True)
    for k in range(hoops):
        t = 0.12 + 0.72 * k / max(1, hoops - 1)
        rr = r * (0.94 + 0.10 * math.sin(math.pi * t))
        B.ring_torus(f"{name}_hoop{k}", (x, y, z0 + h * t), rr + 0.012, 0.026, iron, segments=24, sides=7)
    if lid:
        B.lathe(f"{name}_lid", [(0.0, h + 0.02), (r * 0.80, h + 0.02), (r * 0.82, h - 0.03)], sides, oak, center=(x, y, z0), smooth=False)
        for k in range(0, sides, 2):
            a = k * math.tau / sides
            B.box(f"{name}_stave{k}", (x + math.cos(a) * r * 0.84, y + math.sin(a) * r * 0.84, z0 + h * 0.5), (0.024, 0.024, h * 0.94), oak, rot=(0, 0, a), bevel=0.008)
    if water is not None:
        B.lathe(f"{name}_water", [(0.0, h - 0.03), (r * 0.79, h - 0.03)], sides, water, center=(x, y, z0), smooth=False)


def leafy_cluster(name, base, spread, count, leaf_mats, rng, seg=7, rings=4, size=(0.07, 0.03, 0.035), stems=None):
    for k in range(count):
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(0.0, spread)
        p = Vector((base[0] + math.cos(a) * rr, base[1] + math.sin(a) * rr * 0.6, base[2] + rng.uniform(0.02, 0.18)))
        B.sphere_uv(f"{name}_l{k}", p, (size[0] * rng.uniform(0.8, 1.2), size[1], size[2] * rng.uniform(0.8, 1.25)), leaf_mats[k % len(leaf_mats)], segments=seg, rings=rings)


def flowerbox(name, x, y, z, width, oak, soil, stem_mat, greens, blooms, center_mat, seed, depth=0.30, outward=1, tall=0.0):
    """Oak window trough with bracket and individually modelled blooms. +outward = +Y front."""
    r = random.Random(seed)
    B.box(name + "_trough", (x, y + outward * 0.19, z), (width, depth, 0.24), oak, bevel=0.035, segments=1)
    B.box(name + "_soil", (x, y + outward * 0.20, z + 0.115), (width - 0.12, depth - 0.08, 0.035), soil, bevel=0.01)
    B.box(name + "_rim", (x, y + outward * 0.33, z + 0.07), (width + 0.05, 0.055, 0.10), oak, bevel=0.018)
    for sx in (-1, 1):
        B.beam(name + f"_bracket{sx}", (x + sx * width * 0.34, y + outward * 0.02, z - 0.36), (x + sx * width * 0.34, y + outward * 0.32, z - 0.09), 0.07, 0.07, oak, bevel=0.016)
    n = max(5, int(width / 0.17))
    for k in range(n):
        fx = x + (k - (n - 1) / 2) * (width - 0.2) / max(1, n - 1) + r.uniform(-0.035, 0.035)
        base = Vector((fx, y + outward * (0.24 + r.uniform(-0.04, 0.04)), z + 0.13))
        tip = base + Vector((r.uniform(-0.08, 0.08), outward * r.uniform(0.0, 0.09), r.uniform(0.22, 0.42) + tall))
        B.tube(name + f"_stem{k}", [base, base.lerp(tip, 0.52), tip], [0.013, 0.010, 0.006], 5, stem_mat)
        for li in range(2):
            leaf_at = base.lerp(tip, 0.35 + 0.22 * li)
            side = -1 if (k + li) % 2 else 1
            B.sphere_uv(name + f"_leaf{k}_{li}", leaf_at + Vector((side * 0.055, outward * 0.012, 0.01)), (0.065, 0.022, 0.032), greens[li % len(greens)], segments=7, rings=4)
        for pk in range(5):
            a = pk * math.tau / 5 + r.uniform(-0.1, 0.1)
            B.sphere_uv(name + f"_petal{k}_{pk}", tip + Vector((math.cos(a) * 0.07, outward * 0.02, math.sin(a) * 0.065)), (0.056, 0.024, 0.05), blooms[k % len(blooms)], segments=7, rings=4)
        B.sphere_uv(name + f"_heart{k}", tip + Vector((0, outward * 0.045, 0.006)), (0.038, 0.03, 0.038), center_mat, segments=7, rings=4)


def lantern(name, x, y, z, iron, glow, glass_dark=None, arm_from=None, s=1.0):
    """Hanging six-sided iron lantern with pitched cap and emissive panes."""
    B.lathe(name + "_cap", [(0.40 * s, 0.0), (0.32 * s, 0.10 * s), (0.12 * s, 0.19 * s), (0.06 * s, 0.28 * s), (0.03 * s, 0.36 * s)], 6, iron, center=(x, y, z + 0.20 * s), smooth=False)
    B.lathe(name + "_glow", [(0.17 * s, 0.02 * s), (0.27 * s, 0.07 * s), (0.27 * s, 0.39 * s), (0.17 * s, 0.44 * s)], 6, glow, center=(x, y, z - 0.22 * s), smooth=False)
    B.lathe(name + "_base", [(0.02 * s, 0.0), (0.25 * s, 0.04 * s), (0.28 * s, 0.10 * s), (0.24 * s, 0.14 * s)], 6, iron, center=(x, y, z - 0.38 * s), smooth=False)
    for k in range(6):
        a = k * math.tau / 6
        B.beam(f"{name}_bar{k}", (x + math.cos(a) * 0.26 * s, y + math.sin(a) * 0.26 * s, z - 0.40 * s), (x + math.cos(a) * 0.26 * s, y + math.sin(a) * 0.26 * s, z + 0.32 * s), 0.028 * s, 0.028 * s, iron, bevel=0.008)
    B.tube(name + "_chain", [(x, y, z + 0.55 * s), (x, y, z + 0.36 * s)], 0.022 * s, 6, iron)
    if arm_from is not None:
        ax, ay, az = arm_from
        B.beam(name + "_arm", (ax, ay, az), (x, y, z + 0.58 * s), 0.045, 0.055, iron, bevel=0.012)
        B.tube(name + "_scroll", [(ax, ay, az - 0.28), (ax + (x - ax) * 0.25, ay + (y - ay) * 0.25, az - 0.42), (ax + (x - ax) * 0.62, ay + (y - ay) * 0.62, az - 0.34), (ax + (x - ax) * 0.78, ay + (y - ay) * 0.78, az - 0.16), (ax + (x - ax) * 0.58, ay + (y - ay) * 0.58, az - 0.03)], 0.025, 7, iron)


def loaf(name, center, length, radius, mat, rot=(0, 0, 0), cuts=3, seg=14, rings=9):
    """Elongated bread loaf as a scaled UV sphere (optionally with score marks)."""
    B.sphere_uv(name, center, (length * 0.5, radius, radius * 0.82), mat, segments=seg, rings=rings)


def text_light(name, body, location, rotation, size, mat, font_path=FONT, extrude=0.02, bevel=0.006,
               resolution_u=3, bevel_resolution=0, align="CENTER"):
    """Extruded text like atlas_bench.text_mesh but with lighter curve tessellation
    (the stock helper's 75k-triangle lettering dominates otherwise)."""
    curve = bpy.data.curves.new(name + "_font", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = bevel_resolution
    curve.resolution_u = resolution_u
    if font_path and Path(font_path).exists():
        curve.font = bpy.data.fonts.load(str(font_path), check_existing=True)
    obj = bpy.data.objects.new(name, curve)
    B.CURRENT_COLL.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.materials.append(B.MATS[mat] if isinstance(mat, str) else mat)
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    B.box_uv(obj, 1.0)
    root = bpy.data.objects.get(B.ASSET)
    if root is not None:
        obj.parent = root
    return obj
