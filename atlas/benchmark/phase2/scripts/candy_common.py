"""Shared helpers for the ATLAS Phase 2 Candy Kingdom carriage & street furniture.

Uses the unmodified atlas_bench helper module.  All new textures live in
atlas/benchmark/textures/phase2_candy_street and were produced by
candy_make_textures.py.  Coordinates: X horizontal, +Y forward, Z up.
"""
from __future__ import annotations
import math
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
BENCH = SCRIPTS.parents[1]
sys.path.insert(0, str(BENCH))
import bpy
from mathutils import Vector
import atlas_bench as B

# atlas_bench resolves materials from benchmark/textures; point it there so the
# original candy pack and our own phase2_candy_street folder are both found.
B.TEX = BENCH / "textures"
# keep every editable source / preview / stats file inside phase2/
B.SOURCES = SCRIPTS.parent / "sources"
B.RENDERS = SCRIPTS.parent / "renders"
B.SOURCES.mkdir(parents=True, exist_ok=True)
B.RENDERS.mkdir(parents=True, exist_ok=True)
PI, TAU = math.pi, math.tau
FONT = r"F:\jayhooncse\atlas\assets\fonts\Georgia.ttf"
FONT_ITALIC = r"F:\jayhooncse\atlas\assets\fonts\Georgia-Italic.ttf"
STREET = "phase2_candy_street"

# re-export the base helper so builders only need this module
ring_torus = B.ring_torus
lathe = B.lathe


class Mats:
    pass


