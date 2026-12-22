"""Phase3_SwampDock - weathered timber jetty + moored punt for the Grass marsh pool.

Run: blender.exe -b -P atlas/benchmark/phase3/scripts/grass_repair_swamp_dock.py
Deck top ~0.47 m above origin, origin at ground centre, length along local X.
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grass_repair_common import *   # noqa: F401,F403

NAME = "Phase3_SwampDock"
begin(NAME, 3201)
rng = random.Random(3201)

planks = swamp_pbr("bench_swampdock_planks", "opt_planks", rough=0.80, normal_strength=0.95, uv_tile=1.55)
oak = swamp_pbr("bench_swampdock_oak", "opt_oak", rough=0.84, normal_strength=0.9, uv_tile=1.35)
bark = swamp_pbr("bench_swampdock_piling", "opt_bark", rough=0.86, normal_strength=0.9, uv_tile=0.9)
rope = swamp_pbr("bench_swampdock_rope", "opt_rope", rough=0.86, normal_strength=0.9, uv_tile=0.22)
moss = swamp_pbr("bench_swampdock_moss", "opt_moss", rough=0.9, normal_strength=0.8, uv_tile=0.55)
iron = B.flat("bench_swampdock_forged_iron", (0.060, 0.066, 0.070), rough=0.46, metal=0.75)
brass = B.flat("bench_swampdock_brass", (0.62, 0.42, 0.14), rough=0.32, metal=0.82)
glass_warm = B.flat("bench_swampdock_lantern_glow", (1.0, 0.70, 0.32), rough=0.15, emit_color=(1.0, 0.48, 0.14), emit_strength=7.0)
reed_green = B.flat("bench_swampdock_reed_green", (0.22, 0.38, 0.11), rough=0.8, double_sided=True)
reed_light = B.flat("bench_swampdock_reed_light", (0.42, 0.52, 0.18), rough=0.8, double_sided=True)
reed_brown = B.flat("bench_swampdock_cattail_head", (0.24, 0.135, 0.065), rough=0.9)
reed_stem = B.flat("bench_swampdock_reed_stem", (0.30, 0.36, 0.14), rough=0.86)

DECK_Z, LEN, WID = 0.47, 6.20, 1.86

# ===========================================================================
# 1. SUBSTRUCTURE: stringers, cross joists, curbs
# ===========================================================================
B.set_collection("01_Substructure")
for i, yy in enumerate((-0.68, 0.0, 0.68)):
    B.box(f"stringer_{i}", (0, yy, 0.300), (LEN - 0.06, 0.135, 0.20), oak, bevel=0.022, segments=2)
for k in range(9):
    xx = -2.84 + k * 0.71
    B.box(f"cross_joist_{k}", (xx, rng.uniform(-0.02, 0.02), 0.385), (0.115, 1.80, 0.115), oak, rot=(0, 0, rng.uniform(-0.012, 0.012)), bevel=0.02, segments=2)
for sy in (-1, 1):
    B.box(f"edge_curb_{sy}", (0, sy * 0.932, 0.412), (LEN + 0.05, 0.080, 0.125), oak, bevel=0.022, segments=2)
    for xx in (-2.90, 2.90):
        B.box(f"curb_end_cap_{sy}_{xx}", (xx, sy * 0.932, 0.412), (0.10, 0.11, 0.145), iron, bevel=0.02)

# ===========================================================================
# 2. DECK: individually modelled uneven planks, pegs/nail heads
# ===========================================================================
B.set_collection("02_Deck_Planks")
pr = random.Random(3222)
x_cursor = -LEN / 2
idx = 0
nail_geo = Geo()
while x_cursor < LEN / 2 - 0.09:
    w = pr.uniform(0.125, 0.185)
    if x_cursor + w > LEN / 2 - 0.02:
        w = LEN / 2 - x_cursor
    gap = pr.uniform(0.010, 0.024)
    cx = x_cursor + w / 2
    # unevenly cut plank ends, slightly skewed boards
    short_a = pr.uniform(0.0, 0.09) if (idx % 5 in (0, 3)) else pr.uniform(0, 0.025)
    short_b = pr.uniform(0.0, 0.09) if (idx % 5 in (1, 4)) else pr.uniform(0, 0.025)
    y0, y1 = -WID / 2 + short_a, WID / 2 - short_b
    depth = y1 - y0
    cy = (y0 + y1) / 2
    th = pr.uniform(0.060, 0.080)
    zc = DECK_Z - th / 2 + pr.uniform(-0.011, 0.013)
    rot = (pr.uniform(-0.018, 0.018), pr.uniform(-0.014, 0.014), pr.uniform(-0.014, 0.014))
    mat = oak if idx in (7, 19, 30) else planks
    B.box(f"deck_plank_{idx:02d}", (cx, cy, zc), (w - gap, depth, th), mat, rot=rot, bevel=0.017, segments=2)
    # hand-forged nail heads along the three stringers
    for ny in (-0.68, 0.0, 0.68):
        if ny - 0.085 > y0 + 0.02 and ny + 0.085 < y1 - 0.02:
            for off in (-0.07, 0.07):
                if pr.random() < 0.72:
                    px, py = cx + off + pr.uniform(-0.015, 0.015), ny + pr.uniform(-0.06, 0.06)
                    sphere_geo(nail_geo, (px, py, DECK_Z + 0.0025 + pr.uniform(-0.006, 0.006)), (0.019, 0.019, 0.011), segs=6, rings=3)
    x_cursor += w
    idx += 1
nail_geo.build("deck_nail_heads", iron, smooth=False)
print("deck planks", idx, flush=True)

# ===========================================================================
# 3. PILINGS, BRACES, ROPE RAILS
# ===========================================================================
B.set_collection("03_Pilings_Rope_Rails")
POST_X = (-2.84, -0.95, 0.95, 2.84)
POST_Y = 0.83


def post_top(x):
    return 1.07 if abs(x) > 2.0 else 0.94


rope_geo = Geo()
for sy in (-1, 1):
    for pi_, px in enumerate(POST_X):
        r = rng.uniform(0.092, 0.112)
        top = post_top(px)
        lean_x, lean_y = rng.uniform(-0.035, 0.035), sy * rng.uniform(0.0, 0.03)
        pts = [(px + lean_x, sy * POST_Y + lean_y, -0.42), (px + lean_x * 0.8, sy * POST_Y + lean_y * 0.8, -0.12),
               (px + lean_x * 0.4, sy * POST_Y + lean_y * 0.4, 0.24), (px, sy * POST_Y, 0.50),
               (px - lean_x * 0.3, sy * POST_Y - lean_y * 0.2, 0.74), (px - lean_x * 0.55, sy * POST_Y - lean_y * 0.4, top - 0.03), (px - lean_x * 0.6, sy * POST_Y - lean_y * 0.45, top)]
        B.tube(f"piling_{sy}_{pi_}", pts, [r * 1.08, r * 1.03, r, r * 0.99, r * 0.97, r * 0.92, r * 0.86], 12, bark, smooth=True, uv_tile=0.9)
        # chamfered oak top cap
        cyl(f"piling_cap_{sy}_{pi_}", (px - lean_x * 0.6, sy * POST_Y - lean_y * 0.45, top - 0.005), (px - lean_x * 0.6, sy * POST_Y - lean_y * 0.45, top + 0.038), r * 0.83, oak, sides=10)
        # diagonal brace back to the underside of the deck
        B.beam(f"piling_brace_{sy}_{pi_}", (px + lean_x * 0.4, sy * POST_Y + lean_y * 0.4, 0.12), (px, sy * (POST_Y - 0.30), 0.395), 0.068, 0.075, oak, bevel=0.018)
        # rope lashings around the piling where the rails are tied
        for li, lz in enumerate((0.69, 0.725, 0.76, top - 0.10, top - 0.065)):
            torus_geo(rope_geo, (px + lean_x * 0.02, sy * POST_Y, lz), (0.01, sy * 0.02, 1.0), r + 0.026, 0.024, seg=14, sides=6, arc=TAU, start=rng.uniform(0, TAU))
        # wooden cleat on the outer face of each piling
        B.box(f"piling_cleat_{sy}_{pi_}", (px, sy * (POST_Y + r + 0.02), top - 0.17), (0.22, 0.06, 0.07), oak, bevel=0.02, rot=(0, 0, rng.uniform(-0.05, 0.05)))
        # iron strap around the top of the end pilings
        if abs(px) > 2.0:
            torus_geo(rope_geo, (px - lean_x * 0.5, sy * POST_Y - lean_y * 0.35, top - 0.16), (0, 0, 1), r * 0.99, 0.022, seg=14, sides=6)

for sy in (-1, 1):
    for (a, b) in zip(POST_X[:-1], POST_X[1:]):
        za, zb = post_top(a) - 0.075, post_top(b) - 0.075
        for ri, (fz, sag, rad) in enumerate(((0.0, 0.085, 0.032), (-0.26, 0.05, 0.027))):
            pts = []
            for k in range(13):
                t = k / 12
                xx = a + (b - a) * t
                yy = sy * (POST_Y + 0.105 + 0.018 * math.sin(PI * t) + 0.008 * math.sin(3 * PI * t))
                zz = za * (1 - t) + zb * t + fz + 0.02 - sag * math.sin(PI * t) + 0.008 * math.sin(5 * PI * t)
                pts.append((xx, yy, zz))
            B.tube(f"rope_rail_{sy}_{a}_{ri}", pts, rad, 10, rope, smooth=True, uv_tile=0.2)
        # a hanging knot/tassel of rope at the middle of each span
        mx = (a + b) * 0.5
        B.box(f"rope_knot_{sy}_{a}", (mx, sy * (POST_Y + 0.118), (za + zb) * 0.5 - 0.105), (0.075, 0.06, 0.085), rope, bevel=0.022, rot=(0.2, 0.3, 0.1))
        B.tube(f"rope_loose_end_{sy}_{a}", [(mx, sy * (POST_Y + 0.14), (za + zb) * 0.5 - 0.14), (mx + 0.025, sy * (POST_Y + 0.15), (za + zb) * 0.5 - 0.27), (mx - 0.01, sy * (POST_Y + 0.14), (za + zb) * 0.5 - 0.38)], 0.02, 8, rope, smooth=True, uv_tile=0.2)
rope_geo.build("rope_lashings_and_iron_hoops", rope, smooth=True, uv_tile=0.22)

# ===========================================================================
# 4. MOORED PUNT (front side, +Y), built with a lofted double-walled hull
# ===========================================================================
B.set_collection("04_Moored_Punt")
PUNT_CX, PUNT_CY = 0.95, 1.635
stations = [(-1.30, 0.20, 0.135), (-1.22, 0.27, 0.125), (-0.95, 0.335, 0.100), (-0.50, 0.375, 0.078), (0.0, 0.395, 0.070),
            (0.50, 0.375, 0.078), (0.95, 0.335, 0.100), (1.20, 0.27, 0.122), (1.28, 0.20, 0.135)]
hull_verts, hull_faces = [], []
RING = 12
for (lx, hw_, zb) in stations:
    t = abs(lx) / 1.30
    zg = 0.275 + 0.205 * t ** 2.3
    zb = zb + 0.0
    ring = [(-hw_, zb), (-hw_ - 0.032, zb + 0.070), (-hw_ - 0.058, zg), (-hw_ - 0.023, zg + 0.006), (-hw_ + 0.020, zb + 0.095),
            (-hw_ + 0.105, zb + 0.032), (hw_ - 0.105, zb + 0.032), (hw_ - 0.020, zb + 0.095), (hw_ + 0.023, zg + 0.006),
            (hw_ + 0.058, zg), (hw_ + 0.032, zb + 0.070), (hw_, zb)]
    for (py, pz) in ring:
        hull_verts.append((PUNT_CX + lx, PUNT_CY + py, pz))
for s in range(len(stations) - 1):
    for k in range(RING):
        k2 = (k + 1) % RING
        hull_faces.append((s * RING + k, s * RING + k2, (s + 1) * RING + k2, (s + 1) * RING + k))
hull_faces.append(tuple(range(RING - 1, -1, -1)))
hull_faces.append(tuple((len(stations) - 1) * RING + k for k in range(RING)))
B.mesh_obj("punt_lofted_hull", hull_verts, hull_faces, planks, smooth=False, uv_tile=1.25)


def punt_w(x):
    lx = x - PUNT_CX
    for (a, b) in zip(stations[:-1], stations[1:]):
        if a[0] <= lx <= b[0]:
            t = (lx - a[0]) / (b[0] - a[0])
            hw_ = a[1] * (1 - t) + b[1] * t
            return hw_, 0.275 + 0.205 * (abs(lx) / 1.30) ** 2.3
    return 0.20, 0.48


for sy in (-1, 1):
    pts, rad = [], []
    for (lx, hw_, zb) in stations:
        zg = 0.275 + 0.205 * (abs(lx) / 1.30) ** 2.3
        pts.append((PUNT_CX + lx, PUNT_CY + sy * (hw_ + 0.043), zg + 0.012))
        rad.append(0.034)
    B.tube(f"punt_gunwale_{sy}", pts, rad, 9, oak, smooth=True, uv_tile=0.7)
# bow and stern stem posts with iron mooring rings
for si, (lx, hw_, zb) in enumerate((stations[0], stations[-1])):
    sz = 0.62 if si == 0 else 0.58
    B.box(f"punt_stem_{si}", (PUNT_CX + lx, PUNT_CY, (0.12 + sz) / 2 + 0.05), (0.085, 0.095, sz - 0.05), oak, bevel=0.025, rot=(0, -0.045 if si == 0 else 0.05, 0))
    B.ring_torus(f"punt_mooring_ring_{si}", (PUNT_CX + lx + (-0.055 if si == 0 else 0.055), PUNT_CY, 0.455), 0.06, 0.016, iron, segments=14, sides=7, axis="Y")
# ribs, floorboards and thwarts
for k, lx in enumerate((-0.92, -0.56, -0.18, 0.20, 0.58, 0.92)):
    hw_, zg = punt_w(PUNT_CX + lx)
    zb = 0.132
    B.box(f"punt_rib_{k}", (PUNT_CX + lx, PUNT_CY, zb + 0.025), (0.05, 2 * (hw_ - 0.12), 0.055), oak, bevel=0.014, rot=(0, 0, 0))
for k, lx in enumerate((-0.60, 0.05, 0.68)):
    hw_, zg = punt_w(PUNT_CX + lx)
    B.box(f"punt_thwart_{k}", (PUNT_CX + lx, PUNT_CY, 0.292), (0.245, 2 * (hw_ - 0.065), 0.047), oak, rot=(0, 0, rng.uniform(-0.02, 0.02)), bevel=0.016, segments=2)
hull_, _ = punt_w(PUNT_CX + 1.0)
B.box("punt_stern_deck", (PUNT_CX + 1.03, PUNT_CY, 0.36), (0.30, 2 * (hull_ - 0.07), 0.04), oak, rot=(0, 0.10, 0), bevel=0.016, segments=2)
# long punting pole lying along the thwarts
B.tube("punting_pole", [(PUNT_CX - 1.05, PUNT_CY - 0.12, 0.335), (PUNT_CX - 0.45, PUNT_CY - 0.06, 0.332), (PUNT_CX + 0.25, PUNT_CY + 0.05, 0.334), (PUNT_CX + 0.98, PUNT_CY + 0.17, 0.355)], [0.026, 0.028, 0.028, 0.024], 9, oak, smooth=True, uv_tile=0.5)
B.box("punting_pole_blade", (PUNT_CX + 1.16, PUNT_CY + 0.20, 0.36), (0.36, 0.115, 0.026), oak, rot=(0.04, 0.09, 0.18), bevel=0.018, segments=1)

# --- bucket in the punt ---
BX, BY, BZ = PUNT_CX - 0.42, PUNT_CY + 0.12, 0.158
bucket_prof = [(0.0, 0.0), (0.105, 0.0), (0.122, 0.018), (0.138, 0.20), (0.150, 0.245), (0.136, 0.245), (0.130, 0.205), (0.113, 0.028), (0.0, 0.022)]
B.lathe("punt_bucket_shell", bucket_prof, 16, oak, center=(BX, BY, BZ), smooth=False, uv_tile=0.38)
for zi, (zz, rr) in enumerate(((0.055, 0.119), (0.205, 0.141))):
    B.ring_torus(f"punt_bucket_band_{zi}", (BX, BY, BZ + zz), rr, 0.013, iron, segments=24, sides=8)
bail = []
for i in range(15):
    a = PI * i / 14
    bail.append((BX + math.cos(a) * 0.15, BY + 0.005, BZ + 0.245 + math.sin(a) * 0.155))
B.tube("punt_bucket_rope_bail", bail, 0.018, 8, rope, smooth=True, uv_tile=0.16)

# --- lantern on forged crook at the stern ---
LX, LY = PUNT_CX + 0.18, PUNT_CY + 0.26
crook = [(LX, LY - 0.04, 0.13), (LX, LY - 0.04, 0.52), (LX + 0.005, LY - 0.03, 0.74), (LX + 0.03, LY - 0.01, 0.88), (LX + 0.11, LY + 0.02, 0.93), (LX + 0.20, LY + 0.03, 0.89), (LX + 0.235, LY + 0.03, 0.82)]
B.tube("punt_lantern_crook", crook, [0.03, 0.03, 0.028, 0.027, 0.026, 0.024, 0.022], 9, iron, smooth=True)
B.tube("punt_lantern_scroll", [(LX, LY - 0.04, 0.62), (LX + 0.07 * 0, LY - 0.04, 0.70)], 0.02, 6, iron)
B.tube("punt_lantern_scroll_b", [(LX, LY - 0.04, 0.58), (LX - 0.09, LY - 0.065, 0.68), (LX - 0.105, LY - 0.07, 0.80), (LX - 0.055, LY - 0.055, 0.875), (LX, LY - 0.04, 0.86)], 0.017, 7, iron, smooth=True)
HLX, HLY = LX + 0.235, LY + 0.03
B.tube("punt_lantern_chain", [(HLX, HLY, 0.825), (HLX, HLY, 0.79)], 0.015, 6, iron)
LZ = 0.80
B.lathe("punt_lantern_hood", [(0.025, 0.33), (0.07, 0.25), (0.11, 0.185), (0.20, 0.108), (0.215, 0.055), (0.16, 0.0)], 6, iron, center=(HLX, HLY, LZ - 0.02), smooth=False)
B.lathe("punt_lantern_glass", [(0.085, 0.0), (0.14, 0.05), (0.14, 0.25), (0.085, 0.30)], 6, glass_warm, center=(HLX, HLY, LZ - 0.215), smooth=False)
B.lathe("punt_lantern_base", [(0.02, 0.0), (0.165, 0.028), (0.18, 0.065), (0.14, 0.10)], 6, iron, center=(HLX, HLY, LZ - 0.335), smooth=False)
for k in range(6):
    a = k * TAU / 6 + PI / 6
    B.beam(f"punt_lantern_bar_{k}", (HLX + math.cos(a) * 0.146, HLY + math.sin(a) * 0.146, LZ - 0.335), (HLX + math.cos(a) * 0.146, HLY + math.sin(a) * 0.146, LZ + 0.035), 0.02, 0.02, iron, bevel=0.005)

# mooring rope from the punt bow to the front inner dock piling
moor = [(PUNT_CX - 1.335, PUNT_CY, 0.455), (PUNT_CX - 1.42, PUNT_CY + 0.05, 0.42), (PUNT_CX - 1.50, PUNT_CY - 0.08, 0.36), (PUNT_CX - 1.68, PUNT_CY - 0.28, 0.40),
        (PUNT_CX - 1.82, PUNT_CY - 0.48, 0.52), (-0.98, 0.955, 0.62), (-0.95, 0.96, 0.705)]
B.tube("punt_mooring_rope", moor, 0.027, 9, rope, smooth=True, uv_tile=0.2)
# a tidy coil of spare rope on the dock by the inner post
coil_pts = []
for i in range(65):
    t = i / 64.0
    a = TAU * 3.4 * t + 0.4
    rr = 0.17 - 0.085 * t + 0.012 * math.sin(a * 2.1)
    coil_pts.append((-1.32 + math.cos(a) * rr, 0.42 + math.sin(a) * rr * 0.82, DECK_Z + 0.037 + 0.012 * math.sin(a * 1.3) + 0.028 * t * 0.0))
B.tube("dock_rope_coil_spare", coil_pts, 0.035, 9, rope, smooth=True, uv_tile=0.22)

# moss cushions on deck edges and piling feet
for i, (mx, my, mz, sx_, sy_, sz_) in enumerate([(-2.55, 0.80, DECK_Z + 0.012, 0.22, 0.15, 0.035), (2.30, -0.78, DECK_Z + 0.012, 0.27, 0.14, 0.036),
                                               (0.95, 0.84, 0.442, 0.30, 0.085, 0.035), (-0.2, 0.44, DECK_Z + 0.016, 0.20, 0.16, 0.028),
                                               (PUNT_CX + 0.75, PUNT_CY + 0.35, 0.279, 0.19, 0.10, 0.030), (-0.44, 0.84, 0.44, 0.20, 0.07, 0.03)]):
    B.ico_blob(f"dock_moss_{i}", (mx, my, mz), (sx_, sy_, sz_), 7200 + i, moss, subdiv=2, amount=0.26, smooth=True)

# ===========================================================================
# 5. MARSH EDGE REEDS around the punt and pilings
# ===========================================================================
B.set_collection("05_Marsh_Edge_Reeds")
rr = random.Random(3255)
g1, g2, heads = Geo(), Geo(), Geo()
clumps = [(-2.35, 1.98, 0.55, 7), (2.55, 1.86, 0.60, 7), (0.05, 2.20, 0.50, 6), (-1.75, 1.20, -0.10, 5), (2.25, 1.18, -0.10, 5)]
for ci, (cx, cy, basez, nst) in enumerate(clumps):
    for s in range(nst):
        bx, by = cx + rr.uniform(-0.18, 0.18), cy + rr.uniform(-0.13, 0.13)
        hh = rr.uniform(0.50, 1.05) * (0.75 if basez < 0 else 1.0)
        lean = Vector((rr.uniform(-0.14, 0.14), rr.uniform(-0.10, 0.10), 0))
        for b in range(4):
            ang = rr.uniform(0, TAU)
            bl = rr.uniform(0.28, 0.62) * (0.8 if basez < 0 else 1.0)
            base = Vector((bx + rr.uniform(-0.03, 0.03), by + rr.uniform(-0.03, 0.03), basez))
            tip = base + lean * 0.6 + Vector((math.cos(ang) * 0.22, math.sin(ang) * 0.22, bl))
            blade(g1 if (b + s) % 3 else g2, base, tip, rr.uniform(0.022, 0.042), out_dir=(math.cos(ang), math.sin(ang), 0), droop=rr.uniform(0.08, 0.30), segs=5)
        if s % 2 == 0:
            tip = Vector((bx + lean.x, by + lean.y, basez + hh))
            B.tube(f"dock_reed_stalk_{ci}_{s}", [(bx, by, basez), (bx + lean.x * 0.4, by + lean.y * 0.4, basez + hh * 0.55), tip], [0.011, 0.009, 0.006], 6, reed_stem)
            hpos = basez + hh * rr.uniform(0.72, 0.82)
            sphere_geo(heads, (tip.x - lean.x * 0.12, tip.y - lean.y * 0.12, hpos), (0.032, 0.032, 0.115), segs=8, rings=5)
            sphere_geo(heads, (tip.x - lean.x * 0.12, tip.y - lean.y * 0.12, hpos + 0.135), (0.006, 0.006, 0.06), segs=5, rings=3)
g1.build("dock_reeds_dark", reed_green, smooth=True)
g2.build("dock_reeds_light", reed_light, smooth=True)
heads.build("dock_cattail_heads", reed_brown, smooth=True)

# ===========================================================================
# 6. EXPORT + RENDER
# ===========================================================================
stats = finish(NAME, {"description": "Weathered timber jetty 6.2m with uneven planks, pilings, sagging rope rails, moored punt, lantern and bucket."})
print("SOURCE_STATS", stats["source_stats"]["triangles"], stats["source_stats"]["objects"], flush=True)
render(NAME, [
    {"name": "hero", "pos": (7.3, 9.4, 4.2), "target": (0.25, 0.75, 0.42), "lens": 42, "samples": 40},
    {"name": "detail_punt", "pos": (3.6, 6.2, 2.3), "target": (0.95, 1.45, 0.36), "lens": 46, "samples": 40},
    {"name": "detail_deck", "pos": (-5.2, 4.2, 2.7), "target": (-0.6, 0.3, 0.40), "lens": 44, "samples": 36},
], ground_color=(0.18, 0.27, 0.16), sky=(0.42, 0.52, 0.62), exposure=0.25, ground_z=-0.03)
