# JAYHOON — The Hill Above

A small, walkable 3D prebuild of the Adventure Time world in Rust/Bevy, now on its second detail-and-life pass. It is no longer just clean box geometry: the hill has a baked 8K trail/ground map, a Blender-built gnarled tree, ivy, shrubs, boulders, stepping stones, window boxes, porch stores, a double-gable treehouse roof, smoke, drifting motes, fluttering flags, fog and SSAO.

The old `jayhoon-atlas` Ashidori/Woodsboro research scenes remain as a second binary. This README covers the Hill build.

## Realism pass (26 Dec 2026, `web/`)

- **Filmic golden hour instead of neon daylight.** Exposure, fog, environment
  and key/rim light were rebalanced: a lower warm key with a cooler rim, a
  dusty rose-peach exponential haze (`0xe6b9a5`, density `0.00046`), slightly
  lower bloom, and a split-tone grade just below unity saturation. This keeps
  Candy's dyes rich without fluorescent greens/pinks and lets the horizon
  ranges recede into the sunset.
- **Natural meadow palette.** Terrain greens were shifted toward olive and
  moss, grass-card roots and tips were toned down, and broad dry/lush colour
  waves were added to the terrain vertex colours. The Ice snowline gained a
  low-frequency wobble so it no longer reads as a perfect stamped circle from
  the world overview.
- **Leaf-spray treehouse crown.** The 62 balloon-like canopy spheres on the
  hero tree were replaced by 26 dark interior masses and 6,400 instanced,
  alpha-cut leaf sprays with per-instance tints, anisotropic filtering and a
  packed RGB/alpha texture (so distant mipmaps stay green instead of averaging
  to black). The sprays sit outside the shadow pass; the core masses still
  cast the crown shadow, and a faint translucent fill keeps the backlit side
  readable.
- **Living campfire.** The painted flame cards were replaced by eleven
  procedural shader plumes whose fbm turbulence bends and tears them, cooling
  from a gold root through amber to a transparent red tip. Nine soft smoke sprites
  rise, curl and dissipate above them, the point light flickers less
  aggressively, and `E` still toggles flames, smoke and firelight together.
- **Verification.** Live browser probes confirmed 11 shader flames, 9 smoke
  sprites, the 6,400-spray canopy, working fire toggle, no page exceptions and
  no lost WebGL context. World audit **916 records, 0 failures**; isolated
  traversal audit **23/23** including the fire toggle. Before/after captures
  and close-ups are in `../reports/realism-pass/` (see
  `before-after-sheet.jpg`).

## Viewing experience, living water and ambient life (24 Dec 2026, `web/`)

- **Viewing controls.** The browser world now opens with a compact glass HUD:
  destination rail (World, Hill, Candy, Ice, Fireside, Frozen Lake), Walk / Tour /
  Photo / Help modes, live location and mode chips, and a working compass.
  Orbit controls zoom toward the cursor and support arrow-key orbit, `+`/`-`
  zoom and WASD gliding. Preset flights arc smoothly and stop the moment the
  visitor touches the camera.
- **Walk mode.** Enter with `V`/`F` or the toolbar; `Shift` runs with a gentle
  FOV kick and head bob, arrow keys look, `[`/`]` tune mouse sensitivity, and the
  shadow focus follows the walker. Crosshair, zone-entry toasts and pointer-lock
  handling make first person readable without changing the traversal physics.
- **Guided tour and photo mode.** `T` flies a six-stop cinematic loop (world,
  hill, fireside, Candy main street, Ice Kingdom, frozen lake) with captions,
  progress, pause/previous/next/dots/exit. Dragging or scrolling pauses it.
  `P` hides the whole interface for clean screenshots; `H` or `?` opens a full
  control guide.
- **Water that reads as water.** A shared GLSL living-water material drives the
  open leads in the frozen marsh, the Grass Lands brook, the swamp pools and the
  ice runnel: travelling analytic wavelets plus fbm micro-chop, view-dependent
  Fresnel reflection of the painted dusk sky, deep/shallow body colour and warm
  sun glints. The old flat dark-blue polynya fill is gone.
- **Ambient detail.** Ground-seated trail lanterns, a readable hand-painted fork
  signpost, a grass-cleared gingham picnic with basket and cushions, 18
  butterflies, 110 drifting fireflies, campfire sparks, 7 bunting garlands
  (84 flags + warm bulbs) and 7 tied balloons on Candy's main street, 84
  ice-crystal glints over the lake and 900 snowflakes drifting across the Ice
  shelf. These are decorative only and leave the audited ENV registry and all
  collision/traversal rules untouched.
- **Logical placement repair (24 Dec 2026).** A second runtime/visual pass moved
  every prop that was buried, floating or in the wrong environment:
  Frostgate's north tower no longer swallows statues, an obelisk or lanterns
  (the gatehouse now blocks placement); the 60 m mountain mass reserves its
  full flank so golems, igloos, snowmen and crystal spires stay out of the
  rock; wall brackets and heraldic banners now touch the authored wall face
  (raycast gap < 0.12 m); open-lake lanterns and the crystal spire in the
  basin were removed/re-sited; the frozen stair gained five carved blue-ice
  piers (broad feet, capitals keyed into the slab, solid colliders only below
  the walkable soffit);
  the Hearthglow water butt was moved from its floating ledge onto the measured
  stone plinth top beneath the downspout; brook boulders moved out from under
  the bridge; grass and flowers were cleared from the brook and swamp pools;
  Candy canes no longer stand inside the city; candy lanterns sit on the paved
  tiers instead of 0.27 m below them; trail lanterns stop outside the city and
  stay off the lake; and the market awnings render from both sides. The over-
  sized box "birds" that read as floating dark slabs were also slimmed and kept
  to the outer sky. A follow-up layout pass balanced the Ice forecourt props
  across both sides of the palace–gate axis, moved the gate-side lantern clear
  of the cobbled causeway, tapered the frost causeway ends, and removed the last
  brook boulder hidden under the swamp boardwalk. A third visual/ground-level
  pass then widened the frozen stair so the straight Ice-gate route actually
  climbs it, keyed the blue-ice pier caps to the ramp slope, added a fuller
  62-clump treehouse crown, replaced the card "birds" with modelled birds,
  made the HUD heading/location caption change per view, rebuilt the readable
  arrowed fork signpost in a clear meadow site, shrank the campfire flames to
  character scale, cleared grass from the fireside and signpost, removed trees
  blocking cottage 14, themed Ice trail lamps with authored crystal lanterns,
  lifted the Ice mountain core out of near-black, and enriched market counters.
  A first-person playthrough then exposed and fixed the issues that only show
  up while walking: `V` now spawns on a trail/threshold for each preset instead
  of at the aerial camera's nadir; a stair-aware 22 m root-flare collider stops
  ground cameras entering the dark treehouse underside while all stair/deck
  routes remain open; the Ice trail now skirts the east/south lake shore
  instead of walking over open water; trail dirt was narrowed from ~15 m to a
  ~7 m track with grass verge and a finer terrain grid; deep-buried horizon
  range skirts stop dark underside slabs floating above the snow; and redundant
  ambient Ice lanterns were removed from the authored crystal-lantern run.