def make_materials():
    """Create the shared material library (call after B.reset)."""
    M = Mats()
    bp, fl = B.pbr, B.flat
    # --- compact image-backed PBR sets (all in our own phase2_candy_street) ---
    M.wafer = bp("candy_ginger_wafer", STREET, "ginger_wafer", rough=0.68, normal_strength=1.05, uv_tile=1.35)
    M.cocoa = bp("candy_gingerbread", STREET, "caramel_cocoa", rough=0.70, normal_strength=0.95, uv_tile=1.05)
    M.choco = bp("candy_chocolate_wood", STREET, "choc_wood", rough=0.60, normal_strength=0.9, uv_tile=0.95)
    M.cream = bp("candy_icing_cream", STREET, "frost_cream", rough=0.42, normal_strength=0.45, uv_tile=1.0)
    M.rose = bp("candy_icing_rose", STREET, "frost_rose", rough=0.42, normal_strength=0.45, uv_tile=1.0)
    M.mint = bp("candy_icing_mint", STREET, "frost_mint", rough=0.42, normal_strength=0.45, uv_tile=1.0)
    M.lilac = bp("candy_icing_lilac", STREET, "frost_lilac", rough=0.42, normal_strength=0.45, uv_tile=1.0)
    M.thread = bp("candy_sugar_thread", STREET, "sugar_thread", rough=0.22, normal_strength=0.5, uv_tile=0.8)
    M.berry = bp("candy_berry_glaze", STREET, "berry_glaze", rough=0.16, normal_strength=0.35, uv_tile=0.6)
    M.cane = bp("candy_peppermint_cane", STREET, "candy_cane", rough=0.24, normal_strength=0.75, uv_tile=0.55)
    M.cloth = bp("candy_stripe_cloth", STREET, "candy_awning", rough=0.62, normal_strength=0.8, uv_tile=0.62)
    M.swirl = bp("candy_swirl_glaze", STREET, "candy_swirl", rough=0.20, normal_strength=0.8, uv_tile=1.0)
    # --- compact flat PBR / emissive materials ---
    M.gold = fl("candy_gold_leaf", (0.88, 0.58, 0.18), rough=0.24, metal=0.85)
    M.gold_hi = fl("candy_gold_polished", (0.96, 0.72, 0.30), rough=0.16, metal=0.90)
    M.brass = fl("candy_brass", (0.74, 0.48, 0.16), rough=0.27, metal=0.82)
    M.iron = fl("candy_wrought_iron", (0.075, 0.085, 0.105), rough=0.46, metal=0.72)
    M.iron_lt = fl("candy_burnished_steel", (0.24, 0.27, 0.32), rough=0.34, metal=0.80)
    M.red = fl("candy_peppermint_red", (0.72, 0.035, 0.075), rough=0.18, coat=0.6)
    M.pink = fl("candy_rose_gloss", (0.92, 0.34, 0.48), rough=0.22, coat=0.45)
    M.mint_gloss = fl("candy_mint_gloss", (0.46, 0.80, 0.64), rough=0.24, coat=0.35)
    M.porcelain = fl("candy_porcelain", (0.95, 0.91, 0.84), rough=0.18, coat=0.5)
    M.white = fl("candy_pulled_sugar", (0.97, 0.94, 0.87), rough=0.30, coat=0.3)
    M.cookie = fl("candy_biscuit_crumb", (0.64, 0.38, 0.16), rough=0.74)
    M.cookie_dark = fl("candy_gingerbread_dark", (0.42, 0.22, 0.09), rough=0.70)
    M.cherry = fl("candy_cherry_glaze", (0.50, 0.018, 0.05), rough=0.12, coat=0.9)
    M.cherry_hi = fl("candy_cherry_blush", (0.88, 0.07, 0.15), rough=0.16, coat=0.6)
    M.leaf = fl("candy_mint_leaf", (0.16, 0.48, 0.27), rough=0.60)
    M.leather = fl("candy_licorice_strap", (0.12, 0.055, 0.045), rough=0.52)
    M.glass = fl("candy_clear_glass", (0.78, 0.93, 0.95), rough=0.06, alpha=0.26, double_sided=True)
    M.glass_honey = fl("candy_window_honey", (1.0, 0.66, 0.28), rough=0.14, emit_color=(1.0, 0.46, 0.14), emit_strength=1.35)
    M.glass_rose = fl("candy_window_rose", (1.0, 0.42, 0.55), rough=0.14, emit_color=(1.0, 0.26, 0.38), emit_strength=1.05)
    M.lantern_glass = fl("candy_lantern_glass", (1.0, 0.78, 0.46), rough=0.10, alpha=0.30, double_sided=True,
                         emit_color=(1.0, 0.56, 0.22), emit_strength=0.35)
    M.bulb = fl("candy_lantern_bulb", (1.0, 0.84, 0.56), rough=0.30, emit_color=(1.0, 0.62, 0.24), emit_strength=2.6)
    M.black = fl("candy_licorice_black", (0.025, 0.022, 0.028), rough=0.45)
    return M


# ---------------------------------------------------------------------------
# Basic solid helpers
# ---------------------------------------------------------------------------
def bead(name, pos, rad, mat, scale=(1, 1, 1), segments=12, rings=7):
    # resolution budget: small sugar pearls / rivets do not need full tessellation
    if rad <= 0.031:
        segments, rings = min(segments, 6), min(rings, 3)
    elif rad <= 0.045:
        segments, rings = min(segments, 8), min(rings, 4)
    else:
        segments, rings = min(segments, 10), min(rings, 6)
    return B.sphere_uv(name, pos, (rad * scale[0], rad * scale[1], rad * scale[2]), mat, segments=segments, rings=rings)


def dollop(name, pos, scale, mat, seg=12, twist=0.0):
    prof = [(0.0, 0.0), (0.30, 0.012), (0.46, 0.075), (0.48, 0.16), (0.37, 0.29), (0.21, 0.46), (0.105, 0.60), (0.04, 0.74), (0.0, 0.80)]
    def rf(a, j, z):
        return 1.0 + 0.10 * (1.0 - min(1.0, z / 0.64)) * math.cos(6 * a + twist * z * 12.0)
    return B.lathe(name, [(r * scale, z * scale) for r, z in prof], seg, mat, center=pos, radial_fn=rf, smooth=True)


