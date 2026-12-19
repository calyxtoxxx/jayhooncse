# The Hill Above — world audit, 20 Dec 2026

Scope: the web world actually launched at `http://127.0.0.1:8123/index.html`.
The native Bevy build was **not** run: this machine has no `cargo`, `rustc`, Visual
Studio build tools or `atlas/target/`, and the repo has no built `hill.exe`.

## Verdict

The renderer is not broken and the RTX 5060 Ti is doing its job (WebGL2 / ANGLE,
canvas 1576x908, no JavaScript exceptions, loading overlay clears). The world is
wrong because it is being built **without its assets**, and the missing-asset
fallback hides that failure. A half-applied "realistic" pass then contradicts
the cel-shaded world the README describes.

## Resolved 20 Dec 2026

The four lost hero GLBs were rebuilt from scratch by the generators in
`atlas/remake/`. They are now tracked in `atlas/assets/models/`,
`stage-assets.mjs --check` reports 46/46 files, the page loads with no warning
and no exceptions, both characters are enabled by default, and the toon/ink
cel pass is restored (retiring `_realistic.ps1`). See `REMAKE-PLAN.md` for the
rebuild decisions and per-asset stats.

## Fix applied (20 Dec 2026)

- Added `web/stage-assets.mjs`; it copies the four ground/grass textures from
  `assets/textures/adventure/`, the 56 staged Kenney models from
  `assets/free/kenney/`, and five tree GLBs from the full packs (61 GLBs in
  `web/assets/kenney/`). `--check` is read-only. This replaces the temporary
  junctions used in the experiment below.
- Patched `app.js` so missing models log `MISSING WORLD ASSET`, expose
  `window.__assetFailures`, and show a visible `#asset-warning` banner instead
  of only a console warning.
- Normalised the stray invalid UTF-8 punctuation in `app.js` / `index.html`
  (the HUD separators were rendering as replacement glyphs).
- Updated the web run instructions and the false "no GLB assets" claim in the
  README.
- At this checkpoint the four hero GLBs were still missing (see below). They
  were not found in git history, GitHub releases, any F: pack, or
  C: user/temp/recycle folders; they were remade later that day.
- After the fix: 42/46 manifest paths present (the four remaining are the hero
  GLBs); a clean load has no JS exceptions, only those four 404s. The hill
  screenshot has mean saturation 31.2 and 25.2% greenish pixels (was 16.6 /
  2.4% at baseline). Evidence: `screenshots/diagnosis/after-staged-hill.png`
  and `after-staged-world.png`.

## P0 — the world is asset-starved

Measured on the untouched app in a clean headless Edge:

| Check | Result |
|---|---:|
| Model files loaded into `MODELS` | **0** |
| Unique paths in `MANIFEST` | 45 (48 entries) |
| Failed network requests at load | **52** |
| Material textures with no image | 3 (ground map / normal / roughness) |
| Scene meshes / triangles | 3007 / ~1.07M |
| JS exceptions other than a synthetic pointer-lock test | 0 |

`web/assets/` does not exist in this clone. The `.gitignore` excludes
`atlas/web/assets/` and `atlas/assets/models/`; the repository has one commit
and none of those binaries are in git history. Nothing matching the four hero
models exists anywhere on `F:`.

### The four missing hero files

- `assets/models/treehouse.glb`
- `assets/models/gnarled_tree.glb`
- `assets/models/jay.glb`
- `assets/models/sunghoon.glb`

`buildTreehouseReal()` puts the entire treehouse block inside `if (MODELS.treehouse)`.
When that file is missing, the web world also loses the grass mound, root
boulders, the 14-step stair ramp and the 26 stepping stones. What remains at the
hill is a firepit, two very simple stand-in figures and nine primitive cottages.
`actors` is empty; with no `jay`/`sunghoon` models the characters cannot appear.
The 190 woodland pine placements and 8 hero gnarled-tree placements also call
`place()` and silently do nothing when the model is not loaded.

### Paths do not match the files that ARE in the repo

Even when files exist, the app asks for the wrong root:

- textures: app asks `assets/textures/grass_ground/...` and
  `assets/textures/leafy_grass/diffuse.jpg`; the files are under
  `atlas/assets/textures/adventure/...`
- Kenney kits: app asks `assets/kenney/...`; staged files are under
  `atlas/assets/free/kenney/...`
- the four missing tree variants (`tree.glb`, `tree-high.glb`, `tree-crooked.glb`,
  `tree-high-round.glb`) are not in the staged folder, but do exist in the full
  un-staged packs at `atlas/assets/free/packs/kenney/fantasy-town-kit/Models/GLB format/`.
  `tree_default.glb` is likewise in the nature-kit full pack.

Audit of the 45 unique manifest paths: **0 already under `web/assets`, 37
recoverable by linking/remapping the staged Kenney folder, 4 more tree paths
recoverable from the full packs, 4 hero models absent everywhere.**

### Controlled test: link the recoverable assets

I first tested with two gitignored junctions (now replaced by the staged copies
from `stage-assets.mjs`):

