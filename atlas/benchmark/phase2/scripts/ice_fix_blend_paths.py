"""Relink image datablocks after a source .blend has been copied into
atlas/benchmark/phase2/sources so the copy remains editable and self-consistent.

Run:  blender.exe -b <copied.blend> -P ice_fix_blend_paths.py
"""
from pathlib import Path
import sys

import bpy

# __file__ is atlas/benchmark/phase2/scripts/ice_fix_blend_paths.py
BENCH = Path(__file__).resolve().parents[2]
ice_dir = BENCH / "textures" / "ice"
fixed = []
missing = []
for img in bpy.data.images:
    if img.source != "FILE" or not img.filepath:
        continue
    current = Path(bpy.path.abspath(img.filepath))
    if current.exists():
        continue
    cand = ice_dir / Path(img.filepath).name
    if cand.exists():
        img.filepath = str(cand)
        fixed.append(cand.name)
    else:
        missing.append(img.filepath)

bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True, relative_remap=True)

remaining_bad = []
for img in bpy.data.images:
    if img.source == "FILE" and img.filepath:
        resolved = Path(bpy.path.abspath(img.filepath))
        if not resolved.exists():
            remaining_bad.append((img.name, img.filepath))
print("ICE_BLEND_FIX", bpy.data.filepath, "fixed", len(fixed), "missing", len(missing), "unresolved", remaining_bad)
for img in bpy.data.images:
    if img.source == "FILE" and img.filepath:
        print("ICE_IMAGE", img.name, "->", img.filepath, "| exists", Path(bpy.path.abspath(img.filepath)).exists())
if missing or remaining_bad:
    sys.exit(2)
