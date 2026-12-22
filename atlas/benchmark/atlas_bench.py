"""Blender 5.3 production helpers for the ATLAS benchmark assets.

All geometry is authored in Blender coordinates through Python/bmesh.  The
helpers build real, UV-mapped meshes (bevelled members, modelled shingles,
turned profiles, swept tubes, faceted crystals, extruded lettering), assign
PBR image materials, save editable .blend sources, export optimised GLBs and
render review plates with Cycles.
"""
from __future__ import annotations

import json
import math
import random
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, Euler, noise

HERE = Path(__file__).resolve().parent
TEX = HERE / "textures"
SOURCES = HERE / "sources"
RENDERS = HERE / "renders"
EXPORTS = HERE.parent / "assets" / "models" / "benchmarks"
for _p in (SOURCES, RENDERS, EXPORTS):
    _p.mkdir(parents=True, exist_ok=True)

UV_SCALE = {}
MATS = {}
IMAGES = {}
CURRENT_COLL = None
ASSET = None
ASSET_META = {}


# ---------------------------------------------------------------------------
# Scene / material / image management
# ---------------------------------------------------------------------------
def reset(asset_name, seed=1):
    global ASSET, CURRENT_COLL, MATS, IMAGES, UV_SCALE
    rnd.seed(seed)
    random.seed(seed)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS = {}
    IMAGES = {}
    UV_SCALE = {}
    ASSET = asset_name
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.view_settings.look = "AgX - Medium High Contrast"
    root = bpy.data.objects.new(asset_name, None)
    root.empty_display_type = "PLAIN_AXES"
    scene.collection.objects.link(root)
    root["atlas_benchmark"] = True
    set_collection("Structure")
    return root


rnd = random.Random(1)


def set_collection(name):
    global CURRENT_COLL
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    CURRENT_COLL = col
    return col


def _image(path, non_color=False):
    key = str(path)
    img = IMAGES.get(key)
    if img is None:
        img = bpy.data.images.load(key, check_existing=True)
        IMAGES[key] = img
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def pbr(name, folder, stem, rough=0.75, metal=0.0, normal_strength=1.0,
        uv_tile=1.0, emit_color=None, emit_strength=0.0, alpha=1.0,
        double_sided=False):
    """Image-backed Principled material that survives glTF export."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    base_path = TEX / folder / f"{stem}_basecolor.png"
    if base_path.exists():
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = _image(base_path)
        tex.location = (-620, 260)
        tex.interpolation = "Linear"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        rough_path = TEX / folder / f"{stem}_roughness.png"
        if rough_path.exists():
            rtex = nt.nodes.new("ShaderNodeTexImage")
            rtex.image = _image(rough_path, True)
            rtex.location = (-620, -20)
            nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])
        nrm_path = TEX / folder / f"{stem}_normal.png"
        if nrm_path.exists():
            ntex = nt.nodes.new("ShaderNodeTexImage")
            ntex.image = _image(nrm_path, True)
            ntex.location = (-620, -300)
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = normal_strength
            nmap.location = (-300, -300)
            nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        raise FileNotFoundError(base_path)
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            mat.blend_method = "BLEND"
    mat.use_backface_culling = not double_sided
    mat["uv_tile"] = uv_tile
    MATS[name] = mat
    UV_SCALE[name] = uv_tile
    return mat


def flat(name, color, rough=0.6, metal=0.0, emit_color=None, emit_strength=0.0,
         alpha=1.0, double_sided=False, coat=0.0):
    """Texture-free material for glass, gems, emissive runes and metals."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.08
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            mat.surface_render_method = "BLENDED"
        except Exception:
            mat.blend_method = "BLEND"
    mat.use_backface_culling = not double_sided
    MATS[name] = mat
    UV_SCALE[name] = 1.0
    return mat


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mat(m):
    return MATS[m] if isinstance(m, str) else m


