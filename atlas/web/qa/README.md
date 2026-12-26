# Atlas web world QA

Self-contained, reproducible checks for environment geometry, placement, support, collision, navigation and traversal. Nothing here needs Playwright/Puppeteer: the harness starts a local static server and drives headless Microsoft Edge over CDP. Node 22+ is required (built-in `fetch` / `WebSocket`).

Run from `atlas/web`:

```powershell
node qa/run-world-audit.mjs        # static runtime audit of every env record
node qa/run-traversal-audit.mjs    # real keyboard-input traversal / physics
node qa/run-phase2-audit.mjs       # Phase 2 asset groups + real keyboard bridge crossings
node qa/capture-inspection.mjs     # 53 multi-angle inspection plates (JPEG)
node qa/run-all.mjs                # all three (or --no-shots for audit only)
python qa/make-inspection-sheet.py # optional: Pillow contact sheet from the plates
python qa/make-benchmark-sheet.py  # optional: 12-plate authored-asset contact sheet
python qa/make-phase2-sheet.py     # optional: Phase 2 district contact sheet
```

Edge defaults to `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`; override with `EDGE_PATH`. Each runner binds an ephemeral `127.0.0.1` port, so it never collides with a preview server. Reports and plates are written to `qa/reports/current/`.

## What `run-world-audit.mjs` checks

The browser-side audit (`world-audit.js`) runs in the live page and recomputes from the current world transforms — it does not simply trust placement-time flags.

1. **Assets and pivots.** Every manifest GLB is loaded and measured (local min/max, pivot offset, mesh/triangle/vertex counts). Missing or failed assets fail the audit. Legacy/unused assets are listed, not hidden.
2. **Invalid transforms.** All scene objects are scanned for non-finite position/quaternion/scale, zero scale and invalid world bounds; instanced matrices are also checked.
3. **Explicit physical classification.** Every one of the 807 registered environment records has `physics` ∈ `static-solid | walkable-surface | interactive | decorative-non-solid | dynamic`, a zone, a support mode, world bounds, a footprint and a stable id. Classification and collider counts are reported per class.
4. **Grounding / support.** Uses dense footprint sampling, never a nine-point shortcut:
   - rectangles: 11 × 11 grid (121 points),
   - circular props: centre + six rings (131 points),
   - trees: a dense disk around the actual trunk,
   - buildings: dedicated foundation checks (stone coping ≥ grade, footing below lowest grade, door at grade, ≥100 samples).
   Floating gap and terrain penetration are recomputed against the current terrain at each sample. Asset-local surfaces (market counters, log tops) are checked against the real measured surface plane and extents, including seating error and overhang. Wall-hung lanterns must reference an existing wall + bracket.
5. **Collider integrity.** Every collider is checked for finite values, positive radius/half extents, valid y range, valid ring geometry and an owning environment record. Every non-complex solid/interactive record must own (or share a ring) collider; collider centre/size/height are compared against the record's footprint and world bounds.
6. **Unintended intersections.** Pairwise footprint + vertical-range tests for every non-complex solid/decorative pair (same assembly groups and parent→support pairs excluded). Results split into solid overlaps and decorative soft overlaps.
7. **Navigation.** Both canonical trail polylines are sampled at 1.2 m with ±1.8 m lateral probes against the actual collision resolver. Candy gate, Ice gate and the Candy main street are probed on a grid. All registered walkable surfaces (treehouse ramps/balcony/bridge/lookout, Candy tiered floor, frozen ramp/landing, lake, piled jetty) are checked for support height and collision-free traversal.
8. **Hero geometry presence.** Records/instances and triangle counts for treehouse, firepit, Candy castle/towers/wall/floor, Ice mountain/stair/lake/jetty/wall/gatehouse and the well are listed as a coverage receipt (not a substitute for visual inspection).
9. **Placement report.** `world-audit.json → sections.records` is the complete per-object registry: id, kind, zone, physical class, world bounds, support datum, collider count, and placement inputs. Grounding/intersection failures include world coordinates.

## What `run-traversal-audit.mjs` checks

