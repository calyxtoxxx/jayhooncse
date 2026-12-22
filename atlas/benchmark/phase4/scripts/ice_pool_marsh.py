"""Phase 4 Ice pool repair: Phase4_IceMarshReedA / Phase4_IceMarshReedB.

Two frozen-marsh tussock / reed clumps that break through the bog ice:
  * bent straw-ochre sedge blades with ice-sheathed pale bases and frost-bleached tips
  * cattail stems with velvety brown seed heads, frost caps and spikes
  * ice-sheathed stem bases, glossy frozen apron, dark root crown, snow / rime lumps

A: tall dense cattail-led clump (about 2.1 m tall).  B: broader, more drooping sedge fan
with fewer cattails.  Ground origin (0,0,0).

Run: blender.exe -b -P ice_pool_marsh.py -- [A|B|both] [norender]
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
from ice_pool_common import (TAU, PI, srgb, lerp, clamp, smoothstep, n2, fbm, batch, add_blob,
                             add_tube, add_cone, frame_from_dir)  # noqa: E402
import atlas_bench as B  # noqa: E402

RP = dict(
    straw=srgb("#c7a055"), gold=srgb("#d9b86a"), pale=srgb("#e0cf9f"), bleached=srgb("#eadfc2"),
    brown=srgb("#9a7136"), dark=srgb("#684a24"), root=srgb("#40301f"),
    frost=srgb("#f2f8f9"), frost_shade=srgb("#bcd7e4"), snow=srgb("#f4fafb"),
    ice_pale=srgb("#c2e4e9"), ice_milk=srgb("#a2d5de"), ice_turq=srgb("#4fb2c3"), ice_deep=srgb("#1f7c96"),
    slush=srgb("#d3ebec"),
    head=srgb("#5c3b20"), head_dark=srgb("#3c2614"), head_warm=srgb("#7c5127"), head_frost=srgb("#d9cbb6"),
)


def _mats():
    C.vertex_material("P4_Reed_Sedge", rough=0.64, spec=0.3, double_sided=True)
    C.vertex_material("P4_Reed_Stem", rough=0.66, spec=0.3)
    C.vertex_material("P4_Reed_Head", rough=0.86, spec=0.25, double_sided=True)
    C.vertex_material("P4_Reed_Ice", rough=0.18, coat=0.36, coat_rough=0.08, spec=0.55)
    C.vertex_material("P4_Reed_Frost", rough=0.62, spec=0.3)


# ---------------------------------------------------------------------------
# builders
# ---------------------------------------------------------------------------
def frozen_apron(tub, cx, cy, rx, ry, seed, sectors=30, top=0.13):
    """Low glossy frozen apron / ice-sheathed tussock skirt."""
    harm = [(2, 0.10, seed), (3, 0.08, seed * 2.1), (5, 0.05, seed * 3.3), (9, 0.03, seed * 1.3)]

    def sh(phi):
        return 1.0 + sum(a * math.sin(f * phi + p) for f, a, p in harm)

    def pt(d, phi):
        s = sh(phi)
        x = cx + d * s * rx * math.cos(phi)
        y = cy + d * s * ry * math.sin(phi)
        z = top * (1.0 - d ** 1.8) + 0.022 * n2(x * 3.0, y * 3.0, seed) - 0.035 * smoothstep(0.86, 1.0, d) - 0.03 * d
        return x, y, z

    def col(x, y, d, phi):
        n = fbm(x * 3.0 + seed, y * 3.0, seed + 1.0, 2)
        c = lerp(RP["ice_milk"], RP["ice_pale"], 0.5 + 0.4 * n)
        c = lerp(c, RP["ice_turq"], smoothstep(0.05, 0.55, n2(x * 4.0 + 7.0, y * 2.6, seed + 2.0)) * 0.55 * smoothstep(0.25, 0.9, d))
        c = lerp(c, RP["slush"], smoothstep(-0.1, 0.4, n) * 0.55)
        c = lerp(c, RP["snow"], smoothstep(0.18, 0.5, fbm(x * 2.3 + 3.0, y * 2.3, seed + 5.0, 2)) * 0.6)
        c = lerp(c, RP["ice_deep"], smoothstep(0.90, 1.0, d) * 0.55)
        return c

    zc = top + 0.022 * n2(cx * 3.0, cy * 3.0, seed) - 0.028
    cid = tub.v((cx, cy, zc), col(cx, cy, 0.0, 0.0), (0.5, 0.5))
    rings = []
    for ri, d in enumerate([0.30, 0.55, 0.76, 0.90, 1.0]):
        ring = []
        for k in range(sectors):
            phi = TAU * (k + (0.5 if ri % 2 else 0.0)) / sectors
            x, y, z = pt(d, phi)
            ring.append(tub.v((x, y, z), col(x, y, d, phi), (x / 0.9, y / 0.9)))
        rings.append(ring)
    for k in range(sectors):
        k2 = (k + 1) % sectors
        tub.face((cid, rings[0][k], rings[0][k2]))
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(sectors):
            k2 = (k + 1) % sectors
            tub.face((a[k], b[k], b[k2], a[k2]))


def root_crown(ice, frost, cx, cy, radii, seed, z=0.10):
    def col(p, d, up_t, radial):
        n = fbm(p.x * 5.0 + seed, p.y * 5.0, seed + 2.0, 2)
        c = lerp(RP["root"], RP["dark"], 0.5 + 0.4 * n + 0.15 * up_t)
        c = lerp(c, RP["straw"], smoothstep(0.25, 0.6, n + 0.35 * up_t) * 0.45)
        c = lerp(c, RP["ice_milk"], smoothstep(0.30, 0.02, up_t + 0.2 * n) * 0.65)
        c = lerp(c, RP["frost"], smoothstep(0.62, 0.92, up_t + 0.22 * n) * 0.8)
        return c

    add_blob(ice, (cx, cy, z), radii, RP["root"], subdiv=3, seed=seed, rough=0.26, freq=1.7, col_fn=col,
             flat_bottom=-z - 0.03, smooth=True)


def sedge_blade(tub, base, yaw, lean, length, width, curve, twist, rng, cols, segs=3, droop=0.0, hor_max=None):
    """Folded, arching sedge blade. Returns the tip point."""
    base = Vector(base)
    if hor_max is not None and length * (lean + curve) > hor_max:
        k = hor_max / (length * (lean + curve))
        lean *= k
        curve *= k
    dx, dy = math.cos(yaw), math.sin(yaw)
    side = Vector((-dy, dx, 0.0))
    pts = []
    for i in range(segs + 1):
        t = i / segs
        hor = length * (lean * t + curve * t * t)
        z = length * (0.10 + 0.90 * t - 0.34 * curve * t * t - 0.38 * lean * t * t * t - droop * t * t * t)
        pts.append(base + Vector((dx * hor, dy * hor, z)))
    rows = []
    for i, p in enumerate(pts):
        t = i / segs
        w = width * (1.0 - 0.92 * t) * (0.55 + 0.45 * min(1.0, t * 6.0))
        c0, c1, c2 = cols
        c = lerp(c0, c1, smoothstep(0.0, 0.36, t))
        c = lerp(c, c2, smoothstep(0.52, 1.0, t))
        # longitudinal rib shading
        shade = 0.90 + 0.16 * rng.random()
        # twisted fold: ridge leans sideways with twist along the blade
        sw = math.sin(twist + t * 1.8) * w * 0.34
        L = tub.v(p - side * w * 0.5, C.mul(c, shade * 0.95), (0.0, t))
        M = tub.v(p + Vector((-dy, dx, 0)) * sw + Vector((0, 0, w * 0.26)), C.mul(lerp(c, c2, 0.15), shade * 1.06), (0.5, t))
        R = tub.v(p + side * w * 0.5, C.mul(c, shade * 0.88), (1.0, t))
        rows.append((L, M, R))
    for a, b in zip(rows[:-1], rows[1:]):
        tub.face((a[0], b[0], b[1], a[1]))
        tub.face((a[1], b[1], b[2], a[2]))
    return pts[-1]


def cattail(stem, ice, heads, frost, base, yaw, height, lean, curve, seed, rng, head_len, head_r, sheath_h,
            burst=False, hor_max=None):
    base = Vector(base)
    if hor_max is not None and height * (lean + curve) > hor_max:
        k = hor_max / (height * (lean + curve))
        lean *= k
        curve *= k
    dx, dy = math.cos(yaw), math.sin(yaw)
    n_pts = 8
    pts = []
    for i in range(n_pts):
        t = i / (n_pts - 1)
        hor = height * (lean * t + curve * t * t)
        z = height * (t - 0.07 * t * t * max(0.0, curve - 0.3))
        pts.append(base + Vector((dx * hor, dy * hor, z)))
    r0 = 0.014 + 0.004 * rng.random()
    radii = [r0 * (1.0 - 0.55 * (i / (n_pts - 1)) ** 1.4) for i in range(n_pts)]
    cols = []
    for i in range(n_pts):
        t = i / (n_pts - 1)
        c = lerp(RP["brown"], RP["straw"], smoothstep(0.0, 0.5, t))
        c = lerp(c, RP["pale"], smoothstep(0.45, 0.9, t))
        cols.append(c)
    add_tube(stem, pts, radii, sides=5, cols=cols, cap=True, hint=(0, 0, 1))
    # ice-sheathed base around the stem
    hs = sheath_h / height
    sp = []
    for i in range(4):
        t = hs * i / 3
        hor = height * (lean * t + curve * t * t)
        z = height * (t - 0.07 * t * t * max(0.0, curve - 0.3))
        sp.append(base + Vector((dx * hor, dy * hor, z)) + Vector((0, 0, -0.03)))
    if sp[-1].z < 0.03:
        sp[-1].z = 0.035
    sr = [radii[0] + 0.017, radii[0] + 0.014, radii[0] + 0.010, radii[0] + 0.004]
    scols = [RP["ice_milk"], RP["ice_turq"], RP["ice_pale"], RP["slush"]]
    add_tube(ice, sp, sr, sides=6, cols=scols, cap=True, hint=(0, 0, 1),
             col_fn=lambda i, k, p, base_c: lerp(base_c, RP["ice_deep"], 0.22 * (0.5 + 0.5 * math.sin(k * 1.9 + i))))
    # ---- cattail seed head: velvety capsule following the upper stem direction
    t_h = rng.uniform(0.74, 0.82)
    idx = t_h * (n_pts - 1)
    i0 = int(idx)
    p_lo = pts[i0].lerp(pts[min(n_pts - 1, i0 + 1)], idx - i0)
    # stem tangent at head
    i1 = min(n_pts - 1, i0 + 1)
    tang = (pts[i1] - pts[max(0, i0 - 1)]).normalized()
    u, v, d = frame_from_dir(tang, hint=(1, 0, 0))
    sides = 9
    prof = [(-0.56, 0.16), (-0.50, 0.62), (-0.34, 0.94), (-0.05, 1.0), (0.26, 0.97), (0.44, 0.80), (0.53, 0.48), (0.56, 0.12)]
    rings = []
    for pi, (s, rf) in enumerate(prof):
        ring = []
        tt = pi / (len(prof) - 1)
        for k in range(sides):
            a = TAU * k / sides + (0.12 if pi % 2 else 0.0)
            rr = head_r * rf * (1.0 + 0.05 * math.sin(k * 2.7 + seed) + 0.04 * rng.uniform(-1, 1))
            p = p_lo + d * (s * head_len) + (u * math.cos(a) + v * math.sin(a)) * rr
            # colour: dark velvety base -> warm brown -> frosted cap
            cc = lerp(RP["head_dark"], RP["head"], smoothstep(0.0, 0.4, tt))
            cc = lerp(cc, RP["head_warm"], smoothstep(0.2, 0.65, tt + 0.15 * math.sin(a * 2 + seed)) * 0.55)
            cc = lerp(cc, RP["head_frost"], smoothstep(0.60, 0.97, tt + 0.12 * math.sin(a * 3 + seed + pi)) * 0.9)
            cc = C.mul(cc, 0.92 + 0.14 * math.sin(k * 3.1 + pi * 1.3 + seed))
            ring.append(heads.v(p, cc, (k / sides, s * head_len)))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            k2 = (k + 1) % sides
            heads.face((a[k], a[k2], b[k2], b[k]))
    # end rings
    top_c = p_lo + d * (prof[0][0] * head_len)
    ci = heads.v(top_c, RP["head_dark"])
    for k in range(sides):
        heads.face((ci, rings[0][(k + 1) % sides], rings[0][k]))
    tip_c = p_lo + d * (prof[-1][0] * head_len)
    ti = heads.v(tip_c, RP["head_frost"])
    for k in range(sides):
        heads.face((rings[-1][k], rings[-1][(k + 1) % sides], ti))
    # slender spike above the head
    p_sp0 = p_lo + d * (0.50 * head_len)
    p_sp1 = p_lo + d * ((0.50 * head_len) + rng.uniform(0.14, 0.24)) + Vector((dx, dy, 0)) * rng.uniform(0.01, 0.06)
    add_cone(stem, p_sp0, p_sp1, max(0.006, r0 * 0.6), sides=4, cols=[RP["pale"], RP["frost"]])
    # rime / snow cap sitting on most heads
    if rng.random() < 0.8:
        cp = p_lo + d * ((0.40 + rng.uniform(0.0, 0.1)) * head_len) + Vector((0, 0, head_r * 0.62))
        add_blob(frost, cp, (head_r * rng.uniform(0.62, 0.86), head_r * rng.uniform(0.62, 0.86), head_r * rng.uniform(0.42, 0.6)),
                 RP["snow"], subdiv=2, seed=seed + 1.3, rough=0.28, freq=2.0,
                 col_fn=lambda p, dd, up_t, radial: lerp(RP["frost_shade"], RP["snow"], smoothstep(-0.2, 0.5, dd.z + 0.2 * n2(p.x * 9, p.y * 9, seed))), smooth=True)
    if burst:
        for q in range(3):
            ang = rng.uniform(0, TAU)
            bp = p_lo + d * ((0.56 * head_len) + rng.uniform(0.02, 0.12)) + (u * math.cos(ang) + v * math.sin(ang)) * head_r * rng.uniform(0.2, 0.9)
            add_blob(frost, bp, (0.045, 0.045, 0.07), RP["snow"], subdiv=1, seed=seed + q * 1.7, rough=0.35, freq=2.0,
                     col_fn=lambda p, dd, up_t, radial: lerp(RP["pale"], RP["frost"], up_t), smooth=True)


def rime_lump(frost, center, radii, seed, col_a=None, col_b=None):
    ca, cb = col_a or RP["frost_shade"], col_b or RP["snow"]

    def col(p, d, up_t, radial):
        nn = n2(p.x * 8.0 + seed, p.y * 8.0, seed + 1.0)
        return C.mul(lerp(ca, cb, smoothstep(-0.25, 0.55, d.z + 0.2 * nn)), 0.95 + 0.07 * nn)

    add_blob(frost, center, radii, RP["snow"], subdiv=2 if radii[0] > 0.05 else 1, seed=seed, rough=0.3, freq=2.1,
             col_fn=col, smooth=True)


# ---------------------------------------------------------------------------
# asset definitions
# ---------------------------------------------------------------------------
BLADE_SETS = [
    (RP["ice_pale"], RP["straw"], RP["bleached"]),
    (RP["ice_milk"], RP["gold"], RP["frost"]),
    (RP["ice_pale"], RP["brown"], RP["pale"]),
    (RP["ice_milk"], RP["straw"], RP["frost"]),
    (RP["ice_pale"], RP["gold"], RP["pale"]),
    (RP["slush"], RP["brown"], RP["straw"]),
]


def build_A(do_render=True):
    NAME = "Phase4_IceMarshReedA"
    C.reset_asset(NAME, seed=4303)
    _mats()
    ice = batch("P4_Reed_Ice", "ReedA_Frozen_Apron_RootCrowns", smooth=True)
    stems = batch("P4_Reed_Stem", "ReedA_Cattail_Stems", smooth=True)
    heads = batch("P4_Reed_Head", "ReedA_Cattail_Heads", smooth=True)
    sedge = batch("P4_Reed_Sedge", "ReedA_Sedge_Blades", smooth=True)
    frost = batch("P4_Reed_Frost", "ReedA_Rime_Caps", smooth=True)
    rng = random.Random(4303)

    crowns = [(-0.14, 0.05, 0.135), (0.21, -0.09, 0.115), (0.02, 0.22, 0.095)]
    frozen_apron(ice, -0.08, 0.03, 0.78, 0.66, 3.3, sectors=32, top=0.15)
    for i, (cx, cy, rr) in enumerate(crowns):
        root_crown(ice, frost, cx, cy, (rr * 1.08, rr * 0.96, rr * 1.55), 7.1 + i * 2.3, z=0.10)

    # cattails -----------------------------------------------------------------
    stem_specs = []
    for i in range(13):
        c = crowns[i % len(crowns)]
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.04, 0.30)
        bx, by = c[0] + math.cos(a) * r, c[1] + math.sin(a) * r
        yaw = a + rng.uniform(-0.5, 0.5)
        height = rng.uniform(1.38, 1.94) if i > 1 else rng.uniform(1.86, 1.98)
        lean = rng.uniform(0.03, 0.13)
        curve = rng.uniform(0.03, 0.24)
        stem_specs.append(dict(base=(bx, by, 0.06), yaw=yaw, height=height, lean=lean, curve=curve))
    for i, sp in enumerate(stem_specs):
        cattail(stems, ice, heads, frost, sp["base"], sp["yaw"], sp["height"], sp["lean"], sp["curve"],
                seed=11.0 + i * 1.37, rng=rng, head_len=rng.uniform(0.22, 0.31), head_r=rng.uniform(0.042, 0.056),
                sheath_h=rng.uniform(0.22, 0.42), burst=(i in (3, 8)), hor_max=rng.uniform(0.20, 0.36))

    # sedge blades ---------------------------------------------------------------
    for i in range(140):
        c = crowns[int(rng.random() ** 1.4 * len(crowns)) % len(crowns)]
        a = rng.uniform(0, TAU)
        r = 0.05 + 0.22 * rng.random()
        base = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, 0.07 + 0.04 * rng.random())
        yaw = a + rng.uniform(-0.9, 0.9)
        # mostly tall with some shorter outer blades
        L = rng.uniform(0.70, 1.52) if i > 28 else rng.uniform(0.52, 1.00)
        lean = rng.uniform(0.04, 0.24)
        curve = rng.uniform(0.14, 0.56)
        cols = BLADE_SETS[int(rng.random() * len(BLADE_SETS)) % len(BLADE_SETS)]
        tip = sedge_blade(sedge, base, yaw, lean, L, rng.uniform(0.028, 0.050), curve, rng.uniform(0, TAU), rng, cols,
                          segs=3, droop=rng.uniform(0.02, 0.16), hor_max=rng.uniform(0.16, 0.34))
        # frost bead on some bent blade tips
        if i % 13 == 0:
            rime_lump(frost, tip + Vector((0, 0, 0.008)), (rng.uniform(0.020, 0.030), rng.uniform(0.020, 0.030), rng.uniform(0.016, 0.024)),
                      50.0 + i, RP["pale"], RP["snow"])

    # rime lumps and ice beads on the root crowns ------------------------------
    for i in range(11):
        c = crowns[i % len(crowns)]
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.05, 0.27)
        z = 0.20 + 0.13 * rng.random()
        rime_lump(frost, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, z),
                  (rng.uniform(0.045, 0.095), rng.uniform(0.04, 0.08), rng.uniform(0.03, 0.055)), 80.0 + i)
    for i in range(12):
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.25, 0.68)
        add_blob(ice, (-0.08 + math.cos(a) * r, 0.03 + math.sin(a) * r * 0.85, 0.045), (rng.uniform(0.035, 0.07), rng.uniform(0.03, 0.06), rng.uniform(0.022, 0.04)),
                 RP["ice_milk"], subdiv=1, seed=100.0 + i, rough=0.25, col_top=RP["snow"], smooth=True, flat_bottom=-0.05)
    # two little icicles under the outer sheath fringe
    for i, (bx, by, yy) in enumerate([(0.10, -0.32, 0.2), (-0.36, -0.10, -0.5), (0.38, 0.18, 0.9)]):
        p0 = Vector((bx, by, 0.11))
        p1 = p0 + Vector((math.cos(yy) * 0.03, math.sin(yy) * 0.03, -rng.uniform(0.08, 0.13)))
        add_cone(ice, p0, p1, 0.018, sides=5, cols=[RP["ice_pale"], RP["ice_turq"]])

    C.flush_all()
    return _finish(NAME, do_render, views=[
        dict(name="hero", pos=(2.55, -3.35, 1.62), target=(0.02, 0.0, 1.02), lens=50, samples=48),
        dict(name="detail", pos=(1.15, -1.65, 1.42), target=(0.06, 0.02, 1.26), lens=62, samples=48),
    ])


def build_B(do_render=True):
    NAME = "Phase4_IceMarshReedB"
    C.reset_asset(NAME, seed=4404)
    _mats()
    ice = batch("P4_Reed_Ice", "ReedB_Frozen_Apron_RootCrowns", smooth=True)
    stems = batch("P4_Reed_Stem", "ReedB_Cattail_Stems", smooth=True)
    heads = batch("P4_Reed_Head", "ReedB_Cattail_Heads", smooth=True)
    sedge = batch("P4_Reed_Sedge", "ReedB_Sedge_Blades", smooth=True)
    frost = batch("P4_Reed_Frost", "ReedB_Rime_Caps", smooth=True)
    rng = random.Random(4404)

    crowns = [(-0.23, 0.04, 0.13), (0.21, -0.06, 0.12), (0.02, 0.16, 0.095)]
    frozen_apron(ice, -0.18, 0.03, 0.52, 0.47, 5.3, sectors=28, top=0.14)
    frozen_apron(ice, 0.20, -0.03, 0.49, 0.45, 8.3, sectors=28, top=0.13)
    for i, (cx, cy, rr) in enumerate(crowns):
        root_crown(ice, frost, cx, cy, (rr * 1.10, rr * 0.98, rr * 1.42), 17.1 + i * 2.3, z=0.10)

    # a few cattails, lower and more bowed than A -------------------------------
    for i in range(6):
        c = crowns[i % 2]
        a = i * 2.399 + rng.uniform(-0.3, 0.3)
        r = rng.uniform(0.03, 0.20)
        bx, by = c[0] + math.cos(a) * r, c[1] + math.sin(a) * r
        cattail(stems, ice, heads, frost, (bx, by, 0.06), a + rng.uniform(-0.4, 0.4),
                height=rng.uniform(1.25, 1.74), lean=rng.uniform(0.05, 0.17), curve=rng.uniform(0.06, 0.30),
                seed=31.0 + i * 1.37, rng=rng, head_len=rng.uniform(0.21, 0.28), head_r=rng.uniform(0.040, 0.052),
                sheath_h=rng.uniform(0.20, 0.38), burst=(i == 2), hor_max=rng.uniform(0.22, 0.36))

    # broad drooping sedge fan ---------------------------------------------------
    for i in range(180):
        c = crowns[int(rng.random() ** 1.25 * 2.99) % len(crowns)]
        a = rng.uniform(0, TAU)
        r = 0.04 + 0.20 * rng.random()
        base = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, 0.07 + 0.04 * rng.random())
        yaw = a + rng.uniform(-1.0, 1.0)
        L = rng.uniform(0.52, 1.25) if i > 36 else rng.uniform(0.40, 0.86)
        lean = rng.uniform(0.08, 0.32)
        curve = rng.uniform(0.20, 0.66)
        cols = BLADE_SETS[(int(rng.random() * 5) + (i % 2) * 2) % len(BLADE_SETS)]
        tip = sedge_blade(sedge, base, yaw, lean, L, rng.uniform(0.030, 0.055), curve, rng.uniform(0, TAU), rng, cols,
                          segs=3, droop=rng.uniform(0.02, 0.18), hor_max=rng.uniform(0.18, 0.34))
        if i % 17 == 0:
            rime_lump(frost, tip + Vector((0, 0, 0.008)), (rng.uniform(0.020, 0.032), rng.uniform(0.020, 0.032), rng.uniform(0.016, 0.024)),
                      150.0 + i, RP["pale"], RP["snow"])

    for i in range(13):
        c = crowns[i % len(crowns)]
        a = rng.uniform(0, TAU)
        r = rng.uniform(0.05, 0.26)
        rime_lump(frost, (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, 0.18 + 0.12 * rng.random()),
                  (rng.uniform(0.045, 0.09), rng.uniform(0.04, 0.08), rng.uniform(0.028, 0.05)), 180.0 + i)
    for i in range(12):
        a = rng.uniform(0, TAU)
        cx, r = (-0.20, 0.58) if i % 2 else (0.24, 0.54)
        add_blob(ice, (cx + math.cos(a) * r * 0.85, 0.03 + math.sin(a) * r * 0.72, 0.045), (rng.uniform(0.035, 0.07), rng.uniform(0.03, 0.06), rng.uniform(0.022, 0.04)),
                 RP["ice_milk"], subdiv=1, seed=200.0 + i, rough=0.25, col_top=RP["snow"], smooth=True, flat_bottom=-0.05)

    C.flush_all()
    return _finish(NAME, do_render, views=[
        dict(name="hero", pos=(-2.55, -3.30, 1.52), target=(0.0, 0.0, 0.86), lens=50, samples=48),
        dict(name="detail", pos=(1.25, -1.62, 1.30), target=(-0.04, 0.02, 1.02), lens=60, samples=48),
    ])


def _finish(NAME, do_render, views):
    st = B.asset_stats()
    st["glb_label"] = NAME
    st["notes"] = "Ground origin (0,0,0); frozen apron and sheath bases sit at z=0, all geometry at/above ground."
    B.write_stats(NAME, st)
    B.save_source(NAME)
    st2, out = B.export_glb(NAME)
    st2["notes"] = st["notes"]
    st2["glb_label"] = NAME
    B.write_stats(NAME, st2)
    print("STATS", NAME, {k: st2[k] for k in ("triangles", "vertices", "glb_bytes", "bounds_blender_min", "bounds_blender_max", "materials")}, flush=True)
    if do_render:
        C.render_views(NAME, views, ground_z=-0.028, ground_color=(0.46, 0.55, 0.69), sky=(0.26, 0.43, 0.70),
                       sun_color=(1.0, 0.91, 0.82), sun_energy=4.9, exposure=0.04, ground_size=80,
                       fill_energy=260, sun_rot=(52, 10, -40), sky_strength=0.85, samples_default=44)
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
