"""Build the hero treehouse for the hill.

Blender Z-up, front = -Y, units = metres. On glTF export the model becomes
Y-up with its front toward +Z, which is what the three.js world expects.
Measurements follow visual-direction/reference/treehouse/README.md.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from common import (  # noqa: E402
    add_box, add_box_between, add_cone_between, add_cyl, add_disc, add_ico,
    add_quad, add_ring_torus, add_tube, add_uv_sphere, export_glb,
    join_by_material, link_mesh, make_mat, print_stats, reset_scene, MODELS_DIR,
)
from treegen import build_tree  # noqa: E402

# ---------------------------------------------------------------------------
# Reference dimensions (metres)
# ---------------------------------------------------------------------------
DECK = 4.30
LX0, LX1 = -4.90, -0.45
RX0, RX1 = -0.45, 4.05
FY, BY = -4.85, 2.30
LEFT_EAVE, LEFT_RIDGE = 7.05, 8.45
RIGHT_EAVE, RIGHT_RIDGE = 7.45, 9.15

M = {}


def make_materials():
    M.update({
        "plaster": make_mat("Plaster", "#e6d6b8", rough=0.92),
        "plaster_dark": make_mat("PlasterDark", "#cdbb9b", rough=0.95),
        "timber": make_mat("Timber", "#4b3323", rough=0.9),
        "timber_light": make_mat("TimberLight", "#775238", rough=0.88),
        "roof": make_mat("RoofGreen", "#4f7a4a", rough=0.9),
        "roof_dark": make_mat("RoofDark", "#38593b", rough=0.92),
        "roof_moss": make_mat("RoofMoss", "#78924d", rough=0.95),
        "roof_light": make_mat("RoofLight", "#5f8a52", rough=0.9),
        "door": make_mat("DoorRed", "#a8342f", rough=0.75),
        "gold": make_mat("BrassGold", "#d6a445", rough=0.35, metallic=0.7),
        "glass_blue": make_mat("GlassBlue", "#5e88a7", rough=0.25, metallic=0.2),
        "glass_warm": make_mat("GlassWarm", "#ffd58a", rough=0.4,
                               emission="#ffb65a", emission_strength=2.5),
        "stone": make_mat("Stone", "#8d8a80", rough=0.95),
        "stone_dark": make_mat("StoneDark", "#66665f", rough=0.95),
        "rope": make_mat("Rope", "#b49a6a", rough=0.95),
        "flag_red": make_mat("FlagRed", "#c6453b", rough=0.9),
        "flag_gold": make_mat("FlagGold", "#e8b64b", rough=0.9),
        "flag_teal": make_mat("FlagTeal", "#4d8f8a", rough=0.9),
        "leaf": make_mat("IvyLeaf", "#456f33", rough=0.9),
        "flower": make_mat("Flower", "#f0a8b8", rough=0.8),
        "metal_dark": make_mat("MetalDark", "#2e2a27", rough=0.45, metallic=0.6),
        "lantern": make_mat("LanternGlow", "#ffd286", rough=0.35,
                            emission="#ffb347", emission_strength=3.2),
    })


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def extrude_profile(name, profile, y0, y1, mat):
    """Extrude an XZ polygon along Y (closed solid)."""
    n = len(profile)
    verts = [(x, y0, z) for x, z in profile] + [(x, y1, z) for x, z in profile]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return link_mesh(name, verts, faces, mat, smooth=False)


def gable_wall(name, x0, x1, eave, ridge, y0=FY, y1=BY, mat=None):
    apex = (x0 + x1) * 0.5
    prof = [(x0, DECK), (x1, DECK), (x1, eave), (apex, ridge), (x0, eave)]
    return extrude_profile(name, prof, y0, y1, mat or M["plaster"])


def roof_slab(name, apex_x, ridge_z, eave_x, eave_z, mat,
              y0=FY - 0.62, y1=BY + 0.55, overhang=0.58, thick=0.17):
    dx, dz = eave_x - apex_x, eave_z - ridge_z
    length = math.hypot(dx, dz)
    ux, uz = dx / length, dz / length
    ex, ez = eave_x + ux * overhang, eave_z + uz * overhang
    nx, nz = -uz, ux
    if nz < 0:
        nx, nz = -nx, -nz
    off = thick * 0.5
    p0 = (apex_x + nx * off, (y0 + y1) * 0.5, ridge_z + nz * off)
    p1 = (ex + nx * off, (y0 + y1) * 0.5, ez + nz * off)
    return add_box_between(name, p0, p1, thick, y1 - y0, mat, up=(0, 1, 0))


def roof_plane_point(apex_x, ridge_z, eave_x, eave_z, t, overhang=0.58, thick=0.17):
    """Point (x,z) on the TOP of a roof slab; t=0 at ridge, 1 at eave outer edge."""
    dx, dz = eave_x - apex_x, eave_z - ridge_z
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    L2 = L + overhang
    nx, nz = -uz, ux
    if nz < 0:
        nx, nz = -nx, -nz
    # The slab top is one full thickness above the unshifted line.
    return (apex_x + ux * L2 * t + nx * thick,
            ridge_z + uz * L2 * t + nz * thick)


def roof_patches(seed, apex_x, ridge_z, eave_x, eave_z, side_name):
    rng = random.Random(seed)
    mats = [M["roof_dark"], M["roof_light"], M["roof_moss"], M["roof_light"]]
    for i in range(10):
        t0 = rng.uniform(0.08, 0.78)
        t1 = min(0.98, t0 + rng.uniform(0.10, 0.24))
        yc = rng.uniform(FY - 0.35, BY + 0.25)
        wy = rng.uniform(0.38, 0.75)
        x0, z0 = roof_plane_point(apex_x, ridge_z, eave_x, eave_z, t0)
        x1, z1 = roof_plane_point(apex_x, ridge_z, eave_x, eave_z, t1)
        # Slightly above the roof plane.
        off = 0.025
        add_box_between(f"Patch{side_name}{i}", (x0, yc, z0 + off), (x1, yc, z1 + off),
                        0.035, wy, mats[i % len(mats)], up=(0, 1, 0))


def window_rect(name, cx, cz, w, h, *, y=FY - 0.035, glass=None, frame=None):
    glass = glass or M["glass_warm"]
    frame = frame or M["timber"]
    add_box(name + "_glass", (cx, y, cz), (w, h, 0.055), glass)
    f, t = 0.085, 0.11
    fy = y - 0.03
    add_box(name + "_top", (cx, fy, cz + h * 0.5 + f * 0.5), (w + 2 * f, t, f), frame)
    add_box(name + "_bottom", (cx, fy, cz - h * 0.5 - f * 0.5), (w + 2 * f, t, f), frame)
    add_box(name + "_left", (cx - w * 0.5 - f * 0.5, fy, cz), (f, t, h), frame)
    add_box(name + "_right", (cx + w * 0.5 + f * 0.5, fy, cz), (f, t, h), frame)
    add_box(name + "_mv", (cx, fy, cz), (0.045, t, h), frame)
    add_box(name + "_mh", (cx, fy, cz), (w, t, 0.045), frame)


def arch_profile(cx, bottom, halfw, spring_z, n=10):
    pts = [(cx - halfw, bottom), (cx + halfw, bottom), (cx + halfw, spring_z)]
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((cx + halfw * math.cos(a), spring_z + halfw * math.sin(a)))
    pts.append((cx - halfw, spring_z))
    return pts


def railing_line(name, p0, p1, top_z, mat=None, spacing=1.05, post_size=0.085,
                 add_lower=True, bottom_z=DECK):
    """Simple timber rail between two XY points at top_z."""
    mat = mat or M["timber"]
    x0, y0 = p0
    x1, y1 = p1
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(length / spacing))
    for i in range(n + 1):
        t = i / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        add_box(f"{name}_post{i}", (x, y, (top_z + bottom_z) * 0.5),
                (post_size, post_size, top_z - bottom_z), mat)
    add_box_between(name + "_top", (x0, y0, top_z), (x1, y1, top_z),
                    0.11, 0.11, mat)
    if add_lower:
        add_box_between(name + "_low", (x0, y0, bottom_z + 0.32), (x1, y1, bottom_z + 0.32),
                        0.07, 0.07, mat)


def stair_flight(name, x0, x1, y, z0, z1, steps, width=1.02, mat=None):
    """A straight run of steps along X; top of last step is z1."""
    mat = mat or M["timber_light"]
    run = x1 - x0
    for i in range(steps):
        t0, t1 = i / steps, (i + 1) / steps
        ztop = z0 + (z1 - z0) * t1
        cx = x0 + run * (t0 + t1) * 0.5
        add_box(f"{name}_step{i}", (cx, y, ztop - 0.055),
                (abs(run) / steps + 0.035, width, 0.11), mat)
        # a darker thin riser line for readability
    # sloped stringers along the two outer edges
    for side in (-1, 1):
        yy = y + side * (width * 0.5 + 0.035)
        add_box_between(f"{name}_string{side}", (x0, yy, z0 - 0.10), (x1, yy, z1 - 0.10),
                        0.10, 0.18, M["timber"])
    # outer handrail on the front side
    yy = y - width * 0.5 - 0.08
    add_box_between(name + "_handrail", (x0, yy, z0 + 0.92), (x1, yy, z1 + 0.92),
                    0.08, 0.08, M["timber"])
    for i in (0, steps // 2, steps):
        t = i / steps
        cx = x0 + run * t
        cz = z0 + (z1 - z0) * t
        add_cyl(f"{name}_railpost{i}", (cx, yy, cz), (cx, yy, cz + 0.92), 0.035,
                M["timber"], sides=6)


def stair_landing(name, cx, cy, ztop, sx=1.25, sy=1.4):
    add_box(name + "_deck", (cx, cy, ztop - 0.07), (sx, sy, 0.14), M["timber_light"])
    # small support bracket
    add_box(name + "_brace", (cx, cy, ztop - 0.32), (sx * 0.65, sy * 0.45, 0.35),
            M["timber"])


def add_lantern(name, x, y, z):
    add_cyl(name + "_cord", (x, y, z + 0.42), (x, y, z + 0.12), 0.012, M["rope"], sides=5)
    add_uv_sphere(name + "_glass", (x, y, z), (0.105, 0.105, 0.145), M["lantern"], segments=10, rings=6)
    add_cyl(name + "_cap", (x, y, z + 0.14), (x, y, z + 0.20), 0.055, M["metal_dark"], sides=6)
    add_cyl(name + "_base", (x, y, z - 0.20), (x, y, z - 0.14), 0.06, M["metal_dark"], sides=6)


def flower_box(name, cx, cy, cz, width=1.15):
    add_box(name + "_box", (cx, cy, cz), (width, 0.28, 0.22), M["timber"])
    rng = random.Random(int(abs(cx * 1000)) + 3)
    for i in range(7):
        fx = cx + (i - 3) * (width / 7.0)
        add_ico(f"{name}_leaf{i}", (fx, cy - 0.03, cz + 0.17 + rng.uniform(0, 0.07)),
                (0.15, 0.12, 0.12), M["leaf"], subdiv=1)
        add_uv_sphere(f"{name}_flw{i}", (fx + rng.uniform(-0.03, 0.03), cy - 0.12, cz + 0.27),
                      (0.055, 0.04, 0.055), M["flower"] if i % 2 else M["gold"],
                      segments=8, rings=4)


def bunting(name, p0, p1, sag=0.45, count=13):
    """Colour flags on a sagging string (points are 3D)."""
    p0, p1 = Vector(p0), Vector(p1)
    prev = p0
    for i in range(1, 25):
        t = i / 24
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t)
        add_cyl(f"{name}_cord{i}", prev, p, 0.012, M["rope"], sides=5)
        prev = p
    cols = [M["flag_red"], M["flag_gold"], M["flag_teal"]]
    for i in range(count):
        t = (i + 0.5) / count
        p = p0.lerp(p1, t)
        p.z -= sag * 4 * t * (1 - t)
        d = Vector((0.11, 0, 0.30))
        verts = [tuple(p + Vector((-0.12, 0, 0))), tuple(p + Vector((0.12, 0, 0))), tuple(p - d)]
        link_mesh(f"{name}_flag{i}", verts, [(0, 1, 2)], cols[i % 3], smooth=False)


# ---------------------------------------------------------------------------
# main build
# ---------------------------------------------------------------------------
def main():
    reset_scene()
    make_materials()

    # Giant crooked trunk + high crown. Branches start above the roof line; the
    # big lookout bough is added separately below.
    build_tree(height=14.6, base_r=2.18, seed=11, canopy=42, leaves=True,
               roots=7, branches=6, branch_t_start=0.66, branch_t_span=0.27)

    # ---- main house bodies
    gable_wall("LeftGable", LX0, LX1, LEFT_EAVE, LEFT_RIDGE, mat=M["plaster"])
    gable_wall("RightGable", RX0, RX1, RIGHT_EAVE, RIGHT_RIDGE, mat=M["plaster"])
    # stone foundation course under the deck-level walls
    add_box("Foundation", ((LX0 + RX1) * 0.5, (FY + BY) * 0.5, DECK - 0.10),
            (RX1 - LX0 + 0.12, BY - FY + 0.12, 0.25), M["stone_dark"])
    # small lower right wing
    wing_x0, wing_x1 = RX1, RX1 + 1.22
    wing_eave, wing_ridge = 6.20, 6.92
    extrude_profile("RightWing", [(wing_x0, DECK), (wing_x1, DECK), (wing_x1, wing_eave),
                                   ((wing_x0 + wing_x1) * 0.5, wing_ridge), (wing_x0, wing_eave)],
                    FY + 0.85, BY - 0.45, M["plaster_dark"])
    roof_slab("WingRoofL", (wing_x0 + wing_x1) * 0.5, wing_ridge, wing_x0, wing_eave,
              M["roof_dark"], FY + 0.2, BY - 0.15, overhang=0.28, thick=0.13)
    roof_slab("WingRoofR", (wing_x0 + wing_x1) * 0.5, wing_ridge, wing_x1, wing_eave,
              M["roof_dark"], FY + 0.2, BY - 0.15, overhang=0.28, thick=0.13)
    window_rect("WingWindow", (wing_x0 + wing_x1) * 0.5, 5.22, 0.55, 0.78,
                y=FY + 0.81)

    # ---- roofs
    roof_slab("LeftRoofL", (LX0 + LX1) * 0.5, LEFT_RIDGE, LX0, LEFT_EAVE, M["roof"])
    roof_slab("LeftRoofR", (LX0 + LX1) * 0.5, LEFT_RIDGE, LX1, LEFT_EAVE, M["roof"])
    roof_slab("RightRoofL", (RX0 + RX1) * 0.5, RIGHT_RIDGE, RX0, RIGHT_EAVE, M["roof"])
    roof_slab("RightRoofR", (RX0 + RX1) * 0.5, RIGHT_RIDGE, RX1, RIGHT_EAVE, M["roof"])
    roof_patches(41, (LX0 + LX1) * 0.5, LEFT_RIDGE, LX0, LEFT_EAVE, "L")
    roof_patches(42, (LX0 + LX1) * 0.5, LEFT_RIDGE, LX1, LEFT_EAVE, "LR")
    roof_patches(43, (RX0 + RX1) * 0.5, RIGHT_RIDGE, RX0, RIGHT_EAVE, "R")
    roof_patches(44, (RX0 + RX1) * 0.5, RIGHT_RIDGE, RX1, RIGHT_EAVE, "RR")
    # ridge caps and eave fascia
    for nm, ax, rz, xa, xb, ea, eb in [
        ("L", (LX0 + LX1) * 0.5, LEFT_RIDGE, LX0, LX1, LEFT_EAVE, LEFT_EAVE),
        ("R", (RX0 + RX1) * 0.5, RIGHT_RIDGE, RX0, RX1, RIGHT_EAVE, RIGHT_EAVE),
    ]:
        add_cyl(f"Ridge{nm}", (ax, FY - 0.55, rz + 0.14), (ax, BY + 0.50, rz + 0.14),
                0.105, M["roof_dark"], sides=8)
        for side, ex, ez in (("A", xa, ea), ("B", xb, eb)):
            add_box(f"Fascia{nm}{side}", (ex, (FY + BY) * 0.5 - 0.03, ez - 0.06),
                    (0.20, BY - FY + 1.15, 0.19), M["timber"])

    # ---- timber frame
    for nm, x0, x1, eave in (("L", LX0, LX1, LEFT_EAVE), ("R", RX0, RX1, RIGHT_EAVE)):
        # corner posts and top/bottom plates
        for x in (x0 + 0.10, x1 - 0.10):
            add_box(f"Post{nm}{x:.2f}", (x, FY - 0.07, (DECK + eave) * 0.5),
                    (0.18, 0.16, eave - DECK), M["timber"])
        add_box(f"PlateBottom{nm}", ((x0 + x1) * 0.5, FY - 0.07, DECK + 0.12),
                (x1 - x0, 0.17, 0.18), M["timber"])
        add_box(f"PlateTop{nm}", ((x0 + x1) * 0.5, FY - 0.07, eave - 0.10),
                (x1 - x0, 0.17, 0.18), M["timber"])
        add_box(f"MidRail{nm}", ((x0 + x1) * 0.5, FY - 0.07, 6.72),
                (x1 - x0, 0.12, 0.14), M["timber_light"])
        apex = (x0 + x1) * 0.5
        ridge = LEFT_RIDGE if nm == "L" else RIGHT_RIDGE
        # diagonal gable braces, kept near the edges
        add_box_between(f"Brace{nm}L", (x0 + 0.38, FY - 0.08, eave - 0.20),
                        (apex - 0.42, FY - 0.08, ridge - 0.42), 0.14, 0.11, M["timber"], up=(0, 1, 0))
        add_box_between(f"Brace{nm}R", (x1 - 0.38, FY - 0.08, eave - 0.20),
                        (apex + 0.42, FY - 0.08, ridge - 0.42), 0.14, 0.11, M["timber"], up=(0, 1, 0))
    # a couple of vertical studs that do not cross openings
    for x in (-2.50, 0.30, 3.25):
        add_box(f"Stud{x:.2f}", (x, FY - 0.07, 5.55), (0.12, 0.12, 2.35), M["timber"])

    # ---- windows and door
    window_rect("LeftWindowA", -1.15, 5.95, 0.88, 1.12)
    window_rect("LeftWindowB", -1.15, 7.05, 0.46, 0.42)
    # right gable: red arched door, round window
    door_cx, door_hw, spring = 2.45, 0.56, 5.78
    extrude_profile("DoorFrame", arch_profile(door_cx, DECK, door_hw + 0.13, spring),
                    FY - 0.045, FY - 0.005, M["timber"])
    extrude_profile("DoorLeaf", arch_profile(door_cx, DECK + 0.04, door_hw, spring),
                    FY - 0.10, FY - 0.045, M["door"])
    # door planks and brass knob
    for k in (-0.27, 0.0, 0.27):
        add_box(f"DoorPlank{k}", (door_cx + k, FY - 0.108, 5.03),
                (0.025, 0.025, 1.40), M["timber"])
    add_uv_sphere("DoorKnob", (door_cx + 0.33, FY - 0.15, 5.10),
                  (0.065, 0.045, 0.065), M["gold"], segments=10, rings=6)
    # round gable window
    rcx, rcz, rr = 1.55, 8.20, 0.40
    add_disc("RoundWindowGlass", (rcx, FY - 0.065, rcz), rr, M["glass_warm"],
             normal_axis="y", thickness=0.06, segments=28)
    add_ring_torus("RoundWindowFrame", (rcx, FY - 0.08, rcz), rr + 0.04, 0.085,
                   M["timber"], rot=(math.pi / 2, 0, 0), segments=24, minor_segments=6)
    add_box("RoundWindowV", (rcx, FY - 0.10, rcz), (0.06, 0.07, rr * 2), M["timber"])
    add_box("RoundWindowH", (rcx, FY - 0.10, rcz), (rr * 2, 0.07, 0.06), M["timber"])
    window_rect("RightWindowLow", 0.52, 5.95, 0.66, 1.0)

    # ---- bay window on the left front
    bx0, bx1, bz0, bz1 = -4.36, -3.06, 5.05, 6.95
    by = FY - 0.66
    add_box("BayBody", ((bx0 + bx1) * 0.5, (FY + by) * 0.5, (bz0 + bz1) * 0.5),
            (bx1 - bx0, FY - by, bz1 - bz0), M["plaster"])
    # blue panes on the three exposed faces (front + angled-ish side panes)
    add_box("BayGlassFront", ((bx0 + bx1) * 0.5, by - 0.015, 6.02),
            (0.82, 0.045, 1.32), M["glass_blue"])
    add_box("BayGlassL", (bx0 - 0.015, (FY + by) * 0.5, 6.02),
            (0.045, 0.42, 1.32), M["glass_blue"])
    add_box("BayGlassR", (bx1 + 0.015, (FY + by) * 0.5, 6.02),
            (0.045, 0.42, 1.32), M["glass_blue"])
    # mullions
    for k in (-0.28, 0.0, 0.28):
        add_box(f"BayMullion{k}", ((bx0 + bx1) * 0.5 + k, by - 0.045, 6.02),
                (0.055, 0.055, 1.40), M["timber"])
    add_box("BayMullionH", ((bx0 + bx1) * 0.5, by - 0.045, 6.02), (0.88, 0.055, 0.055), M["timber"])
    # bay pent roof
    add_box("BayRoof", ((bx0 + bx1) * 0.5, (FY + by) * 0.5 - 0.04, bz1 + 0.13),
            (bx1 - bx0 + 0.34, FY - by + 0.42, 0.14), M["roof_dark"])
    add_box("BayRoofLip", ((bx0 + bx1) * 0.5, by - 0.17, bz1 + 0.07),
            (bx1 - bx0 + 0.34, 0.12, 0.16), M["timber"])
    flower_box("BayFlowers", (bx0 + bx1) * 0.5, by - 0.16, bz0 - 0.02, width=1.1)

    # ---- small roof dormer above the bay (left gable slope)
    d_cx, d_y0, d_y1 = -3.55, -4.55, -2.85
    d_eave, d_ridge = 8.20, 9.02
    extrude_profile("DormerBody", [(d_cx - 0.62, 8.02), (d_cx + 0.62, 8.02),
                                    (d_cx + 0.62, d_eave), (d_cx, d_ridge), (d_cx - 0.62, d_eave)],
                    d_y0, d_y1, M["plaster"])
    for sign, ex in ((-1, d_cx - 0.62), (1, d_cx + 0.62)):
        roof_slab(f"DormerRoof{sign}", d_cx, d_ridge, ex, d_eave, M["roof_dark"],
                  d_y0 - 0.18, d_y1 + 0.18, overhang=0.26, thick=0.11)
    window_rect("DormerWindow", d_cx, 8.38, 0.36, 0.40, y=d_y0 - 0.035)

    # ---- stone chimney
    add_box("Chimney", (-1.15, 1.05, 8.95), (0.82, 0.82, 3.0), M["stone"])
    add_box("ChimneyBand1", (-1.15, 1.05, 8.10), (0.90, 0.90, 0.18), M["stone_dark"])
    add_box("ChimneyBand2", (-1.15, 1.05, 9.60), (0.88, 0.88, 0.15), M["stone_dark"])
    add_box("ChimneyCap", (-1.15, 1.05, 10.53), (1.06, 1.06, 0.20), M["stone_dark"])
    add_box("ChimneyPot", (-1.15, 1.05, 10.74), (0.48, 0.48, 0.22), M["stone"])

    # ---- deck / balcony
    deck_x0, deck_x1, deck_y0, deck_y1 = -5.32, 5.02, -6.66, -4.38
    add_box("Deck", ((deck_x0 + deck_x1) * 0.5, (deck_y0 + deck_y1) * 0.5, DECK - 0.11),
            (deck_x1 - deck_x0, deck_y1 - deck_y0, 0.22), M["timber"])
    # a lighter top strip so the walking surface reads
    add_box("DeckTop", ((deck_x0 + deck_x1) * 0.5, (deck_y0 + deck_y1) * 0.5, DECK - 0.025),
            (deck_x1 - deck_x0 - 0.10, deck_y1 - deck_y0 - 0.10, 0.05), M["timber_light"])
    # brackets from the house wall to the deck edge
    for x in (-4.7, -2.9, -0.7, 1.3, 3.4, 4.75):
        add_box_between(f"DeckBracket{x}", (x, FY - 0.02, DECK - 1.55),
                        (x, deck_y0 + 0.24, DECK - 0.22), 0.15, 0.15, M["timber"], up=(1, 0, 0))
    # leave a gap in the front rail where the top stair lands
    railing_line("DeckRailFrontA", (deck_x0 + 0.04, deck_y0 + 0.06),
                 (-0.55, deck_y0 + 0.06), DECK + 1.03)
    railing_line("DeckRailFrontB", (1.22, deck_y0 + 0.06),
                 (deck_x1 - 0.05, deck_y0 + 0.06), DECK + 1.03)
    railing_line("DeckRailLeft", (deck_x0 + 0.04, deck_y0 + 0.06),
                 (deck_x0 + 0.04, deck_y1 - 0.04), DECK + 1.03)
    railing_line("DeckRailRight", (deck_x1 - 0.05, deck_y0 + 0.30),
                 (deck_x1 - 0.05, deck_y1 - 0.04), DECK + 1.03)
    # hanging lanterns under the eave / balcony
    for i, x in enumerate((-3.9, -1.4, 1.2, 3.5)):
        add_lantern(f"DeckLantern{i}", x, deck_y0 - 0.06, DECK + 1.24)

    # ---- switchback stair (three flights, two landings) in front of the deck
    sy = -7.30
    stair_flight("StairA", 4.92, 1.42, sy, 0.00, 1.43, 11)
    stair_landing("Landing1", 0.78, sy, 1.43, sx=1.28, sy=1.42)
    stair_flight("StairB", 0.14, -3.86, sy, 1.43, 2.87, 11)
    stair_landing("Landing2", -4.50, sy, 2.87, sx=1.28, sy=1.42)
    stair_flight("StairC", -3.86, 0.38, sy, 2.87, DECK, 11)
    # top landing joins StairC to the deck front edge
    add_box("StairTopLanding", (0.34, (sy + deck_y0) * 0.5, DECK - 0.06),
            (1.36, abs(sy - deck_y0) + 0.22, 0.12), M["timber_light"])
    # newel posts at landings
    for nm, x, z in (("A", 1.40, 1.43), ("B", 0.10, 1.43), ("C", -3.88, 2.87), ("D", -4.50, 2.87)):
        add_box(f"Newel{nm}", (x, sy - 0.67, z + 0.55), (0.11, 0.11, 1.10), M["timber"])

    # ---- big right bough carrying the lookout
    bark = bpy.data.materials["Bark"]
    bough_pts = [(1.0, 0.30, 5.25), (3.3, 0.10, 4.85), (5.8, -0.45, 4.35),
                 (8.2, -1.15, 4.20), (9.8, -1.80, 4.50), (11.9, -2.30, 5.05)]
    add_tube("LookoutBough", bough_pts, [1.20, 1.02, 0.80, 0.56, 0.36, 0.07],
             bark, sides=10, wobble=0.06, twist=0.15, seed=19)
    # a small side twig from the bough
    add_tube("LookoutTwig", [(7.4, -0.95, 4.32), (8.6, -0.5, 5.4), (9.6, -0.3, 6.0)],
             [0.26, 0.15, 0.035], bark, sides=6, wobble=0.05, seed=23)
    # a couple of leaves on the bough twig
    for i, p in enumerate([(9.5, -0.3, 6.1), (8.9, -0.45, 5.7), (10.1, -0.25, 6.35)]):
        add_ico(f"BoughLeaf{i}", p, (0.55, 0.48, 0.36), bpy.data.materials["LeafMid"], subdiv=1)

    # ---- rope bridge from the deck's front-right corner to the lookout
    b0 = Vector((deck_x1 - 0.15, deck_y0 + 0.04, DECK + 0.02))
    b1 = Vector((8.22, -1.86, 4.83))
    d = b1 - b0
    flat = Vector((d.x, d.y, 0))
    yaw = math.atan2(d.y, d.x)
    side = Vector((-flat.y, flat.x, 0)).normalized()
    nplanks = 20
    for i in range(nplanks):
        t = (i + 0.5) / nplanks
        p = b0.lerp(b1, t)
        p.z -= 0.34 * 4 * t * (1 - t)
        add_box(f"BridgePlank{i}", p, (flat.length / nplanks * 0.86, 1.12, 0.065),
                M["timber_light"] if i % 3 else M["timber"], rot=(0, 0, yaw))
    # rope rails on both sides
    for s in (-1, 1):
        prev = None
        for i in range(9):
            t = i / 8
            p = b0.lerp(b1, t)
            p.z -= 0.34 * 4 * t * (1 - t)
            p += side * (s * 0.62)
            p.z += 0.93
            if prev is not None:
                add_cyl(f"BridgeRail{s}_{i}", prev, p, 0.034, M["rope"], sides=6)
            prev = p.copy()
            if i % 2 == 0:
                top = p.copy()
                bottom = Vector((p.x, p.y, p.z - 0.93))
                add_cyl(f"BridgeTie{s}_{i}", bottom, top, 0.022, M["rope"], sides=5)
    # little rag flags along the far rail
    for i in range(8):
        t = (i + 0.8) / 8.8
        p = b0.lerp(b1, t)
        p.z -= 0.34 * 4 * t * (1 - t)
        p += side * 0.62
        p.z += 0.80
        add_box(f"BridgeRag{i}", p + Vector((0, 0, -0.16)),
                (0.11, 0.035, 0.32), [M["flag_red"], M["flag_gold"], M["flag_teal"]][i % 3],
                rot=(0, 0, yaw + 0.15 * math.sin(i)))

    # ---- lookout platform + open timber hut
    lx, ly, lz = 9.70, -1.80, 4.86
    add_box("LookoutDeck", (lx, ly, lz - 0.10), (3.20, 2.80, 0.20), M["timber_light"])
    # joists/braces down to the bough
    for x in (lx - 1.15, lx + 1.15):
        for y in (ly - 0.95, ly + 0.95):
            add_box_between(f"LookoutBrace{x}{y}", (x, y, lz - 0.15),
                            (x * 0.86, y * 0.6, 4.25), 0.12, 0.12, M["timber"])
    # corner posts
    px0, px1 = lx - 1.38, lx + 1.38
    py0, py1 = ly - 1.18, ly + 1.18
    for x in (px0, px1):
        for y in (py0, py1):
            add_box(f"LookoutPost{x:.1f}{y:.1f}", (x, y, (lz + 7.65) * 0.5),
                    (0.16, 0.16, 7.65 - lz), M["timber"])
    # low rails around the hut, leaving the bridge entry on its west side open
    for nm, p0, p1 in [
        ("LookoutRailN", (px0, py0), (px1, py0)),
        ("LookoutRailS", (px0, py1), (px1, py1)),
        ("LookoutRailE", (px1, py0), (px1, py1)),
        ("LookoutRailW1", (px0, py0), (px0, py0 + 0.38)),
        ("LookoutRailW2", (px0, py1 - 0.38), (px0, py1)),
    ]:
        railing_line(nm, p0, p1, lz + 0.92, spacing=0.95, post_size=0.075,
                     bottom_z=lz)
    # lookout gable roof (ridge along Y, front faces -Y)
    lh_eave, lh_ridge = 7.68, 8.62
    extrude_profile("LookoutGable", [(px0 - 0.15, 7.55), (px1 + 0.15, 7.55),
                                      (px1 + 0.15, lh_eave), (lx, lh_ridge), (px0 - 0.15, lh_eave)],
                    py0 - 0.14, py1 + 0.14, M["timber"])
    # open the front gable by putting the wall material mostly hidden: add slats only
    # (the full gable is only the upper triangle, so it reads as a timber pediment)
    for sign, ex in ((-1, px0 - 0.15), (1, px1 + 0.15)):
        roof_slab(f"LookoutRoof{sign}", lx, lh_ridge, ex, lh_eave, M["roof"],
                  py0 - 0.40, py1 + 0.38, overhang=0.32, thick=0.13)
    add_cyl("LookoutRidge", (lx, py0 - 0.35, lh_ridge + 0.11), (lx, py1 + 0.35, lh_ridge + 0.11),
            0.075, M["roof_dark"], sides=8)
    # little warm lantern inside the lookout
    add_lantern("LookoutLantern", lx, ly - 0.25, 6.95)

    # ---- bunting strings across the facade and from the lookout
    bunting("BuntingFront", (LX0 - 0.15, FY - 0.42, LEFT_RIDGE - 0.08),
            (RX1 + 0.20, FY - 0.42, RIGHT_EAVE + 0.15), sag=0.35, count=15)
    bunting("BuntingBridge", (px0, py0 - 0.1, 7.25), (deck_x1, deck_y0, DECK + 1.55),
            sag=0.35, count=10)

    # ---- ivy strands on the left wall
    rng = random.Random(77)
    for i in range(10):
        x = rng.uniform(LX0 + 0.25, LX0 + 1.0)
        z0 = rng.uniform(6.2, 7.0)
        add_tube(f"IvyStem{i}", [(x, FY - 0.12, z0), (x + rng.uniform(-0.12, 0.12), FY - 0.14, z0 - 0.6),
                                  (x + rng.uniform(-0.2, 0.2), FY - 0.14, z0 - 1.15)],
                 [0.018, 0.015, 0.009], bpy.data.materials["IvyLeaf"], sides=4)
        for k in range(5):
            z = z0 - 0.15 - k * 0.2
            add_ico(f"IvyLeaf{i}_{k}", (x + rng.uniform(-0.18, 0.18), FY - 0.16, z),
                    (0.11, 0.055, 0.13), bpy.data.materials["IvyLeaf"], subdiv=1,
                    rot=(0.2, rng.random() * 3, 0.3))

    # ---- canopy leaves around the lookout bough (use existing tree leaf mats)
    for i, p in enumerate([(8.4, -0.6, 6.4), (10.9, -2.0, 6.6), (11.3, -2.4, 5.6),
                           (7.6, -0.7, 5.9), (12.2, -2.5, 5.4)]):
        add_ico(f"CrownLeaf{i}", p, (0.62, 0.55, 0.40),
                bpy.data.materials[("LeafMid", "LeafDark", "LeafLight")[i % 3]], subdiv=1)

    join_by_material("Treehouse")
    s = print_stats("treehouse")
    out = MODELS_DIR / "treehouse.glb"
    export_glb(out)
    print("WROTE", out, out.stat().st_size)


if __name__ == "__main__":
    main()
