"""Entry point: build the complete Sunghoon as Prince Gumball collectible figure.

Run headless:
  blender.exe -b --python character-production/model/sunghoon/build_sunghoon.py
Outputs:
  character-production/model/out/sunghoon.blend
  character-production/model/out/sunghoon.glb
"""
from __future__ import annotations
import json, sys, time, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy

import build_core
from build_core import make_materials, build_object, OUT, ROOT
from skeleton import create_armature
from face import build_face, build_face_shapes, build_neck
from hair import build_hair
from costume import build_tunic, build_tunic_overlays, build_trousers, build_boots, build_arms, build_hands
from props import build_crown, build_scepter
from actions import build_actions


def log(*a):
    print("[SUNGHOON]", *a, flush=True)


def main():
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 49
    M = make_materials()
    log("materials:", len(M))
    arm = create_armature()
    arm["character"] = "Sunghoon / Park Sung-hoon"
    arm["concept"] = "ENHYPEN Sunghoon reimagined as Prince Gumball"
    arm["units"] = "metres, +Z up, faces -Y"
    arm["rig_type"] = "deform armature with smooth weights + prop bones"

    # ---- build all meshes -------------------------------------------------------
    face, shapes_fn = build_face(M)
    neck = build_neck(M)
    hair = build_hair(M)
    tunic = build_tunic(M)
    trim = build_tunic_overlays(M)
    trousers = build_trousers(M)
    boots = build_boots(M)
    under, puff, cuffs = build_arms(M)
    hands = build_hands(M)
    crown = build_crown(M)
    scepter = build_scepter(M)

    parts = [(face, "face"), (neck, "skin"), (hair, "hair"), (tunic, "cloth"), (trim, "costume"),
             (trousers, "cloth"), (boots, "footwear"), (under, "cloth"), (puff, "cloth"), (cuffs, "costume"),
             (hands, "skin"), (crown, "prop"), (scepter, "prop")]
    objs = []
    raw_tris = 0
    for mb, kind in parts:
        raw_tris += mb.tri_count()
        solid = 0.011 if mb is tunic else 0.0
        ob = build_object(mb, arm, solidify=solid)
        ob["assembly"] = kind
        objs.append(ob)
        log(f"built {mb.name}: {mb.tri_count()} tris, {len(mb.verts)} verts")
    face_ob = bpy.data.objects.get("Sunghoon_Face")
    faces_ob = next(o for o in objs if o.name == "Sunghoon_Face")
    shapes_fn(faces_ob, face)
    log("shape keys:", len(faces_ob.data.shape_keys.key_blocks) - 1, [k.name for k in faces_ob.data.shape_keys.key_blocks[1:]])

    # make sure the armature modifier order is armature after solidify etc.
    for ob in objs:
        for mod in ob.modifiers:
            if mod.type == 'ARMATURE':
                mod.object = arm
                mod.use_deform_preserve_volume = True

    # ---- action library ---------------------------------------------------------
    acts = build_actions(arm)
    log("actions:", [a.name for a in acts])

    # set a pleasant default pose / action for opening the blend
    arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions.get("Idle")
    try:
        arm.animation_data.action_slot = arm.animation_data.action.slots[0]
    except Exception:
        pass
    scene.frame_set(1)

    # ---- pack and save blend ----------------------------------------------------
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "sunghoon.blend"), check_existing=False)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        log("pack_all warn", e)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "sunghoon.blend"), check_existing=False)
    log("saved blend")

    # ---- export GLB -------------------------------------------------------------
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = arm
    glb = OUT / "sunghoon.glb"
    kwargs = dict(filepath=str(glb), export_format='GLB', use_selection=True, export_apply=False,
                  export_animations=True, export_animation_mode='ACTIONS', export_skins=True,
                  export_morph=True, export_morph_normal=False, export_morph_tangent=False,
                  export_tangents=True, export_yup=True, export_cameras=False, export_lights=False,
                  export_materials='EXPORT', export_image_format='AUTO', export_extras=True,
                  export_texcoords=True, export_normals=True, export_optimize_animation_size=False,
                  export_anim_single_armature=True, export_reset_pose_bones=True, export_force_sampling=True,
                  export_frame_range=False, export_nla_strips=False)
    try:
        bpy.ops.export_scene.gltf(**kwargs)
    except TypeError as e:
        log("gltf kwargs issue, retrying without some flags:", e)
        for k in ("export_reset_pose_bones", "export_force_sampling", "export_frame_range", "export_nla_strips", "export_optimize_animation_size", "export_anim_single_armature"):
            kwargs.pop(k, None)
        bpy.ops.export_scene.gltf(**kwargs)
    tri_est = raw_tris
    try:
        me_objs = [o for o in objs if o.type == 'MESH']
        tri_est = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in me_objs)
    except Exception:
        pass
    stats = {"triangles_blender": tri_est, "raw_triangles_before_modifiers": raw_tris,
             "vertices_blender": sum(len(o.data.vertices) for o in objs), "mesh_objects": len(objs),
             "bones": len(arm.data.bones), "actions": [a.name for a in acts],
             "glb_bytes": glb.stat().st_size if glb.exists() else 0, "seconds": round(time.time() - t0, 1)}
    (OUT / "build_stats.json").write_text(json.dumps(stats, indent=2))
    log("DONE", json.dumps(stats))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