def lathe_x(name, profile, segments, mat, center=(0, 0, 0), smooth=True, radial_fn=None, twist=0.0):
    """Revolve (radius, dx) profile around the X axis (wheels, hubs, columns)."""
    cx, cy, cz = center
    verts, faces, rings = [], [], []
    for j, (r, dx) in enumerate(profile):
        if r < 1e-6:
            rings.append([len(verts)])
            verts.append((cx + dx, cy, cz))
        else:
            ids = []
            for k in range(segments):
                a = TAU * k / segments + twist * j
                rr = r * (radial_fn(a, j, dx) if radial_fn else 1.0)
                ids.append(len(verts))
                verts.append((cx + dx, cy + math.cos(a) * rr, cz + math.sin(a) * rr))
            rings.append(ids)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        for k in range(segments):
            k2 = (k + 1) % segments
            if len(r0) == 1 and len(r1) == 1:
                continue
            if len(r0) == 1:
                faces.append((r0[0], r1[k], r1[k2]))
            elif len(r1) == 1:
                faces.append((r0[k], r0[k2], r1[0]))
            else:
                faces.append((r0[k], r0[k2], r1[k2], r1[k]))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth)


def band_x(name, center, r_in, r_out, width, mat, segments=48, smooth=True, chamfer=0.0):
    """Rectangular-section ring revolved about X."""
    w = width * 0.5
    c = chamfer
    if c > 0:
        prof = [(r_in, -w + c), (r_in + c, -w), (r_out - c, -w), (r_out, -w + c),
                (r_out, w - c), (r_out - c, w), (r_in + c, w), (r_in, w - c), (r_in, -w + c)]
    else:
        prof = [(r_in, -w), (r_out, -w), (r_out, w), (r_in, w), (r_in, -w)]
    return lathe_x(name, prof, segments, mat, center=center, smooth=smooth)


def super_ring(rx, ry, z, seg=48, p=3.4, cx=0.0, cy=0.0):
    pts = []
    e = 2.0 / p
    for k in range(seg):
        a = TAU * k / seg
        c, s = math.cos(a), math.sin(a)
        pts.append((cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(s) ** e, s), z))
    return pts


def super_pt(a, rx, ry, p=3.4, cx=0.0, cy=0.0):
    c, s = math.cos(a), math.sin(a)
    e = 2.0 / p
    return (cx + rx * math.copysign(abs(c) ** e, c), cy + ry * math.copysign(abs(s) ** e, s))


def loft_rings(name, rings, mat, cap=True, smooth=True, closed=True, uv_tile=None):
    verts, faces = [], []
    n = len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for j in range(len(rings) - 1):
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            a = j * n + k
            b = j * n + k2
            c = (j + 1) * n + k2
            d = (j + 1) * n + k
            faces.append((a, b, c, d))
    if cap and closed:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return B.mesh_obj(name, verts, faces, mat, smooth=smooth, uv_tile=uv_tile)


def ribbon_yz(name, pts_yz, xc, width, thick, mat, bevel_smooth=True):
    """Flat metal/wood strap swept along a polyline in the YZ plane."""
    n = len(pts_yz)
    verts, faces = [], []
    for i, (y, z) in enumerate(pts_yz):
        if i == 0:
            ty, tz = pts_yz[1][0] - y, pts_yz[1][1] - z
        elif i == n - 1:
            ty, tz = y - pts_yz[i - 1][0], z - pts_yz[i - 1][1]
        else:
            ty, tz = pts_yz[i + 1][0] - pts_yz[i - 1][0], pts_yz[i + 1][1] - pts_yz[i - 1][1]
        ln = math.hypot(ty, tz) or 1.0
        ny, nz = -tz / ln, ty / ln
        for sx in (-0.5, 0.5):
            for st in (-0.5, 0.5):
                verts.append((xc + sx * width, y + ny * st * thick, z + nz * st * thick))
    # vertex index layout per station: 0=(-w,-t),1=(-w,+t),2=(+w,-t),3=(+w,+t)
    for i in range(n - 1):
        a = i * 4
        b = (i + 1) * 4
        faces.append((a + 0, a + 2, b + 2, b + 0))  # bottom
        faces.append((a + 1, b + 1, b + 3, a + 3))  # top
        faces.append((a + 0, b + 0, b + 1, a + 1))  # side -x
        faces.append((a + 2, a + 3, b + 3, b + 2))  # side +x
    faces.append((0, 1, 3, 2))
    e = (n - 1) * 4
    faces.append((e + 0, e + 2, e + 3, e + 1))
    return B.mesh_obj(name, verts, faces, mat, smooth=bevel_smooth)


