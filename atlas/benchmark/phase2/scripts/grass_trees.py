"""Grass Lands original tree collection (Blender 5.3.1).

Run:  blender.exe -b -P grass_trees.py -- oak|birch|pine|willow
Builds one tree per run: irregular ridged trunk + root flares, recursively
grown tapered branches, and thousands of individually placed folded leaf
blades.  Saves the editable .blend, exports GLB and renders a review plate.
"""
from __future__ import annotations
import json
import math
import random
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import bmesh
import bpy
from mathutils import Matrix, Vector
import atlas_bench as B

PI = math.pi
TEXSET = "phase2_grass_trees"
PHASE2 = HERE.parent
SPECIES = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "oak"
SPEC = {
    "oak": ("Phase2_GrassTreeOak", 7101),
    "birch": ("Phase2_GrassTreeBirch", 7202),
    "pine": ("Phase2_GrassTreePine", 7303),
    "willow": ("Phase2_GrassTreeWillow", 7404),
}[SPECIES]
NAME, SEED = SPEC
ROOT = B.reset(NAME, seed=SEED)


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
class Tree:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.count = 0
        self.batches = {}  # mat name -> (verts, faces, uvs)

    def fresh(self, label):
        self.count += 1
        return f"{label}_{self.count:03d}"

    def sweep(self, label, pts, radii, sides, mat, ridge=0.07, lobes=3, twist=0.35, tile=1.35, caps=True):
        """Tapered organic tube with lobed bark ridges and cylindrical UVs."""
        rng = self.rng
        pts = [Vector(p) for p in pts]
        n = len(pts)
        if isinstance(radii, (int, float)):
            radii = [float(radii)] * n
        tang = []
        for i in range(n):
            if i == 0:
                t = pts[1] - pts[0]
            elif i == n - 1:
                t = pts[-1] - pts[-2]
            else:
                t = pts[i + 1] - pts[i - 1]
            tang.append(t.normalized())
        ref = Vector((0, 0, 1)) if abs(tang[0].z) < 0.9 else Vector((1, 0, 0))
        nrm = (ref - tang[0] * ref.dot(tang[0])).normalized()
        phase = rng.uniform(0, math.tau)
        phase2 = rng.uniform(0, math.tau)
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        rings = []
        arc = 0.0
        for i in range(n):
            if i > 0:
                arc += (pts[i] - pts[i - 1]).length
                nrm = nrm - tang[i] * nrm.dot(tang[i])
                if nrm.length < 1e-5:
                    ref = Vector((1, 0, 0)) if abs(tang[i].x) < 0.9 else Vector((0, 1, 0))
                    nrm = ref - tang[i] * ref.dot(tang[i])
                nrm.normalize()
            binrm = tang[i].cross(nrm).normalized()
            u = i / (n - 1)
            # taper the bark-ridge relief toward the tip so fine twigs stay smooth
            relief = ridge * (1.0 - 0.65 * u)
            ring = []
            for k in range(sides):
                a = math.tau * k / sides
                rr = radii[i] * (1.0 + relief * math.sin(lobes * a + twist * i * 0.55 + phase)
                                 + relief * 0.45 * math.sin((lobes + 2) * a - twist * i * 0.8 + phase2))
                ring.append(bm.verts.new(pts[i] + (nrm * math.cos(a) + binrm * math.sin(a)) * rr))
            rings.append((ring, arc))
        for i in range(n - 1):
            r0, a0 = rings[i]
            r1, a1 = rings[i + 1]
            for k in range(sides):
                k2 = (k + 1) % sides
                try:
                    f = bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
                except ValueError:
                    continue
                for lp, (uk, vk) in zip(f.loops, [(k / sides, a0 / tile), ((k + 1) / sides, a0 / tile),
                                                  ((k + 1) / sides, a1 / tile), (k / sides, a1 / tile)]):
                    lp[uv].uv = (uk, vk)
        if caps:
            for ring, aa in ((rings[0][0], 0.0), (rings[-1][0], rings[-1][1])):
                try:
                    f = bm.faces.new(ring if aa == 0.0 else list(reversed(ring)))
                    for lp in f.loops:
                        lp[uv].uv = (0.5, 0.05)
                except ValueError:
                    pass
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        me = bpy.data.meshes.new(self.fresh(label))
        bm.to_mesh(me)
        bm.free()
        me.update()
        obj = bpy.data.objects.new(me.name, me)
        B.CURRENT_COLL.objects.link(obj)
        m = mat if not isinstance(mat, str) else B.MATS[mat]
        me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        root = bpy.data.objects.get(B.ASSET)
        if root is not None:
            obj.parent = root
        return obj

    def batch_obj(self, mat, label):
        verts, faces, uvs = self.batches.pop(mat)
        me = bpy.data.meshes.new(label)
        me.from_pydata(verts, [], faces)
        me.update()
        uvl = me.uv_layers.new(name="UVMap")
        for li, lp in enumerate(me.loops):
            uvl.data[li].uv = uvs[lp.vertex_index]
        obj = bpy.data.objects.new(label, me)
        B.CURRENT_COLL.objects.link(obj)
        me.materials.append(B.MATS[mat])
        for p in me.polygons:
            p.use_smooth = True
        obj.parent = bpy.data.objects.get(B.ASSET)
        return obj

    def leaf(self, mat, pos, direction, up, length, width, roll=0.0, fold=0.22, curl=0.0, twist=0.0):
        """One folded, pointed leaf blade: 6 vertices, 4 triangles, mapped 0..1."""
        mat = mat if isinstance(mat, str) else mat.name
        b = self.batches.setdefault(mat, ([], [], []))
        verts, faces, uvs = b
        d = Vector(direction)
        if d.length < 1e-6:
            d = Vector((0, 0, 1))
        V = d.normalized()
        u = V.cross(Vector(up))
        if u.length < 1e-4:
            u = V.cross(Vector((1, 0, 0.13)))
        U = u.normalized()
        N = U.cross(V)
        if roll:
            R = Matrix.Rotation(roll, 3, V)
            U = R @ U
            N = R @ N
        s = len(verts)
        hw = width * 0.5

        def P(x, t, z):
            return tuple(Vector(pos) + U * (x * hw) + V * (length * t) + N * z)

        verts.extend([
            P(0.0, 0.0, 0.0),                      # 0 base
            P(1.0, 0.34, -fold * width),            # 1 right shoulder
            P(-1.0, 0.34, -fold * width),           # 2 left shoulder
            P(0.72, 0.70, -fold * width * 0.75),    # 3 right upper
            P(-0.72, 0.70, -fold * width * 0.75),   # 4 left upper
            P(0.0, 1.0, curl),                      # 5 tip
        ])
        # gentle twist of the tip around the midrib
        if twist:
            for idx, t in ((3, 0.70), (4, 0.70), (5, 1.0)):
                vx = verts[s + idx]
                p = Vector(vx) - Vector(pos)
                along = V * p.dot(V)
                perp = p - along
                Rp = Matrix.Rotation(twist * t, 3, V) @ perp
                verts[s + idx] = tuple(Vector(pos) + along + Rp)
        faces.extend([(s, s + 1, s + 2), (s + 1, s + 3, s + 4, s + 2), (s + 3, s + 5, s + 4)])
        uvs.extend([(0.5, 0.0), (1.0, 0.34), (0.0, 0.34), (0.86, 0.70), (0.14, 0.70), (0.5, 1.0)])

    def needle(self, mat, pos, direction, up, length, width, roll=0.0, fold=0.3):
        """Narrow pine needle: 4 vertices, 2 triangles, folded along its length."""
        mat = mat if isinstance(mat, str) else mat.name
        b = self.batches.setdefault(mat, ([], [], []))
        verts, faces, uvs = b
        V = Vector(direction).normalized()
        u = V.cross(Vector(up))
        if u.length < 1e-4:
            u = V.cross(Vector((1, 0, 0.13)))
        U = u.normalized()
        N = U.cross(V)
        if roll:
            R = Matrix.Rotation(roll, 3, V)
            U = R @ U
            N = R @ N
        s = len(verts)
        p0 = tuple(Vector(pos))
        p3 = tuple(Vector(pos) + V * length)
        p1 = tuple(Vector(pos) + V * (length * 0.42) + U * (width * 0.5) + N * (-fold * width))
        p2 = tuple(Vector(pos) + V * (length * 0.42) - U * (width * 0.5) + N * (-fold * width))
        verts.extend([p0, p1, p2, p3])
        faces.extend([(s, s + 1, s + 3), (s, s + 3, s + 2)])
        uvs.extend([(0.5, 0.0), (1.0, 0.42), (0.0, 0.42), (0.5, 1.0)])


