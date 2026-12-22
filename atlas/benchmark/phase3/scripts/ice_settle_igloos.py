"""Phase 3 Ice settlements: three authored igloo / ice-dwelling assets.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/ice_settle_igloos.py -- [A|B|C]
Outputs: phase3/sources/Phase3_IceIgloo*.blend, atlas/assets/models/benchmarks/Phase3_IceIgloo*.glb,
phase3/renders/Phase3_IceIgloo*_hero.png and hero stats JSON.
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


def make_materials(rock_pbr=True):
    M = {}
    M["ice"] = L.pbr3("p3_ice_packed_blocks", "iglacie_ice", uv_tile=1.55, rough=0.36, normal_strength=0.85, coat=0.16)
    M["snow"] = L.pbr3("p3_snow_crust", "iglacie_snow", uv_tile=1.75, rough=0.82, normal_strength=0.85)
    M["wood"] = L.pbr3("p3_weathered_timber", "iglacie_wood", uv_tile=1.1, rough=0.63, normal_strength=1.0)
    if rock_pbr:
        M["rock"] = L.pbr3("p3_glacial_rock", "iglacie_rock", uv_tile=1.8, rough=0.75, normal_strength=1.1)
    else:
        M["rock"] = B.flat("p3_dark_glacial_stone", (0.045, 0.065, 0.095), rough=0.74)
    M["deep"] = B.flat("p3_deep_glacier_ice", (0.035, 0.13, 0.27), rough=0.20, coat=0.45)
    M["ice_mid"] = B.flat("p3_mid_glacier_ice", (0.16, 0.44, 0.68), rough=0.18, metal=0.04, coat=0.45)
    M["ice_pale"] = B.flat("p3_pale_glacier_ice", (0.50, 0.76, 0.90), rough=0.16, metal=0.03, coat=0.5)
    M["ice_white"] = B.flat("p3_frosted_ice_edge", (0.78, 0.90, 0.97), rough=0.24, coat=0.25)
    M["amber"] = B.flat("p3_warm_window_amber", (1.0, 0.56, 0.20), rough=0.15, emit_color=(1.0, 0.42, 0.10), emit_strength=3.2)
    M["amber_soft"] = B.flat("p3_lantern_amber", (1.0, 0.64, 0.28), rough=0.18, emit_color=(1.0, 0.48, 0.14), emit_strength=2.2)
    M["glass_cyan"] = B.flat("p3_window_glacier_cyan", (0.10, 0.48, 0.74), rough=0.12, emit_color=(0.06, 0.46, 0.86), emit_strength=1.35, coat=0.5)
    M["glass_dark"] = B.flat("p3_window_dark_blue", (0.015, 0.055, 0.11), rough=0.10, metal=0.35)
    M["cyan_glow"] = B.flat("p3_rune_cyan_glow", (0.25, 0.78, 0.96), rough=0.2, emit_color=(0.12, 0.66, 1.0), emit_strength=2.4)
    M["crystal"] = B.flat("p3_ice_crystal_glow", (0.30, 0.78, 0.95), rough=0.12, emit_color=(0.09, 0.52, 0.86), emit_strength=1.0, coat=0.6)
    M["iron"] = B.flat("p3_forged_dark_iron", (0.045, 0.06, 0.075), rough=0.48, metal=0.72)
    M["bronze"] = B.flat("p3_frosted_bronze", (0.46, 0.36, 0.23), rough=0.5, metal=0.72)
    M["silver"] = B.flat("p3_silver_inlay", (0.62, 0.76, 0.84), rough=0.30, metal=0.66)
    M["bone"] = B.flat("p3_antler_ivory", (0.78, 0.72, 0.60), rough=0.55)
    M["bone_dark"] = B.flat("p3_antler_weathered", (0.46, 0.37, 0.26), rough=0.62)
    M["cord"] = B.flat("p3_hemp_cord", (0.50, 0.38, 0.23), rough=0.88)
    M["leather"] = B.flat("p3_dark_leather", (0.18, 0.09, 0.05), rough=0.72)
    M["cloth_red"] = B.flat("p3_wool_crimson", (0.45, 0.055, 0.06), rough=0.9, double_sided=True)
    M["cloth_blue"] = B.flat("p3_wool_midnight", (0.03, 0.09, 0.24), rough=0.9, double_sided=True)
    M["cloth_cyan"] = B.flat("p3_wool_frost_blue", (0.13, 0.36, 0.55), rough=0.88, double_sided=True)
    M["cloth_white"] = B.flat("p3_wool_snow_white", (0.82, 0.88, 0.92), rough=0.9, double_sided=True)
    M["coal"] = B.flat("p3_coal_black", (0.018, 0.02, 0.026), rough=0.72)
    M["fish_silver"] = B.flat("p3_fish_silver_scales", (0.36, 0.56, 0.70), rough=0.28, metal=0.30, coat=0.22)
    M["fish_fin"] = B.flat("p3_fish_dark_fins", (0.055, 0.13, 0.21), rough=0.40, metal=0.08)
    M["fish_belly"] = B.flat("p3_fish_pale_belly", (0.80, 0.87, 0.89), rough=0.34, metal=0.12)
    M["fish_salmon"] = B.flat("p3_fish_salmon_scales", (0.72, 0.25, 0.16), rough=0.34, metal=0.05, coat=0.20)
    M["fish_salmon_fin"] = B.flat("p3_fish_salmon_fins", (0.34, 0.09, 0.06), rough=0.42)
    M["fish_peach"] = B.flat("p3_fish_peach_belly", (0.92, 0.60, 0.43), rough=0.36)
    M["fish_teal"] = B.flat("p3_fish_teal_scales", (0.08, 0.38, 0.44), rough=0.28, metal=0.22, coat=0.22)
    M["fish_teal_fin"] = B.flat("p3_fish_teal_fins", (0.025, 0.15, 0.19), rough=0.40)
    return M


def dome_blocks(label, cx, cy, R, depth, zs, zh, nc, ns, M, emax=1.43, gap=0.016, bevel=0.036, seed=1):
    rr = random.Random(seed)
    emax = min(emax, 1.45)
    for c in range(nc):
        e0 = emax * c / nc + 0.004
        e1 = emax * (c + 1) / nc - 0.010
        n = ns[c] if c < len(ns) else max(5, int(ns[-1] * (3 / 4)))
        stag = 0.5 if c % 2 else 0.0
        for k in range(n):
            a0 = (k + stag) * TAU / n
            a1 = a0 + TAU / n - gap
            u = rr.random()
            if u < 0.55:
                mat = M["snow"]
            elif u < 0.945:
                mat = M["ice"]
            elif u < 0.957 and c < 3:
                mat = M["deep"]
            elif u < 0.972:
                mat = M["ice"]
            else:
                mat = M["ice_pale"]
            L.dome_block(f"{label}_block_c{c}_{k}", cx, cy, R, depth, zs, zh, a0, a1, e0, e1, mat, bevel=bevel, jitter=0.022)


def dome_core(label, cx, cy, R, zs, zh, mat, segments=18, inset=0.17):
    prof = []
    for i in range(9):
        e = (PI / 2) * i / 9
        prof.append((max(0.12, (R - inset) * math.cos(e)), zs + (zh - 0.06) * math.sin(e)))
    prof.append((0.0, zs + zh - 0.06))
    B.lathe(label + "_core", prof, segments, mat, center=(cx, cy, 0), smooth=False)


def arch_stones(label, cx, y_center, z_spring, r_in, r_out, depth, n, M, mats=None, bevel=0.05, yaw=0.0):
    """Semicircular arch of individually modelled voussoirs in the XZ plane, extruded along Y."""
    mats = mats or [M["ice"], M["ice"], M["snow"], M["ice_pale"], M["deep"]]
    rr = random.Random(int(cx * 97 + y_center * 31 + n * 13))
    for k in range(n):
        a0 = PI * k / n + 0.007
        a1 = PI * (k + 1) / n - 0.007
        q = []
        for r, a in ((r_in, a0), (r_out, a0), (r_out, a1), (r_in, a1)):
            q.append((cx + math.cos(a) * r, z_spring + math.sin(a) * r))
        B.extrude_poly(f"{label}_{k}", q, depth, mats[rr.randrange(len(mats))], origin=(0, y_center, 0),
                       U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=bevel, segments=1)


def antler(label, base, side, scale, M, forward=0.0, seed=0):
    rr = random.Random(seed)
    bx, by, bz = base
    s = scale
    main = [(bx, by, bz), (bx + side * 0.20 * s, by + 0.04 * s + forward * 0.3, bz + 0.26 * s),
            (bx + side * 0.42 * s, by + 0.05 * s + forward * 0.6, bz + 0.52 * s),
            (bx + side * 0.60 * s, by + 0.00 * s + forward * 0.7, bz + 0.86 * s),
            (bx + side * 0.52 * s, by - 0.05 * s + forward * 0.5, bz + 1.10 * s)]
    B.tube(f"{label}_main", main, [0.085 * s, 0.074 * s, 0.062 * s, 0.048 * s, 0.020 * s], 7, M["bone"], smooth=True)
    branches = [
        ([main[1], (bx + side * 0.22 * s, by + 0.05 * s, bz + 0.52 * s), (bx + side * 0.13 * s, by + 0.06 * s, bz + 0.76 * s)], [0.050 * s, 0.040 * s, 0.014 * s]),
        ([main[2], (bx + side * 0.56 * s, by + 0.03 * s, bz + 0.72 * s), (bx + side * 0.60 * s, by + 0.02 * s, bz + 0.95 * s)], [0.050 * s, 0.038 * s, 0.014 * s]),
        ([main[3], (bx + side * 0.79 * s, by - 0.03 * s, bz + 1.02 * s), (bx + side * 0.84 * s, by - 0.05 * s, bz + 1.20 * s)], [0.042 * s, 0.030 * s, 0.012 * s]),
    ]
    for i, (pts, rad) in enumerate(branches):
        B.tube(f"{label}_tine_{i}", pts, rad, 6, M["bone"], smooth=True)
    # carved base collar
    B.tube(f"{label}_collar", [(bx, by, bz - 0.03 * s), (bx + side * 0.03 * s, by + 0.01 * s, bz + 0.08 * s)],
           [0.115 * s, 0.10 * s], 8, M["leather"], smooth=True)


def hanging_lantern(prefix, hook, glass, metal, M, s=1.0, chain=0.36):
    x, y, z = hook
    B.tube(f"{prefix}_chain", [(x, y, z), (x, y, z - chain)], 0.022 * s, 6, metal, smooth=True)
    B.ring_torus(f"{prefix}_eye", (x, y, z - chain - 0.02), 0.07 * s, 0.018 * s, metal, segments=12, sides=6, axis="Y")
    zc = z - chain - 0.10 * s
    B.lathe(f"{prefix}_cap", [(0.30 * s, 0.0), (0.26 * s, 0.10 * s), (0.13 * s, 0.24 * s), (0.045 * s, 0.36 * s)], 6, metal, center=(x, y, zc - 0.34 * s), smooth=False)
    B.lathe(f"{prefix}_glass", [(0.15 * s, 0.0), (0.23 * s, 0.06 * s), (0.23 * s, 0.40 * s), (0.15 * s, 0.46 * s)], 6, glass, center=(x, y, zc - 0.34 * s - 0.42 * s), smooth=False)
    B.lathe(f"{prefix}_base", [(0.035 * s, 0.0), (0.16 * s, 0.055 * s), (0.25 * s, 0.145 * s), (0.285 * s, 0.20 * s)], 6, metal, center=(x, y, zc - 0.34 * s - 0.42 * s - 0.20 * s), smooth=False)
    B.crystal(f"{prefix}_drop", (x, y, zc - 0.34 * s - 0.42 * s - 0.20 * s), (0, 0, -1), 0.28 * s, 0.075 * s, 6, glass, seed=int(zc * 131) % 9973, twist=0.25, rough=0.18)
    # four corner ribs on the glass body
    for k in range(4):
        a = PI / 4 + k * PI / 2
        px, py = x + math.cos(a) * 0.215 * s, y + math.sin(a) * 0.215 * s
        B.beam(f"{prefix}_rib_{k}", (px, py, zc - 0.34 * s - 0.44 * s), (px, py, zc - 0.34 * s - 0.04 * s), 0.030 * s, 0.034 * s, metal, up=(math.cos(a), math.sin(a), 0), bevel=0.007)


# ===========================================================================
# IGLOO A - classic block-built domed igloo with recessed arched tunnel
# ===========================================================================
def build_a():
    NAME = "Phase3_IceIglooA"
    L.init(NAME, seed=3101, samples=30)
    M = make_materials()
    cx, cy, R, depth, zs, zh = 0.0, -0.18, 2.72, 0.46, 0.12, 3.70

    # ---- snow / stone platform -------------------------------------------
    B.set_collection("01_Platform")
    B.lathe("igloo_a_foundation", [(3.02, -0.07), (3.06, 0.05), (2.94, 0.15), (2.72, 0.20), (2.45, 0.20)], 16, M["snow"], center=(0, 0.05, 0), smooth=False, cap_ends=False)
    B.lathe("igloo_a_foundation_ice_lip", [(3.03, -0.07), (3.08, 0.02), (3.02, 0.075)], 16, M["rock"], center=(0, 0.05, 0), smooth=False)
    rr = random.Random(311)
    for k in range(16):
        a = TAU * k / 16 + 0.09
        r = 2.70
        if abs(math.cos(a)) < 0.17 and math.sin(a) > 0:
            continue
        mat = M["rock"] if k % 4 in (0, 2) else (M["ice"] if k % 5 == 0 else M["snow"])
        B.box(f"igloo_a_plinth_block_{k}", (math.cos(a) * r, 0.05 + math.sin(a) * r, 0.16), (1.02, 0.42, 0.23), mat,
              rot=(0, 0, a + PI / 2), bevel=0.055, segments=1)
    # broad irregular stone steps
    for i, (yy, ww, dd, zz, mat) in enumerate([(2.92, 2.35, 0.68, 0.125, M["rock"]), (3.52, 2.65, 0.62, 0.075, M["rock"]), (4.06, 2.35, 0.46, 0.035, M["snow"])]):
        B.box(f"igloo_a_step_{i}", (0.0, yy, zz), (ww, dd, 0.19), mat, bevel=0.075, segments=2, rot=(0, 0, 0.015 * (-1) ** i))

    # ---- block-built dome ------------------------------------------------
    B.set_collection("02_Dome_Courses")
    dome_core("igloo_a", cx, cy, R, zs, zh, M["deep"], 20, inset=0.30)
    dome_blocks("igloo_a", cx, cy, R, depth, zs, zh, 8, [24, 22, 20, 17, 14, 12, 10, 8], M, seed=3120)
    # roof snow drift cap and wind-packed shoulders
    top = zs + zh
    L.snow_drift("igloo_a_roof_drift_main", (0.04, cy - 0.04, top + 0.02), (1.18, 1.12, 0.33), 3130, [M["snow"]], 0.20, 2, 0.25)
    L.snow_drift("igloo_a_roof_drift_side", (0.62, cy + 0.30, top - 0.28), (0.64, 0.56, 0.20), 3131, [M["snow"]], 0.22, 1)
    L.snow_drift("igloo_a_roof_drift_back", (-0.72, cy - 0.38, top - 0.22), (0.62, 0.58, 0.19), 3132, [M["snow"]], 0.22, 1)
    for i, (az, e, r1, r2, hh) in enumerate([(0.95, 1.12, 0.62, 0.48, 0.16), (2.2, 1.16, 0.72, 0.5, 0.18), (4.0, 1.10, 0.68, 0.52, 0.16), (5.35, 1.18, 0.58, 0.46, 0.15)]):
        r = (R - 0.02) * math.cos(e)
        L.snow_drift(f"igloo_a_shoulder_snow_{i}", (cx + math.cos(az) * r, cy + math.sin(az) * r, zs + zh * math.sin(e) + 0.07),
                     (r1, r2, hh), 3140 + i, [M["snow"]], 0.25, 1)

    # ---- recessed arched entrance tunnel ----------------------------------
    B.set_collection("03_Entrance_Tunnel")
    y_mid, arch_depth, r_in, r_out, z_spring = 2.80, 1.30, 0.70, 1.18, 1.06
    # tunnel floor
    B.box("igloo_a_tunnel_floor", (0.0, 2.66, 0.205), (1.82, 1.78, 0.10), M["snow"], bevel=0.045, segments=1)
    for s in (-1, 1):
        for c in range(4):
            for j in range(2):
                yy = 2.27 + j * 0.60 + (0.0 if c % 2 else 0.02)
                zz = 0.33 + c * 0.22
                mat = [M["ice"], M["snow"], M["ice"], M["snow"]][(c + j) % 4] if s < 0 else [M["snow"], M["ice"], M["ice_pale"], M["snow"]][(c + j) % 4]
                B.box(f"igloo_a_tunnel_jamb_{s}_{c}_{j}", (s * 0.905, yy, zz + 0.11), (0.38, 0.585, 0.225), mat, bevel=0.042, segments=1,
                      rot=(0.01 * (-1) ** (c + j), 0.0, 0.012 * (-1) ** j))
        # snowy buttress pillow hugging the tunnel mouth
        L.snow_drift(f"igloo_a_tunnel_snow_{s}", (s * 1.05, 2.42, 0.34), (0.55, 0.72, 0.44), 3160 + s, [M["snow"]], 0.22, 2)
    arch_stones("igloo_a_tunnel_voussoir", 0.0, y_mid, z_spring, r_in, r_out, arch_depth, 11, M,
                mats=[M["ice"], M["ice"], M["snow"], M["ice_pale"], M["ice"], M["deep"]], bevel=0.05)
    # projecting keystone plaque on the front of the arch
    kz = z_spring + r_out - 0.02
    B.extrude_poly("igloo_a_keystone", [(-0.22, -0.16), (0.22, -0.16), (0.27, 0.12), (0.0, 0.34), (-0.27, 0.12)], 0.30, M["ice_pale"],
                   origin=(0.0, y_mid + arch_depth * 0.5 + 0.06, kz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.05, segments=2)
    L.star_emblem("igloo_a_keystone_star", (0, y_mid + arch_depth * 0.5 + 0.215, kz + 0.045), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.185,
                  M["silver"], thick=0.032, width=0.035, arms=6, ring=True, gem=M["cyan_glow"], gem_len=0.085, gem_radius=0.055)
    # snow on the arch shoulders + a few icicles under the front lip
    for s in (-1, 1):
        L.snow_drift(f"igloo_a_arch_snow_{s}", (s * 0.86, 3.34, 1.72), (0.38, 0.28, 0.19), 3170 + s, [M["snow"]], 0.24, 1)
        for k in range(3):
            L.icicle(f"igloo_a_eave_icicle_{s}_{k}", (s * (0.78 + 0.13 * k), 3.43, 1.23 - 0.03 * k), 0.20 + 0.08 * ((k + (s > 0)) % 2), 0.045, M["ice_pale"],
                     lean=(s * 0.02, 0.015), seed=3180 + k + s * 3)

    # ---- wooden arched door, recessed in the tunnel ------------------------
    B.set_collection("04_Door")
    yd = 2.68
    hw, zs_d, top_r = 0.69, 1.00, 0.69
    # dark arch backing (gives a rounded silhouette behind the plank ends)
    back = [(-hw, 0.20), (hw, 0.20), (hw, zs_d)] + [(hw * math.cos(a), zs_d + top_r * math.sin(a)) for a in [PI * i / 12 for i in range(1, 12)]] + [(-hw, zs_d)]
    B.extrude_poly("igloo_a_door_arch_backing", back, 0.10, M["bone_dark"], origin=(0.0, yd - 0.095, 0.0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.028)
    n_pl = 8
    pw = 2 * hw / n_pl
    for i in range(n_pl):
        xc = -hw + pw * (i + 0.5)
        edge = min(hw, abs(xc) + pw * 0.5)
        ztop = zs_d + math.sqrt(max(0.0, top_r * top_r - edge * edge))
        B.box(f"igloo_a_door_plank_{i}", (xc, yd, (0.21 + ztop) * 0.5), (pw - 0.018, 0.085, ztop - 0.21), M["wood"], bevel=0.022, segments=1,
              rot=(0, 0, 0.0))
    # iron strap hinges, studs and ring pull
    for h, zz in enumerate((0.56, 1.14)):
        B.beam(f"igloo_a_door_strap_{h}", (-hw + 0.03, yd + 0.06, zz), (hw - 0.03, yd + 0.06, zz), 0.085, 0.032, M["iron"], up=(0, 1, 0), bevel=0.012)
        for k in range(6):
            x = -hw + 0.11 + k * (2 * hw - 0.22) / 5
            B.sphere_uv(f"igloo_a_door_rivet_{h}_{k}", (x, yd + 0.082, zz), (0.030, 0.020, 0.030), M["bronze"], segments=8, rings=5)
    B.ring_torus("igloo_a_door_ring_plate", (0.34, yd + 0.068, 0.90), 0.085, 0.022, M["iron"], segments=16, sides=6, axis="Y")
    B.ring_torus("igloo_a_door_ring", (0.34, yd + 0.135, 0.86), 0.105, 0.023, M["bronze"], segments=18, sides=7, axis="Y")
    B.sphere_uv("igloo_a_door_knob", (0.34, yd + 0.11, 0.90), (0.045, 0.035, 0.045), M["bronze"], segments=10, rings=6)
    # carved framing beams around the arch on the tunnel front
    for s in (-1, 1):
        B.beam(f"igloo_a_arch_trim_jamb_{s}", (s * (r_in + 0.035), y_mid + arch_depth * 0.5 + 0.035, 0.26), (s * (r_in + 0.035), y_mid + arch_depth * 0.5 + 0.035, z_spring), 0.085, 0.075, M["wood"], up=(0, 1, 0), bevel=0.018)
        B.sphere_uv(f"igloo_a_arch_trim_knob_{s}", (s * (r_in + 0.035), y_mid + arch_depth * 0.5 + 0.095, 0.34), (0.065, 0.04, 0.065), M["bronze"], segments=10, rings=6)

    # ---- warm round window on the front-right dome -------------------------
    B.set_collection("05_Window")
    az, e = 0.66, 0.36
    n = Vector((math.cos(az), math.sin(az), 0.0))
    U = Vector((-math.sin(az), math.cos(az), 0.0))
    V = Vector((0, 0, 1))
    rr0 = R * math.cos(e) + 0.075
    wc = Vector((cx + math.cos(az) * rr0, cy + math.sin(az) * rr0, zs + zh * math.sin(e) + 0.03))
    N = (n + V * 0.16).normalized()
    glass_poly = [(math.cos(TAU * i / 18) * 0.36, math.sin(TAU * i / 18) * 0.36) for i in range(18)]
    B.extrude_poly("igloo_a_window_glass", glass_poly, 0.055, M["amber"], origin=tuple(wc + N * 0.02), U=tuple(U), V=tuple(V), N=tuple(N))
    L.circle_tube("igloo_a_window_frame", wc + N * 0.085, U, V, 0.40, 0.088, M["ice_pale"], segments=26, sides=8)
    L.circle_tube("igloo_a_window_inner_rim", wc + N * 0.145, U, V, 0.345, 0.028, M["wood"], segments=26, sides=6)
    B.beam("igloo_a_window_mullion_v", wc + V * (-0.35) + N * 0.135, wc + V * 0.35 + N * 0.135, 0.046, 0.046, M["wood"], up=N, bevel=0.010)
    B.beam("igloo_a_window_mullion_h", wc - U * 0.35 + N * 0.138, wc + U * 0.35 + N * 0.138, 0.046, 0.046, M["wood"], up=N, bevel=0.010)
    # snowy sill and little icicles below the round window
    sill = wc + V * (-0.46)
    B.beam("igloo_a_window_sill", sill - U * 0.46 - N * 0.03, sill + U * 0.46 - N * 0.03, 0.20, 0.26, M["snow"], up=(0, 0, 1), bevel=0.045, segments=2)
    L.snow_drift("igloo_a_window_snow", (sill.x, sill.y + 0.05, sill.z + 0.10), (0.46, 0.22, 0.13), 3211, [M["snow"]], 0.22, 1)
    for k in range(3):
        L.icicle(f"igloo_a_window_icicle_{k}", tuple(sill + U * (-0.25 + 0.25 * k) + N * 0.09 + V * (-0.08)), 0.16 + 0.07 * (k % 2), 0.036, M["ice_white"], seed=3215 + k)

    # ---- roof vent / chimney ----------------------------------------------
    B.set_collection("06_Vent")
    vaz, ve = 2.38, 0.98
    vr = (R - 0.22) * math.cos(ve)
    vx, vy, vz = cx + math.cos(vaz) * vr, cy + math.sin(vaz) * vr, zs + zh * math.sin(ve) - 0.10
    B.tube("igloo_a_vent_pipe", [(vx, vy, vz), (vx + 0.02, vy, vz + 0.42), (vx + 0.05, vy + 0.01, vz + 0.86), (vx + 0.07, vy + 0.02, vz + 1.18)],
           [0.31, 0.27, 0.235, 0.22], 10, M["iron"], smooth=True)
    B.lathe("igloo_a_vent_collar", [(0.46, 0.0), (0.44, 0.11), (0.36, 0.22), (0.30, 0.26)], 10, M["ice"], center=(vx, vy, vz - 0.04), smooth=False)
    B.lathe("igloo_a_vent_band", [(0.30, 0.0), (0.33, 0.04), (0.33, 0.13), (0.29, 0.17)], 12, M["bronze"], center=(vx + 0.055, vy + 0.01, vz + 0.84), smooth=False)
    B.lathe("igloo_a_vent_cap", [(0.30, 0.0), (0.42, 0.08), (0.46, 0.16), (0.30, 0.25), (0.0, 0.29)], 12, M["bronze"], center=(vx + 0.07, vy + 0.02, vz + 1.16), smooth=False)
    L.snow_drift("igloo_a_vent_snow", (vx + 0.07, vy + 0.02, vz + 1.44), (0.40, 0.37, 0.17), 3230, [M["snow"]], 0.22, 1)
    for k in range(4):
        a = TAU * k / 4 + 0.4
        B.box(f"igloo_a_vent_sleeve_{k}", (vx + math.cos(a) * 0.37, vy + math.sin(a) * 0.37, vz + 0.14), (0.31, 0.20, 0.32), M["ice"] if k % 2 else M["snow"], rot=(0, 0, a + PI / 2), bevel=0.04)

    # ---- antler trophy above the entrance ---------------------------------
    B.set_collection("07_Antler_Ornament")
    af = y_mid + arch_depth * 0.5
    B.box("igloo_a_antler_mount", (0.0, af + 0.15, kz + 0.42), (0.44, 0.20, 0.25), M["wood"], bevel=0.045, segments=2, rot=(0.12, 0, 0))
    for s in (-1, 1):
        antler(f"igloo_a_antler_{s}", (s * 0.07, af + 0.16, kz + 0.42), s, 1.0, M, forward=0.04, seed=3240 + s)
    B.sphere_uv("igloo_a_antler_boss", (0.0, af + 0.28, kz + 0.42), (0.13, 0.075, 0.13), M["bronze"], segments=12, rings=7)
    L.star_emblem("igloo_a_antler_star", (0, af + 0.345, kz + 0.42), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.085, M["silver"], thick=0.022, arms=6, branches=False)

    # ---- wind-blown drifts around the base --------------------------------
    B.set_collection("08_Snow_Drifts")
    for i, (x, y, z, rx, ry, rz) in enumerate([(-2.45, 1.55, 0.30, 1.0, 1.15, 0.52), (2.40, 1.25, 0.27, 0.95, 1.10, 0.50), (-2.20, -1.75, 0.28, 1.1, 0.95, 0.48),
                                               (2.25, -1.85, 0.28, 1.05, 0.9, 0.48), (0.15, -2.65, 0.27, 1.45, 0.72, 0.46), (-1.3, 3.8, 0.10, 0.80, 0.62, 0.28), (1.55, 3.65, 0.10, 0.72, 0.58, 0.25)]):
        L.snow_drift(f"igloo_a_drift_{i}", (x, y, z), (rx, ry, rz), 3260 + i, [M["snow"]], 0.24, 2 if i < 5 else 1)

    views = [{"name": "hero", "pos": (8.6, 12.3, 5.4), "target": (0.0, 0.65, 2.05), "lens": 55, "samples": 36},
             {"name": "detail", "pos": (2.6, 8.6, 2.6), "target": (0.0, 2.9, 1.55), "lens": 57, "samples": 32}]
    L.finish(NAME, views, metadata={"family": "ice-settlements", "variant": "A classic domed igloo", "texture_sets": ["iglacie_ice", "iglacie_snow", "iglacie_wood", "iglacie_rock"]},
             ground_color=(0.30, 0.41, 0.56), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.10)


# ===========================================================================
# IGLOO B - two connected domes, decorated entrance, fish drying rack
# ===========================================================================
def barrel_blocks(label, x0, x1, yc, radius, depth, zs, a_max, nx, na, M, seed=0):
    """Curved snow-block barrel vault running along X (axis at y=yc, z=zs)."""
    rr = random.Random(seed)
    for r in range(na):
        a0 = -a_max + 2 * a_max * r / na + 0.010
        a1 = -a_max + 2 * a_max * (r + 1) / na - 0.010
        stag = 0.5 if r % 2 else 0.0
        for k in range(nx):
            b0 = x0 + (k + stag) * (x1 - x0) / nx + 0.008
            b1 = min(x1, b0 + (x1 - x0) / nx - 0.016)
            if b1 - b0 < 0.08:
                continue
            verts = []
            for inner in (False, True):
                rr_i = radius - (depth if inner else 0.0)
                for (xx, aa) in ((b0, a0), (b1, a0), (b1, a1), (b0, a1)):
                    verts.append((xx, yc + math.sin(aa) * rr_i, zs + math.cos(aa) * rr_i))
            faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            u = rr.random()
            mat = M["snow"] if u < 0.5 else (M["ice"] if u < 0.9 else M["ice_pale"])
            B.mesh_obj(f"{label}_r{r}_{k}", verts, faces, mat, smooth=False, bevel=0.0)


def grid_sheet(name, rowsZ, colsU, fn, mat, thickness=0.025):
    """Closed cloth sheet: fn(u, v) -> Vector on mid surface; thickness applied along local normal quaternion."""
    verts, faces = [], []
    rows, cols = len(rowsZ), len(colsU)
    # compute parametric surface points and normals
    pts = [[Vector(fn(u, v)) for u in colsU] for v in rowsZ]
    nrm = [[None] * cols for _ in range(rows)]
    for j in range(rows):
        for i in range(cols):
            a, b = pts[j][i], pts[j][min(i + 1, cols - 1)] if i < cols - 1 else pts[j][i]
            left = pts[j][i - 1] if i > 0 else pts[j][i]
            du = (pts[j][min(i + 1, cols - 1)] - left)
            up = (pts[max(j - 1, 0)][i] - pts[min(j + 1, rows - 1)][i])
            nv = du.cross(up)
            if nv.length < 1e-7:
                nv = Vector((0, 1, 0))
            nrm[j][i] = nv.normalized()
    for j in range(rows):
        for i in range(cols):
            verts.append(tuple(pts[j][i] + nrm[j][i] * thickness * 0.5))
    off = rows * cols
    for j in range(rows):
        for i in range(cols):
            verts.append(tuple(pts[j][i] - nrm[j][i] * thickness * 0.5))
    for j in range(rows - 1):
        for i in range(cols - 1):
            a = j * cols + i
            b = a + 1
            c = a + cols + 1
            d = a + cols
            faces.append((a, b, c, d))
            faces.append((off + d, off + c, off + b, off + a))
    # stitch all four edges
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
    obj = B.mesh_obj(name, verts, faces, mat, smooth=True)
    return pts, nrm


def build_b():
    NAME = "Phase3_IceIglooB"
    L.init(NAME, seed=3201, samples=30)
    M = make_materials(rock_pbr=False)

    # ---- platform ---------------------------------------------------------
    B.set_collection("01_Platform")
    B.lathe("igloo_b_foundation", [(4.02, -0.07), (4.07, 0.05), (3.94, 0.16), (3.72, 0.22), (3.48, 0.22)], 16, M["snow"], center=(0.10, 0.05, 0), smooth=False, cap_ends=False)
    B.lathe("igloo_b_foundation_lip", [(4.04, -0.07), (4.09, 0.015), (4.02, 0.085)], 16, M["rock"], center=(0.10, 0.05, 0), smooth=False)
    for k in range(16):
        a = TAU * k / 16 + 0.08
        if abs(math.cos(a)) < 0.25 and math.sin(a) > 0:
            continue
        mat = M["rock"] if k % 4 in (0, 2) else (M["ice"] if k % 5 == 0 else M["snow"])
        B.box(f"igloo_b_plinth_block_{k}", (0.10 + math.cos(a) * 3.63, 0.05 + math.sin(a) * 3.63, 0.17), (1.24, 0.45, 0.24), mat,
              rot=(0, 0, a + PI / 2), bevel=0.06, segments=1)
    for i, (yy, ww, dd, zz, mat) in enumerate([(3.12, 2.75, 0.66, 0.13, M["rock"]), (3.72, 3.0, 0.64, 0.08, M["rock"]), (4.30, 2.45, 0.46, 0.04, M["snow"])]):
        B.box(f"igloo_b_step_{i}", (0.1, yy, zz), (ww, dd, 0.19), mat, bevel=0.075, segments=2, rot=(0, 0, 0.012 * (-1) ** i))

    # ---- two connected domes + barrel-vault link --------------------------
    B.set_collection("02_Dome_Courses")
    d1 = (-1.82, -0.02, 2.58, 0.44, 0.12, 3.92)
    d2 = (2.02, 0.12, 2.16, 0.38, 0.12, 2.98)
    dome_core("igloo_b_left", d1[0], d1[1], d1[2], d1[4], d1[5], M["deep"], 20, inset=0.30)
    dome_core("igloo_b_right", d2[0], d2[1], d2[2], d2[4], d2[5], M["deep"], 18, inset=0.30)
    dome_blocks("igloo_b_left", d1[0], d1[1], d1[2], d1[3], d1[4], d1[5], 8, [18, 15, 12, 10, 9, 8, 8, 8], M, seed=3220)
    dome_blocks("igloo_b_right", d2[0], d2[1], d2[2], d2[3], d2[4], d2[5], 7, [15, 13, 11, 9, 8, 8, 7], M, seed=3230)
    # connecting barrel vault between the two domes
    B.box("igloo_b_link_core", (0.15, 0.02, 1.30), (2.10, 2.50, 2.35), M["snow"], bevel=0.22, segments=1)
    barrel_blocks("igloo_b_link_vault", -0.88, 1.22, 0.02, 1.58, 0.38, 1.15, 1.25, 6, 8, M, seed=3235)
    # roof drifts
    L.snow_drift("igloo_b_left_roof_drift", (d1[0] + 0.04, d1[1] - 0.02, 4.05), (1.20, 1.12, 0.34), 3240, [M["snow"]], 0.20, 1, 0.25)
    L.snow_drift("igloo_b_left_roof_side", (d1[0] + 0.65, d1[1] + 0.35, 3.74), (0.62, 0.56, 0.20), 3241, [M["snow"]], 0.22, 1)
    L.snow_drift("igloo_b_right_roof_drift", (d2[0] - 0.05, d2[1] + 0.0, 3.10), (1.04, 0.98, 0.30), 3242, [M["snow"]], 0.20, 1, 0.25)
    L.snow_drift("igloo_b_link_ridge_snow", (0.20, 0.0, 2.76), (1.25, 0.62, 0.26), 3243, [M["snow"]], 0.22, 1)
    L.snow_drift("igloo_b_link_ridge_snow2", (0.52, 0.22, 2.72), (0.72, 0.55, 0.22), 3244, [M["snow"]], 0.24, 1)
    for i, (az, e, r1, r2, hh) in enumerate([(0.9, 1.10, 0.62, 0.48, 0.16), (2.3, 1.16, 0.70, 0.5, 0.18), (4.15, 1.10, 0.68, 0.52, 0.16), (5.4, 1.18, 0.58, 0.46, 0.15)]):
        r = (d1[2] - 0.03) * math.cos(e)
        L.snow_drift(f"igloo_b_left_shoulder_{i}", (d1[0] + math.cos(az) * r, d1[1] + math.sin(az) * r, d1[4] + d1[5] * math.sin(e) + 0.08),
                     (r1, r2, hh), 3250 + i, [M["snow"]], 0.25, 1)
    for i, (az, e, r1, r2, hh) in enumerate([(1.05, 1.1, 0.55, 0.44, 0.15), (3.42, 1.18, 0.62, 0.48, 0.16)]):
        r = (d2[2] - 0.03) * math.cos(e)
        L.snow_drift(f"igloo_b_right_shoulder_{i}", (d2[0] + math.cos(az) * r, d2[1] + math.sin(az) * r, d2[4] + d2[5] * math.sin(e) + 0.07),
                     (r1, r2, hh), 3256 + i, [M["snow"]], 0.25, 1)

    # ---- decorated arched entrance (centre of the link) -------------------
    B.set_collection("03_Decorated_Entrance")
    ex, y_mid, arch_depth, r_in, r_out, z_spring = 0.12, 2.78, 1.30, 0.82, 1.34, 1.22
    B.box("igloo_b_tunnel_floor", (ex, 2.6, 0.215), (2.1, 1.86, 0.11), M["snow"], bevel=0.045, segments=1)
    for s in (-1, 1):
        for c in range(4):
            for j in range(2):
                yy = 2.25 + j * 0.60 + (0.0 if c % 2 else 0.02)
                zz = 0.36 + c * 0.245
                mats_pool = [M["ice"], M["snow"], M["ice_pale"], M["snow"]] if s < 0 else [M["snow"], M["ice"], M["snow"], M["ice"]]
                B.box(f"igloo_b_tunnel_jamb_{s}_{c}_{j}", (ex + s * 1.035, yy, zz + 0.12), (0.40, 0.585, 0.245), mats_pool[(c + j) % 4], bevel=0.042, segments=1,
                      rot=(0.01 * (-1) ** (c + j), 0, 0.012 * (-1) ** j))
        L.snow_drift(f"igloo_b_tunnel_snow_{s}", (ex + s * 1.28, 2.42, 0.36), (0.62, 0.78, 0.48), 3270 + s, [M["snow"]], 0.22, 1)
        # carved totem posts flanking the porch
        B.lathe(f"igloo_b_totem_{s}", [(0.17, 0.0), (0.16, 0.14), (0.135, 0.55), (0.14, 0.96), (0.08, 1.18)],
                7, M["wood"], center=(ex + s * 1.58, 3.18, 0.18), smooth=False)
        B.sphere_uv(f"igloo_b_totem_ice_cap_{s}", (ex + s * 1.58, 3.18, 1.38), (0.20, 0.20, 0.14), M["snow"], segments=12, rings=7)
        for k in range(3):
            L.circle_tube(f"igloo_b_totem_band_{s}_{k}", (ex + s * 1.58, 3.18, 0.55 + 0.24 * k), (1, 0, 0), (0, 1, 0), 0.15, 0.032, M["cloth_red"] if k == 1 else M["bronze"], segments=8, sides=4)
    arch_stones("igloo_b_tunnel_voussoir", ex, y_mid, z_spring, r_in, r_out, arch_depth, 13, M,
                mats=[M["snow"], M["ice"], M["ice"], M["ice_pale"], M["deep"], M["ice"]], bevel=0.05)
    kz = z_spring + r_out - 0.02
    B.extrude_poly("igloo_b_keystone", [(-0.26, -0.17), (0.26, -0.17), (0.32, 0.13), (0.0, 0.43), (-0.32, 0.13)], 0.32, M["ice_pale"],
                   origin=(ex, y_mid + arch_depth * 0.5 + 0.07, kz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055, segments=2)
    L.star_emblem("igloo_b_keystone_star", (ex, y_mid + arch_depth * 0.5 + 0.23, kz + 0.05), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.23,
                  M["silver"], thick=0.038, width=0.042, arms=6, branches=True, ring=True, gem=M["cyan_glow"], gem_len=0.10, gem_radius=0.065)
    # front porch snow cushions and icicle fringe
    for s in (-1, 1):
        L.snow_drift(f"igloo_b_arch_snow_{s}", (ex + s * 0.98, 3.34, 1.86), (0.44, 0.30, 0.21), 3280 + s, [M["snow"]], 0.24, 1)
        for k in range(3):
            L.icicle(f"igloo_b_eave_icicle_{s}_{k}", (ex + s * (0.90 + 0.13 * k), 3.44, 1.36 - 0.035 * k), 0.22 + 0.09 * ((k + (s > 0)) % 2), 0.048, M["ice_pale"], lean=(s * 0.02, 0.015), seed=3285 + k + s * 3)
    # cloth swags across the top of the portal: alternating crimson / midnight / frost blue scallops
    B.set_collection("04_Garlands")
    for gi, (zc, amp, drop, mat) in enumerate([(1.50, 0.12, 0.30, M["cloth_red"]), (1.22, 0.10, 0.24, M["cloth_blue"]), (0.96, 0.08, 0.19, M["cloth_cyan"])]):
        for ci in range(5):
            u0 = -0.76 + ci * 0.304
            u1 = u0 + 0.304
            def swag(u, v, zc=zc, amp=amp, drop=drop, u0=u0, u1=u1):
                xx = u0 + (u1 - u0) * u
                sag = drop * 4 * u * (1 - u)
                return Vector((ex + xx, y_mid + arch_depth * 0.5 + 0.11 + amp * sag / drop, zc - sag - v * 0.075))
            grid_sheet(f"igloo_b_swag_{gi}_{ci}", [0.0, 1.0], [0.0, 0.25, 0.5, 0.75, 1.0], swag, mat, thickness=0.022)
            B.sphere_uv(f"igloo_b_swag_button_{gi}_{ci}", (ex + u0, y_mid + arch_depth * 0.5 + 0.15, zc + 0.005), (0.038, 0.028, 0.038), M["bronze"], segments=6, rings=4)
        # small silver snow-star beads hanging at the swag valleys
        for ci in (range(0, 4, 2) if gi == 1 else []):
            ux = -0.76 + (ci + 0.5) * 0.304
            L.star_emblem(f"igloo_b_swag_star_{gi}_{ci}", (ex + ux, y_mid + arch_depth * 0.5 + 0.175, zc - drop - 0.015), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                          0.070, M["silver"], thick=0.02, arms=6, branches=False)

    # ---- big double wooden door with ironwork and glowing peephole --------
    B.set_collection("05_Door")
    yd = 2.55
    hw, zs_d, top_r = 0.80, 1.12, 0.80
    back = [(-hw, 0.22), (hw, 0.22), (hw, zs_d)] + [(hw * math.cos(a), zs_d + top_r * math.sin(a)) for a in [PI * i / 14 for i in range(1, 14)]] + [(-hw, zs_d)]
    B.extrude_poly("igloo_b_door_arch_backing", back, 0.11, M["bone_dark"], origin=(ex, yd - 0.115, 0.0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.028)
    n_pl = 10
    pw = 2 * hw / n_pl
    for i in range(n_pl):
        xc = -hw + pw * (i + 0.5)
        edge = min(hw, abs(xc) + pw * 0.5)
        ztop = zs_d + math.sqrt(max(0.0, top_r * top_r - edge * edge))
        B.box(f"igloo_b_door_plank_{i}", (ex + xc, yd, (0.23 + ztop) * 0.5), (pw - 0.018, 0.09, ztop - 0.23), M["wood"], bevel=0.022, segments=1)
    # central stile and warm framed bullseye
    B.beam("igloo_b_door_center_seam", (ex, yd + 0.062, 0.24), (ex, yd + 0.062, 1.86), 0.055, 0.036, M["iron"], up=(0, 1, 0), bevel=0.010)
    for h, zz in enumerate((0.54, 1.12, 1.64)):
        hwz = math.sqrt(max(0.05, top_r * top_r - max(0, zz - zs_d) ** 2)) if zz > zs_d else hw
        B.beam(f"igloo_b_door_strap_{h}", (ex - hwz + 0.03, yd + 0.062, zz), (ex + hwz - 0.03, yd + 0.062, zz), 0.088, 0.034, M["iron"], up=(0, 1, 0), bevel=0.012)
        for k in range(7):
            x = -hwz + 0.12 + k * (2 * hwz - 0.24) / 6
            B.sphere_uv(f"igloo_b_door_rivet_{h}_{k}", (ex + x, yd + 0.086, zz), (0.032, 0.022, 0.032), M["bronze"], segments=6, rings=4)
    # glowing bullseye in the arch tympanum
    peep = Vector((ex, yd + 0.07, 1.86))
    circ = [(math.cos(TAU * i / 18) * 0.145, math.sin(TAU * i / 18) * 0.145) for i in range(18)]
    B.extrude_poly("igloo_b_door_peephole_glass", circ, 0.04, M["amber"], origin=tuple(peep + Vector((0, 0.015, 0))), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
    L.circle_tube("igloo_b_door_peephole_rim", peep + Vector((0, 0.045, 0)), (1, 0, 0), (0, 0, 1), 0.165, 0.034, M["bronze"], segments=20, sides=6)
    for k in range(2):
        p0 = peep + Vector((-0.14, 0.052, 0)) if k == 0 else peep + Vector((0, 0.052, -0.14))
        p1 = peep + Vector((0.14, 0.052, 0)) if k == 0 else peep + Vector((0, 0.052, 0.14))
        B.beam(f"igloo_b_door_peephole_bar_{k}", p0, p1, 0.030, 0.030, M["bronze"], up=(0, 1, 0), bevel=0.006)
    for s in (-1, 1):
        B.ring_torus(f"igloo_b_door_ring_{s}", (ex + s * 0.13, yd + 0.115, 0.98), 0.085, 0.022, M["bronze"], segments=14, sides=5, axis="Y")
        B.sphere_uv(f"igloo_b_door_ring_boss_{s}", (ex + s * 0.13, yd + 0.09, 1.07), (0.05, 0.04, 0.05), M["iron"], segments=6, rings=4)

    # ---- antler trophy above the portal -----------------------------------
    B.set_collection("06_Antlers")
    bf = y_mid + arch_depth * 0.5
    B.box("igloo_b_antler_shield", (ex, bf + 0.16, kz + 0.50), (0.52, 0.21, 0.34), M["wood"], bevel=0.06, segments=2, rot=(0.12, 0, 0))
    for s in (-1, 1):
        antler(f"igloo_b_antler_{s}", (ex + s * 0.09, bf + 0.17, kz + 0.50), s, 1.08, M, forward=0.04, seed=3290 + s)
    B.sphere_uv("igloo_b_antler_boss", (ex, bf + 0.30, kz + 0.50), (0.15, 0.085, 0.15), M["bronze"], segments=12, rings=7)
    L.star_emblem("igloo_b_antler_star", (ex, bf + 0.375, kz + 0.50), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.10, M["silver"], thick=0.026, arms=6, branches=False)
    # flanking lanterns on the totem posts
    for s in (-1, 1):
        hook = (ex + s * 1.72, 3.18, 2.20)
        B.tube(f"igloo_b_lantern_arm_{s}", [(ex + s * 1.58, 3.18, 2.05), (ex + s * 1.64, 3.18, 2.26), (ex + s * 1.82, 3.18, 2.31), hook], 0.036, 7, M["iron"])
        hanging_lantern(f"igloo_b_lantern_{s}", hook, M["amber_soft"], M["bronze"], M, s=0.92, chain=0.24)

    # ---- warm round window on the left dome + narrow link window ----------
    B.set_collection("07_Windows")
    def round_window(prefix, dome, az, e, radius, glass, frame_mat, N_tilt=0.16, snow=True):
        dcx, dcy, R, _, zs, zh = dome
        n = Vector((math.cos(az), math.sin(az), 0.0))
        U = Vector((-math.sin(az), math.cos(az), 0.0))
        V = Vector((0, 0, 1))
        rr0 = R * math.cos(e) + 0.075
        wc = Vector((dcx + math.cos(az) * rr0, dcy + math.sin(az) * rr0, zs + zh * math.sin(e) + 0.03))
        N = (n + V * N_tilt).normalized()
        poly = [(math.cos(TAU * i / 20) * radius, math.sin(TAU * i / 20) * radius) for i in range(20)]
        B.extrude_poly(prefix + "_glass", poly, 0.055, glass, origin=tuple(wc + N * 0.02), U=tuple(U), V=tuple(V), N=tuple(N))
        L.circle_tube(prefix + "_frame", wc + N * 0.085, U, V, radius + 0.05, 0.095, frame_mat, segments=24, sides=7)
        L.circle_tube(prefix + "_inner_rim", wc + N * 0.15, U, V, radius - 0.02, 0.03, M["iron"], segments=22, sides=5)
        B.beam(prefix + "_mullion_v", wc + V * (-(radius - 0.02)) + N * 0.138, wc + V * (radius - 0.02) + N * 0.138, 0.05, 0.05, M["iron"], up=N, bevel=0.011)
        B.beam(prefix + "_mullion_h", wc - U * (radius - 0.02) + N * 0.138, wc + U * (radius - 0.02) + N * 0.138, 0.05, 0.05, M["iron"], up=N, bevel=0.011)
        # four small radiating iron spokes for a richer snowflake lattice
        for k in range(2):
            a = PI / 4 + k * PI / 2
            d = U * math.cos(a) + V * math.sin(a)
            B.beam(f"{prefix}_spoke_{k}", wc + d * radius * 0.20 + N * 0.14, wc + d * radius * 0.93 + N * 0.14, 0.032, 0.032, M["wood"], up=N, bevel=0.007)
        sill = wc + V * (-(radius + 0.10))
        B.beam(prefix + "_sill", sill - U * (radius + 0.12) - N * 0.04, sill + U * (radius + 0.12) - N * 0.04, 0.215, 0.27, M["snow"], up=(0, 0, 1), bevel=0.05, segments=2)
        L.snow_drift(prefix + "_snow", (sill.x, sill.y + 0.05, sill.z + 0.10), (radius + 0.13, 0.23, 0.13), 3300 + int(abs(az) * 100), [M["snow"]], 0.22, 1)
        if snow:
            for k in range(4):
                L.icicle(f"{prefix}_icicle_{k}", tuple(sill + U * (-(radius - 0.05) + k * (2 * radius - 0.1) / 3) + N * 0.09 + V * (-0.08)), 0.17 + 0.09 * ((k + 1) % 2), 0.037, M["ice_white"], seed=3310 + k)
        return wc
    round_window("igloo_b_left_window", d1, -0.72, 0.42, 0.44, M["amber"], M["ice_pale"])
    round_window("igloo_b_right_window", d2, 2.78, 0.50, 0.33, M["amber_soft"], M["ice"], snow=False)
    # narrow arched cyan window in the link front, left of the tunnel
    wx, wz = -0.93, 1.72
    slit = [(-0.13, -0.26), (0.13, -0.26), (0.13, 0.14), (0.0, 0.34), (-0.13, 0.14)]
    B.extrude_poly("igloo_b_link_window_glass", slit, 0.05, M["glass_cyan"], origin=(wx, 1.505, wz), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0))
    for s in (-1, 1):
        B.beam(f"igloo_b_link_window_jamb_{s}", (wx + s * 0.17, 1.53, wz - 0.32), (wx + s * 0.17, 1.53, wz + 0.16), 0.075, 0.12, M["wood"], up=(0, 1, 0), bevel=0.018)
        B.beam(f"igloo_b_link_window_hood_{s}", (wx + s * 0.20, 1.55, wz + 0.15), (wx, 1.55, wz + 0.42), 0.08, 0.13, M["ice"], up=(0, 1, 0), bevel=0.016)
    B.beam("igloo_b_link_window_sill", (wx - 0.25, 1.55, wz - 0.32), (wx + 0.25, 1.55, wz - 0.32), 0.115, 0.20, M["snow"], up=(0, 0, 1), bevel=0.035, segments=2)

    # ---- chimneys / vents -------------------------------------------------
    B.set_collection("08_Vents")
    vaz, ve = 2.36, 0.97
    vr = (d1[2] - 0.22) * math.cos(ve)
    vx, vy, vz = d1[0] + math.cos(vaz) * vr, d1[1] + math.sin(vaz) * vr, d1[4] + d1[5] * math.sin(ve) - 0.10
    B.tube("igloo_b_left_vent_pipe", [(vx, vy, vz), (vx + 0.02, vy, vz + 0.46), (vx + 0.05, vy + 0.01, vz + 0.95), (vx + 0.07, vy + 0.02, vz + 1.28)],
           [0.32, 0.275, 0.235, 0.22], 10, M["iron"], smooth=True)
    B.lathe("igloo_b_left_vent_collar", [(0.48, 0.0), (0.45, 0.11), (0.36, 0.23), (0.30, 0.27)], 10, M["ice"], center=(vx, vy, vz - 0.04), smooth=False)
    B.lathe("igloo_b_left_vent_band", [(0.30, 0.0), (0.33, 0.04), (0.33, 0.13), (0.29, 0.17)], 12, M["bronze"], center=(vx + 0.055, vy + 0.01, vz + 0.93), smooth=False)
    B.lathe("igloo_b_left_vent_cap", [(0.30, 0.0), (0.43, 0.08), (0.47, 0.16), (0.30, 0.25), (0.0, 0.29)], 12, M["bronze"], center=(vx + 0.07, vy + 0.02, vz + 1.26), smooth=False)
    L.snow_drift("igloo_b_left_vent_snow", (vx + 0.07, vy + 0.02, vz + 1.55), (0.41, 0.38, 0.17), 3340, [M["snow"]], 0.22, 1)
    vx2, vy2, vz2 = d2[0] - 0.42, d2[1] - 0.10, 2.78
    B.tube("igloo_b_right_vent_pipe", [(vx2, vy2, vz2), (vx2, vy2, vz2 + 0.56)], [0.25, 0.20], 10, M["ice_mid"], smooth=True)
    B.lathe("igloo_b_right_vent_cap", [(0.20, 0.0), (0.34, 0.07), (0.38, 0.15), (0.20, 0.23), (0.0, 0.27)], 10, M["ice"], center=(vx2, vy2, vz2 + 0.54), smooth=False)
    L.snow_drift("igloo_b_right_vent_snow", (vx2, vy2, vz2 + 0.84), (0.35, 0.33, 0.15), 3342, [M["snow"]], 0.22, 1)

    # ---- fish drying rack with hanging fish and antler end-posts ----------
    B.set_collection("09_Drying_Rack")
    rx0, rx1, ry, rz = 2.55, 4.12, 1.82, 2.16
    for px in (rx0, rx1):
        B.tube(f"igloo_b_rack_post_{px:.2f}", [(px, ry, 0.06), (px + 0.03, ry + 0.02, 0.9), (px, ry - 0.01, 1.65), (px - 0.02, ry, rz + 0.04)],
               [0.095, 0.085, 0.078, 0.070], 8, M["wood"], smooth=True, twist=0.08)
        for s in (-1, 1):
            B.tube(f"igloo_b_rack_fork_{px:.2f}_{s}", [(px - 0.02, ry, rz - 0.12), (px - 0.02 + s * 0.16, ry + 0.02, rz + 0.14), (px - 0.02 + s * 0.25, ry + 0.02, rz + 0.34)],
                   [0.068, 0.050, 0.022], 7, M["wood"], smooth=True)
        L.snow_drift(f"igloo_b_rack_post_snow_{px:.2f}", (px - 0.02, ry + 0.02, rz + 0.31), (0.27, 0.20, 0.10), 3350 + int(px * 10), [M["snow"]], 0.2, 1)
        B.tube(f"igloo_b_rack_lash_{px:.2f}", [(px - 0.05, ry - 0.04, rz - 0.10), (px, ry + 0.075, rz - 0.04), (px + 0.05, ry + 0.04, rz - 0.12)], 0.035, 6, M["cord"])
        L.snow_drift(f"igloo_b_rack_foot_snow_{px:.2f}", (px, ry + 0.06, 0.26), (0.38, 0.34, 0.24), 3355 + int(px * 10), [M["snow"]], 0.22, 1)
    B.tube("igloo_b_rack_crossbar", [(rx0 - 0.22, ry - 0.005, rz + 0.12), (rx0 + 0.5, ry, rz + 0.08), ((rx0 + rx1) * 0.5, ry + 0.01, rz + 0.065), (rx1 - 0.5, ry, rz + 0.09), (rx1 + 0.22, ry, rz + 0.14)],
           [0.060, 0.072, 0.074, 0.072, 0.058], 8, M["wood"], smooth=True)
    L.snow_drift("igloo_b_rack_bar_snow", (3.335, ry, rz + 0.14), (0.66, 0.11, 0.075), 3360, [M["snow"]], 0.2, 1)
    # hanging fish (nominal local +X is nose, tilt -PI/2 points nose up, tail down)
    fish_specs = [
        (2.82, 0.46, 0.3, "silver"), (3.12, 0.56, -0.2, "salmon"), (3.42, 0.50, 0.15, "teal"),
        (3.72, 0.60, -0.1, "silver"), (3.94, 0.38, 0.35, "salmon"),
    ]
    for i, (fx, ln, hd, kind) in enumerate(fish_specs):
        cz = rz - 0.14 - ln * 0.5
        cord_top = rz + 0.06
        headz = cz + ln * 0.5
        B.tube(f"igloo_b_fish_cord_{i}", [(fx, ry + 0.02, cord_top), (fx + 0.015 * math.sin(i), ry + 0.02, (cord_top + headz) * 0.5), (fx, ry + 0.02, headz - 0.015)],
               0.014, 5, M["cord"], smooth=True)
        B.ring_torus(f"igloo_b_fish_hook_{i}", (fx, ry + 0.02, headz - 0.025), 0.028, 0.010, M["iron"], segments=10, sides=5, axis="Y")
        if kind == "silver":
            body, fin, belly = M["fish_silver"], M["fish_fin"], M["fish_belly"]
        elif kind == "salmon":
            body, fin, belly = M["fish_salmon"], M["fish_salmon_fin"], M["fish_peach"]
        else:
            body, fin, belly = M["fish_teal"], M["fish_teal_fin"], M["fish_belly"]
        L.fish(f"igloo_b_fish_{i}", (fx, ry + 0.03, cz), ln, hd, -PI / 2, 0.25 * math.sin(i * 1.7), body, fin, belly, M["coal"], seed=3370 + i)
    # antlers hung as a wind-chime/trophy on the left rack post
    B.box("igloo_b_rack_badge", (rx0, ry + 0.10, 1.72), (0.26, 0.07, 0.30), M["wood"], rot=(0, 0, 0), bevel=0.035, segments=2)
    for s in (-1, 1):
        antler(f"igloo_b_rack_antler_{s}", (rx0 + s * 0.045, ry + 0.14, 1.70), s, 0.58, M, forward=0.0, seed=3380 + s)
    # small slatted crate with two salt fish by the right rack foot
    B.set_collection("10_Crate")
    crx, cry, crz = 3.68, 2.28, 0.30
    B.box("igloo_b_crate_core", (crx, cry, crz + 0.04), (0.72, 0.52, 0.46), M["wood"], bevel=0.028, segments=1, rot=(0, 0, 0.12))
    for k in range(4):
        B.box(f"igloo_b_crate_slat_{k}", (crx - 0.27 + k * 0.18, cry, crz + 0.29), (0.15, 0.58, 0.06), M["wood"], bevel=0.022, rot=(0, 0, 0.12))
    for s in (-1, 1):
        B.box(f"igloo_b_crate_rail_{s}", (crx - 0.02, cry + s * 0.275, crz + 0.10), (0.78, 0.06, 0.09), M["wood"], bevel=0.022, rot=(0, 0, 0.12))
    for i, (dx, dz, hd) in enumerate([(-0.16, 0.35, 0.15), (0.06, 0.34, 0.55), (0.22, 0.36, -0.25)]):
        L.fish(f"igloo_b_crate_fish_{i}", (crx + dx, cry - 0.04 + 0.06 * (i % 2), crz + dz), 0.48, hd, 0.06, 0.0, M["fish_silver"] if i != 1 else M["fish_salmon"], M["fish_fin"] if i != 1 else M["fish_salmon_fin"], M["fish_belly"], M["coal"])
    L.snow_drift("igloo_b_crate_snow", (crx - 0.22, cry - 0.15, crz + 0.08), (0.36, 0.31, 0.20), 3390, [M["snow"]], 0.22, 1)

    # ---- windbreak arcs, drifts and snow heaps ----------------------------
    B.set_collection("11_Drifts_Windbreak")
    # low ice-block windbreak sweeping in front of the left dome
    for k in range(9):
        a = 2.30 + k * 0.115
        r = 3.16
        bx, by = d1[0] + math.cos(a) * r, d1[1] + math.sin(a) * r
        if by < 0.65:
            continue
        B.box(f"igloo_b_windbreak_{k}", (bx, by, 0.48 + 0.035 * (k % 2)), (0.88, 0.38, 0.52 + 0.07 * (k % 2)), M["snow"] if k % 3 else M["ice"],
              rot=(0.02 * (-1) ** k, 0, a + PI / 2), bevel=0.06, segments=1)
        L.snow_drift(f"igloo_b_windbreak_snow_{k}", (bx, by, 0.80 + 0.07 * (k % 2)), (0.50, 0.26, 0.15), 3400 + k, [M["snow"]], 0.24, 1)
    for i, (x, y, z, rx, ry, rz) in enumerate([(-3.55, 1.15, 0.32, 0.92, 0.92, 0.48), (-3.05, -2.0, 0.30, 0.9, 0.85, 0.46), (-0.4, -2.35, 0.27, 1.15, 0.75, 0.40),
                                               (0.85, -2.05, 0.27, 0.9, 0.75, 0.42), (3.35, -1.05, 0.30, 0.9, 0.95, 0.46), (3.15, 1.15, 0.3, 0.68, 0.82, 0.38),
                                               (-1.65, 2.2, 0.27, 0.55, 0.52, 0.30), (1.35, 2.25, 0.27, 0.5, 0.5, 0.28), (-0.15, 4.50, 0.08, 0.95, 0.6, 0.23), (1.75, 4.15, 0.08, 0.7, 0.55, 0.22)]):
        L.snow_drift(f"igloo_b_drift_{i}", (x, y, z), (rx, ry, rz), 3420 + i, [M["snow"]], 0.24, 2 if i < 6 else 1)

    views = [{"name": "hero", "pos": (11.9, 15.6, 6.5), "target": (0.15, 0.55, 2.35), "lens": 52, "samples": 36},
             {"name": "detail", "pos": (4.6, 10.4, 3.0), "target": (0.5, 2.4, 1.75), "lens": 55, "samples": 32}]
    L.finish(NAME, views, metadata={"family": "ice-settlements", "variant": "B community double-dome camp", "texture_sets": ["iglacie_ice", "iglacie_snow", "iglacie_wood"], "notes": "foundation stone uses a flat dark stone material to stay within the 4 MB GLB budget"},
             ground_color=(0.30, 0.41, 0.56), sun_energy=3.1, sky=(0.27, 0.42, 0.68), exposure=0.10)


# ===========================================================================
# IGLOO C - faceted crystal-snow hut with round ice door and lantern
# ===========================================================================
def build_c():
    NAME = "Phase3_IceIglooC"
    L.init(NAME, seed=3301, samples=30)
    M = make_materials()
    rr = random.Random(3307)

    # ---- faceted plinth and steps -----------------------------------------
    B.set_collection("01_Platform")
    B.lathe("igloo_c_plinth_base", [(3.02, -0.07), (3.08, 0.05), (2.97, 0.17), (2.78, 0.24), (2.55, 0.25)], 12, M["rock"], center=(0, 0.05, 0), smooth=False)
    B.lathe("igloo_c_plinth_rim", [(2.62, 0.19), (2.78, 0.23), (2.87, 0.20), (2.93, 0.12)], 12, M["snow"], center=(0, 0.05, 0), smooth=False)
    for k in range(12):
        a = TAU * k / 12 + PI / 12
        B.box(f"igloo_c_plinth_ice_block_{k}", (math.cos(a) * 2.62, 0.05 + math.sin(a) * 2.62, 0.25), (1.16, 0.42, 0.25),
              M["ice"] if k % 3 else M["ice_pale"], rot=(0, 0, a + PI / 2), bevel=0.06, segments=1)
    for i, (yy, ww, dd, zz, mat) in enumerate([(2.94, 2.45, 0.68, 0.15, M["rock"]), (3.54, 2.68, 0.62, 0.085, M["rock"]), (4.08, 2.38, 0.46, 0.04, M["ice"])]):
        B.box(f"igloo_c_step_{i}", (0.0, yy, zz), (ww, dd, 0.2), mat, bevel=0.075, segments=2, rot=(0, 0, 0.012 * (-1) ** i))

    # ---- faceted frozen walls ---------------------------------------------
    B.set_collection("02_Faceted_Walls")
    nb = 10
    start = PI / 2 - PI / nb  # rotate so bay 0 is centred on +Y (front)
    def bay_pts(k, r, z):
        a = start + TAU * k / nb
        return Vector((math.cos(a) * r, math.sin(a) * r, z))
    wall_mats = [M["ice"], M["ice_pale"], M["ice_mid"], M["snow"], M["ice"], M["ice_mid"], M["ice_pale"], M["ice"], M["snow"], M["ice_mid"]]
    for k in range(nb):
        ac = start + TAU * (k + 0.5) / nb
        N = Vector((math.cos(ac), math.sin(ac), 0))
        U = Vector((-math.sin(ac), math.cos(ac), 0))
        V = Vector((0, 0, 1))
        base_pt = bay_pts(k, 2.30, 0.0)
        origin = base_pt - N * 0.08 + Vector((0, 0, 0.24))
        if k == 0:
            # portal bay: dark recess panel behind the round ice door
            quad = [(-0.70, 0.0), (0.70, 0.0), (0.51, 1.98), (-0.51, 1.98)]
            B.extrude_poly("igloo_c_portal_recess", quad, 0.12, M["deep"], origin=tuple(origin - N * 0.05), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.025)
            for s in (-1, 1):
                jam = [(s * 0.70, 0.0), (s * 1.10, 0.0), (s * 0.80, 2.22), (s * 0.51, 2.22), (s * 0.51, 1.98), (s * 0.70, 1.98)] if s > 0 else [(-1.10, 0.0), (-0.70, 0.0), (-0.70, 1.98), (-0.51, 1.98), (-0.51, 2.22), (-0.80, 2.22)]
                B.extrude_poly(f"igloo_c_portal_jamb_{s}", jam, 0.30, M["ice"] if s > 0 else M["ice_pale"], origin=tuple(origin + N * 0.02), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.045)
            continue
        # four triangular crystal facets making a shallow outward pyramid per bay
        mat = M["ice_mid"] if k in (1, 3) else wall_mats[k]
        corners = [(-0.735, 0.0), (0.735, 0.0), (0.535, 2.02), (-0.535, 2.02)]
        apex = (0.03 * math.sin(k * 2.1), 1.02)
        tris = [((corners[0], corners[1], apex), mat), ((corners[1], corners[2], apex), M["ice_pale"] if k in (1, 3) else mat),
                ((corners[2], corners[3], apex), M["ice"] if k % 2 else mat), ((corners[3], corners[0], apex), M["ice_mid"])]
        for ti, (tri, tmat) in enumerate(tris):
            B.extrude_poly(f"igloo_c_wall_bay_{k}_facet_{ti}", list(tri), 0.15, tmat, origin=tuple(origin), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.028, segments=1)
        # frost ridge trim along the bay vertical corners on alternating bays
        if k % 2 == 0:
            B.beam(f"igloo_c_wall_corner_trim_{k}", tuple(bay_pts(k, 2.33, 0.32) + N * 0.035), tuple(bay_pts(k, 2.05, 2.18) + N * 0.035),
                   0.085, 0.09, M["ice_white"], up=N, bevel=0.022)

    # eave ring of chunky ice blocks under the roof, with icicles between
    for k in range(nb):
        a = start + TAU * (k + 0.5) / nb
        N = Vector((math.cos(a), math.sin(a), 0))
        if k == 0:
            continue
        B.box(f"igloo_c_eave_block_{k}", (math.cos(a) * 2.24, math.sin(a) * 2.24, 2.22), (1.24, 0.40, 0.30), M["ice_pale"] if k % 2 else M["ice_mid"],
              rot=(0, 0, a + PI / 2), bevel=0.055, segments=1)
    for k in range(nb):
        for s in (-1, 1):
            a = start + TAU * (k + 0.5 + s * 0.18) / nb
            if abs(((a - PI / 2 + PI) % TAU) - PI) < 0.42:
                continue
            L.icicle(f"igloo_c_eave_icicle_{k}_{s}", (math.cos(a) * 2.43, math.sin(a) * 2.43, 2.07), 0.24 + 0.16 * rr.random(), 0.052, M["ice_white"], lean=(math.cos(a) * 0.03, math.sin(a) * 0.03), seed=3320 + k * 2 + s)

    # ---- crystal roof, snow-laden spines, finial crystals ----------------
    B.set_collection("03_Roof_Crystals")
    eave_r, eave_z, peak_z = 2.36, 2.32, 4.46
    peak = Vector((0.03, -0.02, peak_z))
    for k in range(nb):
        a0 = start + TAU * k / nb
        a1 = start + TAU * (k + 1) / nb
        am = (a0 + a1) * 0.5
        E0 = Vector((math.cos(a0) * eave_r, math.sin(a0) * eave_r, eave_z))
        E1 = Vector((math.cos(a1) * eave_r, math.sin(a1) * eave_r, eave_z))
        Nf = Vector((math.cos(am), math.sin(am), 0.55)).normalized()
        U = (E1 - E0).normalized()
        V = Nf.cross(U).normalized()
        origin = (E0 + E1 + peak) / 3.0 - Nf * 0.05
        P0, P1 = (E0 - origin).dot(U), (E1 - origin).dot(U)
        zE = (E0 - origin).dot(V)
        zP = (peak - origin).dot(V)
        # roof bay as two planar crystal triangles with a subtle crease
        mid = (P0 + P1) * 0.5
        for si, tri in enumerate([[(P0, zE - 0.02), (mid, zE + 0.03), (mid + 0.02, zP - 0.03)], [(mid, zE + 0.03), (P1, zE - 0.02), (mid + 0.02, zP - 0.03)]]):
            B.extrude_poly(f"igloo_c_roof_bay_{k}_{si}", tri, 0.14, [M["ice"], M["ice_mid"], M["ice_pale"], M["snow"]][(k + si) % 4] if k % 3 else [M["ice_pale"], M["ice_mid"]][si],
                           origin=tuple(origin + Nf * 0.012), U=tuple(U), V=tuple(V), N=tuple(Nf), bevel=0.028)
        # snow-covered spine rib from each eave corner up to the peak
        a = a0
        p_e = Vector((math.cos(a) * (eave_r + 0.05), math.sin(a) * (eave_r + 0.05), eave_z + 0.06))
        p_m = p_e.lerp(peak, 0.52)
        p_m.z += 0.16
        p_t = peak + Vector((0, 0, 0.05))
        B.tube(f"igloo_c_roof_spine_{k}", [p_e, p_e.lerp(p_m, 0.5) + Vector((0, 0, 0.05)), p_m, p_m.lerp(p_t, 0.5) + Vector((0, 0, 0.07)), p_t],
               [0.115, 0.11, 0.095, 0.08, 0.065], 7, M["ice_pale"] if k % 2 else M["ice_mid"], smooth=False)
        for j, t in enumerate((0.30, 0.56, 0.79)):
            q = p_e.lerp(p_t, t)
            q.z += 0.17 + 0.08 * t
            L.snow_drift(f"igloo_c_spine_snow_{k}_{j}", (q.x, q.y, q.z), (0.24 - 0.04 * j, 0.22 - 0.04 * j, 0.115 - 0.015 * j), 3330 + k * 5 + j, [M["snow"]], 0.22, 1)
    # finial crystal crown
    B.crystal("igloo_c_crown_main", (0.02, -0.02, 4.36), (0.03, -0.01, 1.0), 0.98, 0.24, 6, M["ice_pale"], seed=3360, twist=0.3, rough=0.18, flat=True)
    B.crystal("igloo_c_crown_dark", (0.03, -0.02, 4.34), (-0.03, 0.02, 1.0), 0.64, 0.30, 6, M["ice_mid"], seed=3361, twist=0.35, rough=0.2, flat=True)
    for k, (a, ln, rad, lean) in enumerate([(0.4, 0.56, 0.15, 0.34), (2.0, 0.45, 0.13, 0.38), (3.5, 0.52, 0.145, 0.32), (5.0, 0.42, 0.125, 0.36)]):
        B.crystal(f"igloo_c_crown_shard_{k}", (0.02 + math.cos(a) * 0.22, -0.02 + math.sin(a) * 0.22, 4.26), (math.cos(a) * lean, math.sin(a) * lean, 1.0),
                  ln, rad, 5, M["ice_mid"] if k % 2 else M["ice_pale"], seed=3365 + k, bend=(math.cos(a) * 0.08, math.sin(a) * 0.08, 0), twist=0.3, rough=0.2)
    L.snow_drift("igloo_c_peak_snow", (0.0, -0.02, 4.42), (0.50, 0.48, 0.24), 3369, [M["snow"]], 0.25, 1)

    # ---- blue glazed windows (bays 1, 3, 9, 5) -----------------------------
    B.set_collection("04_Blue_Windows")
    def bay_frame(k, r, z):
        a = start + TAU * (k + 0.5) / nb
        N = Vector((math.cos(a), math.sin(a), 0))
        U = Vector((-math.sin(a), math.cos(a), 0))
        V = Vector((0, 0, 1))
        c = Vector((N.x * r, N.y * r, z))
        return c, U, V, N
    win_specs = [(1, 1.66, 0.66, 0.94), (3, 1.66, 0.66, 0.94), (9, 1.72, 0.50, 0.80), (5, 1.72, 0.50, 0.80)]
    for wi, (k, wz, hw_, hh_) in enumerate(win_specs):
        c, U, V, N = bay_frame(k, 2.50 + 0.11, wz)  # apex of bay pyramid is ~2.53 proud
        outline = [(-hw_, -hh_ * 0.62), (0.0, -hh_), (hw_, -hh_ * 0.62), (hw_, hh_ * 0.42), (0.0, hh_), (-hw_, hh_ * 0.42)]
        # glass sits in a chunky crystal frame
        B.extrude_poly(f"igloo_c_window_glass_{wi}", outline, 0.035, M["glass_cyan"], origin=tuple(c + N * 0.055), U=tuple(U), V=tuple(V), N=tuple(N))
        for vi, (p, q) in enumerate(zip(outline, outline[1:] + outline[:1])):
            B.beam(f"igloo_c_window_frame_{wi}_{vi}", c + U * p[0] + V * p[1] + N * 0.075, c + U * q[0] + V * q[1] + N * 0.075,
                   0.105, 0.12, M["ice_pale"] if vi % 2 else M["ice_mid"], up=N, bevel=0.024)
            # little outer crystal studs at the corners
            if vi in (1, 4):
                B.crystal(f"igloo_c_window_stud_{wi}_{vi}", tuple(c + U * p[0] * 1.09 + V * p[1] * 1.07 + N * 0.06), tuple(N), 0.16, 0.085, 5, M["ice_mid"], seed=3375 + wi * 5 + vi, twist=0.25, rough=0.2)
        # mullions, diamond lattice
        B.beam(f"igloo_c_window_mull_v_{wi}", c - V * hh_ * 0.70 + N * 0.10, c + V * hh_ * 0.72 + N * 0.10, 0.05, 0.05, M["iron"], up=N, bevel=0.011)
        for zz in (-hh_ * 0.30, hh_ * 0.26):
            w_here = hw_ * (0.86 - 0.18 * (1 if zz > 0 else 0))
            B.beam(f"igloo_c_window_mull_h_{wi}_{zz:.2f}", c - U * w_here + V * zz + N * 0.10, c + U * w_here + V * zz + N * 0.10, 0.045, 0.045, M["iron"], up=N, bevel=0.01)
        # snow sill
        B.beam(f"igloo_c_window_sill_{wi}", c - U * (hw_ + 0.20) - V * (hh_ * 0.67) + N * 0.05, c + U * (hw_ + 0.20) - V * (hh_ * 0.67) + N * 0.05, 0.20, 0.24, M["snow"], up=(0, 0, 1), bevel=0.05, segments=2)
        L.snow_drift(f"igloo_c_window_snow_{wi}", tuple(c - V * (hh_ * 0.67) + N * 0.08 + Vector((0, 0, 0.11))), (0.58, 0.22, 0.12), 3380 + wi, [M["snow"]], 0.22, 1)

    # ---- round carved ice door in a crystal voussoir ring -----------------
    B.set_collection("05_Round_Ice_Door")
    dc = Vector((0.0, 2.44, 1.12))
    U, V, N = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))
    door_r = 0.94
    nseg = 32
    circ = [(math.cos(TAU * i / nseg) * door_r, math.sin(TAU * i / nseg) * door_r) for i in range(nseg)]
    B.extrude_poly("igloo_c_door_slab", circ, 0.20, M["ice"], origin=tuple(dc), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.045, segments=2)
    # inner carved layers: ring at r 0.84 raised slightly, concentric carved grooves
    inner = [(math.cos(TAU * i / nseg) * 0.80, math.sin(TAU * i / nseg) * 0.80) for i in range(nseg)]
    B.extrude_poly("igloo_c_door_inner_panel", inner, 0.06, M["ice_pale"], origin=tuple(dc + N * 0.125), U=tuple(U), V=tuple(V), N=tuple(N), bevel=0.025, segments=1)
    L.circle_tube("igloo_c_door_groove_outer", dc + N * 0.165, U, V, 0.755, 0.028, M["ice_mid"], segments=40, sides=6)
    L.circle_tube("igloo_c_door_groove_inner", dc + N * 0.175, U, V, 0.40, 0.034, M["silver"], segments=32, sides=7)
    # radial carved ice spokes and rune glyphs around the ring
    for k in range(12):
        a = TAU * k / 12 + PI / 12
        d = U * math.cos(a) + V * math.sin(a)
        B.beam(f"igloo_c_door_spoke_{k}", dc + d * 0.45 + N * 0.172, dc + d * 0.70 + N * 0.172, 0.046, 0.036, M["ice_mid"] if k % 2 else M["silver"], up=N, bevel=0.011)
        if k % 2 == 0:
            tg = -U * math.sin(a) + V * math.cos(a)
            L.rune_glyph(f"igloo_c_door_rune_{k}", dc + d * 0.585 + N * 0.176, tg, d, N, 0.115, M["cyan_glow"], kind=k // 2, thick=0.032, width=0.024)
    # central snowflake seal
    L.star_emblem("igloo_c_door_seal", tuple(dc + N * 0.175 + V * (-0.16)), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.28, M["silver"], thick=0.045, width=0.048, arms=6, branches=True, ring=True, gem=M["cyan_glow"], gem_len=0.16, gem_radius=0.085)
    # round glowing porthole in the upper leaf
    pc = dc + V * 0.60 + N * 0.16
    pcir = [(math.cos(TAU * i / 20) * 0.165, math.sin(TAU * i / 20) * 0.165) for i in range(20)]
    B.extrude_poly("igloo_c_door_porthole_glass", pcir, 0.05, M["glass_cyan"], origin=tuple(pc + N * 0.015), U=tuple(U), V=tuple(V), N=tuple(N))
    L.circle_tube("igloo_c_door_porthole_rim", pc + N * 0.05, U, V, 0.185, 0.045, M["silver"], segments=24, sides=7)
    # handle wheel on the right side of the door
    hc = dc + U * 0.66 + V * (-0.18) + N * 0.20
    L.circle_tube("igloo_c_door_handle_wheel", hc, U, V, 0.145, 0.036, M["bronze"], segments=22, sides=7)
    for k in range(3):
        a = PI * k / 3
        d = U * math.cos(a) + V * math.sin(a)
        B.beam(f"igloo_c_door_handle_spoke_{k}", hc - d * 0.145 + N * 0.01, hc + d * 0.145 + N * 0.01, 0.038, 0.038, M["bronze"], up=N, bevel=0.01)
    B.sphere_uv("igloo_c_door_handle_boss", tuple(hc + N * 0.035), (0.08, 0.07, 0.08), M["bronze"], segments=12, rings=7)
    # chunky segmented crystal voussoir ring around the door (front-facing XZ, extruded along Y)
    nv = 14
    for k in range(nv):
        a0 = TAU * k / nv + 0.022
        a1 = TAU * (k + 1) / nv - 0.022
        r0, r1 = door_r + 0.035, door_r + 0.30 + (0.045 if k % 2 else 0.0)
        poly = [(math.cos(a0) * r0, math.sin(a0) * r0), (math.cos(a0) * r1, math.sin(a0) * r1), (math.cos(a1) * r1, math.sin(a1) * r1), (math.cos(a1) * r0, math.sin(a1) * r0)]
        mat = [M["ice_pale"], M["ice"], M["ice_mid"], M["ice_white"]][k % 4]
        B.extrude_poly(f"igloo_c_door_ring_voussoir_{k}", poly, 0.36, mat, origin=(0, 2.47 + 0.035 * (k % 2), 1.12), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.055, segments=1)
    # top crown crystal over portal
    B.crystal("igloo_c_portal_crown", (0.0, 2.55, 2.30), (0.02, 0.12, 1.0), 0.76, 0.19, 6, M["ice_pale"], seed=3401, twist=0.3, rough=0.18, flat=True)
    for s in (-1, 1):
        B.crystal(f"igloo_c_portal_crown_side_{s}", (s * 0.26, 2.54, 2.23), (s * 0.42, 0.1, 0.92), 0.48, 0.13, 5, M["ice_mid"], seed=3403 + s, twist=0.3, rough=0.2)
    # flanking ice totem pillars with cyan runes
    for s in (-1, 1):
        bx, by = s * 1.43, 2.30
        B.lathe(f"igloo_c_portal_pillar_{s}", [(0.20, 0.0), (0.22, 0.14), (0.16, 0.25), (0.18, 1.15), (0.13, 1.38), (0.19, 1.55), (0.10, 1.72), (0.0, 1.80)],
                6, M["ice_pale"] if s > 0 else M["ice"], center=(bx, by, 0.24), smooth=False, start_angle=PI / 6)
        L.star_emblem(f"igloo_c_pillar_star_{s}", (bx, by + 0.205, 1.24), (1, 0, 0), (0, 0, 1), (0, 1, 0), 0.105, M["cyan_glow"], thick=0.028, arms=6, branches=False)
        L.snow_drift(f"igloo_c_pillar_snow_{s}", (bx, by, 1.96), (0.26, 0.24, 0.12), 3410 + s, [M["snow"]], 0.22, 1)

    # ---- lantern on a curved bracket to the right of the door --------------
    B.set_collection("06_Lantern")
    arm = [(1.24, 2.62, 1.62), (1.68, 2.80, 1.86), (2.02, 3.02, 2.22), (2.06, 3.22, 2.50), (1.90, 3.34, 2.62), (1.74, 3.40, 2.54)]
    B.tube("igloo_c_lantern_bracket", arm, [0.058, 0.054, 0.048, 0.042, 0.036, 0.030], 7, M["iron"], smooth=True)
    # wall plate and decorative scroll curl
    B.box("igloo_c_lantern_wall_plate", (1.24, 2.60, 1.62), (0.20, 0.10, 0.36), M["iron"], rot=(0, 0, -0.45), bevel=0.035, segments=2)
    B.tube("igloo_c_lantern_scroll", [(1.28, 2.66, 1.52), (1.50, 2.76, 1.40), (1.70, 2.86, 1.52), (1.74, 2.90, 1.70), (1.60, 2.86, 1.76)], 0.033, 6, M["iron"], smooth=True)
    hook = (1.74, 3.40, 2.49)
    hanging_lantern("igloo_c_lantern", hook, M["amber_soft"], M["bronze"], M, s=1.0, chain=0.30)
    L.snow_drift("igloo_c_lantern_snow", (1.74, 3.40, 2.45), (0.24, 0.22, 0.10), 3420, [M["snow"]], 0.22, 1)

    # ---- crystals and snow at the base ------------------------------------
    B.set_collection("07_Base_Details")
    for ci, (ang, rad, base_r, n, seed) in enumerate([(0.92, 0.95, 2.48, 4, 3430), (2.22, 0.95, 2.48, 4, 3440), (4.0, 0.86, 2.50, 3, 3450), (5.35, 0.9, 2.50, 4, 3460)]):
        cx_, cy_ = math.cos(ang) * base_r, math.sin(ang) * base_r
        cr = random.Random(seed)
        for k in range(n):
            a = cr.uniform(0, TAU)
            radd = cr.uniform(0.03, 0.35)
            base = (cx_ + math.cos(a) * radd, cy_ + math.sin(a) * radd, 0.24)
            out = Vector((math.cos(ang) * 0.5 + math.cos(a) * 0.25, math.sin(ang) * 0.5 + math.sin(a) * 0.25, 1.0)).normalized()
            B.crystal(f"igloo_c_base_crystal_{ci}_{k}", base, tuple(out), cr.uniform(0.42, rad), cr.uniform(0.10, 0.19), 5 + k % 2,
                      M["crystal"] if k == 0 and ci in (0, 1) else (M["ice_mid"] if k % 2 else M["ice_pale"]), seed=seed + k, bend=(out.x * 0.10, out.y * 0.10, 0), twist=0.3, rough=0.2)
        L.snow_drift(f"igloo_c_base_crystal_snow_{ci}", (cx_, cy_, 0.32), (0.58, 0.52, 0.24), seed + 20, [M["snow"]], 0.22, 1)
    for i, (x, y, z, rx, ry, rz) in enumerate([(-2.55, 1.25, 0.30, 0.90, 1.05, 0.50), (2.48, 1.05, 0.30, 0.9, 1.0, 0.48), (-2.2, -1.7, 0.3, 1.0, 0.95, 0.5), (2.1, -1.8, 0.3, 1.05, 0.9, 0.5),
                                               (0.15, -2.65, 0.28, 1.35, 0.72, 0.46), (-1.9, 3.5, 0.09, 0.7, 0.6, 0.25), (1.95, 3.45, 0.09, 0.68, 0.58, 0.25)]):
        L.snow_drift(f"igloo_c_drift_{i}", (x, y, z), (rx, ry, rz), 3470 + i, [M["snow"]], 0.24, 2 if i < 5 else 1)

    views = [{"name": "hero", "pos": (8.9, 12.6, 5.4), "target": (0.0, 0.55, 2.55), "lens": 53, "samples": 36},
             {"name": "detail", "pos": (2.4, 9.4, 2.8), "target": (0.15, 2.6, 1.75), "lens": 55, "samples": 32}]
    L.finish(NAME, views, metadata={"family": "ice-settlements", "variant": "C faceted crystal-snow hut", "texture_sets": ["iglacie_ice", "iglacie_snow", "iglacie_wood", "iglacie_rock"]},
             ground_color=(0.28, 0.40, 0.57), sun_energy=3.1, sky=(0.26, 0.41, 0.68), exposure=0.08)


BUILDERS = {"A": build_a, "B": build_b, "C": build_c}
if __name__ == "__main__":
    for key, fn in BUILDERS.items():
        if ONLY and key != ONLY:
            continue
        print("=== BUILDING IGLOO", key, "===", flush=True)
        fn()
