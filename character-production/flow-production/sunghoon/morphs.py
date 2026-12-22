"""Procedural facial shape keys for the single-shell Flow Sunghoon mesh.

The Flow reconstruction is one welded sculpt (no separate eyeballs, lids, teeth,
tongue or jaw).  These targets are smooth displacement fields localised to the
reconstructed face using rest coordinates plus the sampled 4096 albedo to tell
skin from hair / crown / tunic.  They give visible regional deformation for
expressions, gaze, blinks and vowel visemes; they cannot articulate a real
eyelid rim or a separate oral cavity (see report for limits).
Coordinates are armature-rest metres (X body-centred, Z up from soles).
"""
from __future__ import annotations
import numpy as np

# Face landmarks measured from the gridded orthographic plates (rest coords)
EYE_R = (-0.036, 1.766)      # character's right eye (viewer left)
EYE_L = (0.037, 1.766)
BROW_R = (-0.039, 1.793)
BROW_L = (0.039, 1.793)
MOUTH = (0.008, 1.684)
NOSE = (0.008, 1.717)
CHIN = (0.010, 1.653)


def clamp(x, a=0.0, b=1.0):
    return np.minimum(b, np.maximum(a, x))


def ss(x, a, b):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def gauss(x, c, s):
    return np.exp(-0.5 * ((x - c) / s) ** 2)