def lerp(a, b, t):
    return a + (b - a) * t


def rot_yaw_pitch(d, yaw, pitch):
    az = math.atan2(d.y, d.x) + yaw
    el = math.asin(max(-1.0, min(1.0, d.z))) + pitch
    el = max(-1.4, min(1.45, el))
    return Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
bp, fl = B.pbr, B.flat
bark = bp(f"grass_tree_{SPECIES}_bark", TEXSET, f"bark_{SPECIES}", rough=0.82, normal_strength=0.95, uv_tile=1.35)
leaf = bp(f"grass_tree_{SPECIES}_leaf", TEXSET, f"leaf_{SPECIES}", rough=0.62, normal_strength=0.30, uv_tile=1.0, double_sided=True)
# second, subtly warmer/younger leaf material reuses the map at lower normal strength
leaf_young = bp(f"grass_tree_{SPECIES}_leaf_young", TEXSET, f"leaf_{SPECIES}", rough=0.50, normal_strength=0.15, uv_tile=1.0, double_sided=True)
twig = fl(f"grass_tree_{SPECIES}_twig", (0.10, 0.072, 0.042) if SPECIES != "birch" else (0.19, 0.13, 0.09), rough=0.86)
T = Tree(SEED)
R = T.rng


def roots(count, base_r, length, start_z, r0, sides, label="root", down=-0.20, spread_angle=0.55):
    a0 = R.uniform(0, math.tau)
    for i in range(count):
        a = a0 + math.tau * i / count + R.uniform(-0.24, 0.24)
        ln = length * R.uniform(0.82, 1.16)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        rad = []
        for k in range(7):
            t = k / 6
            r = lerp(base_r * 0.52, ln, t) + math.sin(t * PI) * 0.16
            wob = math.sin(t * PI) * R.uniform(-0.12, 0.12)
            pts.append(Vector((ca * r - sa * wob, sa * r + ca * wob, start_z * (1 - t) ** 1.6 + down * t ** 1.7 + 0.05 * math.sin(t * PI))))
            rad.append(max(0.012, lerp(r0 * R.uniform(0.85, 1.12), 0.022, t ** 0.85)))
        T.sweep(label, pts, rad, sides, bark, ridge=0.07, lobes=3, twist=0.8, tile=1.1)


