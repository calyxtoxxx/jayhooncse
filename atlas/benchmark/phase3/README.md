# ATLAS Phase 3 — legacy world repair

Phase 3 is a repair-and-replacement pass, not another showcase collection.
Starting from the reviewed Phase 2 commit `e5d67bb`, every item in the legacy
defect register was located in the actual generator/placement code, rebuilt or
replaced as authored geometry, and tested at its original world location.
**47 authored repair GLBs** (plus two decimated runtime copies of the authored
firs) replace or complete existing elements. No unrelated showcase buildings
were added and the original 21 inspection cameras were left untouched.

* Defect register: [`DEFECT_REGISTER.md`](DEFECT_REGISTER.md)
* Match-camera evidence: `web/qa/reports/current/phase3-repairs-contact.jpg`,
  `phase3-01-world-before-after.jpg`, `phase3-02-grass-before-after.jpg`,
  `phase3-03-candy-before-after.jpg`, `phase3-04-ice-before-after.jpg` and
  `phase3-evidence/pairs/*.jpg` (21 pairs). Close-ups of the actual new geometry
  are in `phase3-evidence/` (30 live-world plates) and `renders/`.

## 1. What was actually replaced

| Defect / requirement | Old construction located | Authored replacement now in the world | Live-world result |
|---|---|---|---|
| Candy castle | `buildCandy()` `castleGroup`: three cylinder tiers, striped shaft, cone roof, orbiting sphere windows | **Phase3_CandyCastle** — Sugarspire, Palace of the Sugar Queen (279,826 tris, 81.28 m): stepped marble terrace with 13-tread stair, bell-cast keep roof with ~1,200 scalloped shingles, galleried central tower, open belfry with bell, rose windows, chapel tower with flying buttresses, gatehouses, candy-cane spires, crest and banners | 1/1 replaced; old primitives no longer built; collider y-range refitted to authored bounds |
| Six leaning candy towers | `CANDY_BENT` loop: `bentTowerGeometry` striped shafts + shorthand belt/window/cone code | **Phase3_CandyTowerA–F**: Wafer Bell Tower, Peppermint Lighthouse, Licorice Spiral Spire, Macaron Pagoda, Candy-Corn Obelisk, Soda-Bottle Gables — six separate `.blend`/script/GLB designs | 6/6 replaced; each has its own silhouette, roof and programme; colliders trimmed to authored bounds |
| Candy curtain wall and gate (visible with the towers in views 10–13) | 72 plain boxes + sphere bosses + cylinder/cone towers; gate of stacked striped cylinders + sphere guardians | **Phase3_CandyWallSegment**, **Phase3_CandyWallTower**, **Phase3_CandyGate** — wafer ashlar bays with real arrow-loop gaps, stained-glass lancets, buttresses, crenellations with meringue/cherry finials; twinned gate towers, elliptical voussoir arch, raised portcullis, sugar-plum nutcracker guardians | 50 authored bays + 11 bastions instanced around the preserved ring collider at 9.323 m pitch; 1 gate + 4 preserved colliders; passage remains clear |
| Remaining generic Candy houses | Generic `G.part`-style cylinder/dome/box house branch in `buildCandy()` | **Phase3_CandyHouseE–H** new authored shops: Fizz & Fable Soda Shop, Ribbon & Ruffle Haberdashery, Marzipan Inn & Tea Garden, Jellybean Toy Emporium | 20/20 remaining lots use E–H; the other 22 use Phase2 A–D; **0 generic of 44** house records (hero Sugarplum + clocktower + 42 townhouses) |
| Candy hamlets | `buildCandy()` gumdrop loop: spheres + cone roofs + fake sphere windows | **Phase3_CandyHamletA** (ruffled macaron dome) and **B** (peppermint gable with bay/porch) | 24/24 hamlet houses authored |
| Cotton-candy vegetation | `buildCandy()` cotton loop: cylinder trunk + six fluff spheres | **Phase3_CandyCottonTreeA** Floss Willow, **B** Lollipop Bouquet, **C** Waffle Soft-Serve Tree | 28/28 trees replaced by three organic branched types |
| Ice mountain-castle | `buildIce()` `mountainGroup`: smoothed cone + white cone cap + sphere eyes + black cave cylinder + box door | **Phase3_IceMountain** — 228k-tri 115 m carved multi-peak mountain with a real vaulted portal recess (threshold at Ice local X=12, floor y=40 exactly on the existing stair landing), flanking Warden Spires, rose window, South Hall arcade, lancets, runes, banners, lanterns and crystal outcrops | 1/1 replaced; old face/cone gone; foot collider refitted from r38 to r42/footprint42; stair and threshold collider preserved |
| Ice curtain walls | 60 plain white boxes + cone snow blobs at radius 104 | **Phase3_IceWallSegment** (34,970 tris: coursed frozen blocks, stepped buttresses, real arrow slits, machicolation, seven snowy merlons, crystal finials) and **Phase3_IceWallTower** (64,060 tris: rounded bastion, frozen gate, gallery, turret and crystal spire) | 48 authored bays + 11 authored bastions instanced (no primitive boxes/cones); ring collider unchanged |
| Igloo camps | `buildIce()` igloo loop: white sphere + cylinder tunnel + box lintel | **Phase3_IceIglooA/B/C** — block-built igloo, linked community longhouse with drying rack/fish/antlers and warm entrance, crystal-snow hut with round door and lanterns | 10/10 igloos in five camps authored; worked stone/drift foundations; colliders trimmed |
| Penguins and snow golems | sphere-stack / ellipsoid placeholder models | **Phase3_IcePenguinA–C** (alert, waddle/flipper-up, staff pose with plumage panels, beaks, webbed feet, scarves) and **Phase3_IceGolem / Phase3_IceGolemB** (carved snow-block guardians with ice antler crown, faceted shoulder armour, stone forearms, glow eyes) | 24/24 penguins and 8/8 snow golems authored; no primitive character meshes remain |
| Banners and flags | `placeGLB('flag')` primitive cone flag; plain wall-top bracket decoration | **Phase3_IceFlag** (4.85 m snow-stone pole, crossarm, halyard/rings, folded double-sided snowflake cloth), **Phase3_IceBanner** (wall heraldic cloth with seams/hem), plus **Phase3_GrassBanner** and **Phase3_CandyBanner** | 12/12 flags authored; 8 wall banners added and hung proud of the authored wall face; 2 village festival banners; CandyGate/Castle carry integrated cloth banners (the standalone Candy banner is a produced component, not separately instanced) |
| Ice frozen pool ("pool") | 12 plain box planks on cylinder posts + white ico-sphere blobs | **Phase3_IceJetty** (63.998 m pier: 14 shaped deck-board lanes, joists/stringers/X-bracing, 18 banded log piles, 8 bollards with coiled rope, 2 swan-neck lantern posts, snow) and **Phase3_IceFloeA/B** (fractured layered ice sheets with pressure ridges, cracks, bubbles and drifts) | Jetty at local (124.5,−60) with deck top 0.515 m; existing walkable rectangle `x0…x1 / z −63…−57` intact; 18 authored floes; walk support unchanged |
| Village well | 12 smooth sphere ring stones, cylinder posts/beam, two flat roof boxes, black cone bucket | **Phase3_GrassWell** — 48,250 tris: 60 individually shaped fieldstones in 3 courses, capstones, octagonal oak posts with iron shoes/straps/rivets, windlass/axle/helical rope, coopered iron-bound bucket, 12 ridge caps and modelled slates, gable rafters/bargeboards/finials, water, moss, ivy, flowers, hanging lantern | 1/1 at the existing well site (44.07,−24.08), footprint/collider and retaining support retained, collider height extended to authored top |
| Treehouse surroundings / repetitive forest | `makeFirVariant()` / `plantFirs()` stacked cones for 184 hill + 148 Ice firs | **Phase3_GrassFirA/B** authored firs (28,554 / 34,097 tris: fluted trunks, root buttresses, 10–11 whorled boughs, individually modelled needle sprays, pinecones, lichen/rime/snow accents) | **184/184 hill and 148/148 Ice firs use authored geometry**; full masters within 140 m, decimated copies of the same trees (`Phase3_GrassFirA_LOD` 3,902 tris, `B_LOD` 7,015 tris) outside — zero legacy cone firs remain. Instanced per mesh/material |
| Primitive rocks / fireside ring | `rocksBig`/`mushRed` seating; 12 smooth sphere fire-ring stones in the treehouse builder | **Phase3_GrassRockA/B** chipped boulder outcrops with conforming moss, lichen, ferns and tufts | 12 instanced authored mossy boulders form the fireside ring; bedrock embed increased for legacy `rocksBig`/`mushRed` so dense-footprint contact passes; swamp bank uses authored rocks |
| Pool / swamp (explicit addendum) | Phase 2 brook ended as a bare ribbon; no wet swamp existed in the web world (old Bevy yard pond not ported) | **Phase3_SwampDock** (boardwalk, posts, rope rails, moored double-walled punt, lantern, bucket), **Phase3_SwampReeds** (30 stems/cattails/irises), **Phase3_SwampLilies** (13 notched pads, blooms, buds, frog), **Phase3_SwampLog** (hollow mossy log, fungi, frog), **Phase3_SwampWillow** (gnarled root-kneed weeping tree) | Downstream of the Grass bridge at world ≈(48.4,−59.5): two terrain-conforming mossy water lobes, dock, 20+ reeds clumps, 11 lily groups, up to 9 bank boulders, log and willow; pool exclusion keeps later scatter out |

