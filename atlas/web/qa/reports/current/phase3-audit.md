# Phase 3 legacy repair acceptance & performance

Generated: 2026-12-24T13:17:47.125Z
Summary: **14/14 checks passed**

| Result | Check | Measurement |
|---|---|---|
| PASS | all required repair assets are loaded | 47/47 loaded; missing=none |
| PASS | manifest has no missing/failed assets | manifest=149; missing=0; failed=0 |
| PASS | Candy castle, six leaning towers, gate and wall are authored replacements | {"castle":"Phase3_CandyCastle","towers":["Phase3_CandyTowerA","Phase3_CandyTowerB","Phase3_CandyTowerC","Phase3_CandyTowerD","Phase3_CandyTowerE","Phase3_CandyTowerF"],"wall":"Phase3_CandyWallTower","gate":"Phase3_CandyGate"} |
| PASS | no generic primitive Candy houses remain; all 42 non-hero/clock lots use authored townhouses | {"total":44,"variants":0,"phase2A_D":22,"phase3E_H":20,"generic":0,"hero":"heroCandyShop","clock":"Phase2_CandyClocktower"} |
| PASS | all 24 Candy hamlet gumdrop houses replaced | total=24 authored=24 |
| PASS | all 28 cotton-candy trees replaced with authored vegetation | total=28 authored=28 |
| PASS | Ice mountain-castle, curtain wall, frozen pool jetty and floes are authored | {"mountain":"Phase3_IceMountain","wall":"Phase3_IceWallTower","jetty":"Phase3_IceJetty","floes":"Phase3"} |
| PASS | all Ice igloos, penguins and snow golems are authored models | {"igloos":"9/9","penguins":"21/21","golems":"8/8"} |
| PASS | Ice flags and wall banners replaced with authored cloth | {"flags":"12/12","banners":8} |
| PASS | Grass village well/banners are authored and every conifer uses authored firs (near master / far decimated LOD) | {"well":"Phase3_GrassWell","banners":2,"hillFirsAuthored":"184/184","iceFirsAuthored":"148/148"} |
| PASS | Grass swamp pool, dock/punt, reeds, lilies, log, boulders and willow are in-world | {"x":48.43,"z":-59.52,"assets":["Phase3_SwampDock","Phase3_SwampReeds","Phase3_SwampLilies","Phase3_GrassRockA","Phase3_GrassRockB","Phase3_SwampLog","Phase3_SwampWillow"],"dock":true,"willow":true,"poolMesh":true,"lobeMesh":true} |
| PASS | world remains interactive under real frame pacing | avg=16.81ms (59.5 fps), p50=16.7, p95=16.8, boot-to-ready≈9115ms |
| PASS | no page exceptions | [] |
| PASS | no console errors | [] |

## Live scene cost (measured after bootstrap, default overview, 1600×900 headless Edge)

- Scene graph: **22,213,778 triangles across 6,498 rendered meshes** (116 instanced mesh groups → 6,498 material draw units).
- GPU resources: 619 geometries, 261 textures; environment records 916; manifest 149.
- rAF frame pacing over 120 frames: avg **16.81 ms (59.5 fps)**, p50 16.7 ms, p95 16.8 ms, worst 33.3 ms. Boot-to-ready ≈ 9115 ms (Node launch + asset download + world build).
