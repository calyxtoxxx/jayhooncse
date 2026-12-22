# ATLAS Phase 2 — full world asset production

The three Phase 1 assets were the benchmark; Phase 2 applies that standard across
the Grass Lands, Candy Kingdom and Ice Kingdom. **36 original Phase 2 GLBs**
with editable Blender sources were produced by eight parallel production teams
and integrated into new district compositions. The work is complete locally and
verified in the live Three.js world.

## 1. Required deliverables → produced assets

| # | Requirement | Delivered original assets (each has `.blend` source + `.glb` export) |
|---|---|---|
| G1 | Village inn or bakery with detailed interior/exterior | **Phase2_GrassInn** — “Hearth & Crumb” two-storey jettied inn and bakery with open shop window into a modelled oven/shelf/counter interior |
| G2 | Blacksmith, workshop or apothecary with distinctive function | **Phase2_Apothecary** — “The Stillroom” crooked double-jettied herbalist shop with leaded bay, alembic/shelves, and attached open-front forge with hearth, hood, anvil, bellows and quench trough |
| G3 | Detailed arched timber-and-stone bridge | **Phase2_GrassBridge** — 16.8 m timber-and-stone arch bridge: individually modelled planks, fieldstone arches/abutments, railings, ironwork, lanterns, ivy, approach aprons |
| G4 | Original tree collection | **Phase2_GrassTreeOak**, **Phase2_GrassTreeBirch**, **Phase2_GrassTreePine**, **Phase2_GrassTreeWillow** — four distinct organically grown trees with root flares, branch structures and dense individual-blade foliage |
| C1 | Elaborate candy public landmark | **Phase2_CandyFountain** — four-tier sugar-marble fountain: 22 spiral candy columns, scalloped basins, jelly pools, floating bonbons, 11 lanterns, piped core, cherry/crystal crown, plaque |
| C2 | Distinctive candy town hall/clock tower | **Phase2_CandyClocktower** — 23.7 m civic hall with fluted columns, recessed doors, balconies, inlaid clock dial, exposed gears/pendulum, belfry and piped dome |
| C3 | Candy-themed carriage / delivery vehicle | **Phase2_CandyCarriage** — coachbuilt delivery carriage with four spoked candy-striped wheels, leaf springs, cabin, curtains, driver bench, lanterns, rear cake rack and “SUGARPLUM” plaque |
| C4 | Candy street furniture collection | **Phase2_CandyLamp**, **Phase2_CandySignpost**, **Phase2_CandyBench**, **Phase2_CandyDisplayCart**, **Phase2_CandyPlanter**, **Phase2_CandyBollard** — six individually authored fixture types |
| I1 | Frozen palace or castle beyond the gatehouse | **Phase2_IcePalace** — Rimecourt Palace: 35.9 m palace with carved portal, pillared hall, belfry tower, asymmetric crystal-crowned tower, balconies, rune friezes, banners and icicle/snow work |
| I2 | Detailed ice bridge or elevated architectural passage | **Phase2_IceBridge** — Palace Way skybridge: 16 m crystal-flagstone deck, 5.22 m crown, pointed open arch, rune keystones, balustrades, cutwater footings, lanterns and snow; fully walkable |
| I3 | Original crystalline formation collection | **Phase2_IceCrystalSpireA**, **Phase2_IceCrystalSpireB**, **Phase2_IceCrystalArch**, **Phase2_IceCrystalCluster**, **Phase2_IceGeode** — five distinct geological forms |
| I4 | Frozen statues, monuments, lanterns | **Phase2_IceStatueSentinel**, **Phase2_IceStatueOwl**, **Phase2_IceMonumentObelisk**, **Phase2_IceLantern** — carved guardian, frost owl, runed stele, detailed ice lantern |

**Additional assets produced to replace primitive surroundings:** four Grass
cottage variants (**Phase2_GrassCottageA–D**), four Candy townhouse variants
(**Phase2_CandyTownhouseA–D**), and the companion **Phase2_IcePavilion**.

## 2. Complete asset inventory

All GLB counts are from the final optimized exports (`validation_report.json`).
Every asset has its editable `.blend` and `_stats.json` in [`sources/`](sources/),
and its build script(s) in [`scripts/`](scripts/). Preview plates are in
[`renders/`](renders/).