## 2. Phase 3 asset inventory (final optimized GLBs)

Each of the 47 repair assets has editable `.blend` + `_stats.json` in
[`sources/`](sources/) and reproducible generator(s) in [`scripts/`](scripts/).
The two `_LOD` files are derived runtime copies of the authored firs, not new
assets. Counts below come from the final post-optimization
`atlas/benchmark/validation_report.json`.

| Asset | Triangles | GLB MB | Materials |
|---|---:|---:|---:|
| Phase3_CandyBanner | 13,986 | 0.81 | 13 |
| Phase3_CandyCastle | 279,826 | 14.11 | 22 |
| Phase3_CandyCottonTreeA | 34,188 | 1.38 | 15 |
| Phase3_CandyCottonTreeB | 28,978 | 1.29 | 16 |
| Phase3_CandyCottonTreeC | 34,484 | 1.54 | 15 |
| Phase3_CandyGate | 170,358 | 7.25 | 18 |
| Phase3_CandyHamletA | 29,986 | 1.55 | 14 |
| Phase3_CandyHamletB | 29,986 | 1.66 | 14 |
| Phase3_CandyHouseE | 61,984 | 3.41 | 14 |
| Phase3_CandyHouseF | 61,986 | 3.57 | 13 |
| Phase3_CandyHouseG | 62,983 | 3.56 | 16 |
| Phase3_CandyHouseH | 62,976 | 3.36 | 21 |
| Phase3_CandyTowerA | 93,326 | 5.50 | 13 |
| Phase3_CandyTowerB | 93,016 | 4.46 | 16 |
| Phase3_CandyTowerC | 75,684 | 4.36 | 16 |
| Phase3_CandyTowerD | 93,844 | 4.77 | 12 |
| Phase3_CandyTowerE | 91,762 | 5.47 | 12 |
| Phase3_CandyTowerF | 85,560 | 5.12 | 18 |
| Phase3_CandyWallSegment | 34,920 | 2.07 | 17 |
| Phase3_CandyWallTower | 60,924 | 2.64 | 15 |
| Phase3_GrassBanner | 14,202 | 0.75 | 9 |
| Phase3_GrassFirA | 28,554 | 2.85 | 3 |
| Phase3_GrassFirA_LOD | 3,841 | 0.54 | 3 |
| Phase3_GrassFirB | 34,097 | 2.95 | 4 |
| Phase3_GrassFirB_LOD | 6,939 | 0.67 | 4 |
| Phase3_GrassRockA | 5,768 | 0.35 | 9 |
| Phase3_GrassRockB | 5,232 | 0.34 | 9 |
| Phase3_GrassWell | 48,250 | 3.26 | 24 |
| Phase3_IceBanner | 9,976 | 0.68 | 14 |
| Phase3_IceFlag | 9,024 | 0.68 | 17 |
| Phase3_IceFloeA | 5,226 | 0.35 | 2 |
| Phase3_IceFloeB | 6,951 | 0.49 | 2 |
| Phase3_IceGolem | 11,864 | 1.04 | 15 |
| Phase3_IceGolemB | 11,352 | 0.82 | 18 |
| Phase3_IceIglooA | 15,040 | 2.04 | 15 |
| Phase3_IceIglooB | 26,962 | 2.42 | 31 |
| Phase3_IceIglooC | 17,054 | 1.95 | 14 |
| Phase3_IceJetty | 96,102 | 6.14 | 6 |
| Phase3_IceMountain | 228,012 | 17.62 | 18 |
| Phase3_IcePenguinA | 7,840 | 0.38 | 20 |
| Phase3_IcePenguinB | 7,064 | 0.34 | 17 |
| Phase3_IcePenguinC | 7,824 | 0.41 | 28 |
| Phase3_IceWallSegment | 34,970 | 3.55 | 13 |
| Phase3_IceWallTower | 64,060 | 5.56 | 16 |
| Phase3_SwampDock | 32,136 | 2.24 | 11 |
| Phase3_SwampLilies | 8,358 | 0.53 | 18 |
| Phase3_SwampLog | 13,780 | 0.80 | 17 |
| Phase3_SwampReeds | 3,714 | 0.28 | 12 |
| Phase3_SwampWillow | 34,058 | 2.47 | 3 |
| **Total — 49 GLBs** | **2,299,007** | **140.40** | — |

