"""ATLAS Phase 2 - Phase2_CandySignpost: curly peppermint post with three arrow boards."""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandySignpost"
B.reset(NAME, seed=5202)
M = C.make_materials()
# flat enamel colours keep this text-heavy asset comfortably inside its 3 MB cap
enamel_mint = B.flat("candy_enamel_mint", (0.52, 0.82, 0.69), rough=0.36, coat=0.3)
enamel_rose = B.flat("candy_enamel_rose", (0.92, 0.48, 0.58), rough=0.38, coat=0.3)
enamel_cream = B.flat("candy_enamel_vanilla", (0.96, 0.87, 0.72), rough=0.40, coat=0.25)
ink = B.flat("candy_cocoa_ink", (0.13, 0.045, 0.022), rough=0.48, coat=0.2, metal=0.05)
choco_flat = B.flat("candy_moulded_chocolate", (0.24, 0.095, 0.045), rough=0.46)
rose_flat = B.flat("candy_strawberry_cream", (0.89, 0.44, 0.52), rough=0.40)

# ---------------------------------------------------------------------------
# 1. Macaron-like turned base with gold fillets
# ---------------------------------------------------------------------------
B.set_collection("01_Plinth")
B.lathe("signpost_chocolate_foot", [(0.0, 0.0), (0.29, 0.0), (0.33, 0.028), (0.335, 0.062), (0.31, 0.092), (0.255, 0.115), (0.225, 0.145), (0.21, 0.17), (0.0, 0.17)], 28, choco_flat, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.035 * math.cos(18 * a) * (0.6 if z < 0.04 else 1.0))
C.ring_torus("signpost_foot_gold_ring", (0, 0, 0.098), 0.268, 0.022, M.gold, segments=24, sides=6)
for k in range(12):
    a = TAU * k / 12
    C.bead(f"signpost_foot_stud_{k}", (math.cos(a) * 0.318, math.sin(a) * 0.318, 0.080), 0.027, M.gold, (1, 1, 0.75), segments=6, rings=4)
B.lathe("signpost_mint_pillow", [(0.0, 0.155), (0.215, 0.155), (0.255, 0.175), (0.278, 0.215), (0.275, 0.262), (0.248, 0.302), (0.205, 0.33), (0.155, 0.35), (0.122, 0.385), (0.105, 0.43), (0.095, 0.49), (0.088, 0.54), (0.0, 0.55)], 32, M.mint_gloss, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(16 * a + 9.0 * z) * max(0.0, 1.0 - abs(z - 0.235) / 0.11))
C.ring_torus("signpost_base_gold_ring", (0, 0, 0.338), 0.172, 0.021, M.gold, segments=20, sides=6)
B.lathe("signpost_rose_neck", [(0.0, 0.49), (0.094, 0.49), (0.128, 0.508), (0.145, 0.535), (0.132, 0.562), (0.108, 0.585), (0.096, 0.61), (0.085, 0.635), (0.0, 0.64)], 24, M.rose, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.05 * math.cos(16 * a))
C.ring_torus("signpost_neck_gold", (0, 0, 0.596), 0.106, 0.020, M.gold, segments=18, sides=6)
for k in range(10):
    a = TAU * k / 10
    C.bead(f"signpost_base_pearl_{k}", (math.cos(a) * 0.245, math.sin(a) * 0.245, 0.305), 0.030, M.porcelain, (1, 1, 0.95), segments=6, rings=4)

# ---------------------------------------------------------------------------
# 2. Fluted candy-cane post, striped ribbons, gold collars
# ---------------------------------------------------------------------------
B.set_collection("02_Post")
Z0, Z1 = 0.60, 2.515


def post_r(z):
    t = max(0.0, min(1.0, (z - Z0) / (Z1 - Z0)))
    return 0.083 - 0.018 * t + 0.006 * math.sin(PI * t)


prof = [(0.0, Z0 - 0.02)] + [(post_r(Z0 + (Z1 - Z0) * j / 14), Z0 + (Z1 - Z0) * j / 14) for j in range(15)] + [(0.0, Z1 + 0.01)]
B.lathe("signpost_sugar_core", prof, 22, M.white, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.055 * math.cos(12 * a))
for ri, phase in enumerate((0.0, PI)):
    pts, rad = [], []
    n = 64
    for k in range(n):
        t = k / (n - 1)
        z = 0.675 + t * (2.47 - 0.675)
        a = phase + TAU * 5.5 * t
        rr = post_r(z) * 1.04
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
        rad.append(0.027)
    B.tube(f"signpost_candy_ribbon_{ri}", pts, rad, 5, M.red, smooth=True)
for ci, z in enumerate((0.69, 1.39, 2.075, 2.445)):
    r = post_r(z)
    B.lathe(f"signpost_gold_collar_{ci}", [(r * 0.90, -0.040), (r * 1.18, -0.034), (r * 1.40, -0.018), (r * 1.46, 0.0), (r * 1.40, 0.018), (r * 1.18, 0.034), (r * 0.90, 0.040)], 22, M.gold, center=(0, 0, z), smooth=True)

