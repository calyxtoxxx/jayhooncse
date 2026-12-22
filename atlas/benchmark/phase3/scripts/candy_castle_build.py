"""ATLAS Phase 3 - Sugarspire, the Sugar-Queen's palace (Blender 5.3.1).

Run:  blender.exe -b -P atlas/benchmark/phase3/scripts/candy_castle_build.py -- [--no-render]
Local coordinates: X right, +Y front (towards the Candy gate after placement),
Z up, origin at ground centre.  All architecture is generated here as real,
closed meshes with PBR materials sourced from the shared candy texture sets.
"""
from __future__ import annotations
import math
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
sys.path.insert(0, str(BENCH))
import bmesh
import bpy
from mathutils import Vector, Euler, Matrix
import atlas_bench as B

PI, TAU = math.pi, math.tau
NAME = "Phase3_CandyCastle"
ROOT = B.reset(NAME, seed=7331)
RR = random.Random(7331)
SHARED = BENCH / "textures" / "candy"
LOCAL = BENCH / "textures" / "phase3_candy_castle"
FONT = r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf"


def base_mat(name, path, rough, metal=0.0, uv_tile=1.0):
    """Image-backed material sharing one base-colour map (lightweight GLB)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = B._image(path)
    tex.location = (-560, 220)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat.use_backface_culling = True
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


# ---------------------------------------------------------------------------
# Materials (23 total; 9 share the candy library, 2 are palace marble/petal)
# ---------------------------------------------------------------------------
cream = base_mat("CC_frosting_cream", LOCAL / "frosting_cream_basecolor.jpg", 0.42, uv_tile=3.3)
rose = base_mat("CC_frosting_rose", LOCAL / "frosting_rose_basecolor.jpg", 0.42, uv_tile=3.3)
mint = base_mat("CC_frosting_mint", LOCAL / "frosting_mint_basecolor.jpg", 0.42, uv_tile=3.3)
lilac = base_mat("CC_frosting_lilac", LOCAL / "frosting_lilac_basecolor.jpg", 0.42, uv_tile=3.3)
wafer = base_mat("CC_wafer_biscuit", LOCAL / "wafer_biscuit_basecolor.jpg", 0.68, uv_tile=2.4)
cocoa = base_mat("CC_cocoa_biscuit", LOCAL / "cocoa_biscuit_basecolor.jpg", 0.72, uv_tile=2.0)
choco = base_mat("CC_chocolate_wood", LOCAL / "chocolate_wood_basecolor.jpg", 0.55, uv_tile=1.8)
thread = base_mat("CC_sugar_thread", LOCAL / "sugar_thread_basecolor.jpg", 0.25, uv_tile=1.5)
thread_green = base_mat("CC_sugar_thread_green", LOCAL / "sugar_thread_green_basecolor.jpg", 0.25, uv_tile=1.5)
marble = base_mat("CC_sugar_marble", LOCAL / "sugar_marble_basecolor.jpg", 0.26, uv_tile=2.2)
petal = base_mat("CC_petal_porcelain", LOCAL / "petal_porcelain_basecolor.jpg", 0.32, uv_tile=2.0)
gold = B.flat("CC_gold_leaf", (0.90, 0.62, 0.21), rough=0.27, metal=0.68)
brass = B.flat("CC_brass_hardware", (0.74, 0.47, 0.15), rough=0.31, metal=0.70)
glass_warm = B.flat("CC_window_honey", (1.0, 0.62, 0.25), rough=0.18, emit_color=(1.0, 0.48, 0.14), emit_strength=1.15)
glass_rose = B.flat("CC_window_rose", (1.0, 0.42, 0.50), rough=0.16, emit_color=(1.0, 0.26, 0.32), emit_strength=0.80)
glass_dim = B.flat("CC_window_dusk", (0.10, 0.045, 0.09), rough=0.12, metal=0.25)
glass_blue = B.flat("CC_window_amethyst", (0.28, 0.20, 0.52), rough=0.14, emit_color=(0.38, 0.26, 0.72), emit_strength=0.45)
cherry = B.flat("CC_cherry_door", (0.34, 0.025, 0.045), rough=0.16, coat=0.65)
ivory = B.flat("CC_porcelain_ivory", (0.93, 0.88, 0.79), rough=0.26, coat=0.35)
gummy = B.flat("CC_gummy_ruby", (0.62, 0.025, 0.11), rough=0.09, coat=0.9)
banner = B.flat("CC_banner_raspberry", (0.52, 0.055, 0.13), rough=0.68)
iron = B.flat("CC_belfry_bronze", (0.30, 0.175, 0.065), rough=0.34, metal=0.78)
print("materials:", len(B.MATS), flush=True)

# ---------------------------------------------------------------------------
# Batched mesh accumulator
# ---------------------------------------------------------------------------
GROUPS = {}


def add(mat, verts, faces, smooth=False):
    g = GROUPS.setdefault(mat.name, [[], [], []])
    off = len(g[0])
    g[0].extend(tuple(v) for v in verts)
    g[1].extend(tuple(i + off for i in f) for f in faces)
    g[2].extend([smooth] * len(faces))


def flush_groups():
    total_tris = 0
    for matname, (verts, faces, flags) in GROUPS.items():
        obj = B.mesh_obj(f"CC_{matname}", verts, faces, B.MATS[matname], smooth=False, uv_tile=B.UV_SCALE.get(matname, 1.0))
        for p, s in zip(obj.data.polygons, flags):
            p.use_smooth = s
        obj.data.update()
        obj.data.calc_loop_triangles()
        total_tris += len(obj.data.loop_triangles)
    print(f"batched: {len(GROUPS)} material meshes, {total_tris} tris", flush=True)


def box(mat, center, size, rot=None, smooth=False):
    cx, cy, cz = center
    sx, sy, sz = size
    vs = [Vector((x * sx * .5, y * sy * .5, z * sz * .5)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    if rot is not None:
        R = Euler(rot, "XYZ").to_matrix()
        vs = [R @ v for v in vs]
    vs = [(v.x + cx, v.y + cy, v.z + cz) for v in vs]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    add(mat, vs, fs, smooth)


def prism(mat, pts, depth, origin, U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), smooth=False):
    """Closed prism: 2D polygon in (U,V), centred on origin, thickness along N."""
    O, U, V, N = Vector(origin), Vector(U), Vector(V), Vector(N).normalized()
    n = len(pts)
    vs = []
    for sign in (-.5, .5):
        for a, b in pts:
            vs.append(tuple(O + U * a + V * b + N * depth * sign))
    fs = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, j, n + j, n + i))
    add(mat, vs, fs, smooth)


def extrude_z(mat, poly, z0, z1, smooth=False):
    n = len(poly)
    vs = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, j, n + j, n + i))
    add(mat, vs, fs, smooth)


def lathe(mat, prof, segs, center=(0, 0, 0), radial_fn=None, twist=0.0, cap=True, smooth=True, start_angle=0.0, closed=False):
    cx, cy, cz = center
    verts, faces, rings = [], [], []
    for j, (r, z) in enumerate(prof):
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + z))
        else:
            ids = []
            for k in range(segs):
                a = TAU * k / segs + start_angle + twist * j
                rr = r * (radial_fn(a, j, z) if radial_fn else 1.0)
                ids.append(len(verts))
                verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + z))
            rings.append(ids)
    pairs = [(j, (j + 1) % len(rings)) for j in range(len(rings) if closed else len(rings) - 1)]
    for j, j1 in pairs:
        r0, r1 = rings[j], rings[j1]
        if len(r0) == 1 and len(r1) == 1:
            continue
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(r0) == 1:
                faces.append((r0[0], r1[k], r1[k2]))
            elif len(r1) == 1:
                faces.append((r0[k], r0[k2], r1[0]))
            else:
                faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    if cap and not closed:
        if len(rings[0]) > 1:
            faces.append(tuple(reversed(rings[0])))
        if len(rings[-1]) > 1:
            faces.append(tuple(rings[-1]))
    add(mat, verts, faces, smooth)


def sphere(mat, center, radii, segs=12, rings=7, smooth=True):
    if isinstance(radii, (int, float)):
        radii = (radii, radii, radii)
    lathe(mat, [(0, radii[2])] + [(math.sin(PI * j / rings) * 1, math.cos(PI * j / rings) * radii[2]) for j in range(1, rings)] + [(0, -radii[2])], segs, center, smooth=smooth)
    # Above profile has unit radial scale; rescale interior ring x/y by making a dedicated ellipsoid instead.


def ellipsoid(mat, center, radii, segs=12, rings=7, smooth=True):
    # resolution budget: tiny beads do not need full UV-sphere density
    if segs >= 14:
        segs, rings = 10, 6
    elif segs >= 10:
        segs, rings = (4, 3) if max(radii) <= .26 else (6, 4)
    else:
        segs, rings = (4, 3) if max(radii) <= .24 else (6, 4)
    cx, cy, cz = center
    rx, ry, rz = radii
    verts, faces = [], []
    verts.append((cx, cy, cz + rz))
    for j in range(1, rings):
        phi = PI * j / rings
        for k in range(segs):
            th = TAU * k / segs
            verts.append((cx + rx * math.sin(phi) * math.cos(th), cy + ry * math.sin(phi) * math.sin(th), cz + rz * math.cos(phi)))
    bottom = len(verts)
    verts.append((cx, cy, cz - rz))
    for k in range(segs):
        faces.append((0, 1 + k, 1 + (k + 1) % segs))
    for j in range(rings - 2):
        a = 1 + j * segs
        b = a + segs
        for k in range(segs):
            k2 = (k + 1) % segs
            faces.append((a + k, b + k, b + k2, a + k2))
    a = 1 + (rings - 2) * segs
    for k in range(segs):
        faces.append((a + k, bottom, a + (k + 1) % segs))
    add(mat, verts, faces, smooth)


def torus(mat, center, R, r, axis=(0, 0, 1), major=32, minor=8, smooth=True):
    if major > 48:
        major = 40
        minor = min(minor, 5)
    elif major > 16:
        minor = min(minor, 5)
    elif major <= 12:
        minor = min(minor, 3)
    else:
        minor = min(minor, 5)
    C = Vector(center)
    N = Vector(axis).normalized()
    ref = Vector((0, 0, 1)) if abs(N.z) < 0.92 else Vector((1, 0, 0))
    e1 = (ref - N * ref.dot(N)).normalized()
    e2 = N.cross(e1).normalized()
    verts, faces = [], []
    for i in range(major):
        a = TAU * i / major
        radial = e1 * math.cos(a) + e2 * math.sin(a)
        for j in range(minor):
            b = TAU * j / minor
            verts.append(tuple(C + radial * (R + r * math.cos(b)) + N * (r * math.sin(b))))
    for i in range(major):
        i2 = (i + 1) % major
        for j in range(minor):
            j2 = (j + 1) % minor
            faces.append((i * minor + j, i2 * minor + j, i2 * minor + j2, i * minor + j2))
    add(mat, verts, faces, smooth)


def bar(mat, p1, p2, width, depth, up=None, bevel=0.0):
    p1, p2 = Vector(p1), Vector(p2)
    vec = p2 - p1
    if vec.length < 1e-6:
        return
    length = vec.length
    zaxis = vec.normalized()
    upv = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(zaxis.z) < .95 else Vector((0, 1, 0)))
    yaxis = upv - zaxis * upv.dot(zaxis)
    if yaxis.length < 1e-5:
        upv = Vector((1, 0, 0))
        yaxis = upv - zaxis * upv.dot(zaxis)
    yaxis.normalize()
    xaxis = yaxis.cross(zaxis).normalized()
    R = Matrix((xaxis, yaxis, zaxis)).transposed()
    center = (p1 + p2) * .5
    vs = []
    for x in (-.5, .5):
        for y in (-.5, .5):
            for z in (-.5, .5):
                vs.append(tuple(center + R @ Vector((x * width, y * depth, z * length))))
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    add(mat, vs, fs)


def text_fast(name, body, location, rotation, size, mat, font_path=None, extrude=0.03, bevel=0.01, align="CENTER"):
    """Georgia lettering with light curve resolution (keeps the GLB lean)."""
    curve = bpy.data.curves.new(name + "_font", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 0
    curve.resolution_u = 1
    if font_path and Path(font_path).exists():
        curve.font = bpy.data.fonts.load(str(font_path), check_existing=True)
    obj = bpy.data.objects.new(name, curve)
    B.CURRENT_COLL.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.view_layer.objects.active
    obj.data.transform(obj.matrix_world)
    obj.matrix_world = Matrix.Identity(4)
    obj.data.materials.append(B.MATS[mat.name])
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    B.box_uv(obj, 1.0)
    obj.parent = bpy.data.objects.get(B.ASSET)
    return obj


def rounded_rect(cx, cy, hx, hy, r, n=7):
    pts = []
    r = min(r, hx, hy)
    n = min(n, 6)
    for qx, qy, a0 in ((hx - r, hy - r, 0), (-(hx - r), hy - r, PI / 2), (-(hx - r), -(hy - r), PI), (hx - r, -(hy - r), 3 * PI / 2)):
        for i in range(n + 1):
            a = a0 + (PI / 2) * i / n
            pts.append((cx + qx + math.cos(a) * r, cy + qy + math.sin(a) * r))
    return pts


def circle_pts(w, h, n=24, cx=0.0, cz=0.0):
    return [(cx + math.cos(TAU * k / n) * w * .5, cz + math.sin(TAU * k / n) * h * .5) for k in range(n)]


def arch_pts(w, h, style="round", n=12, spring=None):
    if spring is None:
        spring = h - w * .5 if style == "round" else h * .62
    n = min(n, 8)
    right = []
    if style == "round":
        for i in range(n + 1):
            a = (PI / 2) * i / n
            right.append((math.cos(a) * w * .5, spring + math.sin(a) * w * .5))
    else:
        for i in range(n + 1):
            a = (PI / 2) * i / n
            right.append((math.cos(a) * w * .5, spring + math.sin(a) * (h - spring)))
    pts = [(-w * .5, 0.0), (w * .5, 0.0)] + right + [(-x, z) for x, z in reversed(right[:-1])]
    return pts


def base_frame(p, U, N, z):
    return Vector((p[0], p[1], z)), Vector(U).normalized(), Vector(N).normalized()


def pbox(mat, O, U, V, N, u, v, w, h, d):
    """Box in a tangent frame (u right, v up, N outward)."""
    box(mat, tuple(O + U * u + V * v + N * 0), (w, h, d), rot=None) if False else None
    rot = Matrix((U, V, N)).transposed()
    vs = []
    for a in (-.5, .5):
        for b in (-.5, .5):
            for c in (-.5, .5):
                vs.append(tuple(O + U * (u + a * w) + V * (v + b * h) + N * c * d))
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    add(mat, vs, fs)


# ---------------------------------------------------------------------------
# Windows, doors, ornament helpers
# ---------------------------------------------------------------------------
def arch_window(p, U, N, z, w, h, trim=ivory, glassm=glass_warm, style="round",
                bars=(1, 2), depth=0.32, key=gold, sill_mat=gold, glass_proud=0.20):
    """Arched window on a tangent facade frame: layered stone surround,
    inset glass and deep projecting mullions."""
    O = Vector((p[0], p[1], z))
    U, N, V = Vector(U).normalized(), Vector(N).normalized(), Vector((0, 0, 1))
    # order U,V,N must be right handed enough; reconstruct tangent from N x V for consistency
    U = V.cross(N).normalized()
    ow, oh = w + 0.38, h + 0.32
    prism(trim, arch_pts(ow, oh, style), depth, O + N * (depth * .12) + V * (h * .5), U=U, V=V, N=N)
    # inner dark/recess reveal and glass
    prism(choco if glassm != glass_dim else iron, arch_pts(w + .08, h + .06, style), .16,
          O + N * (depth * .12 + depth * .36) + V * (h * .5), U=U, V=V, N=N)
    prism(glassm, arch_pts(w - .06, h - .08, style), .08,
          O + N * (depth * .12 + depth * .5 + .04) + V * (h * .5), U=U, V=V, N=N)
    nfront = depth * .12 + depth * .5 + .105
    spring = (h - w * .5) if style == "round" else h * .62
    vb, nh = bars
    for i in range(vb):
        u = (i + 1) / (vb + 1) * w - w * .5
        if style == "round":
            top = spring + math.sqrt(max(0.0, (w * .5) ** 2 - u * u)) - .18
        else:
            top = spring + (h - spring) * (1 - abs(u) / (w * .5)) ** 0.82 - .15
        bar(gold, O + U * u + V * .06 + N * nfront, O + U * u + V * top + N * nfront, .085, .15, up=N)
    for j in range(nh):
        v = h * (j + 1) / (nh + 1) * (.86 if style == "round" else .92)
        half = w * .5 - .09
        if v > spring:
            if style == "round":
                half = min(half, math.sqrt(max(0.0, (w * .5) ** 2 - (v - spring) ** 2)) - .09)
            else:
                half = min(half, (w * .5) * (1 - ((v - spring) / (h - spring))) ** 1.25 - .09)
        if half > .12:
            bar(gold, O + U * (-half) + V * v + N * nfront, O + U * half + V * v + N * nfront, .075, .14, up=N)
    # sill, keystone and a little piped hood
    if sill_mat is not None:
        pbox(sill_mat, O, U, V, N, 0, -.08, w + .70, .22, depth + .30)
        pbox(ivory, O, U, V, N, 0, -.24, w + .44, .17, depth + .12)
    if key is not None:
        ktop = h + .30
        path = [(0, ktop + .40), (-.23, ktop + .05), (-.14, ktop - .20), (0, ktop - .36), (.14, ktop - .20), (.23, ktop + .05)]
        prism(key, path, .22, O + N * (depth * .62) + V * 0, U=U, V=V, N=N)
    return spring


def rect_window(p, U, N, z, w, h, trim=ivory, glassm=glass_warm, bars=(1, 2), pediment=gold):
    O = Vector((p[0], p[1], z))
    N = Vector(N).normalized()
    V = Vector((0, 0, 1))
    U = V.cross(N).normalized()
    rect = [(-(w + .36) * .5, -.16), ((w + .36) * .5, -.16), ((w + .36) * .5, h + .16), (-(w + .36) * .5, h + .16)]
    prism(trim, rect, .28, O + N * .07 + V * (h * .5), U=U, V=V, N=N)
    prism(choco, [(-w * .5, 0), (w * .5, 0), (w * .5, h), (-w * .5, h)], .14, O + N * .18 + V * (h * .5), U=U, V=V, N=N)
    prism(glassm, [(-(w - .06) * .5, .06), ((w - .06) * .5, .06), ((w - .06) * .5, h - .06), (-(w - .06) * .5, h - .06)],
          .07, O + N * .27 + V * (h * .5), U=U, V=V, N=N)
    vb, nh = bars
    for i in range(vb):
        u = ((i + 1) / (vb + 1) - .5) * w
        bar(gold, O + U * u + V * .08 + N * .32, O + U * u + V * (h - .08) + N * .32, .08, .13, up=N)
    for j in range(nh):
        v = h * (j + 1) / (nh + 1)
        bar(gold, O + U * (-w * .5 + .08) + V * v + N * .32, O + U * (w * .5 - .08) + V * v + N * .32, .07, .12, up=N)
    pbox(gold, O, U, V, N, 0, -.13, w + .66, .22, .66)
    if pediment is not None:
        prism(pediment, [(-w * .5 - .34, h + .32), (w * .5 + .34, h + .32), (0, h + .95)], .30,
              O + N * .14, U=U, V=V, N=N)
        prism(rose, [(-w * .32, h + .40), (w * .32, h + .40), (0, h + .72)], .10,
              O + N * .32, U=U, V=V, N=N)
    return U


def rose_window(center, axis, U, R, glassm=glass_warm, spokes=12, petals=16, trim=ivory):
    C = Vector(center)
    N = Vector(axis).normalized()
    V = Vector((0, 0, 1))
    U = V.cross(N).normalized() if abs(N.z) < .9 else Vector(U).normalized()
    # dark cavity behind glass
    disc = circle_pts(2 * (R + .12), 2 * (R + .12), 36)
    prism(choco, disc, .14, C + N * .12, U=U, V=V, N=N)
    prism(glassm, circle_pts(2 * (R - .12), 2 * (R - .12), 40), .08, C + N * .24, U=U, V=V, N=N)
    # concentric sculpted surrounds
    torus(trim, C + N * .36, R + .12, .32, axis=N, major=44, minor=10)
    torus(gold, C + N * .54, R + .30, .13, axis=N, major=44, minor=7)
    torus(cream, C + N * .38, R * .40, .15, axis=N, major=30, minor=7)
    ellipsoid(gold, tuple(C + N * .44), (.44, .44, .44), 12, 7)
    for i in range(spokes):
        a = TAU * i / spokes
        d = U * math.cos(a) + V * math.sin(a)
        bar(gold, C + N * .38 + d * (R * .40), C + N * .38 + d * (R + .04), .10, .14, up=N)
        if i % 2 == 0:
            torus(gold, C + N * .42 + d * (R * .68), R * .11, .06, axis=N, major=12, minor=5)
    for i in range(petals):
        a = TAU * i / petals
        d = U * math.cos(a) + V * math.sin(a)
        rr = .26 if i % 2 == 0 else .19
        ellipsoid(rose if i % 2 == 0 else porcelain if False else ivory, tuple(C + N * .40 + d * (R + .60)), (rr, rr, rr), 10, 6)
        if i % 4 == 0:
            ellipsoid(gold, tuple(C + N * .52 + d * (R + .85)), (.17, .17, .17), 8, 5)
    return U


def clock_face(center, axis, R, U=(1, 0, 0)):
    C = Vector(center)
    N = Vector(axis).normalized()
    V = Vector((0, 0, 1))
    U = V.cross(N).normalized()
    prism(choco, circle_pts(2 * (R + .30), 2 * (R + .30), 32), .18, C + N * .1, U=U, V=V, N=N)
    prism(ivory, circle_pts(2 * R, 2 * R, 40), .10, C + N * .25, U=U, V=V, N=N)
    torus(gold, C + N * .33, R + .07, .21, axis=N, major=40, minor=9)
    torus(gold, C + N * .32, R * .78, .045, axis=N, major=36, minor=5)
    for i in range(12):
        a = TAU * i / 12
        d = U * math.sin(a) + V * math.cos(a)
        bar(gold if i % 3 == 0 else brass, C + N * .33 + d * (R * .70), C + N * .33 + d * (R * .89), .11 if i % 3 == 0 else .065, .07, up=N)
        if i % 3 == 0:
            ellipsoid(gold, tuple(C + N * .38 + d * (R * 1.02)), (.13, .13, .13), 8, 5)
    # roman-hour hands at ten past ten
    d1 = U * math.cos(math.radians(60)) + V * math.sin(math.radians(60))
    d2 = U * math.cos(math.radians(-30)) + V * math.sin(math.radians(-30))
    bar(iron, C + N * .38, C + N * .38 + d1 * R * .50, .12, .07, up=N)
    bar(iron, C + N * .40, C + N * .40 + d2 * R * .78, .085, .08, up=N)
    ellipsoid(gold, tuple(C + N * .43), (.20, .20, .20), 10, 6)


def baluster(mat, x, y, z0, h, r=.12, segs=10):
    prof = [(0, 0), (.92, 0), (.92, .065), (.46, .16), (.80, .32), (.90, .45), (.45, .62), (.52, .78), (.72, .90), (0, 1.0)]
    lathe(mat, [(a * r, z0 + b * h) for a, b in prof], min(segs, 8), center=(x, y, 0), cap=False, smooth=True)


def balustrade(p1, p2, z, h=1.05, spacing=.52, r=.105, mat=ivory, top=gold, posts=None, post_step=3.0):
    p1, p2 = Vector((p1[0], p1[1], 0)), Vector((p2[0], p2[1], 0))
    d = p2 - p1
    L = d.length
    if L < .2:
        return
    u = d.normalized()
    ang = math.atan2(u.y, u.x)
    mid = (p1 + p2) * .5
    # bottom curb and handrail
    box(mat, (mid.x, mid.y, z + .07), (L, .34, .14), rot=(0, 0, ang))
    box(top, (mid.x, mid.y, z + h + .05), (L + .12, .38, .16), rot=(0, 0, ang))
    box(mat, (mid.x, mid.y, z + h - .14), (L, .21, .12), rot=(0, 0, ang))
    count = max(1, int(L / spacing))
    for i in range(count):
        t = (i + .5) / count
        p = p1.lerp(p2, t)
        baluster(mat, p.x, p.y, z + .14, h - .28, r)
    # decorative little gold beading under top rail
    for i in range(count * 2):
        t = (i + .5) / (count * 2)
        p = p1.lerp(p2, t)
        ellipsoid(gold, (p.x, p.y, z + h - .06), (.075, .075, .075), 8, 5)
    if posts:
        for t in posts:
            p = p1.lerp(p2, t)
            box(mat, (p.x, p.y, z + h * .5 + .18), (.5, .5, h + .35), rot=(0, 0, ang))
            box(top, (p.x, p.y, z + h + .38), (.64, .64, .16), rot=(0, 0, ang))
            lathe(gold, [(0, 0), (.27, 0), (.27, .1), (.17, .17), (.25, .29), (.17, .43), (.07, .52), (0, .64)], 12, center=(p.x, p.y, z + h + .45))


def ring_molding(mat, z, r, profile, segs=48, center=(0, 0, 0), radial_fn=None):
    """profile = [(dr, dz), ...] closed loop around radius r."""
    lathe(mat, [(r + dr, z + dz) for dr, dz in profile], segs, center=center, closed=True, smooth=True, radial_fn=radial_fn)


# ===========================================================================
# 1. STEPPED TERRACE, GRAND STAIR AND TERRACE BALUSTRADES
# ===========================================================================
def build_terrace():
    ccy = 0.4
    tiers = [(14.1, 11.8, 4.4, 0.0, .46, marble),
             (13.6, 11.3, 4.2, .46, .98, rose),
             (13.05, 10.75, 4.05, .98, 1.55, marble),
             (12.5, 10.25, 3.9, 1.55, 2.12, wafer),
             (11.95, 9.75, 3.75, 2.12, 2.65, marble)]
    for i, (hx, hy, r, z0, z1, mat) in enumerate(tiers):
        extrude_z(mat, rounded_rect(0, ccy, hx, hy, r, 6), z0, z1)
        # piped cream/gold rim around each tread edge
        pts = rounded_rect(0, ccy, hx + .035, hy + .035, r + .035, 6)
        pp = pts + [pts[0]]
        for a, b in zip(pp[:-1], pp[1:]):
            bar(gold if i in (0, 4) else ivory, (a[0], a[1], z1 - .07), (b[0], b[1], z1 - .07), .17, .17, up=(0, 0, 1))
        if i > 0:
            # alternating gold pearls around the riser noses
            cnt = 96
            for k in range(0, len(pts), 2):
                x, y = pts[k]
                if y > 9.0 and abs(x) < 7.3:
                    continue
                ellipsoid(gold, (x, y, z1 - .19), (.10, .10, .10), 8, 4)
    # Stair: 14 shallow marble treads with gold nosings and a flared plan.
    n, rise, run, ytop, wtop = 14, 2.65 / 14, 0.43, 10.10, 5.35
    for i in range(n - 1):
        yi = ytop + i * run
        hw = wtop + i * .105 + .02
        zt = 2.65 - (i + 1) * rise
        length = run + .045
        box(marble, (0, yi + length * .5, zt * .5), (2 * hw, length, zt))
        box(gold, (0, yi + .035, zt - .025), (2 * hw + .03, .095, .085))
        box(rose if i % 2 else cocoa, (0, yi + .012, zt - rise * .5), (2 * hw - .20, .05, rise - .04))
    # Sloping wafer cheek walls with marble caps.
    for sx in (-1, 1):
        poly = [(10.12, 2.65), (10.55, 2.65), (16.55, .12), (16.55, 0.0), (15.85, 0.0), (10.12, 2.12)]
        prism(wafer, poly, .72, (sx * 6.0, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0))
        # cap rail follows the slope
        bar(marble, (sx * 6.0, 10.02, 2.72), (sx * 6.0, 16.55, .22), .20, .92, up=(sx, 0, 0))
        bar(gold, (sx * 6.0, 10.02, 2.85), (sx * 6.0, 16.55, .35), .15, .22, up=(sx, 0, 0))
        # stepped buttress blocks below cheek
        for k in range(5):
            t = (k + .5) / 5
            yy = 10.45 + t * 5.75
            zz = 2.62 - t * 2.45
            box(cocoa, (sx * 6.36, yy, max(.12, zz * .5)), (.26, .48, max(.2, zz - .15)))
        # sloped balustrade rail and upright turned balusters
        top0 = Vector((sx * 6.0, 10.55, 3.78))
        top1 = Vector((sx * 6.0, 16.15, 1.30))
        bar(gold, top0, top1, .22, .26, up=(0, 0, 1))
        bar(ivory, top0 + Vector((0, -.1, -.16)), top1 + Vector((0, -.1, -.16)), .13, .25, up=(0, 0, 1))
        nbal = 16
        for k in range(nbal):
            t = (k + .5) / nbal
            yy = 10.55 + t * 5.6
            zbase = 2.78 - t * 2.48
            zh = .86
            baluster(ivory, sx * 6.0, yy, zbase, zh, .125, 10)
        # newel piers with lanterns
        for (yy, zz, hh) in ((10.15, 2.65, 1.38), (16.35, .05, 1.42)):
            box(marble, (sx * 6.0, yy, zz + hh * .5), (.98, .98, hh))
            box(gold, (sx * 6.0, yy, zz + hh + .04), (1.16, 1.16, .15))
            box(cream, (sx * 6.0, yy, zz + hh + .18), (.84, .84, .16))
            # lantern
            lz = zz + hh + .26
            lathe(gold, [(0, 0), (.21, 0), (.18, .10), (.07, .16), (.07, .78), (.20, .84), (.26, .92), (.08, 1.04), (0, 1.12)], 10, center=(sx * 6.0, yy, lz))
            for ang in range(4):
                a = ang * PI / 2 + PI / 4
                bar(brass, (sx * 6.0 + math.cos(a) * .16, yy + math.sin(a) * .16, lz + .17),
                    (sx * 6.0 + math.cos(a) * .16, yy + math.sin(a) * .16, lz + .81), .035, .035)
            lathe(glass_warm, [(.145, .17), (.17, .22), (.17, .76), (.145, .81)], 12, center=(sx * 6.0, yy, lz), cap=False, smooth=False)
    # Terrace perimeter balustrades left and right of the stair.
    for sx in (-1, 1):
        balustrade((sx * 6.65, 9.98), (sx * 11.55, 9.98), 2.65, h=1.08, spacing=.55, posts=(0.0, .5, 1.0))
        balustrade((sx * 11.55, 9.72), (sx * 12.2, 8.95), 2.65, h=1.08, spacing=.55, posts=(0.0, 1.0))
    # Rose-compass medallion in the forecourt marble.
    mcz = 2.662
    lathe(ivory, [(2.25, 0), (2.25, .035), (2.12, .05), (2.12, .06), (0, .06)], 48, center=(0, 8.25, mcz), cap=False)
    torus(gold, (0, 8.25, mcz + .065), 2.13, .09, major=48, minor=8)
    torus(rose, (0, 8.25, mcz + .055), 1.62, .055, major=40, minor=7)
    torus(gold, (0, 8.25, mcz + .065), 1.08, .055, major=36, minor=7)
    # eight-pointed marquetry star
    for k in range(8):
        a = TAU * k / 8
        a1, a2 = a - PI / 8, a + PI / 8
        tip = (math.cos(a) * 2.0, 8.25 + math.sin(a) * 2.0)
        l = (math.cos(a1) * .62, 8.25 + math.sin(a1) * .62)
        r = (math.cos(a2) * .62, 8.25 + math.sin(a2) * .62)
        c = (0.0, 8.25)
        prism(rose if k % 2 == 0 else cocoa, [(tip[0] - 0, tip[1] - 8.25), (r[0], r[1] - 8.25), (0, 0), (l[0], l[1] - 8.25)], .03,
              (c[0], c[1], mcz + .062), U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1))
    ellipsoid(gold, (0, 8.25, mcz + .105), (.34, .34, .11), 16, 6)
    for k in range(16):
        a = TAU * k / 16
        ellipsoid(ivory if k % 2 else gold, (math.cos(a) * 2.30, 8.25 + math.sin(a) * 2.30, mcz + .085), (.095, .095, .07), 8, 5)
    # low rose beds / planter urns at forecourt corners (candy florets, no snow)
    for sx in (-1, 1):
        ux, uy = sx * 3.85, 9.05
        lathe(marble, [(0, 0), (.42, 0), (.46, .13), (.30, .28), (.40, .60), (.56, .86), (.58, .98), (.50, .98), (.42, .80), (.22, .30), (0, .26)], 20, center=(ux, uy, mcz))
        torus(gold, (ux, uy, mcz + .99), .54, .06, major=24, minor=6)
        for k in range(7):
            a = TAU * k / 7
            rr = .27 if k else .0
            ellipsoid(lilac if k % 2 else rose, (ux + math.cos(a) * rr, uy + math.sin(a) * rr, mcz + 1.08 + .06 * (k % 3)), (.22, .22, .18), 10, 6)
        ellipsoid(gold, (ux, uy, mcz + 1.16), (.12, .12, .12), 8, 5)


# ===========================================================================
# 2. ROOF SYSTEM - bell-cast gables with individually modelled shingles
# ===========================================================================
def roof_x(cx, cy, W, D, z0, rise, tile_mats, base_mat=choco, tile_len=.67, row_len=.61,
           thickness=.18, power=1.36, curve=.92, ridge_mat=gold, ridge=True, nsamp=16):
    """Curved gable roof whose ridge runs along X; slopes face +Y and -Y."""
    def P(t, s, y_unused=None):
        return Vector((0, cy + s * (D * .5) * (max(0.0, 1 - t) ** curve), z0 + rise * (t ** power)))

    # closed smooth roof shell
    for s in (1, -1):
        outer, inner = [], []
        for i in range(nsamp + 1):
            t = i / nsamp
            p = P(t, s)
            T = (P(min(1, t + .01), s) - P(max(0, t - .01), s)).normalized()
            N = Vector((0, s * (-T.z) if False else abs(T.z) * 0 + 0, 0))
            # normal from 2D tangent (ty,tz): (s*tz, -s*ty) -> pointing outwards/up
            N = Vector((0, s * T.z, -s * T.y)).normalized()
            for x in (-W * .5, W * .5):
                outer.append((x, p.y + N.y * .02, p.z + N.z * .02))
                inner.append((x, p.y - N.y * (thickness + .10), p.z - N.z * (thickness + .10)))
        n = len(outer)
        vs = outer + inner
        fs = []
        for i in range(nsamp):
            a, b = i * 2, (i + 1) * 2
            fs.append((a, b, b + 1, a + 1))
            fs.append((n + a + 1, n + b + 1, n + b, n + a))
            fs.append((a, n + a, n + b, b))
            fs.append((a + 1, b + 1, n + b + 1, n + a + 1))
        fs.append((0, 1, n + 1, n))
        fs.append(((nsamp) * 2, n + nsamp * 2, n + nsamp * 2 + 1, nsamp * 2 + 1))
        add(base_mat, vs, fs, smooth=True)

    # shingles
    ntile = max(4, int(round(rise * 1.65 / tile_len)))
    nx = max(4, int(W / row_len))
    dx = W / nx
    for s in (1, -1):
        for i in range(ntile):
            t0, t1 = i / ntile, (i + 1) / ntile
            tm = (t0 + t1) * .5
            pm = P(tm, s)
            T = (P(min(1, tm + .01), s) - P(max(0, tm - .01), s)).normalized()
            Xv = Vector((1, 0, 0))
            N = T.cross(Xv).normalized() if s == 1 else Xv.cross(T).normalized()
            chord = (t1 - t0) * D * 1.25 / math.sqrt(1 + (rise / (D * .5)) ** 2)
            # true arc chord across slope
            pA, pB = P(t0, s), P(t1, s)
            chord = (pB - pA).length
            tip = chord * .25
            shift = (pB - pA).normalized() * (chord * .04 * (1 if i % 2 else .6))
            for j in range(nx):
                # stagger every other course like hand-laid fish-scale tiles
                xoff = (dx * .5) if i % 2 else 0.0
                xc = -W * .5 + (j + .5) * dx + xoff
                xc = max(-W * .5 + dx * .5, min(W * .5 - dx * .5, xc))
                halfw = dx * .49
                center = Vector((xc, pm.y, pm.z)) + shift
                mat = tile_mats[(j + 2 * (i // 2)) % len(tile_mats)]
                loc = [(-chord * .5 - tip, 0.0), (-chord * .5 + .025, halfw * .78), (chord * .5, halfw),
                       (chord * .5, -halfw), (-chord * .5 + .025, -halfw * .78)]
                # local path runs tip -> sides -> top; orient with T (+ toward ridge)
                for lay, off in ((0, .0), (1, thickness)):
                    pass
                vs, fs = [], []
                for lay, off in ((0, .0), (1, thickness + .015 * (1 - i / ntile))):
                    for a, b in loc:
                        vs.append(tuple(center + T * a + Xv * b + N * off))
                m = len(loc)
                fs += [tuple(reversed(range(m))), tuple(range(m, 2 * m))]
                for k in range(m):
                    k2 = (k + 1) % m
                    fs.append((k, k2, m + k2, m + k))
                add(mat, vs, fs)
    if ridge:
        # gilded ridge roll with pearl cresting; the tower swallows the centre.
        box(base_mat, (cx, cy, z0 + rise - .03), (W + .25, .7, .42))
        box(ridge_mat, (cx, cy, z0 + rise + .21), (W + .42, .5, .17))
        torus(ridge_mat, (cx, cy, z0 + rise + .27), .22, .11, axis=(0, 1, 0), major=24, minor=6) if False else None
        nx2 = int(W / .72)
        for k in range(nx2 + 1):
            x = cx - W * .5 + k * W / nx2
            ellipsoid(gold if k % 2 == 0 else ivory, (x, cy, z0 + rise + .43), (.155, .155, .19), 8, 5)
        for sx in (-1, 1):
            lathe(gold, [(0, 0), (.26, 0), (.24, .12), (.15, .34), (.18, .58), (.28, .74), (.20, .92), (.07, 1.02), (0, 1.28)], 12,
                  center=(cx + sx * (W * .5 + .08), cy, z0 + rise + .08))
    # eave gutters / piped gold edge
    for s in (1, -1):
        ye = cy + s * D * .5
        box(ivory, (cx, ye, z0 - .06), (W + .3, .32, .28))
        box(gold, (cx, ye + s * .05, z0 - .22), (W + .38, .22, .12))
    # gable walls and bargeboards
    for sx in (-1, 1):
        xg = cx + sx * (W * .5 - .15)
        poly = [(cy - D * .5 + .05, z0 - .3), (cy + D * .5 - .05, z0 - .3), (cy + D * .5 - .05, z0 + .28),
                (cy, z0 + rise + .22), (cy - D * .5 + .05, z0 + .28)]
        prism(wafer if sx > 0 else cream, poly, .42, (xg, 0, 0), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0))
        # decorative gold bargeboard following both curved slopes
        for s in (1, -1):
            prev = None
            for k in range(nsamp + 1):
                t = k / nsamp
                p = P(t, s)
                cur = Vector((cx + sx * (W * .5 + .10), p.y - s * .06, p.z + .14))
                if prev is not None:
                    bar(gold, prev, cur, .26, .24, up=(sx, 0, 0))
                prev = cur
        # rose lights on both gable ends
        rose_window((cx + sx * (W * .5 + .09), cy, z0 + rise * .42), (sx, 0, 0), (0, 1, 0), 1.30, glass_rose if sx > 0 else glass_blue, spokes=10, petals=12)
        # tiny gold sunburst under the gable window
        ellipsoid(gold, (cx + sx * (W * .5 + .20), cy, z0 + rise * .42), (.34, .34, .34), 12, 6)


def build_keep():
    cy = -2.4
    # principal walls and plinth
    extrude_z(cream, rounded_rect(0, cy, 12.5, 8.0, .72, 7), 2.65, 24.0)
    extrude_z(marble, rounded_rect(0, cy, 12.68, 8.18, .78, 7), 2.65, 4.35)
    extrude_z(wafer, rounded_rect(0, cy, 12.56, 8.06, .74, 7), 4.20, 4.58)
    # string courses, cornice stack
    for (hx, hy, r, z0, z1, m) in ((12.64, 8.14, .8, 12.4, 12.78, rose), (12.68, 8.18, .8, 12.05, 12.22, gold),
                                    (12.66, 8.16, .8, 23.05, 23.45, wafer), (12.94, 8.44, .86, 23.45, 23.72, cream),
                                    (13.16, 8.66, .9, 23.72, 24.04, ivory), (13.0, 8.5, .86, 24.04, 24.26, gold)):
        extrude_z(m, rounded_rect(0, cy, hx, hy, r, 7), z0, z1)
    # back elevation: two storeys of arched windows, deep gold mullions
    for floor, (zbase, hh, ww) in enumerate(((6.2, 6.3, 2.0), (14.6, 6.0, 1.95))):
        for i, x in enumerate((-10.3, -7.2, -4.1, 0.0, 4.1, 7.2, 10.3)):
            lit = glass_warm if (i + floor * 2) % 3 != 0 else (glass_rose if (i + floor) % 2 else glass_dim)
            arch_window((x, cy - 8.0), (1, 0, 0), (0, -1, 0), zbase, ww, hh, trim=ivory if floor == 0 else cream,
                        glassm=lit, style="round", bars=(1, 2))
    # buttresses on back and side walls
    for x in (-11.75, -8.85, -5.6, -2.8, 2.8, 5.6, 8.85, 11.75):
        box(wafer, (x, cy - 8.22, 9.2), (.78, .55, 13.1))
        box(marble, (x, cy - 8.3, 3.4), (1.02, .78, 1.5))
        box(gold, (x, cy - 8.28, 15.9), (.92, .68, .22))
        prism(rose, [(-.38, 0), (.38, 0), (.22, .62), (-.22, .62)], .62, (x, cy - 8.23, 15.75), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
    for sx in (-1, 1):
        for y in (-9.3, -6.15, -3.0, .15, 3.3):
            box(wafer, (sx * 12.72, y, 9.3), (.55, .80, 13.3))
            box(marble, (sx * 12.8, y, 3.45), (.80, 1.04, 1.6))
            box(gold, (sx * 12.78, y, 16.06), (.70, .94, .22))
            prism(rose, [(-.4, 0), (.4, 0), (.24, .65), (-.24, .65)], .62, (sx * 12.72, y, 15.9), U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0))
        # side-wall windows in both storeys, facing outward
        for y in (-7.75, -4.75, -.35, 2.5):
            for zbase, hh in ((6.2, 6.1), (14.6, 5.9)):
                lit = glass_warm if (int(abs(y) * 10) + int(zbase)) % 4 == 1 else (glass_dim if RR.random() < .5 else glass_blue)
                arch_window((sx * 12.5, y), (0, 1, 0), (sx, 0, 0), zbase, 1.82, hh, trim=ivory, glassm=lit, style="round", bars=(1, 2))
    # corbel table under the main cornice (front and back)
    for sy in (-1, 1):
        for k in range(38):
            x = -12.1 + k * 24.2 / 37
            box(ivory, (x, cy + sy * 8.12, 22.92), (.32, .38, .44))
            ellipsoid(gold, (x, cy + sy * 8.27, 23.28), (.125, .125, .125), 8, 5)
    # roof - ridge along X, broad shingled front slope facing the gate
    roof_x(0, cy, 25.1, 16.1, 24.12, 11.85, [rose, cream, lilac, cream, rose, mint], tile_len=.92, row_len=.88, power=1.36)
    # chimneys: wafer shafts with gold crown cowls and twisted flues
    for sx, yy in ((1, .55), (-1, .55), (1, -5.35), (-1, -5.35)):
        zz = 30.55
        x = sx * (9.15 if yy > -2 else 9.35)
        lathe(wafer, [(.64, zz - .5), (.62, zz + 2.2), (.56, zz + 4.8), (.48, zz + 5.6)], 8, center=(x, yy, 0), smooth=False)
        for dz, rr, mm in ((2.25, .69, cocoa), (4.7, .64, gold), (5.4, .72, cream), (5.72, .82, gold)):
            ring_molding(mm, zz + dz, rr - .24, [(-.02, 0), (.24, 0), (.28, .10), (.28, .22), (.10, .34), (-.02, .30)], segs=16, center=(x, yy, 0))
        lathe(choco, [(.44, zz + 5.72), (.44, zz + 6.2)], 12, center=(x, yy, 0), cap=True, smooth=True)
        # twisted little flue curl above each chimney
        pts, radii = [], []
        for k in range(26):
            t = k / 25
            a = TAU * 1.5 * t
            rr = .42 * (1 - .55 * t)
            pts.append((x + math.cos(a) * rr, yy + math.sin(a) * rr, zz + 6.05 + t * 1.65))
            radii.append(.20 * (1 - .45 * t))
        B.tube(f"CC_chimney_curl_{sx}_{yy}", pts, radii, 8, thread if sx > 0 else thread_green, smooth=True)
    # tiny scalloped snow-free icicle-free crockets on front eave
    for k in range(43):
        x = -12.2 + k * .58
        if abs(x) < 8.7:
            continue
        prism(rose if k % 2 else ivory, [(-.18, 0), (.18, 0), (.12, .22), (0, .34), (-.12, .22)], .22, (x, cy + 8.2, 24.2), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))


def polar(cx, cy, r, th, z=0.0):
    return (cx + math.cos(th) * r, cy + math.sin(th) * r, z)


def radial_tangent(th):
    return Vector((math.cos(th), math.sin(th), 0)), Vector((-math.sin(th), math.cos(th), 0))


def build_tower():
    cx, cy = 0.0, -1.45
    R = 7.10
    # ---- base hall wall, marble plinth & wafer foot ----
    lathe(cream, [(7.12, 2.65), (7.12, 11.1), (7.10, 26.3), (6.92, 29.7), (6.2, 30.0), (0, 30.0)], 56, center=(cx, cy, 0), cap=False)
    lathe(marble, [(7.36, 2.65), (7.36, 3.12), (7.28, 3.25), (7.22, 3.25), (7.22, 4.22), (7.12, 4.34)], 56, center=(cx, cy, 0), cap=True)
    lathe(wafer, [(7.24, 4.3), (7.24, 5.2), (7.17, 5.28)], 56, center=(cx, cy, 0), cap=False)
    for zz, rr, mm in ((5.2, 7.20, gold), (11.15, 7.15, rose), (11.42, 7.14, gold), (26.55, 7.12, wafer)):
        torus(mm, (cx, cy, zz), rr, .135 if mm == gold else .20, major=48, minor=8)
    # piped pearls below the rose band
    for k in range(48):
        a = TAU * k / 48
        ellipsoid(gold, polar(cx, cy, 7.18, a, 10.82), (.11, .11, .11), 8, 4)
    # vertical wafer pilasters with capitals
    for th_deg in (0, 30, 60, 120, 150, 180, 210, 240, 300, 330):
        th = math.radians(th_deg)
        x, y, _ = polar(cx, cy, R + .04, th)
        box(wafer, (x, y, 15.9), (.92, .58, 21.5), rot=(0, 0, th + PI / 2))
        box(marble, (x, y, 5.45), (1.15, .78, .42), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 26.56), (1.1, .72, .24), rot=(0, 0, th + PI / 2))
        for dz, m, rr in ((0, rose, .18), (0, gold, .115)):
            ph, tg = radial_tangent(th)
            x2, y2, _ = polar(cx, cy, R + .14, th, 26.0 + dz)
            prism(m, [(-.35, 0), (.35, 0), (.22, .65), (-.22, .65)], .57, (x2, y2, 25.95), U=tuple(tg), V=(0, 0, 1), N=tuple(ph))
    # base windows
    specs = [(45, 2.15, 11.0, "lancet", glass_warm), (135, 2.15, 11.0, "lancet", glass_warm),
             (15, 1.82, 10.2, "round", glass_blue), (165, 1.82, 10.2, "round", glass_dim),
             (225, 1.76, 9.8, "round", glass_warm), (315, 1.76, 9.8, "round", glass_dim),
             (270, 2.15, 10.6, "lancet", glass_rose)]
    for th_deg, w, h, style, gm in specs:
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        p = polar(cx, cy, R - .03, th)[:2]
        arch_window(p, tuple(tg), tuple(ph), 14.65 if style == "lancet" else 15.15, w, h, trim=ivory, glassm=gm, style=style, bars=(1, 2))

    # ---- grand arched portal, brass-bound cherry doors ----
    yF = cy + R
    z0 = 2.67
    U, V, N = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))
    O = Vector((0, yF, z0))
    w_out, h_out = 5.95, 9.32
    prism(ivory, arch_pts(w_out, h_out, "round", 22), .62, O + N * .12 + V * (h_out * .5), U=U, V=V, N=N)
    prism(rose, arch_pts(5.46, 9.10, "round", 22), .30, O + N * .42 + V * (9.10 * .5), U=U, V=V, N=N)
    prism(cocoa, arch_pts(4.98, 8.88, "round", 22), .24, O + N * .52 + V * (8.88 * .5), U=U, V=V, N=N)
    # alternating raised rose-and-cream voussoirs on the outer archivolt
    spring_o = h_out - w_out * .5
    Rmid = (w_out * .5 + 2.69) * .5
    for k in range(11):
        a0, a1 = k * PI / 11 + .018, (k + 1) * PI / 11 - .018
        R1, R2 = w_out * .5 - .02, w_out * .5 + .19
        pts = [(math.cos(a0) * R1, spring_o + math.sin(a0) * R1), (math.cos(a0) * R2, spring_o + math.sin(a0) * R2),
               (math.cos(a1) * R2, spring_o + math.sin(a1) * R2), (math.cos(a1) * R1, spring_o + math.sin(a1) * R1)]
        prism(rose if k % 2 == 0 else wafer, pts, .20, O + N * .47, U=U, V=V, N=N)
        am = (a0 + a1) * .5
        ellipsoid(gold, tuple(O + U * (math.cos(am) * (R2 + .10)) + V * (spring_o + math.sin(am) * (R2 + .10)) + N * .44), (.145, .145, .145), 8, 5)
    # gilded hood within the arch
    wd, hd, sd = 4.50, 8.42, 5.42
    wD, hD = 4.32, 8.26
    prism(cherry, arch_pts(wD, hD, "round", 20), .18, O + N * .67 + V * (hD * .5), U=U, V=V, N=N)
    # two leaf outlines with raised gold frame
    springD = hD - wD * .5
    for sx in (-1, 1):
        pts = [(sx * .07, .12), (sx * (wD * .5 - .08), .12), (sx * (wD * .5 - .08), springD)]
        for i in range(1, 13):
            a = (PI / 2) * i / 12
            pts.append((sx * math.cos(a) * (wD * .5 - .08), springD + math.sin(a) * (wD * .5 - .08)))
        # frame strips on each leaf: outer stiles and rails
        for zz in (.25, 1.25, 2.2, springD - .2):
            bar(brass, (sx * .16, yF + .79, z0 + zz), (sx * (wD * .5 - .16), yF + .79, z0 + zz), .11, .10, up=N)
        for xx in (.20, wD * .25, wD * .5 - .17):
            bar(brass, (sx * xx, yF + .79, z0 + .22), (sx * xx, yF + .79, z0 + springD - .1), .105, .10, up=N)
        # diamonds and gilt rosaces on the upper panels
        for zz in (4.42, 6.15):
            cc = Vector((sx * wD * .24, yF + .82, z0 + zz))
            prism(brass, [(0, .35), (.28, 0), (0, -.35), (-.28, 0)], .09, cc, U=U, V=V, N=N)
            ellipsoid(gold, tuple(cc + N * .08), (.14, .14, .14), 10, 6)
            ellipsoid(gummy, tuple(cc + N * .15), (.075, .075, .075), 8, 5)
        # hinges, kickplate, ring pull
        for zz in (.6, 2.2, 3.9, 5.7):
            box(brass, (sx * (wD * .5 - .34), yF + .83, z0 + zz), (.58, .11, .19))
            ellipsoid(gold, (sx * (wD * .5 - .10), yF + .83, z0 + zz), (.085, .10, .10), 8, 5)
        box(brass, (sx * wD * .25, yF + .80, z0 + .63), (wD * .44, .07, .42))
        torus(gold, (sx * .42, yF + .92, z0 + 3.22), .24, .062, axis=(0, 1, 0), major=20, minor=7)
        ellipsoid(brass, (sx * .42, yF + .83, z0 + 3.51), (.20, .08, .23), 12, 6)
    # central astragal and lunette tracery
    box(brass, (0, yF + .84, z0 + springD * .5 + .2), (.20, .15, springD + .25))
    box(gold, (0, yF + .90, z0 + springD + .4), (.34, .15, .36))
    ellipsoid(gummy, (0, yF + .99, z0 + springD + .4), (.17, .12, .17), 10, 6)
    fan_c = O + V * springD + N * .78
    prism(glass_warm, [(math.cos(a) * 1.86, springD + math.sin(a) * 1.86) for a in [i * PI / 16 for i in range(17)]], .075, O + N * .78, U=U, V=V, N=N)
    for k in range(1, 8):
        a = PI * k / 8
        bar(brass, tuple(fan_c + V * .12), tuple(O + U * (math.cos(a) * 1.86) + V * (springD + math.sin(a) * 1.86) + N * .83), .085, .10, up=N)
    prism(brass, circle_pts(.55, .55, 16, 0, springD + .10), .12, O + N * .86, U=U, V=V, N=N)
    ellipsoid(gold, tuple(O + V * (springD + .10) + N * .94), (.20, .20, .20), 10, 6)
    # engaged marble columns with fluted shafts and gold capitals
    for sx in (-1, 1):
        xc, yc = sx * 3.30, yF + .38
        box(marble, (xc, yc, z0 + .30), (1.28, 1.25, .60))
        box(gold, (xc, yc, z0 + .64), (1.16, 1.12, .14))
        lathe(ivory, [(.50, .68), (.56, .76), (.56, .88), (.46, .98), (.45, 1.15), (.45, 6.55), (.53, 6.72), (.61, 6.90), (.61, 7.12), (.40, 7.24), (.40, 7.38)],
              24, center=(xc, yc, z0), radial_fn=lambda a, j, z: 1 + (.055 if 4 <= j <= 5 else 0) * math.cos(8 * a), smooth=True)
        torus(gold, (xc, yc, z0 + 1.25), .47, .065, major=20, minor=6)
        torus(gold, (xc, yc, z0 + 6.62), .50, .07, major=20, minor=6)
        box(marble, (xc, yc, z0 + 7.50), (1.36, 1.30, .21))
        # broken entablature block beside the arch
        box(wafer, (sx * 3.72, yc, z0 + 7.85), (1.42, 1.58, .42))
        box(gold, (sx * 3.72, yc, z0 + 8.10), (1.55, 1.70, .13))
        ellipsoid(rose, (sx * 3.1, yc + .28, z0 + 8.26), (.40, .40, .40), 14, 8)
        ellipsoid(gold, (sx * 3.1, yc + .60, z0 + 8.26), (.18, .18, .18), 10, 6)
    # sign fascia, gilded cartouche and Georgia lettering facing +Y
    ring_molding(wafer, 12.7, R - .05, [(-.08, -.62), (.18, -.58), (.34, -.38), (.36, .0), (.34, .38), (.18, .58), (-.08, .62)], segs=56, center=(cx, cy, 0))
    torus(gold, (cx, cy, 13.25), R + .31, .105, major=52, minor=8)
    torus(gold, (cx, cy, 12.15), R + .31, .105, major=52, minor=8)
    sy = yF + .43
    box(choco, (0, sy + .02, 12.72), (6.75, .38, 1.50))
    box(marble, (0, sy + .19, 12.72), (6.38, .18, 1.20))
    for dz in (-.51, .51):
        box(gold, (0, sy + .30, 12.72 + dz), (6.55, .16, .12))
    for dx in (-3.21, 3.21):
        box(gold, (dx, sy + .30, 12.72), (.14, .16, 1.12))
        ellipsoid(rose, (dx, sy + .32, 12.72), (.22, .16, .22), 10, 6)
    for dx in (-3.50, 3.50):
        ellipsoid(gold, (dx, sy + .12, 12.72), (.17, .17, .17), 10, 6)
    text_fast("CC_sign_SUGARSPIRE", "SUGARSPIRE", (0, sy + .31, 12.70), (PI / 2, 0, PI), 1.02, gold, font_path=FONT, extrude=.04, bevel=.007)

    # ---- corbelled balcony and circular balustrade at 30 m ----
    for k in range(28):
        th = TAU * k / 28
        ph, tg = radial_tangent(th)
        x, y, _ = polar(cx, cy, R + .18, th, 28.8)
        box(cream, (x, y, 28.8), (.48, .72, 1.5), rot=(0, 0, th + PI / 2))
        x2, y2, _ = polar(cx, cy, R + .54, th, 29.15)
        ellipsoid(rose if k % 2 == 0 else gold, (x2, y2, 29.15), (.22, .20, .25), 10, 6)
        x3, y3, _ = polar(cx, cy, R + .06, th, 27.75)
        ellipsoid(gold, (x3, y3, 27.75), (.13, .13, .13), 8, 5)
    ring_molding(wafer, 28.95, R - .1, [(-.05, -.7), (.18, -.55), (.28, -.2), (.30, .25), (.15, .50), (-.05, .60)], segs=56, center=(cx, cy, 0))
    torus(gold, (cx, cy, 29.22), R + .30, .12, major=52, minor=8)
    # balcony floor dressed in marble with a piping of gold
    ring_molding(marble, 30.10, 6.62, [(0, -.58), (.30, -.58), (.72, -.36), (1.32, -.22), (1.94, -.22), (2.02, -.08), (2.02, .16), (1.82, .24), (.10, .24)], segs=60, center=(cx, cy, 0))
    torus(gold, (cx, cy, 30.32), 8.54, .115, major=64, minor=8)
    # curved balustrade
    BR, BZ = 8.22, 30.35
    torus(marble, (cx, cy, BZ + .11), BR, .16, major=64, minor=8)
    torus(rose, (cx, cy, BZ + .96), BR, .085, major=64, minor=8)
    torus(gold, (cx, cy, BZ + 1.15), BR, .14, major=64, minor=9)
    for k in range(64):
        th = TAU * k / 64
        x, y, _ = polar(cx, cy, BR, th)
        if k % 8 == 0:
            # scroll newel pier
            box(ivory, (x, y, BZ + .57), (.44, .44, 1.12), rot=(0, 0, th))
            box(gold, (x, y, BZ + 1.18), (.56, .56, .12), rot=(0, 0, th))
            ellipsoid(gold if k % 16 == 0 else rose, (x, y, BZ + 1.40), (.25, .25, .27), 12, 7)
            ellipsoid(gummy if k % 16 else ivory, (x, y, BZ + 1.66), (.11, .11, .15), 8, 5)
        else:
            baluster(ivory, x, y, BZ + .20, .86, .115, 10)
        ellipsoid(gold, polar(cx, cy, BR, th, BZ + 1.03), (.075, .075, .075), 8, 4)

    # ---- gallery storey: petal-porcelain drum behind a ring of 16 columns ----
    lathe(petal, [(5.70, 30.22), (5.70, 38.95), (5.86, 39.15), (5.86, 39.72), (5.25, 39.72), (5.25, 30.22)], 56, center=(cx, cy, 0), cap=True, smooth=True)
    ring_molding(marble, 30.30, 5.68, [(-.10, 0), (.25, 0), (.42, .12), (.42, .34), (.1, .48), (-.10, .48)], segs=56, center=(cx, cy, 0))
    torus(gold, (cx, cy, 31.12), 5.73, .11, major=48, minor=8)
    for k in range(8):
        th = TAU * k / 8
        ph, tg = radial_tangent(th)
        p = polar(cx, cy, 5.69, th)[:2]
        gm = glass_warm if k in (2, 6, 0, 4) else (glass_rose if k in (1, 5) else glass_blue)
        arch_window(p, tuple(tg), tuple(ph), 32.25, 1.86, 5.35, trim=ivory, glassm=gm, style="round", bars=(1, 2), depth=.30)
    # colonnade
    CR = 6.32
    for k in range(16):
        th = TAU * k / 16 + PI / 16
        x, y, _ = polar(cx, cy, CR, th)
        prof = [(.35, 0), (.35, .15), (.26, .24), (.23, .40), (.20, .46), (.185, 3.5), (.20, 6.65), (.27, 6.82), (.37, 7.02), (.39, 7.28), (.32, 7.40), (.32, 7.56), (0, 7.60)]
        lathe(ivory, prof, 16, center=(x, y, 30.38), radial_fn=lambda a, j, z: 1 + (.055 if 4 <= j <= 5 else 0) * math.cos(8 * a), smooth=True)
        torus(gold, (x, y, 30.58), .345, .055, major=16, minor=6)
        torus(gold, (x, y, 37.78), .355, .06, major=16, minor=6)
        # small scroll brace toward the gallery wall
        bar(brass, (x, y, 37.65), tuple(polar(cx, cy, 5.86, th, 38.55)), .11, .11)
    for zprof_z, mat in ((30.38, None),):
        pass
    torus(rose, (cx, cy, 30.98), CR, .105, major=56, minor=8)
    ring_molding(cream, 38.0, 5.64, [(0, 0), (.82, 0), (1.00, .18), (1.02, .44), (.88, .62), (.90, .98), (1.10, 1.16), (1.12, 1.48), (.95, 1.70), (.55, 1.84), (.10, 1.92), (0, 1.92)], segs=60, center=(cx, cy, 0))
    torus(gold, (cx, cy, 39.38), 6.68, .14, major=60, minor=9)
    torus(gold, (cx, cy, 39.88), 6.77, .11, major=60, minor=8)
    # little pearls in the gallery frieze
    for k in range(48):
        th = TAU * k / 48
        ellipsoid(rose if k % 2 == 0 else ivory, polar(cx, cy, 6.74, th, 39.62), (.145, .145, .145), 10, 5)

    # ---- clock / rose-window stage ----
    lathe(mint, [(5.15, 40.3), (5.15, 41.0), (5.02, 41.3), (4.93, 50.6), (4.78, 51.25), (0, 51.25)], 56, center=(cx, cy, 0), cap=False, smooth=True)
    lathe(mint, [(5.23, 41.25), (5.16, 44.0), (5.10, 47.2), (5.08, 49.7), (5.00, 50.55), (4.92, 50.82)], 56, center=(cx, cy, 0), cap=False, smooth=True)
    for zz in (41.35, 47.3, 49.95, 50.72):
        torus(gold if zz in (41.35, 49.95) else rose, (cx, cy, zz), 5.16 if zz < 49 else 5.04, .115 if zz in (41.35, 49.95) else .16, major=48, minor=8)
    # wafer ribs at diagonals
    for th_deg in (45, 135, 225, 315):
        th = math.radians(th_deg)
        x, y, _ = polar(cx, cy, 5.02, th, 46.0)
        box(wafer, (x, y, 46.0), (.52, .34, 8.9), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 41.75), (.68, .44, .24), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 50.3), (.68, .44, .24), rot=(0, 0, th + PI / 2))
    # grand rose window facing the gate
    fw = (0, cy + 5.09, 46.25)
    rose_window(fw, (0, 1, 0), (1, 0, 0), 2.52, glass_warm, spokes=14, petals=18, trim=ivory)
    # flanking smaller rose lights
    for th_deg, gm, rr in ((30, glass_rose, 1.38), (150, glass_blue, 1.38)):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        c = polar(cx, cy, 5.04, th, 46.3)
        rose_window(c, tuple(ph), tuple(tg), rr, gm, spokes=8, petals=10, trim=ivory)
    # astronomical clocks on the three remaining faces
    for th_deg in (0, 180, 270):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        c = polar(cx, cy, 5.04, th, 46.3)
        clock_face(c, tuple(ph), 1.48)
    # little oval port-holes at diagonals above rose height
    for th_deg in (65, 115, 245, 295):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        p = polar(cx, cy, 4.98, th)[:2]
        rect_window(p, tuple(tg), tuple(ph), 42.0, .62, 1.05, trim=ivory, glassm=glass_warm if th_deg in (65, 115) else glass_dim, bars=(0, 1), pediment=gold)
    # crown cornice
    lathe(wafer, [(5.02, 50.45), (5.28, 50.52), (5.45, 50.66), (5.45, 50.95), (5.22, 51.12), (5.12, 51.25), (5.12, 51.60), (5.42, 51.72), (5.42, 51.95), (5.15, 52.08), (4.55, 52.10), (4.55, 52.35), (0, 52.35)], 56, center=(cx, cy, 0), smooth=True)
    torus(gold, (cx, cy, 50.82), 5.46, .115, major=52, minor=8)
    torus(rose, (cx, cy, 51.85), 5.42, .11, major=52, minor=8)
    for k in range(40):
        th = TAU * k / 40
        ellipsoid(ivory if k % 2 else gold, polar(cx, cy, 5.40, th, 51.48), (.12, .12, .12), 8, 5)

    # ---- belfry: open bronze bell, 12 slender columns, trefoil arches ----
    BD = 4.62
    lathe(choco, [(2.95, 52.08), (3.0, 52.42), (2.72, 52.62), (2.72, 53.25), (2.55, 53.45), (0, 53.45)], 32, center=(cx, cy, 0), smooth=True)
    torus(gold, (cx, cy, 52.58), 2.77, .085, major=36, minor=8)
    # bronze bell with flared lip, clapper and crown
    bell = [(0, 0), (.24, 0), (.30, .12), (.42, .42), (.58, .78), (.74, 1.12), (.9, 1.42), (1.03, 1.55), (1.12, 1.66), (1.06, 1.82), (.88, 1.64), (.67, 1.28), (.44, .82), (.26, .48), (.16, .42), (.10, .66), (0, .78)]
    lathe(iron, bell, 28, center=(cx, cy, 54.72), smooth=True)
    torus(brass, (cx, cy, 56.47), .88, .085, major=28, minor=7)
    torus(brass, (cx, cy, 55.28), .48, .055, major=24, minor=6)
    ellipsoid(gold, (cx, cy, 54.45), (.25, .25, .32), 12, 7)
    ellipsoid(iron, (cx, cy, 54.38), (.14, .14, .28), 10, 6)
    ring_molding(iron, 59.46, 2.55, [(-.1, 0), (.22, 0), (.34, .16), (.34, .42), (.05, .55), (-.1, .55)], segs=32, center=(cx, cy, 0))
    torus(gold, (cx, cy, 60.02), 2.85, .09, major=36, minor=7)
    for k in range(12):
        th = TAU * k / 12
        x, y, _ = polar(cx, cy, BD, th)
        prof = [(.36, 0), (.36, .16), (.26, .26), (.23, .46), (.19, .52), (.17, 3.8), (.19, 7.25), (.25, 7.42), (.36, 7.64), (.38, 7.90), (.30, 8.02), (.30, 8.18), (0, 8.22)]
        lathe(ivory, prof, 12, center=(x, y, 52.10), radial_fn=lambda a, j, z: 1 + (.055 if 4 <= j <= 5 else 0) * math.cos(6 * a), smooth=True)
        torus(gold, (x, y, 52.26), .36, .055, major=14, minor=5)
        torus(gold, (x, y, 59.52), .345, .065, major=14, minor=6)
        # gothic arch tongues springing between neighbouring columns
        th2 = TAU * (k + 1) / 12
        p1, p2 = Vector(polar(cx, cy, BD, th, 58.45)), Vector(polar(cx, cy, BD, th2, 58.45))
        pm = (p1 + p2) * .5
        pa = Vector(polar(cx, cy, BD, th, 59.75))
        pb = Vector(polar(cx, cy, BD, th2, 59.75))
        apex = pm + Vector((0, 0, .78))
        bar(rose, p1, apex, .15, .18)
        bar(rose, p2, apex, .15, .18)
        bar(gold, pa, pb, .14, .21)
        ellipsoid(rose, tuple(apex), (.15, .15, .15), 8, 5)
        # pierced quatrefoil in the spandrel
        torus(ivory, tuple(pm + Vector((0, 0, .12))), .26, .065, axis=(pm.x - cx, pm.y - cy, 0), major=14, minor=6)
    # belfry upper ring / cornice
    ring_molding(cream, 59.2, 4.42, [(0, 0), (.38, 0), (.55, .14), (.58, .40), (.48, .62), (.55, .85), (.82, 1.02), (.86, 1.36), (.52, 1.58), (.08, 1.66), (0, 1.66)], segs=56, center=(cx, cy, 0))
    torus(gold, (cx, cy, 60.24), 4.98, .14, major=56, minor=9)
    torus(rose, (cx, cy, 60.92), 5.24, .12, major=56, minor=8)
    for k in range(36):
        th = TAU * k / 36
        ellipsoid(ivory if k % 3 else gold, polar(cx, cy, 5.25, th, 60.6), (.145, .145, .145), 8, 5)
    # gilded waist band accepting the meringue crown
    ring_molding(gold, 60.98, 4.62, [(0, 0), (.42, 0), (.56, .16), (.56, .40), (.34, .56), (.34, .78), (0, .78)], segs=56, center=(cx, cy, 0))
    # satellite wafer pinnacles with gold buds
    for k in range(8):
        th = TAU * k / 8 + PI / 8
        x, y, _ = polar(cx, cy, 5.18, th)
        lathe(wafer if k % 2 == 0 else ivory, [(.38, 0), (.42, .25), (.30, .48), (.24, 1.2), (.22, 4.0), (.34, 4.2), (.30, 4.45), (.16, 4.7), (.11, 5.85), (.18, 6.02), (.10, 6.20), (.035, 6.85), (0, 7.05)], 8, center=(x, y, 60.55), smooth=False, start_angle=PI / 8)
        torus(gold, (x, y, 61.3), .31, .06, major=12, minor=6)
        ellipsoid(gold, (x, y, 67.65), (.17, .17, .22), 10, 6)
        ellipsoid(rose, (x, y, 61.36), (.13, .13, .13), 8, 5)

    # ---- meringue / onion crown with piped ribs and crown points ----
    crown_prof = [(4.65, 61.45), (5.45, 61.72), (6.02, 62.22), (6.42, 63.0), (6.62, 63.9), (6.62, 64.55), (6.38, 65.45), (5.82, 66.45), (5.02, 67.4), (4.05, 68.25), (3.08, 68.95), (2.28, 69.45), (1.72, 69.9), (1.40, 70.35), (1.30, 70.85), (1.38, 71.20), (1.62, 71.42), (1.48, 71.68), (1.02, 71.86), (0.62, 71.98)]
    def crown_r(j):
        z = crown_prof[j][1]
        return 1.0 + .042 * max(0.15, math.sin(max(0.0, min(PI, (z - 61.4) * PI / 11.0)))) ** .7
    lathe(rose, crown_prof + [(0, 72.0)], 80, center=(cx, cy, 0), radial_fn=lambda a, j, z: 1 + .042 * (math.cos(16 * a) if j < len(crown_prof) - 2 else .3 * math.cos(16 * a)), smooth=True)
    # sixteen soft meringue ribs rising from the collar to the neck
    for k in range(16):
        a = TAU * k / 16
        pts, rad = [], []
        for j in range(2, len(crown_prof) - 2):
            r, z = crown_prof[j]
            rr = r * (1 + .042)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + .02))
            rad.append([.30, .33, .34, .33, .31, .29, .27, .25, .23, .21, .19, .17, .15, .13, .12, .11][min(15, j - 2)] if False else max(.10, .34 * (r / 6.62) ** .55))
        B.tube(f"CC_crown_pipe_{k}", pts, rad, 8, cream if k % 2 == 0 else petal, smooth=True)
    # scalloped piped collars and sugar pearls
    torus(gold, (cx, cy, 61.64), 5.0, .20, major=64, minor=9)
    torus(rose, (cx, cy, 61.80), 5.48, .21, major=64, minor=9)
    torus(gold, (cx, cy, 62.16), 6.02, .115, major=64, minor=8)
    for k in range(16):
        a = TAU * k / 16 + PI / 16
        ellipsoid(gummy, polar(cx, cy, 6.18, a, 62.45), (.24, .24, .26), 12, 7)
        ellipsoid(gold, polar(cx, cy, 6.25, a, 62.42), (.33, .33, .08), 12, 5) if False else None
        ellipsoid(ivory, polar(cx, cy, 6.02, a, 62.02), (.14, .14, .14), 8, 5)
    # crown fleurons around the widest part of the bulb
    for k in range(8):
        th = TAU * k / 8 + PI / 8
        ph, tg = radial_tangent(th)
        base = Vector(polar(cx, cy, 6.38, th, 63.95))
        pts = [(0, 0), (-.34, .34), (-.44, .82), (-.19, .72), (-.24, 1.06), (-.05, .98), (0, 1.62), (.05, .98), (.24, 1.06), (.19, .72), (.44, .82), (.34, .34)]
        prism(gold, pts, .25, base, U=tuple(ph), V=(0, 0, 1), N=tuple(tg))
        ellipsoid(gummy, tuple(base + ph * .16 + Vector((0, 0, .38))), (.17, .17, .17), 10, 6)
        ellipsoid(ivory, tuple(base + ph * .16 + Vector((0, 0, 1.50))), (.11, .11, .11), 10, 6)
    # neck rings and the layered sugar spire
    torus(gold, (cx, cy, 71.55), 1.50, .17, major=36, minor=9)
    torus(rose, (cx, cy, 71.82), 1.14, .13, major=32, minor=8)
    lathe(rose, [(.76, 71.86), (.94, 72.06), (.86, 72.32), (.62, 72.58), (.46, 72.92), (.54, 73.22), (.42, 73.58), (.28, 74.0), (.23, 74.8), (.21, 75.6), (.17, 76.5), (.13, 77.2), (.085, 77.95), (.035, 78.65), (0, 78.95)], 24, center=(cx, cy, 0), smooth=True)
    for zz, rr in ((72.32, .88), (73.22, .55), (74.0, .36), (75.25, .255)):
        torus(gold, (cx, cy, zz), rr, .07 if zz > 73 else .095, major=24, minor=7)
    # four sugar-twist flutes hugging the spire
    for k in range(4):
        pts, rad = [], []
        for i in range(50):
            t = i / 49
            z = 72.45 + t * 5.6
            rr = .62 * (1 - t) ** 1.05 + .16 * t + .08
            a = TAU * 1.15 * t + k * TAU / 4
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z))
            rad.append(.085 * (1 - .55 * t) + .025)
        B.tube(f"CC_spire_twist_{k}", pts, rad, 8, ivory if k % 2 else gold, smooth=True)
    # orb, crossed stars and ruby heart
    ellipsoid(gold, (cx, cy, 79.02), (.34, .34, .34), 16, 9)
    def star(pts_n=8, R1=1.13, R2=.42):
        return [((R1 if i % 2 == 0 else R2) * math.cos(PI * i / pts_n), (R1 if i % 2 == 0 else R2) * math.sin(PI * i / pts_n)) for i in range(pts_n * 2)]
    prism(gold, star(), .20, (cx, cy, 80.15), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
    prism(gold, star(), .20, (cx, cy, 80.15), U=(0, 1, 0), V=(0, 0, 1), N=(-1, 0, 0))
    ellipsoid(gummy, (cx, cy, 80.15), (.30, .30, .30), 16, 9)
    ellipsoid(gold, (cx, cy, 80.76), (.13, .13, .13), 10, 6)


# ===========================================================================
# 3. FRONT GATEHOUSES - brass-bound doors, lit oriels, macaron domes
# ===========================================================================
def build_gatehouses():
    for sx in (-1, 1):
        cx, cy = sx * 10.1, 6.15
        # circular hall with recessed base and flared cornice
        lathe(cream, [(3.02, 2.65), (3.02, 3.15), (2.90, 3.34), (2.87, 5.8), (2.87, 17.3), (3.0, 17.65), (3.0, 18.35), (2.86, 18.85), (0, 18.85)], 40, center=(cx, cy, 0), smooth=True)
        lathe(marble, [(3.13, 2.65), (3.13, 3.02), (3.04, 3.18), (3.04, 4.40), (2.95, 4.55)], 40, center=(cx, cy, 0), smooth=True)
        lathe(wafer, [(3.07, 4.42), (3.07, 5.55), (2.99, 5.68)], 40, center=(cx, cy, 0), cap=False, smooth=True)
        torus(gold, (cx, cy, 5.58), 3.02, .115, major=36, minor=8)
        torus(rose, (cx, cy, 11.9), 2.915, .15, major=40, minor=8)
        torus(gold, (cx, cy, 12.2), 2.92, .09, major=40, minor=7)
        for k in range(20):
            th = TAU * k / 20
            ellipsoid(ivory if k % 2 else gold, polar(cx, cy, 3.04, th, 11.5), (.11, .11, .11), 8, 5)
            ellipsoid(gold, polar(cx, cy, 2.97, th, 6.2), (.075, .075, .075), 8, 4)
        # eight slim wafer pilasters
        for th_deg in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
            th = math.radians(th_deg)
            x, y, _ = polar(cx, cy, 2.925, th, 11.1)
            box(wafer, (x, y, 11.1), (.37, .32, 15.5), rot=(0, 0, th + PI / 2))
            box(marble, (x, y, 6.15), (.52, .44, .30), rot=(0, 0, th + PI / 2))
            box(gold, (x, y, 16.9), (.50, .42, .25), rot=(0, 0, th + PI / 2))
        # grand little arched door on the +Y face
        th = math.radians(90)
        ph, tg = radial_tangent(th)
        p = (cx, cy + 2.86)
        arch_window(p, tuple(tg), tuple(ph), 2.69, 1.86, 4.05, trim=marble, glassm=cherry, style="round", bars=(1, 1))
        # brass pulls and hinges
        for dx in (-.24, .24):
            torus(gold, (cx + dx, cy + 3.48, 4.78), .115, .034, axis=(0, 1, 0), major=16, minor=6)
            ellipsoid(brass, (cx + dx, cy + 3.42, 4.93), (.09, .055, .11), 10, 5)
        box(brass, (cx, cy + 3.43, 3.08), (1.62, .07, .30))
        # stained-glass windows
        wspecs = [(90, 9.15, 1.58, 5.75, "round", glass_warm, ivory), (0, 10.15, 1.25, 4.5, "lancet", glass_blue, cream),
                  (180, 10.15, 1.25, 4.5, "lancet", glass_warm, cream), (45, 10.3, 1.12, 4.0, "lancet", glass_rose, ivory),
                  (135, 10.3, 1.12, 4.0, "lancet", glass_blue, ivory), (225, 9.0, 1.30, 4.8, "round", glass_warm, cream),
                  (315, 9.0, 1.30, 4.8, "round", glass_dim, cream), (270, 9.9, 1.35, 4.6, "lancet", glass_warm, ivory)]
        for th_deg, zb, w, h, style, gm, trim in wspecs:
            th = math.radians(th_deg)
            ph, tg = radial_tangent(th)
            p = polar(cx, cy, 2.84, th)[:2]
            arch_window(p, tuple(tg), tuple(ph), zb, w, h, trim=trim, glassm=gm, style=style, bars=(1, 2), depth=.28)
        # dome cornice
        for mat, zz, prof in ((wafer, 17.35, [(-.08, 0), (.20, 0), (.27, .17), (.27, .36), (.04, .48), (-.08, .48)]),):
            ring_molding(mat, zz, 2.9, prof, segs=44, center=(cx, cy, 0))
        ring_molding(cream, 17.98, 2.92, [(0, 0), (.30, 0), (.42, .14), (.42, .34), (.18, .46), (.02, .46)], segs=44, center=(cx, cy, 0))
        torus(gold, (cx, cy, 18.52), 3.25, .115, major=44, minor=8)
        # petal-pink oriel drum with a ring of glowing portholes
        lathe(petal, [(2.86, 18.82), (3.05, 19.05), (3.05, 22.35), (2.92, 22.62), (2.55, 22.66), (2.55, 18.82)], 44, center=(cx, cy, 0), cap=True, smooth=True)
        torus(gold, (cx, cy, 19.12), 3.10, .10, major=44, minor=8)
        torus(rose, (cx, cy, 22.42), 3.06, .105, major=44, minor=8)
        for k in range(10):
            th = TAU * k / 10 + PI / 10
            ph, tg = radial_tangent(th)
            p = polar(cx, cy, 3.02, th)[:2]
            gm = glass_warm if k % 3 != 0 else glass_rose
            arch_window(p, tuple(tg), tuple(ph), 19.55, .74, 2.0, trim=ivory, glassm=gm, style="round", bars=(0, 1), depth=.22)
        # the macaron dome: fluted meringue shell, three piped collars, finial
        dome = [(2.90, 22.55), (3.30, 22.68), (3.50, 22.96), (3.54, 23.30), (3.44, 23.72), (3.18, 24.18), (2.78, 24.68), (2.30, 25.15), (1.78, 25.58), (1.25, 25.93), (.78, 26.19), (.38, 26.36), (0, 26.42)]
        lathe(mint if sx > 0 else lilac, dome, 70, center=(cx, cy, 0), radial_fn=lambda a, j, z: 1 + .042 * (0.35 + .65 * math.sin(PI * j / 12)) * math.cos(14 * a), smooth=True)
        for k in range(14):
            a = TAU * k / 14
            pts, rad = [], []
            for j in range(2, 11):
                r, z = dome[j]
                rr = r * 1.042
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z + .015))
                rad.append(max(.055, .135 * r / 3.5))
            B.tube(f"CC_macaron_rib_{sx}_{k}", pts, rad, 7, ivory if k % 2 else rose, smooth=True)
        for zz, rr, r, mm in ((23.14, 3.555, .16, cream), (23.75, 3.43, .13, rose), (24.62, 2.86, .105, gold), (25.45, 1.98, .085, ivory)):
            torus(mm, (cx, cy, zz), rr, r, major=44, minor=8)
        for k in range(20):
            a = TAU * k / 20
            ellipsoid(gold if k % 2 else gummy, polar(cx, cy, 3.56, a, 23.17), (.14, .14, .14), 8, 5)
        lathe(gold, [(.32, 26.25), (.44, 26.42), (.42, 26.64), (.27, 26.82), (.20, 27.15), (.26, 27.34), (.28, 27.52), (.18, 27.72), (.06, 27.90), (0, 28.38)], 16, center=(cx, cy, 0), smooth=True)
        ellipsoid(gummy, (cx, cy, 26.88), (.30, .30, .30), 14, 8)


def star_pts(n, R1, R2):
    return [((R1 if i % 2 == 0 else R2) * math.cos(PI * i / n), (R1 if i % 2 == 0 else R2) * math.sin(PI * i / n)) for i in range(2 * n)]


def banner_at(cx, cy, rr, th_deg, ztop, w, h, mat=banner, emblem=True):
    th = math.radians(th_deg)
    ph, tg = radial_tangent(th)
    N, U, V = ph, tg, Vector((0, 0, 1))
    O = Vector(polar(cx, cy, rr, th, ztop))
    pts = [(-w * .5, 0), (w * .5, 0), (w * .5, -h * .56), (w * .5, -h + .72), (0, -h), (-w * .5, -h + .72), (-w * .5, -h * .56)]
    prism(mat, pts, .075, O + N * .06 + V * (-h * .5), U=U, V=V, N=N)
    # gold edging and swallow-tail borders
    for s in (-1, 1):
        bar(gold, O + U * (s * (w * .5 - .035)) + N * .105, O + U * (s * (w * .5 - .035)) + V * (-h + .74) + N * .105, .07, .07, up=N)
        bar(gold, O + U * (s * (w * .5 - .06)) + V * (-h + .76) + N * .105, O + V * (-h + .04) + U * (s * .06) + N * .105, .075, .075, up=N)
        ellipsoid(gold, tuple(O + U * (s * (w * .5 + .13)) + V * .05 + N * .13), (.14, .14, .14), 10, 6)
    bar(gold, O - U * (w * .5 + .24) + V * .06 + N * .12, O + U * (w * .5 + .24) + V * .06 + N * .12, .105, .11, up=N)
    ellipsoid(gold, tuple(O + V * (-h - .05) + N * .09), (.17, .17, .22), 10, 6)
    ellipsoid(gummy, tuple(O + V * (-h + .13) + N * .11), (.10, .10, .12), 8, 5)
    if emblem:
        cc = O + V * (-h * .42) + N * .13
        prism(gold, star_pts(5, .43, .18), .055, cc, U=U, V=V, N=N)
        cc2 = O + V * (-h * .66) + N * .12
        ellipsoid(cream, tuple(cc2 + U * .16), (.075, .075, .075), 8, 5)
        ellipsoid(cream, tuple(cc2 + U * -.16), (.075, .075, .075), 8, 5)
        bar(gold, cc2 + U * .045 + N * .03, cc2 + U * .045 + V * .22 + N * .03, .055, .055, up=N)
        bar(gold, cc2 + U * -.045 + N * .03, cc2 + U * -.045 + V * .22 + N * .03, .055, .055, up=N)


def build_banners():
    for th in (71.5, 108.5):
        banner_at(0, -1.45, 7.68, th, 17.8, 1.32, 6.7)
    for sx in (-1, 1):
        banner_at(sx * 10.1, 6.15, 3.12, 90 - sx * 40, 17.15, .92, 4.35, mat=banner)


# ===========================================================================
# 4. REAR CORNER TOWERS - twisted candy-cane spires
# ===========================================================================
def build_rear_twist_towers():
    for sx in (-1, 1):
        cx, cy = sx * 10.9, -9.0
        lathe(cream, [(3.28, 2.65), (3.28, 5.9), (3.12, 6.25), (3.08, 12.0), (3.05, 20.6), (3.16, 20.9), (3.16, 23.1), (3.12, 27.5), (3.14, 27.8), (3.14, 34.2), (3.34, 34.65), (3.50, 34.9), (3.50, 35.25), (3.05, 35.5), (0, 35.5)], 44, center=(cx, cy, 0), smooth=True)
        lathe(marble, [(3.38, 2.65), (3.38, 3.03), (3.28, 3.17), (3.28, 4.5), (3.18, 4.62)], 44, center=(cx, cy, 0), smooth=True)
        lathe(wafer, [(3.32, 4.58), (3.32, 5.8), (3.20, 6.0)], 44, center=(cx, cy, 0), cap=False, smooth=True)
        for zz, rr, r, mm in ((5.9, 3.19, .13, gold), (20.72, 3.16, .17, rose), (21.05, 3.17, .10, gold), (27.5, 3.14, .15, rose), (27.8, 3.14, .09, gold), (34.25, 3.15, .13, gold)):
            torus(mm, (cx, cy, zz), rr, r, major=44, minor=8)
        # engaged pilasters
        for th_deg in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
            th = math.radians(th_deg)
            x, y, _ = polar(cx, cy, 3.13, th, 20.2)
            box(wafer, (x, y, 20.2), (.40, .34, 27.7), rot=(0, 0, th + PI / 2))
            box(marble, (x, y, 6.3), (.58, .48, .32), rot=(0, 0, th + PI / 2))
            box(gold, (x, y, 13.2), (.5, .42, .22), rot=(0, 0, th + PI / 2))
            box(gold, (x, y, 33.8), (.5, .42, .22), rot=(0, 0, th + PI / 2))
        # two tiers of tall windows on all eight faces
        for th_deg in (0, 45, 90, 135, 180, 225, 270, 315):
            th = math.radians(th_deg)
            ph, tg = radial_tangent(th)
            for zb, w, h, style, gm in ((8.0, 1.54, 5.6, "lancet", glass_warm if (th_deg + int(sx)) % 90 == 0 else glass_blue),
                                        (16.1, 1.56, 5.7, "round", glass_rose if (th_deg + int(sx)) % 3 == 0 else (glass_dim if (th_deg // 45) % 2 else glass_warm))):
                if (th_deg, zb) in ((90, 8.0), (90, 16.1)):
                    gm = glass_warm
                p = polar(cx, cy, 3.02, th)[:2]
                arch_window(p, tuple(tg), tuple(ph), zb, w, h, trim=ivory, glassm=gm, style=style, bars=(1, 2), depth=.27)
        # corbel crown below lantern
        for k in range(16):
            th = TAU * k / 16
            x, y, _ = polar(cx, cy, 3.22, th, 34.45)
            box(cream, (x, y, 34.45), (.36, .52, .85), rot=(0, 0, th + PI / 2))
            ellipsoid(rose if k % 2 else gold, polar(cx, cy, 3.52, th, 34.82), (.17, .15, .20), 8, 5)
        torus(gold, (cx, cy, 35.26), 3.28, .14, major=44, minor=8)
        # open lantern storey
        lathe(petal, [(2.66, 35.25), (2.66, 39.95), (2.85, 40.15), (2.85, 40.55), (2.45, 40.65), (2.45, 35.25)], 40, center=(cx, cy, 0), cap=True, smooth=True)
        torus(rose, (cx, cy, 35.62), 2.68, .11, major=40, minor=8)
        torus(gold, (cx, cy, 40.25), 2.86, .14, major=40, minor=8)
        for k in range(8):
            th = TAU * k / 8 + PI / 8
            ph, tg = radial_tangent(th)
            p = polar(cx, cy, 2.65, th)[:2]
            arch_window(p, tuple(tg), tuple(ph), 36.45, 1.24, 3.05, trim=ivory, glassm=glass_warm if k % 2 == 0 else glass_rose, style="lancet", bars=(1, 1), depth=.25)
            # tiny buttress pilaster between lights
            x, y, _ = polar(cx, cy, 2.69, th + PI / 8, 37.8)
            box(ivory, (x, y, 37.8), (.28, .26, 4.55), rot=(0, 0, th + PI / 8 + PI / 2))
        torus(gold, (cx, cy, 40.58), 2.55, .13, major=36, minor=8)
        # twisted spire core & six candy-cane ropes
        h_spire, z_spire, r0 = 13.2, 40.55, 2.50
        prof = []
        for i in range(15):
            t = i / 14
            prof.append((max(.03, r0 * (1 - t) ** 1.04 + .03), z_spire + t * h_spire))
        prof.append((0, z_spire + h_spire + .04))
        lathe(choco, prof, 28, center=(cx, cy, 0), smooth=True)
        for k in range(6):
            pts, rad = [], []
            turns = 2.55
            off = TAU * k / 6 + (0.0 if sx > 0 else PI / 6)
            for i in range(62):
                t = i / 61
                a = off + TAU * turns * t
                rr = (r0 + .06) * (1 - t) ** 1.05 + .10
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, z_spire + t * h_spire + .02))
                rad.append(max(.035, .44 * (1 - t) ** .82 + .05))
            B.tube(f"CC_twist_{sx}_{k}", pts, rad, 8, thread if k % 2 == 0 else ivory, smooth=True, twist=0.0)
        # gold collar, bud and needle finial
        ring_molding(gold, 40.56, 2.52, [(0, 0), (.23, 0), (.27, .15), (.24, .38), (.02, .58), (-.12, .52)], segs=36, center=(cx, cy, 0))
        lathe(gold, [(.44, 53.55), (.54, 53.78), (.46, 54.02), (.28, 54.22), (.20, 54.50), (.29, 54.68), (.30, 54.90), (.18, 55.12), (.06, 55.32), (0, 55.78)], 16, center=(cx, cy, 0), smooth=True)
        ellipsoid(gummy, (cx, cy, 54.30), (.32, .32, .32), 14, 8)
        # gilded orbital hoop around the spire (signature candy twirl)
        torus(gold, (cx, cy, 44.0), 2.05, .085, major=36, minor=7)
        for k in range(8):
            a = TAU * k / 8
            ellipsoid(gold, polar(cx, cy, 2.05, a, 44.0), (.14, .14, .14), 8, 5)


# ===========================================================================
# 5. CHAPEL-LIKE LANCET TOWER on the right flank
# ===========================================================================
def build_chapel():
    cx, cy = 12.35, -1.3
    # octagonal wafer shaft
    lathe(wafer, [(2.95, 2.65), (2.96, 4.1), (2.78, 4.5), (2.56, 34.2), (2.66, 36.4), (2.66, 37.45), (2.86, 37.62), (2.86, 38.15), (2.55, 38.30), (0, 38.30)], 8, center=(cx, cy, 0), smooth=False, start_angle=PI / 8)
    lathe(marble, [(3.04, 2.65), (3.04, 3.08), (2.92, 3.27), (2.92, 4.3), (2.78, 4.55)], 8, center=(cx, cy, 0), smooth=False, start_angle=PI / 8)
    # corner piers / chamfer ribs
    for k in range(8):
        th = TAU * k / 8 + PI / 8
        x, y, _ = polar(cx, cy, 2.48, th, 20.7)
        box(ivory, (x, y, 20.7), (.32, .30, 32.5), rot=(0, 0, th + PI / 2))
        box(marble, (x, y, 5.0), (.56, .5, .42), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 11.3), (.45, .4, .24), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 20.7), (.45, .4, .24), rot=(0, 0, th + PI / 2))
        box(gold, (x, y, 29.6), (.45, .4, .24), rot=(0, 0, th + PI / 2))
        box(rose, (x, y, 35.8), (.48, .42, .3), rot=(0, 0, th + PI / 2))
        # satellite pinnacle
        px, py, _ = polar(cx, cy, 2.62, th, 38.1)
        lathe(ivory, [(.36, 0), (.40, .22), (.27, .42), (.20, 1.4), (.20, 3.2), (.30, 3.36), (.26, 3.58), (.13, 3.85), (.075, 5.0), (.13, 5.13), (.05, 5.34), (0, 5.85)], 8, center=(px, py, 0), smooth=False, start_angle=PI / 8)
        torus(gold, (px, py, 39.4), .24, .055, major=12, minor=6)
        ellipsoid(gold, (px, py, 44.12), (.15, .15, .20), 10, 6)
    # tall lancet windows and rose lights
    for th_deg in (0, 45, 90, 135, 270, 315):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        if th_deg == 45:
            specs = [(6.2, 1.34, 7.3, glass_warm), (16.1, 1.38, 8.3, glass_rose), (27.3, 1.26, 6.8, glass_warm)]
        elif th_deg in (0, 90):
            specs = [(8.3, 1.30, 6.8, glass_blue if th_deg == 0 else glass_warm), (17.4, 1.34, 8.0, glass_warm if th_deg == 0 else glass_blue), (27.8, 1.22, 6.4, glass_dim)]
        else:
            specs = [(8.8, 1.26, 6.3, glass_dim if th_deg == 135 else glass_rose), (17.9, 1.28, 7.5, glass_warm if th_deg == 315 else glass_dim), (27.7, 1.16, 6.0, glass_warm if th_deg == 270 else glass_blue)]
        for zb, w, h, gm in specs:
            p = polar(cx, cy, 2.48, th)[:2]
            arch_window(p, tuple(tg), tuple(ph), zb, w, h, trim=ivory, glassm=gm, style="lancet", bars=(1, 3), depth=.31)
        # small rose oculus high in the gable-face
        if th_deg in (45, 0, 90, 270, 315):
            c = polar(cx, cy, 2.33, th, 35.2)
            rose_window(c, tuple(ph), tuple(tg), .62, glass_rose if th_deg == 45 else glass_warm, spokes=6, petals=8, trim=ivory)
    # cornice stack
    lathe(wafer, [(2.52, 34.1), (2.76, 34.28), (2.82, 34.55), (2.82, 34.86), (2.56, 35.05), (2.58, 36.45), (2.86, 36.60), (2.86, 37.02), (2.78, 37.20), (2.92, 37.48), (2.92, 37.92), (2.60, 38.15), (0, 38.15)], 8, center=(cx, cy, 0), smooth=False, start_angle=PI / 8)
    torus(gold, (cx, cy, 34.66), 2.69, .105, major=24, minor=8)
    torus(rose, (cx, cy, 37.0), 2.69, .10, major=24, minor=8)
    torus(gold, (cx, cy, 37.86), 2.62, .115, major=24, minor=8)
    # slender octagonal spire, gold-trimmed ribs & lucarnes
    spire = [(2.55, 38.10), (2.28, 40.1), (1.88, 42.5), (1.46, 44.9), (1.06, 47.3), (.72, 49.6), (.42, 51.4), (.20, 52.7), (.035, 53.5), (0, 53.8)]
    lathe(wafer, spire, 8, center=(cx, cy, 0), smooth=False, start_angle=PI / 8)
    # horizontal sugar-crystal bands down the spire (ever-decreasing octagons)
    for i in range(1, len(spire) - 1):
        r, z = spire[i]
        if r < .18:
            continue
        ring_r = r / math.cos(PI / 8) + .025
        torus(gold if i in (1, 3, 5) else rose, (cx, cy, z - .06), ring_r, .075 if i < 4 else .055, major=8, minor=6)
    for k in range(8):
        th = TAU * k / 8 + PI / 8
        pts = [(cx + math.cos(th) * (r * .985 + .025), cy + math.sin(th) * (r * .985 + .025), z + .03) for r, z in spire[:-1]]
        B.tube(f"CC_chapel_rib_{k}", pts, [.085, .085, .075, .07, .065, .06, .055, .045, .035], 6, ivory if k % 2 == 0 else gold, smooth=True)
    # four wafer lucarnes with glowing lancets
    for th_deg in (45, 0, 135, 270, 315):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        rr = 1.98
        base = polar(cx, cy, rr, th, 40.05)
        prism(ivory, [(-.48, 0), (.48, 0), (.48, .62), (.36, .72), (.26, 1.0), (.12, 1.28), (0, 1.54), (-.12, 1.28), (-.26, 1.0), (-.36, .72), (-.48, .62)], .42, base, U=tuple(tg), V=(0, 0, 1), N=tuple(ph))
        arch_window(tuple((base[0] + ph.x * .24, base[1] + ph.y * .24)), tuple(tg), tuple(ph), 40.24, .36, .78, trim=gold, glassm=glass_warm, style="lancet", bars=(0, 0), depth=.14, key=None, sill_mat=gold)
        # tiny gabled cap
        cap_base = Vector(base) + ph * .06 + Vector((0, 0, 1.54))
        prism(gold, [(-.57, 0), (.57, 0), (0, .58)], .56, cap_base, U=tuple(tg), V=(0, 0, 1), N=tuple(ph))
    # orb and wafer cross finial
    ellipsoid(gold, (cx, cy, 53.52), (.30, .30, .34), 16, 9)
    torus(gold, (cx, cy, 53.05), .36, .075, major=20, minor=7)
    box(gold, (cx, cy, 54.62), (.105, .105, 1.86))
    box(gold, (cx, cy, 54.92), (.86, .105, .105))
    ellipsoid(gummy, (cx, cy, 54.92), (.16, .16, .16), 12, 7)
    ellipsoid(gold, (cx, cy, 55.62), (.105, .105, .15), 10, 6)
    # two sweeping stone buttresses with gold-capped piers
    for th_deg, reach, topz in ((0, 4.35, 17.5), (-45, 4.15, 15.0)):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        outer = Vector((cx, cy, 0)) + Vector((ph.x, ph.y, 0)) * reach
        top = Vector((cx, cy, 0)) + Vector((ph.x, ph.y, 0)) * 2.42
        # pier
        box(marble, (outer.x, outer.y, 3.05), (.92, .92, .80), rot=(0, 0, th))
        box(wafer, (outer.x, outer.y, 5.8), (.62, .62, 4.6), rot=(0, 0, th))
        box(gold, (outer.x, outer.y, 8.18), (.78, .78, .20), rot=(0, 0, th))
        lathe(ivory, [(.28, 0), (.31, .14), (.20, .3), (.14, .65), (.20, .82), (.08, .98), (0, 1.45)], 8, center=(outer.x, outer.y, 8.3), smooth=False)
        ellipsoid(gold, (outer.x, outer.y, 9.82), (.13, .13, .16), 8, 5)
        # sloping flyer
        bar(wafer, (outer.x, outer.y, 8.7), (top.x, top.y, topz), .56, .66, up=tuple(tg))
        bar(gold, (outer.x, outer.y, 9.02), (top.x, top.y, topz + .30), .66, .20, up=tuple(tg))
        bar(rose, (outer.x, outer.y, 8.36), (top.x, top.y, topz - .34), .42, .70, up=tuple(tg))


# ===========================================================================
# 6. WEST WAFER-GABLE ORIEL / STAIR TURRET (balances the chapel on the left)
# ===========================================================================
def build_oriel():
    cx, cy = -12.65, -2.45
    zbase = 13.0
    lathe(cream, [(0, 0), (1.05, 0), (1.55, .30), (1.92, .92), (2.02, 1.48), (2.02, 15.6), (2.13, 15.95), (2.13, 16.45), (1.93, 16.65), (0, 16.65)], 32, center=(cx, cy, zbase), smooth=True)
    torus(gold, (cx, cy, zbase + 1.47), 2.06, .11, major=32, minor=8)
    torus(rose, (cx, cy, zbase + 15.7), 2.07, .13, major=32, minor=8)
    torus(gold, (cx, cy, zbase + 16.45), 2.16, .105, major=32, minor=8)
    for k in range(12):
        th = TAU * k / 12
        ellipsoid(rose if k % 2 else gold, polar(cx, cy, 2.08, th, zbase + 15.38), (.14, .14, .16), 8, 5)
        # corbel brackets under the bell-shaped base
        x, y, _ = polar(cx, cy, 1.80, th, zbase + .88)
        ellipsoid(gold, (x, y, zbase + .88), (.17, .15, .17), 8, 5)
    for th_deg in (180, 135, 225, 90, 270):
        th = math.radians(th_deg)
        ph, tg = radial_tangent(th)
        p = polar(cx, cy, 1.99, th)[:2]
        gm = glass_warm if th_deg in (180, 90, 270) else glass_rose
        arch_window(p, tuple(tg), tuple(ph), zbase + 4.1, 1.05, 7.4, trim=ivory, glassm=gm, style="lancet", bars=(1, 3), depth=.28)
        arch_window(p, tuple(tg), tuple(ph), zbase + 1.9, .74, 1.6, trim=rose, glassm=glass_blue, style="round", bars=(0, 1), depth=.22, key=None)
    # steep wafer-gabled cap with mint and cream scales
    roof_x(cx, cy, 4.75, 4.65, zbase + 16.52, 5.15, [mint, cream, lilac, cream, mint, rose], tile_len=.47, row_len=.46, power=1.30, curve=.90, thickness=.14, nsamp=10)


# ===========================================================================
# MAIN - build, save, export, review renders
# ===========================================================================
def main():
    import shutil
    import json
    build_terrace()
    build_keep()
    build_tower()
    build_gatehouses()
    build_banners()
    build_rear_twist_towers()
    build_chapel()
    build_oriel()
    flush_groups()
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.view_settings.look = "AgX - Medium High Contrast"
    src = B.save_source(NAME)
    # save_source remaps image paths relative to bench/sources; rebind them
    # absolutely so both the Phase-3 copy and the Cycles previews resolve them.
    for img in bpy.data.images:
        if img.source == "FILE" and img.filepath:
            candidate = LOCAL / Path(img.filepath).name
            if candidate.exists():
                img.filepath = str(candidate)
                img.reload()
    p3s = HERE.parent / "sources"
    p3r = HERE.parent / "renders"
    p3s.mkdir(parents=True, exist_ok=True)
    p3r.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, p3s / f"{NAME}.blend")
    # The Phase-3 copy lives at a different depth, so embed absolute texture
    # paths in that copy; the canonical bench/sources file stays relative.
    bpy.ops.wm.save_as_mainfile(filepath=str(p3s / f"{NAME}.blend"), compress=True, relative_remap=False)
    export_stats, glb = B.export_glb(NAME)
    B.write_stats(NAME, export_stats)
    (p3s / f"{NAME}_stats.json").write_text(json.dumps(export_stats, indent=2), encoding="utf-8")
    print("ATLAS_STATS", json.dumps(export_stats), flush=True)
    if "--no-render" in sys.argv:
        return
    if "--use-p3-renders" in sys.argv or True:
        B.RENDERS = p3r
    # The shared studio rig sun sits behind the local +Y facade.  Turn the
    # whole palace 180 degrees for the three gate-facing plates so the front
    # is bathed in the same golden-hour key as the rear plate.
    ROOT.rotation_euler[2] = PI
    bpy.context.view_layer.update()
    views_front = [
        dict(name="hero_front_threequarter", pos=(-55, -98, 40), target=(0, 0.2, 35.2), lens=31, samples=32),
        dict(name="entrance_detail", pos=(-15.5, -35.5, 12.2), target=(0, -4.6, 13.2), lens=42, samples=36),
        dict(name="roof_tower_detail", pos=(-42, -53, 63), target=(0, 1.0, 54.2), lens=32.5, samples=36),
    ]
    B.stage_and_render(NAME, views_front, ground_color=(0.24, 0.29, 0.19), sun_color=(1.0, 0.81, 0.64), sun_energy=3.2,
                       sky=(0.34, 0.46, 0.68), ground_size=300, ground_z=-0.015, exposure=0.18)
    # restore orientation, clear the temporary stage and light the rear plate
    old = bpy.data.collections.get("STAGE_PREVIEW_ONLY")
    if old is not None:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    ROOT.rotation_euler[2] = 0.0
    bpy.context.view_layer.update()
    views_rear = [dict(name="rear_side_view", pos=(-65, -97, 42), target=(0, -1.0, 38.0), lens=32, samples=32)]
    B.stage_and_render(NAME, views_rear, ground_color=(0.24, 0.29, 0.19), sun_color=(1.0, 0.81, 0.64), sun_energy=3.2,
                       sky=(0.34, 0.46, 0.68), ground_size=300, ground_z=-0.015, exposure=0.18)


if __name__ == "__main__":
    main()
