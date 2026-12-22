"""Phase 4 Ice pool repair: Phase4_IcePoolShoreA / Phase4_IcePoolShoreB.

Two authored irregular bank clusters that break the flat pool rim: snow-capped dark
glacial boulders on a drift bank, low layered ice-shelf ledges protruding pool-side
(+Y), wind-packed snow drifts, embedded frosted logs and straw sedge tussocks.
Ground origin (0,0,0); roughly 8-9 m across X, 5 m deep Y, ~1.5-2.0 m tall.

Run: blender.exe -b -P ice_pool_shores.py -- [A|B|both] [norender]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import ice_pool_common as C  # noqa: E402
from ice_pool_common import (TAU, PI, srgb, lerp, clamp, smoothstep, n2, fbm, ridged, batch,
                             add_blob, add_tube, catmull)  # noqa: E402
import atlas_bench as B  # noqa: E402

SH = dict(
    rock_dark=srgb("#18232d"), rock_mid=srgb("#2c3f4e"), rock_light=srgb("#537083"), rock_cool=srgb("#223747"),
    rock_vein=srgb("#8aa3b0"), rock_warm=srgb("#4a4a4c"),
    snow=srgb("#f3f9fb"), snow_shade=srgb("#b9d5e6"), snow_deep=srgb("#8ab6d0"),
    ice_deep=srgb("#0d4660"), ice_teal=srgb("#1e819c"), ice_turq=srgb("#44afc2"), ice_pale=srgb("#a6dbe5"),
    ice_white=srgb("#e9f6f8"), ice_milk=srgb("#c3e4e9"),
    wood=srgb("#463830"), wood_mid=srgb("#6b594b"), wood_light=srgb("#8b7a6a"), wood_frost=srgb("#c0d2d6"),
    straw=srgb("#bf9c5c"), straw_dark=srgb("#7e6438"), straw_frost=srgb("#e6dcc4"), straw_pale=srgb("#d8c48f"),
    sedge_base=srgb("#a9c7c3"),
)


def _mats():
    C.vertex_material("P4_Shore_Rock", rough=0.82, spec=0.35)
    C.vertex_material("P4_Shore_Snow", rough=0.74, spec=0.35)
    C.vertex_material("P4_Shore_Ice", rough=0.19, coat=0.34, coat_rough=0.08, spec=0.55)
    C.vertex_material("P4_Shore_Wood", rough=0.8, spec=0.3)
    C.vertex_material("P4_Shore_Sedge", rough=0.62, spec=0.3, double_sided=True)


# ---------------------------------------------------------------------------
# builders
# ---------------------------------------------------------------------------
def boulder(rock, snow, cx, cy, cz, rx, ry, rz, seed, subdiv=3, snowcap=True, rot=0.0,
            rough=0.24, freq=1.15, deform=None, cap_scale=1.0):
    rng = random.Random(int(seed * 97) + 3)

    def col_fn(p, d, up_t, radial):
        n = fbm(p.x * 1.05 + seed, p.z * 1.1 + p.y * 0.55, seed, 3)
        c = lerp(SH["rock_dark"], SH["rock_mid"], smoothstep(-0.30, 0.28, n))
        c = lerp(c, SH["rock_light"], smoothstep(0.10, 0.52, n + 0.18 * up_t) * 0.75)
        c = lerp(c, SH["rock_cool"], 0.35 * smoothstep(-0.1, -0.5, n))
        # glacial striation veins
        vein = smoothstep(0.55, 0.78, ridged(p.x * 2.4 + seed, p.y * 2.4 + p.z * 1.7, seed + 3.0, 2))
        c = lerp(c, SH["rock_vein"], vein * 0.28)
        # rime / snow patches settling on upward faces
        sn = smoothstep(0.70, 0.93, up_t + 0.15 * n2(p.x * 2.3 + seed, p.y * 2.3, seed + 5.0))
        c = lerp(c, SH["snow"], sn * 0.88)
        return C.mul(c, 0.94 + 0.10 * n2(p.x * 3.1, p.z * 3.1 + seed, 7.0))

    add_blob(rock, (cx, cy, cz), (rx, ry, rz), SH["rock_mid"], subdiv=subdiv, seed=seed, rough=rough,
             freq=freq, col_fn=col_fn, flat_bottom=-cz - 0.06, smooth=(subdiv >= 3), rot=rot, deform=deform)
    if snowcap:
        sc = rng.uniform(0.60, 0.72)
        srad = (rx * sc * cap_scale, ry * sc * cap_scale, rz * rng.uniform(0.30, 0.38) * cap_scale)
        cz_c = cz + rz * rng.uniform(0.70, 0.76)

        def scol(p, d, up_t, radial):
            nn = n2(p.x * 1.5 + seed, p.y * 1.5, seed + 9.0)
            c = lerp(SH["snow_shade"], SH["snow"], smoothstep(-0.15, 0.55, d.z + 0.18 * nn))
            c = lerp(c, SH["snow_deep"], smoothstep(-0.55, -0.15, d.z) * (1 - smoothstep(-0.15, 0.05, d.z)) * 0.55)
            return C.mul(c, 0.96 + 0.06 * nn)

        add_blob(snow, (cx + rng.uniform(-0.14, 0.14) * rx, cy + rng.uniform(-0.10, 0.10) * ry, cz_c), srad,
                 SH["snow"], subdiv=3, seed=seed + 3.3, rough=0.34, freq=1.9, col_fn=scol, rot=rot * 0.7 + rng.uniform(-0.6, 0.6))


def snow_drift(snow, cx, cy, rx, ry, rz, seed, rot=0.0, subdiv=3, cz=0.0):
    def col_fn(p, d, up_t, radial):
        nn = fbm(p.x * 0.7 + seed, p.y * 0.7, seed + 4.0, 3)
        sway = 1.0 + 0.05 * n2(p.x * 2.2, p.y * 2.2 + seed, 3.0)
        c = lerp(SH["snow_shade"], SH["snow"], smoothstep(-0.25, 0.55, d.z + 0.20 * nn))
        c = lerp(c, SH["snow_deep"], smoothstep(-0.62, -0.2, d.z) * (1 - smoothstep(-0.2, 0.02, d.z)) * 0.6)
        c = lerp(c, SH["snow"], 0.35 * smoothstep(0.15, 0.6, nn + 0.3 * up_t))
        return C.mul(c, sway)

    add_blob(snow, (cx, cy, cz), (rx, ry, rz), SH["snow"], subdiv=subdiv, seed=seed, rough=0.20, freq=1.25,
             col_fn=col_fn, flat_bottom=-cz - 0.035, smooth=True, rot=rot)


SHELF_STRATA = [
    (1.000, 0.00, srgb("#e4f4f6"), srgb("#b4e0e7")),
    (1.016, 0.10, srgb("#63c3d1"), srgb("#3aa9bc")),
    (1.011, 0.22, srgb("#e2f4f5"), srgb("#a9dde5")),
    (1.000, 0.39, srgb("#2e9bb1"), srgb("#1a7d99")),
    (0.985, 0.58, srgb("#bfe6ea"), srgb("#6cc2d0")),
    (0.965, 0.79, srgb("#1c7a94"), srgb("#10556e")),
    (0.940, 1.00, srgb("#124f68"), srgb("#0b3a50")),
]


def shelf_plate(ice_top, ice_side, cx, cy, rx, ry, rot_deg, top_z, seed, sectors=30):
    rng = random.Random(int(seed * 131) + 7)
    harm = [(2, rng.uniform(0.06, 0.13), rng.uniform(0, TAU)), (3, rng.uniform(0.05, 0.10), rng.uniform(0, TAU)),
            (5, rng.uniform(0.03, 0.06), rng.uniform(0, TAU)), (8, rng.uniform(0.015, 0.03), rng.uniform(0, TAU))]
    rot = math.radians(rot_deg)
    ca, sa = math.cos(rot), math.sin(rot)

    def sh(phi):
        return 1.0 + sum(a * math.sin(f * phi + p) for f, a, p in harm)

    def xy(d, phi):
        s = sh(phi) * (1.0 + 0.03 * math.sin(phi * 17.0 + seed))
        lx, ly = d * s * rx * math.cos(phi), d * s * ry * math.sin(phi)
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    def top_h(x, y, d, phi):
        dome = (1.0 - min(1.0, d) ** 1.7)
        return top_z + 0.030 * dome + 0.020 * n2(x * 0.8 + seed, y * 0.8, seed) - 0.024 * smoothstep(0.85, 1.0, d)

    def top_col(x, y, d, phi):
        n = fbm(x * 0.75 + seed, y * 0.75 - seed, seed + 2.0, 3)
        scour = smoothstep(0.05, 0.55, fbm(x * 0.55 + 3.0 * seed, y * 0.42, seed + 6.0, 2))
        c = lerp(SH["ice_pale"], SH["ice_milk"], 0.45 + 0.35 * n)
        c = lerp(c, SH["ice_turq"], scour * 0.72 * (1.0 - 0.40 * smoothstep(0.6, 1.0, d)))
        c = lerp(c, SH["ice_white"], 0.30 * smoothstep(-0.05, 0.5, n))
        c = lerp(c, SH["ice_teal"], 0.22 * smoothstep(0.35, 0.75, n2(x * 1.7 + 9.0, y * 1.1, seed + 8.0)))
        c = lerp(c, SH["snow"], 0.48 * smoothstep(0.16, 0.56, n + 0.25) * smoothstep(0.15, 0.7, 1 - d + 0.2 * n))
        c = lerp(c, SH["ice_white"], smoothstep(0.82, 1.0, d) * 0.50)
        return c

    # ---------------- top surface ----------------
    cidx = ice_top.v((cx, cy, top_h(cx, cy, 0.0, 0.0)), top_col(cx, cy, 0.0, 0.0), (cx * 0.25, cy * 0.25))
    rings_d = [0.30, 0.56, 0.78, 0.92, 1.0]
    prev = None
    for ri, d in enumerate(rings_d):
        cur = []
        for k in range(sectors):
            phi = TAU * (k + (0.5 if ri % 2 else 0.0)) / sectors
            x, y = xy(d, phi)
            cur.append(ice_top.v((x, y, top_h(x, y, d, phi)), top_col(x, y, d, phi), (x * 0.25, y * 0.25)))
        if prev is None:
            for k in range(sectors):
                ice_top.face((cidx, cur[k], cur[(k + 1) % sectors]))
        else:
            for k in range(sectors):
                k2 = (k + 1) % sectors
                ice_top.face((prev[k], cur[k], cur[k2], prev[k2]))
        prev = cur
    # ---------------- layered strata sides ----------------
    ground = -0.10
    for li in range(len(SHELF_STRATA) - 1):
        r0, f0, ct0, cb0 = SHELF_STRATA[li]
        r1, f1, ct1, cb1 = SHELF_STRATA[li + 1]
        A, Bn = [], []
        for k in range(sectors):
            phi = TAU * k / sectors
            x0, y0 = xy(r0, phi)
            te = top_h(x0, y0, 1.0, phi) + 0.003
            z0 = te - f0 * (te - ground)
            z1 = te - f1 * (te - ground)
            x1, y1 = xy(r1, phi)
            kk = 0.92 + 0.16 * n2(phi * 2.3 + li * 1.9, li * 1.3, seed + 13.0)
            A.append(ice_side.v((x0, y0, z0), C.mul(cb0 if li > 0 else ct0, kk), (phi / TAU * 6.0, z0)))
            Bn.append(ice_side.v((x1, y1, z1), C.mul(cb1, kk * 0.97), (phi / TAU * 6.0, z1)))
        for k in range(sectors):
            k2 = (k + 1) % sectors
            ice_side.face((A[k], Bn[k], Bn[k2], A[k2]))
    # underside closed fan
    rf = SHELF_STRATA[-1][0]
    bc = ice_side.v((cx, cy, ground), srgb("#0a3246"))
    rim = []
    for k in range(sectors):
        phi = TAU * k / sectors
        x, y = xy(rf, phi)
        rim.append(ice_side.v((x, y, ground - 0.004), srgb("#0a3246")))
    for k in range(sectors):
        ice_side.face((bc, rim[(k + 1) % sectors], rim[k]))


def ice_chunks(chunk, items, rng):
    """Angular broken ice blocks half-buried at the shelf foot."""
    for (cx, cy, cz, rxy, rz, seed, rot) in items:
        cols = [SH["ice_pale"], SH["ice_white"], SH["ice_milk"], SH["ice_turq"], SH["ice_pale"], SH["ice_milk"]]

        def col_fn(p, d, up_t, radial):
            c = cols[int(abs(seed * 7.3)) % len(cols)]
            c = lerp(c, SH["ice_white"], smoothstep(0.55, 0.95, up_t) * 0.65)
            c = lerp(c, SH["ice_turq"], smoothstep(0.35, 0.0, up_t) * 0.45)
            return C.mul(c, 0.92 + 0.10 * n2(p.x * 3.0, p.y * 3.0, seed))

        add_blob(chunk, (cx, cy, cz), (rxy, rxy * rng.uniform(0.7, 0.95), rz), SH["ice_pale"], subdiv=1, seed=seed,
                 rough=0.34, freq=1.4, col_fn=col_fn, flat_bottom=-cz - 0.035, flat=True, smooth=False, rot=rot)


def embedded_log(wood, snow, p0, p1, r0, r1, seed, bend=0.16, sides=9, rings=11, frosted=True):
    rng = random.Random(int(seed * 53))
    p0, p1 = Vector(p0), Vector(p1)
    pts = []
    for i in range(rings):
        t = i / (rings - 1)
        p = p0.lerp(p1, t)
        p.z += bend * math.sin(t * PI) + rng.uniform(-0.02, 0.02)
        p.x += 0.07 * math.sin(t * 5.0 + seed)
        pts.append(p)
    radii = [r0 + (r1 - r0) * i / (rings - 1) + 0.012 * math.sin(i * 2.3 + seed) for i in range(rings)]
    cols = [lerp(SH["wood"], SH["wood_mid"], 0.4 + 0.3 * math.sin(i * 1.3 + seed)) for i in range(rings)]

    def col_fn(i, k, p, base):
        a = TAU * k / sides
        up = 0.5 + 0.5 * math.cos(a)   # local +Z side of the tube (frame hint = Z)
        n = fbm(p.x * 4.0 + seed, p.z * 5.0 + p.y * 2.0, seed, 2)
        c = lerp(SH["wood"], SH["wood_mid"], 0.45 + 0.35 * n + 0.2 * math.sin(k * 2.1 + i * 0.7))
        c = lerp(c, SH["wood_light"], smoothstep(0.15, 0.5, n) * 0.5)
        if frosted:
            frost = smoothstep(0.55, 0.92, up + 0.22 * n)
            c = lerp(c, SH["wood_frost"], frost * 0.75)
            c = lerp(c, SH["snow"], smoothstep(0.82, 0.98, up + 0.1 * n) * 0.85)
        return c

    add_tube(wood, pts, radii, sides=sides, cols=cols, cap=True, hint=(0, 0, 1), col_fn=col_fn)
    # snapped branch stub
    if r1 > 0.1:
        q = pts[int(rings * 0.55)]
        add_tube(wood, [q, q + Vector((0.22, 0.35, 0.26)), q + Vector((0.34, 0.62, 0.42))], [r1 * 0.75, r1 * 0.55, r1 * 0.2],
                 sides=6, cols=[SH["wood_mid"], SH["wood_mid"], SH["wood_frost"]], cap=True, hint=(0, 0, 1),
                 col_fn=lambda i, k, p, base: lerp(base, SH["snow"], 0.35 if k in (1, 2) else 0.0))


def add_sedge_blade(tub, base, yaw, lean, length, width, curve, rng, col_base, col_mid, col_tip, segs=3):
    base = Vector(base)
    dx, dy = math.cos(yaw), math.sin(yaw)
    side = Vector((-dy, dx, 0.0))
    pts = []
    for i in range(segs + 1):
        t = i / segs
        hor = length * (lean * t + curve * t * t)
        z = length * (0.16 + 0.84 * t - 0.30 * curve * t * t - 0.42 * lean * t * t * t)
        pts.append(base + Vector((dx * hor, dy * hor, z)))
    rows = []
    for i, p in enumerate(pts):
        t = i / segs
        w = width * (1.0 - 0.90 * t) * (0.55 + 0.45 * min(1.0, t * 5.0))
        col = lerp(col_base, col_mid, smoothstep(0.0, 0.45, t))
        col = lerp(col, col_tip, smoothstep(0.45, 1.0, t))
        c = C.mul(col, 0.93 + 0.12 * rng.random())
        L = tub.v(p - side * w * 0.5, c, (0.0, t))
        M = tub.v(p + Vector((0, 0, w * 0.28)), lerp(c, col_tip, 0.12), (0.5, t))
        R = tub.v(p + side * w * 0.5, C.mul(c, 0.94), (1.0, t))
        rows.append((L, M, R))
    for a, b in zip(rows[:-1], rows[1:]):
        tub.face((a[0], b[0], b[1], a[1]))
        tub.face((a[1], b[1], b[2], a[2]))


def tussock(sedge, cx, cy, cz, seed, blades=22, height=(0.32, 0.62), spread=0.25):
    rng = random.Random(int(seed * 71))
    for i in range(blades):
        a = rng.uniform(0, TAU)
        r = spread * math.sqrt(rng.random())
        base = (cx + math.cos(a) * r, cy + math.sin(a) * r, cz + 0.02 * rng.random())
        yaw = a + rng.uniform(-0.8, 0.8)
        L = rng.uniform(*height)
        lean = rng.uniform(0.18, 0.75)
        curve = rng.uniform(0.15, 0.8)
        add_sedge_blade(sedge, base, yaw, lean, L, rng.uniform(0.022, 0.042), curve, rng,
                        SH["straw_dark"], SH["straw"], SH["straw_frost"])


# ---------------------------------------------------------------------------
# cluster definitions
# ---------------------------------------------------------------------------
def build_A(do_render=True):
    NAME = "Phase4_IcePoolShoreA"
    C.reset_asset(NAME, seed=4101)
    _mats()
    rock = batch("P4_Shore_Rock", "ShoreA_Boulders", smooth=True)
    rock_flat = batch("P4_Shore_Rock", "ShoreA_Boulder_Cobbles", smooth=False)
    snow = batch("P4_Shore_Snow", "ShoreA_Snow_Drifts_and_Caps", smooth=True)
    ice_top = batch("P4_Shore_Ice", "ShoreA_Shelf_Ledges_Top", smooth=True)
    ice_side = batch("P4_Shore_Ice", "ShoreA_Shelf_Ledges_Strata", smooth=False)
    chunk = batch("P4_Shore_Ice", "ShoreA_Broken_Ice_Chunks", smooth=False)
    wood = batch("P4_Shore_Wood", "ShoreA_Embedded_Logs", smooth=True)
    sedge = batch("P4_Shore_Sedge", "ShoreA_Frosted_Tussocks", smooth=False)
    rng = random.Random(4101)

    # bank boulders (smooth glacial erratics + angular cobbles)
    boulder(rock, snow, -1.55, -0.45, 0.16, 1.42, 1.22, 1.02, 11.0, subdiv=4, rot=0.25)
    boulder(rock, snow, 1.42, -0.10, 0.06, 1.20, 1.02, 0.80, 17.0, subdiv=4, rot=-0.35)
    boulder(rock, None, 0.25, -1.36, 0.00, 1.80, 0.86, 0.60, 23.0, subdiv=4, rot=0.42, snowcap=False)
    boulder(rock, snow, -3.35, 0.12, 0.00, 0.84, 0.74, 0.54, 29.0, subdiv=4, rot=0.8)
    boulder(rock_flat, None, 3.38, 0.36, 0.00, 0.80, 0.66, 0.48, 31.0, subdiv=2, snowcap=False, rot=1.1, rough=0.30)
    boulder(rock_flat, None, 0.55, 0.98, 0.00, 0.66, 0.54, 0.42, 37.0, subdiv=2, snowcap=False, rot=0.4, rough=0.32)
    for k, (cx, cy, r, sd) in enumerate([(-2.55, 1.12, 0.36, 41.0), (2.36, -1.28, 0.40, 43.0),
                                          (-0.62, -1.98, 0.30, 47.0), (3.92, -0.58, 0.33, 53.0),
                                          (-3.75, -0.95, 0.28, 59.0)]):
        boulder(rock_flat, None, cx, cy, 0.02, r * 1.15, r, r * 0.78, sd, subdiv=2, snowcap=False, rot=k * 0.9, rough=0.3)

    # wind-packed snow drifts
    snow_drift(snow, -0.30, 1.22, 2.45, 1.12, 0.46, 61.0, rot=-0.10, subdiv=4)
    snow_drift(snow, 2.65, 0.85, 1.52, 0.92, 0.34, 67.0, rot=0.22, subdiv=3)
    snow_drift(snow, -3.22, -0.78, 1.42, 1.02, 0.40, 71.0, rot=-0.3, subdiv=3)
    snow_drift(snow, 0.55, -1.52, 1.72, 0.66, 0.22, 73.0, rot=0.06, subdiv=2)

    # pool-side layered ice shelf ledges
    shelf_plate(ice_top, ice_side, 0.35, 1.62, 3.25, 0.94, -3.0, 0.40, 3.1, sectors=32)
    shelf_plate(ice_top, ice_side, -2.72, 1.50, 1.70, 0.85, 8.0, 0.28, 5.7, sectors=26)
    shelf_plate(ice_top, ice_side, 2.95, 1.48, 1.52, 0.82, -9.0, 0.24, 8.3, sectors=26)
    ice_chunks(chunk, [(2.1, 2.28, 0.10, 0.36, 0.22, 2.3, 0.4), (3.55, 2.15, 0.07, 0.28, 0.17, 3.7, 1.2),
                       (-1.35, 2.26, 0.09, 0.34, 0.20, 4.9, 0.2), (-3.65, 1.95, 0.06, 0.25, 0.15, 5.3, 0.9),
                       (0.75, 2.34, 0.05, 0.22, 0.13, 6.1, 2.0), (-0.25, -0.15, 0.36, 0.26, 0.16, 7.7, 0.7)], rng)

    # embedded frosted logs
    embedded_log(wood, snow, (-2.45, 0.78, 0.17), (0.25, 0.92, 0.22), 0.21, 0.165, 1.3, bend=0.20)
    embedded_log(wood, snow, (0.25, 0.92, 0.22), (1.62, 1.42, 0.13), 0.155, 0.10, 2.7, bend=0.10)
    embedded_log(wood, snow, (2.05, -1.75, 0.10), (3.35, -1.25, 0.08), 0.14, 0.09, 3.9, bend=0.08)

    # frosted sedge tussocks rooted in the drift
    tussock(sedge, -3.15, 1.05, 0.26, 1.7, blades=26, height=(0.34, 0.70), spread=0.28)
    tussock(sedge, 2.95, 1.02, 0.22, 2.3, blades=24, height=(0.32, 0.64), spread=0.26)
    tussock(sedge, 1.05, -1.78, 0.14, 3.1, blades=18, height=(0.26, 0.48), spread=0.20)

    C.flush_all()
    st = _finish(NAME, do_render, views=[
        dict(name="hero", pos=(6.9, 10.9, 4.1), target=(0.0, 0.15, 0.55), lens=46, samples=48),
        dict(name="detail", pos=(-6.0, 5.0, 2.9), target=(-1.3, 0.8, 0.45), lens=50, samples=48),
    ])
    return st


def build_B(do_render=True):
    NAME = "Phase4_IcePoolShoreB"
    C.reset_asset(NAME, seed=4202)
    _mats()
    rock = batch("P4_Shore_Rock", "ShoreB_Crag_Boulders", smooth=True)
    rock_flat = batch("P4_Shore_Rock", "ShoreB_Angular_Cobbles", smooth=False)
    snow = batch("P4_Shore_Snow", "ShoreB_Snow_Drifts_and_Caps", smooth=True)
    ice_top = batch("P4_Shore_Ice", "ShoreB_Shelf_Ledges_Top", smooth=True)
    ice_side = batch("P4_Shore_Ice", "ShoreB_Shelf_Ledges_Strata", smooth=False)
    chunk = batch("P4_Shore_Ice", "ShoreB_Broken_Ice_Chunks", smooth=False)
    wood = batch("P4_Shore_Wood", "ShoreB_Embedded_Logs", smooth=True)
    sedge = batch("P4_Shore_Sedge", "ShoreB_Frosted_Tussocks", smooth=False)
    rng = random.Random(4202)

    def crag_deform(d, rr):
        # taller vertical crag with a flatter top and a shoulder
        rr *= 1.0 + 0.16 * smoothstep(0.15, 0.75, d.z) * (0.5 + 0.5 * n2(d.x * 2.0, d.y * 2.0, 5.0))
        rr *= 1.0 + 0.10 * smoothstep(0.2, -0.4, d.z) * abs(d.x)
        return rr

    boulder(rock, snow, 0.18, -0.32, 0.22, 1.30, 1.14, 1.40, 111.0, subdiv=4, rot=0.2, deform=crag_deform, freq=1.2)
    boulder(rock, snow, -2.08, -0.25, 0.10, 1.22, 0.94, 1.04, 117.0, subdiv=4, rot=0.55)
    boulder(rock, snow, 2.30, -0.25, 0.10, 1.14, 0.90, 0.95, 123.0, subdiv=4, rot=-0.42)
    boulder(rock, snow, -3.25, -0.98, 0.00, 0.82, 0.72, 0.56, 129.0, subdiv=4, rot=0.7)
    boulder(rock_flat, None, -0.88, 0.82, 0.00, 1.00, 0.74, 0.52, 131.0, subdiv=2, snowcap=False, rot=0.3, rough=0.30)
    boulder(rock_flat, None, 3.68, -0.95, 0.00, 0.76, 0.66, 0.52, 137.0, subdiv=2, snowcap=False, rot=1.0, rough=0.32)
    for k, (cx, cy, r, sd) in enumerate([(-2.25, 1.02, 0.34, 141.0), (2.10, -1.62, 0.38, 143.0),
                                          (1.05, 1.15, 0.28, 147.0), (4.15, 0.12, 0.30, 153.0),
                                          (-3.95, 0.50, 0.26, 159.0)]):
        boulder(rock_flat, None, cx, cy, 0.02, r * 1.15, r, r * 0.8, sd, subdiv=2, snowcap=False, rot=k * 0.8, rough=0.3)

    snow_drift(snow, 0.10, 1.18, 2.85, 1.16, 0.52, 161.0, rot=0.04, subdiv=4)
    snow_drift(snow, -2.86, 0.78, 1.66, 1.02, 0.42, 167.0, rot=-0.22, subdiv=3)
    snow_drift(snow, 2.82, 0.82, 1.58, 0.94, 0.38, 171.0, rot=0.24, subdiv=2)
    snow_drift(snow, 0.22, -1.62, 2.15, 0.72, 0.28, 173.0, rot=-0.04, subdiv=2)

    shelf_plate(ice_top, ice_side, 0.40, 1.58, 3.42, 0.94, 2.0, 0.50, 13.1, sectors=34)
    shelf_plate(ice_top, ice_side, -2.72, 1.50, 1.82, 0.86, 7.0, 0.34, 15.7, sectors=28)
    shelf_plate(ice_top, ice_side, 2.82, 1.48, 1.88, 0.84, -7.0, 0.30, 18.3, sectors=28)
    ice_chunks(chunk, [(0.0, 2.32, 0.12, 0.40, 0.23, 12.3, 0.4), (1.72, 2.26, 0.08, 0.30, 0.18, 13.7, 1.2),
                       (-1.78, 2.24, 0.08, 0.33, 0.19, 14.9, 0.2), (3.72, 2.00, 0.05, 0.24, 0.14, 15.3, 0.9),
                       (-3.78, 1.92, 0.05, 0.23, 0.14, 16.1, 2.0), (0.98, 0.12, 0.40, 0.25, 0.15, 17.7, 0.7)], rng)

    embedded_log(wood, snow, (-2.95, 0.50, 0.20), (-0.55, 0.82, 0.26), 0.19, 0.15, 11.3, bend=0.18)
    embedded_log(wood, snow, (1.62, -1.72, 0.12), (2.82, -1.52, 0.08), 0.15, 0.10, 12.7, bend=0.10)

    tussock(sedge, -3.25, 0.92, 0.26, 11.7, blades=26, height=(0.34, 0.72), spread=0.28)
    tussock(sedge, 3.22, 0.88, 0.22, 12.3, blades=24, height=(0.32, 0.66), spread=0.26)
    tussock(sedge, -1.28, -1.72, 0.10, 13.1, blades=18, height=(0.26, 0.48), spread=0.20)

    C.flush_all()
    st = _finish(NAME, do_render, views=[
        dict(name="hero", pos=(-6.9, 11.1, 4.4), target=(0.05, 0.15, 0.62), lens=45, samples=48),
        dict(name="detail", pos=(5.8, 5.2, 3.1), target=(0.9, 0.7, 0.62), lens=50, samples=48),
    ])
    return st


def _finish(NAME, do_render, views):
    # keep the authored bank inside the 5-9 m long x 3-5 m deep contract
    xs, ys = [], []
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            for v in o.data.vertices:
                xs.append(v.co.x)
                ys.append(v.co.y)
    span_x, span_y = max(xs) - min(xs), max(ys) - min(ys)
    sx = min(1.0, 8.96 / span_x)
    sy = min(1.0, 4.96 / span_y)
    if sx < 1.0 or sy < 1.0:
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                for v in o.data.vertices:
                    v.co.x *= sx
                    v.co.y *= sy
                o.data.update()
    st = B.asset_stats()
    st["glb_label"] = NAME
    st["notes"] = ("Ground origin at bank base centre. Pool-facing side is +Y (layered ice-shelf ledges); "
                   "boulders and snow drift sit toward -Y. Rotate about Z when scattering round the rim.")
    B.write_stats(NAME, st)
    B.save_source(NAME)
    st2, out = B.export_glb(NAME)
    st2["notes"] = st["notes"]
    st2["glb_label"] = NAME
    B.write_stats(NAME, st2)
    print("STATS", NAME, {k: st2[k] for k in ("triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "materials")}, flush=True)
    if do_render:
        C.render_views(NAME, views, ground_z=-0.035, ground_color=(0.50, 0.59, 0.73), sky=(0.28, 0.45, 0.72),
                       sun_color=(1.0, 0.91, 0.82), sun_energy=4.8, exposure=0.03, ground_size=120,
                       fill_energy=700, sun_rot=(50, 10, -42), sky_strength=0.85, samples_default=44)
    return st2


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    which = [a for a in args if a in ("A", "B", "both")]
    which = which[0] if which else "both"
    do_r = "norender" not in sys.argv
    if which in ("A", "both"):
        build_A(do_r)
    if which in ("B", "both"):
        build_B(do_r)
