"""ATLAS Phase 2 - Phase2_CandyDisplayCart: small wheeled confectionery barrow."""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyDisplayCart"
B.reset(NAME, seed=5404)
M = C.make_materials()
ink = B.flat("candy_cocoa_ink", (0.13, 0.045, 0.022), rough=0.48, coat=0.2, metal=0.05)
ivory = B.flat("candy_vanilla_icing", (0.97, 0.91, 0.82), rough=0.33, coat=0.25)
mint_enamel = B.flat("candy_mint_enamel", (0.52, 0.84, 0.72), rough=0.30, coat=0.30)
rose_enamel = B.flat("candy_rose_enamel", (0.92, 0.46, 0.58), rough=0.32, coat=0.30)
lilac_enamel = B.flat("candy_lilac_icing", (0.78, 0.62, 0.88), rough=0.36, coat=0.30)
choco_mid = B.flat("candy_milk_chocolate", (0.33, 0.15, 0.075), rough=0.48)
choco_dark = B.flat("candy_dark_chocolate", (0.22, 0.085, 0.042), rough=0.44, coat=0.15)

CAB_TOP = 1.005
COUNTER_Z = CAB_TOP + 0.050
COUNTER_Y = -0.01
CAB_W, CAB_D, CAB_H = 1.30, 0.68, 0.60

# ---------------------------------------------------------------------------
# 1. Chassis, axles and four small individually-built candy wheels
# ---------------------------------------------------------------------------
B.set_collection("01_Chassis_Wheels")


def cart_wheel(name, cx, cy, R, width, spokes=8):
    cz = R
    tyre_r = 0.030 if R < 0.23 else 0.034
    tor = R - tyre_r
    seg = 18
    pts = [(cx, cy + math.cos(TAU * k / seg) * tor, cz + math.sin(TAU * k / seg) * tor) for k in range(seg)]
    B.tube(name + "_tyre", pts, tyre_r, 6, M.leather, closed=True, smooth=True)
    C.band_x(name + "_brass_felloe", (cx, cy, cz), R - 0.082, R - tyre_r - 0.010, width * 0.86, M.brass, segments=18, chamfer=0.0)
    hw = width * 0.56
    hub_prof = [(0.0, -hw - 0.022), (0.030, -hw - 0.022), (0.040, -hw), (0.056, -hw * 0.46), (0.056, hw * 0.46), (0.040, hw), (0.030, hw + 0.022), (0.0, hw + 0.022)]
    C.lathe_x(name + "_hub", hub_prof, 12, M.pink, center=(cx, cy, cz), smooth=True)
    for sx in (-1, 1):
        C.bead(f"{name}_hubcap_{sx}", (cx + sx * (hw + 0.028), cy, cz), 0.028, M.gold, (0.7, 1, 1), segments=10, rings=6)
    r0, r1 = 0.055, R - 0.092
    for k in range(spokes):
        a = TAU * k / spokes + TAU / (spokes * 2)
        dy, dz = math.cos(a), math.sin(a)
        p0 = (cx, cy + dy * r0, cz + dz * r0)
        p1 = (cx, cy + dy * (r0 + (r1 - r0) * 0.55), cz + dz * (r0 + (r1 - r0) * 0.55))
        p2 = (cx, cy + dy * r1, cz + dz * r1)
        B.tube(f"{name}_spoke_{k}", [p0, p1, p2], [0.028, 0.024, 0.019], 5, M.cane if k % 2 == 0 else M.white, smooth=True)


WHEELS = [("rear_right", 0.70, -0.205, 0.255, 0.085, 6), ("rear_left", -0.70, -0.205, 0.255, 0.085, 6),
          ("front_right", 0.70, 0.300, 0.190, 0.080, 6), ("front_left", -0.70, 0.300, 0.190, 0.080, 6)]
for tag, cx, cy, R, w, sp in WHEELS:
    cart_wheel(f"cart_wheel_{tag}", cx, cy, R, w, sp)
for sx in (-1, 1):
    B.beam(f"chassis_rail_{sx}", (sx * 0.54, -0.42, 0.34), (sx * 0.54, 0.40, 0.34), 0.075, 0.10, choco_dark, bevel=0.020, segments=1)
for i, yy in enumerate((-0.37, -0.20, 0.06, 0.30, 0.39)):
    B.box(f"chassis_crossbar_{i}", (0.0, yy, 0.34), (1.12, 0.070, 0.075), choco_dark, bevel=0.018, segments=1)