- **Verification.** World audit **918 records, 0 failures**; traversal **23/23**;
  Phase 2 **12/12**; Phase 3 **14/14**; Phase 4 **11/11** (the Phase 4 water
  check now asserts the living-water shader). Browser probes confirmed mode
  buttons, keyboard walk/look, photo, help and tour controls with zero page or
  console errors. Captures are in `web/reports/current/upgrade-test/`.

## Phase 4 — horizon, Rock Candy ridge, avenue trees and Ice marsh/pool (22 Dec 2026)

Follow-up repair after Phase 3 review; see
[`benchmark/phase4/README.md`](benchmark/phase4/README.md).

- **Floating mountains/clouds fixed:** the old 50 cone peaks with detached snow
  caps (placed beyond the terrain edge) are replaced by three authored closed,
  grounded snow-capped mountain ranges (**Phase4_HorizonRangeA/B/C**, 39k–43k
  tris, 232–286 m summits) instanced as **32 ranges** on two rings. The terrain
  was extended to ±2400 m so every module stands on real ground; bases taper
  organically into buried aprons with no rectangular plinths or skirt walls.
- **Rock Candy mini-mountains fixed:** all **12** old two-cone crags behind
  Candy were replaced by three authored multi-peak crystal-mountain designs:
  Rose Quartz Sugar Massif, Mint Geode Crags and Berry Sherbet Spires.
- **Candy avenue trees fixed:** all **11** primitive pole-lollipop trees were
  replaced by three authored designs — Peppermint Pinwheel Tree, Caramel Toffee
  Triple and Sugar-Rose Lollipop Bower (~36k tris each; real twisted trunks,
  branches, spiral lollipops and ornaments).
- **Ice pool/swamp actually rebuilt:** the two flat blue cylinders are gone.
  **Phase4_IcePoolIceSheet** (124×100 m, 63,921 tris) is an authored frozen
  marsh solid with scalloped coves/spits, stratified ice shelves extending to
  −1.825 m, snow drifts, pressure ridges, frost cracks, trapped bubbles,
  refrozen pancakes, brash/slush and **13 dark open-water polynyas**. A 1.5 m
  basin is carved under it. 24 authored snow-boulder/ice-ledge bank clusters,
  45 frozen reed/cattail tussocks and 3 rime-sheathed dead-tree snags dress the
  rim. Existing jetty, walk support, canoe and floes are preserved.

Phase 4 adds **15 authored GLBs / 412,571 tris**, optimized **30.71 → 20.72 MB
(−32.5%)**. Final QA: **103/103 GLBs valid**, manifest **149/149**, world audit
**921 records, 0 failures**, traversal **23/23**, Phase 2 **12/12**, Phase 3
**14/14**, Phase 4 **11/11**; 53 inspection plates + 16 Phase 4 close-ups.
Scene measures **22.04 M triangles / 6,042 draw units** in the Phase 4 audit
at 60 fps/16.67 ms average rAF on this host. Evidence:
`web/qa/reports/current/phase4-*-before-after.jpg`, `phase4-repairs-contact.jpg`
and `phase4-evidence/`.

## Phase 3 — legacy world repair (22 Dec 2026)

Phase 3 freezes showcase production and replaces the surviving primitive world
geometry in place. The audit is in
[`benchmark/phase3/DEFECT_REGISTER.md`](benchmark/phase3/DEFECT_REGISTER.md);
the complete repair inventory, integration record, measured performance and
honest limitations are in
[`benchmark/phase3/README.md`](benchmark/phase3/README.md).

- **Candy:** the cylinder castle became the authored 81 m Sugarspire palace;
  all six striped leaning towers are individually designed; the box wall and
  stacked-cylinder gate were replaced by authored wafer bays, bastions and a
  guardian-flanked gateway. Twenty remaining generic houses became four new
  authored shops (the other 22 already use Phase 2 townhouses — zero generic
  Candy houses remain), all 24 hamlet gumdrop houses became authored cottages,
  and all 28 sphere-cluster cotton trees became three branched candy tree types.
- **Ice:** the cone-and-face mountain became a 228k-tri carved mountain-castle
  with its vaulted portal aligned to the existing stair landing; plain box
  curtain walls became 48 instanced authored bays + 11 bastions; 10 igloos,
  24 penguins and 8 snow golems are authored; 12 flags and 8 wall banners use
  modelled cloth; the frozen pool jetty and 18 floes were replaced.
- **Grass:** the sphere-stone well became an authored slate-roofed, windlass-and-
  bucket village well. Every hill and Ice conifer (184 + 148) now uses authored
  firs: full masters inside 140 m, decimated copies of the same trees beyond.
  The brook now runs into a new mossy swamp pool with a boardwalk and moored
  punt, reeds, cattails, lilies, fallen mossy log, bank boulders and swamp
  willow. The fireside ring uses authored mossy boulders.

