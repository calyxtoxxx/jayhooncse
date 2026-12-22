"""Post-process the owned Grass Lands editable sources.

Run: blender.exe -b -P grass_pack_sources.py
Opens each copied .blend in phase2/sources, resolves its texture maps against
the shared benchmark texture library and packs them into the file, so each
editable source is self-contained wherever the Phase 2 folder is opened from.
"""
from __future__ import annotations
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
SRC = P2 / "sources"
TEX = P2.parent / "textures"
NAMES = ["Phase2_GrassBridge", "Phase2_GrassTreeOak", "Phase2_GrassTreeBirch", "Phase2_GrassTreePine", "Phase2_GrassTreeWillow"]
for name in NAMES:
    path = SRC / f"{name}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(path))
    packed = 0
    for img in bpy.data.images:
        if img.source != "FILE" or img.packed_file is not None:
            continue
        bn = Path(bpy.path.abspath(img.filepath)).name
        candidates = []
        # prefer the folder encoded in the saved relative path, else search the library
        fp = img.filepath.replace("\\", "/")
        for folder in ("cottage", "phase2_grass_trees"):
            if folder in fp:
                candidates.append(TEX / folder / bn)
        candidates += [TEX / "cottage" / bn, TEX / "phase2_grass_trees" / bn]
        found = next((c for c in candidates if c.exists()), None)
        if found is None:
            print("MISSING", name, img.name, img.filepath, flush=True)
            continue
        img.filepath = str(found)
        img.pack()
        packed += 1
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    print("PACKED", name, "objects", len(bpy.data.objects), "meshes", sum(1 for o in bpy.data.objects if o.type == "MESH"),
          "images", len(bpy.data.images), "newly_packed", packed, flush=True)