B.tube("rear_axle", [(-0.69, -0.205, 0.255), (0.0, -0.205, 0.255), (0.69, -0.205, 0.255)], 0.033, 9, M.iron, smooth=True)
B.tube("front_axle", [(-0.69, 0.300, 0.190), (0.0, 0.300, 0.190), (0.69, 0.300, 0.190)], 0.028, 9, M.iron, smooth=True)
for sx in (-1, 1):
    B.box(f"rear_axle_block_{sx}", (sx * 0.54, -0.205, 0.30), (0.095, 0.10, 0.14), M.iron, bevel=0.02, segments=1)
    B.box(f"front_axle_block_{sx}", (sx * 0.54, 0.300, 0.265), (0.085, 0.09, 0.17), M.iron, bevel=0.018, segments=1)
    C.bead(f"front_axle_brass_nut_{sx}", (sx * 0.605, 0.300, 0.190), 0.040, M.gold, segments=10, rings=6)
    C.bead(f"rear_axle_brass_nut_{sx}", (sx * 0.605, -0.205, 0.255), 0.042, M.gold, segments=10, rings=6)

# ---------------------------------------------------------------------------
# 2. Cabinet body, panelled sides, striped counter
# ---------------------------------------------------------------------------
B.set_collection("02_Cabinet")
B.box("cart_body", (0.0, 0.0, 0.685), (CAB_W, CAB_D, CAB_H), choco_dark, bevel=0.055, segments=2)
# raised gingerbread door panels with piped cream borders
for sx in (-1, 1):
    B.box(f"side_panel_{sx}", (sx * 0.657, 0.0, 0.685), (0.040, 0.54, 0.44), choco_mid, bevel=0.040, segments=2)
    # simple rounded border path
    pts = []
    for cy, cz, a0 in ((0.185, 0.125, 0.0), (-0.185, 0.125, PI / 2), (-0.185, -0.125, PI), (0.185, -0.125, 3 * PI / 2)):
        for i in range(3):
            a = a0 + (PI / 2) * i / 2
            pts.append((sx * 0.684, cy + 0.050 * math.cos(a), 0.685 + cz + 0.050 * math.sin(a)))
    B.tube(f"side_panel_piping_{sx}", pts, 0.020, 6, ivory, closed=True, smooth=True)
    C.swirl_disc(f"side_lollipop_{sx}", (sx * 0.689, 0.0, 0.685), 0.105, 0.034, (sx, 0, 0), M.swirl, M.gold, rim_r=0.022, seg=14, rim_segments=14, rim_sides=5, bevel=0.008)
    for k, yy in enumerate((-0.175, 0.175)):
        for dz in (-0.16, 0.16):
            C.bead(f"side_gold_stud_{sx}_{k}_{dz}", (sx * 0.680, yy, 0.685 + dz), 0.025, M.gold, (0.7, 1, 1), segments=8, rings=5)
# front panelled face
B.box("front_panel", (0.0, 0.345, 0.685), (1.10, 0.040, 0.47), choco_mid, bevel=0.036, segments=2)
for sx in (-1, 1):
    B.beam(f"cart_gold_corner_{sx}", (sx * 0.632, 0.327, 0.40), (sx * 0.632, 0.327, 0.985), 0.036, 0.036, M.gold, bevel=0.014, segments=1)
    C.bead(f"cart_corner_foot_{sx}", (sx * 0.632, 0.327, 0.405), 0.052, M.gold, segments=12, rings=7)
# sign board: gilded scalloped cartouche, raised text, flanking swirls
SIGN_Z, SIGN_Y = 0.705, 0.366
sp = []
for k in range(28):
    a = TAU * k / 28
    c, s = math.cos(a), math.sin(a)
    sp.append((math.copysign(abs(c) ** 0.62, c) * 0.510, math.copysign(abs(s) ** 0.70, s) * 0.168))