**Phase 3 evidence:** 47 authored repair GLBs + 2 runtime fir LODs (49 files);
all 49 Phase 3 GLBs pass validation (88/88 across all phases), and the texture
optimizer reduced 189.4 MB → 140.4 MB. Final QA: world audit **921 records,
0 failure groups, 134/134 assets loaded**; traversal **23/23**; Phase 2
acceptance **12/12**; Phase 3 acceptance **14/14**; 53 live inspection plates
plus 30 close-up geometry plates. Matching-camera before/after evidence uses
the untouched original 21 cameras: `web/qa/reports/current/phase3-*-before-after.jpg`
and `phase3-repairs-contact.jpg`.

## Phase 2 — full world asset production (22 Dec 2026)

Phase 2 extends the three-asset benchmark into every district with **36
additional original GLBs**, each with an editable `.blend` source and build
script under [`benchmark/phase2/`](benchmark/phase2/README.md):

- **Grass Lands:** Hearth & Crumb jettied inn/bakery with a modelled interior;
  The Stillroom apothecary + open forge; a detailed timber-and-stone arch
  bridge over a new brook; and four original trees (oak, birch, pine, willow).
  All eight remaining hamlet cottages were replaced by four authored cottage
  variants with deep stone retaining skirts, and 34 authored trees now frame
  the village green and 4 cobbled links.
- **Candy Kingdom:** an elaborate multi-tier candy fountain replacing the old
  cylinder fountain, a 24-sector pastel fountain plaza, a 23.7 m civic clock
  tower/town hall, a coachbuilt Sugarplum delivery carriage, and six authored
  street-furniture types (lamp, signpost, bench, display cart, planter,
  bollard). Eighteen primitive town houses were replaced by four authored
  townhouse variants.
- **Ice Kingdom:** the 35.9 m Rimecourt Palace on the outer shelf, a walkable
  16 m Palace Way skybridge with a 5.22 m crown, a companion ice pavilion,
  five crystal formation types, a carved sentinel, a frost owl, a rune
  obelisk and an ornate ice lantern. 18 formations dress palace gardens and
  courtyard groves; 12 skyline spires and 10 trail lanterns were replaced by
  authored assets.

The Sugarplum Confectionery frosting was explicitly corrected in this pass:
pattern-free pastel mottling and gentler normals replace the striped albedo,
and the shop was rebuilt. New Phase 2 GLBs are texture-budgeted
(512 px detail / 768 px hero cap, JPEG-recompressed, binary-compacted) from
197.6 MB measured pre-optimizer to **122.5 MB** total. Reused trees/townhouses/relics share
prepared geometry/material templates.

Final verification: **39/39 GLB assets valid**; world audit **905 records,
0 failure groups, 85/85 manifest assets loaded**; traversal audit **23/23**;
Phase 2 acceptance **12/12**, including real keyboard crossings of both
bridges (Grass crown 21.54 m, Ice crown 25.82 m); **53 live in-world plates**
including 20 Phase 2 plates. Evidence: `web/qa/reports/current/phase2-contact-sheet.jpg`,
`phase2-audit.md`, `world-audit.md`, `traversal-audit.md`, and
`benchmark/validation_report.json`.

## Asset craftsmanship benchmark (22 Dec 2026)

The Three.js world now has three authored heroine assets built with the installed
local tools rather than primitive scaffolding:

- **Hearthglow Cottage** replaces the sixth Grass Lands hamlet cottage
  (`hill:cottage:13`): jettied half-timber construction, true wall openings with
  deep window reveals, modelled slates, dormer, stone chimney, copper gutters,
  water butt, bracketed porch, flower boxes, ivy and lantern.
- **Sugarplum Confectionery** replaces the south-side Candy house at local
  `(-60.49, -16.85)` and faces the main street: recessed display bay with
  shelves and modelled patisserie, piped shopfront, scalloped striped awning,
  gold lettering, fluted frosting upper storey, licorice balcony, spiral-piped
  meringue roof and a 14.6 m candy-cane turret with real helical ribbons.
- **Frostgate Gatehouse** replaces the primitive Ice gatehouse: carved pointed
  arch of individual voussoirs, ashlar-coursed twin towers, raised bronze
  portcullis with chains, glazed lancet windows, rune friezes, heraldic banners,
  bronze lanterns, crystal crown spires, icicle fringes, snow drifts and ice
  outcrops. The walkable opening and four gate colliders are preserved.

Production used **Blender 5.3.1** (Python/bmesh, Cycles, bundled glTF exporter)
for modelling, materials, `.blend` sources and GLB export, the local **ComfyUI
0.49.0 + Comfy Tatami** Image-to-Material graph for Frostgate's glacial ice PBR
maps, and the existing headless-Edge QA harness. Full tool inventory, workflow,
source paths, counts, corrections and limitations are in
[`benchmark/README.md`](benchmark/README.md). Editable sources live in
`benchmark/sources/`; GLBs are exported to `assets/models/benchmarks/` and staged
to `web/assets/models/benchmarks/`.

