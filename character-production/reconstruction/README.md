# Image-to-3D reconstruction report (local GPU)

Date: 2026-12-22. Working directory: `character-production/reconstruction/` only. Target hardware: Windows, NVIDIA GeForce RTX 5060 Ti 16 GB (driver 621.47), ~31 GB RAM. Python 3.12.14 (bundled runtime) for two isolated venvs. PyTorch 2.7.1+cu128.

## Bottom line

A real, local, image-to-3D pipeline was installed and run for both approved Flow front images. Hosted Hugging Face Spaces were not used in this pass (earlier saved probes in `character-production/probes/` record exhausted anonymous ZeroGPU quotas). The final usable drafts are **Hunyuan3D-2mini-Turbo** textured meshes with a **custom multi-view Flow-image projection bake** (not the official Hunyuan Paint model).

| Final draft GLB (embedded PBR baseColor, 2048x2048) | Tris | GLB size | 8-view + front previews |
|---|---:|---:|---|
| `outputs_textured/jay_hunyuan_r256_multiviewproj_clean_tex2048.glb` | 171,410 | 10.50 MB | `previews/jay_hunyuan_r256_clean_textured_sheet.png`, `previews/jay_hunyuan_r256_clean_textured_front.png` |
| `outputs_textured/sunghoon_hunyuan_r256_multiviewproj_clean_tex2048.glb` | 138,852 | 9.29 MB | `previews/sunghoon_hunyuan_r256_clean_textured_sheet.png`, `previews/sunghoon_hunyuan_r256_clean_textured_front.png` |

The `_clean_` bakes are the recommended evaluation files: they reject anti-aliased dark matte fringe/backdrop pixels as invalid and fill those chart borders from solid interior texels. Earlier `_v4_` bakes are retained for audit; the Sunghoon v4 sheet showed extra dark edge speckle.

**Quality verdict: recognizable textured drafts / fan or pre-vis assets, NOT production-ready game characters.** Front, 3/4, and rear views read clearly as Jay and Sunghoon (face, hair, clothing colors and patterns, crown/staff/guitar). The sides, hands, and props are weak; geometry is soft. See "Visual quality" below.

## What was actually run

### 1. TripoSR baseline (rejected as final)

- Repo: `TripoSR/` (VAST-AI-Research/TripoSR, MIT), venv `venv/`.
- Model: `stabilityai/TripoSR` (`model.ckpt` ~1.68 GB, MIT).
- Image prep: rembg u2net matte, subject scaled to 85% of a square gray canvas (512).
- Working output: `outputs/jay_baseline_mc256_tex2048.glb` (45,944 tris, 3.65 MB), preview `previews/jay_baseline_sheet.png`.
- Timing after install: preprocess 1.0 s, model load 4.1 s, inference 1.75 s, mesh extraction 2.1 s, texture bake 6.8 s, total 16.0 s.
- Result: blobby waxy body, face gone, guitar merged with torso, muddy gray texture. Vertex-color query in upstream returns constant gray (0.4); texture bake was fixed for CUDA and still looked wrong. Negative baseline only; no Sunghoon TripoSR run was needed.

### 2. Hunyuan3D-2mini-Turbo geometry (accepted for drafts)

- Repo: `Hunyuan3D-2/` (Tencent-Hunyuan/Hunyuan3D-2, commit as cloned 2026-12-22), venv `hunyuan-venv/`.
- Shape weights: `tencent/Hunyuan3D-2mini`, subfolder `hunyuan3d-dit-v2-mini-turbo`, `model.fp16.safetensors` 3.82 GB, downloaded directly to `cache/local_models/tencent/Hunyuan3D-2mini/hunyuan3d-dit-v2-mini-turbo/` (download 65.8 s at ~55 MB/s). `HF_HOME`/`HY3DGEN_MODELS` point at `reconstruction/cache/`.
- Environment: torch 2.7.1+cu128, torchvision 0.22.1+cu128, transformers pinned to 4.57.6, diffusers 0.35.1, huggingface_hub 0.36.2, tokenizers 0.22.2, accelerate 1.10.1, numpy 1.26.4, trimesh 4.6.1, xatlas 0.0.11. (Latest transformers 5.x renamed DINOv2 attention/MLP keys and could not load the checkpoint; transformers 4.57.6 + diffusers 0.35.1 works.)
- Custom override in `hunyuan_shape.py`; source `hy3dgen` is unmodified.
- Input: rembg u2net RGBA mattes of approved fronts (`outputs/jay_baseline_mc256_tex2048_matte.png` for Jay; `work/mattes/sunghoon_front_matte.png` for Sunghoon), passed as RGBA so Hunyuan's own recentering/white compositing applies.