def spiral_pts(center, U, V, r0, r1, a0, turns, n, ccw=1.0):
    C, U, V = Vector(center), Vector(U).normalized(), Vector(V).normalized()
    pts = []
    for i in range(n):
        t = i / (n - 1)
        ang = a0 + ccw * TAU * turns * t
        r = r0 + (r1 - r0) * t
        pts.append(tuple(C + U * (math.cos(ang) * r) + V * (math.sin(ang) * r)))
    return pts


def helix_pts(cx, cy, z0, z1, r0, r1, phase, turns, n, cy_fn=None, rx_fn=None):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        z = z0 + (z1 - z0) * t
        r = r0 + (r1 - r0) * t
        if rx_fn:
            r = rx_fn(t)
        a = phase + TAU * turns * t
        pts.append((cx + math.cos(a) * r, (cy_fn(z) if cy_fn else cy) + math.sin(a) * r, z))
    return pts


def catmull(points, per_seg=6, closed=False):
    """Catmull-Rom resampling of a 3D control polygon."""
    P = [Vector(p) for p in points]
    n = len(P)
    out = []
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = P[(i - 1) % n] if (closed or i > 0) else P[0] * 2 - P[1]
        p1 = P[i % n]
        p2 = P[(i + 1) % n]
        p3 = P[(i + 2) % n] if (closed or i + 2 < n) else P[-1] * 2 - P[-2]
        for s in range(per_seg):
            t = s / per_seg
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if closed:
        return out
    out.append(P[-1])
    return out


def bezier(p0, p1, p2, p3, n=16):
    p0, p1, p2, p3 = Vector(p0), Vector(p1), Vector(p2), Vector(p3)
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        out.append(tuple(p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3))
    return out


def taper(n, r0, r1, power=1.0):
    return [r0 + (r1 - r0) * (i / (n - 1)) ** power for i in range(n)]


# ---------------------------------------------------------------------------
# Composite confectionery parts
# ---------------------------------------------------------------------------
def macaron(name, pos, r=0.10, top=None, fill=None, seg=18, tilt=None, top_mat=None, h=0.055):
    M = top_mat or top
    fill = fill or M
    top = top or M
    x, y, z = pos
    # two domed shells with ruffled feet and a piped cream band
    for k, sz in enumerate((-h * 0.48, h * 0.48)):
        prof = [(0.0, 0.036), (r * 0.55, 0.031), (r * 0.88, 0.019), (r, 0.0), (r * 0.94, -0.012), (r * 0.57, -0.025), (0.0, -0.028)]
        B.lathe(f"{name}_shell{k}", [(rr * (r / 0.10), zz * (r / 0.10)) for rr, zz in prof], seg, top, center=(x, y, z + sz),
                radial_fn=lambda a, j, zz: 1.0 + 0.035 * math.cos(14 * a), smooth=True)
    B.lathe(name + "_cream", [(0.0, -0.027), (r * 0.90, -0.019), (r * 0.97, 0.0), (r * 0.90, 0.019), (0.0, 0.027)], seg, fill, center=(x, y, z),
            radial_fn=lambda a, j, zz: 1.0 + 0.04 * math.cos(16 * a), smooth=True)
    return z + 0.036 + h * 0.48


