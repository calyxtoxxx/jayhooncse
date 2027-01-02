# Atlas web world QA

Self-contained checks for environment geometry, placement, support, collision, navigation, traversal and authored content. No Playwright/Puppeteer is needed: the harness starts a local static server and drives headless Microsoft Edge over CDP. Node 22+ is required (built-in `fetch` / `WebSocket`). Run commands from `atlas/web`.

## Commands

```powershell
node qa/run-world-audit.mjs        # environment records, assets, grounding, colliders, navigation
node qa/run-traversal-audit.mjs    # real keyboard traversal and physics
node qa/run-phase2-audit.mjs       # Phase 2 asset groups, compositions and bridge crossings
node qa/run-phase3-audit.mjs       # Phase 3 authored replacements and scene pacing
node qa/run-phase4-audit.mjs       # Phase 4 horizon, candy ridge, lollipop trees and Ice marsh
node qa/run-resident-smoke.mjs     # both real rigged GLBs, skins, joints and animation clips
node qa/capture-inspection.mjs     # 53 multi-angle inspection plates (JPEG)
node qa/run-all.mjs --no-shots      # five audits + resident smoke, no inspection captures
node qa/run-all.mjs                 # five audits + resident smoke + inspection captures
```

`run-all.mjs` exits non-zero if any step fails. Edge defaults to `C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe`; override with `EDGE_PATH`. Each runner binds an ephemeral `127.0.0.1` port, so it never collides with a preview server. Reports and plates are written to `qa/reports/current/`.

## What each check covers

- **`run-world-audit.mjs`** — placement and grounding. Loads every manifest GLB, checks transforms and bounds, classifies all environment records, recomputes ground contact from dense footprint samples, validates colliders (finite, sized, owned), checks solid/decorative intersections, probes trail/gate/street navigation and walkable surfaces, and reports hero geometry. Writes `world-audit.json/.md`.
- **`run-traversal-audit.mjs`** — player traversal and collision. Drives real `KeyboardEvent` input in walk mode: jump/landing, jump momentum, fir/cottage/wall collisions, gate passages, Candy main street, frozen stair, piled jetty, the treehouse stair/balcony/bridge/lookout route, campfire toggle (`E`), orbit return (`V`) and page/console errors.
- **`run-phase2-audit.mjs`** — verifies all Phase 2 asset groups load, Grass/Candy/Ice compositions exist, hamlet cottages are replaced, and both authored arch bridges can be crossed with real keyboard input.
- **`run-phase3-audit.mjs`** — verifies in-world Phase 3 replacements (Candy castle/towers/gate/wall, townhouses, cotton trees, Ice mountain/wall/igloos/penguins/golems/flags/banners, authored firs and well, swamp kit), and reports scene triangles, draw units and rAF frame pacing.
- **`run-phase4-audit.mjs`** — verifies the 15 Phase 4 assets, 32 authored horizon range instances, authored avenue lollipop trees and Rock Candy formations, the authored frozen-marsh sheet with living-water leads and marsh dressing, plus scene cost and frame pacing.
- **`run-resident-smoke.mjs`** — opens the app with characters enabled and waits for both residents to load. It fails if either falls back to a 2D cutout, lacks a model/holder/mixer, lacks a skinned mesh or 22-joint skeleton, has the wrong clip count (Jay 14, Sunghoon 15), or has no running animation. It also checks for page exceptions and console errors.
- **`capture-inspection.mjs`** — captures 53 JPEG inspection plates to `qa/reports/current/shots/` and writes `inspection-shots.json` (21 base views, 12 benchmark views, 20 Phase 2 views). Optional Python/Pillow scripts compose contact sheets (`make-*-sheet.py`); Python is not required for the audits.

## Current results

Last recorded full audit/capture run (reports generated at 2027-01-02 06:32–06:35 UTC, before the dedicated resident-smoke runner was added):

