"""ATLAS Phase 4 - horizon range heightfields.

Pure numpy terrain generator shared by the authoring/render script and quick
host-side prototyping.  Each range is a designed ridge skeleton (arcing crests
and radiating buttresses) sculpted by domain-warped ridged multifractal noise,
tilted saw-tooth strata scarps, low talus hummocks and a smooth boundary taper.
Inside the grid every snowfield is only a colour/material field on the same
connected heightfield - there are never separate cap objects.
"""
from __future__ import annotations

import math
import numpy as np

TWO_PI = 2.0 * math.pi
SKIRT_DEPTH = 30.0


# ---------------------------------------------------------------------------
# Noise primitives (vectorised, deterministic)
# ---------------------------------------------------------------------------
class Noise2D:
    def __init__(self, seed):
        rng = np.random.default_rng(seed)
        perm = rng.permutation(256).astype(np.int64)
        self.perm = np.concatenate([perm, perm])
        ang = rng.uniform(0.0, TWO_PI, 256)
        self.gx = np.cos(ang)
        self.gy = np.sin(ang)

    def perlin(self, x, y):
        x = np.asarray(x, dtype=np.float64)
        y = np.asarray(y, dtype=np.float64)
        xi = np.floor(x).astype(np.int64)
        yi = np.floor(y).astype(np.int64)
        xf = x - xi
        yf = y - yi
        xi &= 255
        yi &= 255
        u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
        v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
        p, gx, gy = self.perm, self.gx, self.gy
        aa = p[p[xi] + yi]
        ba = p[p[xi + 1] + yi]
        ab = p[p[xi] + yi + 1]
        bb = p[p[xi + 1] + yi + 1]
        n00 = gx[aa] * xf + gy[aa] * yf
        n10 = gx[ba] * (xf - 1) + gy[ba] * yf
        n01 = gx[ab] * xf + gy[ab] * (yf - 1)
        n11 = gx[bb] * (xf - 1) + gy[bb] * (yf - 1)
        nx0 = n00 + u * (n10 - n00)
        nx1 = n01 + u * (n11 - n01)
        return (nx0 + v * (nx1 - nx0)) * 1.55

    def fbm(self, x, y, octaves=4, lac=2.03, gain=0.5):
        amp = 1.0
        freq = 1.0
        total = 0.0
        norm = 0.0
        for o in range(octaves):
            total = total + amp * self.perlin(x * freq + 17.13 * o, y * freq - 9.71 * o)
            norm += amp
            amp *= gain
            freq *= lac
        return total / norm

    def ridged(self, x, y, octaves=5, lac=2.07, gain=0.52):
        """Musgrave-style ridged multifractal, weights feed finer ridges."""
        amp = 1.0
        freq = 1.0
        total = 0.0
        norm = 0.0
        weight = 1.0
        for o in range(octaves):
            n = np.clip(self.perlin(x * freq + 31.7 * o, y * freq + 11.3 * o), -1.0, 1.0)
            r = 1.0 - np.abs(n)
            r = r * r
            r = r * weight
            weight = np.clip(r * 2.4, 0.0, 1.0)
            total = total + amp * r
            norm += amp
            amp *= gain
            freq *= lac
        return total / norm


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# Range definitions.  Ridge nodes: (x, y, relative crest height, half width m)
# ---------------------------------------------------------------------------
RANGES = {
    "Phase4_HorizonRangeA": {
        "seed": 4117,
        "width": 960.0,
        "depth": 530.0,
        "grid": (190, 108),
        "target_height": 286.0,
        "snowline": 0.335,
        "snow_amp": 0.085,
        "fractal_wavelength": 205.0,
        "fractal_gain": 0.52,
        "fractal_mix": (0.57, 0.68),
        "warp": (34.0, 30.0, 205.0),
        "apron": (0.045, 0.022),
        "strata": {"period": 23.0, "amp": 0.40, "tilt_x": 0.060, "tilt_y": 0.022, "z0": 0.17, "z1": 0.72},
        "ridges": [
            # arcing main crest: low west shoulder -> twin sub-peaks -> main summit -> east shoulder
            [(-398, -86, 0.26, 112), (-334, -112, 0.42, 122), (-248, -92, 0.73, 144),
             (-150, -52, 0.81, 152), (-58, -16, 0.88, 164), (20, 12, 1.00, 184),
             (108, 32, 0.87, 158), (202, 48, 0.69, 138), (292, 34, 0.47, 118), (392, -18, 0.27, 98)],
            # fore buttresses
            [(-248, -92, 0.73, 144), (-276, -172, 0.50, 108), (-318, -232, 0.23, 82)],
            [(20, 12, 1.00, 184), (-4, -92, 0.68, 124), (-42, -180, 0.42, 100), (-68, -246, 0.17, 74)],
            [(202, 48, 0.69, 138), (236, -54, 0.55, 110), (268, -148, 0.35, 92), (304, -214, 0.15, 72)],
            # rear buttresses
            [(-150, -52, 0.81, 152), (-190, 55, 0.60, 122), (-232, 142, 0.38, 96), (-280, 204, 0.17, 72)],
            [(20, 12, 1.00, 184), (72, 100, 0.74, 135), (96, 184, 0.45, 102), (112, 244, 0.19, 75)],
            [(202, 48, 0.69, 138), (246, 136, 0.48, 106), (302, 194, 0.25, 80)],
        ],
    },
    "Phase4_HorizonRangeB": {
        "seed": 5231,
        "width": 1260.0,
        "depth": 520.0,
        "grid": (230, 94),
        "target_height": 232.0,
        "snowline": 0.365,
        "snow_amp": 0.080,
        "fractal_wavelength": 188.0,
        "fractal_gain": 0.54,
        "fractal_mix": (0.555, 0.70),
        "warp": (36.0, 28.0, 190.0),
        "apron": (0.040, 0.020),
        "strata": {"period": 19.0, "amp": 0.36, "tilt_x": 0.072, "tilt_y": -0.030, "z0": 0.16, "z1": 0.70},
        "ridges": [
            # long sinuous spine: five unequal summits separated by eroded saddles
            [(-523, -86, 0.22, 104), (-458, -54, 0.48, 120), (-373, -16, 0.75, 136),
             (-278, 18, 0.54, 118), (-181, 4, 0.87, 138), (-79, 34, 0.58, 116),
             (26, 54, 1.00, 150), (116, 38, 0.66, 118), (208, -10, 0.82, 134),
             (301, -44, 0.55, 115), (398, -30, 0.76, 130), (477, 10, 0.48, 112), (542, 54, 0.24, 92)],
            # forward spurs
            [(-373, -16, 0.75, 136), (-404, -105, 0.50, 100), (-430, -198, 0.23, 80)],
            [(-181, 4, 0.87, 138), (-196, -96, 0.58, 104), (-224, -195, 0.27, 80)],
            [(26, 54, 1.00, 150), (8, -66, 0.65, 112), (-16, -174, 0.35, 90)],
            [(208, -10, 0.82, 134), (244, -112, 0.51, 100), (272, -195, 0.22, 78)],
            [(398, -30, 0.76, 130), (446, -120, 0.44, 92), (478, -195, 0.18, 70)],
            # rear spurs
            [(-373, -16, 0.75, 136), (-414, 84, 0.46, 100), (-446, 172, 0.21, 80)],
            [(-181, 4, 0.87, 138), (-159, 105, 0.54, 104), (-149, 192, 0.24, 80)],
            [(26, 54, 1.00, 150), (52, 142, 0.57, 112), (77, 216, 0.24, 82)],
            [(208, -10, 0.82, 134), (257, 84, 0.47, 100), (295, 164, 0.22, 78)],
            [(398, -30, 0.76, 130), (445, 64, 0.40, 92), (472, 142, 0.17, 70)],
        ],
    },
    "Phase4_HorizonRangeC": {
        "seed": 6373,
        "width": 880.0,
        "depth": 530.0,
        "grid": (176, 112),
        "target_height": 262.0,
        "snowline": 0.325,
        "snow_amp": 0.080,
        "fractal_wavelength": 190.0,
        "fractal_gain": 0.52,
        "fractal_mix": (0.56, 0.70),
        "warp": (30.0, 32.0, 185.0),
        "apron": (0.042, 0.022),
        "strata": {"period": 21.0, "amp": 0.40, "tilt_x": 0.070, "tilt_y": 0.030, "z0": 0.16, "z1": 0.74},
        "cirque": {"cx": -42.0, "cy": -96.0, "rx": 172.0, "ry": 138.0, "depth": 0.38},
        "ridges": [
            # low headwall arc wrapping a forward-opening cirque, rising to the dominant horn
            [(-302, -42, 0.32, 104), (-284, -48, 0.72, 134), (-268, 48, 0.47, 116),
             (-222, 112, 0.47, 120), (-152, 132, 0.50, 124), (-74, 108, 0.48, 118),
             (72, 46, 1.00, 168), (150, 88, 0.49, 118), (230, 68, 0.46, 112),
             (276, -36, 0.69, 126), (296, -114, 0.47, 102), (272, -212, 0.21, 78)],
            # left buttress peak (about x=-278) with forward spur
            [(-284, -48, 0.72, 134), (-280, -112, 0.73, 124), (-264, -186, 0.45, 100), (-232, -238, 0.19, 76)],
            # rear buttress behind the horn
            [(72, 46, 1.00, 168), (52, 138, 0.70, 128), (72, 202, 0.43, 100), (98, 242, 0.18, 72)],
            # rear spurs off the headwall rim
            [(-152, 132, 0.50, 124), (-186, 192, 0.43, 96), (-220, 240, 0.17, 70)],
            [(230, 68, 0.46, 112), (264, 142, 0.41, 96), (300, 208, 0.17, 70)],
        ],
    },
}