| Run | Vertices | Triangles | Inference | Load | Wall total | Peak VRAM | Watertight |
|---|---:|---:|---:|---:|---:|---:|---|
| Jay mini-turbo r256 (`outputs_hunyuan/jay_hunyuan_mini_turbo_r256.glb`) | 85,691 | 171,410 | 40.2 s | 11.7 s | 54.2 s | 4.35 GB | false |
| Sunghoon mini-turbo r256 (`outputs_hunyuan/sunghoon_hunyuan_mini_turbo_r256.glb`) | 69,418 | 138,852 | 33.1 s | — | 46.6 s | 4.35 GB | false |
| Jay mini-turbo r384 (`outputs_hunyuan/jay_hunyuan_mini_turbo_r384.glb`) | 193,216 | 386,464 | 74.2 s | 19.1 s | 96.1 s | 4.65 GB | true |
| Sunghoon mini-turbo r384 (`outputs_hunyuan/sunghoon_hunyuan_mini_turbo_r384.glb`) | 156,620 | 313,260 | 74.0 s | 16.5 s | 93.3 s | 4.65 GB | false |

Settings: 5 steps, guidance 5.0, seed 12345, num_chunks 20000, fp16 safetensors. Hunyuan's MCSurfaceExtractor uses scikit-image marching cubes; FlashVDM was not enabled. `watertight=false` is reported by trimesh (thin/open prop parts); visual use is unaffected.

**Resolution/steps variants:** r384 is marginally crisper (hair locks, axe blade, crown/staff outline) and costs ~2.4x inference. Texturing r384 at 2048 produced black texel speckle with the projection bake (many tiny atlas charts), so the cleaner textured drafts use r256 meshes. r384 raw clay GLBs and previews are kept for optional re-texturing: `previews/jay_hunyuan_r384_clay_sheet.png`, `previews/sunghoon_hunyuan_r384_clay_sheet.png`.

### 3. Full Hunyuan3D-2 turbo shape check (rejected)

- Downloaded `tencent/Hunyuan3D-2/hunyuan3d-dit-v2-0-turbo/model.fp16.safetensors` (4.93 GB, 99.6 s).
- Jay r256: 73,105 vertices / 146,218 tris, inference 24.8 s, load 20.4 s, peak VRAM 5.37 GB.
- Result was **worse** than mini: featureless mask-like face, no axe blade, thickened blob guitar. Preview `previews/jay_hunyuan_full_r256_clay_sheet.png`. Not pursued further; Sunghoon full run skipped.

### 4. Official Hunyuan Paint vs. custom projection

Official `Hunyuan3DPaintPipeline` was not run: its custom CUDA rasterizer requires nvcc/CUDA Toolkit headers (MSVC Build Tools are present, nvcc is not) and it needs additional multi-GB Paint/delight weights. Instead `project_texture.py` bakes Flow turnarounds directly onto the Hunyuan mesh:

1. Fresh xatlas UV unwrap at 2048, padding 4.
2. Per-pixel barycentric rasterization in atlas space (not vertex colors) of triangles.
3. Views: approved Flow **front** matte (rembg u2net); Flow **back** turnaround matte (`jay_back_v2.jpg`, `sunghoon_back_v1.jpg`); Flow **side** turnaround matte (`jay_side_v2.jpg`, `sunghoon_side_v1.jpg`). The side turnaround shows the character facing image-right, treated as camera on mesh -X; a mirrored virtual copy covers the unseen +X side.
4. Front/back views map the subject matte bbox independently in X and Y. Side views use uniform height scale, centered in depth (the side bbox is widened by the staff/guitar, so stretching depth to the bbox misplaced textures).
5. Normals weight front/back by facing^2; side views are gated to |normal.z| < 0.65 to keep front/back surfaces clean. Colors multiply by view alpha.
6. Anti-aliased low-alpha fringe pixels (alpha < 0.9) are excluded from trusted weights; silhouette texels with insufficient solid coverage receive the nearest valid atlas texel via distance transform; then 8 iterations of gutter dilation.
7. Export PBRMaterial (baseColorTexture embedded PNG, metallic 0, roughness 0.85, doubleSided), TextureVisuals UVs via trimesh; reload validation confirms one geometry, UV present, `baseColorTexture` present, `PBRMaterial`.

Bake times: xatlas ~42 s and per-pixel projection ~31 s for r256; r384 ~120 s unwrap + longer rasterization. Outputs are verifiably real GLBs with embedded PNG (not texture references); `*_albedo.png` is also saved.

Other Flow assets (`jay/sunghoon` threequarter, closeup) were not used: the 3/4 images are close to frontal and are not camera-calibrated to the mesh; closeups have different framing. No 3D Ai-derived texturing was claimed.

## Visual quality (inspected actual rendered GLBs)

