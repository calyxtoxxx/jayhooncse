# JAYHOON — human-form base images + faithful 3D reconstruction

**Jay of ENHYPEN as Marshall Lee · Sunghoon of ENHYPEN as Prince Gumball — human form, costumes only**

> **Status — 16 Dec 2026:** base images are locked to **B / B**. Pass 2 has produced real 3D GLBs
> via **Pixal3D/TRELLIS.2** and a two-pass head merge. These are the current models.
> The old Qwen key art, first-pass GLBs, sheet and film are archived in
> [`archive/pass-1-qwen-blender/`](archive/pass-1-qwen-blender/) and superseded.
> **No pass-2 film has been rendered yet** — the fframes film still needs to be rebuilt from these models.

## Game-ready rebuild (18 Dec 2026)

The game project has a rebuilt derivative of these pass-2 meshes in
`E:\jayhoon cse\atlas\assets\models\game\`:

- `jay-lod{0,1,2}.glb` and `sunghoon-lod{0,1,2}.glb`: 220k / 60k / 16k
  triangles, full arm/hand rigs (19 / 18 joints), 7 clips and 4 facial
  blendshapes each; all six files total 57.7 MiB (down from 223.4 MiB for the
  two previous game models).
- Built by `atlas/tools/characters/build_characters.py`; evidence in
  `atlas/renders/char/characters-rig-sheet.jpg` and `characters-faces-sheet.jpg`.
- This is a game-LOD and rigging derivative, **not** a new reconstruction:
  the fused hands/guitar and scepter are segmented and bound rigidly rather
  than remodeled, hair is still sculpted clumps, and the neck seam and
  likeness are unchanged. The source GLBs and pass-2 review sheet above remain
  the reference record.

## Current deliverables

| File | What it is |
|---|---|
| [`deliverables/pass2-model-review.png`](deliverables/pass2-model-review.png) | **Best first look.** Base image → 3D full body → 3D face, for both people, with honest limits. |
| [`deliverables/jay-faithful.glb`](deliverables/jay-faithful.glb) | Jay / Marshall Lee — merged full-body + tight 4K face, 88.9 MB. |
| [`deliverables/sunghoon-faithful.glb`](deliverables/sunghoon-faithful.glb) | Sunghoon / Prince Gumball — merged full-body + reference-first portrait face (restored), 112.8 MB. |
| [`deliverables/sunghoon-compare.png`](deliverables/sunghoon-compare.png) | Sharp refs → portrait source → restored 3D → rejected over-softened 3D. |
| [`references/sheets/sunghoon-reference-sheet-hires.jpg`](references/sheets/sunghoon-reference-sheet-hires.jpg) | New sharp identity sheet (supplied portrait + Jan 2026 tux + 2022 event). |
| [`base-images/sunghoon-portrait-opt2.jpg`](base-images/sunghoon-portrait-opt2.jpg) | The reference-first portrait; source for the current (restored) face. |
| [`models/pass2/`](models/pass2/) | Raw full-body GLBs, raw head GLBs, merged GLBs, `.blend`, and validation renders. |
| [`deliverables/base-image-options.png`](deliverables/base-image-options.png) | Flow base-image review sheet, A/B for both. **B/B chosen.** |
| [`deliverables/base-jay-marshall-B.jpg`](deliverables/base-jay-marshall-B.jpg) · [`base-sunghoon-gumball-B.jpg`](deliverables/base-sunghoon-gumball-B.jpg) | Chosen base images, 1752×2336. |
| [`references/sheets/`](references/sheets/) | 2×2 identity sheets fed to Flow. |
| [`research/likeness-references.md`](research/likeness-references.md) · [`character-bible.md`](research/character-bible.md) | Likeness reference trail and the earlier canon/face research. |
| [`flow-shots/`](flow-shots/) | Flow prompts, project captures and crops. |

## How the 3D was made (the “faithful” pipeline)

Faithful means **reconstructed from the chosen base image and checked against it**, not sculpted from
notes. The working pipeline is:

1. **Base image (Google Flow, Nano Banana 3, 3:4, 1752×2336).** Human form only: natural skin, eyes,
   hair, human ears, no fangs, no blue/pink skin; only the Marshall/Gumball wardrobe and props.
   References: supplied portraits + Kprofiles + Wikimedia Commons *Enhypen, June 2026* full-body photo
   (Jay second from left, Sunghoon third). See [likeness-references.md](research/likeness-references.md).
2. **Pixal3D single-image reconstruction, full body** (ComfyUI native workflow, `pixal3d_int8`
   + `trellis_2` VAEs, DINOv3, MoGe 2, BiRefNet; 2048 texture bake). This faithfully reconstructs
   outfit, silhouette, guitar, train/cape and colour layout, but a full-body face is too small for
   the face to survive.
3. **Pixal3D second pass on a tight face crop** of the same base image, face filling the frame
   (`jay-face-tight.jpg`, `sunghoon-face-tight.jpg`), baked at 4096. This is the likeness pass: it
   recovers open eyes, brows, nose, mouth, mole placement and hair mass at high resolution. An
   earlier, wider head crop was softer; the tight pass replaced it.
4. **Blender merge.** The head bust is aligned to the full-body mesh using measurements from both
   reconstructions (head width, head centre, face-front depth, head top), the old head/neck column is
   removed from the body, and the two are joined into one GLB. Render validation: front, 3/4, face,
   side/back and base overlay.
5. **Inspection against the base.** The review sheet is the evidence: base → full body → face.

### Engine facts

- Models installed on this machine: `pixal3d_int8_convrot.safetensors` (5.3 GB),
  `trellis_2_int8_convrot.safetensors` (5.0 GB), `trellis_2_shape_vae_bf16`, `trellis_2_texture_vae_bf16`,
  `dino_v3_L_naf_fp32`, `moge_2_vitl_normal_fp16`, `birefnet`. ~15 GB total.
- Workflow: ComfyUI native **Pixal3D & TRELLIS.2: Image to Model** (Qwen-free); driven through the
  ComfyUI frontend graph→prompt and `/prompt` API. Scripts and logs: [`tools/pixal3d/`](tools/pixal3d/).
- Full-body run: ~3.5–4 min; tight-face run (4096): ~7–13 min; on RTX 4060 8 GB with `--lowvram`,
  peak ~6.7 GB VRAM.
- Merged models: **Jay 1,102,723 tris / 88.9 MB**; **Sunghoon 1,360,711 tris / 112.8 MB**; 2 materials,
  6 images (2K body maps + 4K face maps); height normalised to 1.8 m; static.
- **Sunghoon face — reference-first + softness pass:** the early **Edit Image** attempt (project
  <https://flow.google.com/project/ffaddeab-42ac-4c43-bdae-9e7cd6b236de>) was rejected: it pushed
  the face sharper/gaunter, and leaned on a soft June 2026 airport crop. The current face starts from
  the **sharp reference sheet** (Jan 2026 tux + 2022 event + supplied portrait), not the blurry crop.
  A dedicated portrait (project <https://flow.google.com/project/18d2992f-deae-4df4-8b52-6c0d143cd926>,
  image `base-images/sunghoon-portrait-opt2.jpg`) improved likeness but was still a little too sharp.
  A **soft front-facing** follow-up (project
  <https://flow.google.com/project/bcc546b9-92c4-4cd4-be15-80b356cc0cf9>, image
  `base-images/sunghoon-soft-front-opt1.jpg`) was tried and **rejected**: it over-softened his eye,
  nose and jaw definition into a different, younger face. The reference-first portrait is restored
  as current. Rejected variants remain in `base-images/` and `models/pass2/` for the record;
  comparison: [`deliverables/sunghoon-compare.png`](deliverables/sunghoon-compare.png).

## What is faithful and what is not

**Working well**

- Costume, colour blocking, silhouette, pose, guitar/crown/cape/scepter and overall body proportions
  follow the base image closely. Side/back geometry is coherent (invented where the base hides it).
- The face is now reconstructed as a 3D face from a high-resolution crop of the base: open eyes,
  brows, nose, mouth, hair and Jay’s/Sunghoon’s likeness are present rather than melted.
- Jay’s mole, soft oval jaw, lifted almond eyes, full lips and black curtain hair; Sunghoon’s V-line,
  thick straight brows, high nose, thin upper lip, moles and natural dark hair under the crown all
  survive the reconstruction.

**Residual defects (visible in the review sheet)**

- Hands and guitar strings are fused/smeared — typical single-image reconstruction failure.
- Hair is chunky/sculpted, not individual strands; crown/ear/neck edges are rough.
- A seam and slight texture/colour break remains where the head bust meets the plaid/cape at the
  collar and shoulders (visible in the centred face close-ups; subtle at full-body distance).
- The face is smoother and a little younger-looking than the base. Sunghoon’s current (restored)
  face follows the sharp references — full cheeks, soft jaw, gentle eyes, natural brows, warm skin,
  slight smile — but still reads a little sharper than the real person. The later over-softened pass
  was rejected because it lost his eye/nose/jaw definition. Eyebrow reconstruction patches, hair
  edges and the collar seam remain rough. It is an AI reconstruction, not a scan.
- The reference-first portrait gives the best Sunghoon front-view balance so far; the front view is
  the strongest angle. Side/three-quarter are plausible but less exact. Any further tweak should be a
  light touch on brow/skin/expression, not a new face.
- No rig, no blendshapes, no retopology, no LODs. 1.3M tris per model is display/marketing weight, not
  game weight. No 3D-print/manifold validation.

**Verdict:** these are the first models that genuinely read as *the base-image Jay and Sunghoon wearing
the outfits*. They are a credible reconstruction proof, not a finished hero asset. The next pass
should be cleanup (hands/guitar prop replacement, neck/collar seam, hair cleanup, retopo/decimate)
and then the fframes film.

## Reproduce

```powershell
# 1. Base images: generated in Google Flow (see flow-shots/prompt-*.txt; projects below).
#    Chosen crops for reconstruction:
#    deliverables/base-jay-marshall-B.jpg, deliverables/base-sunghoon-gumball-B.jpg

