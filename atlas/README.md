# JAYHOON — The Hill Above

A small, walkable 3D prebuild of the Adventure Time world in Rust/Bevy, now on its second detail-and-life pass. It is no longer just clean box geometry: the hill has a baked 8K trail/ground map, a Blender-built gnarled tree, ivy, shrubs, boulders, stepping stones, window boxes, porch stores, a double-gable treehouse roof, smoke, drifting motes, fluttering flags, fog and SSAO.

The old `jayhoon-atlas` Ashidori/Woodsboro research scenes remain as a second binary. This README covers the Hill build.

## Run

```powershell
cd "E:\jayhoon cse\atlas"
cargo run --bin hill
```

Opens on the 2.5D postcard. Press `Enter` or `Tab` to step onto the hill.

Other starts:

```powershell
cargo run --bin hill -- --walk
cargo run --bin hill -- --orbit
cargo run --bin hill -- --stairs
cargo run --bin hill -- --door
cargo run --bin hill -- --bridge
cargo run --bin hill -- --fire
cargo run --bin hill -- --walk --no-mouse   # deterministic capture/testing
cargo run --bin hill -- --lookout --story=55   # jump to Jay and Sunghoon's lookout beat
cargo run --bin hill -- --meadow --story=90    # wildflower / dance area
cargo run --bin hill -- --yard                 # coop, chickens and yard well
cargo run --bin hill -- --porch                # BMO corner, charging lead and carved M
cargo run --bin hill -- --pond                 # Tree Fort yard pond
cargo run --bin hill -- --candy                # Candy Kingdom gate and market
cargo run --bin hill -- --ice                  # Ice Kingdom gate and courtyard
cargo run --bin hill -- --village              # Grass Lands village, well and windmill
cargo run --bin hill -- --physika              # stand beside the Physika barrel
```

`--story=<seconds>` offsets the characters' story clock for preview. It does not
change the visitor's clock or the world's fixed golden hour.

The executable now resolves `assets/` from the Cargo manifest directory, so the built `target\debug\hill.exe` can also be launched directly.

## Controls

| Input | Action |
|---|---|
| `Enter` / `Tab` on the postcard | Step onto the hill |
| `Tab` in 3D | Back to the postcard |
| `F` | Walk ↔ orbit |
| `Esc` | Back to postcard / release cursor |
| `W A S D` | Walk; pan in orbit |
| Mouse | Look in walk; drag to orbit |
| Arrow keys | Keyboard look in walk |
| `Shift` | Run |
| `Space` | Jump (gravity, landing on terrain, deck, stairs, bridge and lookout) |
| `E` | Toggle the lit firepit when nearby |
| `M` | Mute / unmute all audio |
| Scroll | Zoom in orbit |

## World, treehouse and motion pass

### World pass: three more districts

The hill is now the hub of a walkable 320 m world rather than the whole world.
Three districts sit on the terrain with trails back to the hill, their own
colliders and real buildings:

- **Candy Kingdom** (east, `x=34, z=-20`, ~35 m from the hill): striped
  candy-cane gate and sugar arch, juice fountain, five gumdrop houses, four
  market stalls, a lollipop garden and lit windows.
- **Ice Kingdom** (west, `x=-36, z=14`, ~38 m): an ice gate with lintel and
  icicles, frozen pond, igloo, ice throne/spire cluster, blue lanterns and
  four penguins (Gunter plus three). Ice-window lighting now uses the real
  spire heights; the old code reused the Candy coordinates.
- **Grass Lands village** (south, `x=14, z=38`, ~30 m): eight houses, a roofed
  well, a turning windmill, two fenced wheat fields, haystacks, a signpost and
  a lantern-lit green.
- These three near districts are separate from the distant Candy/Ice
  silhouettes in `add_ooo_horizon`, which remain as backdrop.
- **Trails** conform to the terrain (ribbon meshes sampled on
  `terrain_height`), so the districts are connected by dirt paths.
- **Colliders** cover houses, stalls, gates, windmill, well, haystacks and the
  existing tower clusters.

### Treehouse pass: full hero rebuild from `world-hill.jpg`

The previous cabin extension and the retired upper crown are gone. The
treehouse is now **one Baku-built hero set**, `treehouse_hero.glb` (32 MB,
867 objects, source `tools/baku_treehouse_hero.js`), built from the hill-a
source and the measurement sheet in
`visual-direction/reference/treehouse/README.md`.

- **Composition:** house in front of the trunk (lower left gable with bay and
  dormer; taller right gable with red arched door and round window; small lower
  right wing); the trunk rises behind the gables and through the roof.
- **Stair:** switchback stair with two landings wrapping the front of the
  trunk (ground → landing 1 → landing 2 → balcony), replacing the old straight
  stair.
- **Balcony / bridge / lookout:** narrow railed balcony across the front; rope
  bridge with rag rope rails to an open timber lookout hut on a new big right
  bough. The old second-tree lookout and pavilion are no longer spawned.
- **Dressing:** green patchwork shingle roof with moss patches, timber framing
  and diagonal gable braces, glowing mullioned windows, blue bay glass, red
  door, stone chimney, flower boxes, hanging lanterns, three bunting strings,
  ivy, buttress roots with moss, and a large bark trunk.
- **Collision / route:** step surfaces for both landings and all three stair
  flights, the balcony, the sagging bridge and the lookout platform; house
  volume + trunk colliders. Jay and Sunghoon's day loop now climbs the
  switchback and crosses the new bridge to the right-bough lookout.
- **Dropped in this pass:** the old enterable interior, the deck prop set and
  the old lookout props (`add_adventure_dressing`, `add_tree_fort_details` are
  kept in source history but no longer spawned). Exterior-first was the agreed
  trade. The old treehouse GLBs remain as retired assets.

Flow was used for two derived treehouse views in the existing project, but both
came back mirrored and redesigned (lookout moved to the left, roof/stair
changed), so they are stored as rejected reference attempts and the unseen
right/back faces were derived conservatively instead.

### Character game-ready rebuild

