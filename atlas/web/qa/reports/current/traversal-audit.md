# Interactive traversal & physics audit

Generated: 2027-01-02T04:33:27.965Z
URL: `http://127.0.0.1:57424/index.html?chars=0` at 1600x900 · headless Microsoft Edge via CDP

## Summary: **14/23 checks passed**

| Result | Check | Measurement |
|---|---|---|
| PASS | V enters walk mode |  |
| PASS | holding Space performs exactly one jump and lands | jumps=1 peak=1.49 final=0 |
| PASS | running jump keeps horizontal momentum | ground=6.20 air=6.20 |
| PASS | fir trunk blocks the visitor | dist=1.20 min=1.20 |
| PASS | cottage wall blocks the visitor | local z=3.75 expected=3.75 local x=-0.00 |
| PASS | Candy curtain wall (non-gate) blocks | [364.67,30.12,-298.36] |
| FAIL | Candy gate and main street are passable | [377.53,30.28,-325] |
| PASS | Candy main street sits on the layered city floor | y=30.28 (expected ~30.28 near x=377.53) |
| PASS | Ice curtain wall (non-gate) blocks | [-377.95,21,243.33] |
| PASS | Ice gate and courtyard approach are passable | [-378.36,23.71,190] |
| PASS | frozen stair climbs to cave landing | pos=[-450.82,61,184] onGround=true |
| FAIL | piled jetty is walkable above the lake sheet | pos=[-376.59,21.52,128.61] |
| FAIL | Stair A climbs to landing 1 | [11.73,28.71,11.31] |
| FAIL | Stair B climbs to landing 2 | [7.83,30.35,12.31] |
| FAIL | Stair C climbs to the top landing | [4.22,31.1,13.24] |
| FAIL | top landing steps onto balcony | [3.82,31.1,12.31] |
| FAIL | balcony walk reaches bridge start | [17.47,30.77,32.73] |
| FAIL | bridge crossing stays on planks | [31.99,14.5,54.62] |
| FAIL | lookout deck reached | [31.51,15.25,52.52] |
| PASS | E toggles the campfire and its point light | on={"on":true,"flames":true,"light":23.369321551763196} off={"on":false,"flames":false,"light":0} on2={"on":true,"flames":true,"light":22.85855537207982} |
| PASS | V returns to orbit mode | {"walkOn":false,"controls":true} |
| PASS | no page exceptions | [] |
| PASS | no console errors | [] |
