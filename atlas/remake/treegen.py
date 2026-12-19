"""Procedural twisted tree used by both `gnarled_tree.glb` and the treehouse."""
from __future__ import annotations

import math
import random

from mathutils import Vector

from common import (add_ico, add_tube, make_mat)


def tree_materials():
    return {
        "bark": make_mat("Bark", "#5a3b28", rough=0.93),
        "bark_dark": make_mat("BarkDark", "#3b291d", rough=0.95),
        "leaf_dark": make_mat("LeafDark", "#315c2a", rough=0.9),
        "leaf_mid": make_mat("LeafMid", "#47762f", rough=0.9),
        "leaf_light": make_mat("LeafLight", "#6a9442", rough=0.9),
    }


def _trunk_center(t, height, lean=0.0, seed=1.0):
    """Centre line of the trunk at normalised height t (0..1)."""
    wob = math.sin(t * 4.2 + seed) * 0.22 * height * 0.03
    x = lean * t + wob + math.sin(t * 7.1 + 0.4) * height * 0.012
    y = math.sin(t * 3.1 + 1.1 + seed) * height * 0.018
    return Vector((x, y, height * t))


def build_tree(height=8.5, base_r=0.62, *, seed=1, canopy=26,
               lean=0.0, leaves=True, roots=6, branches=7, bottom=-0.27,
               leaf_scale=1.0, branch_t_start=0.36, branch_t_span=0.52):
    """Build a gnarled tree in world space, returning created objects.

    The root tips go down to `bottom` (default -0.27 m, matching the original
    QA note about roots sinking into the ground). Origin is at the ground under
    the trunk; front is -Y (Blender), which becomes +Z in glTF.
    """
    mats = tree_materials()
    rng = random.Random(seed)
    bark = mats["bark"]
    bark_dark = mats["bark_dark"]
    objs = []

    # --- trunk loops: z, radii fraction
    ts = [0.0, 0.025, 0.06, 0.12, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.97, 1.0]
    rfrac = [1.05, 1.22, 1.06, 0.88, 0.74, 0.62, 0.55, 0.48, 0.41, 0.34, 0.26, 0.17, 0.09, 0.035]
    pts, radii = [], []
    for t, rf in zip(ts, rfrac):
        p = _trunk_center(t, height, lean, seed)
        p.z = height * t
        pts.append(p)
        radii.append(base_r * rf)
    objs.append(add_tube("Trunk", pts, radii, bark, sides=12, twist=0.5,
                         wobble=0.07, seed=seed))

    # --- buttress roots: splayed, tapering and dipping below ground
    for i in range(roots):
        a = (i / roots) * math.tau + 0.35 * math.sin(i * 1.9 + seed)
        start = Vector((math.cos(a) * base_r * 0.48, math.sin(a) * base_r * 0.48,
                        height * 0.075 + 0.1 * math.sin(i + seed)))
        end_r = base_r * (2.35 + 0.35 * math.sin(i * 2.3))
        end = Vector((math.cos(a) * end_r, math.sin(a) * end_r, bottom))
        mid1 = start.lerp(end, 0.32) + Vector((math.cos(a), math.sin(a), 0)) * 0.12
        mid1.z = start.z * 0.7
        mid2 = start.lerp(end, 0.68) + Vector((-math.sin(a), math.cos(a), 0)) * (0.15 * math.sin(i))
        mid2.z = max(0.10, (start.z + bottom) * 0.25)
        rp = [start, mid1, mid2, end]
        rr = [base_r * 0.40, base_r * 0.33, base_r * 0.20, base_r * 0.035]
        objs.append(add_tube(f"Root{i}", rp, rr, bark_dark, sides=7,
                             wobble=0.10, seed=seed + i * 0.7))

    # --- branches with twigs
    twig_tips = []
    for b in range(branches):
        t = branch_t_start + branch_t_span * (b / max(1, branches - 1)) + rng.uniform(-0.025, 0.025)
        t = max(0.3, min(0.92, t))
        a = b * 2.399963 + 0.7 + rng.uniform(-0.25, 0.25)
        rad = Vector((math.cos(a), math.sin(a), 0.0))
        start = _trunk_center(t, height, lean, seed)
        length = height * (0.31 - 0.12 * t) + rng.uniform(-0.2, 0.3)
        rise = height * (0.10 + 0.10 * rng.random())
        p1 = start + rad * length * 0.36 + Vector((0, 0, rise * 0.28))
        p2 = start + rad * length * 0.74 + Vector((0, 0, rise * 0.66))
        p2 += Vector((-rad.y, rad.x, 0)) * rng.uniform(-0.25, 0.25)
        p3 = start + rad * length + Vector((0, 0, rise))
        p3 += Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))
        brad = base_r * (0.42 - 0.12 * t)
        objs.append(add_tube(f"Branch{b}", [start, p1, p2, p3],
                             [brad, brad * 0.66, brad * 0.36, 0.035],
                             bark, sides=7, wobble=0.06, seed=seed + b * 1.3 + 4))
        twig_tips.append((p3.copy(), b))
        # two twigs off the main branch
        for k in range(2):
            base = p1.lerp(p2, 0.25 + 0.45 * k)
            side = Vector((-rad.y, rad.x, 0)) * (1 if (k + b) % 2 == 0 else -1)
            twig_end = base + side * rng.uniform(0.45, 0.9) + rad * rng.uniform(0.15, 0.5) + Vector((0, 0, rng.uniform(0.12, 0.4)))
            twig_tips.append((twig_end.copy(), b))
            objs.append(add_tube(f"Twig{b}_{k}", [base, base.lerp(twig_end, 0.55), twig_end],
                                 [brad * 0.32, brad * 0.19, 0.026], bark_dark,
                                 sides=5, wobble=0.04, seed=seed + b + k * 1.7))

    # --- crown: chunky stylised foliage clumps around branch ends and up top
    if leaves:
        leaf_mats = [mats["leaf_dark"], mats["leaf_mid"], mats["leaf_light"]]
        tips = [p for p, _ in twig_tips]
        # also add high crown clusters just below the tip
        for i in range(canopy):
            if i < len(tips) and i % 2 == 0:
                p = tips[i] + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4),
                                      rng.uniform(-0.1, 0.35)))
                s = rng.uniform(0.65, 1.05) * leaf_scale
            else:
                a = rng.uniform(0, math.tau)
                rr = rng.uniform(0.1, 1.35) * (1.0 if i % 3 else 0.55)
                p = Vector((math.cos(a) * rr, math.sin(a) * rr,
                            height * rng.uniform(0.72, 1.03)))
                s = rng.uniform(0.55, 0.95) * leaf_scale
            # leave the very last tip visible
            mat = leaf_mats[(i + seed) % 3]
            scale = (s * rng.uniform(0.85, 1.25), s * rng.uniform(0.8, 1.15),
                     s * rng.uniform(0.55, 0.85))
            objs.append(add_ico(f"Leaf{i}", p, scale, mat, subdiv=1,
                                rot=(rng.random(), rng.random() * math.pi, rng.random() * 0.4)))
    return objs