# ===========================================================================
# OAK - broad spreading crown with heavy gnarled boughs
# ===========================================================================
anchors_oak = []


def grow_oak(base, direction, length, r0, r1, depth, level=0):
    segs = 7 if level == 0 else (5 if level == 1 else 3)
    d = direction.normalized()
    pts = [Vector(base)]
    rad = [r0]
    p = Vector(base)
    step = length / segs
    drift = Vector((R.uniform(-0.12, 0.12), R.uniform(-0.12, 0.12), R.uniform(-0.05, 0.03)))
    # each bough bows out then turns gently upward toward its tip
    for i in range(1, segs + 1):
        t = i / segs
        wob = Vector((R.uniform(-0.15, 0.15), R.uniform(-0.15, 0.15), R.uniform(-0.09, 0.13))) * (0.6 if level < 2 else 1.0)
        up = Vector((0, 0, 0.015 + 0.085 * t)) if level < 2 else Vector((0, 0, -0.05))
        d = (d + drift * step + wob * step * 1.5 + up * step).normalized()
        p = p + d * step
        pts.append(p.copy())
        rad.append(lerp(r0, r1, t ** 0.8) * (1.0 + 0.10 * (1 - t)) + (0.035 * depth * (1 - t) if depth > 0 else 0))
    T.sweep("oak_bough", pts, rad, 8 if level == 0 else (5 if level == 1 else 3), bark, ridge=0.075 if level == 0 else 0.06, lobes=3, twist=0.3, tile=1.25)
    if depth == 1:
        # one foliage pad sits on each parent bough so the crown reads as layered masses
        anchors_oak.append((pts[segs - 1], 0.92, d, 0.80))
    if depth <= 0:
        anchors_oak.append((pts[-1], 1.0, d, 1.0))
        anchors_oak.append((pts[-2], 0.85, d, 1.0))
        if length > 0.9:
            anchors_oak.append((pts[-3], 0.72, d, 0.88))
        return
    nkids = 3 if depth >= 2 else R.choice([2, 2, 3])
    # spread children along the outer part of the bough
    tpos = [0.62, 0.84, 0.99] if nkids == 3 else [0.72, 0.98]
    for ci in range(nkids):
        tt = tpos[ci] + R.uniform(-0.06, 0.06)
        idx = max(1, min(segs, int(round(tt * segs))))
        tangent = (pts[idx] - pts[idx - 1]).normalized()
        yaw = (1 if (ci % 2 == 0) else -1) * R.uniform(0.72, 1.22) + R.uniform(-0.22, 0.22)
        if nkids == 3 and ci == 1:
            yaw = R.uniform(-0.35, 0.35)
        pitch = R.uniform(-0.24, 0.20) if level == 0 else R.uniform(-0.10, 0.26)
        cd = rot_yaw_pitch(tangent, yaw, pitch)
        cl = length * R.uniform(0.56, 0.76) * (1.0 - 0.10 * ci)
        T_child = lerp(r0, r1, (idx / segs) ** 0.8) * 0.74
        grow_oak(pts[idx], cd, cl, max(0.045, T_child), max(0.022, T_child * 0.36), depth - 1, level + 1)


def build_oak():
    B.set_collection("01_Trunk_Roots")
    roots(7, 0.68, 1.95, 0.72, 0.34, 8, down=-0.22)
    trunk = [(0, 0, -0.15), (0.02, 0.01, 0.45), (-0.05, 0.02, 1.25), (0.04, -0.04, 2.05), (0.13, -0.01, 2.80), (0.10, 0.05, 3.45), (0.16, 0.10, 3.95)]
    trad = [0.76, 0.64, 0.55, 0.49, 0.44, 0.40, 0.33]
    T.sweep("oak_trunk", trunk, trad, 14, bark, ridge=0.095, lobes=5, twist=0.28, tile=1.5)
    # burls and knots
    for i, (c, rr) in enumerate([((0.42, 0.20, 1.15), (0.26, 0.22, 0.34)), ((-0.36, -0.34, 1.95), (0.23, 0.20, 0.30)), ((0.48, -0.12, 2.62), (0.21, 0.18, 0.26)), ((-0.28, 0.34, 0.52), (0.25, 0.21, 0.28))]):
        B.ico_blob(f"oak_burl_{i}", c, rr, 800 + i, bark, subdiv=1, amount=0.34, smooth=True)
    # broken stub limb
    T.sweep("oak_stub", [(0.30, 0.22, 2.25), (0.56, 0.48, 2.55), (0.72, 0.66, 2.92)], [0.20, 0.15, 0.085], 8, bark, ridge=0.1, lobes=3, tile=1.1)
    B.set_collection("02_Boughs")
    top = Vector(trunk[-1])
    az0 = R.uniform(0, math.tau)
    boughs = [(0.22, 4.9, 0.36), (0.10, 5.1, 0.38), (0.44, 4.5, 0.31), (0.32, 4.8, 0.33), (0.66, 4.0, 0.27), (0.52, 3.8, 0.22)]
    for i, (el, ln, rr) in enumerate(boughs):
        az = az0 + math.tau * i / len(boughs) + R.uniform(-0.2, 0.2)
        d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
        start = top + Vector((math.cos(az) * 0.10, math.sin(az) * 0.10, -0.05 - i * 0.07))
        grow_oak(start, d, ln * R.uniform(0.94, 1.07), rr, rr * 0.30, 3)
    # a low side bough off the trunk
    grow_oak(Vector((0.26, -0.10, 2.75)), Vector((0.75, -0.55, 0.22)).normalized(), 3.5, 0.24, 0.07, 2, 1)

    B.set_collection("03_Foliage")
    n = 0
    for (c, scale, d, density) in anchors_oak:
        cnt = int(R.uniform(15, 19.4) * scale * density + (4 if density == 1.0 else 2))
        radius = 0.80 * scale
        for k in range(cnt):
            off = Vector((R.gauss(0, 0.50) * radius, R.gauss(0, 0.50) * radius, R.gauss(0, 0.34) * radius))
            pos = c + off
            outward = Vector((off.x * 1.0, off.y * 1.0, off.z * 1.7 + 0.25)).normalized()
            outward = (outward + Vector((R.uniform(-0.55, 0.55), R.uniform(-0.55, 0.55), R.uniform(-0.35, 0.55)))).normalized()
            ln = R.uniform(0.42, 0.66)
            wd = ln * R.uniform(0.56, 0.72)
            mat = leaf_young if (k % 4 == 0) else leaf
            T.leaf(mat, pos, outward, Vector((R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4), 1)), ln, wd, roll=R.uniform(-0.7, 0.7), fold=R.uniform(0.16, 0.30), curl=R.uniform(-0.02, 0.04), twist=R.uniform(-0.3, 0.3))
            n += 1
    # sparse twigs threading the clusters into the boughs
    for (c, scale, d, density) in anchors_oak[::6]:
        tip = c + d * 0.65 + Vector((R.uniform(-0.2, 0.2), R.uniform(-0.2, 0.2), R.uniform(-0.2, 0.2)))
        mid = c.lerp(tip, 0.55) + Vector((R.uniform(-0.12, 0.12), R.uniform(-0.12, 0.12), R.uniform(-0.08, 0.15)))
        T.sweep("oak_twig", [c, mid, tip], [0.035, 0.022, 0.007], 3, twig, ridge=0.0, tile=0.6)
    print("oak leaves", n, "anchors", len(anchors_oak), flush=True)
    return dict(pos=(15.5, -19.0, 8.2), target=(0.0, 0.0, 5.2), lens=38)