Verification on this pass: **GLB structural validation 3/3 passed**; world audit
**807 records, 0 failure groups, 49/49 manifest assets loaded**; traversal audit
**23/23 checks passed**; **33 in-world plates** including 12 dedicated benchmark
views. See `web/qa/reports/current/benchmark-contact-sheet.jpg`,
`web/qa/reports/current/world-audit.md`, `web/qa/reports/current/traversal-audit.md`
and `benchmark/validation_report.json`. `web/stage-assets.mjs` now also copies
the benchmark GLBs.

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
cargo run --bin hill -- --lookout              # rope-bridge lookout
cargo run --bin hill -- --meadow               # meadow and wildflower area
cargo run --bin hill -- --yard                 # coop, chickens and yard well
cargo run --bin hill -- --porch                # BMO corner, charging lead and carved M
cargo run --bin hill -- --pond                 # Tree Fort yard pond
cargo run --bin hill -- --candy                # Candy Kingdom gate and market
cargo run --bin hill -- --ice                  # Ice Kingdom gate and courtyard
cargo run --bin hill -- --village              # Grass Lands village, well and windmill
cargo run --bin hill -- --physika              # stand beside the Physika barrel
```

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
  volume + trunk colliders.
- **Dropped in this pass:** the old enterable interior, the deck prop set and
  the old lookout props (`add_adventure_dressing`, `add_tree_fort_details` are
  kept in source history but no longer spawned). Exterior-first was the agreed
  trade. The old treehouse GLBs remain as retired assets.

Flow was used for two derived treehouse views in the existing project, but both
came back mirrored and redesigned (lookout moved to the left, roof/stair
changed), so they are stored as rejected reference attempts and the unseen
right/back faces were derived conservatively instead.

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
two hero environment GLBs from `atlas/assets/models/`.

**Hero assets remade 20 Dec 2026.** The original environment GLBs were lost from the
old machine. `atlas/assets/models/{treehouse,gnarled_tree}.glb`
are new originals generated by the tracked scripts in `atlas/remake/`
(`build_tree.py`, `build_treehouse.py`). They are deliberately un-ignored in `.gitignore` and
committed. `stage-assets.mjs --check` now reports 46/46 files present; the
page shows no `#asset-warning`, and a missing asset still appears in
`window.__assetFailures` if one is removed later.

The remake is a clean stylised rebuild, not a recovery: treehouse 10,421 tris /
27 materials; gnarled tree 2,052 tris / 5 materials.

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

Known gaps in the web version: no NPCs, no interiors, the candy towers are still
stacked cylinders rather than sculpted cake, and the walk colliders are circles
and oriented boxes around buildings, trees, props and curtain walls rather than
the exact triangle meshes.

#### Web build: treehouse fix and walk mode

- **Treehouse seated by measurement.** It computes its own `Box3` and now drops
  far enough that the foot of its modelled switchback stair meets the slope
  (the earlier extra primitive mound/ramp/stones were removed once the real
  stair was made walkable).
- **Walk mode.** Press `V`: pointer-lock first person with WASD, Shift to run,
  Space to jump, gravity and terrain following. Press `V` or `Esc` to return to
  orbit; `R` resets to the hill path.
- **`?cam=x,y,z,tx,ty,tz`** positions the camera for inspection shots.
#### Web appearance pass (22 Dec 2026)

- **Golden-hour sky and light.** Replaced the washed-out physical sky with a
  painted shader: dusty-rose zenith, apricot mid-band, butter-gold horizon, a
  large pale sun with halo, and sparse fbm cloud streaks. Fog now matches the
  horizon, the key light follows the same sunward direction, and the renderer
  uses neutral tone mapping so the warmth does not turn grey.
- **Meadow instead of mud.** The imported 2K ground photo was re-graded in a
  canvas to a light neutral detail map so the terrain vertex colours (grass,
  trail, snow, candy plateau) read as their own colours. Grass is now 60k
  alpha-cut tuft cards (previously opaque square texture cards that looked
  like brown sticks) concentrated around the hill; wildflowers are smaller
  flat five-petal meshes instead of spherical confetti.
- **Cleaner horizon.** The hard pink pyramid ring was replaced with 50 lower,
  irregular, heavily haze-blended peaks in regional palettes (cool behind the
  Ice Kingdom, rosy behind Candy, sage elsewhere). The snowfield around the
  Ice Kingdom was widened to cover the snow-pine belt.
- **Hill and hamlet.** The default Hill camera is lower and closer, with the
  foreground kept clear of large trees and near-view cottages. Extra primitive
  mound/ramp/stepping-stone meshes were removed from the real treehouse model.
  Cottages gained stone footings, timber framing, chimneys, multiple lit
  windows, doors with knobs and flower boxes, plus wall/roof colour variation.
- **World overview.** The World preset is a wider, closer postcard showing the
  snowy Ice Kingdom, the tiny hill/treehouse hub and Candy together.
- Evidence: `screenshots/remake/web-appearance-final/contact-sheet.jpg` and the
  individual `world`, `hill`, `hill-close`, `hill-front`, `candy`, `ice` shots.

#### Web physics pass (22 Dec 2026)

- **Real collision world.** Replaced the three placeholder collision circles
  with **503 collider shapes + 2 curtain-wall rings**: oriented boxes around
  every cottage, the treehouse house volume and the city buildings; circles
  around trees, rocks, carts, stalls, barrels, snowmen, logs, the fountain, the
  Ice spires and the central mountains. Candy and Ice walls now block entry
  everywhere except their actual gate openings. Collision resolution is
  iterative and slides along surfaces instead of sticking or teleporting.
- **Walkable treehouse.** The measured local coordinates from
  `remake/build_treehouse.py` drive a floor system for the three switchback
  stair flights, both landings, the top landing, balcony, sagging rope bridge
  and lookout deck. The GLB is also seated about 2 m lower so the foot of the
  real stair meets the slope, and the trunk/house have their own colliders.
  A human-like route walks from the grass up Stair A → landing → Stair B →
  landing → Stair C → balcony → rope bridge → lookout (verified in the browser).
- **Jump and momentum.** Space is now edge-triggered with a 0.15 s jump buffer:
  holding Space performs exactly one hop instead of auto-bunny-hopping. Running
  jumps preserve horizontal velocity in the air; releasing W mid-air retains
  reduced momentum, and ground friction settles the player on landing.
- **Other fixes.** Escaping walk mode now hands the camera back to orbit aimed
  along the current look direction; pointer-lock rejections are handled; `R`
  resets to the hill path; steep terrain walls block instead of being climbed;
  the HUD documents the new keys.
- Verified via headless CDP probes: wall non-gate approaches stop and slide at
  both kingdoms; both gate openings are passable; cottage and pine approaches
  stop at `radius + 0.48 m`; holding Space gives one `1.56 m` hop then stays
  grounded; the stair/bridge/lookout route reaches `y = 37.61 m` on the lookout.
  Evidence logs: `screenshots/remake/web-physics/`.

