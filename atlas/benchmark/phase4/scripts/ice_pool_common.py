"""Shared authored-geometry helpers for the Phase 4 frozen-pool / ice-marsh repair.

Only Phase4_IcePool*, Phase4_IceMarsh* and Phase4_IceDead* assets are produced by
this package.  Every helper writes real triangle geometry with per-vertex colour
(COLOR_0) and UVs; materials are export-safe Principled BSDF node trees.
"""
from __future__ import annotations

import math
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector, Matrix, noise

SCRIPTS = Path(__file__).resolve().parent
P4 = SCRIPTS.parent
sys.path.insert(0, str(P4.parent))
import atlas_bench as B  # noqa: E402

B.SOURCES = P4 / "sources"
B.RENDERS = P4 / "renders"
for _p in (B.SOURCES, B.RENDERS, B.EXPORTS):
    _p.mkdir(parents=True, exist_ok=True)

TAU = math.tau
PI = math.pi
MATS = {}
BATCHES = {}


# ---------------------------------------------------------------------------
# colour helpers
# ---------------------------------------------------------------------------
def srgb(hexstr):
    """'#rrggbb' -> linear RGB tuple for FLOAT_COLOR vertex attributes."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def lerp3(a, b, c, t):
    """a -> b -> c over t in [0,1]."""
    if t < 0.5:
        return lerp(a, b, t * 2.0)
    return lerp(b, c, (t - 0.5) * 2.0)


def mul(c, k):
    return (max(0.0, c[0] * k), max(0.0, c[1] * k), max(0.0, c[2] * k))


def vary(col, rng, amt=0.1, warm=0.0):
    k = 1.0 + rng.uniform(-amt, amt)
    return (max(0.0, col[0] * k + warm * rng.uniform(-amt, amt)),
            max(0.0, col[1] * k),
            max(0.0, col[2] * k * (1 - warm * rng.uniform(0, amt))))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def gauss(x, c, w):
    q = (x - c) / w
    return math.exp(-q * q)


# ---------------------------------------------------------------------------
# deterministic noise
# ---------------------------------------------------------------------------
def n2(x, y, seed=0.0):
    """Perlin noise in roughly [-1, 1]."""
    return noise.noise(Vector((x, y, seed * 13.71 + 0.37)))


def fbm(x, y, seed=0.0, octaves=4, lac=2.03, gain=0.5):
    amp, freq, tot, norm = 1.0, 1.0, 0.0, 0.0
    for i in range(octaves):
        tot += amp * n2(x * freq, y * freq, seed + i * 5.3)
        norm += amp
        amp *= gain
        freq *= lac
    return tot / norm


def ridged(x, y, seed=0.0, octaves=3, lac=2.1, gain=0.5):
    amp, freq, tot, norm = 1.0, 1.0, 0.0, 0.0
    for i in range(octaves):
        v = 1.0 - abs(n2(x * freq, y * freq, seed + i * 3.1))
        tot += amp * v * v
        norm += amp
        amp *= gain
        freq *= lac
    return tot / norm


# ---------------------------------------------------------------------------
# materials (vertex colour driven)
# ---------------------------------------------------------------------------
def vertex_material(name, rough=0.7, metal=0.0, double_sided=False, emission=None,
                    emit_strength=0.0, coat=0.0, coat_rough=0.08, spec=0.5):
    mat = B.flat(name, (1, 1, 1), rough=rough, metal=metal, double_sided=double_sided,
                 coat=coat, emit_color=emission, emit_strength=emit_strength)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-420, 180)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    if coat and "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    MATS[name] = mat
    return mat


def textured_vertex_material(name, folder, stem, rough=0.5, coat=0.0, coat_rough=0.1,
                             spec=0.5, normal_strength=1.0, double_sided=False,
                             with_basecolor=True, with_roughness=True):
    """Vertex colour * tiling detail texture -> Base Color, plus normal/roughness maps.

    The node pattern (Image -> Mix(Multiply) -> Base Color with a Color Attribute)
    is exported by Blender's glTF exporter as baseColorTexture + COLOR_0, so the
    vertex colours and the compact texture survive in the GLB.
    """
    mat = B.flat(name, (1, 1, 1), rough=rough, metal=0.0, double_sided=double_sided, coat=coat)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    folder = Path(folder)
    if "phase4_ice_pool" in folder.parts:
        folder = P4 / "textures" / "phase4_ice_pool"
    else:
        folder = P4.parent / "textures" / folder
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-760, 260)
    base = None
    if with_basecolor:
        bp = folder / f"{stem}_basecolor.jpg"
        if not bp.exists():
            bp = folder / f"{stem}_basecolor.png"
        if bp.exists():
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(str(bp), check_existing=True)
            tex.location = (-760, 480)
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            mx.location = (-380, 360)
            nt.links.new(tex.outputs["Color"], mx.inputs[6])
            nt.links.new(vc.outputs["Color"], mx.inputs[7])
            base = mx.outputs[2]
    if base is None:
        base = vc.outputs["Color"]
    nt.links.new(base, bsdf.inputs["Base Color"])
    rp = folder / f"{stem}_roughness.jpg"
    if not rp.exists():
        rp = folder / f"{stem}_roughness.png"
    if with_roughness and rp.exists():
        rtex = nt.nodes.new("ShaderNodeTexImage")
        rtex.image = bpy.data.images.load(str(rp), check_existing=True)
        rtex.image.colorspace_settings.name = "Non-Color"
        rtex.location = (-760, 40)
        nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])
    npth = folder / f"{stem}_normal.png"
    if npth.exists():
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = bpy.data.images.load(str(npth), check_existing=True)
        ntex.image.colorspace_settings.name = "Non-Color"
        ntex.location = (-760, -320)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nmap.location = (-380, -320)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if coat and "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    MATS[name] = mat
    return mat


# ---------------------------------------------------------------------------
# triangle batches
# ---------------------------------------------------------------------------
def batch(matname, name, smooth=False):
    b = Batch(matname, name, smooth=smooth)
    BATCHES[(matname, name, smooth)] = b
    return b


class Batch:
    def __init__(self, matname, name, smooth=False, default_col=(1.0, 1.0, 1.0)):
        self.matname = matname
        self.name = name
        self.smooth = smooth
        self.default_col = default_col
        self.verts = []
        self.cols = []
        self.uvs = []
        self.faces = []

    def v(self, co, col=None, uv=(0.0, 0.0)):
        self.verts.append((float(co[0]), float(co[1]), float(co[2])))
        self.cols.append(tuple(col) if col is not None else self.default_col)
        self.uvs.append((float(uv[0]), float(uv[1])))
        return len(self.verts) - 1

    def face(self, ids):
        self.faces.append(tuple(ids))

    def poly(self, pts, cols=None, uvs=None):
        ids = []
        for i, p in enumerate(pts):
            ids.append(self.v(p, cols[i] if cols else None, uvs[i] if uvs else (0.0, 0.0)))
        self.faces.append(tuple(ids))
        return ids

    def flush(self):
        if not self.faces:
            return None
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.verts, [], self.faces)
        me.update()
        mat = MATS[self.matname]
        me.materials.append(mat)
        for p in me.polygons:
            p.use_smooth = self.smooth
        uv = me.uv_layers.new(name="UVMap")
        flat_uv = []
        for l in me.loops:
            flat_uv.extend(self.uvs[l.vertex_index])
        uv.data.foreach_set("uv", flat_uv)
        ca = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="POINT")
        flat_col = []
        for c in self.cols:
            flat_col.extend((c[0], c[1], c[2], 1.0))
        ca.data.foreach_set("color", flat_col)
        try:
            me.color_attributes.active_color = ca
            me.color_attributes.render_color_index = 0
        except Exception:
            pass
        obj = bpy.data.objects.new(self.name, me)
        B.CURRENT_COLL.objects.link(obj)
        root = bpy.data.objects.get(B.ASSET)
        if root is not None:
            obj.parent = root
        return obj


def flush_all():
    n = 0
    for b in BATCHES.values():
        if b.flush() is not None:
            n += 1
    return n


def reset_asset(name, seed=1):
    """Factory-reset Blender for one Phase 4 asset, keeping Phase 4 output folders."""
    B.SOURCES = P4 / "sources"
    B.RENDERS = P4 / "renders"
    root = B.reset(name, seed=seed)
    MATS.clear()
    BATCHES.clear()
    return root


# ---------------------------------------------------------------------------
# generic geometry helpers
# ---------------------------------------------------------------------------
def frame_from_dir(d, hint=None):
    d = Vector(d).normalized()
    h = Vector(hint) if hint is not None else (Vector((0, 0, 1)) if abs(d.z) < 0.92 else Vector((1, 0, 0)))
    u = h - d * h.dot(d)
    if u.length < 1e-5:
        h = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = h - d * h.dot(d)
    u.normalize()
    v = d.cross(u).normalized()
    return u, v, d


def catmull(pts, samples_per=4):
    P = [Vector(p) for p in pts]
    out = []
    for i in range(len(P) - 1):
        p0 = P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[i + 1]
        p3 = P[min(i + 2, len(P) - 1)]
        for s in range(samples_per):
            t = s / samples_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return out


def add_tube(tub, pts, radii, sides=8, cols=None, cap=True, closed=False, hint=None,
             radial=None, twist=0.0, cap_cols=None, col_fn=None, u_scale=1.0, v_scale=1.0):
    """Parallel-transport tube. cols: per-ring colour or single colour. col_fn(i,k,p,base)->col."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if isinstance(radii, (int, float)):
        radii = [radii] * n
    if len(radii) == 1:
        radii = radii * n
    if cols is None:
        cols = [tub.default_col] * n
    elif isinstance(cols, tuple) and len(cols) == 3 and isinstance(cols[0], (int, float)):
        cols = [cols] * n
    tang = []
    for i in range(n):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        tang.append(t)
    nrm = Vector(hint) if hint is not None else (Vector((0, 0, 1)) if abs(tang[0].z) < 0.92 else Vector((1, 0, 0)))
    nrm = nrm - tang[0] * nrm.dot(tang[0])
    if nrm.length < 1e-5:
        nrm = Vector((1, 0, 0)) - tang[0] * tang[0].x
    nrm.normalize()
    arc = 0.0
    rings = []
    for i in range(n):
        if i > 0:
            arc += (pts[i] - pts[i - 1]).length
            nrm = nrm - tang[i] * nrm.dot(tang[i])
            if nrm.length < 1e-5:
                nrm = Vector((1, 0, 0)) - tang[i] * tang[i].x
            nrm.normalize()
        binrm = tang[i].cross(nrm).normalized()
        ring = []
        for k in range(sides):
            a = TAU * k / sides + twist * i
            rr = radii[i] * (radial(a, i, n) if radial else 1.0)
            p = pts[i] + (nrm * math.cos(a) + binrm * math.sin(a)) * rr
            cc = col_fn(i, k, p, cols[i]) if col_fn else cols[i]
            ring.append(tub.v(p, cc, (k / sides * u_scale, arc * v_scale)))
        rings.append(ring)
    for i in range(n if closed else n - 1):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(sides):
            k2 = (k + 1) % sides
            tub.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    if cap and not closed:
        for ring, cc, fl in ((rings[0], cols[0], False), (rings[-1], cols[-1], True)):
            c = Vector((0, 0, 0))
            for idx in ring:
                c += Vector(tub.verts[idx])
            c /= len(ring)
            ccol = cap_cols if cap_cols is not None else cc
            ci = tub.v(c + tang[0] * 0.0 if fl is False else c + tang[-1] * 0.0, ccol, (0.5, 0.5))
            for k in range(sides):
                k2 = (k + 1) % sides
                tub.faces.append((ring[k], ring[k2], ci) if fl else (ring[k2], ring[k], ci))
    return rings


