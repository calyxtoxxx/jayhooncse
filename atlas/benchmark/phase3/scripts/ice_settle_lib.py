"""Shared construction helpers for the Phase 3 Ice settlements / creatures / flags family.

Only writes inside atlas/benchmark/phase3/{sources,renders} and the benchmark GLB export folder.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P3 = HERE.parent
BENCH = P3.parent
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import atlas_bench as B

P3TEX = P3 / "textures" / "phase3_ice_settlement"
PI, TAU = math.pi, math.tau
R = random.Random(1)


def init(asset, seed=1, res=(1024, 768), samples=32):
    """Reset Blender, retarget output folders to phase3, seed RNG."""
    global R
    root = B.reset(asset, seed=seed)
    R = random.Random(seed * 7 + 13)
    B.SOURCES = P3 / "sources"
    B.RENDERS = P3 / "renders"
    B.SOURCES.mkdir(parents=True, exist_ok=True)
    B.RENDERS.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.view_settings.look = "AgX - Medium High Contrast"
    return root


def pbr3(name, stem, uv_tile=1.0, rough=0.6, metal=0.0, normal_strength=1.0,
         emit_color=None, emit_strength=0.0, double_sided=False, coat=0.0):
    """PBR material for the compact phase3_ice_settlement JPEG/PNG map sets."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.1
    base = P3TEX / f"{stem}_basecolor.jpg"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(base), check_existing=True)
    tex.location = (-620, 260)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    rp = P3TEX / f"{stem}_roughness.jpg"
    if rp.exists():
        rt = nt.nodes.new("ShaderNodeTexImage")
        rt.image = bpy.data.images.load(str(rp), check_existing=True)
        rt.image.colorspace_settings.name = "Non-Color"
        rt.location = (-620, -20)
        nt.links.new(rt.outputs["Color"], bsdf.inputs["Roughness"])
    npth = P3TEX / f"{stem}_normal.jpg"
    if not npth.exists():
        npth = P3TEX / f"{stem}_normal.png"
    if npth.exists():
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = bpy.data.images.load(str(npth), check_existing=True)
        ntex.image.colorspace_settings.name = "Non-Color"
        ntex.location = (-620, -300)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nmap.location = (-300, -300)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    mat.use_backface_culling = not double_sided
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


# ---------------------------------------------------------------------------
# Generic geometry helpers
# ---------------------------------------------------------------------------
def loft(name, rings, mat, cap_start=True, cap_end=True, smooth=True, coll=None, uv_tile=None):
    """Closed-loop skin through a list of rings (each a list of xyz points)."""
    n = len(rings[0])
    verts = [tuple(p) for ring in rings for p in ring]
    faces = []
    for j in range(len(rings) - 1):
        a, b = j * n, (j + 1) * n
        for k in range(n):
            k2 = (k + 1) % n
            faces.append((a + k, a + k2, b + k2, b + k))
    if cap_start:
        faces.append(tuple(reversed(range(n))))
    if cap_end:
        base = (len(rings) - 1) * n
        faces.append(tuple(range(base, base + n)))
    return B.mesh_obj(name, verts, faces, mat, coll=coll, smooth=smooth, uv_tile=uv_tile)


def prism_poly(name, center, U, V, N, outline, depth, mat, coll=None, bevel=0.0, smooth=False):
    """Extrude a 2D outline (u,v) along normal N, centred on center."""
    return B.extrude_poly(name, outline, depth, mat, origin=tuple(center), U=tuple(U), V=tuple(V), N=tuple(N), coll=coll, bevel=bevel, smooth=smooth)


def snow_drift(name, center, radii, seed, mats, amount=0.20, subdiv=2, flat=0.55):
    """mats may be a single material or a list to choose from."""
    mat = R.choice(mats) if isinstance(mats, (list, tuple)) else mats
    return B.ico_blob(name, center, radii, seed, mat, subdiv=subdiv, amount=amount, smooth=True, flat_bottom=-radii[2] * flat, freq=1.15)


def icicle(name, top, length, radius, mat, lean=(0.0, 0.0), sides=6, seed=0):
    rr = random.Random(seed)
    top = Vector(top)
    down = Vector((0, 0, -1))
    lv = Vector((lean[0], lean[1], 0))
    pts = [top, top + down * length * 0.30 + lv * 0.30, top + down * length * 0.66 + lv * 0.72,
           top + down * length * 0.88 + lv * 0.94 + Vector((rr.uniform(-0.03, 0.03), rr.uniform(-0.03, 0.03), 0)),
           top + down * length + lv + Vector((rr.uniform(-0.04, 0.04), rr.uniform(-0.04, 0.04), 0))]
    radii = [radius, radius * 0.92, radius * 0.52, radius * 0.20, 0.006]
    return B.tube(name, pts, radii, sides, mat, smooth=False, twist=rr.uniform(-0.3, 0.3))


