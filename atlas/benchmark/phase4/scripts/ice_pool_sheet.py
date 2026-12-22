"""Phase 4 Ice pool repair: Phase4_IcePoolIceSheet — authored frozen-bog ice sheet.

Replaces the two flat blue cylinders of the Ice Kingdom pool with ONE terrain-like
half-frozen marsh ice sheet (native extents about X +-61.7 m, Y +-49.7 m, origin at
centre, top ice datum z=0.0, relief -0.10..+0.35 m, shelf strata to z=-1.82 m).

Layers authored in this single GLB:
  * irregular multi-lobed ice surface (coves, spits, scalloped frozen margin)
  * wind-scoured blue-teal lanes, milky bubbled ice, under-ice dark depth shapes,
    snow drifts (vertex-coloured relief)
  * layered turquoise / white ice-shelf rim strata + closed underside
  * dark-teal melt pools / polynyas: each has its own thaw-basin island, slush
    collar, glossy water surface and a dark water bed beneath (no holes in the
    main ice mesh -> no void can ever be seen from above)
  * white pressure ridges, frost crack networks and dark crack spines
  * trapped bubble clusters, floating slush brash pads, refrozen pancake discs

Run: blender.exe -b -P ice_pool_sheet.py -- [build] [render] [norender]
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
from ice_pool_common import (TAU, PI, srgb, lerp, lerp3, clamp, smoothstep, gauss, n2, fbm,
                             ridged, batch, add_tube, add_blob, add_cone, add_ribbon, catmull)  # noqa: E402
import atlas_bench as B  # noqa: E402

NAME = "Phase4_IcePoolIceSheet"
AX, AY = 62.0, 49.7
NSEC, NRING = 240, 58
WIND = math.radians(-24.0)
CW, SW = math.cos(WIND), math.sin(WIND)

# ---------------------------------------------------------------------------
# palette (linear)
# ---------------------------------------------------------------------------
PA = dict(
    abyss=srgb("#0a2f42"), deep=srgb("#0f4861"), basin=srgb("#0d3d52"),
    blue_deep=srgb("#105573"), blue=srgb("#1b7b98"), teal=srgb("#2592aa"),
    turq=srgb("#3fb2c5"), cyan=srgb("#6ccad8"), pale=srgb("#a4dae3"),
    milk=srgb("#8cc8d4"), milkpale=srgb("#b6e0e5"), slush=srgb("#d2ebec"),
    frost=srgb("#e6f5f6"), white=srgb("#f5fbfb"), snow=srgb("#f3f9fb"),
    snow_shadow=srgb("#bfd9e6"),
)

# ---------------------------------------------------------------------------
# shoreline
# ---------------------------------------------------------------------------
HARM = [(2, 0.040, 0.6), (3, 0.050, 2.1), (4, 0.028, 4.0), (5, 0.022, 2.8), (7, 0.014, 0.9), (9, 0.010, 3.6)]
COVES = [(math.radians(18), 0.17, math.radians(10)), (math.radians(104), 0.21, math.radians(12)),
         (math.radians(246), 0.15, math.radians(9)), (math.radians(302), 0.16, math.radians(10)),
         (math.radians(160), 0.13, math.radians(8)), (math.radians(335), 0.08, math.radians(7))]
SPITS = [(math.radians(52), 0.12, math.radians(7)), (math.radians(135), 0.07, math.radians(5)),
         (math.radians(228), 0.09, math.radians(4.5)), (math.radians(272), 0.07, math.radians(5)),
         (math.radians(3), 0.06, math.radians(5))]


def _s_raw(th):
    s = 1.0 + sum(a * math.cos(f * th + p) for f, a, p in HARM)
    for c, dep, w in COVES:
        d = abs(((th - c + PI) % TAU) - PI)
        s -= dep * math.exp(-(d / w) ** 2)
    for c, amp, w in SPITS:
        d = abs(((th - c + PI) % TAU) - PI)
        s += amp * math.exp(-(d / w) ** 2)
    # scalloped frozen margin
    s += 0.012 * math.sin(29 * th + 0.4) + 0.007 * math.sin(47 * th + 1.9) + 0.004 * math.sin(71 * th + 0.2)
    return s


_xs = [AX * math.cos(TAU * i / 2880) * _s_raw(TAU * i / 2880) for i in range(2880)]
_ys = [AY * math.sin(TAU * i / 2880) * _s_raw(TAU * i / 2880) for i in range(2880)]
XP = 61.3 / max(_xs)
XN = 61.7 / max(-v for v in _xs)
YP = 49.5 / max(_ys)
YN = 49.7 / max(-v for v in _ys)
AXE, AYE = AX * 0.5 * (XP + XN), AY * 0.5 * (YP + YN)


def xy_outline(th, rho):
    s = _s_raw(th)
    x = AX * rho * s * math.cos(th)
    y = AY * rho * s * math.sin(th)
    return (x * XP if x >= 0 else -((-x) * XN), y * YP if y >= 0 else -((-y) * YN))


def rho_of(x, y):
    """Approximate fractional radius inside the lobed outline (1.0 == shoreline)."""
    th = math.atan2(y / AYE, x / AXE)
    s = max(0.35, _s_raw(th))
    return math.sqrt((x / AXE) ** 2 + (y / AYE) ** 2) / s


# ---------------------------------------------------------------------------
# polynyas (leads toward coves + small melt spots near the middle)
# ---------------------------------------------------------------------------
class Polynya:
    def __init__(self, idx, cx, cy, rx, ry, rot_deg, kind, seed, water_z):
        self.idx = idx
        self.cx, self.cy, self.rx, self.ry = cx, cy, rx, ry
        self.rot = math.radians(rot_deg)
        self.ca, self.sa = math.cos(self.rot), math.sin(self.rot)
        self.kind = kind
        self.rng = random.Random(seed)
        self.h = [(2, 0.13, self.rng.uniform(0, TAU)), (3, 0.085, self.rng.uniform(0, TAU)),
                  (5, 0.05, self.rng.uniform(0, TAU)), (7, 0.028, self.rng.uniform(0, TAU))]
        self.water_z = water_z

    def local(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        return ((dx * self.ca + dy * self.sa) / self.rx, (-dx * self.sa + dy * self.ca) / self.ry)

    def _shape(self, phi):
        return 1.0 + sum(a * math.sin(f * phi + p) for f, a, p in self.h)

    def d(self, x, y):
        qx, qy = self.local(x, y)
        phi = math.atan2(qy, qx)
        return math.hypot(qx, qy) / self._shape(phi)

    def xy(self, d, phi):
        s = self._shape(phi)
        lx = d * s * self.rx * math.cos(phi)
        ly = d * s * self.ry * math.sin(phi)
        return (self.cx + lx * self.ca - ly * self.sa, self.cy + lx * self.sa + ly * self.ca)


LEADS = [
    Polynya(0, 42.1, 0.9, 9.2, 3.3, 108.0, "lead", 5101, -0.056),
    Polynya(1, -6.8, 32.4, 11.0, 3.8, 13.0, "lead", 5102, -0.056),
    Polynya(2, 12.9, -37.6, 9.0, 3.1, 18.0, "lead", 5103, -0.058),
    Polynya(3, 46.0, -17.0, 9.0, 3.2, 68.0, "lead", 5104, -0.056),
    Polynya(4, -37.2, 10.8, 8.2, 2.9, -112.0, "lead", 5105, -0.056),
]
SPOTS = [
    Polynya(5, 6.5, 5.5, 1.70, 1.25, 20.0, "spot", 5201, -0.042),
    Polynya(6, -9.0, 9.5, 1.35, 1.00, -35.0, "spot", 5202, -0.042),
    Polynya(7, 10.0, -18.0, 2.30, 1.55, 15.0, "spot", 5203, -0.040),
    Polynya(8, -15.0, 1.0, 1.50, 1.05, 55.0, "spot", 5204, -0.042),
    Polynya(9, -4.0, 14.0, 1.90, 1.15, -8.0, "spot", 5205, -0.040),
    Polynya(10, -3.0, -23.5, 1.35, 0.95, 30.0, "spot", 5206, -0.042),
    Polynya(11, 32.0, 19.0, 1.60, 1.00, 40.0, "spot", 5207, -0.040),
    Polynya(12, 14.0, -29.0, 2.00, 1.25, 8.0, "spot", 5207 + 7, -0.040),
]
POLY = LEADS + SPOTS

# ---------------------------------------------------------------------------
# wind drifts / snow / scours
# ---------------------------------------------------------------------------
DRIFTS = [
    (-22.0, -12.0, 9.5, 3.1, -24.0, 0.215),
    (-31.0, 4.5, 8.0, 2.9, -20.0, 0.185),
    (8.0, 28.0, 11.0, 3.4, -16.0, 0.255),
    (53.0, 5.0, 6.0, 2.5, -30.0, 0.180),
    (-8.0, -39.0, 9.0, 2.8, -12.0, 0.175),
    (27.0, -37.0, 8.0, 2.6, -8.0, 0.165),
    (-51.0, -15.0, 5.5, 2.2, -35.0, 0.150),
    (51.0, 22.0, 5.5, 2.4, -28.0, 0.155),
    (13.0, -5.0, 4.5, 1.6, -24.0, 0.090),
    (-24.0, 17.0, 5.0, 1.8, -26.0, 0.120),
    (-48.0, 4.0, 7.0, 3.5, -22.0, -0.045),
    (22.0, 8.0, 6.0, 2.8, -25.0, -0.042),
    (-20.0, 24.0, 7.0, 3.0, -15.0, -0.038),
    (8.0, -14.0, 6.5, 2.4, -20.0, -0.030),
]
_DR = []
for cx, cy, rx, ry, rot, amp in DRIFTS:
    a = math.radians(rot)
    _DR.append((cx, cy, rx, ry, math.cos(a), math.sin(a), amp))


def drift_val(x, y):
    tot = 0.0
    for cx, cy, rx, ry, ca, sa, amp in _DR:
        dx, dy = x - cx, y - cy
        qx = (dx * ca + dy * sa) / rx
        qy = (-dx * sa + dy * ca) / ry
        q = qx * qx + qy * qy
        if q < 7.0:
            tot += amp * math.exp(-q * 1.15)
    return tot


def snow_val(x, y):
    tot = 0.0
    for cx, cy, rx, ry, ca, sa, amp in _DR:
        if amp <= 0:
            continue
        dx, dy = x - cx, y - cy
        qx = (dx * ca + dy * sa) / rx
        qy = (-dx * sa + dy * ca) / ry
        q = qx * qx + qy * qy
        if q < 6.0:
            tot += amp * math.exp(-q * 1.15)
    return tot


# ---------------------------------------------------------------------------
# pressure ridges (white rafted ice)
# ---------------------------------------------------------------------------
RIDGES = [
    dict(pts=[(-50, -23), (-43, -20.5), (-36, -17.5), (-28, -14.5), (-19, -12), (-11, -10.2), (-4, -9.8)],
         w=1.05, h=0.300, step=0.82, seed=3.1),
    dict(pts=[(1, 20.5), (8, 19.8), (14, 17.2), (19, 13.5), (21.5, 10.5)], w=0.90, h=0.275, step=0.80, seed=7.7),
    dict(pts=[(16, -15.2), (22, -17.9), (28, -20.4), (33.5, -22.7)], w=0.80, h=0.215, step=0.82, seed=11.3),
    dict(pts=[(-34, -43), (-27, -41.5), (-20, -40.2), (-14, -40.8)], w=0.70, h=0.195, step=0.78, seed=13.9),
    dict(pts=[(-58, 1.5), (-54, 3.5), (-51, 4.5)], w=0.62, h=0.180, step=0.72, seed=17.2),
    dict(pts=[(20, 26), (25, 25.5), (29, 24)], w=0.65, h=0.185, step=0.78, seed=19.4),
    dict(pts=[(-39, -10), (-34, -7.5), (-29, -5.5), (-24, -4.5)], w=0.65, h=0.190, step=0.78, seed=23.8),
]
_RSEG = []
for _r in RIDGES:
    _samples = catmull([(p[0], p[1], 0.0) for p in _r["pts"]], 6)
    _r["xy"] = [(p.x, p.y) for p in _samples]
    for a, b in zip(_r["xy"][:-1], _r["xy"][1:]):
        _RSEG.append((a[0], a[1], b[0], b[1], _r["w"]))


def ridge_bump(x, y):
    best = 0.0
    for ax, ay, bx, by, w in _RSEG:
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = ((x - ax) * vx + (y - ay) * vy) / L2 if L2 > 1e-9 else 0.0
        t = 0.0 if t < 0 else (1.0 if t > 1 else t)
        dx, dy = x - (ax + vx * t), y - (ay + vy * t)
        q = (dx * dx + dy * dy) / (w * w * 3.2)
        if q < 5.0:
            v = 0.07 * math.exp(-q)
            if v > best:
                best = v
    return best


def ridge_dist(x, y):
    best = 1e9
    for ax, ay, bx, by, w in _RSEG:
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = ((x - ax) * vx + (y - ay) * vy) / L2 if L2 > 1e-9 else 0.0
        t = 0.0 if t < 0 else (1.0 if t > 1 else t)
        d = math.hypot(x - (ax + vx * t), y - (ay + vy * t)) / w
        if d < best:
            best = d
    return best


# ---------------------------------------------------------------------------
# height + colour fields
# ---------------------------------------------------------------------------
def base_z(x, y):
    u, v = x * CW + y * SW, -x * SW + y * CW
    z = 0.016
    z += 0.030 * fbm(x * 0.028, y * 0.034, 11.0, 3)
    z += 0.013 * fbm(x * 0.09 + 4.0, y * 0.10, 17.0, 2)
    # wind-scoured lanes slightly hollow
    z -= 0.026 * smoothstep(0.05, 0.55, fbm(u * 0.020 + 7.0, v * 0.060, 23.0, 2))
    z += drift_val(x, y)
    z += ridge_bump(x, y)
    return z


def top_sample(x, y, rho=0.8, with_col=True):
    z = base_z(x, y)
    hidden = False
    dimple = 0.0
    # Smooth thaw-basin depression in the continuous top grid under / around every
    # polynya.  Inside the overlay basin (w == 1) the grid sits at z=-0.10, below
    # both the overlay floor and the water; outside the overlay it relaxes smoothly
    # back to the ice surface as a shallow frozen moat (no abrupt crater walls).
    for P in POLY:
        dd = P.d(x, y)
        if P.kind == "lead":
            full, outer, hide = 1.60, 2.95, 1.56
        else:
            full, outer, hide = 1.50, 2.90, 1.46
        if dd < outer:
            w = 1.0 - smoothstep(full, outer, dd)
            z = z * (1.0 - w) + (-0.10) * w
            if w > dimple:
                dimple = w
            if dd < hide:
                hidden = True
    z = clamp(z, -0.10, 0.35)
    if not with_col:
        return z, None
    if hidden:
        return z, PA["abyss"]
    c = ice_col(x, y)
    if dimple > 0.0:
        c = lerp(c, PA["deep"], 0.52 * dimple * (1.0 - smoothstep(0.55, 1.0, dimple)))
    rb = ridge_bump(x, y)
    if rb > 0.018:
        c = lerp(c, PA["frost"], smoothstep(0.018, 0.06, rb) * 0.55)
    # frosty rim band toward scalloped shoreline
    ef = smoothstep(0.915, 0.998, rho)
    c = lerp(c, PA["pale"], ef * 0.34)
    c = lerp(c, PA["snow"], ef * ef * 0.30)
    # snow cover from drift field
    sv = snow_val(x, y) + 0.018 * fbm(x * 0.11 + 3.0, y * 0.13, 61.0, 2)
    sm = smoothstep(0.038, 0.105, sv)
    sm2 = smoothstep(0.012, 0.05, sv) * 0.35
    c = lerp(c, PA["snow_shadow"], max(sm, sm2))
    c = lerp(c, PA["snow"], sm * 0.88)
    return z, c


def ice_col(x, y):
    u, v = x * CW + y * SW, -x * SW + y * CW
    scour_n = fbm(u * 0.022 + 3.1, v * 0.085 - 1.7, 31.0, 3)
    milky_n = fbm(x * 0.038 - 8.0, y * 0.045 + 2.0, 37.0, 3)
    depth_n = fbm(x * 0.031 + 11.0, y * 0.037 - 4.0, 41.0, 2)
    # base scoured blue-teal ice
    c = lerp(PA["blue_deep"], PA["teal"], smoothstep(-0.30, 0.30, scour_n))
    # brighter wind-polished lanes
    lane = fbm(u * 0.030 + 1.3, v * 0.115 - 0.4, 43.0, 2)
    c = lerp(c, PA["turq"], smoothstep(0.10, 0.48, lane) * 0.72)
    c = lerp(c, PA["cyan"], smoothstep(0.32, 0.62, lane + 0.25 * scour_n) * 0.38)
    # deep under-ice dark shapes
    dk = smoothstep(0.08, 0.42, depth_n + 0.13 * fbm(x * 0.08, y * 0.08, 47.0, 2))
    c = lerp(c, PA["abyss"], dk * 0.74)
    # milky bubbled ice fields
    mi = smoothstep(0.06, 0.40, milky_n + 0.18 * scour_n + 0.10 * fbm(x * 0.12, y * 0.12, 49.0, 2))
    milkc = lerp(PA["milk"], PA["milkpale"], 0.5 + 0.5 * n2(x * 0.2, y * 0.2, 51.0))
    c = lerp(c, milkc, mi * 0.76)
    # thin wind-packed frost film patches
    fr = smoothstep(0.12, 0.46, fbm(x * 0.052 + 20.0, y * 0.061, 53.0, 2))
    c = lerp(c, PA["pale"], fr * 0.30 * (1.0 - 0.55 * dk))
    # faint drift streaks along wind
    st = smoothstep(0.18, 0.5, fbm(u * 0.05 + 5.0, v * 0.28, 57.0, 2))
    c = lerp(c, PA["frost"], st * 0.16)
    return c


# ---------------------------------------------------------------------------
# build materials
# ---------------------------------------------------------------------------
def setup_materials():
    C.MATS.clear()
    C.BATCHES.clear()
    C.textured_vertex_material("P4_Ice_Top", "phase4_ice_pool", "pool_ice_detail", rough=0.30,
                               coat=0.36, coat_rough=0.06, spec=0.55, normal_strength=0.85)
    C.vertex_material("P4_Ice_Glass", rough=0.17, coat=0.38, coat_rough=0.07, spec=0.55)
    C.vertex_material("P4_Ice_Frost", rough=0.38, coat=0.12, coat_rough=0.15)
    C.vertex_material("P4_Ice_Slush", rough=0.33, coat=0.22, coat_rough=0.12)
    C.vertex_material("P4_Ice_Shelf", rough=0.24, coat=0.30, coat_rough=0.10)
    C.vertex_material("P4_Ice_Snow", rough=0.72, coat=0.05)
    C.vertex_material("P4_Ice_Water", rough=0.045, coat=0.55, coat_rough=0.025, spec=0.65, double_sided=False)
    C.vertex_material("P4_Ice_WaterBed", rough=0.85)
    C.vertex_material("P4_Ice_Bubble", rough=0.30, coat=0.2, double_sided=True)


# ---------------------------------------------------------------------------
# top grid
# ---------------------------------------------------------------------------
def build_top_grid(ice):
    rng = random.Random(4411)
    shifts = [0.0] + [0.5 * (k % 2) for k in range(1, NRING + 1)]
    zc, cc = top_sample(0.0, 0.0, 0.0)
    centre = ice.v((0.0, 0.0, zc), cc, (0.0, 0.0))
    rings = []
    for k in range(1, NRING + 1):
        rho0 = (k / NRING) ** 0.93
        ring = []
        for j in range(NSEC):
            if k == NRING:
                th = TAU * j / NSEC
                rho = 1.0
            else:
                th = TAU * (j + shifts[k] + 0.24 * rng.uniform(-1, 1)) / NSEC
                rho = rho0 * (1.0 + 0.26 / NRING * rng.uniform(-1, 1))
            x, y = xy_outline(th, rho)
            z, col = top_sample(x, y, rho)
            uu, vv = x * CW + y * SW, -x * SW + y * CW
            ring.append(ice.v((x, y, z), col, (uu / 22.0, vv / 13.0)))
        rings.append(ring)
    r0 = rings[0]
    for j in range(NSEC):
        ice.face((centre, r0[j], r0[(j + 1) % NSEC]))
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        for j in range(NSEC):
            j2 = (j + 1) % NSEC
            ice.face((a[j], b[j], b[j2], a[j2]))
    return rings[-1]


# ---------------------------------------------------------------------------
# layered shelf rim + closed bottom
# ---------------------------------------------------------------------------
# (rho multiplier, z, colour at that level, strata shade)
SHELF = [
    (1.000, None, srgb("#d9eff1"), None),
    (1.012, -0.045, srgb("#8fdbe2"), srgb("#39a9bd")),
    (1.017, -0.145, srgb("#e2f4f5"), srgb("#9ad9e0")),
    (1.010, -0.255, srgb("#48b3c5"), srgb("#1d7e99")),
    (1.002, -0.40, srgb("#bfe6ea"), srgb("#6fc5d2")),
    (0.998, -0.56, srgb("#2d97ad"), srgb("#16657f")),
    (0.993, -0.74, srgb("#c8ebee"), srgb("#77c8d4")),
    (0.985, -0.96, srgb("#25849d"), srgb("#11536c")),
    (0.972, -1.20, srgb("#5dbfce"), srgb("#1e758e")),
    (0.952, -1.44, srgb("#b6e2e8"), srgb("#5fb7c7")),
    (0.928, -1.66, srgb("#1d7892"), srgb("#0e4760")),
    (0.902, -1.80, srgb("#15566f"), srgb("#0a3449")),
]


def build_shelf(shelf, bottom):
    bound = []
    for j in range(NSEC):
        th = TAU * j / NSEC
        x, y = xy_outline(th, 1.0)
        z, _ = top_sample(x, y, 1.0, with_col=False)
        bound.append((x, y, z, th))

    def level_z(li, th):
        rf, zl, ct, cb = SHELF[li]
        if zl is None:
            return None
        return zl + 0.022 * math.sin(th * 9.0 + li * 0.7) + 0.016 * n2(th * 3.4, li * 1.3, 5.0)

    def shade(li, th, base_col):
        k = 1.0 + 0.10 * n2(th * 6.0 + li * 2.1, li * 0.9, 71.0) + 0.05 * math.sin(th * 23.0 + li)
        return C.mul(base_col, k)

    # bands: crisp strata (duplicated verts per band so each layer keeps its own colour)
    for li in range(len(SHELF) - 1):
        rf0, z0, _, cb0 = SHELF[li]
        rf1, z1, _, cb1 = SHELF[li + 1]
        top_ring, bot_ring = [], []
        for j in range(NSEC):
            th = bound[j][3]
            x, y = xy_outline(th, rf0)
            if li == 0:
                pz = bound[j][2]
                ct = C.mul(SHELF[0][2], 1.0 + 0.08 * n2(th * 6.0, 1.0, 71.0))
            else:
                pz = level_z(li, th)
                ct = shade(li, th, cb1)
            top_ring.append(shelf.v((x, y, pz), ct, (th / TAU * 24.0, pz * 0.6)))
            x1, y1 = xy_outline(th, rf1)
            pz1 = level_z(li + 1, th)
            cbot = shade(li + 1, th, cb1)
            bot_ring.append(shelf.v((x1, y1, pz1), cbot, (th / TAU * 24.0, pz1 * 0.6)))
        for j in range(NSEC):
            j2 = (j + 1) % NSEC
            shelf.face((top_ring[j], bot_ring[j], bot_ring[j2], top_ring[j2]))
    # closed underside fan
    rf, zb, _, cb = SHELF[-1]
    rim = []
    for j in range(NSEC):
        th = TAU * j / NSEC
        x, y = xy_outline(th, rf)
        pz = level_z(len(SHELF) - 1, th)
        rim.append(bottom.v((x, y, pz), srgb("#0a3449"), (th / TAU * 12.0, pz * 0.4)))
    cidx = bottom.v((0.0, 0.0, -1.78), srgb("#092c40"))
    for j in range(NSEC):
        j2 = (j + 1) % NSEC
        bottom.face((cidx, rim[j2], rim[j]))


# ---------------------------------------------------------------------------
# polynyas: basin overlays, water, beds
# ---------------------------------------------------------------------------
LEAD_RINGS = [0.16, 0.33, 0.50, 0.66, 0.80, 0.90, 0.98, 1.06, 1.14, 1.22, 1.30, 1.37, 1.42, 1.47, 1.53, 1.60, 1.70, 1.80, 1.90]
SPOT_RINGS = [0.22, 0.45, 0.66, 0.82, 0.94, 1.04, 1.14, 1.24, 1.32, 1.39, 1.46, 1.54, 1.64, 1.76]


def _basin_ramp(t):
    return t * t * (3.0 - 2.0 * t)


def polynya_surface(P, d, phi):
    """Returns (x, y, z, colour, zone, floor_z)."""
    x, y = P.xy(d, phi)
    inside_floor = P.kind == "lead" or True
    # floor and ramp parameters differ slightly for leads vs melt spots
    if P.kind == "lead":
        f0, f1, c0, c1, c2, c3 = 0.90, 1.375, 1.375, 1.46, 1.50, 1.90
        base_c = base_z(P.cx, P.cy) - ridge_bump(P.cx, P.cy)
        floor = max(-0.099, min(base_c - 0.112, -0.099))
        hh = 0.050
        sk = 0.064
    else:
        f0, f1, c0, c1, c2, c3 = 0.80, 1.28, 1.28, 1.42, 1.46, 1.76
        bz = base_z(P.cx, P.cy)
        floor = min(bz - 0.115, P.water_z - 0.048)
        hh = 0.042
        sk = 0.04
    b = base_z(x, y)
    if d <= f0:
        z = floor + 0.005 * n2(x * 0.5, y * 0.5, P.idx * 3.1) * smoothstep(0.0, f0, d)
        t = 0.0
    elif d < f1:
        t = _basin_ramp((d - f0) / (f1 - f0))
        z = floor + (b - floor) * t + 0.008 * n2(x * 0.45, y * 0.45, P.idx * 3.7 + 1.0) * (1 - t) * 2.0
        z = max(z, floor - 0.004)
    elif d <= c1:
        t = 1.0
        z = b + hh * _basin_ramp((d - c0) / (c1 - c0))
    elif d <= c2:
        t = 1.0
        z = b + hh - 0.004
    else:
        t = 1.0
        z = b + hh * (1 - _basin_ramp((d - c2) / (c3 - c2))) - sk * smoothstep(c2, c3, d)
    # ---------------- colour ----------------
    nphi = 0.5 + 0.5 * math.sin(phi * 5.0 + P.idx * 1.7)
    nb = 0.5 + 0.5 * n2(x * 0.22, y * 0.22, P.idx * 5.3 + 0.7)
    if d < f0:
        col = lerp(PA["abyss"], PA["basin"], 0.35 * nb)
    elif d < f1:
        tt = clamp((d - f0) / (f1 - f0))
        col = lerp(PA["abyss"], PA["deep"], smoothstep(0.0, 0.25, tt))
        col = lerp(col, PA["teal"], smoothstep(0.22, 0.55, tt))
        col = lerp(col, PA["turq"], smoothstep(0.48, 0.72, tt))
        col = lerp(col, PA["pale"], smoothstep(0.62, 0.82, tt))
        col = lerp(col, PA["slush"], smoothstep(0.76, 0.94, tt))
        col = C.mul(col, 0.9 + 0.2 * nb)
    elif d <= c1:
        tt = (d - c0) / (c1 - c0)
        col = lerp(PA["slush"], PA["frost"], 0.55 * tt + 0.35 * nb * tt)
    elif d <= c2:
        col = lerp(PA["frost"], PA["white"], 0.5 + 0.4 * nb)
    else:
        tt = smoothstep(c2, c3, d)
        col = lerp(lerp(PA["white"], PA["pale"], 0.4 + 0.4 * nb), PA["turq"], tt * 0.65)
        col = C.mul(col, 0.82 + 0.25 * nb)
    zone = "floor" if d < f0 else ("ramp" if d < f1 else ("collar" if d <= c2 else "skirt"))
    return x, y, z, col, zone, floor


def build_polynyas(slush, water, bed, shelf_ice):
    for P in POLY:
        is_lead = P.kind == "lead"
        rings = LEAD_RINGS if is_lead else SPOT_RINGS
        ns = 48 if is_lead else 24
        wx = P.water_z
        floor = None
        cx, cy, cz, cc, _, floor = polynya_surface(P, 0.0, 0.0)
        cidx = slush.v((cx, cy, cz), cc, (0.0, 0.0))
        prev = None
        for ri, d in enumerate(rings):
            cur = []
            for k in range(ns):
                phi = TAU * (k + (0.5 if ri % 2 else 0.0)) / ns
                x, y, z, col, zone, fl = polynya_surface(P, d, phi)
                floor = fl
                cur.append(slush.v((x, y, z), col, (x / 9.0, y / 9.0)))
            if prev is None:
                for k in range(ns):
                    slush.face((cidx, cur[k], cur[(k + 1) % ns]))
            else:
                for k in range(ns):
                    k2 = (k + 1) % ns
                    slush.face((prev[k], cur[k], cur[k2], prev[k2]))
            prev = cur
        # ---------- glossy water surface (tucked under the basin walls) ----
        wrings = [0.30, 0.62, 0.90, 1.10, 1.24, 1.36] if is_lead else [0.45, 0.85, 1.12, 1.33, 1.42]
        wns = 40 if is_lead else 24
        rng = random.Random(7700 + P.idx)
        wc = water.v((P.cx, P.cy, wx + 0.002), lerp(PA["deep"], PA["abyss"], 0.45), (0.5, 0.5))
        prev = None
        for ri, d in enumerate(wrings):
            cur = []
            for k in range(wns):
                phi = TAU * (k + (0.5 if ri % 2 else 0.0)) / wns
                x, y = P.xy(d, phi)
                zz = wx + 0.0035 * fbm(x * 0.35, y * 0.35, 91.0 + P.idx, 2)
                # subtle lightening toward rims and film-ice streaks
                edge = smoothstep(0.55, 1.0, d / wrings[-1])
                streak = smoothstep(0.15, 0.5, n2(x * 0.55 + P.idx * 4.1, y * 0.22, 95.0))
                col = lerp(PA["abyss"], PA["deep"], 0.20 + 0.42 * edge)
                col = lerp(col, PA["blue_deep"], 0.34 * streak * (0.35 + 0.65 * edge))
                col = lerp(col, PA["teal"], 0.14 * edge * edge)
                cur.append(water.v((x, y, zz), col, (x / 14.0, y / 14.0)))
            if prev is None:
                for k in range(wns):
                    water.face((wc, cur[k], cur[(k + 1) % wns]))
            else:
                for k in range(wns):
                    k2 = (k + 1) % wns
                    water.face((prev[k], cur[k], cur[k2], prev[k2]))
            prev = cur
        # ---------- dark water bed under every opening ----------------------
        bns = 18 if is_lead else 12
        bc = bed.v((P.cx, P.cy, floor - 0.004), srgb("#072536"), (0.5, 0.5))
        bring = []
        for k in range(bns):
            phi = TAU * k / bns
            x, y = P.xy(1.12 if is_lead else 1.18, phi)
            bring.append(bed.v((x, y, floor - 0.004), srgb("#0a2e41"), (0.5 + 0.4 * math.cos(phi), 0.5 + 0.4 * math.sin(phi))))
        for k in range(bns):
            bed.face((bc, bring[k], bring[(k + 1) % bns]))


# ---------------------------------------------------------------------------
# pressure ridges
# ---------------------------------------------------------------------------
def build_ridges(ridge_batch):
    """Jumbled rafted ice slabs piled along each ridge line (flat-shaded, snow-capped)."""
    n_slabs = 0
    for R in RIDGES:
        rng = random.Random(int(R["seed"] * 100))
        pts = R["xy"]
        w0, h0 = R["w"], R["h"]
        # dense arc-length table
        table = []
        acc = 0.0
        for a, b in zip(pts[:-1], pts[1:]):
            seg = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(math.ceil(seg / 0.4)))
            for i in range(n):
                t = i / n
                table.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, acc + seg * t))
            acc += seg
        table.append((pts[-1][0], pts[-1][1], acc))
        total = acc

        def at(s):
            s = clamp(s, 0.0, total - 1e-4)
            for (a, b) in zip(table[:-1], table[1:]):
                if a[2] <= s <= b[2]:
                    t = (s - a[2]) / max(1e-6, b[2] - a[2])
                    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            return table[-1][:2]

        for pss in (0, 1):
            s = rng.uniform(0.1, 0.7)
            while s < total - 0.15:
                x, y = at(s)
                xa, ya = at(s - 0.45)
                xb, yb = at(s + 0.45)
                tx, ty = xb - xa, yb - ya
                tl = math.hypot(tx, ty) or 1.0
                tx, ty = tx / tl, ty / tl
                nx, ny = -ty, tx
                edge = smoothstep(0.0, 2.4, s) * smoothstep(0.0, 2.4, total - s)
                env = (0.58 + 0.42 * n2(s * 0.31, 3.3, R["seed"])) * (0.18 + 0.82 * edge)
                env += 0.14 * max(0.0, n2(s * 0.9, 7.1, R["seed"] + 2.0))
                env = max(0.08, env)
                if pss == 0:
                    hl = rng.uniform(0.42, 0.92)
                    hw = w0 * rng.uniform(0.28, 0.52) * (0.55 + 0.45 * env)
                    th = rng.uniform(0.075, 0.135)
                    lat = rng.uniform(-0.42, 0.42) * w0
                    tilt = rng.uniform(0.22, 0.62) * rng.choice([-1, 1])
                    crest = h0 * env * rng.uniform(0.50, 0.90)
                    step = rng.uniform(0.62, 1.08)
                    yaw = math.atan2(ty, tx) + rng.uniform(-0.28, 0.28)
                else:
                    hl = rng.uniform(0.24, 0.55)
                    hw = w0 * rng.uniform(0.15, 0.30) * (0.55 + 0.45 * env)
                    th = rng.uniform(0.055, 0.095)
                    lat = rng.uniform(-0.26, 0.26) * w0
                    tilt = rng.uniform(0.30, 0.78) * rng.choice([-1, 1])
                    crest = h0 * env * rng.uniform(0.78, 1.0)
                    step = rng.uniform(0.84, 1.28)
                    yaw = math.atan2(ty, tx) + rng.uniform(-0.5, 0.5)
                px, py = x + nx * lat, y + ny * lat
                tz = top_sample(px, py, 0.8, with_col=False)[0]
                ca, sa = math.cos(yaw), math.sin(yaw)
                ct, st = math.cos(tilt), math.sin(tilt)
                # pivot so that the highest top corner reaches tz + crest (never above 0.35)
                zc = tz + crest - hw * abs(st) - (th * 0.5) * ct
                # hexagonal slab planform (local x along ridge, y across)
                plan = [(-hl * 0.38 + rng.uniform(-0.08, 0.08), -hw * rng.uniform(0.76, 1.0)),
                        (hl * 0.52 + rng.uniform(-0.08, 0.08), -hw * rng.uniform(0.72, 0.96)),
                        (hl * 0.95 + rng.uniform(-0.06, 0.06), rng.uniform(-0.08, 0.08) * hw),
                        (hl * 0.52 + rng.uniform(-0.08, 0.08), hw * rng.uniform(0.74, 0.98)),
                        (-hl * 0.38 + rng.uniform(-0.08, 0.08), hw * rng.uniform(0.78, 1.0)),
                        (-hl * 0.88 + rng.uniform(-0.08, 0.08), rng.uniform(-0.06, 0.06) * hw)]
                snowtop = rng.random() < 0.55
                tint = rng.uniform(-0.06, 0.06)
                top_c = lerp(PA["frost"], PA["white"], rng.uniform(0.25, 0.95))
                if not snowtop:
                    top_c = lerp(PA["cyan"], PA["pale"], rng.uniform(0.3, 0.9))
                top_c = C.mul(top_c, 1.0 + tint)
                side_c = lerp(PA["turq"], PA["pale"], rng.uniform(0.25, 0.85))
                side_c = C.mul(side_c, 0.92 + tint)
                up_ids, lo_ids = [], []
                # one slab = its own verts (flat shading)
                ups, los = [], []
                for (lx, ly) in plan:
                    # tilt about local x (long axis), then yaw
                    ty_ = ly * ct - th * 0.5 * st
                    tz_ = ly * st + th * 0.5 * ct
                    wx, wy = px + lx * ca - ty_ * sa, py + lx * sa + ty_ * ca
                    wz = min(0.35, zc + tz_)
                    # slight bevel shrink on top gives chiselled ice-block silhouette
                    ups.append((wx, wy, wz))
                    ty2 = ly * ct + th * 0.5 * st
                    tz2 = ly * st - th * 0.5 * ct
                    wx2, wy2 = px + lx * ca - ty2 * sa, py + lx * sa + ty2 * ca
                    wz2 = max(-0.096, zc + tz2)
                    los.append((wx2, wy2, wz2))
                cidx = ridge_batch.v((px, py, min(0.35, zc + th * 0.5 + 0.02)), top_c)
                for (wx, wy, wz) in ups:
                    up_ids.append(ridge_batch.v((wx, wy, wz), top_c, (wx * 0.2, wy * 0.2)))
                for (wx, wy, wz) in los:
                    lo_ids.append(ridge_batch.v((wx, wy, wz), side_c, (wx * 0.2, wy * 0.2)))
                for k in range(6):
                    k2 = (k + 1) % 6
                    ridge_batch.face((cidx, up_ids[k], up_ids[k2]))
                    ridge_batch.face((lo_ids[k], lo_ids[k2], up_ids[k2], up_ids[k]))
                n_slabs += 1
                s += step
    return n_slabs


# ---------------------------------------------------------------------------
# crack networks
# ---------------------------------------------------------------------------
def _inside(x, y, margin=0.955):
    return rho_of(x, y) < margin


def _blocked(x, y, pad=1.45):
    for P in POLY:
        if P.d(x, y) < pad:
            return True
    return False


def _gen_cracks(seed):
    rng = random.Random(seed)
    cracks = []
    # main cracks: long wandering with branches
    starts = [(-40, 6), (-29, 24), (-18, -27), (3, 12), (16, 0), (25, 26), (34, -9), (40, 3),
              (-8, -8), (6, -30), (-47, 28), (31, 12), (-28, -4), (21, -8)]
    dirs = [0.55, -0.75, 0.35, -0.5, 0.9, 2.3, -0.25, 0.15, 2.6, 0.1, -0.3, 1.35, -1.15, 0.7]
    for i, ((sx, sy), ang) in enumerate(zip(starts, dirs)):
        length = rng.uniform(20.0, 38.0) if i < 9 else rng.uniform(10.0, 20.0)
        width = rng.uniform(0.22, 0.36) if i < 9 else rng.uniform(0.12, 0.2)
        pts = []
        x, y, a = sx, sy, ang
        ds = 0.85
        for step in range(int(length / ds)):
            pts.append((x, y))
            # angular random walk + occasional kink
            a += rng.uniform(-0.16, 0.16)
            if rng.random() < 0.07:
                a += rng.choice([-1.0, 1.0]) * rng.uniform(0.25, 0.6)
            x += math.cos(a) * ds
            y += math.sin(a) * ds
            if not _inside(x, y, 0.935):
                break
        if len(pts) > 3:
            cracks.append(dict(pts=pts, width=width, main=True))
            # branch
            if len(pts) > 9 and rng.random() < 0.85:
                bi = rng.randrange(3, len(pts) - 3)
                bx, by = pts[bi]
                ba = a + rng.choice([-1, 1]) * rng.uniform(0.55, 1.05)
                bp = [(bx, by)]
                bl = rng.uniform(6.0, 14.0)
                for step in range(int(bl / ds)):
                    ba += rng.uniform(-0.2, 0.2)
                    bx += math.cos(ba) * ds * 0.9
                    by += math.sin(ba) * ds * 0.9
                    if not _inside(bx, by, 0.92):
                        break
                    bp.append((bx, by))
                if len(bp) > 2:
                    cracks.append(dict(pts=bp, width=width * 0.62, main=False))
    # hairlines
    for i in range(20):
        sx, sy = rng.uniform(-48, 48), rng.uniform(-38, 38)
        if not _inside(sx, sy, 0.86) or _blocked(sx, sy, 1.7):
            continue
        a = rng.uniform(0, TAU)
        pts = [(sx, sy)]
        for step in range(int(rng.uniform(3.0, 8.0) / 0.7)):
            a += rng.uniform(-0.3, 0.3)
            sx += math.cos(a) * 0.7
            sy += math.sin(a) * 0.7
            if not _inside(sx, sy, 0.92):
                break
            pts.append((sx, sy))
        if len(pts) > 2:
            cracks.append(dict(pts=pts, width=rng.uniform(0.07, 0.14), main=False))
    return cracks


def build_cracks(frost, dark):
    cracks = _gen_cracks(6621)
    segs = 0
    for ci, ck in enumerate(cracks):
        pts = ck["pts"]
        full = catmull([(p[0], p[1], 0.0) for p in pts], 2)
        xy = [(p.x, p.y) for p in full]
        # split into runs outside polynyas / snow-hidden ridges
        run = []
        runs = []
        for i, (x, y) in enumerate(xy):
            ok = not _blocked(x, y, 1.42) and _inside(x, y, 0.962) and ridge_dist(x, y) > 1.05
            if ok:
                run.append((x, y, i / max(1, len(xy) - 1)))
            else:
                if len(run) > 2:
                    runs.append(run)
                run = []
        if len(run) > 2:
            runs.append(run)
        for run in runs:
            # skip runs wholly hidden under deep snow (>0.085)
            if sum(snow_val(x, y) for x, y, _ in run) / len(run) > 0.055:
                continue
            half = ck["width"] * 0.5
            # dark spine underlay (only main cracks)
            if ck["main"]:
                for (x1, y1, t1), (x2, y2, t2) in zip(run[:-1], run[1:]):
                    z1 = top_sample(x1, y1, 0.8, with_col=False)[0] + 0.008
                    z2 = top_sample(x2, y2, 0.8, with_col=False)[0] + 0.008
                    tx, ty = x2 - x1, y2 - y1
                    tl = math.hypot(tx, ty) or 1.0
                    nx, ny = -ty / tl, tx / tl
                    w1 = half * 1.55 * (0.35 + 4.0 * t1 * (1.0 - t1)) ** 0.5
                    w2 = half * 1.55 * (0.35 + 4.0 * t2 * (1.0 - t2)) ** 0.5
                    col = lerp(PA["abyss"], PA["deep"], 0.45)
                    a = dark.v((x1 + nx * w1, y1 + ny * w1, z1), col)
                    b = dark.v((x1 - nx * w1, y1 - ny * w1, z1), col)
                    c = dark.v((x2 - nx * w2, y2 - ny * w2, z2), col)
                    d = dark.v((x2 + nx * w2, y2 + ny * w2, z2), col)
                    dark.face((a, b, c, d))
            # frost ribbon on top
            n = len(run)
            rr = []
            for i, (x, y, t) in enumerate(run):
                xa, ya = run[max(0, i - 1)][:2]
                xb, yb = run[min(n - 1, i + 1)][:2]
                tx, ty = xb - xa, yb - ya
                tl = math.hypot(tx, ty) or 1.0
                nx, ny = -ty / tl, tx / tl
                taper = 0.25 + 0.75 * min(1.0, 0.25 + 3.2 * t * (1.0 - t))
                w = half * 0.72 * taper * (1.0 + 0.38 * n2(x * 0.8, y * 0.8, 37.0))
                if not ck["main"]:
                    w *= 0.72
                z = top_sample(x, y, 0.8, with_col=False)[0] + 0.014
                warm = 0.5 + 0.5 * n2(x * 0.45 + 3.0, y * 0.45, 41.0)
                col = lerp(PA["milkpale"], PA["white"], warm)
                rr.append((frost.v((x + nx * w, y + ny * w, z), col), frost.v((x - nx * w, y - ny * w, z), col)))
            for i in range(n - 1):
                a, b = rr[i]
                c, d = rr[i + 1]
                frost.face((a, b, d, c))
            segs += n
    return len(cracks), segs


# ---------------------------------------------------------------------------
# trapped bubbles
# ---------------------------------------------------------------------------
def build_bubbles(bubbles):
    rng = random.Random(8137)
    clusters = []
    tries = 0
    while len(clusters) < 38 and tries < 5000:
        tries += 1
        ang = rng.uniform(0, TAU)
        rr = math.sqrt(rng.uniform(0.02, 0.86))
        x, y = xy_outline(ang, rr)
        if _blocked(x, y, 1.9) or ridge_dist(x, y) < 1.4:
            continue
        u, v = x * CW + y * SW, -x * SW + y * CW
        milky_n = fbm(x * 0.038 - 8.0, y * 0.045 + 2.0, 37.0, 3)
        scour_n = fbm(u * 0.022 + 3.1, v * 0.085 - 1.7, 31.0, 3)
        if milky_n + 0.18 * scour_n < 0.10:
            continue
        if snow_val(x, y) > 0.028:
            continue
        # keep bubble clusters apart
        if any(math.hypot(x - cx, y - cy) < 3.6 for cx, cy, _ in clusters):
            continue
        clusters.append((x, y, rng.uniform(1.0, 2.4)))
    count = 0
    for ci, (cx, cy, spread) in enumerate(clusters):
        nb = rng.randint(7, 13)
        for bi in range(nb):
            a = rng.uniform(0, TAU)
            rad = spread * math.sqrt(rng.random()) * 0.9
            x, y = cx + math.cos(a) * rad * 1.25, cy + math.sin(a) * rad * 0.8
            if _blocked(x, y, 1.5) or ridge_dist(x, y) < 1.1:
                continue
            br = rng.uniform(0.07, 0.26) * (1.0 - 0.35 * rad / max(0.01, spread))
            ns = 7
            z = top_sample(x, y, 0.8, with_col=False)[0] + 0.007
            warm = rng.random()
            col = lerp(PA["milkpale"], PA["white"], 0.35 + 0.55 * warm)
            cidx = bubbles.v((x, y, z + 0.002), col, (0.5, 0.5))
            ring = []
            rot = rng.uniform(0, TAU)
            elong = rng.uniform(0.75, 1.3)
            for k in range(ns):
                aa = rot + TAU * k / ns
                rr2 = br * (1.0 + 0.18 * math.sin(k * 2.3 + ci))
                px, py = x + math.cos(aa) * rr2 * elong, y + math.sin(aa) * rr2 / elong
                pz = top_sample(px, py, 0.8, with_col=False)[0] + 0.007
                c2 = lerp(PA["milk"], PA["white"], 0.25 + 0.45 * warm)
                ring.append(bubbles.v((px, py, pz), c2, (0.5 + 0.4 * math.cos(aa), 0.5 + 0.4 * math.sin(aa))))
            for k in range(ns):
                bubbles.face((cidx, ring[k], ring[(k + 1) % ns]))
            count += 1
    return len(clusters), count


# ---------------------------------------------------------------------------
# pancakes + slush brash pads inside polynyas
# ---------------------------------------------------------------------------
def build_pancakes(pancake, slush, water, ice_frost_batch):
    rng = random.Random(9321)
    n_p = 0
    for P in POLY:
        if P.kind != "lead":
            continue
        wx = P.water_z
        # cluster of pancakes biased to one side of the lead
        side = rng.uniform(0, TAU)
        n = 5 if P.rx > 10 else 4
        for k in range(n):
            phi = side + rng.uniform(-1.2, 1.2)
            d = rng.uniform(0.35, 0.96)
            x, y = P.xy(d, phi)
            r = rng.uniform(0.55, 1.55) * (1.0 - 0.35 * d)
            ns = 16
            rot = rng.uniform(0, TAU)
            rimz = wx + rng.uniform(0.026, 0.040)
            top_col = lerp(PA["milk"], PA["milkpale"], rng.uniform(0.25, 0.8))
            ccol = lerp(PA["pale"], PA["milkpale"], rng.uniform(0.2, 0.75))
            rimc = lerp(PA["frost"], PA["white"], rng.uniform(0.3, 0.9))
            shape = [1.0 + 0.055 * math.sin(3 * k + rot) + 0.04 * math.sin(5 * k + rot * 2.1) + 0.03 * math.sin(2 * k - rot) + rng.uniform(-0.025, 0.025) for k in range(ns)]
            zc = rimz + 0.018

            def pt(dd, k, z):
                a = rot + TAU * k / ns
                rr = r * shape[k % ns] * dd
                return (x + math.cos(a) * rr, y + math.sin(a) * rr * 0.92, z)

            cid = pancake.v((x, y, zc), top_col, (0.5, 0.5))
            mid, outer, low, bottom = [], [], [], []
            for k in range(ns):
                mid.append(pancake.v(pt(0.58, k, zc + 0.004 + 0.004 * math.sin(k * 1.7)), ccol, (0.5 + 0.25 * math.cos(k), 0.5 + 0.25 * math.sin(k))))
                outer.append(pancake.v(pt(1.0, k, rimz + 0.012), rimc, (0.5 + 0.45 * math.cos(k), 0.5 + 0.45 * math.sin(k))))
                low.append(pancake.v(pt(1.04, k, rimz - 0.02), C.mul(PA["turq"], 0.9), (0.5 + 0.45 * math.cos(k), 0.5 + 0.2 * math.sin(k))))
                bottom.append(pancake.v(pt(0.86, k, wx - 0.045), PA["blue_deep"], (0.5, 0.5)))
            for k in range(ns):
                k2 = (k + 1) % ns
                pancake.face((cid, mid[k], mid[k2]))
                pancake.face((mid[k], outer[k], outer[k2], mid[k2]))
                pancake.face((outer[k], low[k], low[k2], outer[k2]))
            n_p += 1
        # floating slush / brash pads around the slushy rim
        n_s = 12 if P.rx > 10 else 9
        for k in range(n_s):
            phi = TAU * k / n_s + rng.uniform(-0.25, 0.25)
            d = rng.uniform(0.92, 1.20)
            x, y = P.xy(d, phi)
            r = rng.uniform(0.22, 0.72)
            ns = 8
            rot = rng.uniform(0, TAU)
            colc = lerp(PA["slush"], PA["frost"], rng.uniform(0.25, 0.8))
            cole = lerp(PA["milkpale"], PA["pale"], rng.uniform(0.3, 0.8))
            z = wx + 0.012 + rng.uniform(0.0, 0.006)
            cid = slush.v((x, y, z + 0.004), colc, (0.5, 0.5))
            ring = []
            for q in range(ns):
                a = rot + TAU * q / ns
                rr = r * (1.0 + 0.3 * math.sin(2 * a + k) + rng.uniform(-0.12, 0.12))
                ring.append(slush.v((x + math.cos(a) * rr * 1.2, y + math.sin(a) * rr * 0.85, z), cole, (0.5 + 0.4 * math.cos(a), 0.5 + 0.4 * math.sin(a))))
            for q in range(ns):
                slush.face((cid, ring[q], ring[(q + 1) % ns]))
    # a few small brash pads in the larger melt spots so they read as slushy holes
    for P in SPOTS:
        if P.rx < 1.8:
            continue
        for k in range(4):
            phi = rng.uniform(0, TAU)
            d = rng.uniform(0.86, 1.10)
            x, y = P.xy(d, phi)
            r = rng.uniform(0.14, 0.34)
            ns = 7
            colc = lerp(PA["slush"], PA["frost"], rng.uniform(0.3, 0.8))
            z = P.water_z + 0.012
            cid = slush.v((x, y, z + 0.004), colc)
            ring = []
            for q in range(ns):
                a = TAU * q / ns + k
                rr = r * (1.0 + 0.25 * math.sin(2 * a + k * 2.0))
                ring.append(slush.v((x + math.cos(a) * rr * 1.15, y + math.sin(a) * rr * 0.85, z), PA["milkpale"]))
            for q in range(ns):
                slush.face((cid, ring[q], ring[(q + 1) % ns]))
    return n_p


# ---------------------------------------------------------------------------
# main build
# ---------------------------------------------------------------------------
def build(do_render=True):
    root = B_reset()
    setup_materials()
    ice = batch("P4_Ice_Top", "Pool_IceTop_Sculpted", smooth=True)
    shelf = batch("P4_Ice_Shelf", "Pool_Shelf_Strata", smooth=False)
    bottom = batch("P4_Ice_Glass", "Pool_Shelf_Underside", smooth=False)
    slush = batch("P4_Ice_Slush", "Pool_Polynya_Basins", smooth=True)
    water = batch("P4_Ice_Water", "Pool_OpenWater_Surfaces", smooth=True)
    bed = batch("P4_Ice_WaterBed", "Pool_WaterBeds", smooth=False)
    ridge = batch("P4_Ice_Snow", "Pool_Pressure_Ridges", smooth=False)
    frost = batch("P4_Ice_Frost", "Pool_Frost_Crack_Ribbons", smooth=True)
    dark = batch("P4_Ice_Frost", "Pool_Dark_Crack_Spines", smooth=True)
    bubbles = batch("P4_Ice_Bubble", "Pool_Trapped_Bubbles", smooth=False)
    pancake = batch("P4_Ice_Frost", "Pool_Pancake_Ice", smooth=True)

    r0 = build_top_grid(ice)
    build_shelf(shelf, bottom)
    build_polynyas(slush, water, bed, shelf)
    n_slabs = build_ridges(ridge)
    n_cracks, crack_segs = build_cracks(frost, dark)
    n_clusters, n_bubbles = build_bubbles(bubbles)
    n_pancakes = build_pancakes(pancake, slush, water, frost)
    nobj = C.flush_all()
    root = bpy.data.objects.get(NAME)
    st = B.asset_stats()
    st["glb_label"] = NAME
    st["datum"] = {"top_ice_z": 0.0, "relief_min_z": -0.10, "relief_max_z": 0.35, "shelf_bottom_z": -1.82,
                   "extent_x": [-61.7, 61.7], "extent_y": [-49.7, 49.7], "origin": "centre (0,0,0)"}
    st["counts"] = {"batches": nobj, "open_leads": len(LEADS), "small_melt_spots": len(SPOTS),
                    "polynyas_total": len(POLY), "pressure_ridges": len(RIDGES), "crack_lines": n_cracks,
                    "crack_segments": crack_segs, "bubble_clusters": n_clusters, "bubbles": n_bubbles,
                    "pancake_discs": n_pancakes, "ridge_slabs": n_slabs}
    st["materials"] = sorted({m for m in st["materials"]})
    st["notes"] = ("Single continuous ice sheet with closed underside; polynyas are overlay basin islands "
                   "with glossy water discs and dark water beds, no holes in the main ice mesh.")
    B.write_stats(NAME, st)
    if "--source-only" not in sys.argv:
        B.save_source(NAME)
    st2, out = B.export_glb(NAME)
    st2.update({k: st[k] for k in ("glb_label", "datum", "counts", "notes")})
    B.write_stats(NAME, st2)
    print("STATS", {k: st2[k] for k in ("triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "materials", "export_meshes")}, flush=True)
    print("COUNTS", st2["counts"], flush=True)
    if do_render:
        views = [
            dict(name="top_down", pos=(0.0, -0.01, 190.0), target=(0.0, 0.0, 0.0), ortho=143.0, samples=40),
            dict(name="hero_threequarter", pos=(74.0, -112.0, 52.0), target=(-1.0, 2.0, -2.0), lens=35, samples=44),
            dict(name="detail_closeup", pos=(13.0, -35.0, 13.5), target=(-3.0, -8.0, 0.0), lens=44, samples=48),
            dict(name="detail_lead", pos=(31.5, -10.5, 9.2), target=(41.8, 1.2, -0.3), lens=42, samples=48),
        ]
        log = C.render_views(NAME, views, ground_z=-1.84, ground_color=(0.67, 0.75, 0.86),
                             sky=(0.30, 0.46, 0.72), sun_color=(1.0, 0.90, 0.80), sun_energy=4.8,
                             exposure=0.02, ground_size=900, fill_energy=2000, sun_rot=(48, 10, -38),
                             sky_strength=0.85)
    return st2


def B_reset():
    """Reset through atlas_bench but keep our Phase 4 output folders."""
    import atlas_bench as BB
    BB.SOURCES = C.P4 / "sources"
    BB.RENDERS = C.P4 / "renders"
    root = BB.reset(NAME, seed=4411)
    C.MATS.clear()
    C.BATCHES.clear()
    return root


if __name__ == "__main__":
    do_r = "norender" not in sys.argv and "--source-only" not in sys.argv
    build(do_r)
