# Hero-asset remake plan — 20 Dec 2026

The four lost files are `assets/models/treehouse.glb`, `gnarled_tree.glb`,
`jay.glb` and `sunghoon.glb`. All four are to be rebuilt from scratch. The
reference images and written specs survived; the old geometry and tool scripts
did not.

## Status — 20 Dec 2026: done

All four rebuilt models are in `atlas/assets/models/` and staged into the web
world. `node atlas/web/stage-assets.mjs --check` reports 46/46 files; the web
page loads with no warning and no exceptions. Generators and the plaid texture
are in this tracked folder. The cel pass is restored (toon + ink hulls), and
both characters are enabled by default. The rest of this document is the plan
that was followed and the measured targets behind it.

Actuals: treehouse 10,421 tris / 27 materials (lighter than the 25–35k / ≤12
materials target, but covers every structural beat); gnarled tree 2,052 tris /
5 materials; Jay 11,390 tris / 21 materials; Sunghoon 13,126 tris / 17
materials. Both animation clips are live in the browser. See
`atlas/remake/README.md` for the build commands and known simplifications.

## Decision

**Build them in Blender 5.3.1, with committed Python generators, as stylised
original models for the web world first.** Do not wait for another AI-3D run and
do not try to recreate the photogrammetry characters.

Why this route:

- Blender 5.3.1 is available via winget and matches the version the old
  pipeline used. One local install, no paid accounts or API credits.
- The treehouse has an actual measurement sheet; a scripted model can hit the
  known layout (two unequal gables, bay, switchback stair, bridge, right-bough
  lookout) much more reliably than a generic image-to-3D service.
- The old characters were already an awkward "photogrammetry patch soup" with
  fused hands and props, a collar seam and chunky hair. A clean stylised build
  fits this stylised world and can have a proper small rig.
- Every part stays editable and reproducible. **Generator + output will be
  tracked in git this time** — the loss happened because `tools/` and
  `assets/models/` were ignored.
- The source text and concept frames both call for an Adventure Time-like,
  hand-built, illustrated language. That is the art target.

This is a deliberate style choice: **clean stylised characters, natural human
skin/hair, costume and props carried over** (not blue/grey or pink skin, not
photoreal face textures). The character bible's `seoul` reading is the base;
signature moles, hair part, V-line/oval jaw, colours and props survive.
The portraits are likeness references, not face textures to paste on.

## Where things live

```
atlas/remake/                  # tracked: generators, shared libs, validation, previews
atlas/assets/models/           # outputs; unignore the four new files in .gitignore
atlas/web/stage-assets.mjs     # already copies atlas/assets/models -> web/assets/models
```

Install: `winget install BlenderFoundation.Blender` (5.3.1).
Run headless: `blender -b --python atlas/remake/build_tree.py` (one script per asset).
All modelling is script-driven; no GUI save needed. Outputs are glTF 2.0 `.glb`,
1 Blender unit = 1 m, Z-up in Blender, standard Y-up export.

Never rely on an ignored folder alone again. The final GLBs are small enough
(a few MB, not the old 100 MB sources) to commit directly next to their
generators, with a checksum/reference manifest.

## Assets, in build order

### 1. `gnarled_tree.glb` — shared tree generator

- Trunk with twist/crook, buttress roots, forks and boughs; leaf cards are a
  separate material and can be sparse.
- Target: about 15–30k tris, 2–3 materials (bark + leaves + accent), one UV set.
- Root origin at ground; root ends sink about 0.27 m as the old version did.
- Reuse the CC0 bark texture set already in `assets/textures/adventure/`
  (`bark_brown_02`), not new downloads.
- This generator also supplies the tree inside the treehouse. The standalone
  version is for the ring of hero trees `dressWorld()` places around the hill
  at scale 1.6–3.0.
- Validation: watertight trunk/roots, no loose verts, no non-manifold edges on
  the wood; check a 3/4 render and bounding box.

### 2. `treehouse.glb` — the hero set

Use the measured hill-a sheet in
`visual-direction/reference/treehouse/README.md` and its crops. Do not use the
two rejected Flow-derived images. Landmark targets from that sheet:

- house 9.9 m wide including the small right wing; main body 8.2 m; trunk base
  diameter 5.1 m; ridge 4.8 m above the balcony/deck; deck 4.30 m above ground;
  bridge 5.6 m; lookout platform 9.4 m from trunk centre;
- house sits in front of the trunk (trunk centre ≈ x 0; main house x
  −5.2 … +3.0); bay near the left edge; right gable has the red arched door and
  round window; left gable is lower with bay + dormer;
- switchback stair: ground → landing 1 (right) → landing 2 (left) → balcony.

Build order and content:

1. **Blockout** — giant trunk, both gables, wing, balcony, stair, bridge,
   lookout bough/hut. Check front-left 3/4 silhouette against `world-hill.jpg`
   before detailing.
2. **Structure** — cream plaster walls, dark timber frame/braces, green
   patchwork shingle roof, shingle seams, stone chimney, red door, blue bay
   glass, warm/mullioned windows, railings, rope bridge and rag rails, lookout
   roof, bunting, lanterns, flower boxes. Ivy/leaf cards last.