# ===========================================================================
# BIRCH - slender ivory trunk, airy ascending tiers of delicate foliage
# ===========================================================================
anchors_birch = []


def grow_birch(base, direction, length, r0, r1, depth, level=0):
    segs = 6 if level < 2 else 4
    d = direction.normalized()
    pts = [Vector(base)]
    rad = [r0]
    p = Vector(base)
    step = length / segs
    for i in range(1, segs + 1):
        t = i / segs
        wob = Vector((R.uniform(-0.10, 0.10), R.uniform(-0.10, 0.10), 0))
        # birch limbs rise quickly, then the twig tips droop slightly
        lift = Vector((0, 0, 0.16 if level == 0 else (0.06 if t < 0.7 else -0.10)))
        d = (d + wob * 0.55 + lift).normalized()
        p = p + d * step
        pts.append(p.copy())
        rad.append(max(0.008, lerp(r0, r1, t ** 0.85)))
    T.sweep("birch_branch", pts, rad, 7 if level == 0 else (6 if level == 1 else 4), bark, ridge=0.045 if level == 0 else 0.02, lobes=3, twist=0.7, tile=1.15)
    if depth <= 0:
        for idx in range(segs - 2, segs + 1):
            if idx >= 2:
                anchors_birch.append((pts[idx], 1.0, (pts[idx] - pts[idx - 1]).normalized()))
        return
    nkids = 3 if level == 0 else R.choice([2, 2, 3])
    for ci in range(nkids):
        tt = (0.38 + 0.28 * ci) if level == 0 else R.uniform(0.35, 0.98)
        idx = max(1, min(segs, int(round(tt * segs))))
        tangent = (pts[idx] - pts[idx - 1]).normalized()
        yaw = R.uniform(0.55, 1.15) * (1 if (ci + level) % 2 else -1)
        pitch = R.uniform(0.12, 0.48)
        cd = rot_yaw_pitch(tangent, yaw, pitch)
        cl = length * R.uniform(0.48, 0.68) * (1.0 - 0.13 * ci)
        rchild = lerp(r0, r1, tt) * 0.72
        grow_birch(pts[idx], cd, cl, max(0.018, rchild), max(0.007, rchild * 0.34), depth - 1, level + 1)
    # central leader continues
    if level < 2:
        grow_birch(pts[-1], d, length * 0.55, max(0.016, r1 * 0.9), 0.007, depth - 1, level + 1)