Drives actual `KeyboardEvent` inputs after pressing `V`, measuring real walk state: single jump/landing, jump momentum, fir trunk and cottage wall collision, both curtain walls + gate passages, Candy main street on the tiered floor, the frozen stair from foot to cave landing, the piled jetty deck, the full treehouse route (Stair A → landing → Stair B → landing → Stair C → balcony → bridge → lookout), `E` toggling the campfire flame cards and point light, `V` orbit return, and zero page/console errors.

## Limits (read before declaring victory)

- Grounding is analytic over the terrain function plus dense footprint sampling. It is not a triangle-BVH intersection test against every decorative mesh. Complex hand-authored assemblies (ring walls, gatehouses, castle complex, treehouse) are validated by their own colliders/support services and visual review rather than a single footprint.
- Collision uses circles/OBBs, not the exact render triangles, by design for movement stability. This means narrow overhangs (eaves, awnings) can visually overlap above head height without affecting walking; intentional roof/eave overhangs are accepted.
- The audit proves support/contact numerically and route traversal interactively; it does not measure artistic quality. See `reports/current/inspection-contact-sheet.jpg` and the 21 plates for visual review.
- The traversal checks exercise a representative set of routes, not every possible jump of every prop. Harness limitations (headless Edge, fixed 80 ms sampling) apply to timing figures.

## Current baseline (22 Dec 2026)

- `run-world-audit.mjs`: **807 environment records**, 0 failure groups (632 static-solid · 1 interactive · 168 decorative-non-solid · 4 walkable-surface · 2 dynamic); 49/49 manifest assets loaded; 0 invalid transforms; 639 player colliders + 2 ring colliders; 0 invalid colliders; 702 terrain-seated records + 9 foundations + 26 surface-seated items + all 8 wall-hung lanterns pass; 0 solid or decorative overlaps; 2,703 trail probes + 153 gate/street probes + all 11 walkable surfaces pass.
- `run-traversal-audit.mjs`: **23/23 checks passed**.
- `run-all` exits non-zero on any failure, so it can gate changes in CI.

## Authored asset benchmark (22 Dec 2026)

- `capture-inspection.mjs` now emits **33 plates**: the original 21 plus 12
  dedicated views of the three authored assets (`22-…33-benchmark-*` in
  `shots/`). `make-benchmark-sheet.py` assembles those 12 into
  `benchmark-contact-sheet.jpg`.
- The manifest contains 49 entries; the three new ones are `heroCottage`,
  `heroCandyShop` and `heroIceGate` from `assets/models/benchmarks/`.
- The benchmark GLBs were checked separately by `atlas/benchmark/validate_assets.py`
  (GLB header/chunks, embedded images, attributes, bounds, web-copy sync); see
  `atlas/benchmark/validation_report.json`. World/traversal audits still cover
  placement, grounding, colliders, routes and interactions; the new plates are
  evidence for visual review, not a substitute for it.

## Phase 2 full world asset production (22 Dec 2026)

- `run-phase2-audit.mjs` checks that every required Phase 2 asset group is
  loaded, the Grass/Candy/Ice compositions exist, the eight primitive hamlet
  cottages were replaced, and both authored arch bridges can be crossed with
  real `W` keyboard input, measuring the climb to the crown
  (Grass peak 21.55 m; Ice peak 25.82 m) and the descent to the far side.
- `capture-inspection.mjs` now emits **53 plates**: the original 21, 12 Phase 1
  benchmark plates, and 20 Phase 2 plates (`34-…53-phase2-*`).
  `make-phase2-sheet.py` builds `phase2-contact-sheet.jpg` from those plates.
- The manifest now has 85 entries; 36 of them are Phase 2 authored assets
  (12 required production deliverables, including multi-GLB collections, plus
  four Grass cottage variants, four Candy townhouses and the Ice pavilion).
- World-audit coverage automatically includes every new record, collider,
  footprint, ground-contact check, walkable ramp strip (26 bridge strips) and
  navigation probe. `validate_assets.py` checks all 39 GLBs (3 benchmark + 36
  Phase 2) for container/accessor/material/image integrity and web-copy sync.
