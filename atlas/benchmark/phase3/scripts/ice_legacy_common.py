"""Shared materials, carving helpers and delivery hooks for the Phase 3
Ice mountain-castle and curtain-wall family (ATLAS legacy Ice Kingdom).

Blender 5.3.1, run through blender.exe -b -P <build script>.
Coordinates: X right / east, +Y front, Z up, origin on the ground at centre.
"""
from __future__ import annotations
import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

_HERE = Path(__file__).resolve().parent
_BENCH = _HERE.parents[1]
if str(_BENCH) not in sys.path:
    sys.path.insert(0, str(_BENCH))
import atlas_bench as B  # noqa: E402

P3 = _HERE.parent
TEX_LEGACY = P3 / "textures" / "phase3_ice_legacy"
PI, TAU = math.pi, math.tau


def setup(name, seed):
    """Reset Blender via atlas_bench and point its outputs at phase3/."""
    root = B.reset(name, seed)
    B.SOURCES = P3 / "sources"
    B.RENDERS = P3 / "renders"
    B.SOURCES.mkdir(parents=True, exist_ok=True)
    B.RENDERS.mkdir(parents=True, exist_ok=True)
    return root


def _image(path, non_color=False):
    key = str(path)
    img = B.IMAGES.get(key)
    if img is None:
        img = bpy.data.images.load(key, check_existing=True)
        B.IMAGES[key] = img
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    return img


