# ATLAS asset craftsmanship benchmark

Three heroine buildings were rebuilt from atmospheric primitive scaffolds into
authored Blender assets, exported as PBR GLBs and integrated into the live
Three.js world. This directory is the reproducible production record.

## 1. Local tool discovery (verified, 22 Dec 2026)

| Tool / resource | Verified state | Role in this pass |
|---|---|---|
| **Blender 5.3.1** at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` | `--version` succeeds; build `6dba84d904e6`; bundled Python 3.13.13 + NumPy; glTF exporter 5.3 | **Used.** All modelling, UVs, Principled PBR materials, `.blend` authoring, GLB export and Cycles review renders. |
| Blender Python API / bmesh | Used headlessly through scripts in this folder | Bevels, real openings, sweeps, lathes, faceted crystals, modelled shingles, text conversion. |
| Blender add-ons | `io_scene_gltf2`, Cycles and the core add-on set are present under `5.3/scripts/addons_core` | glTF export and Cycles rendering used. No optional third-party add-on was required. |
| **ComfyUI 0.49.0 portable** at `F:\AI\ComfyUI\ComfyUI_windows_portable` | Local API at `127.0.0.1:8188` starts and reports `/system_stats`; RTX 5060 Ti 16 GB, CUDA. | **Used.** Official Comfy Tatami Image-to-Material graph executed through its local API. |
| Comfy Tatami model pack | Qwen-Image-Edit-2509 int8 base + five Tatami LoRAs (`basecolor`, `normal`, `roughness`, `height`, `ao`) + three Marigold v2 VAEs; 2048² input/output | **Used.** `atlas_glacial_ice.png` → base colour, normal, roughness, height and AO in **178.6 s**; the base colour, normal and roughness maps are packed into Frostgate. |
| Local Qwen4-35B/Basalt | Installed at `F:\local ai`; service is not running by default | **Inspected, not used.** The material authoring need was image-to-PBR, which Tatami handles directly. |
| Host DSH Python 3.12.14 | Pillow + NumPy available | **Used.** Tileable texture authoring, PNG/JPG inspection, contact sheets, GLB validation. |
| Node.js 24.22.3 bundled with DSH; headless Microsoft Edge | QA harness runs built-in `fetch`/`WebSocket` CDP without Playwright | **Used.** Static world audit, real-keyboard traversal audit, 33 in-world plates. |
| Three.js r180 / web world | `atlas/web/package.json`; local static server on port 8123 | **Used.** Asset loading, runtime material conversion, in-world rendering. |
| Baku 0.7.2, Physika 0.2.0, Brush 0.3.0, Blender Agent Skills | Documented in the parent README as previously installed outside the tracked checkout; their directories are not present in this fresh clone | **Inspected, not used.** Blender's own Python API and bundled glTF exporter covered this pass. |
| Kenney kits / Poly Haven texture packs in `atlas/assets` | Present | Inspected as existing references; the three benchmark materials are original generated sets. |

The tool inventory was turned into this production workflow:

```text
tileable source fields (Pillow/NumPy)
  ├─ local ComfyUI Tatami graph ──► glacial ICE base/normal/roughness/AO
  └─ registered normal/roughness sets for plaster, oak, slate, fieldstone,
     wafer, cocoa, mint/rose/lilac frosting, sugar thread, snow, ashlar, bronze
                         │
                         ▼
Blender 5.3.1 headless production scripts (bmesh modelling + UVs + materials)
                         │
          ┌──────────────┼────────────────┐
          ▼              ▼                ▼
 editable .blend   joined-by-material   Cycles review renders
 sources           optimised GLB        (full, detail, light response)
          │              │
          │              ▼
          │      atlas/web/assets/models/benchmarks/ (staged)
          │              │
          │              ▼
          │      Three.js ENV registry + colliders + floor/terrain supports
          │              │
          ▼              ▼
 frozen source    world audit + traversal audit + 33 live inspection plates
 evidence         + structural GLB validation + benchmark contact sheet