class FaceDeformer:
    def __init__(self, pts, colors, nor=None):
        self.P = np.asarray(pts, dtype=np.float64)
        self.x = self.P[:, 0]; self.y = self.P[:, 1]; self.z = self.P[:, 2]
        self.n = len(pts)
        c = np.asarray(colors, dtype=np.float64)
        R, G, B = c[:, 0], c[:, 1], c[:, 2]
        self.skin = ss(G - 0.50 * R, 0.0, 12.0) * ss(R + G + B, 170.0, 250.0)
        self.front = ss(-self.y, 0.040, 0.075)
        self.face_oval = ss(self.z, 1.615, 1.635) * (1 - ss(self.z, 1.855, 1.880)) * ss(-(self.x - 0.008) ** 2 / 0.105 ** 2, -0.02, 0.15)
        # feature gates (include dark lashes/brows and red lips even though they fail the skin colour test)
        self.eyes = sum(self._ell(EX[0], EX[1], 0.024, 0.0145) for EX in (EYE_R, EYE_L))
        self.brows = sum(self._ell(BX[0], BX[1], 0.032, 0.015) for BX in (BROW_R, BROW_L))
        self.lips = self._ell(MOUTH[0], MOUTH[1], 0.048, 0.028)
        gate = clamp(self.skin + self.eyes + self.brows + self.lips)
        self.F = gate * self.front * self.face_oval
        dx = self.x - MOUTH[0]; dz = self.z - MOUTH[1]
        self.dx = dx; self.dz = dz
        # oral / lower-face fields
        self.mouth = clamp(1 - (dx / 0.070) ** 2 - (dz / 0.050) ** 2) ** 1.0
        self.mouth = ss(self.mouth, 0.0, 0.55) * self.front * ss(self.z, 1.60, 1.64) * (1 - ss(self.z, 1.725, 1.748))
        self.jaw = (1 - ss(self.z, 1.676, 1.714)) * ss(self.z, 1.626, 1.652) * gauss(dx, 0.0, 0.058) * self.front
        self.lip_lower = self._ell(MOUTH[0], MOUTH[1] - 0.011, 0.050, 0.016) * self.front
        self.lip_upper = self._ell(MOUTH[0], MOUTH[1] + 0.010, 0.050, 0.014) * self.front
        self.delta = np.zeros((self.n, 3))

    def _ell(self, cx, cz, rx, rz):
        q = ((self.x - cx) / rx) ** 2 + ((self.z - cz) / rz) ** 2
        return ss(1.0 - q, 0.0, 0.45)

    def add(self, dx=0.0, dy=0.0, dz=0.0):
        if np.isscalar(dx): dx = np.full(self.n, dx)
        if np.isscalar(dy): dy = np.full(self.n, dy)
        if np.isscalar(dz): dz = np.full(self.n, dz)
        self.delta[:, 0] += dx; self.delta[:, 1] += dy; self.delta[:, 2] += dz

    # ---------- primitives ----------
    def corners(self, side=0):
        """Weight around mouth corners; side +1 left (+X), -1 right, 0 both."""
        c = ss(np.abs(self.dx), 0.014, 0.038) * gauss(self.dz, 0.0, 0.020) * self.mouth
        if side > 0: c = c * ss(self.dx, 0.004, 0.022)
        elif side < 0: c = c * ss(-self.dx, 0.004, 0.022)
        return c

    def do_smile(self, amount=1.0, side=0.0):
        cm = self.corners(int(side))
        sgn = np.sign(self.dx)
        if side > 0: sgn = np.ones(self.n)
        elif side < 0: sgn = -np.ones(self.n)
        self.add(dx=amount * sgn * 0.014 * cm + amount * 0.055 * self.dx * self.mouth,
                 dz=amount * 0.0095 * cm, dy=amount * -0.0025 * cm)
        # cheek apples lift with the smile
        for (cx, cz) in ((0.036, 1.730), (-0.036, 1.730)):
            ck = gauss(self.x, cx, 0.026) * gauss(self.z, cz, 0.022) * self.front * (self.skin + self.lips)
            self.add(dz=amount * 0.0040 * ck, dx=amount * np.sign(cx) * 0.0018 * ck)
        # lower lip broadens slightly
        self.add(dz=amount * 0.0022 * self.lip_lower, dx=amount * 0.04 * self.dx * self.lip_lower)

    def do_frown(self, amount=1.0, side=0.0):
        cm = self.corners(int(side))
        sgn = np.sign(self.dx)
        if side > 0: sgn = np.ones(self.n)
        elif side < 0: sgn = -np.ones(self.n)
        self.add(dz=-amount * 0.0080 * cm, dx=-amount * sgn * 0.0040 * cm, dy=amount * 0.0015 * cm)
        self.add(dz=amount * 0.0030 * self._ell(MOUTH[0], MOUTH[1] - 0.018, 0.040, 0.020) * self.front * self.skin, dx=-amount * 0.06 * self.dx * self.mouth)
        # inner brows rise slightly in sadness
        for (bx, s) in ((BROW_R[0], -1), (BROW_L[0], 1)):
            bw = gauss(self.x, bx - s * 0.014, 0.014) * gauss(self.z, 1.795, 0.012) * self.front
            self.add(dz=amount * 0.0032 * bw, dx=-s * amount * 0.0012 * bw)

    def do_jaw(self, amount=1.0):
        self.add(dz=-0.032 * amount * self.jaw, dy=0.010 * amount * self.jaw)
        self.add(dz=-0.006 * amount * self.lip_lower * gauss(self.dx, 0, 0.034), dy=0.003 * amount * self.lip_lower)

    def do_mouth_closed(self, amount=1.0):
        self.add(dz=-amount * (self.z - MOUTH[1]) * 0.42 * self.mouth, dy=amount * 0.0015 * self.mouth)

    def do_wide(self, amount=1.0):
        self.add(dx=amount * 0.24 * self.dx * self.mouth, dz=-amount * (self.z - MOUTH[1]) * 0.12 * self.mouth)

    def do_pucker(self, amount=1.0, funnel=False):
        self.add(dx=-amount * 0.42 * self.dx * self.mouth, dy=-amount * (0.010 if funnel else 0.007) * self.mouth,
                 dz=amount * (self.z - MOUTH[1]) * (0.08 if funnel else 0.05) * self.mouth)
        self.add(dz=-0.004 * amount * self.jaw, dy=0.002 * amount * self.jaw)

    def do_funnel(self, amount=1.0):
        self.add(dx=-amount * 0.30 * self.dx * self.mouth, dy=-amount * 0.011 * self.mouth,
                 dz=amount * (self.z - MOUTH[1]) * 0.32 * self.mouth + amount * 0.002 * self.lip_upper)
        self.add(dz=-0.014 * amount * self.jaw, dy=0.005 * amount * self.jaw)

    def do_blink(self, amount=1.0, side=0.0):
        for idx, (ex, ez) in enumerate((EYE_R, EYE_L)):
            if side > 0 and idx == 0: continue
            if side < 0 and idx == 1: continue
            w = self._ell(ex, ez, 0.0235, 0.0135) * self.front
            # compress the eye opening vertically about its centre; slight narrowing
            self.add(dz=-amount * (self.z - ez) * 0.92 * w, dy=amount * 0.0018 * w, dx=-amount * (self.x - ex) * 0.06 * w)
            # upper lid skin just above the eye follows the closing lid
            upd = gauss(self.x - ex, 0.0, 0.017) * ss(self.z, ez + 0.002, ez + 0.010) * (1 - ss(self.z, ez + 0.014, ez + 0.024)) * self.front
            self.add(dz=-amount * 0.0022 * upd)

    def do_eye_wide(self, amount=1.0, side=0.0):
        for idx, (ex, ez) in enumerate((EYE_R, EYE_L)):
            if side > 0 and idx == 0: continue
            if side < 0 and idx == 1: continue
            w = self._ell(ex, ez, 0.021, 0.012) * self.front
            self.add(dz=amount * (self.z - ez) * 0.30 * w, dx=amount * (self.x - ex) * 0.06 * w)
            # upper lid lifts a little
            up = gauss(self.x - ex, 0.0, 0.016) * gauss(self.z, ez + 0.012, 0.007) * self.front
            self.add(dz=amount * 0.0022 * up)

    def do_squint(self, amount=1.0, side=0.0):
        for idx, (ex, ez) in enumerate((EYE_R, EYE_L)):
            if side > 0 and idx == 0: continue
            if side < 0 and idx == 1: continue
            # raise lower lid, lower upper lid slightly
            low = gauss(self.x - ex, 0.0, 0.018) * gauss(self.z, ez - 0.008, 0.007) * self.front
            up = gauss(self.x - ex, 0.0, 0.018) * gauss(self.z, ez + 0.008, 0.006) * self.front
            self.add(dz=amount * 0.0038 * low, dx=amount * (self.x - ex) * 0.05 * low)
            self.add(dz=-amount * 0.0018 * up)
            ck = gauss(self.x - (ex + (0.010 if idx == 1 else -0.010)), 0.0, 0.022) * gauss(self.z, ez - 0.024, 0.016) * self.front * self.skin
            self.add(dz=amount * 0.0032 * ck, dx=amount * (0.0012 if idx == 1 else -0.0012) * ck)

    def do_gaze(self, dx=0.0, dz=0.0):
        for (ex, ez) in (EYE_R, EYE_L):
            w = self._ell(ex, ez, 0.0135, 0.0085) * self.front
            self.add(dx=dx * w, dz=dz * w)

    def do_brows(self, dz=0.0, inner=0.0, outer=0.0, down_in=0.0, allup=0.0):
        for (bx, s) in ((BROW_R[0], -1), (BROW_L[0], 1)):
            arch = gauss(self.x, bx, 0.025) * gauss(self.z, 1.793, 0.012) * self.front
            self.add(dz=(dz + allup) * arch, dx=-s * 0.0012 * arch * (1 if dz < 0 else 0))
            inn = gauss(self.x, bx - s * 0.017, 0.013) * gauss(self.z, 1.795, 0.010) * self.front
            out = gauss(self.x, bx + s * 0.018, 0.013) * gauss(self.z, 1.793, 0.010) * self.front
            self.add(dz=inner * inn + outer * out)
            self.delta[:, 0] += -s * down_in * inn

    def do_sneer(self, amount=1.0, side=0.0):
        for idx, s in ((0, -1), (1, 1)):
            if side > 0 and idx == 0: continue
            if side < 0 and idx == 1: continue
            w = gauss(self.x, NOSE[0] + s * 0.014, 0.010) * gauss(self.z, 1.713, 0.010) * self.front
            self.add(dz=amount * 0.0045 * w, dx=amount * s * 0.0025 * w, dy=-amount * 0.0015 * w)

    def do_lip_side_down(self, amount=1.0, side=1.0):
        w = ss(side * self.dx, 0.004, 0.026) * self.lip_lower
        self.add(dz=-amount * 0.0065 * w, dx=side * amount * 0.0020 * w, dy=amount * 0.0010 * w)

    def do_mouth_shrug(self, amount=1.0):
        w = self._ell(MOUTH[0], MOUTH[1] - 0.006, 0.046, 0.024) * self.front
        self.add(dz=amount * 0.0045 * w, dy=amount * 0.0025 * w, dx=-amount * 0.05 * self.dx * w)

    def do_dimple(self, amount=1.0, side=1.0):
        w = gauss(self.x, MOUTH[0] + side * 0.039, 0.013) * gauss(self.z, MOUTH[1] + 0.004, 0.014) * self.front
        self.add(dx=side * amount * 0.0045 * w, dz=amount * 0.0030 * w, dy=amount * 0.0025 * w)

    def do_cheek_lift(self, amount=1.0, side=0.0):
        for idx, s in ((0, -1), (1, 1)):
            if side > 0 and idx == 0: continue
            if side < 0 and idx == 1: continue
            w = gauss(self.x, 0.035 * s, 0.026) * gauss(self.z, 1.727, 0.024) * self.front * self.skin
            self.add(dz=amount * 0.0048 * w, dx=amount * s * 0.0022 * w)
            # narrow the lower eye rim
            ex = EYE_L[0] if s > 0 else EYE_R[0]
            lw = gauss(self.x - ex, 0.0, 0.017) * gauss(self.z, EYE_L[1] - 0.008, 0.006) * self.front
            self.add(dz=amount * 0.0018 * lw)

    def finish(self, amount=1.0):
        d = self.delta * amount
        d[np.abs(d) < 1e-7] = 0.0
        return d


