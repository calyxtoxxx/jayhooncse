# ATLAS Phase 4 — horizon, Rock Candy ridge, avenue trees and the Ice marsh/pool

Phase 4 is a focused follow-up after the Phase 3 review. It fixes four things
the user identified as still weak or unchanged in the live world:

1. **“Floating mountains / clouds”** — the old distant skyline was still 50
   `ConeGeometry` peaks with separate small cone snow caps, placed at radius
   1380–2050 m while the terrain plane ended at ±1200 m. They literally had
   nothing under their outer bases and read as floating pyramids or clouds.
2. **“Mini mountains”** — the 12 Rock Candy ridge formations behind Candy were
   still two stacked `cragGeometry` cones per site with flat candy colours.
3. **“Candy trees”** — the 11 placed avenue trees outside the Candy gate were
   still a cylinder pole + two flat cylinder discs + a sphere. (The Phase 3
   cotton/hamlet replacements were already authored, but this avenue was not.)
4. **“You have not improved the pool/swamp in the Ice Kingdom at all”** — the
   lake surface itself was still two giant flat blue cylinders. The jetty and
   floes had been replaced in Phase 3, but the body of water had not.

All four actual generators were changed. No showcase buildings were added.

## 1. What was replaced, and with what

| Defect | Old generator / code | Authored replacement now in world | In-world result |
|---|---|---|---|
| Distant floating mountains / clouds | `buildHorizon()` in `app.js`: 50 `ConeGeometry(22,7)` peaks at r1380–2050 + separate 34%-height snow cone caps; terrain `PlaneGeometry(2400)` ended at ±1200 | **Phase4_HorizonRangeA/B/C** — three closed, grounded, multi-peak massifs (41,038 / 43,238 / 39,422 tris; 286 / 232 / 262 m summits; native footprints 938×502, 1247×519, 858×526 m): ridged-noise granite massifs with arêtes, gullies, buttresses, stepped strata, scree aprons, integrated snowfields/couloirs on the same connected mesh, organic irregular lobe boundary and a buried closed apron (rim at −30 m, no vertical skirt walls, no floating snow caps) | **32 range instances** (18 near ring at r≈1320 m + 14 larger far ring at r≈1545 m) rendered as six instanced draw groups; old `buildLegacyHorizon()` is not called when all three authored modules exist. Terrain expanded to `PlaneGeometry(4800, 500)` (±2400 m) so every module and its outer apron stands on real ground, not beyond a map edge |
| Rock Candy ridge “mini mountains” | `buildCandy()` `rockAngles` loop: a `cragGeometry` cone + a second cream cone at 12 sites, radius 305–395 m from Candy | **Phase4_CandyRockCandyA/B/C**: A = Rose Quartz Sugar Massif (44.8 m above ground, 18,330 tris; interlocking rose/white quartz summits, frosted strata, blush veins, crystal shards, talus); B = Mint Geode Crags (53.0 m, 19,068 tris; banded mint spires with a real hollow geode cleft and 38 lining crystals); C = Berry Sherbet Spires (59.3 m, 17,404 tris; six unequal leaning fluted prismatic spires, broken/truncated tips and fondant ledges). Buried talus aprons to −8.6/−8.2 m | **12/12 sites** use authored A/B/C; old two-cone path not used. Colliders stay solid at each site and their support/collider vertical extents were refitted to the seated root height |
| Primitive lollipop avenue trees | `buildCandy()` lollipop loop: `G.cyl` pole + horizontal `G.cyl` disc + sphere boss | **Phase4_CandyLollipopTreeA/B/C** — Peppermint Pinwheel Tree (35,990 tris, 14.59 m, 8 big hand-pulled spiral discs + dangles, piped gnarled trunk with 8 roots); Caramel Toffee Triple (35,988 tris, 13.59 m, three leaning twisted toffee trunks, braided piping, different crown clusters, wrapped-candy drops); Sugar-Rose Lollipop Bower (36,992 tris, 16.29 m, teal piped trunk, arching scaffold limbs, rose-window arrangement of swirled lollipops, blossoms/ribbon fans) | **11/11 placed avenue trees** are Phase4 authored designs (A/B/C cycling); trunk colliders resized; old primitive branch not reached |
| Ice Kingdom pool / swamp | `buildIce()` `lakeGroup`: `G.cyl` deep disc (r66/54) + `G.cyl` flat ice disc (r60/48), the entire visible “pool” | **Phase4_IcePoolIceSheet** (63,921 tris, 124×100 m) — one continuous closed frozen-marsh solid with irregular six-cove/five-spit shoreline, 27,600-tri sculpted top, 12-band layered turquoise/white shelf strata and closed underside (down to −1.825 m), 10 snow drifts, 7 pressure ridges of 307 rafted slabs, 35 frost-crack networks, 357 trapped-bubble discs, 21 refrozen pancake discs and **13 dark-teal polynyas** (5 larger leads near coves + 8 central melt spots) with brash/slush collars and water beds. Plus **Phase4_IcePoolShoreA/B** (12,054/12,068 tris bank clusters: snow-capped dark glacial boulders, pool-facing layered ice ledges, embedded logs, frosted tussocks), **Phase4_IceMarshReedA/B** (8,891/7,120 tris frozen sedge/cattail tussocks with iced bases, rime caps, icicles), **Phase4_IceDeadTree** (21,047 tris, 9.5 m rime-sheathed swamp snag with root knees, forked bare limbs and icicles) | The two flat cylinders are **removed from the authored path**. Ice sheet placed at local (155,−92), native top datum z=0 at world `baseY + 0.14`; a carved terrain basin (normalised rx64 × rz51, depth 1.50 m, smooth falloff) sits under it; dark water fill / waterbed handled as below. **24 authored shore clusters** (facing inward), **45 authored reed clumps** (inner ice-margin and outer bank) and **3 authored dead-tree snags** = **72 dressing objects** around the irregular rim. Old jetty, walkable ellipse, canoe and 18 floes remain |

