"""Hunyuan3D-2mini-Turbo local shape generation (no texture yet)."""
import argparse
import json
import os
import sys
import time

import numpy as np
import torch
import trimesh
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "Hunyuan3D-2"))
sys.path.insert(0, os.path.join(HERE, "Hunyuan3D-2", "hy3dgen"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matte", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--outdir", default=os.path.join(HERE, "outputs_hunyuan"))
    ap.add_argument("--resolution", type=int, default=256)
    ap.add_argument("--steps", type=int, default=5)
    ap.add_argument("--guidance", type=float, default=5.0)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--chunks", type=int, default=20000)
    ap.add_argument("--safetensors", action="store_true", default=True)
    ap.add_argument("--ckpt", action="store_true", help="use .ckpt instead of safetensors")
    ap.add_argument("--flashvdm", action="store_true")
    ap.add_argument("--repo", default="tencent/Hunyuan3D-2mini")
    ap.add_argument("--subfolder", default="hunyuan3d-dit-v2-mini-turbo")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    times = {"start": time.strftime("%Y-%m-%d %H:%M:%S")}
    t_all = time.time()
    from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline

    t0 = time.time()
    pipeline = Hunyuan3DDiTFlowMatchingPipeline.from_pretrained(
        args.repo, subfolder=args.subfolder,
        use_safetensors=not args.ckpt, device="cuda",
    )
    if args.flashvdm:
        pipeline.enable_flashvdm(topk_mode="merge")
    torch.cuda.synchronize()
    times["load_sec"] = round(time.time() - t0, 2)
    print(f"[{args.name}] model loaded {times['load_sec']}s vram={torch.cuda.max_memory_allocated()/2**30:.2f}GB", flush=True)

    image = Image.open(args.matte).convert("RGBA")
    # Use the same cleaned matte generated for the approved front.
    t0 = time.time()
    mesh = pipeline(
        image=image, num_inference_steps=args.steps, guidance_scale=args.guidance,
        octree_resolution=args.resolution, num_chunks=args.chunks,
        generator=torch.manual_seed(args.seed), output_type="trimesh",
    )[0]
    torch.cuda.synchronize()
    times["inference_sec"] = round(time.time() - t0, 2)
    print(f"[{args.name}] inference {times['inference_sec']}s verts={len(mesh.vertices)} faces={len(mesh.faces)} vram_peak={torch.cuda.max_memory_allocated()/2**30:.2f}GB", flush=True)

    raw_glb = os.path.join(args.outdir, f"{args.name}.glb")
    mesh.export(raw_glb)
    times["total_sec"] = round(time.time() - t_all, 2)
    watertight = bool(mesh.is_watertight) if hasattr(mesh, "is_watertight") else None
    meta = {
        "name": args.name, "matte": os.path.abspath(args.matte), "model": f"{args.repo}/{args.subfolder}",
        "args": vars(args), "device": "cuda", "gpu": torch.cuda.get_device_name(0),
        "torch": torch.__version__, "cuda": torch.version.cuda,
        "vertices": int(len(mesh.vertices)), "faces": int(len(mesh.faces)),
        "bounds": mesh.bounds.tolist(), "watertight": watertight,
        "is_volume": bool(mesh.is_volume) if hasattr(mesh, "is_volume") else None,
        "glb": os.path.abspath(raw_glb), "glb_bytes": os.path.getsize(raw_glb), "times": times,
    }
    with open(os.path.join(args.outdir, f"{args.name}_meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print("[META] " + json.dumps(meta), flush=True)
    print(f"[DONE] {args.name}", flush=True)


if __name__ == "__main__":
    main()