def cupcake(M, name, pos, r=0.11, icing=None, cherry=True):
    icing = icing or M.rose
    x, y, z = pos
    B.lathe(name + "_wrapper", [(0.0, 0.0), (r * 0.72, 0.0), (r * 0.95, 0.07), (r, 0.16), (r * 0.95, 0.18), (0.0, 0.18)], 18, M.cocoa, center=(x, y, z), radial_fn=lambda a, j, zz: 1 + 0.07 * math.cos(10 * a))
    B.lathe(name + "_cake", [(0.0, 0.168), (r * 0.96, 0.168), (r * 1.03, 0.20), (0.0, 0.21)], 16, M.cookie, center=(x, y, z))
    pts, rad = [], []
    for k in range(30):
        t = k / 29
        ang = t * TAU * 1.45
        rr = r * (1.02 - 0.94 * t)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr, z + 0.21 + 0.25 * t))
        rad.append(r * (0.43 - 0.24 * t))
    B.tube(name + "_swirl", pts, rad, 9, icing, smooth=True)
    if cherry:
        bead(name + "_cherry", (x, y, z + 0.21 + 0.25 + r * 0.22), r * 0.36, M.cherry, segments=14, rings=9)


def layer_cake(M, name, pos, r=0.26, height=0.34, icing=None, stripe=None):
    icing, stripe = icing or M.rose, stripe or M.cream
    x, y, z = pos
    B.lathe(name + "_body", [(0.0, 0.0), (r, 0.0), (r, height * 0.30), (r * 1.015, height * 0.30), (r * 1.015, height * 0.44), (r, height * 0.44),
                             (r, height * 0.72), (r * 1.02, height * 0.72), (r * 1.02, height * 0.86), (r, height * 0.86), (r * 0.98, height), (0.0, height)], 24, icing, center=(x, y, z))
    B.ring_torus(name + "_belt", (x, y, z + height * 0.37), r * 1.01, 0.034, stripe, segments=24, sides=8)
    B.ring_torus(name + "_top_rope", (x, y, z + height + 0.015), r * 0.92, 0.042, stripe, segments=24, sides=8)
    for k in range(9):
        a = k * TAU / 9
        bead(f"{name}_drip{k}", (x + math.cos(a) * r, y + math.sin(a) * r, z + height * 0.88 - (0.055 if k % 3 == 0 else 0.02)), 0.05, stripe, (1, 1, 1.65 if k % 3 == 0 else 1.1), segments=10, rings=6)
    for k in range(6):
        a = k * TAU / 6
        rad = r * 0.58
        bead(f"{name}_berry{k}", (x + math.cos(a) * rad, y + math.sin(a) * rad, z + height + 0.085), 0.072, M.cherry_hi, segments=12, rings=7)
        rr = 0.095
        B.lathe(f"{name}_kiss{k}", [(0.0, 0.0), (rr, 0.02), (rr * 1.1, 0.08), (rr * 0.55, 0.18), (rr * 0.12, 0.20), (0.0, 0.20)], 10, stripe,
                center=(x + math.cos(a + 0.5) * rad * 0.85, y + math.sin(a + 0.5) * rad * 0.85, z + height + 0.02))
    bead(name + "_crown_cherry", (x, y, z + height + 0.195), r * 0.38, M.cherry, segments=16, rings=10)


def jar(M, name, pos, r=0.095, h=0.30, lid=None, contents=None, mat_glass=None):
    lid, contents = lid or M.gold, contents or M.berry
    mat_glass = mat_glass or M.glass
    x, y, z = pos
    B.lathe(name + "_glass", [(0.0, 0.0), (r * 0.9, 0.0), (r, 0.04), (r, h * 0.78), (r * 1.06, h * 0.84), (r * 1.06, h), (0.0, h)], 18, mat_glass, center=(x, y, z))
    B.lathe(name + "_candy", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, h * 0.70), (0.0, h * 0.75)], 16, contents, center=(x, y, z + 0.015))
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.12, 0.0), (r * 1.12, 0.055), (r * 0.85, 0.08), (r * 0.2, 0.095), (0.0, 0.12)], 18, lid, center=(x, y, z + h))