- Phase 2 GLBs are texture-budgeted by `atlas/benchmark/phase2/optimize_glb.py`
  (512 px detail cap, 768 px hero cap, JPEG recompression with compacted binary
  chunks); `.blend` sources retain the full original textures.

## Phase 3 legacy world repair (22 Dec 2026)

- `run-phase3-audit.mjs` verifies in-world replacement (not just loading):
  authored Candy castle/six towers/gate/wall, zero generic Candy houses,
  24/24 hamlet houses, 28/28 cotton trees, 10/10 igloos, 24/24 penguins,
  8/8 golems, 12/12 flags, 8 wall banners, 184/184 hill + 148/148 Ice authored
  firs (master/LOD), the authored well, village banners and the full swamp kit.
  It also reports live scene triangles/draw units and real rAF frame pacing.
- `capture-phase3-evidence.mjs` writes **30 live-world geometry close-ups** to
  `reports/current/phase3-evidence/`; `make-phase3-evidence.py` composes the
  **21 exact same-camera before/after pairs** from `phase3-before/` (original
  Phase 2 state) and `shots/` (post-repair) into the four
  `phase3-*-before-after.jpg` sheets and `phase3-repairs-contact.jpg`.
  Original 21 camera definitions were not edited.
- Final counts: manifest **134/134**, world audit **921 records / 0 failure
  groups**, traversal **23/23**, Phase 2 acceptance **12/12**, Phase 3
  acceptance **14/14**, **53** inspection plates + **30** evidence close-ups.
  Scene: **19,135,131** triangles (chars=0 audit) / 19,159,647 with actors,
  5,402 draw units; rAF avg 16.67 ms (60 fps) on this host at 1600×900.
- Phase 3 repair sources, generators and measurement notes live in
  `atlas/benchmark/phase3/`.

Evidence is in [`reports/current/`](reports/current/): `world-audit.json/.md`, `traversal-audit.json/.md`, `inspection-shots.json`, `inspection-contact-sheet.jpg`, `shots/`, `phase3-audit.md`, `phase3-*-before-after.jpg`, `phase3-repairs-contact.jpg`, `phase3-evidence/`.

## Phase 4 follow-up — horizon, Rock Candy ridge, lollipop trees, Ice marsh (22 Dec 2026)

- `run-phase4-audit.mjs` verifies: all 15 Phase 4 GLBs loaded; manifest 149/149;
  32 authored horizon range instances (18 near + 14 far); 11/11 avenue lollipop
  trees authored A/B/C; 12/12 authored Rock Candy formations; Ice lake is the
  authored `Phase4_IcePoolIceSheet` (not flat cylinders), with carved basin and
  a water mesh running the animated living-water shader (ripples, Fresnel sky
  reflection and sun glints); 72 authored marsh dressing objects; real rAF pacing
  and scene cost. Final: **11/11**, 22,037,077 triangles / 6,042 draw units /
  6,042 meshes at 1600×900 in the audit overview, avg 16.67 ms (60 fps),
  p95 16.8 ms, boot-to-ready ≈11.1 s on this host.
- `capture-phase4-evidence.mjs` writes **16 live-world close-ups** into
  `reports/current/phase4-evidence/` (horizon ranges, Rock Candy formations,
  lollipop trees, Ice marsh overview/polynya/shore/snag/reeds/shelf).
  `make-phase4-evidence.py` pairs the pre-Phase-4 original 21 views
  (`phase4-before/`) with the post-Phase-4 `shots/` at the identical untouched
  cameras into `phase4-01…04-*-before-after.jpg` and an evidence index
  `phase4-repairs-contact.jpg`.
- Final suite: world **921 records / 0 failure groups**, traversal **23/23**,
  Phase 2 **12/12**, Phase 3 **14/14**, Phase 4 **11/11**, **53** inspection
  plates + **16** Phase 4 evidence plates, zero page/console errors.
- Sources, scripts, renders, texture-budget optimizer, QA metrics and limitations:
  `atlas/benchmark/phase4/README.md`.