- Jay and Sunghoon now load from `assets/models/game/{jay,sunghoon}-lod{0,1,2}.glb`,
  built from the pass-2 meshes by `tools/characters/build_characters.py` in
  Blender 5.3.1. Source meshes stay in `assets/models/*-faithful.glb`; the old
  10-bone rigs are archived in `assets/models/backup-pass3/`.
- Three LODs per character: **220k / 60k / 16k triangles** (previously 1.10M
  and 1.36M at one level). Each LOD carries 2K/1K/2K, 1K/512/1K and
  512/256/512 base/MR/normal JPG textures respectively. All six game GLBs
  total **57.7 MiB**; the two LOD0 files the near camera uses are **41.7 MiB**,
  down from the previous **223.4 MiB** pair.
- The rig now has **19 joints** on Jay and **18** on Sunghoon: pelvis, spine,
  chest, head, thighs, shins, feet, clavicles, upper arms, forearms, hands, and
  a `guitar` bone. The holding arm stays planted so the geometric grip does not
  slip: Jay's left hand rides the guitar neck, Sunghoon's left hand rides the
  scepter. The free arm is animated (Jay's strumming arm, Sunghoon's right arm).
- The guitar and scepter are segmented at component level and bound rigidly.
  This is what stops the previous tearing: 50,310 Jay vertices ride the
  `guitar` bone, and 13,248 Sunghoon scepter/hand vertices ride `hand.L`.
- Seven clips are exported per character in alphabetical order: Dance, Flower,
  Guitar, Hug, Idle, Run and Walk. The day loop picks a clip per beat and travel
  state. The glTF loader binds AnimationTargets to its own player, so
  `bind_animation_targets` rebinds each target to the character / barrel player
  that owns the AnimationGraph.
- Four facial blendshapes ship on every LOD: `Blink`, `Smile`, `MouthOpen`,
  `BrowRaise`. They are present as glTF morph targets, but the game does not
  drive them yet; a face-shape system is future work.
- In game, all three LOD scenes load under each adventurer root. One graph over
  all 21 clips lets a distance switch cross-fade to the matching node while the
  other LODs stay hidden. Thresholds are **9 m** (LOD0) and **22 m** (LOD1);
  beyond 22 m LOD2 is shown.
- Leg swing is kept moderate on purpose: the merged jeans have a connected
  crotch, and larger strides stretch the cloth. The life in the walk and run
  comes from the whole-body bob, lean, roll and head/torso clips on top of the
  limb clips.
- Honest limits: the source is still photogrammetry patch soup, not clean
  sculpted topology. Hands and props are rigidly separated for animation but
  were not rebuilt from scratch; hair is still sculpted clumps rather than
  cards; the neck/collar texture seam and the reconstructed likeness are
  unchanged. A hand/guitar remodel and a hair-card pass need a human artist or
  a separate modeling pass.
- Evidence: `renders/char/characters-rig-sheet.jpg`,
  `renders/char/characters-faces-sheet.jpg` and
  `renders/characters-ingame/`; pipeline notes in `tools/characters/README.md`.

### Physika object pass

`tools/physika/make_barrel.py` builds a wooden barrel, fractures it with
Physika at 34 pieces / 94 bonds, and bakes a kinematic wrecking ball smashing
it (79 bonds break in the current bake). Because Blender's baked rigid bodies
live in `matrix_world`, the script samples `matrix_world` per frame, removes the
rigid-body world, and writes normal keyframes before glTF export.
`physika_barrel.glb` carries 34 shard clips, one per piece. In game the barrel
stands beside the path at `(4.9, 7.6)`, intact and paused on frame 1; walking
within 2.4 m resumes the shard clips.

### Audio pass (procedural, CC0)