## 3. Production pipeline and decisions

- **Blender 5.3.1** headless (`blender.exe -b -P …`) remains the authoring hub;
  all geometry is authored, textured with Principled PBR/material colours, saved
  as `.blend`, exported as GLB, and checked in Cycles hero/detail plates before
  integration. **Host Python 3.12 + Pillow + NumPy** generated compact textures
  and ran structural validation; **Node 24 + headless Edge CDP + Three.js**
  captured and measured the live world. No new engine, service or CDN was added.
- Eight specialised repair teams worked in parallel on Candy landmarks, Candy
  town/houses/vegetation, Ice mountain/walls, Ice settlements/creatures/flags,
  Grass well/swamp/landscape, forest/Ice pool, and Candy wall/gate. Their work
  was inspected in previews and then in the live browser; the integration was
  done only in `atlas/web/app.js` and the staged GLBs.
- **Same-asset edits over side additions:** the old well, mountain, wall, gate,
  tower, house, cotton tree, igloo, penguin, golem, flag, jetty and fire-ring
  code paths either select the new GLB at the same coordinates or were removed
  from the authored path. Legacy branches remain only as invisible fallbacks if
  an asset fails to load; the 134/134 manifest load check confirms none is used.
- **Wall and fir efficiency:** authored wall bays/bastions are rendered as
  `InstancedMesh` groups (one draw per source mesh/material across all repeated
  bays). Authored firs are instanced per mesh/material and use two LOD tiers.
