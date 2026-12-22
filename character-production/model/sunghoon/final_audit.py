"""Audit saved .blend: packed files, modifiers, weights, shape keys, actions, tri counts."""
from pathlib import Path
import json
import bpy

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parent / "out"
arm = bpy.data.objects["Sunghoon_Rig"]
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
face = bpy.data.objects["Sunghoon_Face"]
keys = [k.name for k in face.data.shape_keys.key_blocks][1:]
req = ["blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide", "mouthRound", "mouthPucker",
       "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight", "viseme_AA", "viseme_E", "viseme_I",
       "viseme_O", "viseme_U", "viseme_rest", "lookUp", "lookDown"]
bone_names = [b.name for b in arm.data.bones]
weighted = {}
for o in meshes:
    unweighted = 0
    for v in o.data.vertices:
        if not any(g.weight > 1e-5 for g in v.groups):
            unweighted += 1
    weighted[o.name] = {"verts": len(o.data.vertices), "unweighted": unweighted,
                        "armature_mods": sum(1 for m in o.modifiers if m.type == 'ARMATURE'),
                        "shape_keys": len(o.data.shape_keys.key_blocks) - 1 if o.data.shape_keys else 0}
tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
imgs = [{"name": i.name, "packed": bool(i.packed_file), "size": list(i.size)} for i in bpy.data.images if i.source == 'FILE']
act_info = {}
for a in bpy.data.actions:
    fr = a.frame_range
    try:
        nfc = len(a.fcurves)
    except Exception:
        nfc = None
    act_info[a.name] = {"frame_start": fr[0], "frame_end": fr[1], "fcurves": nfc, "fake_user": a.use_fake_user}
report = {
    "blend_bytes": (OUT / "sunghoon.blend").stat().st_size,
    "glb_bytes": (OUT / "sunghoon.glb").stat().st_size,
    "triangles": tri, "mesh_objects": len(meshes), "bones": len(bone_names), "actions": act_info,
    "fps": bpy.context.scene.render.fps,
    "shape_keys": keys, "missing_shape_keys": [x for x in req if x not in keys],
    "non_zero_required_keys": {k: max(abs(c.co.x - b.co.x) + abs(c.co.y - b.co.y) + abs(c.co.z - b.co.z) for c, b in zip(face.data.shape_keys.key_blocks[k].data, face.data.shape_keys.key_blocks[0].data)) for k in keys},
    "images": imgs, "all_images_packed": all(i["packed"] for i in imgs),
    "weighted_meshes": weighted, "bones_present": bone_names,
    "scene_camera": bpy.context.scene.camera.name if bpy.context.scene.camera else None,
}
(OUT / "blend_audit.json").write_text(json.dumps(report, indent=2))
print(json.dumps({k: report[k] for k in ("blend_bytes", "glb_bytes", "triangles", "mesh_objects", "bones", "fps", "missing_shape_keys", "all_images_packed", "scene_camera")}, indent=2))
print("ACTIONS", list(act_info.keys()))
print("WEIGHTS", {k: (v["verts"], v["unweighted"], v["armature_mods"]) for k, v in weighted.items()})
print("IMAGES_PACKED", sum(1 for i in imgs if i["packed"]), "/", len(imgs))
print("AUDIT_OK")
