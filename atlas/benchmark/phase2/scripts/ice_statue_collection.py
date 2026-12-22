"""ATLAS Phase 2 - Ice Kingdom frozen statues, monuments and lanterns (4 assets).

Run: blender.exe -b -P ice_statue_collection.py -- [Sentinel Owl Obelisk Lantern]
Each asset is reset, authored, saved as an editable .blend, exported as GLB
and rendered as a 1024x768 review plate.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector, Matrix
import ice_relic_lib as L
import atlas_bench as B

PI, TAU = math.pi, math.tau
M = None


def begin(name, seed):
    global M
    B.reset(name, seed=seed)
    M = L.make_materials()
    return bpy.data.objects.get(name)


def dome(name, center, profile, segs, mat, rot_y=0.0, rot_x=0.0, radial_fn=None, smooth=False, start_angle=0.0):
    obj = B.lathe(name, profile, segs, mat, center=(0, 0, 0), smooth=smooth, radial_fn=radial_fn, start_angle=start_angle)
    R = Matrix.Rotation(rot_y, 4, "Y") @ Matrix.Rotation(rot_x, 4, "X")
    c = Vector(center)
    for v in obj.data.vertices:
        v.co = R @ v.co + c
    obj.data.update()
    return obj


def ring(name, center, major, minor, mat, segments=16, sides=6, axis="Z"):
    return B.ring_torus(name, center, major, minor, mat, segments=segments, sides=sides, axis=axis)


def rel_tube(name, pts, radii, sides, mat, z0=0.0, smooth=False, closed=False, twist=0.08):
    return B.tube(name, [(p[0], p[1], p[2] + z0) for p in pts], radii, sides, mat, smooth=smooth, closed=closed, twist=twist)


# ===========================================================================
# 6. Phase2_IceStatueSentinel - hooded armoured guardian on a stepped plinth
# ===========================================================================
def build_sentinel():
    name = "Phase2_IceStatueSentinel"
    begin(name, 2701)
    Z0 = 1.16
    SX, SY = 1.42, 0.42

    B.set_collection("01_Stepped_Plinth")
    B.lathe("sentinel_plinth_tier1", [(0, -0.05), (2.92, -0.05), (3.0, 0.02), (3.0, 0.30), (2.86, 0.43), (0, 0.43)], 8, M["stone"],
            smooth=False, radial_fn=lambda a, j, z: 1 + 0.012 * math.sin(4 * a + j * 1.3))
    B.lathe("sentinel_plinth_tier2", [(0, 0.40), (2.55, 0.40), (2.61, 0.47), (2.61, 0.71), (2.50, 0.83), (0, 0.83)], 8, M["ice"],
            smooth=False, radial_fn=lambda a, j, z: 1 + 0.012 * math.sin(4 * a + j * 1.1))
    B.lathe("sentinel_plinth_tier3", [(0, 0.79), (2.15, 0.79), (2.21, 0.86), (2.21, 1.05), (2.07, Z0), (0, Z0)], 8, M["glacier"],
            smooth=False, radial_fn=lambda a, j, z: 1 + 0.01 * math.sin(4 * a + j))
    # bronze inlay bands between courses
    B.lathe("sentinel_band_mid", [(2.60, 0.72), (2.63, 0.74), (2.63, 0.79), (2.58, 0.81)], 8, M["bronze"], smooth=False)
    B.lathe("sentinel_band_top", [(2.085, 1.035), (2.11, 1.045), (2.11, 1.08), (2.06, 1.095)], 8, M["bronze"], smooth=False)
    # approach threshold slab
    B.box("sentinel_threshold_step", (0, 2.55, 0.09), (2.05, 0.82, 0.22), M["stone"], bevel=0.065, segments=2)
    L.snow_drift("sentinel_threshold_snow_L", (-0.82, 2.62, 0.185), (0.42, 0.32, 0.11), 2705, 0.16, subdiv=2)
    L.snow_drift("sentinel_threshold_snow_R", (0.88, 2.50, 0.18), (0.36, 0.36, 0.10), 2706, 0.16, subdiv=2)
    # snow pillows on the plinth ledges
    for k, (c, r, s) in enumerate([((1.82, 1.80, 0.47), (0.48, 0.46, 0.17), 2710), ((-1.86, 1.74, 0.47), (0.46, 0.44, 0.16), 2711),
                                   ((1.98, -1.52, 0.46), (0.40, 0.48, 0.16), 2712), ((-2.02, -1.36, 0.47), (0.38, 0.48, 0.16), 2713),
                                   ((2.47, 0.05, 0.47), (0.26, 0.52, 0.15), 2714), ((-0.18, -2.50, 0.46), (0.56, 0.26, 0.15), 2715),
                                   ((1.34, 1.29, Z0 + 0.0), (0.48, 0.44, 0.16), 2716), ((-1.42, 1.22, Z0 + 0.0), (0.48, 0.42, 0.15), 2717),
                                   ((1.26, -1.38, Z0 + 0.0), (0.42, 0.46, 0.15), 2718), ((-1.28, -1.34, Z0 + 0.0), (0.46, 0.42, 0.15), 2719)]):
        L.snow_drift(f"sentinel_plinth_snow_{k}", c, r, s, 0.19, subdiv=2)
    # bronze plaque with luminous warding runes on the front of tier1
    B.box("sentinel_plinth_plaque", (0, 2.752, 0.155), (1.34, 0.09, 0.245), M["bronze"], bevel=0.035, segments=1)
    for k, xx in enumerate((-0.42, 0.0, 0.42)):
        L.rune(f"sentinel_plinth_rune_{k}", (xx, 2.797, 0.155), (0, 1, 0), 0.082, M["rune"], kind=k + 1, width=0.026, thick=0.02, depth=0.012)
    # icicle fringe under the second tier lip, across the front arc
    ri = random.Random(2725)
    for k in range(15):
        a = 0.28 + (PI - 0.56) * k / 14
        r = 2.79
        L.icicle(f"sentinel_plinth_icicle_{k:02d}", (math.cos(a) * r, math.sin(a) * r, 0.43),
                 ri.uniform(0.10, 0.27), ri.uniform(0.032, 0.055), (ri.uniform(-0.02, 0.02), ri.uniform(-0.01, 0.01)),
                 M["ice"] if k % 2 else M["glacier"], 6, 2730 + k)
    # small crystals growing from the plinth shoulders
    for k, (ang, ln, rad, mat, rr_) in enumerate([(0.62, 0.95, 0.19, "glacier", 2.36), (2.48, 0.82, 0.17, "aurora", 2.38),
                                                   (3.68, 0.98, 0.20, "glacier", 2.34), (5.62, 0.86, 0.18, "ice", 2.35),
                                                   (1.58, 0.70, 0.15, "ice", 2.42), (4.70, 0.74, 0.16, "glacier", 2.40)]):
        bx, by = math.cos(ang) * rr_, math.sin(ang) * rr_
        L.prism(f"sentinel_plinth_shard_{k}", (bx, by, 0.80), (math.cos(ang) * 0.30, math.sin(ang) * 0.30, 1.0), ln, rad, 5, M[mat],
                seed=2740 + k, bend=(math.cos(ang) * 0.12, math.sin(ang) * 0.12, 0.0), twist=0.3, rough=0.18)

    # ------------------------------------------------------------------ figure
    B.set_collection("02_Carved_Robe")
    def flutes(a, j, z):
        rel = z - Z0
        fade = max(0.12, 1.0 - rel / 3.5)
        return 1.0 + 0.072 * fade * math.cos(13 * a + 0.35 * math.sin(rel * 2.2)) + 0.018 * fade * math.cos(5 * a + j)
    B.lathe("sentinel_robe", [(0, 0.0), (1.24, 0.0), (1.35, 0.08), (1.31, 0.22), (1.17, 0.52), (1.05, 0.95), (0.95, 1.45),
                              (0.85, 1.95), (0.80, 2.30), (0.88, 2.55), (0.97, 2.85), (1.0, 3.15), (0.94, 3.38), (0.74, 3.55),
                              (0.45, 3.68), (0.0, 3.74)], 26, M["ice"], center=(0, 0, Z0), smooth=False, radial_fn=flutes)
    # hem ring of cast ice beading around the robe foot
    for k in range(22):
        a = k * TAU / 22
        rr_ = 1.31 * (1.0 + 0.06 * math.cos(13 * a))
        B.sphere_uv(f"sentinel_robe_hem_bead_{k:02d}", (math.cos(a) * rr_, math.sin(a) * rr_, Z0 + 0.12), (0.085, 0.085, 0.075), M["aurora"], segments=6, rings=4, smooth=False)
    # breastplate / cuirass
    B.lathe("sentinel_cuirass", [(0, 2.36), (0.85, 2.36), (0.89, 2.58), (0.99, 2.84), (1.035, 3.10), (0.975, 3.34),
                                 (0.82, 3.53), (.56, 3.65), (0, 3.68)], 12, M["ice"], center=(0, 0.02, Z0), smooth=False,
            radial_fn=lambda a, j, z: 1.0 + 0.03 * math.cos(6 * a + 0.3) + 0.018 * math.cos(3 * a))
    # belt, diagonal strap and bronze fittings
    ring("sentinel_belt", (0, 0, Z0 + 2.56), 0.90, 0.075, M["bronze"], segments=22, sides=6)
    B.extrude_poly("sentinel_belt_buckle", [(-0.19, 0.0), (0.0, -0.21), (0.19, 0.0), (0.0, 0.21)], 0.11, M["glacier"],
                   origin=(0, 0.915, Z0 + 2.56), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.035, segments=1)
    B.sphere_uv("sentinel_buckle_gem", (0.0, 0.995, Z0 + 2.56), (0.075, 0.045, 0.085), M["glow"], segments=8, rings=5, smooth=False)
    # chest emblem: faceted ice star plate
    B.extrude_poly("sentinel_chest_plate", [(-0.36, 0.27), (-0.30, -0.08), (0.0, -0.34), (0.30, -0.08), (0.36, 0.27), (0.0, 0.38)], 0.13,
                   M["glacier"], origin=(0, 0.99, Z0 + 3.03), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.045, segments=1)
    B.sphere_uv("sentinel_chest_gem", (0.0, 1.085, Z0 + 3.04), (0.115, 0.065, 0.15), M["glow"], segments=10, rings=6, smooth=False)
    for k in range(6):
        a = k * TAU / 6 + PI / 6
        p1 = Vector((0, 1.075, Z0 + 3.04)) + Vector((math.cos(a) * 0.10, 0, math.sin(a) * 0.13))
        p2 = Vector((0, 1.055, Z0 + 3.04)) + Vector((math.cos(a) * 0.29, 0, math.sin(a) * 0.37))
        B.beam(f"sentinel_chest_ray_{k}", p1, p2, 0.036, 0.036, M["silver"], up=(0, 1, 0), bevel=0.01)

    B.set_collection("03_Tabard_Runes")
    # long tilted tabard panel that hangs down the front of the robe
    Vt = Vector((0, -0.105, 1.0)).normalized()
    origin = Vector((0, 1.115, Z0 + 0.42))
    tab = [(-0.30, 0.0), (0.0, -0.24), (0.30, 0.0), (0.43, 0.65), (0.37, 1.35), (0.46, 2.28), (-0.46, 2.28), (-0.37, 1.35), (-0.43, 0.65)]
    B.extrude_poly("sentinel_tabard", tab, 0.10, M["glacier"], origin=tuple(origin), U=(1, 0, 0), V=tuple(Vt), N=(0, 1, 0), bevel=0.03, segments=1)
    Vperp = Vector((0, 1, 0.105)).normalized()
    for k, (v, kind) in enumerate([(0.50, 4), (1.02, 1), (1.52, 3), (1.98, 0)]):
        c = origin + Vt * v + Vperp * 0.058
        L.rune(f"sentinel_tabard_rune_{k}", tuple(c), (0, 1, 0), 0.105, M["rune"], kind=kind, width=0.035, thick=0.022, depth=0.012)
    for sx in (-1, 1):
        B.beam(f"sentinel_tabard_trim_{sx}", origin + Vector((sx * 0.445, 0.055, 0)) + Vt * 0.02 + Vector((0, 0, 0)) * 0,
               origin + Vector((sx * 0.445, 0.055, 0)) + Vt * 2.26, 0.045, 0.035, M["bronze"], up=(0, 1, 0), bevel=0.01)
    B.beam("sentinel_tabard_trim_top", origin + Vt * 2.28 + Vector((-0.46, 0.055, 0)), origin + Vt * 2.28 + Vector((0.46, 0.055, 0)),
           0.05, 0.04, M["bronze"], up=(0, 1, 0), bevel=0.012)

    B.set_collection("04_Pauldrons_Mantle")
    B.lathe("sentinel_mantle", [(0, 3.26), (1.12, 3.26), (1.25, 3.35), (1.19, 3.50), (1.03, 3.65), (0.82, 3.75), (0.62, 3.80), (0, 3.80)], 14,
            M["glacier"], center=(0, 0, Z0), smooth=False,
            radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(7 * a + 0.4 * j) + 0.022 * math.cos(3 * a))
    for s in (-1, 1):
        dome(f"sentinel_pauldron_main_{s}", (s * 1.02, 0.0, Z0 + 3.38), [(0.60, 0.0), (0.69, 0.08), (0.67, 0.20), (0.52, 0.34), (0.28, 0.45), (0, 0.50)], 8, M["ice"],
             rot_y=s * 0.44, start_angle=PI / 8, radial_fn=lambda a, j, z: 1 + 0.035 * math.cos(4 * a + 0.4))
        dome(f"sentinel_pauldron_lower_{s}", (s * 1.33, 0.02, Z0 + 3.22), [(0.42, 0.0), (0.48, 0.06), (0.45, 0.16), (0.30, 0.27), (0, 0.32)], 7, M["glacier"],
             rot_y=s * 0.72, radial_fn=lambda a, j, z: 1 + 0.035 * math.cos(4 * a + 1.0))
        # bronze studs on the pauldron rim
        for k in range(4):
            a = -0.9 + k * 0.6
            B.sphere_uv(f"sentinel_pauldron_stud_{s}_{k}", (s * (1.02 + 0.62 * math.cos(a)), 0.43, Z0 + 3.42 + 0.20 * math.sin(a)), (0.065, 0.05, 0.065), M["bronze"], segments=7, rings=4, smooth=False)

    B.set_collection("05_Arms_Hands_Orb")
    # staff arm (+X)
    rel_tube("sentinel_sleeve_staff", [(1.00, 0.0, 3.44), (1.30, 0.10, 3.28), (1.46, 0.20, 2.98), (1.50, 0.35, 2.74), (1.44, 0.43, 2.66)],
             [0.36, 0.38, 0.33, 0.30, 0.34], 9, M["ice"], z0=Z0, twist=0.14)
    B.sphere_uv("sentinel_hand_staff", (SX, SY - 0.02, Z0 + 2.66), (0.185, 0.19, 0.235), M["ice"], segments=10, rings=6, smooth=False)
    # orb arm (-X), bent across the torso
    rel_tube("sentinel_sleeve_orb", [(-1.00, 0.0, 3.44), (-1.30, 0.12, 3.22), (-1.46, 0.28, 2.88), (-1.04, 0.56, 2.86), (-0.58, 0.86, 2.94)],
             [0.36, 0.38, 0.33, 0.30, 0.34], 9, M["ice"], z0=Z0, twist=0.12)
    ring("sentinel_cuff_orb", (-0.62, 0.84, Z0 + 2.94), 0.245, 0.055, M["bronze"], segments=14, sides=6, axis="Z")
    B.sphere_uv("sentinel_hand_orb", (-0.40, 0.955, Z0 + 2.97), (0.18, 0.18, 0.20), M["ice"], segments=10, rings=6, smooth=False)
    L.boulder("sentinel_orb", (-0.40, 1.03, Z0 + 3.29), (0.225, 0.225, 0.24), 2780, M["orb"], subdiv=2, amount=0.12, smooth=False)
    # claw-like bronze prongs cradling the orb
    for k in range(3):
        a = -PI / 2 + (k - 1) * 0.72
        px, pz = -0.40 + math.cos(a) * 0.19, Z0 + 2.98 + abs(math.sin(a)) * 0.04
        rel_tube(f"sentinel_orb_prong_{k}", [(-0.40 + math.cos(a) * 0.17, 1.04 + (0.03 if k == 1 else 0.0), pz - Z0 + 0.01),
                                            (-0.40 + math.cos(a) * 0.255, 1.04, pz - Z0 + 0.18),
                                            (-0.40 + math.cos(a) * 0.17, 1.04, pz - Z0 + 0.37),
                                            (-0.40 + math.cos(a) * 0.06, 1.04, pz - Z0 + 0.48)], [0.048, 0.042, 0.032, 0.016], 6, M["bronze"], z0=Z0)

    B.set_collection("06_Hood_Head_Crest")
    L.boulder("sentinel_hood_back", (0, -0.16, Z0 + 4.02), (0.65, 0.55, 0.69), 2790, M["ice"], subdiv=3, amount=0.10, smooth=False)
    # raised carved cowl ring framing the face
    pts, rads = [], []
    for i in range(22):
        t = TAU * i / 22
        cx = 0.565 * math.cos(t)
        cz = 4.03 + 0.70 * math.sin(t) + 0.05 * max(0.0, math.sin(t)) ** 3
        cy = 0.15 + 0.075 * math.sin(t)
        pts.append((cx, cy, cz))
        rads.append(0.185 + 0.05 * max(0.0, math.sin(t)) - 0.035 * max(0.0, -math.sin(t)))
    rel_tube("sentinel_cowl_ring", pts, rads, 8, M["ice"], z0=Z0, closed=True, twist=0.15)
    L.boulder("sentinel_face", (0, 0.15, Z0 + 4.03), (0.335, 0.29, 0.435), 2792, M["ice"], subdiv=3, amount=0.055, smooth=False)
    # brow, nose and cheek ridge carved in faceted ice
    B.beam("sentinel_brow", (-0.275, 0.405, Z0 + 4.165), (0.275, 0.405, Z0 + 4.165), 0.105, 0.105, M["glacier"], up=(0, 1, 0), bevel=0.028, segments=1)
    rel_tube("sentinel_nose", [(0, 0.425, 4.14), (0, 0.50, 4.035), (0, 0.545, 3.93)], [0.067, 0.072, 0.09], 5, M["ice"], z0=Z0)
    B.beam("sentinel_chin", (-0.15, 0.40, Z0 + 3.84), (0.15, 0.40, Z0 + 3.84), 0.095, 0.085, M["ice"], up=(0, 1, 0), bevel=0.02)
    for s in (-1, 1):
        B.sphere_uv(f"sentinel_eye_socket_{s}", (s * 0.135, 0.412, Z0 + 4.07), (0.108, 0.05, 0.055), M["void"], segments=10, rings=5, smooth=False)
        B.sphere_uv(f"sentinel_eye_{s}", (s * 0.135, 0.448, Z0 + 4.07), (0.068, 0.032, 0.034), M["rune"], segments=8, rings=5, smooth=False)
        rel_tube(f"sentinel_hood_lappet_{s}", [(s * 0.56, 0.09, 3.97), (s * 0.63, 0.20, 3.62), (s * 0.58, 0.36, 3.24), (s * 0.48, 0.50, 3.02)], [0.185, 0.17, 0.14, 0.085], 7, M["ice"], z0=Z0, twist=0.15)
    # crystalline hood crest
    L.prism("sentinel_crest_main", (0, -0.07, Z0 + 4.60), (0.0, -0.05, 1.0), 0.78, 0.18, 6, M["glacier"], seed=2796, bend=(0.04, -0.03, 0.0), twist=0.3, rough=0.16, tip=0.3)
    for s in (-1, 1):
        L.prism(f"sentinel_crest_side_{s}", (s * 0.22, -0.08, Z0 + 4.53), (s * 0.26, -0.03, 1.0), 0.48, 0.115, 5, M["aurora"], seed=2797 + s, bend=(s * 0.05, -0.02, 0.0), twist=0.3, rough=0.17)
    # frost dusting on the hood crown
    L.snow_drift("sentinel_hood_snow", (-0.06, -0.22, Z0 + 4.62), (0.34, 0.30, 0.12), 2799, 0.16, subdiv=2)

    B.set_collection("07_Spear_Staff")
    rel_tube("sentinel_spear_shaft", [(SX, SY, 0.0), (SX + 0.015, SY, 2.6), (SX + 0.02, SY, 4.60)], [0.075, 0.08, 0.07], 8, M["ice"], z0=Z0, twist=0.8)
    for k, zz in enumerate((0.10, 0.44, 2.40, 2.92, 3.95, 4.38, 4.60)):
        ring(f"sentinel_spear_band_{k}", (SX + (0.015 if zz > 2.6 else 0.0), SY, Z0 + zz), 0.088 if zz < 4.55 else 0.125, 0.032 if zz < 4.55 else 0.05, M["bronze"], segments=12, sides=5)
    L.prism("sentinel_spearhead", (SX + 0.02, SY, Z0 + 4.60), (0.025, 0.0, 1.0), 1.04, 0.225, 4, M["glacier"], seed=2801, bend=(0.035, 0.0, 0.0), twist=0.08, rough=0.10, tip=0.3)
    for s in (-1, 1):
        L.prism(f"sentinel_spear_barb_{s}", (SX + s * 0.11, SY, Z0 + 4.76), (s * 0.62, 0.0, 0.78), 0.48, 0.11, 4, M["aurora"], seed=2803 + s, bend=(s * 0.07, 0.0, 0.0), twist=0.15, rough=0.14, tip=0.3)
    L.snow_drift("sentinel_spear_snow", (SX + 0.02, SY, Z0 + 4.58), (0.15, 0.15, 0.075), 2806, 0.15, subdiv=1)

    return L.finish(name, [
        {"name": "hero", "pos": (6.4, 13.2, 4.7), "target": (0.08, 0.0, 3.50), "lens": 43, "samples": 36},
    ], ground_color=(0.18, 0.23, 0.29), sun_color=(1.0, 0.85, 0.73), sun_energy=3.4,
        sky=(0.25, 0.35, 0.51), exposure=0.3)


# ===========================================================================
# 7. Phase2_IceStatueOwl - frozen great horned owl guardian on a rock perch
# ===========================================================================
def build_owl():
    name = "Phase2_IceStatueOwl"
    begin(name, 2901)
    ZR = 0.95
    B.set_collection("01_Rock_Perch_Snow")
    L.boulder("owl_rock_main", (0, -0.05, 0.42), (1.32, 1.15, 0.68), 2902, M["stone"], subdiv=4, amount=0.2, flat_bottom=-0.42)
    L.boulder("owl_rock_L", (-1.06, 0.25, 0.24), (0.78, 0.68, 0.43), 2903, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.24)
    L.boulder("owl_rock_R", (1.12, 0.14, 0.22), (0.73, 0.66, 0.41), 2904, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.22)
    L.boulder("owl_rock_B", (0.24, -0.86, 0.22), (0.86, 0.62, 0.39), 2905, M["stone"], subdiv=3, amount=0.24, flat_bottom=-0.22)
    L.boulder("owl_rock_F", (0.0, 0.92, 0.18), (0.70, 0.48, 0.32), 2906, M["glacier"], subdiv=3, amount=0.24, flat_bottom=-0.18)
    for k, (c, r, s) in enumerate([((-0.93, 0.40, 0.80), (0.62, 0.52, 0.23), 2910), ((0.95, 0.34, 0.78), (0.58, 0.50, 0.21), 2911),
                                   ((-0.36, -0.79, 0.85), (0.72, 0.50, 0.22), 2912), ((0.55, -0.74, 0.80), (0.56, 0.46, 0.19), 2913),
                                   ((-1.02, 1.02, 0.18), (0.68, 0.42, 0.2), 2914), ((1.05, 0.96, 0.17), (0.64, 0.40, 0.19), 2915),
                                   ((0.05, 1.30, 0.12), (1.05, 0.40, 0.21), 2916), ((-1.52, 0.10, 0.12), (0.46, 0.62, 0.2), 2917),
                                   ((1.55, 0.0, 0.12), (0.44, 0.6, 0.2), 2918), ((0.25, -1.35, 0.12), (1.05, 0.45, 0.22), 2919)]):
        L.snow_drift(f"owl_snow_{k}", c, r, s, 0.2, subdiv=2 if k < 4 else 3 if k in (6, 9) else 2)
    rr = random.Random(2925)
    for k in range(9):
        x = -0.98 + k * 0.245 + rr.uniform(-0.03, 0.03)
        yz = 0.93 - 0.10 * (abs(x) / 1.0) ** 2
        L.icicle(f"owl_rock_icicle_{k}", (x, yz, 0.56), rr.uniform(0.14, 0.39), rr.uniform(0.04, 0.07), (rr.uniform(-0.03, 0.03), rr.uniform(0.0, 0.04)),
                 M["ice"] if k % 2 else M["glacier"], 6, 2926 + k)

    B.set_collection("02_Body_Plumage")
    body_top = [(0.0, 0.26), (0.36, 0.28), (0.60, 0.40), (0.78, 0.60), (0.87, 0.84), (0.90, 1.06), (0.84, 1.28),
                (0.72, 1.48), (0.58, 1.65), (0.44, 1.76), (0.0, 1.80)]
    def body_r(z):
        for i in range(len(body_top) - 1):
            z0, r0 = body_top[i]
            z1, r1 = body_top[i + 1]
            if z0 <= z <= z1:
                t = (z - z0) / max(1e-6, z1 - z0)
                return r0 + (r1 - r0) * t
        return body_top[0][1]
    def scallop(a, j, z):
        rel = z - ZR
        return 1.0 + 0.05 * math.cos(11 * a + 0.55 * math.sin(rel * 7.0)) * (0.55 + 0.45 * math.sin(min(1.0, rel / 1.8) * PI)) + 0.018 * math.cos(5 * a + rel * 4.0)
    B.lathe("owl_body", [(0, 0.26)] + [(r, z) for r, z in body_top[1:]], 24, M["ice"], center=(0, -0.06, ZR), smooth=False, radial_fn=scallop)
    # layered carved breast feathers
    rows = [(0.54, 6, 0.24, 0.34, 0.86), (0.78, 8, 0.25, 0.35, 1.02), (1.02, 8, 0.25, 0.35, 1.03), (1.25, 7, 0.24, 0.33, 0.92), (1.46, 6, 0.21, 0.29, 0.76)]
    for ri_, (zc, cnt, fw, fh, amax) in enumerate(rows):
        rb = body_r(zc) * (1.0 + 0.055 * math.cos(PI * 0.5)) + 0.015
        for cidx in range(cnt):
            alpha = (-amax + 2 * amax * cidx / (cnt - 1)) + (0.08 if ri_ % 2 else -0.08)
            r_a = rb + 0.022
            px = math.sin(alpha) * r_a
            py = -0.06 + math.cos(alpha) * r_a
            pz = ZR + zc + (0.05 if cidx == cnt // 2 and ri_ % 2 else 0.0)
            hw = fw * 0.5
            pts = [(-hw, fh * 0.40), (0.0, fh * 0.58), (hw, fh * 0.40), (hw * 0.86, -fh * 0.06), (0.0, -fh * 0.62), (-hw * 0.86, -fh * 0.06)]
            U = (math.cos(alpha), -math.sin(alpha), 0.0)
            N = (math.sin(alpha), math.cos(alpha), 0.0)
            B.extrude_poly(f"owl_breast_feather_{ri_}_{cidx}", pts, 0.085, M["white"] if (ri_ + cidx) % 3 == 0 else M["ice"],
                           origin=(px, py, pz), U=U, V=(0, 0, 1), N=N, bevel=0.026, segments=1)

    B.set_collection("03_Folded_Wings_Tail")
    wing_poly = [(0.38, 0.54), (0.56, 0.22), (0.62, -0.28), (0.46, -0.78), (0.22, -1.15), (-0.06, -1.34), (-0.24, -1.02), (-0.24, -0.42), (-0.36, 0.08), (-0.28, 0.44), (-0.04, 0.60)]
    for s in (-1, 1):
        B.extrude_poly(f"owl_wing_plate_{s}", wing_poly, 0.30, M["glacier"], origin=(s * 0.80, -0.03, ZR + 1.12), U=(0, 1, 0), V=(0, 0, 1), N=(s, 0, 0), bevel=0.062, segments=1)
        Vw = Vector((0, -0.22, 1.0)).normalized()
        for k in range(6):
            # primary / secondary feather blades fanned over the outer wing face
            y0 = 0.36 - k * 0.105
            z0 = 0.48 - k * 0.022
            ln = [0.60, 0.80, 0.98, 1.12, 1.22, 1.14][k]
            fw = [0.21, 0.24, 0.26, 0.27, 0.27, 0.24][k]
            ox, oy, oz = s * (0.80 + 0.15 + 0.012 * k), -0.03 + y0, ZR + 1.12 + z0
            hw = fw * 0.5
            pts = [(-hw, ln * 0.06), (-hw * 0.72, ln * 0.32), (0.0, ln * 0.44), (hw * 0.72, ln * 0.32), (hw, ln * 0.06), (hw * 0.66, -ln * 0.28), (0.0, -ln * 0.60), (-hw * 0.66, -ln * 0.28)]
            B.extrude_poly(f"owl_wing_feather_{s}_{k}", pts, 0.07, M["glacier"] if k >= 4 else M["ice"],
                           origin=(ox, oy, oz), U=(0.0, 1.0, 0.0), V=tuple(Vw), N=(s, 0, 0), bevel=0.024, segments=1)
        # shoulder covert scales
        for k in range(3):
            px, py, pz = s * 0.975, 0.22 - k * 0.17, ZR + 1.46 - k * 0.07
            pts = [(-0.085, 0.09), (0, 0.15), (0.085, 0.09), (0.06, -0.06), (0, -0.16), (-0.06, -0.06)]
            B.extrude_poly(f"owl_wing_covert_{s}_{k}", pts, 0.055, M["white"] if k == 1 else M["aurora"], origin=(px, py, pz),
                           U=(0, 1, 0), V=(0, 0, 1), N=(s, 0, 0), bevel=0.02, segments=1)
    Vt = Vector((0, 0.34, 1.0)).normalized()
    for k, (x, ln, mat) in enumerate([(-0.40, 0.95, "aurora"), (-0.20, 1.16, "ice"), (0.0, 1.34, "glacier"), (0.20, 1.16, "ice"), (0.40, 0.95, "aurora")]):
        hw = 0.125 if k != 2 else 0.145
        pts = [(-hw, ln * 0.12), (0, ln * 0.22), (hw, ln * 0.12), (hw * 0.72, -ln * 0.20), (0, -ln * 0.78), (-hw * 0.72, -ln * 0.20)]
        B.extrude_poly(f"owl_tail_feather_{k}", pts, 0.115, M[mat], origin=(x, -0.52 - 0.03 * abs(k - 2), ZR + 0.92 - 0.035 * abs(k - 2)),
                       U=(1, 0, 0), V=tuple(Vt), N=(0, -1, 0), bevel=0.035, segments=1)

    B.set_collection("04_Head_Face")
    L.boulder("owl_head", (0, 0.06, ZR + 1.82), (0.70, 0.64, 0.62), 2940, M["ice"], subdiv=4, amount=0.045, smooth=False)
    for s in (-1, 1):
        # glowing amber eyes with dark vertical pupils, framed by carved circular ruffs
        B.sphere_uv(f"owl_eye_iris_{s}", (s * 0.285, 0.60, ZR + 1.90), (0.225, 0.13, 0.225), M["eye"], segments=18, rings=10, smooth=True)
        B.sphere_uv(f"owl_eye_pupil_{s}", (s * 0.285, 0.705, ZR + 1.90), (0.082, 0.045, 0.155), M["void"], segments=12, rings=7, smooth=True)
        B.sphere_uv(f"owl_eye_glint_{s}", (s * 0.285 - 0.075, 0.727, ZR + 1.972), (0.028, 0.016, 0.034), M["white"], segments=8, rings=5, smooth=True)
        ring(f"owl_eye_ring_inner_{s}", (s * 0.285, 0.565, ZR + 1.90), 0.282, 0.072, M["glacier"], segments=20, sides=7, axis="Y")
        ring(f"owl_eye_ring_outer_{s}", (s * 0.285, 0.505, ZR + 1.90), 0.385, 0.066, M["white"], segments=20, sides=7, axis="Y")
        # swept brow feathers
        B.beam(f"owl_brow_{s}", (s * 0.075, 0.635, ZR + 2.145), (s * 0.635, 0.43, ZR + 2.25), 0.15, 0.15, M["glacier"], up=(0, 1, 0), bevel=0.038, segments=1)
        B.beam(f"owl_brow_tip_{s}", (s * 0.60, 0.445, ZR + 2.245), (s * 0.76, 0.30, ZR + 2.34), 0.10, 0.11, M["glacier"], up=(0, 1, 0), bevel=0.03, segments=1)
        # ear tufts
        L.prism(f"owl_ear_tuft_{s}", (s * 0.455, -0.03, ZR + 2.17), (s * 0.36, -0.05, 1.0), 0.50, 0.175, 5, M["ice"], seed=2945 + s,
                bend=(s * 0.09, -0.02, 0.0), twist=0.26, rough=0.16, tip=0.28)
        L.prism(f"owl_ear_inner_{s}", (s * 0.40, 0.06, ZR + 2.20), (s * 0.24, 0.02, 1.0), 0.31, 0.095, 4, M["glacier"], seed=2948 + s,
                bend=(s * 0.05, 0.0, 0.0), twist=0.2, rough=0.14, tip=0.3)
    # hooked beak
    L.prism("owl_beak_upper", (0, 0.585, ZR + 1.83), (0.0, 0.80, -0.60), 0.43, 0.155, 4, M["bronze"], seed=2950, bend=(0.0, 0.0, -0.12), twist=0.05, rough=0.08, tip=0.3)
    L.prism("owl_beak_lower", (0, 0.575, ZR + 1.78), (0.0, 0.88, -0.34), 0.24, 0.085, 4, M["bronze"], seed=2951, bend=(0.0, 0.0, -0.04), twist=0.05, rough=0.08, tip=0.3)
    # snow dusting on the crown
    L.snow_drift("owl_head_snow", (-0.10, -0.08, ZR + 2.34), (0.38, 0.32, 0.105), 2954, 0.17, subdiv=2)

    B.set_collection("05_Talons")
    for s in (-1, 1):
        ax, ay = s * 0.35, 0.30
        B.lathe(f"owl_tarsus_{s}", [(0, 0.0), (0.20, 0.0), (0.238, 0.08), (0.225, 0.22), (0.19, 0.33), (0, 0.35)], 9, M["glacier"], center=(ax, ay, ZR + 0.08), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + 0.07 * math.cos(6 * a + 0.4 * z))
        for k, off in enumerate((-0.42, 0.0, 0.42, PI)):
            if off == PI:
                pts = [(ax, ay, ZR + 0.22), (ax + s * 0.03, ay - 0.14, ZR + 0.10), (ax + s * 0.04, ay - 0.30, ZR + 0.0), (ax + s * 0.04, ay - 0.42, ZR - 0.045)]
                radii = [0.10, 0.088, 0.062, 0.014]
            else:
                dx, dy = math.sin(off), math.cos(off)
                pts = [(ax, ay + 0.02, ZR + 0.22), (ax + dx * 0.16, ay + dy * 0.20, ZR + 0.115), (ax + dx * 0.32, ay + dy * 0.37, ZR + 0.02), (ax + dx * 0.45, ay + dy * 0.49, ZR - 0.045)]
                radii = [0.102, 0.09, 0.064, 0.014]
            rel_tube(f"owl_toe_{s}_{k}", pts, radii, 6, M["bronze"], z0=0.0)

    return L.finish(name, [
        {"name": "hero", "pos": (3.4, 6.3, 2.85), "target": (0.0, 0.0, 1.78), "lens": 44, "samples": 36},
    ], ground_color=(0.18, 0.23, 0.29), sun_color=(1.0, 0.85, 0.73), sun_energy=3.4,
        sky=(0.25, 0.35, 0.51), exposure=0.32)


# ===========================================================================
# 8. Phase2_IceMonumentObelisk - runed stele of stacked ice blocks
# ===========================================================================
def build_obelisk():
    name = "Phase2_IceMonumentObelisk"
    begin(name, 3001)
    B.set_collection("01_Stepped_Plinth")
    B.lathe("obelisk_tier1", [(0, -0.05), (1.58, -0.05), (1.64, 0.02), (1.64, 0.22), (1.54, 0.31), (0, 0.31)], 8, M["stone"], smooth=False,
            radial_fn=lambda a, j, z: 1 + 0.012 * math.sin(4 * a + j))
    B.lathe("obelisk_tier2", [(0, 0.28), (1.24, 0.28), (1.29, 0.35), (1.29, 0.50), (1.19, 0.58), (0, 0.58)], 8, M["ice"], smooth=False,
            radial_fn=lambda a, j, z: 1 + 0.01 * math.sin(4 * a + j * 1.4))
    B.lathe("obelisk_tier2_band", [(1.21, 0.575), (1.235, 0.585), (1.235, 0.615), (1.19, 0.63)], 8, M["bronze"], smooth=False)
    # snow on plinth ledges
    for k, (ang, rad_, s, seed) in enumerate([(0.42, 1.36, 0.34, 3006), (2.72, 1.38, 0.35, 3007), (3.72, 1.34, 0.34, 3008), (5.62, 1.36, 0.33, 3009),
                                              (1.57, 1.40, 0.31, 3010), (4.69, 1.38, 0.32, 3011)]):
        L.snow_drift(f"obelisk_ledge_snow_{k}", (math.cos(ang) * rad_, 0, 0) if False else (math.cos(ang) * rad_, math.sin(ang) * rad_, 0.305), (s, s * 0.9, 0.14), seed, 0.19, subdiv=2)
    for k, (ang, rr_, s, seed) in enumerate([(0.25, 1.04, 0.28, 3014), (1.5, 1.02, 0.26, 3015), (2.85, 1.05, 0.28, 3016), (4.05, 1.02, 0.26, 3017),
                                             (5.4, 1.04, 0.27, 3018), (3.3, 1.0, 0.23, 3019)]):
        L.snow_drift(f"obelisk_foot_snow_{k}", (math.cos(ang) * rr_, math.sin(ang) * rr_, 0.565), (s, s * 0.9, 0.135), seed, 0.19, subdiv=2)
    for k, (ang, ln, rad_, mat) in enumerate([(0.80, 0.66, 0.135, "glacier"), (2.38, 0.58, 0.12, "aurora"), (3.95, 0.72, 0.14, "glacier"), (5.52, 0.60, 0.125, "ice")]):
        bx, by = math.cos(ang) * 1.38, math.sin(ang) * 1.38
        L.prism(f"obelisk_base_shard_{k}", (bx, by, 0.30), (math.cos(ang) * 0.34, math.sin(ang) * 0.34, 1.0), ln, rad_, 5, M[mat], seed=3022 + k,
                bend=(math.cos(ang) * 0.08, math.sin(ang) * 0.08, 0.0), twist=0.3, rough=0.18)

    B.set_collection("02_Stacked_Ice_Courses")
    ZS = 0.58
    H = 0.62
    n = 5
    def dims(i):
        t = i / (n - 1)
        w = 1.52 - 0.50 * t
        d = 1.16 - 0.38 * t
        return w, d
    rr = random.Random(3030)
    for i in range(n):
        w, d = dims(i)
        zc = ZS + (i + 0.5) * H
        mat = M["glacier"] if i == 3 else M["ice"]
        B.box(f"obelisk_course_{i}", (0.0, 0.0, zc), (w, d, H - 0.016), mat, rot=(0, 0, rr.uniform(-0.012, 0.012)), bevel=0.05, segments=1)
        # bronze inlay cartouche on the four faces + carved rune rows
        for fi, (nx, ny) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
            if fi in (2,) and i in (1, 3):
                continue
            if fi == 3 and i in (0, 2, 4):
                continue
            depth = (d if fi in (0, 2) else w) * 0.5
            face_w = (w if fi in (0, 2) else d)
            if face_w < 0.38:
                continue
            n_source = Vector((nx, ny, 0))
            plaque_c = n_source * (depth + 0.014) + Vector((0, 0, zc))
            # plaque sized along tangent
            B.box(f"obelisk_plaque_{i}_{fi}", tuple(plaque_c), (face_w * 0.60 if fi in (0, 2) else 0.065, 0.065 if fi in (0, 2) else face_w * 0.60, H * 0.82), M["void"], bevel=0.022, segments=1)
            big = fi == 0
            n_glyph = 3 if big else 2
            for g in range(n_glyph):
                off = (g - (n_glyph - 1) / 2) * (face_w * 0.155)
                tang = Vector((-ny, nx, 0))
                cpos = plaque_c + tang * off + n_source * 0.035
                L.rune(f"obelisk_rune_{i}_{fi}_{g}", tuple(cpos), tuple(n_source), 0.142 if big else 0.105, M["rune"], kind=(i * 3 + fi + g * 2) % 7,
                       width=0.046 if big else 0.036, thick=0.026, depth=0.016)
        # fine glowing seam bands wrapping each joint (rune bands)
        if i < n - 1:
            w2, d2 = dims(i + 1)
            zb = ZS + (i + 1) * H
            blend_w = (w + w2) * 0.5
            blend_d = (d + d2) * 0.5
            B.box(f"obelisk_joint_glow_{i}", (0, 0, zb), (blend_w * 1.045, blend_d * 1.055, 0.042), M["glow"], bevel=0.012, segments=1)
            B.box(f"obelisk_joint_bronze_{i}", (0, 0, zb - 0.055), (blend_w * 1.075, blend_d * 1.085, 0.058), M["bronze"], bevel=0.018, segments=1)
            B.box(f"obelisk_joint_bronze_top_{i}", (0, 0, zb + 0.055), (blend_w * 1.075, blend_d * 1.085, 0.058), M["bronze"], bevel=0.018, segments=1)
    wtop, dtop = dims(n - 1)
    ZTOP = ZS + n * H
    # bronze rivets on the two lower collars (front face)
    for i in (0, 2):
        zb = ZS + (i + 1) * H - 0.055
        w2, d2 = dims(i + 1)
        for sx in (-1, 1):
            B.sphere_uv(f"obelisk_rivet_{i}_{sx}", (sx * w2 * 0.36, d2 * 0.55, zb), (0.052, 0.034, 0.04), M["bronze"], segments=8, rings=5, smooth=False)

    B.set_collection("03_Capital_Roof_Capstone")
    B.box("obelisk_capital_bronze", (0, 0, ZTOP + 0.075), (wtop + 0.18, dtop + 0.18, 0.15), M["bronze"], bevel=0.045, segments=2)
    B.box("obelisk_capital_abacus", (0, 0, ZTOP + 0.205), (wtop + 0.40, dtop + 0.38, 0.14), M["ice"], bevel=0.045, segments=2)
    zroof = ZTOP + 0.265
    B.lathe("obelisk_cap_roof", [(0, 0.0), (0.98, 0.0), (0.86, 0.06), (0.72, 0.14), (0.46, 0.34), (0.20, 0.48), (0.0, 0.53)], 4, M["glacier"],
            center=(0, 0, zroof), smooth=False, start_angle=PI / 4, radial_fn=lambda a, j, z: 1 + 0.025 * math.cos(4 * a + 0.3))
    # bronze collar around the capstone root
    ring("obelisk_cap_collar", (0, 0, zroof + 0.055), 0.245, 0.06, M["bronze"], segments=14, sides=6)
    L.prism("obelisk_capstone", (0, 0, zroof + 0.40), (0.045, 0.0, 1.0), 0.98, 0.235, 6, M["glacier"], seed=3050, bend=(0.06, 0.01, 0.0), twist=0.3, rough=0.15, tip=0.3)
    for s in (-1, 1):
        L.prism(f"obelisk_capstone_side_{s}", (s * 0.37, 0.0, zroof + 0.18), (s * 0.46, 0.03, 0.89), 0.55, 0.14, 5, M["aurora"], seed=3052 + s,
                bend=(s * 0.09, 0.0, 0.0), twist=0.3, rough=0.17, tip=0.28)
    # snow sitting on the abacus shoulders and roof skirt
    for k, (x, y, r, s) in enumerate([(0.58, 0.42, (0.40, 0.34, 0.14), 3056), (-0.60, 0.40, (0.40, 0.33, 0.13), 3057), (0.55, -0.44, (0.38, 0.32, 0.13), 3058),
                                      (-0.56, -0.42, (0.38, 0.32, 0.12), 3059), (0.0, 0.56, (0.34, 0.24, 0.105), 3060)]):
        L.snow_drift(f"obelisk_roof_snow_{k}", (x, y, zroof + 0.075 - 0.10 * (abs(x) + abs(y))), r, s, 0.18, subdiv=2)
    ri = random.Random(3065)
    for k in range(10):
        if k < 4:
            x = -0.78 + k * 0.52
            top = (x, 1.0, zroof + 0.02)
        elif k < 7:
            x = -0.72 + (k - 4) * 0.55
            top = (x, -0.98, zroof + 0.02)
        else:
            y = -0.45 + (k - 7) * 0.62
            top = (0.97, y, zroof + 0.02)
        L.icicle(f"obelisk_eave_icicle_{k}", top, ri.uniform(0.16, 0.36), ri.uniform(0.042, 0.065), (ri.uniform(-0.02, 0.02), ri.uniform(-0.02, 0.02)), M["ice"] if k % 2 else M["glacier"], 6, 3066 + k)

    return L.finish(name, [
        {"name": "hero", "pos": (3.9, 8.9, 3.35), "target": (0.0, 0.0, 2.62), "lens": 44, "samples": 36},
    ], ground_color=(0.18, 0.23, 0.29), sun_color=(1.0, 0.85, 0.73), sun_energy=3.4,
        sky=(0.25, 0.35, 0.51), exposure=0.32)


# ===========================================================================
# 9. Phase2_IceLantern - fluted lantern post with ice cage and glowing core
# ===========================================================================
def build_lantern():
    name = "Phase2_IceLantern"
    begin(name, 3101)
    B.set_collection("01_Stepped_Foot_Snow")
    B.lathe("lantern_foot_stone", [(0, -0.05), (0.74, -0.05), (0.80, 0.02), (0.80, 0.14), (0.72, 0.22), (0, 0.22)], 8, M["stone"], smooth=False,
            radial_fn=lambda a, j, z: 1 + 0.022 * math.cos(4 * a + 0.4))
    B.lathe("lantern_foot_ice", [(0, 0.20), (0.60, 0.20), (0.65, 0.26), (0.65, 0.38), (0.56, 0.47), (0, 0.47)], 8, M["ice"], smooth=False,
            radial_fn=lambda a, j, z: 1 + 0.02 * math.cos(4 * a + 1.0))
    B.lathe("lantern_foot_bronze", [(0.44, 0.45), (0.52, 0.48), (0.54, 0.56), (0.50, 0.65), (0.38, 0.72), (0.30, 0.78), (0, 0.78)], 8, M["bronze"], smooth=False)
    B.lathe("lantern_foot_collar", [(0.0, 0.74), (0.36, 0.74), (0.40, 0.78), (0.38, 0.85), (0.32, 0.90), (0, 0.90)], 12, M["bronze"], smooth=False)
    for k, (c, r, s) in enumerate([((0.70, 0.48, 0.16), (0.42, 0.36, 0.17), 3105), ((-0.68, 0.46, 0.16), (0.40, 0.36, 0.16), 3106),
                                   ((0.60, -0.60, 0.15), (0.40, 0.34, 0.16), 3107), ((-0.74, -0.28, 0.15), (0.34, 0.38, 0.15), 3108),
                                   ((0.04, 0.82, 0.14), (0.46, 0.28, 0.13), 3109), ((-0.22, -0.80, 0.14), (0.42, 0.28, 0.14), 3110)]):
        L.snow_drift(f"lantern_foot_snow_{k}", c, r, s, 0.19, subdiv=2)
    for k, (ang, ln, rad_, mat) in enumerate([(0.52, 0.58, 0.125, "glacier"), (2.20, 0.50, 0.11, "aurora"), (3.62, 0.62, 0.13, "glacier"), (5.32, 0.54, 0.12, "ice")]):
        bx, by = math.cos(ang) * 0.63, math.sin(ang) * 0.63
        L.prism(f"lantern_foot_shard_{k}", (bx, by, 0.38), (math.cos(ang) * 0.36, math.sin(ang) * 0.36, 1.0), ln, rad_, 5, M[mat], seed=3114 + k,
                bend=(math.cos(ang) * 0.1, math.sin(ang) * 0.1, 0.0), twist=0.3, rough=0.18)

    B.set_collection("02_Fluted_Shaft")
    shaft_profile = [(0.37, 0.86), (0.39, 0.96), (0.35, 1.12), (0.30, 1.34), (0.265, 1.65), (0.245, 1.98), (0.255, 2.24), (0.315, 2.40), (0.39, 2.48), (0.40, 2.56)]
    def flute(a, j, z):
        return 1.0 + 0.088 * math.cos(6 * a + 0.25 * (z - 1.0)) + 0.018 * math.cos(12 * a)
    B.lathe("lantern_shaft", shaft_profile, 12, M["ice"], smooth=False, radial_fn=flute, start_angle=PI / 12)
    def shaft_r(z):
        for i in range(len(shaft_profile) - 1):
            z0, r0 = shaft_profile[i]
            z1, r1 = shaft_profile[i + 1]
            if z0 <= z <= z1:
                t = (z - z0) / (z1 - z0)
                return r0 + (r1 - r0) * t
        return shaft_profile[-1][0]
    for k, (zz, major, minor) in enumerate([(0.93, 0.405, 0.048), (1.46, 0.335, 0.044), (2.28, 0.30, 0.046), (2.48, 0.42, 0.052)]):
        ring(f"lantern_shaft_ring_{k}", (0, 0, zz), major, minor, M["bronze"], segments=18, sides=6)
    # bronze vine spirals wrapping the fluted shaft, each with a small crystal bud
    for s in range(2):
        pts, rads = [], []
        for i in range(41):
            t = i / 40
            zz = 1.0 + t * 1.96
            a = s * PI + t * TAU * 1.35
            r = shaft_r(zz) * 1.07 + 0.012
            pts.append((math.cos(a) * r, math.sin(a) * r, zz))
            rads.append(0.028 * (1.0 - 0.25 * abs(0.5 - t) * 2) + 0.006)
        B.tube(f"lantern_shaft_vine_{s}", pts, rads, 6, M["bronze"], smooth=True)
        for k in range(3):
            t = 0.2 + 0.28 * k + 0.05 * s
            zz = 1.0 + t * 1.96
            a = s * PI + t * TAU * 1.35
            r = shaft_r(zz) * 1.07 + 0.02
            bx, by = math.cos(a) * r, math.sin(a) * r
            L.prism(f"lantern_shaft_bud_{s}_{k}", (bx, by, zz - 0.05), (math.cos(a) * 0.55, math.sin(a) * 0.55, 0.85), 0.24, 0.07, 5,
                    M["glacier"] if (k + s) % 2 else M["aurora"], seed=3130 + s * 5 + k, twist=0.3, rough=0.17, tip=0.3)

    B.set_collection("03_Scroll_Brackets")
    # four bronze C-scrolls under the lantern tray
    for k in range(4):
        a = PI / 4 + k * PI / 2
        ca, sa = math.cos(a), math.sin(a)
        rz = [(0.22, 2.63), (0.33, 2.64), (0.47, 2.60), (0.57, 2.51), (0.60, 2.39), (0.55, 2.27), (0.45, 2.21), (0.35, 2.22), (0.29, 2.29), (0.30, 2.37), (0.37, 2.39), (0.42, 2.34), (0.40, 2.29)]
        pts = [(ca * r, sa * r, zz) for r, zz in rz]
        B.tube(f"lantern_scroll_{k}", pts, [0.034, 0.04, 0.044, 0.044, 0.042, 0.04, 0.038, 0.036, 0.034, 0.032, 0.03, 0.028, 0.022], 7, M["bronze"], smooth=True)
        # small curled leaf crystal sprouting from the outer scroll lip
        L.prism(f"lantern_scroll_bud_{k}", (ca * 0.58, sa * 0.58, 2.46), (ca * 0.62, sa * 0.62, 0.78), 0.27, 0.075, 5, M["glacier"] if k % 2 else M["aurora"], seed=3140 + k,
                twist=0.3, rough=0.17, tip=0.3)

    B.set_collection("04_Lantern_Tray_Cage_Core")
    B.lathe("lantern_tray", [(0, 0.0), (0.24, 0.0), (0.30, 0.04), (0.48, 0.08), (0.54, 0.14), (0.53, 0.20), (0.46, 0.22), (0.38, 0.20), (0.0, 0.19)], 8, M["bronze"],
            center=(0, 0, 2.55), smooth=False, radial_fn=lambda a, j, z: 1 + 0.025 * math.cos(8 * a + 0.2))
    ZC0, ZC1 = 2.75, 3.33
    for k in range(8):
        a = PI / 8 + k * TAU / 8
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * 0.365, sa * 0.365, 2.70), (ca * 0.445, sa * 0.445, 2.84), (ca * 0.465, sa * 0.465, 3.03), (ca * 0.445, sa * 0.445, 3.22), (ca * 0.36, sa * 0.36, 3.35)]
        B.tube(f"lantern_cage_bar_{k}", pts, [0.036, 0.04, 0.042, 0.04, 0.036], 6, M["bronze"], smooth=False)
        # crystal studs / finials on the outer waist of every bar
        L.prism(f"lantern_cage_stud_{k}", (ca * 0.46, sa * 0.46, 3.03), (ca * 0.9, sa * 0.9, 0.42), 0.22, 0.062, 5, M["glacier"] if k % 2 else M["aurora"], seed=3150 + k, twist=0.3, rough=0.16, tip=0.32)
    ring("lantern_cage_ring_low", (0, 0, 2.72), 0.372, 0.036, M["bronze"], segments=18, sides=6)
    ring("lantern_cage_ring_mid", (0, 0, 3.03), 0.466, 0.032, M["bronze"], segments=18, sides=6)
    ring("lantern_cage_ring_high", (0, 0, 3.34), 0.372, 0.038, M["bronze"], segments=18, sides=6)
    # translucent ice-glass panes set just inside the cage bars
    def pane(name, a_mid, half, z0, z1, bulge):
        steps = 3
        verts, faces = [], []
        for j in range(steps + 1):
            t = j / steps
            zz = z0 + (z1 - z0) * t
            for i in range(3):
                u = i / 2
                aa = a_mid - half + 2 * half * u
                rr_ = (0.405 + bulge * math.sin(t * PI)) * (1.0 + 0.018 * math.sin(u * PI))
                verts.append((math.cos(aa) * rr_, math.sin(aa) * rr_, zz))
        for j in range(steps):
            for i in range(2):
                a = j * 3 + i
                faces.append((a, a + 1, a + 4, a + 3))
        B.mesh_obj(name, verts, faces, M["pane"], smooth=True)
    for k in range(8):
        a_mid = PI / 8 + (k + 0.5) * TAU / 8
        pane(f"lantern_pane_{k}", a_mid, TAU / 16 - 0.032, 2.74, 3.33, 0.047)
    # crystalline glowing core cluster
    L.prism("lantern_core_main", (0, 0, 2.72), (0.03, 0.02, 1.0), 0.72, 0.185, 6, M["glow"], seed=3160, twist=0.28, rough=0.13, tip=0.3)
    rr = random.Random(3163)
    for k in range(5):
        a = k * TAU / 5 + 0.3
        L.prism(f"lantern_core_sat_{k}", (math.cos(a) * 0.10, math.sin(a) * 0.10, 2.74), (math.cos(a) * 0.36, math.sin(a) * 0.36, 1.0), rr.uniform(0.38, 0.52), rr.uniform(0.085, 0.115), 5,
                M["glow"] if k % 2 == 0 else M["glow_soft"], seed=3164 + k, bend=(math.cos(a) * 0.05, math.sin(a) * 0.05, 0.0), twist=0.3, rough=0.16, tip=0.3)
    B.sphere_uv("lantern_core_heart", (0, 0, 2.97), (0.115, 0.115, 0.15), M["ember"], segments=12, rings=7, smooth=False)

    B.set_collection("05_Roof_Crown_Chains")
    ZR = 3.34
    B.lathe("lantern_roof", [(0, 0.0), (0.50, 0.0), (0.56, 0.045), (0.53, 0.10), (0.42, 0.155), (0.34, 0.23), (0.24, 0.34), (0.13, 0.44), (0.075, 0.53), (0.065, 0.60), (0.0, 0.62)], 8, M["bronze"],
            center=(0, 0, ZR), smooth=False, start_angle=PI / 8, radial_fn=lambda a, j, z: 1 + 0.035 * math.cos(8 * a + 0.2 * j))
    ring("lantern_roof_eave_ring", (0, 0, ZR + 0.035), 0.525, 0.042, M["bronze"], segments=18, sides=6)
    ring("lantern_roof_crown_ring", (0, 0, ZR + 0.56), 0.085, 0.035, M["bronze"], segments=12, sides=6)
    # eave scrolls + crystal pins on the four cardinal points
    for k in range(4):
        a = PI / 4 + k * PI / 2
        ca, sa = math.cos(a), math.sin(a)
        pts = [(ca * 0.44, sa * 0.44, ZR + 0.075), (ca * 0.56, sa * 0.56, ZR + 0.095), (ca * 0.63, sa * 0.63, ZR + 0.14), (ca * 0.635, sa * 0.635, ZR + 0.20), (ca * 0.58, sa * 0.58, ZR + 0.22), (ca * 0.55, sa * 0.55, ZR + 0.19)]
        B.tube(f"lantern_roof_scroll_{k}", pts, [0.048, 0.046, 0.04, 0.034, 0.03, 0.02], 7, M["bronze"], smooth=True)
    for k in range(8):
        a = k * TAU / 8 + PI / 8 + TAU / 16
        ca, sa = math.cos(a), math.sin(a)
        L.prism(f"lantern_roof_crown_shard_{k}", (ca * 0.35, sa * 0.35, ZR + 0.215), (ca * 0.62, sa * 0.62, 0.9), 0.30 if k % 2 else 0.24, 0.068, 5, M["glacier"] if k % 2 else M["aurora"], seed=3175 + k,
                twist=0.3, rough=0.16, tip=0.32)
    # icicle fringe around the eave
    ri = random.Random(3188)
    for k in range(16):
        a = k * TAU / 16 + 0.06
        r = 0.505
        L.icicle(f"lantern_eave_icicle_{k:02d}", (math.cos(a) * r, math.sin(a) * r, ZR + 0.025), ri.uniform(0.13, 0.36) * (1.2 if k % 4 == 0 else 1.0), ri.uniform(0.034, 0.062),
                 (math.cos(a) * ri.uniform(-0.02, 0.05), math.sin(a) * ri.uniform(-0.02, 0.05)), M["ice"] if k % 2 else M["glacier"], 6, 3190 + k)
    # hanging chain ornaments with crystal drops at three eave points
    for k, a in enumerate((0.0, 2.15, 4.25)):
        ca, sa = math.cos(a), math.sin(a)
        x, y = ca * 0.50, sa * 0.50
        ztop = ZR - 0.01
        for j in range(4):
            zc = ztop - 0.045 - j * 0.086
            ring(f"lantern_chain_{k}_link_{j}", (x, y, zc), 0.046, 0.0155, M["bronze"], segments=10, sides=5, axis="Y" if j % 2 else "X")
        zbot = ztop - 0.045 - 3 * 0.086 - 0.055
        L.prism(f"lantern_chain_drop_{k}", (x, y, zbot + 0.04), (0, 0, -1), 0.235, 0.062, 5, M["glacier"] if k % 2 else M["aurora"], seed=3200 + k, twist=0.3, rough=0.16, tip=0.3)
        B.box(f"lantern_chain_drop_cap_{k}", (x, y, zbot + 0.048), (0.088, 0.088, 0.046), M["bronze"], rot=(0, 0, a), bevel=0.015, segments=1)
    # snow on the roof crown shoulder
    L.snow_drift("lantern_roof_snow_A", (-0.24, 0.20, ZR + 0.20), (0.20, 0.17, 0.085), 3206, 0.17, subdiv=2)
    L.snow_drift("lantern_roof_snow_B", (0.27, -0.16, ZR + 0.18), (0.17, 0.16, 0.075), 3207, 0.17, subdiv=2)
    # crown finial crystal
    L.prism("lantern_finial", (0, 0, ZR + 0.58), (0.025, 0.01, 1.0), 0.36, 0.105, 6, M["glow_soft"], seed=3210, bend=(0.02, 0.0, 0.0), twist=0.3, rough=0.14, tip=0.3)

    return L.finish(name, [
        {"name": "hero", "pos": (3.35, 8.1, 2.80), "target": (0.0, 0.0, 2.20), "lens": 50, "samples": 40},
    ], ground_color=(0.15, 0.19, 0.25), sun_color=(1.0, 0.82, 0.68), sun_energy=2.9,
        sky=(0.2, 0.28, 0.44), exposure=0.42)


BUILDERS = {"Sentinel": build_sentinel, "Owl": build_owl, "Obelisk": build_obelisk, "Lantern": build_lantern}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(BUILDERS)
    for a in args:
        print("=== BUILD", a, flush=True)
        st = BUILDERS[a]()
        print("=== DONE", st["asset"], st["triangles"], st["vertices"], st["glb_bytes"], flush=True)
