"""Shared geometry + material helpers for the Phase 2 Ice Kingdom relic assets.

Only reads atlas_bench helpers; never modifies them. All assets are authored
in Blender coordinates: X horizontal, +Y front, Z up, origin on the ground.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent.parent
sys.path.insert(0, str(BENCH))
import bpy
from mathutils import Vector, Matrix
import atlas_bench as B

P2 = HERE.parent
B.SOURCES = P2 / "sources"
B.RENDERS = P2 / "renders"
B.EXPORTS = BENCH.parent.parent / "atlas" / "assets" / "models" / "benchmarks"
for _p in (B.SOURCES, B.RENDERS, B.EXPORTS):
    _p.mkdir(parents=True, exist_ok=True)

TEXF = "phase2_ice_relics"
PI, TAU = math.pi, math.tau
M = {}


def make_materials():
    """Six image-backed relic PBR sets + a small palette of flat accents."""
    M.clear()
    M["ice"] = B.pbr("relic_carved_ice", TEXF, "relic_carved_ice", rough=0.28, metal=0.02, normal_strength=0.7, uv_tile=2.3)
    M["glacier"] = B.pbr("relic_glacier_blue", TEXF, "relic_glacier_blue", rough=0.2, metal=0.03, normal_strength=0.7, uv_tile=1.9)
    M["aurora"] = B.pbr("relic_aurora_cyan", TEXF, "relic_aurora_cyan", rough=0.16, metal=0.02, normal_strength=0.6, uv_tile=1.5)
    M["stone"] = B.pbr("relic_rime_stone", TEXF, "relic_rime_stone", rough=0.82, normal_strength=1.2, uv_tile=2.3)
    M["bronze"] = B.pbr("relic_frost_bronze", TEXF, "relic_frost_bronze", rough=0.5, metal=0.72, normal_strength=0.9, uv_tile=1.6)
    M["snow"] = B.pbr("relic_packed_snow", TEXF, "relic_packed_snow", rough=0.82, normal_strength=0.6, uv_tile=1.9)
    # flat accents (kept deliberately restrained so glow never clips to white)
    M["glow"] = B.flat("relic_glow_crystal", (0.045, 0.36, 0.72), rough=0.14, emit_color=(0.04, 0.38, 0.92), emit_strength=1.05, coat=0.5)
    M["glow_soft"] = B.flat("relic_glow_soft", (0.10, 0.56, 0.78), rough=0.18, emit_color=(0.07, 0.50, 0.86), emit_strength=0.65, coat=0.4)
    M["rune"] = B.flat("relic_rune_cyan", (0.07, 0.55, 0.86), rough=0.2, emit_color=(0.05, 0.52, 1.0), emit_strength=1.25)
    M["amber"] = B.flat("relic_amber_glow", (0.95, 0.55, 0.18), rough=0.18, emit_color=(1.0, 0.42, 0.10), emit_strength=1.0, coat=0.3)
    M["eye"] = B.flat("relic_amber_eye", (0.96, 0.52, 0.10), rough=0.12, emit_color=(1.0, 0.40, 0.06), emit_strength=0.62, coat=0.7)
    M["orb"] = B.flat("relic_orb_teal", (0.04, 0.36, 0.58), rough=0.12, emit_color=(0.04, 0.42, 0.72), emit_strength=0.6, coat=0.8)
    M["void"] = B.flat("relic_deep_void", (0.018, 0.038, 0.075), rough=0.32, metal=0.2)
    M["white"] = B.flat("relic_hoar_frost", (0.77, 0.89, 0.94), rough=0.3, metal=0.0)
    M["silver"] = B.flat("relic_frost_silver", (0.62, 0.76, 0.82), rough=0.3, metal=0.62)
    M["pane"] = B.flat("relic_ice_glass", (0.20, 0.55, 0.74), rough=0.08, metal=0.0, alpha=0.16, double_sided=True, emit_color=(0.08, 0.42, 0.66), emit_strength=0.08)
    M["ember"] = B.flat("relic_core_ember", (0.16, 0.60, 0.92), rough=0.15, emit_color=(0.12, 0.62, 1.0), emit_strength=1.55)
    return M


def rand_unit(rng):
    return Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()


# ---------------------------------------------------------------------------
# Faceted crystal prisms
# ---------------------------------------------------------------------------
SHARD_TS = [0.0, 0.07, 0.17, 0.32, 0.50, 0.68, 0.83, 0.93, 1.0]
SHARD_RS = [0.66, 0.90, 1.0, 0.985, 0.93, 0.85, 0.72, 0.52, 0.30]
BROKEN_TS = [0.0, 0.08, 0.2, 0.38, 0.58, 0.76, 0.9, 1.0]
BROKEN_RS = [0.74, 0.94, 1.0, 0.99, 0.95, 0.9, 0.84, 0.76]


def prism(name, base, direction, length, radius, sides, mat, seed=1,
          bend=(0, 0, 0), twist=0.32, rough=0.16, tip=0.3, broken=False,
          scale_u=1.0, scale_v=1.0, u_hint=None, rings=None, tip_shift=(0, 0, 0),
          cap=True, coll=None, gl=0.0):
    """Irregular multi-ring faceted crystal. ``broken`` gives a truncated,
    slanted crown instead of a point. gl adds a small glow to the material
    selection handled by caller (unused here)."""
    rng = random.Random(seed)
    base = Vector(base)
    axis = Vector(direction).normalized()
    if u_hint is not None:
        h = Vector(u_hint)
        u = h - axis * h.dot(axis)
        if u.length < 1e-5:
            h = Vector((0, 1, 0))
            u = h - axis * h.dot(axis)
        u.normalize()
    else:
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    bendv = Vector(bend)
    if rings is None:
        ts, rs = (BROKEN_TS, BROKEN_RS) if broken else (SHARD_TS, SHARD_RS)
    else:
        ts, rs = rings
    phase = rng.uniform(0, TAU)
    verts, faces, rids = [], [], []
    for j, (t, rr) in enumerate(zip(ts, rs)):
        center = base + axis * (length * t) + bendv * (t * t)
        # subtle lateral growth offset per ring keeps facets off-axis
        wob = 0.045 * radius * math.sin(seed * 1.7 + t * 5.3)
        center = center + u * wob + v * (wob * 0.6)
        ids = []
        for k in range(sides):
            a = phase + TAU * k / sides + twist * t + 0.18 * math.sin(seed + t * 3.0)
            rr_k = radius * rr
            if j == 0:
                rr_k *= 0.86 + rng.uniform(-rough, rough)
            else:
                rr_k *= 1 + rng.uniform(-rough, rough)
            p = center + u * (math.cos(a) * rr_k * scale_u) + v * (math.sin(a) * rr_k * scale_v)
            ids.append(len(verts))
            verts.append(tuple(p))
        rids.append(ids)
    for j in range(len(rids) - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rids[j][k], rids[j][k2], rids[j + 1][k2], rids[j + 1][k]))
    last = rids[-1]
    if broken:
        # slanted truncated crown: ring vertices already carry a slanted z push,
        # close with a low faceted pyramid cap.
        topc = base + axis * (length * 1.035) + bendv + Vector(tip_shift)
        ci = len(verts)
        verts.append(tuple(topc))
        for k in range(sides):
            faces.append((last[k], last[(k + 1) % sides], ci))
    else:
        tipc = base + axis * (length + radius * tip) + bendv + Vector(tip_shift)
        ti = len(verts)
        verts.append(tuple(tipc))
        for k in range(sides):
            faces.append((last[k], last[(k + 1) % sides], ti))
    if cap:
        faces.append(tuple(reversed(rids[0])))
    obj = B.mesh_obj(name, verts, faces, mat, coll=coll, smooth=False)
    return obj


def broken_prism(name, base, direction, length, radius, sides, mat, seed=1,
                 bend=(0, 0, 0), slant=(0.35, 0.15), **kw):
    """Truncated crystal pillar with a slanted fracture crown."""
    rng = random.Random(seed)
    axis = Vector(direction).normalized()
    obj = prism(name, base, direction, length, radius, sides, mat, seed=seed,
                bend=bend, broken=True, **kw)
    # Slant the crown ring in world space -> broken, non-horizontal top.
    sv = Vector((slant[0], slant[1], 0.0))
    for v in obj.data.vertices[-sides - 1:-1]:
        v.co.z += sv.x * v.co.x + sv.y * v.co.y + rng.uniform(-0.05, 0.05)
    obj.data.update()
    return obj


def icicle(name, top, length, radius, lean=(0.0, 0.0), mat=None, sides=6, seed=0):
    rr = random.Random(seed)
    top = Vector(top)
    lv = Vector((lean[0], lean[1], 0))
    pts = [top, top + Vector((0, 0, -length * 0.30)) + lv * 0.32,
           top + Vector((0, 0, -length * 0.64)) + lv * 0.72,
           top + Vector((0, 0, -length * 0.86)) + lv + Vector((rr.uniform(-0.035, 0.035), rr.uniform(-0.035, 0.035), 0)),
           top + Vector((0, 0, -length)) + lv + Vector((rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), 0))]
    radii = [radius, radius * 0.95, radius * 0.58, radius * 0.24, 0.006]
    return B.tube(name, pts, radii, sides, mat or M["ice"], smooth=False, twist=rr.uniform(-0.3, 0.3))


def snow_drift(name, center, radii, seed, amount=0.18, subdiv=2, mat=None):
    return B.ico_blob(name, center, radii, seed, mat or M["snow"], subdiv=subdiv, amount=amount,
                      smooth=True, flat_bottom=-radii[2] * 0.55, freq=1.12)


def boulder(name, center, radii, seed, mat=None, subdiv=3, amount=0.22, smooth=False, flat_bottom=None):
    return B.ico_blob(name, center, radii, seed, mat or M["stone"], subdiv=subdiv, amount=amount,
                      smooth=smooth, flat_bottom=flat_bottom, freq=1.25)


def rune(name, center, normal, size, mat, kind=0, up=(0, 0, 1), thick=0.05, width=0.07, depth=0.04, tilt=0.0):
    """Angular carved glyphs built from bevelled stroke segments on any face.
    ``normal`` points out of the face; strokes sit slightly proud of it."""
    n = Vector(normal).normalized()
    upv = Vector(up)
    t = upv.cross(n).normalized()   # horizontal tangent
    v = n.cross(t).normalized()     # up along face
    if abs(tilt) > 1e-6:
        ct, st = math.cos(tilt), math.sin(tilt)
        t, v = t * ct + v * st, -t * st + v * ct
    w, h = size * 0.55, size
    patterns = [
        [[(-w, -h), (-w, h), (w, h), (w, -h)], [(-w, 0), (w, 0)]],
        [[(-w, -h), (-w, h), (w, -h)], [(w, -h), (w, h)]],
        [[(0, -h), (0, h)], [(-w, h * 0.45), (0, 0), (w, h * 0.45)]],
        [[(-w, h), (-w, -h), (w, -h)], [(w, -h), (w, 0), (0, 0)]],
        [[(-w, h), (0, 0), (w, h)], [(-w, -h), (0, 0), (w, -h)]],
        [[(-w, -h), (-w, h), (w, 0), (-w, -h)], [(0, 0), (w, 0), (w, h * 0.7)]],
        [[(-w, h * 0.2), (0, -h), (w, h * 0.2)], [(0, -h), (0, h)], [(-w, -h * 0.4), (w, -h * 0.4)]],
    ]
    segs = patterns[kind % len(patterns)]
    c = Vector(center)
    for si, seg in enumerate(segs):
        for j in range(len(seg) - 1):
            a, b = seg[j], seg[j + 1]
            p0 = c + t * a[0] + v * a[1] + n * depth
            p1 = c + t * b[0] + v * b[1] + n * depth
            B.beam(f"{name}_{si}_{j}", p0, p1, width, thick, mat, up=n, bevel=min(width, thick) * 0.18)


def helix(name, center, z0, z1, radius_fn, turns, radius, mat, sides=5, n=40, phase=0.0, taper=0.15):
    pts, rad = [], []
    for i in range(n + 1):
        t = i / n
        z = z0 + (z1 - z0) * t
        a = phase + TAU * turns * t
        r = radius_fn(z)
        pts.append((center[0] + math.cos(a) * r, center[1] + math.sin(a) * r, z))
        rad.append(radius * (1.0 - taper * t * 0.0))
    return B.tube(name, pts, rad, sides, mat, smooth=True)


# ---------------------------------------------------------------------------
# Save / export / render wrapper
# ---------------------------------------------------------------------------
def finish(name, views, ground_color=(0.20, 0.25, 0.32), sun_color=(1.0, 0.86, 0.74),
           sun_energy=3.2, sky=(0.28, 0.36, 0.52), exposure=0.2, ground_z=-0.02, render=True):
    import json
    stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    B.save_source(name)
    export_stats, glb_path = B.export_glb(name)
    export_stats["source_stats"] = stats
    B.write_stats(name, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    if render:
        bpy.context.scene.render.resolution_x = 1024
        bpy.context.scene.render.resolution_y = 768
        B.stage_and_render(name, views, ground_color=ground_color, sun_color=sun_color,
                           sun_energy=sun_energy, sky=sky, exposure=exposure, ground_z=ground_z)
    return export_stats