- **Texture budget optimizer:** [`optimize_glb.py`](optimize_glb.py) is the
  Phase 2 optimizer adapted to `Phase3_*.glb`. It caps maps at 512 px detail /
  768 px hero, recompresses to JPEG (quality 86), and rewrites compact GLB
  buffers without touching geometry, UVs, normals, materials or nodes.
  Final measured pass (49 files including LODs): **189.4 MB → 140.4 MB
  (−49.0 MB, −25.9%)**. Editable sources and original full-resolution texture
  sets remain the authority. Report: [`optimization_report.json`](optimization_report.json).
- **Fir LODs:** [`scripts/make_fir_lods.py`](scripts/make_fir_lods.py) imports
  the authored master fir GLBs in Blender, applies a Collapse Decimate to
  13%/12% and exports `Phase3_GrassFirA_LOD` / `B_LOD` (0.54 / 0.67 MB). The
  runtime keeps full masters inside 140 m of the playable centre and uses LODs
  beyond it. All 332 instanced firs use authored branch geometry; the legacy
  cone generator is not reached.

## 4. In-place integration and functional preservation

- **Manifest:** 134 entries (3 Phase 1 + 36 Phase 2 + 49 Phase 3 including
  LODs); 134/134 loaded with zero missing/failed assets.
- **Candy:** castle, towers and gate replaced at their previous local
  coordinates; wall ring collider and gate passage colliders unchanged (tower
  and guardian collider centers/top extents verified). All 44 house records are
  authored townhouses (hero Sugarplum + clocktower + 22 Phase2 A–D + 20
  Phase3 E–H). 24 hamlet houses authored. 28 cotton trees authored. Banners on
  the authored wall are at r=109.05, outside the module's outer face (≈108.1),
  so cloth is visible rather than buried inside the wall thickness.
- **Ice:** mountain portal was built to the existing stair landing: authored
  portal axis +X, threshold at local (−14+26, −6) = (12, −6), floor y=40. The
  old threshold/stair/landing colliders and walkable ramp strips were left in
  place; foot collider widened to r=42. Curtain walls use the exact ring radius
  104 and pitch; hanging lanterns/banners were moved to r=109.25/109.05 so they
  sit proud of the authored outer face. Igloo/penguin/golem colliders/records
  retain their former kinds and footprints, with Y extents trimmed to authored
  bounds. Ice jetty keeps the original walkable rect and deck support 0.515;
  the frozen pool's ice sheet, lake walk support and canoe are unchanged.
