# Phase 4 follow-up repair acceptance & performance

Generated: 2027-01-02T06:35:03.350Z
Summary: **11/11 checks passed**

| Result | Check | Measurement |
|---|---|---|
| PASS | all 15 Phase 4 repair assets are loaded | missing=none |
| PASS | manifest has no missing/failed assets | manifest=147; missing=0; failed=0 |
| PASS | horizon uses 32 authored grounded mountain-range instances (18 near +14 far), old cones not referenced | {"present":true,"rangeCount":32,"nearRing":18,"farRing":14,"keys":["Phase4_HorizonRangeA","Phase4_HorizonRangeB","Phase4_HorizonRangeC"]} |
| PASS | all Candy avenue lollipop trees use authored A/B/C designs (no primitive pole trees) | {"total":11,"authored":11,"keys":["Phase4_CandyLollipopTreeA","Phase4_CandyLollipopTreeB","Phase4_CandyLollipopTreeC"],"bad":0} |
| PASS | all 12 Rock Candy ridge formations use authored multi-peak crystal mountains | {"total":12,"authored":12,"keys":["Phase4_CandyRockCandyA","Phase4_CandyRockCandyB","Phase4_CandyRockCandyC"],"bad":0} |
| PASS | Ice pool is the authored frozen-marsh sheet, not the flat cylinder lake | key=Phase4_IcePoolIceSheet spanY=2.18 minY=19.31 maxY=21.5 |
| PASS | Ice pool has a carved basin under the sheet and animated living-water leads | centerTerrain=19.50 (shelf 21.00), waterLiveMeshes=1 |
| PASS | Ice marsh dressing present (shore banks, frozen reeds, dead-tree snags) | dressingChildren=72 |
| PASS | world remains interactive under real frame pacing | avg=16.81ms (59.5 fps), p50=16.7, p95=16.8, boot-to-ready≈18746ms |
| PASS | no page exceptions | [] |
| PASS | no console errors | [] |

## Live scene cost (default overview, 1600×900 headless Edge)

- Scene graph: 34,346,449 triangles across 4,775 rendered meshes (146 instanced mesh groups → 4,775 material draw units).
- rAF pacing over 120 frames: avg 16.81 ms (59.5 fps), p50 16.7 ms, p95 16.8 ms, worst 33.4 ms; boot-to-ready ≈ 18746 ms.
