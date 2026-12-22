# World geometry, placement, collision & navigation audit

Generated: 2026-12-22T04:21:46.217Z
URL: `http://127.0.0.1:61151/index.html?chars=1` at 1600x900 · headless Microsoft Edge via CDP

## Result

- **Environment records inspected:** 905
- **Asset manifest:** 85/85 loaded; missing: none
- **Runtime:** page exceptions 0, console errors 0
- **Colliders:** 725 player colliders + 2 curtain rings
- **Scene:** 3980 meshes, 7,355,209 triangles
- **Failure groups:** none

Physical classes: static-solid 716 · interactive 1 · decorative-non-solid 182 · walkable-surface 4 · dynamic 2

## 1. Asset bounds, pivots and missing assets

| Asset | Local min Y | Local max Y | Size X×Y×Z | Pivot-to-center X/Y/Z | Meshes | Tris | Origin |
|---|---:|---:|---|---|---:|---:|---|
| treehouse | -0.344 | 16.038 | 18.236 × 16.381 × 12.9 | 3.637 / 7.847 / 1.575 | 27 | 10421 | above base (hanging/pivot) |
| jay | -0.006 | 1.798 | 0.964 × 1.804 × 0.449 | 0.108 / 0.896 / 0.095 | 36 | 11390 | at base |
| sunghoon | -0.006 | 1.88 | 0.844 × 1.886 × 0.468 | 0.07 / 0.937 / 0.046 | 41 | 13126 | at base |
| gnarled | -0.288 | 9.103 | 4.996 × 9.391 × 4.144 | 0.521 / 4.408 / 0.22 | 5 | 2052 | above base (hanging/pivot) |
| heroCottage | -4.25 | 10.33 | 8.737 × 14.58 × 9.913 | -0.027 / 3.04 / -0.547 | 24 | 150673 | above base (hanging/pivot) |
| heroCandyShop | -0.25 | 18.62 | 9.156 × 18.87 × 8.02 | -0.301 / 9.185 / -0.125 | 23 | 380995 | above base (hanging/pivot) |
| heroIceGate | -1.725 | 53.01 | 17.505 × 54.735 × 49.451 | -0.74 / 25.643 / -0.774 | 13 | 206964 | above base (hanging/pivot) |
| Phase2_GrassInn | -0.17 | 11.47 | 10.11 × 11.64 × 10.274 | 0 / 5.65 / -0.938 | 24 | 129042 | above base (hanging/pivot) |
| Phase2_Apothecary | -0.18 | 10.099 | 7.817 × 10.279 × 8.917 | -0.054 / 4.959 / -0.646 | 26 | 128436 | above base (hanging/pivot) |
| Phase2_GrassBridge | -0.189 | 2.411 | 16.82 × 2.6 × 4.13 | 0 / 1.111 / 0 | 11 | 74708 | above base (hanging/pivot) |
| Phase2_GrassTreeOak | -0.239 | 12.152 | 16.923 × 12.391 × 16.02 | -0.596 / 5.956 / 1.101 | 4 | 34702 | above base (hanging/pivot) |
| Phase2_GrassTreeBirch | -0.215 | 12.838 | 9.867 × 13.053 × 8.913 | 0.544 / 6.312 / -0.146 | 4 | 28152 | above base (hanging/pivot) |
| Phase2_GrassTreePine | -0.238 | 16.092 | 8.477 × 16.33 × 8.999 | 0.3 / 7.927 / -0.565 | 3 | 34348 | above base (hanging/pivot) |
| Phase2_GrassTreeWillow | -0.259 | 11.269 | 13.105 × 11.528 × 12.753 | 2.927 / 5.505 / -0.585 | 4 | 28268 | above base (hanging/pivot) |
| Phase2_GrassCottageA | -4.35 | 8.936 | 7.826 × 13.286 × 8.949 | -0.158 / 2.293 / -0.958 | 17 | 50348 | above base (hanging/pivot) |
| Phase2_GrassCottageB | -4.35 | 8.368 | 8.134 × 12.718 × 8.057 | -0.326 / 2.009 / -0.939 | 16 | 51716 | above base (hanging/pivot) |
| Phase2_GrassCottageC | -4.35 | 9.502 | 8.696 × 13.852 × 8.696 | 0.198 / 2.576 / -1.023 | 15 | 54794 | above base (hanging/pivot) |
| Phase2_GrassCottageD | -4.35 | 8.311 | 7.085 × 12.661 × 8.172 | 0.04 / 1.98 / -1.02 | 16 | 49348 | above base (hanging/pivot) |
| Phase2_CandyFountain | 0 | 7.575 | 6.481 × 7.575 × 6.481 | 0 / 3.787 / 0 | 26 | 150888 | at base |
| Phase2_CandyClocktower | 0 | 23.675 | 10.016 × 23.675 × 9.15 | -0.045 / 11.837 / -1.035 | 35 | 219638 | at base |
| Phase2_CandyCarriage | -0.021 | 3.335 | 2.488 × 3.356 × 4.891 | 0 / 1.657 / -0.142 | 29 | 115500 | at base |
| Phase2_CandyLamp | 0 | 5.12 | 1.039 × 5.12 × 1.039 | 0 / 2.56 / 0 | 14 | 16984 | at base |
| Phase2_CandySignpost | 0 | 3.166 | 1.18 × 3.166 × 0.677 | 0 / 1.583 / 0 | 16 | 17440 | at base |
| Phase2_CandyBench | 0.009 | 1.399 | 1.763 × 1.39 × 0.854 | 0 / 0.704 / 0.022 | 11 | 17610 | at base |
| Phase2_CandyDisplayCart | 0.007 | 2.123 | 1.585 × 2.117 × 1.306 | 0 / 1.065 / 0.01 | 23 | 17916 | at base |
| Phase2_CandyBollard | 0 | 1.222 | 0.52 × 1.222 × 0.501 | 0 / 0.611 / 0 | 9 | 7732 | at base |
| Phase2_CandyPlanter | 0.009 | 1.965 | 0.855 × 1.957 × 0.851 | -0.006 / 0.987 / -0.01 | 17 | 17610 | at base |
| Phase2_CandyTownhouseA | -0.27 | 11.68 | 7.42 × 11.95 × 7.845 | 0 / 5.705 / -0.35 | 16 | 60684 | above base (hanging/pivot) |
| Phase2_CandyTownhouseB | -0.27 | 12.12 | 7.807 × 12.39 × 8.145 | 0.033 / 5.925 / -0.493 | 12 | 68099 | above base (hanging/pivot) |
| Phase2_CandyTownhouseC | -0.27 | 12.453 | 7.82 × 12.723 × 7.954 | 0.039 / 6.092 / -0.178 | 17 | 67178 | above base (hanging/pivot) |
| Phase2_CandyTownhouseD | -0.27 | 10.84 | 7.94 × 11.11 × 7.745 | 0 / 5.285 / -0.303 | 18 | 68843 | above base (hanging/pivot) |
| Phase2_IcePalace | 0 | 35.889 | 21.16 × 35.889 × 14.995 | -0.48 / 17.945 / -1.372 | 16 | 201808 | at base |
| Phase2_IceBridge | 0 | 8.519 | 16.274 × 8.519 × 5.197 | 0.015 / 4.259 / -0.004 | 11 | 86454 | at base |
| Phase2_IcePavilion | 0 | 5.67 | 4.727 × 5.67 × 4.875 | -0.011 / 2.835 / -0.123 | 10 | 35640 | at base |
| Phase2_IceLantern | -0.05 | 4.311 | 2.213 × 4.361 × 2.182 | -0.005 / 2.131 / -0.018 | 10 | 11776 | at base |
| Phase2_IceMonumentObelisk | -0.05 | 5.394 | 3.316 × 5.444 × 3.415 | 0 / 2.672 / 0.006 | 9 | 10670 | at base |
| Phase2_IceStatueOwl | -0.001 | 3.636 | 3.963 × 3.637 × 3.521 | 0.026 / 1.817 / 0.04 | 9 | 13936 | at base |
| Phase2_IceStatueSentinel | -0.05 | 6.867 | 6.037 × 6.917 × 6.037 | 0 / 3.409 / 0 | 11 | 11068 | at base |
| Phase2_IceCrystalArch | -0.129 | 8.19 | 12.437 × 8.319 × 3.993 | -0.01 / 4.031 / -0.111 | 6 | 9438 | above base (hanging/pivot) |
| Phase2_IceCrystalCluster | -0.153 | 3.17 | 4.116 × 3.323 × 3.749 | 0.001 / 1.509 / -0.085 | 6 | 7568 | above base (hanging/pivot) |
| Phase2_IceCrystalSpireA | -0.124 | 10.897 | 8.325 × 11.021 × 6.006 | 0.209 / 5.386 / 0.501 | 7 | 7812 | above base (hanging/pivot) |
| Phase2_IceCrystalSpireB | -0.075 | 6.257 | 11.629 × 6.332 × 3.847 | -0.081 / 3.091 / 0.069 | 6 | 5519 | above base (hanging/pivot) |
| Phase2_IceGeode | -0.156 | 3.505 | 4.535 × 3.661 × 3.786 | 0 / 1.675 / -0.163 | 6 | 12400 | above base (hanging/pivot) |
| cart | 0 | 0.536 | 0.893 × 0.536 × 1.34 | 0 / 0.268 / 0.025 | 3 | 608 | at base |
| cartHigh | 0 | 0.861 | 0.893 × 0.861 × 1.39 | 0 / 0.43 / 0.05 | 3 | 1028 | at base |
| stall | 0 | 0.366 | 0.65 × 0.366 × 1 | 0 / 0.183 / 0 | 1 | 106 | at base |
| stallRed | 0 | 1.237 | 1 × 1.237 × 1 | 0 / 0.618 / 0 | 1 | 270 | at base |
| stallGreen | 0 | 1.237 | 1 × 1.237 × 1 | 0 / 0.618 / 0 | 1 | 322 | at base |
| bench | 0 | 1.02 | 0.998 × 1.02 × 1.326 | -0.028 / 0.51 / -0.122 | 1 | 128 | at base |
| lantern | 0 | 1.556 | 0.216 × 1.556 × 0.224 | 0 / 0.778 / 0 | 1 | 158 | at base |
| rockLarge | 0 | 1.163 | 1.67 × 1.163 × 1.549 | -0.036 / 0.581 / 0.05 | 1 | 200 | at base |
| rockSmall | 0 | 1.02 | 0.998 × 1.02 × 1.326 | -0.028 / 0.51 / -0.122 | 1 | 128 | at base |
| cake | 0 | 0.273 | 0.639 × 0.273 × 0.639 | 0 / 0.137 / 0 | 6 | 750 | at base |
| cupcake | 0 | 0.424 | 0.355 × 0.424 × 0.308 | 0 / 0.212 / 0 | 3 | 204 | at base |
| candyBar | 0 | 0.065 | 0.292 × 0.065 × 0.075 | 0 / 0.033 / 0 | 1 | 72 | at base |
| iceCream | 0 | 0.463 | 0.235 × 0.463 × 0.272 | 0 / 0.232 / 0 | 2 | 80 | at base |
| cookie | 0 | 0.05 | 0.22 × 0.05 × 0.19 | 0 / 0.025 / 0 | 1 | 68 | at base |
| pie | 0 | 0.15 | 0.95 × 0.15 × 0.95 | 0 / 0.075 / 0 | 1 | 292 | at base |
| pancakes | 0 | 0.122 | 0.436 × 0.122 × 0.504 | -0.015 / 0.061 / 0 | 5 | 512 | at base |
| mug | 0 | 0.273 | 0.344 × 0.273 × 0.285 | 0.048 / 0.137 / 0 | 1 | 232 | at base |
| barrel | 0 | 0.679 | 0.76 × 0.679 × 0.679 | 0 / 0.339 / 0 | 1 | 308 | at base |
| apple | 0 | 0.191 | 0.196 × 0.191 × 0.196 | 0 / 0.095 / 0 | 1 | 136 | at base |
| caneRed | 0 | 0.452 | 0.298 × 0.452 × 0.1 | 0 / 0.226 / 0 | 1 | 84 | at base |
| caneGreen | 0 | 0.452 | 0.298 × 0.452 × 0.1 | -0.1 / 0.226 / 0 | 1 | 84 | at base |
| gingerMan | 0 | 0.376 | 0.339 × 0.376 × 0.08 | 0 / 0.188 / 0.014 | 1 | 160 | at base |
| gingerWoman | 0 | 0.397 | 0.339 × 0.397 × 0.124 | 0 / 0.199 / 0.007 | 2 | 220 | at base |
| snowTreeA | 0 | 1.92 | 1.19 × 1.92 × 1.19 | 0 / 0.96 / 0 | 1 | 378 | at base |
| snowTreeB | 0 | 1.97 | 1.249 × 1.97 × 1.249 | 0 / 0.985 / 0 | 1 | 374 | at base |
| snowman | 0 | 1.064 | 1.103 × 1.064 × 0.688 | 0 / 0.532 / 0 | 1 | 446 | at base |
| snowPile | 0 | 0.2 | 0.993 × 0.2 × 1.114 | 0 / 0.1 / 0 | 1 | 132 | at base |
| hollyBench | 0 | 0.731 | 1.121 × 0.731 × 0.632 | 0 / 0.365 / 0 | 1 | 160 | at base |
| lanternHang | -0.567 | 0.1 | 0.425 × 0.667 × 0.416 | 0 / -0.234 / 0.208 | 1 | 152 | above base (hanging/pivot) |
| pine | 0 | 2.973 | 1.023 × 2.973 × 1.023 | 0 / 1.486 / 0 | 1 | 200 | at base |
| pine1 | 0 | 2.413 | 1.023 × 2.413 × 1.023 | 0 / 1.206 / 0 | 1 | 168 | at base |
| pine2 | 0 | 2.413 | 1.023 × 2.413 × 1.023 | 0 / 1.206 / 0 | 1 | 178 | at base |
| pine3 | 0 | 2.751 | 1.019 × 2.751 × 1.019 | 0 / 1.375 / 0 | 1 | 126 | at base |
| logStack | -0.05 | 0.296 | 0.425 × 0.346 × 0.71 | -0.012 / 0.123 / 0 | 2 | 184 | at base |
| logLarge | -0.05 | 0.367 | 1 × 0.417 × 0.549 | 0 / 0.158 / 0.022 | 2 | 96 | at base |
| mushRed | -0.05 | 0.2 | 0.27 × 0.25 × 0.254 | -0.002 / 0.075 / 0.015 | 2 | 144 | at base |
| flowerRed | -0.05 | 0.242 | 0.159 × 0.292 × 0.181 | -0.025 / 0.096 / 0 | 2 | 76 | at base |
| flowerYel | -0.05 | 0.143 | 0.159 × 0.193 × 0.181 | -0.025 / 0.046 / 0 | 2 | 76 | at base |
| campfire | -0.05 | 0.013 | 0.292 × 0.063 × 0.292 | 0 / -0.019 / 0 | 2 | 112 | at base |
| canoe | -0.05 | 0.133 | 0.3 × 0.182 × 1.15 | 0 / 0.041 / 0 | 2 | 200 | at base |
| flag | 0 | 0.866 | 0.106 × 0.866 × 0.432 | 0 / 0.433 / -0.163 | 1 | 144 | at base |
| rocksBig | 0 | 0.5 | 1.201 × 0.5 × 1.348 | 0 / 0.25 / 0 | 1 | 150 | at base |

