"""ATLAS Phase 4 horizon ranges - review plate staging and rendering.

Loads each authored .blend and renders 1024x768 review plates with Cycles:
golden-hour alpine sky, warm low sun, dusty valley floor and a depth-based warm
haze composited from the Mist pass.  Stage objects live only in this render
process and are never saved into the source .blend or exported to GLB.

Usage:
  blender -b --python horizon_render.py -- [A B C] [--only hero,detail,hazy,rear]
                                           [--samples 48] [--suffix _test] [--cpu]
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
PHASE4 = HERE.parent
SOURCES = PHASE4 / "sources"
RENDERS = PHASE4 / "renders"

# Camera positions are in each range's native Blender coordinates (Z up).
# "sun" = vector pointing from the scene toward the sun (azimuth/elevation baked in vector).
VIEWS = {
    "A": [
        {"name": "01_front_threequarter", "pos": (-560, -1350, 345), "target": (4, 0, 118), "lens": 53,
         "sun": (-0.60, -0.66, 0.46), "sun_energy": 4.3, "mist": 0.16, "fog": (0.76, 0.64, 0.50), "sky": 0.95},
        {"name": "02_ridge_detail", "pos": (-220, -845, 300), "target": (10, 20, 150), "lens": 58,
         "sun": (-0.64, -0.62, 0.45), "sun_energy": 4.4, "mist": 0.06, "fog": (0.78, 0.67, 0.54), "sky": 0.95},
        {"name": "03_hazy_distant", "pos": (210, -1880, 188), "target": (0, 0, 96), "lens": 62,
         "sun": (-0.52, -0.74, 0.38), "sun_energy": 4.0, "mist": 0.58, "fog": (0.79, 0.64, 0.47), "sky": 1.05},
        {"name": "04_orbit_rear", "pos": (640, 1380, 540), "target": (0, 10, 112), "lens": 47,
         "sun": (0.52, 0.66, 0.52), "sun_energy": 4.2, "mist": 0.14, "fog": (0.74, 0.66, 0.56), "sky": 0.95},
        {"name": "05_ground_low", "pos": (-655, -640, 14), "target": (-60, -26, 98), "lens": 24,
         "sun": (-0.60, -0.66, 0.42), "sun_energy": 4.2, "mist": 0.08, "fog": (0.77, 0.67, 0.55), "sky": 0.98},
    ],
    "B": [
        {"name": "01_front_threequarter", "pos": (-700, -1700, 398), "target": (0, 0, 92), "lens": 46,
         "sun": (-0.60, -0.66, 0.46), "sun_energy": 4.3, "mist": 0.17, "fog": (0.76, 0.64, 0.50), "sky": 0.95},
        {"name": "02_ridge_detail", "pos": (-210, -850, 275), "target": (20, 24, 120), "lens": 58,
         "sun": (-0.64, -0.62, 0.45), "sun_energy": 4.4, "mist": 0.06, "fog": (0.78, 0.67, 0.54), "sky": 0.95},
        {"name": "03_hazy_distant", "pos": (260, -1980, 188), "target": (0, 0, 82), "lens": 50,
         "sun": (-0.52, -0.74, 0.38), "sun_energy": 4.0, "mist": 0.58, "fog": (0.79, 0.64, 0.47), "sky": 1.05},
        {"name": "04_orbit_rear", "pos": (760, 1500, 545), "target": (0, 10, 95), "lens": 45,
         "sun": (0.52, 0.66, 0.52), "sun_energy": 4.2, "mist": 0.14, "fog": (0.74, 0.66, 0.56), "sky": 0.95},
        {"name": "05_ground_low", "pos": (-790, -680, 14), "target": (-50, -20, 82), "lens": 24,
         "sun": (-0.60, -0.66, 0.42), "sun_energy": 4.2, "mist": 0.08, "fog": (0.77, 0.67, 0.55), "sky": 0.98},
    ],
    "C": [
        {"name": "01_front_threequarter", "pos": (-548, -1420, 410), "target": (4, 0, 116), "lens": 50,
         "sun": (-0.60, -0.66, 0.46), "sun_energy": 4.3, "mist": 0.15, "fog": (0.76, 0.64, 0.50), "sky": 0.95},
        {"name": "02_cirque_detail", "pos": (185, -815, 315), "target": (24, 14, 138), "lens": 58,
         "sun": (-0.58, -0.68, 0.46), "sun_energy": 4.4, "mist": 0.06, "fog": (0.78, 0.67, 0.54), "sky": 0.95},
        {"name": "03_hazy_distant", "pos": (120, -1700, 176), "target": (0, 0, 92), "lens": 68,
         "sun": (-0.52, -0.74, 0.38), "sun_energy": 4.0, "mist": 0.58, "fog": (0.79, 0.64, 0.47), "sky": 1.05},
        {"name": "04_orbit_rear", "pos": (590, 1240, 520), "target": (0, 10, 112), "lens": 48,
         "sun": (0.52, 0.66, 0.52), "sun_energy": 4.2, "mist": 0.14, "fog": (0.74, 0.66, 0.56), "sky": 0.95},
        {"name": "05_ground_low", "pos": (-610, -655, 14), "target": (-25, -20, 94), "lens": 24,
         "sun": (-0.60, -0.66, 0.42), "sun_energy": 4.2, "mist": 0.08, "fog": (0.77, 0.67, 0.55), "sky": 0.98},
    ],
}


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def enable_gpu(cpu_only=False):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if cpu_only:
        scene.cycles.device = "CPU"
        return "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        chosen = None
        for backend in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                ok = False
                for dv in prefs.devices:
                    dv.use = dv.type == backend
                    if dv.use:
                        ok = True
                if ok:
                    chosen = backend
                    break
            except Exception:
                continue
        if chosen:
            scene.cycles.device = "GPU"
            return chosen
    except Exception as exc:
        print("GPU setup failed", exc)
    scene.cycles.device = "CPU"
    return "CPU"


def build_world(scene, sky_strength):
    world = bpy.data.worlds.new("HorizonSky")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.08
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = 0.0
    mr.inputs["To Max"].default_value = 1.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position = 0.0
    el[0].color = (0.90, 0.76, 0.60, 1.0)          # warm horizon glow
    el[1].position = 1.0
    el[1].color = (0.06, 0.16, 0.46, 1.0)          # deep blue zenith
    e = el.new(0.055)
    e.color = (0.60, 0.68, 0.86, 1.0)              # pale blue above the warm rim
    e = el.new(0.22)
    e.color = (0.23, 0.42, 0.78, 1.0)
    e = el.new(0.52)
    e.color = (0.11, 0.26, 0.62, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = sky_strength
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world
    world.mist_settings.start = 420.0
    world.mist_settings.depth = 3800.0
    world.mist_settings.falloff = "QUADRATIC"
    return world


def build_ground(scene):
    me = bpy.data.meshes.new("StageValleyFloor")
    S = 11000.0
    me.from_pydata([(-S, -S, 0.0), (S, -S, 0.0), (S, S, 0.0), (-S, S, 0.0)], [], [(0, 1, 2, 3)])
    me.update()
    obj = bpy.data.objects.new("StageValleyFloor", me)
    obj.location.z = -0.04          # valley floor settles just below the embedded datum (skirt continues to -36 m)
    scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("StageValleyFloor_Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = nt.nodes.new("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value = 0.006
    n1.inputs["Detail"].default_value = 7.0
    n1.inputs["Roughness"].default_value = 0.62
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 0.035
    n2.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    r = ramp.color_ramp.elements
    r[0].position = 0.30
    r[0].color = (0.300, 0.275, 0.200, 1.0)       # dry sage alluvial plain
    r[1].position = 0.70
    r[1].color = (0.470, 0.420, 0.330, 1.0)       # warm dusty alluvium
    e = r.new(0.5)
    e.color = (0.375, 0.340, 0.255, 1.0)
    mixn = nt.nodes.new("ShaderNodeMix")
    mixn.data_type = "RGBA"
    mixn.blend_type = "MULTIPLY"
    mixn.inputs[0].default_value = 0.34
    nt.links.new(geo.outputs["Position"], n1.inputs["Vector"])
    nt.links.new(geo.outputs["Position"], n2.inputs["Vector"])
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mixn.inputs[6])
    nt.links.new(n2.outputs["Color"], mixn.inputs[7])
    nt.links.new(mixn.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15
    me.materials.append(mat)
    return obj


def build_sun(scene, sun_vec, energy):
    sd = bpy.data.lights.new("StageSun", "SUN")
    sd.energy = energy
    sd.color = (1.0, 0.80, 0.60)
    sd.angle = math.radians(1.8)
    so = bpy.data.objects.new("StageSun", sd)
    scene.collection.objects.link(so)
    v = Vector(sun_vec).normalized()
    so.location = v * 2000.0
    so.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    return so


def build_compositor(scene, strength, fog_color):
    """Depth-based warm atmospheric haze via the Cycles Mist pass."""
    try:
        vl = bpy.context.view_layer
        vl.use_pass_mist = True
        ng = bpy.data.node_groups.new("HorizonHazeComp", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = ng.nodes.new("CompositorNodeRLayers")
        rl.scene = scene
        rl.location = (-640, 120)
        mul = ng.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = strength
        mul.use_clamp = True
        mul.location = (-340, -180)
        mixn = ng.nodes.new("ShaderNodeMix")
        mixn.data_type = "RGBA"
        mixn.blend_type = "MIX"
        mixn.location = (-60, 100)
        mixn.inputs[7].default_value = (*fog_color, 1.0)
        out = ng.nodes.new("NodeGroupOutput")
        out.location = (300, 100)
        ng.links.new(rl.outputs["Image"], mixn.inputs[6])
        ng.links.new(rl.outputs["Mist"], mul.inputs[0])
        ng.links.new(mul.outputs[0], mixn.inputs[0])
        ng.links.new(mixn.outputs[2], out.inputs[0])
        scene.compositing_node_group = ng
        scene.render.use_compositing = True
        return ng
    except Exception as exc:
        print("HORIZON_COMPOSITOR_UNAVAILABLE", exc, flush=True)
        scene.render.use_compositing = False
        return None


def stage_and_render(key, views, samples=48, res=(1024, 768), suffix="", cpu_only=False):
    name = "Phase4_HorizonRange" + key
    bpy.ops.wm.open_mainfile(filepath=str(SOURCES / f"{name}.blend"))
    scene = bpy.context.scene
    device = enable_gpu(cpu_only)
    print("HORIZON_RENDER_DEVICE", device, flush=True)
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 22
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = -0.42
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False

    world = None
    build_ground(scene)
    sun = build_sun(scene, (-0.6, -0.66, 0.46), 4.3)
    cd = bpy.data.cameras.new("StageCamera")
    cd.sensor_width = 36.0
    cd.sensor_fit = "HORIZONTAL"
    cd.clip_start = 2.0
    cd.clip_end = 30000.0
    cam = bpy.data.objects.new("StageCamera", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    for view in views:
        t0 = time.time()
        if world is not None:
            bpy.data.worlds.remove(world, do_unlink=True)
        world = build_world(scene, view.get("sky", 0.95))
        v = Vector(view["sun"]).normalized()
        sun.location = v * 2000.0
        sun.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
        sun.data.energy = view.get("sun_energy", 4.3)
        cam.location = Vector(view["pos"])
        cd.lens = view["lens"]
        look_at(cam, Vector(view["target"]))
        build_compositor(scene, view.get("mist", 0.15), view.get("fog", (0.76, 0.64, 0.50)))
        out = RENDERS / f"{name}_{view['name']}{suffix}.png"
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        print("HORIZON_RENDERED", str(out), "%.1fs" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    keys = []
    only = None
    suffix = ""
    samples = 48
    res = (1024, 768)
    cpu_only = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only":
            only = argv[i + 1].split(",")
            i += 2
        elif a == "--suffix":
            suffix = argv[i + 1]
            i += 2
        elif a == "--samples":
            samples = int(argv[i + 1])
            i += 2
        elif a == "--res":
            res = tuple(int(x) for x in argv[i + 1].split("x"))
            i += 2
        elif a == "--cpu":
            cpu_only = True
            i += 1
        else:
            keys.append(a[-1].upper() if a.upper().startswith("PHASE4") else a.upper())
            i += 1
    keys = keys or ["A", "B", "C"]
    for key in keys:
        views = VIEWS[key]
        if only:
            views = [v for v in views if any(o in v["name"] for o in only)]
        stage_and_render(key, views, samples=samples, res=res, suffix=suffix, cpu_only=cpu_only)