def pretzel(M, name, center, radius, tube_r, mat=None, normal=(0, 1, 0), thick=0.05):
    """Pretzel emblem built from swept ropes in the plane normal to `normal`."""
    mat = mat or M.cookie
    C = Vector(center)
    N = Vector(normal).normalized()
    U = Vector((1, 0, 0)) if abs(N.x) < 0.9 else Vector((0, 1, 0))
    U = (U - N * U.dot(N)).normalized()
    V = Vector((0, 0, 1))
    R = radius
    def pt(u, v, off=0.0):
        return tuple(C + U * (u * R) + V * (v * R) + N * off)
    # outer belly: U-shaped horseshoe
    outer = []
    for i in range(25):
        a = math.radians(205 + i * (130 / 24))
        outer.append(pt(math.cos(a), math.sin(a) * 0.92 - 0.02))
    B.tube(name + "_belly", outer, [tube_r * (0.88 + 0.12 * math.sin(PI * i / 24)) for i in range(25)], 9, mat, smooth=True)
    # two upper loops, each an almost-closed ring
    for s in (-1, 1):
        pts = []
        for i in range(25):
            a = math.radians(110 + i * (330 / 24))
            pts.append(pt(s * (0.33 + 0.245 * math.cos(a)), 0.36 + 0.31 * math.sin(a)))
        B.tube(f"{name}_loop_{s}", pts, tubelist(tube_r, 25, 1.0), 9, mat, smooth=True)
    # crossed twisted ends running from the loops down through the belly
    for s in (-1, 1):
        ctrl = [pt(s * 0.56, 0.46, thick * 0.25), pt(s * 0.42, 0.24, thick * 0.25), pt(s * 0.05, -0.02, thick * 0.45), pt(-s * 0.34, -0.22, thick * 0.2), pt(-s * 0.62, -0.05, 0.0)]
        pts = catmull(ctrl, 5)
        B.tube(f"{name}_twist_{s}", pts, tubelist(tube_r * 0.92, len(pts), 1.0), 9, mat, smooth=True)
    # coarse sugar / salt crystals
    rr = __import__("random").Random(77)
    for k in range(26):
        a = rr.uniform(0, TAU)
        rad = R * rr.uniform(0.15, 0.9)
        u = math.cos(a) * rad
        v = math.sin(a) * rad * 0.85
        p = C + U * u + V * v + N * (tube_r + 0.008)
        B.sphere_uv(f"{name}_salt_{k}", tuple(p), (0.018, 0.018, 0.015), M.white, segments=7, rings=5)


def tubelist(r, n, taper_end=1.0):
    return [r * (1.0 - (1.0 - taper_end) * abs(2 * i / (n - 1) - 1.0) ** 2.5) for i in range(n)]


def swirl_disc(name, center, radius, depth, normal, mat=None, rim_mat=None, rim_r=0.03, seg=36, rim=True, rim_segments=24, rim_sides=6, bevel=0.012):
    """Extruded lollipop / peppermint medallion with planar-centred swirl UVs."""
    C = Vector(center)
    N = Vector(normal).normalized()
    if abs(N.z) > 0.9:
        U, V = Vector((1, 0, 0)), Vector((0, 1, 0))
    elif abs(N.x) > 0.9:
        U, V = Vector((0, N.x, 0)), Vector((0, 0, 1))
    else:
        U, V = Vector((N.y, 0, 0)), Vector((0, 0, 1))
    pts = [(math.cos(TAU * k / seg) * radius, math.sin(TAU * k / seg) * radius) for k in range(seg)]
    obj = B.extrude_poly(name + "_face", pts, depth, mat or B.MATS["candy_swirl_glaze"], origin=tuple(C), U=tuple(U), V=tuple(V), N=tuple(N), bevel=bevel, segments=1)
    me = obj.data
    uv = me.uv_layers.active.data
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co - C
            uv[li].uv = (co.dot(U) / radius * 0.5 + 0.5, co.dot(V) / radius * 0.5 + 0.5)
    if rim:
        rr = radius + rim_r * 0.5
        ring = [tuple(C + U * (math.cos(TAU * k / rim_segments) * rr) + V * (math.sin(TAU * k / rim_segments) * rr) + N * (depth * 0.30)) for k in range(rim_segments)]
        B.tube(name + "_rim", ring, rim_r or 0.03, rim_sides, rim_mat or B.MATS["candy_gold_leaf"], closed=True, smooth=True)
    return obj