| Check | Result |
|---|---:|
| World audit | 852 environment records, 0 failure groups |
| Asset manifest | 147/147 loaded |
| Traversal and physics | 23/23 |
| Phase 2 | 12/12 |
| Phase 3 | 14/14 |
| Phase 4 | 11/11 |
| Inspection captures | 53 plates |
| Page exceptions / console errors | 0 / 0 |

These committed reports document the previous full run; they do not claim that the newly added resident-smoke check has passed. Run `node qa/run-all.mjs --no-shots` on the latest commit to produce a fresh result for all six checks. See the generated `reports/current/*.md` files for exact per-run counts (colliders, triangles, draw units, frame pacing, boot time). The manifest QA checks cover the 147 runtime models loaded by the app; `node stage-assets.mjs --check` additionally verifies staged textures and reports 153/153 files. The HDR sky is tracked at `atlas/web/assets/textures/hdri/kloppenheim_06_puresky_4k.hdr` and preserved by staging; if it is missing the app falls back to its painted sky.

## Fresh-clone validation

From the repository root on Windows, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/fresh-clone-smoke.ps1
```

The script clones the selected branch into a new temporary directory rather than reusing the current checkout. It records the cloned commit, Node/npm versions and Edge executable, then runs `npm ci`, `node stage-assets.mjs`, `node stage-assets.mjs --check`, and the complete QA runner including the resident smoke check. It writes a JSON execution record under `%TEMP%`. This check requires Git, Windows PowerShell, Node.js 22+, npm and Microsoft Edge. It is a reproducible test procedure; a pass is established only by running the script and inspecting its generated result record.

### Performance measurement note

Automated audits run with characters disabled (`?chars=0`), except the world audit which loads them. Frame pacing in headless Edge is quantized and noisy and is not a real-hardware FPS claim.

Final branch measurements in headless Edge at 1600×900 (2 runs each): boot-to-ready was 14.66–15.25 s with residents disabled (`?residents=0`) and 14.51–14.58 s with residents enabled; with characters enabled both rigged residents were ready at 16.81–16.95 s after navigation. After both characters finished loading, 120-frame rAF pacing averaged 16.53–16.93 ms (p50 16.7 ms, p95 16.7–16.8 ms), JS heap 1,165–1,210 MB; with residents disabled it averaged 16.48–16.84 ms, heap 1,117–1,124 MB. Boot timing is dominated by world construction and is not blocked by character loading. Cleanup before/after measurements are in `../qa-cleanup/metrics.json` and `../qa-cleanup/README.md`.

## Historical baseline — December 22, 2026

These figures describe the December 22, 2026 state before Phases 2–4, the later declutter and the character/interface cleanup. They are kept for provenance and are not current:

- World audit: 807 environment records, 0 failure groups; 49/49 manifest assets; 639 player colliders + 2 ring colliders.
- Traversal: 23/23.
- Phase 2: 12/12; Phase 3: 14/14 (10/10 igloos, 24/24 penguins, 184/184 hill firs, 148/148 Ice firs); Phase 4: 11/11 (manifest 149/149, 22,037,077 triangles, 6,042 draw units).
- Inspection: 53 plates (21 base + 12 benchmark + 20 Phase 2).
- The manifest grew from 49 (benchmark only) to 85 (Phase 2) to 134 (Phase 3) to 149 (Phase 4), then settled at 147 after cleanup; the current values are the ones in the table above.

## Limits (read before declaring victory)

- Grounding is analytic over the terrain function plus dense footprint sampling, not a triangle-BVH intersection test against every decorative mesh. Complex hand-authored assemblies are validated by their own colliders/support services and visual review.
- Collision uses circles/OBBs rather than exact render triangles for movement stability; narrow overhangs above head height may overlap visually without affecting walking.
- The audits prove support/contact numerically and representative route traversal interactively; they do not prove artistic quality. Use the inspection plates and `../qa-cleanup/` before/after captures for visual review.
- Traversal checks cover representative routes, not every possible jump or prop. Headless Edge timing is not a real-hardware FPS guarantee.
- `capture-inspection.mjs` covers 53 fixed views; it is not exhaustive.
