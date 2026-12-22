"""Production build: Flow-derived Sunghoon -> rigged, morph-animated runtime GLB.

Run:
  blender.exe -b --factory-startup -P character-production/flow-production/sunghoon/build_sunghoon_flow.py
  ... [-- --glb <textured_flow.glb> --out-dir <dir>]

Pipeline: import textured Flow GLB -> bake world transform, ground Z=0 and
recentre the torso on X=0 -> 54-bone armature fitted to the posed rest stance ->
region-aware smooth skin weights (4 influences max) -> 56 facial shape keys
(24 baseline + 32 real damped runtime aliases) -> 13 in-place 24 fps actions ->
pack/save .blend -> export .glb -> structural report.
"""
from __future__ import annotations
import bpy, sys, os, json, time, argparse, hashlib, math
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rigdef, skinweights, morphs, posing, animations

CP = HERE.parents[1]
ROOT = CP.parent
PRIMARY = CP / "reconstruction" / "work" / "flow_base" / "sunghoon_flow_r384_d80k_flow4096.glb"
FACE_FINAL = CP / "reconstruction" / "work" / "sunghoon_texture" / "sunghoon_flow_r384_face_final.glb"
BASE_UNTEX = CP / "reconstruction" / "work" / "flow_base" / "sunghoon_flow_r384_d80k.glb"


def log(*a):
    print("[SUNGHOON-FLOW]", *a, flush=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--glb", default=None)
    ap.add_argument("--out-dir", default=str(HERE))
    ap.add_argument("--name", default="sunghoon_flow")
    ap.add_argument("--no-export", action="store_true")
    return ap.parse_args(argv)


def sample_vertex_colors(mesh_obj):
    """Sample the packed albedo at each vertex UV -> sRGB 0..255 (N,3)."""
    me = mesh_obj.data
    img = None
    for mat in me.materials:
        if mat and mat.use_nodes and mat.node_tree:
            for nd in mat.node_tree.nodes:
                if nd.type == "TEX_IMAGE" and nd.image is not None:
                    img = nd.image; break
        if img: break
    if img is None:
        return None
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[:, :, :3]
    uv = np.zeros((len(me.vertices), 2), dtype=np.float32)
    layer = me.uv_layers.active.data
    for l in me.loops:
        uv[l.vertex_index] = layer[l.index].uv[:]
    x = np.clip((uv[:, 0] % 1.0) * w, 0, w - 1).astype(np.int64)
    y = np.clip((uv[:, 1] % 1.0) * h, 0, h - 1).astype(np.int64)
    lin = px[y, x].astype(np.float64)
    # bpy Image.pixels are scene-linear for sRGB byte textures -> encode back to sRGB for thresholds
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.clip(lin, 0, None), 1 / 2.4) - 0.055)
    return np.clip(srgb * 255.0, 0, 255)


