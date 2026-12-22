"""ATLAS Phase 2 - Phase2_CandyBollard: short twisted peppermint guard post."""
from __future__ import annotations
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import candy_common as C
import atlas_bench as B

PI, TAU = C.PI, C.TAU
NAME = "Phase2_CandyBollard"
B.reset(NAME, seed=5606)
M = C.make_materials()
mint_enamel = B.flat("candy_mint_enamel", (0.52, 0.84, 0.72), rough=0.30, coat=0.30)
rose_enamel = B.flat("candy_rose_enamel", (0.92, 0.46, 0.58), rough=0.32, coat=0.30)
cream_icing = B.flat("candy_vanilla_icing", (0.97, 0.91, 0.82), rough=0.33, coat=0.25)
choco_flat = B.flat("candy_moulded_chocolate", (0.24, 0.095, 0.045), rough=0.46)

# ---------------------------------------------------------------------------
# 1. Turned fluted plinth
# ---------------------------------------------------------------------------
B.set_collection("01_Plinth")
B.lathe("bollard_chocolate_foot", [(0.0, 0.0), (0.225, 0.0), (0.250, 0.022), (0.252, 0.052), (0.236, 0.074), (0.200, 0.092), (0.178, 0.116), (0.170, 0.130), (0.0, 0.130)], 28, choco_flat, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.032 * math.cos(18 * a) * (0.55 if z < 0.03 else 1.0))
for k in range(14):
    a = TAU * k / 14
    C.bead(f"bollard_foot_stud_{k}", (math.cos(a) * 0.238, math.sin(a) * 0.238, 0.062), 0.020, M.gold, (1, 1, 0.7), segments=6, rings=4)
C.ring_torus("bollard_foot_gold_ring", (0, 0, 0.082), 0.212, 0.016, M.gold, segments=24, sides=6)
B.lathe("bollard_mint_pillow", [(0.0, 0.120), (0.175, 0.120), (0.205, 0.134), (0.228, 0.168), (0.236, 0.210), (0.225, 0.250), (0.198, 0.285), (0.160, 0.308), (0.126, 0.328), (0.112, 0.356), (0.100, 0.384), (0.0, 0.390)], 28, mint_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.045 * math.cos(16 * a + 9.0 * z) * max(0.0, 1.0 - abs(z - 0.205) / 0.085))
for k in range(14):
    a = TAU * k / 14 + TAU / 28
    C.bead(f"bollard_pillow_pearl_{k}", (math.cos(a) * 0.226, math.sin(a) * 0.226, 0.246), 0.022, cream_icing, (1, 1, 0.95), segments=7, rings=4)
B.lathe("bollard_rose_collar", [(0.0, 0.346), (0.098, 0.346), (0.126, 0.360), (0.142, 0.382), (0.130, 0.405), (0.108, 0.424), (0.098, 0.448), (0.092, 0.478), (0.086, 0.505), (0.0, 0.512)], 24, rose_enamel, smooth=True,
        radial_fn=lambda a, j, z: 1.0 + 0.050 * math.cos(16 * a + 6.0 * z))
C.ring_torus("bollard_collar_gold", (0, 0, 0.440), 0.118, 0.018, M.gold, segments=22, sides=6)

# ---------------------------------------------------------------------------
# 2. Fluted pulled-sugar shaft, twisted red candy ribbons and gold bands
# ---------------------------------------------------------------------------
B.set_collection("02_Twisted_Shaft")
Z0, Z1 = 0.495, 0.800


def bollard_r(z):
    t = max(0.0, min(1.0, (z - Z0) / (Z1 - Z0)))
    return 0.082 - 0.014 * t + 0.008 * math.sin(PI * t)


prof = [(0.0, Z0 - 0.015)] + [(bollard_r(Z0 + (Z1 - Z0) * j / 9), Z0 + (Z1 - Z0) * j / 9) for j in range(10)] + [(0.0, Z1 + 0.012)]
B.lathe("bollard_sugar_core", prof, 22, M.white, smooth=True, radial_fn=lambda a, j, z: 1.0 + 0.055 * math.cos(14 * a))
for ri, phase in enumerate((0.0, PI)):
    pts = []
    n = 34
    for k in range(n):
        t = k / (n - 1)
        z = Z0 + 0.035 + t * (Z1 - Z0 - 0.075)
        a = phase + TAU * 2.6 * t
        rr = bollard_r(z) * 1.04
        pts.append((math.cos(a) * rr, math.sin(a) * rr, z))
    B.tube(f"bollard_candy_ribbon_{ri}", pts, 0.026, 6, M.red, smooth=True)