```

## 2. Authored assets

| Asset | In-world record | Role | Triangles | Vertices | GLB meshes / materials / embedded images | GLB size |
|---|---|---|---:|---:|---|---:|
| **Hearthglow Cottage** | `hill:cottage:13` (`heroCottage`) | Grass Lands heroine cottage | 150,673 | 216,252 | 24 / 24 / 18 | 22.09 MB |
| **Sugarplum Confectionery** | `candy:candy-house:41` (`heroCandyShop`) | Candy Kingdom heroine shop | 380,995 | 343,765 | 23 / 23 / 27 | 35.94 MB |
| **Frostgate Gatehouse** | `ice:ice-gatehouse:225` (`heroIceGate`) | Ice Kingdom heroine gate | 206,964 | 405,391 | 13 / 13 / 15 | 26.92 MB |

Counts are the exported GLB counts reported by `validate_assets.py` and the
live world audit. Triangle/vertex counts differ slightly from Blender's
pre-split counts because glTF splits vertices at material/normal/UV seams.

### Hearthglow Cottage — Grass Lands
* Two-storey, jettied half-timbered plan with a steep slate roof, front dormer,
  off-centre stone chimney and bracketed gabled porch.
* **Foundation:** dark mortar core reaching 4.25 m below grade, two courses of
  individually beveled fieldstones, corner quoins and a four-sided ashlar skirt.
* **Walls:** true wall openings built from separate piers/spandrels; nine
  deep-reveal casement windows with sills, lintels, hoods, casings, four/six-light
  timber mullions and warm reflective glazing; twenty-one ruby-oak door planks
  and raised panels, iron strap hinges with spear ends and rivets, brass ring
  knocker, letter slot, transom, carved pediment and three stone steps.
* **Roof:** individually modelled chamfered slates in overlapping staggered rows
  (three slate materials), raised ridge caps, ridge beam and finials, bargeboards,
  pendant drops, fascia, 26 rafter tails, gutter bracket rail, timber purlin ends
  and a louvered ridge vent. The dormer has its own true window, cheeks, slates,
  bargeboards and flower box.
* **Joinery and services:** jettied floor deck, joist ends, ten carved corbels,
  exposed half-timber framing with diagonal braces and wooden pegs, 13 courses of
  individually coursed chimney stone, corbelled cap and two terracotta pots.
* **Dressing:** copper half-round gutters with hangers, downspout with straps and
  a banded stave water butt; three flower boxes with stems, leaves and modelled
  petals; wall lantern with scroll bracket; climbing ivy with branch tubes and
  individual extruded leaves; brass “Hearthglow” sign; six irregular paving slabs.
* **Materials:** limewash, aged oak, ruby door oak, two lichen/slate palettes,
  fieldstone plinth (PBR basecolour, normal, roughness for each).

### Sugarplum Confectionery — Candy Kingdom
* **Shopfront:** two-tier macaron platform with 34 piped meringue kisses; a
  baked-wafer ground storey with genuinely split wall panels around a recessed
  display bay and door; chocolate baseboards, corner posts, lintel beams,
  reveals, spiral-piped sugar columns and swags.
* **Interior display:** back-lit display bay with lining, floor, sill, two tier
  boxes, porcelain pedestal, layered rose cake with modelled drips, berries and
  cream kisses, three macaron towers with loose macarons, two cupcakes, two jars,
  and exterior tasting shelf with five macarons and a cupcake.
* **Door and awning:** rounded cocoa door with bevelled panels, inset frosting,
  rose oval glazing and frame, brass knocker, kick plate and peppermint studs;
  piped arch, fanlight, wafer steps; eight-stripe sagging cloth awning with
  individually modelled scalloped valance lobes, chocolate ribs and scroll
  brackets, cream edge piping.
* **Upper storey:** hand-fluted oval pink frosted drum with cream/mint/rose piping
  rings, 15 modelled vertical piped ribs, seven oval windows (glow and dark
  variants) with piped frames and chocolate mullions, chocolate/bead pilasters,
  and a curved licorice Juliet balcony with nine S-curve balusters, newel finials
  and two gumdrop planters.
* **Roof:** custom 84×22-ring continuous meringue swirl with flared eaves, seven
  rotating lobes, three raised spiral piping ropes, piped eave rim, 42 alternating
  sugar beads, a 0.5 m glossy cherry with stem and leaf.
* **Turret:** 14.6 m candy-cane turret whose four helical ribbons are real swept
  3D geometry (not just a stripe texture), a fifth mint sugar pipe, three fluted
  collars, five oval porthole windows, a balcony ring with 14 sugar jewels, flared
  mint crown, multi-loop swirl finial, gilded eight-point sugar star with warm
  orb, needle and cherry.
* **Signage and forecourt:** scalloped cocoa sign with piped icing border and
  24 beads, raised gold Georgia lettering “SUGARPLUM / CONFECTIONERY”, brackets,
  hand-lettered A-frame chalkboard with “FRESH / MACARONS / daily”, two three-tier
  pastel planters with sugar-cloud topiaries and gold stars, and a swirl-backed
  bistro chair.
* **Materials:** wafer and cocoa normal-mapped biscuit, chocolate wood, four
  soft meringue PBR sets, twisted sugar thread, gummy berry, porcelain, glossy
  cherry, gold/brass, mint leaf, glass, emissive window variants.

### Frostgate Gatehouse — Ice Kingdom
* **Footprint and passage:** 17.5 m wide along the approach, 49.5 m across the
  wall line, 54.7 m tall; the central walkable passage remains clear to ±4.6 m
  and over 9 m tall. The bronze portcullis is raised in the upper arch.
* **Piers and arch:** stepped podiums, individually faced ashlar pier cores,
  protruding front buttresses, impost mouldings, carved capitals with frost
  curls, iron chain-anchor plates, 22 radial inner voussoirs and 26 outer hood
  voussoirs, all bevelled solid wedges around a real pointed arch. Stepped ashlar
  spandrels close the region between the hood and parapet.
* **Keystone and crest:** carved shield keystone with a silver ring, eight-ray
  glowing frost star and twigs, heart crystal, rune frieze and snow crest.
* **Parapet:** ashlar-faced core, two cornice mouldings, 11 merlons, snow pillows,
  icy finials and a gabled centre gablet with a tall crystal spire and two side
  shards.
* **Portcullis:** eleven bronze bars with downward fangs, five variable-width
  crossbars, bosses, modelled chain runs with alternating links, axles and winch
  drums. Twelve icicles hang from the arch soffit.
* **Twin towers:** 12-sided faceted stepped plinths and block rings, 25 lower
  masonry courses × 12 blocks and 10 upper courses × 10 blocks (many individually
  jittered and bevelled), projecting string course, 12 carved gallery corbels,
  layered gallery floor and parapet, 12 crenel merlons with snow caps, 12-block
  upper shaft, ornate crown cornice and wind-drift snow lobes.
* **Crowns:** one asymmetric eight-sided mother crystal (20 m) plus five leaning
  daughter crystals per tower, with secondary snow shoulders; lower broken
  crystal outcrops and base clusters; 36 gallery and 30 crown icicles per tower
  with varied profiles, lean and radius.
* **Openings:** lancet windows with deep-set glass, ice sills, jambs, pointed
  hoods, bronze mullions and crystal nose finials around the visible faces; amber
  and cyan glow plus dark glass variants; rear windows for orbit completeness.
* **Heraldry and lighting:** two cloth banners (double-layer, watertight wavy
  cloth with real swallowtail geometry), silver stitched hems, ice-star medallions
  and chevrons, bronze rods with crystal finials; two bronze scroll-bracket
  lanterns with amber glass, caps, bases and crystal drops.
* **Plinth dressing:** large jutting ice shoulders and boulders, two outer stair
  shelves, eight snow-capped broken ice slabs, four snow-edged crystal clusters.
* **Materials:** **ComfyUI Tatami-authored glacial ice** (basecolour/normal/
  roughness from the local Image-to-Material run), registered deeper ice, ancient
  ashlar (base/normal/roughness), rime snow, frozen bronze, glowing runes,
  cyan/amber window glows, midnight banner cloth and silver thread.

## 3. Source, export and staging paths

| Purpose | Path |
|---|---|
| Blender production helpers | [`atlas_bench.py`](atlas_bench.py) |
| Cottage generator | [`build_grass_cottage.py`](build_grass_cottage.py) |
| Candy shop generator | [`build_candy_shop.py`](build_candy_shop.py) |
| Frostgate generator | [`build_ice_gatehouse.py`](build_ice_gatehouse.py) |
| Tileable PBR texture authoring | [`texture_sources.py`](texture_sources.py) |
| ComfyUI local API runner | [`run_comfy_material.py`](run_comfy_material.py), result [`comfy_result.json`](comfy_result.json) |
| Editable Blender projects | [`sources/Hearthglow_Cottage.blend`](sources/Hearthglow_Cottage.blend), [`sources/Sugarplum_Confectionery.blend`](sources/Sugarplum_Confectionery.blend), [`sources/Frostgate_Gatehouse.blend`](sources/Frostgate_Gatehouse.blend) |
| Blender export statistics | [`sources/*_stats.json`](sources/) |
| Authored GLB exports | `atlas/assets/models/benchmarks/*.glb` (ignored by git, local cache) |
| Runtime GLBs | `atlas/web/assets/models/benchmarks/*.glb` (git-ignored via `atlas/web/assets/`) |
| Generated texture maps | [`textures/`](textures/) (all three folder sets + raw [`textures/ice_ai/`](textures/ice_ai/)) |
| Cycles review renders | [`renders/`](renders/) |
| GLB structural QA | [`validate_assets.py`](validate_assets.py) → [`validation_report.json`](validation_report.json) |
| Benchmark contact sheet | `atlas/web/qa/reports/current/benchmark-contact-sheet.jpg` |
| 33 in-world plates | `atlas/web/qa/reports/current/shots/` |

The editable `.blend` files preserve the original separate modelling objects
(1,039 for the cottage, 784 for the shop, 2,222 for Frostgate) in named Blender
collections. GLB export joins objects by material in the working session only,
after the source is saved, so the runtime asset has 24 / 23 / 13 draw groups.

### Rebuild commands (from `F:\jayhooncse`)

```powershell
# textures (host Pillow/NumPy)
python atlas/benchmark/texture_sources.py
# start the installed ComfyUI and run the material graph (178 s on the RTX 5060 Ti)
F:\AI\ComfyUI\ComfyUI_windows_portable\python_embeded\python.exe -s F:\AI\ComfyUI\ComfyUI_windows_portable\ComfyUI\main.py --windows-standalone-build --listen 127.0.0.1 --port 8188
python atlas/benchmark/run_comfy_material.py
# Blender builds: edit, export GLB, render review plates
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b -P atlas/benchmark/build_grass_cottage.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b -P atlas/benchmark/build_candy_shop.py
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b -P atlas/benchmark/build_ice_gatehouse.py
# stage + validate
node atlas/web/stage-assets.mjs
python atlas/benchmark/validate_assets.py
# live QA (run from atlas/web)
node qa/run-world-audit.mjs
node qa/run-traversal-audit.mjs
node qa/capture-inspection.mjs
python qa/make-benchmark-sheet.py
```

## 4. Integration into the web world

* **Manifest:** `heroCottage`, `heroCandyShop` and `heroIceGate` load from
  `assets/models/benchmarks/`; the world now validates **49/49 manifest assets**.
  `stage-assets.mjs` copies the benchmark GLBs alongside the existing model set.
* **Cottage:** the sixth hamlet site of the deterministic hill scatter now calls
  `heroCottage()`. It keeps the old OBB footprint and the `cottage` collider label
  used by the traversal audit, while the support/QA fields describe the authored
  4.25 m stone skirt. The two generated-cottage palette RNG draws are still
  consumed so downstream scatter (well, trees, fir counts) is unchanged.
* **Candy shop:** the existing south-side town house at local
  `(-60.49, -16.85)` is replaced in place. The old circular footprint
  (`r=4.72`), floor tier and collider radius are retained; the shop front is
  rotated to face the main street. The 42-house count, market stalls/food
  surface seating, cart/barrel/bench/lantern scatter and 24 outlying gumdrops
  are unchanged.
* **Frostgate:** the primitive gatehouse group is replaced by the GLB at local
  `x=112`. Four circle colliders occupy the two outer towers (`r=5.5`) and two
  arch piers (`r=3.45`), leaving the existing gate opening and all probe points
  clear. The hero record remains `kind='ice-gatehouse'`, complex and part of
  hero-geometry coverage. The authored asset's wider crystal shoulders are
  decorative beyond those colliders.
* **Rendering:** `celify()` still converts loaded materials to Three.js
  standard PBR while preserving authored maps, normal maps, roughness, opacity
  and emissive colour; no world lighting or shader code was changed.

## 5. Verification evidence

### Automated
* **GLB structure (`validation_report.json`):** all three passed header/chunk
  length, single embedded BIN chunk, no external URIs, every primitive has
  POSITION/NORMAL/TEXCOORD_0, every image embedded and at least 512 px, and web
  copies size-synchronised. Image counts: 18 / 27 / 15.
* **World audit (`qa/reports/current/world-audit.md`):** **807 environment
  records, 0 failure groups**; **49/49 manifest assets loaded**; page/console
  errors 0; 639 player colliders + 2 ring colliders; 702 terrain-seated records
  pass; 9 cottage foundations pass; 26 surface-seated items pass; hanging
  lanterns pass; 0 solid-vs-solid and 0 decorative overlaps across all checked
  pairs; 2,703 trail samples, 153 gate/street probes and 11 walkable surfaces
  pass. Scene: 3,082 meshes, 2,782,117 triangles.
* **Traversal audit (`qa/reports/current/traversal-audit.md`):** **23/23 checks
  passed**, including jump, momentum, fir and cottage collision, both gates,
  Candy main street, frozen stair, piled jetty, full treehouse route, campfire
  toggle, orbit return and zero console/page errors. The cottage collision check
  exercised an existing generated cottage collider; the authored cottage retains
  the same OBB type and label and the world audit checks its footprint/height.
  The Ice gate check walked through the authored gate opening.

### Visual review
* 12 dedicated authored-asset plates captured from the running page at
  1600×900: full asset, gameplay distance, close detail and material/lighting
  response for each. See `qa/reports/current/benchmark-contact-sheet.jpg` and
  `qa/reports/current/shots/22-…33-benchmark-*.jpg`.
* Blender Cycles plates for each asset live in `benchmark/renders/` (single
  asset on a neutral stage) plus 12 world plates; use both, since the Cycles
  plates isolate form/material while the in-world plates show the actual
  integration.
* Issues found by the review plates and corrected before final export:
  1. The cottage roof deck initially sat above the slates, hiding them; it was
     lowered and the slate fields now read as 3D individual tiles under light.
  2. A gable triangle was offset one house depth; corrected and the closed
     gable/oculus silhouette verified from the side plate.
  3. The porch name plaque was rotated upside down on the first pass; corrected.
  4. Frostgate’s first run accidentally rotated a winch drum around the world
     origin; fixed, reducing bogus bounds.
  5. The first spandrel fill showed black/self-intersecting geometry at the arch
     shoulders; replaced with stepped, recessed ashlar fill and re-inspected.
  6. Candy’s first frosting albedo looked like hard zebra stripes; the
     meringue texture was softened (relief retained in normal/geometry) and the
     shop rebuilt.
  7. The initial Candy full-asset preview cropped the turret; the review camera
     was pulled back and the plate re-rendered.

## 6. Remaining limitations

* Only the three named assets are at this benchmark standard. Neighbouring
  procedurally generated cottages, Candy houses/towers, Ice spires and dressing
  remain as before; they are visibly simpler beside the authored trio.
* Frostgate’s base crystal clusters, outer stair shelves and broken slabs extend
  slightly beyond the pier/tower circle colliders; they are decorative and not
  individually collidable. The central gate passage and all existing routes are
  clear and verified.
* The authored Candy shop is 18.62 m tall (vs. the replaced house at ~11 m), so
  the local skyline and total scene triangle count increase. Total scene
  triangles rose from 2,067,461 to 2,782,117 while mesh count fell from 3,102 to
  3,082 due to material grouping.
* QA remains analytic/OBB/circle based rather than triangle-BVH, by the parent
  project's design. It establishes placement, support and navigation, **not**
  artistic quality; visual review plates are separate evidence.
* Comfy Tatami produced a good glacial basecolour/normal/roughness set but its
  normal map is subtle; crystalline legibility comes chiefly from modelled
  facets, displacement-like profiles and basecolour. It was not used to invent
  geometry.
* The existing local Baku/Physika/Agent Skills tooling described in the parent
  README was not present in this fresh checkout, so those tools were not used in
  this pass. No software was installed and no system configuration was changed.
