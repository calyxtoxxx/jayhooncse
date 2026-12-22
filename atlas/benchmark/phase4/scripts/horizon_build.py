"""ATLAS Phase 4 horizon ranges - Blender authoring / export.

Usage:
  blender -b --python horizon_build.py -- [Phase4_HorizonRangeA ...]

Builds one connected, watertight heightfield solid per range (top surface,
grounded skirt down to z=-36 m, closed underside), assigns integrated
rock/snow material slots and per-corner authored colours, saves the .blend,
writes stats and exports the GLB.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import horizon_terrain as ht

PHASE4 = HERE.parent
SOURCES = PHASE4 / "sources"
RENDERS = PHASE4 / "renders"
TEX = PHASE4 / "textures"
EXPORTS = PHASE4.parent.parent / "assets" / "models" / "benchmarks"
for p in (SOURCES, RENDERS, EXPORTS):
    p.mkdir(parents=True, exist_ok=True)

UV_TILE = 46.0
SKIRT = ht.SKIRT_DEPTH
ROCK_NAME = "HorizonGranite_Rock"
SNOW_NAME = "HorizonAlpine_SnowIce"


def make_materials():
    rock = bpy.data.materials.new(ROCK_NAME)
    rock.use_nodes = True
    nt = rock.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Metallic"].default_value = 0.0
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(TEX / "Phase4_Horizon_rock_albedo.png"), check_existing=True)
    tex.interpolation = "Linear"
    tex.location = (-760, 300)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-760, 20)
    mixn = nt.nodes.new("ShaderNodeMix")
    mixn.data_type = "RGBA"
    mixn.blend_type = "MULTIPLY"
    mixn.inputs[0].default_value = 1.0
    mixn.location = (-420, 220)
    nt.links.new(tex.outputs["Color"], mixn.inputs[6])
    nt.links.new(vc.outputs["Color"], mixn.inputs[7])
    nt.links.new(mixn.outputs[2], bsdf.inputs["Base Color"])
    ntex = nt.nodes.new("ShaderNodeTexImage")
    ntex.image = bpy.data.images.load(str(TEX / "Phase4_Horizon_rock_normal.png"), check_existing=True)
    ntex.image.colorspace_settings.name = "Non-Color"
    ntex.location = (-760, -320)
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.85
    nmap.location = (-420, -320)
    nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    rock.use_backface_culling = True
    rock["atlas_horizon_material"] = "weathered granite with vertex-colour strata"

    snow = bpy.data.materials.new(SNOW_NAME)
    snow.use_nodes = True
    nt = snow.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-420, 160)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.56
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.08
        bsdf.inputs["Coat Roughness"].default_value = 0.35
    snow.use_backface_culling = True
    snow["atlas_horizon_material"] = "altitude/slope masked snow and blue ice"
    return rock, snow


def build_range(name, nx=None, ny=None, export=True):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene["atlas_asset"] = name
    d = ht.generate_range(name, nx=nx, ny=ny)
    nx, ny = d["nx"], d["ny"]
    W, D = d["W"], d["D"]
    z = d["z"]
    X, Y = d["X"], d["Y"]
    Hmax = d["Hmax"]

    rock = ht.rock_colors(d).astype(np.float32)
    snowc = ht.snow_colors(d).astype(np.float32)
    ns = d["snow"].astype(np.float32)

    # ---------------- vertices -------------------------------------------------
    ntop = nx * ny
    top = np.column_stack([X.ravel(), Y.ravel(), z.ravel()]).astype(np.float32)
    # CCW boundary ring seen from +Z
    ring = [j * nx + i for j, i in [(0, i) for i in range(nx)]]
    ring += [j * nx + (nx - 1) for j in range(1, ny)]
    ring += [(ny - 1) * nx + i for i in range(nx - 2, -1, -1)]
    ring += [j * nx for j in range(ny - 2, 0, -1)]
    ring = np.asarray(ring, dtype=np.int64)
    nring = len(ring)
    # The outer ring vertices already lie BELOW the datum (z = -SKIRT) on the
    # organic curved footprint; apron faces bend down continuously to them.
    center = np.array([[0.0, 0.0, -SKIRT]], dtype=np.float32)
    verts = np.vstack([top, center]).astype(np.float32)

    # ---------------- faces ----------------------------------------------------
    jj, ii = np.meshgrid(np.arange(ny - 1), np.arange(nx - 1), indexing="ij")
    jj = jj.ravel()
    ii = ii.ravel()
    a = jj * nx + ii
    b = a + 1
    c = a + nx + 1
    dd = a + nx
    top_quads = np.column_stack([a, b, c, dd])          # CCW from above -> +Z normals
    ntopq = len(top_quads)
    r0 = ring
    r1 = np.roll(ring, -1)
    center_i = ntop
    # closed underside: fan from the buried organic rim (z=-SKIRT) to a centre
    # vertex at the same depth -> downward normals, NO vertical side wall at all
    bot_tris = np.column_stack([np.full(nring, center_i), r1, r0])

    faces = [list(map(int, q)) for q in top_quads]
    faces += [list(map(int, q)) for q in bot_tris]
    nfaces = len(faces)

    me = bpy.data.meshes.new(name + "_mesh")
    me.from_pydata(verts.tolist(), [], faces)
    me.update()

    # ---------------- material slots ------------------------------------------
    rock_mat, snow_mat = make_materials()
    me.materials.append(rock_mat)
    me.materials.append(snow_mat)

    # face-level snow material decision: only faces whose every corner is snow-rich
    # become glacier-snow material; thinner fringes stay on the textured granite slot
    # and fade to snow through per-corner vertex colour (soft, ragged melt edges).
    sf_min = ns.ravel()[top_quads].min(axis=1)
    sf_mean = ns.ravel()[top_quads].mean(axis=1)
    snow_face_top = (sf_min > 0.60) | (sf_mean > 0.82)
    snow_face_all = np.zeros(nfaces, dtype=bool)
    snow_face_all[:ntopq] = snow_face_top
    matidx = snow_face_all.astype(np.int32)
    me.polygons.foreach_set("material_index", matidx)

    smooth = np.zeros(nfaces, dtype=bool)
    smooth[:ntopq] = True
    me.polygons.foreach_set("use_smooth", smooth)

    # ---------------- per-corner vertex colours --------------------------------
    base_rock = np.array([0.070, 0.064, 0.058], dtype=np.float32)   # underside only

    loop_verts = np.concatenate([
        top_quads.reshape(-1), bot_tris.reshape(-1)
    ]).astype(np.int64)
    loop_face = np.concatenate([
        np.repeat(np.arange(ntopq), 4), np.repeat(np.arange(ntopq, nfaces), 3)
    ]).astype(np.int64)
    loop_snow = snow_face_all[loop_face]

    def smoothstep(e0, e1, x):
        t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
        return t * t * (3.0 - 2.0 * t)

    # rock faces: blend vertex colour toward snow as local snow score rises
    # (texture multiplies the vertex colour, so pre-brighten the snow fringe)
    snow_boost = np.clip(snowc * 1.58, 0.0, 0.97).reshape(-1, 3)
    eb = smoothstep(0.16, 0.60, ns)[..., None]
    rock_face_col = (rock * (1.0 - eb) + snow_boost.reshape(ns.shape + (3,)) * eb).reshape(-1, 3)
    rock_ext = np.vstack([rock_face_col, base_rock[None, :]]).astype(np.float32)
    snow_ext = np.vstack([snowc.reshape(-1, 3), base_rock[None, :]]).astype(np.float32)
    lc = rock_ext[loop_verts].copy()
    lc[loop_snow] = snow_ext[loop_verts][loop_snow]
    rgba = np.ones((len(loop_verts), 4), dtype=np.float32)
    rgba[:, :3] = lc
    col_attr = me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    col_attr.data.foreach_set("color", rgba.ravel())
    me.color_attributes.active_color = col_attr
    me.color_attributes.render_color_index = 0

    # ---------------- box-projected UVs ---------------------------------------
    c3 = verts[loop_verts].astype(np.float64)
    # geometric normals of quads / tris
    qn = np.cross(c3[: ntopq * 4].reshape(-1, 4, 3)[:, 1] - c3[: ntopq * 4].reshape(-1, 4, 3)[:, 0],
                  c3[: ntopq * 4].reshape(-1, 4, 3)[:, 3] - c3[: ntopq * 4].reshape(-1, 4, 3)[:, 0])
    bn = np.cross(c3[ntopq * 4:].reshape(-1, 3, 3)[:, 1] - c3[ntopq * 4:].reshape(-1, 3, 3)[:, 0],
                  c3[ntopq * 4:].reshape(-1, 3, 3)[:, 2] - c3[ntopq * 4:].reshape(-1, 3, 3)[:, 0])
    fn = np.vstack([qn, bn])
    fn = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    axis = np.argmax(np.abs(fn), axis=1)        # 0:X 1:Y 2:Z
    axis_loop = np.repeat(axis, np.concatenate([np.full(ntopq, 4), np.full(nring, 3)]))
    uv = np.zeros((len(loop_verts), 2), dtype=np.float32)
    m0 = axis_loop == 0
    m1 = axis_loop == 1
    m2 = axis_loop == 2
    uv[m0, 0] = c3[m0, 1] / UV_TILE
    uv[m0, 1] = c3[m0, 2] / UV_TILE
    uv[m1, 0] = c3[m1, 0] / UV_TILE
    uv[m1, 1] = c3[m1, 2] / UV_TILE
    uv[m2, 0] = c3[m2, 0] / UV_TILE
    uv[m2, 1] = c3[m2, 1] / UV_TILE
    uvl = me.uv_layers.new(name="UVMap")
    uvl.data.foreach_set("uv", uv.ravel())

    me.validate(verbose=False)
    me.update()
    me.calc_loop_triangles()

    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    obj["atlas_phase4_horizon"] = True
    obj["design_extent_m"] = [W, D]
    obj["summit_height_m"] = round(Hmax, 2)
    obj["buried_rim_depth_m"] = SKIRT
    obj["footprint_shape"] = "organic multi-harmonic lobe curve; continuous buried curved apron, no vertical skirt walls, no rectangular boundary"
    obj["snow_integration"] = "altitude+slope+warped noise+couloir concavity -> material slot & per-corner colour on one connected solid"

    # ---------------- mesh diagnostics ----------------------------------------
    all_edges = []
    for f in faces:
        for k in range(len(f)):
            a_e, b_e = f[k], f[(k + 1) % len(f)]
            all_edges.append((min(a_e, b_e), max(a_e, b_e)))
    edges_arr = np.asarray(all_edges, dtype=np.int64)
    uniq, counts = np.unique(edges_arr, axis=0, return_counts=True)
    boundary_edges = int((counts != 2).sum())
    # connectivity union-find over unique edges
    parent = np.arange(len(verts), dtype=np.int64)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for u, v in uniq:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
    roots = np.array([find(v) for v in range(len(verts))])
    ncomp = int(len(np.unique(roots)))
    # signed volume
    vol = 0.0
    vv = verts.astype(np.float64)
    obj["native_footprint_m"] = [round(float(vv[:, 0].max() - vv[:, 0].min()), 1), round(float(vv[:, 1].max() - vv[:, 1].min()), 1)]
    for f in faces:
        p0 = vv[f[0]]
        for k in range(1, len(f) - 1):
            vol += float(np.dot(p0, np.cross(vv[f[k]], vv[f[k + 1]]))) / 6.0

    tris = int(len(me.loop_triangles))
    verts_n = len(me.vertices)
    snow_tris = int(snow_face_top.sum() * 2)
    stats = {
        "asset": name,
        "blender": bpy.app.version_string,
        "objects": 1,
        "vertices": verts_n,
        "triangles": tris,
        "top_quads": int(ntopq),
        "vertical_skirt_quads": 0,
        "closed_underside_fan_triangles": int(nring),
        "footprint_shape": "organic multi-harmonic lobe curve (squircle domain with radius modulation); no straight edges, no box corners",
        "bury_band_radial_fraction": [0.84, 1.0],
        "rim_vertices_below_datum": int((z.ravel()[ring] < 0.0).sum()),
        "rim_min_z_m": round(float(z.ravel()[ring].min()), 3),
        "rim_max_z_m": round(float(z.ravel()[ring].max()), 3),
        "materials": [ROCK_NAME, SNOW_NAME],
        "material_slot_triangles": {ROCK_NAME: tris - snow_tris, SNOW_NAME: snow_tris},
        "snow_material_face_fraction": round(float(snow_face_top.mean()), 4),
        "snow_influenced_vertex_fraction": round(float((ns > 0.16).mean()), 4),
        "assertion_snow_not_cap_objects": "no separate snow or cap mesh objects exist",
        "bounds_blender_min": [round(float(v), 3) for v in vv.min(axis=0)],
        "bounds_blender_max": [round(float(v), 3) for v in vv.max(axis=0)],
        "native_size_xyz_incl_buried_rim": [round(float(v), 3) for v in (vv.max(axis=0) - vv.min(axis=0))],
        "native_footprint_xy_blender": [round(float(vv[:, 0].max() - vv[:, 0].min()), 2), round(float(vv[:, 1].max() - vv[:, 1].min()), 2)],
        "design_extent_xy_m": [W, D],
        "min_top_quad_normal_z": round(float((qn[:, 2] / (np.linalg.norm(qn, axis=1) + 1e-12)).min()), 4),
        "max_top_quad_normal_z": round(float((qn[:, 2] / (np.linalg.norm(qn, axis=1) + 1e-12)).max()), 4),
        "summit_height_m": round(Hmax, 2),
        "summit_above_datum_m": round(float(vv[:, 2].max()), 2),
        "buried_rim_depth_m": SKIRT,
        "grid": [nx, ny],
        "logical_cell_size_m": [round(W / (nx - 1), 3), round(D / (ny - 1), 3)],
        "connected_components": ncomp,
        "non_manifold_or_boundary_edges": boundary_edges,
        "closed_solid_volume_m3": round(vol, 1),
        "uv_tile_m": UV_TILE,
        "textures": ["Phase4_Horizon_rock_albedo.png", "Phase4_Horizon_rock_normal.png"],
        "snow_method": "integrated per-face material slot + per-corner vertex colour on the same connected mesh (no cap objects)",
        "build_seconds": round(time.time() - t0, 2),
    }
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)

    blend_path = SOURCES / f"{name}.blend"
    if export:
        bpy.ops.export_scene.gltf(
            filepath=str(EXPORTS / f"{name}.glb"), export_format="GLB", use_selection=True,
            export_apply=True, export_yup=True, export_texcoords=True, export_normals=True,
            export_tangents=False, export_materials="EXPORT", export_image_format="AUTO",
            export_cameras=False, export_lights=False, export_extras=False, export_animations=False,
            export_vertex_color="ACTIVE", export_all_vertex_colors=False,
        )
        glb = EXPORTS / f"{name}.glb"
        stats["glb_bytes"] = glb.stat().st_size
        stats["glb_mb"] = round(glb.stat().st_size / (1024 * 1024), 3)
        stats["glb"] = str(glb)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), compress=True)
    stats["blend_bytes"] = blend_path.stat().st_size
    stats["blend"] = str(blend_path)
    (SOURCES / f"{name}_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print("HORIZON_BUILT", json.dumps({k: stats[k] for k in ("asset", "triangles", "vertices", "native_size_xyz_incl_buried_rim", "summit_height_m", "rim_min_z_m", "rim_max_z_m", "snow_material_face_fraction", "snow_influenced_vertex_fraction", "glb_mb", "connected_components", "non_manifold_or_boundary_edges", "closed_solid_volume_m3", "build_seconds")}), flush=True)
    return stats


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = argv or list(ht.RANGES)
    for nm in names:
        if not nm.startswith("Phase4_HorizonRange"):
            nm = "Phase4_HorizonRange" + nm
        build_range(nm)
