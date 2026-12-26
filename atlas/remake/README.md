# Atlas hero-asset remake

Tracked, script-driven source for the two rebuilt hero environment assets. The original
GLBs could not be recovered; these are new stylised originals.

## Build

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
& $blender -b --factory-startup --python atlas\remake\build_tree.py
& $blender -b --factory-startup --python atlas\remake\build_treehouse.py
```

Outputs are written directly to `atlas/assets/models/`:

| File | Content |
|---|---|
| `gnarled_tree.glb` | 2,052 tris, 5 materials — crooked trunk, buttress roots, boughs, leaf clumps |
| `treehouse.glb` | 10,421 tris, 27 materials — trunk + twin-gable treehouse + stair + bridge + lookout |

Check, stage and serve:

```powershell
python atlas\remake\validate_assets.py
node atlas\web\stage-assets.mjs
cd atlas\web
python -m http.server 8123 --bind 127.0.0.1
```

`stage-assets.mjs` copies these two files (and the other web-only assets) into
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
