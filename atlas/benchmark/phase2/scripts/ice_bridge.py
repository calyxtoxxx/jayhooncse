"""Phase 2 Ice Kingdom asset: The Moonrune Span (Blender 5.3.1).

Run from the repository root:
    blender.exe -b -P atlas/benchmark/phase2/scripts/ice_bridge.py

A covered-in-frost elevated ice bridge spanning X = -8..+8 m, 3.2 m wide.
A high pointed arch (clear span 6.4 m) opens between heavy stepped, arcaded
abutments.  The deck has individually modelled crystal flagstones, turned
balusters on sloped plinths, carved rune posts, end crystal lanterns, snow,
and icicles.  +Y is the front, Z is up, origin is ground centre.
"""
from __future__ import annotations

import math
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import ice_arch_common as C
from ice_arch_common import B

import bpy
from mathutils import Vector

PI, TAU = math.pi, math.tau
NAME = "Phase2_IceBridge"
ROOT = B.reset(NAME, seed=2601)
R = random.Random(2623)
SKIP_RENDER = os.environ.get("ICE_SKIP_RENDER") == "1"

_bench_box = B.box


def _single_bevel_box(*args, **kwargs):
    if kwargs.get("segments", 1) > 1:
        kwargs["segments"] = 1
    return _bench_box(*args, **kwargs)


B.box = _single_bevel_box

# ---------------------------------------------------------------------------
# Materials: four existing ice texture sets plus restrained flat accents
# ---------------------------------------------------------------------------
borealis = B.pbr("bridge_borealis_ice", "ice", "glacial_ai", rough=0.24, metal=0.04, normal_strength=1.1, uv_tile=3.0)
ashlar = B.pbr("bridge_ancient_ashlar", "ice", "ancient_ice_ashlar", rough=0.52, metal=0.02, normal_strength=1.2, uv_tile=3.2)
snow = B.pbr("bridge_rime_snow", "ice", "rime_snow", rough=0.84, normal_strength=0.9, uv_tile=2.5)
bronze = B.pbr("bridge_frozen_bronze", "ice", "frozen_bronze", rough=0.56, metal=0.74, normal_strength=1.0, uv_tile=1.9)
core_ice = B.flat("bridge_deep_ice_core", (0.018, 0.050, 0.085), rough=0.42, metal=0.10, coat=0.25)
runes_cyan = B.flat("bridge_rune_cyan", (0.14, 0.56, 0.84), rough=0.14, emit_color=(0.08, 0.48, 0.92), emit_strength=3.1)
runes_amber = B.flat("bridge_rune_amber", (0.92, 0.48, 0.16), rough=0.18, emit_color=(1.0, 0.36, 0.07), emit_strength=2.9)
niche_dark = B.flat("bridge_niche_dark", (0.008, 0.024, 0.045), rough=0.22, metal=0.30)
niche_glow = B.flat("bridge_niche_glow", (0.022, 0.11, 0.22), rough=0.12, emit_color=(0.02, 0.15, 0.38), emit_strength=0.75)
heart_ice = B.flat("bridge_heart_crystal", (0.10, 0.50, 0.76), rough=0.12, emit_color=(0.06, 0.42, 0.72), emit_strength=1.5, coat=0.7)
lantern_glass = B.flat("bridge_lantern_amber", (0.62, 0.27, 0.075), rough=0.14, emit_color=(1.0, 0.30, 0.04), emit_strength=1.1)
silver = B.flat("bridge_silver_thread", (0.56, 0.74, 0.80), rough=0.34, metal=0.58)

ASH = [ashlar, ashlar, ashlar, borealis, core_ice]
ASH_COOL = [ashlar, ashlar, borealis, borealis, core_ice]
ICE_MATS = [borealis, borealis, ashlar, borealis]

# Plan constants -------------------------------------------------------------
SPAN = 8.0
DECK_W = 3.12
RAIL_Y = 1.40
ARCH_HALF = 3.20
ARCH_SPRING = 0.80
ARCH_RISE = 3.58
ARCH_APEX = ARCH_SPRING + ARCH_RISE
RING_OUT = 0.42
CORE_T = 0.46
_ac, _ar, _aa = C.pointed_arch(ARCH_HALF, ARCH_RISE)


def z_deck(x):
    """Walkable top surface of the bridge deck (continuous for |x| <= 8)."""
    xx = max(-SPAN, min(SPAN, abs(x)))
    return 0.42 + 4.80 * (math.cos(PI * xx / 16.0) ** 1.55)


def slope_at(x):
    h = 0.01
    return (z_deck(x + h) - z_deck(x - h)) / (2.0 * h)


def z_arch(x, add=0.0):
    """Height of a pointed arch offset `add` above the intrados at |x|."""
    xx = abs(x)
    rr = _ar + add
    val = rr * rr - (xx - _ac) ** 2
    if val <= 0.0 or xx > _ac + rr:
        return 0.0
    return ARCH_SPRING + math.sqrt(val)


def deck_normal(x):
    s = slope_at(x)
    return Vector((-s, 0.0, 1.0)).normalized()


def deck_tangent(x):
    s = slope_at(x)
    return Vector((1.0, 0.0, s)).normalized()


def on_deck(x, y, lift=0.0):
    return Vector((x, y, z_deck(x))) + deck_normal(x) * lift


