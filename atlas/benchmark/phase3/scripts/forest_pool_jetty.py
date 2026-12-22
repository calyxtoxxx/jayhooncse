"""Phase 3 Ice repair: Phase3_IceJetty — a weathered 64 m timber ice pier.

Local axes: X along the pier (centred -32..+32), +Y across its width, Z up.
Origin on the ground; the walking surface is at z = +0.515 m.  Fourteen
individually warped and frost-dusted deck boards run the length, carried by
three heavy stringers and 32 cross joists on nine braced bents of crooked log
piles with iron bands, domed caps and pointed shoes.  Eight wooden mooring
bitts carry coils of hemp rope; two forged lantern brackets hold warm-glowing
hurricane lanterns.  Snow drifts gather in hollows, against bitts and at edges.

Run: blender.exe -b -P forest_pool_jetty.py -- [render]
"""
from __future__ import annotations
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
from forest_pool_common import *  # noqa: F401,F403
import forest_pool_common as F

V = Vector
PI = math.pi
TAU = math.tau
NAME = "Phase3_IceJetty"
SEED = 3517
rng = random.Random(SEED)
HALF_L = 32.0
DECK_Z = 0.515


def build(render=True, only_hero=False):
    root = B.reset(NAME, seed=SEED)
    F.BATCHES.clear()
    F.register_material("fp_jetty_timber", B.pbr("fp_jetty_timber", "phase3_forest_pool", "jetty_timber", rough=0.84, normal_strength=0.85, uv_tile=1.0))
    F.register_material("fp_jetty_iron", F.vertex_material("fp_jetty_iron", rough=0.46, metal=0.72))
    F.register_material("fp_jetty_rope", F.vertex_material("fp_jetty_rope", rough=0.93, double_sided=True))
    F.register_material("fp_jetty_snow", F.vertex_material("fp_jetty_snow", rough=0.52, coat=0.18))
    F.register_material("fp_jetty_wetwood", F.vertex_material("fp_jetty_wetwood", rough=0.74, coat=0.08))
    F.register_material("fp_jetty_lantern_glow", F.vertex_material("fp_jetty_lantern_glow", rough=0.22, double_sided=True, emission=(1.0, 0.48, 0.15), emit_strength=9.0))

    wood = F.batch("fp_jetty_timber", "Weathered_Timber", smooth=False, uv=(1.0, 1.0))
    wood_round = F.batch("fp_jetty_timber", "Crooked_Piles", smooth=True, uv=(1.0, 1.0))
    iron = F.batch("fp_jetty_iron", "Wrought_Iron", smooth=True)
    nails = F.batch("fp_jetty_iron", "Forged_Nail_Heads", smooth=False)
    rope = F.batch("fp_jetty_rope", "Hemp_Ropes", smooth=True)
    snow = F.batch("fp_jetty_snow", "Snow_Drifts", smooth=True)
    wet = F.batch("fp_jetty_wetwood", "Mooring_Bitts", smooth=True)
    glow = F.batch("fp_jetty_lantern_glow", "Lantern_Glass", smooth=False)

    r = rng
    iron_dark = srgb("#24282d")
    iron_mid = srgb("#3b4148")
    iron_edge = srgb("#596168")
    rust = srgb("#6a4630")
    snow_hi = srgb("#f4f8fb")
    snow_lo = srgb("#b5d0e0")
    snow_mid = srgb("#dbe9f2")
    rope_cols = [srgb("#9a805b"), srgb("#b0956c"), srgb("#8a7352"), srgb("#a78b62"), srgb("#c0a67c")]
    wet_dark = srgb("#2a211b")
    wet_mid = srgb("#493b2e")
    wet_light = srgb("#6b5a48")

    # ================================================================ DECK ===
    B.set_collection("01_Deck_Planks")
    # fourteen lanes of varying widths across 5.6 m with open joints
    gap = 0.014
    raw = [r.uniform(0.86, 1.15) for _ in range(14)]
    scale = (5.6 - gap * 13) / sum(raw)
    widths = [w * scale for w in raw]
    y = -2.8
    lanes = []
    for wi, w in enumerate(widths):
        lanes.append((y + w * 0.5, w))
        y += w + gap
    joist_x = [-31.2 + 2.0 * i for i in range(32)]
    plank_records = []
    for li, (yc, w) in enumerate(lanes):
        # stagger butt joints per lane; each segment is its own hand-shaped board
        x0 = -HALF_L
        cuts = []
        while x0 < HALF_L - 0.05:
            ln = r.uniform(4.6, 8.8)
            if HALF_L - (x0 + ln) < 3.6:
                ln = HALF_L - x0
            cuts.append((x0, min(HALF_L, x0 + ln)))
            x0 += ln
        for si, (xa, xb) in enumerate(cuts):
            jit = 0.012 if si not in (0, len(cuts) - 1) else 0.0
            xa2 = xa + (jit if si > 0 else r.uniform(0.0, 0.008))
            xb2 = xb - (jit if si < len(cuts) - 1 else r.uniform(0.0, 0.008))
            h = r.uniform(0.074, 0.102)
            dz = r.uniform(-0.012, 0.014) + (0.006 if li in (3, 10) else 0.0)
            sag = r.uniform(-0.011, 0.009)
            warp = r.uniform(-0.014, 0.014)
            twist = math.radians(r.uniform(-1.8, 1.8))
            ydrift = r.uniform(-0.015, 0.015)
            wvar = r.uniform(-0.035, 0.035)
            # cupped / worn-board profile with chamfered hand-hewn edges
            ch = r.uniform(0.011, 0.018)
            st = [0.0, 0.14, 0.32, 0.52, 0.72, 0.88, 1.0]
            rings = []
            tiles_u, tiles_v = 0.95, 1.25
            uoff = r.uniform(0, 1)
            voff = r.uniform(0, 1)
            top_at_mid = {}
            for sj, s in enumerate(st):
                x = xa2 + (xb2 - xa2) * s
                top = DECK_Z + dz + sag * math.sin(PI * s) + warp * (s - 0.5) + 0.0035 * math.sin(s * 13 + li)
                zc = top - h * 0.5
                ww = w + wvar * (0.25 + 0.75 * s)
                yy = yc + ydrift * (s - 0.5)
                ct, sn = math.cos(twist * (0.4 + 0.6 * s)), math.sin(twist * (0.4 + 0.6 * s))
                # slightly crowned top: outer edges worn lower by 5-9 mm
                prof = [(-ww / 2 + ch, -h / 2), (ww / 2 - ch, -h / 2), (ww / 2 - ch * 0.35, -h / 2 + ch * 0.35), (ww / 2, -h / 2 + ch),
                        (ww / 2, h / 2 - ch - 0.004), (ww / 2 - ch * 0.42, h / 2 - ch * 0.34 - 0.003), (ww / 2 - ch, h / 2),
                        (ww * 0.22, h / 2 + 0.0022), (0, h / 2 + 0.0035), (-ww * 0.22, h / 2 + 0.0022),
                        (-ww / 2 + ch, h / 2), (-ww / 2 + ch * 0.42, h / 2 - ch * 0.34 - 0.003), (-ww / 2, h / 2 - ch - 0.004),
                        (-ww / 2, -h / 2 + ch), (-ww / 2 + ch * 0.35, -h / 2 + ch * 0.35)]
                # reorder profile CCW in (a=Y, b=Z): starting bottom-left going +Y along bottom, up right, -Y top, down left
                prof = prof[:13]
                ring = []
                perim = [0.0]
                for k in range(len(prof)):
                    a0, b0 = prof[k]
                    a1, b1 = prof[(k + 1) % len(prof)]
                    perim.append(perim[-1] + math.hypot(a1 - a0, b1 - b0))
                # fix profile order: current list bottom-left ... right top ... top left ... down left is CCW? bottom goes +Y then right up then top goes -Y yes CCW.
                for k, (a, b) in enumerate(prof):
                    yp = yy + a * ct - b * sn
                    zp = zc + a * sn + b * ct
                    ring.append(wood.v((x, yp, zp), (1, 1, 1), (perim[k] / tiles_u + uoff, x / tiles_v + voff)))
                rings.append(ring)
                top_at_mid[s] = top
            m = len(prof)
            for sj in range(len(rings) - 1):
                r0, r1 = rings[sj], rings[sj + 1]
                for k in range(m):
                    k2 = (k + 1) % m
                    wood.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
            # end caps as fans using separate uv vertices
            for endj, (x, ring, top) in enumerate(((xa2, rings[0], DECK_Z + dz - sag * 0.0 + warp * -0.5), (xb2, rings[-1], DECK_Z + dz + warp * 0.5))):
                zc = top - h * 0.5
                ids = []
                for (a, b) in prof:
                    ct, sn = math.cos(twist * (0.4 if endj == 0 else 1.0)), math.sin(twist * (0.4 if endj == 0 else 1.0))
                    ids.append(wood.v((x, yc + a * ct - b * sn, zc + a * sn + b * ct), (1, 1, 1), (a / tiles_u + uoff, b / tiles_v + voff)))
                ci = wood.v((x, yc, zc), (1, 1, 1), (0.5, 0.5))
                for k in range(m):
                    k2 = (k + 1) % m
                    wood.faces.append((ids[k], ids[k2], ci) if endj == 1 else (ids[k2], ids[k], ci))
            plank_records.append((li, xa2, xb2, yc, w, DECK_Z + dz, h))
            # forged iron nails on every joist crossed by this board
            for jx in joist_x:
                if xa2 + 0.10 < jx < xb2 - 0.10:
                    for ns in (-1, 1):
                        # some boards only spiked at one edge due to split ends
                        if r.random() < 0.035:
                            continue
                        ny = yc + ns * w * r.uniform(0.25, 0.33)
                        nx = jx + r.uniform(-0.012, 0.012)
                        nz = DECK_Z + dz + sag * math.sin(PI * (nx - xa2) / (xb2 - xa2)) + warp * ((nx - xa2) / (xb2 - xa2) - 0.5) + 0.0075
                        nr = r.uniform(0.012, 0.017)
                        c1 = vary(iron_dark, r, 0.1)
                        c2 = vary(rust if r.random() < 0.4 else iron_mid, r, 0.12)
                        F.add_lathe(nails, [(nr * 0.94, 0.0), (nr, 0.0065), (0.0, 0.0105)], 6, (nx, ny, nz), cols=[c1, c2, c2], start=r.uniform(0, 1))

    # ========================================================== SUBSTRUCTURE ==
    B.set_collection("02_Stringers_Joists_Braces")
    frame = wood  # same textured timber batch (non-smooth chamfered beams)
    wood_offset_counter = [0]
    # three heavy longitudinal stringers, made from scarfed timbers with slight camber
    for yi, sy in enumerate((-2.12, 0.04, 2.12)):
        cuts = [-31.85, -20.4, -8.2, 4.1, 15.9, 24.7, 31.85]
        for ci in range(len(cuts) - 1):
            xa, xb = cuts[ci], cuts[ci + 1]
            dz = r.uniform(-0.014, 0.012)
            sag = r.uniform(-0.02, 0.015)
            F.add_prism(frame, (xa, sy, 0.262 + dz), (xb, sy + r.uniform(-0.025, 0.025), 0.262 + dz + sag), r.uniform(0.245, 0.285), r.uniform(0.285, 0.315), 0.036, uv_tile=(0.85, 1.3), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
    # cross joists every two metres, individually split / skewed / crowned
    for ji, jx in enumerate(joist_x):
        skew = r.uniform(-0.035, 0.035)
        yy0, yy1 = -2.93 + r.uniform(-0.03, 0.03), 2.93 + r.uniform(-0.03, 0.03)
        zc = 0.320 + r.uniform(-0.006, 0.008)
        F.add_prism(frame, (jx + skew, yy0, zc), (jx - skew * 0.6, yy1, zc + r.uniform(-0.01, 0.01)), r.uniform(0.158, 0.19), r.uniform(0.195, 0.225), 0.027, uv_tile=(0.62, 0.95), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
        # crooked cleats / blocking pieces on alternate joists
        if ji % 2 == 0:
            for sy in (-1.3, 1.36):
                F.add_prism(frame, (jx, sy - 0.15, 0.205), (jx + 0.012, sy + 0.15, 0.205 + r.uniform(-0.006, 0.006)), 0.19, 0.086, 0.015, uv_tile=(0.5, 0.64), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
    # side waling timbers under the deck edges
    for sy in (-1, 1):
        for ci in range(6):
            xa = -31.55 + ci * 10.52
            xb = xa + 10.52 + 0.08
            F.add_prism(frame, (xa, sy * 2.79, 0.115 + r.uniform(-0.02, 0.015)), (xb, sy * 2.79 + r.uniform(-0.03, 0.03), 0.115 + r.uniform(-0.045, 0.02)), 0.17, 0.21, 0.025, uv_tile=(0.56, 1.15), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
    # bent positions and pile records
    bents = [-30.4, -22.8, -15.2, -7.6, 0.0, 7.6, 15.2, 22.8, 30.4]
    piles = []
    for bi, bx in enumerate(bents):
        for side in (-1, 1):
            # below-deck transverse X-braces in every bent
            ya, yb = side * 2.68, -side * 2.68
            z_low, z_high = 0.035 + r.uniform(-0.05, 0.04), 0.315
            # lower crossing pair (below origin)
            F.add_prism(frame, (bx - 0.14 * side, -2.68, -1.62 + r.uniform(-0.13, 0.12)), (bx + 0.13 * side, 2.68, 0.12 + r.uniform(-0.07, 0.06)), 0.118, 0.096, 0.021, uv_tile=(0.5, 1.05), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
        F.add_prism(frame, (bx - 0.11, -2.68, -0.52 + r.uniform(-0.1, 0.08)), (bx + 0.11, 2.68, 0.20 + r.uniform(-0.06, 0.05)), 0.11, 0.085, 0.02, uv_tile=(0.5, 1.05), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
    # longitudinal side diagonals between adjacent bents (alternating direction)
    for bi in range(len(bents) - 1):
        xa, xb = bents[bi], bents[bi + 1]
        for side in (-1, 1):
            if (bi + (0 if side > 0 else 1)) % 2 == 0:
                p0, p1 = (xa + 0.1, side * 2.785, -0.95 + r.uniform(-0.08, 0.08)), (xb - 0.1, side * 2.785, 0.20)
            else:
                p0, p1 = (xa + 0.1, side * 2.80, 0.20), (xb - 0.1, side * 2.785, -0.95 + r.uniform(-0.08, 0.08))
            F.add_prism(frame, p0, p1, 0.102, 0.082, 0.018, uv_tile=(0.46, 1.1), up=(0, 0, 1), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))

    # ================================================================= PILES ==
    B.set_collection("03_Log_Piles_Ironwork")
    for bi, bx in enumerate(bents):
        for side in (-1, 1):
            ybase = side * 2.69
            botz = -3.22 + r.uniform(-0.1, 0.06)
            topz = 1.045 + r.uniform(-0.055, 0.075)
            rbot, rtop = r.uniform(0.19, 0.228), r.uniform(0.158, 0.188)
            # genuine per-pile crookedness
            leanx, leany = r.uniform(-0.12, 0.12), r.uniform(-0.09, 0.09)
            ph1, ph2 = r.uniform(0, TAU), r.uniform(0, TAU)
            nring = 11
            pts, rad = [], []
            for k in range(nring):
                t = k / (nring - 1)
                z = botz + (topz - botz) * t
                px = bx + leanx * math.sin(t * PI * 0.95) + 0.03 * math.sin(t * 5.0 + ph1)
                py = ybase + leany * math.sin(t * PI) + 0.025 * math.sin(t * 4.3 + ph2)
                pts.append((px, py, z))
                rad.append(rbot + (rtop - rbot) * t ** 0.78 + 0.012 * math.sin(t * 13 + ph1) + 0.008 * math.sin(t * 21 + ph2))
            F.add_tube(wood_round, pts, rad, 10, closed=False, cap=True, uv_tile=(0.72, 1.15),
                       radial=lambda a, j, n, ii=bi * 2 + (0 if side < 0 else 1): 1.0 + 0.055 * math.cos(3 * a + j * 0.42 + ii) + 0.02 * math.sin(5 * a + j * 0.6), twist=0.028)
            tx, ty, tz = pts[-1]
            rr = rad[-1]
            piles.append(dict(bx=bx, side=side, x=tx, y=ty, top=topz, rad=rr, bot=botz))
            # wrought iron bands hammered round the pile
            for bz, major, minor in ((0.045, 0.224, 0.024), (0.112, 0.222, 0.017), (topz - 0.12, rr + 0.014, 0.022)):
                # interpolate pile centre/radius at band height
                tt = max(0.0, min(1.0, (bz - botz) / (topz - botz)))
                f = tt * (nring - 1)
                j = min(nring - 2, int(f))
                cx = pts[j][0] * (1 - (f - j)) + pts[j + 1][0] * (f - j)
                cy = pts[j][1] * (1 - (f - j)) + pts[j + 1][1] * (f - j)
                cr = rad[j] * (1 - (f - j)) + rad[j + 1] * (f - j) + 0.012
                cols = [vary(iron_dark, r, 0.12), vary(iron_mid, r, 0.1), vary(iron_edge, r, 0.1)]
                # main flat band as short lathed sleeve
                F.add_lathe(iron, [(cr + 0.018, bz - minor * 0.82), (cr + 0.030, bz - minor * 0.5), (cr + 0.032, bz), (cr + 0.030, bz + minor * 0.5), (cr + 0.018, bz + minor * 0.82)], 12, (cx, cy, 0.0), cols=[cols[0], cols[1], cols[2], cols[1], cols[0]])
                # raised rivet ring lip
                F.add_torus(iron, (cx, cy, bz + minor * 0.36), cr + 0.032, 0.010, cols[1], segs=12, sides=4)
                # rivets spaced around band
                for q in range(6):
                    aq = TAU * q / 6 + ph1
                    F.add_lathe(iron, [(0.021, 0.0), (0.017, 0.012), (0.0, 0.019)], 5, (cx + math.cos(aq) * (cr + 0.035), cy + math.sin(aq) * (cr + 0.035), bz - 0.002), cols=[cols[0], cols[2], cols[2]])
            # domed forged pile cap with acorn finial and rivet studs
            prof = [(rr + 0.004, 0.0), (rr + 0.030, 0.022), (rr + 0.034, 0.052), (rr * 0.94, 0.082), (rr * 0.62, 0.105), (rr * 0.34, 0.112), (rr * 0.22, 0.142), (rr * 0.36, 0.168), (rr * 0.25, 0.198), (0.0, 0.222)]
            ccols = [iron_dark, iron_mid, iron_edge, iron_edge, iron_mid, iron_mid, iron_edge, iron_mid, iron_dark, iron_dark]
            # add_lathe needs profile bottom -> top; our helper connects independent of order, colours follow profile
            F.add_lathe(iron, prof, 12, (tx, ty, topz), cols=[iron_edge if i in (2, 3, 6) else (iron_mid if i % 2 else iron_dark) for i in range(len(prof))], radial=lambda a, j, n: 1.0 + 0.018 * math.cos(6 * a))
            # small drip / snow resting on cap crown
            # pointed iron pile shoe below the butt
            sx, sy, sz = pts[0]
            rb = rad[0]
            shoe = [(0.0, -0.44), (0.035, -0.36), (rb * 0.72, -0.19), (rb + 0.036, -0.035), (rb + 0.042, 0.04), (rb + 0.018, 0.065)]
            F.add_lathe(iron, shoe, 10, (sx, sy, sz), cols=[iron_dark, iron_mid, iron_mid, iron_edge, iron_edge, iron_dark], radial=lambda a, j, n: 1.0 + 0.03 * math.cos(3 * a))
            # spike collar line
            F.add_torus(iron, (sx, sy, sz + 0.043), rb + 0.04, 0.012, iron_mid, segs=10, sides=4)

    # ====================================================== MOORING BITTS =====
    B.set_collection("04_Mooring_Bitts_Ropes")
    bitts = [(-27.2, 2.14), (-27.2, -2.14), (-13.6, 2.14), (-13.6, -2.14), (1.4, 2.14), (1.4, -2.14), (11.2, 2.14), (11.2, -2.14), (24.6, 2.14), (24.6, -2.14)]
    # choose eight well-spaced bitts
    bitts = [(-27.2, 2.14), (-27.2, -2.14), (-13.6, 2.14), (-5.0, -2.14), (1.4, 2.14), (11.2, -2.14), (24.6, 2.14), (24.6, -2.14)]
    for bi, (bx, by) in enumerate(bitts):
        basez = DECK_Z + r.uniform(-0.006, 0.008)
        # turned elm bitt profile (radius, height above deck)
        prof = [(0.0, 0.0), (0.205, 0.0), (0.205, 0.036), (0.168, 0.060), (0.132, 0.085), (0.118, 0.14), (0.121, 0.30), (0.114, 0.48), (0.108, 0.545), (0.128, 0.572), (0.168, 0.59), (0.182, 0.64), (0.170, 0.70), (0.118, 0.742), (0.050, 0.754), (0.0, 0.758)]
        cc = [wet_dark, wet_dark, wet_mid, wet_mid, wet_mid, wet_light, wet_light, wet_mid, wet_dark, wet_dark, wet_mid, wet_light, wet_mid, wet_dark, wet_dark, wet_dark]
        # weather/grime toward base
        cols = []
        for j, c in enumerate(cc):
            cols.append(vary(lerp(c, wet_dark, 0.45 if j < 4 else 0.0), r, 0.12))
        F.add_lathe(wet, prof, 14, (bx, by, basez), cols=cols, radial=lambda a, j, n, ii=bi: 1.0 + 0.018 * math.sin(3 * a + j * 1.7 + ii) + (0.015 if j in (5, 6, 7) else 0.0) * math.sin(2 * a + ii))
        # iron straps around foot and neck
        for bz, maj in ((0.115, 0.133), (0.535, 0.124), (0.605, 0.165)):
            F.add_torus(iron, (bx, by, basez + bz), maj, 0.017, vary(iron_mid, r, 0.1), segs=16, sides=6)
        # small nail studs on the cap band
        for q in range(4):
            aq = TAU * q / 4 + bi * 0.6
            F.add_lathe(nails, [(0.013, 0.0), (0.011, 0.006), (0.0, 0.009)], 5, (bx + math.cos(aq) * 0.162, by + math.sin(aq) * 0.162, basez + 0.602), cols=[iron_dark, iron_mid, iron_mid])
        # hemp rope coils: some bitts are heavily wrapped, others hold deck coils
        heavy = bi in (0, 2, 5, 6)
        if heavy:
            turns = r.randint(4, 6)
            rad_maj = 0.128 + r.uniform(0.0, 0.008)
            for q in range(turns):
                zq = basez + 0.205 + q * 0.043 + r.uniform(-0.006, 0.006)
                colq = vary(r.choice(rope_cols), r, 0.1)
                # torus with slight irregular ellipse and wobble along rope
                F.add_torus(rope, (bx + r.uniform(-0.004, 0.004), by + r.uniform(-0.004, 0.004), zq), rad_maj + r.uniform(-0.004, 0.006), 0.029, colq, segs=16, sides=6, tilt=None)
            # free rope tail curling from coil down to deck and into a loose loop
            st = V((bx + 0.16, by - 0.02, basez + 0.245))
            tail = []
            for q in range(14):
                t = q / 13
                ang = -0.4 + t * 4.1
                rr = 0.15 + 0.36 * t
                tail.append(V((bx + 0.16 + math.cos(ang) * rr * 0.9 + 0.25 * t, by - 0.12 + math.sin(ang) * rr + 0.08 * t, basez + 0.028 + 0.225 * (1 - t) ** 2.3)))
            F.add_tube(rope, tail, [0.03] * len(tail), 6, cols=[vary(r.choice(rope_cols), r, 0.08) for _ in tail], cap=True)
        else:
            # two turns + a larger flat coil of rope lying on the deck beside the bitt
            for q in range(2):
                F.add_torus(rope, (bx, by, basez + 0.215 + q * 0.044), 0.131, 0.029, vary(r.choice(rope_cols), r, 0.1), segs=16, sides=6)
            cc = V((bx + r.uniform(-0.32, 0.32), by + r.uniform(-0.25, 0.25), basez + 0.030))
            for q in range(4):
                rmaj = 0.12 + q * 0.042
                colq = vary(r.choice(rope_cols), r, 0.1)
                F.add_torus(rope, (cc.x + r.uniform(-0.008, 0.008), cc.y + r.uniform(-0.008, 0.008), basez + 0.027 + (q % 2) * 0.018), rmaj, 0.028, colq, segs=16, sides=6)
            # loose rope end snaking over the coil into the snow
            ptsq = []
            for q in range(10):
                t = q / 9
                ang = 0.3 + t * 2.9
                ptsq.append(V((cc.x + math.cos(ang) * (0.27 + 0.17 * t), cc.y + math.sin(ang) * (0.25 + 0.20 * t), basez + 0.03 + 0.075 * math.sin(t * PI))) )
            F.add_tube(rope, ptsq, [0.028] * len(ptsq), 6, cols=[vary(r.choice(rope_cols), r, 0.08) for _ in ptsq], cap=True)

    # =================================================== LANTERN POSTS ========
    B.set_collection("05_Lantern_Posts")
    lantern_pos = []
    for pi, (px, side) in enumerate(((-17.4, 1), (15.8, 1))):
        py = side * 2.44
        basez = DECK_Z + 0.0
        # substantial tarred timber post with a chamfer and a slightly tapered top
        F.add_prism(wood, (px, py, basez - 0.02), (px + 0.015, py + 0.008, basez + 3.10), 0.155, 0.155, 0.024, uv_tile=(0.34, 0.8), up=(0, 1, 0), uv_offset=(r.uniform(0, 1), r.uniform(0, 1)))
        # post foot: forged iron boot with corner straps and bolts
        F.add_lathe(iron, [(0.165, 0.0), (0.172, 0.026), (0.163, 0.12), (0.152, 0.135), (0.118, 0.138)], 4, (px, py, basez - 0.012), cols=[iron_dark, iron_mid, iron_mid, iron_edge, iron_dark], start=PI / 4)
        for zz, rr in ((basez + 0.27, 0.118), (basez + 2.86, 0.126)):
            # iron straps as square-ish tori
            F.add_torus(iron, (px + 0.004, py + 0.002, zz), rr, 0.016, iron_mid, segs=4, sides=6, start=PI / 4)
        # decorative iron finial/spike above the post
        F.add_lathe(iron, [(0.128, 0.0), (0.144, 0.022), (0.112, 0.055), (0.060, 0.08), (0.042, 0.12), (0.07, 0.16), (0.036, 0.22), (0.012, 0.30), (0.0, 0.34)], 10, (px + 0.015, py + 0.008, basez + 3.085), cols=[iron_dark, iron_mid, iron_edge, iron_mid, iron_mid, iron_edge, iron_mid, iron_dark, iron_dark])
        # snow pillowed on the lantern bracket top near post handled with drifts below
        # forged swan-neck bracket reaching out over the deck (-Y)
        arm_z = basez + 2.965
        ay = py - side * 0.07
        arm = [V((px, py - side * 0.08, arm_z)), V((px, py - side * 0.18, arm_z + 0.07)), V((px, py - side * 0.36, arm_z + 0.125)), V((px, py - side * 0.55, arm_z + 0.13)), V((px, py - side * 0.66, arm_z + 0.095)), V((px, py - side * 0.70, arm_z + 0.03)), V((px, py - side * 0.64, arm_z - 0.012)), V((px, py - side * 0.58, arm_z + 0.025))]
        arm = F.catmull(arm, 2)
        F.add_tube(iron, arm, [0.037 * (1 - 0.6 * i / len(arm)) + 0.008 for i in range(len(arm))], 7, cols=[vary(iron_mid, r, 0.08) for _ in arm], cap=True)
        # lower curved brace and scroll
        brace = [V((px, py - side * 0.082, arm_z - 0.46)), V((px, py - side * 0.17, arm_z - 0.34)), V((px, py - side * 0.33, arm_z - 0.16)), V((px, py - side * 0.46, arm_z + 0.045)), V((px, py - side * 0.47, arm_z + 0.10))]
        brace = F.catmull(brace, 2)
        F.add_tube(iron, brace, [0.027 - 0.014 * i / len(brace) for i in range(len(brace))], 6, cols=[iron_mid] * len(brace), cap=True)
        scroll = [V((px, py - side * 0.27, arm_z - 0.25)), V((px, py - side * 0.225, arm_z - 0.17)), V((px, py - side * 0.16, arm_z - 0.15)), V((px, py - side * 0.12, arm_z - 0.205)), V((px, py - side * 0.16, arm_z - 0.245)), V((px, py - side * 0.20, arm_z - 0.22))]
        scroll = F.catmull(scroll, 2)
        F.add_tube(iron, scroll, [0.014] * len(scroll), 5, cols=[iron_edge] * len(scroll), cap=True)
        # hanging hook and chain links
        hook_x, hook_y = px, py - side * 0.55
        top_attach = arm_z + 0.13
        lant_top = basez + 2.50
        F.add_torus(iron, (hook_x, hook_y, top_attach - 0.035), 0.030, 0.009, iron_edge, segs=10, sides=4, axis="X")
        # chain links alternating orientation from arm down to lantern ring
        zc = top_attach - 0.07
        li = 0
        while zc > lant_top + 0.10:
            F.add_torus(iron, (hook_x, hook_y, zc), 0.032, 0.008, vary(iron_mid if li % 2 else iron_edge, r, 0.08), segs=8, sides=4, axis="X" if li % 2 else "Y")
            zc -= 0.048
            li += 1
        F.add_tube(iron, [(hook_x, hook_y, top_attach - 0.055), (hook_x, hook_y, lant_top + 0.185)], [0.011, 0.011], 5, cols=[iron_edge, iron_edge], cap=False)
        # lantern: forged iron crown and base, six ribbed glass panes glowing warm
        lx, ly = hook_x, hook_y
        crown = [(0.0, 0.242), (0.045, 0.228), (0.075, 0.175), (0.135, 0.125), (0.205, 0.065), (0.228, 0.025), (0.218, 0.012), (0.165, 0.0), (0.152, -0.035), (0.105, -0.020), (0.0, -0.012)]
        # bottom -> top ordering for crown lathe: build reversed
        crown = list(reversed(crown))
        F.add_lathe(iron, crown, 8, (lx, ly, lant_top), cols=[iron_dark, iron_mid, iron_edge, iron_mid, iron_edge, iron_mid, iron_mid, iron_edge, iron_mid, iron_dark, iron_dark][:len(crown)], radial=lambda a, j, n: 1.0 + 0.04 * math.cos(4 * a))
        # top hanging finial / loop
        F.add_torus(iron, (lx, ly, lant_top + 0.275), 0.037, 0.012, iron_mid, segs=12, sides=5, axis="X")
        F.add_lathe(iron, [(0.0, 0.0), (0.035, 0.028), (0.050, 0.07), (0.026, 0.105), (0.0, 0.13)], 8, (lx, ly, lant_top + 0.165), cols=[iron_mid, iron_mid, iron_edge, iron_mid, iron_edge])
        # glass: bulging hexagonal hurricane chimney, faceted emission panes
        glass_prof = [(0.108, -0.305), (0.160, -0.275), (0.182, -0.14), (0.170, -0.05), (0.142, -0.012)]
        gcols = [srgb("#ff9d45"), srgb("#ffbe63"), srgb("#ffd27f"), srgb("#ffb55c"), srgb("#ff9a3e")]
        F.add_lathe(glow, glass_prof, 6, (lx, ly, lant_top), cols=gcols, start=PI / 6)
        # bottom base tray and six vertical ribs with tiny finial feet
        basep = [(0.0, -0.365), (0.065, -0.358), (0.155, -0.335), (0.192, -0.302), (0.196, -0.288), (0.165, -0.278), (0.142, -0.285), (0.0, -0.295)]
        F.add_lathe(iron, basep, 8, (lx, ly, lant_top), cols=[iron_dark, iron_mid, iron_edge, iron_mid, iron_mid, iron_mid, iron_dark, iron_dark], radial=lambda a, j, n: 1.0 + 0.035 * math.cos(4 * a))
        for kq in range(6):
            aq = PI / 6 + TAU * kq / 6
            dx, dy = math.cos(aq), math.sin(aq)
            # rib follows glass silhouette, proud of it by 8 mm
            ribpts = [(0.152, -0.318), (0.193, -0.280), (0.202, -0.145), (0.190, -0.052), (0.163, -0.012)]
            rp = [(lx + dx * rr, ly + dy * rr, lant_top + zz) for rr, zz in ribpts]
            F.add_tube(iron, rp, 0.0135, 5, cols=[iron_dark, iron_mid, iron_mid, iron_mid, iron_edge], cap=True)
            # warm pane glints as tiny brass/iron rivets at rib foot
            F.add_lathe(iron, [(0.021, 0.0), (0.018, 0.012), (0.0, 0.019)], 6, (lx + dx * 0.192, ly + dy * 0.192, lant_top - 0.292), cols=[iron_dark, iron_edge, iron_edge])
        # cross guard bars on the crown
        for kq in range(3):
            aq = TAU * kq / 6 + PI / 6
            p1 = (lx - math.cos(aq) * 0.196, ly - math.sin(aq) * 0.196, lant_top + 0.050)
            p2 = (lx + math.cos(aq) * 0.196, ly + math.sin(aq) * 0.196, lant_top + 0.050)
            F.add_tube(iron, [p1, (lx, ly, lant_top + 0.108), p2], [0.012, 0.014, 0.012], 5, cols=[iron_mid, iron_edge, iron_mid], cap=True)
        lantern_pos.append((lx, ly, lant_top - 0.14))

    # ============================================================ SNOW DRIFTS ==
    B.set_collection("06_Snow_Accumulation")

    def drift(cx, cy, rx, ry, hz, ang=0.0, seg=11, zbase=DECK_Z + 0.012, col=None):
        """Sculpted low-poly wind-drift: irregular footprint, three rising rings and a soft peak."""
        ca, sa = math.cos(ang), math.sin(ang)
        rings = []
        phases = [r.uniform(0, TAU) for _ in range(3)]
        # heights and radii: outer lip, shoulder, crown
        for rr, zz, wob in ((1.0, 0.0, 0.22), (0.82, 0.38, 0.18), (0.52, 0.78, 0.12), (0.0, 1.0, 0.0)):
            if rr == 0.0:
                px = cx + rx * 0.10 + r.uniform(-1, 1) * rx * 0.12
                py = cy + ry * 0.08 + r.uniform(-1, 1) * ry * 0.12
                ids_c = snow.v((px, py, zbase + hz * zz), col or snow_hi, (0.5, 0.5))
                rings.append([ids_c])
                continue
            ring = []
            for k in range(seg):
                a = TAU * k / seg
                noise = 1.0 + wob * math.sin(3 * a + phases[0]) + wob * 0.55 * math.sin(5 * a + phases[1]) + wob * 0.32 * math.sin(8 * a + phases[2])
                lx = math.cos(a) * rx * rr * noise
                ly = math.sin(a) * ry * rr * noise * (1.0 + 0.15 * math.sin(a + phases[1]))
                px = cx + lx * ca - ly * sa
                py = cy + lx * sa + ly * ca
                z = zbase + hz * zz * (1.0 + 0.22 * math.sin(k * 1.7 + phases[0]))
                cc = lerp(col or snow_hi, snow_lo, max(0.0, 0.36 - zz * 0.30))
                ring.append(snow.v((px, py, z), cc, (0.5 + 0.5 * math.cos(a) * rr, 0.5 + 0.5 * math.sin(a) * rr)))
            rings.append(ring)
        # rings order outer -> crown -> center
        for j in range(len(rings) - 1):
            r0, r1 = rings[j], rings[j + 1]
            for k in range(seg):
                k2 = (k + 1) % seg
                if len(r1) == 1:
                    snow.faces.append((r0[k], r0[k2], r1[0]))
                else:
                    snow.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
        # underside closing fan (outward/down), so drift is watertight from low angle
        if len(rings[0]) > 1:
            cbot = snow.v((cx, cy, zbase - 0.004), snow_lo, (0.5, 0.5))
            r0 = rings[0]
            for k in range(seg):
                snow.faces.append((r0[(k + 1) % seg], r0[k], cbot))

    # windrows hugging the leeward side of bitts and piles, plus scattered thin drifts along boards
    for (bx, by) in bitts:
        side = 1 if by > 0 else -1
        drift(bx + r.uniform(-0.28, 0.28), by + side * r.uniform(0.12, 0.28), r.uniform(0.38, 0.62), r.uniform(0.16, 0.26), r.uniform(0.045, 0.085), ang=r.uniform(-0.3, 0.3), seg=10)
    for p in piles:
        # snow lip where the pile meets the deck edge
        drift(p["x"] + r.uniform(-0.05, 0.05), p["y"] - p["side"] * 0.26, r.uniform(0.34, 0.52), r.uniform(0.20, 0.30), r.uniform(0.035, 0.075), ang=r.uniform(-0.4, 0.4), seg=10)
    # sparse elongated snow fingers lying in the hollows of the board surface
    for k in range(42):
        cx = r.uniform(-31.2, 31.2)
        # more accumulation toward edges, some wind streaks across center
        if r.random() < 0.68:
            cy = r.choice((-1, 1)) * r.uniform(1.85, 2.76)
            rx = r.uniform(0.35, 1.65)
            ry = r.uniform(0.09, 0.25)
        else:
            cy = r.uniform(-2.2, 2.2)
            rx = r.uniform(0.35, 1.25)
            ry = r.uniform(0.05, 0.13)
        drift(cx, cy, rx, ry, r.uniform(0.018, 0.052), ang=r.uniform(-0.12, 0.12), seg=9, col=r.choice([snow_hi, snow_mid, snow_hi]))
    # snow on top of lantern post finials and bracket arms (small caps)
    for (px, side) in ((-17.4, 1), (15.8, 1)):
        py = side * 2.44
        drift(px + 0.015, py + 0.008, 0.105, 0.10, 0.038, ang=0.3, seg=9, zbase=DECK_Z + 3.298)
    # tiny snow clumps on pile cap tops
    for p in piles:
        if r.random() < 0.72:
            drift(p["x"], p["y"], r.uniform(0.09, 0.145), r.uniform(0.085, 0.13), r.uniform(0.018, 0.042), ang=r.uniform(0, 3), seg=8, zbase=p["top"] + 0.195)

    # ---------------------------------------------------------- save/export
    B.set_collection("99_Export")
    for _key, _b in F.BATCHES.items():
        print("BATCHTRIS", _b.name, sum(len(f) - 2 for f in _b.faces), flush=True)
    F.flush_all()
    st = B.asset_stats()
    print("SOURCE_TRIS", NAME, st["triangles"], st["size_xyz"], st["bounds_blender_min"], st["bounds_blender_max"], flush=True)
    B.save_source(NAME)
    exp, out = B.export_glb(NAME)
    exp["source_stats"] = {k: st[k] for k in ("triangles", "vertices", "bounds_blender_min", "bounds_blender_max", "size_xyz")}
    exp["design"] = "Weathered 64 m timber ice pier: 14 warped deck boards, 3 stringers, 32 joists, 18 log piles on 9 braced bents, forged ironwork, 8 rope-wrapped mooring bitts, 2 glowing lantern posts, snow drifts."
    exp["alignment"] = {"length_x": 64.0, "deck_width_boards": 5.6, "overall_width_with_bitts": 6.0, "deck_top_z": DECK_Z, "deck_top_measured_max": max(p[5] for p in plank_records), "pile_bottom_z": min(p["bot"] for p in piles) - 0.44, "lantern_emitters": [[round(a, 3), round(b, 3), round(c, 3)] for a, b, c in lantern_pos]}
    B.write_stats(NAME, exp)
    print("EXPORT", NAME, exp["triangles"], exp["glb_bytes"], exp["size_xyz"], flush=True)
    if render:
        scene = bpy.context.scene
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        # warm practical lights at lanterns (render-only; not exported to GLB)
        stage = bpy.data.collections.get("STAGE_PREVIEW_ONLY")
        # stage doesn't exist yet; create lights in scene after staging would be too late, B.stage_and_render
        # links its own stage before rendering, so pre-create the collection with the same name
        if stage is None:
            stage = bpy.data.collections.new("STAGE_PREVIEW_ONLY")
            scene.collection.children.link(stage)
        for (lx, ly, lz) in lantern_pos:
            ld = bpy.data.lights.new("lantern_practical", "POINT")
            ld.energy = 95.0
            ld.color = (1.0, 0.56, 0.24)
            ld.shadow_soft_size = 0.22
            lo = bpy.data.objects.new("lantern_practical", ld)
            lo.location = (lx, ly, lz)
            stage.objects.link(lo)
        # Note: B.stage_and_render creates another collection with the same name; Blender suffixes it.
        views = [
            {"name": "hero", "pos": (-42.5, -24.5, 8.8), "target": (-5.0, 0.2, 0.55), "lens": 34, "samples": 28},
            {"name": "detail", "pos": (-15.6, -7.4, 2.55), "target": (-17.0, 1.0, 1.30), "lens": 42, "samples": 26},
            {"name": "deck_view", "pos": (-29.0, -1.45, 2.35), "target": (8.0, 0.2, 0.75), "lens": 38, "samples": 26},
        ]
        if only_hero:
            views = views[:1]
        B.stage_and_render(NAME, views, ground_color=(0.55, 0.66, 0.74), sky=(0.38, 0.49, 0.64), sun_color=(1.0, 0.80, 0.64), sun_energy=2.6, ground_size=260, ground_z=-0.01, exposure=0.35)
    return exp


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build(render="render" in argv or "heroonly" in argv or not argv, only_hero="heroonly" in argv)