# 2. Install the Pixal3D stack (once): tools\pixal3d\download_models.ps1
#    Restart ComfyUI so the loaders see the new models.

# 3. Reconstruct (ComfyUI running at 127.0.0.1:8188):
#    - submit full-body and head-crop workflows via ComfyUI UI / API
#    - scripts that load the workflow, submit, fetch results: tools\pixal3d\
#    Inputs are copied to ComfyUI\input\; outputs land in ComfyUI\output\3d\.

# 4. Merge head + body, export GLB and validation renders:
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup `
  --python tools\pixal3d\merge_head.py -- `
  models\pass2\jay-pixal-B.glb models\pass2\jay-head-B.glb models\pass2 jay-faithful2 `
  deliverables\base-jay-marshall-B.jpg
# Sunghoon: same with merge_sunghoon.py and sunghoon-*.glb

# 5. Review sheet
python tools\pixal3d\make_review.py
```

Flow projects: [Jay](https://flow.google.com/project/ed038aa0-f3da-41e5-8851-e11ef9a5eb75) ·
[Sunghoon](https://flow.google.com/project/e2afd9b2-a954-4740-9f36-521d1fd45b9f).

## Next step

1. Approve the B/B base or switch to A (the reconstruction scripts take any base image; A would need
   fresh Pixal3D runs).
2. Cleanup pass on these GLBs: replace fused hands/guitar strings with clean geometry, close the
   shoulder/neck seam, smooth/retopo to a usable poly count; keep the reconstructed face and textures.
3. Rebuild the **fframes 3D film, sheet and stills** from the cleaned models. The pass-1 film is not
   representative of these models and must not be reused.

## Archive

[`archive/pass-1-qwen-blender/`](archive/pass-1-qwen-blender/) — rejected Qwen key art, first-pass
GLBs, video, sheet and the old README. Superseded, not current.

Unofficial fan concept. Not affiliated with, sponsored by, or endorsed by the rights holders of
Adventure Time, ENHYPEN, or the likenesses of Jay and Sunghoon. Not for commercial use.