Legacy manifest models not instantiated in this build: Phase2_CandyPlanter, bench, rockLarge, rockSmall, snowTreeA, snowTreeB, pine, pine1, pine2, pine3.

## 2. Grounding and support

- Terrain-seated records checked with dense footprint sampling: **796** (796 pass / 0 fail).
- Cottage foundations checked: **9** — failures: 0.
- Asset-surface items (market food / log-top breakfast): **26** checked — failures: 0.
- Wall-mounted hanging lanterns: failures: 0.

## 3. Collider integrity

- Collider issues: 0; static solids with a collider: 714/716; interactive with a collider: 1/1; missing: 0; footprint/height mismatches: 0.

## 4. Unintended object intersections

- Solid-vs-solid overlaps: **0**; decorative overlaps: 0.

## 5. Navigation

- Trail samples tested: 2703; blocked: 0.
  - Hill to Candy gate: 1557 points over 615.5 m, blocked 0
  - Hill to Ice gate: 1146 points over 450.2 m, blocked 0
- Candy gate opening: 35 probes, blocked 0
- Ice gate opening: 25 probes, blocked 0
- Candy main street (gate -> castle forecourt): 93 probes, blocked 0
- Registered walkable surfaces: 37; failed samples: 0.
  - treehouse:stair-A (ramp): 7 samples, failed 0
  - treehouse:stair-B (ramp): 7 samples, failed 0
  - treehouse:stair-C (ramp): 7 samples, failed 0
  - treehouse:balcony (platform): 7 samples, failed 0
  - treehouse:bridge (rope-bridge): 7 samples, failed 0
  - treehouse:lookout (platform): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg0 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg1 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg2 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg3 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg4 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg5 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg6 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg7 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg8 (ramp): 7 samples, failed 0
  - phase2:Phase2_GrassBridge:seg9 (ramp): 7 samples, failed 0
  - candy:floor (tiered-floor): 7 samples, failed 0
  - ice:lake (frozen-ellipse): 6 samples, failed 0
  - ice:jetty (piled-jetty): 5 samples, failed 0
  - ice:stair-ramp (ramp): 21 samples, failed 0
  - ice:stair-landing (platform): 5 samples, failed 0
  - phase2:Phase2_IceBridge:seg0 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg1 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg2 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg3 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg4 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg5 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg6 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg7 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg8 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg9 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg10 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg11 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg12 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg13 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg14 (ramp): 7 samples, failed 0
  - phase2:Phase2_IceBridge:seg15 (ramp): 7 samples, failed 0