def main():
    args = parse_args()
    t0 = time.time()
    out_dir = Path(args.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    src = Path(args.glb) if args.glb else (FACE_FINAL if FACE_FINAL.exists() else (PRIMARY if PRIMARY.exists() else BASE_UNTEX))
    log("source", src, "bytes", src.stat().st_size if src.exists() else 0)
    if not src.exists():
        raise FileNotFoundError(src)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"; scene.render.fps = 24; scene.frame_start, scene.frame_end = 1, 49
    bpy.ops.import_scene.gltf(filepath=str(src))
    mesh = next(o for o in bpy.data.objects if o.type == "MESH")
    mw = mesh.matrix_world.copy()
    mesh.parent = None
    mesh.matrix_world = mw
    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True); bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for v in mesh.data.vertices:
        v.co.x += rigdef.X_SHIFT; v.co.z += rigdef.Z_SHIFT
    mesh.data.update()
    for o in list(bpy.data.objects):
        if o is not mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.name = "Sunghoon_Flow_Mesh"; mesh.data.name = "Sunghoon_Flow_MeshData"
    pts = np.array([v.co[:] for v in mesh.data.vertices], dtype=np.float64)
    tri = np.array([list(p.vertices) for p in mesh.data.polygons], dtype=np.int32)
    colors = sample_vertex_colors(mesh)
    if colors is None:
        colors = np.full((len(pts), 3), 180.0)
    log("mesh", len(pts), "verts", len(tri), "tris", "bounds", np.round(pts.min(axis=0), 3), np.round(pts.max(axis=0), 3), "color mean", np.round(colors.mean(axis=0), 1))

    # ---------- armature ----------
    arm = rigdef.make_armature("Sunghoon_Flow_Rig")
    table = [dict(e, head=tuple(e["head"]), tail=tuple(e["tail"])) for e in rigdef.bone_table()]
    assert len(table) == 54, len(table)

    # ---------- skin weights ----------
    solver = skinweights.WeightSolver(table, pts, colors=colors, tri=tri)
    W = solver.solve()
    for g in list(mesh.vertex_groups):
        mesh.vertex_groups.remove(g)
    for j, nm in enumerate(solver.names):
        vg = mesh.vertex_groups.new(name=nm)
        col = W[:, j]
        for i in np.where(col > 1e-4)[0]:
            vg.add([int(i)], float(col[i]), "REPLACE")
    mesh.parent = arm
    mod = mesh.modifiers.new("Armature", "ARMATURE"); mod.object = arm; mod.use_deform_preserve_volume = True
    arm.data.pose_position = "POSE"
    log("weights groups", len(mesh.vertex_groups), "min_sum", float(W.sum(axis=1).min()), "max_influences", int((W > 1e-6).sum(axis=1).max()), "scepter_verts", int((solver.scepter_mask > 0.5).sum()), "crown_verts", int((solver.crown_mask > 0.5).sum()))

    # ---------- facial shape keys ----------
    D = morphs.build_shape_keys(mesh, pts, colors)
    log("shape keys", len(D), "targets:", list(D.keys()))

    # ---------- recentre rest mesh + rig on the bounding-box X centre ----------
    # The scepter extends to -X, so body-centred coordinates leave the bbox
    # centre at -0.073 m.  Shift mesh, shape keys and rest bones together so the
    # exported rest asset is horizontally centred for the runtime contract.
    bbox_cx = float((pts[:, 0].min() + pts[:, 0].max()) * 0.5)
    recenter_dx = -bbox_cx
    for v in mesh.data.vertices:
        v.co.x += recenter_dx
    if mesh.data.shape_keys:
        for kb in mesh.data.shape_keys.key_blocks:
            for d in kb.data:
                d.co.x += recenter_dx
    mesh.data.update()
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.head.x += recenter_dx; eb.tail.x += recenter_dx
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    pts = np.array([v.co[:] for v in mesh.data.vertices], dtype=np.float64)
    log("recenter_dx", round(recenter_dx, 4), "new_bounds", np.round(pts.min(axis=0), 3), np.round(pts.max(axis=0), 3))

    # ---------- actions ----------
    acts = animations.build_actions(arm)
    log("actions", [(a.name, float(a.frame_range[1])) for a in acts])
    blend_action_names = [a.name for a in acts]
    action_info = {a.name: {"frame_start": float(a.frame_range[0]), "frame_end": float(a.frame_range[1]), "duration_s": round((float(a.frame_range[1]) - float(a.frame_range[0])) / 24.0, 4), "loop": bool(a.get("loop", True))} for a in acts}

    # default action for opening the .blend
    arm.animation_data_create(); arm.animation_data.action = bpy.data.actions.get("Idle")
    try:
        if hasattr(arm.animation_data, "action_slot") and len(arm.animation_data.action.slots):
            arm.animation_data.action_slot = arm.animation_data.action.slots[0]
    except Exception as e:
        log("slot warn", e)
    scene.frame_set(1)

    # ---------- save .blend ----------
    blend_path = out_dir / f"{args.name}.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), check_existing=False)
    try:
        bpy.ops.file.pack_all()
    except Exception as e:
        log("pack warn", e)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), check_existing=False)
    log("saved", blend_path, blend_path.stat().st_size)

    glb_path = out_dir / f"{args.name}.glb"
    # Runtime only addresses 12 canonical Sunghoon clips; 'Regal' is an unmapped
    # extra and is kept in the .blend reference action library but excluded from
    # the runtime GLB (lead directive).
    if "Regal" in bpy.data.actions:
        bpy.data.actions.remove(bpy.data.actions["Regal"])
    export_action_names = [a.name for a in bpy.data.actions if a.name in blend_action_names and a.name != "Regal"]
    if not args.no_export:
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True); mesh.select_set(True); bpy.context.view_layer.objects.active = arm
        kwargs = dict(filepath=str(glb_path), export_format="GLB", use_selection=True, export_apply=False,
                      export_animations=True, export_animation_mode="ACTIONS", export_skins=True,
                      export_morph=True, export_morph_normal=False, export_morph_tangent=False,
                      export_tangents=False, export_yup=True, export_cameras=False, export_lights=False,
                      export_materials="EXPORT", export_image_format="AUTO", export_extras=True,
                      export_texcoords=True, export_normals=True, export_optimize_animation_size=False,
                      export_anim_single_armature=True, export_reset_pose_bones=True, export_force_sampling=True,
                      export_frame_range=False, export_nla_strips=False, export_def_bones=False)
        try:
            bpy.ops.export_scene.gltf(**kwargs)
        except TypeError as e:
            log("gltf kwargs fallback", e)
            for k in ("export_reset_pose_bones", "export_force_sampling", "export_frame_range", "export_nla_strips", "export_optimize_animation_size", "export_anim_single_armature", "export_def_bones", "export_morph_tangent"):
                kwargs.pop(k, None)
            bpy.ops.export_scene.gltf(**kwargs)
        log("exported", glb_path, glb_path.stat().st_size if glb_path.exists() else 0)

    # ---------- build report ----------
    def sha(p):
        return hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None
    mats = []
    for m in bpy.data.materials:
        mats.append({"name": m.name, "nodes": [n.type for n in m.node_tree.nodes] if m.node_tree else []})
    imgs = [{"name": im.name, "size": list(im.size), "packed": bool(im.packed_file)} for im in bpy.data.images if im.size[0] > 0]
    key_stats = {}
    for k, d in D.items():
        mag = np.linalg.norm(d, axis=1)
        key_stats[k] = {"vertices_moved": int((mag > 1e-5).sum()), "max_delta_m": round(float(mag.max()), 5), "sum_delta_m": round(float(mag.sum()), 3)}
    grp_counts = {nm: int((W[:, solver.idx[nm]] > 0.01).sum()) for nm in solver.names}
    report = {
        "generated": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "seconds": round(time.time() - t0, 1),
        "source": {"path": str(src), "bytes": src.stat().st_size, "sha256": sha(src)},
        "outputs": {"blend": str(blend_path), "blend_bytes": blend_path.stat().st_size, "glb": str(glb_path) if not args.no_export else None, "glb_bytes": glb_path.stat().st_size if (not args.no_export and glb_path.exists()) else None},
        "mesh": {"vertices_blender": int(len(pts)), "triangles": int(len(tri)), "bounds_min": [round(float(v), 4) for v in pts.min(axis=0)], "bounds_max": [round(float(v), 4) for v in pts.max(axis=0)], "height_m": round(float(pts[:, 2].max() - pts[:, 2].min()), 4), "uv_layers": [u.name for u in mesh.data.uv_layers]},
        "material": {"materials": mats, "images": imgs},
        "rig": {"armature": arm.name, "bones": len(arm.data.bones), "bone_names": [b.name for b in arm.data.bones], "deform_bones": sum(1 for b in arm.data.bones if b.use_deform), "vertex_groups": len(mesh.vertex_groups),
                "weights": {"min_sum": float(W.sum(axis=1).min()), "max_sum": float(W.sum(axis=1).max()), "max_influences": int((W > 1e-6).sum(axis=1).max()), "influence_histogram": {str(k): int(((W > 1e-6).sum(axis=1) == k).sum()) for k in range(1, 5)}},
                "group_vertices_above_0.01": grp_counts, "prop_scepter_vertices": int((solver.scepter_mask > 0.5).sum()), "prop_crown_vertices": int((solver.crown_mask > 0.5).sum()), "grip_cut_vertices": int(solver.grip_cut.sum())},
        "morphs": {"count": len(D), "names": list(D.keys()), "per_key": key_stats, "alias_scale": 0.22, "playful_scale": 0.5},
        "recenter_dx": round(recenter_dx, 5),
        "actions_exported": export_action_names,
        "actions_blend_reference": blend_action_names,
        "actions": {k: v for k, v in action_info.items() if k in export_action_names},
        "withheld_alias_targets": "ARKit-style aliases computed in morphs.py but intentionally not exported; runtime additive expression overdrive reproduced on Flow r384.",
    }
    (out_dir / "build_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log("BUILD_DONE", json.dumps({"seconds": report["seconds"], "blend_bytes": report["outputs"]["blend_bytes"], "glb_bytes": report["outputs"]["glb_bytes"]}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback; traceback.print_exc(); sys.exit(1)