# ===========================================================================
# 01  HEAVY FACETED FOOTINGS, ABUTMENT CORES AND JAMBS
# ===========================================================================
B.set_collection("01_Abutments")
for s in (-1, 1):
    # stepped plinth, deliberately wider than the bridge deck
    B.box(f"footing_lower_{s}", (s * 5.58, 0.0, 0.13), (4.86, 4.18, 0.26), core_ice, bevel=0.07, segments=2)
    B.box(f"footing_upper_{s}", (s * 5.25, 0.0, 0.36), (4.00, 3.90, 0.22), ashlar, bevel=0.065, segments=2)
    B.box(f"footing_shoulder_{s}", (s * 3.36, 0.0, 0.32), (0.82, 3.62, 0.42), ashlar, bevel=0.065, segments=2)
    B.box(f"footing_toe_in_{s}", (s * 3.84, 0.0, 0.18), (0.72, 4.55, 0.36), borealis, bevel=0.075, segments=2)
    B.box(f"footing_toe_out_{s}", (s * 7.34, 0.0, 0.13), (0.72, 4.28, 0.26), ashlar, bevel=0.06, segments=2)
    # cutwater prow blocks on the front and back of each footing
    for sy in (-1, 1):
        cut_pts = [(-0.78, -0.44), (0.78, -0.44), (0.52, 0.14), (0.0, 0.58), (-0.52, 0.14)]
        if sy < 0:
            cut_pts = [(a, -b) for a, b in cut_pts]
        B.extrude_poly(f"cutwater_{s}_{sy}", cut_pts, 0.46,
                       ashlar if (s + sy) % 3 else borealis, origin=(s * 5.60, sy * 2.02, 0.36),
                       U=(1, 0, 0), V=(0, 1, 0), N=(0, 0, 1), bevel=0.055, segments=2)
        C.snow_drift(f"cutwater_snow_{s}_{sy}", (s * 5.60, sy * 2.13, 0.65), (0.48, 0.25, 0.20),
                     3100 + int(s * 3 + sy * 5), snow, amount=0.22, subdiv=2, cut=0.42)
    # low stepped prow blocks flanking the open arch springing
    for sy in (-1, 1):
        B.box(f"spring_pier_shoulder_{s}_{sy}", (s * 3.36, sy * 1.68, 0.52), (0.98, 0.58, 0.54), ashlar, bevel=0.06, segments=2)
        B.box(f"spring_pier_shoulder_top_{s}_{sy}", (s * 3.36, sy * 1.68, 0.83), (1.08, 0.68, 0.16), borealis, bevel=0.04, segments=2)
        C.snow_drift(f"spring_pier_snow_{s}_{sy}", (s * 3.36, sy * 1.70, 0.94), (0.48, 0.29, 0.17),
                     3140 + int(s * 3 + sy * 5), snow, amount=0.2, subdiv=1, cut=0.36)
    # solid abutment core under the sloping deck (10 stepped strips)
    for i in range(10):
        xa = ARCH_HALF + i * 0.44
        xb = min(7.55, xa + 0.46)
        if xb - xa < 0.12:
            continue
        xc = s * (xa + xb) * 0.5
        top = z_deck(xc) - 0.16
        bot = 0.46
        if top - bot < 0.10:
            continue
        B.box(f"abutment_core_{s}_{i}", (xc, 0.0, (top + bot) * 0.5), (xb - xa + 0.04, 3.02, top - bot),
              core_ice, bevel=0.045, segments=1)
    # low end support beneath the deck landings
    B.box(f"end_pier_{s}", (s * 7.66, 0.0, 0.15), (0.72, 3.34, 0.30), ashlar, bevel=0.05, segments=2)


def abutment_intervals(s):
    """Local-X spans of the Y-facing abutment courses that stay below the deck."""
    def _max_abs_x(z):
        lo, hi = 0.0, 8.2
        for _ in range(24):
            mid = (lo + hi) * 0.5
            if z_deck(mid) - 0.19 >= z:
                lo = mid
            else:
                hi = mid
        return lo

    def _fn(zlo, zhi):
        xmax = _max_abs_x(zhi)
        loc_max = min(2.34, xmax - 5.57 - 0.02)
        if loc_max <= -2.34 + 0.06:
            return []
        return [(-2.34, loc_max)]

    return _fn


for s in (-1, 1):
    fn = abutment_intervals(s)
    for sy in (-1, 1):
        C.courses_y(f"abutment_face_{s}_{sy}", sy * 1.82, s * 5.57, 4.68, 0.46, 4.22, 9, 0.82, 0.36,
                    ASH if sy > 0 else ASH_COOL, sy, R, intervals=fn, bevel=0.045, segments=2)
    # vertical end / springing faces (low, plus the spring jamb below the arch)
    C.courses_x(f"abutment_outer_end_{s}", s * 8.02, 0.0, 3.18, 0.30, 0.72, 2, 0.85, 0.28, ASH, s, R,
                bevel=0.04, segments=2)
    C.courses_x(f"abutment_spring_face_{s}", s * 3.28, 0.0, 3.18, 0.04, 0.78, 2, 0.85, 0.28, ASH, -s, R,
                bevel=0.04, segments=2)
    # moulded impost where the pointed arch springs
    B.box(f"arch_impost_{s}", (s * 3.34, 0.0, 0.80), (0.92, 3.58, 0.22), ashlar, bevel=0.055, segments=2)
    B.box(f"arch_impost_rim_{s}", (s * 3.34, 0.0, 0.94), (1.00, 3.66, 0.10), borealis, bevel=0.035, segments=2)

# ===========================================================================
# 02  POINTED ARCH RING, HOOD MOULDINGS, SPANDREL WALLS AND RUNE KEYSTONES
# ===========================================================================
B.set_collection("02_Pointed_Arch")
# main barrel ring: individual through-depth voussoirs
C.arch_wedge_ring("arch_ring_main", (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0), ARCH_HALF, ARCH_SPRING, ARCH_RISE,
                  0.0, RING_OUT, 12, 3.16, [ashlar, borealis, ashlar, ashlar, borealis], bevel=0.045, segments=2, rng=R)