- `web/assets/kenney` -> `atlas/assets/free/kenney`
- `web/assets/textures` -> `atlas/assets/textures/adventure`

Reloading the diagnostic copy then gave:

| Check | Before | After partial staging |
|---|---:|---:|
| Model keys loaded | 0 | **38** |
| Failed material textures | 3 | **0** |
| Scene meshes | 3007 | **3642** |
| Unique materials | 51 | **686** |
| Draw calls, hill view | 159 | 290 |
| Draw calls, World view | 2780 | **3393** |
| Screenshot mean RGB, hill | (172, 181, 185) pale blue-grey | (104, 106, 88) |
| Mean saturation range, hill | 16.6 | 23.6 |
| Pixels classed greenish, hill | 2.4% | 8.8% |

So the washed-out, nearly monochrome look is explained mainly by the four
missing terrain/grass textures. The world gets markedly darker, greener and
more legible with them. It still has no treehouse, no hero trees and no actors.
Eleven failed requests remain (the 4 hero GLBs, 4 tree GLBs, two fallback tree
attempts, favicon).

Evidence: `atlas/screenshots/diagnosis/before-*.png`,
`after-assets-partial-*.png`, `snapshot-before.json`,
`snapshot-after-partial-assets.json`.

## P1 — visual identity is mid-change and README is stale

- README and the app header say "one cel language: MeshToonMaterial, ink
  outlines, toon bands". The running code says otherwise:
  `toon()` returns `new THREE.MeshStandardMaterial(...)` and has the comment
  "Realistic pass: flat toon shading is replaced by a physical material";
  `ink()` is an empty `return mesh` with the comment "Ink outlines belonged to
  the cel pass; the realistic pass has none."
- `web/_realistic.ps1` is the patch that did this. It also swapped terrain and
  grass to textured Standard materials. The rest of the README still describes
  the cel build, the characters gated behind `?chars=1`, and the old section
  that says the web version uses "no GLB assets (everything procedural)" while
  `loadModels()` clearly requires them.
- Even after the texture fix, mean saturation on the hill is 23.6 versus 65.6
  in `visual-direction/frames/world-hill.jpg`; the image is still far from the
  warm, saturated golden-hour direction. There are no ink outlines and the
  Standard materials read flatter/softer than the concept.

## P1 — scale/performance and the web build's own known gaps

- After partial staging there are **686 unique materials** and 3,393 draw calls
  in the World overview (290 at the hill). Cause: `celify()` creates a fresh
  material for every mesh of every placed clone; no material reuse, instancing
  or LOD for placed kit models. This is a clear draw-call scalability risk even
  though the headless page kept rendering.
- Rigged GLBs are explicitly gated off: README reports they render as black
  shells at the wrong scale and only load with `?chars=1`. Without the GLBs the
  actors array is empty either way.
- Web remake limits (README + code): no NPCs, no animation clips, no audio, no
  interiors, static figures, simple primitive kingdoms, no collision on the
  detailed world geometry.
- `walk` mode (code-verified) supports only terrain-height following + **three
  collision circles**: treehouse trunk (r=9), candy castle (r=34), ice mountain
  (r=46). Players pass through cottages, walls, gates, market stalls and props,
  cannot climb the treehouse stairs/decks by platform collision (the stair
  geometry is also absent while the treehouse is missing). The start position
  is taken from `camera.position.x/z`, not from the point being looked at.
- Shadow frustum follows `controls.target` only. In walk mode the controls are
  disabled and `controls.target` is not updated, so shadows can fall behind
  after walking away from the last orbit view.
- Basic motion does work: a synthetic `V` toggled walk mode, HUD changed, `W`
  moved the player from (78, 4.75, 96) to (72.16, 4.56, 88.63) in 1.5 s and
  terrain height was followed correctly.

## Native build

Not runnable here. README itself lists the native open gaps: sky vertical seam,
flattened shadows on large planes, box-primitive buildings, unverified on-foot
routes, no footsteps/dialogue/music, hands/props still fused, character
blend-shapes not driven, no interior. Those are documented rather than
runtime-verified in this audit.

## Fix order

1. Stage the assets in `web/assets` (or change one asset-root constant):
   textures from `assets/textures/adventure`, Kenney kits from
   `assets/free/kenney`, four tree GLBs from the full packs.
2. Recover the four hero GLBs: `treehouse.glb`, `gnarled_tree.glb`, `jay.glb`,
   `sunghoon.glb`. They are not in the clone; restore from the old machine or
   regenerate. Until `treehouse.glb` exists the hero hill cannot be right.
3. Make missing assets fail loudly (or at least show an on-screen "N assets
   failed") instead of swallowing 404s with `console.warn`.
4. Decide the art direction: revert the realistic patch to restore cel/toon/ink,
   or finish it and delete the cel claims from README. Then update the README
   and HUD to match.
5. Reuse materials / instance model clones, then measure real window FPS.
6. Fix character rendering (`?chars=1`), then add proper walk collisions,
   stairs, doors and interactions if the web build is to be playable.
7. Install Rust + MSVC only if the native Bevy world is the actual target; the
   web world is a parallel remake, not the game.
