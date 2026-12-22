"""Production builder for Jay from the Flow-derived Hunyuan r384 reconstruction.

Input : character-production/reconstruction/work/flow_base/jay_flow_r384_d90k_flow4096.glb
Output: character-production/flow-production/jay/jay_flow.blend + jay_flow.glb
        character-production/flow-production/jay/jay_flow_build_report.json

Run:
  blender -b --factory-startup -P build_jay_flow.py -- [--source <glb>] [--work-images-for-export]
"""
from __future__ import annotations
import bpy, sys, os, math, json, time, hashlib
import numpy as np
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC_DEFAULT = os.path.join(ROOT, "character-production", "reconstruction", "work", "jay_texture", "jay_flow_r384_face_final.glb")
BLEND_OUT = os.path.join(HERE, "jay_flow.blend")
GLB_OUT = os.path.join(HERE, "jay_flow.glb")
REPORT_OUT = os.path.join(HERE, "jay_flow_build_report.json")

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SRC = argv[argv.index("--source") + 1] if "--source" in argv else SRC_DEFAULT
FPS = 24
Z_SHIFT = 1.0  # Flow export is centred at z=0; place soles on z=0 like the authoritative rig.

# ---------------------------------------------------------------------------
# small numeric helpers (operate on numpy arrays of shape (N,))
# ---------------------------------------------------------------------------
def ss(x, a, b):
    """Smoothstep; a may be greater or smaller than b."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def gauss(x, c, s):
    return np.exp(-((x - c) / s) ** 2)

def gauss_p(x, c, s, p=4):
    return np.exp(-np.abs((x - c) / s) ** p)

# ---------------------------------------------------------------------------
# 1. import, flatten, floor align
# ---------------------------------------------------------------------------
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.unit_settings.system = "METRIC"
sc.unit_settings.scale_length = 1.0
bpy.ops.import_scene.gltf(filepath=SRC)
meshes = [o for o in sc.objects if o.type == "MESH"]
assert len(meshes) == 1, f"expected one reconstructed mesh, got {len(meshes)}"
mesh = meshes[0]
# Bake world transform into the mesh and detach from the GLB wrapper empty.
world_m = mesh.matrix_world.copy()
mesh.parent = None
mesh.matrix_world = Matrix.Identity(4)
mesh.data.transform(world_m)
for o in list(sc.objects):
    if o is not mesh:
        bpy.data.objects.remove(o, do_unlink=True)
mesh.name = "Jay_Flow"
mesh.data.name = "Jay_FlowMesh"
mesh.location = (0, 0, 0)
mesh.rotation_euler = (0, 0, 0)
mesh.scale = (1, 1, 1)
# Apply Z shift so floor is z=0 and keep original material, UVs and packed image.
mesh.data.transform(Matrix.Translation((0, 0, Z_SHIFT)))
mesh.data.update()
mat = mesh.data.materials[0]
mat.name = "Jay_Flow_Albedo"
for node in mat.node_tree.nodes:
    if node.bl_idname == "ShaderNodeTexImage" and node.image:
        node.image.name = "Jay_Flow_Albedo_4096"

NV = len(mesh.data.vertices)
co = np.empty(NV * 3, dtype=np.float32)
mesh.data.vertices.foreach_get("co", co)
co = co.reshape(-1, 3).astype(np.float64)
x, y, zf = co[:, 0], co[:, 1], co[:, 2]

# ---------------------------------------------------------------------------
# 2. skeleton fitted to the reconstructed rest pose (53 bones, original contract)
# ---------------------------------------------------------------------------
ARM_NAME = "Jay_Flow_Armature"
arm_data = bpy.data.armatures.new(ARM_NAME)
arm = bpy.data.objects.new(ARM_NAME, arm_data)
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")

# (name, head, tail, parent). Coordinates: metres, +Z up, -Y forward, +X = character LEFT.
core_defs = [
    ("root",    (0.0, 0.0, 0.0),        (0.0, 0.0, 0.12),        None),
    ("pelvis",  (0.0, -0.02, 0.905),    (0.0, -0.02, 1.000),     "root"),
    ("spine",   (0.0, -0.02, 1.000),    (0.0, -0.02, 1.190),     "pelvis"),
    ("chest",   (0.0, -0.015, 1.190),   (0.0, 0.0, 1.570),       "spine"),
    ("neck",    (0.0, 0.0, 1.570),      (0.0, -0.015, 1.690),    "chest"),
    ("head",    (0.0, -0.015, 1.690),   (0.0, -0.01, 1.950),     "neck"),
]
arm_defs = [
    ("clavicle.L",  (0.025, -0.015, 1.545), (0.190, 0.005, 1.550), "chest"),
    ("upper_arm.L", (0.190, 0.005, 1.550),  (0.275, 0.003, 1.208), "clavicle.L"),
    ("forearm.L",   (0.275, 0.003, 1.208),  (0.267, -0.060, 1.005), "upper_arm.L"),
    ("hand.L",      (0.267, -0.060, 1.005), (0.270, -0.062, 0.935), "forearm.L"),
    ("clavicle.R",  (-0.025, -0.015, 1.545), (-0.190, 0.005, 1.550), "chest"),
    ("upper_arm.R", (-0.190, 0.005, 1.550),  (-0.282, 0.003, 1.203), "clavicle.R"),
    ("forearm.R",   (-0.282, 0.003, 1.203),  (-0.268, -0.060, 1.008), "upper_arm.R"),
    ("hand.R",      (-0.268, -0.060, 1.008), (-0.270, -0.062, 0.935), "forearm.R"),
]
finger_bases_L = {
    "index":  [(0.272, -0.092, 0.945), (0.273, -0.094, 0.912), (0.272, -0.095, 0.881), (0.269, -0.094, 0.850)],
    "middle": [(0.273, -0.070, 0.940), (0.275, -0.070, 0.906), (0.273, -0.070, 0.873), (0.270, -0.069, 0.842)],
    "ring":   [(0.269, -0.048, 0.943), (0.270, -0.048, 0.912), (0.268, -0.048, 0.882), (0.265, -0.048, 0.852)],
    "pinky":  [(0.262, -0.028, 0.948), (0.262, -0.028, 0.921), (0.260, -0.028, 0.895), (0.257, -0.028, 0.868)],
    "thumb":  [(0.243, -0.077, 0.975), (0.234, -0.094, 0.957), (0.232, -0.108, 0.941), (0.238, -0.119, 0.930)],
}
def mirror(p):
    return (-p[0], p[1], p[2])
finger_chains = {"L": finger_bases_L, "R": {k: [mirror(p) for p in v] for k, v in finger_bases_L.items()}}
for side in ("L", "R"):
    for fname in ("thumb", "index", "middle", "ring", "pinky"):
        pts = finger_chains[side][fname]
        prev = f"hand.{side}"
        for j in range(3):
            bn = f"{fname}.0{j+1}.{side}"
            arm_defs.append((bn, pts[j], pts[j + 1], prev))
            prev = bn
leg_defs = [
    ("thigh.L", (0.105, -0.010, 0.905), (0.160, -0.015, 0.520), "pelvis"),
    ("shin.L",  (0.160, -0.015, 0.520), (0.200, -0.005, 0.105), "thigh.L"),
    ("foot.L",  (0.200, -0.005, 0.105), (0.205, -0.105, 0.040), "shin.L"),
    ("toe.L",   (0.205, -0.105, 0.040), (0.210, -0.235, 0.035), "foot.L"),
    ("thigh.R", (-0.105, -0.010, 0.905), (-0.140, -0.015, 0.520), "pelvis"),
    ("shin.R",  (-0.140, -0.015, 0.520), (-0.155, -0.005, 0.100), "thigh.R"),
    ("foot.R",  (-0.155, -0.005, 0.100), (-0.165, -0.105, 0.040), "shin.R"),
    ("toe.R",   (-0.165, -0.105, 0.040), (-0.175, -0.235, 0.035), "foot.R"),
]
prop_defs = [("prop_guitar", (0.0, 0.160, 0.985), (0.10, 0.160, 1.085), "chest")]
all_defs = core_defs + arm_defs + leg_defs + prop_defs
assert len(all_defs) == 53, len(all_defs)
for name, head, tail, parent in all_defs:
    b = arm_data.edit_bones.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    b.roll = 0.0
    b.use_deform = name not in ("root",)
    if parent:
        b.parent = arm_data.edit_bones[parent]
        b.use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")
arm_data.display_type = "OCTAHEDRAL"
arm.show_in_front = False
for pb in arm.pose.bones:
    pb.rotation_mode = "QUATERNION"
REST_ROT = {b.name: b.matrix_local.to_quaternion() for b in arm_data.bones}
REST_HEAD = {b.name: b.head_local.copy() for b in arm_data.bones}

# ---------------------------------------------------------------------------
# 3. deterministic, anatomy-aware smooth skin weights
# ---------------------------------------------------------------------------
# Guitar/back-accessory mask: guitar body behind the torso + neck/headstock rising
# diagonally behind the character's left shoulder. Strap remains on torso weights.
g_back = ss(y, 0.090, 0.105) * ss(zf, 0.545, 0.610) * (1.0 - ss(zf, 1.365, 1.425))
gline = 0.10 + np.maximum(0.0, (zf - 1.0) - 0.68) * 0.50
g_neck = ss(x, gline - 0.006, gline + 0.016) * ss(y, 0.036, 0.058) * ss(zf, 1.49, 1.56)
G = np.clip(np.maximum(g_back, g_neck), 0.0, 1.0)

# Arm region mask by lateral distance from the torso silhouette.
z_tab = [0.70, 0.85, 1.02, 1.05, 1.45, 1.55, 1.60, 1.64, 1.70]
inner_tab = [0.195, 0.197, 0.201, 0.201, 0.201, 0.188, 0.180, 0.178, 0.178]
inner = np.interp(zf, z_tab, inner_tab)
# Fades: above shoulder top, below the fingertips, and behind the arm (so guitar/back stays off arm bones).
arm_fade = (1.0 - ss(zf, 1.615, 1.675)) * ss(zf, 0.72, 0.79) * (1.0 - ss(y, 0.065, 0.100))
arm_ramp = 0.038
arm_m_L = ss(x, inner, inner + arm_ramp) * arm_fade
arm_m_R = ss(-x, inner, inner + arm_ramp) * arm_fade
arm_m = arm_m_L + arm_m_R

# Rigid gear islands: connected mesh islands whose centroid lies on the guitar/back gear are
# bound 100% to prop_guitar (no partial arm/torso bleed, so the instrument never stretches).
edge_arr = np.empty(len(mesh.data.edges) * 2, dtype=np.int32)
mesh.data.edges.foreach_get("vertices", edge_arr)
edge_arr = edge_arr.reshape(-1, 2)
uf = np.arange(NV, dtype=np.int32)
def uf_find(a):
    while uf[a] != a:
        uf[a] = uf[uf[a]]
        a = uf[a]
    return a
for a, b in edge_arr:
    ra = uf_find(int(a)); rb = uf_find(int(b))
    if ra != rb:
        uf[rb] = ra
roots = np.array([uf_find(i) for i in range(NV)], dtype=np.int32)
comp_ids, inv = np.unique(roots, return_inverse=True)
comp_n = np.bincount(inv)
comp_mean = np.stack([np.bincount(inv, weights=c) / comp_n for c in (x, y, zf)], axis=1)
comp_gear = ((comp_mean[:, 1] > 0.090) & (comp_mean[:, 2] < 1.46)) | ((comp_mean[:, 0] > 0.20) & (comp_mean[:, 1] > 0.060) & (comp_mean[:, 2] >= 1.46))
G_comp = comp_gear[inv].astype(np.float64)
G = np.clip(np.maximum(np.maximum(g_back, g_neck), G_comp), 0.0, 1.0)
# also keep arm mask off rigid gear vertices
arm_m_L *= (1.0 - G_comp); arm_m_R *= (1.0 - G_comp); arm_m = arm_m_L + arm_m_R
print("GEAR_COMPONENTS", int(comp_gear.sum()), "GEAR_VERTS", int(G_comp.sum()))

# fall(z, joint, halfwidth): 1 below joint, 0 above
def fall(zv, j, b):
    return ss(j + b - zv, 0.0, 2.0 * b)
def rise(zv, j, b):
    return ss(zv, j - b, j + b)

# ---- arm chain weights (per side)
arm_weights = {}
for side, sgn, elbow_z, wrist_z in (("L", 1.0, 1.208, 1.005), ("R", -1.0, 1.203, 1.008)):
    s_sh = 1.0 - rise(zf, 1.545, 0.060)           # 1 below the shoulder joint, fading to 0 above it
    f_el = fall(zf, elbow_z, 0.058)
    f_wr = fall(zf, wrist_z, 0.038)
    f_fi = fall(zf, 0.948, 0.040)
    w = {}
    w[f"upper_arm.{side}"] = s_sh * (1.0 - f_el)
    w[f"forearm.{side}"] = s_sh * f_el * (1.0 - f_wr)
    w[f"hand.{side}"] = s_sh * f_wr * (1.0 - f_fi)
    wfing = s_sh * f_wr * f_fi
    # pick finger chain by distance to its 3 segments (polyline distance)
    pts_side = finger_chains[side]
    P = np.stack([x, y, zf], axis=1)
    dists = {}
    for fname, pts in pts_side.items():
        dmin = np.full(NV, 1e6)
        for j in range(3):
            a = np.array(pts[j]); b = np.array(pts[j + 1])
            ab = b - a
            tt = np.clip(((P - a) @ ab) / (ab @ ab), 0.0, 1.0)
            proj = a + tt[:, None] * ab
            d = np.linalg.norm(P - proj, axis=1)
            dmin = np.minimum(dmin, d)
        dists[fname] = dmin
    D = np.stack([dists[f] for f in ("thumb", "index", "middle", "ring", "pinky")], axis=1)
    # soft-min finger assignment, sigma ~ 1.1 cm
    A = np.exp(-((D - D.min(axis=1, keepdims=True)) / 0.012) ** 2)
    A /= A.sum(axis=1, keepdims=True)
    for fi, fname in enumerate(("thumb", "index", "middle", "ring", "pinky")):
        pts = pts_side[fname]
        # joint transitions along each finger (index 0 is integrated into palm side)
        f1 = fall(zf, pts[1][2], 0.014)
        f2 = fall(zf, pts[2][2], 0.013)
        w[f"{fname}.01.{side}"] = wfing * A[:, fi] * (1.0 - f1)
        w[f"{fname}.02.{side}"] = wfing * A[:, fi] * f1 * (1.0 - f2)
        w[f"{fname}.03.{side}"] = wfing * A[:, fi] * f1 * f2
    arm_weights[side] = w

# ---- torso / head chain
up_spine = rise(zf, 1.000, 0.075)
up_chest = rise(zf, 1.190, 0.075)
up_neck = rise(zf, 1.600, 0.036)
up_head = rise(zf, 1.690, 0.055)
w_pelvis_chain = 1.0 - up_spine
w_spine = up_spine * (1.0 - up_chest)
w_chest = up_chest * (1.0 - up_neck)
w_neck = up_neck * (1.0 - up_head)
w_head = up_head
# clavicle share taken out of chest near shoulder tops
clav_frac = ss(np.abs(x), 0.035, 0.175) * rise(zf, 1.545, 0.095) * 0.62
w_clavL = w_chest * clav_frac * ss(x, -0.02, 0.02)
w_clavR = w_chest * clav_frac * (1.0 - ss(x, -0.02, 0.02))
w_chest = w_chest * (1.0 - clav_frac)

# ---- legs
legF = 1.0 - rise(zf, 0.920, 0.080)
# Keep the crotch seam with the pelvis, relax damping lower down where the legs separate.
damp = ss(np.abs(x), 0.015, 0.070)
lowrel = 1.0 - rise(zf, 0.845, 0.045)
legF = legF * (damp + (1.0 - damp) * lowrel)
sL = ss(x, -0.028, 0.028)
leg_weights = {}
for side, sgn, knee_z, ankle_z, toe_y in (("L", 1.0, 0.520, 0.105, -0.105), ("R", -1.0, 0.520, 0.100, -0.105)):
    sideF = sL if side == "L" else (1.0 - sL)
    f_knee = fall(zf, knee_z, 0.070)
    f_ankle = fall(zf, ankle_z, 0.045)
    f_toe = fall(y, toe_y, 0.052)             # 1 toward the toe (more negative y)
    w = {}
    w[f"thigh.{side}"] = legF * sideF * (1.0 - f_knee)
    w[f"shin.{side}"] = legF * sideF * f_knee * (1.0 - f_ankle)
    w[f"foot.{side}"] = legF * sideF * f_knee * f_ankle * (1.0 - f_toe)
    w[f"toe.{side}"] = legF * sideF * f_knee * f_ankle * f_toe
    leg_weights[side] = w

# ---- assemble
# torso base plus leg replacement: body = torso*(1-legF) + leg chain (leg chain sums to legF)
torso_weights = {"pelvis": w_pelvis_chain, "spine": w_spine, "chest": w_chest, "neck": w_neck, "head": w_head,
                 "clavicle.L": w_clavL, "clavicle.R": w_clavR}
body_weights = {nm: arr * (1.0 - legF) for nm, arr in torso_weights.items()}
for side in ("L", "R"):
    for nm, arr in leg_weights[side].items():
        body_weights[nm] = arr
W = {nm: arr * (1.0 - arm_m) for nm, arr in body_weights.items()}
for side, side_mask in (("L", arm_m_L), ("R", arm_m_R)):
    # s_sh is 1 below the shoulder joint, 0 above it; the residual (1-s_sh) stays with torso/clavicle.
    s_sh_side = 1.0 - rise(zf, 1.545, 0.060)
    for nm, arr in arm_weights[side].items():
        W[nm] = W.get(nm, np.zeros(NV)) + side_mask * arr
    for nm, arr in torso_weights.items():
        W[nm] = W.get(nm, np.zeros(NV)) + side_mask * (1.0 - s_sh_side) * arr
# guitar mask: override all
for nm in list(W.keys()):
    W[nm] = W[nm] * (1.0 - G)
W["prop_guitar"] = W.get("prop_guitar", np.zeros(NV)) + G

names = list(W.keys())
M = np.stack([W[n] for n in names], axis=1)
print("DEBUG_WEIGHT_SUMS", {k: round(float(W[k].sum()), 2) for k in ("pelvis", "chest", "upper_arm.L", "upper_arm.R", "forearm.R", "hand.R", "prop_guitar")})
print("DEBUG_ROWSUM", round(float(M.sum(axis=1).min()), 4), round(float(M.sum(axis=1).max()), 4))
M[M < 1e-4] = 0.0
# keep 4 strongest influences (glTF standard JOINTS_0/WEIGHTS_0)
order = np.argsort(M, axis=1)[:, -4:]
mask4 = np.zeros_like(M, dtype=bool)
rows = np.arange(NV)[:, None]
mask4[rows, order] = True
M = np.where(mask4, M, 0.0)
sums = M.sum(axis=1)
bad = np.where(sums < 1e-6)[0]
if len(bad):
    # fallback to pelvis (should never happen)
    M[bad, names.index("pelvis")] = 1.0
    sums = M.sum(axis=1)
M /= sums[:, None]
# clean tiny weights again and renormalise
M[M < 1e-4] = 0.0
M /= M.sum(axis=1, keepdims=True)
influence = (M > 0).sum(axis=1)

# write vertex groups
groups = {}
for nm in names:
    groups[nm] = mesh.vertex_groups.new(name=nm)
for vi in range(NV):
    nz = np.nonzero(M[vi])[0]
    for gi in nz:
        groups[names[gi]].add([vi], float(M[vi, gi]), "REPLACE")

mod = mesh.modifiers.new("Jay_Flow_Skin", "ARMATURE")
mod.object = arm
mod.use_vertex_groups = True
mesh.parent = arm
mesh.matrix_parent_inverse = Matrix.Identity(4)

# ---------------------------------------------------------------------------
# 4. facial shapes authored on the reconstructed surface
# ---------------------------------------------------------------------------
# Landmarks in final (floor=0) coordinates derived from orthographic probes of the Flow face.
EYE_L = (0.044, 1.8245); EYE_R = (-0.0435, 1.8240)
MOUTH_CX = 0.002; MOUTH_Z = 1.7455
BROW_L = (0.050, 1.8465); BROW_R = (-0.050, 1.8460)
YF = y  # Flow y unchanged
front = 1.0 - ss(YF, -0.112, -0.070)      # front-of-face falloff: 1 on the face, 0 toward ears/back hair

def g2(xv, zv, cx, cz, sx, sz):
    return np.exp(-((xv - cx) / sx) ** 2 - ((zv - cz) / sz) ** 2)

def eye_field(ex, ez, sx=0.026):
    return gauss_p(x, ex, sx, 4) * gauss(zf, ez, 0.018)

def smile_field(amount=1.0, corner_up=0.0075, corner_out=0.0040, cheek=0.0032):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for sgn, ex in ((1.0, 0.044), (-1.0, -0.040)):
        fx = gauss_p(x, MOUTH_CX + sgn * 0.041, 0.022, 3)
        fz = gauss(zf, MOUTH_Z, 0.017)
        w = fx * fz * front
        dz += corner_up * amount * w
        dx += sgn * corner_out * amount * w
        # cheek apple rises and pushes outward a touch
        cw = g2(x, zf, sgn * 0.063, 1.792, 0.030, 0.030) * front
        dz += cheek * amount * cw
        dx += sgn * cheek * 0.6 * amount * cw
        dy += -0.0008 * amount * cw
    # lower lids lift slightly (Duchenne)
    for ex, ez in (EYE_L, EYE_R):
        lw = gauss_p(x, ex, 0.025, 4) * gauss(zf, ez - 0.006, 0.004)
        dz += 0.0017 * amount * lw * front
    return dx, dy, dz

def frown_field(amount=1.0, down=0.0062, inner_up=0.0030):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for sgn in (1.0, -1.0):
        fx = gauss_p(x, MOUTH_CX + sgn * 0.041, 0.024, 3)
        fz = gauss(zf, MOUTH_Z, 0.020)
        w = fx * fz * front
        dz += -down * amount * w
        dx += -sgn * 0.0012 * amount * w
        # inner brow lifts, outer brow sinks
        bw = g2(x, zf, sgn * 0.026, 1.849, 0.024, 0.014) * front
        dz += inner_up * amount * bw
        cz = gauss(zf, 1.731, 0.009) * gauss_p(x, MOUTH_CX, 0.030, 2) * front
        dz += -0.0012 * amount * cz
    return dx, dy, dz

def brow_field(up=1.0, inner_bias=0.0):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for ex, sx in ((BROW_L[0], 1.0), (BROW_R[0], -1.0)):
        bw = gauss_p(x, ex, 0.040, 2.6) * gauss(zf, BROW_L[1], 0.014) * front
        dz += up * 0.0095 * bw
        # inner part of the brow (toward x=0)
        iw = g2(x, zf, sx * 0.022, BROW_L[1], 0.022, 0.014) * front
        dz += up * 0.0025 * iw
        dx += -sx * inner_bias * bw
    # forehead follows brows with a soft falloff
    fw = gauss_p(x, 0.0, 0.075, 4) * gauss(zf, 1.875, 0.040) * front
    dz += up * 0.0022 * fw
    return dx, dy, dz

def jaw_field(drop=0.022, back=0.0035, width=0.058, corner_out=0.0, ztop=0.003):
    """Lower face (lower lip, chin, jawline) rotates down/back as one regional block."""
    # 1 below the lip line, 0 above it; fades out at the jawline/neck
    lower = ss(MOUTH_Z + ztop, MOUTH_Z - 0.013, zf)
    lateral = gauss_p(x, MOUTH_CX, width, 4.0)
    jawline = ss(zf, 1.652, 1.700)
    w = lower * lateral * jawline * front
    dz = -drop * w
    dy = back * w
    dx = np.zeros(NV)
    if corner_out:
        # corners fan outward only around the lip line, less on chin
        cw = g2(x, zf, MOUTH_CX, MOUTH_Z - 0.006, 0.046, 0.014) * front * jawline
        dx = np.sign(x - MOUTH_CX) * corner_out * cw
    return dx, dy, dz

def lip_round_field(forward=0.006, inward=0.004, open=0.003, upper=0.001):
    """Orbicularis lip shaping: protrude mid/lower lip, draw corners toward centre."""
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    lip = gauss_p(x, MOUTH_CX, 0.034, 3.0) * gauss(zf, MOUTH_Z, 0.017) * front
    dy += -forward * lip
    dx += -(x - MOUTH_CX) / 0.034 * inward * lip
    # lower lip opens, upper lip lifts a little
    lw = gauss_p(x, MOUTH_CX, 0.030, 3.0) * gauss(zf, MOUTH_Z - 0.011, 0.010) * front
    uw = gauss_p(x, MOUTH_CX, 0.030, 3.0) * gauss(zf, MOUTH_Z + 0.010, 0.009) * front
    dz += -open * lw + upper * uw
    return dx, dy, dz

def combine(*parts):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for p in parts:
        dx += p[0]; dy += p[1]; dz += p[2]
    return dx, dy, dz

def scale(p, k):
    return p[0] * k, p[1] * k, p[2] * k

def blink_field(amount=1.0, top=0.0105, bottom=0.0028):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for ex, ez in (EYE_L, EYE_R):
        gx = gauss_p(x, ex, 0.024, 4.0) * front
        wtop = gauss(zf, ez + 0.0045, 0.0062)
        wbot = gauss_p(zf, ez - 0.0040, 0.0050, 4.0)
        dz += (-top * wtop + bottom * wbot) * gx * amount
        dy += -0.0018 * wtop * gx * amount
    return dx, dy, dz

def widen_eye_field(up=0.005, down=0.0015):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for ex, ez in (EYE_L, EYE_R):
        gx = gauss_p(x, ex, 0.025, 4.0) * front
        dz += (up * gauss(zf, ez + 0.006, 0.006) - down * gauss(zf, ez - 0.006, 0.005)) * gx
    return dx, dy, dz

def gaze_field(dxshift=0.0, dzshift=0.0, lid_up=0.0):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for ex, ez in (EYE_L, EYE_R):
        gx = gauss_p(x, ex, 0.026, 4.0) * front
        ew = gauss(zf, ez, 0.011) * gx
        dx += dxshift * ew
        dz += dzshift * ew
        dz += lid_up * gauss(zf, ez + 0.006, 0.005) * gx
    return dx, dy, dz

def brows_down_field(amount=1.0):
    dx = np.zeros(NV); dy = np.zeros(NV); dz = np.zeros(NV)
    for ex, sx in ((BROW_L[0], 1.0), (BROW_R[0], -1.0)):
        bw = gauss_p(x, ex, 0.040, 2.6) * gauss(zf, BROW_L[1], 0.014) * front
        dz += -0.0085 * amount * bw
        iw = g2(x, zf, sx * 0.024, BROW_L[1], 0.024, 0.014) * front
        dz += -0.0030 * amount * iw
        dx += -sx * 0.0018 * amount * iw
    # skin between brows bunches down
    gl = g2(x, zf, 0.0, 1.848, 0.030, 0.014) * front
    dz += -0.0022 * amount * gl
    return dx, dy, dz

morph_defs = {}
morph_defs["blink"] = blink_field(1.0)
morph_defs["happy"] = combine(smile_field(1.0), widen_eye_field(up=0.0, down=0.0), brow_field(up=0.25))
morph_defs["sad"] = combine(frown_field(1.0, down=0.0068, inner_up=0.0055), scale(brow_field(up=0.35), 1.0), scale(jaw_field(drop=0.0022, back=0.0, width=0.034), 1.0))
morph_defs["angry"] = combine(brows_down_field(1.0), frown_field(1.0, down=0.0040, inner_up=0.0), scale(lip_round_field(forward=0.002, inward=0.002, open=0.0, upper=0.0), 1.0))
morph_defs["surprised"] = combine(widen_eye_field(up=0.0060, down=0.0020), brow_field(up=1.1, inner_bias=0.0), jaw_field(drop=0.0125, back=0.0020, width=0.042), lip_round_field(forward=0.002, inward=0.003, open=0.0, upper=0.0005))
morph_defs["smile"] = smile_field(1.0)
morph_defs["frown"] = frown_field(1.0)
morph_defs["jawOpen"] = jaw_field(drop=0.0175, back=0.0030, width=0.048, corner_out=0.0005)
morph_defs["mouthWide"] = combine(smile_field(0.45, corner_up=0.0015, corner_out=0.0080, cheek=0.0015), lip_round_field(forward=0.0, inward=0.0, open=0.0008, upper=0.0))
morph_defs["mouthRound"] = lip_round_field(forward=0.0060, inward=0.0040, open=0.0035, upper=0.0012)
morph_defs["mouthPucker"] = combine(lip_round_field(forward=0.0080, inward=0.0060, open=0.0008, upper=0.0004), scale(smile_field(0.0), 0.0))
morph_defs["mouthSmile"] = smile_field(1.05, corner_up=0.0082, corner_out=0.0048, cheek=0.0036)
morph_defs["eyebrowsUp"] = brow_field(1.0, inner_bias=0.0)
morph_defs["eyebrowsDown"] = brows_down_field(1.0)
morph_defs["eyesLeft"] = gaze_field(dxshift=-0.0032, lid_up=0.0)
morph_defs["eyesRight"] = gaze_field(dxshift=0.0032, lid_up=0.0)
morph_defs["viseme_AA"] = combine(jaw_field(drop=0.0155, back=0.0026, width=0.046, corner_out=0.0007), lip_round_field(forward=0.0005, inward=0.0005, open=0.0012, upper=0.0010))
morph_defs["viseme_E"] = combine(jaw_field(drop=0.0095, back=0.0015, width=0.054, corner_out=0.0045), smile_field(0.35, corner_up=0.0022, corner_out=0.0020, cheek=0.0008), scale(lip_round_field(forward=0.0, inward=0.0, open=0.0010, upper=0.0010), 1.0))
morph_defs["viseme_I"] = combine(jaw_field(drop=0.0055, back=0.0010, width=0.052, corner_out=0.0040), smile_field(0.45, corner_up=0.0032, corner_out=0.0018, cheek=0.0012), scale(lip_round_field(forward=0.0, inward=0.0, open=0.0012, upper=0.0008), 1.0))
morph_defs["viseme_O"] = combine(jaw_field(drop=0.0135, back=0.0025, width=0.050), lip_round_field(forward=0.0050, inward=0.0050, open=0.0038, upper=0.0015))
morph_defs["viseme_U"] = combine(jaw_field(drop=0.0065, back=0.0010, width=0.048), lip_round_field(forward=0.0070, inward=0.0065, open=0.0012, upper=0.0006))
morph_defs["viseme_rest"] = lip_round_field(forward=0.0003, inward=0.0005, open=0.0005, upper=0.0)
morph_defs["lookUp"] = gaze_field(dxshift=0.0, dzshift=0.0022, lid_up=0.0018)
morph_defs["lookDown"] = combine(gaze_field(dxshift=0.0, dzshift=-0.0022, lid_up=0.0), widen_eye_field(up=0.0, down=0.0016))

BASE_MORPH_NAMES = ["blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide", "mouthRound",
                    "mouthPucker", "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "viseme_AA", "viseme_E",
                    "viseme_I", "viseme_O", "viseme_U", "viseme_rest", "lookUp", "lookDown"]
assert set(BASE_MORPH_NAMES) == set(morph_defs.keys())
# Runtime ARKit-style aliases considered during development. They are deliberately NOT exported:
# runtime-qa reproduced a critical double-drive (config.js drives both coarse and ARKit channels,
# and MorphController adds them), which tore/collapsed the face. Only the validated baseline 24
# morph targets are present in the GLB and blend; this map is retained for documentation only.
ALIAS_MAP_WITHHELD = {
    "relaxed": "viseme_rest", "joy": "happy",
    "mouthSmileLeft": "smile", "mouthSmileRight": "smile",
    "cheekSquintLeft": "happy", "cheekSquintRight": "happy",
    "eyeSquintLeft": "happy", "eyeSquintRight": "happy",
    "browInnerUp": "eyebrowsUp", "sorrow": "sad",
    "mouthFrown": "frown", "mouthFrownLeft": "frown", "mouthFrownRight": "frown",
    "eyeLookDownLeft": "lookDown", "eyeLookDownRight": "lookDown",
    "mouthShrugLower": "sad", "mouthLowerDownLeft": "jawOpen", "mouthLowerDownRight": "jawOpen",
    "anger": "angry", "browDown": "angry", "browDownLeft": "angry", "browDownRight": "angry",
    "noseSneerLeft": "angry", "noseSneerRight": "angry",
    "surprise": "surprised", "eyeWide": "surprised", "eyeWideLeft": "surprised", "eyeWideRight": "surprised",
    "browOuterUpLeft": "eyebrowsUp", "browOuterUpRight": "eyebrowsUp",
    "mouthFunnel": "mouthRound", "playful": "smile", "mouthDimpleLeft": "smile",
}
MORPH_NAMES = BASE_MORPH_NAMES  # baseline contract only; ARKit-only aliases are withheld (see above)
mesh.shape_key_add(name="Basis", from_mix=False)
morph_stats = {}
alias_stats = {}
base_co = co.copy()
for mn in MORPH_NAMES:
    src_morph = mn
    dx, dy, dz = morph_defs[src_morph]
    kb = mesh.shape_key_add(name=mn, from_mix=False)
    kb.value = 0.0
    newco = base_co + np.stack([dx, dy, dz], axis=1)
    kb.data.foreach_set("co", newco.astype(np.float32).ravel())
    mag = np.sqrt(dx * dx + dy * dy + dz * dz)
    moved = mag > 0.0002
    st = {"source": src_morph, "moved_vertices": int(moved.sum()), "max_displacement_m": round(float(mag.max()), 5),
          "mean_displacement_m": round(float(mag.mean()), 6),
          "bbox_min_xyz": [round(float(newco[moved, k].min()), 4) for k in range(3)] if moved.any() else None,
          "bbox_max_xyz": [round(float(newco[moved, k].max()), 4) for k in range(3)] if moved.any() else None}
    morph_stats[mn] = st

# ---------------------------------------------------------------------------
# 5. animation authoring
# ---------------------------------------------------------------------------
def q_axis(axis, deg):
    return Quaternion(Vector(axis).normalized(), math.radians(deg))

def world_quat(bone, rots):
    """rots: iterable of (world_axis, degrees), applied left-to-right as listed (first = outermost)."""
    Q = Quaternion((1, 0, 0, 0))
    for ax, deg in rots:
        Q = Q @ q_axis(ax, deg)
    R = REST_ROT[bone]
    return R.inverted() @ Q @ R

def world_loc(bone, vec):
    R = REST_ROT[bone]
    return R.inverted() @ Vector(vec)

def finger_curl(side, finger, deg):
    sgn = 1.0 if side == "L" else -1.0
    return [(0, 1, 0), sgn * deg]

def curl_all_fingers(side, deg, thumb=None):
    out = {}
    for fn in ("index", "middle", "ring", "pinky"):
        for j in (1, 2, 3):
            ax, a = finger_curl(side, fn, deg * (0.75 if j == 1 else 0.9 if j == 2 else 0.7))
            out[f"{fn}.0{j}.{side}"] = [(ax, a)]
    if thumb is not None:
        for j in (1, 2, 3):
            out[f"thumb.0{j}.{side}"] = [((1, 0, 0), -thumb * 0.85)]
    return out

# Animated deformation bones (root stays identity for in-place clips).
ANIM_BONES = [d[0] for d in all_defs if d[0] != "root"]
LOC_BONES = {"pelvis", "prop_guitar", "root"}

def fresh_pose():
    return {}, {}

def reset_pose():
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)

def apply_pose(rots, locs):
    reset_pose()
    for bn, rr in rots.items():
        if bn not in arm.pose.bones:
            raise KeyError(bn)
        arm.pose.bones[bn].rotation_quaternion = world_quat(bn, rr)
    for bn, vec in locs.items():
        arm.pose.bones[bn].location = world_loc(bn, vec)

def make_action(name, nframes, pose_fn, loop=False):
    """pose_fn(phase u in [0,1], frame f, cycle angle t) -> (rots dict, locs dict)."""
    if arm.animation_data is None:
        arm.animation_data_create()
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    try:
        if hasattr(arm.animation_data, "action_slot") and arm.animation_data.action_slot is None:
            slot = act.slots.new(id_type="OBJECT", name=arm.name)
            arm.animation_data.action_slot = slot
    except Exception as ex:
        print("slot setup note:", ex)
    # Start on frame 0 so the exported glTF sampler starts at t=0; loop clips duplicate
    # their first pose at frame nframes (inclusive) for an exact nframes/fps duration.
    last = nframes if loop else (nframes - 1)
    for f in range(0, last + 1):
        u = (f / nframes) if loop else (f / max(1, nframes - 1))
        t = u * math.tau
        rots, locs = pose_fn(u, f, t)
        # Gear must stay rigid with the chest: never rotate/translate prop_guitar relative to its parent.
        rots = {k: v for k, v in rots.items() if k != "prop_guitar"}
        locs = {k: v for k, v in locs.items() if k != "prop_guitar"}
        apply_pose(rots, locs)
        for bn in ANIM_BONES:
            pb = arm.pose.bones[bn]
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f, group=bn)
            if bn in LOC_BONES or bn in locs:
                pb.keyframe_insert(data_path="location", frame=f, group=bn)
    act.use_frame_range = True
    act.frame_start = 0
    act.frame_end = last
    # linear interpolation between the densely sampled keys (no overshoot, loop-perfect)
    try:
        fcs = []
        if hasattr(act, "fcurves") and len(act.fcurves):
            fcs = list(act.fcurves)
        else:
            for layer in act.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        fcs += list(bag.fcurves)
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    except Exception as ex:
        print("interpolation note:", ex)
    return act

# ---------- Idle: 72f (3 s) breathing loop
def pose_idle(u, f, t):
    b = math.sin(2 * t); s = math.sin(t); c = math.cos(t)
    rots = {
        "pelvis": [((0, 0, 1), 1.4 * s), ((1, 0, 0), 0.5 * b)],
        "spine": [((1, 0, 0), 0.9 + 0.9 * b), ((0, 0, 1), -0.8 * s)],
        "chest": [((1, 0, 0), -1.1 * b), ((0, 1, 0), 0.7 * s)],
        "neck": [((0, 0, 1), 1.2 * math.sin(t - 0.4)), ((1, 0, 0), -0.5 * b)],
        "head": [((0, 1, 0), 1.8 * math.sin(t - 0.2)), ((0, 0, 1), 1.6 * math.sin(t + 0.35)), ((1, 0, 0), 1.2 * math.sin(2 * t + 0.8))],
        "clavicle.L": [((0, 1, 0), -0.9 * b)], "clavicle.R": [((0, 1, 0), 0.9 * b)],
        "upper_arm.L": [((1, 0, 0), 1.2 * math.sin(t + 0.5)), ((0, 1, 0), -0.6 * b)],
        "upper_arm.R": [((1, 0, 0), 1.0 * math.sin(t + 0.2)), ((0, 1, 0), 0.6 * b)],
        "forearm.L": [((1, 0, 0), -1.5 - 1.0 * b)], "forearm.R": [((1, 0, 0), -1.5 - 1.0 * b)],
        "hand.L": [((0, 0, 1), 1.5 * s)], "hand.R": [((0, 0, 1), -1.5 * s)],
        "prop_guitar": [((1, 0, 0), 0.7 * math.sin(t + 0.3)), ((0, 0, 1), 0.8 * math.sin(t * 1.0 + 0.7))],
        "thigh.L": [((1, 0, 0), -0.6 * b)], "thigh.R": [((1, 0, 0), 0.4 * b)],
    }
    rots.update({k: world_rot_list(v) for k, v in []})
    locs = {"pelvis": (0.006 * s, 0.0, 0.003 * b)}
    return rots, locs

def world_rot_list(v):
    return v

# ---------- Walk: 32f loop, in-place, arms swing with opposite leg
def pose_walk(u, f, t):
    s = math.sin(t); c = math.cos(t)
    bob = 0.012 * abs(c) - 0.006
    rots = {
        "pelvis": [((0, 0, 1), 4.5 * s), ((0, 1, 0), 2.2 * s), ((1, 0, 0), 2.0)],
        "spine": [((0, 0, 1), -3.2 * s), ((1, 0, 0), 1.8)],
        "chest": [((0, 0, 1), -3.0 * s), ((0, 1, 0), -1.5 * s), ((1, 0, 0), 0.8)],
        "neck": [((0, 0, 1), 1.5 * s)],
        "head": [((0, 0, 1), 2.4 * s), ((1, 0, 0), -1.5 + 1.0 * math.sin(2 * t))],
        "thigh.L": [((1, 0, 0), -25.0 * s - 2.0)], "thigh.R": [((1, 0, 0), 25.0 * s - 2.0)],
        "shin.L": [((1, 0, 0), 16.0 + 24.0 * max(0.0, -c))], "shin.R": [((1, 0, 0), 16.0 + 24.0 * max(0.0, c))],
        "foot.L": [((1, 0, 0), -7.0 * s + 3.0 * c)], "foot.R": [((1, 0, 0), 7.0 * s - 3.0 * c)],
        "toe.L": [((1, 0, 0), 12.0 * max(0.0, -s))], "toe.R": [((1, 0, 0), 12.0 * max(0.0, s))],
        "clavicle.L": [((0, 0, 1), -2.0 * s)], "clavicle.R": [((0, 0, 1), 2.0 * s)],
        "upper_arm.L": [((1, 0, 0), 19.0 * s - 2.0), ((0, 1, 0), -2.5)],
        "upper_arm.R": [((1, 0, 0), -19.0 * s - 2.0), ((0, 1, 0), 2.5)],
        "forearm.L": [((1, 0, 0), -12.0 - 10.0 * max(0.0, s))],
        "forearm.R": [((1, 0, 0), -12.0 - 10.0 * max(0.0, -s))],
        "hand.L": [((1, 0, 0), -4.0 * s)], "hand.R": [((1, 0, 0), 4.0 * s)],
        "prop_guitar": [((0, 0, 1), 1.5 * s), ((1, 0, 0), 0.9 * math.sin(2 * t))],
    }
    rots.update(curl_all_fingers("L", 12.0, thumb=6.0)); rots.update(curl_all_fingers("R", 12.0, thumb=6.0))
    locs = {"pelvis": (0.008 * s, 0.0, bob)}
    return rots, locs

# ---------- Run: 24f loop, bigger stride, bent elbows
def pose_run(u, f, t):
    s = math.sin(t); c = math.cos(t)
    bob = 0.022 * abs(s) - 0.006
    rots = {
        "pelvis": [((1, 0, 0), 9.0), ((0, 0, 1), 7.0 * s), ((0, 1, 0), 2.0 * s)],
        "spine": [((1, 0, 0), 7.0), ((0, 0, 1), -5.0 * s)],
        "chest": [((1, 0, 0), 3.0), ((0, 0, 1), -4.5 * s)],
        "neck": [((1, 0, 0), -4.0), ((0, 0, 1), 2.0 * s)],
        "head": [((1, 0, 0), -8.0 + 1.5 * math.sin(2 * t)), ((0, 0, 1), 3.0 * s)],
        "thigh.L": [((1, 0, 0), -42.0 * s - 10.0)], "thigh.R": [((1, 0, 0), 42.0 * s - 10.0)],
        "shin.L": [((1, 0, 0), 38.0 + 38.0 * max(0.0, -c))], "shin.R": [((1, 0, 0), 38.0 + 38.0 * max(0.0, c))],
        "foot.L": [((1, 0, 0), -12.0 * s + 5.0 * c)], "foot.R": [((1, 0, 0), 12.0 * s - 5.0 * c)],
        "toe.L": [((1, 0, 0), 18.0 * max(0.0, -s))], "toe.R": [((1, 0, 0), 18.0 * max(0.0, s))],
        # shoulder swing capped at ~10 deg; elbow flexion supplies the running arm action
        "upper_arm.L": [((1, 0, 0), 10.0 * s - 4.0), ((0, 1, 0), -1.5)],
        "upper_arm.R": [((1, 0, 0), -10.0 * s - 4.0), ((0, 1, 0), 1.5)],
        "forearm.L": [((1, 0, 0), -34.0 - 9.0 * s)], "forearm.R": [((1, 0, 0), -34.0 + 9.0 * s)],
        "hand.L": [((0, 0, 1), -5.0 * s)], "hand.R": [((0, 0, 1), 5.0 * s)],
        "prop_guitar": [((1, 0, 0), 2.0 * s), ((0, 0, 1), 1.8 * math.sin(2 * t))],
    }
    rots.update(curl_all_fingers("L", 34.0, thumb=15.0)); rots.update(curl_all_fingers("R", 34.0, thumb=15.0))
    locs = {"pelvis": (0.006 * s, 0.0, bob)}
    return rots, locs

# ---------- Wave: 48f one-shot, right arm raises, waves, returns
def pose_wave(u, f, t):
    # raise envelope 0->1 over first 0.24, hold, lower last 0.20
    e = ss(u, 0.0, 0.24) * (1.0 - ss(u, 0.80, 1.0))
    w = math.sin((u - 0.24) / 0.56 * math.tau * 2.0) if 0.24 < u < 0.80 else 0.0
    env_w = ss(u, 0.20, 0.36) * (1.0 - ss(u, 0.70, 0.84))
    rots = {
        "spine": [((0, 1, 0), 2.5 * e), ((0, 0, 1), 3.0 * e)],
        "chest": [((0, 1, 0), 2.0 * e), ((0, 0, 1), 2.5 * e)],
        "neck": [((0, 1, 0), -2.0 * e)],
        "head": [((0, 1, 0), -5.0 * e), ((0, 0, 1), -4.0 * e), ((1, 0, 0), -2.0 * e)],
        # Fused-shell safe: shoulder <=15 deg abduction, modest elbow lift, wave mostly forearm + wrist.
        "clavicle.R": [((0, 1, 0), (4.0 + 1.0 * w * env_w) * e), ((1, 0, 0), -1.5 * e)],
        "upper_arm.R": [((0, 1, 0), 14.0 * e), ((1, 0, 0), -7.0 * e)],
        "forearm.R": [((0, 1, 0), (32.0 + 12.0 * w * env_w) * e), ((1, 0, 0), -6.0 * e)],
        "hand.R": [((0, 1, 0), (30.0 * w * env_w) * e), ((1, 0, 0), 4.0 * e)],
        "upper_arm.L": [((1, 0, 0), 2.0 * e), ((0, 1, 0), -3.0 * e)],
        "forearm.L": [((1, 0, 0), -3.0 * e)],
        "prop_guitar": [((1, 0, 0), 0.8 * e * math.sin(t * 2))],
    }
    # relaxed wave fingers on the raised hand; slight curl on the other
    rots.update(curl_all_fingers("R", 4.0, thumb=2.0))
    rots["index.01.R"] = [((0, 1, 0), -3.0 * e)]; rots["index.02.R"] = [((0, 1, 0), -2.0 * e)]
    rots["pinky.01.R"] = [((0, 1, 0), -10.0 * e)]
    rots.update(curl_all_fingers("L", 8.0, thumb=4.0))
    return rots, {}

# ---------- Point: 48f one-shot, right arm extends forward, index finger out
def pose_point(u, f, t):
    e = ss(u, 0.0, 0.24) * (1.0 - ss(u, 0.80, 1.0))
    hold = ss(u, 0.20, 0.34) * (1.0 - ss(u, 0.70, 0.84))
    tap = math.sin((u - 0.28) / 0.40 * math.tau * 1.0) * hold
    rots = {
        "spine": [((0, 0, 1), -5.0 * e), ((1, 0, 0), 1.5 * e)],
        "chest": [((0, 0, 1), -5.0 * e), ((1, 0, 0), 1.0 * e)],
        "neck": [((0, 0, 1), 4.0 * e)],
        "head": [((0, 0, 1), 8.0 * e), ((1, 0, 0), 2.0 * e + 1.0 * tap)],
        # shoulder forward <=18 deg; aim with forearm, wrist and index extension
        "clavicle.R": [((1, 0, 0), -3.0 * e), ((0, 1, 0), 3.0 * e)],
        "upper_arm.R": [((0, 1, 0), 8.0 * e), ((1, 0, 0), (-16.0 - 1.5 * tap) * e)],
        "forearm.R": [((1, 0, 0), (-10.0 - 3.0 * tap) * e), ((0, 1, 0), 14.0 * e)],
        "hand.R": [((1, 0, 0), (-8.0 * e)), ((0, 1, 0), 12.0 * e)],
        "upper_arm.L": [((1, 0, 0), 4.0 * e), ((0, 1, 0), -3.0 * e)],
        "forearm.L": [((1, 0, 0), -6.0 * e)],
        "prop_guitar": [((1, 0, 0), 0.7 * e * math.sin(t * 2))],
    }
    # right index extended, other fingers curled; left hand relaxed
    for j in (1, 2, 3):
        rots[f"index.0{j}.R"] = [((0, 1, 0), 6.0 * e)]
    rots.update(curl_all_fingers("R", 42.0, thumb=26.0))
    for j in (1, 2, 3):
        rots[f"index.0{j}.R"] = [((0, 1, 0), 6.0 * e)]
    rots.update(curl_all_fingers("L", 8.0, thumb=4.0))
    return rots, {}

# ---------- Nod: 32f, two nods, returns to rest
def pose_nod(u, f, t):
    # envelope sin(pi u) keeps start/end at rest; two cycles inside
    s = math.sin(2 * t) * (0.5 - 0.5 * math.cos(t * 0.0))  # 2 cycles across clip
    s = math.sin(2 * t)
    rots = {
        "chest": [((1, 0, 0), 1.6 * s)],
        "neck": [((1, 0, 0), 5.5 * s), ((0, 0, 1), 1.2 * math.sin(t))],
        "head": [((1, 0, 0), 15.0 * s), ((0, 1, 0), 2.0 * math.sin(t))],
        "clavicle.L": [((0, 1, 0), -1.2 * s)], "clavicle.R": [((0, 1, 0), 1.2 * s)],
        "prop_guitar": [((1, 0, 0), 0.5 * s)],
    }
    return rots, {}

# ---------- ShakeHead: 32f, two head shakes, returns to rest
def pose_shake(u, f, t):
    s = math.sin(2 * t); s2 = math.sin(4 * t)
    rots = {
        "chest": [((0, 0, 1), 2.2 * s)],
        "neck": [((0, 0, 1), 7.0 * s), ((0, 1, 0), 1.0 * s2)],
        "head": [((0, 0, 1), 18.0 * s), ((0, 1, 0), 3.0 * s2), ((1, 0, 0), 1.2 * math.sin(t))],
        "clavicle.L": [((0, 0, 1), -1.2 * s)], "clavicle.R": [((0, 0, 1), -1.2 * s)],
        "prop_guitar": [((0, 0, 1), 0.5 * s)],
    }
    return rots, {}

# ---------- Shrug: 40f, shoulders lift, palms turn up, return
def pose_shrug(u, f, t):
    e = (1.0 - math.cos(t)) * 0.5
    rots = {
        "spine": [((1, 0, 0), -1.5 * e)],
        "chest": [((1, 0, 0), -1.0 * e)],
        "neck": [((1, 0, 0), 2.0 * e)],
        "head": [((0, 1, 0), 6.0 * e), ((1, 0, 0), 2.0 * e)],
        "clavicle.L": [((0, 1, 0), -5.0 * e), ((0, 0, 1), 1.0 * e)],
        "clavicle.R": [((0, 1, 0), 5.0 * e), ((0, 0, 1), -1.0 * e)],
        "upper_arm.L": [((0, 1, 0), -4.0 * e), ((1, 0, 0), -2.5 * e)],
        "upper_arm.R": [((0, 1, 0), 4.0 * e), ((1, 0, 0), -2.5 * e)],
        "forearm.L": [((1, 0, 0), -13.0 * e), ((0, 1, 0), 6.0 * e)],
        "forearm.R": [((1, 0, 0), -13.0 * e), ((0, 1, 0), -6.0 * e)],
        "hand.L": [((0, 1, 0), 15.0 * e), ((1, 0, 0), 5.0 * e)],
        "hand.R": [((0, 1, 0), -15.0 * e), ((1, 0, 0), 5.0 * e)],
        "prop_guitar": [((1, 0, 0), 0.8 * e)],
    }
    rots.update(curl_all_fingers("L", 6.0, thumb=3.0)); rots.update(curl_all_fingers("R", 6.0, thumb=3.0))
    return rots, {"pelvis": (0.0, 0.0, 0.006 * e)}

# ---------- Talk: 48f conversational loop, right hand gestures, left joins subtly
def pose_talk(u, f, t):
    s = math.sin(t); s2 = math.sin(2 * t + 0.5); s3 = math.sin(3 * t + 0.2)
    rots = {
        "spine": [((0, 0, 1), 2.0 * s)],
        "chest": [((0, 0, 1), 2.5 * s), ((1, 0, 0), 0.8 * s2)],
        "neck": [((1, 0, 0), 1.8 * s2), ((0, 0, 1), -1.2 * s)],
        "head": [((1, 0, 0), 3.0 * s2 + 1.4 * s), ((0, 0, 1), 5.0 * s), ((0, 1, 0), 3.0 * s3)],
        "clavicle.R": [((0, 0, 1), -2.0 * s)],
        "upper_arm.R": [((0, 1, 0), 4.0 + 2.0 * s2), ((1, 0, 0), -12.0 - 4.0 * s2)],
        "forearm.R": [((1, 0, 0), -32.0 - 10.0 * s2), ((0, 1, 0), -6.0 * s)],
        "hand.R": [((0, 1, 0), 15.0 * s3), ((0, 0, 1), 8.0 * s)],
        "upper_arm.L": [((1, 0, 0), 1.5 * s), ((0, 1, 0), -2.0 - 1.0 * s2)],
        "forearm.L": [((1, 0, 0), -8.0 - 3.0 * s2)],
        "hand.L": [((0, 0, 1), 4.0 * s)],
        "prop_guitar": [((0, 0, 1), 1.0 * s), ((1, 0, 0), 0.6 * s2)],
    }
    rots.update(curl_all_fingers("R", 18.0 + 6.0 * s2, thumb=10.0)); rots.update(curl_all_fingers("L", 10.0, thumb=5.0))
    return rots, {"pelvis": (0.0, 0.0, 0.003 * s2)}

# ---------- Laugh: 40f, body bounce, head tips back, shoulders shake
def pose_laugh(u, f, t):
    e = (1.0 - math.cos(t)) * 0.5 * (1.0 - ss(u, 0.86, 1.0) * 0.35)
    env = (1.0 - math.cos(t)) * 0.5
    s = math.sin(4 * t + 0.4)
    rots = {
        "spine": [((1, 0, 0), -2.0 * env + 1.3 * s * env)],
        "chest": [((1, 0, 0), -3.0 * env + 1.8 * s * env), ((0, 1, 0), 1.5 * s * env)],
        "neck": [((1, 0, 0), -3.5 * env + 1.5 * s * env)],
        "head": [((1, 0, 0), -10.0 * env + 4.5 * s * env), ((0, 1, 0), 4.0 * s * env), ((0, 0, 1), 2.0 * s * env)],
        "clavicle.L": [((0, 1, 0), -5.0 * abs(s) * env)], "clavicle.R": [((0, 1, 0), 5.0 * abs(s) * env)],
        "upper_arm.L": [((1, 0, 0), -4.0 * env), ((0, 1, 0), -3.0 * env)], "upper_arm.R": [((1, 0, 0), -4.0 * env), ((0, 1, 0), 3.0 * env)],
        "forearm.L": [((1, 0, 0), -14.0 * env + 5.0 * abs(s) * env)], "forearm.R": [((1, 0, 0), -14.0 * env + 5.0 * abs(s) * env)],
        "prop_guitar": [((1, 0, 0), 1.4 * s * env)],
    }
    rots.update(curl_all_fingers("L", 10.0 + 5.0 * env, thumb=5.0)); rots.update(curl_all_fingers("R", 10.0 + 5.0 * env, thumb=5.0))
    locs = {"pelvis": (0.0, 0.0, 0.012 * abs(s) * env)}
    return rots, locs

# ---------- Surprise: 36f recoil, shoulders lift, hands come up, settles
def pose_surprise(u, f, t):
    # fast attack peaking near u=.16 then exponential settle to 0 at end
    peak = math.exp(-4.2 * u) * (1.0 - math.exp(-14.0 * u))
    peak /= 0.585
    tail = 1.0 - ss(u, 0.82, 1.0)
    e = max(0.0, peak) * tail
    rots = {
        "spine": [((1, 0, 0), -6.5 * e)], "chest": [((1, 0, 0), -4.5 * e), ((1, 0, 0), 0.0)],
        "neck": [((1, 0, 0), -3.5 * e)],
        "head": [((1, 0, 0), -9.0 * e), ((0, 1, 0), 2.0 * e)],
        "clavicle.L": [((0, 1, 0), -8.0 * e)], "clavicle.R": [((0, 1, 0), 8.0 * e)],
        "upper_arm.L": [((0, 1, 0), -4.0 * e), ((1, 0, 0), -4.0 * e)],
        "upper_arm.R": [((0, 1, 0), 4.0 * e), ((1, 0, 0), -4.0 * e)],
        "forearm.L": [((1, 0, 0), -20.0 * e)], "forearm.R": [((1, 0, 0), -20.0 * e)],
        "hand.L": [((0, 1, 0), 12.0 * e)], "hand.R": [((0, 1, 0), -12.0 * e)],
        "thigh.L": [((1, 0, 0), -3.0 * e)], "thigh.R": [((1, 0, 0), -3.0 * e)],
        "prop_guitar": [((1, 0, 0), -2.5 * e)],
    }
    rots.update(curl_all_fingers("L", 20.0 * e + 4.0 * e, thumb=10.0 * e)); rots.update(curl_all_fingers("R", 20.0 * e + 4.0 * e, thumb=10.0 * e))
    return rots, {"pelvis": (0.0, 0.012 * e, -0.014 * e)}

# ---------- Sit: 96f seated idle loop, hands resting on thighs
def pose_sit(u, f, t):
    b = math.sin(2 * t); s = math.sin(t)
    dz = -0.300 + 0.0025 * b
    rots = {
        "pelvis": [((1, 0, 0), -4.0)],
        "spine": [((1, 0, 0), 7.0 + 0.8 * b), ((0, 0, 1), 1.0 * s)],
        "chest": [((1, 0, 0), 3.0 + 0.8 * b), ((0, 0, 1), 0.8 * s)],
        "neck": [((1, 0, 0), -3.5 - 0.5 * b)],
        "head": [((1, 0, 0), -4.0 + 1.2 * b), ((0, 0, 1), 2.0 * s), ((0, 1, 0), 1.5 * s)],
        "thigh.L": [((1, 0, 0), -75.0), ((0, 1, 0), -4.0)], "thigh.R": [((1, 0, 0), -75.0), ((0, 1, 0), 4.0)],
        "shin.L": [((1, 0, 0), 78.0 + 0.6 * b)], "shin.R": [((1, 0, 0), 78.0 + 0.6 * b)],
        "foot.L": [((1, 0, 0), -3.0)], "foot.R": [((1, 0, 0), -3.0)],
        "clavicle.L": [((0, 1, 0), -0.8 * b)], "clavicle.R": [((0, 1, 0), 0.8 * b)],
        "upper_arm.L": [((1, 0, 0), -20.0 + 0.8 * b), ((0, 1, 0), -4.0)],
        "upper_arm.R": [((1, 0, 0), -20.0 + 0.8 * b), ((0, 1, 0), 4.0)],
        "forearm.L": [((1, 0, 0), -12.0), ((0, 1, 0), 8.0)], "forearm.R": [((1, 0, 0), -12.0), ((0, 1, 0), -8.0)],
        "hand.L": [((1, 0, 0), 8.0), ((0, 1, 0), 6.0)], "hand.R": [((1, 0, 0), 8.0), ((0, 1, 0), -6.0)],
        "prop_guitar": [((1, 0, 0), 0.8 * b), ((0, 0, 1), 0.4 * s)],
    }
    rots.update(curl_all_fingers("L", 16.0, thumb=8.0)); rots.update(curl_all_fingers("R", 16.0, thumb=8.0))
    return rots, {"pelvis": (0.0, 0.0, dz)}

# ---------- Guitar: 96f performance loop, air-strumming with prop rock
def pose_guitar(u, f, t):
    groove = math.sin(2 * t); sway = math.sin(t)
    strum = math.sin(3 * t); strum2 = math.sin(3 * t + 0.6)
    rots = {
        "pelvis": [((0, 0, 1), 2.5 * sway), ((0, 1, 0), 1.5 * sway)],
        "spine": [((1, 0, 0), 2.0 + 1.4 * groove), ((0, 0, 1), 2.6 * sway)],
        "chest": [((1, 0, 0), 1.5 * groove), ((0, 1, 0), -3.0 * sway), ((0, 0, 1), 1.0 * sway)],
        "neck": [((1, 0, 0), 3.0 + 1.0 * groove), ((0, 1, 0), 2.0 * sway)],
        "head": [((1, 0, 0), 5.0 + 3.0 * math.sin(2 * t + 0.5)), ((0, 1, 0), 3.5 * sway), ((0, 0, 1), 3.0 * sway)],
        # fretting (left) arm lifted and bent toward the 'neck'
        "clavicle.L": [((0, 1, 0), -4.0 - 1.5 * groove)],
        "clavicle.L": [((0, 1, 0), -2.0 - 0.5 * groove)],
        "upper_arm.L": [((0, 1, 0), -5.0 + 1.0 * sway), ((1, 0, 0), -10.0 + 1.5 * groove)],
        "forearm.L": [((1, 0, 0), -26.0 + 4.0 * math.sin(2 * t + 0.4)), ((0, 1, 0), 8.0)],
        "hand.L": [((0, 0, 1), 18.0 + 4.0 * sway), ((1, 0, 0), 10.0)],
        # strumming (right) arm, shoulder capped low; wrist/forearm carry the strum
        "clavicle.R": [((0, 1, 0), 1.5 + 0.5 * groove)],
        "upper_arm.R": [((0, 1, 0), 3.0 + 1.0 * sway), ((1, 0, 0), -8.0 - 1.5 * groove)],
        "forearm.R": [((1, 0, 0), -27.0 + 12.0 * strum), ((0, 1, 0), -10.0 + 4.0 * strum)],
        "hand.R": [((0, 1, 0), -8.0 + 24.0 * strum2), ((1, 0, 0), 8.0 * strum)],
        "thigh.L": [((1, 0, 0), -2.0 * groove)], "thigh.R": [((1, 0, 0), 2.0 * groove)],
        "prop_guitar": [((1, 0, 0), 2.4 * groove), ((0, 0, 1), 2.0 * sway), ((0, 1, 0), 1.2 * sway)],
    }
    # left-hand fingers articulate on the fretboard; right-hand fingers strum lightly
    for fi, fn in enumerate(("index", "middle", "ring", "pinky")):
        phase = fi * 1.1
        for j in (1, 2, 3):
            sgn = 1.0
            rots[f"{fn}.0{j}.L"] = [((0, 1, 0), sgn * (26.0 + 12.0 * math.sin(2 * t + phase)) * (0.8 if j == 1 else 0.95))]
    rots["thumb.01.L"] = [((1, 0, 0), -14.0)]; rots["thumb.02.L"] = [((1, 0, 0), -12.0)]
    rots.update(curl_all_fingers("R", 24.0 + 7.0 * strum, thumb=12.0))
    return rots, {"pelvis": (0.006 * sway, 0.0, -0.014 + 0.009 * abs(groove)), "prop_guitar": (0.0, 0.0, 0.0)}

CLIP_SPECS = [
    ("Idle", 72, pose_idle, True), ("Walk", 32, pose_walk, True), ("Run", 24, pose_run, True),
    ("Wave", 48, pose_wave, False), ("Point", 48, pose_point, False), ("Nod", 32, pose_nod, False),
    ("ShakeHead", 32, pose_shake, False), ("Shrug", 40, pose_shrug, False), ("Talk", 48, pose_talk, True),
    ("Laugh", 40, pose_laugh, False), ("Surprise", 36, pose_surprise, False), ("Sit", 96, pose_sit, True),
    ("Guitar", 96, pose_guitar, True),
]
# remove stale actions if any
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)
actions = {}
for name, nf, fn, loop in CLIP_SPECS:
    actions[name] = make_action(name, nf, fn, loop)
    print("ACTION", name, "frames", actions[name].frame_start, actions[name].frame_end, "loop", loop)
# leave Idle active on frame 1; muted NLA not needed (exporter samples every action)
arm.animation_data.action = actions["Idle"]
try:
    if hasattr(arm.animation_data, "action_slot") and len(actions["Idle"].slots):
        arm.animation_data.action_slot = actions["Idle"].slots[0]
except Exception as ex:
    print("active slot note:", ex)
sc.frame_start = 0
sc.frame_end = 96
sc.frame_set(0)
reset_pose()
bpy.context.view_layer.update()

# ---------------------------------------------------------------------------
# 6. persist blend, export GLB
# ---------------------------------------------------------------------------
# metadata on armature for runtime integration
arm["source_glb"] = SRC
arm["production"] = "Flow-derived Hunyuan r384; fitted rest-pose rig; deterministic anatomy-aware weights"
arm["clip_names"] = ",".join(n for n, *_ in CLIP_SPECS)
mesh["morph_contract"] = "24 regional surface morphs authored on the reconstructed mesh (blink/jaw/viseme/brow/eye-look approximations; no separate eyeball or tongue geometry)"
try:
    bpy.ops.file.pack_all()
except Exception as ex:
    print("pack_all note:", ex)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print("SAVED_BLEND", BLEND_OUT)

# export selection only: mesh + armature
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
kw = dict(filepath=GLB_OUT, export_format="GLB", use_selection=True, export_apply=False,
          export_animations=True, export_animation_mode="ACTIONS", export_morph=True, export_morph_normal=False,
          export_morph_animation=False, export_skins=True, export_image_format="AUTO", export_yup=True,
          export_cameras=False, export_lights=False, export_extras=True, export_anim_single_armature=True,
          export_force_sampling=True, export_frame_range=False, export_bake_animation=False,
          export_optimize_animation_size=True, export_nla_strips=False, export_texcoords=True,
          export_normals=True, export_materials="EXPORT", export_vertex_color="NONE", export_all_influences=False,
          export_def_bones=False, export_reset_pose_bones=True, export_optimize_animation_keep_anim_armature=True)
props = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
kw = {k: v for k, v in kw.items() if k in props}
print("export kwargs:", sorted(kw.keys()))
res = bpy.ops.export_scene.gltf(**kw)
print("EXPORT_RESULT", res)
print("SAVED_GLB", GLB_OUT, os.path.getsize(GLB_OUT) if os.path.exists(GLB_OUT) else -1)

# ---------------------------------------------------------------------------
# 7. build report
# ---------------------------------------------------------------------------
morph_weight_totals = np.zeros(NV)
for mi, nm in enumerate(names):
    morph_weight_totals += M[:, mi]
report = {
    "source_glb": SRC,
    "source_sha256": hashlib.sha256(open(SRC, "rb").read()).hexdigest(),
    "source_bytes": os.path.getsize(SRC),
    "blend": BLEND_OUT, "glb": GLB_OUT,
    "blend_sha256": hashlib.sha256(open(BLEND_OUT, "rb").read()).hexdigest(),
    "glb_sha256": hashlib.sha256(open(GLB_OUT, "rb").read()).hexdigest(),
    "glb_bytes": os.path.getsize(GLB_OUT),
    "fps": FPS,
    "mesh": {"name": mesh.name, "vertices": NV, "triangles": sum(len(p.vertices) - 2 for p in mesh.data.polygons),
             "uv_layers": [u.name for u in mesh.data.uv_layers], "material": mat.name, "image": bpy.data.images[0].name if bpy.data.images else None,
             "rest_bounds_min": [round(float(v), 4) for v in base_co.min(axis=0)], "rest_bounds_max": [round(float(v), 4) for v in base_co.max(axis=0)]},
    "rig": {"armature": arm.name, "bones": len(arm_data.bones), "bone_names": [d[0] for d in all_defs], "deform_bones": sum(1 for b in arm_data.bones if b.use_deform),
            "weights": {"max_influences": int(influence.max()), "mean_influences": round(float(influence.mean()), 3),
                        "unweighted_vertices": int((M.sum(axis=1) < 0.999).sum()), "vertices_with_4": int((influence == 4).sum()),
                        "weight_sum_min": round(float(M.sum(axis=1).min()), 6), "weight_sum_max": round(float(M.sum(axis=1).max()), 6),
                        "guitar_prop_vertices": int((G > 0.5).sum()), "guitar_prop_weight_sum": round(float(G.sum()), 1),
                        "arm_mask_vertices": int((arm_m > 0.5).sum())}},
    "morphs": {"names": MORPH_NAMES, "base_names": BASE_MORPH_NAMES,
               "withheld_arkit_aliases": ALIAS_MAP_WITHHELD,
               "alias_export_policy": "excluded after runtime-qa reproduced critical double-drive/overdrive when both coarse baseline and ARKit aliases were present; export contains baseline 24 only",
               "required_runtime_subset": ["blink", "happy", "sad", "angry", "surprised", "jawOpen", "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U"],
               "stats": morph_stats,
               "method": "procedural regional surface displacement fields (smooth gaussian / super-gaussian regions on the reconstructed front face); no textures are edited per morph"},
    "actions": {n: {"frames": [int(actions[n].frame_start), int(actions[n].frame_end)], "seconds": round((actions[n].frame_end - actions[n].frame_start) / FPS, 4), "loop": loop} for n, nf, fn, loop in CLIP_SPECS},
    "seconds_build": round(time.time() - t0, 2),
}
with open(REPORT_OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("REPORT_WRITTEN", REPORT_OUT)
print("BUILD_DONE", json.dumps({"verts": NV, "bones": len(all_defs), "actions": list(actions.keys()), "seconds": round(time.time() - t0, 1)}))