## 2. Phase 4 asset inventory (final optimized GLBs)

Every asset has an editable `.blend`, `_stats.json`, generator script and review
render under `phase4/{sources,scripts,renders}`.

| Asset | Triangles | Final GLB MB | Materials |
|---|---:|---:|---:|
| Phase4_CandyLollipopTreeA | 35,990 | 1.43 | 9 |
| Phase4_CandyLollipopTreeB | 35,988 | 1.51 | 12 |
| Phase4_CandyLollipopTreeC | 36,992 | 1.58 | 8 |
| Phase4_CandyRockCandyA | 18,330 | 1.70 | 10 |
| Phase4_CandyRockCandyB | 19,068 | 1.71 | 10 |
| Phase4_CandyRockCandyC | 17,404 | 1.64 | 10 |
| Phase4_HorizonRangeA | 41,038 | 1.75 | 2 |
| Phase4_HorizonRangeB | 43,238 | 1.83 | 2 |
| Phase4_HorizonRangeC | 39,422 | 1.66 | 2 |
| Phase4_IceDeadTree | 21,047 | 0.62 | 3 |
| Phase4_IceMarshReedA | 8,891 | 0.30 | 5 |
| Phase4_IceMarshReedB | 7,120 | 0.26 | 5 |
| Phase4_IcePoolIceSheet | 63,921 | 3.64 | 9 |
| Phase4_IcePoolShoreA | 12,054 | 0.54 | 5 |
| Phase4_IcePoolShoreB | 12,068 | 0.54 | 5 |
| **Total — 15 GLBs** | **412,571** | **20.72** | — |

Phase 4 total authored geometry: **412,571 triangles / 20.72 MB** final.
Texture-budget pass: `phase4/optimize_glb.py --phase4` reduced the batch
**30.71 MB → 20.72 MB (−9.99 MB, −32.5%)**. Report:
[`optimization_report.json`](optimization_report.json).

## 3. Anatomy of the Ice pool repair (why it is not just more props)

1. **The flat lake cylinders are gone.** `buildIce()` now selects the authored
   sheet at the same centre, with the top at the same walk datum. The lake
   record is still `ice-lake` / `walkable-surface` with the same ellipse
   `rx=60, rz=48, localY=0.14`; the canoe, jetty walk rectangle and floes were
   kept.
2. **Terrain basin:** `terrainHeight()` now depresses the shelf beneath the
   pool (`h -= 1.50 * smooth(1 - d)` inside the normalised ellipse). Without
   this the original flat snow terrain poked through the polynyas as brown
   triangles. The basin also gives the thick shelf edges and water depth
   somewhere real to sit.
3. **Web material grading (runtime, on the cloned GLB materials only):** the
   exporter's polynya water/bed rendered brown/taupe under this scene's warm
   sun, bloom and colour pipeline (the Blender preview was blue). On the cloned
   pool only:
   - `P4_Ice_WaterBed` is graded to a deep navy-teal (`0x0b3247`, vertex colours
     off, roughness 0.36).
   - `P4_Ice_Water` is replaced by an unlit, fogged **deep-teal**
     `MeshBasicMaterial` (`0x0a2c3e`). This keeps every open lead cold blue in
     every view instead of turning tan/olive at grazing angles; the glossy
     clearcoat sheet/slush layer still supplies the ice highlights.
   The GLB and editable `.blend` are untouched; the override lives next to the
   `phase2TemplateClone` call and is commented.
