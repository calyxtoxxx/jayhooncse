"""Shared authoring helpers for the Candy Kingdom landmark pair (Phase 2)."""
from __future__ import annotations
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent.parent
sys.path.insert(0, str(BENCH))
import bpy
from mathutils import Vector
import atlas_bench as B

PI, TAU = math.pi, math.tau
PHASE = HERE.parent
B.SOURCES = PHASE / "sources"
B.RENDERS = PHASE / "renders"
B.SOURCES.mkdir(parents=True, exist_ok=True)
B.RENDERS.mkdir(parents=True, exist_ok=True)
FONT = r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf"
TEXFOLDER = "phase2_candy_landmarks"


def lighten_text(obj, ratio):
    """Collapse redundant bevel loops on raised lettering to keep the tri budget."""
    if obj is None or ratio >= 1.0:
        return obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("letter_budget", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def lean_text(name, body, location, rotation, size, mat, font_path=FONT, extrude=0.03, res=2, align="CENTER", coll=None, **kwargs):
    """Extruded font geometry with a controlled outline resolution.

    The stock helper tessellates curved outlines at Blender's render default
    (very dense for tall landmark lettering).  This variant sets resolution_u
    explicitly, keeps flat faces free of spike-prone decimation, and performs
    the same weld / UV / parenting steps so the result exports identically.
    """
    import bmesh
    from mathutils import Matrix
    curve = bpy.data.curves.new(name + "_font", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = 0.0
    curve.resolution_u = res
    if font_path and Path(font_path).exists():
        curve.font = bpy.data.fonts.load(str(font_path), check_existing=True)
    obj = bpy.data.objects.new(name, curve)
    (coll or B.CURRENT_COLL).objects.link(obj)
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
    obj.data.materials.append(B._mat(mat))
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    B.box_uv(obj, B.UV_SCALE.get(B._mat(mat).name, 1.0))
    root = bpy.data.objects.get(B.ASSET)
    if root is not None:
        obj.parent = root
    return obj


def finish(NAME, views, ground_color, sun_color, sun_energy=3.0, sky=(0.45, 0.38, 0.58), exposure=0.15):
    stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    B.save_source(NAME)
    export_stats, glb_path = B.export_glb(NAME)
    export_stats["source_stats"] = stats
    B.write_stats(NAME, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    B.stage_and_render(NAME, views, ground_color=ground_color, sun_color=sun_color,
                       sun_energy=sun_energy, sky=sky, exposure=exposure, ground_z=-0.02)


def circle_pts(n, phase=0.0, rx=1.0, rz=1.0):
    return [(math.cos(phase + TAU * k / n) * rx, math.sin(phase + TAU * k / n) * rz) for k in range(n)]


def round_disc(name, origin, radius, depth, mat, normal=(0, 1, 0), up=(0, 0, 1), sides=20, bevel=0.02):
    N = Vector(normal).normalized()
    V = Vector(up)
    V = (V - N * V.dot(N)).normalized()
    U = V.cross(N).normalized()
    return B.extrude_poly(name, circle_pts(sides, rx=radius, rz=radius), depth, mat, origin=origin, U=tuple(U), V=tuple(V), N=tuple(N), bevel=bevel, segments=2)


def macaron(name, pos, r, top, fill, tilt=None):
    """Macaron lying flat if tilt None, else tilted by matrix-like basis."""
    x, y, z = pos
    for k, sz in enumerate((-r * 0.34, r * 0.34)):
        prof = [(0.0, r * 0.30), (r * 0.62, r * 0.255), (r, 0.0), (r * 0.88, -r * 0.13), (r * 0.55, -r * 0.215), (0.0, -r * 0.25)]
        B.lathe(f"{name}_shell{k}", prof, 12, top, center=(x, y, z + sz))
    B.lathe(name + "_ganache", [(0.0, -r * 0.24), (r * 0.94, 0.0), (0.0, r * 0.24)], 12, fill, center=(x, y, z))


def gumdrop(name, pos, r, h, mat):
    x, y, z = pos
    prof = [(0.0, 0.0), (r * 0.88, 0.0), (r, h * 0.06), (r * 0.98, h * 0.24), (r * 0.86, h * 0.46), (r * 0.64, h * 0.70), (r * 0.36, h * 0.88), (r * 0.14, h * 0.97), (0.0, h)]
    B.lathe(name, prof, 14, mat, center=(x, y, z), radial_fn=lambda a, j, zz: 1 + 0.035 * math.cos(8 * a))


def piped_swag(name, center, radius, a0, a1, z_end, z_dip, r, mat, n=11, sides=7, outward=0.06):
    cx, cy, cz = center
    pts, radii = [], []
    for i in range(n):
        t = i / (n - 1)
        a = a0 + (a1 - a0) * t
        sag = math.sin(PI * t)
        rr = radius + outward * sag
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + z_end - (z_end - z_dip) * (sag ** 0.8)))
        radii.append(r * (0.62 + 0.38 * math.sin(PI * t) ** 0.5))
    B.tube(name, pts, radii, sides, mat, smooth=True)


def sugar_sprinkles(name, pos, r, h, mat, count=10, seed=1):
    import random
    rr = random.Random(seed)
    for k in range(count):
        a = rr.uniform(0, TAU)
        t = rr.uniform(0.12, 0.82)
        rad = r * (1.0 - 0.55 * t * t) * 1.02
        x, y, z = pos[0] + math.cos(a) * rad, pos[1] + math.sin(a) * rad, pos[2] + h * t
        B.tube(f"{name}_{k}", [(x, y, z), (x + rr.uniform(-0.035, 0.035), y + rr.uniform(-0.035, 0.035), z + rr.uniform(0.02, 0.045))], rr.uniform(0.012, 0.02), 5, mat, smooth=True)


def lantern(name, hook, body_h, radius, glass, brass, gold, sides=8, drop=0.06):
    """Hanging jewel-box lantern; hook is the point where the loop attaches."""
    x, y, zt = hook
    zt -= drop
    # chain link / loop
    B.ring_torus(name + "_loop", (x, y, zt + drop * 0.5), drop * 0.6, drop * 0.16, gold, segments=12, sides=6, axis="Y")
    # crown cap: stacked turned lid
    B.lathe(name + "_cap", [(0.0, 0.0), (radius * 0.20, 0.0), (radius * 0.42, -body_h * 0.07), (radius * 1.16, -body_h * 0.24), (radius * 1.22, -body_h * 0.29), (radius * 1.08, -body_h * 0.30), (radius * 0.98, -body_h * 0.26), (0.0, -body_h * 0.26)], sides * 2, brass, center=(x, y, zt), smooth=True)
    # faceted glass drum with taper
    z0 = zt - body_h * 0.27
    hh = body_h * 0.62
    prof = [(radius * 0.90, 0.0), (radius * 1.04, hh * 0.14), (radius * 1.02, hh * 0.86), (radius * 0.88, hh), (0.0, hh)]
    B.lathe(name + "_glass", prof, sides, glass, center=(x, y, z0), smooth=False)
    # brass ribs on the corners of the drum
    for k in range(sides):
        a = TAU * k / sides
        B.tube(f"{name}_rib{k}", [(x + math.cos(a) * radius * 0.94, y + math.sin(a) * radius * 0.94, z0 - 0.015), (x + math.cos(a) * radius * 1.07, y + math.sin(a) * radius * 1.07, z0 + hh * 0.16), (x + math.cos(a) * radius * 1.05, y + math.sin(a) * radius * 1.05, z0 + hh * 0.85), (x + math.cos(a) * radius * 0.91, y + math.sin(a) * radius * 0.91, z0 + hh + 0.018)], 0.018, 5, brass, smooth=True)
    # mid band + foot finial
    B.lathe(name + "_foot", [(0.0, -body_h * 0.10), (radius * 0.2, -body_h * 0.09), (radius * 1.02, 0.0), (radius * 1.12, body_h * 0.035), (radius * 1.02, body_h * 0.07), (radius * 0.30, body_h * 0.085), (0.0, body_h * 0.09)], sides * 2, brass, center=(x, y, z0), smooth=True)
    B.sphere_uv(name + "_drop", (x, y, z0 - body_h * 0.125), (radius * 0.26, radius * 0.26, radius * 0.34), gold, segments=10, rings=6)
    # inner flame bud
    B.sphere_uv(name + "_flame", (x, y, z0 + hh * 0.46), (radius * 0.24, radius * 0.24, radius * 0.40), glass, segments=10, rings=6)


def clock_hands_tube(name, points, radii, sides, mat):
    return B.tube(name, points, radii, sides, mat, smooth=True)