## 6. Hero geometry presence

| Hero kind | Records | Triangles | Bounds min | Bounds max |
|---|---:|---:|---|---|
| treehouse | 1 | 10,421 | [-11.5,27.7,-11.7] | [24.9,58.9,17.3] |
| firepit | 1 | 8,660 | [-19.4,22.2,-29.4] | [-12.6,27.8,-22.6] |
| candy-castle | 1 | 99,312 | [424,30.3,-356] | [486,154.8,-294] |
| candy-tower | 6 | 81,984 | [410.2,30.3,-354.4] | [442.9,162,-332.2] |
| candy-wall | 1 | 80,412 | [362.1,30,-423.2] | [553.2,62.4,-226.8] |
| candy-floor | 1 | 6,588 | [357,30,-421] | [551,30.3,-229] |
| ice-mountain | 1 | 4,140 | [-528.5,21,136.1] | [-436.4,118,235.8] |
| ice-stair | 1 | 27,300 | [-458,19.8,179] | [-373.8,62.6,189] |
| ice-lake | 1 | 192 | [-381,19.1,44] | [-249,21.1,152] |
| ice-jetty | 1 | 4,752 | [-377.8,20.3,127] | [-312.8,21.7,133] |
| ice-wall | 1 | 24,564 | [-578.9,21,80.9] | [-364.3,53.5,299.1] |
| candy-gate | 1 | 17,568 | [334,30,-353.4] | [357.6,81.6,-296.6] |
| ice-gatehouse | 1 | 206,964 | [-367.5,19.3,164.5] | [-350,74,214] |

## Failure groups

No automated failures.