# separate projecting hood rings on the front and back faces
for sy in (-1, 1):
    C.arch_wedge_ring(f"arch_hood_{sy}", (0, sy * 1.54, 0), (1, 0, 0), (0, 0, 1), (0, sy, 0), ARCH_HALF, ARCH_SPRING, ARCH_RISE,
                      RING_OUT + 0.035, RING_OUT + 0.27, 10, 0.34, [borealis, ashlar, borealis, ashlar], bevel=0.04,
                      segments=2, rng=R)
    # rune-cut string blocks at both springers
    for s in (-1, 1):
        B.box(f"arch_spring_stone_{sy}_{s}", (s * 3.30, sy * 1.62, 1.01), (0.70, 0.22, 0.42), borealis, bevel=0.04, segments=2)
        C.rune_glyph_plane(f"arch_spring_rune_{sy}_{s}", (s * 3.30, sy * 1.745, 1.02), (1, 0, 0), (0, 0, 1), (0, sy, 0),
                           0.30, runes_cyan if s * sy > 0 else runes_amber, kind=4 + (s > 0), line=0.045, thick=0.04)

# solid spandrel courses filling between the arch extrados and the sloping deck
SP_X = [0.0, 0.34, 0.70, 1.07, 1.45, 1.84, 2.22, 2.58, 2.92, 3.22, 3.48, 3.70]
for s in (-1, 1):
    for k in range(len(SP_X) - 1):
        xa, xb = SP_X[k], SP_X[k + 1]
        xc, xe = s * (xa + xb) * 0.5, s * xb
        z_low = (z_arch(xe, RING_OUT) or ARCH_SPRING) - 0.05
        z_core_top = z_deck(xc) - 0.14
        # deck core bottom
        z_high = z_core_top - CORE_T + 0.06
        if z_high - z_low < 0.12:
            continue
        # one or two visible ashlar blocks per vertical strip
        pieces = 2 if (z_high - z_low) > 1.0 else 1
        heights = [0.62, 0.38] if pieces == 2 else [1.0]
        acc = z_low
        for j, frac in enumerate(heights):
            zt = z_high if j == pieces - 1 else acc + (z_high - z_low) * frac
            B.box(f"spandrel_block_{s}_{k}_{j}", (xc, R.uniform(-0.018, 0.018), (acc + zt) * 0.5),
                  (xb - xa - 0.014, 3.00, max(0.11, zt - acc - 0.024)),
                  ASH[(k * 3 + j * 2 + R.randrange(5)) % len(ASH)], bevel=0.04 if j == 0 else 0.0, segments=1,
                  rot=(R.uniform(-0.004, 0.004), R.uniform(-0.012, 0.012), R.uniform(-0.005, 0.005)))
            acc = zt

def runes_glow_choice(k, sy):
    return runes_cyan if (k + (sy > 0)) % 2 == 0 else runes_amber


# sloping fascia and a moulded string course under the deck edge
NSEG_FAS = 20
for sy in (-1, 1):
    for i in range(NSEG_FAS):
        xa = -8.0 + i * 16.0 / NSEG_FAS
        xb = xa + 16.0 / NSEG_FAS
        xc = (xa + xb) * 0.5
        ang = math.atan(slope_at(xc))
        seg_len = (xb - xa) / math.cos(ang) + 0.045
        # deep fascia board
        B.box(f"deck_fascia_{sy}_{i}", (xc, sy * 1.565, z_deck(xc) - 0.21), (seg_len, 0.13, 0.40),
              ashlar if i % 3 else borealis, rot=(0, -ang, 0), bevel=0.04, segments=1)
        # lower moulded string course
        n = deck_normal(xc)
        p = Vector((xc, sy * 1.635, z_deck(xc) - 0.62))
        B.beam(f"deck_string_{sy}_{i}", tuple(deck_tangent(xc) * (xa - xc) + p), tuple(deck_tangent(xc) * (xb - xc) + p),
               0.24, 0.22, borealis if i % 2 else ashlar, up=(0, 1, 0), bevel=0.04, segments=1)
    # rune frieze running along the front fascia, interrupted at the keystone
    for k, xx in enumerate((-5.85, -5.05, -4.25, -3.45, -2.65, -1.85, -1.05, 1.05, 1.85, 2.65, 3.45, 4.25, 5.05, 5.85)):
        n = deck_normal(xx)
        if abs(xx) < 1.0:
            continue
        tang = deck_tangent(xx)
        pp = Vector((xx, sy * 1.64, 0.0))
        base_z = z_deck(xx) - 0.21
        pp.z = base_z
        C.rune_glyph_plane(f"fascia_rune_{sy}_{k}", tuple(pp), tuple(tang), tuple(n), (0, sy, 0), 0.25,
                           runes_glow_choice(k, sy), kind=k + (0 if sy > 0 else 3), line=0.04, thick=0.045, out=0.0)
# rune keystones and snow caps on front and back
KEY_Z = ARCH_APEX + 0.30
for sy in (-1, 1):
    B.extrude_poly(f"keystone_shield_{sy}", [(-0.37, -0.34), (0.37, -0.34), (0.49, -0.02), (0.38, 0.29), (0.0, 0.48),
                                            (-0.38, 0.29), (-0.49, -0.02)], 0.26, borealis, origin=(0.0, sy * 1.86, KEY_Z),
                   U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.045, segments=2)
    B.ring_torus(f"keystone_ring_{sy}", (0.0, sy * 2.01, KEY_Z + 0.02), 0.215, 0.042, bronze, segments=20, sides=7, axis="Y")
    C.rune_glyph_plane(f"keystone_rune_{sy}", (0.0, sy * 2.035, KEY_Z + 0.02), (1, 0, 0), (0, 0, 1), (0, sy, 0), 0.31,
                       runes_cyan if sy > 0 else runes_amber, kind=4, line=0.05, thick=0.05)
    B.crystal(f"keystone_gem_{sy}", (0.0, sy * 2.04, KEY_Z + 0.02), (0, sy, 0), 0.17, 0.095, 6, heart_ice,
              seed=3300 + sy, twist=0.25, rough=0.15)
    C.snow_drift(f"keystone_snow_{sy}", (-0.22, sy * 1.93, KEY_Z + 0.46), (0.34, 0.22, 0.14), 3310 + sy, snow,
                 amount=0.2, subdiv=1, cut=0.36)

