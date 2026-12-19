"""Shared Blender helpers for the Atlas hero-asset remake.

Run through Blender's bundled Python:
    blender -b --factory-startup --python atlas/remake/build_tree.py
"""
from __future__ import annotations

import math
import os
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector

REMAKE_DIR = Path(__file__).resolve().parent
ATLAS_DIR = REMAKE_DIR.parent
ASSETS_DIR = ATLAS_DIR / "assets"
MODELS_DIR = ASSETS_DIR / "models"
OUT_DIR = REMAKE_DIR / "out"


# ---------------------------------------------------------------------------
# colour / materials
# ---------------------------------------------------------------------------
def _linear_channel(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(value: str, alpha: float = 1.0):
    value = value.lstrip("#")
    r, g, b = (int(value[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_linear_channel(r), _linear_channel(g), _linear_channel(b), alpha)


def make_mat(name, color, *, rough=0.82, metallic=0.0, emission=None,
             emission_strength=0.0, alpha=1.0):
    """Create (or fetch) a Principled material from an sRGB hex colour."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    rgba = hex_rgba(color, alpha)
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
        if hasattr(m, "use_transparency_overlap"):
            m.use_transparency_overlap = False
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = hex_rgba(emission)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    m.diffuse_color = rgba
    return m


def make_texture_mat(name, image_path, *, rough=0.8, metallic=0.0):
    """Principled material with an image texture (for the bark/roof detail)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(image_path), check_existing=True)
    tex.interpolation = "Linear"
    tex.location = (-360, 120)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------------------
# scene / object helpers
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link_mesh(name, verts, faces, mat=None, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update(calc_edges=True)
    # Make closed primitives consistently outward-facing.
    bm = bmesh.new()
    bm.from_mesh(mesh)
    if bm.faces:
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat is not None:
        mesh.materials.append(mat)
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    return obj


def _cube_corners(sx, sy, sz):
    return [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
            (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]


_CUBE_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
               (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def add_box(name, center, size, mat, rot=(0.0, 0.0, 0.0)):
    sx, sy, sz = (v * 0.5 for v in size)
    rot_m = Euler(rot, "XYZ").to_matrix()
    c = Vector(center)
    verts = [tuple(rot_m @ Vector(v) + c) for v in _cube_corners(sx, sy, sz)]
    return link_mesh(name, verts, _CUBE_FACES, mat, smooth=False)


def add_box_between(name, p0, p1, width, height, mat, up=(0, 0, 1)):
    """A rectangular beam whose long axis runs p0 -> p1 (box is fully oriented)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    length = d.length
    if length < 1e-6:
        return None
    z = d.normalized()
    upv = Vector(up)
    if abs(z.dot(upv.normalized())) > 0.99:
        upv = Vector((0, 1, 0))
    x = z.cross(upv).normalized()
    y = z.cross(x).normalized()
    m = Matrix((x, y, z)).transposed().to_4x4()
    mid = (p0 + p1) * 0.5
    local = _cube_corners(width * 0.5, height * 0.5, length * 0.5)
    verts = [tuple(m @ Vector(v) + mid) for v in local]
    return link_mesh(name, verts, _CUBE_FACES, mat, smooth=False)


def add_quad(name, points, mat, smooth=False):
    return link_mesh(name, [tuple(p) for p in points], [(0, 1, 2, 3)], mat, smooth)


def add_cone_between(name, p0, p1, r0, r1, mat, sides=8, smooth=True):
    """Tapered cylinder from p0 to p1. Closed caps; smooth sides."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    length = d.length
    if length < 1e-6:
        return None
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    mid = (p0 + p1) * 0.5
    bpy.ops.mesh.primitive_cone_add(vertices=sides, radius1=r0, radius2=r1,
                                    depth=length, end_fill_type="NGON",
                                    location=mid)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons:
            # keep the caps flat, smooth the sides
            p.use_smooth = p.loop_total == 4
    return o


def add_cyl(name, p0, p1, r, mat, sides=8, smooth=True):
    return add_cone_between(name, p0, p1, r, r, mat, sides=sides, smooth=smooth)


def add_uv_sphere(name, center, scale, mat, segments=16, rings=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings,
                                         radius=1.0, location=center)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def add_ico(name, center, scale, mat, subdiv=1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1.0,
                                          location=center)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.rotation_euler = rot
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def add_tube(name, points, radii, mat, sides=8, twist=0.0, wobble=0.0,
             seed=1.0, smooth=True):
    """A closed tapered tube through points with per-point radius.

    `wobble` adds a radial modulation so trunks do not read as clean cylinders.
    """
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        return None
    verts, faces = [], []
    n = sides
    prev_n = None
    for i, (p, r) in enumerate(zip(pts, radii)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        for j in range(n):
            a = 2 * math.pi * j / n + twist * i / max(1, len(pts) - 1)
            rr = r * (1.0 + wobble * math.sin(3 * a + i * 0.9 + seed) +
                      0.5 * wobble * math.sin(5 * a - i * 1.3 + seed * 2.1))
            verts.append(tuple(p + u * (math.cos(a) * rr) + v * (math.sin(a) * rr)))
    for i in range(len(pts) - 1):
        for j in range(n):
            a = i * n + j
            b = i * n + (j + 1) % n
            c = (i + 1) * n + (j + 1) % n
            d = (i + 1) * n + j
            faces.append((a, b, c, d))
    # end caps
    faces.append(tuple(range(n - 1, -1, -1)))
    faces.append(tuple((len(pts) - 1) * n + j for j in range(n)))
    return link_mesh(name, verts, faces, mat, smooth=smooth)


def add_ring_torus(name, center, major, minor, mat, rot=(0, 0, 0), segments=24, minor_segments=6):
    bpy.ops.mesh.primitive_torus_add(major_segments=segments, minor_segments=minor_segments,
                                     major_radius=major, minor_radius=minor,
                                     location=center, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def add_disc(name, center, radius, mat, normal_axis="y", thickness=0.02, segments=24):
    """A shallow cylinder/disc, e.g. window glass or decorative inlay."""
    if normal_axis == "y":
        rot = (math.pi / 2, 0, 0)
    elif normal_axis == "x":
        rot = (0, math.pi / 2, 0)
    else:
        rot = (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments, radius=radius, depth=thickness,
                                        location=center, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def apply_transforms(objs=None):
    if objs is None:
        objs = [o for o in bpy.data.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    if not objs:
        return
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def join_by_material(prefix):
    """Join all mesh objects by their (first) material; keep one material per mesh."""
    groups = {}
    for o in list(bpy.data.objects):
        if o.type != "MESH":
            continue
        mat = o.data.materials[0].name if o.data.materials else "(none)"
        groups.setdefault(mat, []).append(o)
    joined = []
    for mat_name, objs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(objs) > 1:
            bpy.ops.object.join()
        active = bpy.context.view_layer.objects.active
        active.name = f"{prefix}_{mat_name}"
        joined.append(active)
    return joined


def export_glb(path, *, animations=False, extra=None):
    path = str(path)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    kwargs = dict(
        filepath=path,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_texcoords=True,
        export_normals=True,
        export_tangents=False,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
        export_extras=False,
        export_animations=animations,
    )
    if animations:
        kwargs.update(dict(export_animation_mode="ACTIONS",
                           export_force_sampling=True,
                           export_frame_range=True,
                           export_anim_slide_to_zero=True))
    if extra:
        kwargs.update(extra)
    bpy.ops.export_scene.gltf(**kwargs)
    return path


def mesh_stats(objs=None):
    if objs is None:
        objs = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = 0
    verts = 0
    mats = set()
    for o in objs:
        if o.type != "MESH":
            continue
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        verts += len(o.data.vertices)
        for m in o.data.materials:
            if m:
                mats.add(m.name)
    return {"objects": len(objs), "tris": tris, "verts": verts, "materials": sorted(mats)}


def world_bbox(objs=None):
    if objs is None:
        objs = [o for o in bpy.data.objects if o.type == "MESH"]
    mn = Vector((1e30, 1e30, 1e30))
    mx = Vector((-1e30, -1e30, -1e30))
    for o in objs:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
    return mn, mx


def print_stats(label):
    s = mesh_stats()
    mn, mx = world_bbox()
    print(f"[{label}] objects={s['objects']} tris={s['tris']} verts={s['verts']} "
          f"materials={len(s['materials'])} bbox_min=({mn.x:.2f},{mn.y:.2f},{mn.z:.2f}) "
          f"bbox_max=({mx.x:.2f},{mx.y:.2f},{mx.z:.2f})")
    return s