4. **Bank dressing:** 24 shore clusters are rotated so the authored pool-facing
   ledges (asset local −Z) face inward; 45 reed clumps alternate between the
   inner ice margin (seated at local y≈0.115) and the outer snow bank; three
   dead trees stand at the rim. They are scene dressing grouped under
   `phase4_ice_pool_marsh_dressing`, not solid collision bodies, so the
   original walk support and jetty route are unchanged. Their counts are
   checked in the Phase 4 audit.
5. **Trail lanterns on the new basin:** the existing `ice-lantern` records near
   the pool edge used to assume a flat `baseY`. They are now seated on
   `terrainHeight(wx,wz)` with collider/support/QA updated; this fixed the one
   lantern that would otherwise hover above the carved basin.

### A note on the swamp/pool semantics

This is one connected frozen marsh/pool in the Ice Kingdom, replacing the old
flat lake body. It now has a scalloped shore, coves and spits, snowbanks and
boulders, rime-burnt reeds and cattails, a storm-broken snag, thick stratified
ice shelves, snow drift, pressure ridges, frost cracks, refrozen pancakes,
brash ice and dark open-water leads. It is still an Ice environment (not a
tropical swamp): the wet areas are cold melt polynyas/brash leads, with golden
frozen sedge for the bog/wetland cue.

## 4. Evidence

### Same-camera before / after (original 21 views)
Before plates are the pre-Phase-4 original camera frames in
`web/qa/reports/current/phase4-before/`; after plates are the same camera
definitions recaptured after this pass in `shots/`. No camera, target, FOV,
lighting or exposure was changed for the original 21.

- [World/horizon before-after](phase4-01-world-before-after.jpg)
- [Grass Lands before-after](phase4-02-grass-before-after.jpg) (Grass geometry is unchanged in Phase 4; cameras confirm the expanded terrain/horizon does not disturb it)
- [Candy before-after](phase4-03-candy-before-after.jpg)
- [Ice before-after](phase4-04-ice-before-after.jpg)
- individual pairs: `web/qa/reports/current/phase4-evidence/pairs/`

### Live-world geometry close-ups (16 plates)
`web/qa/reports/current/phase4-evidence/` + index
`web/qa/reports/current/phase4-repairs-contact.jpg`:

- `h01-horizon-ranges-midview`, `h02-horizon-ranges-ice-side` — grounded snow-capped ranges on the extended terrain, no boxes or floating caps;
- `r01-candy-rockcandy-ridge-wide`, `r02-rose-quartz-massif`, `r03-mint-geode-crags`, `r04-berry-sherbet-spires` — authored crystal mountains;
- `l01-peppermint-pinwheel-tree`, `l02-caramel-toffee-triple`, `l03-sugar-rose-lollipop-bower`, `l04-candy-avenue-lollipop-grove` — authored avenue trees in place before the gate;
- `p01-ice-marsh-overview`, `p02-ice-polynya-brash-detail`, `p03-ice-shore-boulders`, `p04-ice-dead-tree-snag`, `p05-ice-frozen-reeds`, `p06-ice-shelf-strata-detail` — the rebuilt frozen marsh/pool.

Manifest: `web/qa/reports/current/phase4-evidence.json`. The 1024×768 Cycles
plates in `renders/` are asset-review evidence, not substitutes for the
in-world checks above.

## 5. Final verification (matching build)

- **GLB validation:** **103/103 pass** (3 Phase 1 + 36 Phase 2 + 49 Phase 3 +
  15 Phase 4), all web copies in sync. `atlas/benchmark/validation_report.json`.
- **Manifest:** **149/149 loaded**, missing none, failed none.
- **World audit:** **921 environment records, 0 failure groups**; 733 player
  colliders + 2 rings; no missing/orphan/mismatched colliders; no solid
  overlaps; all grounding checks pass. Scene at 1600×900 (chars=1):
  **22,061,593 triangles / 6,119 meshes**. `world-audit.md`.
- **Traversal audit:** **23/23 passed** (gates, streets, stairs, jetty,
  treehouse route, campfire, orbit return). `traversal-audit.md`.
- **Phase 2 acceptance:** **12/12 passed** — earlier authored districts and both
  bridge keyboard crossings remain intact. `phase2-audit.md`.
- **Phase 3 acceptance:** **14/14 passed**. `phase3-audit.md`.
- **Phase 4 acceptance:** **11/11 passed** — all 15 new assets loaded; 32
  authored horizon range instances (18+14, three modules); 11/11 authored
  avenue trees with all A/B/C designs; 12/12 authored rock-candy formations;
  Ice lake is the authored sheet with 2.18 m vertical span and carved basin
  (centre terrain 19.50 vs shelf 21.00); one unlit graded water material; 72
  marsh dressing objects; no errors. `phase4-audit.md`.
