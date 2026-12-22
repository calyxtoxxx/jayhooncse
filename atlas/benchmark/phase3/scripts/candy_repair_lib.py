"""Shared authored-construction helpers for the ATLAS Phase 3 Candy repair set.

Builds on top of the Phase 2 townhouse helpers (read-only import) and never
modifies atlas_bench.py or any other team's files.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
P3 = HERE.parent
BENCH = P3.parent
P2SCRIPTS = P3.parent / "phase2" / "scripts"
for _p in (str(BENCH), str(P2SCRIPTS)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy
from mathutils import Vector, Matrix
import atlas_bench as B
import candy_townhouse_variant_common as C

PI, TAU = math.pi, math.tau


def pbr_lite(name, stem, rough=0.7, uv_tile=1.0, folder="phase2_candy_variants"):
    """Base-colour-only image material (keeps large assets under the GLB budget)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    path = B.TEX / folder / f"{stem}_basecolor.png"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = B._image(path)
    tex.location = (-620, 260)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mat["uv_tile"] = uv_tile
    B.MATS[name] = mat
    B.UV_SCALE[name] = uv_tile
    return mat


def palette(prefix, pbr_sets, flats, lite=()):
    """pbr_sets: {key: (stem, rough)}; flats: {key: (color, rough, metal, emit, strength, coat)}."""
    M = {}
    for key, spec in pbr_sets.items():
        stem, rough = spec[0], spec[1]
        uv = spec[2] if len(spec) > 2 else 1.0
        if key in lite:
            M[key] = pbr_lite(f"{prefix}_{key}", stem, rough=rough, uv_tile=uv)
        else:
            M[key] = C.pbr(f"{prefix}_{key}", stem, rough=rough, uv_tile=uv)
    for key, spec in flats.items():
        col, rough = spec[0], spec[1]
        metal = spec[2] if len(spec) > 2 else 0.0
        emit = spec[3] if len(spec) > 3 else None
        es = spec[4] if len(spec) > 4 else 0.0
        coat = spec[5] if len(spec) > 5 else 0.0
        M[key] = C.flat(f"{prefix}_{key}", col, rough=rough, metal=metal,
                        emit_color=emit, emit_strength=es, coat=coat)
    return M


def hx(h):
    return B.hexrgb(h)


def scale_xy(f, zf=1.0):
    """Uniform horizontal (and optional vertical) scale of all authored meshes."""
    Mx = Matrix.Diagonal((f, f, zf, 1.0))
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "stage_ground":
            o.data.transform(Mx)
            o.data.update()


