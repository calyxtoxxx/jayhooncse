"""Phase 3 Ice creatures: three authored, visibly distinct penguin GLBs.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_settle_penguins.py -- [A|B|C]
A = standing alert emperor-type with scarf, B = waddling crested rockhopper-type waving a flipper,
C = bowing crested fisher with ice spear-staff and a fish.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import bpy
from mathutils import Vector
import ice_settle_lib as L
import atlas_bench as B
from ice_settle_lib import PI, TAU

ONLY = None
if "--" in sys.argv:
    rest = sys.argv[sys.argv.index("--") + 1:]
    if rest:
        ONLY = rest[0].upper()


class Body:
    """Lofted organic body described by (z, rx, ry, ox, oy) sections."""

    def __init__(self, profile, segs=24):
        self.profile = profile
        self.z0, self.z1 = profile[0][0], profile[-1][0]
        self.segs = segs

    def params(self, z):
        p = self.profile
        if z <= p[0][0]:
            return p[0][1:]
        if z >= p[-1][0]:
            return p[-1][1:]
        for a, b in zip(p, p[1:]):
            if a[0] <= z <= b[0]:
                t = (z - a[0]) / (b[0] - a[0])
                return tuple(a[j] + (b[j] - a[j]) * t for j in range(1, 5))
        return p[-1][1:]

    def point(self, theta, z, off=0.0):
        rx, ry, ox, oy = self.params(z)
        return Vector((ox + (rx + off) * math.cos(theta), oy + (ry + off) * math.sin(theta), z))

    def normal(self, theta, z, lift=0.0):
        rx, ry, ox, oy = self.params(z)
        return Vector((math.cos(theta) / rx, math.sin(theta) / ry, lift)).normalized()

    def mesh(self, name, mat, segs=24, nlev=16, smooth=True):
        rings = []
        for i in range(nlev + 1):
            z = self.z0 + (self.z1 - self.z0) * i / nlev
            rings.append([tuple(self.point(TAU * k / segs, z)) for k in range(segs)])
        return L.loft(name, rings, mat, smooth=smooth)


def interp(t, vals):
    t = max(0.0, min(1.0, t))
    f = t * (len(vals) - 1)
    i = min(len(vals) - 2, int(f))
    return vals[i] + (vals[i + 1] - vals[i]) * (f - i)


def belly_patch(name, body, z0, z1, half_table, mat, levels=12, cols=13, off=0.014, smooth=True):
    verts, faces = [], []
    for j in range(levels):
        t = j / (levels - 1)
        z = z0 + (z1 - z0) * t
        half = interp(t, half_table)
        for i in range(cols):
            u = i / (cols - 1) * 2 - 1
            th = PI / 2 + u * half
            verts.append(tuple(body.point(th, z, off)))
    for j in range(levels - 1):
        for i in range(cols - 1):
            a = j * cols + i
            faces.append((a, a + cols, a + cols + 1, a + 1))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def feather_plate(name, pos, normal, up, length, width, thick, mat, tipf=1.0):
    """Overlapping teardrop plumage plate protruding along `normal`."""
    N = Vector(normal).normalized()
    V = Vector(up) - N * Vector(up).dot(N)
    if V.length < 1e-5:
        V = Vector((0, 0, -1))
    V.normalize()
    U = V.cross(N).normalized()
    outline = [(-0.24 * width, 0.50 * length * tipf), (0.0, 0.60 * length * tipf), (0.24 * width, 0.50 * length * tipf), (0.50 * width, 0.10 * length),
               (0.38 * width, -0.24 * length), (0.0, -0.50 * length), (-0.38 * width, -0.24 * length), (-0.50 * width, 0.10 * length)]
    c = Vector(pos)
    verts = [tuple(c + U * a + V * b + N * (thick * 0.5)) for a, b in outline] + [tuple(c + U * a + V * b - N * (thick * 0.5)) for a, b in outline]
    n = len(outline)
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return B.mesh_obj(name, verts, faces, mat, smooth=False)


def plumage_rows(prefix, body, row_z, n_per_row, length, width, mats, half_table, zlow, zhigh, off=0.024, thick=0.022, seed=0, arc_pad=0.10):
    rr = random.Random(seed)
    for r, zr in enumerate(row_z):
        t = (zr - zlow) / (zhigh - zlow)
        half = interp(t, half_table) + arc_pad
        a0 = PI / 2 + half
        a1 = PI / 2 + TAU - half
        n = n_per_row
        for k in range(n):
            f = (k + 0.5 + (0.5 if r % 2 else 0.0)) / (n + (0.5 if r % 2 else 0.0))
            th = a0 + (a1 - a0) * f
            p = body.point(th, zr, off + rr.uniform(-0.004, 0.006))
            nrm = body.normal(th, zr, -0.10)
            upv = Vector((-math.cos(th) * 0.06, -math.sin(th) * 0.06, -1.0)).normalized()
            ln = length * rr.uniform(0.88, 1.10)
            mat = mats[rr.randrange(len(mats))]
            feather_plate(f"{prefix}_r{r}_{k}", p, nrm, upv, ln, width * rr.uniform(0.88, 1.06), thick, mat)


def curved_tube(name, pts, widths, heights, mat, sides=10, smooth=True, up_ref=(0, 0, 1)):
    """Horn / beak / limb with elliptical cross-sections along a point list."""
    pts = [Vector(p) for p in pts]
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        ref = Vector(up_ref)
        right = t.cross(ref)
        if right.length < 1e-4:
            right = t.cross(Vector((1, 0, 0)))
        right.normalize()
        up = right.cross(t).normalized()
        w = widths[i] if isinstance(widths, (list, tuple)) else widths
        h = heights[i] if isinstance(heights, (list, tuple)) else heights
        rings.append([tuple(p + right * (math.cos(TAU * k / sides) * w) + up * (math.sin(TAU * k / sides) * h)) for k in range(sides)])
    return L.loft(name, rings, mat, smooth=smooth)


def flipper(name, base, tip, bend, chord_dir, chord, thick, mat, underside=None, n=8, sides=8, width_profile=None, thick_profile=None):
    base, tip, bend = Vector(base), Vector(tip), Vector(bend)
    ctrl = (base + tip) * 0.5 + bend
    chord_dir = Vector(chord_dir).normalized()
    wp = width_profile or [0.40, 0.82, 1.0, 0.96, 0.86, 0.66, 0.40, 0.14, 0.03]
    tp = thick_profile or [0.85, 1.0, 1.0, 0.92, 0.80, 0.66, 0.48, 0.28, 0.10]
    rings = []
    for i in range(len(wp)):
        t = i / (len(wp) - 1)
        p = base * ((1 - t) ** 2) + ctrl * (2 * (1 - t) * t) + tip * (t ** 2)
        t2 = (ctrl - base) * (2 * (1 - t)) + (tip - ctrl) * (2 * t)
        if t2.length < 1e-5:
            t2 = tip - base
        t2.normalize()
        cd = chord_dir - t2 * chord_dir.dot(t2)
        if cd.length < 1e-4:
            cd = Vector((0, 1, 0)) - t2 * t2.y
        cd.normalize()
        nv = t2.cross(cd).normalized()
        w, h = chord * wp[i], thick * tp[i]
        rings.append([tuple(p + cd * (math.cos(TAU * k / sides) * w) + nv * (math.sin(TAU * k / sides) * h)) for k in range(sides)])
    return L.loft(name, rings, mat, smooth=True)


def webbed_foot(name, cx, cy, yaw, lift, scale, mat, claw_mat, spread=1.0):
    outline = [(-0.052, -0.065), (0.052, -0.065), (0.082, 0.015), (0.128 * spread, 0.185), (0.082, 0.225), (0.052, 0.150),
               (0.020, 0.252), (0.0, 0.262), (-0.020, 0.252), (-0.052, 0.150), (-0.082, 0.225), (-0.128 * spread, 0.185), (-0.082, 0.015)]
    outline = [(a * scale, b * scale) for a, b in outline]
    cs, sn = math.cos(yaw), math.sin(yaw)
    U, V, N = (cs, sn, 0.0), (-sn, cs, 0.0), (0, 0, 1)
    c = Vector((cx, cy, lift + 0.030 * scale))
    B.extrude_poly(name + "_web", outline, 0.060 * scale, mat, origin=tuple(c), U=U, V=V, N=N, bevel=0.014 * scale, segments=1)
    tips = [(0.128 * spread, 0.185), (0.0, 0.262), (-0.128 * spread, 0.185)]
    for k, (lx, ly) in enumerate(tips):
        wx = cx + (lx * cs - ly * sn) * scale
        wy = cy + (lx * sn + ly * cs) * scale
        dx, dy = lx * cs - ly * sn, lx * sn + ly * cs
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        B.tube(f"{name}_claw_{k}", [(wx, wy, lift + 0.048 * scale), (wx + dx * 0.035 * scale, wy + dy * 0.035 * scale, lift + 0.036 * scale),
                                    (wx + dx * 0.058 * scale, wy + dy * 0.058 * scale, lift + 0.010 * scale)],
               [0.026 * scale, 0.020 * scale, 0.005 * scale], 6, claw_mat, smooth=True)
    # webbing ribs between toes
    for k, lx in enumerate((-0.07, 0.0, 0.07)):
        wx = cx + (lx * cs - 0.11 * sn) * scale
        wy = cy + (lx * sn + 0.11 * cs) * scale
        B.tube(f"{name}_rib_{k}", [(cx + (lx * 0.6) * scale, cy + 0.035 * scale, lift + 0.062 * scale), (wx, wy, lift + 0.060 * scale), (wx, wy + 0.02 * scale, lift + 0.056 * scale)],
               [0.023 * scale, 0.021 * scale, 0.014 * scale], 6, mat, smooth=True)


def eye(prefix, pos, normal, U_hint, dark_mat, iris_mat, white_mat, r=1.0, pupil=True, iris=True):
    """Layered glossy eye with socket rim, iris, pupil and catchlight."""
    c = Vector(pos)
    N = Vector(normal).normalized()
    U = Vector(U_hint) - N * Vector(U_hint).dot(N)
    if U.length < 1e-4:
        U = Vector((1, 0, 0)) - N * N.x
    U.normalize()
    V = N.cross(U).normalized()
    # socket / eyelid rim
    L.circle_tube(prefix + "_socket", c + N * 0.010 * r, U, V, 0.032 * r, 0.011 * r, dark_mat, segments=12, sides=4)
    B.sphere_uv(prefix + "_eyeball", tuple(c + N * 0.014 * r), (0.032 * r, 0.024 * r, 0.032 * r), white_mat, segments=10, rings=6)
    if iris:
        L.circle_tube(prefix + "_iris", c + N * 0.030 * r, U, V, 0.019 * r, 0.010 * r, iris_mat, segments=14, sides=5)
    if pupil:
        B.sphere_uv(prefix + "_pupil", tuple(c + N * 0.034 * r), (0.016 * r, 0.012 * r, 0.016 * r), dark_mat, segments=8, rings=5)
    B.sphere_uv(prefix + "_glint", tuple(c + N * 0.043 * r + U * 0.008 * r + V * 0.010 * r), (0.0055 * r, 0.005 * r, 0.0055 * r),
                B.flat(prefix + "_catchlight", (0.95, 0.97, 1.0), rough=0.1, emit_color=(0.9, 0.95, 1.0), emit_strength=0.35), segments=6, rings=4)


def sheet_solid(name, fn, mat, rows=6, cols=4, thick=0.02, smooth=True):
    pts = [[Vector(fn(i / (cols - 1), j / (rows - 1))) for i in range(cols)] for j in range(rows)]
    nr = [[None] * cols for _ in range(rows)]
    for j in range(rows):
        for i in range(cols):
            du = pts[j][min(i + 1, cols - 1)] - pts[j][max(i - 1, 0)]
            dv = pts[min(j + 1, rows - 1)][i] - pts[max(j - 1, 0)][i]
            nv = du.cross(dv)
            if nv.length < 1e-7:
                nv = Vector((0, 1, 0))
            nr[j][i] = nv.normalized()
    verts = []
    for j in range(rows):
        for i in range(cols):
            verts.append(tuple(pts[j][i] + nr[j][i] * thick * 0.5))
    off = rows * cols
    for j in range(rows):
        for i in range(cols):
            verts.append(tuple(pts[j][i] - nr[j][i] * thick * 0.5))
    faces = []
    for j in range(rows - 1):
        for i in range(cols - 1):
            a = j * cols + i
            b, c, d = a + 1, a + cols + 1, a + cols
            faces.append((a, b, c, d))
            faces.append((off + d, off + c, off + b, off + a))
    for i in range(cols - 1):
        a, b = i, i + 1
        faces.append((a, off + a, off + b, b))
        a, b = (rows - 1) * cols + i, (rows - 1) * cols + i + 1
        faces.append((b, off + b, off + a, a))
    for j in range(rows - 1):
        a, b = j * cols, (j + 1) * cols
        faces.append((b, a, off + a, off + b))
        a, b = j * cols + cols - 1, (j + 1) * cols + cols - 1
        faces.append((a, b, off + b, off + a))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def penguin_materials(scheme="emperor"):
    M = {}
    if scheme == "emperor":
        dark, mid, light = (0.020, 0.040, 0.080), (0.075, 0.125, 0.205), (0.20, 0.28, 0.38)
        accent, accent2 = (0.98, 0.56, 0.05), (1.0, 0.78, 0.18)
    elif scheme == "rockhopper":
        dark, mid, light = (0.032, 0.038, 0.055), (0.105, 0.115, 0.14), (0.24, 0.25, 0.28)
        accent, accent2 = (0.98, 0.66, 0.05), (1.0, 0.84, 0.25)
    else:
        dark, mid, light = (0.016, 0.020, 0.030), (0.070, 0.082, 0.10), (0.20, 0.22, 0.25)
        accent, accent2 = (0.95, 0.60, 0.06), (1.0, 0.80, 0.20)
    M["dark"] = B.flat("p3_penguin_" + scheme + "_dark_plumage", dark, rough=0.40, coat=0.12)
    M["mid"] = B.flat("p3_penguin_" + scheme + "_mid_plumage", mid, rough=0.43, coat=0.10, double_sided=True)
    M["light"] = B.flat("p3_penguin_" + scheme + "_rim_plumage", light, rough=0.46, coat=0.08, double_sided=True)
    M["belly"] = B.flat("p3_penguin_" + scheme + "_glossy_belly", (0.86, 0.89, 0.90), rough=0.26, coat=0.30, double_sided=True)
    M["belly_shade"] = B.flat("p3_penguin_" + scheme + "_belly_shadow", (0.62, 0.70, 0.77), rough=0.34, coat=0.15, double_sided=True)
    M["accent"] = B.flat("p3_penguin_" + scheme + "_gold_accent", accent, rough=0.50)
    M["accent2"] = B.flat("p3_penguin_" + scheme + "_bright_crest", accent2, rough=0.46)
    M["beak_up"] = B.flat("p3_penguin_beak_upper", (0.78, 0.31, 0.045), rough=0.32, coat=0.22)
    M["beak_lo"] = B.flat("p3_penguin_beak_lower", (0.95, 0.50, 0.08), rough=0.34, coat=0.18)
    M["beak_dark"] = B.flat("p3_penguin_beak_dark", (0.085, 0.045, 0.028), rough=0.40)
    M["eye_black"] = B.flat("p3_penguin_eye_black", (0.004, 0.005, 0.008), rough=0.06, coat=0.5)
    M["eye_white"] = B.flat("p3_penguin_eye_white", (0.82, 0.85, 0.88), rough=0.16)
    M["iris_a"] = B.flat("p3_penguin_iris_amber", (0.55, 0.28, 0.03), rough=0.18, emit_color=(0.6, 0.3, 0.04), emit_strength=0.15)
    M["iris_b"] = B.flat("p3_penguin_iris_crimson", (0.52, 0.035, 0.03), rough=0.18, emit_color=(0.55, 0.04, 0.03), emit_strength=0.2)
    M["iris_c"] = B.flat("p3_penguin_iris_topaz", (0.72, 0.46, 0.08), rough=0.16, emit_color=(0.7, 0.42, 0.05), emit_strength=0.25)
    M["feet"] = B.flat("p3_penguin_feet_orange", (0.72, 0.24, 0.035), rough=0.52)
    M["claw"] = B.flat("p3_penguin_claws_dark", (0.045, 0.030, 0.025), rough=0.35, coat=0.2)
    M["scarf"] = B.flat("p3_penguin_scarf_crimson", (0.48, 0.045, 0.050), rough=0.90, double_sided=True)
    M["scarf_dark"] = B.flat("p3_penguin_scarf_shadow", (0.27, 0.022, 0.030), rough=0.92, double_sided=True)
    M["scarf_gold"] = B.flat("p3_penguin_scarf_gold_band", (0.80, 0.55, 0.12), rough=0.7, double_sided=True)
    M["brass"] = B.flat("p3_penguin_antique_brass", (0.58, 0.42, 0.18), rough=0.34, metal=0.72)
    M["coal"] = B.flat("p3_penguin_coal", (0.012, 0.014, 0.018), rough=0.70)
    # props
    M["wood"] = B.flat("p3_penguin_driftwood", (0.24, 0.145, 0.085), rough=0.68)
    M["ice"] = B.flat("p3_penguin_ice_pale", (0.50, 0.76, 0.90), rough=0.15, metal=0.03, coat=0.5)
    M["ice_mid"] = B.flat("p3_penguin_ice_mid", (0.16, 0.44, 0.68), rough=0.18, coat=0.4)
    M["ice_glow"] = B.flat("p3_penguin_ice_glow", (0.30, 0.80, 0.96), rough=0.14, emit_color=(0.10, 0.60, 0.95), emit_strength=1.3, coat=0.5)
    M["fish_silver"] = B.flat("p3_penguin_fish_scales", (0.34, 0.54, 0.68), rough=0.26, metal=0.30, coat=0.25)
    M["fish_fin"] = B.flat("p3_penguin_fish_fins", (0.06, 0.14, 0.22), rough=0.4)
    M["fish_belly"] = B.flat("p3_penguin_fish_belly", (0.82, 0.88, 0.89), rough=0.32, metal=0.10)
    M["cord"] = B.flat("p3_penguin_fishing_cord", (0.68, 0.62, 0.46), rough=0.85)
    return M


def add_eyes(prefix, body, eye_z, angle, iris_mat, M, r=1.0, forward_pad=0.0):
    for side, sgn in (("L", -1), ("R", 1)):
        th = PI / 2 + sgn * angle
        c = body.point(th, eye_z, 0.002)
        nrm = body.normal(th, eye_z, 0.10)
        U_hint = Vector((-math.sin(th), math.cos(th), 0.0)) * sgn
        eye(f"{prefix}_eye_{side}", c, nrm, U_hint, M["eye_black"], iris_mat, M["eye_white"], r=r)


def add_beak(prefix, base, length, drop, M, width=1.0, gape=0.0, hook=0.02, bmat_up=None, bmat_lo=None):
    """Upper + lower mandibles as curved lofted horns, base at (x,y,z), pointing +Y."""
    bx, by, bz = base
    pts_u = [(bx, by, bz), (bx, by + length * 0.35, bz + 0.008), (bx, by + length * 0.70, bz - drop * 0.45),
             (bx, by + length * 0.93, bz - drop), (bx, by + length, bz - drop - hook)]
    curved_tube(prefix + "_upper", pts_u, [0.058 * width, 0.060 * width, 0.044 * width, 0.024 * width, 0.004],
                [0.075 * width, 0.070 * width, 0.050 * width, 0.028 * width, 0.005], bmat_up or M["beak_up"], sides=10)
    pts_l = [(bx, by - 0.005, bz - 0.050 * width - gape), (bx, by + length * 0.35, bz - 0.035 * width - gape + 0.004),
             (bx, by + length * 0.68, bz - 0.038 * width - gape - drop * 0.30), (bx, by + length * 0.90, bz - 0.030 * width - gape - drop * 0.75),
             (bx, by + length * 0.97, bz - 0.026 * width - gape - drop - hook * 0.6)]
    curved_tube(prefix + "_lower", pts_l, [0.049 * width, 0.053 * width, 0.040 * width, 0.021 * width, 0.004],
                [0.050 * width, 0.048 * width, 0.034 * width, 0.020 * width, 0.004], bmat_lo or M["beak_lo"], sides=10)
    if gape > 0.01:
        # dark mouth interior visible in the open gap
        curved_tube(prefix + "_mouth", [(bx, by + 0.01, bz - 0.040 * width - gape * 0.45), (bx, by + length * 0.38, bz - 0.030 * width - gape * 0.45),
                                       (bx, by + length * 0.72, bz - 0.045 * width - gape * 0.3)], [0.038 * width, 0.030 * width, 0.010 * width],
                    [0.026 * width, 0.022 * width, 0.006 * width], bmat_lo or M["beak_dark"], sides=8)


def add_tail(prefix, body, z, back, length, width, height, mat):
    pts = [Vector((body.params(z)[2], body.params(z)[3] - back, z)), Vector((body.params(z)[2] + 0.01, body.params(z)[3] - back - length * 0.45, z - length * 0.10)),
           Vector((body.params(z)[2] + 0.02, body.params(z)[3] - back - length * 0.80, z - length * 0.27)),
           Vector((body.params(z)[2] + 0.03, body.params(z)[3] - back - length, z - length * 0.42))]
    curved_tube(prefix, pts, [width * 0.72, width, width * 0.74, 0.02], [height, height * 1.05, height * 0.72, 0.015], mat, sides=8)


# ===========================================================================
# PENGUIN A - standing alert emperor-type with scarf
# ===========================================================================
def build_a():
    NAME = "Phase3_IcePenguinA"
    L.init(NAME, seed=4111, samples=36)
    M = penguin_materials("emperor")
    prof = [
        (0.060, 0.115, 0.115, 0.00, 0.00), (0.105, 0.205, 0.190, 0.00, 0.00), (0.190, 0.262, 0.250, 0.00, 0.005),
        (0.320, 0.292, 0.282, 0.00, 0.010), (0.460, 0.285, 0.280, 0.00, 0.012), (0.600, 0.263, 0.262, 0.00, 0.012),
        (0.730, 0.230, 0.232, 0.00, 0.010), (0.840, 0.188, 0.196, 0.00, 0.008), (0.920, 0.150, 0.160, 0.00, 0.008),
        (0.970, 0.132, 0.144, 0.00, 0.012), (1.020, 0.140, 0.150, 0.01, 0.022), (1.090, 0.168, 0.172, 0.02, 0.032),
        (1.160, 0.172, 0.180, 0.025, 0.036), (1.225, 0.148, 0.160, 0.030, 0.036), (1.275, 0.100, 0.112, 0.030, 0.034),
        (1.310, 0.040, 0.046, 0.030, 0.030)]
    body = Body(prof)
    B.set_collection("01_Body")
    body.mesh("penguin_a_body", M["dark"], segs=24, nlev=16)
    half = [0.40, 0.74, 1.00, 1.12, 1.12, 1.05, 0.94, 0.82, 0.66, 0.44]
    belly_patch("penguin_a_belly", body, 0.088, 0.965, half, M["belly"], levels=14, cols=15, off=0.014)
    # soft shadow band at the belly's lower edge (a second smaller patch)
    half_sh = [0.38, 0.64, 0.84, 0.92, 0.92, 0.86, 0.76, 0.62, 0.46, 0.26]
    belly_patch("penguin_a_belly_lower_shade", body, 0.083, 0.30, half_sh, M["belly_shade"], levels=5, cols=11, off=0.017)

    # layered plumage panels across back, flanks and shoulders
    B.set_collection("02_Plumage_Panels")
    plumage_rows("penguin_a_plume", body, [0.205, 0.300, 0.395, 0.490, 0.585, 0.680, 0.770, 0.850, 0.915],
                 9, 0.185, 0.128, [M["mid"], M["dark"], M["light"], M["mid"], M["dark"]], half, 0.10, 0.96, off=0.022, thick=0.024, seed=4120, arc_pad=0.06)

    # head golden auricular patches & brow feathers
    for s, sgn in (("L", -1), ("R", 1)):
        for k in range(3):
            th = PI / 2 + sgn * (0.72 + 0.13 * k)
            z = 1.10 + 0.035 * k
            p = body.point(th, z, 0.022)
            feather_plate(f"penguin_a_gold_auricular_{s}_{k}", p, body.normal(th, z, 0.0), (-0.35 * sgn, 0.15, -1.0), 0.145, 0.070, 0.022,
                          M["accent2"] if k == 0 else M["accent"])
        # a few alert crown feathers sweeping back
        for k in range(3):
            p = Vector((0.025 + 0.030 * sgn + 0.018 * (k - 1), 0.02 + 0.045 * (1 - abs(k - 1)) - 0.03 * k, 1.300 - 0.012 * k))
            feather_plate(f"penguin_a_crown_{s}_{k}", p, (0.15 * sgn, -0.25, 1.0), (0.0, -0.72, 0.68 - 0.1 * k), 0.085, 0.038, 0.015, M["dark"] if k != 1 else M["mid"])

    # eyes, brow ridge, beak ------------------------------------------------------------------
    B.set_collection("03_Face")
    EZ = 1.178
    add_eyes("penguin_a", body, EZ, 0.72, M["iris_a"], M, r=1.08)
    for s, sgn in (("L", -1), ("R", 1)):
        c0 = body.point(PI / 2 + sgn * 0.82, EZ + 0.040, 0.030)
        c1 = body.point(PI / 2 + sgn * 0.42, EZ + 0.052, 0.022)
        B.tube(f"penguin_a_brow_{s}", [c0, (c0 + c1) * 0.5 + Vector((0, 0.010, 0.012)), c1], [0.023, 0.026, 0.016], 7, M["dark"], smooth=True)
    add_beak("penguin_a", (0.022, 0.195, 1.135), 0.265, 0.060, M, width=1.0, gape=0.0, hook=0.024)
    # subtle dark mouth seam strip
    B.beam("penguin_a_beak_seam", (0.022, 0.205, 1.079), (0.022, 0.410, 1.066), 0.016, 0.012, M["beak_dark"], up=(0, 0, 1), bevel=0.003)

    # flippers -------------------------------------------------------------------------------
    B.set_collection("04_Flippers")
    flipper("penguin_a_flipper_L", (-0.235, 0.000, 0.845), (-0.425, 0.020, 0.335), (-0.095, 0.045, 0.06), (0.0, 1.0, 0.10), 0.118, 0.033, M["dark"])
    flipper("penguin_a_flipper_R", (0.245, 0.005, 0.848), (0.450, 0.010, 0.350), (0.105, 0.040, 0.05), (0.0, 1.0, 0.10), 0.122, 0.034, M["dark"])
    # pale trailing-edge glints on each flipper: slimmer, lighter blade slightly behind
    flipper("penguin_a_flipper_tip_L", (-0.405, 0.040, 0.45), (-0.440, 0.021, 0.325), (-0.012, 0.012, 0.0), (0.0, 1.0, 0.10), 0.074, 0.014, M["light"], n=6)
    flipper("penguin_a_flipper_tip_R", (0.430, 0.036, 0.455), (0.465, 0.012, 0.340), (0.012, 0.010, 0.0), (0.0, 1.0, 0.10), 0.077, 0.014, M["light"], n=6)

    # tail, webbed feet ----------------------------------------------------------------------
    B.set_collection("05_Tail_Feet")
    add_tail("penguin_a_tail", body, 0.155, 0.195, 0.26, 0.115, 0.052, M["dark"])
    webbed_foot("penguin_a_foot_L", -0.145, 0.045, 0.19, 0.0, 1.0, M["feet"], M["claw"])
    webbed_foot("penguin_a_foot_R", 0.150, 0.060, -0.23, 0.0, 1.0, M["feet"], M["claw"])

    # crimson scarf: ribbed loop, knot, two fringed tails -------------------------------------
    B.set_collection("06_Scarf")
    zs = 0.986
    rx_n, ry_n, ox_n, oy_n = body.params(zs)
    loop = []
    for i in range(18):
        a = TAU * i / 18
        bulge = 1.0 + 0.05 * math.sin(a * 5 + 0.7)
        loop.append((ox_n + math.cos(a) * (rx_n + 0.048) * bulge, oy_n + 0.012 + math.sin(a) * (ry_n + 0.050) * bulge, zs + 0.022 * math.sin(a * 2 + 0.4)))
    B.tube("penguin_a_scarf_loop", loop, 0.050, 9, M["scarf"], smooth=True, closed=True)
    # second wrap below
    loop2 = []
    for i in range(16):
        a = TAU * i / 16
        loop2.append((ox_n + math.cos(a) * (rx_n + 0.055), oy_n + 0.016 + math.sin(a) * (ry_n + 0.058), zs - 0.052 + 0.018 * math.sin(a * 3)))
    B.tube("penguin_a_scarf_loop_second", loop2, 0.038, 8, M["scarf_dark"], smooth=True, closed=True)
    knot = Vector((-0.070, 0.196, 0.935))
    B.sphere_uv("penguin_a_scarf_knot", tuple(knot), (0.075, 0.058, 0.070), M["scarf"], segments=14, rings=8)
    L.circle_tube("penguin_a_scarf_knot_band", knot + Vector((0, 0.004, 0)), (0.82, -0.57, 0), (0, 0, 1), 0.070, 0.016, M["scarf_gold"], segments=18, sides=6)

    def tail1(u, v):
        x = -0.075 + (u - 0.5) * 0.150 - 0.035 * v + 0.020 * math.sin(v * 5.0 + u * 1.5)
        y = 0.212 + 0.060 * v + 0.070 * v * (0.5 + 0.22 * (u - 0.5)) + 0.018 * math.sin(v * 9.0 + u * 2.2)
        z = 0.925 - 0.390 * v
        return (x, y, z)
    sheet_solid("penguin_a_scarf_tail_long", tail1, M["scarf"], rows=7, cols=4, thick=0.024)
    def tail2(u, v):
        x = 0.020 + (u - 0.5) * 0.135 + 0.060 * v + 0.020 * math.sin(v * 5.0 + u * 1.5 + 1.0)
        y = 0.226 + 0.040 * v + 0.045 * v * (0.5 + 0.2 * (u - 0.5)) + 0.014 * math.sin(v * 8.0 + u * 2.0 + 0.8)
        z = 0.920 - 0.305 * v
        return (x, y, z)
    sheet_solid("penguin_a_scarf_tail_short", tail2, M["scarf"], rows=6, cols=4, thick=0.024)
    # gold woven stripe bands across the scarf tails
    for ti, (fn, length, rows_v) in enumerate(((tail1, 0.39, 0.065), (tail2, 0.305, 0.075))):
        for bi, v in enumerate((0.72, 0.82)):
            pts = []
            for i in range(3):
                u = i / 2
                p = Vector(fn(u, v))
                pts.append((p.x, p.y + 0.016, p.z))
            B.tube(f"penguin_a_scarf_stripe_{ti}_{bi}", pts, 0.0105, 5, M["scarf_gold"], smooth=True)
    # fringe tassels at both scarf tails
    for ti, fn in enumerate((tail1, tail2)):
        for k in range(6):
            u = k / 5
            p = Vector(fn(u, 1.0))
            B.tube(f"penguin_a_scarf_fringe_{ti}_{k}", [tuple(p), (p.x + 0.010 * (u - 0.5), p.y + 0.012, p.z - 0.048 - 0.012 * (k % 2))],
                   [0.011, 0.006], 5, M["scarf_dark"], smooth=True)

    views = [{"name": "hero", "pos": (2.05, 3.30, 1.42), "target": (0.02, 0.08, 0.680), "lens": 58, "samples": 40}]
    L.finish(NAME, views, metadata={"family": "ice-creatures", "variant": "A alert standing emperor-type with scarf", "height_m": 1.34},
             ground_color=(0.34, 0.45, 0.60), sun_color=(1.0, 0.87, 0.76), sun_energy=3.2, sky=(0.28, 0.43, 0.70), exposure=0.05, ground_z=-0.015)


# ===========================================================================
# PENGUIN B - waddling crested rockhopper-type waving one flipper
# ===========================================================================
def build_b():
    NAME = "Phase3_IcePenguinB"
    L.init(NAME, seed=4211, samples=36)
    M = penguin_materials("rockhopper")
    prof = [
        (0.060, 0.125, 0.115, -0.010, 0.000), (0.100, 0.225, 0.195, -0.008, 0.000), (0.185, 0.292, 0.255, -0.002, 0.004),
        (0.295, 0.325, 0.286, 0.006, 0.008), (0.420, 0.322, 0.285, 0.015, 0.010), (0.540, 0.298, 0.268, 0.024, 0.010),
        (0.655, 0.260, 0.236, 0.034, 0.010), (0.755, 0.212, 0.202, 0.046, 0.010), (0.840, 0.165, 0.168, 0.060, 0.008),
        (0.900, 0.140, 0.150, 0.076, 0.012), (0.940, 0.146, 0.156, 0.090, 0.024), (0.995, 0.172, 0.178, 0.104, 0.034),
        (1.045, 0.170, 0.176, 0.110, 0.036), (1.090, 0.132, 0.142, 0.110, 0.034), (1.120, 0.078, 0.086, 0.108, 0.030),
        (1.140, 0.032, 0.036, 0.106, 0.027)]
    body = Body(prof)
    B.set_collection("01_Body")
    body.mesh("penguin_b_body", M["dark"], segs=26, nlev=22)
    half = [0.42, 0.78, 1.02, 1.12, 1.10, 1.00, 0.88, 0.76, 0.62, 0.42]
    belly_patch("penguin_b_belly", body, 0.086, 0.890, half, M["belly"], levels=13, cols=15, off=0.014)
    half_sh = [0.38, 0.62, 0.80, 0.88, 0.86, 0.78, 0.66, 0.52, 0.38, 0.20]
    belly_patch("penguin_b_belly_shade", body, 0.080, 0.275, half_sh, M["belly_shade"], levels=5, cols=11, off=0.017)

    B.set_collection("02_Plumage_Panels")
    plumage_rows("penguin_b_plume", body, [0.195, 0.290, 0.385, 0.480, 0.575, 0.665, 0.745, 0.815],
                 10, 0.170, 0.118, [M["mid"], M["dark"], M["light"], M["mid"], M["dark"]], half, 0.09, 0.88, off=0.022, thick=0.024, seed=4220, arc_pad=0.06)

    # crested rockhopper head: swept-back golden crown feathers and yellow brow sprays
    B.set_collection("03_Crest")
    hx, hy = 0.106, 0.035
    for k, (xoff, ang_up, ln, mat) in enumerate([(-0.075, 0.85, 0.16, M["accent"]), (-0.040, 0.76, 0.22, M["accent2"]), (0.0, 0.70, 0.26, M["accent2"]),
                                                (0.040, 0.74, 0.22, M["accent2"]), (0.075, 0.84, 0.16, M["accent"])]):
        base = Vector((hx + xoff, hy - 0.020, 1.100 - 0.020 * abs(xoff) / 0.07))
        pts = [base, base + Vector((xoff * 0.25, -ln * 0.38, ln * 0.52)), base + Vector((xoff * 0.50, -ln * 0.72, ln * 0.62 - ang_up * 0.02)),
               base + Vector((xoff * 0.75, -ln * 0.96, ln * 0.50))]
        curved_tube(f"penguin_b_crest_{k}", pts, [0.048, 0.052, 0.036, 0.004], [0.020, 0.022, 0.015, 0.003], mat, sides=8,
                    up_ref=(0.0, 1.0, 0.2))
    for s, sgn in (("L", -1), ("R", 1)):
        for k in range(4):
            th = PI / 2 + sgn * (0.58 + 0.13 * k)
            z = 1.052 + 0.020 * k
            p = body.point(th, z, 0.026)
            feather_plate(f"penguin_b_brow_plume_{s}_{k}", p, body.normal(th, z, 0.05), (-0.35 * sgn, -0.45, 0.92 - 0.1 * k), 0.125 + 0.02 * k, 0.060, 0.023,
                          M["accent2"] if k < 2 else M["accent"])
        # white cheek flash just behind the eye
        th2 = PI / 2 + sgn * 1.08
        p2 = body.point(th2, 1.030, 0.020)
        feather_plate(f"penguin_b_cheek_{s}", p2, body.normal(th2, 1.030, 0.0), (0.0, -0.2, -1.0), 0.095, 0.060, 0.018, M["belly"])

    B.set_collection("04_Face")
    add_eyes("penguin_b", body, 1.040, 0.66, M["iris_b"], M, r=1.02)
    for s, sgn in (("L", -1), ("R", 1)):
        c0 = body.point(PI / 2 + sgn * 0.80, 1.086, 0.032)
        c1 = body.point(PI / 2 + sgn * 0.34, 1.094, 0.024)
        B.tube(f"penguin_b_brow_{s}", [c0, (c0 + c1) * 0.5 + Vector((0, 0.012, 0.012)), c1], [0.023, 0.028, 0.016], 7, M["accent"] if sgn < 0 else M["dark"], smooth=True)
    add_beak("penguin_b", (0.108, 0.205, 0.998), 0.210, 0.060, M, width=1.08, gape=0.040, hook=0.022)
    # rosy gape patch at the corner of the beak
    B.sphere_uv("penguin_b_gape_patch", tuple(body.point(PI / 2, 1.000, 0.008)), (0.042, 0.024, 0.030), M["beak_up"], segments=12, rings=7)

    B.set_collection("05_Flippers")
    # waving right flipper raised high with a cheerful curve
    flipper("penguin_b_flipper_R", (0.325, 0.012, 0.735), (0.66, 0.045, 1.03), (0.17, 0.02, 0.14), (0.0, 1.0, 0.28), 0.126, 0.036, M["dark"])
    flipper("penguin_b_flipper_R_edge", (0.57, 0.05, 0.935), (0.675, 0.048, 1.045), (0.03, 0.0, 0.02), (0.0, 1.0, 0.28), 0.066, 0.015, M["light"], n=6)
    # left flipper counterbalancing outward/down
    flipper("penguin_b_flipper_L", (-0.262, 0.002, 0.735), (-0.492, 0.010, 0.305), (-0.12, 0.035, -0.03), (0.0, 1.0, 0.10), 0.126, 0.036, M["dark"])
    flipper("penguin_b_flipper_L_edge", (-0.455, 0.028, 0.435), (-0.505, 0.012, 0.295), (-0.02, 0.01, -0.01), (0.0, 1.0, 0.10), 0.072, 0.015, M["light"], n=6)

    B.set_collection("06_Tail_Feet")
    add_tail("penguin_b_tail", body, 0.160, 0.200, 0.25, 0.120, 0.055, M["dark"])
    # waddling feet: right forward and angled inward, left trailing and turned out, slightly lifted at heel
    webbed_foot("penguin_b_foot_R", 0.185, 0.165, -0.38, 0.012, 0.98, M["feet"], M["claw"])
    webbed_foot("penguin_b_foot_L", -0.205, -0.050, 0.55, 0.004, 0.96, M["feet"], M["claw"])

    views = [{"name": "hero", "pos": (2.20, 3.28, 1.42), "target": (0.05, 0.07, 0.660), "lens": 57, "samples": 40}]
    L.finish(NAME, views, metadata={"family": "ice-creatures", "variant": "B waddling crested rockhopper-type, waving flipper", "height_m": 1.28},
             ground_color=(0.34, 0.45, 0.60), sun_color=(1.0, 0.87, 0.76), sun_energy=3.2, sky=(0.28, 0.43, 0.70), exposure=0.05, ground_z=-0.015)


# ===========================================================================
# PENGUIN C - bowing crested fisher with ice spear-staff and a fish
# ===========================================================================
def build_c():
    NAME = "Phase3_IcePenguinC"
    L.init(NAME, seed=4311, samples=36)
    M = penguin_materials("banded")
    prof = [
        (0.060, 0.135, 0.120, -0.010, 0.000), (0.110, 0.238, 0.205, -0.006, 0.000), (0.205, 0.300, 0.268, 0.000, 0.004),
        (0.330, 0.326, 0.292, 0.000, 0.006), (0.450, 0.315, 0.292, 0.000, 0.012), (0.560, 0.288, 0.278, 0.000, 0.022),
        (0.650, 0.255, 0.252, 0.000, 0.040), (0.730, 0.218, 0.222, 0.000, 0.072), (0.790, 0.180, 0.188, 0.000, 0.118),
        (0.840, 0.152, 0.160, 0.004, 0.172), (0.887, 0.150, 0.160, 0.008, 0.224), (0.940, 0.170, 0.180, 0.010, 0.266),
        (0.990, 0.172, 0.182, 0.010, 0.290), (1.030, 0.142, 0.154, 0.008, 0.300), (1.065, 0.090, 0.100, 0.004, 0.304),
        (1.090, 0.036, 0.042, 0.000, 0.304)]
    body = Body(prof)
    B.set_collection("01_Body")
    body.mesh("penguin_c_body", M["dark"], segs=20, nlev=15)
    half = [0.42, 0.76, 0.98, 1.08, 1.08, 1.02, 0.92, 0.80, 0.68, 0.48]
    belly_patch("penguin_c_belly", body, 0.090, 0.800, half, M["belly"], levels=13, cols=15, off=0.014)
    half_sh = [0.38, 0.62, 0.80, 0.86, 0.84, 0.78, 0.66, 0.52, 0.36, 0.18]
    belly_patch("penguin_c_belly_shade", body, 0.085, 0.27, half_sh, M["belly_shade"], levels=5, cols=11, off=0.017)

    B.set_collection("02_Plumage_Panels")
    plumage_rows("penguin_c_plume", body, [0.195, 0.290, 0.385, 0.480, 0.570, 0.650, 0.720], 8, 0.165, 0.125,
                 [M["mid"], M["dark"], M["light"], M["dark"]], half, 0.09, 0.78, off=0.022, thick=0.024, seed=4320, arc_pad=0.06)
    # two dark horseshoe breast bands (Magellanic / banded-penguin markings) wrapping the white chest
    for bi, (zb, halfb, rad) in enumerate(((0.600, 0.98, 0.030), (0.690, 0.90, 0.026))):
        pts = []
        for i in range(13):
            u = i / 12 * 2 - 1
            th = PI / 2 + u * halfb
            p = body.point(th, zb + 0.055 * (u * u) - 0.025 * abs(u), 0.024)
            pts.append(tuple(p))
        B.tube(f"penguin_c_breast_band_{bi}", pts, rad, 6, M["dark"], smooth=True)

    # swept-back black crest tufts with golden tips
    B.set_collection("03_Crest")
    for k, xoff in enumerate((-0.062, -0.028, 0.008, 0.044, 0.074)):
        base = Vector((0.006 + xoff, 0.286 - 0.035 * (1 - abs(xoff) / 0.075), 1.062 - 0.022 * abs(xoff) / 0.075))
        pts = [base, base + Vector((xoff * 0.22, -0.060, 0.060)), base + Vector((xoff * 0.45, -0.140, 0.075 - 0.025 * (k % 2))),
               base + Vector((xoff * 0.70, -0.215, 0.040 - 0.035 * (k % 2)))]
        curved_tube(f"penguin_c_crest_{k}", pts, [0.050, 0.054, 0.038, 0.005], [0.023, 0.023, 0.016, 0.003], M["dark"] if k not in (1, 3) else M["mid"], sides=8, up_ref=(0.0, 1.0, 0.15))
        # golden tip feather layered on top
        tip = Vector(pts[2]).lerp(Vector(pts[3]), 0.45)
        feather_plate(f"penguin_c_crest_gold_{k}", tip + Vector((0, -0.018, 0.024)), (0.0, -0.35, 0.94), (xoff * 1.8, -0.95, 0.22), 0.088, 0.034, 0.014, M["accent2"] if k % 2 else M["accent"])
    for s, sgn in (("L", -1), ("R", 1)):
        for k in range(2):
            th = PI / 2 + sgn * (0.70 + 0.16 * k)
            z = 1.015 + 0.018 * k
            p = body.point(th, z, 0.024)
            feather_plate(f"penguin_c_brow_{s}_{k}", p, body.normal(th, z, 0.05), (-0.3 * sgn, -0.45, 0.9), 0.105, 0.054, 0.020, M["dark"])
        # white auricular stripe curling behind the eye
        for k in range(3):
            th = PI / 2 + sgn * (0.95 + 0.14 * k)
            z = 1.012 - 0.018 * k
            p = body.point(th, z, 0.024)
            feather_plate(f"penguin_c_ear_stripe_{s}_{k}", p, body.normal(th, z, 0.0), (0.0, -0.35, -1.0), 0.090, 0.042, 0.018, M["belly"])

    B.set_collection("04_Face")
    add_eyes("penguin_c", body, 1.004, 0.68, M["iris_c"], M, r=1.05)
    for s, sgn in (("L", -1), ("R", 1)):
        c0 = body.point(PI / 2 + sgn * 0.83, 1.050, 0.032)
        c1 = body.point(PI / 2 + sgn * 0.36, 1.058, 0.022)
        B.tube(f"penguin_c_brow_{s}", [c0, (c0 + c1) * 0.5 + Vector((0, 0.012, 0.012)), c1], [0.023, 0.027, 0.016], 7, M["dark"], smooth=True)
    add_beak("penguin_c", (0.010, 0.464, 0.962), 0.285, 0.090, M, width=1.04, gape=0.008, hook=0.034)
    # dark dorsal stripe along the top of the beak
    B.tube("penguin_c_beak_ridge", [(0.010, 0.475, 1.014), (0.010, 0.565, 1.012), (0.010, 0.655, 0.988), (0.010, 0.725, 0.935)],
           [0.012, 0.012, 0.010, 0.005], 6, M["beak_dark"], smooth=True)

    # tail, sitting feet ----------------------------------------------------------------------
    B.set_collection("05_Tail_Feet")
    add_tail("penguin_c_tail", body, 0.165, 0.200, 0.25, 0.125, 0.060, M["dark"])
    webbed_foot("penguin_c_foot_L", -0.165, 0.365, 0.38, 0.012, 0.94, M["feet"], M["claw"])
    webbed_foot("penguin_c_foot_R", 0.175, 0.390, -0.34, 0.012, 0.94, M["feet"], M["claw"])

    # fishing flippers gripping staff and cradling the catch
    B.set_collection("06_Flippers_Props")
    flipper("penguin_c_flipper_R", (0.262, 0.150, 0.655), (0.440, 0.425, 0.920), (0.060, 0.115, 0.055), (0.15, 0.45, 0.85), 0.120, 0.034, M["dark"])
    flipper("penguin_c_flipper_R_tip", (0.388, 0.335, 0.838), (0.452, 0.438, 0.935), (0.016, 0.02, 0.01), (0.15, 0.45, 0.85), 0.070, 0.016, M["light"], n=6)
    flipper("penguin_c_flipper_L", (-0.262, 0.120, 0.630), (-0.150, 0.468, 0.535), (-0.060, 0.10, 0.02), (0.15, 0.80, 0.55), 0.116, 0.034, M["dark"])
    flipper("penguin_c_flipper_L_tip", (-0.205, 0.328, 0.572), (-0.140, 0.482, 0.525), (-0.01, 0.02, 0.01), (0.15, 0.80, 0.55), 0.066, 0.016, M["light"], n=6)

    # ice spear-staff: driftwood shaft, bronze ferrules, carved ice rings, glowing crystal spearhead
    sx0, sy0, sz0 = 0.545, 0.445, 0.040
    sx1, sy1, sz1 = 0.360, 0.425, 1.500
    def staff_pt(t):
        return Vector((sx0 + (sx1 - sx0) * t, sy0 + (sy1 - sy0) * t + 0.012 * math.sin(t * PI), sz0 + (sz1 - sz0) * t))
    shaft = [staff_pt(0.0), staff_pt(0.20), staff_pt(0.42), staff_pt(0.62), staff_pt(0.84), staff_pt(1.0)]
    B.tube("penguin_c_staff_shaft", shaft, [0.036, 0.040, 0.041, 0.038, 0.034, 0.030], 10, M["wood"], smooth=True, twist=0.04)
    for i, t in enumerate((0.13, 0.50, 0.60, 0.88, 0.985)):
        p = staff_pt(t)
        d = (staff_pt(min(1.0, t + 0.03)) - staff_pt(max(0.0, t - 0.03))).normalized()
        # ferrule bands: short beveled tubes wrapping the shaft
        B.tube(f"penguin_c_staff_ferrule_{i}", [p - d * 0.030, p - d * 0.022, p + d * 0.022, p + d * 0.030],
               [0.036, 0.048, 0.048, 0.036], 10, M["brass"] if i in (1, 2, 4) else M["ice_mid"], smooth=False)
    # carved ice collar + hanging cord with fish
    top = staff_pt(1.0)
    B.lathe("penguin_c_staff_ice_collar", [(0.040, 0.0), (0.090, 0.035), (0.075, 0.090), (0.050, 0.125), (0.060, 0.155)], 8, M["ice"], center=(top.x, top.y, top.z - 0.015), smooth=False)
    B.crystal("penguin_c_staff_spearhead", (top.x, top.y, top.z + 0.12), (-0.035, -0.02, 1.0), 0.380, 0.085, 6, M["ice"], seed=4340, bend=(-0.02, 0.01, 0), twist=0.35, rough=0.2)
    B.crystal("penguin_c_staff_spear_glow", (top.x - 0.004, top.y - 0.002, top.z + 0.18), (-0.03, -0.015, 1.0), 0.245, 0.052, 6, M["ice_glow"], seed=4341, twist=0.4, rough=0.2)
    for k in range(2):
        side = -1 if k == 0 else 1
        B.crystal(f"penguin_c_staff_barb_{k}", (top.x + side * 0.070, top.y, top.z + 0.135), (side * 0.80, 0.05, 0.60), 0.150, 0.040, 5, M["ice_mid"], seed=4343 + k, twist=0.3, rough=0.22)
    B.crystal("penguin_c_staff_butt_spike", (sx0, sy0, sz0 + 0.055), (0.05, 0.0, -1.0), 0.060, 0.045, 6, M["ice_mid"], seed=4346, twist=0.25, rough=0.2)
    # braided grip wrap at the holding point
    for i in range(4):
        t = 0.53 + i * 0.030
        p = staff_pt(t)
        d = (staff_pt(t + 0.02) - staff_pt(t - 0.02)).normalized()
        B.tube(f"penguin_c_staff_grip_wrap_{i}", [p - d * 0.016, p + d * 0.016], 0.043, 8, M["scarf"] if i % 2 else M["scarf_dark"], smooth=True)

    # catch of the day: a glossy silver-teal fish cradled across the lap in the left flipper
    L.fish("penguin_c_fish", (-0.145, 0.505, 0.485), 0.445, 0.42, 0.22, 0.34, M["fish_silver"], M["fish_fin"], M["fish_belly"], M["eye_black"])
    # small fishing line from the staff collar down to the fish
    line = [(top.x - 0.020, top.y - 0.010, top.z + 0.035), (0.300, 0.490, 1.330), (0.190, 0.520, 1.000), (0.060, 0.535, 0.740), (0.015, 0.530, 0.545)]
    B.tube("penguin_c_fishing_line", line, 0.010, 5, M["cord"], smooth=True)
    B.sphere_uv("penguin_c_line_float", (0.063, 0.538, 0.735), (0.030, 0.030, 0.042), M["scarf"], segments=10, rings=6)
    L.circle_tube("penguin_c_line_float_band", (0.063, 0.538, 0.735), (1, 0, 0), (0, 1, 0), 0.031, 0.009, M["belly"], segments=12, sides=5)
    # snow dusting / ice patch under the seated bird
    B.lathe("penguin_c_sit_snow", [(0.43, 0.0), (0.46, 0.028), (0.38, 0.060), (0.24, 0.068), (0.0, 0.060)], 12, M["belly_shade"], center=(0.0, 0.12, 0.0), smooth=True, radial_fn=lambda a, j, z: 1 + 0.08 * math.sin(a * 3 + 0.7))

    views = [{"name": "hero", "pos": (2.70, 4.00, 1.62), "target": (0.06, 0.16, 0.940), "lens": 50, "samples": 40}]
    L.finish(NAME, views, metadata={"family": "ice-creatures", "variant": "C bowing crested fisher with ice spear-staff and fish", "height_m": 1.09, "staff_top_m": 1.89},
             ground_color=(0.34, 0.45, 0.60), sun_color=(1.0, 0.87, 0.76), sun_energy=3.2, sky=(0.28, 0.43, 0.70), exposure=0.05, ground_z=-0.015)


BUILDERS = {"A": build_a, "B": build_b, "C": build_c}
if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        if ONLY and key != ONLY:
            continue
        print("=== BUILDING PENGUIN", key, "===", flush=True)
        fn()
