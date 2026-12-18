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
| Scroll | Zoom in orbit |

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
- The interior remains the same enterable room: bed, rug, desk, candle, bookshelf, windows, lantern and warm light.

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

- Visible bodies: `assets/models/jay-faithful.glb` and `assets/models/sunghoon-faithful.glb`, the pass-2 models. They total about 200 MB and take a few seconds to load.
- 143-second loop, ten beats: fire, race, stairs, bridge, lookout, meadow, wildflower, dance, race home, fire.
- No interaction system. They do not follow, prompt, or give quests.
- The GLBs are static. Movement is whole-body: path, turn, bob, lean, sway. No limb rig. The hug is a lean, and the wildflower is a separate prop.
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

- Audio (cicadas, wind, fire, footsteps, music) is still absent.
- No sitting interaction or two-visitor firepit moment; lanterns are not individually interactive.
- No multiplayer, visitor log or Roblox export.
- The treehouse now has a two-gable roof and a projecting bay window, but it is still a compact cabin rather than the postcard's fully stacked/crooked multi-wing house. Flared/bell-cast eave curves and the postcard's wrap-around stair/trunk massing are not built yet.
- The headless bay pass is compile-checked and Baku-previewed, not yet in-app tested; its new deck-level bay collider and the interior gear relocation need a fresh route walk when the game window can reopen.
- Research items not built: the top-of-tree lookout boat, treasure room, separate kitchen/living room and multi-room bedroom. The research links are secondary sources and the props are original homages, not show assets.
- Birds and butterflies are low-detail animated meshes, not rigged characters; BMO is a console prop, not a walking NPC.
- Jay and Sunghoon use the pass-2 static GLBs. Their day loops on whole-body motion only; there is no skeleton, walk cycle, or hand/arm animation, and the hug is staged as a close lean.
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