**Gravity re-check (22 Dec 2026).** `GRAVITY = 22 m/s²`, `JUMP_SPEED = 8.4 m/s`
are now named constants exposed through `__atlasDebug`, and `updateWalk()`
records `walk.lastDt` for frame-accurate checks. Re-run results:

- Free-fall over 61 airborne frames: median `Δvy/dt = 22.000 m/s²` (energy fit
  21.65); lands at `y = 21.000`, exactly the terrain.
- Jump: measured apex `1.569 m` vs theory `v²/2g = 1.604 m`; measured airtime
  `0.750 s` vs `2v/g = 0.764 s`; holding Space gives exactly one hop; lands at
  `dy = 0.000`.
- Falling onto raised surfaces lands exactly: treehouse balcony `36.550 m`
  (terrain `29.001 m`), Ice cave landing `61.000 m` (terrain `21.000 m`).
- Walking off the balcony falls and lands on lower ground at `28.22 m`.
- **11/11 gravity checks passed**, zero page exceptions or console errors.
  Log: `screenshots/remake/web-physics/gravity-check.txt`.

#### Ice Kingdom hill rebuild (22 Dec 2026)

The Ice Kingdom was visually and physically broken on close inspection:

- The old frozen stair was built at `x = 18 + i*5, y = 2 + i*4`, so it rose
  *away* from the mountain and floated out over the courtyard, leading nowhere;
  the eyes were also placed several metres off the cone surface.
- Random snow golems, igloos, spires and a `snowTreeA` were landing in the
  gate corridor and across the stair line; the massive spires made the front
  of the hill a jumble of invisible walls and giant cones in first person.
- The ice wall's collision opening was wider than the visible gap and the
  gatehouse pillars had no colliders.

Fixes:

- **Rebuilt frozen stair**: 68 shallow ice treads on a solid blue ice ramp,
  running from the courtyard (`local x=96, y=0.15`) up the east face to a landing
  at the cave mouth (`local x=12..28, y=40`), with corner posts and a dark cave
  threshold. The eyes now sit on the snow-cone surface, icicles hang from the
  top of the mouth, and the landing is aligned with it.
- **Walkable**: `iceSurfaceAt()` carries the visitor smoothly up the whole
  65 m stair to `y = 61 m` on the cave landing; walking further stops at the
  cave threshold instead of falling through the dark mouth.
- **Decluttered courtyard**: the front 110° spire sector and the stair corridor
  are kept clear; snow golems and igloos are filtered out of the stair/gate
  corridor; front-facing spires no longer bury the hill.
- **Colliders**: the ice wall gate now matches the actual gatehouse opening;
  gatehouse pillars, igloos, snow golems and the 150 snow pines have colliders
  (total ~663 colliders + 2 rings). The mountain foot blocks only the ground
  level so the stair can pass over it.
- Verified in browser: gate passage works; walking from the courtyard climbs
  `y = 21.00 → 30.07 → 41.51 → 61.00 m` and stops at `x = -457.02` at the cave
  threshold. Re-run: `18/18` main physics checks still pass.
- Evidence: `screenshots/remake/web-ice-rebuild/` (orbit view, stair-foot,
  mid-stair, top-landing and look-back captures) and
  `screenshots/remake/web-physics/ice-rebuild-verification.txt`.

#### Grounding fix — the floating kingdoms (22 Dec 2026)

The actual reason "everything was still floating" was not the stair mesh: the
rolling terrain noise was added **after** the plateau formula. Around the Ice
Kingdom that made the snow vary by **-4.5 m to +5.9 m** relative to the Ice
group's single `baseY` (and -6 to -27 m further out), so the wall, spires,
igloos, golems, lake, stair, custom snow pines and lanterns were suspended or
buried. Candy had the same bug: its city disc and wall hovered up to ~6 m above
the ground at r=96, and the cotton-candy grove, outlying hamlets and Rock Candy
peaks used the single group `baseY` out to r=400.

- **Real flat shelves in `terrainHeight()`**:
  - Candy: flat at `y = 30` inside r=220, smoothly blending to natural terrain
    by r=300.
  - Ice: flat at `y = 21` inside r=245 (covering the wall, lake and pine belt),
    blending to natural terrain by r=315.
- **Every `mk()` piece is seated on the terrain beneath it**: inside a shelf
  the offset is zero; outside (outer pines/lanterns, cotton-candy grove,
  lollipop avenue, hamlets, Rock Candy peaks) each piece is lowered/raised by
  `terrainHeight(worldX, worldZ) - baseY`. No more floating decor.
- **Frozen lake fixed**: it used to be a 3 m-thick disc centred at local
  `(118, -70)` that covered the gate and stair foot (walking the gate put the
  camera inside it). It is now a flush pond outside the east wall at local
  `(155, -92)` with a walkable ice surface, and pines/snow piles are kept off
  it. The canoe moved to its west shore.
- The rebuilt stair bottom sits at `baseY + 0.15` so the flat shelf meets the
  first tread without a step.
- Verified: Candy/Ice orbit views now show walls, trees, pines and peaks
  meeting the ground; stair climb still reaches `y = 61 m`; the 18-check
  physics suite still passes with no console exceptions.
- Evidence: `screenshots/remake/web-grounding/` (`ice.png`, `candy.png`,
  `world.png`) and the refreshed `web-ice-rebuild` stair captures.

#### Slope seating and floating decor fix (22 Dec 2026)

A ground-level walk-through found the remaining floating elements:

- **Cottages on the hill slopes** were anchored at `terrainHeight(centre)`.
  Their 1.3 m stone footing touched the centre but the downhill side hovered
  above the slope, reading as a giant floating slab under the walls. Cottages
  now seat on the **lowest terrain under their footprint** (`groundUnder()`)
  with a 4.5 m deep stone footing that reaches below the downhill slope.