| GLB | Triangles | GLB MB | Materials | Images |
|---|---:|---:|---:|---:|
| Phase2_GrassInn | 129,042 | 7.59 | 24 | 12 |
| Phase2_Apothecary | 128,436 | 7.56 | 26 | 10 |
| Phase2_GrassBridge | 74,708 | 4.82 | 11 | 9 |
| Phase2_GrassTreeOak | 34,702 | 2.00 | 4 | 6 |
| Phase2_GrassTreeBirch | 28,152 | 1.57 | 4 | 6 |
| Phase2_GrassTreePine | 34,348 | 2.27 | 3 | 6 |
| Phase2_GrassTreeWillow | 28,268 | 1.55 | 4 | 6 |
| Phase2_GrassCottageA | 50,348 | 3.73 | 17 | 18 |
| Phase2_GrassCottageB | 51,716 | 3.57 | 16 | 15 |
| Phase2_GrassCottageC | 54,794 | 3.96 | 15 | 12 |
| Phase2_GrassCottageD | 49,348 | 3.57 | 16 | 18 |
| Phase2_CandyFountain | 150,888 | 7.65 | 26 | 24 |
| Phase2_CandyClocktower | 219,638 | 12.67 | 35 | 24 |
| Phase2_CandyCarriage | 115,500 | 5.52 | 29 | 30 |
| Phase2_CandyLamp | 16,984 | 0.71 | 14 | 3 |
| Phase2_CandySignpost | 17,440 | 0.91 | 16 | 9 |
| Phase2_CandyBench | 17,610 | 0.77 | 11 | 6 |
| Phase2_CandyDisplayCart | 17,916 | 0.97 | 23 | 9 |
| Phase2_CandyPlanter | 17,610 | 0.86 | 17 | 12 |
| Phase2_CandyBollard | 7,732 | 0.29 | 9 | 0 |
| Phase2_CandyTownhouseA | 60,684 | 3.29 | 16 | 12 |
| Phase2_CandyTownhouseB | 68,099 | 3.22 | 12 | 12 |
| Phase2_CandyTownhouseC | 67,178 | 3.51 | 17 | 12 |
| Phase2_CandyTownhouseD | 68,843 | 3.86 | 18 | 12 |
| Phase2_IcePalace | 201,808 | 15.46 | 16 | 15 |
| Phase2_IceBridge | 86,454 | 6.71 | 11 | 12 |
| Phase2_IcePavilion | 35,640 | 2.67 | 10 | 15 |
| Phase2_IceCrystalSpireA | 7,812 | 1.04 | 7 | 15 |
| Phase2_IceCrystalSpireB | 5,519 | 0.91 | 6 | 15 |
| Phase2_IceCrystalArch | 9,438 | 1.21 | 6 | 15 |
| Phase2_IceCrystalCluster | 7,568 | 0.98 | 6 | 15 |
| Phase2_IceGeode | 12,400 | 1.35 | 6 | 15 |
| Phase2_IceStatueSentinel | 11,068 | 1.40 | 11 | 18 |
| Phase2_IceStatueOwl | 13,936 | 1.61 | 9 | 18 |
| Phase2_IceMonumentObelisk | 10,670 | 1.39 | 9 | 18 |
| Phase2_IceLantern | 11,776 | 1.30 | 10 | 18 |
| **Total — 36 GLBs** | **1,924,073** | **122.46** | — | — |

## 3. Production pipeline

* **Blender 5.3.1** headless Python/bmesh is the modelling and export hub. Each
  team used the proven `atlas/benchmark/atlas_bench.py` authoring helpers,
  custom geometry/lathe/sweep/crystal/extrusion functions where needed, UVs,
  Principled PBR materials, pre-export `.blend` saving, material-grouped GLB
  export, and Cycles review plates.
* **Host Python 3.12.14 + Pillow + NumPy** generated new 512–1024 px tileable
  PBR sets (bark/leaf, thistle/wood, candy fabric/cane, ice relic stone/glacier,
  sugar marble, etc.). Existing `atlas/benchmark/textures/{cottage,candy,ice}`
  sets were reused where sensible; no textures were sent to external services.
* **Phase 2 sugar correction:** the frosting PBR sets were regenerated with
  pattern-free pastel albedo mottling and a gentler normal (the geometry now
  does the piping/rib/swirl work). Sugarplum Confectionery was rebuilt from its
  existing source script; its GLB is now ~35 MB (was ~84 MB combined for the
  three Phase 1 GLBs, which were deliberately left otherwise untouched).
