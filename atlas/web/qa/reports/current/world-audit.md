# World geometry, placement, collision & navigation audit

Generated: 2026-12-22T07:30:38.785Z
URL: `http://127.0.0.1:62687/index.html?chars=1` at 1600x900 · headless Microsoft Edge via CDP

## Result

- **Environment records inspected:** 921
- **Asset manifest:** 149/149 loaded; missing: none
- **Runtime:** page exceptions 0, console errors 0
- **Colliders:** 733 player colliders + 2 curtain rings
- **Scene:** 6119 meshes, 22,061,593 triangles
- **Failure groups:** none

Physical classes: static-solid 724 · interactive 1 · decorative-non-solid 190 · walkable-surface 4 · dynamic 2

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
| Phase3_CandyBanner | 0.061 | 3.263 | 2.492 × 3.202 × 0.344 | 0 / 1.662 / -0.001 | 13 | 13986 | offset |
| Phase3_CandyCastle | 0 | 81.28 | 33.155 × 81.28 × 29.58 | 0.583 / 40.64 / -2.14 | 22 | 279826 | at base |
| Phase3_CandyCottonTreeA | 0.004 | 10.198 | 8.166 × 10.194 × 6.422 | -0.048 / 5.101 / -0.201 | 15 | 34188 | at base |
| Phase3_CandyCottonTreeB | 0.006 | 9.84 | 8.159 × 9.835 × 7.557 | -0.006 / 4.923 / 0.001 | 16 | 28978 | at base |
| Phase3_CandyCottonTreeC | 0 | 11.17 | 8.402 × 11.17 × 8.307 | -0.013 / 5.585 / 0.008 | 15 | 34484 | at base |
| Phase3_CandyGate | 0 | 45.349 | 18.59 × 45.349 × 48.019 | -5.776 / 22.674 / 0 | 18 | 170358 | at base |
| Phase3_CandyHamletA | 0 | 7.578 | 6.24 × 7.578 × 6.394 | 0 / 3.789 / -0.299 | 14 | 29986 | at base |
| Phase3_CandyHamletB | 0 | 7.722 | 6.042 × 7.722 × 6.7 | 0 / 3.861 / -0.417 | 14 | 29986 | at base |
| Phase3_CandyHouseE | 0 | 12.31 | 6.675 × 12.31 × 6.818 | 0 / 6.155 / -0.662 | 14 | 61984 | at base |
| Phase3_CandyHouseF | 0 | 12.922 | 6.38 × 12.922 × 6.543 | 0 / 6.461 / -0.36 | 13 | 61986 | at base |
| Phase3_CandyHouseG | 0 | 11.585 | 7.751 × 11.585 × 6.428 | 0 / 5.792 / -0.312 | 16 | 62983 | at base |
| Phase3_CandyHouseH | 0 | 12.36 | 7.545 × 12.36 × 6.466 | 0.177 / 6.18 / -0.278 | 21 | 62976 | at base |
| Phase3_CandyTowerA | 0 | 70.93 | 16.519 × 70.93 × 16.922 | 0 / 35.465 / -0.209 | 13 | 93326 | at base |
| Phase3_CandyTowerB | 0 | 73.39 | 17.878 × 73.39 × 17.878 | 0 / 36.695 / 0 | 16 | 93016 | at base |
| Phase3_CandyTowerC | 0 | 69.36 | 17.907 × 69.36 × 17.907 | 0 / 34.68 / 0 | 17 | 75684 | at base |
| Phase3_CandyTowerD | 0 | 58.15 | 17.993 × 58.15 × 17.993 | 0 / 29.075 / 0 | 12 | 93844 | at base |
| Phase3_CandyTowerE | 0 | 71.72 | 16.529 × 71.72 × 16.96 | 0 / 35.86 / -0.215 | 12 | 91762 | at base |
| Phase3_CandyTowerF | 0 | 56.741 | 17.958 × 56.741 × 17.958 | 0 / 28.37 / 0 | 18 | 85560 | at base |
| Phase3_CandyWallSegment | 0 | 17.963 | 9.76 × 17.963 × 4.709 | 0 / 8.981 / -0.215 | 17 | 34920 | at base |
| Phase3_CandyWallTower | 0 | 32.547 | 10.484 × 32.547 × 10.484 | 0 / 16.273 / 0 | 15 | 60924 | at base |
| Phase3_GrassBanner | -0.03 | 3.705 | 1.917 × 3.735 × 0.4 | 0.843 / 1.837 / 0.008 | 9 | 14202 | at base |
| Phase3_GrassFirA | -0.14 | 14.69 | 5.819 × 14.83 × 5.942 | 0.061 / 7.275 / -0.172 | 3 | 28554 | above base (hanging/pivot) |
| Phase3_GrassFirA_LOD | -0.102 | 14.69 | 5.614 × 14.792 × 5.764 | 0.092 / 7.294 / -0.083 | 3 | 3841 | above base (hanging/pivot) |
| Phase3_GrassFirB | -0.14 | 11.822 | 8.013 × 11.962 × 6.99 | 0.053 / 5.841 / 0.25 | 4 | 34097 | above base (hanging/pivot) |
| Phase3_GrassFirB_LOD | -0.104 | 11.802 | 7.497 × 11.906 × 6.64 | 0.063 / 5.849 / 0.253 | 4 | 6939 | above base (hanging/pivot) |
| Phase3_GrassRockA | -0.221 | 1.519 | 3.208 × 1.74 × 2.289 | -0.029 / 0.649 / -0.088 | 9 | 5768 | above base (hanging/pivot) |
| Phase3_GrassRockB | -0.176 | 2.281 | 2.814 × 2.458 × 2.208 | 0.048 / 1.052 / 0.007 | 9 | 5232 | above base (hanging/pivot) |
| Phase3_GrassWell | -0.034 | 6.479 | 6.18 × 6.513 × 5.857 | 0 / 3.223 / -0.086 | 24 | 48250 | at base |
| Phase3_IceBanner | 0.812 | 4.755 | 3.137 × 3.943 × 0.892 | 0 / 2.784 / -0.325 | 14 | 9976 | offset |
| Phase3_IceFlag | -0.05 | 5.38 | 2.878 × 5.43 × 1.204 | 0.821 / 2.665 / 0.043 | 17 | 9024 | at base |
| Phase3_IceFloeA | -0.075 | 0.572 | 5.368 × 0.647 × 5.03 | 0.104 / 0.249 / 0.069 | 2 | 5226 | above base (hanging/pivot) |
| Phase3_IceFloeB | -0.166 | 0.881 | 6.892 × 1.047 × 5.858 | 0.074 / 0.357 / -0.072 | 2 | 6951 | above base (hanging/pivot) |
| Phase3_IceGolem | 0 | 3.504 | 3.986 × 3.504 × 2.18 | 0.034 / 1.752 / -0.033 | 15 | 11864 | at base |
| Phase3_IceGolemB | 0 | 3.45 | 3.877 × 3.45 × 2.291 | -0.099 / 1.725 / -0.016 | 18 | 11352 | at base |
| Phase3_IceIglooA | -0.07 | 4.713 | 6.659 × 4.783 × 7.75 | -0.027 / 2.321 / -0.464 | 15 | 15040 | above base (hanging/pivot) |
| Phase3_IceIglooB | -0.07 | 4.968 | 9.804 × 5.038 × 9.046 | -0.431 / 2.449 / -0.483 | 31 | 26962 | above base (hanging/pivot) |
| Phase3_IceIglooC | -0.102 | 5.34 | 6.758 × 5.442 × 7.738 | -0.001 / 2.619 / -0.454 | 14 | 17054 | above base (hanging/pivot) |
| Phase3_IceJetty | -3.744 | 3.94 | 63.998 × 7.684 × 6.007 | 0 / 0.098 / 0.007 | 6 | 96102 | above base (hanging/pivot) |
| Phase3_IceMountain | -0.185 | 114.704 | 92.027 × 114.889 × 89.627 | -2.709 / 57.26 / -1.529 | 18 | 228012 | above base (hanging/pivot) |
| Phase3_IcePenguinA | 0 | 1.316 | 0.91 × 1.316 × 0.925 | 0.012 / 0.658 / -0.001 | 20 | 7840 | at base |
| Phase3_IcePenguinB | 0.004 | 1.262 | 1.184 × 1.258 × 0.916 | 0.084 / 0.633 / -0.002 | 17 | 7064 | at base |
| Phase3_IcePenguinC | 0 | 2 | 1.091 × 2 × 1.21 | 0.048 / 1 / -0.148 | 28 | 7824 | at base |
| Phase3_IceWallSegment | -0.797 | 22.7 | 11.635 × 23.497 × 8.236 | -0.002 / 10.951 / 0.018 | 13 | 34970 | above base (hanging/pivot) |
| Phase3_IceWallTower | -0.028 | 32.838 | 15.36 × 32.866 × 16.416 | 0.113 / 16.405 / -1.376 | 16 | 64060 | at base |
| Phase3_SwampDock | -0.422 | 1.549 | 6.25 × 1.971 × 3.577 | 0 / 0.564 / -0.789 | 11 | 32136 | above base (hanging/pivot) |
| Phase3_SwampLilies | -0.019 | 0.321 | 2.819 × 0.34 × 2.606 | -0.043 / 0.151 / -0.023 | 18 | 8358 | at base |
| Phase3_SwampLog | -0.025 | 1.172 | 3.684 × 1.197 × 1.46 | -0.218 / 0.574 / -0.058 | 17 | 13780 | at base |
| Phase3_SwampReeds | 0 | 1.803 | 1.65 × 1.803 × 1.601 | -0.12 / 0.902 / -0.03 | 12 | 3714 | at base |
| Phase3_SwampWillow | -0.195 | 10.345 | 13.836 × 10.54 × 13.019 | 0.598 / 5.075 / 0.078 | 3 | 34058 | above base (hanging/pivot) |
| Phase4_CandyLollipopTreeA | -0.016 | 14.571 | 10.653 × 14.587 × 5.993 | 0.055 / 7.278 / -0.462 | 9 | 35990 | at base |
| Phase4_CandyLollipopTreeB | -0.023 | 13.562 | 8.94 × 13.585 × 6.603 | 0.614 / 6.769 / -1.032 | 12 | 35988 | at base |
| Phase4_CandyLollipopTreeC | -0.028 | 16.26 | 11.088 × 16.288 × 4.386 | -0.059 / 8.116 / 0.038 | 8 | 36992 | at base |
| Phase4_CandyRockCandyA | -8.6 | 44.831 | 47.472 × 53.431 × 35.613 | -0.232 / 18.116 / -0.353 | 21 | 18330 | above base (hanging/pivot) |
| Phase4_CandyRockCandyB | -8.6 | 52.998 | 45.729 × 61.598 × 33.535 | -0.578 / 22.199 / 0.915 | 24 | 19068 | above base (hanging/pivot) |
| Phase4_CandyRockCandyC | -8.2 | 59.252 | 37.491 × 67.452 × 28.031 | 0.023 / 25.526 / -0.707 | 28 | 17404 | above base (hanging/pivot) |
| Phase4_HorizonRangeA | -30 | 286 | 937.686 × 316 × 501.67 | 11.157 / 128 / -14.165 | 2 | 41038 | above base (hanging/pivot) |
| Phase4_HorizonRangeB | -30 | 232 | 1247.306 × 262 × 518.771 | 6.347 / 101 / -0.615 | 2 | 43238 | above base (hanging/pivot) |
| Phase4_HorizonRangeC | -30 | 262 | 857.969 × 292 × 526.314 | 11.015 / 116 / -1.843 | 2 | 39422 | above base (hanging/pivot) |
| Phase4_IceDeadTree | -0.237 | 9.259 | 7.066 × 9.497 × 6.68 | 1.552 / 4.511 / -0.132 | 3 | 21047 | above base (hanging/pivot) |
| Phase4_IceMarshReedA | -0.073 | 2.001 | 1.575 × 2.074 × 1.436 | -0.083 / 0.964 / -0.02 | 5 | 8891 | above base (hanging/pivot) |
| Phase4_IceMarshReedB | -0.074 | 1.606 | 1.487 × 1.68 × 1.22 | 0.008 / 0.766 / -0.056 | 5 | 7120 | above base (hanging/pivot) |
| Phase4_IcePoolIceSheet | -1.825 | 0.357 | 125.02 × 2.182 × 100.844 | -0.236 / -0.734 / 0.118 | 9 | 63921 | above base (hanging/pivot) |
| Phase4_IcePoolShoreA | -0.104 | 1.257 | 8.96 × 1.361 × 4.96 | -0.147 / 0.577 / -0.115 | 5 | 12054 | above base (hanging/pivot) |
| Phase4_IcePoolShoreB | -0.104 | 1.785 | 8.96 × 1.889 × 4.96 | -0.056 / 0.841 / -0.13 | 5 | 12068 | above base (hanging/pivot) |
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

