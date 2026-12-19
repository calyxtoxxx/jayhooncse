# Atlas hero-asset remake

Tracked, script-driven source for the four rebuilt hero assets. The original
GLBs could not be recovered; these are new stylised originals.

## Build

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python atlas\remake\build_tree.py
& $blender -b --factory-startup --python atlas\remake\build_treehouse.py
& $blender -b --factory-startup --python atlas\remake\build_characters.py
```

Outputs are written directly to `atlas/assets/models/`:

| File | Content |
|---|---|
| `gnarled_tree.glb` | 2,052 tris, 5 materials — crooked trunk, buttress roots, boughs, leaf clumps |
| `treehouse.glb` | 10,421 tris, 27 materials — trunk + twin-gable treehouse + stair + bridge + lookout |
| `jay.glb` | 11,390 tris, 21 materials, 18-bone armature, `Guitar` clip |
| `sunghoon.glb` | 13,126 tris, 17 materials, 18-bone armature, `Idle` clip |

Check, stage and serve:

```powershell
python atlas\remake\validate_assets.py
node atlas\web\stage-assets.mjs
cd atlas\web
python -m http.server 8123 --bind 127.0.0.1
```

`stage-assets.mjs` copies these four files (and the other web-only assets) into
the gitignored `web/assets/`. The models themselves are deliberately tracked
in git now (`atlas/assets/models/*.glb` is whitelisted in the root
`.gitignore`) so they cannot be silently lost again.

## Design

- Blender 5.3.1, Z-up, 1 unit = 1 m, front toward -Y (becomes +Z in glTF).
- Treehouse uses the measurements from
  `visual-direction/reference/treehouse/README.md`: 9.9 m house width, 5.1 m
  trunk base, deck at 4.30 m, right ridge 9.15 m, bridge span ~5.6 m, lookout
  bough on the right. The wooden tree is from `treegen.py`; the house, roofs,
  stair, bridge, lookout, windows, chimney and dressing are in
  `build_treehouse.py`.
- Characters use one mesh per bone group (a multi-material mesh per part) and
  rigid bone parenting rather than skin weights. This avoids the old
  skinned-to-toon black-shell problem and still lets the armature actions move
  the rigid parts. `loadModels()` attaches `gltf.animations` to the scene so
  `buildCharacters()` can find `Guitar` / `Idle`.
- Materials in the GLBs carry base colours and the plaid texture; the web
  world converts them to `MeshToonMaterial` via `celify()`. The cel pass
  (`toon` + inverted-hull `ink`) is restored in `web/app.js`.
- `render_preview.py` is only a QA helper: transparent-background Blender
  previews. The in-world screenshots are under `atlas/screenshots/`.

## Known simplifications

- The rebuilt treehouse is lighter than the original target (10.4k vs 25–35k
  tris) and uses 27 materials rather than the ≤12 target. Roof shingles, ivy,
  bunting, flower boxes, lanterns and the rope-bridge rag rails are modelled
  as grouped low-poly geometry.
- The characters are clean stylised figures, not photogrammetry likenesses.
  Jay has the plaid shirt, jeans, sneakers and guitar; Sunghoon has the crown,
  pink royal outfit and scepter. One loop clip each (3.96 s at 24 fps).
- The old native-game LODs, seven-clip set and facial blendshapes were not
  recreated; this remake targets the web world first.