def pbr_jpg(name, stem, rough=0.6, metal=0.0, normal_strength=1.0, uv_tile=1.0):
    """Image-backed Principled material from the compact legacy JPEG set."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    base_path = TEX_LEGACY / f"{stem}_basecolor.jpg"
    if not base_path.exists():
        raise FileNotFoundError(base_path)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = _image(base_path)
    tex.location = (-620, 260)
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    rpath = TEX_LEGACY / f"{stem}_roughness.jpg"
    if rpath.exists():
        rtex = nt.nodes.new("ShaderNodeTexImage")
        rtex.image = _image(rpath, True)
        rtex.location = (-620, -20)
        nt.links.new(rtex.outputs["Color"], bsdf.inputs["Roughness"])
    npath = TEX_LEGACY / f"{stem}_normal.jpg"
    if npath.exists():
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = _image(npath, True)
        ntex.location = (-620, -300)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nmap.location = (-300, -300)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    mat.use_backface_culling = True
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


# ---------------------------------------------------------------------------
# Shared material palette (coherent ancient Ice Kingdom DNA with Frostgate)
# ---------------------------------------------------------------------------
def palette(full=True):
    p = {}
    p["ashlar"] = pbr_jpg("ice_legacy_ashlar", "ashlar", rough=0.50, metal=0.02, normal_strength=1.15, uv_tile=3.4)
    p["glacial"] = pbr_jpg("ice_legacy_glacial", "glacial", rough=0.24, metal=0.04, normal_strength=1.1, uv_tile=3.2)
    p["deep"] = pbr_jpg("ice_legacy_deep_ice", "deep_ice", rough=0.26, metal=0.05, normal_strength=0.9, uv_tile=2.7)
    p["snow"] = pbr_jpg("ice_legacy_rime_snow", "rime_snow", rough=0.82, normal_strength=0.9, uv_tile=2.6)
    p["bronze"] = pbr_jpg("ice_legacy_bronze", "bronze", rough=0.56, metal=0.76, normal_strength=1.0, uv_tile=2.0)
    p["basalt"] = pbr_jpg("ice_legacy_froststone", "froststone", rough=0.72, metal=0.02, normal_strength=1.3, uv_tile=5.5)
    fl = B.flat
    p["rune"] = fl("ice_legacy_rune_glow", (0.20, 0.72, 0.95), rough=0.14, emit_color=(0.14, 0.62, 1.0), emit_strength=8.0)
    p["rune_amber"] = fl("ice_legacy_rune_amber", (1.0, 0.60, 0.24), rough=0.18, emit_color=(1.0, 0.42, 0.10), emit_strength=6.0)
    p["glow_cyan"] = fl("ice_legacy_heart_crystal", (0.16, 0.64, 0.84), rough=0.12, emit_color=(0.08, 0.52, 0.76), emit_strength=2.6, coat=0.7)
    p["glow_amber"] = fl("ice_legacy_lantern_amber", (0.95, 0.52, 0.20), rough=0.16, emit_color=(1.0, 0.42, 0.11), emit_strength=5.0)
    p["glow_pale"] = fl("ice_legacy_glow_pale", (0.62, 0.86, 0.96), rough=0.10, emit_color=(0.55, 0.84, 1.0), emit_strength=4.2)
    p["glass_dark"] = fl("ice_legacy_window_dark", (0.012, 0.045, 0.085), rough=0.10, metal=0.45)
    p["glass_cyan"] = fl("ice_legacy_window_cyan", (0.10, 0.46, 0.66), rough=0.10, emit_color=(0.10, 0.48, 0.78), emit_strength=3.4)
    p["glass_amber"] = fl("ice_legacy_window_amber", (0.95, 0.52, 0.20), rough=0.14, emit_color=(1.0, 0.42, 0.11), emit_strength=4.6)
    p["cave"] = fl("ice_legacy_cave_dark", (0.008, 0.014, 0.022), rough=0.92, double_sided=True)
    p["iron"] = fl("ice_legacy_dark_iron", (0.035, 0.05, 0.065), rough=0.48, metal=0.70)
    p["banner"] = fl("ice_legacy_banner_midnight", (0.028, 0.075, 0.16), rough=0.88, double_sided=True)
    p["silver"] = fl("ice_legacy_silver_thread", (0.58, 0.75, 0.80), rough=0.34, metal=0.58)
    p["ice_blue"] = fl("ice_legacy_blue_crystal", (0.10, 0.42, 0.68), rough=0.16, metal=0.08, coat=0.6)
    if not full:
        # wall modules only need a lean subset; palette() is still fully registered
        pass
    return p


# ---------------------------------------------------------------------------
# Reusable carving / dressing helpers
# ---------------------------------------------------------------------------
def snow_drift(name, center, radii, seed, amount=0.20, subdiv=2, mat=None, freq=1.15):
    if mat is None:
        mat = B.MATS.get("ice_legacy_rime_snow", "ice_legacy_rime_snow")
    # small pillows only need the 20-face icosahedron; large snowfields keep
    # their smoother 80-face form.  Saves ~10k triangles on the mountain.
    if subdiv == 2 and max(radii) < 1.3:
        subdiv = 1
    return B.ico_blob(name, center, radii, seed, mat, subdiv=subdiv, amount=amount, smooth=True,
                      flat_bottom=-radii[2] * 0.55, freq=freq)


def icicle(name, top, length, radius, lean=(0.0, 0.0), mat="glacial", sides=6, seed=0):
    rr = random.Random(seed)
    top = Vector(top)
    down = Vector((0, 0, -1))
    lv = Vector((lean[0], lean[1], 0))
    pts = [top, top + down * length * 0.30 + lv * 0.35, top + down * length * 0.66 + lv * 0.75,
           top + down * length * 0.88 + lv + Vector((rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), 0)),
           top + down * length + lv + Vector((rr.uniform(-0.07, 0.07), rr.uniform(-0.07, 0.07), 0))]
    radii = [radius, radius * 0.92, radius * 0.52, radius * 0.20, 0.008]
    return B.tube(name, pts, radii, sides, mat, smooth=False, twist=rr.uniform(-0.3, 0.3))


def crystal(name, base, direction, length, radius, sides, mat, seed=1, bend=(0, 0, 0), twist=0.3, rough=0.18, tip_ratio=0.22):
    return B.crystal(name, base, direction, length, radius, sides, mat, seed=seed, bend=bend, twist=twist, rough=rough, tip_ratio=tip_ratio)


GLYPHS = [
    [[(-1, -1), (-1, 1), (1, 1), (1, -1)], [(-1, 0), (1, 0)]],
    [[(-1, -1), (-1, 1), (1, 0), (-1, -1)], [(1, 0), (1, 1)]],
    [[(-1, 1), (0, -1), (1, 1)], [(0, 0), (0.7, 0)]],
    [[(-1, 1), (-1, -1), (1, -1)], [(1, -1), (1, 0), (0, 0)]],
    [[(0, -1), (0, 1)], [(-1, 0.25), (0, -0.2), (1, 0.25)]],
    [[(-1, 1), (0, 0), (-1, -1)], [(0, 0), (1, 1)], [(0, 0), (1, -1)]],
    [[(-1, 1), (1, 1), (-1, -1), (1, -1)], [(-1, 0), (1, 0)]],
    [[(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 0)], [(0, -0.35), (0, 0.35)]],
]


def rune_glyph(name, origin, U, V, N, h, mat, kind=0, wfac=0.48, bar_w=None, bar_d=None, bevel=0.0):
    """Angular rune glyph in the plane spanned by U,V, facing N."""
    O, U, V, N = Vector(origin), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    w = h * wfac
    bw = bar_w if bar_w is not None else max(0.035, h * 0.13)
    bd = bar_d if bar_d is not None else max(0.03, h * 0.11)
    segs = GLYPHS[kind % len(GLYPHS)]
    for si, seg in enumerate(segs):
        for j in range(len(seg) - 1):
            p0, p1 = seg[j], seg[j + 1]
            a = O + U * (p0[0] * w) + V * (p0[1] * h * 0.5)
            b = O + U * (p1[0] * w) + V * (p1[1] * h * 0.5)
            B.beam(f"{name}_{si}_{j}", tuple(a), tuple(b), bw, bd, mat, up=tuple(N), bevel=bevel)


def rune_band(name, center, U, V, N, count, spacing, h, mats, phase=0, bar_w=None, bar_d=None):
    O, U, V, N = Vector(center), Vector(U).normalized(), Vector(V).normalized(), Vector(N).normalized()
    for k in range(count):
        off = (k - (count - 1) / 2) * spacing
        rune_glyph(f"{name}_{k}", O + U * off, U, V, N, h, mats[k % len(mats)], k + phase, bar_w=bar_w, bar_d=bar_d)


def pointed_arch(W, S, H, C_ARCH):
    """Return helpers for a true two-centred pointed arch in (u, v).

    Opening half-width W, springing v=S, apex (0, H).  The right-hand arc is
    centred at u=-C_ARCH, the left-hand arc at u=+C_ARCH.
    """
    YC = (H * H - S * S - W * W - 2 * W * C_ARCH) / (2 * (H - S))
    R = math.sqrt(C_ARCH ** 2 + (H - YC) ** 2)
    A_SPRING = math.asin(max(-1, min(1, (S - YC) / R)))
    A_APEX = math.asin(max(-1, min(1, (H - YC) / R)))

    def point(side, a, add=0.0):
        rr = R + add
        return side * (-C_ARCH + rr * math.cos(a)), YC + rr * math.sin(a)

    def half_width(v, add=0.0):
        if v <= S:
            return W + add
        if v >= H:
            return max(0.0, -C_ARCH + math.sqrt(max(0.0, (R + add) ** 2 - (v - YC) ** 2)))
        rr = R + add
        a = math.asin(max(-1, min(1, (v - YC) / rr)))
        return max(0.0, -C_ARCH + rr * math.cos(a))

    def curve_points(side, add=0.0, n=8):
        return [point(side, A_SPRING + (A_APEX - A_SPRING) * k / n, add) for k in range(n + 1)]

    return dict(W=W, S=S, H=H, C=C_ARCH, YC=YC, R=R, A0=A_SPRING, A1=A_APEX,
                point=point, half_width=half_width, curve=curve_points)


def arch_voussoir(name, arch, side, a0, a1, add_in, add_out, depth, x_center, mat,
                  U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), origin=(0, 0, 0), bevel=0.06, segments=2):
    p = arch["point"]
    poly = [p(side, a0, add_in), p(side, a1, add_in), p(side, a1, add_out), p(side, a0, add_out)]
    return B.extrude_poly(name, poly, depth, mat, origin=(origin[0] + x_center * N[0], origin[1] + x_center * N[1], origin[2] + x_center * N[2]),
                          U=U, V=V, N=N, bevel=bevel, segments=segments)


def arch_ring(label, arch, x_center, face_dir, add_in, add_out, depth, count, mats, U=(0, 1, 0), V=(0, 0, 1), N=(1, 0, 0), origin=(0, 0, 0), bevel=0.06, phase=0, gap=0.006, segments=2):
    for side in (-1, 1):
        for k in range(count):
            a0 = arch["A0"] + (arch["A1"] - arch["A0"]) * k / count + gap
            a1 = arch["A0"] + (arch["A1"] - arch["A0"]) * (k + 1) / count - gap
            mat = mats[(k + (phase if side > 0 else 0) + (0 if side > 0 else 1)) % len(mats)]
            arch_voussoir(f"{label}_{'p' if side > 0 else 'n'}_{k}", arch, side, a0, a1, add_in, add_out, depth,
                          x_center, mat, U=U, V=V, N=N, origin=origin, bevel=bevel, segments=segments)


def lancet_window_x(label, cx, x_face, cz, w, h, glass, mats, nx=1, lit_mat=None, sill=0.22, frame=True):
    """Pointed lancet on an X-facing wall (glass at x_face, facing +X).
    mats: dict from palette. cx is the Y coordinate, cz the sill height."""
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.48 * w), (w * 0.24, h - 0.12 * w), (0, h + 0.22 * w),
           (-w * 0.24, h - 0.12 * w), (-w / 2, h - 0.48 * w)]
    nx = 1 if nx >= 0 else -1
    B.extrude_poly(f"{label}_glass", pts, 0.10, glass, origin=(x_face + nx * 0.03, cx, cz), U=(0, 1, 0), V=(0, 0, 1), N=(nx, 0, 0), bevel=0.02)
    if frame:
        def W2(u, v, out=0.09):
            return (x_face + nx * out, cx + u, cz + v)
        B.beam(f"{label}_sill", W2(-w * 0.64, -0.11), W2(w * 0.64, -0.11), sill, 0.34, mats["ashlar"], up=(0, 0, 1), bevel=0.05, segments=2)
        for s in (-1, 1):
            B.beam(f"{label}_jamb_{s}", W2(s * (w / 2 + 0.07), 0.0), W2(s * (w / 2 + 0.07), h - 0.46 * w), 0.16, 0.25, mats["ashlar"], up=(nx, 0, 0), bevel=0.04)
            B.beam(f"{label}_hood_{s}", W2(s * (w / 2 + 0.12), h - 0.50 * w), W2(0, h + 0.25 * w), 0.19, 0.30, mats["deep"], up=(nx, 0, 0), bevel=0.05)
        B.beam(f"{label}_mull_v", W2(0, 0.02, 0.10), W2(0, h - 0.10 * w, 0.10), 0.055, 0.055, mats["bronze"], up=(nx, 0, 0), bevel=0.012)
        for k in range(2):
            vv = h * (0.34 + 0.28 * k)
            ww = w * (0.47 - 0.04 * k)
            B.beam(f"{label}_mull_h_{k}", W2(-ww, vv, 0.10), W2(ww, vv, 0.10), 0.05, 0.05, mats["bronze"], up=(0, 0, 1), bevel=0.01)


def lancet_window_y(label, x_center, y_face, cz, w, h, glass, mats, ny=1, frame=True):
    """Pointed lancet on a Y-facing wall (facing +Y when ny=+1)."""
    U = (1, 0, 0)
    V = (0, 0, 1)
    N = (0, ny, 0)
    O = Vector((x_center, y_face, cz))
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - 0.48 * w), (w * 0.24, h - 0.12 * w), (0, h + 0.22 * w),
           (-w * 0.24, h - 0.12 * w), (-w / 2, h - 0.48 * w)]
    B.extrude_poly(f"{label}_glass", pts, 0.10, glass, origin=tuple(O + Vector(N) * 0.03), U=U, V=V, N=N, bevel=0.02)
    if frame:
        def W2(u, v, out=0.09):
            return tuple(O + Vector(U) * u + Vector(V) * v + Vector(N) * out)
        B.beam(f"{label}_sill", W2(-w * 0.64, -0.11), W2(w * 0.64, -0.11), 0.34, 0.22, mats["ashlar"], up=(0, 0, 1), bevel=0.05, segments=2)
        for s in (-1, 1):
            B.beam(f"{label}_jamb_{s}", W2(s * (w / 2 + 0.07), 0.0), W2(s * (w / 2 + 0.07), h - 0.46 * w), 0.25, 0.16, mats["ashlar"], up=N, bevel=0.04)
            B.beam(f"{label}_hood_{s}", W2(s * (w / 2 + 0.12), h - 0.50 * w), W2(0, h + 0.25 * w), 0.30, 0.19, mats["deep"], up=N, bevel=0.05)
        B.beam(f"{label}_mull_v", W2(0, 0.02, 0.10), W2(0, h - 0.10 * w, 0.10), 0.055, 0.055, mats["bronze"], up=N, bevel=0.012)
        for k in range(2):
            vv = h * (0.34 + 0.28 * k)
            ww = w * (0.47 - 0.04 * k)
            B.beam(f"{label}_mull_h_{k}", W2(-ww, vv, 0.10), W2(ww, vv, 0.10), 0.05, 0.05, mats["bronze"], up=(0, 0, 1), bevel=0.01)


def lantern(label, top, mats, scale=1.0, arm_from=None, drop=0.0):
    """Bronze hanging lantern; top is the hook point. Emissive amber core."""
    tx, ty, tz = top
    s = scale
    if arm_from is not None:
        ax, ay, az = arm_from
        B.beam(f"{label}_arm", arm_from, (tx, ty, tz + 0.62 * s), 0.08 * s, 0.10 * s, mats["bronze"], up=(0, 0, 1), bevel=0.02)
    B.tube(f"{label}_chain", [(tx, ty, tz + 0.6 * s), (tx, ty, tz + 0.08 * s)], 0.035 * s, 6, mats["iron"])
    B.lathe(f"{label}_cap", [(0.40 * s, 0.0), (0.32 * s, 0.13 * s), (0.15 * s, 0.27 * s), (0.08 * s, 0.42 * s)], 6, mats["bronze"], center=(tx, ty, tz + 0.08 * s), smooth=False)
    B.lathe(f"{label}_glow", [(0.20 * s, 0.0), (0.30 * s, 0.08 * s), (0.30 * s, 0.52 * s), (0.20 * s, 0.60 * s)], 6, mats["glow_amber"], center=(tx, ty, tz - 0.58 * s), smooth=False)
    B.lathe(f"{label}_base", [(0.03 * s, 0.0), (0.22 * s, 0.06 * s), (0.32 * s, 0.16 * s), (0.34 * s, 0.24 * s)], 6, mats["bronze"], center=(tx, ty, tz - 0.82 * s), smooth=False)
    B.crystal(f"{label}_drop", (tx, ty, tz - 0.82 * s), (0, 0, -1), 0.45 * s, 0.11 * s, 6, mats["glow_pale"], seed=abs(hash(label)) % 9973, twist=0.3, rough=0.2)


def banner_y(name, x_center, y_face, top_z, width, length, mats, rows=14, cols=5, wave_amp=0.07, emblem=True, dy=1.0):
    """Heraldic swallow-tail banner on a Y-facing wall (front normal +Y*dy)."""
    base_y = y_face + dy * 0.02
    verts, faces = [], []
    for layer in (0, 1):
        for j in range(rows + 1):
            v = j / rows
            for i in range(cols + 1):
                u = i / cols
                w = (u - 0.5) * width
                z = top_z - v * length + (0.55 * width * (1 - abs(u - 0.5) * 2) if j == rows else 0.0)
                wave = wave_amp * math.sin(v * 8.0 + (0.5 if layer else 0.0)) * math.sin(u * PI) + 0.03 * math.sin(v * 15 + u * 4)
                verts.append((x_center + w, base_y + dy * (layer * 0.045 + wave), z))
    nl = (rows + 1) * (cols + 1)
    for layer in (0, 1):
        off = layer * nl
        for j in range(rows):
            for i in range(cols):
                a = off + j * (cols + 1) + i
                b = a + 1
                c = b + (cols + 1)
                d = a + (cols + 1)
                faces.append((a, b, c, d) if (layer == 0) == (dy > 0) else (a, d, c, b))
    for i in range(cols):
        faces.append((i, i + 1, i + 1 + nl, i + nl))
        b = rows * (cols + 1) + i
        faces.append((b + 1, b, b + nl, b + 1 + nl))
    for j in range(rows):
        a, b = j * (cols + 1), (j + 1) * (cols + 1)
        faces.append((b, a, a + nl, b + nl))
        a2, b2 = j * (cols + 1) + cols, (j + 1) * (cols + 1) + cols
        faces.append((a2, b2, b2 + nl, a2 + nl))
    B.mesh_obj(name + "_cloth", verts, faces, mats["banner"], smooth=True)
    # rod and finials
    yrod = base_y + dy * 0.075
    B.beam(name + "_rod", (x_center - width / 2 - 0.18, yrod, top_z + 0.06), (x_center + width / 2 + 0.18, yrod, top_z + 0.06), 0.09, 0.09, mats["bronze"], up=(0, 0, 1), bevel=0.022)
    for s in (-1, 1):
        B.crystal(f"{name}_finial_{s}", (x_center + s * (width / 2 + 0.16), yrod, top_z + 0.06), (s, 0, 0.08), 0.62, 0.13, 6, mats["glow_cyan"], seed=abs(hash(name + str(s))) % 9973, twist=0.2, rough=0.2)
    if emblem:
        ey = base_y + dy * 0.10
        ez = top_z - length * 0.45
        # silver diamond + snowflake star as the Ice Kingdom charge
        B.ring_torus(name + "_medallion", (x_center, ey, ez), 0.30, 0.035, mats["silver"], segments=20, sides=6, axis="Y")
        for k in range(6):
            a = k * TAU / 6 + PI / 6
            p0 = Vector((x_center + math.cos(a) * 0.10, ey + dy * 0.015, ez + math.sin(a) * 0.10))
            p1 = Vector((x_center + math.cos(a) * 0.55, ey + dy * 0.015, ez + math.sin(a) * 0.55))
            B.beam(f"{name}_star_{k}", tuple(p0), tuple(p1), 0.06, 0.04, mats["silver"], up=(0, 1, 0), bevel=0.012)
        B.crystal(name + "_heart", (x_center, ey + dy * 0.015, ez), (0, dy, 0), 0.2, 0.13, 6, mats["glow_cyan"], seed=abs(hash(name)) % 9973, twist=0.3, rough=0.2)
        for ci, dz in enumerate((-0.9, -1.25)):
            for s in (-1, 1):
                B.beam(f"{name}_chev_{ci}_{s}", (x_center + s * 0.38, ey + dy * 0.01, ez + dz + 0.22), (x_center, ey + dy * 0.01, ez + dz), 0.07, 0.04, mats["silver"], up=(0, 1, 0), bevel=0.012)


def banner_x(name, x_face, y_center, top_z, width, length, mats, dx=1.0, rows=14, cols=5, wave_amp=0.07):
    """Heraldic banner on an X-facing wall (front normal +X*dx)."""
    base_x = x_face + dx * 0.02
    verts, faces = [], []
    for layer in (0, 1):
        for j in range(rows + 1):
            v = j / rows
            for i in range(cols + 1):
                u = i / cols
                w = (u - 0.5) * width
                z = top_z - v * length + (0.55 * width * (1 - abs(u - 0.5) * 2) if j == rows else 0.0)
                wave = wave_amp * math.sin(v * 8.0 + (0.5 if layer else 0.0)) * math.sin(u * PI) + 0.03 * math.sin(v * 15 + u * 4)
                verts.append((base_x + dx * (layer * 0.045 + wave), y_center + w, z))
    nl = (rows + 1) * (cols + 1)
    for layer in (0, 1):
        off = layer * nl
        for j in range(rows):
            for i in range(cols):
                a = off + j * (cols + 1) + i
                b = a + 1
                c = b + (cols + 1)
                d = a + (cols + 1)
                faces.append((a, b, c, d) if (layer == 0) == (dx > 0) else (a, d, c, b))
    for i in range(cols):
        faces.append((i, i + 1, i + 1 + nl, i + nl))
        b = rows * (cols + 1) + i
        faces.append((b + 1, b, b + nl, b + 1 + nl))
    for j in range(rows):
        a, b = j * (cols + 1), (j + 1) * (cols + 1)
        faces.append((b, a, a + nl, b + nl))
        a2, b2 = j * (cols + 1) + cols, (j + 1) * (cols + 1) + cols
        faces.append((a2, b2, b2 + nl, a2 + nl))
    B.mesh_obj(name + "_cloth", verts, faces, mats["banner"], smooth=True)
    xrod = base_x + dx * 0.075
    B.beam(name + "_rod", (xrod, y_center - width / 2 - 0.18, top_z + 0.06), (xrod, y_center + width / 2 + 0.18, top_z + 0.06), 0.09, 0.09, mats["bronze"], up=(0, 0, 1), bevel=0.022)
    for s in (-1, 1):
        B.crystal(f"{name}_finial_{s}", (xrod, y_center + s * (width / 2 + 0.16), top_z + 0.06), (0, s, 0.08), 0.62, 0.13, 6, mats["glow_cyan"], seed=abs(hash(name + str(s))) % 9973, twist=0.2, rough=0.2)
    ex = base_x + dx * 0.10
    ez = top_z - length * 0.45
    B.ring_torus(name + "_medallion", (ex, y_center, ez), 0.30, 0.035, mats["silver"], segments=20, sides=6, axis="X")
    for k in range(6):
        a = k * TAU / 6 + PI / 6
        p0 = Vector((ex + dx * 0.015, y_center + math.cos(a) * 0.10, ez + math.sin(a) * 0.10))
        p1 = Vector((ex + dx * 0.015, y_center + math.cos(a) * 0.55, ez + math.sin(a) * 0.55))
        B.beam(f"{name}_star_{k}", tuple(p0), tuple(p1), 0.06, 0.04, mats["silver"], up=(1, 0, 0), bevel=0.012)
    B.crystal(name + "_heart", (ex + dx * 0.015, y_center, ez), (dx, 0, 0), 0.2, 0.13, 6, mats["glow_cyan"], seed=abs(hash(name)) % 9973, twist=0.3, rough=0.2)
    for ci, dz in enumerate((-0.9, -1.25)):
        for s in (-1, 1):
            B.beam(f"{name}_chev_{ci}_{s}", (ex + dx * 0.01, y_center + s * 0.38, ez + dz + 0.22), (ex + dx * 0.01, y_center, ez + dz), 0.07, 0.04, mats["silver"], up=(1, 0, 0), bevel=0.012)


def merlon_row_x(label, x, y0, y1, zbase, count, mat, mats, thick=0.8, h=1.25, wfrac=0.58, snow=True, sharp=None):
    """Crenellation along Y on an X-facing parapet at X=x."""
    span = y1 - y0
    step = span / count
    mw = step * wfrac
    for k in range(count):
        yc = y0 + (k + 0.5) * step
        hh = h if sharp is None or k % sharp else h * 0.82
        B.box(f"{label}_merlon_{k}", (x, yc, zbase + hh / 2), (thick, mw, hh), mat if k % 3 else mats["deep"], bevel=0.07, segments=1)
        if snow and k % 2 == 0:
            snow_drift(f"{label}_snow_{k}", (x + 0.04, yc, zbase + hh + 0.03), (thick * 0.48, mw * 0.56, 0.20), 700 + k + int(abs(x * 7)), 0.2, subdiv=1)


def merlon_row_y(label, y, x0, x1, zbase, count, mat, mats, thick=0.8, h=1.25, wfrac=0.58, snow=True, seed=0):
    span = x1 - x0
    step = span / count
    mw = step * wfrac
    for k in range(count):
        xc = x0 + (k + 0.5) * step
        hh = h if k % 2 == 0 else h * 0.84
        B.box(f"{label}_merlon_{k}", (xc, y, zbase + hh / 2), (mw, thick, hh), mat if k % 3 else mats["deep"], bevel=0.07, segments=1)
        if snow and k % 2 == 1:
            snow_drift(f"{label}_snow_{k}", (xc, y + 0.03, zbase + hh + 0.03), (mw * 0.56, thick * 0.5, 0.20), seed + k, 0.2, subdiv=1)


def finish(name, views, render_kwargs=None, samples=24, do_render=True):
    """Save editable blend, export GLB through atlas_bench, write stats, render."""
    src_stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(src_stats), flush=True)
    B.save_source(name)
    export_stats, glb_path = B.export_glb(name)
    export_stats["source_stats"] = src_stats
    B.write_stats(name, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    if do_render:
        scene = bpy.context.scene
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        for v in views:
            v.setdefault("samples", samples)
        kw = dict(ground_color=(0.30, 0.38, 0.48), sun_color=(1.0, 0.84, 0.70), sun_energy=3.2,
                  sky=(0.24, 0.36, 0.58), exposure=0.20, ground_z=-0.08)
        if render_kwargs:
            kw.update(render_kwargs)
        B.stage_and_render(name, views, **kw)
    return export_stats
