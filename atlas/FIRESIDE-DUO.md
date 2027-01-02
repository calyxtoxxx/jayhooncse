# Jay & Sunghoon at the fireside

Jay (Marshall Lee) and Sunghoon (Prince Gumball) live at the fireside terrace on the Hill. They use rigged, animated GLBs: `jay_marshall_v6.glb` (29.5 MB, 14 clips) and `sunghoon_gumball_v47.glb` (43.1 MB, 15 clips), with `jay.webp` / `sunghoon.webp` as cutout fallbacks if a GLB fails to load.

Characters load lazily: `ensureResidents()` caches one promise and is triggered (not awaited) when the Hill or Fireside preset is requested, so the world starts without waiting for the models. `?residents=0` hides them.

## Run

```powershell
cd atlas\web
node stage-assets.mjs
python -m http.server 8123 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8123/`. The main destinations are World, Hill, Candy Kingdom and Ice Kingdom; Fireside is an internal camera preset, not a main destination.

## Assets and code

- Runtime GLBs: `atlas/assets/characters/jay_marshall_v6.glb`, `atlas/assets/characters/sunghoon_gumball_v47.glb`.
- Static sources: `atlas/assets/characters/source/`.
- Generation: `atlas/web/tools/make_character_glbs.py` (static exports), `atlas/web/tools/rig_characters.py` (rig, retarget, clips, skinning).
- Runtime: `atlas/web/app.js` — `buildResidents()`, `createResident()`, `updateResidents()`, click/hover raycast after the resident setup.
- Staging: `atlas/web/stage-assets.mjs` copies the `characters` folder.
- Historical production material: `archive/character-production/` (recovered from `8acb58e`; see its README for approved vs scrapped material).

## Behaviour

- Jay stays on the left of the fire: music, rest, warm, walk, view.
- Sunghoon stays on the right: staff practice, rest, walk, look, view.
- Routes are checked for terrain grade and collider clearance at startup; blocked excursions are omitted.
- Clicking a resident triggers a wordless in-world reaction (riff / flourish). No dialogue, panels or extra modes.

## Limits

- Faces and outfits derive from existing reference art; likeness is limited by those sources.
- Residents live only around the Hill / fireside, not in every kingdom.
- No lip sync or voice.
