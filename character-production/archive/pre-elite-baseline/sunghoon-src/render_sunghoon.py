"""Studio render script for Sunghoon as Prince Gumball.
Usage: blender -b out/sunghoon.blend --python render_sunghoon.py -- --engine eevee --prefix preview_sunghoon_iter1
"""
from __future__ import annotations
import argparse, math, sys, time
from pathlib import Path
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
TEX = HERE / "textures"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--engine", default="eevee")
ap.add_argument("--prefix", default="preview_sunghoon")
ap.add_argument("--shots", default="full,portrait,threequarter")
ap.add_argument("--samples", type=int, default=64)
args = ap.parse_args(argv)

scene = bpy.context.scene
# clean rest pose, no active action, frame 1
arm = bpy.data.objects.get("Sunghoon_Rig")
if arm and arm.animation_data:
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
scene.frame_set(1)


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------------------
# collection + cyclorama
# ---------------------------------------------------------------------------
col = bpy.data.collections.new("STUDIO_PREVIEW")
scene.collection.children.link(col)


def link_only(obj, collection=col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)


# smooth curved studio sweep
profile = []
for k in range(18):
    profile.append((-5.0 + (6.7) * k / 17, 0.0))
for k in range(1, 15):
    a = -math.pi / 2 + (math.pi / 2) * k / 14
    profile.append((1.70 + 0.72 * math.cos(a), 0.72 + 0.72 * math.sin(a)))
for k in range(1, 10):
    profile.append((2.42, 0.72 + (4.8 - 0.72) * k / 9))
xs = [-9 + 18 * i / 16 for i in range(17)]
verts, faces, uvs = [], [], []
for j, (y, z) in enumerate(profile):
    for i, x in enumerate(xs):
        verts.append((x, y, z))
for j in range(len(profile) - 1):
    for i in range(len(xs) - 1):
        a = j * len(xs) + i; b = a + 1; c = a + len(xs) + 1; d = a + len(xs)
        faces.append((a, b, c, d))
me = bpy.data.meshes.new("StudioSweep")
me.from_pydata(verts, [], faces)
me.update()
for p in me.polygons:
    p.use_smooth = True
ob = bpy.data.objects.new("StudioSweep", me)
col.objects.link(ob)
uvl = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        vi = me.loops[li].vertex_index
        j = vi // len(xs); i = vi % len(xs)
        uvl.data[li].uv = (i / (len(xs) - 1), j / (len(profile) - 1))

mat = bpy.data.materials.new("StudioBackdrop")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes.get("Principled BSDF")
img = bpy.data.images.load(str(TEX / "studio_backdrop.jpg"), check_existing=True)
tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = 'Linear'; tex.extension = 'EXTEND'
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.82
try:
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
except Exception:
    pass
try:
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 0.16
except Exception:
    pass
me.materials.append(mat)

# ---------------------------------------------------------------------------
# lights
# ---------------------------------------------------------------------------
def area(name, loc, target, power, color, size, shape='DISK'):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = power; ld.color = color; ld.shape = shape; ld.size = size
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.location = loc
    look_at(lo, target)
    return lo

# 3-point beauty setup with a rose key, cool lavender fill and warm rim
area("Key_RoseSoftbox", (-2.5, -3.4, 3.15), (0, 0, 1.35), 215, (1.0, 0.92, 0.86), 2.2)
area("Fill_Lavender", (2.8, -2.6, 2.15), (0, 0, 1.2), 70, (0.78, 0.80, 1.0), 3.0)
area("Rim_GoldRose", (1.35, 2.0, 3.0), (0, 0, 1.45), 280, (1.0, 0.66, 0.52), 1.4)
area("Rim_CoolLeft", (-1.9, 1.5, 2.3), (0, 0, 1.35), 130, (0.58, 0.54, 1.0), 1.3)
area("Top_Satin", (0.0, -0.2, 4.0), (0, 0, 1.5), 65, (1.0, 0.90, 0.95), 2.0)
# world
world = bpy.data.worlds.new("StudioWorld")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.035, 0.022, 0.06, 1)
bg.inputs[1].default_value = 0.20
scene.world = world

# ---------------------------------------------------------------------------
# cameras
# ---------------------------------------------------------------------------
def camera(name, loc, target, lens, res):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.sensor_fit = 'AUTO'
    co = bpy.data.objects.new(name, cd); col.objects.link(co)
    co.location = loc; look_at(co, target)
    cd.dof.use_dof = False
    return co, res

cams = {
    "full": camera("Cam_FullBody", (0.42, -5.65, 1.34), (-0.015, 0.0, 1.125), 82, (1120, 1500)),
    "portrait": camera("Cam_Portrait", (0.28, -1.82, 1.735), (0.0, -0.005, 1.70), 88, (1200, 1300)),
    "threequarter": camera("Cam_ThreeQuarter", (1.78, -5.05, 1.42), (-0.015, 0.0, 1.115), 78, (1120, 1500)),
}

# ---------------------------------------------------------------------------
# render settings
# ---------------------------------------------------------------------------
if args.engine == "cycles":
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = 'GPU'
    except Exception as e:
        print("GPU setup fail", e)
else:
    # Blender 5.3 uses BLENDER_EEVEE_NEXT
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine = 'BLENDER_EEVEE'
    try:
        scene.eevee.taa_render_samples = args.samples
        scene.eevee.use_raytracing = True
        scene.eevee.use_shadows = True
        scene.eevee.use_gtao = True
    except Exception as e:
        print("eevee settings:", e)

scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.image_settings.color_depth = '8'
scene.render.film_transparent = False
scene.render.resolution_percentage = 100
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print("view transform:", e)
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0

for shot in args.shots.split(","):
    if shot not in cams:
        continue
    cam, res = cams[shot]
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = res
    apath = OUT / f"{args.prefix}_{shot}.png"
    scene.render.filepath = str(apath)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[RENDER] {shot} -> {apath} ({time.time() - t:.1f}s)", flush=True)