- **Placed props on slopes** (trees, rocks, logs, snow piles, stalls, etc.) now
  also use `groundUnder()` for their non-lifted base, instead of the centre
  height. All 628 placed props and 7 cottages were audited for bottom
  clearance: none float.
- **Lifted decor was actually floating in mid-air**: gingerbread figures and
  market food were `lift: 2.2`, hanging lanterns `lift: 8.5`, pancakes/mug
  `lift: 0.35`, and the canoe `lift: 1.5`. Those lifts were removed so they sit
  on the ground (the canoe now rests on the pond ice at the new lake shore).
  Remaining lifts are only items deliberately resting on real supports.
- Ice/Candy outer `mk()` pieces also use a footprint-minimum `groundUnder()`
  so outer cotton trees, hamlets and Rock Candy peaks don't hover on slopes.
- Ground-level evidence: `screenshots/remake/web-grounding/hill-ground-cottage.png`
  (foundation meets slope), `hill-ground-treehouse.png`, `hill-walk-start.png`,
  `candy-east-ground.png` (gingerbread figures on the ground),
  `candy-grove-ground.png`, `candy-gate-outside-ground.png`.

#### Candy castle central tower fix (22 Dec 2026)

Close inspection of the Candy castle showed the central tower was the weakest
model on the skyline:

- It was 20 stacked plain cream/vanilla drums, reading as a grey stack instead
  of a candy-striped tower, with sawtooth seams and a mismatched crown.
- Its 16 glowing windows were placed at a fixed radius of 9.4 while the shaft
  tapered from radius 11 to 7.4 — the upper row floated several metres off the
  tower in mid-air.

Fix:

- Rebuilt it as one **smooth tapered shaft** (radius 11 → 7.4, 24 sides) with a
  baked **16-band candy stripe** canvas texture (pink/rose/cream/vanilla bands,
  white icing seams and sugar speckles).
- Added a rose base collar, cream corbelled crown with 24 icing drips, and a
  properly seated rose cone roof + orb.
- Recalculated every window's radius from its height so it sits on the shaft;
  windows are now warm oval portholes half-embedded in the surface (no floating
  ovals, no dark frame holes).
- **Six leaning towers were also floating.** Their shafts began at local `y=22`
  at radius 36–40 — outside every cake tier (max radius 30) — so all six hung
  about 22 m above the plaza. They now run the full height from the ground
  (`y=0` to the same tops), with tapering/fading candy bands, icing rings,
  a cream/rose ground plinth and an icing collar. Town houses, market stalls
  and carts are filtered out of their footprints so the new bases do not
  intersect them. Their existing colliders now match the grounded geometry.
- Evidence: `screenshots/remake/candy-tower-fix/` — `before-tower-crop.png`,
  `candy-tower-crop.png`, `tower-south.png`, `tower-east.png`,
  `candy-high-south.png`, `candy-high-se.png`, `candy-high-east.png`,
  `candy.png`. The high-angle captures show all six leaning towers continuing
  down to rose/cream plinths on the plaza.
- `index.html` version-tags `app.js` (`?v=20261222-pbr-render`; previously
  `?v=20261222-candy-ground`) so an open tab cannot keep showing an old build
  after refresh.

#### Realistic golden-hour render pass (22 Dec 2026)

The cel pass is retired. The same web world is now lit, surfaced and graded as
a dusk scene, and a fresh ten-plate 1920 × 1080 gallery was captured from the
live build. The old renders and earlier captures remain in `screenshots/`
as history.

**Renderer and light**

- **PBR surfaces.** `MeshToonMaterial` and every ink hull are gone. Primitive
  world materials are `MeshStandardMaterial`, fed by 11 tiling procedural
  albedo/bump pairs: bark, timber, plaster, stone, overlapping roof shingles,
  ice, snow, sugar-streaked candy, leaf, woven fabric and brushed metal.
- **Loaded GLBs keep their authored response.** Treehouse and character
  materials preserve roughness/metalness and gain matching detail maps by
  material name (`Bark`, `Plaster`, `RoofGreen`, `Timber`, `Leaf*`, etc.).
  Bark, timber and leaves are lifted out of near-black shadow values.
- **Sky and atmosphere.** The painted sky shader has a cooler blue-violet
  zenith, rose mid-band and gold horizon, with two independently drifting
  fbm cloud decks lit from the sunward side. Distant peaks are eroded,
  multi-shouldered ridges; fog density was eased from `0.00052` to `0.00036`
  so the aerial haze separates rather than erases them.
- **IBL + lights.** A painted sunset equirectangular feeds a PMREM environment
  for ice, glass, brass and wet-looking edges. Key sun is `4.05`, hemisphere
  fill `1.18`, cool rim `0.90`, low warm bounce `0.28`; the sun shadow map is
  now 4096² with normal bias.
- **Post stack.** An MSAA ×4 HDR `EffectComposer` adds `UnrealBloomPass`,
  a monotonic linear grade (saturation, warm highlights, gentle contrast,
  vignette, fine grain) and `OutputPass` with ACES filmic tone mapping.
  A previous non-monotonic S-curve folded HDR highlights into rainbow fringes;
  the final grade keeps highlights monotonic, so sun, orb and ice reflections
  stay clean.

**Elements rebuilt or detailed**

- **Meadow.** 81,239 grass cards (three material tints, allocated from 96k)
  now carry a 33-blade fanned tuft texture with dark culms, sunlit edges and
  occasional oat-like seed heads. 4,608 wildflowers are crossed alpha cards with stem, leaves,
  five petals and warm centres, tinted per instance. Both are seated on the
  terrain and kept off the baked trails, snowfield and settlement floors.
- **Woodland.** The Kenney cone trees in the hill belt and snow forest were
  replaced by an organic instanced fir system: six overlapping eroded crag
  tiers per tree, vertex-coloured dark-to-light, plus irregular wind-packed
  snow caps on the snowy variant. Three green and three snow variants use
  15 draw calls in total. The old cone colliders were replaced by equivalent
  fir footprints (`660 colliders + 2 rings` in total).