# ===========================================================================
# 03  BLIND ARCADE SPANDRELS, FACETED BUTTRESS RIBS AND ABUTMENT SNOW
# ===========================================================================
B.set_collection("03_Spandrel_Arcade")


def blind_niche(label, cx, yface, sy, half, zbase, zspring, rise, mat_ring, n_wedge=5, cols=True):
    """Recessed pointed blind arch on a Y-facing abutment wall."""
    # dark / faintly glowing glazed backing
    cc, rr, a1 = C.pointed_arch(half, rise)
    pts = [(-half, 0.0), (half, 0.0)]
    for k in range(0, 9):
        a = a1 * k / 8.0
        pts.append((cc + rr * math.cos(a), zspring - zbase + rr * math.sin(a)))
    for k in range(7, -1, -1):
        a = a1 * k / 8.0
        pts.append((-(cc + rr * math.cos(a)), zspring - zbase + rr * math.sin(a)))
    B.extrude_poly(f"{label}_glass", pts, 0.06, niche_dark if (n_wedge % 2 == 0) else niche_glow,
                   origin=(cx, yface + sy * 0.015, zbase), U=(1, 0, 0), V=(0, 0, 1), N=(0, 1, 0), bevel=0.018, segments=1)
    C.arch_wedge_ring(f"{label}_ring", (cx, yface + sy * 0.12, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0), half, zspring, rise,
                      0.0, 0.19, n_wedge, 0.27, [mat_ring, borealis, ashlar], bevel=0.035, segments=2, rng=R)
    # sill block and moulded foot
    B.box(f"{label}_sill", (cx, yface + sy * 0.12, zbase - 0.08), (half * 2 + 0.48, 0.34, 0.17), mat_ring, bevel=0.04, segments=2)
    # thin bronze glazing bar / mullion and tiny crest gem
    B.beam(f"{label}_bar", (cx, yface + sy * 0.10, zbase + 0.05), (cx, yface + sy * 0.10, zspring + rise * 0.62),
           0.045, 0.055, bronze, up=(0, sy, 0), bevel=0.011)
    B.crystal(f"{label}_gem", (cx, yface + sy * 0.15, zspring + rise * 0.88), (0, sy, 0.0), 0.24, 0.10, 6,
              heart_ice if n_wedge % 2 else runes_cyan, seed=int(abs(cx * 100 + yface * 17)) + 3400, twist=0.3, rough=0.16)
    if cols:
        for s in (-1, 1):
            px, py = cx + s * (half + 0.095), yface + sy * 0.16
            B.lathe(f"{label}_jamb_col_{s}", [(0.115, 0.0), (0.14, 0.06), (0.095, 0.14), (0.085, zspring - zbase - 0.26),
                                             (0.12, zspring - zbase - 0.12), (0.14, zspring - zbase - 0.05),
                                             (0.13, zspring - zbase), (0.0, zspring - zbase + 0.02)], 8,
                    ashlar, center=(px, py, zbase - 0.015), smooth=False)


for s in (-1, 1):
    for sy in (-1, 1):
        yf = sy * 1.86
        # two blind arches per abutment face: a tall inner bay and a low outer bay
        blind_niche(f"blind_arch_inner_{s}_{sy}", s * 4.35, yf, sy, 0.60, 0.98, 1.64, 0.96, ashlar, n_wedge=5, cols=True)
        blind_niche(f"blind_arch_outer_{s}_{sy}", s * 6.52, yf, sy, 0.38, 0.80, 1.16, 0.66, borealis, n_wedge=4, cols=False)
        # three faceted buttress ribs per face
        for pi, px in enumerate((3.48, 5.48, 7.60)):
            pxs = s * px
            top = z_deck(px) - 0.24
            bot = 0.30 if pi == 2 else 0.46
            if top - bot < 0.25:
                top = bot + 0.35
            nst = 3
            hh = (top - bot) / nst
            for j in range(nst):
                ww = 0.54 - 0.025 * j
                dd = 0.56 - 0.035 * j
                zc = bot + (j + 0.5) * hh
                B.box(f"abutment_rib_{s}_{sy}_{pi}_{j}", (pxs, sy * (1.88 + 0.04 * j), zc),
                      (ww, dd, hh - 0.035), [ashlar, borealis, ashlar][(pi + j + (sy > 0)) % 3], bevel=0.055, segments=2,
                      rot=(0, R.uniform(-0.012, 0.012), 0))
            if pi in (0, 1):
                C.rune_glyph_plane(f"rib_rune_{s}_{sy}_{pi}", (pxs, sy * (2.14 + 0.02), bot + (top - bot) * 0.60),
                                   (1, 0, 0), (0, 0, 1), (0, sy, 0), 0.31,
                                   runes_cyan if (pi + (sy > 0)) % 2 == 0 else runes_amber, kind=pi + (0 if sy > 0 else 2),
                                   line=0.048, thick=0.045)
            C.snow_drift(f"rib_snow_{s}_{sy}_{pi}", (pxs, sy * 1.99, top + 0.08), (0.35, 0.30, 0.16),
                         3500 + int((px * 11 + sy * 7 + s * 5) % 997), snow, amount=0.22, subdiv=1, cut=0.36)

