"""Phase3_CandyBanner - Sweet District ceremonial banner.

Ornate double-sided rose/cream/mint cloth banner, ~2.5 m wide x ~3.35 m tall:
scalloped swallowtail with gold fringe and piped hems, appliqued cream shield,
embroidered lettering on both faces, a candy crest (swirl medallion, crossed
peppermint canes, gold star), and a turned brass hanging rod with rings and a
ribbon bow crown.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from candy_repair_lib import *

NAME = "Phase3_CandyBanner"
ROOT = B.reset(NAME, seed=8601)

M = palette("p3bn", {}, {
    "rose": (hx("dd648d"), 0.68, 0.0),
    "cream": (hx("fff0da"), 0.68, 0.0),
    "mint": (hx("7fdec5"), 0.66, 0.0),
    "cloth_rose": (hx("d95783"), 0.72, 0.0),
    "cloth_mint": (hx("79d6bd"), 0.70, 0.0),
    "cloth_cream": (hx("fff0da"), 0.72, 0.0),
    "gold": (hx("f2c75c"), 0.26, 0.86),
    "brass": (hx("d8a447"), 0.28, 0.90),
    "red": (hx("e0485a"), 0.30, 0.0, None, 0.0, 0.35),
    "pink": (hx("ff9fb8"), 0.34, 0.0, None, 0.0, 0.35),
    "lemon": (hx("ffe374"), 0.32, 0.0, None, 0.0, 0.35),
    "mintf": (hx("8fe3cf"), 0.34, 0.0, None, 0.0, 0.3),
    "white": (hx("fff7ec"), 0.40, 0.0),
    "ink": (hx("6a2e3e"), 0.5, 0.0),
})

TOP, SIDE_B, TIP_X, TIP_Z, NOTCH_Z = 3.04, 1.10, 0.84, 0.16, 0.96
CLOTH_HALF_T = 0.026


def quad_pt(p0, pm, p1, t):
    return Vector(p0) * (1 - t) ** 2 + Vector(pm) * 2 * (1 - t) * t + Vector(p1) * t * t


# ---------------------------------------------------------------------------
# Main double-faced cloth body with swallowtail cut
# ---------------------------------------------------------------------------
outline = [(-1.0, TOP), (1.0, TOP), (1.0, SIDE_B)]
for k in range(1, 9):
    p = quad_pt((1.0, SIDE_B), (1.0, 0.50), (TIP_X, TIP_Z), k / 8)
    outline.append((p.x, p.y))
for k in range(1, 13):
    t = k / 12
    outline.append((TIP_X * (1 - t), TIP_Z + (NOTCH_Z - TIP_Z) * t))
for k in range(1, 13):
    t = k / 12
    outline.append((-TIP_X * t, NOTCH_Z + (TIP_Z - NOTCH_Z) * t))
for k in range(1, 9):
    p = quad_pt((-TIP_X, TIP_Z), (-1.0, 0.50), (-1.0, SIDE_B), k / 8)
    outline.append((p.x, p.y))
B.extrude_poly("cloth_body", outline, CLOTH_HALF_T * 2, M["rose"], origin=(0, 0, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012)


def at_y(pts_xz, y):
    return [(x, y, z) for x, z in pts_xz]


for sy in (-1, 1):
    yy = sy * (CLOTH_HALF_T + 0.022)
    # gold piped hems: sides, outer curves, inner swallowtail edges, top
    B.tube(f"hem_side_{sy}", [(sy * 0.0, 0, 0)] if False else [(sy * 1.0, yy * 0.82, SIDE_B + 0.0), (sy * 1.0, yy * 0.82, 2.08), (sy * 1.0, yy * 0.82, TOP)], 0.042, 8, M["gold"], smooth=True)
    outer = [quad_pt((sy * 1.0, SIDE_B), (sy * 1.0, 0.50), (sy * TIP_X, TIP_Z), k / 12) for k in range(13)]
    B.tube(f"hem_outer_{sy}", [(p.x, yy * 0.82, p.y) for p in outer], 0.040, 8, M["gold"], smooth=True)
    inner = [Vector((sy * TIP_X * (1 - k / 16), 0, TIP_Z + (NOTCH_Z - TIP_Z) * k / 16)) for k in range(17)]
    B.tube(f"hem_inner_{sy}", [(p.x, yy * 0.82, p.z) for p in inner], 0.040, 8, M["gold"], smooth=True)
    B.tube(f"hem_top_{sy}", [(-1.0, yy * 0.82, TOP), (1.0, yy * 0.82, TOP)], 0.042, 8, M["gold"], smooth=True)

    # scalloped lobes along both inner swallowtail edges
    for side_sg in (-1, 1):
        tip = Vector((side_sg * TIP_X, TIP_Z))
        notch = Vector((0.0, NOTCH_Z))
        d = (notch - tip).normalized()
        L = (notch - tip).length
        n = Vector((d.y, -d.x)) if side_sg > 0 else Vector((-d.y, d.x))
        if n.x * side_sg < 0:
            n = -n
        lobes = 5
        r = L / (2 * lobes) * 1.10
        for li in range(lobes):
            c = tip + d * (L * (li + 0.5) / lobes)
            pts = [(c.x + n.x * r, c.y + n.y * r)]
            for k in range(1, 10):
                a = PI * k / 10
                off = -d * math.cos(a) * r + n * math.sin(a) * r
                pts.append((c.x + off.x, c.y + off.y))
            pts.append((c.x - n.x * r, c.y - n.y * r))
            B.extrude_poly(f"scallop_{sy}_{side_sg}_{li}", pts, 0.052, M["cloth_mint"], origin=(0, 0, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.008)
            arc = [(c.x + off.x, yy * 0.9, c.y + off.y) for off in [(-d * math.cos(PI * k / 10) * r + n * math.sin(PI * k / 10) * r) for k in range(11)]]
            B.tube(f"scallop_trim_{sy}_{side_sg}_{li}", arc, 0.034, 7, M["gold"], smooth=True)
            # gold tassel hanging from the lobe crest
            tip_p = c + n * r
            B.tube(f"tassel_{sy}_{side_sg}_{li}", [(tip_p.x, yy * 0.55, tip_p.y - 0.015), (tip_p.x + 0.01 * side_sg, yy * 0.55, tip_p.y - 0.085), (tip_p.x + 0.012 * side_sg, yy * 0.55, tip_p.y - 0.16)], [0.021, 0.023, 0.014], 6, M["gold"], smooth=True)
            B.sphere_uv(f"tassel_bead_{sy}_{side_sg}_{li}", (tip_p.x, yy * 0.55, tip_p.y - 0.19), (0.034, 0.034, 0.042), M["gold"], segments=8, rings=5)
        # fringe down the outer tail curve
        for k in range(0, 12):
            p = quad_pt((side_sg * 1.0, SIDE_B), (side_sg * 1.0, 0.50), (side_sg * TIP_X, TIP_Z), (k + 0.5) / 12)
            ln = 0.13 + 0.03 * math.sin(k * 1.7)
            B.tube(f"fringe_{sy}_{side_sg}_{k}", [(p.x - side_sg * 0.012, yy * 0.86, p.y), (p.x - side_sg * 0.03, yy * 0.84, p.y - ln * 0.55), (p.x - side_sg * 0.05, yy * 0.80, p.y - ln)], [0.018, 0.020, 0.011], 5, M["gold"], smooth=True)
            B.sphere_uv(f"fringe_bead_{sy}_{side_sg}_{k}", (p.x - side_sg * 0.052, yy * 0.80, p.y - ln - 0.025), (0.030, 0.030, 0.036), M["gold"], segments=7, rings=4)

    # appliqued cream shield
    shield = [(0.0, 0.98), (-0.22, 1.0), (-0.46, 1.06), (-0.62, 1.18), (-0.62, 2.52)]
    for k in range(1, 15):
        a = PI - PI * k / 15
        shield.append((math.cos(a) * 0.62, 2.52 + math.sin(a) * 0.34))
    shield += [(0.62, 2.52), (0.62, 1.18), (0.46, 1.06), (0.22, 1.0)]
    B.extrude_poly(f"shield_{sy}", shield, 0.036, M["cream"], origin=(0, yy, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018)
    B.tube(f"shield_piping_{sy}", [(x * 1.02, yy + sy * 0.03, zz) for x, zz in shield + [shield[0]]], 0.040, 7, M["gold"], smooth=True)
    # inner mint inlay line
    B.tube(f"shield_inlay_{sy}", [(x * 0.92, yy + sy * 0.034, 2.52 + (zz - 2.52) * 0.9) if zz > 2.52 else (x * 0.92, yy + sy * 0.034, zz + (0.08 if zz < 1.2 else 0.02)) for x, zz in shield + [shield[0]]], 0.022, 6, M["mint"], smooth=True)

    # gold pearls around the shield perimeter
    for k in range(18):
        a = PI * (k + 0.5) / 18
        if k < 13:
            xx, zz = math.cos(PI - PI * (k + 1) / 14) * 0.68, 2.52 + math.sin(PI - PI * (k + 1) / 14) * 0.39
        else:
            xx, zz = -0.66 + 0.0 * k, 1.20
        B.sphere_uv(f"shield_pearl_{sy}_{k}", (xx, yy + sy * 0.03, zz), (0.032, 0.032, 0.032), M["gold"], segments=8, rings=5)

    # wavy mint side ribbons with gold beads outside the shield
    for side_sg in (-1, 1):
        pts = [(side_sg * (0.81 + 0.035 * math.sin(k * 1.4 + side_sg)), yy + sy * 0.012, 2.82 - k * 1.62 / 16) for k in range(17)]
        B.tube(f"side_ribbon_{sy}_{side_sg}", pts, 0.042, 7, M["mint"], smooth=True)
        for k in (2, 6, 10, 14):
            px, py, pz = pts[k]
            B.sphere_uv(f"side_bead_{sy}_{side_sg}_{k}", (px, py + sy * 0.03, pz), (0.058, 0.045, 0.058), M["gold"], segments=10, rings=6)
        # small gold star in top corner
        star(f"corner_star_{sy}_{side_sg}", (side_sg * 0.82, yy + sy * 0.05, 2.90), 0.085, M["gold"], points=6, depth=0.035)
        # tail swirl medallion on each swallowtail
        tx, tz = side_sg * 0.63, 0.72
        B.lathe(f"tail_medal_{sy}_{side_sg}", [(0.0, 0.0), (0.17, 0.0), (0.19, 0.02), (0.19, 0.045), (0.17, 0.065), (0.0, 0.065)], 22, M["mint" if sy > 0 else "cream"], center=(tx, yy + sy * 0.015, tz), smooth=True) if False else None
        # discs facing Y: build with lathe then rotate using sphere-like flattened torus + swirl
        B.sphere_uv(f"tail_medal_disc_{sy}_{side_sg}", (tx, yy + sy * 0.025, tz), (0.185, 0.035, 0.185), M["cream"], segments=22, rings=10)
        B.ring_torus(f"tail_medal_ring_{sy}_{side_sg}", (tx, yy + sy * 0.055, tz), 0.185, 0.030, M["gold"], segments=24, sides=7, axis="Y")
        turns = 2.2
        sp = [(tx + math.cos(a * turns + 0.5) * 0.150 * (1 - a / (TAU + 0.01)), yy + sy * 0.070, tz + math.sin(a * turns + 0.5) * 0.150 * (1 - a / (TAU + 1e-3))) for a in [TAU * k / 36 for k in range(37)]]
        B.tube(f"tail_medal_swirl_{sy}_{side_sg}", sp, 0.023, 6, M["red" if side_sg > 0 else "pink"], smooth=True)
        # tiny gumdrop appliques along outer rose border
        for j, zz in enumerate((2.42, 1.96, 1.50)):
            mm = ["lemon", "pink", "mintf"][(j + (0 if side_sg > 0 else 1)) % 3]
            B.sphere_uv(f"border_drop_{sy}_{side_sg}_{j}", (side_sg * 0.83, yy + sy * 0.03, zz), (0.075, 0.045, 0.075), M[mm], segments=12, rings=7)
            B.sphere_uv(f"border_drop_gem_{sy}_{side_sg}_{j}", (side_sg * 0.83, yy + sy * 0.065, zz), (0.032, 0.025, 0.032), M["gold"], segments=8, rings=5)

# ---------------------------------------------------------------------------
# Crest: swirl medallion, crossed peppermint canes, gold stars & lettering
# ---------------------------------------------------------------------------
ZC = 1.98
for sy in (-1, 1):
    yy = sy * (CLOTH_HALF_T + 0.060)
    # mint medallion disc
    B.sphere_uv(f"crest_disc_{sy}", (0, yy, ZC), (0.38, 0.048, 0.38), M["cloth_mint"], segments=28, rings=12)
    B.ring_torus(f"crest_ring_{sy}", (0, yy + sy * 0.035, ZC), 0.385, 0.042, M["gold"], segments=30, sides=8, axis="Y")
    B.ring_torus(f"crest_ring_in_{sy}", (0, yy + sy * 0.048, ZC), 0.30, 0.018, M["white"], segments=26, sides=6, axis="Y")
    # big peppermint swirl
    B.sphere_uv(f"crest_swirl_disc_{sy}", (0, yy + sy * 0.025, ZC), (0.25, 0.035, 0.25), M["white"], segments=24, rings=11)
    pts = []
    for k in range(41):
        t = k / 40
        a = 0.4 + t * 2.6 * TAU
        rr = 0.225 * (1 - t * 0.93)
        pts.append((math.cos(a) * rr, yy + sy * 0.062, ZC + math.sin(a) * rr))
    B.tube(f"crest_swirl_{sy}", pts, [0.040 * (1 - 0.35 * k / 40) for k in range(41)], 7, M["red"], smooth=True)
    # crossed candy canes behind the medallion
    for sg in (-1, 1):
        cpts = []
        for k in range(15):
            t = k / 14
            xx = sg * (-0.62 + 1.24 * t)
            zz = ZC - 0.50 + 1.00 * t
            # hook curls at the top
            cpts.append((xx + 0.06 * sg * math.sin(PI * t), yy - sy * 0.030, zz))
        hx0, hz0 = cpts[-1][0], cpts[-1][2]
        for k in range(1, 7):
            a = PI * k / 6
            cpts.append((hx0 - sg * 0.0 + sg * 0.16 * (1 - math.cos(a)), yy - sy * 0.030, hz0 + 0.10 + 0.13 * math.sin(a)))
        # alternating striped segments
        for k in range(len(cpts) - 1):
            mat = M["red"] if k % 2 == 0 else M["white"]
            B.tube(f"cane_{sy}_{sg}_{k}", [cpts[k], cpts[k + 1]], 0.040 if k < 14 else 0.032, 8, mat, smooth=True)
        B.sphere_uv(f"cane_tip_{sy}_{sg}", cpts[0], (0.052, 0.052, 0.052), M["white"], segments=10, rings=6)
    # stars: crown star above crest and side sparkles
    star(f"crest_star_{sy}", (0, yy + sy * 0.04, ZC + 0.41), 0.12, M["gold"], points=6, depth=0.05)
    C.gumdrop(f"crest_star_bead_{sy}", (0, yy + sy * 0.06, ZC + 0.41), 0.045, M["red"] if sy > 0 else M["pink"])
    for sg in (-1, 1):
        star(f"crest_spark_{sy}_{sg}", (sg * 0.40, yy - sy * 0.01, ZC - 0.19), 0.085, M["lemon"], points=4, depth=0.035)
        B.sphere_uv(f"crest_gem_{sy}_{sg}", (sg * 0.31, yy + sy * 0.04, ZC + 0.29), (0.052, 0.045, 0.052), M["red"] if sy > 0 else M["pink"], segments=12, rings=7)


def back_letters(name, body, loc, size, mat, target=900):
    Mrot = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    obj = B.text_mesh(name, body, loc, tuple(Mrot.to_euler()), size, mat, font_path=C.FONT, extrude=0.022, bevel=0.0)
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


for sy in (-1, 1):
    yy = sy * (CLOTH_HALF_T + 0.078)
    if sy > 0:
        C.letters("title_front", "CANDY DISTRICT", (0.0, yy, 2.575), 0.150, M["ink"], extrude=0.022, target=1100)
        C.letters("motto_front", "SWEETS & CO.", (0.0, yy, 1.23), 0.150, M["ink"], extrude=0.022, target=800)
    else:
        back_letters("title_back", "CANDY DISTRICT", (0.0, yy, 2.575), 0.150, M["ink"], target=1100)
        back_letters("motto_back", "SWEETS & CO.", (0.0, yy, 1.23), 0.150, M["ink"], target=800)
    # small embroidered diamonds flanking the motto
    for sg in (-1, 1):
        star(f"motto_star_{sy}_{sg}", (sg * 0.43, yy - sy * 0.02, 1.235), 0.07, M["gold"], points=4, depth=0.03)

# ---------------------------------------------------------------------------
# Hanging rod, rings, bow crown and banner straps
# ---------------------------------------------------------------------------
ROD_Z = 3.135
B.tube("rod", [(-1.10, 0, ROD_Z), (1.10, 0, ROD_Z)], 0.056, 14, M["brass"], smooth=True)
for sg in (-1, 1):
    fin = B.lathe(f"finial_{sg}", [(0.0, 0.0), (0.075, 0.0), (0.075, 0.035), (0.045, 0.055), (0.095, 0.090), (0.105, 0.135), (0.070, 0.175), (0.045, 0.205), (0.060, 0.235), (0.030, 0.275), (0.0, 0.285)], 18, M["gold"], center=(0, 0, 0), smooth=True)
    R = Vector((0, 0, 1)).rotation_difference(Vector((sg, 0, 0))).to_matrix().to_4x4()
    fin.data.transform(Matrix.Translation((sg * 1.10, 0, ROD_Z)) @ R)
    fin.data.update()
    C.gumdrop(f"rod_collar_{sg}", (sg * 0.985, 0, ROD_Z + 0.045), 0.075, M["gold"], tall=1.2)
    # rod wall/pole hooks: little gold S-scrolls under each finial end
    hook = [(sg * 1.12, 0, ROD_Z - 0.03), (sg * 1.16, 0, ROD_Z - 0.14), (sg * 1.11, 0, ROD_Z - 0.24), (sg * 1.04, 0, ROD_Z - 0.28), (sg * 1.00, 0, ROD_Z - 0.22), (sg * 1.03, 0, ROD_Z - 0.16)]
    B.tube(f"rod_hook_{sg}", hook, [0.038, 0.036, 0.034, 0.032, 0.028, 0.024], 7, M["gold"], smooth=True)

# rings around the rod with cloth straps to the top hem
for i, rx in enumerate((-0.86, -0.40, 0.40, 0.86)):
    ring = B.ring_torus(f"rod_ring{i}", (0, 0, 0), 0.082, 0.028, M["gold"], segments=22, sides=8, axis="X")
    ring.data.transform(Matrix.Translation((rx, 0, ROD_Z)))
    ring.data.update()
    # fabric strap wrapping over the rod and down to the hem
    B.tube(f"cloth_strap{i}", [(rx - 0.045, 0, TOP + 0.005), (rx - 0.050, 0, ROD_Z - 0.06), (rx - 0.040, 0, ROD_Z + 0.055), (rx, 0, ROD_Z + 0.085), (rx + 0.040, 0, ROD_Z + 0.055), (rx + 0.050, 0, ROD_Z - 0.06), (rx + 0.045, 0, TOP + 0.005)], 0.026, 7, M["cloth_mint"], smooth=True)
    B.box(f"strap_tab{i}", (rx, 0, TOP - 0.035), (0.13, 0.070, 0.11), M["cloth_mint"], bevel=0.022, segments=2)
    C.gumdrop(f"strap_bead{i}", (rx, 0, TOP - 0.07), 0.035, M["gold"])

# ribbon-bow crown on top of the rod: two piped loops with a gold knot and mint tails
for sg in (-1, 1):
    B.ring_torus(f"crown_loop_{sg}", (sg * 0.19, 0.0, 3.47), 0.185, 0.072, M["rose"], segments=24, sides=9, axis="Y")
    B.ring_torus(f"crown_loop_trim_{sg}", (sg * 0.19, 0.0, 3.47), 0.185, 0.028, M["gold"], segments=24, sides=6, axis="Y")
    B.ring_torus(f"crown_loop_inner_{sg}", (sg * 0.19, 0.0, 3.47), 0.105, 0.040, M["cloth_cream"], segments=20, sides=7, axis="Y")
    tail_pts = [(sg * 0.05, 3.42), (sg * 0.17, 3.43), (sg * 0.30, 3.15), (sg * 0.22, 3.16), (sg * 0.16, 3.08), (sg * 0.03, 3.36)]
    if sg < 0:
        tail_pts = tail_pts[::-1]
    B.extrude_poly(f"crown_tail_{sg}", tail_pts, 0.085, M["cloth_mint"], origin=(0, 0, 0), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022)
    B.sphere_uv(f"crown_tail_bead_{sg}", (sg * 0.165, 0, 3.105), (0.045, 0.045, 0.045), M["gold"], segments=10, rings=6)
B.sphere_uv("crown_knot", (0.0, 0.0, 3.46), (0.095, 0.10, 0.115), M["gold"], segments=18, rings=10)
star("crown_star", (0.0, 0.0, 3.60), 0.095, M["gold"], points=6, depth=0.05)

# light final scale to land at ~2.48 m wide and ~3.35 m tall
scale_xy(0.90, 0.86)
for o in bpy.data.objects:
    if o.type == "MESH":
        zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
        break
allmin = min((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices)
for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.transform(Matrix.Translation((0, 0, -allmin + 0.06)))
views = [
    {"name": "hero", "pos": (2.4, 7.6, 2.25), "target": (0.0, 0.0, 1.76), "lens": 49},
    {"name": "back", "pos": (-2.2, -7.6, 2.25), "target": (0.0, 0.0, 1.76), "lens": 49},
]
stats, est = finalize(NAME, views, ground_color=(0.25, 0.29, 0.27), sun_color=(1.0, 0.87, 0.74),
                      sky=(0.49, 0.58, 0.74), sun_energy=3.2, exposure=0.10, ground_z=0.0, target_tris=14000)
print("FINAL", stats["triangles"], est["glb_bytes"], stats["bounds_blender_min"], stats["bounds_blender_max"])