def add_blob(tub, center, radii, col, subdiv=2, seed=0.0, rough=0.2, freq=1.25,
             col_fn=None, flat_bottom=None, flat=False, smooth=True, deform=None,
             col_top=None, rot=0.0):
    """Noise-deformed icosphere. col_fn(p_local, d, up_t, radial)->col overrides col."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.verts.ensure_lookup_table()
    off = Vector((seed * 3.17 + 5.1, seed * 1.91 - 2.3, seed * 0.73 + 1.7))
    pts = []
    for v in bm.verts:
        d = v.co.normalized()
        rr = 1.0 + rough * n2(d.x * freq + off.x, d.y * freq + off.y, seed) \
            + rough * 0.45 * n2(d.z * freq * 2.1 + off.y, d.x * freq * 2.1 + off.z, seed + 4.2)
        if deform is not None:
            rr = deform(d, rr)
        p = Vector((d.x * rr * radii[0], d.y * rr * radii[1], d.z * rr * radii[2]))
        if rot:
            ca, sa = math.cos(rot), math.sin(rot)
            p = Vector((p.x * ca - p.y * sa, p.x * sa + p.y * ca, p.z))
        if flat_bottom is not None and p.z < flat_bottom:
            p.z = flat_bottom
        pts.append(p)
    bm.free()
    cx, cy, cz = center
    wp = [Vector((cx + p.x, cy + p.y, cz + p.z)) for p in pts]

    def colour_for(p, d):
        up_t = clamp(d.z * 0.5 + 0.5)
        if col_fn is not None:
            return col_fn(p, d, up_t, math.sqrt(d.x * d.x + d.y * d.y))
        if col_top is not None:
            return lerp(col, col_top, smoothstep(0.35, 0.95, up_t))
        return col

    ds = _ico_dirs(subdiv)
    if not flat:
        ids = []
        for p, d in zip(wp, ds):
            ids.append(tub.v(p, colour_for(p, d), (d.x * 0.5 + 0.5, d.y * 0.5 + 0.5)))
        for f in _ico_faces(subdiv):
            tub.faces.append((ids[f[0]], ids[f[1]], ids[f[2]]))
    else:
        for f in _ico_faces(subdiv):
            ids = []
            for fi in f:
                p, d = wp[fi], ds[fi]
                ids.append(tub.v(p, colour_for(p, d), (d.x * 0.5 + 0.5, d.y * 0.5 + 0.5)))
            tub.faces.append(tuple(ids))


_ICO_CACHE = {}


def _ico_dirs(subdiv):
    if subdiv not in _ICO_CACHE:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        bm.verts.ensure_lookup_table()
        ds = [v.co.normalized() for v in bm.verts]
        bm.free()
        _ICO_CACHE[subdiv] = ds
    return _ICO_CACHE[subdiv]


def _ico_faces(subdiv):
    key = ("f", subdiv)
    if key not in _ICO_CACHE:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        bm.verts.ensure_lookup_table()
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        _ICO_CACHE[key] = faces
    return _ICO_CACHE[key]


def add_ribbon(tub, pts, widths, cols, normals, side=None, uvs=None):
    """Flat ribbon along pts; widths per station (full width), cols per station."""
    n = len(pts)
    rings = []
    for i in range(n):
        p = Vector(pts[i])
        if side is not None:
            s = Vector(side[i])
        else:
            if i == 0:
                t = Vector(pts[1]) - p
            elif i == n - 1:
                t = p - Vector(pts[i - 1])
            else:
                t = Vector(pts[i + 1]) - Vector(pts[i - 1])
            nrm = Vector(normals[i])
            s = t.cross(nrm)
            if s.length < 1e-6:
                s = Vector((1, 0, 0))
            s.normalize()
        c = cols[i]
        left = p + s * widths[i] * 0.5
        right = p - s * widths[i] * 0.5
        cl = c[0] if isinstance(c[0], (tuple, list)) else c
        cr = c[1] if isinstance(c[0], (tuple, list)) else c
        rings.append((tub.v(left, cl, (0.0, i * 0.25)), tub.v(right, cr, (1.0, i * 0.25))))
    for i in range(n - 1):
        a, b = rings[i]
        c, d = rings[i + 1]
        tub.faces.append((a, b, d, c))


def add_cone(tub, base, tip, r, sides=5, cols=None, cap=False):
    base, tip = Vector(base), Vector(tip)
    u, v, d = frame_from_dir(tip - base)
    ring = []
    c0 = cols[0] if cols else tub.default_col
    c1 = cols[1] if cols else c0
    for k in range(sides):
        a = TAU * k / sides
        ring.append(tub.v(base + (u * math.cos(a) + v * math.sin(a)) * r, c0))
    ti = tub.v(tip, c1)
    for k in range(sides):
        tub.faces.append((ring[k], ring[(k + 1) % sides], ti))


# ---------------------------------------------------------------------------
# stage / render helpers
# ---------------------------------------------------------------------------
def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def _try_gpu(scene):
    """Prefer the installed RTX card; silently fall back to CPU."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
            except Exception:
                continue
            prefs.get_devices()
            ok = False
            for d in prefs.devices:
                d.use = d.type == dev_type
                if d.use:
                    ok = True
            if ok:
                scene.cycles.device = "GPU"
                print(f"[render] using {dev_type} GPU", flush=True)
                return True
    except Exception as exc:  # pragma: no cover
        print("[render] GPU setup failed:", exc, flush=True)
    scene.cycles.device = "CPU"
    return False


