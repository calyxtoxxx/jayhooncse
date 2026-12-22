"""Shared authored-construction kit for the Phase 4 Candy rock-candy mountains.

Three unique mountain formations (Phase4_CandyRockCandyA/B/C) are assembled
from faceted quartz pillars, cleavage-topped crystal spires, frosting collars,
raised sugar veins and crystal shards over one grounded talus apron each.

Coordinates: X right, +Y front, Z up, origin at ground/base centre.  Ground
level is z = 0; every apron extends down to z = -8..-9.5 so the formations sit
firmly in terrain.  Only files prefixed candy_ridge_ / Phase4_CandyRockCandy
are written by this module.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
if str(BENCH) not in sys.path:
    sys.path.insert(0, str(BENCH))
import atlas_bench as B  # noqa: E402

PHASE = BENCH / "phase4"
B.SOURCES = PHASE / "sources"
B.RENDERS = PHASE / "renders"
for _p in (B.SOURCES, B.RENDERS, B.EXPORTS):
    _p.mkdir(parents=True, exist_ok=True)
TEXDIR = BENCH / "textures" / "phase4_candy_ridge"
PI, TAU = math.pi, math.tau
TILE_V = 15.0      # metres per vertical texture repeat (strata period)
TILE_U = 13.0      # metres per horizontal texture repeat


# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def mat_rock(name, stem, rough=0.58, coat=0.0, coat_rough=0.12, spec=0.5,
             emit_color=None, emit_strength=0.0, folder=TEXDIR):
    """Compact image-backed sugar/quartz/frosting material (JPEG basecolour)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    path = Path(folder) / f"{stem}.jpg"
    if not path.exists():
        raise FileNotFoundError(path)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = B._image(path)
    tex.location = (-620, 240)
    tex.interpolation = "Linear"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    mat.use_backface_culling = True
    mat["uv_tile"] = 1.0
    B.MATS[name] = mat
    B.UV_SCALE[name] = 1.0
    return mat