# ---------------------------------------------------------------------------
# 3. Three extruded arrow boards with piped borders, raised lettering and icons
# ---------------------------------------------------------------------------
B.set_collection("03_Arrow_Boards")
BOARD_Y = 0.092
BOARD_D = 0.062
BOARDS = [
    dict(tag="macarons", z=2.255, mat=enamel_mint, dir=1, word="MACARONS", size=0.108, tx=-0.055, icon="swirl"),
    dict(tag="toffee", z=1.905, mat=enamel_rose, dir=-1, word="TOFFEE", size=0.120, tx=0.065, icon="star"),
    dict(tag="tearoom", z=1.555, mat=enamel_cream, dir=1, word="TEA ROOM", size=0.105, tx=-0.035, icon="heart"),
]


def arrow_poly(dirn, w=1.14, h=0.22, head=0.24, tip_h=0.17, inset=0.0):
    hw = w * 0.5
    hh = h * 0.5
    dx = hw - head
    pts = [(-hw, -hh), (dx, -hh), (dx, -tip_h), (hw, 0.0), (dx, tip_h), (dx, hh), (-hw, hh)]
    if inset:
        # shrink towards the centroid for an inner piping path
        cx, cz = 0.0, 0.0
        pts = [(cx + (x - cx) * inset, cz + (z - cz) * inset) for x, z in pts]
    if dirn < 0:
        pts = [(-x, z) for x, z in pts]
    return pts


for bi, bd in enumerate(BOARDS):
    zc, mat = bd["z"], bd["mat"]
    pts = arrow_poly(bd["dir"], inset=1.0)
    B.extrude_poly(f"board_{bd['tag']}", pts, BOARD_D, mat, origin=(0, BOARD_Y, zc), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.024, segments=2)
    # back plate thickness rim / shadow line
    B.extrude_poly(f"board_{bd['tag']}_backing", arrow_poly(bd["dir"], w=1.18, h=0.255, tip_h=0.185, inset=1.0), 0.028, M.gold, origin=(0, BOARD_Y - 0.018, zc), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012, segments=1)
    # piped icing border following the arrow outline
    pip = [(x, BOARD_Y + BOARD_D * 0.5 + 0.008, zc + z) for x, z in arrow_poly(bd["dir"], w=1.06, h=0.195, tip_h=0.148, inset=1.0)]
    B.tube(f"board_{bd['tag']}_icing_pipe", pip, 0.022, 8, M.porcelain if bi != 1 else M.porcelain, closed=True, smooth=True)
    # raised modelled lettering, Georgia, facing +Y
    C.light_text(f"board_{bd['tag']}_text", bd["word"], (bd["tx"], BOARD_Y + BOARD_D * 0.5 + 0.014, zc + 0.004), (PI / 2, 0, PI), bd["size"], ink,
                 font_path=C.FONT, extrude=0.014, bevel=0.0, resolution=2, bevel_res=0)
    # modelled icon on the wide end of each board
    icx = -0.438 * bd["dir"]
    ic_y = BOARD_Y + BOARD_D * 0.5 + 0.012
    if bd["icon"] == "swirl":
        C.swirl_disc(f"icon_{bd['tag']}_swirl", (icx, ic_y, zc), 0.061, 0.034, (0, 1, 0), M.swirl, M.gold, rim_r=0.012, seg=22, rim_segments=22, rim_sides=6, bevel=0.007)
    elif bd["icon"] == "star":
        spts = []
        for k in range(10):
            a = PI / 2 + TAU * k / 10
            r = 0.070 if k % 2 == 0 else 0.031
            spts.append((r * math.cos(a), r * math.sin(a)))
        B.extrude_poly(f"icon_{bd['tag']}_star", spts, 0.034, M.gold_hi, origin=(icx, ic_y, zc), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.010, segments=1)
        C.bead(f"icon_{bd['tag']}_star_stud", (icx, ic_y + 0.022, zc), 0.021, M.cherry, (1, 1, 0.7), segments=10, rings=6)
    else:
        hpts = []
        for k in range(24):
            t = TAU * k / 24
            hx = 16 * math.sin(t) ** 3 / 17.0 * 0.068
            hz = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17.0 * 0.068
            hpts.append((hx, hz + 0.010))
        B.extrude_poly(f"icon_{bd['tag']}_heart", hpts, 0.038, M.red, origin=(icx, ic_y, zc), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.012, segments=1)
        C.bead(f"icon_{bd['tag']}_heart_glint", (icx - 0.022, ic_y + 0.024, zc + 0.028), 0.013, M.white, (1, 1, 0.7), segments=8, rings=5)
    # gold rosette bolts inside the wide end corners
    for sz in (-1, 1):
        C.bead(f"board_{bd['tag']}_bolt_{sz}", (-0.515 * bd["dir"], BOARD_Y + BOARD_D * 0.5 + 0.004, zc + sz * 0.077), 0.018, M.gold, (1, 1, 0.6), segments=8, rings=5)
    # wrought-gold scroll bracket under each board, winding around the post
    for s in (-1, 1):
        ctrl = [(s * 0.055, 0.062, zc - 0.10), (s * 0.10, 0.085, zc - 0.135), (s * 0.17, 0.085, zc - 0.150), (s * 0.225, 0.085, zc - 0.130), (s * 0.225, 0.085, zc - 0.100), (s * 0.188, 0.085, zc - 0.088), (s * 0.163, 0.085, zc - 0.105), (s * 0.178, 0.085, zc - 0.122)]
        p3 = C.catmull(ctrl, 2)
        B.tube(f"board_{bd['tag']}_scroll_{s}", p3, [0.024 - 0.008 * i / (len(p3) - 1) for i in range(len(p3))], 6, M.gold, smooth=True)