def dome_block(name, cx, cy, radius, depth, z_spring, z_height, a0, a1, e0, e1, mat, bevel=0.035, jitter=0.0):
    """One snow-block wedge on an ellipsoidal dome (azimuth a, elevation e)."""
    rr = random.Random(hash((name, round(a0, 4), round(e0, 4))) & 0x7FFFFFFF)
    bm = bmesh.new()
    vs = []
    jout = rr.uniform(-jitter, jitter) if jitter else 0.0

    def pt(a, e, inner):
        r = radius * math.cos(e) - (depth if inner else 0.0) + (0 if inner else jout)
        return (cx + math.cos(a) * r, cy + math.sin(a) * r, z_spring + z_height * math.sin(e) + (0 if inner else rr.uniform(-0.012, 0.012)))

    for inner in (False, True):
        for (a, e) in ((a0, e0), (a1, e0), (a1, e1), (a0, e1)):
            vs.append(bm.verts.new(pt(a, e, inner)))
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([vs[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    return B._finish_mesh(name, bm, mat, None, smooth=False, bevel=bevel, bevel_segments=1, uv_tile=None)


def circle_tube(name, center, U, V, radius, minor, mat, segments=24, sides=7):
    c, U, V = Vector(center), Vector(U).normalized(), Vector(V).normalized()
    pts = [tuple(c + U * (math.cos(a) * radius) + V * (math.sin(a) * radius)) for a in [TAU * i / segments for i in range(segments)]]
    return B.tube(name, pts, minor, sides, mat, smooth=True, closed=True)


def star_emblem(prefix, center, U, V, N, radius, mat, thick=0.04, width=None, arms=6, branches=True,
                ring=False, gem=None, gem_len=0.10, gem_radius=0.07, core=None, coll=None):
    """Embossed snowflake / rune-star centred at `center`, lying in the U,V plane, resting on +N."""
    c, U, V, N = Vector(center), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    width = width or radius * 0.085
    off = thick * 0.5

    def P(u, v, d=0.0):
        return c + U * u + V * v + N * (d + off)

    for k in range(arms):
        a = TAU * k / arms + PI / 2
        d = U * math.cos(a) + V * math.sin(a)
        dt = -U * math.sin(a) + V * math.cos(a)
        p0 = c + d * radius * 0.10 + N * off
        p1 = c + d * radius + N * off
        B.beam(f"{prefix}_arm_{k}", p0, p1, width, thick, mat, up=N, bevel=0.0, coll=coll)
        if branches:
            for t, ln in ((0.48, 0.30), (0.76, 0.18)):
                m = c + d * radius * t + N * off
                for s in (-1, 1):
                    e = m + (d * math.cos(0.95) + dt * s * math.sin(0.95)) * radius * ln
                    B.beam(f"{prefix}_twig_{k}_{t}_{s}", m, e, width * 0.72, thick * 0.9, mat, up=N, bevel=0.0, coll=coll)
            # small crystal tip on alternate arms
            if gem is not None and k % 2 == 0:
                tip = c + d * radius * 1.01 + N * (off + thick)
                B.crystal(f"{prefix}_tip_{k}", tuple(tip), tuple(N), radius * 0.13, radius * 0.035, 5, gem, seed=9000 + k, twist=0.2, rough=0.15, flat=False, coll=coll)
    if ring:
        circle_tube(f"{prefix}_ring", c + N * (off + thick * 0.15), U, V, radius * 1.12, max(0.018, radius * 0.045), mat, segments=20, sides=5)
    if core is not None:
        circum = radius * 0.20
        pts = [(math.cos(PI / 4 + q * PI / 2) * circum, math.sin(PI / 4 + q * PI / 2) * circum) for q in range(4)]
        B.extrude_poly(f"{prefix}_core", pts, thick * 1.15, core, origin=tuple(c + N * (off + thick * 0.2)), U=U, V=V, N=N, coll=coll, bevel=thick * 0.25)
    if gem is not None:
        B.crystal(f"{prefix}_gem", tuple(c + N * (off + thick * 0.25)), tuple(N), gem_len, gem_radius, 6, gem, seed=9100 + int(radius * 100), twist=0.3, rough=0.16, flat=False, coll=coll)


def rune_glyph(name, center, U, V, N, h, mat, kind=0, thick=0.035, width=None, coll=None):
    """Angular carved glyph in a U,V plane."""
    c, U, V, N = Vector(center), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    width = width or h * 0.11
    w = h * 0.5
    patterns = [
        [[(-w, -w), (-w, w), (w, w), (w, -w)], [(-w, 0), (w, 0)]],
        [[(-w, -w), (-w, w), (w, 0), (-w, -w)], [(w, 0), (w, w)]],
        [[(-w, w), (0, -w), (w, w)], [(0, 0), (w * 0.7, 0)]],
        [[(-w, w), (-w, -w), (w, -w)], [(w, -w), (w, 0), (0, 0)]],
        [[(0, -w), (0, w)], [(-w, w * 0.3), (0, -w * 0.25), (w, w * 0.3)]],
        [[(-w, w), (0, 0), (-w, -w)], [(0, 0), (w, w)], [(0, 0), (w, -w)]],
    ]
    segs = patterns[kind % len(patterns)]
    for si, seg in enumerate(segs):
        for j in range(len(seg) - 1):
            a, b = seg[j], seg[j + 1]
            p0 = c + U * a[0] + V * a[1] + N * thick
            p1 = c + U * b[0] + V * b[1] + N * thick
            B.beam(f"{name}_{si}_{j}", p0, p1, width, thick * 1.5, mat, up=N, bevel=0.0, coll=coll)


def fish(name, center, length, heading, tilt, roll, body_mat, fin_mat, belly_mat=None, eye_mat=None, seed=0):
    """Authored little fish: lofted fusiform body, forked tail, dorsal + pectoral fins, eyes.
    Local +X is nose, +Z is back. heading about Z, tilt about local Y, roll about local X.
    """
    c = Vector(center)
    Rot = Euler((roll, tilt, heading), "XYZ").to_matrix()

    def W(p):
        return tuple(c + Rot @ (Vector(p) * length))

    rings = []
    xs = [-0.50, -0.42, -0.30, -0.14, 0.04, 0.22, 0.36, 0.46, 0.50]
    hs = [0.035, 0.11, 0.185, 0.225, 0.23, 0.20, 0.14, 0.07, 0.018]
    ws = [0.025, 0.06, 0.095, 0.115, 0.12, 0.10, 0.07, 0.035, 0.01]
    for x, h, w in zip(xs, hs, ws):
        ring = []
        for k in range(10):
            a = TAU * k / 10
            ring.append(W((x, math.cos(a) * w, math.sin(a) * h - 0.02 * (1 - abs(x)) * 0.3)))
        rings.append(ring)
    loft(name + "_body", rings, body_mat, smooth=True)
    # forked tail in local XZ plane, thin along Y
    tail = [(-0.43, 0.0, 0.055), (-0.76, 0.0, 0.27), (-0.64, 0.0, 0.02), (-0.80, 0.0, -0.23), (-0.43, 0.0, -0.06)]
    verts = [W(p) for p in [(x, 0.018, z) for x, _, z in tail]] + [W(p) for p in [(x, -0.018, z) for x, _, z in tail]]
    n = len(tail)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    B.mesh_obj(name + "_tail", verts, faces, fin_mat, smooth=False)
    dorsal = [(-0.16, 0.0, 0.19), (-0.06, 0.0, 0.37), (0.08, 0.0, 0.36), (0.17, 0.0, 0.20)]
    verts = [W(p) for p in [(x, 0.014, z) for x, _, z in dorsal]] + [W(p) for p in [(x, -0.014, z) for x, _, z in dorsal]]
    n = len(dorsal)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    B.mesh_obj(name + "_dorsal", verts, faces, fin_mat, smooth=False)
    for s in (-1, 1):
        pec = [(0.2, s * 0.09, -0.02), (0.04, s * 0.30, -0.10), (-0.07, s * 0.26, -0.12)]
        verts = [W(p) for p in [(x, y, z + 0.012) for x, y, z in pec]] + [W(p) for p in [(x, y, z - 0.012) for x, y, z in pec]]
        faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        B.mesh_obj(f"{name}_pectoral_{s}", verts, faces, fin_mat, smooth=False)
        ep = length * 0.035
        ec = c + Rot @ Vector((0.36 * length, s * length * 0.065, length * 0.085))
        B.sphere_uv(f"{name}_eye_{s}", tuple(ec), (ep, ep, ep), eye_mat or fin_mat, segments=6, rings=4)
    if belly_mat is not None:
        # pale belly stripe as a slim lofted shell
        brings = []
        for x, h, w in zip(xs[1:-1], hs[1:-1], ws[1:-1]):
            ring = []
            for k in range(5):
                a = -PI * 0.5 + (k / 4 - 0.5) * 1.45
                ring.append(W((x * 0.86, math.cos(a) * w * 1.04, math.sin(a) * h * 1.04 - 0.02)))
            brings.append(ring)
        verts = [p for ring in brings for p in ring]
        faces = []
        m = 5
        for j in range(len(brings) - 1):
            for k in range(m - 1):
                a = j * m + k
                faces.append((a, a + 1, a + m + 1, a + m))
        B.mesh_obj(name + "_belly", verts, faces, belly_mat, smooth=True)


def finish(NAME, views, metadata=None, ground_color=(0.30, 0.40, 0.54), sun_color=(1.0, 0.86, 0.74),
           sun_energy=3.0, sky=(0.28, 0.42, 0.66), exposure=0.12, ground_z=-0.03, render=True):
    """Compute stats, save editable .blend, export GLB via atlas_bench, write stats JSON and render plate(s)."""
    stats = B.asset_stats()
    print("SOURCE_STATS", NAME, stats["triangles"], stats["size_xyz"], flush=True)
    B.save_source(NAME)
    export_stats, glb_path = B.export_glb(NAME)
    export_stats["source_stats"] = stats
    if metadata:
        export_stats["metadata"] = metadata
    B.write_stats(NAME, export_stats)
    print("STATS_JSON " + NAME + " " + __import__("json").dumps(export_stats), flush=True)
    if render:
        B.stage_and_render(NAME, views, ground_color=ground_color, sun_color=sun_color, sun_energy=sun_energy,
                           sky=sky, exposure=exposure, ground_z=ground_z)
    return export_stats
