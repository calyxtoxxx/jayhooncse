# Cleanup before/after screenshot comparison

Matching 1920×1080 JPEG captures (quality 90) of the cleaned world at **baseline `2d65f6f`** (`2d65f6fe2f3ac5fcea13cd8323abf73c67a3ca16`) and **branch HEAD `7f63812`** (`7f638129565bd79bd95b1d658e266e8a4e3e51cd`, `cleanup-world-simplification`). Both trees were served from their own ephemeral local static server and rendered in headless Microsoft Edge via CDP at the same viewport, device scale 1, and `?chars=1`. The interface was hidden in photo mode and the photo-mode exit badge was hidden for clean plates.

Files are named `<view>-before.jpg` and `<view>-after.jpg`. `contact-sheet-before.jpg` and `contact-sheet-after.jpg` show all ten views per side. `metrics.json` contains the raw capture metadata and timing samples.

## Camera positions

Every view uses the same camera position, target, and FOV on both sides. Presets use `__atlasDebug.goTo(name, true)`; custom views set the camera directly with the same numbers. Custom values `04` and `09` are slightly clamped by OrbitControls (`maxPolarAngle`), identically before and after; the actual camera values reported by the page are listed below.

| # | View | File stem | Mode | Position (x, y, z) | Target (x, y, z) | FOV |
|---:|---|---|---|---|---|---:|
| 1 | World overview | `01-world` | preset `world` | 345.000, 194.000, 450.000 | 10.000, 35.000, -50.000 | 65 |
| 2 | Hill overview | `02-hill` | preset `hill` | 54.000, 38.000, 70.000 | 0.000, 29.000, 0.000 | 48 |
| 3 | Treehouse close view | `03-treehouse` | custom | 29.000, 36.000, 44.000 | 0.000, 33.000, 0.000 | 44 |
| 4 | Hill ground / path view | `04-hill-ground` | custom, ground at `terrainHeight(17,30)+1.75` | 17.735, 36.744, 31.232 | 0.000, 36.200, 1.500 | 56 |
| 5 | Fireside with both residents | `05-fireside` | preset `fireside` | -27.400, 26.600, -18.800 | -15.000, 24.250, -25.700 | 43 |
| 6 | Candy Kingdom overview | `06-candy` | preset `candy` | 663.000, 152.000, -99.000 | 455.000, 58.000, -325.000 | 48 |
| 7 | Candy palace + main street | `07-candy-market` | preset `market` | 353.987, 34.480, -324.800 | 410.000, 33.600, -325.300 | 60 |
| 8 | Ice Kingdom overview | `08-ice` | preset `ice` | -234.000, 158.000, 422.000 | -470.000, 54.000, 190.000 | 48 |
| 9 | Ice palace + mountain | `09-ice-palace` | custom | -377.901, 57.994, 262.078 | -478.000, 56.000, 184.000 | 52 |
| 10 | Frozen lake + marsh | `10-lake` | preset `lake` | -244.000, 40.000, 128.000 | -312.000, 24.000, 98.000 | 48 |

Requested custom values before OrbitControls clamping: `04` position `17, 36.323, 30` (terrain height 24.573 + 1.75), target `0, 36.2, 1.5`, FOV 56; `09` position `-378, 50, 262`, target `-478, 56, 184`, FOV 52.

## Visual inspection

All 20 full-resolution images were inspected individually, plus both contact sheets.

- **Framing and completeness:** all ten pairs frame the same subjects at the same coordinates. No missing assets were reported (`missingAssets` empty in every capture) and no page exceptions or console errors were recorded on either side.
- **Fireside residents:** the after capture has both rigged 3D residents present and visible (`hillResidents.length === 2`, both with `holder` and `model`; Jay at `-19.3, -28.8`, Sunghoon at `-9.2, -23.2`). No cutout fallback was used on either side.
- **Cleanup / declutter differences:** the after plates show lighter foreground vegetation around the fireside, treehouse, and hill path; fewer scattered small trees in the ice/candy approaches; and fewer market balloons in the Candy main-street view. Landmark silhouettes, palaces, treehouse, lake, terrain, and lighting remain intact.
- **Dynamic content:** water ripples, clouds, fire particles, and character animation phases differ slightly between shots because captures are not paused; these are expected temporal differences, not geometry changes.
- **Anomalies:** none blocking. The after Candy market view intentionally lacks a few balloons present in the baseline. The hill-ground and ice-palace cameras sit at the OrbitControls polar limit, so their actual Y/position differs slightly from the requested custom numbers on both sides (listed above).

## Runtime measurements

Measured over three fresh browser loads per side at 1920×1080, characters enabled, using headless Edge/CDP on the same machine. Timing includes CDP polling and is intended as a comparative smoke measurement, not a benchmark. Raw samples and medians:

| Metric | Baseline `2d65f6f` | After `7f63812` | Notes |
|---|---:|---:|---|
| Boot to ready / loading veil gone (ms) | 16174.6, 15903.7, 16193.5 → **median 16174.6** | 14304.8, 13737.3, 13672.1 → **median 13737.3** | After is **-15.1%**; after-ready state has residents still loading (`hillResidents: []`), baseline has them loaded at ready. |
| Fireside trigger → both rigged residents added (ms) | n/a (loaded at startup) | 3976.8, 4114.9, 4032.3 → **median 4032.3** | Triggered immediately after ready. Current boot already starts `ensureResidents()` via initial `goTo('hill')`, so this is the remaining wait, not the full character load; combined nav→residents ≈ 17.8 s vs ≈ 16.2 s baseline. |
| Jay GLB (`jay_marshall_v6.glb`) | 29,492,320 B (28.13 MiB) | 6,781,196 B (6.47 MiB) | Served uncompressed from disk. |
| Sunghoon GLB (`sunghoon_gumball_v47.glb`) | 43,142,676 B (41.14 MiB) | 7,054,288 B (6.73 MiB) | Served uncompressed from disk. |
| Character GLB pair total | **72,634,996 B (69.27 MiB)** | **13,835,484 B (13.19 MiB)** | **-58,799,512 B (-80.95%)**. |
| JS heap after residents loaded (`performance.memory.usedJSHeapSize`) | 1061.2, 1033.1, 1031.7 MB → **median 1033.1 MB** | 1292.7, 1179.2, 1181.7 MB → **median 1181.7 MB** | Decimal MB; after is ~+148.6 MB / +14.4%. Heap includes decoded Meshopt geometry/animations and renderer resources. |
| 60-frame pacing, average frame ms | 18.61, 19.17, 20.00 → **median 19.17 ms** | 16.67, 27.78, 29.17 → **median 27.78 ms** | Noisy headless compositor timing; per-run median deltas were 16.7 ms before and 16.7 / 33.3 / 33.3 ms after (quantized vsync steps). Treat pacing as inconclusive rather than evidence of a slowdown. |

## Reproduction notes

- Baseline worktree staged with `node stage-assets.mjs` → 147/147 files present; current tree staged with `node atlas/web/stage-assets.mjs` → 153/153.
- The baseline worktree needed the ignored `node_modules` directory copied from the current tree for Three.js module imports (it is not tracked in git).
- Capture script reused `atlas/web/qa/lib/cdp.mjs` (static server + headless Edge/CDP), with an extended ready timeout for the slower baseline load.
- `metrics.json` records `generatedAt`, viewport, commit IDs, all three timing runs per side, actual per-view camera transforms, resident state, missing assets, and console/page error arrays.