# ---------------------------------------------------------------------------
# Skeleton utilities
# ---------------------------------------------------------------------------
def ridge_field(X, Y, nodes):
    pts = np.asarray(nodes, dtype=np.float64)
    best = np.zeros_like(X)
    for a, b in zip(pts[:-1], pts[1:]):
        ax, ay, ah, aw = a
        bx, by, bh, bw = b
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0)
        px = ax + t * dx
        py = ay + t * dy
        d = np.sqrt((X - px) ** 2 + (Y - py) ** 2)
        h = ah + (bh - ah) * t
        w = aw + (bw - aw) * t
        tent = np.clip(1.15 - d / w, 0.0, 1.0) ** 1.35
        prof = 0.42 * np.exp(-(d / w) ** 2) + 0.58 * tent / (1.15 ** 1.35)
        # divide by value at crest so both terms are 1 on the crest
        crest = 0.42 + 0.58
        prof = prof / crest
        c = h * prof
        best = np.maximum(best, c)
    return best


def gaussian_blur(a, sigma):
    r = max(1, int(math.ceil(sigma * 3.0)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    n0, n1 = a.shape
    ap = np.pad(a, ((r, r), (0, 0)), mode="edge")
    tmp = np.zeros_like(a)
    for i, kv in enumerate(k):
        tmp += kv * ap[i:i + n0, :]
    ap = np.pad(tmp, ((0, 0), (r, r)), mode="edge")
    out = np.zeros_like(a)
    for i, kv in enumerate(k):
        out += kv * ap[:, i:i + n1]
    return out


def _hash01(ix, iy, seed):
    """Deterministic cell hash in [0,1) used for per-face colour speckle."""
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + seed * 144665) & 0x7FFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0x7FFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


# ---------------------------------------------------------------------------
# Main generator
# ---------------------------------------------------------------------------
def generate_range(name, nx=None, ny=None):
    spec = RANGES[name]
    seed = spec["seed"]
    W, D = spec["width"], spec["depth"]
    target = spec["target_height"]
    if nx is None or ny is None:
        nx, ny = spec["grid"]
    nx = int(nx)
    ny = int(ny)
    hw, hd = W * 0.5, D * 0.5
    # --- organic footprint mapping -------------------------------------------
    # A square logical grid is mapped smoothly to an off-round disc (squircle
    # blend), then its radius is modulated by a multi-harmonic organic lobe
    # curve R(theta).  The mesh boundary is therefore a flowing, irregular curve
    # with no straight runs, no box corners and no rectangular shelf.  World X/Y
    # are finally bbox-normalised so the natural extents remain W x D.
    uu = np.linspace(-1.0, 1.0, nx)
    vv = np.linspace(-1.0, 1.0, ny)
    U, V = np.meshgrid(uu, vv)
    A = U * np.sqrt(np.clip(1.0 - 0.5 * V * V, 0.0, 1.0))
    B = V * np.sqrt(np.clip(1.0 - 0.5 * U * U, 0.0, 1.0))
    theta = np.arctan2(B, A)
    org_rng = np.random.default_rng(seed + 77)
    ph = org_rng.uniform(0.0, TWO_PI, 4)
    Rorg = (1.0 + 0.078 * np.sin(2.0 * theta + ph[0]) + 0.052 * np.sin(3.0 * theta + ph[1])
            + 0.034 * np.sin(5.0 * theta + ph[2]) + 0.019 * np.sin(7.0 * theta + ph[3]))
    Xr = A * Rorg
    Yr = B * Rorg
    X = Xr * (hw / np.abs(Xr).max())
    Y = Yr * (hd / np.abs(Yr).max())
    s = np.sqrt(A * A + B * B)                 # 0 at centre, exactly 1 on the organic boundary
    xs = None
    ys = None

    n_env = Noise2D(seed + 1)
    n_fr = Noise2D(seed + 2)
    n_tl = Noise2D(seed + 3)
    n_col = Noise2D(seed + 4)
    n_sn = Noise2D(seed + 5)

    # --- macro envelope -----------------------------------------------------
    E = np.zeros_like(X)
    for nodes in spec["ridges"]:
        E = np.maximum(E, ridge_field(X, Y, nodes))
    # organic-domain apron taper: foothills melt smoothly to datum before the rim
    rho = np.clip(s, 0.0, 1.0)
    taper = (1.0 - smoothstep(0.60, 0.86, s)) ** 1.25
    # soften the foothill envelope slightly so outer edges read as broad aprons
    E = E * taper

    # cirque amphitheatre carve (C only)
    carve = np.zeros_like(X)
    cinfo = spec.get("cirque")
    if cinfo:
        rr = ((X - cinfo["cx"]) / cinfo["rx"]) ** 2 + ((Y - cinfo["cy"]) / cinfo["ry"]) ** 2
        # warped bowl rim
        rr = rr * (1.0 + 0.18 * n_env.perlin(X / 120.0 + 3.1, Y / 120.0 - 1.7))
        bowl = 1.0 - smoothstep(0.10, 1.05, rr)
        carve = bowl * cinfo["depth"] * taper
        E = E * (1.0 - carve)

    E = np.clip(E, 0.0, None)

    # --- domain warp + ridged multifractal ---------------------------------
    wamp_x, wamp_y, wlen = spec["warp"]
    wx = X + wamp_x * n_env.fbm(X / (wlen * 1.15) + 11.3, Y / (wlen * 1.25) - 4.2, 3)
    wy = Y + wamp_y * n_env.fbm(X / (wlen * 1.05) - 7.9, Y / (wlen * 1.18) + 8.4, 3)
    fwl = spec["fractal_wavelength"]
    R1 = n_fr.ridged(wx / fwl, wy / fwl, octaves=5, lac=2.08, gain=spec["fractal_gain"])
    q = np.percentile(R1[E > 0.08], 82)
    Rn = np.clip(R1 / max(q, 1e-6), 0.0, 1.32)
    a0, a1 = spec["fractal_mix"]
    factor = a0 + a1 * Rn
    h = E * factor

    # second, finer ridged octave packet for crest serration / rib detail
    R2 = n_fr.ridged(wx / (fwl * 0.42) + 5.7, wy / (fwl * 0.42) - 3.3, octaves=4, lac=2.12, gain=0.50)
    q2 = np.percentile(R2[E > 0.1], 80)
    R2n = np.clip(R2 / max(q2, 1e-6), 0.0, 1.3)
    h = h * (0.86 + 0.24 * R2n * smoothstep(0.10, 0.45, E))
    # fractal valley network (low ridged values) used later for couloir snow tongues
    g1 = 1.0 - np.clip(Rn / 1.25, 0.0, 1.0)
    g2 = 1.0 - np.clip(R2n / 1.25, 0.0, 1.0)
    gullyfield = smoothstep(0.52, 0.88, 0.58 * g1 + 0.42 * g2) * smoothstep(0.08, 0.32, E)
    gullyfield = np.clip(gullyfield * taper, 0.0, 1.0)

    hmax = h.max()
    hn = h / hmax

    # --- talus / foothill hummocks on low slopes ---------------------------
    apron_w = np.exp(-(hn / 0.26) ** 2) * taper
    hum1 = n_tl.fbm(X / 92.0 + 2.2, Y / 86.0 - 6.1, 4)
    hum2 = n_tl.ridged(X / 58.0 - 4.4, Y / 54.0 + 1.9, octaves=3, gain=0.5)
    hum2 = np.clip(hum2 / np.percentile(hum2, 85), 0.0, 1.3)
    aa, ab = spec["apron"]
    hn = hn + apron_w * (aa * hum1 + ab * (hum2 - 0.45))

    # renormalise before metric operations
    hn = np.clip(hn, 0.0, None)
    zp = hn / hn.max() * target

    # --- tilted stepped strata / cliff bands -------------------------------
    st = spec["strata"]
    sw_noise = n_tl.fbm(X / 170.0 + 9.1, Y / 150.0 - 2.7, 3)
    sw = smoothstep(st["z0"], st["z0"] + 0.13, hn) * (1.0 - smoothstep(st["z1"] - 0.14, st["z1"] + 0.05, hn))
    sw = sw * np.clip(0.52 + 0.72 * sw_noise, 0.0, 1.0) * smoothstep(0.0, 0.03, E)
    tilt = st["tilt_x"] * X + st["tilt_y"] * Y + 11.0 * n_tl.fbm(X / 210.0 - 3.7, Y / 190.0 + 5.2, 3)
    sc = zp * 0.96 + tilt
    T = st["period"]
    bf = sc / T - np.floor(sc / T)          # 0..1 inside a band; riser at wrap
    saw = bf - 0.5
    z = zp + T * st["amp"] * sw * saw
    z = np.clip(z, 0.0, None)
    z = z / z.max() * target

    # --- bury the organic rim: apron bends smoothly downward under the datum but
    # there is NO vertical wall, no separate skirt object and no flat shelf.
    bury = smoothstep(0.840, 1.0, s)
    z = z * (1.0 - bury) - SKIRT_DEPTH * bury
    Hmax = float(z.max())

    # --- geometric normals & curvature on the irregular (organic) grid -------
    du = 2.0 / (nx - 1)
    dv = 2.0 / (ny - 1)
    dxdu, dxdv = np.gradient(X, du, dv)
    dydu, dydv = np.gradient(Y, du, dv)
    dzdu = np.gradient(z, du, axis=1)
    dzdv = np.gradient(z, dv, axis=0)
    det = dxdu * dydv - dydu * dxdv
    det = np.where(np.abs(det) < 1e-9, 1e-9, det)
    gx = (dydv * dzdu - dydu * dzdv) / det
    gy = (-dxdv * dzdu + dxdu * dzdv) / det
    nxv, nyv, nzv = -gx, -gy, np.ones_like(z)
    nl = np.sqrt(nxv * nxv + nyv * nyv + 1.0)
    nxv, nyv, nzv = nxv / nl, nyv / nl, 1.0 / nl
    conc = z - gaussian_blur(z, 2.3)          # >0 convex crest, <0 gully

    # --- snow field (altitude + slope + warped noise + couloir tongues) -----
    elev = z / Hmax
    nbig = n_sn.fbm(X / 150.0 + 4.4, Y / 130.0 - 3.3, 4)
    nmid = n_sn.fbm(X / 48.0 - 8.2, Y / 52.0 + 7.7, 3)
    nfine = n_sn.fbm(X / 17.0 + 1.5, Y / 19.0 - 2.4, 2)
    couloir = np.clip(-conc / 2.2, 0.0, 1.0)
    convex = np.clip(conc / 3.2, -1.0, 1.0)
    snowline = spec["snowline"] + spec["snow_amp"] * nbig + 0.028 * nmid - 10.0 * carve
    a = elev - snowline
    # couloir tongues: fractal valley network + concavity drag snow down as ragged fingers
    fingers = np.clip(0.62 * gullyfield + 0.70 * couloir, 0.0, 1.0)
    fingers = fingers * np.clip(0.72 + 0.55 * nmid + 0.25 * nfine, 0.15, 1.25)
    tongue = smoothstep(0.10, 0.75, fingers) * smoothstep(0.30, 0.42, elev)
    alto = smoothstep(-0.025, 0.10, a + 0.13 * tongue)
    slope_ok = smoothstep(0.30, 0.60, nzv + 0.12 * tongue + 0.05 * carve + 0.11 * smoothstep(0.55, 0.90, elev))
    snow = alto * (0.34 + 0.66 * slope_ok)
    snow = np.clip(snow + 0.85 * tongue * smoothstep(-0.30, -0.04, a) * smoothstep(0.31, 0.58, nzv + 0.08), 0.0, 1.0)
    # wind-scoured crest streak: exposed convex ridgelines and arêtes stay bare rock
    scour = smoothstep(0.28, 0.92, convex + 0.25 * (R2n - 0.55)) * smoothstep(0.48, 0.84, elev) * (1.0 - 0.72 * couloir)
    snow = np.clip(snow - 0.36 * scour * (0.55 + 0.45 * nmid), 0.0, 1.0)
    # small-scale breakup so field edges are ragged, not rounded slabs
    breakup = smoothstep(-0.34, 0.14, nfine + 0.40 * nmid + 0.30 * (R2n - 0.62))
    snow = np.clip(snow * (0.50 + 0.50 * breakup), 0.0, 1.0)
    snow[elev < 0.20] = 0.0
    snow[z <= 0.002] = 0.0

    data = {
        "name": name, "spec": spec, "nx": nx, "ny": ny, "W": W, "D": D,
        "xs": xs, "ys": ys, "X": X, "Y": Y, "z": z, "rho": rho, "s": s, "bury": bury, "Rorg": Rorg,
        "nxv": nxv, "nyv": nyv, "nzv": nzv, "conc": conc, "convex": convex,
        "couloir": couloir, "snow": snow, "elev": elev, "Hmax": Hmax,
        "sw": sw, "bf": bf, "carve": carve, "E": E, "Rn": Rn, "R2n": R2n, "gullyfield": gullyfield,
        "nbig": nbig, "nmid": nmid, "nfine": nfine, "taper": taper, "hn": hn,
        "tilt": tilt, "sc": sc, "ep": n_col.perlin(X / 9.5, Y / 10.5),
        "efbm": n_col.fbm(X / 70.0 + 22.1, Y / 66.0 - 13.4, 3),
        "nx_col": Noise2D(seed + 8),
    }
    return data


# ---------------------------------------------------------------------------
# Vertex (per-corner) colour authoring
# ---------------------------------------------------------------------------
SUN_XY = np.array([-0.62, -0.70])
SUN_XY = SUN_XY / np.linalg.norm(SUN_XY)


def _rgb(c):
    return np.array(c, dtype=np.float64)


def rock_colors(d):
    """Linear-light granite palette. Returns (ny,nx,3) rock colours."""
    X, Y, z = d["X"], d["Y"], d["z"]
    Hmax = d["Hmax"]
    elev = d["elev"]
    nzv = d["nzv"]
    convex, couloir, sw, bf = d["convex"], d["couloir"], d["sw"], d["bf"]
    nbig, nmid, nfine, ep = d["nbig"], d["nmid"], d["nfine"], d["ep"]
    nc = d["nx_col"]

    warm = _rgb((0.420, 0.390, 0.350))       # sun-warmed buff-grey granite
    cool = _rgb((0.145, 0.190, 0.265))       # cool shadowed blue-slate rock
    dark = _rgb((0.070, 0.078, 0.100))       # wet dark strata seam
    pale = _rgb((0.640, 0.600, 0.530))       # weathered pale ridge granite
    scree = _rgb((0.430, 0.390, 0.315))      # dusty warm talus
    rust = _rgb((0.330, 0.230, 0.155))       # ochre mineral staining

    horiz = np.sqrt(d["nxv"] ** 2 + d["nyv"] ** 2) + 1e-9
    aspect = (d["nxv"] * SUN_XY[0] + d["nyv"] * SUN_XY[1]) / horiz
    sunf = smoothstep(-0.55, 0.75, aspect)
    steep = 1.0 - nzv

    col = cool[None, None, :] + (warm - cool)[None, None, :] * (sunf ** 1.15)[..., None]
    # altitude lightening (subaerial weathering / thinner soil at height)
    col = col * (0.80 + 0.30 * smoothstep(0.08, 0.72, elev))[..., None]

    # ochre staining patches on mid flanks
    stain = smoothstep(0.05, 0.55, nc.fbm(X / 130.0 + 4.2, Y / 105.0 + 9.9, 3) * 0.9 + 0.25 * nmid)
    stain = stain * (1.0 - smoothstep(0.55, 0.82, elev)) * (0.35 + 0.35 * steep)
    col = mix(col, rust[None, None, :] * (0.85 + 0.25 * sunf)[..., None], (0.30 * stain)[..., None])

    # tilted sedimentary-style strata: alternating resistant/pale and dark recessive bands
    bandtone = 0.80 + 0.26 * np.cos(TWO_PI * (bf - 0.18)) * (0.62 + 0.38 * nmid)
    bglobal = (0.42 + 0.58 * sw) * smoothstep(0.04, 0.18, elev) * (1.0 - 0.35 * smoothstep(0.82, 1.0, elev))
    col = col * (1.0 - bglobal * (1.0 - bandtone))[..., None]
    # dark strata seams (risers / wet bands) and pale resistant ledges
    seam = np.maximum(1.0 - smoothstep(0.0, 0.135, bf), smoothstep(0.88, 1.0, bf))
    ledge = np.exp(-((bf - 0.70) / 0.12) ** 2)
    bweight = (0.38 + 0.62 * sw) * smoothstep(0.05, 0.18, elev)
    vari = np.clip(0.76 + 0.5 * nmid + 0.22 * nbig, 0.30, 1.30)
    col = mix(col, dark[None, None, :] * (0.85 + 0.45 * sunf)[..., None], (0.76 * seam * bweight * vari)[..., None])
    col = mix(col, pale[None, None, :] * (0.84 + 0.25 * sunf)[..., None], (0.58 * ledge * bweight * vari)[..., None])

    # weathered light ridges & sharp arêtes
    weather = np.clip(convex, 0.0, 1.0) * smoothstep(0.30, 0.80, elev) * (0.55 + 0.45 * nmid)
    col = mix(col, (pale * 1.12)[None, None, :], (0.62 * np.clip(weather, 0.0, 1.0))[..., None])

    # fine grain / mottling
    grain = nc.perlin(X / 14.0 + 2.0, Y / 15.0 - 1.0) * 0.5 + nc.perlin(X / 5.2, Y / 5.7) * 0.28
    fm = np.clip(0.90 + 0.22 * nmid + 0.16 * nbig + 0.12 * nfine + 0.20 * grain, 0.45, 1.35)
    col = col * fm[..., None]

    # talus / scree fans at the foot, only on gentler faces
    low = (1.0 - smoothstep(0.11, 0.36, elev)) * smoothstep(0.34, 0.74, nzv)
    dusty = smoothstep(-0.25, 0.45, nc.fbm(X / 86.0 - 8.0, Y / 82.0 + 3.0, 3) + 0.2 * nmid)
    scree_c = scree[None, None, :] * (0.95 + 0.40 * dusty + 0.25 * sunf)[..., None]
    col = mix(col, scree_c, (0.86 * low * (0.58 + 0.42 * dusty))[..., None])
    # very edge of footprint fades into dusty olive foothill apron
    apron_c = _rgb((0.530, 0.500, 0.375))[None, None, :] * (0.86 + 0.30 * dusty)[..., None]
    edge = (1.0 - smoothstep(0.012, 0.065, elev))
    col = mix(col, apron_c, (0.80 * edge)[..., None])
    # gentle faces just below the snowline carry frosty grey talus
    frost = (1.0 - smoothstep(0.34, 0.52, elev)) * smoothstep(0.38, 0.64, elev) * smoothstep(0.36, 0.68, nzv)
    col = mix(col, (pale * 0.9)[None, None, :] * (0.85 + 0.25 * sunf)[..., None], (0.30 * frost * (0.5 + 0.5 * nmid))[..., None])

    # snow-adjacent vertices slightly cooled / darkened (avalanche scoured)
    adj = np.clip(d["snow"] * 1.2, 0.0, 1.0)
    col = col * (1.0 - 0.10 * adj)[..., None]
    return np.clip(col, 0.015, 0.95)


def snow_colors(d):
    X, Y = d["X"], d["Y"]
    nzv, elev, nmid, nfine = d["nzv"], d["elev"], d["nmid"], d["nfine"]
    nc = d["nx_col"]
    bright = _rgb((0.800, 0.830, 0.870))
    wind = _rgb((0.865, 0.825, 0.750))       # warm wind-packed / sun-crust snow
    blue = _rgb((0.440, 0.570, 0.730))       # compacted glacial blue ice / steep snow
    drift = nc.fbm(X / 55.0 + 1.7, Y / 48.0 - 5.4, 3)
    col = blue[None, None, :] + (bright - blue)[None, None, :] * np.clip(smoothstep(0.50, 0.82, nzv) * (0.55 + 0.45 * smoothstep(0.25, 0.65, elev)) + 0.15 * nmid, 0.0, 1.0)[..., None]
    warmf = smoothstep(-0.05, 0.55, drift) * smoothstep(0.55, 0.80, elev) * smoothstep(0.60, 0.90, nzv)
    col = mix(col, wind[None, None, :], (0.42 * warmf)[..., None])
    shade = smoothstep(0.64, 0.34, nzv) * 0.42
    col = mix(col, blue[None, None, :] * (0.82 + 0.2 * nmid)[..., None], shade[..., None])
    # dirt / grey firn bands where snow is thin or wind-scoured
    firn = _rgb((0.500, 0.555, 0.625))
    thin = smoothstep(0.0, 0.75, 0.85 - d["snow"]) * (0.45 + 0.35 * smoothstep(-0.2, 0.6, drift))
    col = mix(col, firn[None, None, :] * (0.85 + 0.25 * nmid)[..., None], (0.46 * thin)[..., None])
    val = np.clip(0.94 + 0.09 * nmid + 0.045 * nfine, 0.74, 1.05)
    return np.clip(col * val[..., None], 0.0, 1.0)


if __name__ == "__main__":
    # quick host-side diagnostics
    import sys
    for nm in (sys.argv[1:] or list(RANGES)):
        d = generate_range(nm)
        z = d["z"]
        print(nm, "grid", d["nx"], d["ny"], "top tris", 2 * (d["nx"] - 1) * (d["ny"] - 1),
              "zmax %.2f" % z.max(), "snow frac %.3f" % (d["snow"] > 0.5).mean(),
              "z boundary max %.4f" % max(np.abs(z[0]).max(), np.abs(z[-1]).max(), np.abs(z[:, 0]).max(), np.abs(z[:, -1]).max()))