- **Grass:** well uses the old deterministic site, support and footprint; the
  collider extends to the authored roof bounds. Authored trees (34 Phase 2)
  are still scattered, now with an exclusion around the pool and a 7.5 m
  foreground exclusion around the original fireside camera so the new scatter
  cannot drop a trunk in front of that original view. Firs use the new two-tier
  authored system. Swamp dock is a static-solid boardwalk record; reeds, lilies,
  bank rocks, log and willow are placed as scene dressing/pinned records; a
  circle exclusion (r 10.2) protects the wet hollow from later scatter.
- **Preserved QA surface:** no change was made to the traversal test inputs,
  original 21 camera coordinates/targets/FOV, or the existing Phase 1/2 benchmark
  assets beyond the already-reviewed Phase 2 state.

## 5. Evidence

### Same-camera before / after (21 original views, untouched cameras)
Before plates are the original 21 positions captured from commit `e5d67bb` and
stored in `web/qa/reports/current/phase3-before/`. After plates are the same 21
definitions in `qa/capture-inspection.mjs` recaptured after repair in
`web/qa/reports/current/shots/`. Each pair below uses the identical position,
target and FOV; no light, crop or exposure adjustment was made.

- `web/qa/reports/current/phase3-01-world-before-after.jpg` (2 pairs)
- `web/qa/reports/current/phase3-02-grass-before-after.jpg` (9 pairs)
- `web/qa/reports/current/phase3-03-candy-before-after.jpg` (5 pairs)
- `web/qa/reports/current/phase3-04-ice-before-after.jpg` (5 pairs)
- individual pairs: `web/qa/reports/current/phase3-evidence/pairs/<name>-before-after.jpg`

### Live-world geometry close-ups (30 plates)
`web/qa/reports/current/phase3-evidence/` contains the 30 extra close-ups
(index: `phase3-repairs-contact.jpg`, manifest `phase3-evidence.json`):
Sugarspire entrance/upper galleries; three different authored tower designs;
gate front/guardians; wall bay; Marzipan Inn; Toy Emporium; hamlet cottage;
Lollipop Bouquet and Waffle Soft-Serve trees; Ice mountain portal/South Hall;
curtain wall bay and bastion; community igloo, classic igloo; penguins; snow
golems; Ice district flag; heraldic wall banner; jetty; pool floes; shaded
well side; swamp pool, dock/punt, lilies/reeds/log/willow; authored fir and
treehouse surroundings. The 1024×768 Cycles plates in [`renders/`](renders/)
are the intermediate asset-review evidence, not substitutes for world checks.

## 6. Final verification (matching build)

- **GLB validation:** **88/88 pass** (3 Phase 1 + 36 Phase 2 + 49 Phase 3):
  valid containers/chunks, single embedded BIN, no external URIs, all
  primitives have POSITION/NORMAL/TEXCOORD_0, bounds/images present, and every
  web copy in sync. Report: `atlas/benchmark/validation_report.json`.
- **World audit:** **921 environment records, 0 failure groups**; manifest
  **134/134** loaded; page/console errors 0; **733 player colliders + 2 rings**;
  scene **19,159,647 triangles / 5,479 meshes** at 1600×900 (chars=1);
  all grounding, collider, overlap, attachment and navigation checks pass.
  Report: `web/qa/reports/current/world-audit.md`.
- **Traversal audit:** **23/23 passed** — jump, momentum, collision, both
  gates, Candy street, frozen stair, jetty, full treehouse route, campfire
  interaction, orbit return and runtime errors. `traversal-audit.md`.
- **Phase 2 acceptance:** **12/12 passed** — prior authored assets still load,
  villages/plazas/palaces present, both bridge keyboard crossings still work
  (Grass crown 21.54 m; Ice crown 25.82 m). `phase2-audit.md`.
- **Phase 3 acceptance:** **14/14 passed** — every required repair asset loaded;
  castle/six towers/walls/gate authored; zero generic Candy houses; 24/24
  hamlets, 28/28 cotton trees, 10/10 igloos, 24/24 penguins, 8/8 golems,
  12/12 flags, 8 wall banners, 184/184 hill + 148/148 Ice firs authored; well
  and swamp kit present; no page/console errors. `phase3-audit.md`.
- **Visual capture:** **53 live 1600×900 inspection plates** (`inspection-shots.json`)
  plus **30** close-up geometry plates; all inspected at district/contact level
  and the repaired locations reviewed individually. The only original view
  requiring a camera-foreground fix was view 06: a Phase 2 tree landed 2.7 m
  from the fixed camera after scatter-stream changes; it was excluded so the
  original camera now sees the improved scene without a trunk in the lens.

