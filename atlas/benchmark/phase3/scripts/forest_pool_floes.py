"""Phase 3 Ice repair: Phase3_IceFloeA / Phase3_IceFloeB — authored lake-ice floes.

Vertex-coloured, texture-free geometry (compact GLBs): irregular polygonal ice
sheets with zoned blue-white depth colour, stratified fractured rims, detached
edge shingles, upturned pressure-ridge slabs, frosted crack ribbons, clusters
of trapped air bubbles and wind-sculpted snow drifts.  Floe A is a lower, wider
broken sheet; floe B has a taller, more jagged pressure ridge.

Run: blender.exe -b -P forest_pool_floes.py -- [A|B|both] [render]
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


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


ICE = dict(
    abyss=srgb("#124b6d"), deep=srgb("#1b658d"), blue=srgb("#2b83a8"), teal=srgb("#45a0bf"),
    cyan=srgb("#76c1d7"), light=srgb("#a8dbe9"), pale=srgb("#d0eaf2"), frost=srgb("#e8f5f8"), white=srgb("#f6fbfc"),
)


class Floe:
    def __init__(self, tag):
        self.tag = tag
        self.Bspec = tag == "B"
        r = self.rng = random.Random(3611 if tag == "A" else 3697)
        if tag == "A":
            self.rx, self.ry, self.R = 2.78, 2.24, 1.0
            self.N, self.top0, self.rim = 52, 0.292, 0.232
            self.bottom = -0.055
            self.slab_count = 17
        else:
            self.rx, self.ry, self.R = 3.34, 2.72, 1.0
            self.N, self.top0, self.rim = 60, 0.365, 0.278
            self.bottom = -0.075
            self.slab_count = 29
        self.name = f"Phase3_IceFloe{tag}"
        r = self.rng
        self.harm = [(r.uniform(2, 4), r.uniform(0.035, 0.085), r.uniform(0, TAU)) for _ in range(4)]
        self.lobes = [(r.uniform(0, TAU), r.uniform(0.06, 0.13), r.uniform(0.12, 0.3)) for _ in range(2)]
        # angular fracture notches: straight-ish bites out of the outline
        self.notches = []
        for k in range(11 if tag == "A" else 13):
            self.notches.append((r.uniform(0, TAU), r.uniform(0.09, 0.28), r.uniform(0.06, 0.18)))
        self.ridge_phase = r.uniform(0, TAU)

    def outline(self, th):
        """Irregular lobed outline with angular fracture bites (returns scale)."""
        s = 1.0 + sum(amp * math.cos(f * th + ph) for f, amp, ph in self.harm)
        for c, depth, width in self.lobes:
            # half-cosine lobes create crisp vertex/fracture corners
            d = abs(((th - c + PI) % TAU) - PI)
            if d < width:
                s += depth * (0.5 + 0.5 * math.cos(PI * d / width))
        for c, depth, width in self.notches:
            d = abs(((th - c + PI) % TAU) - PI)
            if d < width:
                # V-shaped missing wedge
                s -= depth * max(0.0, 1.0 - d / width) * rng_profile(c)
        return s

    def xy(self, th, rho=1.0, extra=0.0):
        s = self.outline(th) + extra
        return (self.rx * math.cos(th) * self.R * s * rho, self.ry * math.sin(th) * self.R * s * rho)

    def top_height(self, x, y):
        q = math.sqrt((x / (self.rx * self.R)) ** 2 + (y / (self.ry * self.R)) ** 2)
        q = min(1.22, q)
        z = self.rim + (self.top0 - self.rim) * math.sqrt(max(0.0, 1 - min(1.0, q) ** 2)) * (1.0 if q <= 1 else 0.0)
        if q > 1:
            z = self.rim - (q - 1) * 0.15
        z += 0.016 * math.sin(x * 2.1 + self.ridge_phase) * math.cos(y * 1.55 - self.ridge_phase) + 0.011 * math.sin(x * 4.6 + y * 3.3 + self.ridge_phase)
        return z

    def build(self, render=True):
        name = self.name
        r = self.rng
        root = B.reset(name, seed=r.randint(1, 9999))
        F.BATCHES.clear()
        F.register_material("fp_floe_ice", F.vertex_material("fp_floe_ice", rough=0.21, double_sided=True, coat=0.35))
        F.register_material("fp_floe_snow", F.vertex_material("fp_floe_snow", rough=0.56, double_sided=True, coat=0.18))
        ice = F.batch("fp_floe_ice", "Layered_Ice_Sheet", smooth=True)
        ice_flat = F.batch("fp_floe_ice", "Pressure_Ridge_Slabs", smooth=False)
        crack = F.batch("fp_floe_ice", "Frozen_Crack_Ribbons", smooth=False)
        bubble = F.batch("fp_floe_ice", "Trapped_Bubble_Clusters", smooth=False)
        snow = F.batch("fp_floe_snow", "Wind_Snow_Drifts", smooth=True)
        I = ICE
        rx, ry, R, N = self.rx, self.ry, self.R, self.N
        # ------------------------------------------------- top ice dome ----
        B.set_collection("01_Ice_Sheet_Strata")
        rhos = [0.12, 0.25, 0.39, 0.53, 0.66, 0.78, 0.88, 0.95, 1.0]
        top_rings = []
        # centre vertex
        zc = self.top_height(0, 0) + 0.010
        ccol = lerp(I["teal"], I["blue"], 0.45)
        cidx = ice.v((0, 0, zc), ccol, (0.5, 0.5))
        top_rings.append([cidx])
        rim_pts = []
        for ri, rho in enumerate(rhos):
            ring = []
            for k in range(N):
                th = TAU * k / N
                # ragged rim at the outer ring: samples follow fracture outline
                x, y = self.xy(th, rho)
                if rho > 0.9:
                    # small chipped edge perturb on the final ring
                    jitter = 0.0
                    if rho >= 0.999:
                        jitter = r.uniform(-0.018, 0.018)
                    x *= 1.0 + jitter
                    y *= 1.0 + jitter
                z = self.top_height(x, y) + (0.010 if rho < 0.1 else 0.0)
                if rho < 0.4:
                    z += 0.010 * (1 - rho / 0.4)
                # zoned glassy blue interior grading to pale frost-rimed margins
                fluct = 0.5 + 0.5 * math.sin(x * 1.7 + th * 2.2 + self.ridge_phase) * math.sin(y * 2.3 - self.ridge_phase)
                t = clamp(0.13 + 0.30 * rho + 0.23 * fluct + 0.08 * math.sin(th * 5 + ri) + r.uniform(-0.05, 0.05))
                if t < 0.26:
                    col = lerp(I["deep"], I["blue"], t / 0.26)
                elif t < 0.5:
                    col = lerp(I["blue"], I["teal"], (t - 0.26) / 0.24)
                elif t < 0.72:
                    col = lerp(I["teal"], I["light"], (t - 0.5) / 0.22)
                else:
                    col = lerp(I["light"], I["frost"], (t - 0.72) / 0.28)
                if rho < 0.3 and fluct > 0.68:
                    col = lerp(col, I["cyan"], 0.25)
                if rho >= 0.999:
                    col = lerp(col, I["frost"], 0.40 + 0.30 * fluct)
                uv = (0.5 + 0.5 * x / (rx * R * 1.12), 0.5 + 0.5 * y / (ry * R * 1.12))
                ring.append(ice.v((x, y, z), vary(col, r, 0.055), uv))
            top_rings.append(ring)
            if rho >= 0.999:
                rim_pts = [(x, y, z) for x, y, z in [(ice.verts[i][0], ice.verts[i][1], ice.verts[i][2]) for i in ring]]
        # top faces (centre fan + rings)
        for ri in range(len(rhos)):
            r0, r1 = top_rings[ri], top_rings[ri + 1]
            for k in range(N):
                k2 = (k + 1) % N
                if len(r0) == 1:
                    ice.faces.append((r0[0], r1[k], r1[k2]))
                else:
                    ice.faces.append((r0[k], r1[k], r1[k2], r0[k2]))
        # -------------------------------------------------- side strata ----
        layers = [
            (0.000, 0.000, "frost"), (0.030, 0.011, "light"), (0.075, 0.016, "cyan"), (0.125, 0.010, "teal"),
            (0.185, 0.002, "cyan"), (0.255, -0.014, "blue"), (0.345, -0.026, "teal"), (0.46, -0.035, "deep"),
            (0.60, -0.028, "blue"), (0.76, -0.016, "deep"), (0.88, -0.007, "abyss"), (1.0, 0.0, "deep"),
        ]
        # layers store fraction of local rim->bottom depth; radius offset relative to rim
        side_rings = []
        rim_z = [p[2] for p in rim_pts]
        for li, (frac_z, off, cname) in enumerate(layers):
            ring = []
            for k in range(N):
                th = TAU * k / N
                x, y = self.xy(th, 1.0 + off * (0.95 if frac_z < 0.9 else 1.0))
                zrim = rim_z[k]
                # chipped rough bottom edge & strata undulation
                z = zrim - frac_z * (zrim - self.bottom)
                if 0.08 < frac_z < 0.95:
                    z += 0.010 * math.sin(th * 7 + li * 1.7 + self.ridge_phase) + r.uniform(-0.004, 0.004)
                if li == len(layers) - 1:
                    z = self.bottom + 0.018 * math.sin(th * 3 + self.ridge_phase) + 0.008 * math.sin(th * 9)
                if li == 0:
                    # rim lip: exact top ring positions, slight brightening
                    v = top_rings[-1][k]
                    ring.append(v)
                    continue
                base_col = I[cname]
                if cname == "frost":
                    base_col = I["frost"]
                if li <= 2:
                    col = lerp(base_col, I["white"], 0.22 if li == 1 else 0.05)
                else:
                    col = lerp(base_col, I["abyss" if cname not in ("abyss",) else "abyss"], 0.10 * frac_z)
                    # mineral striations / sediment bands
                    if (li + (k // 3)) % 4 == 0:
                        col = lerp(col, I["light"], 0.25)
                col = vary(col, r, 0.085)
                # frost rime darkening toward base
                if frac_z > 0.55:
                    col = lerp(col, I["abyss"], (frac_z - 0.55) * 0.45)
                ring.append(ice.v((x, y, z), col, (k / N * 3.0, frac_z)))
            side_rings.append(ring)
        for li in range(len(side_rings) - 1):
            r0, r1 = side_rings[li], side_rings[li + 1]
            for k in range(N):
                k2 = (k + 1) % N
                ice.faces.append((r0[k], r1[k], r1[k2], r0[k2]))
        # bottom fan (dark submerged ice)
        cb = ice.v((0, 0, self.bottom - 0.012), I["abyss"], (0.5, 0.5))
        bot = side_rings[-1]
        for k in range(N):
            k2 = (k + 1) % N
            ice.faces.append((cb, bot[k2], bot[k]))

        # -------------------------------------------- upturned ridge slabs --
        B.set_collection("02_Pressure_Ridges_Fractures")

        def add_slab(origin, yaw, width, length, thick, tilt, lean=1.0, tone=0.0, nst=7, col_snow=0.0, base_z=None):
            u = V((math.cos(yaw), math.sin(yaw), 0.0))
            p = V((-math.sin(yaw), math.cos(yaw), 0.0))
            up = V((0, 0, 1))
            ca, sa = math.cos(tilt), math.sin(tilt)
            av = p * ca - up * (lean * sa)
            bv = p * (lean * sa) + up * ca
            o = V(origin) if base_z is None else V((origin[0], origin[1], base_z))
            # irregular width profile, broken pointed ends
            fs = [0.12, 0.64, 0.96, 1.08, 0.94, 0.68, 0.18] if nst == 7 else [r.uniform(0.3, 1.0) for _ in range(nst)]
            rings = []
            for si in range(nst):
                s = (si / (nst - 1) - 0.5)
                f = fs[min(si, len(fs) - 1)] * r.uniform(0.90, 1.08)
                if si in (0, nst - 1):
                    s *= 0.93
                wf = width * f
                th = thick * (0.7 + 0.3 * f) * r.uniform(0.86, 1.12)
                # jagged ridge line: slab bends sideways & height varies along its length
                bendw = width * 0.10 * math.sin(si * 2.2 + tone * 12)
                rise = 0.06 * width * math.sin(si * 1.6 + tone * 7)
                sshift = s * length
                # cross-section (w,t) irregular hexagonal ice splinter
                prof = [(-wf * 0.50, 0.0), (wf * 0.47, 0.0), (wf * 0.50, th * 0.48), (wf * 0.32, th * 0.98), (-wf * 0.25, th * 1.12), (-wf * 0.49, th * 0.55)]
                ring = []
                for pi_, (w, t) in enumerate(prof):
                    # small vertex jitter, deterministic per slab station
                    jw = 1.0 + r.uniform(-0.06, 0.06) if pi_ in (1, 3, 4) else 1.0
                    pt = o + u * (sshift + (pi_ == 3 or pi_ == 4) * r.uniform(-0.04, 0.04) * length) + av * (w * jw + bendw) + bv * (t + rise)
                    # height fraction up the leaning slab drives colour
                    hfrac = clamp((w * jw) / max(0.001, wf) * 0.5 + 0.5 + t / max(0.001, th) * 0.38)
                    bright = clamp(0.18 + 0.64 * hfrac + tone + r.uniform(-0.08, 0.08))
                    if bright < 0.25:
                        col = lerp(I["deep"], I["blue"], bright / 0.25)
                    elif bright < 0.48:
                        col = lerp(I["blue"], I["teal"], (bright - 0.25) / 0.23)
                    elif bright < 0.72:
                        col = lerp(I["teal"], I["cyan"], (bright - 0.48) / 0.24)
                    elif bright < 0.9:
                        col = lerp(I["cyan"], I["light"], (bright - 0.72) / 0.18)
                    else:
                        col = lerp(I["light"], I["pale"], (bright - 0.9) / 0.10)
                    # internal milky bubbles / fracture veils on high faces
                    if (pi_ in (3, 4)) and r.random() < 0.38:
                        col = lerp(col, I["frost"], r.uniform(0.2, 0.62))
                    if pi_ in (0, 1):
                        col = lerp(col, I["deep"], 0.30)
                    # rime on the snow-dusted upper tip
                    if col_snow > 0 and pi_ in (3, 4) and hfrac > 0.64 and r.random() < col_snow:
                        col = lerp(col, I["white"] if r.random() < 0.7 else I["pale"], r.uniform(0.45, 0.9))
                    ring.append(ice_flat.v(pt, vary(col, r, 0.045), (si / (nst - 1), pi_ / 6.0)))
                rings.append(ring)
            for si in range(nst - 1):
                a, b = rings[si], rings[si + 1]
                for pi_ in range(6):
                    q = (pi_ + 1) % 6
                    ice_flat.faces.append((a[pi_], b[pi_], b[q], a[q]))
            # end caps
            for ring, rev in ((rings[0], False), (rings[-1], True)):
                ctr = sum((V(ice_flat.verts[i]) for i in ring), V((0, 0, 0))) / 6.0
                ci = ice_flat.v(ctr, vary(I["teal"], r, 0.07), (0.5, 0.5))
                for pi_ in range(6):
                    q = (pi_ + 1) % 6
                    ice_flat.faces.append((ring[q], ring[pi_], ci) if rev else (ring[pi_], ring[q], ci))
            return o

        def ridge_chain(points, nslabs, width_rng, tilt_rng, length_rng, thick_rng, snow_chance, zjitter=0.006):
            """Populate a curving pressure ridge with interlocked tilted slabs."""
            pts = [V((p[0], p[1], 0)) for p in points]
            segs = []
            total = 0.0
            for i in range(len(pts) - 1):
                l = (pts[i + 1] - pts[i]).length
                segs.append(l)
                total += l
            for si in range(nslabs):
                f = (si + 0.5) / nslabs * total + r.uniform(-0.08, 0.08) * total / nslabs
                f = clamp(f, 0.0, total - 0.001)
                acc = 0.0
                for i, l in enumerate(segs):
                    if f <= acc + l or i == len(segs) - 1:
                        t = (f - acc) / l
                        c = pts[i].lerp(pts[i + 1], t)
                        d = (pts[i + 1] - pts[i]).normalized()
                        break
                    acc += l
                yaw = math.atan2(d.y, d.x) + r.uniform(-0.24, 0.24)
                pvec = V((-math.sin(yaw), math.cos(yaw), 0))
                # alternate / jumble slabs to both sides of the ridge line
                side = r.choice((-1, 1)) if si % 3 else (-side_last[0])
                side_last[0] = side
                c = c + pvec * r.uniform(-0.16, 0.22)
                z = self.top_height(c.x, c.y) - 0.022 + r.uniform(-zjitter, zjitter)
                width = r.uniform(*width_rng)
                length = r.uniform(*length_rng)
                tilt = r.uniform(*tilt_rng)
                thick = r.uniform(*thick_rng)
                add_slab((c.x, c.y, 0), yaw, width, length, thick, tilt, lean=side, tone=r.uniform(-0.24, 0.28), col_snow=snow_chance, base_z=z)

        side_last = [1]
        if self.tag == "A":
            # lower weathered pressure ridge (three main runs with low broken shoulders)
            ridge_chain([(-1.75, -1.02), (-0.85, -0.54), (0.05, -0.36), (0.92, -0.62)], 8, (0.46, 0.86), (0.35, 0.78), (0.55, 1.08), (0.075, 0.135), 0.35)
            ridge_chain([(0.22, 0.10), (0.98, 0.36), (1.62, 0.72), (2.04, 1.08)], 6, (0.38, 0.74), (0.42, 0.88), (0.48, 0.92), (0.065, 0.12), 0.42)
            ridge_chain([(-2.06, 0.52), (-1.56, 0.84), (-1.05, 0.96)], 3, (0.28, 0.46), (0.30, 0.58), (0.42, 0.72), (0.055, 0.09), 0.2, zjitter=0.004)
            # upturned low edge flakes / rafted plates around the sheet margin
            flake_theta = [0.12, 0.78, 1.42, 2.02, 2.62, 3.21, 3.95, 4.72, 5.4, 5.95]
        else:
            # tall jagged main pressure ridge snaking across the floe
            ridge_chain([(-2.55, -0.72), (-1.55, -0.22), (-0.62, 0.34), (0.22, 0.12), (1.05, 0.32), (1.8, 0.66), (2.42, 0.58)], 14, (0.56, 1.16), (0.45, 1.06), (0.64, 1.28), (0.085, 0.165), 0.44)
            # jagged perpendicular buttress / intersecting ridge
            ridge_chain([(-0.92, -0.98), (-0.58, -0.22), (-0.04, 0.42), (0.34, 0.98), (0.86, 1.36)], 8, (0.46, 0.98), (0.42, 1.08), (0.52, 1.05), (0.075, 0.15), 0.40)
            # low splinter field trailing from the main ridge
            ridge_chain([(1.25, -0.82), (1.92, -0.36), (2.42, -0.08)], 5, (0.30, 0.64), (0.40, 0.98), (0.4, 0.82), (0.055, 0.11), 0.33)
            ridge_chain([(-2.02, 0.72), (-1.42, 1.04), (-0.86, 1.14)], 3, (0.28, 0.52), (0.36, 0.84), (0.4, 0.7), (0.05, 0.095), 0.26)
            flake_theta = [0.1, 0.5, 0.95, 1.5, 2.0, 2.48, 2.98, 3.5, 4.02, 4.55, 5.02, 5.55, 5.95]
        # edge shingles: thin rafted ice plates thrust up at the fractured rim
        for ti, th in enumerate(flake_theta):
            rho = r.uniform(0.86, 0.945)
            x, y = self.xy(th, rho)
            z = self.top_height(x, y) - 0.012
            # tangent along the rim
            x2, y2 = self.xy(th + 0.03, rho)
            yaw = math.atan2(y2 - y, x2 - x) + r.uniform(-0.25, 0.25)
            w = r.uniform(0.24, 0.46) if self.tag == "A" else r.uniform(0.28, 0.54)
            add_slab((x, y, 0), yaw, w, r.uniform(0.45, 0.9), r.uniform(0.045, 0.085), r.uniform(0.16, 0.42), lean=1.0 if ti % 2 else -1.0, tone=r.uniform(-0.12, 0.3), col_snow=0.5, base_z=z, nst=5)

        # --------------------------------------------- frozen crack ribbons --
        # each starts near the deep blue heart and runs outward, forking like
        # thermal contraction cracks.  Ribbons are thin pale prism strips on top.
        crack_seeds = [(-0.25, -0.15), (0.62, 0.08), (-0.86, 0.32), (0.15, 0.92), (-0.35, -0.92), (1.15, -0.72)] if self.tag == "A" else [(-0.42, -0.24), (0.52, 0.26), (-1.2, 0.18), (0.16, 1.08), (-0.38, -1.22), (1.25, -0.86), (1.96, 0.18)]
        for ci_, (sx, sy) in enumerate(crack_seeds):
            for branch in range(2 if ci_ < 4 else 1):
                ang = r.uniform(0, TAU) if branch == 0 else r.uniform(0, TAU)
                x, y = sx + r.uniform(-0.12, 0.12), sy + r.uniform(-0.12, 0.12)
                pts = []
                nsteps = r.randint(9, 16) if branch == 0 else r.randint(5, 9)
                heading = ang
                for step in range(nsteps):
                    pts.append((x, y))
                    heading += r.uniform(-0.45, 0.45)
                    # bias outward to reach the edge naturally
                    rad = math.hypot(x, y)
                    if rad > 0.15:
                        heading = heading * 0.72 + math.atan2(y, x) * 0.28
                    step_l = r.uniform(0.13, 0.28)
                    nx, ny = x + math.cos(heading) * step_l, y + math.sin(heading) * step_l
                    # stop inside the visible top (q < .95)
                    if (nx / (rx * R)) ** 2 + (ny / (ry * R)) ** 2 > 0.90 ** 2:
                        break
                    x, y = nx, ny
                if len(pts) < 2:
                    continue
                widths = [r.uniform(0.016, 0.034) * (1 - 0.55 * i / (len(pts) - 1)) + 0.004 for i in range(len(pts))]
                c_bright = I["white"] if ci_ % 3 else I["pale"]
                left, right = [], []
                for i, (px, py) in enumerate(pts):
                    p_prev = pts[max(i - 1, 0)]
                    p_next = pts[min(i + 1, len(pts) - 1)]
                    tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
                    tl = math.hypot(tx, ty) or 1.0
                    nx, ny = -ty / tl, tx / tl
                    zL = self.top_height(px + nx * widths[i], py + ny * widths[i]) + 0.010
                    zR = self.top_height(px - nx * widths[i], py - ny * widths[i]) + 0.010
                    colc = vary(lerp(c_bright, I["cyan"], 0.25 if branch else 0.12), r, 0.06)
                    left.append(crack.v((px + nx * widths[i], py + ny * widths[i], zL), colc, (0.0, i / len(pts))))
                    right.append(crack.v((px - nx * widths[i], py - ny * widths[i], zR), lerp(colc, I["teal"], 0.22), (1.0, i / len(pts))))
                for i in range(len(pts) - 1):
                    crack.faces.append((left[i], right[i], right[i + 1], left[i + 1]))
                    # second side (underside) optional gives bright line from oblique angles
        # ------------------------------------------ trapped bubble clusters --
        bubble_centres = [(-0.48, -0.30), (0.34, -0.74), (0.62, 0.10), (-1.02, 0.45), (0.92, -0.38), (-0.12, 0.38)] if self.tag == "A" else [(-0.72, -0.48), (0.22, 0.72), (1.12, 0.18), (-1.36, 0.42), (0.64, -0.64), (0.06, -0.28), (1.64, -0.38)]
        for bi, (bx, by) in enumerate(bubble_centres):
            # only in deep glassy ice, skip if too far outside
            nb = r.randint(6, 14)
            for q in range(nb):
                px = bx + r.gauss(0, 0.30)
                py = by + r.gauss(0, 0.24)
                if (px / (rx * R)) ** 2 + (py / (ry * R)) ** 2 > 0.62 ** 2:
                    continue
                # spread along little rising strings / clusters
                rr = r.choice([0.018, 0.024, 0.03, 0.04, 0.052, 0.068]) * r.uniform(0.7, 1.15)
                z = self.top_height(px, py) + 0.0105 + rr * 0.02
                sides = r.choice((5, 6, 6, 7))
                colc = vary(lerp(I["light"], I["white"], r.random() * 0.8), r, 0.05)
                ring = []
                phase = r.uniform(0, TAU)
                for k in range(sides):
                    a = TAU * k / sides + phase
                    rr2 = rr * r.uniform(0.82, 1.14)
                    ring.append(bubble.v((px + math.cos(a) * rr2, py + math.sin(a) * rr2, z), colc, (0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a))))
                # slightly raised glassy cap
                ci = bubble.v((px - rr * 0.15, py - rr * 0.10, z + 0.004 + rr * 0.05), lerp(colc, I["white"], 0.45), (0.5, 0.5))
                for k in range(sides):
                    bubble.faces.append((ring[k], ring[(k + 1) % sides], ci))
        # a couple of hair-thin pale crystal needles / frost stars in heart
        # ---------------------------------------------------- snow drifts -----
        def drift(cx, cy, rxx, ryy, hz, ang=0.0, seg=12, col=None):
            zbase = self.top_height(cx, cy) + 0.006
            ca, sa = math.cos(ang), math.sin(ang)
            phases = [r.uniform(0, TAU) for _ in range(3)]
            rings = []
            for rr, zz, wob in ((1.0, 0.0, 0.22), (0.84, 0.35, 0.18), (0.58, 0.74, 0.13), (0.27, 0.95, 0.08), (0.0, 1.0, 0.0)):
                if rr == 0.0:
                    ids = snow.v((cx + rxx * 0.11 + r.uniform(-0.1, 0.1) * rxx, cy + ryy * 0.08 + r.uniform(-0.1, 0.1) * ryy, zbase + hz), col or I["white"], (0.5, 0.5))
                    rings.append([ids])
                    continue
                ring = []
                for k in range(seg):
                    a = TAU * k / seg
                    noise = 1.0 + wob * math.sin(3 * a + phases[0]) + wob * 0.5 * math.sin(5 * a + phases[1]) + wob * 0.3 * math.sin(7 * a + phases[2])
                    lx = math.cos(a) * rxx * rr * noise
                    ly = math.sin(a) * ryy * rr * noise * (1.0 + 0.12 * math.sin(a + phases[1]))
                    px = cx + lx * ca - ly * sa
                    py = cy + lx * sa + ly * ca
                    z = zbase + hz * zz * (1.0 + 0.2 * math.sin(k * 1.8 + phases[0]))
                    cc = lerp(col or I["white"], I["pale"], max(0.0, 0.42 - zz * 0.35))
                    ring.append(snow.v((px, py, z), vary(cc, r, 0.025), (0.5 + 0.5 * math.cos(a) * rr, 0.5 + 0.5 * math.sin(a) * rr)))
                rings.append(ring)
            for j in range(len(rings) - 1):
                r0, r1 = rings[j], rings[j + 1]
                for k in range(seg):
                    k2 = (k + 1) % seg
                    if len(r1) == 1:
                        snow.faces.append((r0[k], r0[k2], r1[0]))
                    else:
                        snow.faces.append((r0[k], r0[k2], r1[k2], r1[k]))
            cbot = snow.v((cx, cy, zbase - 0.004), I["pale"], (0.5, 0.5))
            for k in range(seg):
                snow.faces.append((rings[0][(k + 1) % seg], rings[0][k], cbot))

        if self.tag == "A":
            drifts = [(-0.45, 1.26, 1.05, 0.36, 0.092, 0.08), (0.92, -1.34, 0.78, 0.30, 0.074, -0.22), (-1.48, 0.06, 0.46, 0.72, 0.068, 0.35), (1.58, 0.18, 0.50, 0.34, 0.050, -0.50), (-0.62, 0.54, 0.46, 0.32, 0.044, 0.3), (1.94, -0.42, 0.34, 0.45, 0.048, 0.25)]
        else:
            drifts = [(-1.15, 1.58, 1.25, 0.44, 0.115, 0.12), (1.42, -1.40, 1.02, 0.40, 0.095, -0.26), (-2.04, -0.92, 0.72, 0.42, 0.082, -0.5), (1.92, 1.10, 0.64, 0.38, 0.068, 0.36), (0.08, -0.92, 0.56, 0.34, 0.054, 0.22), (-0.52, 1.10, 0.52, 0.36, 0.054, -0.2), (2.46, -0.16, 0.40, 0.50, 0.060, 0.18)]
        for d in drifts:
            drift(*d)

        # ---------------------------------------------------------- export ---
        B.set_collection("99_Export")
        F.flush_all()
        st = B.asset_stats()
        print("SOURCE_TRIS", name, st["triangles"], st["size_xyz"], st["bounds_blender_min"], st["bounds_blender_max"], flush=True)
        B.save_source(name)
        exp, out = B.export_glb(name)
        exp["source_stats"] = {k: st[k] for k in ("triangles", "vertices", "bounds_blender_min", "bounds_blender_max", "size_xyz")}
        exp["design"] = "Vertex-coloured lake-ice floe with stratified fractured rim, upturned pressure-ridge splinters, frosted crack ribbons, trapped bubble discs and snow drifts."
        B.write_stats(name, exp)
        print("EXPORT", name, exp["triangles"], exp["glb_bytes"], exp["size_xyz"], flush=True)
        if render:
            scene = bpy.context.scene
            scene.render.resolution_x = 1024
            scene.render.resolution_y = 768
            scene.render.resolution_percentage = 100
            if self.tag == "A":
                views = [{"name": "hero", "pos": (6.2, -7.4, 4.3), "target": (0.0, 0.0, 0.20), "lens": 46, "samples": 32},
                         {"name": "detail", "pos": (3.4, -4.7, 2.4), "target": (0.18, -0.05, 0.28), "lens": 52, "samples": 28}]
            else:
                views = [{"name": "hero", "pos": (7.4, -8.6, 4.8), "target": (0.0, 0.0, 0.30), "lens": 46, "samples": 32},
                         {"name": "detail", "pos": (3.6, -5.0, 2.7), "target": (0.22, 0.08, 0.42), "lens": 52, "samples": 28}]
            B.stage_and_render(name, views, ground_color=(0.105, 0.215, 0.285), ground_z=-0.085, sky=(0.46, 0.58, 0.70), sun_color=(1.0, 0.88, 0.78), sun_energy=3.0, ground_size=240, exposure=0.25)
        return exp


def rng_profile(c):
    """Deterministic per-notch depth factor from its angle c."""
    return 0.72 + 0.28 * math.sin(c * 13.7 + 1.3) ** 2


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    which = argv[0] if argv else "both"
    do_render = "render" in argv or not argv
    for tag in ("A", "B"):
        if which in (tag, "both"):
            Floe(tag).build(render=do_render)