Previews are rendered from the written GLB files with a standalone moderngl offscreen renderer (`render_glb.py`), with simple two-light key/fill shading. glTF texture/UVs were verified by visual inspection. Clay renders use the same mesh with no texture.

**What works (front, 3/4, back):**
- Jay: recognizable face shape/eyes/brows/mouth and dark parted hair; red-black plaid shirt with visible grid, collar, button placket, rolled sleeve cuffs; diagonal strap and belt; pockets/seams on blue jeans; red lace-up boots; red guitar neck, frets and headstock with tuning pegs over the shoulder; axe blade edge visible on views. Front 3/4 reads immediately as the approved Flow character.
- Sunghoon: recognizable face, dark hair, gold crown with points; gold blue-gem brooch; magenta patterned tunic with gold filigree border and embroidery; puffed pink/white sleeves and bows; belt; magenta trousers; purple boots with gold-trimmed cuffs; golden staff with blue star jewel at the top held in the right hand.
- Back views correctly show the rear hair, tunic/jeans cut, guitar body/axe shape on Jay; Sunghoon back shows cape-like V yoke and gold trim, staff behind.

**Defects / limitations (honest):**
- Geometry is soft "generated scan" quality, not hand-modeled: fingers are fused/mitten-like, facial geometry has only coarse nose/eye/brow relief, ears/props ornamentation simplified. Staff head/blue star is melted in raw silhouette; crown points are soft. Guitar headstock/tuning pegs and axe blade are approximate, axe blade sits close to the body.
- Texture is a projection bake, not a solved texture: fine gold filigree/plaid is present but blurred in places; face texture can look slightly noisy/smeared at close range; lighting from the source views is baked into albedo (not re-lightable physically).
- Side views are the weak axis. With only one Flow side image, the right side is moderate (profile face readable; jeans/shirt/guitar colors mostly right) while the mirrored left side contains noisy streaks and contaminated color from asym­metric props (staff/guitar). Back/3/4 views can show small dark or wrong-colored seam speckles at sleeve/trouser edges and silhouette. No true 360-degree clean texture exists in this pass.
- Earlier `*_multiviewproj_tex2048.glb`, `*_v2_*`, `*_v3_*`, `*_v4_*`, `*_v5_*` experiments are kept for audit only; some have beige gaps or dark speckle. Use the `_clean_` files.
- r384 textured bakes `outputs_textured/jay_hunyuan_r384_multiviewproj_tex2048.glb` and `outputs_textured/sunghoon_hunyuan_r384_multiviewproj_tex2048.glb` exist and encode all geometry but show visible black stipple/seam noise in previews (`previews/*_r384_textured_sheet.png`); not recommended as final.

**What would be needed for production quality (not done here):** official Hunyuan3D-2.1 shape+paint or equivalent with CUDA rasterizer and multi-view diffusion, or a higher-fidelity character-specific model; calibrated multi-view camera poses; retopology/UV cleanup/hand-painted or neural texture bake; rig/skeleton and animation-ready topology; validation against strict face/prop likeness.

## Licenses and dependency notes

- **TripoSR**: MIT (source, pretrained weights, demo per upstream README). `TripoSR/LICENSE`.
- **Hunyuan3D-2 / 2mini**: Tencent Hunyuan 3D 2.0 Community License Agreement (`Hunyuan3D-2/LICENSE`). Important: territory excludes EU, UK and South Korea; contains acceptable-use and commercial-scale terms (see LICENSE section 4). Outputs were produced in this environment; anyone redistributing the weights/works or using commercially should review the agreement. The source repo is not MIT.
- **rembg 2.0.69 / u2net ONNX** (u2net.onnx downloaded to user cache by rembg, not redistributed here), onnxruntime 1.32.0. Check rembg MIT and U^2-Net model license for redistribution.
- **xatlas 0.0.9** (TripoSR venv) / 0.0.11 (Hunyuan venv), **trimesh 4.0.5 / 4.6.1**, **moderngl 5.10.0**, **Pillow 10.1.0**, **opencv-python-headless 4.11**, **scikit-image 0.26.0**, **diffusers 0.35.1**, **transformers 4.57.6**, **accelerate 1.10.1**, **numpy 1.26.4**, **PyTorch 2.7.1+cu128** — all third-party; verify each license before commercial redistribution.
- Flow images (`flow-output/approved/...`, `flow-output/{jay,sunghoon}/...`) were supplied by the project; their generation/usage terms are outside this reconstruction scope. The GLB textures embed projected pixels from those images.

## Dataset / inputs used

- `character-production/flow-output/approved/jay_marshall_front.jpg` (1530x2720, sha256 299351af...)
- `character-production/flow-output/approved/sunghoon_gumball_front.jpg` (1530x2720, sha256 fe516b53...)
- Texture-only references: `flow-output/jay/jay_back_v2.jpg`, `jay_side_v2.jpg`; `flow-output/sunghoon/sunghoon_back_v1.jpg`, `sunghoon_side_v1.jpg`.
- Mattes saved in `outputs/` (Jay front) and `work/mattes/` (Sunghoon front; both back/side). `make_mattes.py` and `work/make_sunghoon_front_matte.py` reproduce them.