- **Candy Kingdom.** All six leaning towers are now continuous parabolic
  tapered shafts (46 rings × 28 radial segments) instead of 24 stacked drums.
  They share the baked candy-band texture, receive torus icing belts at three
  heights, and carry warm portholes seated on each local taper radius.
  Cotton-candy canopies use a lobed fluff geometry rather than smooth spheres;
  the castle's candy-striped materials are now bump-mapped PBR.
- **Ice Kingdom.** Eroded `cragGeometry` formations replace the perfect cones
  for the mountain, spires, wall crowns and gatehouse; snow caps are separate
  irregular layers. The frozen lake is a frosted blue PBR sheet with vein
  texture and scattered low ice floes instead of blown-out white shards.
  Penguins gained eye whites/pupils, flippers and webbed feet.
- **Treehouse and hamlet.** The Baku treehouse and its rope bridge carry
  bark/timber/plaster/shingle/leaf detail. Cottages gained side-wall posts,
  sills, tie beams and braces plus four-light mullions in every window.
  The two primitive placeholder figures at the firepit were deleted; the
  actual rigged Jay and Sunghoon models remain there.
- **Fire and life.** The single orange flame cone is replaced by ten additive
  teardrop cards that stretch, sway, rotate and pulse independently over the
  log fire. Motes use a soft radial sprite instead of square points.

**Gallery**

Ten UI-free 1920 × 1080 plates are in
[`renders/realistic-world/`](renders/realistic-world/):

| Plate | Subject |
|---|---|
| `01-world.png` | World overview: Ice, hill, Candy under one dusk |
| `02-hill-hero.png` | The hill and treehouse from the meadow |
| `03-treehouse.png` | Treehouse portrait with gables, lanterns and bridge |
| `04-campfire.png` | Jay and Sunghoon at the fire, Candy on the horizon |
| `05-candy-kingdom.png` | Candy castle, striped leaning towers and fluff groves |
| `06-ice-kingdom.png` | The frozen hold and its snow forest |
| `07-ice-gate.png` | Gatehouse, frozen stair and cave face |
| `08-frozen-lake.png` | Frosted lake, floes, snow firs and jetty |
| `09-meadow-detail.png` | Fanned grass, blooms and timber detail |
| `10-treehouse-fireside.png` | The pair and campfire, Ice Kingdom beyond |

Contact sheet: [`renders/realistic-world/contact-sheet.jpg`](renders/realistic-world/contact-sheet.jpg).
Capture logs: [`renders/realistic-world/verification.txt`](renders/realistic-world/verification.txt).

**Verified**

- Rendered in headless Edge/WebGL at 1920 × 1080 with characters enabled
  (`?chars=1`) from the live local server; zero page exceptions, zero console
  errors, zero missing assets across all ten plates.
- The existing physics suite was re-run after the forest rewrite and renderer
  changes: **18/18 checks pass** — single jump, jump momentum, fir/cottage and
  kingdom wall collisions, both gates, all three stair flights, balcony,
  bridge, lookout and `V` orbit return. Log in `verification.txt`.
- `app.js` version tag bumped to `?v=20261222-pbr-render`.

#### World environment overhaul — placement, support, collision and QA (22 Dec 2026)

This pass targets spatial correctness rather than appearance. It replaces the
ad-hoc scatter and nine-point grounding with a registered, deterministic,
support-aware environment system, rebuilds both kingdom districts around it,
and adds reproducible browser QA under `atlas/web/qa/`.

**Baseline defects found by inspection**

- Both baked trails stopped **~115 m short of their gates**: Candy at
  `(305, -205)` vs gate `(355, -325)`, Ice at `(-310, 80)` vs gate
  `(-358, 190)`. Grass was planted on the trails anyway.
- The Candy gate had a solid wall of **portcullis bars from y=4 to y=42**
  across the passage, while the collider ring allowed walking straight through
  it.
- Candy's city floor was **1.05 m above the terrain datum**, but the walker
  only used `terrainHeight`, so a visitor entering the gate would sink 1 m
  into the floor. The custom primitive market stalls also duplicated the real
  GLB stalls, and GLB stall awnings were rotated to face *away* from the
  street. All 24 market food items were placed on the ground at random
  offsets, not on counters.
- A relocated Grass Lands cottage at `(-22, 48.5)` sat directly on the new
  Ice trail. Cottage footings were placed from the minimum of a 9-point
  sample, which could leave the deepest downhill corner short.
- The treehouse trunk collider ran 25 m above its visible trunk; its seat was
  derived from the bounding-box minimum rather than the modelled stair foot.
- The hanging lantern GLB (pivot above its mesh, min Y `-0.567`) was treated
  as a ground prop, and lantern/bench/barrel/stall/food/flag/snowman scales
  were 2–4× human scale. Outer cotton-candy fluffs and hamlet roofs each
  queried `groundUnder` independently, so pieces could drift apart on slopes.
- The canoe sat on the jetty and below the lake sheet; the jetty had visible
  piles but no walkable surface. Golems, igloos, spires, pines and piles were
  scattered with rejection rules limited to towers/corridors, not footprints.

**Placement system (`ENV`, `placeGLB`, `placeOnAssetSurface`)**

- Every manifest GLB is measured for local min/max, pivot offset, size,
  meshes, vertices and triangles before placement. All 48 manifest assets load.
- Ground contact uses dense footprint sampling, not nine generic points:
  rectangles get an 11 × 11 grid (121 samples), circular props get a centre
  plus six rings (131 samples), and tree trunks get their own dense disk.
  Placement profiles decide the support percentile and allowed embed/contact:
  natural rocks, rigid stalls/carts, centre-anchored posts, root-anchored
  trees and foundation buildings each have explicit tolerances.
- Cottages use a **computed-depth stone foundation**: the footprint maximum
  sets the wall base, the minimum minus 0.35 m sets the footing bottom, and
  the wall/door datum sits within 0.03 m of grade.