def build_birch():
    B.set_collection("01_Trunk_Roots")
    roots(6, 0.32, 1.15, 0.42, 0.16, 7, down=-0.20)
    trunk = [(-0.02, 0.0, -0.15), (0.0, 0.0, 0.35), (-0.08, 0.03, 1.15), (0.02, 0.08, 2.0), (0.20, 0.10, 2.9), (0.46, 0.06, 3.75), (0.64, 0.0, 4.6), (0.70, -0.06, 5.45), (0.60, -0.08, 6.35), (0.66, -0.02, 7.25), (0.58, 0.03, 8.1), (0.52, 0.06, 8.9)]
    trad = [0.42, 0.33, 0.295, 0.27, 0.245, 0.22, 0.195, 0.17, 0.14, 0.105, 0.07, 0.035]
    T.sweep("birch_trunk", trunk, trad, 12, bark, ridge=0.045, lobes=4, twist=0.55, tile=1.25)
    for i, (c, rr) in enumerate([((0.22, 0.12, 1.55), (0.13, 0.11, 0.24)), ((-0.22, -0.12, 2.35), (0.11, 0.10, 0.20)), ((0.45, 0.12, 3.25), (0.12, 0.11, 0.22))]):
        B.ico_blob(f"birch_burl_{i}", c, rr, 810 + i, bark, subdiv=1, amount=0.30, smooth=True)
    B.set_collection("02_Limbs")
    attach = [(3, Vector((0.55, -0.55, 0.62)), 3.7, 0.13), (4, Vector((-0.70, 0.35, 0.62)), 3.9, 0.13),
              (5, Vector((0.25, 0.80, 0.62)), 3.6, 0.115), (6, Vector((-0.35, -0.65, 0.66)), 3.5, 0.105),
              (7, Vector((0.80, 0.25, 0.62)), 3.3, 0.10), (8, Vector((-0.60, 0.55, 0.64)), 3.1, 0.09),
              (9, Vector((0.25, -0.75, 0.66)), 2.8, 0.08), (10, Vector((0.75, 0.55, 0.64)), 2.5, 0.07),
              (11, Vector((-0.65, -0.45, 0.64)), 2.15, 0.06)]
    for idx, dv, ln, rr in attach:
        base_t = Vector(trunk[idx])
        T.sweep("birch_knuckle", [base_t + Vector((dv.x * 0.04, dv.y * 0.04, 0.03)), base_t + dv * 0.14], [trad[idx] * 0.72, rr * 0.9], 7, bark, ridge=0.04, lobes=3, tile=1.0)
        grow_birch(base_t + dv * 0.12, dv.normalized(), ln, rr, 0.022, 2, 1)
    grow_birch(Vector(trunk[-1]), Vector((0.04, 0.05, 1)), 2.4, 0.034, 0.008, 2, 2)

    B.set_collection("03_Foliage")
    n = 0
    for (c, scale, d) in anchors_birch:
        cnt = R.randint(19, 27)
        radius = R.uniform(0.32, 0.52) * scale
        for k in range(cnt):
            # airy sprays: leaves hang in loose drooping fans around the twig
            ang = R.uniform(0, math.tau)
            rad = abs(R.gauss(0, 0.42)) * radius
            off = Vector((math.cos(ang) * rad, math.sin(ang) * rad, -rad * R.uniform(0.1, 0.95)))
            pos = c + off
            out = Vector((off.x * 1.4 + R.uniform(-0.3, 0.3) + d.x * 0.35, off.y * 1.4 + R.uniform(-0.3, 0.3) + d.y * 0.35, R.uniform(-0.9, -0.15))).normalized()
            ln = R.uniform(0.21, 0.33)
            wd = ln * R.uniform(0.62, 0.80)
            mat = leaf_young if (k % 5 == 0) else leaf
            T.leaf(mat, pos, out, Vector((R.uniform(-0.3, 0.3), R.uniform(-0.3, 0.3), 1)), ln, wd, roll=R.uniform(-0.9, 0.9), fold=R.uniform(0.12, 0.26), curl=R.uniform(-0.03, 0.02), twist=R.uniform(-0.35, 0.35))
            n += 1
    # fine pendulous birch twiglets
    for (c, scale, d) in anchors_birch[::4]:
        p0 = c + d * 0.12
        p1 = p0 + Vector((R.uniform(-0.16, 0.16), R.uniform(-0.16, 0.16), -0.22))
        p2 = p1 + Vector((R.uniform(-0.10, 0.10), R.uniform(-0.10, 0.10), -0.38))
        T.sweep("birch_twig", [p0, p1, p2], [0.016, 0.010, 0.004], 4, twig, ridge=0.0, tile=0.5)
    print("birch leaves", n, "anchors", len(anchors_birch), flush=True)
    return dict(pos=(11.0, -18.5, 7.6), target=(0.25, 0.0, 6.35), lens=37)


