# Treehouse reference lock (hill-a)

Primary source: `visual-direction/frames/world-hill.jpg` (2000 × 1125).
Secondary: `visual-direction/frames/alt-hill.jpg`.
The treehouse was rebuilt as `atlas/assets/models/treehouse_hero.glb` from
`tools/baku_treehouse_hero.js` against the measurements below.

## Files

| File | Purpose |
|---|---|
| `hill-a-grid.png` | Source with 100 px grid used for measurements |
| `hill-a-treehouse-crop.png` | Full treehouse crop |
| `hill-a-house-2x.png` | House/gable/door/bay close study |
| `hill-a-stairs-2x.png` | Switchback stair, both landings, trunk |
| `hill-a-bridge-lookout-2x.png` | Right bough, bridge, lookout hut |
| `flow-treehouse-derived-1.png` | Flow attempt 1 — **rejected** (mirrored, redesigned) |
| `flow-treehouse-derived-2.png` | Flow attempt 2 — **rejected** (still mirrored, different house) |

Both Flow attempts were generated from `world-hill.jpg` as an image reference
in the existing Flow project (`39dc0565-1c57-48c8-a7ef-ac21af8cae2d`). Google
Flow consistently mirrored the layout (lookout moved to the left) and
redesigned the gables/stair, so they are kept as evidence and are **not** used
as geometry locks. Unseen right/back surfaces were derived conservatively from
the visible construction instead, and are labelled as derived in the README.

## Landmark coordinates in `world-hill.jpg`

| Landmark | px (x, y) |
|---|---|
| Trunk base / root centre | ≈ (650, 900) |
| Trunk centre at balcony height | ≈ (720, 500) |
| Left gable ridge peak | ≈ (470, 160) |
| Right gable ridge peak | ≈ (900, 150) |
| Left roof eave (outer) | ≈ (390, 310) |
| Right wing roof edge | ≈ (1050, 380) |
| Balcony left end | ≈ (420, 470) |
| Balcony right end / bridge start | ≈ (900, 430) |
| Bridge far end / lookout platform | ≈ (1280, 300) |
| Lookout hut centre / roof peak | ≈ (1370, 230) / (1350, 140) |
| Lower stair ground base | ≈ (1040, 870) |
| Landing 1 (right) | ≈ (850, 720) |
| Landing 2 (left) | ≈ (520, 585) |
| Balcony stair top | ≈ (720, 480) |
| Bay window | ≈ (480, 370) |
| Red front door | ≈ (830, 360) |
| Firepit / chairs / log | ≈ (1320, 920) / (1100, 900), (1460, 880) / (1490, 990) |
| Horizon / sun | y ≈ 620 / (1600, 520) |

## Ratios used in the hero model

| Measure | Source ratio | Model (m) |
|---|---|---|
| House width / trunk base diameter | house ≈ 640 px; trunk ≈ 270 px → 2.4× | house 9.9 m (with wing), trunk base 5.1 m |
| House height above balcony / house width | ≈ 320 / 640 = 0.50 | ridge 4.8 m above deck / 8.2 m main body |
| Trunk behind house | 55–60 % across main body | trunk at 0, main house −5.2 … +3.0 |
| Stair rise / balcony height | ≈ 400 px | 3 flights + 2 landings, 0 → 4.30 m |
| Bridge span / main house width | ≈ 450 / 640 = 0.70 | 5.6 m / 8.2 m |
| Lookout platform to trunk centre | ≈ 580 px | 9.4 m |
| Bay window to left edge | ≈ 80 px | 0.8 m |
| Door in right gable | right of gable centre | x = 0.30 (local), gable centre 0.80 |

## Faithful-build checks

- Camera: source-like 3/4 front-left; model previews in `renders/pass6/hero-front4.png`,
  `hero-right4.png`, `hero-close.png`.
- In-game: `renders/pass6game/walk3.png` (spawn), `fort.png`, `orbit.png`,
  `door.png`, `bridge.png`, `lookout.png`, `stairs.png`.
- Known deviations still open: lookout is somewhat larger than the source;
  roof is not flared/bell-cast; the source's small leaf clusters on the left
  branch are supplied by the game's leaf-card canopy rather than modelled.