# ---------------------------------------------------------------------------
# UV + object helpers
# ---------------------------------------------------------------------------
def box_uv(obj, tile=1.0):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers.active.data
    tile = tile or 1.0
    for poly in me.polygons:
        n = poly.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if az >= ax and az >= ay:
                u, v = co.x / tile, co.y / tile
            elif ax >= ay:
                u, v = co.y / tile, co.z / tile
            else:
                u, v = co.x / tile, co.z / tile
            uv[li].uv = (u, v)


def _finish_mesh(name, bm, mat, coll, smooth=False, bevel=0.0, bevel_segments=1,
                 uv_style="box", uv_tile=None, parent=True, flat_caps=False):
    if bevel > 0:
        edges = [e for e in bm.edges if e.calc_length() > 1e-5]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=bevel_segments,
                        affect="EDGES", profile=0.5, clamp_overlap=True)
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.update()
    obj = bpy.data.objects.new(name, me)
    (coll or CURRENT_COLL).objects.link(obj)
    m = _mat(mat)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    box_uv(obj, UV_SCALE.get(m.name, 1.0) if uv_tile is None else uv_tile)
    if parent:
        root = bpy.data.objects.get(ASSET)
        if root is not None:
            obj.parent = root
    return obj


def mesh_obj(name, verts, faces, mat, coll=None, smooth=False, bevel=0.0,
             bevel_segments=1, uv=True, uv_tile=None, parent=True):
    bm = bmesh.new()
    bv = [bm.verts.new(v) for v in verts]
    bm.verts.ensure_lookup_table()
    for f in faces:
        try:
            bm.faces.new([bv[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    obj = _finish_mesh(name, bm, mat, coll, smooth=smooth, bevel=bevel,
                       bevel_segments=bevel_segments, uv_tile=uv_tile, parent=parent)
    return obj


def box(name, center, size, mat, rot=(0, 0, 0), bevel=0.025, segments=1,
        coll=None, smooth=False, uv_tile=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    R = Euler(rot, "XYZ").to_matrix().to_4x4()
    T = Matrix.Translation(Vector(center))
    bmesh.ops.transform(bm, matrix=T @ R, verts=list(bm.verts))
    return _finish_mesh(name, bm, mat, coll, smooth=smooth, bevel=bevel,
                        bevel_segments=segments, uv_tile=uv_tile)


def beam(name, p1, p2, width, depth, mat, up=None, bevel=0.02, segments=1,
         coll=None, uv_tile=None):
    p1, p2 = Vector(p1), Vector(p2)
    vec = p2 - p1
    length = vec.length
    if length < 1e-6:
        return None
    zaxis = vec.normalized()
    upv = Vector(up) if up is not None else (Vector((0, 0, 1)) if abs(zaxis.z) < 0.95 else Vector((0, 1, 0)))
    yaxis = (upv - zaxis * upv.dot(zaxis))
    if yaxis.length < 1e-5:
        upv = Vector((1, 0, 0))
        yaxis = (upv - zaxis * upv.dot(zaxis))
    yaxis.normalize()
    xaxis = yaxis.cross(zaxis).normalized()
    R = Matrix((xaxis, yaxis, zaxis)).transposed().to_4x4()
    T = Matrix.Translation((p1 + p2) * 0.5)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= width
        v.co.y *= depth
        v.co.z *= length
    bmesh.ops.transform(bm, matrix=T @ R, verts=list(bm.verts))
    return _finish_mesh(name, bm, mat, coll, bevel=bevel, bevel_segments=segments, uv_tile=uv_tile)


def tube(name, points, radii, sides, mat, coll=None, smooth=True, closed=False,
         uv_tile=None, cap=True, twist=0.0):
    """Swept tube with parallel-transport frames and cylindrical UVs."""
    pts = [Vector(p) for p in points]
    if isinstance(radii, (int, float)):
        radii = [float(radii)] * len(pts)
    if len(radii) == 1:
        radii = radii * len(pts)
    n = len(pts)
    if n < 2:
        return None
    tangents = []
    for i in range(n):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        tangents.append(t)
    # initial frame
    ref = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.92 else Vector((1, 0, 0))
    nrm = (ref - tangents[0] * ref.dot(tangents[0])).normalized()
    bm = bmesh.new()
    rings = []
    uv_layer = bm.loops.layers.uv.new("UVMap")
    arc = 0.0
    circ = max(0.05, 2 * math.pi * (sum(radii) / len(radii)))
    tile = uv_tile or UV_SCALE.get(_mat(mat).name, 1.0)
    for i in range(n):
        if i > 0:
            arc += (pts[i] - pts[i - 1]).length
            # parallel transport
            nrm = (nrm - tangents[i] * nrm.dot(tangents[i]))
            if nrm.length < 1e-5:
                ref = Vector((1, 0, 0)) if abs(tangents[i].x) < 0.9 else Vector((0, 1, 0))
                nrm = (ref - tangents[i] * ref.dot(tangents[i]))
            nrm.normalize()
        binrm = tangents[i].cross(nrm).normalized()
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides + twist * i
            rr = radii[i]
            # optional scalloped radial modulation handled by caller radii
            ring.append(bm.verts.new(pts[i] + (nrm * math.cos(a) + binrm * math.sin(a)) * rr))
        rings.append((ring, arc))
    for i in range(n if closed else n - 1):
        r0, a0 = rings[i]
        r1, a1 = rings[(i + 1) % n]
        seg_len = ((a1 if a1 > a0 else a1 + circ) - a0) / tile
        for k in range(sides):
            k2 = (k + 1) % sides
            try:
                f = bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
                for lp, (uk, vk) in zip(f.loops, [(k / sides, a0 / tile), ((k + 1) / sides, a0 / tile),
                                                  ((k + 1) / sides, a0 / tile + seg_len), (k / sides, a0 / tile + seg_len)]):
                    lp[uv_layer].uv = (uk, vk)
            except ValueError:
                pass
    if cap and not closed:
        for ring, aa in ((rings[0][0], 0.0), (rings[-1][0], arc)):
            try:
                f = bm.faces.new(ring if aa == 0.0 else list(reversed(ring)))
                for lp in f.loops:
                    lp[uv_layer].uv = (0.5, 0.5)
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    obj = _finish_mesh(name, bm, mat, coll, smooth=smooth, uv_tile=uv_tile)
    return obj


def lathe(name, profile, segments, mat, center=(0, 0, 0), smooth=True, coll=None,
          radial_fn=None, uv_tile=None, twist=0.0, bevel=0.0, cap_ends=False,
          start_angle=0.0):
    """Revolve a (radius, z) profile around Z with optional fluted modulation."""
    cx, cy, cz = center
    verts, faces, uvs = [], [], []
    rings = []
    for j, (r, z) in enumerate(profile):
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append((cx, cy, cz + z))
        else:
            ring = []
            for k in range(segments):
                a = 2 * math.pi * k / segments + start_angle + twist * j
                rr = r * (radial_fn(a, j, z) if radial_fn else 1.0)
                ring.append(len(verts))
                verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + z))
            rings.append(ring)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        if len(r0) == 1 and len(r1) == 1:
            continue
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(r0) == 1:
                faces.append((r0[0], r1[k2], r1[k]))
            elif len(r1) == 1:
                faces.append((r0[k], r0[k2], r1[0]))
            else:
                faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    if cap_ends:
        if len(rings[0]) > 1:
            faces.append(tuple(reversed(rings[0])))
        if len(rings[-1]) > 1:
            faces.append(tuple(rings[-1]))
    obj = mesh_obj(name, verts, faces, mat, coll=coll, smooth=smooth, bevel=bevel)
    return obj


def sphere_uv(name, center, scale, mat, segments=24, rings=14, coll=None, smooth=True):
    cx, cy, cz = center
    sx, sy, sz = scale
    verts, faces = [], []
    # top pole
    verts.append((cx, cy, cz + sz))
    for j in range(1, rings):
        phi = math.pi * j / rings
        for k in range(segments):
            th = 2 * math.pi * k / segments
            verts.append((cx + sx * math.sin(phi) * math.cos(th), cy + sy * math.sin(phi) * math.sin(th), cz + sz * math.cos(phi)))
    bottom = len(verts)
    verts.append((cx, cy, cz - sz))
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
        faces.append((a + k, bottom, a + (k + 1) % segments))
    return mesh_obj(name, verts, faces, mat, coll=coll, smooth=smooth)


def ico_blob(name, center, radii, seed, mat, subdiv=2, amount=0.18, coll=None,
             smooth=False, flat_bottom=None, taper=0.0, freq=1.3):
    rng = random.Random(seed)
    off = Vector((rng.uniform(-30, 30), rng.uniform(-30, 30), rng.uniform(-30, 30)))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    for v in bm.verts:
        p = v.co.copy()
        nval = noise.noise(p * freq + off)
        nval2 = noise.noise(p * freq * 2.7 + off * 0.7)
        rr = 1 + amount * nval + amount * 0.4 * nval2
        v.co = p * rr
        if taper:
            v.co.x *= 1.0 + taper * v.co.z
            v.co.y *= 1.0 + taper * v.co.z
        v.co.x *= radii[0]
        v.co.y *= radii[1]
        v.co.z *= radii[2]
        if flat_bottom is not None and v.co.z < flat_bottom:
            v.co.z = flat_bottom
        v.co += Vector(center)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return _finish_mesh(name, bm, mat, coll, smooth=smooth)


def crystal(name, base, direction, length, radius, sides, mat, seed=1, coll=None,
            bend=(0, 0, 0), twist=0.35, flat=True, tip_ratio=0.22, rough=0.16):
    rng = random.Random(seed)
    base = Vector(base)
    axis = Vector(direction).normalized()
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    bendv = Vector(bend)
    ts = [0.0, 0.14, 0.38, 0.64, 0.84, 0.95]
    rs = [0.72, 1.0, 0.97, 0.82, 0.55, 0.28]
    verts, faces = [], []
    ring_ids = []
    phase = rng.uniform(0, math.tau)
    for j, (t, rr) in enumerate(zip(ts, rs)):
        center = base + axis * (length * t) + bendv * (t * t)
        if j == 0:
            radii_j = [radius * (0.70 + rng.uniform(-rough, rough)) for _ in range(sides)]
        else:
            radii_j = [radius * rr * (1 + rng.uniform(-rough, rough)) for _ in range(sides)]
        ids = []
        for k in range(sides):
            a = phase + 2 * math.pi * k / sides + twist * t
            p = center + (u * math.cos(a) + v * math.sin(a)) * radii_j[k]
            ids.append(len(verts))
            verts.append(tuple(p))
        ring_ids.append(ids)
    tip = base + axis * length + bendv
    tip_i = len(verts)
    verts.append(tuple(tip))
    for j in range(len(ring_ids) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((ring_ids[j][k], ring_ids[j][k2], ring_ids[j + 1][k2], ring_ids[j + 1][k]))
    last = ring_ids[-1]
    for k in range(sides):
        faces.append((last[k], last[(k + 1) % sides], tip_i))
    faces.append(tuple(reversed(ring_ids[0])))
    return mesh_obj(name, verts, faces, mat, coll=coll, smooth=not flat)


def extrude_poly(name, points, depth, mat, origin=(0, 0, 0), U=(1, 0, 0), V=(0, 0, 1),
                 N=(0, 1, 0), coll=None, bevel=0.0, smooth=False, segments=1):
    """Extrude a 2D polygon (coordinates in U,V) symmetrically along N."""
    O, U, V, N = Vector(origin), Vector(U), Vector(V), Vector(N).normalized()
    n = len(points)
    verts = []
    for sign in (-0.5, 0.5):
        for a, b in points:
            verts.append(tuple(O + U * a + V * b + N * depth * sign))
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return mesh_obj(name, verts, faces, mat, coll=coll, smooth=smooth, bevel=bevel,
                    bevel_segments=segments)


def extrude_profile_x(name, profile_yz, x0, x1, mat, coll=None, bevel=0.0, smooth=False):
    """Closed 2D profile in (Y,Z), extruded along X (gutters, cornices, rails)."""
    n = len(profile_yz)
    verts = [(x0, y, z) for y, z in profile_yz] + [(x1, y, z) for y, z in profile_yz]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, i + n, j + n, j))
    return mesh_obj(name, verts, faces, mat, coll=coll, smooth=smooth, bevel=bevel)


def ring_torus(name, center, major, minor, mat, segments=32, sides=10, coll=None,
               axis="Z", arc=math.tau):
    pts = []
    cx, cy, cz = center
    for i in range(segments + (0 if abs(arc - math.tau) < 1e-6 else 1)):
        a = arc * i / segments
        if axis == "Z":
            pts.append((cx + math.cos(a) * major, cy + math.sin(a) * major, cz))
        elif axis == "Y":
            pts.append((cx + math.cos(a) * major, cy, cz + math.sin(a) * major))
        else:
            pts.append((cx, cy + math.cos(a) * major, cz + math.sin(a) * major))
    return tube(name, pts, minor, sides, mat, coll=coll, smooth=True, closed=abs(arc - math.tau) < 1e-6)


def text_mesh(name, body, location, rotation, size, mat, font_path=None, extrude=0.03,
              bevel=0.01, align="CENTER", coll=None):
    curve = bpy.data.curves.new(name + "_font", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = 2
    if font_path and Path(font_path).exists():
        curve.font = bpy.data.fonts.load(str(font_path), check_existing=True)
    obj = bpy.data.objects.new(name, curve)
    (coll or CURRENT_COLL).objects.link(obj)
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
    obj.data.materials.append(_mat(mat))
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    # Weld duplicate cap vertices produced by text conversion.
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    box_uv(obj, UV_SCALE.get(_mat(mat).name, 1.0))
    root = bpy.data.objects.get(ASSET)
    if root is not None:
        obj.parent = root
    return obj


# ---------------------------------------------------------------------------
# Inspection, saving, export and rendering
# ---------------------------------------------------------------------------
def asset_stats():
    root = bpy.data.objects.get(ASSET)
    bpy.context.view_layer.update()
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    meshes = tris = verts = 0
    mat_names = set()
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.data:
            continue
        meshes += 1
        me = o.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        verts += len(me.vertices)
        for m in me.materials:
            if m:
                mat_names.add(m.name)
        for v in me.vertices:
            p = o.matrix_world @ v.co
            mins.x, mins.y, mins.z = min(mins.x, p.x), min(mins.y, p.y), min(mins.z, p.z)
            maxs.x, maxs.y, maxs.z = max(maxs.x, p.x), max(maxs.y, p.y), max(maxs.z, p.z)
    return {
        "asset": ASSET, "objects": meshes, "vertices": verts, "triangles": tris,
        "materials": sorted(mat_names),
        "bounds_blender_min": [round(x, 3) for x in mins],
        "bounds_blender_max": [round(x, 3) for x in maxs],
        "size_xyz": [round(maxs.x - mins.x, 3), round(maxs.y - mins.y, 3), round(maxs.z - mins.z, 3)],
        "blender": bpy.app.version_string,
    }


def save_source(name=None):
    name = name or ASSET
    path = SOURCES / f"{name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, relative_remap=True)
    return path


def _select_hierarchy(root):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    root.select_set(True)
    for o in bpy.context.view_layer.objects:
        if o.type == "MESH":
            o.select_set(True)
    bpy.context.view_layer.objects.active = root


def _join_by_material(prefix):
    groups = {}
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            continue
        mat = o.data.materials[0].name if o.data.materials else "unmaterialed"
        groups.setdefault(mat, []).append(o)
    for mat, objs in groups.items():
        for o in bpy.context.selected_objects:
            o.select_set(False)
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        joined = bpy.context.view_layer.objects.active
        joined.name = f"{prefix}_{mat}"
        joined.parent = None
    # Remove now-unused empties except the export root.
    for o in list(bpy.context.scene.objects):
        if o.type == "EMPTY" and o.name != ASSET:
            bpy.data.objects.remove(o, do_unlink=True)
    for col in list(bpy.data.collections):
        pass
    root = bpy.data.objects.get(ASSET)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.parent = root
    return root


def export_glb(prefix=None):
    """Join meshes by material in the working scene, export GLB and return stats."""
    prefix = prefix or ASSET
    root = _join_by_material(prefix)
    _select_hierarchy(root)
    out = EXPORTS / f"{prefix}.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(out), export_format="GLB", use_selection=True,
        export_apply=True, export_yup=True, export_texcoords=True,
        export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_image_format="AUTO", export_cameras=False, export_lights=False,
        export_extras=False, export_animations=False,
    )
    st = asset_stats()
    st["glb_bytes"] = out.stat().st_size
    st["glb"] = str(out)
    st["export_meshes"] = sum(1 for o in bpy.context.scene.objects if o.type == "MESH")
    return st, out


def write_stats(name, stats):
    SOURCES.mkdir(exist_ok=True)
    (SOURCES / f"{name}_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def stage_and_render(name, views, ground_color=(0.22, 0.28, 0.16), sun_color=(1.0, 0.79, 0.58),
                     sun_energy=3.2, sky=(0.34, 0.43, 0.62), ground_size=240,
                     ground_z=-0.02, exposure=0.25):
    """Add a simple studio ground / golden-hour rig and render review plates."""
    scene = bpy.context.scene
    stage = bpy.data.collections.new("STAGE_PREVIEW_ONLY")
    scene.collection.children.link(stage)
    # ground
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=ground_size * 0.5)
    me = bpy.data.meshes.new("stage_ground")
    bm.to_mesh(me)
    bm.free()
    gobj = bpy.data.objects.new("stage_ground", me)
    gobj.location.z = ground_z
    stage.objects.link(gobj)
    gm = bpy.data.materials.new("stage_ground_mat")
    gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = (*ground_color, 1)
    gb.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    # world gradient-ish sky
    world = bpy.data.worlds.new("stage_world")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*sky, 1)
    bg.inputs["Strength"].default_value = 0.85
    scene.world = world
    # sun
    sd = bpy.data.lights.new("stage_sun", "SUN")
    sd.energy = sun_energy
    sd.color = sun_color
    sd.angle = math.radians(7)
    so = bpy.data.objects.new("stage_sun", sd)
    so.rotation_euler = (math.radians(58), math.radians(8), math.radians(-38))
    stage.objects.link(so)
    # soft fill
    ad = bpy.data.lights.new("stage_fill", "AREA")
    ad.energy = 1200
    ad.size = 25
    ad.color = (0.62, 0.76, 1.0)
    ao = bpy.data.objects.new("stage_fill", ad)
    ao.location = (18, 18, 22)
    look_at(ao, (0, 0, 5))
    stage.objects.link(ao)
    cd = bpy.data.cameras.new("stage_cam")
    cd.lens = 42
    cam = bpy.data.objects.new("stage_cam", cd)
    stage.objects.link(cam)
    scene.camera = cam
    scene.view_settings.exposure = exposure
    for i, view in enumerate(views):
        cam.location = Vector(view["pos"])
        cd.lens = view.get("lens", 42)
        look_at(cam, Vector(view["target"]))
        scene.render.filepath = str(RENDERS / f"{name}_{view['name']}.png")
        scene.render.image_settings.file_format = "PNG"
        scene.cycles.samples = view.get("samples", 36)
        bpy.ops.render.render(write_still=True)
        print("rendered", scene.render.filepath, flush=True)