for ci, z in enumerate((0.512, 0.648, 0.790)):
    r = bollard_r(z)
    B.lathe(f"bollard_gold_ferrule_{ci}", [(r * 0.92, -0.030), (r * 1.18, -0.026), (r * 1.42, -0.014), (r * 1.48, 0.0), (r * 1.42, 0.014), (r * 1.18, 0.026), (r * 0.92, 0.030)], 20, M.gold, center=(0, 0, z), smooth=True)

# ---------------------------------------------------------------------------
# 3. Pepper-mint crown: gilded cup, curled brackets, striped orb and tip
# ---------------------------------------------------------------------------
B.set_collection("03_Crown")
B.lathe("bollard_crown_cup", [(0.0, 0.795), (0.070, 0.795), (0.096, 0.812), (0.110, 0.836), (0.102, 0.856), (0.076, 0.874), (0.068, 0.892), (0.074, 0.906), (0.0, 0.910)], 24, M.gold, smooth=True)
for k in range(4):
    a = TAU * k / 4 + PI / 4
    ctrl_r = [(0.074, 0.808), (0.112, 0.818), (0.150, 0.840), (0.170, 0.874), (0.162, 0.904), (0.136, 0.918), (0.112, 0.904), (0.108, 0.880), (0.124, 0.866), (0.140, 0.878), (0.136, 0.894)]
    pts = C.catmull([(math.cos(a) * rr, math.sin(a) * rr, zz) for rr, zz in ctrl_r], 3)
    B.tube(f"bollard_crown_curl_{k}", pts, [0.026 - 0.011 * i / (len(pts) - 1) for i in range(len(pts))], 6, M.gold, smooth=True)
# glossy strawberry sugar-plum orb with a mint enamel star band
C.bead("bollard_peppermint_orb", (0, 0, 0.975), 0.108, M.red, (1.0, 1.0, 1.02), segments=20, rings=12)
C.ring_torus("bollard_orb_cream_band", (0, 0, 0.978), 0.108, 0.018, cream_icing, segments=28, sides=6)
C.ring_torus("bollard_orb_vertical_band_a", (0, 0, 0.975), 0.109, 0.013, cream_icing, segments=26, sides=5, axis="X")
C.ring_torus("bollard_orb_vertical_band_b", (0, 0, 0.975), 0.109, 0.013, cream_icing, segments=26, sides=5, axis="Y")
for k in range(8):
    a = TAU * k / 8 + TAU / 16
    C.bead(f"bollard_orb_dragee_{k}", (math.cos(a) * 0.108, math.sin(a) * 0.108, 0.978), 0.018, M.gold_hi, (1, 1, 0.8), segments=6, rings=4)
B.lathe("bollard_gold_tip", [(0.0, 1.075), (0.044, 1.075), (0.052, 1.090), (0.036, 1.108), (0.022, 1.126), (0.032, 1.146), (0.022, 1.162), (0.010, 1.180), (0.0, 1.192)], 16, M.gold, smooth=True)
C.bead("bollard_tip_bead", (0, 0, 1.202), 0.020, M.cherry, (1, 1, 1.0), segments=10, rings=6)

# ---------------------------------------------------------------------------
# 4. Finish
# ---------------------------------------------------------------------------
VIEWS = [
    {"name": "hero", "pos": (1.40, 2.22, 0.98), "target": (0.0, 0.0, 0.615), "lens": 48, "samples": 38},
    {"name": "detail", "pos": (0.80, 1.72, 0.88), "target": (0.0, 0.0, 0.74), "lens": 55, "samples": 36},
]
C.finish(NAME, VIEWS, ground_color=(0.22, 0.27, 0.20), sun_color=(1.0, 0.82, 0.64), sun_energy=3.1, sky=(0.43, 0.45, 0.60), exposure=0.10, ground_z=-0.012)

