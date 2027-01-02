# Phase 3 legacy repair acceptance & performance

Generated: 2027-01-02T04:34:19.064Z
Summary: **13/14 checks passed**

| Result | Check | Measurement |
|---|---|---|
| PASS | all required repair assets are loaded | 47/47 loaded; missing=none |
| PASS | manifest has no missing/failed assets | manifest=147; missing=0; failed=0 |
| PASS | Candy castle, six leaning towers, gate and wall are authored replacements | {"castle":"Phase3_CandyCastle","towers":["Phase3_CandyTowerA","Phase3_CandyTowerB","Phase3_CandyTowerC","Phase3_CandyTowerD","Phase3_CandyTowerE","Phase3_CandyTowerF"],"wall":"Phase3_CandyWallTower","gate":"Phase3_CandyGate"} |
| PASS | no generic primitive Candy houses remain; all 42 non-hero/clock lots use authored townhouses | {"total":44,"variants":0,"phase2A_D":22,"phase3E_H":20,"generic":0,"hero":"heroCandyShop","clock":"Phase2_CandyClocktower"} |
| PASS | all 24 Candy hamlet gumdrop houses replaced | total=24 authored=24 |
| PASS | all 28 cotton-candy trees replaced with authored vegetation | total=28 authored=28 |
| PASS | Ice mountain-castle, curtain wall, frozen pool jetty and floes are authored | {"mountain":"Phase3_IceMountain","wall":"Phase3_IceWallTower","jetty":"Phase3_IceJetty","floes":"Phase3"} |
| PASS | all Ice igloos, penguins and snow golems are authored models | {"igloos":"9/9","penguins":"21/21","golems":"8/8"} |
| PASS | Ice flags and wall banners replaced with authored cloth | {"flags":"12/12","banners":8} |
| PASS | Grass village well/banners are authored and every conifer uses authored firs (near master / far decimated LOD) | {"well":"Phase3_GrassWell","banners":2,"hillFirsAuthored":"184/184","iceFirsAuthored":"148/148"} |
| PASS | Grass swamp pool, dock/punt, reeds, lilies, log, boulders and willow are in-world | {"x":48.43,"z":-59.52,"assets":["Phase3_SwampDock","Phase3_SwampReeds","Phase3_SwampLilies","Phase3_GrassRockA","Phase3_GrassRockB","Phase3_SwampLog","Phase3_SwampWillow"],"dock":true,"willow":true,"poolMesh":true,"lobeMesh":true} |
| FAIL | world remains interactive under real frame pacing | avg=64.31ms (15.5 fps), p50=66.6, p95=100.1, boot-to-ready≈13930ms |
| PASS | no page exceptions | [] |
| PASS | no console errors | [] |

## Live scene cost (measured after bootstrap, default overview, 1600×900 headless Edge)

- Scene graph: **34,369,111 triangles across 5,100 rendered meshes** (145 instanced mesh groups → 5,100 material draw units).
- GPU resources: 549 geometries, 307 textures; environment records 916; manifest 147.
- rAF frame pacing over 120 frames: avg **64.31 ms (15.5 fps)**, p50 66.6 ms, p95 100.1 ms, worst 500.1 ms. Boot-to-ready ≈ 13930 ms (Node launch + asset download + world build).