# snow shelf lying along the sloping deck shoulders outside the rail plinth
for s in (-1, 1):
    for sy in (-1, 1):
        for k, px in enumerate((3.95, 4.48, 5.02, 6.10, 6.66, 7.15)):
            C.snow_drift(f"abutment_top_snow_{s}_{sy}_{k}", (s * px, sy * 1.66, z_deck(px) + 0.035),
                         (0.34, 0.20, 0.14), 3600 + int((px * 19 + sy * 5 + s * 3) % 997), snow,
                         amount=0.22, subdiv=1, cut=0.45)

# snow heaps and crystal clusters grounding the feet
for s in (-1, 1):
    for sy in (-1, 1):
        C.snow_drift(f"foot_snow_{s}_{sy}", (s * 5.30, sy * 2.02, 0.32), (1.00, 0.32, 0.38),
                     3700 + int(s * 5 + sy * 9), snow, amount=0.24, subdiv=2, cut=0.62)
        C.snow_drift(f"foot_snow_small_{s}_{sy}", (s * 3.68, sy * 1.96, 0.24), (0.55, 0.25, 0.27),
                     3720 + int(s * 5 + sy * 9), snow, amount=0.22, subdiv=1, cut=0.62)
        C.crystal_cluster(f"foot_crystal_{s}_{sy}", (s * 7.12, sy * 2.00, 0.06), 3, 3740 + int(s * 7 + sy * 5),
                          [borealis, ashlar], size=(0.45, 1.15), radius=(0.10, 0.20), glow_mat=heart_ice, snow_mat=snow)