def mat_flat(name, color, rough=0.5, metal=0.0, emit_color=None, emit_strength=0.0,
             coat=0.0, coat_rough=0.1, spec=0.5, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = True
    mat["uv_tile"] = 1.0
    B.MATS[name] = mat
    B.UV_SCALE[name] = 1.0
    return mat


# ---------------------------------------------------------------------------
# Mesh accumulator
# ---------------------------------------------------------------------------
class Builder:
    """Accumulates flat-shaded faceted geometry with per-corner UVs and
    per-face material keys, then bakes it into named Blender objects."""

    def __init__(self):
        self.v = []
        self.f = []
        self.fm = []
        self.fuv = []
        self.fs = []

    def add_verts(self, pts):
        base = len(self.v)
        for p in pts:
            self.v.append((float(p[0]), float(p[1]), float(p[2])))
        return base

    def face(self, idx, mat, uvs=None, smooth=False):
        self.f.append(tuple(idx))
        self.fm.append(mat)
        self.fuv.append(uvs)
        self.fs.append(smooth)

    def tri_count(self):
        return sum(len(f) - 2 for f in self.f)

    def bake(self, name, M, coll="A_RockCandy", parent=None):
        if not self.f:
            return None
        keys = []
        for k in self.fm:
            if k not in keys:
                keys.append(k)
        kidx = {k: i for i, k in enumerate(keys)}
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for k in keys:
            me.materials.append(M[k])
        uv = me.uv_layers.new(name="UVMap")
        # from_pydata preserves face/loop order
        loop = 0
        for fi, poly in enumerate(me.polygons):
            poly.material_index = kidx[self.fm[fi]]
            poly.use_smooth = self.fs[fi]
            fu = self.fuv[fi]
            for ci in range(len(poly.loop_indices)):
                if fu is not None and ci < len(fu):
                    uv.data[loop + ci].uv = fu[ci]
                else:
                    vv = self.v[poly.vertices[ci]]
                    uv.data[loop + ci].uv = (vv[0] / TILE_U, vv[2] / TILE_V)
            loop += len(poly.loop_indices)
        me.update()
        me.validate(verbose=False)
        ob = bpy.data.objects.new(name, me)
        col = bpy.data.collections.get(coll)
        if col is None:
            col = bpy.data.collections.new(coll)
            bpy.context.scene.collection.children.link(col)
        col.objects.link(ob)
        root = bpy.data.objects.get(B.ASSET)
        if parent is not None:
            ob.parent = parent
        elif root is not None:
            ob.parent = root
        return ob


def setup_asset(name, seed):
    root = B.reset(name, seed=seed)
    root["atlas_benchmark"] = True
    root["phase4_candy_ridge"] = True
    return root


# ---------------------------------------------------------------------------
# Strata tables
# ---------------------------------------------------------------------------
def strata_mat(table, z):
    """Return the material key of a world-height stratified layer table
    [(thickness, key), ...] which repeats from the bottom of the formation."""
    total = sum(t for t, _ in table)
    zz = (z + 12.0) % total
    acc = 0.0
    for t, key in table:
        acc += t
        if zz <= acc:
            return key
    return table[-1][1]


def auto_bands(profile, z0, z1, table, rng, jitter=0.10):
    """One material per ring band, chosen by the band's mid world height."""
    keys = []
    prev = None
    for j in range(len(profile) - 1):
        tm = 0.5 * (profile[j][0] + profile[j + 1][0])
        z = z0 + (z1 - z0) * tm
        key = strata_mat(table, z)
        if key == prev and rng.random() < 0.45:
            # nudge to a neighbour layer for interlocking crystal strata
            key = table[(table.index(next(t for t in table if t[1] == key)) + 1) % len(table)][1]
        keys.append(key)
        prev = key
    return keys


# ---------------------------------------------------------------------------
# Faceted quartz pillar / spire
# ---------------------------------------------------------------------------
def make_pillar(mb, cfg, rng, table=None, mat_override=None):
    """Faceted crystal pillar.

    Required keys: base (x,y), z0, z1, rx, ry, n, profile, palette.
    z1 is the height of the top ring (trunc) or of the top ring before the
    apex rise (apex).  Returns a dict with top ring data for veins/frost caps.
    """
    bx, by = cfg["base"]
    z0, z1 = cfg.get("z0", -8.4), cfg["z1"]
    rx, ry = cfg["rx"], cfg["ry"]
    n = cfg["n"]
    profile = cfg["profile"]
    palette = cfg["palette"]
    lean = cfg.get("lean", (0.0, 0.0))
    twist = cfg.get("twist", 0.0)
    rot0 = cfg.get("rot", rng.uniform(0, TAU))
    irr = cfg.get("irregular", 0.16)
    wob = cfg.get("wobble", 0.0)
    uoff = cfg.get("uoff", rng.uniform(0, 4.0))
    top_style = cfg.get("top_style", "apex")
    tilt = cfg.get("tilt", (0.0, 0.0))
    apex_off = cfg.get("apex_off", (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)))
    rise = cfg.get("rise", 2.2 * min(rx, ry) / 4.0)
    band_keys = cfg.get("band_keys")

    # fixed irregular polygon shape (per side radial factor) + jitter in angle
    angs = []
    rfac = []
    for k in range(n):
        a = TAU * k / n + rng.uniform(-0.16, 0.16) * (TAU / n) * 0.6
        angs.append(a)
        rfac.append(max(0.62, 1.0 + rng.uniform(-irr, irr)))
    # a few strong flat cleavage facets
    for k in rng.sample(range(n), max(1, n // 4)):
        rfac[k] *= 0.88
    # prismatic fluting: alternating raised ridges and recessed flutes
    fl = cfg.get("flute", 0.0)
    if fl:
        for k in range(n):
            rfac[k] *= (1.0 + fl * 0.30) if k % 2 == 0 else (1.0 - fl)

    nb = len(profile) - 1
    if band_keys is None:
        if table is not None:
            band_keys = auto_bands(profile, z0, z1, table, rng)
        else:
            band_keys = [palette[(j // 2) % len(palette)] for j in range(nb)]
    tip_key = cfg.get("tip_mat", palette[-1])

    def radius_at(t):
        # interpolate profile
        for j in range(nb):
            t0, r0 = profile[j]
            t1, r1 = profile[j + 1]
            if t <= t1 or j == nb - 1:
                f = max(0.0, min(1.0, (t - t0) / max(1e-9, t1 - t0)))
                return r0 + (r1 - r0) * f
        return profile[-1][1]

    def center_at(t):
        f = cfg.get("lean_curve", 1.45)
        cx = bx + lean[0] * (t ** f) + wob * math.sin(t * 5.1 + 0.7)
        cy = by + lean[1] * (t ** f) + wob * math.cos(t * 4.3 + 0.2)
        return cx, cy

    rings = []      # list of list of Vector
    ring_uv = []    # list of list of u
    ring_u0 = uoff
    mean_perim = PI * (rx + ry)
    for j, (t, rsc) in enumerate(profile):
        zj = z0 + (z1 - z0) * t
        cx, cy = center_at(t)
        rot = rot0 + twist * t
        pts = []
        rj = cfg.get("ring_jag", 0.075)
        jag_z = cfg.get("z_jag", 0.26)
        for k in range(n):
            a = angs[k] + rot
            rr = rsc * rfac[k] * (1.0 + rng.uniform(-rj, rj))
            zz = zj + (rng.uniform(-jag_z, jag_z) if 0 < j < len(profile) - 1 else 0.0)
            pts.append(Vector((cx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr, zz)))
        rings.append(pts)
        u_span = mean_perim * (0.72 + 0.55 * rsc) / TILE_U
        ring_uv.append([ring_u0 + u_span * k / n for k in range(n)])
    # --- side bands
    base_idx = []
    for j in range(nb):
        a0 = mb.add_verts(rings[j])
        base_idx.append(a0)
    top_idx = mb.add_verts(rings[-1])
    base_idx.append(top_idx)
    for j in range(nb):
        z_lo = rings[j][0].z
        z_hi = rings[j + 1][0].z
        key = band_keys[j]
        fb = cfg.get("frost_bands", {})
        is_frost_band = j in fb
        if is_frost_band:
            key = fb[j]
        # split band into 2-3 sub-quads? keep 4-gon facets (rhombus cleavage)
        for k in range(n):
            k2 = (k + 1) % n
            i0 = base_idx[j] + k
            i1 = base_idx[j] + k2
            i2 = base_idx[j + 1] + k2
            i3 = base_idx[j + 1] + k
            u0, u1 = ring_uv[j][k], ring_uv[j][k2]
            u3, u2 = ring_uv[j + 1][k], ring_uv[j + 1][k2]
            # per-face material variation for interlocking strata (only when table-driven)
            fk = key
            if (not is_frost_band) and table is not None and cfg.get("vary", 0.14) > 0 and rng.random() < cfg.get("vary", 0.14):
                nk = rng.choice(palette)
                if nk != key:
                    fk = nk
            mb.face((i0, i1, i2, i3), fk, [(u0, z_lo / TILE_V), (u1, z_lo / TILE_V), (u2, z_hi / TILE_V), (u3, z_hi / TILE_V)])

    # --- bottom cap
    bc = sum(rings[0], Vector()) / n
    bi = mb.add_verts([bc])
    for k in range(n):
        k2 = (k + 1) % n
        mb.face((bi, base_idx[0] + k2, base_idx[0] + k), band_keys[0],
                [((bc.x + 0.0) / TILE_U, (bc.y) / TILE_U), (rings[0][k2].x / TILE_U, rings[0][k2].y / TILE_U), (rings[0][k].x / TILE_U, rings[0][k].y / TILE_U)])

    # --- top ring modification and caps
    tr = [p.copy() for p in rings[-1]]
    cx_t, cy_t = center_at(1.0)
    for k in range(n):
        a = math.atan2((tr[k].y - cy_t) / max(1e-6, ry), (tr[k].x - cx_t) / max(1e-6, rx))
        tr[k].z = z1 + tilt[0] * rx * math.cos(a) + tilt[1] * ry * math.sin(a)
    mb.v[top_idx:top_idx + n] = [(p.x, p.y, p.z) for p in tr]
    uz = [ring_uv[-1][k] for k in range(n)]
    apex_pt = None
    if top_style == "apex":
        apex_pt = Vector((cx_t + apex_off[0], cy_t + apex_off[1], z1 + rise + 0.18 * (tilt[0] * rx + tilt[1] * ry)))
        ai = mb.add_verts([apex_pt])
        uapex = 0.5 * (uz[0] + uz[-1])
        for k in range(n):
            k2 = (k + 1) % n
            mb.face((top_idx + k, top_idx + k2, ai), tip_key,
                    [(uz[k], tr[k].z / TILE_V), (uz[k2], tr[k2].z / TILE_V), (uapex, apex_pt.z / TILE_V)])
    elif top_style == "ridge":
        # broken knife-edge roof: two apex points offset along local Y
        c1 = Vector((cx_t + apex_off[0], cy_t + apex_off[1] + 0.45 * ry, z1 + rise + tilt[1] * ry * 0.6))
        c2 = Vector((cx_t - apex_off[0] * 0.5, cy_t - 0.45 * ry, z1 + rise * 0.62 - tilt[1] * ry * 0.5))
        i1 = mb.add_verts([c1, c2])
        ua = 0.5 * (uz[0] + uz[-1])
        # shared ridge edge: f_hi (toward +Y) and f_lo (toward -Y)
        k_hi = max(range(n), key=lambda k: tr[k].y)
        k_lo = max(range(n), key=lambda k: -tr[k].y)
        for k in range(n):
            k2 = (k + 1) % n
            near_hi = (k >= k_hi or k2 <= k_hi) if k_hi >= k_lo else not (k >= k_hi and k2 <= k_hi)
            if k == k_hi:
                mb.face((top_idx + k, top_idx + k2, i1 + 0), tip_key, [(uz[k], tr[k].z / TILE_V), (uz[k2] if k2 else ring_uv[-1][0] + 1.2, tr[k2].z / TILE_V), (ua, c1.z / TILE_V)])
            elif k == k_lo:
                mb.face((top_idx + k, top_idx + k2, i1 + 1), tip_key, [(uz[k], tr[k].z / TILE_V), (uz[k2], tr[k2].z / TILE_V), (ua, c2.z / TILE_V)])
            elif near_hi:
                mb.face((top_idx + k, top_idx + k2, i1 + 0), tip_key, [(uz[k], tr[k].z / TILE_V), (uz[k2], tr[k2].z / TILE_V), (ua, c1.z / TILE_V)])
            else:
                mb.face((top_idx + k, top_idx + k2, i1 + 1), tip_key, [(uz[k], tr[k].z / TILE_V), (uz[k2], tr[k2].z / TILE_V), (ua, c2.z / TILE_V)])
        apex_pt = c1
    else:
        # truncated / cleavage plane: slightly raised off-centre crown point
        cz = sum(p.z for p in tr) / n
        cap = Vector((cx_t + apex_off[0] * 0.35, cy_t + apex_off[1] * 0.35, cz + cfg.get("crown", 0.35)))
        ai = mb.add_verts([cap])
        uapex = 0.5 * (uz[0] + uz[-1])
        top_key = cfg.get("top_mat", tip_key)
        for k in range(n):
            k2 = (k + 1) % n
            mb.face((top_idx + k, top_idx + k2, ai), top_key,
                    [(uz[k], tr[k].z / TILE_V), (uz[k2], tr[k2].z / TILE_V), (uapex, czap_uv(cap, cz))])
        apex_pt = cap
    mean_top_z = sum(p.z for p in tr) / n
    return {
        "rings": rings, "top_ring": tr, "top_idx": top_idx, "center_top": Vector((cx_t, cy_t, mean_top_z)),
        "apex": apex_pt, "rfac": rfac, "angs": angs, "rot0": rot0, "twist": twist, "n": n,
        "rx": rx, "ry": ry, "center_at": center_at, "radius_at": radius_at, "profile": profile,
    }


def czap_uv(cap, cz):
    return (cz + (cap.z - cz) * 0.5) / TILE_V


# ---------------------------------------------------------------------------
# Frosting collars / caps (integrated: they wrap and intersect the ledge)
# ---------------------------------------------------------------------------
def make_frost(mb, cx, cy, z, rx, ry, rng, mat="frost_cream", lobes=7, drop=1.5,
               thick=1.3, n=18, skirt=1.10, phase=None, tilt=(0.0, 0.0), crown=0.45,
               uv_off=0.0, base_ring=True):
    """Scalloped icing/frosting pool that wraps a ledge or truncated crown.
    Bottom rim hangs in lobes (drips); upper rings dome to an off-centre peak.
    The centre is solid and overlaps the pillar, so nothing floats."""
    if phase is None:
        phase = rng.uniform(0, TAU)
    phase2 = rng.uniform(0, TAU)
    rot = rng.uniform(0, TAU)
    rings = []
    # (radius factor, height fraction, lobes-active)
    specs = [(skirt, 0.0, True), (skirt * 1.035, 0.16, True), (skirt * 0.985, 0.52, False),
             (0.76, 0.80, False), (0.44, 0.94, False)]
    for si, (rs, hf, active) in enumerate(specs):
        pts = []
        for k in range(n):
            a = TAU * k / n + rot + (0.055 * math.sin(3 * a + si) if si else 0.0)
            lob = 0.5 + 0.5 * math.sin(lobes * a + phase)
            rr = rs * (1.0 + 0.06 * math.sin(3 * a + phase2) + (0.085 * lob if active else 0.0))
            rr *= 1.0 + rng.uniform(-0.035, 0.035)
            x = cx + math.cos(a) * rx * rr
            y = cy + math.sin(a) * ry * rr
            if si == 0:
                zz = z - 0.28 - drop * (lob ** 1.9) - rng.uniform(0.0, 0.22)
            elif si == 1:
                zz = z + thick * hf * 0.75 - 0.30 * drop * (lob ** 2.2) + rng.uniform(-0.08, 0.08)
            else:
                zz = z + thick * hf + (tilt[0] * (x - cx) + tilt[1] * (y - cy)) * (0.25 + 0.30 * hf)
            pts.append(Vector((x, y, zz)))
        rings.append(pts)
    # apex: thick rounded dollop peak, slightly off-centre
    apex = Vector((cx + rng.uniform(-0.18, 0.18) * rx, cy + rng.uniform(-0.18, 0.18) * ry, z + thick + crown))
    rings.append([apex])
    u_span = PI * (rx + ry) / TILE_U
    zmid = z / TILE_V
    idx = [mb.add_verts(r) for r in rings]
    nsides = len(specs)
    for j in range(nsides - 1):
        for k in range(n):
            k2 = (k + 1) % n
            u0 = uv_off + u_span * k / n
            u1 = uv_off + u_span * (k + 1) / n
            v0 = rings[j][k].z / TILE_V
            v1 = rings[j][k2].z / TILE_V
            v2 = rings[j + 1][k2].z / TILE_V
            v3 = rings[j + 1][k].z / TILE_V
            mb.face((idx[j] + k, idx[j] + k2, idx[j + 1] + k2, idx[j + 1] + k), mat,
                    [(u0, v0), (u1, v1), (u1, v2), (u0, v3)])
    ua = uv_off + 0.5 * u_span
    for k in range(n):
        k2 = (k + 1) % n
        mb.face((idx[nsides - 1] + k, idx[nsides - 1] + k2, idx[nsides]), mat,
                [(uv_off + u_span * k / n, rings[nsides - 1][k].z / TILE_V), (uv_off + u_span * (k + 1) / n, rings[nsides - 1][k2].z / TILE_V), (ua, apex.z / TILE_V)])
    if base_ring:
        # close underside with a shallow inverted fan slightly recessed
        cb = Vector((cx, cy, z - 0.3 - drop * 0.35))
        ci = mb.add_verts([cb])
        for k in range(n):
            k2 = (k + 1) % n
            mb.face((ci, idx[0] + k2, idx[0] + k), mat,
                    [(uv_off + u_span * (k + 0.5) / n, zmid), (uv_off + u_span * (k + 1) / n, rings[0][k2].z / TILE_V), (uv_off + u_span * k / n, rings[0][k].z / TILE_V)])
    return apex


def pillar_z_at(info, t):
    prof = info["profile"]
    for j in range(len(prof) - 1):
        if prof[j][0] <= t <= prof[j + 1][0]:
            f = (t - prof[j][0]) / max(1e-9, prof[j + 1][0] - prof[j][0])
            za, zb = info["rings"][j][0].z, info["rings"][j + 1][0].z
            return za + (zb - za) * f
    return info["rings"][-1][0].z


def make_frost_drift(mb, cx, cy, z, rx, ry, rng, mat="frost_cream", a_center=0.0, arc=2.0,
                     grow=1.10, drop=1.4, thick=1.25, lobes=4, n=10, crown=0.25, uv_off=0.0):
    """Partial frosting drift wedged against one side of a pillar on a ledge.

    Unlike a full collar this is an asymmetric snow/frost pocket: it rises
    against the rock face and spills over the ledge in scalloped drips, so it
    never reads as a floating parasol.  Its inner radial rings are buried in
    the pillar (integrated, solid)."""
    # radial levels: (radius factor, height expression kind, weight)
    levels = [(0.68, "inner_top", 1.0), (0.90, "top", 0.94), (1.015, "shoulder", 0.64),
              (grow, "lip", 0.26), (grow * 0.965, "bottom", 0.0), (0.74, "inner_bottom", 0.0)]
    ph = rng.uniform(0, TAU)
    cols = []   # per level: list of Vector along arc
    for li, (rf, kind, hf) in enumerate(levels):
        pts = []
        for i in range(n):
            a = a_center - arc * 0.5 + arc * i / (n - 1)
            edge = math.sin(PI * i / (n - 1))  # 0 at arc ends, 1 at centre
            edge = max(0.0, edge) ** 0.6
            lob = 0.5 + 0.5 * math.sin(lobes * PI * i / (n - 1) * 1.6 + ph)
            rr = rf * (1.0 + (0.07 * lob + 0.05 * math.sin(2.3 * a + ph)) * edge * (1.0 if li >= 2 else 0.5))
            x = cx + math.cos(a) * rx * rr
            y = cy + math.sin(a) * ry * rr
            if kind == "inner_top":
                zz = z + thick + crown
            elif kind == "top":
                zz = z + thick * hf * (1.0 - 0.18 * (1 - edge))
            elif kind == "shoulder":
                zz = z + thick * hf + 0.12 * edge * thick
            elif kind == "lip":
                zz = z + thick * hf - 0.42 * drop * (lob ** 1.6) * edge
            elif kind == "bottom":
                zz = z - 0.22 - drop * (lob ** 1.8) * (0.25 + 0.75 * edge)
            else:
                zz = z - 0.38 - 0.35 * drop * edge
            pts.append(Vector((x, y, zz)))
        cols.append(pts)
    nl = len(levels)
    idx = [mb.add_verts(c) for c in cols]
    u_span = arc * PI * (rx + ry) * 0.5 / TILE_U
    for j in range(nl - 1):
        for i in range(n - 1):
            u0 = uv_off + u_span * i / (n - 1)
            u1 = uv_off + u_span * (i + 1) / (n - 1)
            v00 = cols[j][i].z / TILE_V
            v01 = cols[j][i + 1].z / TILE_V
            v11 = cols[j + 1][i + 1].z / TILE_V
            v10 = cols[j + 1][i].z / TILE_V
            mb.face((idx[j] + i, idx[j + 1] + i, idx[j + 1] + i + 1, idx[j] + i + 1), mat,
                    [(u0, v00), (u0, v10), (u1, v11), (u1, v01)])
    # end caps (buried at their inner edge in the pillar)
    for i, rev in ((0, False), (n - 1, True)):
        ids = [idx[j] + i for j in range(nl)]
        if rev:
            ids = ids[::-1]
        mb.face(tuple(ids), mat, None)


def frost_drift_on_ledge(mb, info, t_ledge, rng, mat="frost_cream", side_dx=0.0, side_dy=1.0,
                         arc=2.0, grow=1.11, drop=1.4, thick=1.3, lobes=4, n=10, crown=0.3):
    """Frost pocket perched on the ledge at profile fraction t_ledge, hugging
    the pillar face in direction (side_dx, side_dy)."""
    z = pillar_z_at(info, t_ledge)
    r = info["radius_at"](t_ledge)
    cx, cy = info["center_at"](t_ledge)
    rot = info["rot0"] + info["twist"] * t_ledge
    # outward face direction in the irregular polygon: strongest support
    best, ba = -9.0, 0.0
    for k in range(info["n"]):
        a = info["angs"][k] + rot + PI / info["n"]
        s = math.cos(a) * side_dx + math.sin(a) * side_dy
        if s > best:
            best, ba = s, a
    return make_frost_drift(mb, cx, cy, z, info["rx"] * r, info["ry"] * r, rng, mat=mat, a_center=ba,
                            arc=arc, grow=grow, drop=drop, thick=thick, lobes=lobes, n=n, crown=crown,
                            uv_off=rng.uniform(0, 2.0))


def frost_pool_on_band(mb, info, rng, band_j, mat="frost_cream", skirt=0.97, drop=0.32, thick=0.8,
                       lobes=5, n=20, crown=0.3, inset=0.90):
    """Thick pillowy icing mound sitting *inside* the ledge at the top of band
    band_j (between ring band_j and band_j+1).  It is deliberately narrower
    than the shelf, so the rock shelf stays visible around it and it reads as
    snow lying on a real frosted stratum shelf rather than an overhanging rim."""
    j = min(band_j + 1, len(info["profile"]) - 1)
    t = info["profile"][j][0]
    r = info["radius_at"](t)
    cx, cy = info["center_at"](t)
    z = info["rings"][j][0].z
    return make_frost(mb, cx, cy, z, info["rx"] * r * inset, info["ry"] * r * inset, rng, mat=mat, lobes=lobes,
                      drop=drop, thick=thick, n=n, skirt=skirt, crown=crown, uv_off=rng.uniform(0, 2.0))


def frost_on_trunc(mb, info, rng, mat="frost_cream", scale=0.96, drop=0.9, thick=1.6, lobes=8, crown=0.5, n=20):
    """Frosting cap seated on a truncated pillar crown (integrated overhang)."""
    c = info["center_top"]
    r_top = info["profile"][-1][1]          # actual crown radius factor of the truncated ring
    return make_frost(mb, c.x, c.y, c.z - 0.05, info["rx"] * r_top * scale, info["ry"] * r_top * scale, rng,
                      mat=mat, lobes=lobes, drop=drop, thick=thick, n=n, crown=crown,
                      phase=rng.uniform(0, TAU))


def frost_on_ledge(mb, info, t_ledge, rng, mat="frost_cream", grow=1.16, drop=1.3, thick=0.95, lobes=7, n=18, crown=0.35):
    """Frosting shelf pooled on a pillar ledge at profile fraction t_ledge."""
    z = info["rings"][0][0].z
    z0 = info["rings"][0][0].z
    prof = info["profile"]
    r = info["radius_at"](t_ledge)
    cx, cy = info["center_at"](t_ledge)
    zt = (info["top_ring"][0].z)
    # recover world z at t from ring endpoints (monotonic profile)
    zl = None
    for j in range(len(prof) - 1):
        if prof[j][0] <= t_ledge <= prof[j + 1][0]:
            t0, t1 = prof[j][0], prof[j + 1][0]
            f = (t_ledge - t0) / max(1e-9, t1 - t0)
            za = info["rings"][j][0].z
            zl = za + (info["rings"][j + 1][0].z - za) * f
            break
    if zl is None:
        zl = zt
    return make_frost(mb, cx, cy, zl, info["rx"] * r * grow, info["ry"] * r * grow, rng,
                      mat=mat, lobes=lobes, drop=drop, thick=thick, n=n, crown=crown)


# ---------------------------------------------------------------------------
# Crystal shards (smaller faceted points around the base / drifts)
# ---------------------------------------------------------------------------
def make_shard(mb, base, direction, length, radius, sides, palette, rng, broken=False, uoff=0.0):
    axis = Vector(direction).normalized()
    base = Vector(base)
    ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    ts = [-0.10, 0.16, 0.42, 0.68, 0.90]
    rs = [0.68, 1.0, 0.93, 0.76, 0.48]
    rfac = [max(0.6, 1.0 + rng.uniform(-0.20, 0.20)) for _ in range(sides)]
    ph = rng.uniform(0, TAU)
    tw = rng.uniform(-0.25, 0.25)
    verts = []
    uvs = []
    perim = TAU * radius
    for j, (t, rr) in enumerate(zip(ts, rs)):
        c = base + axis * (length * t)
        for k in range(sides):
            a = ph + TAU * k / sides + tw * t
            radial = (u * math.cos(a) + v * math.sin(a)) * radius * rr * rfac[k]
            # slight bend
            ctr = c + (u * 0.10 + v * 0.04) * (length * t * t)
            verts.append(ctr + radial)
            uvs.append((uoff + perim * rr * k / sides / TILE_U, (base.z + length * t) / TILE_V))
    bi = mb.add_verts(verts)
    nr = len(ts)
    bands = []
    for j in range(nr - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            key = palette[min(len(palette) - 1, (j * len(palette)) // (nr - 1))]
            a0, a1 = bi + j * sides + k, bi + j * sides + k2
            b0, b1 = bi + (j + 1) * sides + k, bi + (j + 1) * sides + k2
            ua0 = uvs[j * sides + k]
            ua1 = (uvs[j * sides + k][0] + perim * rs[j] / sides / TILE_U, uvs[j * sides + k][1])
            ub0 = uvs[(j + 1) * sides + k]
            ub1 = (uvs[(j + 1) * sides + k][0] + perim * rs[j + 1] / sides / TILE_U, uvs[(j + 1) * sides + k][1])
            mb.face((a0, a1, b1, b0), key, [ua0, ua1, ub1, ub0])
    last = bi + (nr - 1) * sides
    if broken:
        # slanted cleavage cap
        top_pts = [verts[(nr - 1) * sides + k] for k in range(sides)]
        ctr = sum(top_pts, Vector()) / sides
        ai = mb.add_verts([ctr + axis * (0.06 * length)])
        for k in range(sides):
            mb.face((last + k, last + (k + 1) % sides, ai), palette[-1], None, smooth=False)
    else:
        tipc = base + axis * length + (u * 0.10 + v * 0.04) * length
        ai = mb.add_verts([tipc])
        for k in range(sides):
            k2 = (k + 1) % sides
            mb.face((last + k, last + k2, ai), palette[-1], None, smooth=False)
    # bottom cap (kept closed)
    c0 = base - axis * (length * 0.10)
    ci = mb.add_verts([c0])
    for k in range(sides):
        k2 = (k + 1) % sides
        mb.face((ci, bi + k2, bi + k), palette[0], None, smooth=False)


# ---------------------------------------------------------------------------
# Raised sugar seams / blush veins
# ---------------------------------------------------------------------------
def make_tube(mb, pts, radius, sides, mat, taper=True, rng=None, uoff=0.0):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    if n < 2:
        return
    rings = []
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == n - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t.normalize()
        ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u).normalized()
        rr = radius
        if taper:
            f = i / (n - 1)
            rr = radius * (0.55 + 0.45 * math.sin(PI * min(1.0, max(0.0, f * 0.92 + 0.06))))
        ring = []
        for k in range(sides):
            a = TAU * k / sides + 0.4
            ring.append(p + (u * math.cos(a) + v * math.sin(a)) * rr)
        rings.append(ring)
    idx = [mb.add_verts(r) for r in rings]
    length_acc = 0.0
    for i in range(n - 1):
        seg = (pts[i + 1] - pts[i]).length
        for k in range(sides):
            k2 = (k + 1) % sides
            u0 = uoff + k / sides * 0.35
            u1 = uoff + (k + 1) / sides * 0.35
            v0 = length_acc / TILE_V
            v1 = (length_acc + seg) / TILE_V
            mb.face((idx[i] + k, idx[i] + k2, idx[i + 1] + k2, idx[i + 1] + k), mat,
                    [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        length_acc += seg
    # caps
    ci0 = mb.add_verts([pts[0] - (pts[1] - pts[0]).normalized() * radius * 0.3])
    ci1 = mb.add_verts([pts[-1] + (pts[-1] - pts[-2]).normalized() * radius * 0.35])
    for k in range(sides):
        k2 = (k + 1) % sides
        mb.face((ci0, idx[0] + k2, idx[0] + k), mat, None)
        mb.face((ci1, idx[-1] + k, idx[-1] + k2), mat, None)


def pillar_face_vein(mb, info, side_k, t_list, mat, radius=0.28, sides=5, out=1.035, stagger=0.0, jag=0.0, rng=None):
    """Polyline running down/up one face of a pillar (side_k) between profile t values."""
    prof = info["profile"]
    n = info["n"]
    pts = []
    for i, t in enumerate(t_list):
        # interpolate ring at t
        cxp = info["center_at"](t)
        r = info["radius_at"](t)
        rot = info["rot0"] + info["twist"] * t
        k = side_k
        a0 = info["angs"][k] + rot
        k2 = (k + 1) % n
        a1 = info["angs"][k2] + rot
        f = (i % 2 - 0.5) * stagger + (rng.uniform(-jag, jag) if rng else 0.0)
        p0 = Vector((cxp[0] + math.cos(a0) * info["rx"] * r * info["rfac"][k], cxp[1] + math.sin(a0) * info["ry"] * r * info["rfac"][k], 0))
        p1 = Vector((cxp[0] + math.cos(a1) * info["rx"] * r * info["rfac"][k2], cxp[1] + math.sin(a1) * info["ry"] * r * info["rfac"][k2], 0))
        pm = p0.lerp(p1, 0.5 + f)
        # push outward from pillar centre
        d = Vector((pm.x - cxp[0], pm.y - cxp[1], 0.0))
        if d.length > 1e-6:
            d.normalize()
        pm += d * 0.06
        # z at t
        zj = None
        for j in range(len(prof) - 1):
            if prof[j][0] <= t <= prof[j + 1][0]:
                fa = (t - prof[j][0]) / max(1e-9, prof[j + 1][0] - prof[j][0])
                za, zb = info["rings"][j][0].z, info["rings"][j + 1][0].z
                zj = za + (zb - za) * fa
                break
        if zj is None:
            zj = info["rings"][-1][0].z
        pts.append(Vector((pm.x, pm.y, zj)))
    make_tube(mb, pts, radius, sides, mat, rng=rng)


# ---------------------------------------------------------------------------
# Grounded talus apron / basal mound
# ---------------------------------------------------------------------------
def apron_height(x, y, cx, cy, ax, ay, ztop):
    s = math.sqrt(((x - cx) / ax) ** 2 + ((y - cy) / ay) ** 2)
    if s >= 0.96:
        return 0.2
    return ztop * ((1.0 - (s / 0.96) ** 1.55) ** 1.18)


def make_apron(mb, cfg, rng, table):
    cx, cy = cfg["center"]
    ax, ay = cfg["ax"], cfg["ay"]
    ztop, zbot = cfg["ztop"], cfg["zbot"]
    seg = cfg.get("seg", 44)
    palette = cfg["palette"]
    primary = cfg.get("primary", palette[0])
    # angular footprint modulation
    ph = [rng.uniform(0, TAU) for _ in range(5)]
    fmod = lambda a: 1.0 + 0.095 * math.sin(2 * a + ph[0]) + 0.07 * math.sin(3 * a + ph[1]) + 0.045 * math.sin(5 * a + ph[2])
    # radial spur ridges on the upper slope
    nr = cfg.get("ridges", 6)
    ra = sorted(rng.uniform(0, TAU) for _ in range(nr))
    ramp_ = [rng.uniform(1.2, 2.9) for _ in range(nr)]
    rsig = [rng.uniform(0.17, 0.33) for _ in range(nr)]
    rphase = rng.uniform(0, TAU)
    def angdiff(a, b):
        return (a - b + PI) % TAU - PI
    def ridge(a):
        return sum(amp * math.exp(-(angdiff(a, ra[j]) / sg) ** 2) for j, (amp, sg) in enumerate(zip(ramp_, rsig)))

    s_top = cfg.get("s_top", [0.0, 0.09, 0.18, 0.27, 0.36, 0.45, 0.54, 0.63, 0.72, 0.80, 0.87, 0.93])
    z_top_f = cfg.get("z_top_frac", [1.0, 0.975, 0.93, 0.875, 0.81, 0.73, 0.64, 0.54, 0.43, 0.32, 0.21, 0.105])
    # lip rings below/at ground
    s_extra = cfg.get("s_extra", [0.98, 1.03, 1.055, 1.015])
    z_extra = cfg.get("z_extra", [0.4, -2.6, -5.6, zbot])
    s_all = list(s_top) + s_extra
    zf_all = [ztop * f for f in z_top_f] + z_extra
    jit_ang = [rng.uniform(-0.28, 0.28) * (TAU / seg) for _ in range(seg)]
    rings = []
    for ri, (s, zf) in enumerate(zip(s_all, zf_all)):
        pts = []
        topw = max(0.0, 1.0 - s / 0.99)
        for k in range(seg):
            a = TAU * k / seg + jit_ang[k]
            a += 0.02 * math.sin(2 * a + rphase)
            fm = fmod(a)
            rr = s * fm * (1.0 + rng.uniform(-0.018, 0.018) * (1.0 if s < 1.0 else 0.4))
            x = cx + math.cos(a) * ax * rr
            y = cy + math.sin(a) * ay * rr
            if ri < len(s_top) - 1:
                z = zf + topw * (ridge(a) + rng.uniform(-0.6, 0.6) + 0.6 * math.sin(2 * a + rphase))
            elif ri == len(s_top) - 1:
                z = zf + rng.uniform(-0.3, 0.3)
            elif ri == len(s_top):
                z = zf + rng.uniform(-0.15, 0.25)
            else:
                z = zf + rng.uniform(-0.35, 0.2) if ri < len(s_all) - 1 else zbot
            pts.append(Vector((x, y, z)))
        rings.append(pts)
    idx = [mb.add_verts(r) for r in rings]
    perim = PI * (3 * (ax + ay) - math.sqrt((3 * ax + ay) * (ax + 3 * ay)))  # Ramanujan ellipse
    u_span = perim / TILE_U
    uoff = rng.uniform(0, 4.0)
    nrings = len(rings) - 1
    for j in range(nrings):
        is_skirt = j >= len(s_top) - 1
        for k in range(seg):
            k2 = (k + 1) % seg
            z_lo = rings[j][k].z
            z_hi = rings[j + 1][k].z
            zmid = 0.25 * (rings[j][k].z + rings[j][k2].z + rings[j + 1][k].z + rings[j + 1][k2].z)
            if is_skirt:
                key = primary
            else:
                key = strata_mat(table, zmid)
                if rng.random() < 0.16:
                    key = rng.choice(palette)
                # white frost-dust pockets near the foot
                if zmid < 3.5 and rng.random() < 0.10:
                    key = cfg.get("white_key", palette[-1])
            u0 = uoff + u_span * k / seg
            u1 = uoff + u_span * (k + 1) / seg
            # use actual z per corner for v so strata follow the rugged surface
            a0 = idx[j] + k
            a1 = idx[j] + k2
            b0 = idx[j + 1] + k
            b1 = idx[j + 1] + k2
            mb.face((a0, a1, b1, b0), key,
                    [(u0, rings[j][k].z / TILE_V), (u1, rings[j][k2].z / TILE_V), (u1, rings[j + 1][k2].z / TILE_V), (u0, rings[j + 1][k].z / TILE_V)])
    # bottom cap
    cb = mb.add_verts([Vector((cx, cy, zbot))])
    last = idx[-1]
    for k in range(seg):
        k2 = (k + 1) % seg
        mb.face((cb, last + k2, last + k), primary, None)
    return {"height": apron_height, "cx": cx, "cy": cy, "ax": ax, "ay": ay, "ztop": ztop, "zbot": zbot}


# ---------------------------------------------------------------------------
# Export / render
# ---------------------------------------------------------------------------
def finish(name, views, render_kwargs=None, tris_range=(15000, 45000), source_stats_hook=None):
    stats = B.asset_stats()
    print("SOURCE_STATS " + json.dumps(stats), flush=True)
    B.save_source(name)
    exp, glb = B.export_glb(name)
    exp["source_stats"] = stats
    exp["native_dimensions_m"] = {
        "width_x": exp["size_xyz"][0], "depth_y": exp["size_xyz"][1], "total_height_z": exp["size_xyz"][2],
        "height_above_ground": round(exp["bounds_blender_max"][2], 3),
        "buried_apron_depth": round(-exp["bounds_blender_min"][2], 3),
        "glb_width_x": exp["size_xyz"][0], "glb_height_up": exp["size_xyz"][2], "glb_depth": exp["size_xyz"][1],
    }
    exp["tri_budget_ok"] = tris_range[0] <= exp["triangles"] <= tris_range[1]
    exp["mat_budget_ok"] = len(exp["materials"]) <= 18
    exp["glb_budget_ok"] = exp["glb_bytes"] <= 5 * 1024 * 1024
    (B.SOURCES / f"{name}_stats.json").write_text(json.dumps(exp, indent=2), encoding="utf-8")
    print("EXPORT_STATS " + json.dumps(exp), flush=True)
    scene = bpy.context.scene
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    kw = dict(ground_color=(0.24, 0.30, 0.27), sun_color=(1.0, 0.86, 0.72), sun_energy=3.4,
              sky=(0.46, 0.54, 0.74), exposure=0.05, ground_z=-0.03, ground_size=420)
    if render_kwargs:
        kw.update(render_kwargs)
    B.stage_and_render(name, views, **kw)
    return exp