def build_deltas(pts, colors):
    """Return {shape_key_name: (N,3) float deltas} for base + aliases."""
    F = FaceDeformer(pts, colors)
    D = {}

    def reset():
        return FaceDeformer(pts, colors)

    def save(name, f, amount=1.0):
        D[name] = f.finish(amount)

    # ---------------- base expression targets (24) ----------------
    f = reset(); f.do_blink(1.0); save("blink", f)
    f = reset(); f.do_smile(1.0); f.do_cheek_lift(0.5); f.do_eye_wide(0.0); f.do_squint(0.30); f.do_brows(allup=0.0030); save("happy", f)
    f = reset(); f.do_frown(1.0); f.do_brows(inner=0.0, dz=-0.0015); f.do_gaze(dz=-0.0020); save("sad", f)
    f = reset(); f.do_brows(dz=-0.0065, down_in=0.0035); f.do_sneer(0.8); f.do_frown(0.35, side=1.0); f.do_frown(0.35, side=-1.0); f.do_pucker(0.20); f.do_squint(0.45); save("angry", f)
    f = reset(); f.do_jaw(0.72); f.do_funnel(0.5); f.do_eye_wide(1.0); f.do_brows(allup=0.0085); save("surprised", f)
    f = reset(); f.do_smile(1.0); save("smile", f)
    f = reset(); f.do_frown(1.0); save("frown", f)
    f = reset(); f.do_jaw(1.0); save("jawOpen", f)
    f = reset(); f.do_wide(1.0); save("mouthWide", f)
    f = reset(); f.do_pucker(0.75); f.add(dz=0.35 * (F.z - MOUTH[1]) * F.mouth * 0) if False else None
    f2 = reset(); f2.do_pucker(0.70); f2.add(dz=0.55 * (F.z - MOUTH[1]) * F.mouth * 0 + 0.0); save("mouthRound", f2)
    f = reset(); f.do_pucker(1.1); save("mouthPucker", f)
    f = reset(); f.do_smile(1.0); save("mouthSmile", f)
    f = reset(); f.do_brows(allup=0.0080); save("eyebrowsUp", f)
    f = reset(); f.do_brows(dz=-0.0065, down_in=0.0035); save("eyebrowsDown", f)
    f = reset(); f.do_gaze(dx=0.0045, dz=0.0); save("eyesLeft", f)
    f = reset(); f.do_gaze(dx=-0.0045, dz=0.0); save("eyesRight", f)
    f = reset(); f.do_gaze(dx=0.0, dz=0.0038); save("lookUp", f)
    f = reset(); f.do_gaze(dx=0.0, dz=-0.0038); save("lookDown", f)
    f = reset(); f.do_jaw(0.88); f.do_wide(0.35); save("viseme_AA", f)
    f = reset(); f.do_jaw(0.30); f.do_wide(1.0); save("viseme_E", f)
    f = reset(); f.do_jaw(0.18); f.do_wide(0.85); f.do_smile(0.20); save("viseme_I", f)
    f = reset(); f.do_jaw(0.50); f.do_pucker(0.75); f.do_funnel(0.25); save("viseme_O", f)
    f = reset(); f.do_jaw(0.24); f.do_pucker(1.15); save("viseme_U", f)
    D["viseme_rest"] = np.zeros((len(pts), 3))

    # ---------------- additional real base targets used by aliases ----------------
    f = reset(); f.do_smile(1.0, side=1.0); save("mouthSmileLeft", f)
    f = reset(); f.do_smile(1.0, side=-1.0); save("mouthSmileRight", f)
    f = reset(); f.do_frown(1.0, side=1.0); save("mouthFrownLeft", f)
    f = reset(); f.do_frown(1.0, side=-1.0); save("mouthFrownRight", f)
    f = reset(); f.do_cheek_lift(1.0, side=1.0); save("cheekSquintLeft", f)
    f = reset(); f.do_cheek_lift(1.0, side=-1.0); save("cheekSquintRight", f)
    f = reset(); f.do_squint(1.0, side=1.0); save("eyeSquintLeft", f)
    f = reset(); f.do_squint(1.0, side=-1.0); save("eyeSquintRight", f)
    f = reset(); f.do_brows(inner=0.0070); save("browInnerUp", f)
    f = reset(); f.do_brows(down_in=0.0050, dz=-0.0030); save("browDown", f)
    f = reset(); f.do_brows(down_in=0.0065, dz=-0.0055); f.delta[:, 0] *= ss(F.x, -0.004, -0.020) if False else 1.0
    # left/right halves of brow-down
    d = np.zeros((F.n, 3))
    for (bx, s) in ((BROW_R[0], -1), (BROW_L[0], 1)):
        w = gauss(F.x, bx, 0.026) * gauss(F.z, 1.793, 0.012) * F.front
        inn = gauss(F.x, bx - s * 0.017, 0.013) * gauss(F.z, 1.795, 0.010) * F.front
        d[:, 2] += (-0.0065 * w + 0.0 * inn)
        d[:, 0] += -s * 0.0035 * inn
        D["browDownLeft" if s > 0 else "browDownRight"] = d.copy() if False else np.zeros((F.n, 3))
    # per-side brow down (real single-side delta)
    for side_name, s in (("browDownLeft", 1), ("browDownRight", -1)):
        g = reset()
        bx = BROW_L[0] if s > 0 else BROW_R[0]
        arch = gauss(g.x, bx, 0.026) * gauss(g.z, 1.793, 0.012) * g.front
        inn = gauss(g.x, bx - s * 0.017, 0.013) * gauss(g.z, 1.795, 0.010) * g.front
        g.add(dz=-0.0065 * arch, dx=-s * 0.0035 * inn)
        save(side_name, g)
    for side_name, s in (("browOuterUpLeft", 1), ("browOuterUpRight", -1)):
        g = reset(); g.do_brows(outer=0.0)
        bx = BROW_L[0] if s > 0 else BROW_R[0]
        out = gauss(g.x, bx + s * 0.018, 0.014) * gauss(g.z, 1.793, 0.011) * g.front
        g.add(dz=0.0065 * out)
        save(side_name, g)
    f = reset(); f.do_sneer(1.0, side=1.0); save("noseSneerLeft", f)
    f = reset(); f.do_sneer(1.0, side=-1.0); save("noseSneerRight", f)
    f = reset(); f.do_eye_wide(1.0); save("eyeWide", f)
    f = reset(); f.do_eye_wide(1.0, side=1.0); save("eyeWideLeft", f)
    f = reset(); f.do_eye_wide(1.0, side=-1.0); save("eyeWideRight", f)
    f = reset(); f.do_funnel(1.0); save("mouthFunnel", f)
    f = reset(); f.do_lip_side_down(1.0, 1.0); save("mouthLowerDownLeft", f)
    f = reset(); f.do_lip_side_down(1.0, -1.0); save("mouthLowerDownRight", f)
    f = reset(); f.do_mouth_shrug(1.0); save("mouthShrugLower", f)
    f = reset(); f.do_dimple(1.0, 1.0); save("mouthDimpleLeft", f)
    f = reset(); f.do_gaze(dx=0.0010, dz=-0.0042); save("eyeLookDownLeft", f)
    f = reset(); f.do_gaze(dx=-0.0010, dz=-0.0042); save("eyeLookDownRight", f)

    # ---------------- pure aliases: exact copies of real deltas ----------------
    aliases = {
        "relaxed": "viseme_rest",
        "joy": "happy",
        "sorrow": "sad",
        "anger": "angry",
        "surprise": "surprised",
    }
    # relaxed must be a real (small) delta rather than a no-op
    g = reset(); g.add(dz=-0.0012 * g.mouth * (0.4 + np.abs(g.dx) / 0.03), dy=0.0008 * g.lips)
    for (bx, s) in ((BROW_R[0], -1), (BROW_L[0], 1)):
        arch = gauss(g.x, bx, 0.025) * gauss(g.z, 1.793, 0.012) * g.front
        g.add(dz=-0.0008 * arch)
    # keep relaxed tiny but strictly non-zero
    D["relaxed"] = g.finish(1.0)
    for a, b in aliases.items():
        if a in ("relaxed",): continue
        D[a] = D[b].copy()
    # playful = composite smirk (real combination)
    D["playful"] = (0.62 * D["happy"] + 0.55 * D["mouthSmileLeft"] + 0.45 * D["eyeSquintRight"] + 0.35 * D["cheekSquintLeft"] + 0.30 * D["browOuterUpLeft"]).copy()
    # Runtime config drives both baseline and ARKit names simultaneously.  The
    # alias layer is therefore real but damped so additive runtime weights do
    # not triple-drive the same smile/brow displacement.
    ALIAS_KEYS = ["relaxed", "joy", "mouthSmileLeft", "mouthSmileRight", "cheekSquintLeft", "cheekSquintRight",
                  "eyeSquintLeft", "eyeSquintRight", "browInnerUp", "sorrow", "mouthFrownLeft", "mouthFrownRight",
                  "eyeLookDownLeft", "eyeLookDownRight", "mouthShrugLower", "mouthLowerDownLeft", "mouthLowerDownRight",
                  "anger", "browDown", "browDownLeft", "browDownRight", "noseSneerLeft", "noseSneerRight", "surprise",
                  "eyeWide", "eyeWideLeft", "eyeWideRight", "browOuterUpLeft", "browOuterUpRight", "mouthFunnel", "mouthFrown",
                  "mouthDimpleLeft", "playful"]
    ALIAS_SCALE = 0.22
    # Runtime config adds several baseline shapes for one expression (e.g.
    # happy = happy .95 + smile .85 + mouthSmile .85 + ...).  Baseline targets
    # are therefore authored at a calm per-channel amplitude so their additive
    # runtime sum lands in a natural range rather than over-driving the face.
    EXPR_CALM = 0.42
    for k in ("happy", "smile", "mouthSmile", "sad", "frown", "angry", "surprised"):
        D[k] = D[k] * EXPR_CALM
    for k in ("jawOpen", "mouthWide", "mouthRound", "mouthPucker", "mouthFunnel",
              "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U",
              "mouthLowerDownLeft", "mouthLowerDownRight", "mouthShrugLower", "mouthDimpleLeft"):
        D[k] = D[k] * 0.50
    for k in ("eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "lookUp", "lookDown",
              "eyeWide", "eyeWideLeft", "eyeWideRight", "eyeSquintLeft", "eyeSquintRight",
              "cheekSquintLeft", "cheekSquintRight", "browInnerUp", "browDown", "browDownLeft",
              "browDownRight", "browOuterUpLeft", "browOuterUpRight", "noseSneerLeft", "noseSneerRight",
              "eyeLookDownLeft", "eyeLookDownRight"):
        D[k] = D[k] * 0.65
    # pure aliases copy the calmed baseline and are then damped again
    for a, b in (("joy", "happy"), ("sorrow", "sad"), ("anger", "angry"), ("surprise", "surprised")):
        D[a] = D[b].copy()
    D["mouthFrown"] = D["frown"].copy()
    for k in ALIAS_KEYS:
        D[k] = D[k] * (0.34 if k == "playful" else ALIAS_SCALE)
    return D


def build_shape_keys(mesh_obj, pts, colors):
    import bpy
    D = build_deltas(pts, colors)
    # Validated runtime contract: export ONLY the baseline 24 target names.
    # Extra ARKit-style alias deltas (computed above) are intentionally withheld
    # because runtime config drives both naming families additively, which
    # over-drives/tears the Flow r384 face.
    BASELINE = ["blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide", "mouthRound",
                "mouthPucker", "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "lookUp", "lookDown",
                "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U", "viseme_rest"]
    D = {k: D[k] for k in BASELINE}
    me = mesh_obj.data
    if me.shape_keys is None:
        mesh_obj.shape_key_add(name="Basis", from_mix=False)
    else:
        basis = me.shape_keys.key_blocks[0]; basis.name = "Basis"
    for name, delta in D.items():
        kb = mesh_obj.shape_key_add(name=name, from_mix=False)
        kb.value = 0.0
        if np.any(delta != 0.0):
            arr = np.array([v.co[:] for v in me.vertices], dtype=np.float64) + delta
            kb.data.foreach_set("co", arr.astype(np.float32).ravel())
    me.update()
    return D
