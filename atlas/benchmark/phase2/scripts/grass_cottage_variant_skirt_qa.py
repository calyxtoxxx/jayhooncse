"""Extra review plate: open a delivered .blend read-only, lower the preview ground
to the skirt bottom and render the below-grade stone retaining plinth.
Run: blender.exe -b atlas/benchmark/phase2/sources/Phase2_GrassCottageA.blend -P grass_cottage_variant_skirt_qa.py
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
import bpy
import atlas_bench as B

asset = [o.name for o in bpy.context.scene.objects if o.type == "EMPTY" and o.get("atlas_benchmark")][0]
B.ASSET = asset
B.RENDERS = HERE.parent / "renders"
scene = bpy.context.scene
scene.render.resolution_x = 1024
scene.render.resolution_y = 768
scene.render.resolution_percentage = 100
target = (0.0, 0.4, -0.7)
pos = (12.0, 15.0, 1.6)
B.stage_and_render(asset + "_skirt", [{"name": "qa", "pos": pos, "target": target, "lens": 40, "samples": 20}],
                   ground_color=(0.20, 0.27, 0.15), sky=(0.36, 0.46, 0.64), ground_z=-4.36, exposure=0.18)