## 7. Measured performance and management

- The first integrated repair build (before fir LODs) measured **26.93 M
  scene triangles** in the Phase 3 audit. Switching the outer forest to
  decimated copies of the authored firs cut that to **19.14 M M**, while
  keeping every conifer authored (no primitive cones returned). Wall bays and
  all firs are instanced per material, and the Phase 3 audit counts **5,402
  draw units / 5,402 meshes** in the default overview.
- **Headless Edge 1600×900 real `requestAnimationFrame` pacing:** average
  **16.67 ms (60 fps)**, p50 16.7 ms, p95 16.8 ms over 120
  frames; boot-to-ready ≈ 9,017 ms on this host (cold Node+Edge launch plus
  asset load/world build). This is a local measurement, not a guarantee for
  lower-end GPUs. The 19 M-triangle scene remains substantially heavier than
  the 7.36 M Phase 2 scene because the six towers, castle, wall bays, four new
  shops, 42 townhouses and all authored firs are real geometry; the next
  performance step would be full runtime LODs for walls/townhouses, not more
  primitive silhouette fallbacks.
- **Texture/GLB budgets:** 49 Phase 3 GLBs total **140.4 MB** after optimiser
  (down from 189.4 MB); largest are IceMountain 17.6 MB, CandyCastle 14.1 MB
  and CandyGate 7.25 MB. All assets are under their per-asset caps.

## 8. Honest limitations

- This pass repairs the listed legacy landmarks and surrounding environment;
  it does not claim every remaining legacy prop was rebuilt. Older gnarled
  tree meshes, the standard table/chair/prop GLBs and the distant mountain
  backdrops outside the three districts remain as before. The two authored firs
  and the wall modules are deliberately stylised (individual rhombus needle
  fans / faceted snow-block crenellations) rather than photogrammetry.
- The Candy castle, gate, towers and Ice mountain portal are visual architecture
  with opaque emissive glazing; interiors are not enterable (the Ice portal has
  a modelled ~19.7 m vaulted recess sealed by an inner frozen gate). No rigged
  animations were added to frozen gears/bells or characters. Collision is
  maintained by engine-side circles/boxes/ramps, not embedded collision meshes.
- The Candy wall was refitted to 62 modules at the recommended 9.323 m pitch;
  its rear faces are deliberately lighter than the outward-facing front. Ice
  wall rear faces similarly carry fewer ornaments. The Ice mountain's rear flank
  is a sheer rock face with a watcher's door (one flank hall only).
- The wet **swamp** is new Grass environment replacing the bare brook ending,
  with water rendered as a terrain-conforming translucent sheet rather than a
  solved fluid. The **Ice pool/lake** keeps its original flat frozen sheet and
  walkable support; only the jetty, 18 floes/dressing and surrounding walls
  were replaced. The older Bevy/Rust `world.rs` yard pond is outside the running
  Three.js world and was not rebuilt or visually retested here.
- `Phase3_CandyBanner` is produced and loads as a repair component, but the
  standalone asset is not separately instanced; the gate/castle carry their own
  integrated cloth banners. The original Candy hero shop and Phase 2 assets were
  left at their accepted geometry (only soft-frosting state from Phase 2).
- The optimiser converts embedded maps to capped JPEGs, so full-resolution
  originals remain only in the editable `.blend`/texture sets; a few materials
  are intentionally flat colours (penguin plumage, some small ornaments) for
  size. Frame times are from this host's headless GPU; mobile/low-end hardware
  should expect lower frame rates without further LOD work.

## 9. Reproduction

```powershell
# From F:\jayhooncse
# structural validation of all 88 exported GLBs
& 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' atlas\benchmark\validate_assets.py
# optional texture-budget pass (sources remain untouched)
& 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' atlas\benchmark\phase3\optimize_glb.py --phase3
# from atlas\web: full world + traversal + Phase 2 + Phase 3 + 53-plate capture
node qa\run-all.mjs
# 30 close-up geometry plates + same-camera evidence composites
node qa\capture-phase3-evidence.mjs
python qa\make-phase3-evidence.py
```

Repair generators are in `atlas/benchmark/phase3/scripts/` (Blender `-b -P`);
LODs: `scripts/make_fir_lods.py`; editable sources: `sources/`; previews:
`renders/`; compact textures: `atlas/benchmark/textures/phase3_*`.
