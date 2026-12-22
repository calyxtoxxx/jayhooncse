"""Analytic smooth skin-weight solver for the single-shell Flow Sunghoon mesh.

The Flow base is one watertight shell in a stylised, already-posed stance (not a
T-pose) with the scepter fused into the gripping hand.  Blender's bone-heat
operator produces empty groups on this shell, so weights are solved here from
the fitted rest skeleton with region-aware smooth blending:
  * torso column  -> pelvis / spine / chest (z ramps)
  * neck & head   -> chest / neck / head
  * arms          -> inverse-distance blend along the fitted posed chains
  * hands         -> hand + 15 finger segments
  * legs          -> side-split thigh / shin / foot / toe chains
  * props         -> prop_scepter on the scepter tube outside the grip,
                     prop_crown on the crown cap above the hair line
All weights are normalised and limited to the 4 strongest influences.
"""
from __future__ import annotations
import math
import numpy as np

BONE_NAMES_ORDER = None


def clamp(x, a=0.0, b=1.0):
    return np.minimum(b, np.maximum(a, x))


def smoothstep(x, a, b):
    t = clamp((x - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)


def seg_dist(P, a, b):
    """Distance from points P (N,3) to segment a-b and closest parameter."""
    ab = b - a
    denom = float(np.dot(ab, ab)) + 1e-12
    t = clamp(((P - a) @ ab) / denom)
    q = a + t[:, None] * ab
    return np.linalg.norm(P - q, axis=1), t


class WeightSolver:
    def __init__(self, table, pts, colors=None, tri=None):
        self.table = table
        self.by_name = {e["name"]: e for e in table}
        self.pts = np.asarray(pts, dtype=np.float64)
        self.raw_x = self.pts[:, 0] - (-0.075)   # back to Flow raw X
        self.n = len(pts)
        self.colors = None if colors is None else np.asarray(colors, dtype=np.float64)
        self.tri = None if tri is None else np.asarray(tri, dtype=np.int64)
        # dense bone matrix per vertex
        self.names = [e["name"] for e in table if e["deform"]]
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.W = np.zeros((self.n, len(self.names)), dtype=np.float64)

    # ---------- geometric helper weights ----------
    def chain_weights(self, bone_names, power=4.0, eps=0.012):
        P = self.pts
        out = np.zeros((self.n, len(bone_names)))
        for j, nm in enumerate(bone_names):
            e = self.by_name[nm]
            d, _ = seg_dist(P, np.array(e["head"], dtype=float), np.array(e["tail"], dtype=float))
            out[:, j] = 1.0 / (d + eps) ** power
        out /= out.sum(axis=1, keepdims=True)
        return out

    def axial_chain(self, bone_names, joint_widths, allowed=None):
        """Piecewise weights along the nearest point on a bone polyline.

        Every vertex is assigned a longitudinal parameter u (metres from the
        chain start).  Adjacent bones cross-fade in a band of +-joint_width
        around each joint, so broad cloth (puffed sleeves, trouser legs) stays
        attached to the nearest limb segment instead of leaking weight to
        distal bones purely because it is bulky.
        """
        P = self.pts
        pts = [np.asarray(self.by_name[bone_names[0]]["head"], dtype=float)]
        for nm in bone_names:
            pts.append(np.asarray(self.by_name[nm]["tail"], dtype=float))
        cum = [0.0]
        for i in range(len(pts) - 1):
            cum.append(cum[-1] + float(np.linalg.norm(pts[i + 1] - pts[i])))
        best = np.full(self.n, 1e9)
        u = np.zeros(self.n)
        for i in range(len(pts) - 1):
            d, t = seg_dist(P, pts[i], pts[i + 1])
            if allowed is not None:
                d = np.where(allowed[:, i], d, 1e9)
            m = d < best
            best[m] = d[m]
            u[m] = cum[i] + t[m] * (cum[i + 1] - cum[i])
        K = len(bone_names)
        G = []
        for j in range(K - 1):
            w = joint_widths[j]
            # Joint transition needs both longitudinal position and radial
            # proximity to the joint.  Bulky cloth far from the joint (puffed
            # sleeves) clamps u at the joint but must not inherit distal weight.
            if j == 0:
                gate = 1.0   # proximal joint: axial position alone decides
            else:
                d_joint = np.linalg.norm(P - pts[j + 1], axis=1)
                gate = np.exp(-(d_joint / (w * 1.6)) ** 2)
            G.append(smoothstep(u, cum[j + 1] - w, cum[j + 1] + w) * gate)
        out = np.zeros((self.n, K))
        carry = np.ones(self.n)
        for i in range(K - 1):
            out[:, i] = carry * (1.0 - G[i])
            carry = carry * G[i]
        out[:, K - 1] = carry
        out = clamp(out)
        out /= out.sum(axis=1, keepdims=True)
        return out

    def components_excluding(self, cut_mask):
        """Connected components of the triangle graph after removing cut vertices."""
        n = self.n
        parent = np.arange(n, dtype=np.int64)
        active = ~cut_mask

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        for a, b, c in self.tri:
            ra, rb, rc = find(a), find(b), find(c)
            if ra != rb:
                parent[ra] = rb
            rc = find(c)
            if rb != rc:
                parent[rb] = rc
        roots = np.array([find(i) if active[i] else -1 for i in range(n)], dtype=np.int64)
        return roots

    def add(self, mask, bone_names, weights):
        """weights (N,K) or (K,) ; mask (N,)"""
        for j, nm in enumerate(bone_names):
            if nm not in self.idx:
                continue
            w = weights[:, j] if weights.ndim == 2 else np.full(self.n, weights[j])
            self.W[:, self.idx[nm]] += mask * w

    def set_exact(self, mask, vec):
        """Blend W toward exact one-hot/vector `vec` by mask."""
        v = np.asarray(vec, dtype=float)
        self.W *= (1.0 - mask)[:, None]
        for j, nm in enumerate(self.names):
            if v[j] != 0.0:
                self.W[:, j] += mask * v[j]

    def onehot(self, name):
        v = np.zeros(len(self.names)); v[self.idx[name]] = 1.0; return v

    def hand_weights(self, side, specs):
        """Anatomical palm/finger partition for a closed fist.

        The Flow hands are sculpted fists wrapped around props / the waist, so
        plain nearest-segment distance collapses onto one finger.  Instead the
        four stacked fingers are separated by their Z bands and each finger is
        split into three phalanges along the hand's longitudinal (X) axis.
        """
        xr = self.raw_x; z = self.pts[:, 2]
        n = self.n
        out = {("hand" + side): np.ones(n)}
        for fn in ("thumb", "index", "middle", "ring", "pinky"):
            for k in (1, 2, 3):
                out[f"{fn}.{k:02d}{side}"] = np.zeros(n)
        # band membership (softmax over Z centres)
        bands = []
        for fn, (zc, sigma, joints) in specs.items():
            bands.append(np.exp(-0.5 * ((z - zc) / sigma) ** 2))
        bands = np.array(bands)
        bands /= bands.sum(axis=0, keepdims=True) + 1e-12
        total_finger = np.zeros(n)
        for bi, (fn, (zc, sigma, joints)) in enumerate(specs.items()):
            root, j1, j2, tip = joints
            presence = smoothstep(root - xr, -0.002, 0.016)
            u = root - xr
            u1, u2 = root - j1, root - j2
            w1 = 1.0 - smoothstep(u, u1 - 0.006, u1 + 0.006)
            w2 = smoothstep(u, u1 - 0.006, u1 + 0.006) * (1.0 - smoothstep(u, u2 - 0.006, u2 + 0.006))
            w3 = smoothstep(u, u2 - 0.006, u2 + 0.006)
            fw = presence * bands[bi]
            total_finger += fw
            out[f"{fn}.01{side}"] += fw * w1
            out[f"{fn}.02{side}"] += fw * w2
            out[f"{fn}.03{side}"] += fw * w3
        out["hand" + side] = clamp(1.0 - total_finger, 0.0, 1.0)
        return out

    # ---------- solve ----------
    def solve(self):
        self._base_torso_neck_head()
        self._arms_and_hands()
        self._legs()
        self._props()
        # keep top 4, normalise
        order = np.argsort(-self.W, axis=1)[:, 4:]
        np.put_along_axis(self.W, order, 0.0, axis=1)
        s = self.W.sum(axis=1, keepdims=True)
        bad = s[:, 0] < 1e-9
        if bad.any():
            # fallback: nearest deform bone
            for i in np.where(bad)[0]:
                ds = []
                for nm in self.names:
                    e = self.by_name[nm]
                    d, _ = seg_dist(self.pts[i:i + 1], np.array(e["head"], float), np.array(e["tail"], float))
                    ds.append((d[0], nm))
                self.W[i, self.idx[min(ds)[1]]] = 1.0
            s = self.W.sum(axis=1, keepdims=True)
        self.W /= s
        return self.W

    def _base_torso_neck_head(self):
        xr = self.raw_x; y = self.pts[:, 1]; z = self.pts[:, 2]; x = self.pts[:, 0]
        n = self.n
        # torso vertical ramp: pelvis -> spine -> chest
        tp = 1.0 - smoothstep(z, 1.01, 1.15)
        ts = smoothstep(z, 1.01, 1.15) * (1.0 - smoothstep(z, 1.15, 1.31))
        tc = smoothstep(z, 1.15, 1.31)
        # lower hips: pelvis fully below 0.82, blend to legs above handled in _legs
        # neck / head ramp only for the central column and above the collar
        central = (1.0 - smoothstep(np.abs(x), 0.115, 0.15)) * smoothstep(z, 1.56, 1.61)
        tn = smoothstep(z, 1.585, 1.65) * (1.0 - smoothstep(z, 1.665, 1.72))
        th = smoothstep(z, 1.665, 1.72)
        # crown/hair top region is still head
        tp2 = tp * (1.0 - smoothstep(z, 1.56, 1.62))
        tw = tc * (1.0 - central) + (tc * central) * (1.0 - tn - th) * 0.0  # chest replaced below
        # For the central column, redistribute the chest share into chest/neck/head.
        w_pelvis = tp * (1.0 - smoothstep(z, 1.56, 1.62))
        w_spine = ts * (1.0 - smoothstep(z, 1.56, 1.62))
        w_chest = tc * (1.0 - central * (tn + th))
        w_neck = central * tn
        w_head = central * th
        self.W[:, self.idx["pelvis"]] += w_pelvis
        self.W[:, self.idx["spine"]] += w_spine
        self.W[:, self.idx["chest"]] += w_chest
        self.W[:, self.idx["neck"]] += w_neck
        self.W[:, self.idx["head"]] += w_head

    def _arms_and_hands(self):
        xr = self.raw_x; y = self.pts[:, 1]; z = self.pts[:, 2]; x = self.pts[:, 0]
        n = self.n
        # half-width of the torso column by height (Flow-raw X extends .075 each side)
        hx = np.interp(z, [0.80, 1.00, 1.10, 1.20, 1.30, 1.50, 1.58, 1.63], [0.20, 0.18, 0.135, 0.13, 0.155, 0.16, 0.135, 0.10])
        # ---- left arm (character left, +X) ----
        dl = xr - (0.075 + hx)                 # >0 outside torso on the left
        sl = smoothstep(dl, -0.015, 0.045) * smoothstep(z, 1.13, 1.22) * (1.0 - smoothstep(z, 1.60, 1.645))
        # left fist folded over the waist: explicit skin patch in front of the tunic
        handL_region = (1.0 - smoothstep(xr, 0.160, 0.180)) * smoothstep(z, 1.055, 1.075) * (1.0 - smoothstep(z, 1.225, 1.245)) * smoothstep(-y, 0.125, 0.150)
        if self.colors is not None:
            # Texture-sampled skin mask separates the resting hand from the
            # magenta/gold tunic it lies on top of (they touch in the film pose).
            R, G, B = self.colors[:, 0], self.colors[:, 1], self.colors[:, 2]
            skinlike = smoothstep(G - 0.50 * R, 0.0, 12.0) * smoothstep(R + G + B, 190.0, 260.0)
            handL_region = handL_region * skinlike
        # cuff/wrist transition belongs to forearm/hand chain (xraw .15-.24)
        armL = ["clavicle.L", "upper_arm.L", "forearm.L", "hand.L"]
        allowL = np.ones((n, 4), dtype=bool)
        allowL[(xr > 0.245) & (z > 1.315)] = [True, True, False, False]
        allowL[(xr > 0.245) & (z <= 1.315)] = [False, True, True, False]
        allowL[xr <= 0.245] = [False, True, True, True]
        wl = self.axial_chain(armL, [0.065, 0.085, 0.045], allowed=allowL)
        # hand+dactyl weights for the folded fist
        specs_L = {
            "thumb": (1.195, 0.012, (0.125, 0.092, 0.062, 0.036)),
            "index": (1.176, 0.011, (0.102, 0.080, 0.058, 0.034)),
            "middle": (1.149, 0.011, (0.102, 0.078, 0.055, 0.030)),
            "ring": (1.123, 0.011, (0.100, 0.078, 0.056, 0.034)),
            "pinky": (1.098, 0.010, (0.098, 0.080, 0.060, 0.043)),
        }
        wlh = self.hand_weights(".L", specs_L)
        # blend from cuff/forearm chain into hand bones based on region mask
        hl = smoothstep(handL_region, 0.25, 0.85)
        # apply left arm replacement: W = W*(1-sl) + sl*armweights
        self.W *= (1.0 - sl)[:, None]
        for j, nm in enumerate(armL):
            self.W[:, self.idx[nm]] += sl * wl[:, j]
        # explicit free-hand patch (fingertips rest on the tunic in the film pose)
        self.W *= (1.0 - hl)[:, None]
        for nm, v in wlh.items():
            self.W[:, self.idx[nm]] += hl * v
        # ---- right arm (character right, -X) ----
        dr = (0.075 - hx) - xr                  # >0 outside torso on the right
        sr = smoothstep(dr, -0.015, 0.045) * smoothstep(z, 1.16, 1.24) * (1.0 - smoothstep(z, 1.60, 1.645))
        handR_region = (1.0 - smoothstep(xr, -0.225, -0.205)) * smoothstep(z, 1.23, 1.245) * (1.0 - smoothstep(z, 1.392, 1.405)) * smoothstep(-y, 0.0, 0.035)
        armR = ["clavicle.R", "upper_arm.R", "forearm.R", "hand.R"]
        allowR = np.ones((n, 4), dtype=bool)
        allowR[(z > 1.33) & (xr > -0.26)] = [True, True, False, False]
        wr = self.axial_chain(armR, [0.065, 0.085, 0.045], allowed=allowR)
        specs_R = {
            "thumb": (1.380, 0.017, (-0.240, -0.262, -0.282, -0.296)),
            "index": (1.360, 0.011, (-0.268, -0.300, -0.332, -0.345)),
            "middle": (1.333, 0.010, (-0.268, -0.302, -0.336, -0.348)),
            "ring": (1.305, 0.010, (-0.266, -0.300, -0.334, -0.346)),
            "pinky": (1.279, 0.010, (-0.264, -0.296, -0.326, -0.338)),
        }
        wrh = self.hand_weights(".R", specs_R)
        hr = smoothstep(handR_region, 0.25, 0.85)
        self.W *= (1.0 - sr)[:, None]
        for j, nm in enumerate(armR):
            self.W[:, self.idx[nm]] += sr * wr[:, j]
        self.W *= (1.0 - hr)[:, None]
        for nm, v in wrh.items():
            self.W[:, self.idx[nm]] += hr * v
        self._arm_masks = (sl, sr, handL_region, handR_region)
        # store for props: after arm replacement scepter tube points have arm weights,
        # which _props overrides.

    def _legs(self):
        xr = self.raw_x; z = self.pts[:, 2]; x = self.pts[:, 0]
        n = self.n
        # below the crotch only; the coat hem/trousers transition is a pelvis ramp
        below = 1.0 - smoothstep(z, 0.86, 0.95)
        # soft left/right split centred on x' = 0.015 (gap between the legs)
        sideL = smoothstep(x, -0.01, 0.04)
        chainL = ["thigh.L", "shin.L", "foot.L", "toe.L"]
        chainR = ["thigh.R", "shin.R", "foot.R", "toe.R"]
        # power & eps tuned for trouser legs / boots; extra softness at knee & ankle
        wL = self.axial_chain(chainL, [0.070, 0.045, 0.030])
        wR = self.axial_chain(chainR, [0.070, 0.045, 0.030])
        # pelvis influence above z .82: (1-below) scales everything; below is pelvis weight
        # replace below share of W with leg weights, splitting by sideL
        self.W *= (1.0 - below)[:, None]
        for j, nm in enumerate(chainL):
            self.W[:, self.idx[nm]] += below * sideL * wL[:, j]
        for j, nm in enumerate(chainR):
            self.W[:, self.idx[nm]] += below * (1.0 - sideL) * wR[:, j]

    def _props(self):
        xr = self.raw_x; y = self.pts[:, 1]; z = self.pts[:, 2]; x = self.pts[:, 0]
        n = self.n
        # ---- scepter: graph-cut the fused shell at the gripping hand ----------
        # Removing the small grip core leaves the lower shaft and the ornament
        # head as graph components that belong entirely to the prop, so no
        # ornament island is left behind to stretch when the bone rotates.
        xs = np.where(z >= 1.0, -0.275 - 0.085 * (z - 1.0), -0.275 - 0.060 * (z - 1.0))
        ys = -0.100
        d = np.sqrt((xr - xs) ** 2 + (y - ys) ** 2)
        cut = (z > 1.232) & (z < 1.398) & (xr < -0.215) & (xr > -0.375) & (y < 0.02)
        cand = (d < 0.150) & (xr < -0.18) & (y < -0.020) & (z > 0.79) & (z < 1.870) & (xr > -0.46)
        comps = self.components_excluding(cut)
        scep = np.zeros(n, dtype=bool)
        self.scepter_components = []
        for r in set(int(comps[i]) for i in np.where(cand & ~cut)[0]):
            m = (comps == r)
            cnt = int(m.sum())
            cc = int((m & cand).sum())
            if cnt and cnt < 2000 and cc / cnt >= 0.60:
                bb = self.pts[m]
                # scepter pieces live to the character's right and forward
                if bb[:, 0].max() < -0.17 and bb[:, 2].min() > 0.78 and bb[:, 2].max() < 1.88 and bb[:, 1].max() < 0.16:
                    scep |= m
                    self.scepter_components.append({"root": r, "verts": cnt, "z": [float(bb[:, 2].min()), float(bb[:, 2].max())], "x": [float(bb[:, 0].min()), float(bb[:, 0].max())]})
        scep_f = scep.astype(float)
        self.set_exact(scep_f, self.onehot("prop_scepter"))
        self.scepter_mask = scep_f
        self.grip_cut = cut
        # ---- crown cap (welded above the hair line) ----
        crown_region = smoothstep(z, 1.868, 1.900)
        self.set_exact(crown_region, self.onehot("prop_crown"))
        self.crown_mask = crown_region