# ===========================================================================
# 04  CRYSTAL FLAGSTONE DECK, DECK CORE AND RUNE INLAYS
# ===========================================================================
B.set_collection("04_Deck_Flagstones")
N_DECK = 22
DX = 16.0 / N_DECK
for i in range(N_DECK):
    xc = -8.0 + (i + 0.5) * DX
    ang = math.atan(slope_at(xc))
    n = deck_normal(xc)
    # sloping structural deck core (visible between flags / at the ends)
    top = z_deck(xc) - 0.15
    bot = max(0.025, top - CORE_T)
    B.box(f"deck_core_{i}", (xc, 0.0, (top + bot) * 0.5), (DX / math.cos(ang) + 0.035, 3.14, top - bot),
          core_ice if i % 2 else borealis, rot=(0, -ang, 0), bevel=0.035, segments=1)
    # three individually cut crystal flagstones across the width, staggered joints
    if i % 2 == 0:
        y_edges = [-1.52, -0.56, 0.44, 1.52]
    else:
        y_edges = [-1.52, -0.76, 0.06, 0.78, 1.52]
    for j in range(len(y_edges) - 1):
        ya, yb = y_edges[j], y_edges[j + 1]
        wc = (ya + yb) * 0.5
        thick = 0.15 + R.uniform(-0.012, 0.016)
        pos = Vector((xc, wc, z_deck(xc))) - n * (thick * 0.5) + n * R.uniform(0.0, 0.012)
        mat = [borealis, borealis, ashlar, borealis, heart_ice if False else borealis][(i * 3 + j + R.randrange(3)) % 4]
        B.box(f"flagstone_{i}_{j}", tuple(pos), (DX / math.cos(ang) * 0.955, (yb - ya) * 0.94, thick), mat,
              rot=(R.uniform(-0.012, 0.012), -ang + R.uniform(-0.014, 0.014), R.uniform(-0.011, 0.011)),
              bevel=0.04, segments=1)
    # gold/cyan rune inlays let into the middle slab at intervals
    if i % 4 == 2:
        matr = runes_cyan if i % 8 == 2 else runes_amber
        C.rune_glyph_plane(f"deck_rune_{i}", tuple(on_deck(xc, 0.0, 0.012)), tuple(deck_tangent(xc)), (0, 1, 0),
                           tuple(deck_normal(xc)), 0.26, matr, kind=i // 2 + 1, line=0.04, thick=0.028, out=0.0, bevel=0.006)

# ===========================================================================
# 05  TURNED BALUSTRADES, HANDRAILS, SNOW CAPS AND CARVED FINIAL POSTS
# ===========================================================================
B.set_collection("05_Balustrades")
POST_X = [-7.42, -5.15, -2.62, 0.0, 2.62, 5.15, 7.42]
BAL_PROFILE = [(0.070, 0.0), (0.100, 0.050), (0.055, 0.135), (0.088, 0.285), (0.064, 0.445),
               (0.098, 0.605), (0.078, 0.685), (0.048, 0.75)]

for sy in (-1, 1):
    # sloping plinth rail
    for i in range(23):
        xa = -7.58 + i * 15.16 / 23.0
        xb = xa + 15.16 / 23.0
        xc = (xa + xb) * 0.5
        ang = math.atan(slope_at(xc))
        B.box(f"rail_plinth_{sy}_{i}", (xc, sy * RAIL_Y, z_deck(xc) + 0.135), ((xb - xa) / math.cos(ang) + 0.03, 0.35, 0.27),
              [ashlar, borealis, ashlar][i % 3], rot=(0, -ang, 0), bevel=0.045, segments=1)
        if i % 3 == 1:
            C.rune_glyph_plane(f"rail_plinth_rune_{sy}_{i}", (xc, sy * (RAIL_Y + 0.18), z_deck(xc) + 0.145),
                               tuple(deck_tangent(xc)), tuple(deck_normal(xc)), (0, sy, 0), 0.22,
                               runes_cyan if i % 2 else runes_amber, kind=i // 3 + (sy > 0) * 2,
                               line=0.036, thick=0.034, out=0.0, bevel=0.006)
    # turned balusters between carved posts
    for pi in range(len(POST_X) - 1):
        xa, xb = POST_X[pi] + 0.28, POST_X[pi + 1] - 0.28
        n = max(1, int(round((xb - xa) / 0.335)))
        for bi in range(n):
            xx = xa + (bi + 0.5) * (xb - xa) / n
            B.lathe(f"baluster_{sy}_{pi}_{bi}", BAL_PROFILE, 7, borealis if (bi + pi + (sy > 0)) % 2 else ashlar,
                    center=(xx, sy * RAIL_Y, z_deck(xx) + 0.255), smooth=False,
                    radial_fn=lambda a, j, z: 1.0 + 0.04 * math.sin(a * 3 + j * 1.15))
    # upstand handrail in ashlar/ice segments
    for i in range(23):
        xa = -7.58 + i * 15.16 / 23.0
        xb = xa + 15.16 / 23.0
        xc = (xa + xb) * 0.5
        ang = math.atan(slope_at(xc))
        B.box(f"handrail_{sy}_{i}", (xc, sy * RAIL_Y, z_deck(xc) + 1.10), ((xb - xa) / math.cos(ang) + 0.035, 0.38, 0.22),
              [borealis, ashlar, borealis, ashlar][i % 4], rot=(0, -ang, 0), bevel=0.05, segments=2)
        if i % 2 == 0:
            # snow lying along the handrail in soft broken strips
            nn = deck_normal(xc)
            pcen = Vector((xc, sy * RAIL_Y - sy * 0.015, z_deck(xc) + 1.225)) + nn * 0.02
            B.box(f"handrail_snow_{sy}_{i}", tuple(pcen), ((xb - xa) / math.cos(ang) * 0.97, 0.245, 0.105), snow,
                  rot=(R.uniform(-0.018, 0.018), -ang + R.uniform(-0.012, 0.012), R.uniform(-0.014, 0.014)),
                  bevel=0.06, segments=2)
        if i % 3 == 0:
            C.snow_drift(f"handrail_snow_lobe_{sy}_{i}", (xc, sy * (RAIL_Y - 0.03), z_deck(xc) + 1.30),
                         (0.33, 0.17, 0.085), 4000 + int((xc * 83 + sy * 11 + i * 3) % 997), snow,
                         amount=0.22, subdiv=1, cut=0.4)


def carved_post(label, xx, sy, center=False, seed=0):
    z0 = z_deck(xx) + 0.10
    if center:
        # tallest posts: stepped plinth, ringed column, bronze collar and spear crystal
        B.box(f"{label}_plinth0", (xx, sy * RAIL_Y, z0 + 0.13), (0.50, 0.50, 0.26), ashlar, bevel=0.045, segments=2)
        B.box(f"{label}_plinth1", (xx, sy * RAIL_Y, z0 + 0.34), (0.43, 0.43, 0.16), borealis, bevel=0.04, segments=2)
        B.lathe(f"{label}_shaft", [(0.18, 0.0), (0.23, 0.10), (0.18, 0.24), (0.21, 0.45), (0.16, 0.72), (0.20, 0.94),
                                  (0.18, 1.02), (0.27, 1.12), (0.28, 1.21), (0.19, 1.27), (0.0, 1.29)], 8, borealis,
                center=(xx, sy * RAIL_Y, z0 + 0.42), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + 0.055 * math.sin(a * 4 + j * 1.2))
        cap_z = z0 + 0.42 + 1.29
        B.box(f"{label}_cap", (xx, sy * RAIL_Y, cap_z + 0.055), (0.56, 0.56, 0.15), ashlar, bevel=0.04, segments=2)
        B.ring_torus(f"{label}_collar", (xx, sy * RAIL_Y, cap_z + 0.17), 0.205, 0.052, bronze, segments=18, sides=7, axis="Z")
        B.crystal(f"{label}_spire", (xx, sy * RAIL_Y, cap_z + 0.19), (0.035, sy * 0.02, 1), 1.30, 0.175, 6, borealis,
                  seed=seed, twist=0.3, rough=0.17, bend=(0.06, 0.03, 0))
        for q in (-1, 1):
            B.crystal(f"{label}_spire_side_{q}", (xx + q * 0.16, sy * RAIL_Y, cap_z + 0.19), (q * 0.28, 0.03, 0.96), 0.66, 0.10, 5,
                      ashlar, seed=seed + q + 3, twist=0.3, rough=0.2)
        C.snow_drift(f"{label}_snow", (xx, sy * RAIL_Y, cap_z + 0.18), (0.33, 0.29, 0.13), seed + 9, snow,
                     amount=0.18, subdiv=1, cut=0.32)
        for face, nvec, uvec in ((1, (0, sy, 0), (1, 0, 0)), (-1, (0, -sy, 0), (-1, 0, 0)),
                                 (2, (1, 0, 0), (0, -1, 0)), (3, (-1, 0, 0), (0, 1, 0))):
            C.rune_glyph_plane(f"{label}_rune_{face}", (xx + nvec[0] * 0.22, sy * RAIL_Y + nvec[1] * 0.22, z0 + 0.68),
                               uvec, (0, 0, 1), nvec, 0.26, runes_cyan if face % 2 == 0 else runes_amber,
                               kind=face + 2, line=0.038, thick=0.04, out=0.0)
    else:
        B.box(f"{label}_plinth", (xx, sy * RAIL_Y, z0 + 0.10), (0.43, 0.43, 0.22), ashlar, bevel=0.045, segments=2)
        B.lathe(f"{label}_shaft", [(0.15, 0.0), (0.20, 0.09), (0.14, 0.21), (0.18, 0.43), (0.135, 0.65), (0.18, 0.83),
                                  (0.16, 0.90), (0.245, 1.00), (0.25, 1.08), (0.18, 1.16), (0.0, 1.18)], 8,
                borealis if (int(abs(xx * 10)) + (sy > 0)) % 2 else ashlar, center=(xx, sy * RAIL_Y, z0 + 0.20),
                smooth=False, radial_fn=lambda a, j, z: 1.0 + 0.055 * math.sin(a * 4 + j * 1.25))
        cap_z = z0 + 0.20 + 1.18
        B.box(f"{label}_cap", (xx, sy * RAIL_Y, cap_z + 0.05), (0.51, 0.51, 0.13), ashlar, bevel=0.04, segments=2)
        B.crystal(f"{label}_finial", (xx, sy * RAIL_Y, cap_z + 0.12), (0.03, 0.025, 1), 0.72, 0.145, 6,
                  borealis if sy > 0 else ashlar, seed=seed, twist=0.3, rough=0.18)
        C.snow_drift(f"{label}_snow", (xx, sy * RAIL_Y, cap_z + 0.12), (0.30, 0.27, 0.115), seed + 5, snow,
                     amount=0.18, subdiv=1, cut=0.3)
        for face, nvec, uvec in ((1, (0, sy, 0), (1, 0, 0)), (2, (sy, 0, 0), (0, -sy, 0))):
            C.rune_glyph_plane(f"{label}_rune_{face}", (xx + nvec[0] * 0.218, sy * RAIL_Y + nvec[1] * 0.218, z0 + 0.32),
                               uvec, (0, 0, 1), nvec, 0.20, runes_cyan if face == 1 else runes_amber, kind=face + seed % 4,
                               line=0.034, thick=0.036, out=0.0)


for sy in (-1, 1):
    for pi, xx in enumerate(POST_X):
        carved_post(f"rail_post_{sy}_{pi}", xx, sy, center=(pi == 3), seed=4200 + pi * 7 + (sy > 0) * 3)

# ===========================================================================
# 06  CRYSTAL LANTERNS ON THE FOUR END POSTS
# ===========================================================================
B.set_collection("06_End_Lanterns")
for s in (-1, 1):
    for sy in (-1, 1):
        px, py = s * 7.52, sy * RAIL_Y
        z0 = z_deck(px) + 0.12
        # massive carved lantern pedestal
        B.box(f"lantern_ped_plinth_{s}_{sy}", (px, py, z0 + 0.24), (0.66, 0.66, 0.48), ashlar, bevel=0.055, segments=2)
        B.box(f"lantern_ped_step_{s}_{sy}", (px, py, z0 + 0.55), (0.56, 0.56, 0.15), borealis, bevel=0.04, segments=2)
        B.lathe(f"lantern_ped_shaft_{s}_{sy}", [(0.22, 0.0), (0.27, 0.10), (0.21, 0.25), (0.25, 0.47), (0.19, 0.72),
                                               (0.24, 0.96), (0.22, 1.05), (0.32, 1.17), (0.33, 1.27), (0.24, 1.35), (0.0, 1.37)],
                8, ashlar, center=(px, py, z0 + 0.62), smooth=False,
                radial_fn=lambda a, j, z: 1.0 + 0.055 * math.sin(a * 5 + j * 1.3))
        cap_z = z0 + 0.62 + 1.37
        B.box(f"lantern_ped_cap_{s}_{sy}", (px, py, cap_z + 0.075), (0.70, 0.70, 0.16), borealis, bevel=0.045, segments=2)
        B.ring_torus(f"lantern_ped_collar_{s}_{sy}", (px, py, cap_z + 0.20), 0.32, 0.065, bronze, segments=20, sides=7, axis="Z")
        for face, nvec, uvec in ((1, (0, sy, 0), (1, 0, 0)), (2, (sy, 0, 0), (0, -sy, 0))):
            C.rune_glyph_plane(f"lantern_ped_rune_{s}_{sy}_{face}", (px + nvec[0] * 0.34, py + nvec[1] * 0.34, z0 + 0.24),
                               uvec, (0, 0, 1), nvec, 0.28, runes_cyan if (s * sy * face) > 0 else runes_amber,
                               kind=face + (s > 0) * 2 + (sy > 0), line=0.04, thick=0.042, out=0.0)
        # six-sided amber crystal lantern with bronze cage, onion cap and snow
        C.lantern_hex(f"bridge_lantern_{s}_{sy}", (px, py, cap_z + 0.28), 1.0, bronze, lantern_glass, borealis, snow,
                      borealis, seed=4400 + int(s * 3 + sy * 5), snow=True)
        # icicle drops around the bronze tray
        for k in range(6):
            a = TAU * k / 6 + 0.26
            C.icicle(f"lantern_ped_icicle_{s}_{sy}_{k}", (px + math.cos(a) * 0.31, py + math.sin(a) * 0.31, cap_z + 0.33),
                     R.uniform(0.22, 0.48), R.uniform(0.04, 0.065), (math.cos(a) * 0.03, math.sin(a) * 0.03),
                     borealis if k % 2 else ashlar, 5, 4450 + k + int(s * 2 + sy * 3))

# ===========================================================================
# 07  HANGING ICICLES ON ARCH SOFFIT, SPANDREL EAVES AND DECK STRING COURSE
# ===========================================================================
B.set_collection("07_Icicles")
# soffit icicles under the pointed arch, both edges and centre
for k, xx in enumerate((-2.75, -2.28, -1.78, -1.24, -0.68, 0.0, 0.66, 1.22, 1.76, 2.26, 2.74)):
    for yy in (-1.05, 1.05):
        if (k + (yy > 0)) % 4 == 3 and abs(xx) > 0.5:
            continue
        top_z = z_arch(xx, 0.01)
        C.icicle(f"soffit_icicle_{k}_{yy:.0f}", (xx + R.uniform(-0.05, 0.05), yy + R.uniform(-0.07, 0.07), top_z),
                 R.uniform(0.28, 0.72) * (1.25 if abs(xx) < 1.0 else 1.0), R.uniform(0.05, 0.095),
                 (R.uniform(-0.04, 0.04), R.uniform(-0.03, 0.03)), borealis if k % 3 else ashlar, 5, 4500 + k * 3 + (yy > 0))
# icicles along the arch hood extrados front and back (outside the deck fascia)
for sy in (-1, 1):
    for k in range(9):
        xx = -2.45 + k * 4.90 / 8.0
        if abs(xx) < 0.7 and k % 2 == 0:
            continue
        top_z = z_arch(xx, RING_OUT + 0.10) - 0.04
        C.icicle(f"hood_icicle_{sy}_{k}", (xx, sy * 1.79, top_z), R.uniform(0.24, 0.58), R.uniform(0.04, 0.075),
                 (R.uniform(-0.03, 0.03), sy * R.uniform(0.02, 0.05)), ashlar if k % 2 else borealis, 5, 4560 + sy * 20 + k)
# small icicle groups under the outer ends of the deck fascia, clear of the rail
for sy in (-1, 1):
    for s in (-1, 1):
        for k, fx in enumerate((0.45, 0.68, 0.90)):
            xx = s * (3.55 + 4.15 * fx)
            C.icicle(f"fascia_icicle_{sy}_{s}_{k}", (xx, sy * 1.63, z_deck(xx) - 0.75),
                     R.uniform(0.24, 0.56), R.uniform(0.045, 0.075), (R.uniform(-0.02, 0.02), sy * R.uniform(0.02, 0.06)),
                     borealis if k % 2 else ashlar, 5, 4620 + k + int(fx * 100 + sy * 3 + s * 5))

# ===========================================================================
# 08  EXTRA SNOW ACCUMULATION ON CORNERS / ARCH AND DECK RUNE DETAIL
# ===========================================================================
B.set_collection("08_Snow_and_Finishing")
# windblown snow along the arch hood shoulders
for sy in (-1, 1):
    for s in (-1, 1):
        for k, (xx, zz) in enumerate(((2.35, 3.63), (1.78, 4.23), (1.15, 4.63))):
            C.snow_drift(f"arch_shoulder_snow_{sy}_{s}_{k}", (s * xx, sy * 1.78, zz + 0.08),
                         (0.38, 0.23, 0.15), 4700 + k + int(sy * 5 + s * 3), snow, amount=0.22, subdiv=1, cut=0.42)
# snow heaps at the base of the outer abutment ribs
for s in (-1, 1):
    for sy in (-1, 1):
        C.snow_drift(f"end_snow_{s}_{sy}", (s * 7.80, sy * 1.82, 0.43), (0.34, 0.30, 0.27),
                     4750 + int(s * 3 + sy * 5), snow, amount=0.24, subdiv=2, cut=0.58)
# low ice outcrops sitting outside the buttresses so the span feels hewn from a glacier
for k, (xx, yy, rr, hh, mat) in enumerate([(-7.35, -2.16, 0.50, 0.56, borealis), (5.10, 2.20, 0.52, 0.54, ashlar),
                                           (3.82, -2.18, 0.44, 0.46, borealis), (-5.22, 2.20, 0.44, 0.48, borealis)]):
    B.ico_blob(f"ground_ice_chunk_{k}", (xx, yy, hh * 0.42), (rr, rr * 0.86, hh), 4800 + k, mat, subdiv=2, amount=0.24,
               smooth=False, flat_bottom=-hh * 0.42)
    C.snow_drift(f"ground_ice_chunk_snow_{k}", (xx + 0.04, yy + 0.02, hh * 0.86), (rr * 0.66, rr * 0.50, 0.19),
                 4820 + k, snow, amount=0.22, subdiv=1, cut=0.42)

# Clamp all geometry to the ground plane (origin at ground centre, z >= 0).
for _o in bpy.data.objects:
    if _o.type == "MESH":
        for _v in _o.data.vertices:
            if _v.co.z < 0.0:
                _v.co.z = 0.0

# ===========================================================================
# SAVE SOURCE, EXPORT GLB, RENDER REVIEW PLATES
# ===========================================================================
VIEWS = [
    {"name": "hero", "pos": (15.5, 20.2, 9.4), "target": (0.0, 0.0, 3.45), "lens": 42, "samples": 36},
    {"name": "arch_underside", "pos": (11.5, 16.0, 2.5), "target": (-0.2, 0.0, 3.05), "lens": 34, "samples": 34},
    {"name": "deck_flags", "pos": (15.3, 19.6, 11.6), "target": (0.0, 0.0, 3.90), "lens": 45, "samples": 34},
    {"name": "lantern_detail", "pos": (13.5, 9.0, 5.4), "target": (5.8, 0.8, 3.55), "lens": 40, "samples": 34},
]
RENDER_KW = dict(ground_color=(0.22, 0.31, 0.43), sun_color=(1.0, 0.86, 0.73), sun_energy=3.1,
                 sky=(0.22, 0.35, 0.55), exposure=0.18, ground_z=-0.04)

if os.environ.get("ICE_FAST_PREVIEW") == "1":
    VIEWS = [dict(VIEWS[0], samples=14)]
elif os.environ.get("ICE_ONLY_VIEW"):
    _only = os.environ["ICE_ONLY_VIEW"].split(",")
    VIEWS = [v for v in VIEWS if v["name"] in _only]

EXP = C.finish_asset(NAME, VIEWS, render_kwargs=RENDER_KW, resolution=(1024, 768), skip_render=SKIP_RENDER,
                     export_textures=True)