* **Texture-budget optimizer:** [`optimize_glb.py`](optimize_glb.py) resizes
  embedded maps to a 512 px detail / 768 px hero cap, converts opaque maps to
  JPEG at quality 86, compacts all bufferViews and rewrites GLB chunks. The
  measured Phase 2 batch went from **197.6 MB → 122.5 MB (−38.0%)** while preserving
  geometry, UVs, normals, materials and node hierarchy. Original full-res PNG
  textures and editable `.blend` sources remain intact. Results:
  [`optimization_report.json`](optimization_report.json).
* **Runtime reuse:** repeated trees, townhouses, cottages, carriage/furniture
  and Ice relics clone a prepared template so geometry + material GPU objects
  are shared across instances (`phase2TemplateClone`). GLBs are merged by
  material to keep draw groups bounded. Hearthglow/Sugarplum/Frostgate were not
  rebuilt as part of Phase 2 except for the explicitly requested Sugarplum
  frosting correction.

## 4. World integration and new compositions

### Grass Lands — village green, inn quarter and brook
* **Hearth & Crumb** inn/bakery at hill `(23, -14)` faces the well green; **The
  Stillroom** apothecary/forge at `(37, -14)` flanks it. Both use measured OBB
  footprints, terrain-seated foundations and player colliders.
* **Arched bridge** is auto-sited at `(42, -44)` on the flattest clear
  low-relief crossing near the well. Its authored deck profile
  `z = 1.16 − 0.70·(x/6.5)²` with 1.65 m approach aprons is used directly by
  walk support and side-rail colliders. A real terrain-conforming brook ribbon,
  cobbled banks, boulders and four cobbled village links were added beneath/around it.
* **34 authored trees** (oak/birch/pine/willow) are scattered around the green
  and outer meadow with trunk colliders, root mound contact and shared assets.
* **All eight remaining hamlet cottages** were replaced by the four Phase 2
  cottage variants (A–D), selected per site only when the variant's -4.35 m
  stone skirt reaches below the dense terrain minimum and its footprint clears
  existing records. No primitive hamlet cottage remains.

### Candy Kingdom — fountain plaza and commercial street
* The former three-cylinder fountain at local `(-46, 34)` was replaced by
  **Phase2_CandyFountain** with a 24-sector pastel inlaid paving ring (merged by
  colour into four draw calls), rim bands and a fitted collider.
* The north-plaza house at `(-18.09, 42.37)` became the **Candy Clocktower /
  Town Hall**, rotated toward the fountain plaza, retaining a fitted circular
  collider.
* **18 of the generic town houses** were progressively replaced by the four
  authored townhouse variants (Bonbon Books & Sweets, Macaron Tea Room,
  Licorice Apothecary/Candy Lab, Gingerbread Workshop) using exact measured
  footprints; the authored **Sugarplum Confectionery** remains at its reserved
  site facing the main street.
* **Two authored delivery carriages**, a **display cart**, **8 lamps**,
  **5 benches**, a **signpost**, **5 bollards** (21 furniture placements total)
  and the plaza ring create a working public realm and market street. These are
  registered before market stalls so the existing deterministic stalls, food
  surface seating, carts, barrels, lanterns and benches find clear positions.

### Ice Kingdom — Palace Way and crystal court
* **Rimecourt Palace** sits on the outer south-east shelf at local `(128, 38)`
  facing Frostgate; its OBB footprint/collider is registered before all Ice
  scatterers. **Palace Way skybridge** spans local `(121, 21)` toward the palace
  with the exact authored deck profile
  `z = 0.42 + 4.80·cos(π|x|/16)^1.55`, 2.36 m clear walking width, 16 ramp
  strips, side-rail colliders and 0.42 m landing steps.
* Frost causeway ribbons join the bridge to the gate forecourt and palace;
  a frozen runnel passes beneath the open arch. **4 authored ice lanterns**
  flank the bridge, **3 monumental statues** (sentinels/owls) flank the palace
  approach, **2 rune obelisks** guard the causeway, and the companion
  **IcePavilion** sits on the palace flank.
* **18 crystal formations** (all five forms) create palace gardens and inner
  courtyard groves, explicitly keeping the causeway corridor open.
* **12 procedural skyline spires** were replaced by authored crystal spire
  variants (height/radius-fitted, colliders trimmed to authored bounds);
  **10 trail lanterns** were replaced by the authored Ice Lantern. The remaining
  one spire / lantern fall back to the previous procedural source only if a
  site cannot fit an authored asset.

## 5. Verification evidence (final run)