The scene had no audio at all. Three loops are generated offline by a script
(same folder as this README's tooling notes: `tools/make_ambience.py`) and
written to `assets/audio/` as 44.1 kHz stereo WAV:

- `amb_wind.wav` (24 s loop) — brown noise through a one-pole low-pass with slow
  swells and a small stereo offset.
- `amb_cicada.wav` (24 s loop) — a chorus of 26 randomised high-frequency
  bursts over a low evening bed.
- `amb_fire.wav` (10 s loop) — 220 crackle transients over a warm rumble.

They are wired through `bevy_audio` (`bevy_audio` + `wav` features added to
`Cargo.toml`):

- Wind and cicadas are non-spatial beds at 0.30 / 0.20 volume.
- The fire loop is a **spatial** source at the firepit, so it pans and fades
  with distance (`SpatialListener` on the camera).
- `M` mutes/unmutes everything; `E` (fire on/off) also pauses and resumes the
  fire crackle, so an unlit pit is silent.
- `--audiocheck` prints live sink counts for verification. Measured:
  `beds=2/2 playing, spatial=1/1 playing`.

Honest limits: these are synthesised ambiences, not recorded sound. There are
still no footsteps, no dialogue/story audio, no music bed, and no reverb/occlusion
— Bevy's spatial audio is simple left/right panning, not HRTF.

### Treehouse draw-call pass

`treehouse_hero.glb` was 868 separate scene nodes (868 entities, a draw call per
object) for 25,918 triangles. `tools/merge_static_glb.py` joins the static meshes
into one object and exports `treehouse_hero_merged.glb`: **1 node, 48 material
primitives, same 25,918 triangles, 30.8 → 29.8 MB**, and `world.rs` now loads it.
The look is unchanged (verified in `renders/content-pass/treehouse-merged.png`).

### Three.js remake (`web/`)

A parallel build of the same world in the browser, as a remake rather than a
port: `web/index.html` + `web/app.js`, three.js 0.180 installed locally
(`web/node_modules/three`), no CDN.

Run:

```powershell
cd atlas\web
node stage-assets.mjs
# optional: node stage-assets.mjs --check
python -m http.server 8123 --bind 127.0.0.1
# open http://127.0.0.1:8123/index.html
```

`web/assets/` is gitignored, so a fresh clone must run `stage-assets.mjs` once.
It copies the four ground/grass textures from
`atlas/assets/textures/adventure/`, the staged Kenney kits from
`atlas/assets/free/kenney/`, and five tree GLBs from the full
`atlas/assets/free/packs/kenney/` packs into the paths `app.js` expects. The
script is idempotent; `--check` reports without writing. It also copies the
four hero GLBs from `atlas/assets/models/`.

**Hero assets remade 20 Dec 2026.** The original four GLBs were lost from the
old machine. `atlas/assets/models/{treehouse,gnarled_tree,jay,sunghoon}.glb`
are new originals generated by the tracked scripts in `atlas/remake/`
(`build_tree.py`, `build_treehouse.py`, `build_characters.py`; notes in
`REMAKE-PLAN.md`). They are deliberately un-ignored in `.gitignore` and
committed. `stage-assets.mjs --check` now reports 46/46 files present; the
page shows no `#asset-warning`, and a missing asset still appears in
`window.__assetFailures` if one is removed later.

The remake is a clean stylised rebuild, not a recovery: treehouse 10,421 tris /
27 materials; gnarled tree 2,052 tris / 5 materials; Jay 11,390 tris / 21
materials; Sunghoon 13,126 tris / 17 materials. Both characters have an
18-bone rigid-parent armature (no skin weights) and one clip (`Guitar` for Jay,
`Idle` for Sunghoon).

What it is:

- **World scale, not district scale.** 2.4 km terrain; the hill sits at the
  origin, the Candy Kingdom 925 m east (`455, -325`), the Ice Kingdom 470 m west
  (`-470, 190`), joined by trails cut into the vertex-coloured ground. A ring of
  46 snow-capped mountains and 16 cloud banks closes the horizon.
- **One cel language**: `MeshToonMaterial` with a 4-step gradient map, inverted
  hull ink outlines, a painted sky shader with banded gradient, ACES tonemapping.
- **The Hill**: crooked trunk with buttress roots, two unequal gables, sloped
  roofs, balcony with railing, switchback stair, bough carrying a lookout hut,
  rope bridge, bunting, firepit with two figures, and a nine-cottage hamlet ring
  with a woodland belt.
- **Candy Kingdom**: 92 m curtain wall in 72 segments with towers every six,
  candy-cane gate with an arch and pretzel portcullis, two Gumball Guardians,
  a castle with three cake tiers, a 99 m central tower and six bent towers,
  three rings of town houses, a market, a juice fountain, lollipop avenue,
  34 cotton-candy trees, four outlying gumdrop hamlets and twelve Rock Candy
  peaks.
- **Ice Kingdom**: 96 m hollow mountain with glowing eyes and an icicle mouth,
  a 14-step frozen stair, sixteen spire ridges, a 104 m ice curtain wall, a
  gatehouse, a frozen lake with 26 bergs and a jetty, four penguin colonies,
  ten snow golems, five igloo camps, 150 snow pines and cyan lanterns.
- **Life**: 46,000 instanced grass cards, three flower fields, drifting motes,
  ten circling birds, flickering fire light, and a shadow frustum that follows
  the camera target.

Deliberate differences from the Bevy build: no audio, and the camera is an
orbit/fly rig (now with a simple `V` heightfield walk) rather than the game's
full first-person walk. It does use GLB kit assets and textures once staged.
The point is to see the world at kingdom scale, not to replace the game. The
20 Dec remake also restored the original cel pass (toon bands and inverted-hull
ink outlines); the earlier `web/_realistic.ps1` experiment is retired.

Known gaps in the web version: walk collision covers only three large circles
on a heightfield (no building, stair or prop collision), no NPCs, no interiors,
grass is billboard cards that read coarse at close range, and the candy towers
are still stacked cylinders rather than sculpted cake.

#### Web build: treehouse fix, characters, walk mode

- **Treehouse seated by measurement.** It was scaled with a guessed offset and
  hovered above the hill. It now computes its own `Box3`, drops so the lowest
  root vertex sits just under the grass, and gains a grass mound, ten buttress
  rocks and a stepped approach ramp. Captures: `renders/web/hill5.png`.
- **Walk mode.** Press `V`: pointer-lock first person with WASD, Shift to run,
  Space to jump, gravity, terrain following and collision against the big solids
  (treehouse trunk, both castles). Press `V` or `Esc` to return to orbit.
- **`?cam=x,y,z,tx,ty,tz`** positions the camera for inspection shots.
- **Characters: remade and enabled (20 Dec 2026).** `jay.glb` and
  `sunghoon.glb` are the clean stylised replacements built by
  `remake/build_characters.py` (18-bone armatures, rigid bone-parented parts,
  `Guitar` / `Idle` clips). `buildCharacters()` now runs by default;
  `?chars=0` hides them. The old `?-lod0.glb` / `?chars=1` gating notes above
  describe the lost pre-remake files and are kept only as history.

### Kingdom rebuild (Candy + Ice)

Both kingdoms were rebuilt at kingdom scale in `src/bin/hill/kingdoms.rs.inc`,
following `DISTRICT-RESEARCH.md` §2.1 and §2.2. The previous build was a gate,
five gumdrop cylinders and a ring of blue cones — smaller than the treehouse.

**Candy Kingdom** (perimeter ~16 m, towers to 42 m):

- Peanut-brittle plaza, syrup moat, toast-and-jam drawbridge.
- Candy-cane gate with a pretzel portcullis and two Gumball Guardians on plinths.
- Cake wall ring: alternating cream/vanilla panels, icing trim, gumdrop posts.
- Castle: two cake tiers with icing drips, one straight central tower with lit
  round windows and an orb finial, and five bent towers (stacked drums that
  drift sideways) with spire roofs.
- Town inside the walls: seven candy houses (gumdrop dome, peppermint drum,
  wafer-roll cottage), three market stalls, juice fountain, red carpet.
- Edge: cotton-candy trees, lollipop avenue, Rock Candy ridge behind.

**Ice Kingdom** (mountain castle 27 m, ridge to 24 m):

- Hollow snow-capped mountain castle with a face: two glowing eyes, a dark mouth
  entrance with icicle teeth, a frozen stair up to it, one warm window for
  contrast.
- Six secondary snow-capped spires, ice curtain wall with spikes, gatehouse with
  posts, lintel and icicles.
- Frozen lake with icebergs and a jetty, penguin colony of twelve (Gunter
  crowned), three snow golems with lit eyes, three igloos, eight snow pines,
  six cyan lanterns.

Everything is colliding. Verified in engine with zero asset/render errors;
captures in `renders/kingdoms/`.

Honest state: the silhouette now reads as a kingdom from the approach, but these
are still primitive-built — the candy towers read as stacked drums rather than
sculpted cake, the ice mountain is a cone, and there is no interior, no NPC
crowd, and no per-kingdom lighting grade yet.


The scene previously had no shading language at all — flat `StandardMaterial`
colours under one sun. That is why it read as untouched primitives. There is now
a real post process, in engine (`src/bin/hill/cel.rs` + `assets/shaders/cel_post.wgsl`),
running after tonemapping so **every** surface is treated the same way:

- **Ink outlines** from the depth buffer. Edge detection uses inverse depth
  (linear across the screen) so line weight stays constant near and far, fades
  with distance, and only fires above a threshold so grass cards do not turn
  into noise.
- **Banded light** — luminance quantised in perceptual space and re-applied by
  scaling, so hue is kept while light is flattened into steps. Blended over the
  original (`flatten`), not replacing it, so textures survive.
- **The sky is never banded** — banding it destroys the only depth cue the
  horizon has.
- `CelSettings` on the camera exposes ink / threshold / bands / flatten /
  saturation / shadow lift / ink falloff. Direction candidates and the rejected
  variants are in `renders/direction/`.

Requires `DepthPrepass` on the camera: the depth texture must be created as a
binding, not only an attachment, and the pipeline is built per main-texture
format (HDR renders to `Rgba16Float`).

Verified in engine at fire, village, meadow and lookout with no render errors;
see `renders/cel/cel2-*.png`.

Known defects this pass does **not** fix, and that the next pass must:

- A visible vertical seam in the sky shell (banding makes it more obvious).
- Shadows flatten into a single mass on large ground planes.
- Buildings are still box primitives: shading cannot give them silhouette or
  detail they do not have.
- No environment motion yet (wind, water, drifting detail) beyond the existing
  particles.

### Free assets (CC0)
Downloaded from Poly Haven (`https://polyhaven.com/license`, CC0) into
`assets/free/`, with `assets/free/manifest.json` recording source and size:
`Lantern_01`, `Barrel_01`, `ladder_sectioned_01`, `dead_tree_trunk`,
`flower_gazania` and `modular_wooden_pier`. They are placed as village and
district lanterns, market barrels, meadow flowers, fallen trunks, the deck
ladder and the yard-pond pier. `fir_tree_01` was downloaded then removed
because its 456 MB mesh made no sense for this scene.

### Kenney kit content pass (CC0)

The full Kenney kit library was already on disk under
`assets/free/packs/kenney/` (871 models across five kits) but only the six Poly
Haven props were actually placed. This pass curates and places them:

- **56 models staged** into `assets/free/kenney/<pack>/<name>.glb` with each
  pack's shared `Textures/colormap.png` beside them, recorded in
  `assets/free/kenney/manifest.json`. Source kits:
  [nature](https://kenney.nl/assets/nature-kit),
  [fantasy town](https://kenney.nl/assets/fantasy-town-kit),
  [food](https://kenney.nl/assets/food-kit),
  [holiday](https://kenney.nl/assets/holiday-kit),
  [castle](https://kenney.nl/assets/castle-kit) — all CC0.
- **Placement** lives in `src/bin/hill/kenney.rs.inc`, included by
  `districts.rs.inc`, so it shares the private world helpers:
  - Candy Kingdom: candy-cane approach, carts, sweets on all four market-stall
    counters (cakes, cupcakes, candy bars, gingerbread), gingerbread figures at
    the gumdrop houses, plaza benches, a round fountain.
  - Ice Kingdom: snow trees ringing the courtyard, snow drifts, boulders,
    snowmen by the igloo, benches, hanging lanterns at the gate.
  - Grass Lands village: benches around the green, carts, split wood, pumpkins,
    a fountain.
  - Hill and fire clearing: split firewood, mushroom clumps, wildflowers, and
    pancakes, mug and pie by the fire log.
  - Meadow: a laid picnic on the quilt, wildflower clumps, a pumpkin patch.
  - Tree Fort pond: a beached canoe and paddle, a drift log, shore flowers.
  - Trailheads: benches and pennant flags on each approach.
- Larger props (carts, benches, fountains, snowmen, cans) carry colliders, so
  they are solid rather than walk-through.
- Result: no missing-asset errors in any district (`renders/content-pass/*.err`
  is clean for candy, ice, village, fire, meadow and pond).


## The current pass

### Ground and trail

- The flat green terrain and separate flat brown ribbon are gone. A generated **8K macro ground map** covers the full 320 m terrain: grass variation, dry and mossy patches, wildflower flecks, and pebbles.
- The main trail, branch to the firepit, fire clearing, stair landing and earth under the tree are baked into that map, so the trail reads as dirt rather than a ribbon.
- Dense grass cards, extra wildflower cards, underbrush cards, ivy strands on the trunk and eaves, and flat **stepping stones** over the trail add depth at foot level.
- Mossy boulders sit around the root flare and the lookout tree, with colliders on the larger ones.

### Treehouse and giant tree

- The central tree is now a **Blender 5.3.1-built GLB** (`assets/models/gnarled_tree.glb`): skin-modifier buttress roots, crooked trunk, limbs and forks, 32.6k triangles, smart-projected UVs and a PBR bark material. The straight cylinder trunk and simple root/branch cylinders are removed.
- The main treehouse roof is now an integrated **Baku-built double-gable roof** (`assets/models/treehouse_roof.glb`): two unequal front-facing plaster gables (left lower, right taller), dark timber king posts, collar beams and base rails, round lit attic windows, green shingled slopes, bargeboards, ridge caps and rounded ridge knobs. It replaced the old long side roof and the separate cupola/front dormer; those prototypes are retired.
- The walls keep a **cream plaster skin with dark timber rails and braces** and the round window above the door. A flat timber ceiling now closes the room under the new roof.
- A **Baku-built canted bay window** projects from the left front wall: three lit windows, dark timber frames, cream plaster panels, a green shingled pent roof, and a flower box. It is scaled to 0.75 and mounted at deck + 1.85 m, above walking head height, so the front-left deck route to the bridge remains open underneath it. Its collider starts at deck + 1.78 m, so normal walking ignores it while jumps collide with the bay instead of clipping through the glass. The bay occupies the old exterior peg wall; Finn's hat and green backpack now hang inside on the same wall, and the old front-left diagonal brace was removed.
- The cabin also has flower boxes under the exterior windows, a wooden barrel, a slatted crate, ivy curtains on the eaves, bunting, a projecting green shingle roof, exposed rafters and a timber underside.
- The lookout platform now extends south and carries a **roofed pavilion built in Baku/Psychoscript**: timber posts, knee braces, exposed rafters, a shingled gabled roof, bargeboards, an iron finial, and a hanging lantern with a warm point light. The pavilion is an open shelter, so the walkable area remains usable; only its four posts are colliders.
- *History only:* the old enterable interior (bed, rug, desk, candle, bookshelf, lantern) was removed in the pass-6 exterior-first rebuild. The room no longer exists in the running build.

### Light and atmosphere

- The sky is a brighter peach/pink sunset (`sky-sunset3.jpg`), with a visible low sun disc placed inside the sky shell and bloomed.
- **Distance fog** gives aerial separation to the hills; **SSAO** adds contact depth; **FXAA** handles edges because SSAO requires MSAA off. Ambient is lifted and slightly cool to keep shadowed paint readable.
- Warm practical lights: firepit, lanterns, gable windows and the room lantern.

### Life

- **Chimney smoke**: billboarded soft puffs rise, drift, grow and fade through per-puff materials.
- **Drifting motes/pollen**: warm emissive particles loop around the meadow, treehouse and firepit.
- **Wind flags**: each bunting flag is a separate mesh with its own anchored transform and flutters with two frequencies.
- **Flickering fire**: the existing flame meshes and fire light flicker; `E` turns both off/on.
- **Drifting sky**: the sky shell turns very slowly.
- **Foliage sway**: the leaf-card and grass-card mesh sets now get small, phase-offset translations each frame. The Blender tree itself stays rigid; this is whole-mesh sway, not a per-blade vertex shader.
- **Hidden Snail**: a pink-shelled snail crawls slowly back and forth in the foreground grass, an homage to the waving snail hidden in nearly every Adventure Time episode.
- **Birds and butterflies**: four dark birds circle above the hill; six colored butterflies orbit the flowers and fire clearing with wing-flap scaling.
- **BMO**: a small teal console with a glowing screen, antenna, feet and cyan light sits on the porch crate. BMO's eyes blink on a slow cycle.
- **Home props**: Finn's white bear-eared hat and green backpack now hang on a peg rail on the interior front wall (the exterior wall now holds the bay window); the Enchiridion is a purple-and-gold book on the desk; Tree Trunks' apple pie is on the barrel; a plate of bacon pancakes and a Jake-yellow coffee mug sit on the firepit log. Red-capped mushroom clusters are scattered around the roots and meadow.
- **Jump**: `Space` jumps from terrain, stairs, deck, bridge and lookout. Gravity is 17, jump speed 5.6, with an edge-triggered button so holding Space does not auto-hop. Walking off a platform edge starts a fall; the landing uses the highest floor below the previous feet height.

### Visual and life pass

- Lighting: 4096 directional shadow map; only the sun casts shadows; 4.8k cool fill; raised ambient; ACES, filmic color grading, deband dither, stronger bloom. The sky texture is now horizontally seamless and the mismatched sun disc is gone.
- Fire: six teardrop flame shells (orange outer, yellow core), animated stretch/sway, glowing coals, ash bed, a 180k warm point light and rising embers. `E` still toggles the fire.
- Water: animated wave mesh and normals, lower-opacity teal surface, lighter basin, floating petals, brighter lily pads and lotus, koi just under the surface, frog, reeds and stone rim. No AnyWater code or ocean scene is imported.
- Foliage: background trees rebuilt with tapered trunks, branches and layered canopies; ground tinted greener; leaf cards unlit and warm-tinted so PBR cannot turn them grey. Falling leaves use a single-leaf mesh with fade in/out.
- Life: fireflies at pond, meadow and tree; dragonflies at pond; embers; falling leaves; birds with wing flap; butterflies; snail; BMO blink; chimney smoke; motes; wind flags.
- World: 18 background trees; Candy Kingdom windows and lollipops; Ice Kingdom windows; rope ladder; Finn's blue sword; Jake's Everything Burrito; extra reeds and flowers around the pond; the earlier Tree Fort and meadow props remain.

### Jay and Sunghoon's afternoon

- Visible bodies: `assets/models/game/{jay,sunghoon}-lod{0,1,2}.glb`, the rebuilt game-ready LODs (see the character rebuild below). LOD0 is 41.7 MiB for both, down from 223.4 MiB; the game switches to 60k and 16k meshes at distance.
- 143-second loop, ten beats: fire, race, stairs, bridge, lookout, meadow, wildflower, dance, race home, fire.
- No interaction system. They do not follow, prompt, or give quests.
- The GLBs have arm/hand rigs, four facial blendshapes and seven clips, and play limb clips on top of the whole-body path, turn, bob, lean and sway. The hug is still a lean, and the wildflower is a separate prop.
- Props stay inside the current map. Meadow: quilt, basket, gramophone, maypole, wildflowers. Lookout: bench, blanket, mugs, wind chimes, telescope. Bridge: ribbons and bunting. Fire: guitar case and blanket. Tree Fort: BMO charger, Marceline's M, weapon rack, treasure chest, coop, well.
- Dev starts: `--lookout`, `--meadow`, `--fort`, `--yard`, `--porch`, `--pond`, and `--story=<seconds>`.

### Adventure Time research notes

Original geometry and procedural homages. No assets from the show.

- **Tree House**: [Adventure Time Wiki - Tree House](https://adventuretime.fandom.com/wiki/Tree_House) and [Grokipedia - Tree Fort](https://grokipedia.com/page/Tree_Fort_Adventure_Time). Built from these: chicken coop, yard pond, roofed well, rope ladder, deck treasure chest, weapon rack, BMO charging lead and Marceline's carved "M". Not built: the top-of-tree lookout boat, treasure room, separate kitchen/living room and multi-room bedroom.
- **Candy Kingdom**: [Adventure Time Wiki - Candy Kingdom](https://adventuretime.fandom.com/wiki/Candy_Kingdom) and [Princess Bubblegum's Castle](https://adventuretime.fandom.com/wiki/Princess_Bubblegum%27s_Castle). Built as a distant east-ridge silhouette with cream and pink towers, tan roofs, lit windows, lollipops and a giant candy cane.
- **Ice Kingdom**: [Adventure Time Wiki - Ice Kingdom](https://adventuretime.fandom.com/wiki/Ice_Kingdom). Built as a far west-valley cluster of blue-white spires, a frozen arch and cold-lit windows. Both kingdoms are backdrop only; no walkable land was added for them.
- **BMO**: [Adventure Time Wiki - BMO](https://adventuretime.fandom.com/wiki/BMO). Working console prop with blinking face, buttons and a charging cable.
- **Snail**: [Wikipedia - List of Adventure Time characters](https://en.wikipedia.org/wiki/List_of_Adventure_Time_characters#Snail). Small shelled snail in the foreground grass.
- **Tree Trunks**: [Wikipedia - Tree Trunks](https://en.wikipedia.org/wiki/Tree_Trunks_(Adventure_Time)). Apple pie on the barrel.
- **The Enchiridion**: [Wikipedia - The Enchiridion!](https://en.wikipedia.org/wiki/The_Enchiridion!). Purple-and-gold book on the desk.
- **Bacon pancakes and Everything Burrito**: Jake breakfast and food running jokes. Pancake stack and mug at the fire; burrito on the meadow quilt.
- **Finn's sword**: the blue-bladed sword on the porch rack is a Finn Sword homage. Finn's bear-eared hat and green backpack remain on the interior peg rail.

## Renders

Nine captures from the final build, 1456 x 849, in `renders/`.

- [01 - Postcard](renders/01-postcard.png)
- [02 - Fireside](renders/02-fireside.png)
- [03 - Tree Fort](renders/03-tree-fort.png)
- [04 - Yard, coop and pond](renders/04-yard-coop.png)
- [05 - Pond](renders/05-pond.png)
- [06 - Bridge](renders/06-bridge.png)
- [07 - Lookout](renders/07-lookout.png)
- [08 - Meadow](renders/08-meadow.png)
- [09 - Orbit](renders/09-orbit.png)

Contact sheet: [renders/contact-sheet.jpg](renders/contact-sheet.jpg). Older diagnostic captures are in `screenshots/`.

## Verified (world / treehouse / motion / Physika pass)

- `cargo check --bin hill` and `cargo build --bin hill` pass with the new district, rig and animation code.
- In-app captures (`renders/pass6game/`): `walk3.png` (spawn view of the rebuilt hero treehouse), `fort2.png` (source-like 3/4 view with the pair on the bridge), `orbit.png`, `bridge2.png` (balcony bridge view), `lookout3.png` (inside lookout), `stairs2.png`; Baku previews: `renders/pass6/hero-front4.png`, `hero-right4.png`, `hero-close.png`.
- `cargo check --bin hill` and `cargo build --bin hill` pass after the hero treehouse splice, new step/landing/bridge/lookout colliders and the rewritten Jay/Sunghoon route.
- `fort2.png` shows Sunghoon crossing the new rope bridge on the new right bough at story t≈38 s, which confirms the rewritten stair/bridge route reaches the lookout.
- Previous district/character evidence remains in `renders/pass5/` and `renders/pass4/`; Physika barrel in `renders/pass3/physika6.png` and `renders/pass5/physika.png`.
- Not yet verified: an on-foot walk from stair bottom to balcony by the visitor (dev `--stairs` camera framing is poor), full route timing after the new bridge, and whether the lookout start view is framed usefully.
- `--candy`, `--ice`, `--village` and `--physika` launch into the new areas. `--physika` fired the proximity trigger in the log and resumed the 34 shard clips.
- The Physika bake report: 34 pieces, 94 bonds, 79 breaks, bake `ok: true`.
- Not verified: a continuous on-foot walk from the hill to each district; full collision sweep around every new house; perceptual quality of the automatic rig under every clip; the Physika shards' resting poses in dense grass.

## Verified

- `cargo run --bin hill` launches on the RTX 4060 via Vulkan; the built exe also resolves assets after the AssetPlugin path fix.
Last in-app route validation (double-gable build, before the headless bay pass), run through `tools/validate-hill.ps1` with `--no-mouse`:

- `--stairs` + `W` for 2.4 s: climbed the stairs/deck and ended inside the room view.
- `--door` + `W` for 1.4 s: moved through the open doorway and stopped at the interior wall/window.
- `--bridge` + `W` for 5.0 s: crossed the bridge to the lookout beside the second tree.
- `--fire` + `E`: captured fire-on and fire-off; flames disappear when off.
- **Jump** was verified on the current build: `Space` with a grounded player rose about 42 px in the captured camera frame at the apex and returned to the pre-jump ground frame on landing. The jump trace showed `on_ground=true` before the input; holding Space does not auto-hop.
- The Baku-built `lookout_pavilion.glb` and `treehouse_roof.glb` load in the running app; pavilion and gable-window light are on. The retired cupola/dormer are no longer spawned.
- Smoke and drifting motes are visible in still captures; flag flutter, sky drift, fire flicker, foliage sway, snail crawl, bird flight, butterfly flutter and BMO blink are time-driven systems in the running app. Only the jump displacement was measured numerically; the creature animations were visually inspected in stills.
- `Tab`, `F` and `E` were exercised through window key messages.
- **Headless bay pass:** `treehouse_bay.glb` was built and previewed in Baku (41 objects / 6.23 MB; no script/export errors). The Rust project passes both `cargo check --bin hill` and `cargo build --bin hill` with the bay spawn, bay collider and relabelled interior gear helper. No game window was opened for this pass, so the bay is not yet visually or collision-tested in-app.
- **Walk mouse-look (this pass):** fixed by changing Walk mode from `CursorGrabMode::Confined` to `CursorGrabMode::Locked`, re-asserted whenever the window regains focus. Verified in the running build with synthetic relative mouse input (270 px on X): the before/after frames at [screenshots/mouse-before.png](screenshots/mouse-before.png) and [screenshots/mouse-after.png](screenshots/mouse-after.png) show the camera yaw moved while the HUD stayed put.
- **Orbit drag (this pass):** verified separately with left-button synthetic input in `--orbit`; the view orbits around the Tree Fort while the HUD stays in ORBIT. Frames: [screenshots/orbit-before.png](screenshots/orbit-before.png) and [screenshots/orbit-after.png](screenshots/orbit-after.png).
- **Pond (this pass):** built in the Tree Fort yard. The water mesh animates wave heights and normals each frame; the stone rim, reeds, lily pads, lotus, koi and frog are in the same scene. Render: [renders/05-pond.png](renders/05-pond.png).
- **Final render gallery (this pass):** `tools/capture-gallery.ps1` captured the nine views; `tools/make-contact-sheet.py` built the contact sheet. The images are in `renders/`.
- **Final visual and life pass:** `cargo check --bin hill` and `cargo build --bin hill` pass. The final binary ran 156 seconds, past the 143-second story loop, without exiting or logging an error; the final frame is [renders/loop-check.png](renders/loop-check.png). The running preview is the fireside scene.
- **Gallery inspected:** all nine renders were looked at directly, including the retuned fire, pond, bridge, Tree Fort, yard, meadow and orbit. Contact sheet: [renders/contact-sheet.jpg](renders/contact-sheet.jpg).
- **Still not physically tested by a human this pass**: mouse-feel sensitivity, drag-orbit feel, arrow-key look with a physical keyboard, and one continuous postcard, stairs, interior, bridge, pavilion play-through.
- The mouse look still rejects a frame delta over 200 px so a focus/cursor-recapture spike cannot whip the camera.

## Blender asset QA

The tree was generated with `tools/make_gnarled_tree.py` in Blender 5.3.1 and checked with the Blender Agent Skills `qa_check` tool (`tools/blender-skills`, MIT).

- 32,624 tris; 1 UV map; 1 material; 0 loose verts; 0 non-manifold edges; 0 inconsistent-normal edges; 0 floating parts.
- The QA result still reports **one overlapping coplanar triangle pair** (not visible in the scene views I inspected) and notes that root ends fall **0.27 m below the local z=0 origin** — intentional, so the roots sink into the terrain.
- The Blender skill pack was cloned for its headless runner and QA tooling; it is not runtime code.

The current scene pieces built with **Baku 0.7.2** (headless Blender, Psychoscript scripts):

- `tools/baku_lookout_pavilion.js` → 72 objects / 5.98 MB GLB, with PBR wood and roof textures, posts, braces, rafters, shingles, bargeboards, finial and lantern. Baku reported no script/export errors (two cylinder tangent warnings only). Blender QA flags one unapplied-scale bracket with no topology, UV, normal or material defects in it.
- `tools/baku_treehouse_roof.js` → 137 objects / 6.44 MB GLB. Baku reported no script/export errors (eight cylinder tangent warnings only). It has two unequal front-facing gables, cream plaster, dark timber, lit round attic windows, green shingled slopes, bargeboards and ridge caps.

Retired prototypes: `ridge_cupola.glb` (79 objects) and `front_dormer.glb` (58 objects) are no longer spawned. Their source scripts and files remain in the repo as history; the integrated roof replaces both.

Baku's CLI lives under `tools/baku-install`; it was installed from the signed Windows release.

## 3D tooling installed

- **Physika 0.2.0** is installed in Blender 5.3.1 and enabled. `uvx physika doctor --json` reports `ok: true`; the tiny `tower-split` bake ran 153 bodies in 0.26 s with 0 dropped. The repo is at `tools/physika`, and the DSH skill is at `~/.dsh/skills/physika`.
- **Brush 0.3.0** is unpacked at `tools/brush/brush_app.exe`. The release SHA-256 matches, and `--help` runs. No phone video or COLMAP/Nerfstudio dataset is available, so no splat was trained.
- **AnyWater** is cloned at `tools/anywater` as a water reference. Its ocean scene is not imported. The yard pond is a native Bevy mesh with its own wave animation, built from the same surface-before-underwater approach.
- **img2threejs 2.5.0** is not installed. Its installer only supports macOS and Linux, and this game is Bevy, not Three.js. The source can be linked manually later if a Three.js target is added.

## Still unfinished

- Audio (cicadas, wind, fire) now exists as three procedural loops; footsteps, story/dialogue audio, music and reverb/occlusion are still absent.
- No sitting interaction or two-visitor firepit moment; lanterns are not individually interactive.
- No multiplayer, visitor log or Roblox export.
- The hero treehouse now follows hill-a's composition (two unequal front gables, bay + dormer, red door, switchback stair with two landings, narrow balcony, rope bridge and lookout on the right bough). Remaining gaps to the source: the lookout is somewhat larger; roof eaves are not bell-cast/flared; the left-branch foliage comes from the game's leaf-card canopy; the back/right faces are derived conservatively because the source only shows one 3/4 view.
- The old interior, deck prop set and old lookout prop set were removed in this exterior-first pass; BMO, the quilt, the lookout bench/telescope and related dressing are no longer in the scene. Re-adding an interior (with a new room) and outdoor dressing is future work.
- Research items not built: the top-of-tree lookout boat, treasure room, separate kitchen/living room and multi-room bedroom. The research links are secondary sources and the props are original homages, not show assets.
- Birds and butterflies are low-detail animated meshes, not rigged characters; BMO is a console prop, not a walking NPC.
- Jay and Sunghoon have arm/hand rigs and four facial blendshapes, but the holding arm is planted (Jay's left on the neck, Sunghoon's left on the scepter) while only the free arm animates; there is no finger articulation or cloth simulation, and the blendshapes are not driven by gameplay yet. The source hands/props are still fused photogrammetry separated by rigid weights rather than remodeled; hair is chunky; the neck seam remains. Leg swing is deliberately small because the merged jeans stretch at the crotch; the hugging beat is still a lean.
- The three new districts are playable target areas built in one pass; the trails and district interiors were spot-checked from their entry cameras and a few bar/trigger walks, not exhaustively walked edge to edge. Collision is primitive circles/boxes, so some corners are approximate.
- The Physika barrel is a one-shot: it does not reset until the app restarts, and its 34 shards are small enough to disappear into the tall grass after scattering.
- The Poly Haven pier section is decorative and has no walkable collider or boarding interaction.
- Windows are glazed panels, not cut-through openings.
- No grass/leaf vertex-shader wind, no GPU particles, no fluid/water, no GI or reflections. Foliage sway is mesh-level translation.
- No 3DGS reconstruction yet. Brush 0.3.0 is installed at `tools/brush/brush_app.exe`; it still needs multi-view footage or a COLMAP/Nerfstudio dataset, which this project does not have.
- Pond waves and leaf motion run on the CPU. There is no custom grass/water WGSL shader, no audio, and no ray-traced GI.
- Still a stylised prebuild, not a claim of Afterlight/GPT-6.3 Astra parity.

## Assets and sources

- **Postcard plate:** `assets/stages/hill.jpg` / `hill-moment.jpg`, generated in Google Flow for the visual direction.
- **Hero tree:** `assets/models/gnarled_tree.glb` + `gnarled_tree.blend`, modeled in Blender 5.3.1 using the skin-modifier workflow; source in `tools/make_gnarled_tree.py`.
- **PBR materials:** CC0 Poly Haven sets under `assets/textures/adventure/` (bark, planks, roof, stone, linen and more).
- **Generated textures:** `ground_macro.jpg` (8K), `plaster.jpg`, `smoke_puff.png`, roof shingle recolour, foliage cards.
- **Sky:** graded from the CC0 Poly Haven `kloofendal_48d_partly_cloudy_puresky` HDRI.
- **No Dust** in the visible Hill scene.
- **Fonts:** local Georgia / Segoe UI.
- **Blender Agent Skills:** [EL4CTEO/blender-skills](https://github.com/EL4CTEO/blender-skills), cloned under `tools/blender-skills` for headless asset QA.
- **Baku:** [anoma.ly/baku](https://anoma.ly/baku/), installed under `tools/baku-install`; used for the lookout pavilion, treehouse roof, bay window and Baku previews. [Psychoscript](https://github.com/anomalyco/psychoscript) is the confined Blender scripting language it runs.
- **Retired treehouse crown:** `assets/models/treehouse_crown.glb` + `.blend`, source in `tools/baku_treehouse_crown.js`; an upper-trunk experiment no longer spawned.
- **Game-ready characters:** `assets/models/game/jay-lod{0,1,2}.glb` and `sunghoon-lod{0,1,2}.glb`, built by `tools/characters/build_characters.py`; verification views in `renders/char/` and in-engine captures in `renders/characters-ingame/`. Legacy rigs are archived in `assets/models/backup-pass3/`; the earlier `tools/rig/rig_characters.py` / `rig_characters_v2.py` scripts are superseded by `tools/characters/`.
- **Physika barrel:** `assets/models/physika_barrel.glb` + `.blend`, source in `tools/physika/make_barrel.py`; fractured and baked with Physika 0.2.0, then converted to ordinary keyframes for glTF.
- **Free CC0 models:** Poly Haven `Lantern_01`, `Barrel_01`, `ladder_sectioned_01`, `dead_tree_trunk`, `flower_gazania`, `modular_wooden_pier` in `assets/free/`, see `assets/free/manifest.json`.
- **Kenney CC0 props:** 56 staged models in `assets/free/kenney/<pack>/`, see `assets/free/kenney/manifest.json`; placed by `src/bin/hill/kenney.rs.inc`.
- **Ambience:** `assets/audio/*.wav`, generated by `tools/make_ambience.py` (deterministic, CC0).
- **Lookout pavilion:** `assets/models/lookout_pavilion.glb` + `.blend`, source in `tools/baku_lookout_pavilion.js`.
- **Treehouse roof:** `assets/models/treehouse_roof.glb` + `.blend`, source in `tools/baku_treehouse_roof.js`.
- **Treehouse bay window:** `assets/models/treehouse_bay.glb` + `.blend`, source in `tools/baku_treehouse_bay.js`; built headlessly, pending in-app capture.
- **Retired prototypes:** `ridge_cupola.glb/.blend` (`tools/baku_ridge_cupola.js`) and `front_dormer.glb/.blend` (`tools/baku_front_dormer.js`); no longer spawned.

Poly Haven assets are CC0. The Blender skill pack is MIT. Everything else is original code/generated art for this project. This is an unofficial fan-inspired prebuild: BMO, Finn's hat/backpack, the Enchiridion, Tree Trunks' pie, the hidden Snail and bacon pancakes are original geometry/procedural homages, not ripped assets. Adventure Time and its characters belong to their rights holders.

## Project shape

```
atlas/
  src/bin/hill/
    main.rs        app, camera, input state, UI, ambient animations, mouse guard
    world.rs       terrain, treehouse, interior, trees, foliage, firepit, sky, collisions
  assets/
    models/gnarled_tree.glb / .blend
    models/lookout_pavilion.glb / .blend
    models/treehouse_roof.glb / .blend
    models/treehouse_bay.glb / .blend
    models/ridge_cupola.glb / .blend      # retired prototype
    models/front_dormer.glb / .blend      # retired prototype
    stages/
    sky/
    textures/adventure/
    fonts/
  screenshots/
  tools/
    make_gnarled_tree.py
    make_ground_macro.py
    baku_lookout_pavilion.js
    baku_treehouse_roof.js
    baku_treehouse_bay.js
    baku_ridge_cupola.js      # retired prototype
    baku_front_dormer.js      # retired prototype
    validate-hill.ps1
    preview_gnarled_tree.py
    dust_gen.mjs
    capture-window.ps1
  src/main.rs      older jayhoon-atlas research binary
```
