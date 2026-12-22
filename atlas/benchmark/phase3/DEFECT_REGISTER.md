# ATLAS Phase 3 — legacy defect register

Baseline evidence: the original 21 inspection positions captured immediately
before Phase 3, preserved verbatim in
`atlas/web/qa/reports/current/phase3-before/`. The same 21 camera definitions
in `atlas/web/qa/capture-inspection.mjs` are re-used after repair; the
before/after pairs keep identical positions, targets and fields of view.

| View | District / location | Affected legacy element | Visible defect | Repair action |
|---|---|---|---|---|
| 01 World overview | All | Candy skyline, Ice mountain/walls, outer fir forest | Giant striped cylinders dominate Candy; Ice reads as a white cone between white box walls; firs are dark cones | Replace Candy castle/towers/walls, Ice mountain/walls, and fir instances |
| 02 World alt angle | All | Same as 01 from reverse | Same primitive landmarks remain the silhouette | Same in-place replacements |
| 03 Hill hero | Grass / hill | Conifer forest around treehouse, near ground props | Detailed treehouse surrounded by low-poly stacked-cone firs and simple rocks | Replace conifer sources with authored fir GLBs; add authored rocks/swamp plants |
| 04 Treehouse portrait | Grass / hill | Firs behind and around treehouse | Flat cone tiers and brown stub trunks compete with detailed treehouse | Authored conifers around hill; keep treehouse model unchanged |
| 05 Treehouse ground | Grass / hill | Cone firs, primitive ground rocks/ferns | Stacked cones at close range look like placeholders | Authored fir A/B; mossy rock clusters; swamp vegetation at nearby pool |
| 06 Fireside ground | Grass / fire site | 12 sphere firepit ring stones; surrounding firs | Ring reads as smooth brown balls; background firs primitive | Replace ring stones with authored rock forms; replace nearby firs |
| 07 Campfire close | Grass / fire site | Sphere ring stones and cone firs | Same defects closer | Same replacement; keep logs/food/interaction |
| 08 Grass cottage | Grass / hamlet | New benchmark cottage | Benchmark good; remaining old well and conifers visible in wider views | Repair well, firs, landscape props |
| 09 Hamlet wide | Grass / hamlet | Old cake-tier well and cone firs | Well uses brick spheres/boxes; firs low-poly | Authored well GLB in same spot; authored firs |
| 10 Candy gate approach | Candy / local x≈−100 | Gate of stacked striped cylinders + blobs; plain wall boxes; striped leaning towers; cotton spheres | Gate and skyline are primitive assemblies | Authored gate, wall modules/towers, six towers, cotton trees |
| 11 Candy main street | Candy / main street | Remaining generic cylinder/dome/wafer houses, striped skyline | Primitive houses mix with detailed shops; towers still cylinders | Replace all remaining generic houses with authored E–H; new towers |
| 12 Candy market close | Candy / market | Stalls are GLB and stay; striped tower/walls behind | Background towers/walls primitive | Tower/wall/gate replacement |
| 13 Candy town from wall | Candy / north wall | Six leaning striped cylinders dominate; primitive castle behind | No architectural transitions, windows are floating glowing ellipses | Six individually designed tower GLBs; full castle replacement |
| 14 Candy hamlet | Candy / outer hamlets | 24 gumdrop sphere+cone houses, pink/blue sphere-cluster trees | Most toy-like housing and vegetation in the world | Authored hamlet cottages A/B; authored cotton trees A/B/C |
| 15 Ice entrance ground | Ice / east | Smooth white cone "mountain" with glowing eyes, box walls, cone snow spires | Cartoon face mountain; walls read as blank panels; igloos/penguins/golems primitive | Authored carved mountain-castle, wall segments/towers, igloos/creatures/flags |
| 16 Ice gate portrait | Ice / gate | Authored Frostgate foreground; cone mountain and box walls behind | Strong contrast between authored gate and placeholder mountain/wall | Same mountain/wall replacements |
| 17 Ice mountain flank | Ice / mountain | Smooth cone, black oval mouth, box door, cone icicles, white box walls, primitive igloo/golem/penguin/fir | Most important Ice landmark is an unfinished geometric assembly | Authored mountain-castle with portal/stair landing; settlement and creature assets |
| 18 Jetty ground | Ice / lake | Flat blue disc, white icosahedron floes, 12 plain box planks on cylinder posts | Pool/lake and jetty unfinished | Authored Ice jetty and floes in same footprint/support plane |
| 19 Ice lake east | Ice / frozen pool | Flat lake sheet, polygon rim, blobs, primitive jetty/walls | Pool reads as a flat colored disc; white foam-like chunks | Authored jetty/floes/edge rocks; wall replacement; preserve walk support |
| 20 Forest fir close | Grass / hill forest | Instanced fir geometry | Obvious stacked cones with hard seams, flat color | New authored FirA/FirB replace instances hill-wide |
| 21 Grass well | Grass / hamlet | Old well: spherical stones, plain cylinders/posts, two flat roof boxes, black bucket; foreground pot | Well not at the benchmark standard; also eye-level foreground clutter from new apothecary | Authored well at same coordinates/footprint; graded landscape; review placement |

## Pool / swamp addendum

There is no separate wet swamp in the web world; the nearest legacy water is
the Ice frozen pool/lake (views 18–19), the primitive Phase 2 brook ribbon, and
the old Bevy yard pond. Phase 3 therefore treats **both** as repair targets:

- Grass: extend the authored brook downstream of the new arch bridge into a
  terrain-conforming mossy swamp pool with a boardwalk, moored punt, reeds,
  cattails, lily pads/lotus, fallen mossy log, reeds and swamp willow, using
  the new `Phase3_Swamp*` kit instead of leaving a bare painted ribbon.
- Ice: replace the flat jetty and 18 white blobs with authored cold-water
  timber/ice dock and fractured floes, keeping the lake walk surface and deck
  support at localY 0.14 / 0.515.
- Bevy: the legacy Rust `world.rs` yard pond is outside the running Three.js
  world and is not rebuilt here; no claim is made that the Rust executable was
  visually re-tested.