# ===========================================================================
# PINE - tall irregular conifer with whorled boughs and needle tufts
# ===========================================================================
def build_pine():
    B.set_collection("01_Trunk_Roots")
    roots(6, 0.46, 1.55, 0.55, 0.23, 8, down=-0.22)
    # gentle S-curved bole, 15.2 m tall
    ctrl = [(-0.03, 0.0, -0.15), (0.0, 0.0, 0.55), (0.06, -0.02, 1.7), (0.18, -0.05, 3.0), (0.24, 0.02, 4.4), (0.10, 0.10, 5.9), (-0.10, 0.12, 7.4), (-0.18, 0.04, 8.9), (-0.06, -0.06, 10.4), (0.10, -0.08, 11.9), (0.16, -0.02, 13.3), (0.06, 0.02, 14.4), (0.0, 0.0, 15.1)]
    NC = len(ctrl)
    trad = [0.60, 0.50, 0.43, 0.38, 0.33, 0.285, 0.245, 0.205, 0.165, 0.125, 0.085, 0.045, 0.016]
    T.sweep("pine_trunk", ctrl, trad, 14, bark, ridge=0.075, lobes=6, twist=0.3, tile=1.45)
    for i, (c, rr) in enumerate([((0.34, 0.10, 1.4), (0.20, 0.17, 0.30)), ((-0.22, -0.28, 2.6), (0.18, 0.16, 0.26)), ((0.38, -0.05, 4.0), (0.16, 0.13, 0.24))]):
        B.ico_blob(f"pine_burl_{i}", c, rr, 820 + i, bark, subdiv=1, amount=0.32, smooth=True)

    def trunk_at(z):
        # ctrl z is monotonic
        for i in range(len(ctrl) - 1):
            z0, z1 = ctrl[i][2], ctrl[i + 1][2]
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                return Vector(ctrl[i]).lerp(Vector(ctrl[i + 1]), t), lerp(trad[i], trad[i + 1], t)
        return Vector(ctrl[-1]), trad[-1]

    B.set_collection("02_Whorls")
    anchors_pine = []   # (pos, forward direction, branch radius)
    whorl_z = [2.75, 3.55, 4.25, 4.95, 5.62, 6.3, 7.05, 7.75, 8.5, 9.25, 10.0, 10.8, 11.55, 12.3, 13.0, 13.65, 14.2]
    for wi, z in enumerate(whorl_z):
        tt = wi / (len(whorl_z) - 1)
        center, tr = trunk_at(z + R.uniform(-0.10, 0.10))
        nb = int(round(lerp(6, 4, tt))) + (1 if wi % 3 == 1 else 0)
        az0 = R.uniform(0, math.tau)
        for bi in range(nb):
            az = az0 + math.tau * bi / nb + R.uniform(-0.26, 0.26)
            length = lerp(3.9, 0.9, tt ** 0.82) * R.uniform(0.72, 1.12)
            if wi in (2, 5, 8) and bi == 0:
                length *= 1.25  # irregular longer boughs break the conifer symmetry
            elev0 = lerp(-0.12, 0.34, tt) + R.uniform(-0.10, 0.12)
            d = Vector((math.cos(az) * math.cos(elev0), math.sin(az) * math.cos(elev0), math.sin(elev0)))
            pts = [center + Vector((math.cos(az) * tr * 0.55, math.sin(az) * tr * 0.55, 0))]
            rads = [lerp(0.10, 0.035, tt) * R.uniform(0.85, 1.1)]
            p = pts[0].copy()
            segs = 7
            droop = lerp(0.20, -0.06, tt)
            for si in range(1, segs + 1):
                u = si / segs
                # rise a little out of the trunk then sag under needle load
                dz = elev0 * (1 - u) * 0.9 - droop * u ** 1.8 + 0.04 * math.sin(u * 9 + bi)
                d = Vector((math.cos(az + 0.25 * u * math.sin(bi * 2.3)), math.sin(az + 0.25 * u * math.sin(bi * 2.3)), 0)).normalized()
                step = length / segs
                p = p + d * step + Vector((0, 0, dz * step))
                pts.append(p.copy())
                rads.append(max(0.008, rads[0] * (1 - u) ** 0.8))
            T.sweep("pine_bough", pts, rads, 5, bark, ridge=0.05, lobes=3, twist=0.4, tile=1.0)
            # side twigs on the outer half
            if length > 1.3:
                nt = 1 if length > 1.7 else 0
                for ti in range(nt):
                    u = R.uniform(0.45, 0.92)
                    idx = min(segs - 1, int(u * segs))
                    anchor = pts[idx].lerp(pts[idx + 1], u * segs - idx)
                    tdir = (pts[idx + 1] - pts[idx]).normalized()
                    for side in (-1, 1):
                        td = rot_yaw_pitch(tdir, side * R.uniform(0.55, 0.95), R.uniform(-0.2, 0.15))
                        tl = length * R.uniform(0.22, 0.36) * (1.15 - u * 0.5)
                        tw_pts = [anchor, anchor + td * (tl * 0.5) + Vector((0, 0, 0.03)), anchor + td * tl + Vector((0, 0, -0.06))]
                        T.sweep("pine_twig", tw_pts, [max(0.018, rads[idx] * 0.55), max(0.012, rads[idx] * 0.36), 0.007], 3, bark, ridge=0.02, tile=0.7)
                        for fi in (1.0,):
                            anchors_pine.append((anchor + td * tl * fi + Vector((0, 0, 0.03 - 0.09 * fi * fi)), td, 1.0))
            for u in (0.66, 0.82, 0.94, 1.0, 1.035):
                idx = min(segs - 1, max(0, int(u * segs)))
                anchor = pts[idx].lerp(pts[idx + 1], max(0.0, min(1.0, u * segs - idx))) if u <= 1.0 else pts[-1] + (pts[-1] - pts[-2]) * ((u - 1.0) * segs)
                anchors_pine.append((anchor, d, 1.0))
        # top leader tuft
    anchors_pine.append((Vector(ctrl[-1]) + Vector((0, 0, 0.15)), Vector((0, 0, 1)), 1.6))

    B.set_collection("03_Needles")
    n = 0
    for (c, fwd, sc) in anchors_pine:
        # tuft of radiating needles pointing forward along the twig, fanning and drooping
        cnt = R.randint(19, 23)
        base_az = math.atan2(fwd.y, fwd.x)
        base_el = math.asin(max(-1, min(1, fwd.z)))
        for k in range(cnt):
            yaw = R.uniform(-0.95, 0.95)
            pitch = R.uniform(-0.6, 0.5)
            az = base_az + yaw
            el = base_el + pitch - 0.18
            nd = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
            start = c + Vector((R.uniform(-0.035, 0.035), R.uniform(-0.035, 0.035), R.uniform(-0.02, 0.03)))
            ln = R.uniform(0.34, 0.54) * sc
            mat = leaf_young if (k % 6 == 0) else leaf
            T.needle(mat, start, nd, Vector((R.uniform(-0.5, 0.5), R.uniform(-0.5, 0.5), 1)), ln, R.uniform(0.036, 0.054), roll=R.uniform(-1.2, 1.2), fold=0.35)
            n += 1
    print("pine needles", n, "tufts", len(anchors_pine), flush=True)
    return dict(pos=(17.5, -26.0, 10.0), target=(0.0, 0.0, 7.6), lens=40)