# ---------------------------------------------------------------------------
# Carriage wheel (axis X) with tyre, lined rim, hub and individually modelled spokes
# ---------------------------------------------------------------------------
def wheel(M, name, cx, cy, R, width=0.15, spokes=12, x_out=1):
    cz = R
    tyre_r = 0.062 if R > 0.6 else 0.052
    tor = R - tyre_r
    seg = 28
    pts = [(cx, cy + math.cos(TAU * k / seg) * tor, cz + math.sin(TAU * k / seg) * tor) for k in range(seg)]
    B.tube(name + "_tyre", pts, tyre_r, 8, M.leather, closed=True, smooth=True)
    # raised sugar tread ring: three fine piping circles on the tyre crown
    for ti, (rr, tr, mat, off) in enumerate(((R + 0.004, 0.018, M.cream, 0.0), (R - 0.030, 0.016, M.red, 0.0))):
        for sx in (-1, 1):
            ccx = cx + sx * (0.032 if ti == 0 else 0.0)
            if ti == 1 and sx < 0:
                continue
            p2 = [(ccx, cy + math.cos(TAU * k / 24) * rr, cz + math.sin(TAU * k / 24) * rr) for k in range(24)]
            B.tube(f"{name}_tyre_pipe_{ti}_{sx}", p2, tr, 5, mat, closed=True, smooth=True)
    # outer candy-striped felloe band: alternating rose and cream segment blocks
    nseg = 16
    for k in range(nseg):
        a0 = TAU * k / nseg
        a1 = TAU * (k + 1) / nseg
        am = (a0 + a1) * 0.5
        ym, zm = cy + math.cos(am) * (tor - tyre_r - 0.012), cz + math.sin(am) * (tor - tyre_r - 0.012)
        chord = 2 * (tor - tyre_r - 0.012) * math.sin((a1 - a0) * 0.5) * 1.06
        mat = M.pink if k % 2 == 0 else M.cream
        B.box(f"{name}_felloe_{k}", (cx, ym, zm), (width * 0.92, chord, 0.085), mat, rot=(am + PI / 2, 0, 0), bevel=0.018, segments=1)
    # inner rim steel band + decorative beads
    band_x(name + "_rim_band", (cx, cy, cz), R - tyre_r - 0.070, R - tyre_r - 0.025, width * 0.86, M.brass, segments=28, chamfer=0.012)
    # hub: turned peppermint candy with brass end caps
    hub_prof = [(0.0, -0.145), (0.052, -0.145), (0.068, -0.118), (0.112, -0.105), (0.122, -0.075), (0.148, -0.055), (0.156, 0.0),
                (0.148, 0.055), (0.122, 0.075), (0.112, 0.105), (0.068, 0.118), (0.052, 0.145), (0.0, 0.145)]
    lathe_x(name + "_hub", hub_prof, 18, M.rose, center=(cx, cy, cz), smooth=True)
    for sx in (-1, 1):
        lathe_x(f"{name}_hubcap_{sx}", [(0.0, 0.0), (0.078, 0.0), (0.083, 0.022), (0.064, 0.045), (0.028, 0.062), (0.0, 0.068)], 14, M.gold, center=(cx + sx * 0.142, cy, cz), smooth=True)
        B.sphere_uv(f"{name}_hubnut_{sx}", (cx + sx * 0.212, cy, cz), (0.022, 0.026, 0.026), M.gold_hi, segments=8, rings=4)
    # individual tapered spokes, alternating peppermint / ivory
    r_hub = 0.132
    r_rim = R - tyre_r - 0.090
    for k in range(spokes):
        a = TAU * k / spokes + TAU / (spokes * 2)
        dy, dz = math.cos(a), math.sin(a)
        p0 = (cx, cy + dy * r_hub, cz + dz * r_hub)
        p1 = (cx, cy + dy * (r_hub + (r_rim - r_hub) * 0.52), cz + dz * (r_hub + (r_rim - r_hub) * 0.52))
        p2 = (cx, cy + dy * r_rim, cz + dz * r_rim)
        # turned baluster profile along each spoke
        pts = [p0, p1, p2]
        rad = [0.044, 0.034, 0.030] if k % 2 == 0 else [0.042, 0.045, 0.028]
        B.tube(f"{name}_spoke_{k}", pts, rad, 6, M.cane if k % 3 != 2 else M.white, smooth=True)
        # a little icing bead where each spoke meets the rim
        bead(f"{name}_spoke_bead_{k}", (cx + x_out * 0.050, cy + dy * (r_rim + 0.012), cz + dz * (r_rim + 0.012)), 0.032, M.gold if k % 2 == 0 else M.cream, segments=8, rings=5)
    return cz