- Every placement passes one clearance query: canonical trail corridors
  (`TRAILS`), registered object footprints, reserved exclusions, and category
  spacing. Scatter counts are seeded per category; results are deterministic.
- `ENV.records` is the single source of truth: 807 environment records at the
  time of writing, each with id, zone, kind, physical class, world bounds,
  footprint, support datum, collider ids and placement inputs.
- `placeOnAssetSurface` seats items on measured asset-local planes (stall
  counter `y=0.3655`; log top `y=0.367`) and validates containment at build
  time. 24 foods sit on 8 market counters (3 each); pancakes and the mug sit on
  the large fire log.

**Composition and geometry**

- **Canonical trails.** `TRAILS` now runs from the hill to *inside* both gate
  arches: Candy trail ends at `(418, -325)` through the gate to the forecourt;
  Ice trail ends at `(-374, 184)` at the stair foot. Terrain colouring is
  applied after district tints so the dirt road stays visible up to each
  gate; grass, trees, props and stalls all query the same trail margin.
- **Grass Lands.** Nine slope-founded cottages (with side framing, mullions,
  flower boxes and variable roof/wall colours) form the hill hamlet. A new
  hand-built **village well** (stone retaining plinth, 12-stone ring, water,
  timber posts, windlass cranks, shingled gable roof, rope and banded bucket)
  gives the settlement a civic landmark and is grounded/registered like every
  other structure.
- **Fireside terrace.** `terrainHeight` grades a real flat terrace at
  `FIRE_SITE = (-16, -26, r 9.5→15.5, y 22.6)`; firepit stones, logs, pancakes,
  mug and the two dynamic actors share that one datum.
- **Treehouse.** Seated from the modelled stair entry local `(4.92, 7.30, 0)`
  to within 0.02 m of terrain; trunk/house colliders now match actual mesh
  bounds. Six walkable support rectangles are registered: three switchback
  flights, balcony, sagging rope bridge and lookout.
- **Candy Kingdom.** Rebuilt with 42 individually collision-checked houses
  (six-ring-cylinder mint, wafer-roll, dome types; each seated on its floor
  tier), eight real GLB stalls facing the main street, six carts, fourteen
  barrels, twelve street lanterns, eight benches, eleven lollipops aligned to
  the approach trail, 28 whole-tree cotton-candy groves, four compact
  gumdrop hamlets (24 houses with icing belts, framed doors/windows and varied
  palettes) and twelve Rock Candy crags. The city floor is three walkable tiers
  (0.12 / 0.20 / 0.28 m) with a frosted street ribbon, border and alternating
  inlaid pavers; the raised portcullis leaves 25 m of clear passage. Six
  leaning towers remain a single castle complex with shared overlap group.
- **Ice Kingdom.** Lake sheet at local `+0.14`, piled jetty deck at `+0.515`
  with support piles and a walkable support service, canoe moved onto open ice
  clear of the jetty. Thirteen eroded spires, 18 penguins, 8 snow golems,
  12 igloos, 11 trail lanterns, 12 flags, 8 wall-bracket hanging lanterns,
  18 ice floes, 148 snow firs and 184 hill firs are all clearance-checked.
- **Interactive/dynamic classes.** The firepit is the interactive record
  (`E` toggles flame cards + warm point light); Jay and Sunghoon are registered
  dynamic actors with feet contact records. Static solids, walkable surfaces
  and decorative non-solids cover the rest.

**Reproducible QA (`atlas/web/qa/`)**

```powershell
cd atlas/web
node qa/run-world-audit.mjs
node qa/run-traversal-audit.mjs
node qa/capture-inspection.mjs
node qa/run-all.mjs            # all of the above
```

No Playwright dependency: the harness serves `atlas/web` on an ephemeral port
and drives headless Edge over CDP. See [`web/qa/README.md`](web/qa/README.md)
for method and explicit limits, and [`web/qa/reports/current/`](web/qa/reports/current/)
for committed evidence.

**Latest results**

- **World audit: 807 records, 0 failure groups.**
  - 48/48 manifest assets loaded; no missing assets, no non-finite/zero-scale
    transforms.
  - Physical classes: 632 static-solid, 1 interactive, 168 decorative-non-solid,
    4 walkable-surface, 2 dynamic.
  - 639 player colliders + 2 ring colliders; 0 invalid dimensions/orphans;
    630/632 static solids own colliders and the remaining two are the wall-ring
    records backed by the two validated ring colliders; 0 collider/footprint
    mismatches.
  - Grounding: 702 terrain-seated records checked at 121–131 dense samples
    each; 9 cottage foundations; 26 asset-surface items; all pass, 0 floating
    or over-buried records.
  - Intersections: 317,206 solid/decor pairs checked; 0 solid overlaps and
    0 decorative soft overlaps.
  - Navigation: 2,703 trail probes, 153 gate/main-street probes and 11 walkable
    surface checks; 0 blocked.
- **Traversal audit: 23/23 checks passed** — jump/landing, momentum, fir and
  cottage collisions, Candy/Ice walls + gates, Candy floor, frozen stair,
  jetty, all three treehouse stair flights, balcony, bridge, lookout, fire
  toggle, orbit return, and zero page/console errors.
- **Visual inspection:** 21 plates at 1600 × 900 across world overview (two
  angles), hill/treehouse (hero, portrait, ground level, fireside), Grass
  Lands (cottage close-up, hamlet, well), Candy (gate approach, main street,
  market counter, hamlet) and Ice (entrance, gate/mountain portrait, jetty,
  lake, forest). Contact sheet:
  [`web/qa/reports/current/inspection-contact-sheet.jpg`](web/qa/reports/current/inspection-contact-sheet.jpg).

**Limits:** grounding is dense-sample analytic, not a triangle-BVH test
against every decorative mesh; collision remains circle/OBB-based for stable
movement (intentional roof eaves can overlap above head height); traversal
checks cover representative routes rather than every possible jump. See the QA
README. `index.html` is tagged `?v=20261222-world-overhaul`.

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