# ===========================================================================
# WILLOW - leaning fissured trunk, arching limbs, weeping leaf curtains
# ===========================================================================
anchors_willow = []   # (point, outward dir, remaining length)


def grow_willow(base, direction, length, r0, r1, depth, level=0):
    segs = 6 if level == 0 else 4
    d = direction.normalized()
    pts = [Vector(base)]
    rad = [r0]
    p = Vector(base)
    step = length / segs
    for i in range(1, segs + 1):
        t = i / segs
        wob = Vector((R.uniform(-0.12, 0.12), R.uniform(-0.12, 0.12), R.uniform(-0.1, 0.1)))
        # arching: rise then tip over as it extends
        lift = Vector((0, 0, 0.14 * (1 - t) - 0.24 * t if level == 0 else 0.10 * (1 - t) - 0.34 * t))
        d = (d + wob * 0.6 + lift).normalized()
        p = p + d * step
        pts.append(p.copy())
        rad.append(max(0.008, lerp(r0, r1, t ** 0.82)))
    T.sweep("willow_limb", pts, rad, 7 if level == 0 else 5, bark, ridge=0.075 if level == 0 else 0.035, lobes=3, twist=0.8, tile=1.2)
    if depth <= 0:
        for idx in range(2, segs + 1):
            anchors_willow.append((pts[idx], (pts[idx] - pts[idx - 1]).normalized(), lerp(3.9, 2.2, idx / segs) * R.uniform(0.8, 1.2)))
        return
    nkids = 3 if depth == 2 else R.choice([2, 3])
    for ci in range(nkids):
        tt = (0.42 + 0.25 * ci + R.uniform(-0.06, 0.06)) if depth == 2 else R.uniform(0.3, 0.95)
        idx = max(1, min(segs, int(round(tt * segs))))
        tangent = (pts[idx] - pts[idx - 1]).normalized()
        yaw = (1 if ci % 2 else -1) * R.uniform(0.3, 0.8) if depth == 2 else R.uniform(-0.9, 0.9)
        pitch = R.uniform(-0.05, 0.22)
        cd = rot_yaw_pitch(tangent, yaw, pitch)
        cl = length * R.uniform(0.55, 0.74) * (1.0 - 0.12 * ci)
        rc = lerp(r0, r1, tt) * 0.68
        grow_willow(pts[idx], cd, cl, max(0.018, rc), max(0.006, rc * 0.3), depth - 1, level + 1)


def build_willow():
    B.set_collection("01_Trunk_Roots")
    roots(7, 0.62, 1.9, 0.68, 0.32, 8, down=-0.24)
    # strongly leaning, twisting bole, returning upright near the crown
    trunk = [(0.0, 0.0, -0.15), (0.0, 0.0, 0.45), (0.18, 0.03, 1.15), (0.48, 0.10, 1.85), (0.86, 0.15, 2.5), (1.26, 0.20, 3.1), (1.66, 0.22, 3.6), (1.98, 0.20, 4.08), (2.16, 0.14, 4.55)]
    trad = [0.72, 0.61, 0.54, 0.48, 0.43, 0.39, 0.36, 0.34, 0.31]
    T.sweep("willow_trunk", trunk, trad, 14, bark, ridge=0.115, lobes=4, twist=0.95, tile=1.45)
    for i, (c, rr) in enumerate([((0.40, 0.26, 1.25), (0.27, 0.20, 0.38)), ((-0.10, -0.34, 0.90), (0.24, 0.21, 0.32)), ((1.20, 0.28, 3.0), (0.20, 0.17, 0.27)), ((0.62, -0.22, 1.9), (0.18, 0.16, 0.24))]):
        B.ico_blob(f"willow_burl_{i}", c, rr, 830 + i, bark, subdiv=1, amount=0.36, smooth=True)
    B.set_collection("02_Limbs")
    top = Vector(trunk[-1])
    limbs = [((0.65, 0.2, 0.75), 5.1, 0.27), ((-0.55, -0.35, 0.78), 4.9, 0.26), ((0.05, 0.75, 0.70), 4.8, 0.25), ((0.30, -0.60, 0.72), 4.6, 0.24), ((-0.25, 0.35, 0.90), 4.4, 0.23), ((0.80, -0.20, 0.60), 4.0, 0.19)]
    for dv, ln, rr in limbs:
        d = Vector(dv).normalized()
        grow_willow(top + d * 0.10, d, ln, rr, rr * 0.2, 2)
    # secondary limbs from the leaning mid-trunk
    grow_willow(Vector((1.05, 0.16, 2.72)), Vector((0.65, 0.55, 0.52)).normalized(), 4.0, 0.21, 0.05, 2)
    grow_willow(Vector((0.88, 0.14, 2.52)), Vector((0.5, -0.75, 0.38)).normalized(), 3.8, 0.20, 0.05, 2)

    B.set_collection("03_Curtains")
    nstr = 0
    nleaf = 0
    for (c, d, length) in anchors_willow:
        # two or three weeping whips per anchor, swaying outward then falling vertically
        for wi in range(1 + (1 if R.random() < 0.12 else 0)):
            az = math.atan2(d.y, d.x) + R.uniform(-0.9, 0.9)
            out = Vector((math.cos(az), math.sin(az), 0))
            ln = length * R.uniform(0.62, 0.98)
            start = c + Vector((R.uniform(-0.12, 0.12), R.uniform(-0.12, 0.12), R.uniform(-0.05, 0.08)))
            pts = [start]
            rads = [0.024]
            p = start.copy()
            for k in range(1, 7):
                t = k / 6
                # horizontal throw diminishes, gravity takes over
                px = out.x * (1 - t) ** 1.4 * (ln * 0.26) + 0.09 * math.sin(t * 5 + wi + az)
                py = out.y * (1 - t) ** 1.4 * (ln * 0.26) + 0.09 * math.cos(t * 4 + wi)
                pz = 0.20 * (1 - t) ** 2 * ln * 0.22 - ln * t ** 1.25
                p = start + Vector((px, py, pz))
                pts.append(p.copy())
                rads.append(max(0.0045, 0.024 * (1 - t) ** 0.9))
            T.sweep("willow_whip", pts, rads, 3, twig, ridge=0.0, tile=0.6)
            nstr += 1
            # narrow leaves along the whip, twisting around it and hanging downward-outward
            dist = 0.0
            step = 0.115
            k = 0
            while dist < ln * 0.98:
                dist += step * R.uniform(0.8, 1.25)
                u = min(0.995, dist / ln)
                fi = u * 6
                i0 = min(5, int(fi))
                pos = pts[i0].lerp(pts[i0 + 1], fi - i0)
                tang = (pts[i0 + 1] - pts[i0]).normalized()
                ang = R.uniform(0, math.tau)
                side = Vector((math.cos(ang), math.sin(ang), 0))
                # leaves hang from all sides, splaying from the whip
                ld = (tang * 0.55 + side * 0.85 + Vector((0, 0, -0.35))).normalized()
                lnl = R.uniform(0.30, 0.47)
                wl = lnl * R.uniform(0.19, 0.26)
                mat = leaf_young if (k % 7 == 0) else leaf
                T.leaf(mat, pos + side * 0.012, ld, side.cross(tang).normalized() if side.cross(tang).length > 0.1 else Vector((0, 0, 1)), lnl, wl, roll=R.uniform(-0.9, 0.9), fold=R.uniform(0.15, 0.3), curl=R.uniform(-0.05, 0.02), twist=R.uniform(-0.5, 0.5))
                nleaf += 1
                k += 1
    print("willow whips", nstr, "leaves", nleaf, "anchors", len(anchors_willow), flush=True)
    return dict(pos=(15.0, -18.5, 8.6), target=(0.9, 0.0, 4.35), lens=37)