def light_text(name, body, location, rotation, size, mat, font_path=None, extrude=0.012, bevel=0.002,
               align="CENTER", resolution=2, bevel_res=0, coll=None):
    """Reduced-resolution version of B.text_mesh for small extruded signage.

    atlas_bench.text_mesh hard-codes resolution_u=12 and bevel_resolution=2,
    which turns a 7-letter sign into ~40k triangles.  This keeps the same
    font/extrude/rotation/UV pipeline but uses a lean curve tessellation so the
    small street items stay inside their 18k-triangle and 3 MB budgets.
    """
    import bmesh
    from mathutils import Matrix
    curve = bpy.data.curves.new(name + "_font", type="FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    curve.extrude = extrude
    curve.bevel_depth = bevel
    curve.bevel_resolution = bevel_res
    curve.resolution_u = resolution
    if font_path and Path(font_path).exists():
        curve.font = bpy.data.fonts.load(str(font_path), check_existing=True)
    obj = bpy.data.objects.new(name, curve)
    (coll or B.CURRENT_COLL).objects.link(obj)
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
    obj.data.materials.append(B._mat(mat))
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    B.box_uv(obj, B.UV_SCALE.get(B._mat(mat).name, 1.0))
    root = bpy.data.objects.get(B.ASSET)
    if root is not None:
        obj.parent = root
    return obj


# ---------------------------------------------------------------------------
# Stats / export / render wrapper
# ---------------------------------------------------------------------------
def finish(name, views, ground_color=(0.22, 0.28, 0.16), sun_color=(1.0, 0.79, 0.58), sun_energy=3.2,
           sky=(0.34, 0.43, 0.62), exposure=0.25, ground_z=-0.02, do_render=True, res=None):
    import json
    stats = B.asset_stats()
    print("SOURCE STATS", json.dumps(stats), flush=True)
    B.save_source(name)
    export_stats, glb_path = B.export_glb(name)
    export_stats["source_stats"] = stats
    B.write_stats(name, export_stats)
    print("EXPORT STATS", json.dumps(export_stats), flush=True)
    if do_render:
        if res:
            bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = res
        B.stage_and_render(name, views, ground_color=ground_color, sun_color=sun_color, sun_energy=sun_energy,
                           sky=sky, exposure=exposure, ground_z=ground_z)
    return export_stats