- **GLB validation (`atlas/benchmark/validation_report.json`):** **39/39
  assets pass** (3 Phase 1 + 36 Phase 2): headers/chunks, single embedded BIN,
  no external URIs, POSITION/NORMAL/TEXCOORD_0 on every primitive, embedded
  images bounded 128–1024 px, web copies in sync.
- **World audit (`qa/reports/current/world-audit.md`):** **905 environment
  records, 0 failure groups**; **85/85 manifest assets loaded**; page/console
  errors 0; 725 player colliders + 2 rings; 0 collider mismatches; 0 solid/decor
  overlaps; all terrain/foundation/surface grounding checks pass; 2,703 trail
  probes + 153 gate/street probes + all 37 walkable ramp/surface strips pass.
  Scene: 3,980 meshes, 7,355,209 triangles.
- **Traversal audit (`qa/reports/current/traversal-audit.md`):** **23/23
  passed** — jumps, momentum, collisions, both gates, Candy street, frozen
  stair, jetty, full treehouse route, campfire toggle, orbit return, zero errors.
- **Phase 2 acceptance audit (`qa/reports/current/phase2-audit.md`):**
  **12/12 passed** — all required asset groups loaded, village/plaza/palace
  compositions present, all 8 hamlet cottages replaced, 18 townhouse variants,
  2 carriages + 21 furniture placements, Ice palace/bridge/relics present, 26
  bridge ramp strips registered. Real keyboard crossings:
  - Grass bridge: start y 20.21 → peak **21.54** at crown → far side localX
    **14.63 m**, on ground.
  - Ice bridge: start y 21.00 → peak **25.82** at crown → far side localX
    **14.60 m**, on ground.
- **Visual inspection:** **53 live 1600×900 plates** (`qa/reports/current/shots/`),
  of which 20 are Phase 2 plates (`34-…53-phase2-*`). See
  [`phase2-contact-sheet.jpg`](../../web/qa/reports/current/phase2-contact-sheet.jpg)
  and the per-asset Cycles plates in [`renders/`](renders/). Cameras were
  corrected where a foreground roof/stall obscured a landmark; the final
  contact sheet shows the corrected live views.

### Corrections made during visual review
- Frosting albedo waves removed and normal softened; Sugarplum rebuilt.
- Oak canopy rebuilt with denser overlapping leaf pads; all four tree crowns
  filled out after the first sparse renders.
- Ice crystal arch rebuilt with a continuous load-bearing ring after detached
  haunch/snow blobs were found.
- Ice Palace over-bright pastel windows/pale niches reduced; framing fixed.
- Candy townhouse/roof lettering and window-overrun defects fixed by their team.
- Phase 2 integration fixes: bridge deck heights now match authored geometry
  (not a simplified tent), bridge lanterns moved outside the deck footprint, Ice
  causeway obelisks moved off the gate probe corridor, cottages deepened to
  -4.35 m so all eight sites pass foundation QA, and the benchmark Sugarplum
  shop was re-registered in a reserved site so it cannot be displaced by later
  lot changes. All contact sheets were regenerated afterward.

## 6. Honest limitations / what remains below benchmark

* Phase 2 does not rebuild every remaining primitive: the original ICE
  mountain-castle crag/eye, penguins, snow golems, igloo camps, banner flags,
  Ice curtain-wall boxes, Candy castle/6 leaning striped towers, 24 remaining
  generic Candy house records (44 house records total this run), cotton-candy sphere
  trees and the old stone well remain procedural. They are now the next
  candidates for replacement using the same source→export→template pipeline.
* Two ordering systems deliberately preserve existing worlds: Candy now has
  extra validated authored houses/furniture; its `__candySummary.houses` count
  may read above the old 42 because freeing the oversized old fountain footprint
  allowed extra generic lots before the authored Sugarplum was reserved.
* The Ice bridge is steep by design (5.22 m crown over 16 m); players can walk
  it, but it is a ceremonial steep bridge rather than an accessibility ramp.
* No custom LOD GLBs or animations/rigs were authored: trees/crystals use shared
  templates and low-poly budgets, static clock gears and heraldry are geometry,
  not rigs. Streaming is standard GLTFLoader async loading of the manifest;
  no runtime procedural generation is required for the new assets.
* Scene triangles rose substantially (7.36 M total) with 18 authored townhouses,
  34 trees and 140 authored records. Texture budgets and material merging keep
  each new GLB small, but a lower-end GPU would benefit from true LOD variants
  for trees/townhouses in a later pass.