def outline_arch(w, h, arch="round", n=12):
    """Closed outline [(u,v)] counter-clockwise for an arched opening."""
    if arch == "round":
        spring = h - w / 2
        arc = [(math.cos(PI * k / n) * w / 2, spring + math.sin(PI * k / n) * w / 2) for k in range(n + 1)]
        return [(-w / 2, 0.0), (w / 2, 0.0)] + arc
    if arch == "pointed":
        spring = h - 0.8660254 * w
        pts = []
        amax = math.acos(0.5)
        for k in range(n // 2 + 1):
            a = amax * k / (n // 2)
            pts.append((-w / 2 + math.cos(a) * w, spring + math.sin(a) * w))
        for k in range(1, n // 2 + 1):
            a = amax * (n // 2 - k) / (n // 2)
            pts.append((w / 2 - math.cos(a) * w, spring + math.sin(a) * w))
        return [(-w / 2, 0.0), (w / 2, spring)] + pts + [(-w / 2, spring)]
    return [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]


def front_frame(x, y, z0):
    O = Vector((x, y, z0))
    return O, Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))


# ---------------------------------------------------------------------------
# Doors, steps, windows
# ---------------------------------------------------------------------------
def door(name, x, y, z0, w, h, M, arch="round", leaf="choco", frame="cream",
         glass="glass", knob="brass", trim="rose", panels=2, transom=True,
         recess=0.10, frame_r=0.075, wall=None, wall_t=0.28):
    """Authored arched/rectangular door leaf with panels, fanlight, casing and hardware."""
    O, U, V, N = front_frame(x, y, z0)
    out = outline_arch(w, h, arch, 14)
    if arch == "rect":
        B.extrude_poly(name + "_slab", out, 0.10, M[leaf], origin=tuple(O + N * (-recess + 0.05)), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.025)
    else:
        B.extrude_poly(name + "_slab", out, 0.10, M[leaf], origin=tuple(O + N * (-recess + 0.05)), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.02)
    spring = h - w / 2 if arch == "round" else (h - 0.866 * w if arch == "pointed" else h)
    # masonry spandrels that close the rectangular wall punch around the arch
    if arch == "round" and wall is not None:
        rr = w / 2
        right = [(w / 2, spring), (w / 2, h), (0.0, h)] + [(math.cos(a) * rr, spring + math.sin(a) * rr) for a in [PI / 2 * k / 8 for k in range(7, 0, -1)]]
        left = [(-u, v) for u, v in right][::-1]
        for tag, poly in (("r", right), ("l", left)):
            B.extrude_poly(f"{name}_spandrel_{tag}", poly, wall_t, M[wall], origin=tuple(O), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.0)
    # glowing fanlight in the arch head
    if arch != "rect" and transom:
        gw, gh = w * 0.74, w * 0.37
        gO = O + U * 0 + V * (spring + 0.02) + N * (-0.02)
        pts = [(math.cos(a) * gw, math.sin(a) * gh) for a in [PI * k / 12 for k in range(13)]]
        B.extrude_poly(name + "_fanlight", pts, 0.035, M[glass], origin=tuple(gO), U=tuple(U), V=tuple(V), N=tuple(N))
        for k in (1, 2, 3):
            a = PI * k / 4
            B.tube(f"{name}_fanbar{k}", [tuple(gO + N * 0.04), tuple(gO + N * 0.04 + U * math.cos(a) * gw + V * math.sin(a) * gh)], 0.024, 6, M[frame], smooth=True)
        B.tube(name + "_fanbase", [tuple(gO + N * 0.04 - U * gw), tuple(gO + N * 0.04 + U * gw)], 0.030, 7, M[frame], smooth=True)
    # raised panels on the lower leaf
    ph = (spring - 0.12) * (0.44 if panels == 2 and arch != "rect" else 0.46)
    for i in range(panels):
        vc = 0.28 + ph * 0.5 + i * (ph + 0.14)
        if vc + ph * 0.5 > spring - 0.08:
            continue
        C.lbox(f"{name}_panel{i}", O, U, V, N, (0.0, vc, -recess + 0.11), (w * 0.66, ph, 0.055), M[trim], bevel=0.03)
        C.lbox(f"{name}_panel_in{i}", O, U, V, N, (0.0, vc, -recess + 0.135), (w * 0.46, ph * 0.66, 0.04), M[leaf], bevel=0.03)
    # casing: jambs + arch / lintel
    if arch == "rect":
        for s in (-1, 1):
            C.lbox(f"{name}_jamb{s}", O, U, V, N, (s * (w / 2 + 0.03), h / 2, 0.055), (0.13, h + 0.1, 0.17), M[frame], bevel=0.04)
        C.lbox(name + "_lintel", O, U, V, N, (0.0, h + 0.06, 0.06), (w + 0.34, 0.15, 0.21), M[frame], bevel=0.045)
    else:
        pts = [tuple(O + U * (-w / 2) + V * 0.0 + N * 0.065)]
        pts.append(tuple(O + U * (-w / 2) + V * spring + N * 0.065))
        for k in range(1, 24):
            a = PI - PI * k / 24
            pts.append(tuple(O + U * (math.cos(a) * w / 2) + V * (spring + math.sin(a) * w / 2) + N * 0.065))
        pts.append(tuple(O + U * (w / 2) + V * spring + N * 0.065))
        pts.append(tuple(O + U * (w / 2) + V * 0.0 + N * 0.065))
        B.tube(name + "_casing", pts, frame_r, 8, M[frame], smooth=True)
        # outer piped rose trim
        pts2 = [tuple(Vector(p) + N * 0.035 + U * (0.115 if i == 0 else (-0.115 if i == len(pts) - 1 else 0)) + (V * 0.0)) for i, p in enumerate(pts)]
        pts2[0] = tuple(O + U * (-w / 2 - 0.12) + V * 0.0 + N * 0.08)
        pts2[-1] = tuple(O + U * (w / 2 + 0.12) + V * 0.0 + N * 0.08)
        B.tube(name + "_casing_outer", pts2, frame_r * 0.55, 7, M[trim], smooth=True)
        # keystone rosette
        r = w * 0.10
        B.sphere_uv(name + "_key_rosette", tuple(O + V * (h + 0.02) + N * 0.10), (r, r * 0.78, r), M[knob], segments=16, rings=8)
        for k in range(6):
            a = TAU * k / 6
            B.sphere_uv(f"{name}_key_petal{k}", tuple(O + V * (h + 0.02) + N * 0.09 + U * math.cos(a) * r * 0.9 + V * math.sin(a) * r * 0.9), (r * 0.46, r * 0.4, r * 0.46), M[trim], segments=10, rings=6)
    # threshold
    C.lbox(name + "_threshold", O, U, V, N, (0.0, 0.035, 0.06), (w + 0.22, 0.09, 0.24), M[frame], bevel=0.035)
    # handle hardware: backplate, lever, knob, escutcheon
    hu = w * 0.30
    hv = min(spring * 0.52, 1.05)
    C.lbox(name + "_backplate", O, U, V, N, (hu, hv, -recess + 0.135), (0.11, 0.34, 0.045), M[knob], bevel=0.035)
    B.tube(name + "_lever", [tuple(O + U * hu + V * hv + N * (-recess + 0.17)), tuple(O + U * (hu + 0.02) + V * hv + N * (-recess + 0.25)), tuple(O + U * (hu + 0.16) + V * (hv - 0.02) + N * (-recess + 0.25))], 0.028, 8, M[knob], smooth=True)
    B.sphere_uv(name + "_knob", tuple(O + U * hu + V * (hv - 0.12) + N * (-recess + 0.19)), (0.055, 0.05, 0.055), M[knob], segments=14, rings=8)
    # hinge straps
    for hi, hz in enumerate((0.32, spring * 0.72)):
        C.lbox(f"{name}_hinge{hi}", O, U, V, N, (-w / 2 + 0.14, hz, -recess + 0.115), (0.24, 0.075, 0.05), M[knob], bevel=0.03)
    return spring


def steps(name, x, y, z0, w, mat, n=3, rise=0.12, tread=0.32, depth=1.25):
    for i in range(n):
        top = z0 - rise * i
        if top <= 0.0:
            break
        B.box(f"{name}_{i}", (x, y + 0.10 + i * tread * 0.72, top / 2), (w + i * 0.26, depth - i * tread * 0.72, top), mat, bevel=0.055, segments=2)
    # cheek rolls
    for s in (-1, 1):
        xx = x + s * (w * 0.5 + 0.14)
        pts = [(xx, y - 0.02, z0 + 0.06)]
        for i in range(n):
            top = z0 - rise * i
            if top <= 0.0:
                break
            yy = y + 0.10 + i * tread * 0.72
            pts += [(xx, yy, top + 0.05), (xx, yy + tread * 0.72, top + 0.05)]
        pts.append((xx, pts[-1][1] + 0.12, 0.08))
        B.tube(f"{name}_cheek{s}", pts, 0.065, 8, mat, smooth=True)


def rect_window(name, x, y, z0, w, h, M, frame="cream", glass="glass", trim="rose",
                n_v=1, n_h=1, thick=0.26, sill=True, sill_mat=None, shutters=None,
                frame_r=0.055, trim_r=0.038, arch=None, pediment=None, glass_n=0.03, wall=None):
    """Front-facing punched window wrapper: plane XZ, normal +Y."""
    C.opening_window(name, (x, y, z0), (1, 0, 0), (0, 0, 1), (0, 1, 0), w, h, thick,
                     M[frame], M[glass], mull_mat=M[frame], wall_mat=M[wall] if wall else None, arch=arch,
                     n_v=n_v, n_h=n_h, frame_r=frame_r, trim_mat=M[trim] if trim else None,
                     trim_r=trim_r, sill_mat=M[sill_mat or frame], sill=sill)
    if shutters:
        for s in (-1, 1):
            C.lbox(f"{name}_shutter{s}", (x, y, z0), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   (s * (w / 2 + w * 0.27 + 0.20), h * 0.5, 0.045), (w * 0.44, h * 0.96, 0.06), M[shutters], bevel=0.03)
            for j in range(3):
                C.lbox(f"{name}_slat{s}{j}", (x, y, z0), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                       (s * (w / 2 + w * 0.27 + 0.20), h * (0.25 + 0.25 * j), 0.085), (w * 0.30, 0.035, 0.035), M[frame], bevel=0.01)
    if pediment == "triangle":
        pts = [(-w / 2 - 0.26, h + 0.26), (w / 2 + 0.26, h + 0.26), (0, h + 0.26 + w * 0.26)]
        B.extrude_poly(name + "_pediment", pts, 0.16, M[trim], origin=(x, y + 0.05, z0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035)
    elif pediment == "arch":
        pts = [(-w / 2 - 0.26, h + 0.28)] + [(math.cos(PI * k / 12) * (w / 2 + 0.26), h + 0.28 + math.sin(PI * k / 12) * w * 0.28) for k in range(13)] + [(w / 2 + 0.26, h + 0.28)]
        B.extrude_poly(name + "_pediment", pts, 0.16, M[trim], origin=(x, y + 0.05, z0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035)


# ---------------------------------------------------------------------------
# Turned posts, railings, lanterns, chimneys
# ---------------------------------------------------------------------------
def turned_post(name, x, y, z0, z1, r, M, body="cream", stripe="rose", spiral=True, base=True):
    h = z1 - z0
    prof = [(0.0, 0.0), (r * 1.55, 0.0), (r * 1.62, 0.085), (r * 1.25, 0.18), (r * 1.25, 0.28), (r * 0.95, 0.36)]
    # shaft with a belly
    prof += [(r * (0.92 + 0.10 * math.sin(PI * t)), 0.36 + (h - 0.72) * t) for t in [0.0, 0.18, 0.36, 0.5, 0.64, 0.82, 1.0]]
    prof += [(r * 1.15, h - 0.30), (r * 1.35, h - 0.25), (r * 1.30, h - 0.16), (r * 1.65, h - 0.09), (r * 1.65, h - 0.02), (r * 1.55, h), (0.0, h)]
    B.lathe(name, prof, 10, M[body], center=(x, y, z0), smooth=True)
    for zb, matb in ((0.32, stripe), (h - 0.36, stripe), (h - 0.14, stripe)):
        if zb > 0.2:
            B.lathe(f"{name}_band{zb:.2f}", [(r * 1.22, -0.045), (r * 1.36, -0.03), (r * 1.36, 0.03), (r * 1.22, 0.045)], 10, M[matb], center=(x, y, z0 + zb), smooth=True)
    if spiral:
        turns = max(3.0, h / 0.48)
        ns = int(turns * 16)
        pts = []
        for k in range(ns + 1):
            t = 0.38 + (h - 0.74) * k / ns
            a = TAU * turns * k / ns
            rr = r * (0.95 + 0.08 * math.sin(PI * (t - 0.38) / (h - 0.74))) + r * 0.06
            pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr, z0 + t))
        B.tube(name + "_spiral", pts, r * 0.20, 5, M[stripe], smooth=True)


def railing(name, p1, p2, z, h, M, rail="cream", baluster="rose", n=None, bead="brass", r_top=0.065):
    a, b = Vector((p1[0], p1[1], z + h)), Vector((p2[0], p2[1], z + h))
    B.tube(name + "_top", [tuple(a), tuple(b)], r_top, 9, M[rail], smooth=True)
    B.tube(name + "_bot", [(a.x, a.y, z + 0.14), (b.x, b.y, z + 0.14)], r_top * 0.70, 8, M[rail], smooth=True)
    length = (b - a).length
    n = n or max(2, int(length / 0.38))
    for k in range(n + 1):
        t = k / n
        p = a.lerp(b, t)
        prof = [(0.0, 0.0), (0.060, 0.0), (0.034, 0.12), (0.080, 0.25), (0.036, 0.40), (0.034, h - 0.33), (0.078, h - 0.20), (0.045, h - 0.06), (0.0, h - 0.06)]
        B.lathe(f"{name}_bal{k}", prof, 6, M[baluster if k % 2 else rail], center=(p.x, p.y, z + 0.14), smooth=True)
    for p in (a, b):
        B.sphere_uv(name + "_finial", tuple(p + Vector((0, 0, 0.07))), (0.095, 0.095, 0.10), M[bead], segments=12, rings=8)


def lantern(name, x, y, z_top, drop, M, glass="lamp", metal="brass", body="wafer", scale=1.0, arm=None):
    """Hanging lantern: chain rod, lathe glass chimney, base cup and top cap."""
    s = scale
    zc = z_top - drop
    if arm is not None:
        B.tube(name + "_arm", [tuple(arm[0]), tuple(arm[1])], 0.04, 8, M[metal], smooth=True)
    B.tube(name + "_rod", [(x, y, z_top), (x, y, zc + 0.42 * s)], 0.026, 7, M[metal], smooth=True)
    for k in range(3):
        a = TAU * k / 3
        B.tube(f"{name}_scroll{k}", [(x + math.cos(a) * 0.09 * s, y + math.sin(a) * 0.09 * s, zc + 0.56 * s), (x + math.cos(a) * 0.19 * s, y + math.sin(a) * 0.19 * s, zc + 0.50 * s), (x + math.cos(a) * 0.21 * s, y + math.sin(a) * 0.21 * s, zc + 0.40 * s)], 0.025, 6, M[metal], smooth=True)
    B.lathe(name + "_glass", [(0.0, 0.0), (0.10 * s, 0.0), (0.17 * s, 0.10 * s), (0.20 * s, 0.26 * s), (0.17 * s, 0.40 * s), (0.12 * s, 0.46 * s), (0.0, 0.47 * s)], 14, M[glass], center=(x, y, zc - 0.07 * s), smooth=True)
    B.lathe(name + "_cap", [(0.0, 0.0), (0.23 * s, 0.0), (0.24 * s, 0.04 * s), (0.14 * s, 0.10 * s), (0.07 * s, 0.14 * s), (0.045 * s, 0.24 * s), (0.0, 0.27 * s)], 14, M[metal], center=(x, y, zc + 0.39 * s), smooth=True)
    B.lathe(name + "_base", [(0.0, 0.0), (0.06 * s, 0.0), (0.10 * s, 0.04 * s), (0.19 * s, 0.07 * s), (0.20 * s, 0.11 * s), (0.0, 0.12 * s)], 14, M[metal], center=(x, y, zc - 0.18 * s), smooth=True)
    for k in range(4):
        a = TAU * k / 4 + PI / 4
        B.tube(f"{name}_cage{k}", [(x + math.cos(a) * 0.21 * s, y + math.sin(a) * 0.21 * s, zc - 0.10 * s), (x + math.cos(a) * 0.245 * s, y + math.sin(a) * 0.245 * s, zc + 0.06 * s), (x + math.cos(a) * 0.175 * s, y + math.sin(a) * 0.175 * s, zc + 0.36 * s)], 0.021, 6, M[metal], smooth=True)
    # warm drop glow bead
    B.sphere_uv(name + "_bulb", (x, y, zc + 0.10 * s), (0.085 * s, 0.085 * s, 0.12 * s), M[glass], segments=12, rings=7)


def chimney(name, x, y, z0, z1, w, d, M, body="wafer", cap="cream", trim="rose", pots=2, pot_mat="trim"):
    B.box(name + "_stack", (x, y, (z0 + z1) / 2), (w, d, z1 - z0), M[body], bevel=0.06, segments=2)
    # icing drip collar under the cap and mid band
    for i, zz in enumerate((z0 + 0.18, z1 - 0.32)):
        B.box(f"{name}_band{i}", (x, y, zz), (w + 0.10, d + 0.10, 0.16), M[trim], bevel=0.045)
    C.lbox(name + "_cornice_a", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (x, z1 - 0.02, y), (w + 0.26, 0.14, d + 0.26), M[cap], bevel=0.055)
    B.box(name + "_cap_b", (x, y, z1 + 0.12), (w + 0.14, d + 0.14, 0.14), M[trim], bevel=0.06)
    n = pots
    for k in range(n):
        px = x + (k - (n - 1) / 2) * w * 0.48
        B.lathe(f"{name}_pot{k}", [(0.0, 0.0), (w * 0.15, 0.0), (w * 0.19, 0.42), (w * 0.23, 0.47), (w * 0.23, 0.58), (w * 0.15, 0.56), (0.0, 0.50)], 14, M[pot_mat], center=(px, y, z1 + 0.16), smooth=True)
        B.lathe(f"{name}_rim{k}", [(w * 0.20, -0.045), (w * 0.26, -0.02), (w * 0.26, 0.03), (w * 0.20, 0.045)], 14, M[cap], center=(px, y, z1 + 0.16 + 0.44), smooth=True)


# ---------------------------------------------------------------------------
# Signs and ornaments
# ---------------------------------------------------------------------------
def rounded_rect(w, h, r, n=5):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0.0), (-w / 2 + r, h / 2 - r, PI / 2), (-w / 2 + r, -h / 2 + r, PI), (w / 2 - r, -h / 2 + r, 1.5 * PI)):
        for k in range(n + 1):
            a = a0 + (PI / 2) * k / n
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def signboard(name, center, w, h, M, board="mint", frame="brass", text=None, text_mat="cream", text_size=0.3, depth=0.12, r=0.14, lines=None, subtitle=None, sub_size=0.15):
    """Front-facing (+Y) plaque with piped gold border and extruded lettering."""
    cx, cy, cz = center
    pts = rounded_rect(w, h, r, 5)
    B.extrude_poly(name + "_board", pts, depth, M[board], origin=(cx, cy, cz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.03)
    loop = [tuple(Vector((cx, cy + depth * 0.5 + 0.025, cz)) + Vector((u, 0, v))) for u, v in rounded_rect(w + 0.01, h + 0.01, r, 5)]
    B.tube(name + "_border", loop + [loop[0]], 0.042, 8, M[frame], smooth=True, closed=False)
    # inner hairline
    loop2 = [tuple(Vector((cx, cy + depth * 0.5 + 0.012, cz)) + Vector((u, 0, v))) for u, v in rounded_rect(w - 0.13, h - 0.13, max(0.03, r - 0.05), 4)]
    B.tube(name + "_inner", loop2 + [loop2[0]], 0.018, 6, M[frame], smooth=True)
    if lines:
        n = len(lines)
        for i, (body, size) in enumerate(lines):
            zz = cz + (n - 1) * 0.5 * size * 1.22 - i * size * 1.22 - size * 0.02
            C.letters(f"{name}_txt{i}", body, (cx, cy + depth * 0.5 + 0.012, zz), size, M[text_mat], extrude=0.03, target=800)
    elif text:
        C.letters(name + "_txt", text, (cx, cy + depth * 0.5 + 0.012, cz + (0.04 if subtitle is None else 0.07)), text_size, M[text_mat], extrude=0.032, target=1000)
    if subtitle:
        C.letters(name + "_sub", subtitle, (cx, cy + depth * 0.5 + 0.012, cz - text_size * 0.55), sub_size, M[text_mat], italic=True, extrude=0.024, target=600)


def gumdrop_cluster(name, xs, y, z, r, materials):
    for k, x in enumerate(xs):
        C.gumdrop(f"{name}_{k}", (x, y, z), r * (0.9 + 0.2 * ((k * 7) % 3) / 2.0), materials[k % len(materials)])


def bead_line(name, pts, r, mats, spacing=None):
    """Beads at explicit points, cycling materials."""
    for k, p in enumerate(pts):
        B.sphere_uv(f"{name}_{k}", p, (r, r, r), mats[k % len(mats)], segments=10, rings=6)


def scallop_eave(name, x0, x1, y, z, n, drop, mat, thick=0.07, r=0.10, backing=True):
    """Hanging icing swags along a straight eave (X direction at y)."""
    w = (x1 - x0) / n
    for k in range(n):
        cx = x0 + (k + 0.5) * w
        pts = [(-w * 0.5, 0.0)] + [(-math.cos(PI * i / 8) * w * 0.5, -math.sin(PI * i / 8) * drop) for i in range(9)] + [(w * 0.5, 0.0)]
        B.extrude_poly(f"{name}_{k}", pts, thick, mat, origin=(cx, y, z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
        B.sphere_uv(f"{name}_bead{k}", (cx, y, z - drop + 0.01), (r, r, r), mat, segments=10, rings=6)
    if backing:
        C.lbox(name + "_rail", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), ((x0 + x1) / 2, z, y), (x1 - x0 + 0.1, 0.12, thick + 0.05), mat, bevel=0.03)


def scroll_bracket(name, x, y, z, reach, drop, mat, side=1.0, r=0.05):
    """Decorative S-scroll lying in the YZ plane at x."""
    pts = []
    n = 16
    for k in range(n + 1):
        t = k / n
        a = PI * 1.3 * t
        pts.append((x, y + reach * t + side * 0.08 * math.sin(a), z - drop * math.sin(PI * t * 0.9)))
    B.tube(name, pts, [r * (1.0 - 0.45 * k / n) for k in range(n + 1)], 8, mat, smooth=True)


def star(name, center, r, mat, points=6, depth=0.10, inner=0.42, normal=(0, 1, 0)):
    """Faceted sugar star/snowflake ornament facing normal."""
    cx, cy, cz = center
    verts, faces = [], []
    for s in (-0.5, 0.5):
        for k in range(points * 2):
            a = TAU * k / (points * 2) + PI / 2
            rr = r if k % 2 == 0 else r * inner
            verts.append((cx + math.cos(a) * rr, cy + s * depth, cz + math.sin(a) * rr))
    n = points * 2
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n, 2 * n)))
    for k in range(n):
        faces.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
    return B.mesh_obj(name, verts, faces, mat, smooth=False, bevel=0.0)