3. **Materials** — flat/painted palette, limited material count; reuse existing
   CC0 roof/plank/plaster/bark maps where they help. Every mesh is assigned a
   material; no orphan textures.
4. **Budget** — aim for 25–35k tris, ≤12 materials, a handful of joined meshes
   grouped by material (not 867 draw calls). Keep it a single root object for
   the existing `if (MODELS.treehouse)` path and `Box3` seating.
5. **Placement** — export from root at trunk base, include the trunk, roots,
   house, stair, balcony, bridge and lookout in the one file. Update
   `buildTreehouseReal()`'s old `scale=1.9` constant to a measured normalised
   scale that gives the previous on-screen size (about a 19 m-wide overall
   set); the existing mound/rocks/ramp are then re-seated from the new
   bounding box.

Do not bake collision data into the GLB. The web walk currently uses three
simple solids; treehouse/traversal collisions are a separate later task.

### 3. `jay.glb` and `sunghoon.glb` — stylised human builds

- Self-contained 1.80 m / 1.81 m characters, about 7 heads tall, adult
  proportions. Build from primitives/curved cloth shapes in Blender; no photo
  heads. Aim for 10–20k tris each, ≤12 materials per figure.
- Reference: `adventure-time-3d/base-images/*`, `references/people/*`,
  `reference/sheets/*`, `research/character-bible.md` and the two `concepts/`
  files. The original chosen deliverables are lost; use the surviving
  portraits and the written costume/palette notes, not a single hair colour
  screenshot.
- **Jay / Marshall Lee:** natural warm-beige skin, black curtain-part hair,
  soft oval jaw, glabella mole; red/charcoal plaid button-up, rolled/cuffed
  blue jeans, grey-red/white low-top sneakers; six-string axe-guitar held
  across the body. Palette anchors: plaid `#B3202A`/`#26242B`/`#D8CFC2`, jeans
  `#2C3E66`, cuff `#47628C`, sneaker `#A23A2E`, sole `#F2EFE8`.
- **Sunghoon / Prince Gumball:** natural porcelain skin and dark structured
  hair (keep the off-centre part), three moles, long V-line, gold tilted crown
  with blue jewel; hot-pink tunic with purple yoke, light-pink puff sleeves
  with magenta slits, magenta under-sleeves, gold/blue collar and buckle,
  dark-pink trousers with purple seams, indigo-violet shoes; scepter in hand.
  Palettes: tunic `#FF0A63`/`#CA0452`, sleeve `#FF7EA0`, yoke `#7D0750`,
  trousers `#D90354`, shoes `#5B2A86`, gold `#F2C14E`, jewel `#2F6BFF`.
- **Rig:** 16–20 bone armature (pelvis, spine, chest, neck, head, shoulders,
  upper arms, forearms, hands, thighs, shins, feet). Simple blended weights
  for body, rigid groups for held props. First two clips:
  `Guitar` for Jay, `Idle` for Sunghoon. The web currently only chooses those
  two anyway. A plain `Walk` clip can come after the first pass; seven clips is
  a later stretch goal, not a gate.
- **Faces:** shaped masses for nose/jaw/cheek, eye whites + irises as separate
  coloured geometry, dark brows, sculpted hair volumes with carved grooves.
  Signature moles as small colour-marked geometry or a tiny vertex-colour patch.
  If the faces read uncanny, pull back to the illustrated/adventure-time end,
  not more realism.

## Integration after each asset lands

1. Write GLB to `atlas/assets/models/<name>.glb` and whitelist it in `.gitignore`.
2. Run `node atlas/web/stage-assets.mjs`; `--check` should drop another missing
   path each time.
3. Load the page headless: `window.__assetFailures` should no longer contain
   the new name, zero new 404s, no JS exceptions.
4. Take hill / World / close-up screenshots; check silhouette, scale and
   orientation against the reference crop. Fix orientation before polish.
5. When `treehouse.glb` lands, the hill block stops being empty. When both
   characters land, remove the `?chars=1` gate and call `buildCharacters()` by
   default. The new Standard materials already work with the current
   `celify()` (which preserves map/color/emissive).
6. Re-run `stage-assets.mjs`, update this plan / README, commit generator +
   output.

## Order and first visible milestone

1. Install Blender 5.3.1; create `atlas/remake/` and the shared tree generator.
2. Build `gnarled_tree.glb`; inspect one render; stage it.
3. Build `treehouse.glb` blockout → details → integrate. **Milestone: the hill
   looks whole again (except the two actors).**
4. Build Jay and Sunghoon blockouts; verify loaded scale/pivot; then add
   outfits/hair, armature and the two clips; enable them by default.
5. Update docs/fix log; ensure the four output files are committed.

## Art-direction call

Remake the material look as **cel/storybook first**: toon bands, ink silhouettes
and the warm painted palette the README/concept call for. Once the new assets
are in, revert the abandoned `_realistic.ps1` pass in a separate change (or at
least make the new assets' palette work with it). This is the recommended
direction; it is still reversible if the realistic pass is preferred.

No paid generator, no AI-likeness guess, no waiting on the lost files.