# ---------------------------------------------------------------------------
# 4. Curly striped volutes, lollipop finial
# ---------------------------------------------------------------------------
B.set_collection("04_Finial_Volutes")
for s in (-1, 1):
    ctrl_xz = [(0.045, 2.47), (0.095, 2.575), (0.175, 2.655), (0.275, 2.69), (0.345, 2.63), (0.335, 2.535), (0.268, 2.478), (0.20, 2.50), (0.175, 2.555), (0.205, 2.60), (0.245, 2.60), (0.262, 2.57)]
    pts = C.catmull([(s * x, 0.0, z) for x, z in ctrl_xz], 3)
    B.tube(f"signpost_volute_{s}", pts, [0.060 - 0.032 * i / (len(pts) - 1) for i in range(len(pts))], 7, M.cane, smooth=True, uv_tile=0.55)
    C.bead(f"signpost_volute_eye_{s}", (s * 0.232, 0.0, 2.552), 0.034, M.gold, segments=10, rings=6)
    # tiny dangling peppermint drops from each curl
    C.bead(f"signpost_volute_drop_{s}", (s * 0.268, 0.0, 2.472), 0.045, M.cherry, (1, 1, 1.15), segments=12, rings=7)
    C.bead(f"signpost_volute_drop_cap_{s}", (s * 0.268, 0.0, 2.512), 0.027, M.gold, (1, 1, 0.7), segments=10, rings=6)
# gilded stem carrying the lollipop finial
B.lathe("finial_stem", [(0.0, 2.495), (0.070, 2.495), (0.084, 2.520), (0.068, 2.545), (0.040, 2.565), (0.032, 2.590), (0.050, 2.612), (0.060, 2.632), (0.038, 2.652), (0.028, 2.680), (0.040, 2.705), (0.062, 2.722), (0.060, 2.745), (0.040, 2.760), (0.0, 2.765)], 14, M.gold, smooth=True)
C.swirl_disc("finial_lollipop", (0, 0.0, 2.895), 0.180, 0.064, (0, 1, 0), M.swirl, M.gold, rim_r=0.034, seg=28, rim_segments=28, rim_sides=6)
# second smaller reverse swirl at the back of the finial, giving a double-sided lolly
C.swirl_disc("finial_lollipop_back", (0, 0.0, 2.895), 0.105, 0.092, (0, -1, 0), M.swirl, M.gold, rim_r=0.022, seg=18, rim_segments=18, rim_sides=5)
for k in range(8):
    a = TAU * k / 8 + TAU / 16
    C.bead(f"finial_rim_sugar_{k}", (math.cos(a) * 0.214, 0.0, 2.895 + math.sin(a) * 0.214), 0.026, M.porcelain if k % 2 else M.gold_hi, segments=8, rings=5)
C.bead("finial_top_cherry", (0, 0, 3.108), 0.058, M.cherry, segments=16, rings=10)
B.lathe("finial_top_leaf", [(0.0, 0.0), (0.036, 0.005), (0.062, 0.020), (0.030, 0.026), (0.0, 0.020)], 10, M.leaf, center=(0.0, 0.0, 3.135), smooth=True)

# ---------------------------------------------------------------------------
# 5. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (2.45, 5.45, 2.02), "target": (0.0, 0.0, 1.565), "lens": 44, "samples": 36},
    {"name": "boards_closeup", "pos": (0.5, 3.1, 1.98), "target": (0.0, 0.08, 1.92), "lens": 55, "samples": 38},
]
C.finish(NAME, VIEWS, ground_color=(0.21, 0.25, 0.20), sun_color=(1.0, 0.82, 0.64), sun_energy=3.0, sky=(0.43, 0.44, 0.59), exposure=0.10, ground_z=-0.012)




