# Phase 2 asset production acceptance

Generated: 2027-01-02T04:33:56.136Z
Summary: **11/12 checks passed**

| Result | Check | Measurement |
|---|---|---|
| PASS | all required Phase 2 asset groups are loaded | {"grass.inn":true,"grass.apothecary":true,"grass.bridge":true,"grass.trees":true,"grass.cottages":true,"candy.fountain":true,"candy.clocktower":true,"candy.carriage":true,"candy.furniture":true,"candy.townhouses":true,"ice.palace":true,"ice.bridge":true,"ice.crystals":true,"ice.monuments":true,"ice.pavilion":true} |
| PASS | no missing/failed manifest assets | manifest=147 missing=0 failed=0 |
| PASS | Grass Lands village composition present | {"inn":true,"apothecary":true,"bridge":true,"trees":34,"paths":4,"brook":true,"variantCottages":8} |
| PASS | all 8 hamlet cottages replaced by authored variants | variantCottages=8 |
| PASS | Candy public realm and commercial street present | {"fountain":true,"clocktower":true,"variants":42,"carriages":2,"furniture":21,"carriageKind":"Phase2_CandyCarriage"} |
| PASS | Ice palace, bridge, relics and authored replacements present | {"palace":true,"bridge":true,"pavilion":true,"statues":4,"obelisks":2,"lanterns":4,"crystals":18,"spireReplacements":12,"lanternReplacements":13} |
| PASS | Phase 2 bridge ramp strips registered | strips=26 |
| PASS | walk mode enters for bridge traversal |  |
| PASS | Grass bridge keyboard crossing climbs and clears the far end | startY=20.21 peakY=21.55 maxLocalX=13.34 end=(29.4,19.90,-49.2) localZ=-0.00 onGround=true |
| FAIL | Ice bridge keyboard crossing climbs and clears the far end | startY=21.00 peakY=25.82 maxLocalX=9.29 end=(-352.8,21.00,201.9) localZ=0.00 onGround=true |
| PASS | no page exceptions | [] |
| PASS | no console errors | [] |