# ---------------------------------------------------------------------------
# Build / save / export / render
# ---------------------------------------------------------------------------
BUILDERS = {"oak": (build_oak, "Oak"), "birch": (build_birch, "Birch"), "pine": (build_pine, "Pine"), "willow": (build_willow, "Willow")}
builder, label = BUILDERS[SPECIES]
CAMS = {"oak": dict(pos=(14.6, -19.2, 8.2), target=(0.2, 0.0, 5.05), lens=38),
        "birch": dict(pos=(8.8, -18.4, 7.0), target=(0.25, 0.0, 6.35), lens=37),
        "pine": dict(pos=(13.8, -23.0, 9.2), target=(0.0, 0.0, 7.7), lens=38),
        "willow": dict(pos=(14.5, -18.0, 8.2), target=(0.9, 0.0, 4.3), lens=37)}
builder()
# finish foliage batches
for m, (vv, ff, uu) in list(T.batches.items()):
    T.batch_obj(m, f"grass_tree_{SPECIES}_{m.split('_')[-1]}_blades")

stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
src = B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)

# copy editable source + stats into the Phase 2 owned folders
PHASE2_SRC = PHASE2 / "sources"
PHASE2_SRC.mkdir(parents=True, exist_ok=True)
shutil.copy2(src, PHASE2_SRC / f"{NAME}.blend")
shutil.copy2(B.SOURCES / f"{NAME}_stats.json", PHASE2_SRC / f"{NAME}_stats.json")

cam = CAMS[SPECIES]
view = {"name": "hero", "pos": cam["pos"], "target": cam["target"], "lens": cam["lens"], "samples": 28}
# species-specific studio backdrops
if SPECIES == "birch":
    ground_col, sky_col = (0.23, 0.30, 0.14), (0.42, 0.52, 0.70)
elif SPECIES == "pine":
    ground_col, sky_col = (0.14, 0.22, 0.13), (0.36, 0.46, 0.62)
elif SPECIES == "willow":
    ground_col, sky_col = (0.18, 0.27, 0.13), (0.40, 0.48, 0.66)
else:
    ground_col, sky_col = (0.21, 0.28, 0.13), (0.40, 0.50, 0.68)
EXPOSURE = {"oak": 0.08, "birch": 0.08, "pine": 0.24, "willow": 0.12}[SPECIES]
B.stage_and_render(NAME, [view], ground_color=ground_col, sky=sky_col, exposure=EXPOSURE, sun_energy=3.3 if SPECIES == "pine" else 3.1)

# move render output into the owned phase2 renders folder
PHASE2_REN = PHASE2 / "renders"
PHASE2_REN.mkdir(parents=True, exist_ok=True)
for p in list(B.RENDERS.glob(f"{NAME}_*.png")):
    shutil.copy2(p, PHASE2_REN / p.name)
    p.unlink()
print("TREE DONE", NAME, json.dumps(export_stats), flush=True)