## Reproduce (PowerShell, from reconstruction/)

```powershell
# TripoSR baseline (venv already has torch cu128; run.py --bake-texture also works after local patches)
.\venv\Scripts\python.exe reconstruct.py --image ..\flow-output\approved\jay_marshall_front.jpg --name jay_baseline_mc256_tex2048 --mc-resolution 256 --texture-resolution 2048 --matte u2net
# Hunyuan shape (weights must exist under cache/local_models/tencent/...)
$env:HY3DGEN_MODELS="$PWD\cache\local_models"; $env:HF_HUB_OFFLINE='1'
.\hunyuan-venv\Scripts\python.exe hunyuan_shape.py --matte outputs\jay_baseline_mc256_tex2048_matte.png --name jay_hunyuan_mini_turbo_r256 --resolution 256 --steps 5 --guidance 5.0
.\hunyuan-venv\Scripts\python.exe hunyuan_shape.py --matte work\mattes\sunghoon_front_matte.png --name sunghoon_hunyuan_mini_turbo_r256 --resolution 256 --steps 5 --guidance 5.0
# Texture projection (final drafts)
.\venv\Scripts\python.exe project_texture.py --mesh outputs_hunyuan\jay_hunyuan_mini_turbo_r256.glb --name jay_hunyuan_r256_multiviewproj_clean_tex2048 --view "front:outputs\jay_baseline_mc256_tex2048_matte.png:+1" --view "back:work\mattes\jay_back_matte.png:-1" --view "sideR:work\mattes\jay_side_matte.png:+1" --texture-size 2048 --side-gate 0.65
.\venv\Scripts\python.exe project_texture.py --mesh outputs_hunyuan\sunghoon_hunyuan_mini_turbo_r256.glb --name sunghoon_hunyuan_r256_multiviewproj_clean_tex2048 --view "front:work\mattes\sunghoon_front_matte.png:+1" --view "back:work\mattes\sunghoon_back_matte.png:-1" --view "sideR:work\mattes\sunghoon_side_matte.png:+1" --texture-size 2048 --side-gate 0.65
# Previews
.\venv\Scripts\python.exe render_glb.py --glb outputs_textured\jay_hunyuan_r256_multiviewproj_clean_tex2048.glb --out previews\jay_hunyuan_r256_clean_textured_sheet.png --size 700 --az 0 45 90 135 180 225 270 315 --el 8 --zoom 1.35 --sheet previews\jay_hunyuan_r256_clean_textured_sheet.png --sheet-cols 4 --labels
```

Local patches applied for reproducibility: `TripoSR/tsr/models/isosurface.py` (scikit-image marching-cubes fallback when torchmcubes is unavailable), `TripoSR/tsr/bake_texture.py` (move query positions to scene_code device and detach color before `.numpy()`), `TripoSR/run.py` unchanged. TripoSR requirements originally pin old versions; installed compatible versions and numpy was pinned to 1.26.4 after a parallel pip race upgraded it. `hunyuan-venv` is separate; no changes to installed ComfyUI or other project paths.

## Time log

- ~17:04 start; recon, venv, downloads, TripoSR deps/torch ~17:04-17:15; TripoSR baseline GLB 17:14; visual rejection.
- 17:15-17:20 clone/read Hunyuan, direct 3.82 GB download; 17:20-17:23 dependency/version fixes; 17:24 first Hunyuan r256 mesh; 17:26-17:28 first multiview textured candidates; 17:34-17:44 full-model check, r384 variants, projection improvements, final drafts. Total wall ~45 min including failed attempts and downloads.
- Caches under `reconstruction/cache/`, venvs under `reconstruction/venv` and `reconstruction/hunyuan-venv`; can be deleted after preserving outputs/scripts.

## File map

- Scripts: `reconstruct.py` (TripoSR), `hunyuan_shape.py`, `project_texture.py`, `render_glb.py`, `make_mattes.py`, `download_direct.py`, `download_hunyuan_full.py`, `work/make_sunghoon_front_matte.py`.
- Final textured drafts: see top table.
- Raw geometry: `outputs_hunyuan/*.glb` + `*_meta.json`.
- Baseline: `outputs/jay_baseline_mc256_tex2048.glb`, `outputs/jay_vertexcolor_mc256.glb`.
- Preview renders: `previews/*.png`; logs: `*.log`; metadata: `*_meta.json`.
- Run artifacts from experiments (intermediate textures, pre-project GLBs, etc.) remain for audit; only the top-table files are recommended for evaluation.
