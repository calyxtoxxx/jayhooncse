"""Improve the Flow-projected r384 Hunyuan texture with calibrated approved-closeup facial detail.

Keeps geometry and UV atlas of the root-generated baseline GLB exactly as-is; only rewrites albedo texels whose
surface position falls inside a feathered face region on the front side of the head. Closeup is registered to
the approved front projection (registration.json); its pixels are sampled per UV-atlas texel through the
registered affine. Writes a NEW glb + albedo + metadata in this work directory.
"""
import argparse, json, os, time
import cv2, numpy as np, trimesh
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"F:\jayhooncse"
BASE_GLB = os.path.join(ROOT, r"character-production\reconstruction\work\flow_base\sunghoon_flow_r384_d80k_flow4096.glb")
CLOSE = os.path.join(ROOT, r"character-production\flow-output\selected\sunghoon_closeup_approved.jpg")
REG = os.path.join(HERE, "registration.json")
# same matte bbox / mesh normalization as root's project_texture.py
FX0, FY0, FX1, FY1 = 180, 136, 1185, 2655
CX3, CY3 = 0.0016432, -0.0026686
HX, HY = 0.4294204, 0.9975849
TSCALE = 4.0
# face polygon in registered template pixels (960x1360)
FACE_FRONT_PX = [[737,350],[760,340],[790,340],[818,344],[844,348],[862,362],[872,386],[873,418],[871,448],[866,478],[855,505],[843,530],[827,552],[808,570],[790,581],[766,578],[740,562],[716,540],[698,512],[686,482],[682,454],[686,424],[697,396],[712,370]]
# convert approved-front pixel polygon to the 4x registered template coordinate system
POLY = np.array([[(x - 600) * 4, (y - 235) * 4] for x, y in FACE_FRONT_PX], np.int32)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="sunghoon_flow_r384_face_final")
    ap.add_argument("--feather", type=float, default=30.0, help="mask feather (template px; 4 px = 1 approved-front px)")
    ap.add_argument("--nz0", type=float, default=0.12)
    ap.add_argument("--nz1", type=float, default=0.45)
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--gutter", type=float, default=4.0, help="atlas-space chart gutter refresh radius for new face paint (px)")
    ap.add_argument("--cleanup-fallback", type=int, default=0, help="replace baseline beige fallback texels within this per-channel tolerance (try 2)")
    ap.add_argument("--polygon", default="face", choices=["face", "face_neck"])
    ap.add_argument("--outdir", default=HERE)
    args = ap.parse_args()
    t_all = time.time()
    reg = json.load(open(REG))
    A = np.array(reg["affine_front_to_closeup"], np.float64)  # front px -> closeup px
    close = cv2.cvtColor(cv2.imread(CLOSE, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    close = cv2.GaussianBlur(close, (0, 0), 0.6)
    ch, cw = close.shape[:2]

    # template-space soft mask
    TW, TH = reg["template_size"]
    poly = POLY.copy()
    if args.polygon == "face_neck":
        poly = np.array([[330,180],[450,160],[600,170],[690,205],[725,330],[765,450],[805,540],[855,620],[870,740],
                         [850,880],[790,1030],[690,1160],[640,1215],[610,1320],[420,1330],[360,1270],[300,1165],
                         [210,1090],[125,960],[75,820],[85,700],[150,560],[215,400],[265,270]], np.int32)
    mask = np.zeros((TH, TW), np.uint8)
    cv2.fillPoly(mask, [poly], 255)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5).astype(np.float32)
    soft = smoothstep(0.0, args.feather, dist)

    scene = trimesh.load(BASE_GLB, force="scene")
    geoms = []
    for node in scene.graph.nodes_geometry:
        tf, gname = scene.graph[node]
        g = scene.geometry[gname].copy()
        g.apply_transform(tf)
        geoms.append(g)
    g = geoms[0]
    V = np.asarray(g.vertices, np.float64)
    F = np.asarray(g.faces, np.int64)
    UV = np.asarray(g.visual.uv, np.float64)
    tex_img = g.visual.material.baseColorTexture.convert("RGB")
    old_u8 = np.asarray(tex_img)
    H, W = old_u8.shape[:2]
    old = old_u8.astype(np.float32) / 255.0
    new = old.copy()
    VN = np.asarray(g.vertex_normals, np.float64)

    # select front head triangles
    tri_y = V[F][:, :, 1]
    tri_x = V[F][:, :, 0]
    tri_z = V[F][:, :, 2]
    nz = VN[F][:, :, 2]
    sel = (tri_y.max(1) > 0.60) & (tri_y.min(1) < 1.02) & (tri_x.min(1) < 0.26) & (tri_x.max(1) > -0.26) & (nz.max(1) > args.nz0)
    tris = np.nonzero(sel)[0]
    print(f"head candidate tris {len(tris)} / {len(F)}", flush=True)

    fcx, fcy = (FX0 + FX1) / 2.0, (FY0 + FY1) / 2.0
    bw, bh = float(FX1 - FX0), float(FY1 - FY0)
    tx0, ty0 = reg["template_bbox"][:2]
    n_updated = 0
    cov = np.zeros((H, W), bool)
    wmap = np.zeros((H, W), np.float32)
    t0 = time.time()
    for k, ti in enumerate(tris):
        uv = UV[F[ti]] * (W - 1)  # x=u*(W-1), y=v*(H-1) bottom-up
        p3 = V[F[ti]]
        n3 = VN[F[ti]]
        x0 = max(0, int(np.floor(uv[:, 0].min()))); x1 = min(W - 1, int(np.ceil(uv[:, 0].max())) + 1)
        y0 = max(0, int(np.floor(uv[:, 1].min()))); y1 = min(H - 1, int(np.ceil(uv[:, 1].max())) + 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1, dtype=np.float32), np.arange(y0, y1 + 1, dtype=np.float32))
        d1x, d1y = uv[1, 0] - uv[0, 0], uv[1, 1] - uv[0, 1]
        d2x, d2y = uv[2, 0] - uv[0, 0], uv[2, 1] - uv[0, 1]
        vx, vy = gx - uv[0, 0], gy - uv[0, 1]
        den = d1x * d2y - d2x * d1y
        if abs(den) < 1e-12:
            continue
        l1 = (vx * d2y - d2x * vy) / den
        l2 = (d1x * vy - vx * d1y) / den
        l0 = 1.0 - l1 - l2
        inside = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
        if not inside.any():
            continue
        L0, L1, L2 = l0[inside][:, None], l1[inside][:, None], l2[inside][:, None]
        P = L0 * p3[0] + L1 * p3[1] + L2 * p3[2]
        Np = L0 * n3[0] + L1 * n3[1] + L2 * n3[2]
        Np = Np / (np.linalg.norm(Np, axis=1, keepdims=True) + 1e-8)
        # mesh xy -> approved-front px -> registered template px
        fx = fcx + ((P[:, 0] - CX3) / HX) * (bw / 2.0)
        fy = fcy - ((P[:, 1] - CY3) / HY) * (bh / 2.0)
        u = (fx - tx0) * TSCALE
        v = (fy - ty0) * TSCALE
        inb = (u >= 0) & (u <= TW - 1) & (v >= 0) & (v <= TH - 1)
        if not inb.any():
            continue
        wmask = soft[np.clip(v, 0, TH - 1).astype(np.int32), np.clip(u, 0, TW - 1).astype(np.int32)] * inb
        wf = smoothstep(args.nz0, args.nz1, Np[:, 2])
        w = wmask * wf * args.strength
        use = w > 1e-4
        if not use.any():
            continue
        # sample closeup through affine front -> closeup
        cxp = A[0, 0] * fx[use] + A[0, 1] * fy[use] + A[0, 2]
        cyp = A[1, 0] * fx[use] + A[1, 1] * fy[use] + A[1, 2]
        ok = (cxp >= 0) & (cxp <= cw - 1) & (cyp >= 0) & (cyp <= ch - 1)
        if not ok.any():
            continue
        ccol = cv2.remap(close, cxp.astype(np.float32).reshape(1, -1), cyp.astype(np.float32).reshape(1, -1), cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)
        yy, xx = np.nonzero(inside)
        rows = H - 1 - (yy + y0)
        cols = xx + x0
        uu = w[use][ok]
        rr = rows[use][ok]; cc = cols[use][ok]
        ww = uu[:, None]
        new[rr, cc] = old[rr, cc] * (1 - ww) + ccol[ok] * ww
        wmap[rr, cc] = np.maximum(wmap[rr, cc], uu)
        cov[rr, cc] = True
        n_updated += len(rr)
        if (k + 1) % 2000 == 0:
            print(f"  {k+1}/{len(tris)} tris {time.time()-t0:.1f}s texels {n_updated}", flush=True)
    print(f"done {n_updated} texel writes, {int((wmap>0).sum())} distinct modified texels in {time.time()-t0:.1f}s", flush=True)

    # ---- chart-gutter padding for the new face paint: xatlas cuts the face along several charts (midline, forehead).
    # Atlas-space bilinear filtering at those chart borders samples gutter texels. Baseline gutter was filled from the
    # old low-res Flow atlas; refresh it from the new paint so chart borders stay continuous (seam fix).
    n_gutter = 0
    if args.gutter > 0:
        t1 = time.time()
        seeds = wmap > 1e-3
        inv = (~seeds).astype(np.uint8)
        dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        lut = np.zeros((int(labels.max()) + 1, 2), dtype=np.int64)
        sy, sx = np.nonzero(seeds)
        lut[labels[sy, sx]] = np.stack([sy, sx], axis=1)
        gy_, gx_ = np.nonzero((~seeds) & (dist <= args.gutter))
        src = lut[labels[gy_, gx_]]
        new[gy_, gx_] = new[src[:, 0], src[:, 1]]
        n_gutter = len(gy_)
        print(f"gutter refresh radius={args.gutter}px filled={n_gutter} in {time.time()-t1:.1f}s", flush=True)

    # ---- optional cleanup of root's constant beige grazing-fallback texels (default fallback_color 0.42,0.38,0.36)
    n_fallback = 0
    if args.cleanup_fallback > 0:
        t1 = time.time()
        base_i = old_u8.astype(np.int16)
        fb = np.array([0.42, 0.38, 0.36]) * 255.0
        fb_mask = (np.abs(base_i - fb).max(axis=-1) <= args.cleanup_fallback) & (~np.any(np.abs(new - old) > 1e-6, axis=-1))
        n_fallback = int(fb_mask.sum())
        if n_fallback:
            inv = fb_mask.astype(np.uint8)
            dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            lut = np.zeros((int(labels.max()) + 1, 2), dtype=np.int64)
            sy, sx = np.nonzero(~fb_mask)
            lut[labels[sy, sx]] = np.stack([sy, sx], axis=1)
            fy_, fx_ = np.nonzero(fb_mask)
            src = lut[labels[fy_, fx_]]
            new[fy_, fx_] = new[src[:, 0], src[:, 1]]
            print(f"cleanup fallback texels={n_fallback} in {time.time()-t1:.1f}s", flush=True)

    tex_u8 = (np.clip(new, 0, 1) * 255.0 + 0.5).astype(np.uint8)
    tex_new_img = Image.fromarray(tex_u8, mode="RGB")
    outdir = args.outdir
    os.makedirs(outdir, exist_ok=True)
    tex_path = os.path.join(outdir, f"{args.name}_albedo.png")
    tex_new_img.save(tex_path)
    # diagnostic weight debug (downsampled)
    dbg = np.zeros((H, W, 3), np.uint8)
    dbg[..., 0] = np.clip(wmap * 255, 0, 255); dbg[..., 1] = np.clip(wmap * 255, 0, 255); dbg[..., 2] = np.clip(wmap * 255, 0, 255)
    cv2.imwrite(os.path.join(args.outdir, f"{args.name}_weightmap.png"), cv2.resize(cv2.cvtColor(dbg, cv2.COLOR_RGB2BGR), (1024, 1024), interpolation=cv2.INTER_AREA))

    material = PBRMaterial(name=f"{args.name}_flow_face_final_albedo", baseColorTexture=tex_new_img, metallicFactor=0.0,
                           roughnessFactor=0.85, alphaMode="OPAQUE", doubleSided=True)
    vis = TextureVisuals(uv=UV.astype(np.float32), material=material)
    out_mesh = trimesh.Trimesh(vertices=V.copy(), faces=F.copy(), vertex_normals=g.vertex_normals.copy(), visual=vis, process=False)
    glb_path = os.path.join(outdir, f"{args.name}.glb")
    out_mesh.export(glb_path)

    check = trimesh.load(glb_path, force="scene")
    geoms2 = list(check.geometry.values()); g2 = geoms2[0]
    raw = trimesh.load(BASE_GLB, force="mesh")
    d_v = float(np.abs(np.sort(np.asarray(raw.vertices, np.float64), axis=0) - np.sort(np.asarray(out_mesh.vertices, np.float64), axis=0)).max())
    meta = {"name": args.name, "source_glb": BASE_GLB, "closeup": CLOSE, "registration": REG, "affine_front_to_closeup": A.tolist(),
            "polygon_name": args.polygon, "polygon_front_px": FACE_FRONT_PX, "base_glb_note": "primary Sunghoon Flow r384 multiview 4096 projection; geometry/UV unchanged", "template_size": [TW, TH], "template_bbox": reg["template_bbox"],
            "feather_template_px": args.feather, "nz_range": [args.nz0, args.nz1], "strength": args.strength, "gutter_radius_px": args.gutter, "gutter_texels_refreshed": int(n_gutter), "cleanup_fallback_tol": args.cleanup_fallback, "fallback_texels_cleaned": int(n_fallback),
            "glb": os.path.abspath(glb_path), "glb_bytes": os.path.getsize(glb_path), "albedo_png": os.path.abspath(tex_path),
            "texture_size": [W, H], "vertices": int(len(V)), "faces": int(len(F)),
            "modified_texels": int((wmap > 0).sum()), "modified_texels_full_weight": int((wmap > 0.999).sum()),
            "modified_fraction_pct": round(float((wmap > 0).mean() * 100), 3), "full_weight_fraction_pct": round(float((wmap > 0.999).mean() * 100), 3),
            "vertex_order_max_abs_diff_vs_baseline": d_v,
            "reload": {"geometries": len(geoms2), "has_uv": bool(getattr(g2.visual, "uv", None) is not None),
                       "has_baseColorTexture": bool(getattr(getattr(g2.visual, "material", None), "baseColorTexture", None) is not None),
                       "material_type": type(getattr(g2.visual, "material", None)).__name__,
                       "texture_size_reloaded": list(g2.visual.material.baseColorTexture.size)},
            "reload_bounds": [[float(x) for x in b] for b in check.bounds], "total_sec": round(time.time() - t_all, 1)}
    with open(os.path.join(outdir, f"{args.name}_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[META] " + json.dumps({k: meta[k] for k in ["glb", "glb_bytes", "albedo_png", "modified_texels", "modified_fraction_pct", "full_weight_fraction_pct", "vertex_order_max_abs_diff_vs_baseline", "reload"]}), flush=True)


if __name__ == "__main__":
    main()