B.extrude_poly("cart_sign_cartouche", sp, 0.060, M.gold, origin=(0, SIGN_Y, SIGN_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.022, segments=1)
sp2 = [(x * 0.945, z * 0.82) for x, z in sp]
B.extrude_poly("cart_sign_enamel_plate", sp2, 0.032, ivory, origin=(0, SIGN_Y + 0.034, SIGN_Z), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012, segments=1)
C.light_text("cart_sign_text", "CANDY CART", (0.0, SIGN_Y + 0.056, SIGN_Z + 0.003), (PI / 2, 0, PI), 0.094, ink, font_path=C.FONT, extrude=0.012, bevel=0.0, resolution=1, bevel_res=0)
for sx in (-1, 1):
    C.swirl_disc(f"cart_sign_swirl_{sx}", (sx * 0.405, SIGN_Y + 0.060, SIGN_Z), 0.047, 0.022, (0, 1, 0), M.swirl, M.gold, rim_r=0.011, seg=10, rim_segments=10, rim_sides=5, bevel=0.006)
    C.bead(f"cart_sign_rivet_{sx}", (sx * 0.475, SIGN_Y + 0.036, SIGN_Z + 0.071), 0.017, M.gold, (1, 1, 0.6), segments=6, rings=4)
# striped counter slab with rolled cream piping and gold banding
B.box("cart_counter_slab", (0.0, COUNTER_Y, CAB_TOP + 0.028), (1.46, 0.80, 0.085), M.pink, bevel=0.042, segments=2, smooth=True)
slab_loop = [(a, COUNTER_Y + b, COUNTER_Z + 0.004) for a, b in [(-0.68, -0.35), (-0.68, 0.35), (-0.60, 0.385), (0.60, 0.385), (0.68, 0.35), (0.68, -0.35), (0.60, -0.385), (-0.60, -0.385)]]
# rounded rectangular piping loop generated parametrically
cpts = []
for cy, cx, a0 in ((0.325, 0.625, 0.0), (-0.625, 0.325, PI / 2), (-0.325, -0.625, PI), (0.625, -0.325, 3 * PI / 2)):
    for i in range(5):
        a = a0 + (PI / 2) * i / 4
        cpts.append((cx + 0.055 * math.cos(a), COUNTER_Y + cy + 0.055 * math.sin(a), COUNTER_Z + 0.002))
B.tube("counter_rolled_piping", cpts, 0.029, 8, ivory, closed=True, smooth=True)
B.box("counter_gold_band", (0.0, COUNTER_Y, CAB_TOP - 0.020), (1.40, 0.75, 0.024), M.gold, bevel=0.010, segments=1)

# ---------------------------------------------------------------------------
# 3. Candy-cane posts, striped cloth awning, scalloped valance
# ---------------------------------------------------------------------------
B.set_collection("03_Awning")
POSTS = [(-0.64, -0.335, 1.04, 2.075), (0.64, -0.335, 1.04, 2.075), (-0.64, 0.315, 1.04, 1.845), (0.64, 0.315, 1.04, 1.845)]
for k, (px, py, z0, z1) in enumerate(POSTS):
    B.tube(f"awning_post_{k}", [(px, py, z0), (px, py, (z0 + z1) * 0.5), (px, py, z1)], 0.032, 9, M.cane, smooth=True, uv_tile=0.42)
    for zi, zz in enumerate((z0 + 0.025, z1 - 0.055)):
        B.lathe(f"post_gold_collar_{k}_{zi}", [(0.030, -0.028), (0.050, -0.020), (0.056, 0.0), (0.050, 0.020), (0.030, 0.028)], 10, M.gold, center=(px, py, zz), smooth=True)
    if k >= 2:
        C.bead(f"post_finial_{k}", (px, py, z1 + 0.030), 0.052, M.gold, segments=12, rings=7)
# curved cloth canopy with sag, double-sided thickness and UV-woven stripes
Y_BACK, Y_FRONT = -0.405, 0.455
Z_BACK, Z_FRONT = 2.085, 1.885
Z_DROP = 0.045


def canopy_z(u, v):
    # u across X (-1..1), v along Y (0 back .. 1 front)
    return Z_BACK + (Z_FRONT - Z_BACK) * v - 0.050 * math.sin(PI * v) - 0.030 * (1 - u * u) * math.sin(PI * v)


NX, NY = 9, 10
for layer, tag in ((0, "top"), (1, "under")):
    verts, faces = [], []
    for j in range(NY):
        v = j / (NY - 1)
        for i in range(NX):
            u = -1 + 2 * i / (NX - 1)
            x = u * 0.735
            y = Y_BACK + (Y_FRONT - Y_BACK) * v
            z = canopy_z(u, v) - (0.030 if layer else 0.0)
            verts.append((x, y, z))
    for j in range(NY - 1):
        for i in range(NX - 1):
            a = j * NX + i
            b, c, d = a + 1, a + NX + 1, a + NX
            faces.append((a, b, c, d) if layer == 0 else (a, d, c, b))
    if layer == 0:
        top_obj = B.mesh_obj("awning_cloth_top", verts, faces, M.cloth, smooth=True)
    else:
        under_verts, under_faces = verts, faces
# stitch the perimeter of the canopy so it reads as a thick cloth slab
off = NX * NY
edge_top = [i for i in range(NX)] + [j * NX + (NX - 1) for j in range(1, NY)] + [(NY - 1) * NX + i for i in range(NX - 2, -1, -1)] + [j * NX for j in range(NY - 2, 0, -1)]
edge_under = [v + off for v in edge_top]
ev = list(top_obj.data.vertices)
# reuse top verts and append bottom verts in a single extra rim mesh
rim_verts = [tuple(v.co) for v in ev] + under_verts
rim_faces = []
for k in range(len(edge_top)):
    a, b = edge_top[k], edge_top[(k + 1) % len(edge_top)]
    rim_faces.append((a, b, b + off, a + off))
B.mesh_obj("awning_cloth_rim", rim_verts, rim_faces, M.cloth, smooth=False)
# piped ivory front edge and gold cord along the back
for i in range(1):
    front_pts = [(u * 0.742, Y_FRONT + 0.006, canopy_z(u, 1.0) + 0.006) for u in [-1 + 2 * k / 20 for k in range(21)]]
    B.tube("awning_front_piping", front_pts, 0.028, 8, ivory, smooth=True)
    back_pts = [(u * 0.742, Y_BACK - 0.004, canopy_z(u, 0.0) + 0.008) for u in [-1 + 2 * k / 20 for k in range(21)]]
    B.tube("awning_back_gold_cord", back_pts, 0.022, 7, M.gold, smooth=True)
# curved chocolate ribs over the cloth at six stations
for ri, u in enumerate((-0.86, -0.43, 0.0, 0.43, 0.86)):
    pts = [(u * 0.742, Y_BACK + (Y_FRONT - Y_BACK) * j / 8, canopy_z(u, j / 8) + 0.022) for j in range(9)]
    B.tube(f"awning_rib_{ri}", pts, 0.018, 5, choco_dark, smooth=True)
# scalloped valance lobes along the front edge
NLOBE = 6
lobe_w = 2 * 0.735 / NLOBE
for k in range(NLOBE):
    xc = -0.735 + lobe_w * (k + 0.5)
    u = xc / 0.735
    ztop = canopy_z(u, 1.0) - 0.004
    r = lobe_w * 0.5
    pts = [(-r, 0.0)] + [(-math.cos(PI * q / 6) * r, -math.sin(PI * q / 6) * 0.112) for q in range(7)] + [(r, 0.0)]
    mat = M.pink if k % 2 == 0 else ivory
    B.extrude_poly(f"awning_valance_{k}", pts, 0.032, mat, origin=(xc, Y_FRONT + 0.004, ztop), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012, segments=1)
    C.bead(f"awning_valance_tassel_{k}", (xc, Y_FRONT + 0.012, ztop - 0.115), 0.027, M.gold, (1, 1, 1.2), segments=8, rings=5)

# ---------------------------------------------------------------------------
# 4. Counter display: three-tier stand of macarons & cupcakes, candy jars
# ---------------------------------------------------------------------------
B.set_collection("04_Tiered_Display")
DX, DY, DZ = 0.285, -0.020, COUNTER_Z + 0.003
# gilded turned stem with porcelain plates
B.lathe("tier_stand_base", [(0.0, 0.0), (0.145, 0.0), (0.160, 0.020), (0.135, 0.042), (0.070, 0.060), (0.040, 0.080), (0.034, 0.12), (0.0, 0.12)], 20, M.gold, center=(DX, DY, DZ), smooth=True)
B.tube("tier_stand_stem", [(DX, DY, DZ + 0.06), (DX, DY, DZ + 0.20), (DX, DY, DZ + 0.36), (DX, DY, DZ + 0.57)], 0.024, 10, M.gold, smooth=True)
for ti, (zo, rr) in enumerate(((0.085, 0.300), (0.295, 0.228), (0.505, 0.158))):
    B.lathe(f"tier_plate_{ti}", [(0.0, zo), (rr * 0.56, zo), (rr * 0.82, zo + 0.015), (rr, zo + 0.040), (rr * 0.985, zo + 0.050), (rr * 0.70, zo + 0.035), (0.0, zo + 0.035)], 16, M.porcelain, center=(DX, DY, DZ), smooth=True)
    C.ring_torus(f"tier_plate_gilt_rim_{ti}", (DX, DY, DZ + zo + 0.042), rr * 0.985, 0.012, M.gold_hi, segments=16, sides=4)
    C.bead(f"tier_stem_knop_{ti}", (DX, DY, DZ + zo + 0.070), 0.034, M.gold, segments=10, rings=6)
# bottom tier: five pastel macarons
for k, mat in enumerate((rose_enamel, mint_enamel, lilac_enamel, M.porcelain, rose_enamel)):
    a = TAU * k / 5 + 0.2
    C.macaron(f"tier_macaron_bottom_{k}", (DX + math.cos(a) * 0.205, DY + math.sin(a) * 0.205, DZ + 0.085 + 0.052 + 0.024), 0.052, mat, ivory, seg=9, h=0.055)
# middle tier: three macarons
for k, mat in enumerate((lilac_enamel, mint_enamel, rose_enamel)):
    a = TAU * k / 3 + 0.5
    C.macaron(f"tier_macaron_mid_{k}", (DX + math.cos(a) * 0.142, DY + math.sin(a) * 0.142, DZ + 0.295 + 0.052 + 0.024), 0.050, mat, ivory, seg=9, h=0.055)


def mini_cupcake(name, x, y, z, r, icing, wrapper=rose_enamel):
    # slightly ruffled wrapper, cake dome and a piped soft-serve swirl with cherry
    B.lathe(name + "_wrapper", [(0.0, 0.0), (r * 0.72, 0.0), (r * 0.95, 0.055), (r, 0.115), (r * 0.96, 0.13), (0.0, 0.13)], 12, wrapper, center=(x, y, z), radial_fn=lambda a, j, zz: 1 + 0.08 * math.cos(8 * a), smooth=True)
    B.lathe(name + "_cake", [(0.0, 0.12), (r * 0.97, 0.12), (r * 1.03, 0.145), (0.0, 0.155)], 12, M.cookie, center=(x, y, z), smooth=True)
    pts, rad = [], []
    for k in range(17):
        t = k / 16
        ang = t * TAU * 1.35
        rr = r * (1.02 - 0.94 * t)
        pts.append((x + math.cos(ang) * rr, y + math.sin(ang) * rr, z + 0.155 + 0.17 * t))
        rad.append(r * (0.47 - 0.27 * t))
    B.tube(name + "_swirl", pts, rad, 7, icing, smooth=True)
    C.bead(name + "_cherry", (x, y, z + 0.155 + 0.17 + r * 0.20), r * 0.34, M.cherry, (1, 1, 0.95), segments=10, rings=6)


mini_cupcake("tier_cupcake_a", DX - 0.058, DY + 0.012, DZ + 0.505 + 0.048, 0.052, mint_enamel, rose_enamel)
mini_cupcake("tier_cupcake_b", DX + 0.062, DY - 0.028, DZ + 0.505 + 0.048, 0.052, M.pink, ivory)


# ---------------------------------------------------------------------------
# 5. Glass candy jars with lids, gilded scoop and ribboned bonbon box
# ---------------------------------------------------------------------------
B.set_collection("05_Jars_Confectionery")


def candy_jar(name, x, y, z, r, h, contents, lid=None):
    lid = lid or M.gold
    B.lathe(name + "_glass", [(0.0, 0.0), (r * 0.90, 0.0), (r, 0.035), (r, h * 0.78), (r * 1.06, h * 0.84), (r * 1.06, h), (0.0, h)], 12, M.glass, center=(x, y, z), smooth=True)
    B.lathe(name + "_sweets", [(0.0, 0.0), (r * 0.82, 0.0), (r * 0.86, h * 0.68), (r * 0.62, h * 0.74), (0.0, h * 0.76)], 10, contents, center=(x, y, z + 0.012), smooth=True)
    B.lathe(name + "_lid", [(0.0, 0.0), (r * 1.12, 0.0), (r * 1.12, 0.045), (r * 0.86, 0.070), (r * 0.22, 0.086), (0.0, 0.108)], 12, lid, center=(x, y, z + h), smooth=True)
    C.bead(name + "_lid_knob", (x, y, z + h + 0.113), r * 0.23, M.gold_hi, segments=8, rings=5)


candy_jar("jar_strawberry", -0.505, 0.205, COUNTER_Z, 0.070, 0.245, M.cherry_hi)
candy_jar("jar_mint", -0.305, 0.245, COUNTER_Z, 0.062, 0.205, M.mint_gloss, M.gold_hi)
candy_jar("jar_lemon", -0.520, -0.045, COUNTER_Z, 0.064, 0.220, M.gold)
# small striped bonbon box tucked beside the stand
B.box("bonbon_box", (0.560, -0.075, COUNTER_Z + 0.060), (0.19, 0.17, 0.115), M.cloth, rot=(0, 0, 0.22), bevel=0.030, segments=2)
B.box("bonbon_box_lid", (0.560, -0.075, COUNTER_Z + 0.125), (0.205, 0.185, 0.035), M.pink, rot=(0, 0, 0.22), bevel=0.016, segments=1)
for sx in (-1, 1):
    C.bead(f"bonbon_bow_loop_{sx}", (0.560 + sx * 0.045, -0.075 - sx * 0.010, COUNTER_Z + 0.172), 0.038, M.gold, (1.25, 0.85, 0.55), segments=10, rings=6)
C.bead("bonbon_bow_knot", (0.560, -0.075, COUNTER_Z + 0.170), 0.030, M.gold_hi, segments=10, rings=6)

# ---------------------------------------------------------------------------
# 6. Curled candy-cane push handle and small rear tray
# ---------------------------------------------------------------------------
B.set_collection("06_Push_Handle")
hpts = [(-0.60, -0.589, 1.205), (-0.570, -0.598, 1.190), (-0.545, -0.602, 1.150), (-0.555, -0.602, 1.118), (-0.585, -0.598, 1.112), (-0.610, -0.592, 1.135), (-0.605, -0.590, 1.160), (-0.582, -0.592, 1.168)]
grip = C.catmull(hpts, 2)
mid = [(-0.50, -0.602, 1.205), (-0.25, -0.606, 1.216), (0.0, -0.607, 1.220), (0.25, -0.606, 1.216), (0.50, -0.602, 1.205)]
full_grip = [tuple(p) for p in grip] + [tuple(p) for p in C.catmull(mid, 2)] + [(-x, y, z) for x, y, z in reversed([tuple(p) for p in grip])]
B.tube("push_handle_cane_grip", full_grip, 0.031, 8, M.cane, smooth=True, uv_tile=0.50)
for sx in (-1, 1):
    ctrl = [(sx * 0.535, -0.340, 0.915), (sx * 0.535, -0.405, 0.930), (sx * 0.520, -0.500, 1.010), (sx * 0.505, -0.570, 1.105), (sx * 0.498, -0.601, 1.200)]
    B.tube(f"push_handle_arm_{sx}", C.catmull(ctrl, 3), 0.033, 7, M.gold, smooth=True)
    C.bead(f"push_handle_arm_boss_{sx}", (sx * 0.535, -0.342, 0.915), 0.050, M.gold_hi, segments=10, rings=6)
# rear serving tray with a wrapped candy box
B.box("rear_tray", (0.0, -0.438, 0.625), (0.88, 0.150, 0.050), choco_mid, bevel=0.020, segments=1)
for k, xx in enumerate((-0.34, 0.34)):
    B.box(f"tray_bracket_{k}", (xx, -0.40, 0.555), (0.060, 0.12, 0.12), M.gold, rot=(0.35, 0, 0), bevel=0.018, segments=1)
B.box("rear_tray_gift", (0.0, -0.438, 0.705), (0.42, 0.12, 0.12), M.cloth, bevel=0.034, segments=2)
B.tube("rear_gift_ribbon", [(-0.215, -0.438, 0.705), (0.0, -0.438, 0.705), (0.215, -0.438, 0.705)], 0.019, 6, M.gold, smooth=True)

# ---------------------------------------------------------------------------
# 7. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (2.85, 3.85, 1.88), "target": (0.0, -0.05, 1.10), "lens": 45, "samples": 40},
    {"name": "display_closeup", "pos": (1.05, 2.05, 1.40), "target": (0.15, 0.02, 1.33), "lens": 48, "samples": 40},
    {"name": "side_rear", "pos": (-3.0, -3.2, 1.72), "target": (0.0, -0.08, 0.98), "lens": 45, "samples": 32},
]
C.finish(NAME, VIEWS, ground_color=(0.24, 0.26, 0.22), sun_color=(1.0, 0.82, 0.64), sun_energy=3.1, sky=(0.43, 0.44, 0.60), exposure=0.10, ground_z=-0.012)