- **Capture:** 53 inspection plates (original 21 + 12 Phase 1 benchmark + 20
  Phase 2) + 16 Phase 4 close-ups. View 01/02 now show a continuous grounded
  mountain skyline; views 10–14 show authored lollipop trees and crystal ridge;
  views 16–19 show the authored ranges behind Ice and the rebuilt pool.

### Defects found and corrected during this follow-up

- First horizon export had rectangular grid bases with vertical skirt walls
  that read as cardboard plinths/mesas in the live overview. The team rebuilt
  the boundary as an organic multi-harmonic lobe curve with an all-below-ground
  apron and no vertical skirt quads; re-tested in world.
- First authored ice sheet showed brown/taupe patches in its polynyas (warm
  lighting/clearcoat on water and the underlying waterbed). Fixed by the
  carved basin plus runtime grading of cloned water/waterbed materials
  described above; final view has cold dark-teal leads only.
- Old trail lanterns floated over the new basin; re-seated to actual terrain.
- Authored ridge collider/support data initially kept the old below-ground
  `baseBottom` datum, which the world audit flagged as 12 height mismatches;
  support refitted to the seated ground root and re-audited clean (0 failures).

## 6. Performance

- Phase 4 adds 412,571 authored triangles across 15 GLBs (20.72 MB after
  optimisation). In the live overview the authored ranges are 32 instances in
  six instanced material groups. Measured scene increased from the Phase 3
  final **19.07 M triangles / 5,402 draw units** to the Phase 4 audit
  **22.04 M triangles / 6,042 draw units / 6,042 meshes**
  (chars=0 overview); with actors the world audit reports
  **22,061,593 triangles / 6,119 meshes**.
- **Headless Edge 1600×900 rAF:** average **16.67 ms (60 fps)**, p50
  16.7 ms, p95 16.8 ms over 120 frames; boot-to-ready ≈ 11,131 ms
  on this host. This is a local host measurement, not a universal guarantee.
- Expense growth is bounded to the visible repair: horizon ranges (~1.32 M
  instanced tris), lollipop trees (~0.40 M), crystal ridge (~0.22 M), ice sheet
  and dressing (~0.14 M), larger terrain grid (+~0.11 M) and the rest. The
  remaining heavy costs are the Phase 3 townhouses/walls/towers/forest; further
  work would need runtime LODs for those, not more primitive fallbacks.

## 7. Honest limitations

- Distant mountain ranges are deliberately low-poly faceted geometry
  (39k–43k tris per range, two material primitives each); snow is integrated by
  vertex colour/material slots, not separate high-detail snow meshes. Their
  faint contour-like shading on high slopes is visible at closer orbit angles.
- Rock Candy ridge is a stylised faceted crystal-mountain kit (pastel banded
  sugar strata, some soft emissive seams); it is not geological survey data or
  smooth sculpted rock. A/B/C repeat around 12 sites with varied rotation and
  scale.
- Lollipop trees are authored but built under a uniform collapse-decimate pass
  to hit ~36k tris each; most materials are flat Principled colours with one
  small base-colour texture per tree (no normal/roughness maps). They are
  visually rich but stylised hard candy, not physically simulated sugar.
- Ice polynyas are opaque dark-teal visual surfaces (one unlit), not refraction
  or fluid simulation. Walk support remains the original flat ice ellipse at
  `localY 0.14`; players can cross the visual pool as before. The water leads
  are non-walkable below datum, but that is a visual statement only. Shore
  clusters, reeds and snags are non-colliding scene dressing.
- The terrain under the lake is lowered by up to 1.5 m. This is hidden beneath
  the authored sheet and improves depth/water correctness, but any future
  object placed inside the pool footprint must use the new terrain height.
- The prompt's “pool/swamp” is treated as the Ice frozen lake/pool environment
  visible in the original views 18–19. The Bevy/Rust `world.rs` yard pond is
  still outside the running Three.js world and unchanged.
- Phase 4 GLBs carry no embedded collision, optional LOD, rig or animation.
  Editable `.blend` sources remain the authority; texture optimisation caps
  runtime maps as documented in the reports.

## 8. Reproduction

```powershell
# From F:\jayhooncse
# rebuild/optimise (editable sources are untouched by optimisation)
& 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' atlas\benchmark\phase4\optimize_glb.py --phase4 --quality 86
# validate all 103 GLBs
& 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' atlas\benchmark\validate_assets.py
# from atlas\web: world + traversal + Phase 2 + Phase 3 + Phase 4 + 53-plate capture
node qa\run-all.mjs
# 16 Phase 4 close-up plates + same-camera evidence composites
node qa\capture-phase4-evidence.mjs
python qa\make-phase4-evidence.py
```

Editable sources: `phase4/sources/`; generators: `phase4/scripts/`; previews:
`phase4/renders/`; compact textures: `atlas/benchmark/textures/phase4_*`.