Legacy manifest models not instantiated in this build: Phase2_CandyPlanter, Phase3_CandyBanner, Phase3_CandyWallSegment, Phase3_GrassRockA, Phase3_GrassRockB, Phase3_IceFloeA, Phase3_IceFloeB, Phase3_IceWallSegment, Phase3_SwampLilies, Phase3_SwampLog, Phase3_SwampReeds, Phase4_HorizonRangeA, Phase4_HorizonRangeB, Phase4_HorizonRangeC, Phase4_IceDeadTree, Phase4_IceMarshReedA, Phase4_IceMarshReedB, Phase4_IcePoolShoreA, Phase4_IcePoolShoreB, bench, rockLarge, rockSmall, snowTreeA, snowTreeB, pine, pine1, pine2, pine3, flag.

## 2. Grounding and support

- Terrain-seated records checked with dense footprint sampling: **804** (804 pass / 0 fail).
- Cottage foundations checked: **9** — failures: 0.
- Asset-surface items (market food / log-top breakfast): **26** checked — failures: 0.
- Wall-mounted hanging lanterns: failures: 0.

## 3. Collider integrity

- Collider issues: 0; static solids with a collider: 722/724; interactive with a collider: 1/1; missing: 0; footprint/height mismatches: 0.

## 4. Unintended object intersections

