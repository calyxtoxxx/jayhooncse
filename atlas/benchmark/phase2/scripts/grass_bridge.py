"""Grass Lands asset: Phase2_GrassBridge - arched timber-and-stone footbridge.

Run:  blender.exe -b -P grass_bridge.py
Local frame: bridge crosses along X (-6.5..+6.5 deck), +Y is one side, Z up,
origin at ground level under the crown.  Stone approach ramps extend the deck
to ground at x = +/-8.15.  All geometry is authored through atlas_bench helpers.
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
NAME = "Phase2_GrassBridge"
ROOT = B.reset(NAME, seed=4207)
bp, fl = B.pbr, B.flat
R = random.Random(4277)

# ---------------------------------------------------------------------------
# Profile functions
# ---------------------------------------------------------------------------
HALF = 6.5
WIDTH = 3.30
CROWN = 1.16
ENDZ = 0.46
RAMP_END = 8.15


def ztop(x):
    """Top of deck at x (crown 1.16 m, ends 0.46 m above ground)."""
    x = max(-HALF, min(HALF, x))
    return CROWN - (CROWN - ENDZ) * (x / HALF) ** 2


def slope(x):
    x = max(-HALF, min(HALF, x))
    return -2 * (CROWN - ENDZ) * x / (HALF * HALF)


def zramp(x):
    ax = abs(x)
    t = max(0.0, min(1.0, (ax - HALF) / (RAMP_END - HALF)))
    return ENDZ * (1 - t) + 0.02 * t


def rib_top(x):
    return ztop(x) - 0.085


def rib_bot(x):
    return rib_top(x) - 0.30


def ring_bot(x):
    return rib_bot(x) - 0.006 - 0.24


def ang(x):
    return -math.atan(slope(x))


# ---------------------------------------------------------------------------
# Materials (textures reused from textures/cottage; ivy leaves from grass trees)
# ---------------------------------------------------------------------------
oak = bp("grass_bridge_oak_heartwood", "cottage", "oak_heartwood", rough=0.80, normal_strength=0.95, uv_tile=1.35)
oak_dark = bp("grass_bridge_oak_weathered", "cottage", "oak_heartwood", rough=0.88, normal_strength=1.05, uv_tile=1.6)
stone = bp("grass_bridge_fieldstone", "cottage", "fieldstone_plinth", rough=0.93, normal_strength=1.15, uv_tile=1.55)
stone_b = bp("grass_bridge_fieldstone_cool", "cottage", "fieldstone_plinth", rough=0.90, normal_strength=1.05, uv_tile=1.25)
iron = fl("grass_bridge_forged_iron", (0.055, 0.058, 0.062), rough=0.42, metal=0.78)
brass = fl("grass_bridge_aged_brass", (0.66, 0.44, 0.15), rough=0.30, metal=0.82)
glow = fl("grass_bridge_lantern_glow", (1.0, 0.62, 0.24), rough=0.16, emit_color=(1.0, 0.46, 0.13), emit_strength=2.8)
moss = fl("grass_bridge_moss", (0.12, 0.22, 0.065), rough=0.93)
moss_light = fl("grass_bridge_moss_young", (0.24, 0.35, 0.10), rough=0.92)
vine_mat = fl("grass_bridge_ivy_stem", (0.15, 0.20, 0.08), rough=0.86)
ivy_leaf = bp("grass_bridge_ivy_leaf", "phase2_grass_trees", "leaf_oak", rough=0.62, normal_strength=0.3, double_sided=True)

# ---------------------------------------------------------------------------
# Small geometry accumulators (leaves)
# ---------------------------------------------------------------------------
LEAF_BATCH = {"verts": [], "faces": [], "uvs": []}


def ivy_leaf_blade(pos, direction, up, length, width, roll=0.0):
    verts, faces, uvs = LEAF_BATCH["verts"], LEAF_BATCH["faces"], LEAF_BATCH["uvs"]
    V = Vector(direction).normalized()
    u = V.cross(Vector(up))
    if u.length < 1e-4:
        u = V.cross(Vector((0.3, 0.2, 1)))
    U = u.normalized()
    N = U.cross(V)
    if roll:
        Rm = Matrix.Rotation(roll, 3, V)
        U, N = Rm @ U, Rm @ N
    hw = width * 0.5
    s = len(verts)

    def P(x, t, z):
        return tuple(Vector(pos) + U * (x * hw) + V * (length * t) + N * z)

    verts.extend([P(0, 0, 0), P(1, 0.34, -0.20 * width), P(-1, 0.34, -0.20 * width),
                  P(0.72, 0.70, -0.15 * width), P(-0.72, 0.70, -0.15 * width), P(0, 1, 0)])
    faces.extend([(s, s + 1, s + 2), (s + 1, s + 3, s + 4, s + 2), (s + 3, s + 5, s + 4)])
    uvs.extend([(0.5, 0.0), (1.0, 0.34), (0.0, 0.34), (0.86, 0.70), (0.14, 0.70), (0.5, 1.0)])


def finish_leaves():
    me = bpy.data.meshes.new("ivy_leaves")
    me.from_pydata(LEAF_BATCH["verts"], [], LEAF_BATCH["faces"])
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for li, lp in enumerate(me.loops):
        uvl.data[li].uv = LEAF_BATCH["uvs"][lp.vertex_index]
    obj = bpy.data.objects.new("ivy_leaves", me)
    B.CURRENT_COLL.objects.link(obj)
    me.materials.append(ivy_leaf)
    for p in me.polygons:
        p.use_smooth = True
    obj.parent = bpy.data.objects.get(B.ASSET)


# ===========================================================================
# 1. INDIVIDUAL BEVELED DECK PLANKS, NAILS AND IRON DECK STRAPS
# ===========================================================================
B.set_collection("01_Deck_Planks")
PW = 0.222
n_planks = int((2 * HALF - 0.06) / PW)
x_start = -((n_planks - 1) * PW) / 2
plank_positions = []
for i in range(n_planks):
    xc = x_start + i * PW + R.uniform(-0.006, 0.006)
    pw = PW - 0.026 + R.uniform(-0.010, 0.012)
    ln = WIDTH + R.uniform(-0.05, 0.07)
    th = 0.085 + R.uniform(-0.006, 0.008)
    zc = ztop(xc) - th * 0.5 + R.uniform(-0.004, 0.004)
    mat = oak if R.random() > 0.24 else oak_dark
    B.box(f"deck_plank_{i:02d}", (xc, R.uniform(-0.02, 0.02), zc), (pw, ln, th), mat,
          rot=(R.uniform(-0.008, 0.008), ang(xc) + R.uniform(-0.010, 0.010), R.uniform(-0.006, 0.006)),
          bevel=0.020, segments=2)
    plank_positions.append((xc, ztop(xc)))
    # two hand-forged dome nail heads per plank, set inside the railing line
    for sy in (-1, 1):
        for sx in (-0.045, 0.045):
            nx = xc + sx + R.uniform(-0.006, 0.006)
            ny = sy * (1.23 + R.uniform(-0.035, 0.025))
            B.lathe(f"deck_nail_{i:02d}_{sy}_{sx}", [(0.0, 0.018), (0.011, 0.017), (0.024, 0.008), (0.028, 0.0)], 8, iron,
                    center=(nx, ny, ztop(nx) + R.uniform(-0.002, 0.004)), smooth=True)

# iron straps laid over the decking at the third points
for si, xs in enumerate((-4.33, -2.16, 2.16, 4.33)):
    B.box(f"deck_strap_{si}", (xs, 0, ztop(xs) + 0.010), (0.105, 3.22, 0.022), iron, rot=(0, ang(xs), 0), bevel=0.008)
    for yy in (-1.38, -0.46, 0.46, 1.38):
        B.lathe(f"deck_strap_rivet_{si}_{yy}", [(0.0, 0.014), (0.016, 0.010), (0.022, 0.0)], 8, iron, center=(xs, yy, ztop(xs) + 0.016))

# ===========================================================================
# 2. DECK SUBSTRUCTURE - JOISTS, STRINGERS, CROSS BEAMS
# ===========================================================================
B.set_collection("02_Substructure")
# transverse joists every ~0.56 m
for i in range(23):
    x = -6.16 + i * (12.32 / 22)
    B.box(f"deck_joist_{i:02d}", (x, 0, ztop(x) - 0.263), (0.125, 3.02, 0.115), oak_dark, rot=(0, ang(x), 0), bevel=0.018)
# four longitudinal stringers following the arch
for sy in (-1, 1):
    for yy in (0.48, 1.29):
        nseg = 12
        for k in range(nseg):
            xa = -HALF + 0.10 + k * (2 * HALF - 0.20) / nseg
            xb = xa + (2 * HALF - 0.20) / nseg + 0.015
            pa = Vector((xa, sy * yy, ztop(xa) - 0.085 - 0.085))
            pb = Vector((xb, sy * yy, ztop(xb) - 0.085 - 0.085))
            B.beam(f"deck_stringer_{sy}_{yy}_{k}", pa, pb, 0.155, 0.17, oak_dark, up=(0, 1, 0), bevel=0.020)

# ===========================================================================
# 3. TWO CURVED ARCH RIBS (lamellated timber, iron straps + rivets)
# ===========================================================================
B.set_collection("03_Timber_Ribs")
RIB_Y = 1.05
RIB_SEG = 20
for sy in (-1, 1):
    y = sy * RIB_Y
    prev = None
    for k in range(RIB_SEG + 1):
        x = -6.36 + k * (12.72 / RIB_SEG)
        p = Vector((x, y, ztop(x) - 0.085 - 0.15))
        if prev is not None:
            # extend each glulam segment a little so joints overlap cleanly on the curve
            d = (p - prev).normalized()
            B.beam(f"arch_rib_{sy}_{k:02d}", prev - d * 0.018, p + d * 0.018, 0.30, 0.235, oak, up=(0, 1, 0), bevel=0.028, segments=1)
        prev = p
    # iron straps wrapping each rib at four stations
    for xi, xs in enumerate((-3.9, -1.95, 1.95, 3.9)):
        zc = ztop(xs) - 0.085 - 0.15
        B.box(f"rib_strap_{sy}_{xi}", (xs, sy * (RIB_Y + 0.125), zc), (0.115, 0.030, 0.315), iron, rot=(0, ang(xs), 0), bevel=0.012)
        for dz in (-0.095, 0.095):
            B.sphere_uv(f"rib_rivet_{sy}_{xi}_{dz}", (xs, sy * (RIB_Y + 0.143), zc + dz), (0.024, 0.014, 0.024), iron, segments=8, rings=4)

# ===========================================================================
# 4. STONE VOUSSOIR ARCH RINGS (two segmental arches with projecting keystone)
# ===========================================================================
B.set_collection("04_Voussoir_Arches")
NV = 21
ARCH_SPAN = 4.72
for sy in (-1, 1):
    yc = sy * 1.56
    for i in range(NV):
        u0 = -1 + 2 * i / NV
        u1 = -1 + 2 * (i + 1) / NV
        gap = 0.010
        xa0, xa1 = u0 * ARCH_SPAN + gap, u1 * ARCH_SPAN - gap
        key = (i == NV // 2)
        # top of every voussoir follows the rib soffit; joints are radial wedges
        pts = []
        for xb in (xa0, xa1):
            pts.append((xb, ring_bot(xb)))
        for xb in (xa1, xa0):
            pts.append((xb, rib_top(xb) - 0.006))
        if key:
            pts = [(xa0 - 0.035, ring_bot(xa0) - 0.055), (xa1 + 0.035, ring_bot(xa1) - 0.055),
                   (xa1 + 0.035, rib_top(xa1) - 0.006), (xa0 - 0.035, rib_top(xa0) - 0.006)]
        mat = stone if (i % 3) else stone_b
        B.extrude_poly(f"voussoir_{sy}_{i:02d}", pts, 0.30 if key else 0.26, mat, origin=(0, yc, 0),
                       U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.024, segments=1)
    # carved oak shield + brass leaf emblem set on each face of the keystone
    yf = sy * 1.56 + sy * 0.155
    zk = 0.655
    shield = [(-0.165, 0.155), (0.165, 0.155), (0.185, 0.035), (0.165, -0.070), (0.085, -0.150), (0.0, -0.185), (-0.085, -0.150), (-0.165, -0.070), (-0.185, 0.035)]
    B.extrude_poly(f"emblem_shield_{sy}", shield, 0.052, oak, origin=(0, yf, zk), U=(-sy, 0, 0), V=(0, 0, 1), N=(0, sy, 0), bevel=0.016, segments=1)
    # three-lobed brass leaf carved on the shield
    yb = yf + sy * 0.034
    for li, (dx, dz, rot, sc) in enumerate([(0.0, -0.012, 0.0, 1.0), (-0.060, -0.045, -0.72, 0.68), (0.060, -0.045, 0.72, 0.68)]):
        leaf_pts = [(0.0, -0.085 * sc), (0.046 * sc, -0.025 * sc), (0.040 * sc, 0.035 * sc), (0.0, 0.090 * sc), (-0.040 * sc, 0.035 * sc), (-0.046 * sc, -0.025 * sc)]
        ca, sa = math.cos(rot), math.sin(rot)
        rot_pts = [(dx + p[0] * ca - p[1] * sa, dz + p[0] * sa + p[1] * ca) for p in leaf_pts]
        B.extrude_poly(f"emblem_leaf_{sy}_{li}", rot_pts, 0.020, brass, origin=(0, yb, zk), U=(-sy, 0, 0), V=(0, 0, 1), N=(0, sy, 0), bevel=0.006)
    B.box(f"emblem_vein_{sy}", (0, yb + sy * 0.010, zk - 0.012), (0.012, 0.016, 0.105), brass, bevel=0.004, rot=(0, 0, 0))
    # small iron bosses at the shield corners
    for bx, bz in ((-0.115, 0.085), (0.115, 0.085), (0.0, -0.125)):
        B.sphere_uv(f"emblem_boss_{sy}_{bx}_{bz}", (bx, yb + sy * 0.006, zk + bz), (0.018, 0.012, 0.018), iron, segments=8, rings=4)

# ===========================================================================
# 5. COURSED STONE ABUTMENTS, CORBEL IMPOSTS, APPROACH RAMPS
# ===========================================================================
B.set_collection("05_Stone_Abutments")
for sx in (-1, 1):
    x0, x1 = 4.72, 6.86
    # rubble core
    B.box(f"abutment_core_{sx}", (sx * 5.78, 0.0, 0.215), (2.06, 2.66, 0.43), stone, bevel=0.04)
    # coursed face blocks on both long sides
    for sy in (-1, 1):
        for course in range(3):
            zlo = course * 0.215
            zhi = zlo + 0.215
            # course exists only where the deck soffit is above zhi
            xs = x0 + (0.25 if course == 1 else 0.0)
            while xs < x1 - 0.04:
                bw = R.uniform(0.36, 0.58)
                xe = min(x1, xs + bw)
                if xe - xs < 0.14:
                    break
                if zhi < min(rib_bot(sx * xe), ztop(sx * (xs + xe) / 2) - 0.085) + 0.015:
                    mat = stone if R.random() > 0.32 else stone_b
                    B.box(f"abut_block_{sx}_{sy}_{course}_{xs:.2f}",
                          (sx * (xs + xe) / 2, sy * 1.565 + R.uniform(-0.018, 0.018), (zlo + zhi) / 2 + R.uniform(-0.008, 0.008)),
                          (xe - xs - 0.022, 0.36, 0.205 + R.uniform(-0.014, 0.010)), mat,
                          rot=(0, 0, R.uniform(-0.016, 0.016)), bevel=0.035, segments=2)
                xs = xe
    # stone impost corbels carrying the arch ribs
    for sy in (-1, 1):
        xi = 4.44
        B.box(f"impost_{sx}_{sy}", (sx * xi, sy * RIB_Y, (rib_bot(xi) + 0.01) / 2 - 0.02), (0.42, 0.42, rib_bot(xi) + 0.05), stone, bevel=0.055, segments=2)
        B.box(f"impost_cap_{sx}_{sy}", (sx * xi, sy * RIB_Y, rib_bot(xi) - 0.055), (0.52, 0.50, 0.12), stone_b, bevel=0.04, segments=2)
        B.box(f"impost_plinth_{sx}_{sy}", (sx * xi, sy * RIB_Y, 0.06), (0.56, 0.54, 0.14), stone, bevel=0.045, segments=2)
    # continuous monolithic stone approach ramp from the deck end down to ground
    rslope = (0.02 - ENDZ) / (RAMP_END - HALF)
    xc_ramp = (HALF - 0.04 + RAMP_END + 0.05) / 2
    ramp_len = (RAMP_END + 0.05 - (HALF - 0.04)) / math.cos(math.atan(rslope))
    B.box(f"approach_ramp_{sx}", (sx * xc_ramp, 0.0, zramp(xc_ramp) - 0.105),
          (ramp_len, 3.36, 0.21), stone, rot=(0, -math.atan(rslope), 0), bevel=0.040, segments=2)
    # two shallow raised tread bands set flush into the ramp surface
    for bi, bx in enumerate((7.03, 7.60)):
        B.box(f"approach_band_{sx}_{bi}", (sx * bx, 0.0, zramp(bx) + 0.007),
              (0.060, 3.365, 0.020), stone_b, rot=(0, -math.atan(rslope), 0), bevel=0.008, segments=1)
    # ground sill stone
    B.box(f"ramp_sill_{sx}", (sx * (RAMP_END + 0.10), 0, 0.045), (0.32, 3.42, 0.15), stone, bevel=0.04, segments=2)

# ===========================================================================
# 6. TIMBER TRESTLE: PILES, WALES, CROSS-BRACES AT BOTH ABUTMENTS
# ===========================================================================
B.set_collection("06_Trestle_Piles")
for sx in (-1, 1):
    for sy in (-1, 1):
        pile_xs = (4.98, 5.98)
        for pi, px in enumerate(pile_xs):
            top = ztop(sx * px) - 0.075
            pts = [(sx * px + 0.015 * math.sin(j * 1.2 + pi), sy * 1.89, -0.12 + (top + 0.12) * j / 5) for j in range(6)]
            rads = [0.095, 0.092, 0.090, 0.087, 0.085, 0.082]
            B.tube(f"trestle_pile_{sx}_{sy}_{pi}", pts, rads, 9, oak_dark, uv_tile=1.1)
            B.box(f"pile_cap_{sx}_{sy}_{pi}", (sx * px, sy * 1.89, top + 0.012), (0.24, 0.24, 0.075), iron, bevel=0.02)
            B.lathe(f"pile_shoe_{sx}_{sy}_{pi}", [(0.125, 0.0), (0.13, 0.07), (0.10, 0.11)], 10, iron, center=(sx * px, sy * 1.89, 0.0))
        # longitudinal wale beams clasping the piles
        for wi, wz in enumerate((0.165, 0.50 if sx > 0 else 0.50)):
            if wz > ztop(sx * 4.90) - 0.12:
                continue
            B.box(f"wale_{sx}_{sy}_{wi}", (sx * 5.48, sy * 1.965, wz), (1.96, 0.14, 0.135), oak, bevel=0.026, segments=2)
            for px in (4.98, 5.98):
                for dx in (-0.055, 0.055):
                    B.sphere_uv(f"wale_bolt_{sx}_{sy}_{wi}_{px}_{dx}", (sx * px + dx, sy * 2.045, wz), (0.026, 0.02, 0.026), iron, segments=8, rings=4)
        # X cross-braces between the two piles
        za = 0.085
        zb = min(0.44, ztop(sx * 4.98) - 0.16)
        if zb > za + 0.12:
            B.beam(f"trestle_brace_a_{sx}_{sy}", (sx * 4.98, sy * 1.99, za), (sx * 5.98, sy * 1.99, zb), 0.075, 0.055, oak_dark, bevel=0.016)
            B.beam(f"trestle_brace_b_{sx}_{sy}", (sx * 4.98, sy * 1.99, zb), (sx * 5.98, sy * 1.99, za), 0.075, 0.055, oak_dark, bevel=0.016)
            B.sphere_uv(f"brace_pin_{sx}_{sy}", (sx * 5.48, sy * 2.018, (za + zb) / 2), (0.032, 0.022, 0.032), iron, segments=8, rings=4)
        # short knee braces under the deck edge
        B.beam(f"knee_brace_{sx}_{sy}", (sx * 4.98, sy * 1.90, ztop(sx * 4.98) - 0.42), (sx * 5.42, sy * 1.90, ztop(sx * 5.42) - 0.18), 0.085, 0.08, oak, bevel=0.018)

# ===========================================================================
# 7. RAILINGS: POSTS, FINIALS, TWO RAILS, CROSS-BRACES, LANTERN POSTS
# ===========================================================================
B.set_collection("07_Railings")
POST_XS = [-6.30 + i * 1.05 for i in range(13)]
RAIL_Y = 1.50
lantern_centres = []


def finial(name, base, scale=1.0):
    prof = [(0.045, 0.0), (0.070, 0.025), (0.075, 0.060), (0.050, 0.095), (0.040, 0.125), (0.072, 0.165), (0.080, 0.200), (0.058, 0.245), (0.025, 0.275), (0.0, 0.285)]
    B.lathe(name, [(r * scale, z * scale) for r, z in prof], 10, oak_dark, center=base, smooth=True)


def lantern_post(name, x, y, zb):
    B.box(name + "_shaft", (x, y, zb + 0.47), (0.145, 0.145, 0.94), oak, bevel=0.024, segments=2)
    B.box(name + "_foot", (x, y, zb + 0.055), (0.21, 0.21, 0.11), oak_dark, bevel=0.03, segments=2)
    B.box(name + "_collar", (x, y, zb + 0.72), (0.185, 0.185, 0.075), oak_dark, bevel=0.024)
    B.box(name + "_seat", (x, y, zb + 0.965), (0.30, 0.30, 0.065), oak_dark, bevel=0.024, segments=2)
    B.box(name + "_plate", (x, y, zb + 1.005), (0.23, 0.23, 0.022), iron, bevel=0.008)
    # glowing glass body
    B.box(name + "_glow", (x, y, zb + 1.145), (0.175, 0.175, 0.262), glow, bevel=0.012)
    # four iron corner ribs and top/bottom frames
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(f"{name}_frame_{sx}_{sy}", (x + sx * 0.094, y + sy * 0.094, zb + 1.145), (0.024, 0.024, 0.278), iron, bevel=0.006)
            B.box(f"{name}_diag_{sx}_{sy}", (x + sx * 0.094, y + sy * 0.094, zb + 1.145), (0.014, 0.014, 0.30), iron, rot=(sy * 0.64, sx * 0.0, 0), bevel=0.004)
    for zz in (zb + 1.007, zb + 1.283):
        for sy in (-1, 1):
            B.box(f"{name}_railx_{sy}_{zz}", (x, y + sy * 0.094, zz), (0.208, 0.024, 0.026), iron, bevel=0.006)
            B.box(f"{name}_raily_{sy}_{zz}", (x + sy * 0.094, y, zz), (0.024, 0.208, 0.026), iron, bevel=0.006)
    # hipped iron cap with brass finial
    B.lathe(name + "_roof", [(0.225, 0.0), (0.215, 0.020), (0.150, 0.060), (0.065, 0.150), (0.030, 0.190), (0.0, 0.195)], 4, iron, center=(x, y, zb + 1.295), smooth=False, start_angle=PI / 4)
    B.lathe(name + "_finial", [(0.0, 0.0), (0.028, 0.012), (0.040, 0.045), (0.028, 0.078), (0.050, 0.105), (0.030, 0.140), (0.0, 0.155)], 10, brass, center=(x, y, zb + 1.48), smooth=True)
    # scrolled iron bracket arm holding a small side ring
    arc = [(x, y + sy * 0.0, zb + 0.86)]
    for k in range(1, 6):
        a = k / 5 * PI * 0.5
        arc.append((x + 0.0, y + (0.19 * math.sin(a)) * 1.0, zb + 0.86 + 0.15 * (1 - math.cos(a))))
    # small scroll under the lantern seat on the outer side
    sy = 1 if y > 0 else -1
    scroll = [(x, y + sy * 0.105, zb + 0.72), (x, y + sy * 0.19, zb + 0.70), (x, y + sy * 0.24, zb + 0.76), (x, y + sy * 0.22, zb + 0.84), (x, y + sy * 0.16, zb + 0.86), (x, y + sy * 0.135, zb + 0.82)]
    B.tube(name + "_scroll", scroll, [0.022, 0.021, 0.019, 0.017, 0.015, 0.012], 6, iron)
    lantern_centres.append((x, y, zb + 1.145))


for sx in (-1, 1):
    for sy in (-1, 1):
        y = sy * RAIL_Y
        for i, x in enumerate(POST_XS):
            zb = ztop(x)
            is_lantern = (i == 0 or i == 12)
            if is_lantern:
                lantern_post(f"lantern_post_{sx}_{sy}_{i}", x, y, zb)
                continue
            # vertical railing post, slightly irregular hand-hewn widths
            B.box(f"rail_post_{sx}_{sy}_{i:02d}", (x, y, zb + 0.475), (0.108, 0.108, 0.93), oak if i % 3 else oak_dark, rot=(0, 0, R.uniform(-0.025, 0.025)), bevel=0.018)
            B.box(f"rail_post_base_{sx}_{sy}_{i:02d}", (x, y, zb + 0.065), (0.165, 0.165, 0.115), oak_dark, bevel=0.024)
            B.box(f"rail_post_collar_{sx}_{sy}_{i:02d}", (x, y, zb + 0.86), (0.145, 0.145, 0.060), oak_dark, bevel=0.018)
            finial(f"rail_finial_{sx}_{sy}_{i:02d}", (x, y, zb + 0.95), R.uniform(0.94, 1.06))
            # iron pegs through post / rails
            for pz in (zb + 0.50, zb + 0.84):
                B.sphere_uv(f"rail_peg_{sx}_{sy}_{i:02d}_{pz}", (x, y + sy * 0.056, pz), (0.022, 0.012, 0.022), iron, segments=8, rings=4)
        # continuous top and mid rails, one beveled member per bay
        for i in range(len(POST_XS) - 1):
            xa, xb = POST_XS[i], POST_XS[i + 1]
            B.beam(f"handrail_{sx}_{sy}_{i:02d}", (xa, y, ztop(xa) + 0.885), (xb, y, ztop(xb) + 0.885), 0.120, 0.085, oak, up=(0, 0, 1), bevel=0.024, segments=2)
            B.beam(f"midrail_{sx}_{sy}_{i:02d}", (xa, y, ztop(xa) + 0.50), (xb, y, ztop(xb) + 0.50), 0.065, 0.065, oak_dark, up=(0, 0, 1), bevel=0.016)
            # cross-braces in the lower panel
            B.beam(f"xbrace_a_{sx}_{sy}_{i:02d}", (xa + 0.04, sy * 1.524, ztop(xa) + 0.155), (xb - 0.04, sy * 1.524, ztop(xb) + 0.455), 0.050, 0.038, oak_dark, up=(0, 1, 0), bevel=0.012)
            B.beam(f"xbrace_b_{sx}_{sy}_{i:02d}", (xa + 0.04, sy * 1.540, ztop(xa) + 0.455), (xb - 0.04, sy * 1.540, ztop(xb) + 0.155), 0.050, 0.038, oak_dark, up=(0, 1, 0), bevel=0.012)

# ===========================================================================
# 8. MOSS, LICHEN PATCHES AND TRAILING IVY
# ===========================================================================
B.set_collection("08_Moss_Ivy")
mi = 0
# moss cushions on voussoir crowns, abutment tops and rail feet
moss_spots = []
for sy in (-1, 1):
    for x in (-4.05, -2.65, -1.15, 1.25, 2.9, 4.1):
        moss_spots.append(((x + R.uniform(-0.1, 0.1), sy * (1.575 + R.uniform(-0.05, 0.03)), rib_bot(x) + 0.035), (R.uniform(0.16, 0.28), R.uniform(0.10, 0.16), R.uniform(0.035, 0.065))))
    for x in (5.15, 5.65, 6.25, 6.62):
        moss_spots.append(((x * (1 if sy > 0 else 1), sy * 1.615, ztop(min(x, 6.5)) - 0.085 - 0.045), (R.uniform(0.15, 0.25), R.uniform(0.10, 0.16), R.uniform(0.035, 0.055))))
for (x, y, z), (a, b, c) in moss_spots:
    # keep both signs of x represented on both abutment faces
    for sx in (-1, 1):
        if abs(x) > 4.9 and ((x > 0) != (sx > 0)):
            continue
        xx = sx * abs(x)
        if abs(x) > 4.9:
            zz = ztop(min(abs(x), 6.5)) - 0.085 - 0.03
        else:
            zz = z
        B.ico_blob(f"moss_cushion_{mi:02d}", (xx + R.uniform(-0.05, 0.05), y + R.uniform(-0.02, 0.02), zz), (a, b, c), 9000 + mi, moss if mi % 3 else moss_light, subdiv=1, amount=0.36, smooth=True, flat_bottom=-c * 0.4)
        mi += 1
# moss tucked along outer deck plank edges
for i, x in enumerate([-5.6, -4.2, -3.1, 2.2, 3.6, 5.3]):
    sy = 1 if i % 2 else -1
    B.ico_blob(f"moss_deck_{i}", (x + R.uniform(-0.3, 0.3), sy * R.uniform(1.48, 1.58), ztop(x) + 0.015), (R.uniform(0.12, 0.22), R.uniform(0.055, 0.085), 0.028), 9100 + i, moss, subdiv=1, amount=0.4, smooth=True, flat_bottom=-0.015)


def ivy_vine(name, ctrl, leaf_count, leaf_len, seed, normal=(0, 1, 0)):
    rr = random.Random(seed)
    pts = [Vector(p) for p in ctrl]
    normal = Vector(normal).normalized()
    # densify control polyline by Catmull-like linear subdivision
    dense = []
    for i in range(len(pts) - 1):
        for k in range(4):
            dense.append(pts[i].lerp(pts[i + 1], k / 4))
    dense.append(pts[-1])
    rad = [0.038 * (1 - 0.82 * (i / (len(dense) - 1)) ** 0.85) + 0.006 for i in range(len(dense))]
    B.tube(name + "_vine", dense, rad, 6, vine_mat, uv_tile=0.8)
    # leaves alternate along the vine, facing away from the mounting surface
    for n in range(leaf_count):
        t = (n + rr.uniform(0.1, 0.9)) / leaf_count
        fi = t * (len(dense) - 1)
        i0 = min(len(dense) - 2, int(fi))
        p = dense[i0].lerp(dense[i0 + 1], fi - i0)
        side = 1 if n % 2 else -1
        tang = (dense[i0 + 1] - dense[i0]).normalized()
        out = Vector((-tang.z, 0, tang.x)).normalized() * side * 0.8 + Vector((rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3), rr.uniform(-0.25, 0.25)))
        pos = p + normal * rr.uniform(0.03, 0.07)
        d = (out + normal * 0.35 + Vector((0, 0, -0.2))).normalized()
        ln = leaf_len * rr.uniform(0.75, 1.2)
        ivy_leaf_blade(pos, d, normal, ln, ln * rr.uniform(0.75, 0.95), roll=rr.uniform(-0.6, 0.6))


# vines climbing the +Y abutment, trailing from +Y handrail, and on the -Y abutment
ivy_vine("ivy_plus_abut", [(-5.58, 1.752, 0.02), (-5.46, 1.752, 0.17), (-5.54, 1.752, 0.33), (-5.42, 1.752, 0.47), (-5.33, 1.752, 0.57), (-5.26, 1.69, 0.67), (-5.25, 1.575, 0.82), (-5.25, 1.575, 1.02), (-5.25, 1.575, 1.20), (-5.25, 1.56, 1.34)], 34, 0.13, 471, normal=(0, 1, 0.18))
ivy_vine("ivy_minus_abut", [(5.52, -1.752, 0.02), (5.40, -1.752, 0.17), (5.47, -1.752, 0.32), (5.33, -1.752, 0.46), (5.26, -1.69, 0.58), (5.25, -1.575, 0.74), (5.25, -1.575, 0.92), (5.25, -1.575, 1.10), (5.25, -1.575, 1.28)], 28, 0.125, 472, normal=(0, -1, 0.18))
ivy_vine("ivy_minus_rail", [(2.72, -1.555, 1.925), (3.10, -1.555, 1.895), (3.45, -1.555, 1.86), (3.82, -1.555, 1.81), (4.02, -1.555, 1.78), (4.15, -1.555, 1.75), (4.20, -1.552, 1.66), (4.20, -1.552, 1.46), (4.20, -1.552, 1.24)], 26, 0.12, 473, normal=(0, -1, 0.12))
finish_leaves()

# ===========================================================================
# 9. SAVE / EXPORT / RENDER
# ===========================================================================
stats = B.asset_stats()
print("SOURCE STATS", json.dumps(stats), flush=True)
src = B.save_source(NAME)
export_stats, glb_path = B.export_glb(NAME)
export_stats["source_stats"] = stats
B.write_stats(NAME, export_stats)
print("EXPORT STATS", json.dumps(export_stats), flush=True)

PHASE2 = HERE.parent
(PHASE2 / "sources").mkdir(parents=True, exist_ok=True)
shutil.copy2(src, PHASE2 / "sources" / f"{NAME}.blend")
shutil.copy2(B.SOURCES / f"{NAME}_stats.json", PHASE2 / "sources" / f"{NAME}_stats.json")

# render plates (camera views chosen to show +Y face, underside and stonework)
views = [
    {"name": "hero", "pos": (10.2, 13.6, 5.1), "target": (0.0, 0.15, 0.95), "lens": 40, "samples": 32},
    {"name": "underside_brook", "pos": (-7.8, 9.2, 0.55), "target": (0.0, 0.0, 0.55), "lens": 30, "samples": 28},
    {"name": "entry_detail", "pos": (9.3, 5.6, 2.25), "target": (5.2, 1.1, 0.85), "lens": 46, "samples": 28},
]
B.stage_and_render(NAME, views, ground_color=(0.20, 0.30, 0.13), sky=(0.40, 0.50, 0.66), exposure=0.10, sun_energy=3.2, ground_z=-0.015)
(PHASE2 / "renders").mkdir(parents=True, exist_ok=True)
for p in list(B.RENDERS.glob(f"{NAME}_*.png")):
    shutil.copy2(p, PHASE2 / "renders" / p.name)
    p.unlink()
print("BRIDGE DONE", json.dumps(export_stats), flush=True)
