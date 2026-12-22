"""Phase 3 Ice creatures: two snow-and-ice guardian golems.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_settle_golems.py -- [A|B]
A = Phase3_IceGolem, towering carved snow-block guardian with icicle antler crown and rock club forearms.
B = Phase3_IceGolemB, rounded snowman sentinel with scarf, round crystal ice shield and icicle spear.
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
    M["snow"] = L.pbr3("p3_golem_packed_snow", "iglacie_snow", uv_tile=1.65, rough=0.83, normal_strength=0.95)
    M["snow_flat"] = B.flat("p3_golem_snow_cap", (0.74, 0.82, 0.88), rough=0.84)
    M["ice_pale"] = B.flat("p3_golem_pale_ice", (0.50, 0.76, 0.90), rough=0.16, metal=0.03, coat=0.5)
    M["ice_mid"] = B.flat("p3_golem_mid_ice", (0.13, 0.39, 0.63), rough=0.18, coat=0.45)
    M["ice_deep"] = B.flat("p3_golem_deep_ice", (0.035, 0.13, 0.27), rough=0.20, coat=0.42)
    M["ice_white"] = B.flat("p3_golem_frost_edge", (0.82, 0.92, 0.97), rough=0.28, coat=0.2)
    M["icicle"] = B.flat("p3_golem_icicle_glass", (0.62, 0.83, 0.95), rough=0.10, metal=0.02, coat=0.55)
    M["ice_glow"] = B.flat("p3_golem_ice_glow", (0.30, 0.82, 0.97), rough=0.14, emit_color=(0.10, 0.62, 1.0), emit_strength=2.0, coat=0.5)
    M["eye_glow"] = B.flat("p3_golem_eye_glow", (0.42, 0.88, 1.0), rough=0.12, emit_color=(0.20, 0.78, 1.0), emit_strength=3.0)
    M["eye_amber"] = B.flat("p3_golem_eye_amber", (1.0, 0.64, 0.20), rough=0.14, emit_color=(1.0, 0.45, 0.10), emit_strength=2.4)
    M["rock"] = B.flat("p3_golem_blue_rock", (0.045, 0.062, 0.09), rough=0.74)
    M["rock_light"] = B.flat("p3_golem_rock_edge", (0.12, 0.15, 0.20), rough=0.70)
    M["coal"] = B.flat("p3_golem_coal", (0.010, 0.012, 0.018), rough=0.72)
    M["twig"] = B.flat("p3_golem_frozen_twig", (0.115, 0.070, 0.042), rough=0.82)
    M["twig_frost"] = B.flat("p3_golem_frosted_twig", (0.30, 0.26, 0.20), rough=0.78)
    M["silver"] = B.flat("p3_golem_silver", (0.60, 0.75, 0.82), rough=0.30, metal=0.65)
    M["brass"] = B.flat("p3_golem_frosted_brass", (0.46, 0.35, 0.19), rough=0.42, metal=0.68)
    M["cloth_blue"] = B.flat("p3_golem_scarf_midnight", (0.035, 0.10, 0.27), rough=0.9, double_sided=True)
    M["cloth_cyan"] = B.flat("p3_golem_scarf_cyan", (0.10, 0.38, 0.58), rough=0.9, double_sided=True)
    M["cloth_white"] = B.flat("p3_golem_scarf_white", (0.82, 0.88, 0.92), rough=0.9, double_sided=True)
    M["cloth_dark"] = B.flat("p3_golem_scarf_shadow", (0.018, 0.055, 0.16), rough=0.92, double_sided=True)
    M["carrot"] = B.flat("p3_golem_carrot_ice", (0.80, 0.29, 0.045), rough=0.44, coat=0.12)
    return M


def curved_tube(name, pts, widths, heights, mat, sides=10, smooth=True, up_ref=(0, 0, 1)):
    """Horn / limb with elliptical cross-sections along a point list (baked world coordinates)."""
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
        right = t.cross(Vector(up_ref))
        if right.length < 1e-4:
            right = t.cross(Vector((1, 0, 0)))
        right.normalize()
        up = right.cross(t).normalized()
        w = widths[i] if isinstance(widths, (list, tuple)) else widths
        h = heights[i] if isinstance(heights, (list, tuple)) else heights
        rings.append([tuple(p + right * (math.cos(TAU * k / sides) * w) + up * (math.sin(TAU * k / sides) * h)) for k in range(sides)])
    return L.loft(name, rings, mat, smooth=smooth)


def ice_antler(prefix, base, side, s, M, seed=0, up_z=3.12, mat_main=None, mat_tine=None):
    bx, by, bz = base
    main = [(bx, by, bz), (bx + side * 0.20 * s, by - 0.01, bz + 0.17 * s), (bx + side * 0.42 * s, by - 0.03 * s, bz + 0.28 * s),
            (bx + side * 0.56 * s, by - 0.01 * s, bz + 0.40 * s)]
    B.tube(prefix + "_beam", main, [0.105 * s, 0.092 * s, 0.070 * s, 0.028 * s], 6, mat_main or M["ice_pale"], smooth=False, twist=0.25)
    tines = [
        ([main[1], (bx + side * 0.21 * s, by + 0.00, bz + 0.295 * s), (bx + side * 0.15 * s, by + 0.02, bz + 0.42 * s)], [0.060 * s, 0.048 * s, 0.012 * s]),
        ([main[2], (bx + side * 0.50 * s, by + 0.03 * s, bz + 0.35 * s), (bx + side * 0.58 * s, by + 0.04 * s, bz + 0.455 * s)], [0.062 * s, 0.045 * s, 0.012 * s]),
        ([main[3], (bx + side * 0.70 * s, by + 0.01 * s, bz + 0.42 * s), (bx + side * 0.76 * s, by + 0.0, bz + 0.48 * s)], [0.038 * s, 0.026 * s, 0.010 * s]),
    ]
    for i, (pts, rad) in enumerate(tines):
        B.tube(f"{prefix}_tine_{i}", pts, rad, 5, mat_tine or M["ice_mid"] if i % 2 else M["ice_pale"], smooth=False, twist=0.3)
    return main[-1]


def sheet_solid(name, fn, mat, rows=7, cols=4, thick=0.045, smooth=True):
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
    verts = [tuple(pts[j][i] + nr[j][i] * thick * 0.5) for j in range(rows) for i in range(cols)]
    off = rows * cols
    verts += [tuple(pts[j][i] - nr[j][i] * thick * 0.5) for j in range(rows) for i in range(cols)]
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


# ===========================================================================
# GOLEM A - large carved snow-block guardian
# ===========================================================================
def build_a():
    NAME = "Phase3_IceGolem"
    L.init(NAME, seed=5111, samples=36)
    M = mats()
    rr = random.Random(5121)

    # ---- legs, broad feet, ankle snow -------------------------------------
    B.set_collection("01_Legs_Feet")
    for s in (-1, 1):
        x = s * 0.50
        B.ico_blob(f"golem_a_thigh_{s}", (x, 0.02, 0.98), (0.35, 0.38, 0.44), 5130 + s, M["snow"], subdiv=2, amount=0.11, smooth=False, flat_bottom=-0.20)
        B.box(f"golem_a_knee_{s}", (x, 0.15, 0.66), (0.46, 0.34, 0.28), M["ice_mid"] if s > 0 else M["ice_pale"], bevel=0.075, segments=2, rot=(0.10, 0.06 * s, 0.10 * s))
        B.box(f"golem_a_shin_{s}", (x, 0.02, 0.40), (0.48, 0.56, 0.42), M["snow"], bevel=0.10, segments=2, rot=(0.0, 0.03 * s, 0.06 * s))
        B.box(f"golem_a_foot_{s}", (x, 0.12, 0.135), (0.68, 0.96, 0.27), M["rock"], bevel=0.09, segments=2, rot=(0, 0, 0.08 * s))
        B.box(f"golem_a_heel_{s}", (x, -0.22, 0.28), (0.50, 0.34, 0.34), M["rock_light"], bevel=0.08, segments=1, rot=(0.08, 0, 0.05 * s))
        for k, dx in enumerate((-0.21, 0.0, 0.21)):
            B.box(f"golem_a_toe_{s}_{k}", (x + dx, 0.58 - 0.04 * abs(k - 1), 0.125 + 0.02 * (k == 1)), (0.19, 0.28, 0.21),
                  M["ice_pale"] if (k + (s > 0)) % 2 else M["ice_mid"], bevel=0.06, segments=1, rot=(0.10, 0, dx * 0.7))
        L.snow_drift(f"golem_a_foot_snow_{s}", (x, 0.0, 0.35), (0.43, 0.50, 0.18), 5140 + s, [M["snow"]], 0.22, 1, 0.4)
        for k in range(2):
            B.crystal(f"golem_a_ankle_shard_{s}_{k}", (x + s * 0.28, 0.10 + 0.22 * k, 0.33), (s * 0.72, 0.12 - 0.25 * k, 0.68), 0.36 - 0.07 * k, 0.115, 5,
                      M["ice_mid"] if k else M["ice_pale"], seed=5145 + s * 2 + k, twist=0.25, rough=0.2)

    # ---- pelvis, belt and torso core --------------------------------------
    B.set_collection("02_Torso")
    B.box("golem_a_pelvis", (0.0, 0.0, 1.22), (1.08, 0.78, 0.44), M["snow"], bevel=0.12, segments=2)
    for s in (-1, 1):
        B.box(f"golem_a_hip_block_{s}", (s * 0.62, 0.0, 1.30), (0.42, 0.72, 0.48), M["ice_mid"] if s > 0 else M["ice_pale"], bevel=0.09, segments=2, rot=(0.04, 0.0, 0.12 * s))
    B.box("golem_a_belt_front", (0.0, 0.43, 1.40), (0.90, 0.18, 0.25), M["rock"], bevel=0.05, segments=2)
    B.box("golem_a_belt_back", (0.0, -0.42, 1.40), (0.95, 0.16, 0.24), M["rock_light"], bevel=0.05, segments=2)
    B.sphere_uv("golem_a_belt_buckle", (0.0, 0.545, 1.40), (0.16, 0.06, 0.15), M["brass"], segments=12, rings=7)
    B.sphere_uv("golem_a_belt_gem", (0.0, 0.590, 1.40), (0.085, 0.04, 0.085), M["ice_glow"], segments=10, rings=6)
    for k in range(7):
        x = -0.39 + k * 0.13
        L.icicle(f"golem_a_belt_icicle_{k}", (x, 0.49, 1.29), 0.20 + 0.10 * ((k * 3) % 4) / 3.0, 0.050, M["icicle"], seed=5150 + k)
    # chunky carved torso: faceted lofted snow core
    core_rings = []
    prof = [(1.28, 0.56, 0.40), (1.45, 0.70, 0.47), (1.64, 0.83, 0.53), (1.88, 0.94, 0.58), (2.10, 1.01, 0.60), (2.30, 0.98, 0.56), (2.45, 0.74, 0.45), (2.52, 0.48, 0.36)]
    for z, rx, ry in prof:
        core_rings.append([(rx * math.cos(TAU * k / 12), ry * math.sin(TAU * k / 12) + 0.02, z) for k in range(12)])
    L.loft("golem_a_torso_core", core_rings, M["snow"], smooth=False)
    # carved snow-block facings on the chest and flanks
    chest_rows = [(1.63, 0.76, 0.30), (1.94, 0.88, 0.33), (2.23, 0.86, 0.30)]
    for ri, (zc, span, hh) in enumerate(chest_rows):
        for ci, fx in enumerate((-0.46, 0.0, 0.46) if ri != 1 else (-0.40, 0.0, 0.40)):
            x = fx * (span / 0.82 if ri != 1 else 0.90)
            yf = 0.59 * math.sqrt(max(0.2, 1 - (x / (0.98 if ri != 2 else 0.97)) ** 2)) + 0.085
            mat = M["snow"] if (ri + ci) % 3 != 0 else M["ice_mid"]
            B.box(f"golem_a_chest_block_{ri}_{ci}", (x, yf, zc), (0.38 if ri != 1 else 0.33, 0.20, hh), mat, bevel=0.055, segments=2,
                  rot=(0.05 * (ri - 1), 0.03 * (ci - 1), 0.04 * (ci - 1)))
    # back plates
    for ri, (zc, hh) in enumerate([(1.68, 0.37), (2.06, 0.36)]):
        for ci, x in enumerate((-0.46, 0.0, 0.46)):
            B.box(f"golem_a_back_block_{ri}_{ci}", (x, -0.50 - 0.03 * (ci == 1), zc), (0.43, 0.24, hh), M["snow"] if (ri + ci) % 2 else M["ice_mid"], bevel=0.06, segments=2, rot=(-0.06, 0, 0.03 * (ci - 1)))
    for s in (-1, 1):
        B.box(f"golem_a_flank_block_{s}", (s * 0.92, 0.02, 1.93), (0.26, 0.60, 0.66), M["ice_mid"] if s > 0 else M["snow"], bevel=0.08, segments=2, rot=(0, 0.12 * s, 0.05 * s))
    # glowing frost-rune embedded in the chest
    L.star_emblem("golem_a_heart_rune", (0.0, 0.735, 1.95), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.215, M["ice_glow"], thick=0.040, width=0.050, arms=6, branches=True, ring=True)
    # snow mantle over the shoulders and clavicle
    L.snow_drift("golem_a_shoulder_mantle", (0.0, -0.12, 2.45), (1.04, 0.60, 0.24), 5160, [M["snow"]], 0.24, 1, 0.25)
    L.snow_drift("golem_a_chest_snow", (0.52, 0.45, 2.38), (0.38, 0.26, 0.14), 5161, [M["snow"]], 0.25, 1)

    # ---- shoulders, arms and rock clubs -----------------------------------
    B.set_collection("03_Arms_Shoulders")
    arm_data = {-1: {"sh": Vector((-1.02, 0.03, 2.21)), "el": Vector((-1.38, 0.12, 1.54)), "fw": Vector((-1.47, 0.34, 0.54)), "fist": Vector((-1.50, 0.37, 0.49))},
                1: {"sh": Vector((1.02, 0.03, 2.21)), "el": Vector((1.36, 0.20, 1.64)), "fw": Vector((1.53, 0.58, 0.98)), "fist": Vector((1.57, 0.64, 0.92))}}
    for s, ad in arm_data.items():
        sh, el, fw, fist = ad["sh"], ad["el"], ad["fw"], ad["fist"]
        # snow boulder shoulder and ice pauldron
        B.ico_blob(f"golem_a_shoulder_snow_{s}", tuple(sh + Vector((0.0, 0.0, 0.02))), (0.42, 0.45, 0.38), 5170 + s, M["snow"], subdiv=2, amount=0.12, smooth=False)
        B.box(f"golem_a_pauldron_{s}", tuple(sh + Vector((s * 0.05, 0.0, 0.25))), (0.72, 0.72, 0.22), M["ice_mid"] if s > 0 else M["ice_pale"], bevel=0.085, segments=2, rot=(0.08, -0.18 * s, 0.12 * s))
        # faceted ice shoulder armor: radiating crystal shards
        specs = [((0.46 * s, 0.10, 1.0), 0.66, 0.23, "pale"), ((0.82 * s, 0.22, 0.62), 0.56, 0.20, "mid"), ((0.28 * s, 0.66, 0.72), 0.48, 0.17, "pale"),
                 ((0.66 * s, -0.48, 0.62), 0.52, 0.18, "mid"), ((0.10 * s, 0.16, 1.0), 0.40, 0.14, "glow")]
        for k, (d, ln, rad, kind) in enumerate(specs):
            base = sh + Vector((s * 0.08, 0.0, 0.22 + 0.04 * k))
            mat = M["ice_glow"] if kind == "glow" else (M["ice_mid"] if kind == "mid" else M["ice_pale"])
            B.crystal(f"golem_a_shoulder_shard_{s}_{k}", tuple(base), d, ln, rad, 5 + k % 2, mat, seed=5180 + (s + 1) * 10 + k, twist=0.3, rough=0.20,
                      bend=(s * 0.07, 0.0, 0.02))
        # upper arm: snow
        upper = [sh + Vector((s * 0.06, 0.0, -0.10)), sh.lerp(el, 0.45) + Vector((s * 0.08, 0.03, 0.0)), sh.lerp(el, 0.82) + Vector((s * 0.02, 0.02, 0.0)), el]
        curved_tube(f"golem_a_upper_arm_{s}", upper, [0.29, 0.34, 0.30, 0.27], [0.30, 0.35, 0.31, 0.28], M["snow"], sides=8, smooth=False)
        # ice elbow block and band
        tmid = sh.lerp(el, 0.62)
        B.tube(f"golem_a_arm_ice_band_{s}", [tmid - Vector((0, 0, 0.10)) + Vector((s * 0.09, 0.02, 0)), tmid + Vector((s * 0.09, 0.02, 0.10))],
               [0.345, 0.345], 8, M["ice_mid"] if s > 0 else M["ice_pale"], smooth=False, cap=True)
        B.ico_blob(f"golem_a_elbow_{s}", tuple(el), (0.34, 0.35, 0.31), 5190 + s, M["ice_mid"] if s < 0 else M["ice_pale"], subdiv=2, amount=0.10, smooth=False)
        # rocky forearm club
        r_mid = el.lerp(fw, 0.52) + Vector((s * 0.08, 0.04, 0.0))
        club = [el + Vector((s * 0.04, 0.0, -0.10)), el.lerp(fw, 0.35) + Vector((s * 0.12, 0.04, 0.0)), r_mid, el.lerp(fw, 0.82) + Vector((s * 0.06, 0.04, 0.0)), fw]
        curved_tube(f"golem_a_forearm_club_{s}", club, [0.28, 0.42, 0.50, 0.46, 0.38], [0.28, 0.42, 0.50, 0.46, 0.38], M["rock"], sides=7, smooth=False, up_ref=(0, 1, 0))
        # ice knuckle crust and protruding forearm shards
        for k, (t, side_off, ln, rad) in enumerate([(0.46, 0.40, 0.44, 0.14), (0.66, 0.34, 0.38, 0.12), (0.56, -0.30, 0.34, 0.11)]):
            base = el.lerp(fw, t) + Vector((s * (0.10 + 0.22 * side_off), 0.06 + 0.18 * side_off, 0.16))
            B.crystal(f"golem_a_forearm_shard_{s}_{k}", tuple(base), (s * (0.62 + 0.25 * side_off), 0.15 + 0.35 * side_off, 0.55), ln, rad, 5 + k % 2,
                      M["ice_pale"] if k != 1 else M["ice_mid"], seed=5200 + (s + 1) * 10 + k, twist=0.3, rough=0.22)
        # fist boulder
        B.ico_blob(f"golem_a_fist_{s}", tuple(fist), (0.43, 0.45, 0.41), 5210 + s, M["rock"], subdiv=2, amount=0.16, smooth=False)
        L.snow_drift(f"golem_a_fist_snow_{s}", tuple(fist + Vector((0.0, 0.02, 0.32))), (0.36, 0.36, 0.16), 5215 + s, [M["snow"]], 0.24, 1, 0.3)
        for k in range(3):
            B.sphere_uv(f"golem_a_knuckle_{s}_{k}", tuple(fist + Vector((s * 0.00 + (k - 1) * 0.22, 0.34, -0.10 + 0.04 * (k == 1)))), (0.135, 0.15, 0.135), M["rock_light"], segments=8, rings=5)

    # ---- carved snow head, coal/glow eyes, icicle beard and crown ---------
    B.set_collection("04_Head")
    B.lathe("golem_a_neck_collar", [(0.54, 0.0), (0.62, 0.10), (0.52, 0.24), (0.44, 0.30)], 8, M["ice_mid"], center=(0.0, 0.04, 2.43), smooth=False, start_angle=PI / 8)
    B.ico_blob("golem_a_head", (0.0, 0.12, 2.84), (0.48, 0.45, 0.43), 5220, M["snow"], subdiv=2, amount=0.09, smooth=False, flat_bottom=-0.34)
    L.snow_drift("golem_a_head_snow", (-0.02, 0.02, 3.16), (0.42, 0.36, 0.15), 5221, [M["snow"]], 0.24, 1)
    # heavy scowling ice brows
    B.box("golem_a_brow_L", (-0.25, 0.475, 2.985), (0.44, 0.22, 0.17), M["ice_pale"], bevel=0.055, segments=2, rot=(0.14, 0.22, 0.17))
    B.box("golem_a_brow_R", (0.25, 0.475, 2.985), (0.44, 0.22, 0.17), M["ice_mid"], bevel=0.055, segments=2, rot=(0.14, -0.22, -0.17))
    B.box("golem_a_brow_ridge", (0.0, 0.40, 3.05), (0.56, 0.25, 0.17), M["snow"], bevel=0.07, segments=2, rot=(0.10, 0, 0.0))
    for s, sgn in (("L", -1), ("R", 1)):
        B.sphere_uv(f"golem_a_socket_{s}", (sgn * 0.235, 0.468, 2.865), (0.125, 0.080, 0.105), M["coal"], segments=12, rings=7)
        B.sphere_uv(f"golem_a_eye_{s}", (sgn * 0.230, 0.514, 2.862), (0.077, 0.050, 0.062), M["eye_glow"] if sgn < 0 else M["eye_amber"], segments=14, rings=8)
        B.sphere_uv(f"golem_a_eye_core_{s}", (sgn * 0.228, 0.548, 2.860), (0.034, 0.024, 0.036), M["ice_white"], segments=8, rings=5)
        # jagged ice cheek plates
        B.crystal(f"golem_a_cheek_shard_{s}", (sgn * 0.40, 0.36, 2.78), (sgn * 0.66, 0.48, 0.40), 0.26, 0.10, 5, M["ice_pale"] if sgn < 0 else M["ice_mid"], seed=5230 + sgn, twist=0.3, rough=0.2)
    # icicle nose and under-bite jaw
    B.crystal("golem_a_nose", (0.0, 0.525, 2.875), (0.0, 0.90, -0.34), 0.30, 0.095, 5, M["icicle"], seed=5234, twist=0.3, rough=0.2)
    B.box("golem_a_jaw", (0.0, 0.375, 2.615), (0.76, 0.38, 0.24), M["snow"], bevel=0.085, segments=2, rot=(-0.05, 0, 0.0))
    B.box("golem_a_mouth", (0.0, 0.568, 2.675), (0.48, 0.055, 0.075), M["coal"], bevel=0.03, segments=1)
    for k, x in enumerate((-0.16, 0.0, 0.16)):
        B.crystal(f"golem_a_fang_{k}", (x, 0.574, 2.675), (0.0, 0.05, -1.0), 0.125, 0.042, 5, M["ice_white"], seed=5236 + k, twist=0.2, rough=0.2)
    # icicle beard hanging from the jaw
    for k in range(7):
        x = -0.27 + k * 0.09
        ln = [0.24, 0.34, 0.44, 0.52, 0.40, 0.31, 0.22][k]
        L.icicle(f"golem_a_beard_{k}", (x, 0.50 - 0.08 * abs(x) / 0.27, 2.515), ln, 0.060 - 0.012 * abs(k - 3) / 3, M["icicle"] if k % 2 else M["ice_pale"], lean=(0.02 * (k - 3), 0.03), seed=5240 + k)
    # icicle crown / antlers
    B.set_collection("05_Ice_Crown")
    for s in (-1, 1):
        ice_antler(f"golem_a_antler_{s}", (s * 0.20, 0.08, 3.105), s, 0.82, M, seed=5250 + s, mat_main=M["ice_pale"] if s < 0 else M["ice_mid"])
    B.crystal("golem_a_crown_center", (0.0, 0.10, 3.13), (0.02, 0.04, 1.0), 0.35, 0.14, 6, M["ice_mid"], seed=5260, twist=0.3, rough=0.18, flat=True)
    B.crystal("golem_a_crown_pale_L", (-0.15, 0.12, 3.15), (-0.24, 0.06, 1.0), 0.32, 0.10, 5, M["ice_pale"], seed=5261, twist=0.3, rough=0.2)
    B.crystal("golem_a_crown_pale_R", (0.15, 0.12, 3.15), (0.24, 0.06, 1.0), 0.32, 0.10, 5, M["ice_glow"], seed=5262, twist=0.3, rough=0.2)
    B.crystal("golem_a_crown_front", (0.04, 0.32, 3.22), (0.02, 0.35, 0.94), 0.24, 0.085, 5, M["icicle"], seed=5263, twist=0.3, rough=0.2)

    # ---- frozen twig bundles sprouting from the shoulders/back ------------
    B.set_collection("06_Frozen_Twigs")
    twig_specs = [(-0.55, -0.36, 2.42, -0.35, 0.55, 0.70, 0.62, 0.060), (-0.66, -0.22, 2.44, -0.50, 0.25, 0.75, 0.50, 0.050),
                  (-0.38, -0.44, 2.45, -0.15, 0.45, 0.85, 0.46, 0.052), (0.55, -0.36, 2.42, 0.35, 0.48, 0.72, 0.58, 0.058),
                  (0.66, -0.20, 2.44, 0.55, 0.20, 0.78, 0.45, 0.048), (0.40, -0.44, 2.45, 0.12, 0.40, 0.86, 0.48, 0.050),
                  (-0.38, -0.44, 1.92, -0.30, -0.45, 0.50, 0.42, 0.042), (0.45, -0.42, 1.78, 0.26, -0.44, 0.58, 0.38, 0.040)]
    for i, (bx, by, bz, dx, dy, dz, ln, rad) in enumerate(twig_specs):
        p0 = Vector((bx, by, bz))
        d = Vector((dx, dy, dz)).normalized()
        p1 = p0 + d * ln * 0.45 + Vector((0.03 * math.sin(i), 0.02, 0.03))
        p2 = p0 + d * ln * 0.80 + Vector((0.08 * math.sin(i * 1.7), 0.04, 0.0))
        p3 = p0 + d * ln * 1.00 + Vector((0.10 * math.sin(i * 2.1), 0.06, -0.05))
        B.tube(f"golem_a_twig_{i}", [p0, p1, p2, p3], [rad, rad * 0.82, rad * 0.58, rad * 0.18], 6, M["twig"] if i % 3 else M["twig_frost"], smooth=True)
        for j in range(1):
            q = p1 if j == 0 else p2
            sd = Vector((0.45 * math.cos(i + j * 2.1), 0.30, 0.62)).normalized()
            B.tube(f"golem_a_twig_{i}_fork_{j}", [q, q + sd * ln * 0.22, q + sd * ln * 0.36 + Vector((0, 0.03, 0.02))],
                   [rad * 0.55, rad * 0.38, rad * 0.10], 5, M["twig"], smooth=True)
        L.snow_drift(f"golem_a_twig_snow_{i}", tuple(p1 + Vector((0.0, 0.0, 0.035))), (0.11, 0.10, 0.055), 5270 + i, [M["snow_flat"]], 0.2, 1)

    # ---- snow drifts and ice outcrops at the feet --------------------------
    B.set_collection("07_Base_Snow")
    for i, (x, y, z, rx, ry, rz) in enumerate([(-1.25, -0.35, 0.22, 0.62, 0.60, 0.32), (1.18, -0.42, 0.22, 0.62, 0.62, 0.32), (0.05, -0.55, 0.20, 0.72, 0.46, 0.30),
                                               (-0.95, 0.62, 0.18, 0.48, 0.40, 0.22), (1.05, 0.58, 0.18, 0.45, 0.40, 0.22)]):
        L.snow_drift(f"golem_a_base_drift_{i}", (x, y, z), (rx, ry, rz), 5280 + i, [M["snow"]], 0.24, 2)
    for s in (-1, 1):
        for k in range(2):
            B.crystal(f"golem_a_base_shard_{s}_{k}", (s * (1.20 + 0.15 * k), -0.05 + 0.25 * k, 0.12), (s * (0.55 + 0.2 * k), 0.10 - 0.2 * k, 0.82), 0.38 - 0.08 * k, 0.12, 5,
                      M["ice_mid"] if k else M["ice_pale"], seed=5290 + (s + 1) * 3 + k, twist=0.3, rough=0.2)

    views = [{"name": "hero", "pos": (5.3, 7.4, 3.45), "target": (0.0, 0.18, 1.82), "lens": 55, "samples": 40},
             {"name": "detail", "pos": (2.6, 5.4, 2.9), "target": (0.0, 0.25, 2.72), "lens": 58, "samples": 36}]
    L.finish(NAME, views, metadata={"family": "ice-creatures", "variant": "A large carved snow-block ice guardian", "height_m": 3.48},
             ground_color=(0.30, 0.41, 0.56), sun_color=(1.0, 0.87, 0.76), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.08, ground_z=-0.02)


# ===========================================================================
# GOLEM B - rounded snowman sentinel with scarf, crystal shield and icicle spear
# ===========================================================================
def build_b():
    NAME = "Phase3_IceGolemB"
    L.init(NAME, seed=5311, samples=36)
    M = mats()

    # ---- stacked snow boulders (sculpted soft snowman) ---------------------
    B.set_collection("01_Snow_Body")
    B.ico_blob("golem_b_base", (0.0, 0.0, 0.62), (1.02, 0.92, 0.64), 5320, M["snow"], subdiv=3, amount=0.055, smooth=True, flat_bottom=-0.62, freq=1.0)
    B.ico_blob("golem_b_belly", (0.015, 0.015, 1.53), (0.74, 0.70, 0.58), 5321, M["snow"], subdiv=3, amount=0.060, smooth=True, flat_bottom=-0.45, freq=1.05)
    B.ico_blob("golem_b_head", (0.035, 0.055, 2.34), (0.52, 0.49, 0.46), 5322, M["snow"], subdiv=3, amount=0.060, smooth=True, flat_bottom=-0.36, freq=1.1)
    L.snow_drift("golem_b_base_skirt", (0.0, -0.12, 0.24), (1.24, 1.08, 0.30), 5323, [M["snow"]], 0.24, 1, 0.35)
    L.snow_drift("golem_b_base_front", (-0.35, 0.70, 0.20), (0.68, 0.44, 0.26), 5324, [M["snow"]], 0.25, 1, 0.35)
    L.snow_drift("golem_b_base_right", (0.86, 0.24, 0.22), (0.55, 0.52, 0.28), 5325, [M["snow"]], 0.25, 1, 0.35)
    L.snow_drift("golem_b_head_cap", (0.015, 0.02, 2.77), (0.42, 0.38, 0.14), 5326, [M["snow"]], 0.24, 1, 0.3)

    # ---- coal buttons, ice brooch and snowball-chest emboss -----------------
    B.set_collection("02_Buttons_Brooch")
    for i, (bz, by, br) in enumerate([(1.78, 0.665, 0.088), (1.55, 0.720, 0.082), (1.32, 0.682, 0.078)]):
        B.sphere_uv(f"golem_b_button_{i}", (0.02 + 0.02 * (i == 1), by, bz), (br, br * 0.55, br), M["coal"], segments=10, rings=5)
        L.circle_tube(f"golem_b_button_rim_{i}", (0.02 + 0.02 * (i == 1), by + 0.025, bz), (1, 0, 0), (0, 0, 1), br * 1.05, br * 0.24, M["silver"], segments=12, sides=4)
    # faceted ice heart brooch set between the buttons
    B.crystal("golem_b_brooch_ice", (0.02, 0.735, 1.67), (0.0, 1.0, 0.0), 0.12, 0.105, 6, M["ice_glow"], seed=5330, twist=0.35, rough=0.18, flat=True)
    L.star_emblem("golem_b_brooch_rune", (0.02, 0.758, 1.67), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.105, M["silver"], thick=0.032, width=0.030, arms=6, branches=False, ring=True)
    # carved snowflake medallion low on the base belly
    L.star_emblem("golem_b_belly_crest", (-0.30, 0.905, 0.77), (1, 0, 0), (0, 0, 1), (-0.15, 0.98, 0.05), 0.21, M["silver"], thick=0.040, width=0.042, arms=6, branches=True, ring=True, core=M["ice_mid"])

    # ---- face: coal eyes with glow, ice-carrot nose, coal smile ------------
    B.set_collection("03_Face")
    hy, hz = 0.055, 2.36
    for s, sgn in (("L", -1), ("R", 1)):
        B.sphere_uv(f"golem_b_eye_coal_{s}", (sgn * 0.195 + 0.03, 0.462, 2.455), (0.085, 0.060, 0.090), M["coal"], segments=10, rings=6)
        B.sphere_uv(f"golem_b_eye_glow_{s}", (sgn * 0.195 + 0.03, 0.500, 2.452), (0.043, 0.032, 0.047), M["eye_glow"] if sgn < 0 else M["eye_amber"], segments=10, rings=6)
        B.sphere_uv(f"golem_b_eye_glint_{s}", (sgn * 0.195 + 0.03 + 0.015, 0.526, 2.468), (0.013, 0.010, 0.014), M["ice_white"], segments=6, rings=4)
        B.beam(f"golem_b_eyebrow_{s}", (0.03 + sgn * 0.075, 0.492, 2.545), (0.03 + sgn * 0.295, 0.450, 2.575), 0.062, 0.060, M["twig_frost"], up=(0, 1, 0.2), bevel=0.0)
    # carrot nose built as a ribbed tapered horn pointing forward
    B.tube("golem_b_carrot_nose", [(0.03, 0.485, 2.365), (0.03, 0.63, 2.35), (0.03, 0.77, 2.325), (0.03, 0.90, 2.29)],
           [0.100, 0.088, 0.058, 0.012], 7, M["carrot"], smooth=False, twist=0.12)
    for k, (yy, rr) in enumerate([(0.575, 0.097), (0.685, 0.079), (0.790, 0.052)]):
        L.circle_tube(f"golem_b_carrot_ring_{k}", (0.03, yy, 2.345 - (yy - 0.485) * 0.18), (1, 0, 0), (0, 0, 1), rr, 0.010, M["ice_white"], segments=14, sides=5)
    # coal smile following the curve of the head
    for k in range(5):
        u = (k - 2) / 2.0
        xx = 0.03 + u * 0.225
        zz = 2.205 + 0.040 * (u * u)
        yy = 0.055 + math.sqrt(max(0.01, 0.49 ** 2 - (xx - 0.035) ** 2 - (zz - hz) ** 2)) - 0.028
        B.sphere_uv(f"golem_b_smile_{k}", (xx, yy, zz), (0.050, 0.046, 0.046), M["coal"], segments=8, rings=5)
    for s, sgn in (("L", -1), ("R", 1)):
        B.sphere_uv(f"golem_b_cheek_{s}", (0.03 + sgn * 0.335, 0.335, 2.275), (0.080, 0.036, 0.060), M["ice_pale"], segments=10, rings=6)

    # ---- knit scarf: double wrap, stripes, knot and two hanging tails ------
    B.set_collection("04_Scarf")
    for li, (zc, rx, ry, mat) in enumerate([(2.025, 0.555, 0.535, M["cloth_blue"]), (1.945, 0.590, 0.570, M["cloth_dark"])]):
        pts = []
        for i in range(16):
            a = TAU * i / 16
            pts.append((0.025 + math.cos(a) * rx, 0.045 + math.sin(a) * ry, zc + 0.035 * math.sin(a * 3 + li * 1.3)))
        B.tube(f"golem_b_scarf_wrap_{li}", pts, 0.105, 10, mat, smooth=True, closed=True)
    for k, (dx, dz, mat) in enumerate([(0.0, 0.070, M["cloth_cyan"]), (0.005, -0.085, M["cloth_cyan"]), (0.0, -0.020, M["cloth_white"])]):
        pts = []
        for i in range(14):
            a = 0.28 + (PI - 0.56) * i / 13  # front-facing arc only, from right to left
            pts.append((0.025 + math.cos(a) * 0.575 + dx, 0.045 + math.sin(a) * 0.555 + 0.030 + 0.012 * (k == 2), 1.985 + dz + 0.030 * math.sin(a * 3 + 0.4)))
        B.tube(f"golem_b_scarf_stripe_{k}", pts, 0.036, 7, mat, smooth=True)
    knot = Vector((-0.26, 0.565, 1.955))
    B.sphere_uv("golem_b_scarf_knot", tuple(knot), (0.145, 0.115, 0.130), M["cloth_cyan"], segments=14, rings=8)
    L.circle_tube("golem_b_scarf_knot_band", knot + Vector((0, 0.012, 0)), (0.80, -0.60, 0), (0, 0, 1), 0.118, 0.030, M["cloth_white"], segments=18, sides=6)

    def tail_long(u, v):
        x = -0.275 + (u - 0.5) * 0.26 - 0.10 * v + 0.024 * math.sin(v * 7.0 + u * 2.0)
        y = 0.660 + 0.095 * v + 0.045 * math.sin(v * 6.0 + u * 1.5) + 0.020 * (u - 0.5) * v
        z = 1.925 - 0.76 * v
        return (x, y, z)
    def tail_short(u, v):
        x = -0.150 + (u - 0.5) * 0.23 + 0.085 * v + 0.020 * math.sin(v * 7.0 + u * 2.0 + 0.8)
        y = 0.678 + 0.075 * v + 0.035 * math.sin(v * 6.0 + u * 1.5 + 0.8)
        z = 1.925 - 0.59 * v
        return (x, y, z)
    sheet_solid("golem_b_scarf_tail_long", tail_long, M["cloth_blue"], rows=7, cols=4, thick=0.050)
    sheet_solid("golem_b_scarf_tail_short", tail_short, M["cloth_cyan"], rows=6, cols=4, thick=0.050)
    for ti, (fn, nrows) in enumerate(((tail_long, 7), (tail_short, 6))):
        for bi, v in enumerate((0.70, 0.82)):
            pts = [tuple(Vector(fn(i / 3, v)) + Vector((0, 0.032, 0))) for i in range(4)]
            B.tube(f"golem_b_scarf_tail_stripe_{ti}_{bi}", pts, 0.016, 6, M["cloth_white"] if bi == 0 else M["cloth_cyan"], smooth=True)
        for k in range(4):
            p = Vector(fn(k / 3, 1.0))
            B.tube(f"golem_b_scarf_fringe_{ti}_{k}", [tuple(p), (p.x + 0.012 * (k - 1.5), p.y + 0.012, p.z - 0.075 - 0.020 * (k % 2))],
                   [0.024, 0.011], 5, M["cloth_dark"], smooth=True)

    # ---- twig arms and mitts ----------------------------------------------
    B.set_collection("05_Twig_Arms")
    # left arm (viewer left, -X): bent forward holding the shield
    larm = [(-0.62, 0.10, 1.72), (-0.92, 0.24, 1.86), (-1.12, 0.38, 1.72), (-1.20, 0.50, 1.50)]
    B.tube("golem_b_arm_L", larm, [0.088, 0.072, 0.060, 0.050], 7, M["twig"], smooth=True)
    B.tube("golem_b_arm_L_fork_top", [larm[1], (-1.06, 0.34, 2.04), (-1.14, 0.38, 2.22)], [0.050, 0.038, 0.014], 6, M["twig"], smooth=True)
    B.tube("golem_b_arm_L_fork_in", [(-0.88, 0.27, 1.83), (-0.84, 0.42, 2.02), (-0.74, 0.50, 2.10)], [0.042, 0.030, 0.010], 6, M["twig_frost"], smooth=True)
    for k in range(3):
        B.tube(f"golem_b_arm_L_finger_{k}", [(-1.17, 0.44, 1.60), (-1.30 + 0.12 * k, 0.59, 1.62 - 0.05 * k), (-1.36 + 0.14 * k, 0.61, 1.54 - 0.06 * k)],
               [0.050, 0.038, 0.014], 6, M["twig"], smooth=True)
    # right arm (viewer right, +X): raised grip around the spear
    rarm = [(0.63, 0.10, 1.72), (0.93, 0.20, 1.84), (1.08, 0.30, 2.06), (1.095, 0.335, 2.25)]
    B.tube("golem_b_arm_R", rarm, [0.090, 0.074, 0.062, 0.054], 7, M["twig"], smooth=True)
    B.tube("golem_b_arm_R_fork_back", [rarm[1], (0.98, 0.04, 2.06), (1.02, -0.06, 2.22)], [0.050, 0.036, 0.012], 6, M["twig_frost"], smooth=True)
    for k in range(3):
        a = -0.5 + k * 0.5
        B.tube(f"golem_b_arm_R_finger_{k}", [(1.06, 0.34, 2.16), (1.095 + 0.11 * math.cos(a), 0.335 + 0.11 * math.sin(a), 2.24 + 0.06 * k),
                                             (1.095 + 0.07 * math.cos(a + 1.2), 0.335 + 0.07 * math.sin(a + 1.2), 2.34 + 0.05 * k)],
               [0.050, 0.040, 0.016], 6, M["twig"], smooth=True)
    # snow mitts at the twig joints
    for i, (x, y, z) in enumerate([(-1.0, 0.27, 1.84), (1.0, 0.22, 1.86)]):
        L.snow_drift(f"golem_b_arm_snow_{i}", (x, y, z + 0.04), (0.17, 0.16, 0.085), 5340 + i, [M["snow"]], 0.24, 1, 0.3)

    # ---- round crystal ice shield ------------------------------------------
    B.set_collection("06_Ice_Shield")
    sc = Vector((-1.24, 0.62, 1.48))
    N = Vector((-0.30, 0.95, 0.06)).normalized()
    V = Vector((0, 0, 1))
    U = Vector((0.95, 0.30, -0.02)).normalized()
    nseg = 20
    disc = [(math.cos(TAU * i / nseg) * 0.60, math.sin(TAU * i / nseg) * 0.60) for i in range(nseg)]
    B.extrude_poly("golem_b_shield_disc", disc, 0.13, M["ice_mid"], origin=tuple(sc), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.045, segments=2)
    inner = [(math.cos(TAU * i / 16) * 0.43, math.sin(TAU * i / 16) * 0.43) for i in range(16)]
    B.extrude_poly("golem_b_shield_inner", inner, 0.06, M["ice_pale"], origin=tuple(sc + N * 0.085), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.03, segments=1)
    L.circle_tube("golem_b_shield_rim", sc + N * 0.065, U, V, 0.608, 0.085, M["ice_pale"], segments=28, sides=8)
    L.circle_tube("golem_b_shield_rim_band", sc + N * 0.105, U, V, 0.515, 0.035, M["silver"], segments=20, sides=5)
    # eight faceted radial plates
    for k in range(8):
        a = TAU * k / 8 + PI / 8
        d = U * math.cos(a) + V * math.sin(a)
        tg = -U * math.sin(a) + V * math.cos(a)
        c = sc + d * 0.395 + N * 0.095
        B.beam(f"golem_b_shield_rib_{k}", c - d * 0.035, sc + d * 0.565 + N * 0.070, 0.075, 0.045, M["ice_white"] if k % 2 else M["ice_mid"], up=N, bevel=0.0)
    L.star_emblem("golem_b_shield_star", tuple(sc + N * 0.145), tuple(U), tuple(V), tuple(N), 0.30, M["silver"], thick=0.055, width=0.060, arms=6, branches=True, ring=False, gem=M["ice_glow"], gem_len=0.16, gem_radius=0.085)
    for k in range(8):
        a = TAU * k / 8 + 0.2
        d = U * math.cos(a) + V * math.sin(a)
        base = sc + d * 0.62 + N * 0.01
        B.crystal(f"golem_b_shield_shard_{k}", tuple(base), tuple((d * 0.82 + N * 0.40).normalized()), 0.22 + 0.07 * (k % 2), 0.085, 5 + k % 2,
                  M["ice_pale"] if k % 2 else M["ice_mid"], seed=5350 + k, twist=0.3, rough=0.22)
    for k in range(5):
        u = -0.42 + k * 0.21
        top = sc + U * u - V * math.sqrt(max(0.01, 0.60 ** 2 - u * u)) + N * 0.04
        L.icicle(f"golem_b_shield_icicle_{k}", tuple(top), 0.20 + 0.11 * ((k * 2) % 3) / 2.0, 0.050, M["icicle"], lean=(0.02 * (k - 2), 0.02), seed=5360 + k)
    # leather strap behind the shield to the twig arm
    B.tube("golem_b_shield_strap", [(-0.86, 0.44, 1.80), (-0.96, 0.50, 1.62), (-1.10, 0.46, 1.66)], 0.045, 6, M["twig"], smooth=True)

    # ---- icicle spear held upright in the right twig hand ------------------
    B.set_collection("07_Ice_Spear")
    sx, sy = 1.095, 0.335
    B.tube("golem_b_spear_shaft", [(sx, sy, 0.055), (sx + 0.006, sy, 0.72), (sx + 0.012, sy, 1.42), (sx + 0.004, sy, 2.24), (sx - 0.004, sy, 2.98)],
           [0.075, 0.070, 0.062, 0.056, 0.050], 7, M["ice_mid"], smooth=False, twist=0.32)
    B.tube("golem_b_spear_glow_vein", [(sx + 0.020, sy + 0.060, 0.28), (sx + 0.024, sy + 0.060, 1.30), (sx + 0.012, sy + 0.056, 2.32), (sx + 0.004, sy + 0.052, 2.92)],
           [0.026, 0.032, 0.028, 0.016], 6, M["ice_glow"], smooth=True)
    B.crystal("golem_b_spearhead", (sx - 0.004, sy, 2.93), (-0.02, 0.03, 1.0), 0.52, 0.150, 6, M["ice_pale"], seed=5370, twist=0.3, rough=0.18, flat=True)
    B.crystal("golem_b_spearhead_glow", (sx - 0.005, sy + 0.003, 3.02), (-0.015, 0.025, 1.0), 0.31, 0.075, 5, M["ice_glow"], seed=5371, twist=0.35, rough=0.2)
    for k in range(2):
        sgn = -1 if k == 0 else 1
        B.crystal(f"golem_b_spear_barb_{k}", (sx + sgn * 0.085, sy, 2.92), (sgn * 0.85, 0.05, 0.52), 0.24, 0.068, 5, M["ice_mid"], seed=5373 + k, twist=0.3, rough=0.22)
        B.crystal(f"golem_b_spear_barb_hi_{k}", (sx + sgn * 0.060, sy, 3.08), (sgn * 0.66, 0.04, 0.75), 0.16, 0.048, 5, M["ice_pale"], seed=5375 + k, twist=0.3, rough=0.22)
    for i, zz in enumerate((0.24, 0.82, 2.18, 2.62, 2.90)):
        L.circle_tube(f"golem_b_spear_band_{i}", (sx + 0.002 * (i - 2), sy, zz), (1, 0, 0), (0, 1, 0.0), 0.088 - 0.004 * i, 0.028, M["brass"] if i in (0, 2, 4) else M["silver"], segments=12, sides=6)
    B.crystal("golem_b_spear_butt", (sx, sy, 0.11), (0.04, 0.02, -1.0), 0.085, 0.065, 6, M["ice_mid"], seed=5378, twist=0.25, rough=0.2)
    L.snow_drift("golem_b_spear_snow", (sx + 0.004, sy + 0.01, 2.56), (0.11, 0.11, 0.065), 5380, [M["snow"]], 0.24, 1, 0.3)

    # ---- frosty twig sprig on the head -------------------------------------
    B.set_collection("08_Head_Crown")
    B.tube("golem_b_head_sprig", [(0.06, 0.04, 2.78), (0.10, 0.02, 2.93), (0.19, 0.04, 3.03), (0.24, 0.10, 3.10)],
           [0.045, 0.036, 0.026, 0.010], 6, M["twig"], smooth=True)
    for k, (bx, bz, dx, dz) in enumerate([(0.10, 2.93, -0.26, 0.22), (0.16, 2.99, 0.30, 0.10), (0.07, 2.86, -0.22, -0.02)]):
        B.tube(f"golem_b_head_sprig_leaf_{k}", [(bx, 0.03, bz), (bx + dx * 0.55, 0.05, bz + dz * 0.55 + 0.03), (bx + dx, 0.07, bz + dz)],
               [0.032, 0.036, 0.010], 5, M["twig_frost"] if k % 2 else M["ice_pale"], smooth=True)
    for k, (x, d, ln, rad, mat) in enumerate([(-0.20, (-0.55, 0.1, 0.82), 0.24, 0.085, M["ice_pale"]), (0.18, (0.52, 0.12, 0.85), 0.28, 0.09, M["ice_mid"]), (0.0, (-0.08, 0.2, 0.97), 0.20, 0.075, M["ice_glow"])]):
        B.crystal(f"golem_b_head_crystal_{k}", (0.03 + x, 0.05, 2.72), d, ln, rad, 5, mat, seed=5385 + k, twist=0.3, rough=0.2)
    L.snow_drift("golem_b_head_snow_left", (-0.28, 0.12, 2.64), (0.23, 0.20, 0.100), 5390, [M["snow"]], 0.24, 1, 0.3)

    # ---- icy ground snow drifts/tufts --------------------------------------
    B.set_collection("09_Ground_Snow")
    for i, (x, y, z, rx, ry, rz) in enumerate([(-1.42, -0.10, 0.20, 0.55, 0.62, 0.30), (1.38, -0.18, 0.20, 0.50, 0.56, 0.28), (0.25, -0.80, 0.18, 0.76, 0.42, 0.26),
                                               (-0.52, 0.88, 0.16, 0.46, 0.34, 0.20), (0.72, 0.82, 0.16, 0.42, 0.34, 0.18)]):
        L.snow_drift(f"golem_b_ground_snow_{i}", (x, y, z), (rx, ry, rz), 5395 + i, [M["snow"]], 0.24, 1)
    for k, (x, y, z, mx, my) in enumerate([(-0.86, 0.62, 0.10, -0.5, 0.3), (1.32, 0.50, 0.10, 0.5, 0.4), (-1.28, -0.45, 0.10, -0.6, -0.2)]):
        B.crystal(f"golem_b_ground_crystal_{k}", (x, y, z), (mx, my, 0.85), 0.40, 0.125, 5, M["ice_mid"] if k % 2 else M["ice_pale"], seed=5402 + k, twist=0.3, rough=0.2)

    views = [{"name": "hero", "pos": (5.4, 7.5, 3.45), "target": (0.0, 0.26, 1.68), "lens": 54, "samples": 40},
             {"name": "detail", "pos": (2.7, 5.2, 2.75), "target": (0.0, 0.35, 2.35), "lens": 58, "samples": 36}]
    L.finish(NAME, views, metadata={"family": "ice-creatures", "variant": "B rounded snowman sentinel with scarf, ice shield and spear", "height_m": 3.5},
             ground_color=(0.30, 0.41, 0.56), sun_color=(1.0, 0.87, 0.76), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.08, ground_z=-0.02)


BUILDERS = {"A": build_a, "B": build_b}
if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        if ONLY and key != ONLY:
            continue
        print("=== BUILDING GOLEM", key, "===", flush=True)
        fn()