- Solid-vs-solid overlaps: **0**; decorative overlaps: 2.
  - soft: ice-hanging-lantern × ice-wall-banner @ -573.06,226.26
  - soft: ice-hanging-lantern × ice-wall-banner @ -366.94,153.74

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
| firepit | 1 | 69,236 | [-19.3,22.6,-29.4] | [-12.5,27.8,-22.7] |
| candy-castle | 1 | 279,826 | [438.1,30.3,-342.2] | [467.6,111.6,-309] |
| candy-tower | 6 | 533,192 | [409.9,30.3,-354.1] | [432.3,100.7,-331.9] |
| candy-wall | 1 | 2,416,164 | [357.7,30,-421.9] | [552.2,62.6,-229.5] |
| candy-floor | 1 | 6,588 | [357,30,-421] | [551,30.3,-229] |
| ice-mountain | 1 | 228,012 | [-532.7,20.8,137.7] | [-440.7,135.7,227.3] |
| ice-stair | 1 | 27,300 | [-458,19.8,179] | [-373.8,62.6,189] |
| ice-lake | 1 | 63,921 | [-377.7,19.3,47.7] | [-252.7,21.5,148.5] |
| ice-jetty | 1 | 96,102 | [-377.5,17.3,127] | [-313.5,24.9,133] |
| ice-wall | 1 | 2,383,220 | [-583.6,20.2,76.4] | [-361.9,53.9,303.6] |
| candy-gate | 1 | 170,358 | [339.9,30.2,-349] | [358.5,75.5,-301] |
| ice-gatehouse | 1 | 206,964 | [-367.5,19.3,164.5] | [-350,74,214] |

## Failure groups

No automated failures.
