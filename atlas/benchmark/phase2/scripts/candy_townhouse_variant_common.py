"""Shared construction helpers for the four ATLAS Phase 2 Candy townhouse variants.

Nothing here edits atlas_bench.py: it only imports and composes its public
mesh / material / export helpers.  Local coordinates for window assemblies are
U (horizontal), V (up), N (out of wall).
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import bpy
from mathutils import Vector, Matrix
import atlas_bench as B

PI, TAU = math.pi, math.tau
TEXFOLDER = "phase2_candy_variants"
FONT = r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf"
FONT_IT = r"F:\jayhooncse\atlas\assets\fonts\Georgia-Italic.ttf"


def pbr(name, stem, rough=0.7, normal_strength=1.0, uv_tile=1.0):
    return B.pbr(name, TEXFOLDER, stem, rough=rough, normal_strength=normal_strength, uv_tile=uv_tile)


def flat(name, color, rough=0.6, metal=0.0, emit_color=None, emit_strength=0.0,
         alpha=1.0, double_sided=False, coat=0.0):
    return B.flat(name, color, rough=rough, metal=metal, emit_color=emit_color,
                  emit_strength=emit_strength, alpha=alpha, double_sided=double_sided, coat=coat)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# Object grouping / transforms for crooked or cantilevered storeys
# ---------------------------------------------------------------------------
def snapshot():
    return {o.name for o in bpy.data.objects}


def transform_group(before, M):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in before:
            o.data.transform(M)
            o.data.update()


def pivot_rot(pivot, rot_xyz):
    p = Vector(pivot)
    return Matrix.Translation(p) @ Matrix.Rotation(rot_xyz[2], 4, "Z") @ Matrix.Rotation(rot_xyz[1], 4, "Y") @ Matrix.Rotation(rot_xyz[0], 4, "X") @ Matrix.Translation(-p)


# ---------------------------------------------------------------------------
# Walls with real punched openings
# ---------------------------------------------------------------------------
def wall_x(name, x0, x1, yc, thick, z0, z1, openings, mat, bevel=0.028):
    """Wall in the XZ plane at y=yc; openings are (x_lo,x_hi,z_lo,z_hi)."""
    cur = x0
    for i, (a, b, c, d) in enumerate(sorted(openings)):
        if a > cur + 1e-4:
            B.box(f"{name}_pier{i}", ((cur + a) / 2, yc, (z0 + z1) / 2), (a - cur, thick, z1 - z0), mat, bevel=bevel)
        if c > z0 + 1e-4:
            B.box(f"{name}_apron{i}", ((a + b) / 2, yc, (z0 + c) / 2), (b - a, thick, c - z0), mat, bevel=bevel)
        if d < z1 - 1e-4:
            B.box(f"{name}_head{i}", ((a + b) / 2, yc, (d + z1) / 2), (b - a, thick, z1 - d), mat, bevel=bevel)
        cur = b
    if cur < x1 - 1e-4:
        B.box(f"{name}_pier_end", ((cur + x1) / 2, yc, (z0 + z1) / 2), (x1 - cur, thick, z1 - z0), mat, bevel=bevel)


def wall_y(name, xc, thick, y0, y1, z0, z1, openings, mat, bevel=0.028):
    """Wall in the YZ plane at x=xc; openings are (y_lo,y_hi,z_lo,z_hi)."""
    cur = y0
    for i, (a, b, c, d) in enumerate(sorted(openings)):
        if a > cur + 1e-4:
            B.box(f"{name}_pier{i}", (xc, (cur + a) / 2, (z0 + z1) / 2), (thick, a - cur, z1 - z0), mat, bevel=bevel)
        if c > z0 + 1e-4:
            B.box(f"{name}_apron{i}", (xc, (a + b) / 2, (z0 + c) / 2), (thick, b - a, c - z0), mat, bevel=bevel)
        if d < z1 - 1e-4:
            B.box(f"{name}_head{i}", (xc, (a + b) / 2, (d + z1) / 2), (thick, b - a, z1 - d), mat, bevel=bevel)
        cur = b
    if cur < y1 - 1e-4:
        B.box(f"{name}_pier_end", (xc, (cur + y1) / 2, (z0 + z1) / 2), (thick, y1 - cur, z1 - z0), mat, bevel=bevel)


# ---------------------------------------------------------------------------
# Local-basis box and window assembly
# ---------------------------------------------------------------------------
def lbox(name, O, U, V, N, center, size, mat, bevel=0.0, smooth=False):
    O, U, V, N = Vector(O), Vector(U), Vector(V), Vector(N)
    cu, cv, cn = center
    su, sv, sn = size
    verts = []
    for b_n in (-0.5, 0.5):
        for b_v in (-0.5, 0.5):
            for b_u in (-0.5, 0.5):
                verts.append(tuple(O + U * (cu + b_u * su) + V * (cv + b_v * sv) + N * (cn + b_n * sn)))
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, bevel=bevel)


def arch_curve(w, h, arch, n=10):
    """Return (spring, [(u,z)...]) from right spring over the apex to left spring."""
    if arch == "round":
        spring = h - w / 2
        pts = [(math.cos(a) * w / 2, spring + math.sin(a) * w / 2) for a in [PI * k / (n * 2) for k in range(n * 2 + 1)]]
    elif arch == "pointed":
        spring = h - 0.8660254 * w
        rise = h - spring
        # right half: circle centre (-w/2, spring), radius w, angle 0..60deg
        pts = []
        amax = math.acos((w / 2) / w)  # 60 deg
        for k in range(n + 1):
            a = amax * k / n
            pts.append((-w / 2 + math.cos(a) * w, spring + math.sin(a) * w))
        for k in range(1, n + 1):
            a = amax * (n - k) / n
            pts.append((w / 2 - math.cos(a) * w, spring + math.sin(a) * w))
    else:
        spring = h
        pts = []
    return spring, pts


def opening_window(name, origin, U, V, N, w, h, thick, frame_mat, glass_mat,
                   mull_mat=None, wall_mat=None, arch=None, n_v=0, n_h=0,
                   frame_r=0.055, trim_mat=None, trim_r=0.035, sill_mat=None,
                   sill=True, sill_w=None, reveal=True, glass_n=0.06, glass_t=0.035,
                   jamb_frame=True, frame_n=0.055, panes_glass_dark=False, round_lamps=False):
    """Punched-opening window with recessed glass, arch spandrels, reveal liners,
    frame, mullions, optional outer piped surround and projecting sill."""
    O, U, V, N = Vector(origin), Vector(U), Vector(V), Vector(N)
    mull_mat = mull_mat or frame_mat
    sill_mat = sill_mat or frame_mat

    def P(u, v, n=0.0):
        return O + U * u + V * v + N * n

    spring, arc = arch_curve(w, h, arch, n=10)
    # glass outline
    if arch:
        outline = [(-w / 2, 0.0), (w / 2, 0.0)] + arc
    else:
        outline = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2, h), (-w / 2, h)]
    # glass sheet (slightly behind the front wall face)
    gpts = [(u, v) for u, v in outline]
    # extrude_poly face winding / orientation is immaterial for opaque glass; transparent is double sided
    B.extrude_poly(name + "_glass", gpts, glass_t, glass_mat, origin=O + N * glass_n, U=U, V=V, N=N, bevel=0.0)
    # spandrel fill above the arch corners so the punched opening reads as arched
    if arch and wall_mat is not None:
        arc_pts = []
        # arc currently right->left; build a dense right-half list apex->right
        for k in range(9):
            u = (w / 2) * k / 8
            if arch == "pointed":
                z = spring + math.sqrt(max(0.0, w * w - (u + w / 2) ** 2))
            else:
                z = spring + math.sqrt(max(0.0, (w / 2) ** 2 - u * u))
            arc_pts.append((u, z))
        right = [(w / 2, h)] + arc_pts
        left = [(-u, z) for u, z in right][::-1]
        B.extrude_poly(name + "_spandrel_r", right, thick, wall_mat, origin=O, U=U, V=V, N=N, bevel=0.0)
        B.extrude_poly(name + "_spandrel_l", left, thick, wall_mat, origin=O, U=U, V=V, N=N, bevel=0.0)
    if reveal:
        for s in (-1, 1):
            lbox(f"{name}_reveal_s{s}", O, U, V, N, (s * (w / 2 - 0.03), h / 2, 0.0), (0.06, h, thick * 0.9), frame_mat, bevel=0.0)
        lbox(name + "_reveal_b", O, U, V, N, (0.0, 0.03, 0.0), (w, 0.06, thick * 0.9), frame_mat, bevel=0.0)
        if not arch:
            lbox(name + "_reveal_t", O, U, V, N, (0.0, h - 0.03, 0.0), (w, 0.06, thick * 0.9), frame_mat, bevel=0.0)
    # jamb frames and arch tube
    fr = frame_r * 2.0
    if jamb_frame:
        for s in (-1, 1):
            lbox(f"{name}_jamb{s}", O, U, V, N, (s * w / 2, spring / 2, frame_n), (fr, spring + fr, fr), frame_mat, bevel=0.0)
    if arch:
        pts = [tuple(P(u, v, frame_n)) for u, v in arc]
        pts = [tuple(P(-w / 2, spring * 0.55, frame_n))] + pts + [tuple(P(w / 2, spring * 0.55, frame_n))]
        B.tube(name + "_frame_arch", pts, frame_r, 6, frame_mat, smooth=True)
        # keystone accent
        B.sphere_uv(name + "_keystone", tuple(P(0.0, h + 0.005, frame_n + 0.02)), (frame_r * 1.55, frame_r * 1.2, frame_r * 1.55), mull_mat, segments=10, rings=6)
    else:
        lbox(name + "_top_frame", O, U, V, N, (0.0, h, frame_n), (w + fr, fr, fr), frame_mat, bevel=0.0)
        lbox(name + "_sill_frame", O, U, V, N, (0.0, 0.0, frame_n), (w + fr, fr, fr), frame_mat, bevel=0.0)

    def arch_z(u):
        if arch == "round":
            return spring + math.sqrt(max(0.0, (w / 2) ** 2 - u * u))
        if arch == "pointed":
            return spring + math.sqrt(max(0.0, w * w - (abs(u) + w / 2) ** 2))
        return h

    # vertical mullions
    if n_v > 0:
        for i in range(n_v):
            u = -w / 2 + w * (i + 1) / (n_v + 1)
            top = arch_z(u) - 0.035 if arch else h - 0.035
            lbox(f"{name}_mull_v{i}", O, U, V, N, (u, top / 2 + 0.02, frame_n + 0.03), (0.052, top, 0.075), mull_mat, bevel=0.0)
    # horizontal transoms
    for j in range(n_h):
        v = (spring if arch else h) * (j + 1) / (n_h + 1) if not arch else spring * (j + 1) / (n_h + 1)
        if j == n_h - 1 and arch:
            v = spring
        span = w - 0.06
        lbox(f"{name}_mull_h{j}", O, U, V, N, (0.0, v, frame_n + 0.026), (span, 0.05, 0.07), mull_mat, bevel=0.0)
    # outer piped surround following the opening
    if trim_mat is not None:
        d = frame_r * 1.45 + trim_r * 0.4
        loop = [(-w / 2 - d, 0.0)]
        if arch:
            loop += [(-w / 2 - d, spring)]
            for u, v in arc:
                uu = u * (1.0 + (2 * d) / w)
                loop.append((uu, v + d * 0.30 if abs(u) < 1e-5 else v))
            loop += [(w / 2 + d, spring), (w / 2 + d, 0.0)]
        else:
            loop += [(-w / 2 - d, h + d), (w / 2 + d, h + d), (w / 2 + d, 0.0)]
        pts = [tuple(P(u, v, 0.085)) for u, v in loop]
        B.tube(name + "_outer_trim", pts, trim_r, 6, trim_mat, smooth=True)
    if sill:
        sw = sill_w if sill_w else w + 0.42
        lbox(name + "_sill", O, U, V, N, (0.0, -0.085, 0.10), (sw, 0.17, thick + 0.34), sill_mat, bevel=0.035)
    return spring


# ---------------------------------------------------------------------------
# Swept piping, rosettes and candy flowers
# ---------------------------------------------------------------------------
def rosette(name, center, r, mat_petal, mat_centre, petals=6, axis="N", normal=(0, 1, 0), depth=0.045):
    """A piped rosette made from six flattened lobes plus a bead centre, lying on
    a plane perpendicular to `normal`."""
    c = Vector(center)
    n = Vector(normal).normalized()
    ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(ref).normalized()
    v = n.cross(u).normalized()
    for k in range(petals):
        a = TAU * k / petals
        p = c + (u * math.cos(a) + v * math.sin(a)) * r * 0.55
        B.ico_blob(f"{name}_p{k}", tuple(p), (r * 0.42, r * 0.42, r * 0.42), 700 + k, mat_petal, subdiv=1, amount=0.10, smooth=True, freq=1.0)
    B.sphere_uv(name + "_c", tuple(c + n * r * 0.10), (r * 0.36, r * 0.36, r * 0.36), mat_centre, segments=12, rings=7)


def gumdrop(name, pos, r, mat, tall=1.12):
    x, y, z = pos
    B.lathe(name, [(0.0, 0.0), (r * 0.80, 0.0), (r * 1.0, r * 0.36), (r * 0.92, r * 0.85), (r * 0.60, r * 1.38), (0.0, r * 1.72 * tall)], 9, mat, center=(x, y, z), smooth=True)


def flower_box(name, xc, y, z, width, depth, box_mat, gum_mats, leaf_mat, n=7, bracket_mat=None, front=True):
    """Planter hung below a sill, filled with alternating gumdrops and leaves."""
    yc = y
    lbox(name + "_planter", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (xc, z, yc), (width, 0.22, depth), box_mat, bevel=0.045)
    lbox(name + "_soil", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (xc, z + 0.115, yc), (width - 0.10, 0.035, depth - 0.07), leaf_mat)
    lbox(name + "_lip", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), (xc, z + 0.06, yc + depth * 0.50), (width + 0.07, 0.075, 0.07), box_mat if bracket_mat is None else bracket_mat, bevel=0.025)
    for s in (-1, 1):
        xb = xc + s * width * 0.34
        B.tube(f"{name}_brk{s}", [(xb, y - depth * 0.5 - 0.01, z - 0.30), (xb, y - depth * 0.15, z - 0.34), (xb, y + depth * 0.15, z - 0.24), (xb, y + depth * 0.42, z - 0.13)], [0.035, 0.032, 0.030, 0.028], 6, bracket_mat or box_mat, smooth=True)
    for k in range(n):
        t = (k + 0.5) / n
        gx = xc - width * 0.43 + width * 0.86 * t
        gy = yc + 0.035 * math.sin(k * 2.3)
        m = gum_mats[k % len(gum_mats)]
        rr = 0.075 + 0.02 * (k % 2)
        gumdrop(f"{name}_drop{k}", (gx, gy, z + 0.13), rr, m)
        ls = 1 if k % 2 == 0 else -1
        B.sphere_uv(f"{name}_leaf{k}", (gx + ls * 0.065, gy + 0.02 * ls, z + 0.20 + 0.02 * (k % 2)), (0.085, 0.045, 0.032), leaf_mat, segments=8, rings=5)


# ---------------------------------------------------------------------------
# Striped cloth awning with sagging belly, scalloped valance and scroll rods
# ---------------------------------------------------------------------------
def awning(name, x0, x1, y_att, y_front, z_att, z_front, n_stripes, mat_a, mat_b,
           trim_mat, rod_mat, sag=0.085, valance_drop=0.28, y_valance=None,
           ribs=True, scroll_xs=None, scroll_mat=None, scroll_top_z=None, wall_y=None, valance_depth=0.05,
           side_piping=True, valance=True):
    stripe_w = (x1 - x0) / n_stripes
    nv = 7
    for si in range(n_stripes):
        xa, xb = x0 + si * stripe_w, x0 + (si + 1) * stripe_w
        mat = mat_a if si % 2 == 0 else mat_b
        verts, faces = [], []
        for layer in (0, 1):
            for j in range(nv + 1):
                t = j / nv
                yy = y_att + (y_front - y_att) * t
                zz = z_att + (z_front - z_att) * t - sag * math.sin(PI * t)
                for i in range(3):
                    xx = xa + (xb - xa) * i / 2
                    z2 = zz - 0.022 * math.sin(PI * i / 2) * math.sin(PI * t) - (0.024 if layer else 0.0)
                    y2 = yy + (0.022 if layer else 0.0) * math.sin(PI * i / 2)
                    verts.append((xx, y2, z2))
        ln = (nv + 1) * 3
        for layer in (0, 1):
            off = layer * ln
            for j in range(nv):
                for i in range(2):
                    a = off + j * 3 + i
                    b, c, d = a + 1, a + 4, a + 3
                    faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
        for i in range(2):
            a, b = i, i + 1
            faces.append((a, b, b + ln, a + ln))
            a2, b2 = nv * 3 + i, nv * 3 + i + 1
            faces.append((a2 + 1, a2, a2 + ln, b2 + ln))
        for j in range(nv):
            a, b = j * 3, (j + 1) * 3
            faces.append((b, a, a + ln, b + ln))
            a2, b2 = j * 3 + 2, (j + 1) * 3 + 2
            faces.append((a2, b2, b2 + ln, a2 + ln))
        B.mesh_obj(f"{name}_stripe_{si}", verts, faces, mat, smooth=True)
        if valance:
            xc = (xa + xb) / 2
            r = stripe_w / 2
            pts = [(-r, 0.0)] + [(-math.cos(PI * k / 12) * r, -math.sin(PI * k / 12) * valance_drop) for k in range(13)] + [(r, 0.0)]
            B.extrude_poly(f"{name}_valance_{si}", pts, valance_depth, mat, origin=(xc, y_front + 0.035, z_front - 0.055), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.0)
    if ribs:
        for si in range(n_stripes + 1):
            xx = x0 + si * stripe_w
            pts = []
            for k in range(9):
                t = k / 8
                pts.append((xx, y_att + (y_front - y_att) * t + 0.03, z_att + (z_front - z_att) * t - sag * math.sin(PI * t) + 0.028))
            B.tube(f"{name}_rib_{si}", pts, 0.030, 6, rod_mat, smooth=True)
    # front and side piping
    pts = [(x0 + (x1 - x0) * k / 32, y_front + 0.065, z_front - sag * 0.05 + 0.035) for k in range(33)]
    B.tube(name + "_front_piping", pts, 0.048, 7, trim_mat, smooth=True)
    if side_piping:
        for sx, xx in ((-1, x0), (1, x1)):
            pts = [(xx, y_att + (y_front - y_att) * k / 10, z_att + (z_front - z_att) * k / 10 - sag * math.sin(PI * k / 10) + 0.048) for k in range(11)]
            B.tube(f"{name}_side_piping_{sx}", pts, 0.044, 7, trim_mat, smooth=True)
    # curled scroll brackets from the wall / rod endpoint
    if scroll_xs:
        sm = scroll_mat or rod_mat
        base = scroll_top_z if scroll_top_z is not None else z_att
        for bi, xx in enumerate(scroll_xs):
            wy = wall_y if wall_y is not None else y_att - 0.04
            mid_y = (wy + y_front) / 2
            mid_z = (base + z_front) / 2 - sag * 0.85
            pts = [(xx, wy, base - 0.62), (xx, wy + 0.10, base - 0.70), (xx, wy + 0.30, base - 0.62),
                   (xx, wy + 0.52, base - 0.38), (xx, mid_y, mid_z - 0.06), (xx, y_front - 0.14, z_front - 0.02),
                   (xx, y_front - 0.06, z_front - 0.22), (xx, y_front - 0.16, z_front - 0.25), (xx, y_front - 0.21, z_front - 0.14)]
            B.tube(f"{name}_scroll_{bi}", pts, [0.058, 0.058, 0.054, 0.050, 0.046, 0.042, 0.038, 0.033, 0.028], 8, sm, smooth=True)
            B.box(f"{name}_plate_{bi}", (xx, wy - 0.02, base - 0.52), (0.13, 0.075, 0.36), sm, bevel=0.03)


# ---------------------------------------------------------------------------
# Roofs
# ---------------------------------------------------------------------------
def roof_xridge(name, x0, x1, yc, half_d, eave_z, rise, mat, p=2.0, q=1.0, thick=0.16,
                nx=10, ny=28, smooth=True, uv_tile=None):
    """Frosting roof shell with ridge running along X; curved/straight profile
    z(y)=eave+rise*(1-|dy/half_d|^p)^q.  Closed thick shell."""
    def zs(y):
        d = min(1.0, abs(y - yc) / half_d)
        return eave_z + rise * max(0.0, 1.0 - d ** p) ** q
    verts, faces = [], []
    cols, rows = nx + 1, ny + 1
    for layer in (0, 1):
        for i in range(cols):
            x = lerp(x0, x1, i / nx)
            for j in range(rows):
                y = yc - half_d + 2 * half_d * j / ny
                verts.append((x, y, zs(y) - (thick if layer else 0.0)))
    L = cols * rows
    for layer in (0, 1):
        off = layer * L
        for i in range(nx):
            for j in range(ny):
                a = off + i * rows + j
                b = off + (i + 1) * rows + j
                c = off + (i + 1) * rows + j + 1
                d = off + i * rows + j + 1
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    # front & back edges (ridge side) and ends
    for i in range(nx):
        for j in (0, ny):
            a = i * rows + j
            b = (i + 1) * rows + j
            f = b if j == 0 else a
            g = a if j == 0 else b
            faces.append((f, g, g + L, f + L))
    for i in (0, nx):
        for j in range(ny):
            a = i * rows + j
            b = i * rows + j + 1
            faces.append((a + L, b + L, b, a) if i == 0 else (b + L, a + L, a, b))
    obj = B.mesh_obj(name, verts, faces, mat, smooth=smooth, uv_tile=uv_tile)
    return obj, zs


def roof_yridge(name, xc, half_w, y0, y1, eave_z, rise, mat, p=2.0, q=1.0, thick=0.16,
                nx=28, ny=10, smooth=True, uv_tile=None):
    """Roof shell with ridge running along Y (front-facing gable)."""
    def zs(x):
        d = min(1.0, abs(x - xc) / half_w)
        return eave_z + rise * max(0.0, 1.0 - d ** p) ** q
    verts, faces = [], []
    cols, rows = nx + 1, ny + 1
    for layer in (0, 1):
        for i in range(cols):
            x = xc - half_w + 2 * half_w * i / nx
            for j in range(rows):
                y = lerp(y0, y1, j / ny)
                verts.append((x, y, zs(x) - (thick if layer else 0.0)))
    L = cols * rows
    for layer in (0, 1):
        off = layer * L
        for i in range(nx):
            for j in range(ny):
                a = off + i * rows + j
                b = off + (i + 1) * rows + j
                c = off + (i + 1) * rows + j + 1
                d = off + i * rows + j + 1
                faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    for j in range(ny):
        for i in (0, nx):
            a = i * rows + j
            b = i * rows + j + 1
            faces.append((a, b, b + L, a + L) if i == 0 else (b, a, a + L, b + L))
    for j in (0, ny):
        for i in range(nx):
            a = i * rows + j
            b = (i + 1) * rows + j
            faces.append((b, a, a + L, b + L) if j == 0 else (a, b, b + L, a + L))
    obj = B.mesh_obj(name, verts, faces, mat, smooth=smooth, uv_tile=uv_tile)
    return obj, zs


def roof_ribbon_xridge(name, x0, x1, yc, half_d, eave_z, rise, y, rad, mat, p=2.0, q=1.0, lift=0.05, sides=8):
    """Piped frosting rope running along X on the roof surface at depth offset y."""
    z = eave_z + rise * max(0.0, 1.0 - min(1.0, abs(y - yc) / half_d) ** p) ** q
    n = 24
    pts = [(lerp(x0, x1, k / n), y, z + lift) for k in range(n + 1)]
    return B.tube(name, pts, rad, sides, mat, smooth=True)


def bead_row(name, x0, x1, y, z, n, r, mats, z_fn=None, y_fn=None):
    for k in range(n):
        t = k / max(1, n - 1)
        m = mats[k % len(mats)]
        zz = z_fn(t) if z_fn else z
        yy = y_fn(t) if y_fn else y
        B.sphere_uv(f"{name}_{k}", (lerp(x0, x1, t), yy, zz), (r, r, r * 0.9), m, segments=10, rings=6)


def fish_scales(name, x0, x1, yc, half_d, eave_z, rise, mat, rows=5, cols=15, scale=0.34, p=1.8, q=1.0, y_sign=-1, thick=0.035):
    """Rows of overlapping half-round frosting shingles on the front/back slope
    of an x-ridge roof.  y_sign=-1 is the +Y (front) slope."""
    def zs(y):
        d = min(1.0, abs(y - yc) / half_d)
        return eave_z + rise * max(0.0, 1.0 - d ** p) ** q
    spacing = (x1 - x0) / cols
    for r in range(rows):
        t = (r + 0.55) / rows
        y = yc + y_sign * half_d * t
        # slope tangent in yz-plane
        y2 = y + y_sign * 0.01
        dzdy = (zs(y2) - zs(y)) / 0.01
        ty, tz = 1.0, dzdy
        tl = math.hypot(ty, tz)
        ty, tz = ty / tl, tz / tl
        ny, nz = -tz * y_sign, ty * y_sign
        if nz < 0:
            ny, nz = -ny, -nz
        N = Vector((0, ny, nz))
        U = Vector((1, 0, 0))
        V = N.cross(U)  # lies along slope
        if V.z < 0:
            V = -V
        for c in range(cols + (r % 2)):
            cx = x0 + spacing * (c + 0.5 - 0.5 * (r % 2))
            if cx > x1 - spacing * 0.25 or cx < x0 + spacing * 0.25:
                continue
            O = Vector((cx, y, zs(y)))
            pts = [(-scale * 0.5, 0.0), (scale * 0.5, 0.0)] + [(math.cos(PI * k / 4) * scale * 0.5, -math.sin(PI * k / 4) * scale * 0.78) for k in range(5)]
            B.extrude_poly(f"{name}_{r}_{c}", pts, thick, mat, origin=tuple(O + N * 0.035), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.0)


def sugar_peak(name, center, r, h, mat, bands=None, twist=2.2, segs=12, levels=10):
    """Soft-serve / piped spiral peak finial."""
    cx, cy, cz = center
    verts, faces = [], []
    def rad(t, a):
        return r * (1 - t) ** 0.72 * (1.0 + 0.13 * math.cos(5 * (a - twist * t)))
    for j in range(levels + 1):
        t = j / levels
        for k in range(segs):
            a = TAU * k / segs
            rr = max(0.012, rad(t, a))
            verts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, cz + h * t))
    for j in range(levels):
        for k in range(segs):
            a = j * segs + k
            b = j * segs + (k + 1) % segs
            faces.append((a, b, b + segs, a + segs))
    tip = len(verts)
    verts.append((cx, cy, cz + h))
    for k in range(segs):
        faces.append((levels * segs + k, levels * segs + (k + 1) % segs, tip))
    faces.append(tuple(reversed(range(segs))))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


# ---------------------------------------------------------------------------
# Hanging sign support and lettering
# ---------------------------------------------------------------------------
def sign_arm(name, x, y_wall, z, reach, metal_mat, drop=0.24, scroll=True, finial_mat=None, finial=True):
    """Wrought-candy bracket projecting +Y; returns the x,y of the hanging chain."""
    B.box(f"{name}_plate", (x, y_wall + 0.035, z - 0.06), (0.20, 0.075, 0.62), metal_mat, bevel=0.035)
    B.beam(f"{name}_arm", (x, y_wall + 0.05, z), (x, y_wall + reach, z), 0.085, 0.09, metal_mat, up=(0, 0, 1), bevel=0.025)
    if scroll:
        pts = []
        for k in range(25):
            t = k / 24
            ang = t * PI * 0.85
            pts.append((x, y_wall + 0.12 + 0.36 * t * reach, z - 0.08 - 0.46 * math.sin(ang) * t))
        B.tube(f"{name}_scroll", pts, [0.040 * (1 - 0.45 * k / 24) for k in range(25)], 7, metal_mat, smooth=True)
        B.tube(f"{name}_brace", [(x, y_wall + 0.10, z - 0.62), (x, y_wall + reach * 0.30, z - 0.32), (x, y_wall + reach * 0.70, z - 0.07)], 0.038, 7, metal_mat, smooth=True)
    if finial:
        B.sphere_uv(f"{name}_finial", (x, y_wall + reach + 0.04, z + 0.02), (0.105, 0.105, 0.105), finial_mat or metal_mat, segments=12, rings=8)
    return x, y_wall + reach - 0.16


def chain(name, p_top, p_bot, mat, r=0.028, links=5, link_len=0.085):
    """Two short rod links with bead joints; cheap but reads as a suspension."""
    a, b = Vector(p_top), Vector(p_bot)
    for k in range(links):
        t0 = k / links
        t1 = (k + 1) / links
        B.tube(f"{name}_{k}", [tuple(a.lerp(b, t0)), tuple(a.lerp(b, t1))], r, 6, mat, smooth=True)
        B.sphere_uv(f"{name}_b{k}", tuple(a.lerp(b, t0)), (r * 1.7, r * 1.7, r * 1.7), mat, segments=8, rings=5)


def letters(name, body, loc, size, mat, italic=False, extrude=0.025, bevel=0.0, target=1800):
    """Extruded Georgia lettering, decimated to a sane budget (curve tessellation
    of the stock helper is very dense for long captions)."""
    obj = B.text_mesh(name, body, loc, (PI / 2, 0, PI), size, mat, font_path=FONT_IT if italic else FONT, extrude=extrude, bevel=0.0)
    obj.data.calc_loop_triangles()
    n = len(obj.data.loop_triangles)
    if n > target:
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        mod = obj.modifiers.new("letter_budget", "DECIMATE")
        mod.ratio = max(0.02, target / float(n))
        mod.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
        obj.data.update()
    return obj


def finish(NAME, views, ground_color, sun_color, sky, sun_energy=3.2, exposure=0.18, ground_z=-0.03, sample_cap=None):
    """Save editable source pre-join, export joined GLB, render plates."""
    import json
    import shutil
    stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    src = B.save_source(NAME)
    export_stats, glb_path = B.export_glb(NAME)
    export_stats["source_stats"] = stats
    B.write_stats(NAME, export_stats)
    # copy sources into phase2/sources
    p2src = HERE.parent / "sources"
    p2src.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, p2src / f"{NAME}.blend")
    shutil.copyfile(B.SOURCES / f"{NAME}_stats.json", p2src / f"{NAME}_stats.json")
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    import os
    if os.environ.get("CT_SKIP_RENDER"):
        print("CT_SKIP_RENDER set: rendering skipped", flush=True)
        return stats, export_stats
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 768
    bpy.context.scene.render.resolution_percentage = 100
    B.stage_and_render(NAME, views, ground_color=ground_color, sun_color=sun_color, sky=sky,
                       sun_energy=sun_energy, exposure=exposure, ground_z=ground_z)
    p2rend = HERE.parent / "renders"
    p2rend.mkdir(parents=True, exist_ok=True)
    for v in views:
        s = B.RENDERS / f"{NAME}_{v['name']}.png"
        if s.exists():
            shutil.copyfile(s, p2rend / s.name)
    return stats, export_stats
