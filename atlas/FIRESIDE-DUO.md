# Jay & Sunghoon at the fireside

Jay (Marshall Lee) and Sunghoon (Prince Gumball) live at the fireside terrace on the Hill. They use rigged, animated runtime GLBs with cutout fallbacks:

- Jay: `jay_marshall_v6.glb` — **6,781,196 bytes (~6.47 MiB)**, 14 animation clips.
- Sunghoon: `sunghoon_gumball_v47.glb` — **7,054,288 bytes (~6.73 MiB)**, 15 animation clips.
- Fallbacks: `jay.webp` / `sunghoon.webp` (2D cutouts, used only if a GLB fails to load).

## Loading behaviour

The app starts with `goTo('hill', true)`. That calls `ensureResidents()`, which caches a single promise and starts loading both GLBs asynchronously during initial startup because the default view is the Hill. The world build does not await this promise: the renderer, animation loop and loading-veil removal do not wait for the characters. Requesting the Hill or Fireside preset again reuses the cached promise, so models are not downloaded twice and duplicate residents are not created. `?residents=0` hides them.

## Run

```powershell
cd atlas\web
npm ci
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
```

Open `http://127.0.0.1:8123/`. Main destinations are World, Hill, Candy Kingdom and Ice Kingdom; Fireside, Candy Market and Frozen Lake are internal camera presets.

## Assets and code

- `atlas/web/characters/residents.js` — character loading, model preparation, rig animation, resident movement, gestures and click/hover interaction.
- `atlas/web/core/assets.js` — shared asset loading and model preparation.
- `atlas/web/controls/camera.js` — camera presets and navigation triggers (calls `ensureResidents()` for Hill/Fireside).
- `atlas/web/stage-assets.mjs` — copies runtime assets (including the character GLBs and fallback images) into `atlas/web/assets/`.
- `atlas/assets/characters/` — current runtime character files.
- `atlas/assets/characters/originals/` — original GLBs preserved before optimization (byte-identical to the pre-optimization runtime files).
- `atlas/assets/characters/source/` — static source exports, where present.
- `archive/character-production/` — historical Flow/Blender production material (recovered from `8acb58e`; see its README for approved vs scrapped material).

Character generation scripts (`make_character_glbs.py`, `rig_characters.py`) are not tracked in this repository and cannot be recovered from its Git history; the rigged GLBs are checked-in deliverables.

## Optimized models

The runtime GLBs were optimized by commit `7f63812` (textures converted to WebP and capped at 2048 px, Meshopt quantization/compression, unused-data pruning with all used attributes kept). `residents.js` registers three.js's `MeshoptDecoder` on the GLTFLoader. Total pair size dropped from 72,634,996 bytes to 13,835,484 bytes (−80.9%).

Verified against the preserved originals with `@gltf-transform` decoding plus the live browser harness:

- Jay: 25 nodes, 2 meshes, 2 materials, 1 skin / 22 joints, 267,827 vertices, 299,997 triangles, 14 clips.
- Sunghoon: 91 nodes, 68 meshes, 18 materials, 1 skin / 22 joints, 222,685 vertices, 364,780 triangles, 15 clips.
- Node names/hierarchy, joint lists, material factors and all animation channel targets/key times/output values match the originals (only sub-1e-6 float noise from quantization; skin weights normalized).
- Both load in headless Edge as rigged models (not cutouts) with matching bounds, textures and clips; before/after captures are in `atlas/qa-cleanup/05-fireside-before.jpg` and `05-fireside-after.jpg`.

## Behaviour

- Jay stays on the left of the fire: music, rest, warm, walk, view.
- Sunghoon stays on the right: staff practice, rest, walk, look, view.
- Routes are checked for terrain grade and collider clearance at startup; blocked excursions are omitted.
- Clicking a resident triggers a wordless in-world reaction (riff / flourish). No dialogue, panels or extra modes.

## Limits

- Faces and outfits derive from existing reference art; likeness is limited by those sources.
- Residents live only around the Hill / fireside, not in every kingdom.
- No lip sync or voice.