def render_views(name, views, ground_color=(0.42, 0.52, 0.62), sky=(0.36, 0.52, 0.74),
                 sun_color=(1.0, 0.90, 0.78), sun_energy=3.6, ground_z=-0.03, ground_size=420,
                 exposure=0.15, sky_strength=0.9, res=(1024, 768), sun_rot=(52, 10, -42),
                 fill_energy=1500.0, ground_rough=0.88, samples_default=40, world_only=False,
                 render_log=None):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    _try_gpu(scene)
    stage = bpy.data.collections.new("STAGE_PREVIEW_ONLY")
    scene.collection.children.link(stage)
    if not world_only:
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
        gb.inputs["Roughness"].default_value = ground_rough
        me.materials.append(gm)
    world = bpy.data.worlds.new("stage_world")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*sky, 1)
    bg.inputs["Strength"].default_value = sky_strength
    scene.world = world
    sd = bpy.data.lights.new("stage_sun", "SUN")
    sd.energy = sun_energy
    sd.color = sun_color
    sd.angle = math.radians(4.5)
    so = bpy.data.objects.new("stage_sun", sd)
    so.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    stage.objects.link(so)
    ad = bpy.data.lights.new("stage_fill", "AREA")
    ad.energy = fill_energy
    ad.size = 30
    ad.color = (0.65, 0.80, 1.0)
    ao = bpy.data.objects.new("stage_fill", ad)
    ao.location = (-28, 24, 30)
    look_at(ao, (0, 0, 2))
    stage.objects.link(ao)
    cd = bpy.data.cameras.new("stage_cam")
    cd.lens = 42
    cd.clip_start = 0.05
    cd.clip_end = 5000
    cam = bpy.data.objects.new("stage_cam", cd)
    stage.objects.link(cam)
    scene.camera = cam
    out = []
    for view in views:
        cam.location = Vector(view["pos"])
        cd.lens = view.get("lens", 42)
        if view.get("ortho"):
            cd.type = "ORTHO"
            cd.ortho_scale = view["ortho"]
        else:
            cd.type = "PERSP"
        look_at(cam, Vector(view["target"]))
        scene.render.filepath = str(B.RENDERS / f"{name}_{view['name']}.png")
        scene.cycles.samples = view.get("samples", samples_default)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        msg = f"rendered {scene.render.filepath} in {time.time() - t0:.1f}s"
        print(msg, flush=True)
        out.append(msg)
        if render_log is not None:
            render_log.append(msg)
    return out
