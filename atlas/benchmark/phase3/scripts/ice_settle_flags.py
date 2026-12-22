"""Phase 3 Ice heraldry: Phase3_IceFlag (district flag on a pole) and Phase3_IceBanner (wall-mount great banner).

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_settle_flags.py -- [flag|banner]
Both assets use closed, sculpted double-layer cloth with modelled hems, stitched seams, wind folds,
snowflake/rune heraldry on BOTH sides, and real pole/rod hardware with rings and halyard.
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


def mats():
    M = {}
    M["cloth"] = L.pbr3("p3_heraldic_midnight_weave", "iglacie_cloth", uv_tile=0.85, rough=0.86, normal_strength=1.0, double_sided=True)
    M["white"] = B.flat("p3_heraldic_snow_linen", (0.82, 0.88, 0.93), rough=0.84, double_sided=True)
    M["cyan"] = B.flat("p3_heraldic_glacier_cyan", (0.055, 0.34, 0.58), rough=0.80, double_sided=True)
    M["blue"] = B.flat("p3_heraldic_cobalt", (0.025, 0.135, 0.40), rough=0.84, double_sided=True)
    M["deep"] = B.flat("p3_heraldic_abyss_navy", (0.012, 0.035, 0.11), rough=0.88, double_sided=True)
    M["silver"] = B.flat("p3_heraldic_silver_thread", (0.68, 0.80, 0.87), rough=0.26, metal=0.70)
    M["silver_dim"] = B.flat("p3_heraldic_pewter_thread", (0.36, 0.48, 0.56), rough=0.36, metal=0.55)
    M["gem"] = B.flat("p3_heraldic_ice_sapphire", (0.34, 0.80, 0.96), rough=0.12, emit_color=(0.10, 0.58, 1.0), emit_strength=1.1, coat=0.6)
    M["pole"] = B.flat("p3_heraldic_snowstone_pole", (0.34, 0.45, 0.54), rough=0.38, metal=0.38, coat=0.12)
    M["pole_light"] = B.flat("p3_heraldic_frosted_pole_edge", (0.62, 0.74, 0.82), rough=0.34, metal=0.32)
    M["iron"] = B.flat("p3_heraldic_forged_iron", (0.035, 0.048, 0.065), rough=0.48, metal=0.72)
    M["brass"] = B.flat("p3_heraldic_aged_brass", (0.50, 0.38, 0.20), rough=0.34, metal=0.72)
    M["rock"] = B.flat("p3_heraldic_dark_stone", (0.065, 0.085, 0.115), rough=0.76)
    M["rock_light"] = B.flat("p3_heraldic_stone_edge", (0.20, 0.26, 0.33), rough=0.72)
    M["ice_pale"] = B.flat("p3_heraldic_pale_ice", (0.50, 0.76, 0.90), rough=0.15, metal=0.03, coat=0.5)
    M["ice_mid"] = B.flat("p3_heraldic_mid_ice", (0.13, 0.39, 0.63), rough=0.18, coat=0.45)
    M["rope"] = B.flat("p3_heraldic_halyard_hemp", (0.52, 0.43, 0.28), rough=0.88)
    M["snow"] = B.flat("p3_heraldic_snow_cap", (0.78, 0.86, 0.92), rough=0.84)
    return M


class Cloth:
    """Parametric thick cloth panel: fn(u,v)->Vector (mid surface), u,v in [0,1]."""

    def __init__(self, fn, thick=0.05):
        self.fn = fn
        self.thick = thick
        self._cache = {}

    def mid(self, u, v):
        return Vector(self.fn(u, v))

    def normal(self, u, v):
        e = 0.004
        du = self.mid(min(1, u + e), v) - self.mid(max(0, u - e), v)
        dv = self.mid(u, min(1, v + e)) - self.mid(u, max(0, v - e))
        n = du.cross(dv)
        if n.length < 1e-9:
            n = Vector((0, 1, 0))
        n.normalize()
        if n.y < 0:
            n = -n
        return n

    def at(self, u, v, h=0.0):
        return self.mid(u, v) + self.normal(u, v) * h

    def mesh(self, name, mat, cols=17, rows=25):
        us = [i / (cols - 1) for i in range(cols)]
        vs = [j / (rows - 1) for j in range(rows)]
        verts = []
        for h in (self.thick * 0.5, -self.thick * 0.5):
            for v in vs:
                for u in us:
                    verts.append(tuple(self.at(u, v, h)))
        n = cols * rows
        faces = []
        for j in range(rows - 1):
            for i in range(cols - 1):
                a = j * cols + i
                b, c, d = a + 1, a + cols + 1, a + cols
                faces.append((a, b, c, d))
                faces.append((n + d, n + c, n + b, n + a))
        # stitch four edges
        for i in range(cols - 1):
            a, b = i, i + 1
            faces.append((a, n + a, n + b, b))
            a, b = (rows - 1) * cols + i, (rows - 1) * cols + i + 1
            faces.append((b, n + b, n + a, a))
        for j in range(rows - 1):
            a, b = j * cols, (j + 1) * cols
            faces.append((b, a, n + a, n + b))
            a, b = j * cols + cols - 1, (j + 1) * cols + cols - 1
            faces.append((a, b, n + b, n + a))
        obj = B.mesh_obj(name, verts, faces, mat, smooth=True)
        return obj


def strip(cloth, name, vlo, vhi, u0, u1, mat, cols=12, rows=3, h=None, inset=0.018):
    """Sewn colour-block panel conforming to cloth (both sides), with vlo(u), vhi(u) callables."""
    h = cloth.thick * 0.5 + inset if h is None else h
    verts, faces = [], []
    for side in (1, -1):
        base = len(verts)
        for j in range(rows):
            fv = j / (rows - 1)
            for i in range(cols):
                u = u0 + (u1 - u0) * i / (cols - 1)
                v = vlo(u) + (vhi(u) - vlo(u)) * fv
                verts.append(tuple(cloth.at(u, v, side * h)))
        for j in range(rows - 1):
            for i in range(cols - 1):
                a = base + j * cols + i
                b, c, d = a + 1, a + cols + 1, a + cols
                faces.append((a, b, c, d) if side > 0 else (d, c, b, a))
    # connect outer borders (front/back) so strips are closed thin plates
    for i in range(cols - 1):
        a, b = i, i + 1
        faces.append((a, b, len(verts) // 2 + b, len(verts) // 2 + a))
        a, b = (rows - 1) * cols + i, (rows - 1) * cols + i + 1
        faces.append((len(verts) // 2 + a, len(verts) // 2 + b, b, a))
    for j in range(rows - 1):
        a, b = j * cols, (j + 1) * cols
        faces.append((len(verts) // 2 + a, len(verts) // 2 + b, b, a))
        a, b = j * cols + cols - 1, (j + 1) * cols + cols - 1
        faces.append((a, b, len(verts) // 2 + b, len(verts) // 2 + a))
    return B.mesh_obj(name, verts, faces, mat, smooth=True)


def conform_tube(cloth, name, uvpts, radius, mat, h=0.0, sides=4, smooth=True, closed=False):
    pts = [tuple(cloth.at(u, v, h)) for u, v in uvpts]
    return B.tube(name, pts, radius, sides, mat, smooth=smooth, closed=closed)


def cloth_star(cloth, prefix, u0, v0, ru, rv, mat, h=0.040, thick=0.026, arms=6, branches=True, ring_R=1.14, gem=None, side=1, radius=None, gem_len=0.11, gem_rad=0.06, core=None):
    """Embroidered / embossed snowflake-rune crest conforming exactly to the cloth surface."""
    base_h = side * (cloth.thick * 0.5 + h)
    a_rad = radius or 0.034
    cen = cloth.at(u0, v0, base_h)

    def P(du, dv, extra=0.0):
        return cloth.at(u0 + du * ru, v0 + dv * rv, base_h + side * extra)

    for k in range(arms):
        a = TAU * k / arms + PI / 2
        c, s = math.cos(a), math.sin(a)
        pts = [tuple(P(c * t, s * t, thick * (0.35 if 0 < t < 1 else 0.0))) for t in (0.10, 0.55, 1.0)]
        B.tube(f"{prefix}_arm_{k}", pts, [a_rad, a_rad * 0.96, a_rad * 0.55], 4, mat, smooth=True)
        if branches:
            for t, ln, ang in ((0.46, 0.30, 0.95), (0.74, 0.19, 0.92)):
                for sg in (-1, 1):
                    m = (c * t, s * t)
                    ca, sa = math.cos(a + sg * ang), math.sin(a + sg * ang)
                    pts = [tuple(P(m[0], m[1], 0.0)), tuple(P(m[0] + ca * ln, m[1] + sa * ln, -side * thick * 0.15))]
                    B.tube(f"{prefix}_twig_{k}_{t}_{sg}", pts, [a_rad * 0.72, a_rad * 0.34], 3, mat, smooth=True)
    if ring_R:
        pts = [(u0 + math.cos(TAU * i / 22) * 0.5 * ring_R, v0 + math.sin(TAU * i / 22) * 0.5 * ring_R) for i in range(22)]
        # ring passed through P in normalised radial space -> use ellipse of half extents 0.5*ring_R
        ring_pts = [tuple(cloth.at(u0 + math.cos(TAU * i / 16) * ring_R * ru, v0 + math.sin(TAU * i / 16) * ring_R * rv, base_h)) for i in range(16)]
        B.tube(f"{prefix}_ring", ring_pts, a_rad * 0.64, 4, mat, smooth=True, closed=True)
    if core is not None:
        pts = [tuple(P(math.cos(PI / 4 + q * PI / 2) * 0.17, math.sin(PI / 4 + q * PI / 2) * 0.17, thick * 0.2)) for q in range(4)]
        # conforming diamond: two pyramids front/back
        top_pt = tuple(P(0, 0, thick * 0.9))
        vs = pts + [top_pt]
        fs = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]
        B.mesh_obj(f"{prefix}_core", vs, fs, core, smooth=False)
    if gem is not None:
        n = cloth.normal(u0, v0) * side
        B.crystal(f"{prefix}_gem", tuple(cloth.at(u0, v0, base_h + thick * 0.35)), tuple(n), gem_len, gem_rad, 6, gem, seed=9100 + int(u0 * 997), twist=0.3, rough=0.16, flat=False)


def tassel(prefix, top, length, mat_body, mat_tie, threads=4, radius=0.034, s=1.0):
    p = Vector(top)
    B.sphere_uv(prefix + "_bead", tuple(p), (0.050 * s, 0.050 * s, 0.055 * s), mat_tie, segments=8, rings=5)
    B.tube(prefix + "_neck", [tuple(p + Vector((0, 0, -0.045 * s))), tuple(p + Vector((0, 0, -0.075 * s)))], [0.036 * s, 0.055 * s], 5, mat_body, smooth=True)
    for k in range(threads):
        a = TAU * k / threads + 0.3
        off = Vector((math.cos(a) * 0.035 * s, math.sin(a) * 0.035 * s, 0))
        p1 = p + Vector((0, 0, -0.070 * s)) + off * 0.8
        p3 = p + Vector((math.cos(a) * 0.040 * s + 0.012, math.sin(a) * 0.040 * s, -length))
        B.tube(f"{prefix}_thread_{k}", [tuple(p1), tuple(p3)], [0.023 * s, 0.011 * s], 4, mat_body, smooth=True)


# ===========================================================================
# PHASE3_ICEFLAG - district flag on a 4.85 m snow-stone pole
# ===========================================================================
def build_flag():
    NAME = "Phase3_IceFlag"
    L.init(NAME, seed=6111, samples=36)
    M = mats()
    rr = random.Random(6121)

    # ---- pole and pedestal -------------------------------------------------
    B.set_collection("01_Pole_Base")
    B.lathe("flag_base_lower", [(0.47, -0.05), (0.50, 0.06), (0.45, 0.15), (0.36, 0.21), (0.0, 0.21)], 10, M["rock"], center=(0, 0, 0), smooth=False, start_angle=PI / 10)
    # individual chamfered stone blocks around the lower plinth
    for k in range(8):
        a = TAU * k / 8 + PI / 8
        B.box(f"flag_base_stone_{k}", (math.cos(a) * 0.43, math.sin(a) * 0.43, 0.13), (0.37, 0.24, 0.24), M["rock_light"] if k % 3 == 0 else M["rock"], rot=(0, 0, a + PI / 2), bevel=0.055, segments=2)
    B.lathe("flag_base_step", [(0.36, 0.21), (0.36, 0.28), (0.28, 0.34), (0.21, 0.42), (0.19, 0.47)], 10, M["pole"], center=(0, 0, 0), smooth=False, start_angle=PI / 10)
    L.snow_drift("flag_base_snow_a", (0.27, 0.27, 0.235), (0.33, 0.30, 0.13), 6130, [M["snow"]], 0.24, 2, 0.35)
    L.snow_drift("flag_base_snow_b", (-0.30, -0.15, 0.235), (0.28, 0.35, 0.11), 6131, [M["snow"]], 0.24, 1, 0.35)
    for k in range(3):
        a = PI * 0.15 + k * 2.2
        B.crystal(f"flag_base_shard_{k}", (math.cos(a) * 0.46, math.sin(a) * 0.46, 0.12), (math.cos(a) * 0.65, math.sin(a) * 0.65, 0.75), 0.28 + 0.06 * (k % 2), 0.085, 5,
                  M["ice_pale"] if k % 2 else M["ice_mid"], seed=6134 + k, twist=0.3, rough=0.2)
    # tapered snow-stone shaft
    B.tube("flag_pole_shaft", [(0, 0, 0.40), (0, 0, 0.95), (0, 0, 1.70), (0, 0, 2.55), (0, 0, 3.35), (0, 0, 4.05), (0, 0, 4.60), (0, 0, 4.82)],
           [0.098, 0.090, 0.084, 0.078, 0.072, 0.066, 0.060, 0.052], 10, M["pole"], smooth=False, twist=0.025)
    # frosted metal banding and collars
    for k, (zz, ro) in enumerate([(0.50, 0.118), (0.72, 0.112), (1.30, 0.106), (2.10, 0.098), (3.20, 0.084), (4.05, 0.078), (4.58, 0.074)]):
        B.lathe(f"flag_pole_collar_{k}", [(ro - 0.020, 0.0), (ro, 0.022), (ro, 0.070), (ro - 0.020, 0.092)], 10, M["brass"] if k in (0, 3, 6) else M["iron"], center=(0, 0, zz), smooth=False)
    B.lathe("flag_pole_top_capital", [(0.058, 0.0), (0.105, 0.035), (0.118, 0.110), (0.075, 0.165), (0.060, 0.220)], 10, M["brass"], center=(0, 0, 4.82), smooth=False)
    B.crystal("flag_pole_finial", (0.0, 0.0, 5.02), (0.0, 0.0, 1.0), 0.36, 0.085, 6, M["ice_pale"], seed=6140, twist=0.3, rough=0.18, flat=True)
    B.crystal("flag_pole_finial_core", (0.0, 0.0, 4.96), (0.0, 0.0, 1.0), 0.26, 0.045, 6, M["gem"], seed=6141, twist=0.35, rough=0.2)

    # ---- crossarm, bracket, finials, rings and halyard ---------------------
    B.set_collection("02_Crossarm_Hardware")
    AZ = 4.30
    arm_pts = [(-0.24, 0, AZ + 0.05), (-0.08, 0, AZ + 0.03), (0.18, 0, AZ), (0.72, 0, AZ - 0.015), (1.30, 0, AZ - 0.025), (1.84, 0, AZ - 0.03), (2.02, 0, AZ - 0.02)]
    B.tube("flag_crossarm", arm_pts, [0.050, 0.069, 0.072, 0.064, 0.058, 0.052, 0.040], 9, M["pole"], smooth=True, twist=0.04)
    for k, xx in enumerate((0.50, 0.78, 1.06, 1.34, 1.62, 1.88)):
        # forged hanger rings around the crossarm
        L.circle_tube(f"flag_hanger_ring_{k}", (xx, 0, AZ - 0.028 - 0.004 * k), (0, 1, 0.0), (0, 0, 1), 0.070, 0.017, M["brass"], segments=10, sides=4)
        # fabric loops (short straps) connecting cloth top to each ring
        B.tube(f"flag_hanger_loop_{k}", [(xx, 0.0, AZ - 0.095), (xx + 0.006, 0.0, AZ - 0.052), (xx, 0.0, AZ - 0.012), (xx - 0.006, 0.0, AZ - 0.052), (xx, 0.0, AZ - 0.095)],
               [0.016, 0.021, 0.022, 0.021, 0.016], 4, M["blue"], smooth=True)
    for s, xx, d in ((-1, -0.24, (-1, 0, 0)), (1, 2.02, (1, 0, 0))):
        B.crystal(f"flag_crossarm_finial_{s}", (xx, 0, AZ + (0.05 if s < 0 else -0.02)), d, 0.24, 0.070, 6, M["ice_pale"] if s > 0 else M["brass"], seed=6150 + s, twist=0.3, rough=0.2)
    # bracket socket wrapping the mast + curved support brace
    B.lathe("flag_arm_socket", [(0.080, 0.0), (0.116, 0.035), (0.116, 0.170), (0.080, 0.205)], 10, M["brass"], center=(0, 0, AZ - 0.085), smooth=False)
    B.tube("flag_arm_brace", [(0.055, 0.04, AZ - 0.72), (0.20, 0.05, AZ - 0.60), (0.40, 0.045, AZ - 0.34), (0.52, 0.025, AZ - 0.10), (0.52, 0.0, AZ - 0.045)],
           [0.030, 0.036, 0.036, 0.032, 0.028], 7, M["iron"], smooth=True)
    B.tube("flag_arm_brace_second", [(0.055, -0.03, AZ - 0.54), (0.20, -0.03, AZ - 0.44), (0.40, -0.02, AZ - 0.25), (0.52, -0.005, AZ - 0.07)],
           [0.024, 0.028, 0.026, 0.018], 6, M["brass"], smooth=True)
    # halyard rope: down the front-left of the mast with a slight wind bow, wraps at the cleat
    B.set_collection("03_Halyard_Cleat")
    hal = [(-0.055, 0.070, AZ - 0.06), (-0.070, 0.082, 3.70), (-0.050, 0.098, 3.05), (-0.070, 0.086, 2.35), (-0.050, 0.094, 1.70), (-0.055, 0.085, 1.36)]
    B.tube("flag_halyard_rope", hal, [0.024, 0.025, 0.026, 0.025, 0.025, 0.024], 6, M["rope"], smooth=True, twist=0.25)
    B.tube("flag_halyard_tail", [(-0.055, 0.085, 1.35), (-0.10, 0.13, 1.22), (-0.06, 0.18, 1.06), (-0.035, 0.10, 0.93)], [0.024, 0.024, 0.023, 0.020], 6, M["rope"], smooth=True, twist=0.25)
    B.sphere_uv("flag_halyard_stopper", (-0.055, 0.085, 1.40), (0.048, 0.046, 0.052), M["brass"], segments=10, rings=6)
    B.box("flag_cleat_plate", (0.0, 0.095, 1.25), (0.13, 0.045, 0.34), M["iron"], bevel=0.022, segments=2)
    for k, zz in enumerate((1.17, 1.31)):
        B.tube(f"flag_cleat_horn_{k}", [(-0.11, 0.125, zz - 0.02), (-0.04, 0.135, zz), (0.04, 0.135, zz), (0.11, 0.125, zz + 0.025)], [0.027, 0.036, 0.036, 0.024], 7, M["brass"], smooth=True)
    for k, zz in enumerate((1.20, 1.26, 1.32)):
        L.circle_tube(f"flag_cleat_wrap_{k}", (0.0, 0.125, zz), (1, 0, 0), (0, 0, 1), 0.058, 0.015, M["rope"], segments=12, sides=5)

    # ---- sculpted double-layer swallowtail flag ----------------------------
    B.set_collection("04_Flag_Cloth")
    X0, ZTOP, W, H, NOTCH = 0.47, 4.205, 1.40, 2.16, 0.44

    def flag_fn(u, v):
        notch = NOTCH * (1.0 - abs(2 * u - 1)) ** 1.05
        length = H - notch
        amp = 0.034 + 0.155 * (u ** 1.15) * (0.38 + 0.62 * v)
        fold = math.sin(u * 7.4 - v * 2.6 + 0.35) + 0.32 * math.sin(u * 13.2 + v * 5.2 + 1.1)
        y = 0.022 + amp * fold + 0.030 * v * math.sin(u * 4.6 + 0.5)
        x = X0 + u * W + (0.020 * math.sin(v * 5.5 + u * 2.2) + 0.012 * v) * u
        z = ZTOP - length * v - 0.035 * u * (0.4 + 0.6 * v)
        return (x, y, z)
    cloth = Cloth(flag_fn, thick=0.050)
    cloth.mesh("flag_cloth_main", M["cloth"], cols=16, rows=24)

    # colour blocking: snow-white top band, cobalt field band and cyan chevron
    strip(cloth, "flag_band_top_white", lambda u: 0.030 + 0.012 * (1 - u), lambda u: 0.118 + 0.012 * (1 - u), 0.0, 1.0, M["white"], cols=10)
    strip(cloth, "flag_band_blue", lambda u: 0.125, lambda u: 0.205, 0.0, 1.0, M["blue"], cols=6, rows=2)
    strip(cloth, "flag_chevr_on_cyan", lambda u: 0.790 + 0.090 * abs(2 * u - 1), lambda u: 0.845 + 0.088 * abs(2 * u - 1), 0.0, 1.0, M["cyan"], cols=10)
    strip(cloth, "flag_chevr_on_white", lambda u: 0.878 + 0.078 * abs(2 * u - 1), lambda u: 0.935 + 0.070 * abs(2 * u - 1), 0.0, 1.0, M["white"], cols=10)
    strip(cloth, "flag_chevr_on_blue", lambda u: 0.865, lambda u: 0.878, 0.0, 1.0, M["deep"], cols=2, rows=2)

    # stitched hems and seams: thick silver edge braid + tone-on-tone vertical seams, all protruding both sides
    B.set_collection("05_Hems_Seams")
    for name, uu in (("hoist", 0.014), ("fly", 0.986)):
        pts = [(uu, i / 12) for i in range(13)]
        conform_tube(cloth, f"flag_hem_{name}", pts, 0.037, M["silver"], h=0.0, sides=4)
    for j, vv in enumerate((0.992,)):
        pts = [(i / 14, vv) for i in range(15)]
        conform_tube(cloth, "flag_hem_bottom", pts, 0.034, M["silver"], h=0.0, sides=4)
    pts = [(i / 13, 0.014) for i in range(14)]
    conform_tube(cloth, "flag_hem_top_header", pts, 0.048, M["cloth"], h=0.0, sides=5)
    conform_tube(cloth, "flag_hem_top_piping", [(i / 13, 0.025) for i in range(14)], 0.016, M["silver_dim"], h=0.040, sides=4)
    for si, uu in enumerate((0.25, 0.5, 0.75)):
        pts = [(uu + 0.004 * math.sin(v * 9 + si), v) for v in [i / 10 for i in range(11)]]
        conform_tube(cloth, f"flag_vertical_seam_{si}", pts, 0.030, M["silver_dim"] if si != 1 else M["cyan"], h=0.0, sides=4)
    # a line of topstitching just inside the fly and hoist hems
    for name, uu in (("hoist_in", 0.050), ("fly_in", 0.950)):
        conform_tube(cloth, f"flag_topstitch_{name}", [(uu, 0.10 + 0.86 * i / 8) for i in range(9)], 0.011, M["white"], h=0.040, sides=3)

    # silver snowflake-rune crest on both faces, conforming to the folds
    B.set_collection("06_Snowflake_Crest")
    for side, tag in ((1, "front"), (-1, "back")):
        cloth_star(cloth, f"flag_crest_{tag}", 0.50, 0.445, 0.415, 0.300, M["silver"], h=0.036, thick=0.030, arms=6, branches=True, ring_R=1.12,
                   gem=M["gem"], side=side, radius=0.036, gem_len=0.12, gem_rad=0.068, core=M["blue"])
        # four-point compass rune bar underneath, three diamond runes stacked
        for qi, vv in enumerate((0.665, 0.735, 0.805)):
            u0, v0 = 0.50, vv + 0.065 * (0)  # keep within main field; shift slightly for chevrons
            v0 = vv - 0.065 if vv > 0.68 else vv
            for sg in (-1, 1):
                pts = [tuple(cloth.at(u0 + sg * t, v0, side * (cloth.thick * 0.5 + 0.032))) for t in (0.025, 0.070, 0.110)]
                B.tube(f"flag_rune_bar_{tag}_{qi}_{sg}", pts, [0.022, 0.020, 0.008], 5, M["silver"] if qi != 1 else M["white"], smooth=True)
            pts = [tuple(cloth.at(u0, v0 + t, side * (cloth.thick * 0.5 + 0.032))) for t in (-0.032, 0.0, 0.032)]
            B.tube(f"flag_rune_diamond_{tag}_{qi}", pts, [0.012, 0.022, 0.012], 5, M["gem"] if qi == 1 else M["silver_dim"], smooth=True)
        # stitched chevron piping echoing the tail cut
        pts = [(i / 10, 0.772 + 0.090 * abs(2 * i / 10 - 1)) for i in range(11)]
        conform_tube(cloth, f"flag_chev_piping_{tag}", pts, 0.017, M["silver"], h=side * (cloth.thick * 0.5 + 0.030), sides=4)
    # bottom corner tassels
    B.set_collection("07_Tassels")
    for ui, uu in enumerate((0.020, 0.980)):
        p = cloth.at(uu, 0.985, 0.0)
        tassel(f"flag_tassel_{ui}", (p.x, p.y, p.z - 0.020), 0.24, M["silver"], M["brass"], threads=3, radius=0.034, s=0.85)

    # icicles on the base bracket
    B.set_collection("08_Ice_Trim")
    for k in range(5):
        a = 0.4 + k * 0.5
        L.icicle(f"flag_arm_icicle_{k}", (0.08 + 0.09 * k, -0.06, AZ - 0.12 - 0.05 * k), 0.13 + 0.05 * (k % 3), 0.026, M["ice_pale"], seed=6160 + k)

    views = [{"name": "hero", "pos": (4.5, 9.9, 3.95), "target": (0.55, 0.05, 2.74), "lens": 43, "samples": 40},
             {"name": "detail", "pos": (2.3, 5.6, 3.05), "target": (0.80, 0.02, 3.25), "lens": 52, "samples": 36}]
    L.finish(NAME, views, metadata={"family": "ice-heraldry", "variant": "district flag on snow-stone pole, swallowtail, double-sided snowflake crest"},
             ground_color=(0.30, 0.41, 0.56), sun_color=(1.0, 0.87, 0.76), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.08, ground_z=-0.02)


# ===========================================================================
# PHASE3_ICEBANNER - wall-mount great banner 2.0 x 3.2 m
# ===========================================================================
def build_banner():
    NAME = "Phase3_IceBanner"
    L.init(NAME, seed=6211, samples=36)
    M = mats()
    W, H, ZTOP = 2.00, 3.20, 4.36
    YBASE = 0.44

    # ---- wall mount plate, scroll brackets, rod -----------------------------
    B.set_collection("01_Wall_Mount_Rod")
    B.box("banner_wall_plate", (0.0, 0.035, 4.28), (1.30, 0.11, 0.56), M["rock_light"], bevel=0.055, segments=2)
    B.box("banner_wall_plate_inlay", (0.0, 0.095, 4.28), (1.04, 0.035, 0.38), M["pole"], bevel=0.025, segments=2)
    for s, xx in ((-1, -0.46), (1, 0.46)):
        for zz in (4.07, 4.49):
            B.sphere_uv(f"banner_wall_bolt_{s}_{zz:.2f}", (xx, 0.125, zz), (0.052, 0.034, 0.052), M["brass"], segments=10, rings=6)
        # arm from the wall to the rod, plus a scrolled iron brace
        B.tube(f"banner_bracket_arm_{s}", [(xx, 0.06, 4.58), (xx, 0.22, 4.58), (xx, YBASE, 4.58), (xx, YBASE + 0.08, 4.60)],
               [0.050, 0.048, 0.045, 0.036], 7, M["iron"], smooth=True)
        B.tube(f"banner_bracket_scroll_{s}", [(xx, 0.09, 4.04), (xx, 0.19, 3.96), (xx, 0.30, 4.02), (xx, 0.36, 4.20), (xx, YBASE - 0.01, 4.48), (xx, YBASE, 4.56)],
               [0.030, 0.034, 0.034, 0.030, 0.028, 0.024], 6, M["brass"], smooth=True)
        B.tube(f"banner_bracket_curl_{s}", [(xx, 0.13, 4.42), (xx, 0.25, 4.38), (xx, 0.31, 4.30), (xx, 0.27, 4.22), (xx, 0.20, 4.26)], 0.026, 6, M["iron"], smooth=True)
        B.sphere_uv(f"banner_bracket_cap_{s}", (xx, 0.10, 4.58), (0.070, 0.070, 0.070), M["brass"], segments=10, rings=6)
    ROD_Z = 4.58
    B.tube("banner_top_rod", [(-1.30, YBASE, ROD_Z), (-1.10, YBASE, ROD_Z), (-0.50, YBASE, ROD_Z), (0.0, YBASE, ROD_Z), (0.50, YBASE, ROD_Z), (1.10, YBASE, ROD_Z), (1.30, YBASE, ROD_Z)],
           [0.045, 0.060, 0.064, 0.064, 0.064, 0.060, 0.045], 9, M["pole"], smooth=True, twist=0.04)
    for s in (-1, 1):
        B.lathe(f"banner_rod_collar_{s}", [(0.064, 0.0), (0.086, 0.022), (0.086, 0.070), (0.064, 0.090)], 10, M["brass"], center=(s * 1.08, YBASE, ROD_Z), smooth=False)
        B.crystal(f"banner_rod_finial_{s}", (s * 1.29, YBASE, ROD_Z), (s, 0, 0.10), 0.28, 0.080, 6, M["ice_pale"], seed=6220 + s, twist=0.3, rough=0.18, flat=True)
        B.crystal(f"banner_rod_finial_gem_{s}", (s * 1.36, YBASE, ROD_Z + 0.012), (s, 0, 0.10), 0.16, 0.044, 6, M["gem"], seed=6223 + s, twist=0.3, rough=0.2)
    # bottom weighted rod (short) with end knobs
    BRZ = 1.42
    B.tube("banner_bottom_rod", [(-1.12, YBASE, BRZ), (-1.02, YBASE, BRZ), (-0.5, YBASE, BRZ), (0.0, YBASE, BRZ), (0.5, YBASE, BRZ), (1.02, YBASE, BRZ), (1.12, YBASE, BRZ)],
           [0.026, 0.040, 0.043, 0.043, 0.043, 0.040, 0.026], 8, M["brass"], smooth=True)
    for s in (-1, 1):
        B.sphere_uv(f"banner_bottom_rod_knob_{s}", (s * 1.14, YBASE, BRZ), (0.065, 0.065, 0.065), M["brass"], segments=10, rings=6)

    # ---- banner cloth -------------------------------------------------------
    B.set_collection("02_Banner_Cloth")

    def banner_fn(u, v):
        # pointed bottom: longer on the centre line, shorter at the edges
        tip = 0.34 * (1.0 - abs(2 * u - 1)) ** 1.15
        length = H - tip
        # gentle top gather from the rings + travelling wind folds that grow toward the free bottom
        amp = 0.026 + (0.036 + 0.052 * v) * (0.30 + 0.70 * math.sin(PI * min(1.0, u * 1.08)) ** 0.8)
        fold = math.sin(u * 6.2 - v * 2.6 + 0.25) + 0.32 * math.sin(u * 11.8 + v * 3.8 + 1.0)
        gather = 0.012 * math.sin(PI * v) * math.cos(u * PI * 5)
        y = YBASE + 0.012 + amp * fold + gather
        x = (u - 0.5) * W * (0.985 + 0.015 * v) + 0.025 * v * math.sin(v * 5.0 + u * 3.0)
        z = ZTOP - length * v - 0.025 * (1 - (2 * u - 1) ** 2) * (1 - v)
        return (x, y, z)
    cloth = Cloth(banner_fn, thick=0.056)
    cloth.mesh("banner_cloth_main", M["cloth"], cols=17, rows=24)

    # colour-blocked panels: white top band, cobalt backing, cyan & midnight field, white piping
    B.set_collection("03_Banner_Colorblocks")
    strip(cloth, "banner_band_top_white", lambda u: 0.026 + 0.010 * (1 - abs(2 * u - 1)), lambda u: 0.122 + 0.012 * (1 - abs(2 * u - 1)), 0.0, 1.0, M["white"], cols=11)
    strip(cloth, "banner_band_top_blue", lambda u: 0.130, lambda u: 0.158, 0.0, 1.0, M["blue"], cols=4, rows=2)
    strip(cloth, "banner_panel_cyan_outer", lambda u: 0.195, lambda u: 0.730, 0.245, 0.755, M["cyan"], cols=8, rows=6, inset=0.020)
    strip(cloth, "banner_panel_blue_border", lambda u: 0.222, lambda u: 0.703, 0.285, 0.715, M["blue"], cols=5, rows=5, inset=0.028)
    strip(cloth, "banner_panel_deep_field", lambda u: 0.246, lambda u: 0.679, 0.318, 0.682, M["deep"], cols=5, rows=5, inset=0.036)
    strip(cloth, "banner_bottom_cyan_chevr", lambda u: 0.790 + 0.160 * abs(2 * u - 1), lambda u: 0.842 + 0.150 * abs(2 * u - 1), 0.0, 1.0, M["cyan"], cols=15, rows=4, inset=0.042)
    strip(cloth, "banner_bottom_blue_gap", lambda u: 0.844 + 0.150 * abs(2 * u - 1), lambda u: 0.880 + 0.112 * abs(2 * u - 1), 0.0, 1.0, M["deep"], cols=8, rows=3, inset=0.046)
    strip(cloth, "banner_bottom_white_chevr", lambda u: 0.882 + 0.110 * abs(2 * u - 1), lambda u: 0.940 + 0.054 * abs(2 * u - 1), 0.0, 1.0, M["white"], cols=15, rows=4, inset=0.050)

    # hems, header sleeve and seams
    B.set_collection("04_Banner_Hems_Seams")
    for name, uu in (("left", 0.012), ("right", 0.988)):
        conform_tube(cloth, f"banner_hem_{name}", [(uu, i / 13) for i in range(14)], 0.041, M["silver"], h=0.0, sides=4)
    conform_tube(cloth, "banner_hem_bottom", [(i / 14, 0.993) for i in range(15)], 0.036, M["silver"], h=0.0, sides=4)
    conform_tube(cloth, "banner_header_sleeve", [(i / 14, 0.018) for i in range(15)], 0.055, M["cloth"], h=0.0, sides=5)
    conform_tube(cloth, "banner_header_piping", [(i / 13, 0.027) for i in range(14)], 0.017, M["silver"], h=0.046, sides=4)
    conform_tube(cloth, "banner_header_lower_stitch", [(i / 13, 0.060) for i in range(14)], 0.012, M["white"], h=0.045, sides=3)
    for si, uu in enumerate((0.25, 0.50, 0.75)):
        conform_tube(cloth, f"banner_vertical_seam_{si}", [(uu + 0.003 * math.sin(v * 10 + si), v) for v in [i / 11 for i in range(12)]], 0.034, M["silver_dim"] if si != 1 else M["cyan"], h=0.0, sides=4)
    for name, uu in (("left_in", 0.050), ("right_in", 0.950)):
        conform_tube(cloth, f"banner_topstitch_{name}", [(uu, 0.10 + 0.86 * i / 8) for i in range(9)], 0.011, M["white"], h=0.046, sides=3)

    # top hanging rings (cloth loop straps around the top rod)
    B.set_collection("05_Banner_Rings")
    for k, xx in enumerate((-0.94, -0.47, 0.0, 0.47, 0.94)):
        uu = 0.5 + xx / W
        uu = max(0.02, min(0.98, uu))
        tp = cloth.at(uu, 0.028, 0.0)
        # eyelet plate and ribbon loop from the header up to the rod
        B.box(f"banner_eyelet_{k}", (tp.x, tp.y + 0.028, tp.z + 0.010), (0.105, 0.050, 0.125), M["brass"], bevel=0.026, segments=2)
        B.sphere_uv(f"banner_eyelet_rivet_{k}", (tp.x, tp.y + 0.060, tp.z + 0.012), (0.034, 0.025, 0.034), M["silver"], segments=8, rings=5)
        B.tube(f"banner_ring_strap_{k}", [(tp.x, tp.y + 0.018, tp.z + 0.05), (tp.x, YBASE - 0.010, ROD_Z - 0.085), (tp.x, YBASE + 0.066, ROD_Z - 0.035),
                                          (tp.x, YBASE + 0.060, ROD_Z + 0.020), (tp.x, YBASE + 0.005, ROD_Z + 0.078), (tp.x, YBASE - 0.062, ROD_Z + 0.03)],
               [0.022, 0.028, 0.030, 0.030, 0.028, 0.022], 4, M["blue"], smooth=True)
    # bottom rod hanger loops
    for k, xx in enumerate((-0.78, 0.0, 0.78)):
        uu = 0.5 + xx / W
        tp = cloth.at(uu, 0.988, 0.0)
        B.tube(f"banner_bottom_strap_{k}", [(tp.x, tp.y - 0.006, tp.z + 0.03), (tp.x, YBASE - 0.052, BRZ + 0.035), (tp.x, YBASE - 0.058, BRZ - 0.030), (tp.x, YBASE + 0.0, BRZ - 0.070),
                                            (tp.x, YBASE + 0.058, BRZ - 0.025), (tp.x, YBASE + 0.048, BRZ + 0.045), (tp.x, tp.y + 0.004, tp.z + 0.03)],
               [0.018, 0.024, 0.026, 0.026, 0.026, 0.022, 0.016], 4, M["blue"], smooth=True)

    # great snowflake crest on both faces
    B.set_collection("06_Banner_Snowflake_Crest")
    for side, tag in ((1, "front"), (-1, "back")):
        cloth_star(cloth, f"banner_crest_{tag}", 0.50, 0.438, 0.360, 0.228, M["silver"], h=0.046, thick=0.034, arms=6, branches=True, ring_R=1.16,
                   gem=M["gem"], side=side, radius=0.046, gem_len=0.16, gem_rad=0.090, core=M["blue"])
        # crown above the star: three silver ice-crystal spikes
        for k, (du, dv, ln, ang) in enumerate([(0.0, -0.19, 0.075, 90), (-0.10, -0.155, 0.050, 58), (0.10, -0.155, 0.050, 122)]):
            pts = [tuple(cloth.at(0.5 + du * math.cos(math.radians(ang)) * 0.1, 0.405 + dv, side * (cloth.thick * 0.5 + 0.045))),
                   tuple(cloth.at(0.5 + (du * 0.1 + math.cos(math.radians(ang)) * ln), 0.405 + dv + math.sin(math.radians(ang)) * ln, side * (cloth.thick * 0.5 + 0.048)))]
            B.tube(f"banner_crown_{tag}_{k}", [(pts[0][0], pts[0][1], pts[0][2]), (pts[1][0], pts[1][1], pts[1][2])], [0.036, 0.010], 4, M["silver"] if k else M["gem"], smooth=True)
        # columns of small Ice runes embroidered down both narrow side fields
        for ci, cx in enumerate((0.117, 0.883)):
            for gi, vv in enumerate((0.44, 0.55, 0.66)):
                hh = side * (cloth.thick * 0.5 + 0.040)
                ps = [tuple(cloth.at(cx, vv - 0.028, hh)), tuple(cloth.at(cx + 0.030, vv, hh + 0.006)),
                      tuple(cloth.at(cx, vv + 0.028, hh)), tuple(cloth.at(cx - 0.030, vv, hh + 0.006))]
                B.tube(f"banner_side_rune_{tag}_{ci}_{gi}", ps + [ps[0]], 0.019, 4, M["gem"] if gi == 1 else (M["silver"] if gi % 2 == 0 else M["silver_dim"]), smooth=True, closed=True)
                for sg in (1,):
                    ps = [tuple(cloth.at(cx + sg * 0.016, vv - 0.036, hh)), tuple(cloth.at(cx + sg * 0.030, vv - 0.055, hh))]
                    B.tube(f"banner_side_rune_tick_{tag}_{ci}_{gi}_{sg}", ps, [0.016, 0.008], 4, M["white"] if (gi + ci) % 2 else M["silver"], smooth=True)
        # stitched chevron guide lines
        for li, (v0, dep) in enumerate(((0.752, 0.182), (0.838, 0.154))):
            pts = [(i / 12, v0 + dep * abs(2 * i / 12 - 1)) for i in range(13)]
            conform_tube(cloth, f"banner_chev_piping_{tag}_{li}", pts, 0.018, M["silver"], h=side * (cloth.thick * 0.5 + 0.034), sides=4)

    # tassels at the two bottom corners and at the centre point
    B.set_collection("07_Banner_Tassels")
    for ti, uu in enumerate((0.018, 0.982, 0.50)):
        p = cloth.at(uu, 0.995, 0.0)
        tassel(f"banner_tassel_{ti}", (p.x, p.y, p.z - 0.030), 0.34, M["silver"] if ti != 2 else M["gem"], M["brass"], threads=3, radius=0.045, s=1.1 if ti == 2 else 1.0)

    # wall drapes at the mounting plate: two small snow ledges and icicles
    B.set_collection("08_Wall_Snow_Ice")
    L.snow_drift("banner_wall_snow_left", (-0.66, 0.12, 4.60), (0.34, 0.22, 0.14), 6240, [M["snow"]], 0.24, 2, 0.3)
    L.snow_drift("banner_wall_snow_right", (0.64, 0.12, 4.60), (0.36, 0.22, 0.14), 6241, [M["snow"]], 0.24, 2, 0.3)
    for k in range(6):
        L.icicle(f"banner_wall_icicle_{k}", (-0.58 + k * 0.23, 0.10, 4.02 - 0.03 * (k % 2)), 0.19 + 0.10 * ((k * 3) % 4) / 3.0, 0.040, M["ice_pale"], seed=6250 + k)

    views = [{"name": "hero", "pos": (3.2, 8.6, 3.75), "target": (0.0, 0.38, 2.78), "lens": 50, "samples": 40},
             {"name": "detail", "pos": (1.6, 5.4, 3.15), "target": (0.0, 0.42, 3.22), "lens": 54, "samples": 36}]
    L.finish(NAME, views, metadata={"family": "ice-heraldry", "variant": "wall-mount great banner 2.0 x 3.2 m, double-sided snowflake crest"},
             ground_color=(0.30, 0.41, 0.56), sun_color=(1.0, 0.87, 0.76), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.08, ground_z=-0.02)


BUILDERS = {"FLAG": build_flag, "BANNER": build_banner}
if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        if ONLY and key != ONLY:
            continue
        print("=== BUILDING", key, "===", flush=True)
        fn()
