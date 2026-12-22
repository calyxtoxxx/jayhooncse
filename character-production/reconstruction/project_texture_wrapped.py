"""Project front/back (and optional side) Flow RGBA views onto a Hunyuan mesh and bake a real UV/PBR GLB.

The mesh is front-facing along +Z (Hunyuan3D convention). Each view is mapped by its matte bounding box to the
mesh bounding box, then rasterized per-pixel through a fresh xatlas UV chart for maximum image detail.
"""
import argparse
import json
import os
import sys
import time

import cv2
import numpy as np
import trimesh
import xatlas
from PIL import Image
from trimesh.visual.material import PBRMaterial
from trimesh.visual.texture import TextureVisuals

HERE = os.path.dirname(os.path.abspath(__file__))


def load_view(spec):
    name, path, sx = spec.split(":")
    img = np.array(Image.open(path).convert("RGBA"))
    alpha = img[..., 3]
    ys, xs = np.where(alpha > 128)
    box = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    return {"name": name, "path": os.path.abspath(path), "sx": float(sx), "img": img, "box": box}


def sample_view(view, P, N):
    """P (...,3) mesh coords, N (...,3) normals. Returns rgb float, alpha float, facing float."""
    x0, y0, x1, y1 = view["box"]
    bw, bh = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    sx = view["sx"]
    px = cx + sx * ((P[..., 0] - 0.0) / 1.0 - 0.0) * (bw / 2.0)  # mesh x in [-w/2,w/2] -> view width
    # P x is mapped using actual x extent supplied globally via closure-free scaling below
    return px, cy, bw, bh, sx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--view", action="append", required=True,
                    help="name:rgba_path:sx ; sx=+1 if image right maps to mesh +X (front), -1 for back view")
    ap.add_argument("--outdir", default=os.path.join(HERE, "outputs_textured"))
    ap.add_argument("--texture-size", type=int, default=2048)
    ap.add_argument("--face-power", type=float, default=2.0)
    ap.add_argument("--front-tint", type=float, nargs=3, default=[1.0, 1.0, 1.0])
    ap.add_argument("--side-gate", type=float, default=0.65,
                    help="side views only contribute when |normal.z| is below this value (keeps front/back clean)")
    ap.add_argument("--no-mirror", action="store_true",
                    help="do not mirror the right-side view onto the unseen left side; fall back to front/back there")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    t_all = time.time()

    mesh = trimesh.load(args.mesh, force="mesh")
    V = np.asarray(mesh.vertices, dtype=np.float64)
    F = np.asarray(mesh.faces, dtype=np.int64)
    N = np.asarray(mesh.vertex_normals, dtype=np.float64)
    xmin, xmax = V[:, 0].min(), V[:, 0].max()
    ymin, ymax = V[:, 1].min(), V[:, 1].max()
    cx3, cy3 = (xmin + xmax) / 2.0, (ymin + ymax) / 2.0
    hx, hy = (xmax - xmin) / 2.0, (ymax - ymin) / 2.0
    views = [load_view(s) for s in args.view]
    # Mirror the right-side turnaround to cover the unseen left side of the mesh (symmetric garments/props).
    for v in list(views):
        if v["name"].startswith("sideR") and not args.no_mirror:
            mv = dict(v)
            mv["name"] = "sideL_mirrored"
            mv["sx"] = -v["sx"]
            views.append(mv)
    # View axis and camera facing. front: camera +Z; back: camera -Z; sideR: camera -X looking along +X
    # (right vector is +Z, so a right-facing profile image maps its right side to mesh +Z); sideL: camera +X.
    for v in views:
        if v["name"].startswith("front"):
            v["to_cam"] = np.array([0.0, 0.0, 1.0]); v["axis"] = "x"
        elif v["name"].startswith("back"):
            v["to_cam"] = np.array([0.0, 0.0, -1.0]); v["axis"] = "x"
        elif v["name"].startswith("sideR"):
            v["to_cam"] = np.array([-1.0, 0.0, 0.0]); v["axis"] = "z"
        elif v["name"].startswith("sideL"):
            v["to_cam"] = np.array([1.0, 0.0, 0.0]); v["axis"] = "z"
        else:
            raise ValueError("only front/back/sideR/sideL supported")
    hz = (V[:, 2].max() - V[:, 2].min()) / 2.0
    cz3 = (V[:, 2].max() + V[:, 2].min()) / 2.0
    print("views", [(v["name"], v["box"]) for v in views], "mesh bbox", [xmin, ymin, 0], [xmax, ymax, 0], flush=True)

    # ---- xatlas unwrap
    t0 = time.time()
    atlas = xatlas.Atlas()
    atlas.add_mesh(V.astype(np.float32), F.astype(np.uint32))
    opt = xatlas.PackOptions()
    opt.resolution = args.texture_size
    opt.padding = 4
    opt.bilinear = True
    atlas.generate(pack_options=opt)
    vmapping, indices, uvs = atlas[0]
    vmapping = np.asarray(vmapping, dtype=np.int64)
    indices = np.asarray(indices, dtype=np.int64).reshape(-1, 3)
    uvs = np.asarray(uvs, dtype=np.float64)
    print(f"xatlas {time.time()-t0:.1f}s vmapping={len(vmapping)} atlas_tris={len(indices)}", flush=True)

    W = H = args.texture_size
    PV = V[vmapping][indices]      # (T,3,3) world coords of atlas triangles
    NV = N[vmapping][indices]      # (T,3,3) normals
    UV = uvs[indices]              # (T,3,2) in [0,1]
    pix = np.empty((H, W, 3), dtype=np.float32)
    pix[:] = np.array([0.0, 0.0, 0.0], dtype=np.float32)
    cover = np.zeros((H, W), dtype=bool)
    valid_pix = np.zeros((H, W), dtype=bool)
    # preconvert view images to float & alpha
    for v in views:
        v["rgb"] = (v["img"][..., :3].astype(np.float32) / 255.0)
        v["a"] = (v["img"][..., 3].astype(np.float32) / 255.0)
        v["ih"], v["iw"] = v["img"].shape[:2]

    def sample_view(v, P, N):
        x0, y0, x1, y1 = v["box"]
        bw, bh = float(x1 - x0), float(y1 - y0)
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        if v["axis"] == "z":
            # Uniform height scale for side views: the side silhouette width is dominated by the staff/prop,
            # so stretching depth to the full bbox would misplace torso/leg texels. Keep the Y scale instead.
            px = cx + v["sx"] * (P[..., 2] - cz3) * (bh / (2.0 * hy))
        else:
            px = cx + v["sx"] * ((P[..., 0] - cx3) / hx) * (bw / 2.0)
        py = cy - ((P[..., 1] - cy3) / hy) * (bh / 2.0)
        px = np.clip(px, 0, v["iw"] - 1).astype(np.int32)
        py = np.clip(py, 0, v["ih"] - 1).astype(np.int32)
        rgb = v["rgb"][py, px]
        a = v["a"][py, px]
        facing = np.clip(N @ v["to_cam"], 0.0, 1.0)
        return rgb, a, facing

    def fallback_color(P, Np):
        """For grazing/silhouette surfaces where all views have zero alpha: sample slightly inside the
        best-facing front/back view's matte instead of sampling studio backdrop."""
        scores = np.stack([np.clip(Np @ v["to_cam"], 0, 1) for v in views], axis=1)
        idx = np.argmax(scores, axis=1)
        out = np.empty((len(P), 3), dtype=np.float32)
        out[:] = np.array([0.10, 0.075, 0.075], dtype=np.float32)
        for vi in range(len(views)):
            sel = idx == vi
            if not sel.any():
                continue
            v = views[vi]
            x0, y0, x1, y1 = v["box"]
            bw, bh = float(x1 - x0), float(y1 - y0)
            cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
            if v["axis"] == "z":
                px = cx + v["sx"] * (P[sel, 2] - cz3) * (bh / (2.0 * hy))
            else:
                px = cx + v["sx"] * ((P[sel, 0] - cx3) / hx) * (bw / 2.0)
            py = cy - ((P[sel, 1] - cy3) / hy) * (bh / 2.0)
            for inset in (0.97, 0.94, 0.91, 0.88, 0.85, 0.82, 0.78, 0.74, 0.70,
                          0.65, 0.60, 0.54, 0.48, 0.42, 0.36, 0.30, 0.24, 0.18):
                qx = np.clip(cx + (px - cx) * inset, 0, v["iw"] - 1).astype(np.int32)
                qy = np.clip(cy + (py - cy) * inset, 0, v["ih"] - 1).astype(np.int32)
                a = v["a"][qy, qx]
                valid = a > 0.8
                if valid.any():
                    out_sel = out[sel]
                    out_sel[valid] = v["rgb"][qy[valid], qx[valid]]
                    out[sel] = out_sel
                    break
        return out

    t0 = time.time()
    for ti in range(len(indices)):
        p3 = PV[ti]
        uv = UV[ti] * (W - 1)
        x0 = max(0, int(np.floor(uv[:, 0].min())))
        x1 = min(W - 1, int(np.ceil(uv[:, 0].max())) + 1)
        y0 = max(0, int(np.floor(uv[:, 1].min())))
        y1 = min(H - 1, int(np.ceil(uv[:, 1].max())) + 1)
        if x1 < x0 or y1 < y0:
            continue
        xs = np.arange(x0, x1 + 1, dtype=np.float32)
        ys = np.arange(y0, y1 + 1, dtype=np.float32)
        gx, gy = np.meshgrid(xs, ys)
        a0 = (uv[1, 0] - uv[0, 0]) * (uv[2, 1] - uv[0, 1]) - (uv[2, 0] - uv[0, 0]) * (uv[1, 1] - uv[0, 1])
        if abs(a0) < 1e-12:
            continue
        # barycentric l1, l2 relative to vertex 0
        d1x, d1y = uv[1, 0] - uv[0, 0], uv[1, 1] - uv[0, 1]
        d2x, d2y = uv[2, 0] - uv[0, 0], uv[2, 1] - uv[0, 1]
        vx, vy = gx - uv[0, 0], gy - uv[0, 1]
        den = d1x * d2y - d2x * d1y
        l1 = (vx * d2y - d2x * vy) / den
        l2 = (d1x * vy - vx * d1y) / den
        l0 = 1.0 - l1 - l2
        eps = 1e-4
        inside = (l0 >= -eps) & (l1 >= -eps) & (l2 >= -eps)
        if not inside.any():
            continue
        l0 = l0[inside][:, None]
        l1 = l1[inside][:, None]
        l2 = l2[inside][:, None]
        P = l0 * p3[0] + l1 * p3[1] + l2 * p3[2]
        Np = l0 * NV[ti][0] + l1 * NV[ti][1] + l2 * NV[ti][2]
        Np = Np / (np.linalg.norm(Np, axis=1, keepdims=True) + 1e-8)
        num = np.zeros((len(P), 3), dtype=np.float32)
        denw = np.zeros((len(P), 1), dtype=np.float32)
        best = None
        for v in views:
            rgb, a, facing = sample_view(v, P, Np)
            gate = 1.0
            if v["axis"] == "z":
                gate = np.clip((args.side_gate - np.abs(Np[:, 2])) / args.side_gate, 0.0, 1.0) ** 2
            # Only trust solid matte pixels; anti-aliased dark fringe/backdrop must not be baked as valid color.
            a_conf = np.clip((a - 0.5) / 0.4, 0.0, 1.0)
            # Wrap the front projection around the cheeks, sleeves and torso sides.
            # The previous front/back split exposed offset copies of the back image
            # at three-quarter angles.  Front texels now continue around the side
            # until the surface actually faces backward; the back image takes over
            # only on genuinely rear-facing geometry.
            nz = Np[:, 2]
            if v["name"].startswith("front"):
                wrap = np.clip((nz + 0.99) / 0.55, 0.0, 1.0) ** 1.0
                w = np.maximum(facing ** args.face_power, wrap * 0.97) * a_conf
            elif v["name"].startswith("back"):
                back_only = np.clip((-nz - 0.93) / 0.06, 0.0, 1.0) ** 1.2
                w = (facing ** args.face_power) * back_only * a_conf
            else:
                w = (facing ** args.face_power) * a_conf * gate
            if v["name"].startswith("front"):
                rgb = rgb * np.array(args.front_tint, dtype=np.float32)
            num += rgb.astype(np.float32) * w[:, None]
            denw += w[:, None]
            score = facing * a_conf + 1e-6
            if best is None:
                best = (score, rgb.copy())
            else:
                m = score > best[0]
                best[0][m] = score[m]
                best[1][m] = rgb[m]
        ok = (denw > 0.01).ravel()
        col = num / np.maximum(denw, 1e-6)
        if not ok.all():
            # Predicted geometry can extend slightly beyond the reference matte.
            # Pull those texels inward to the nearest confidently filled interior
            # colour of the best-facing view; the old atlas-nearest fill copied
            # unrelated hair/purple/dark texels and created ragged halos.
            col[~ok] = fallback_color(P[~ok], Np[~ok])
        yy, xx = np.nonzero(inside)
        pix[yy + y0, xx + x0] = col
        cover[yy + y0, xx + x0] = True
        valid_pix[yy + y0, xx + x0] = True
        if (ti + 1) % 40000 == 0:
            print(f"  rasterized {ti+1}/{len(indices)} tris in {time.time()-t0:.1f}s", flush=True)
    print(f"rasterize {time.time()-t0:.1f}s coverage={cover.mean()*100:.1f}%", flush=True)

    # ---- fill covered-but-untextured silhouette texels from the nearest valid texel in atlas space
    # (prevents beige/background halo where the predicted mesh is wider than the image matte).
    t0 = time.time()
    if (~valid_pix).any() and valid_pix.any():
        inv = (~valid_pix).astype(np.uint8)
        _dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        lut = np.zeros((int(labels.max()) + 1, 2), dtype=np.int64)
        vy, vx = np.nonzero(valid_pix)
        lut[labels[vy, vx]] = np.stack([vy, vx], axis=1)
        ny, nx = np.nonzero(inv)
        src = lut[labels[ny, nx]]
        pix[ny, nx] = pix[src[:, 0], src[:, 1]]
        valid_pix = np.ones_like(valid_pix)
        print(f"nearest-valid fill {time.time()-t0:.1f}s filled={len(ny)}", flush=True)

    # ---- gutter fill: dilate valid texels into padding/background to prevent seam bleeding
    t0 = time.time()
    valid = cover.astype(np.uint8)
    filled = cover.copy()
    work = np.dstack([cv2.cvtColor((np.clip(pix, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR), (valid * 255)])
    for _ in range(8):
        work = cv2.dilate(work, np.ones((3, 3), np.uint8))
    filled_rgb = cv2.cvtColor(work[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    pix = np.where(((work[..., 3] > 0) & (~cover))[..., None], filled_rgb, pix)
    print(f"gutter fill {time.time()-t0:.1f}s", flush=True)

    # xatlas textures are authored bottom-left: our row 0 is v=0 (bottom); flip rows for PNG top-down.
    tex_u8 = (np.clip(pix, 0, 1) * 255.0 + 0.5).astype(np.uint8)
    tex_img = Image.fromarray(np.flipud(tex_u8), mode="RGB")
    tex_path = os.path.join(args.outdir, f"{args.name}_albedo.png")
    tex_img.save(tex_path)

    # ---- build GLB with embedded PBR base color texture
    material = PBRMaterial(name=f"{args.name}_flow_projection_albedo", baseColorTexture=tex_img, metallicFactor=0.0,
                           roughnessFactor=0.85, alphaMode="OPAQUE", doubleSided=True)
    vis = TextureVisuals(uv=uvs.astype(np.float32), material=material)
    out_mesh = trimesh.Trimesh(vertices=V[vmapping].astype(np.float64), faces=indices.astype(np.int64),
                               vertex_normals=N[vmapping], visual=vis, process=False)
    glb_path = os.path.join(args.outdir, f"{args.name}.glb")
    out_mesh.export(glb_path)

    # ---- validate by re-loading the written GLB
    check = trimesh.load(glb_path, force="scene")
    geoms = list(check.geometry.values())
    g0 = geoms[0]
    meta = {
        "name": args.name, "source_mesh": os.path.abspath(args.mesh), "views": [{"name": v["name"], "path": v["path"], "bbox": v["box"], "sx": v["sx"]} for v in views],
        "glb": os.path.abspath(glb_path), "glb_bytes": os.path.getsize(glb_path), "texture_png": os.path.abspath(tex_path),
        "texture_size": args.texture_size, "vertices": int(len(out_mesh.vertices)), "faces": int(len(out_mesh.faces)),
        "bounds": out_mesh.bounds.tolist(), "bounds_raw": [[xmin, ymin, V[:, 2].min()], [xmax, ymax, V[:, 2].max()]],
        "reload": {"geometries": len(geoms), "has_uv": bool(getattr(g0.visual, "uv", None) is not None),
                   "has_baseColorTexture": bool(getattr(getattr(g0.visual, "material", None), "baseColorTexture", None) is not None),
                   "material_type": type(getattr(g0.visual, "material", None)).__name__},
        "atlas_coverage_pct": round(float(cover.mean() * 100), 2),
        "args": vars(args), "total_sec": round(time.time() - t_all, 2),
    }
    with open(os.path.join(args.outdir, f"{args.name}_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[META] " + json.dumps(meta), flush=True)


if __name__ == "__main__":
    main()