def bow_ornament(name, center, s, M, loop="rose", inner="lilac", edge="cream", knot="gold",
                 tail="mint", depth=0.16, yaw=0.0, tails=True):
    """Sculpted ribbon bow (two loops, knot, swallow-tail ends) in the XZ plane facing +Y."""
    cx, cy, cz = center
    def X(u, v, n=0.0):
        x = u * s
        z = v * s
        return (cx + x * math.cos(yaw) + n * math.sin(yaw), cy + n, cz + z)
    loop_pts = [(-0.10, 0.0), (-0.44, 0.44), (-0.96, 0.58), (-1.26, 0.38), (-1.28, 0.05), (-1.10, -0.30), (-0.70, -0.50), (-0.34, -0.36), (-0.12, -0.06)]
    for si, sx in ((-1, -1.0), (1, 1.0)):
        pts = [(sx * u, v) for u, v in loop_pts]
        if sx > 0:
            pts = pts[::-1]
        o = X(0, 0, 0.0)
        B.extrude_poly(f"{name}_loop{si}", pts, depth * s, M[loop if si < 0 else inner], origin=(cx, cy, cz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.045 * s)
        # piped edge
        tube_pts = [X(u, v, depth * 0.5 * s + 0.018 * s) for u, v in pts]
        B.tube(f"{name}_edge{si}", tube_pts + [tube_pts[0]], 0.040 * s, 7, M[edge], smooth=True)
        # inner folded ribbon highlight
        ipts = [(sx * (0.145 * u + 0.02), 0.66 * v) for u, v in loop_pts[:]]
        if sx > 0:
            ipts = ipts[::-1]
        B.extrude_poly(f"{name}_fold{si}", ipts, depth * 0.55 * s, M[edge], origin=(cx, cy, cz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.03 * s)
        for k, (u, v) in enumerate(pts[2:6]):
            B.sphere_uv(f"{name}_pearl{si}_{k}", X(u * 1.03, v * 1.03, depth * 0.5 * s + 0.03 * s), (0.055 * s,) * 3, M[edge], segments=8, rings=5)
    if tails:
        tail_pts = [(-0.10, -0.04), (-0.36, -0.22), (-0.78, -0.98), (-0.52, -0.88), (-0.34, -1.14), (-0.04, -0.34)]
        for si, sx in ((-1, 1.0), (1, -0.78)):
            pts = [(sx * u, v) for u, v in tail_pts]
            if sx < 0:
                pts = pts[::-1]
            B.extrude_poly(f"{name}_tail{si}", pts, depth * 0.72 * s, M[tail if si < 0 else loop], origin=(cx, cy, cz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035 * s)
            tube_pts = [X(u, v, depth * 0.36 * s + 0.014 * s) for u, v in pts]
            B.tube(f"{name}_tail_edge{si}", tube_pts + [tube_pts[0]], 0.03 * s, 6, M[edge], smooth=True)
    B.sphere_uv(name + "_knot", (cx, cy + depth * 0.5 * s + 0.03 * s, cz), (0.25 * s, 0.19 * s, 0.33 * s), M[knot], segments=16, rings=9)
    B.ring_torus(name + "_knot_ring", (cx, cy + depth * 0.5 * s + 0.10 * s, cz), 0.16 * s, 0.035 * s, M[edge], segments=16, sides=6, axis="Y")


# ---------------------------------------------------------------------------
# Bay window / oriel
# ---------------------------------------------------------------------------
def bay_window(name, xc, y_wall, z0, z1, w, proj, M, wall="wafer", frame="cream", glass="glass",
               trim="rose", roof_mat="rose", panels=3, peak=0.55, base_h=0.36, crown_h=0.26, awning=True):
    """Canted (3-facet) projecting bay.  Returns outer front y."""
    a = w * 0.5
    h = z1 - z0
    # plan polygon of the bay body (u along x, n outward +Y)
    plan = [(-a, 0.0), (-a * 0.55, proj), (a * 0.55, proj), (a, 0.0)]
    # core wall block as extruded plan along Z
    def prism(nm, poly, zb, zt, mat, bevel=0.03):
        n = len(poly)
        vs = [(xc + u, y_wall + v, zb) for u, v in poly] + [(xc + u, y_wall + v, zt) for u, v in poly]
        fs = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            fs.append((i, j, n + j, n + i))
        return B.mesh_obj(nm, vs, fs, mat, bevel=bevel)
    prism(name + "_core", plan, z0 + base_h, z1 - crown_h, M[wall], bevel=0.035)
    prism(name + "_dado", [(u * 1.035, v * 1.035) for u, v in plan], z0, z0 + base_h, M[frame], bevel=0.05)
    prism(name + "_crown", [(u * 1.07, v * 1.07) for u, v in plan], z1 - crown_h, z1, M[trim], bevel=0.055)
    # small faceted roof over bay (three sloping frosting planes, closed shell)
    if roof_mat:
        zt = z1 + 0.02
        a2 = a * 1.14
        p2 = proj * 1.16
        e = [(xc - a2, y_wall, zt), (xc - a * 0.64, y_wall + p2, zt), (xc + a * 0.64, y_wall + p2, zt), (xc + a2, y_wall, zt)]
        r = [(xc - a * 0.30, y_wall + proj * 0.22, zt + peak), (xc + a * 0.30, y_wall + proj * 0.22, zt + peak)]
        vs = e + r
        fs = [(1, 2, 5, 4), (0, 1, 4), (2, 3, 5), (3, 0, 4, 5), (0, 3, 2, 1)]
        B.mesh_obj(name + "_cap", vs, fs, M[roof_mat], smooth=False, bevel=0.04)
        B.tube(name + "_rib_l", [e[1], r[0]], 0.048, 8, M[frame], smooth=True)
        B.tube(name + "_rib_r", [e[2], r[1]], 0.048, 8, M[frame], smooth=True)
        B.tube(name + "_ridge", [tuple(Vector(r[0]) + Vector((-0.22, 0, -0.02))), tuple(Vector(r[1]) + Vector((0.22, 0, -0.02)))], 0.07, 8, M[frame], smooth=True)
        for i in (1, 2):
            C.gumdrop(f"{name}_knob{i}", (e[i][0], e[i][1] + 0.02, zt + 0.02), 0.11, M[trim])
        C.gumdrop(name + "_knob_top", (xc, y_wall + proj * 0.22, zt + peak - 0.02), 0.15, M[trim])
    # windows on the three facets
    def facet(p, q, wfrac=0.70, inset=0.20):
        p, q = Vector((xc + p[0], y_wall + p[1], 0)), Vector((xc + q[0], y_wall + q[1], 0))
        d = (q - p)
        L = d.length
        u = d.normalized()
        n = Vector((u.y, -u.x, 0))
        if n.y < 0:
            n = -n
        mid = (p + q) * 0.5 + n * 0.025
        origin = (mid.x, mid.y, z0 + base_h + inset)
        C.opening_window(f"{name}_gl", origin, tuple(u), (0, 0, 1), tuple(n), L * wfrac, h - base_h - crown_h - 2 * inset,
                         0.12, M[frame], M[glass], mull_mat=M[frame], arch=None, n_v=1, n_h=1,
                         frame_r=0.050, trim_mat=M[trim], trim_r=0.035, sill_mat=M[frame], sill=True)
    facet(plan[0], plan[1], wfrac=0.62)
    facet(plan[1], plan[2], wfrac=0.70)
    facet(plan[2], plan[3], wfrac=0.62)
    return y_wall + proj


# ---------------------------------------------------------------------------
# Finalisation
# ---------------------------------------------------------------------------
def finalize(NAME, views, ground_color=(0.27, 0.24, 0.20), sun_color=(1.0, 0.83, 0.67),
             sky=(0.52, 0.58, 0.74), sun_energy=3.3, exposure=0.12, ground_z=-0.10,
             samples=28, target_tris=None):
    B.SOURCES = P3 / "sources"
    B.RENDERS = P3 / "renders"
    B.SOURCES.mkdir(parents=True, exist_ok=True)
    B.RENDERS.mkdir(parents=True, exist_ok=True)
    stats = B.asset_stats()
    if target_tris and stats["triangles"] > target_tris:
        # optimisation pass: join by material, then collapse-decimate uniformly
        B._join_by_material(NAME)
        ratio = max(0.05, target_tris / float(stats["triangles"]))
        for o in list(bpy.context.scene.objects):
            if o.type != "MESH":
                continue
            bpy.context.view_layer.objects.active = o
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            mod = o.modifiers.new("atlas_budget", "DECIMATE")
            mod.decimate_type = "COLLAPSE"
            mod.ratio = ratio
            mod.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier=mod.name)
        print("DECIMATED", stats["triangles"], "->", round(stats["triangles"] * ratio), flush=True)
        stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    by_mat = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data:
            mn = o.data.materials[0].name if o.data.materials and o.data.materials[0] else "none"
            o.data.calc_loop_triangles()
            by_mat[mn] = by_mat.get(mn, 0) + len(o.data.loop_triangles)
    print("TRIS BY MATERIAL", json.dumps(sorted(by_mat.items(), key=lambda kv: -kv[1]), indent=0), flush=True)
    by_grp = {}
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data:
            g = o.name.split("_")[0]
            by_grp[g] = by_grp.get(g, 0) + len(o.data.loop_triangles)
    print("TRIS BY GROUP", sorted(by_grp.items(), key=lambda kv: -kv[1])[:24], flush=True)
    src = B.save_source(NAME)
    export_stats, glb_path = B.export_glb(NAME)
    export_stats["source_stats"] = stats
    B.write_stats(NAME, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    if os.environ.get("CR_SKIP_RENDER"):
        print("CR_SKIP_RENDER set: rendering skipped", flush=True)
        return stats, export_stats
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    for v in views:
        v.setdefault("samples", samples)
    B.stage_and_render(NAME, views, ground_color=ground_color, sun_color=sun_color, sky=sky,
                       sun_energy=sun_energy, exposure=exposure, ground_z=ground_z)
    return stats, export_stats
