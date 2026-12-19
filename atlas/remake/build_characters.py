"""Build the remade stylised Jay and Sunghoon characters with simple rigs.

Outputs `out/jay.glb` and `out/sunghoon.glb`. Each has one armature with
rigidly bone-parented body parts (no skin weights needed), an `Idle` or `Guitar`
action, and 1 Blender unit = 1 m.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from common import (  # noqa: E402
    MODELS_DIR, REMAKE_DIR, add_box, add_box_between, add_cone_between, add_cyl,
    add_ico, add_ring_torus, add_tube, add_uv_sphere, export_glb, link_mesh,
    make_mat, make_texture_mat, mesh_stats, print_stats, reset_scene, world_bbox,
)


# ---------------------------------------------------------------------------
# generic helpers
# ---------------------------------------------------------------------------
def tag(o, bone):
    if o is not None:
        o["bone"] = bone
    return o


def loft(name, rings, mat, bone, sides=18, uv=False):
    """Lofted elliptical torso/garment. rings = [(z, rx, ry), ...]."""
    verts = []
    uvs = []
    zmin = rings[0][0]
    for (z, rx, ry) in rings:
        for j in range(sides):
            a = 2 * math.pi * j / sides
            verts.append((rx * math.cos(a), ry * math.sin(a), z))
            uvs.append((j / sides * 2.0, z * 2.6))
    faces = []
    for i in range(len(rings) - 1):
        for j in range(sides):
            a = i * sides + j
            b = i * sides + (j + 1) % sides
            c = (i + 1) * sides + (j + 1) % sides
            d = (i + 1) * sides + j
            faces.append((a, b, c, d))
    faces.append(tuple(range(sides - 1, -1, -1)))
    faces.append(tuple((len(rings) - 1) * sides + j for j in range(sides)))
    o = link_mesh(name, verts, faces, mat, smooth=True)
    if uv:
        layer = o.data.uv_layers.new(name="UVMap")
        for poly in o.data.polygons:
            for li in poly.loop_indices:
                vi = o.data.loops[li].vertex_index
                layer.data[li].uv = uvs[vi]
    return tag(o, bone)


def create_armature(name, bones):
    arm_data = bpy.data.armatures.new(name + "Rig")
    arm = bpy.data.objects.new(name + "Rig", arm_data)
    bpy.context.collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, (head, tail, parent) in bones.items():
        eb = arm_data.edit_bones.new(bname)
        eb.head = head
        eb.tail = tail
        eb.use_connect = False
        if parent:
            eb.parent = arm_data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


def join_by_bone(prefix):
    groups = {}
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            b = o.get("bone", "chest")
            groups.setdefault(b, []).append(o)
    out = {}
    for bone, objs in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(objs) > 1:
            bpy.ops.object.join()
        active = bpy.context.view_layer.objects.active
        active.name = f"{prefix}_{bone}"
        active["bone"] = bone
        out[bone] = active
    return out


def attach_to_bones(arm, meshes):
    for bone, obj in meshes.items():
        obj.parent = arm
        obj.parent_type = "BONE"
        obj.parent_bone = bone
        obj.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()


def action_reset(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def make_action(arm, name, pose_fn, frames, action_name=None):
    """Create an action with small looping pose offsets."""
    arm.animation_data_create()
    action = bpy.data.actions.new(action_name or name)
    action.use_fake_user = True
    arm.animation_data.action = action
    for f in frames:
        action_reset(arm)
        pose_fn(arm, f)
        for pb in arm.pose.bones:
            pb.keyframe_insert(data_path="rotation_euler", frame=f, group=pb.name)
    return action


# ---------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------
def make_char_materials(jay):
    m = {}
    if jay:
        m.update({
            "skin": make_mat("SkinJay", "#e8c4a5", rough=0.72),
            "skin_shadow": make_mat("SkinJayShadow", "#d6a98a", rough=0.8),
            "hair": make_mat("HairJay", "#241e24", rough=0.62),
            "brow": make_mat("BrowJay", "#221a19", rough=0.7),
            "lip": make_mat("LipJay", "#b45a5a", rough=0.65),
            "iris": make_mat("IrisJay", "#4a2c22", rough=0.25),
            "eye_white": make_mat("EyeWhite", "#f4eee4", rough=0.35),
            "pupil": make_mat("Pupil", "#0d0b0d", rough=0.2),
            "mole": make_mat("Mole", "#3b241e", rough=0.8),
            "shirt": make_mat("PlaidRed", "#b3202a", rough=0.88),
            "shirt_dark": make_mat("PlaidCharcoal", "#26242b", rough=0.9),
            "shirt_cream": make_mat("PlaidCream", "#d8cfc2", rough=0.88),
            "shirt_tex": make_texture_mat("PlaidTex", REMAKE_DIR / "textures" / "plaid_red.png", rough=0.88),
            "jeans": make_mat("JeansBlue", "#2c3e66", rough=0.9),
            "cuff": make_mat("JeansCuff", "#47628c", rough=0.88),
            "shoe": make_mat("SneakerRed", "#a23a2e", rough=0.75),
            "sole": make_mat("SneakerSole", "#f2efe8", rough=0.8),
            "guitar": make_mat("GuitarWood", "#3a1d16", rough=0.42),
            "guitar_light": make_mat("GuitarPickguard", "#d8cfc2", rough=0.5),
            "guitar_neck": make_mat("GuitarNeck", "#6a4024", rough=0.55),
            "metal": make_mat("GuitarMetal", "#b9b6ad", rough=0.35, metallic=0.7),
            "guitar_red": make_mat("GuitarRed", "#8e2a32", rough=0.45),
        })
    else:
        m.update({
            "skin": make_mat("SkinSunghoon", "#f2ded6", rough=0.68),
            "skin_shadow": make_mat("SkinSunghoonShadow", "#d8b8b0", rough=0.78),
            "hair": make_mat("HairSunghoon", "#241a1a", rough=0.6),
            "brow": make_mat("BrowSunghoon", "#221918", rough=0.7),
            "lip": make_mat("LipSunghoon", "#b45a5a", rough=0.65),
            "iris": make_mat("IrisSunghoon", "#3f2c24", rough=0.25),
            "eye_white": make_mat("EyeWhite", "#f4eee4", rough=0.35),
            "pupil": make_mat("Pupil", "#0d0b0d", rough=0.2),
            "mole": make_mat("Mole", "#3b241e", rough=0.8),
            "tunic": make_mat("TunicPink", "#ff0a63", rough=0.86),
            "tunic_dark": make_mat("TunicDarkPink", "#ca0452", rough=0.88),
            "sleeve": make_mat("PuffSleevePink", "#ff7ea0", rough=0.88),
            "slit": make_mat("SleeveSlitMagenta", "#c5006c", rough=0.88),
            "yoke": make_mat("YokePurple", "#7d0750", rough=0.86),
            "trousers": make_mat("TrousersDarkPink", "#d90354", rough=0.88),
            "shoe": make_mat("ShoeViolet", "#5b2a86", rough=0.6),
            "sole": make_mat("ShoeSoleDark", "#2f1647", rough=0.75),
            "gold": make_mat("Gold", "#f2c14e", rough=0.28, metallic=0.75),
            "jewel": make_mat("JewelBlue", "#2f6bff", rough=0.18, metallic=0.25),
        })
    m["shirt_tex"] = m.get("shirt_tex")
    return m


# ---------------------------------------------------------------------------
# face + hair
# ---------------------------------------------------------------------------
def build_face(m, is_jay):
    skin, hair, brow, lip = m["skin"], m["hair"], m["brow"], m["lip"]
    # head: slightly longer than wide, chin at ~1.50 m
    tag(add_uv_sphere("Head", (0, -0.005, 1.63), (0.096, 0.103, 0.130), skin,
                      segments=24, rings=16), "head")
    # ears
    for sx in (-1, 1):
        tag(add_uv_sphere(f"Ear{sx}", (sx * 0.097, -0.005, 1.625),
                          (0.017, 0.022, 0.034), skin, segments=10, rings=8), "head")
    # nose: bridge + rounded tip
    tag(add_uv_sphere("NoseBridge", (0, -0.096, 1.635), (0.012, 0.017, 0.036), skin,
                      segments=12, rings=8), "head")
    tag(add_uv_sphere("NoseTip", (0, -0.103, 1.599), (0.021, 0.027, 0.023), skin,
                      segments=14, rings=8), "head")
    # eye whites, irises, pupils, catchlights
    for sx in (-1, 1):
        ex = sx * 0.038
        tag(add_uv_sphere(f"EyeWhite{sx}", (ex, -0.096, 1.642),
                          (0.024, 0.013, 0.0155), m["eye_white"], segments=16, rings=8), "head")
        tag(add_uv_sphere(f"Iris{sx}", (ex, -0.106, 1.642),
                          (0.0115, 0.0065, 0.0115), m["iris"], segments=14, rings=8), "head")
        tag(add_uv_sphere(f"Pupil{sx}", (ex, -0.1105, 1.642),
                          (0.0055, 0.004, 0.0055), m["pupil"], segments=10, rings=6), "head")
        tag(add_uv_sphere(f"Glint{sx}", (ex - 0.0035, -0.1135, 1.646),
                          (0.0028, 0.002, 0.0028), m["eye_white"], segments=6, rings=4), "head")
        # eyebrows
        tilt = 0.10 if sx > 0 else -0.10
        tag(add_uv_sphere(f"Brow{sx}", (ex, -0.102, 1.676 + (0.004 if not is_jay else 0)),
                          (0.032, 0.010, 0.007), brow, segments=12, rings=6,
                          rot=(0, tilt, 0)), "head")
    # lips
    tag(add_uv_sphere("LipUpper", (0, -0.1005, 1.557), (0.028, 0.009, 0.006), lip,
                      segments=14, rings=6), "head")
    tag(add_uv_sphere("LipLower", (0, -0.0995, 1.547), (0.026, 0.010, 0.007), lip,
                      segments=14, rings=6), "head")
    # moles: signature marks
    if is_jay:
        tag(add_uv_sphere("MoleJayGlabella", (0.0, -0.1030, 1.687),
                          (0.0045, 0.0028, 0.0045), m["mole"], segments=8, rings=4), "head")
    else:
        for i, p in enumerate([(0.018, -0.1040, 1.658), (-0.052, -0.1000, 1.610),
                               (0.020, -0.1010, 1.522)]):
            tag(add_uv_sphere(f"MoleSunghoon{i}", p, (0.0040, 0.0025, 0.0040),
                              m["mole"], segments=8, rings=4), "head")

    # --- hair masses
    tag(add_uv_sphere("HairBack", (0, 0.021, 1.678), (0.108, 0.098, 0.113), hair,
                      segments=24, rings=14), "head")
    tag(add_uv_sphere("HairTop", (0, -0.004, 1.722), (0.103, 0.098, 0.076), hair,
                      segments=24, rings=12), "head")
    for sx in (-1, 1):
        tag(add_uv_sphere(f"HairSide{sx}", (sx * 0.088, 0.012, 1.642),
                          (0.035, 0.062, 0.088), hair, segments=16, rings=10), "head")
    tag(add_uv_sphere("HairNape", (0, 0.050, 1.602), (0.090, 0.060, 0.080), hair,
                      segments=18, rings=10), "head")

    if is_jay:
        # curtain fringe: two asymmetric centre-parted locks + a few wispy strands
        locks = [
            ([(-0.006, -0.078, 1.758), (-0.034, -0.104, 1.718), (-0.060, -0.104, 1.666), (-0.062, -0.084, 1.607)],
             [0.034, 0.043, 0.036, 0.014]),
            ([(0.012, -0.079, 1.758), (0.040, -0.104, 1.718), (0.061, -0.102, 1.662), (0.064, -0.083, 1.605)],
             [0.034, 0.042, 0.035, 0.014]),
            ([(-0.012, -0.085, 1.765), (-0.006, -0.108, 1.702), (0.015, -0.106, 1.644)],
             [0.030, 0.029, 0.011]),
            ([(-0.047, -0.082, 1.745), (-0.082, -0.080, 1.705), (-0.092, -0.056, 1.640)],
             [0.028, 0.030, 0.012]),
            ([(0.052, -0.080, 1.742), (0.085, -0.075, 1.700), (0.095, -0.050, 1.638)],
             [0.027, 0.029, 0.012]),
        ]
        for i, (pts, rad) in enumerate(locks):
            tag(add_tube(f"JayHairLock{i}", pts, rad, hair, sides=7, wobble=0.025,
                         seed=3 + i), "head")
    else:
        # swept-up quiff / structured crown, off-centre part
        quiff = [
            ([(0.0, -0.078, 1.744), (-0.026, -0.100, 1.785), (-0.010, -0.065, 1.816), (0.018, -0.022, 1.804)],
             [0.039, 0.048, 0.042, 0.019]),
            ([(0.040, -0.077, 1.742), (0.060, -0.085, 1.783), (0.052, -0.045, 1.812), (0.026, -0.010, 1.804)],
             [0.032, 0.040, 0.032, 0.015]),
            ([(-0.040, -0.076, 1.741), (-0.060, -0.082, 1.777), (-0.050, -0.042, 1.798), (-0.025, -0.015, 1.794)],
             [0.030, 0.036, 0.030, 0.014]),
            ([(-0.018, -0.052, 1.765), (-0.006, -0.070, 1.797), (0.015, -0.046, 1.814)],
             [0.026, 0.031, 0.012]),
        ]
        for i, (pts, rad) in enumerate(quiff):
            tag(add_tube(f"SunghoonQuiff{i}", pts, rad, hair, sides=7, wobble=0.025,
                         seed=13 + i), "head")
        for sx in (-1, 1):
            tag(add_tube(f"Sideburn{sx}", [(sx * 0.093, -0.015, 1.672),
                                            (sx * 0.095, -0.016, 1.618),
                                            (sx * 0.092, -0.018, 1.572)],
                         [0.019, 0.014, 0.006], hair, sides=6), "head")


# ---------------------------------------------------------------------------
# body + clothes
# ---------------------------------------------------------------------------
def build_body(m, is_jay, pose):
    skin = m["skin"]
    # neck
    tag(add_tube("Neck", [(0, 0, 1.43), (0, 0, 1.50), (0, 0, 1.565)],
                 [0.058, 0.053, 0.050], skin, sides=12), "neck")
    # hips / trousers top
    pants = m["jeans"] if is_jay else m["trousers"]
    loft("Hips", [(0.845, 0.165, 0.105), (0.905, 0.184, 0.116), (0.985, 0.178, 0.113),
                  (1.035, 0.168, 0.106)], pants, "pelvis", sides=20)
    # torso
    torso_mat = m["shirt_tex"] if is_jay else m["tunic"]
    loft("Torso", [(0.955, 0.175, 0.110), (1.02, 0.166, 0.105), (1.10, 0.153, 0.098),
                   (1.20, 0.175, 0.110), (1.32, 0.205, 0.124), (1.41, 0.228, 0.130),
                   (1.465, 0.188, 0.107)], torso_mat, "chest", sides=20, uv=is_jay)
    # shoulders (sleeve colour)
    for sx, bn in ((1, "upper_arm.L"), (-1, "upper_arm.R")):
        if is_jay:
            mat = m["shirt"]
            rad = 0.070
        else:
            mat = m["sleeve"]
            rad = 0.092
        tag(add_uv_sphere(f"Shoulder{sx}", (sx * 0.225, 0.0, 1.405),
                          (rad, rad, rad), mat, segments=16, rings=10), bn)
    if is_jay:
        # collar flaps, placket and buttons
        tag(add_ring_torus("ShirtCollar", (0, -0.006, 1.472), 0.070, 0.018,
                           m["shirt_dark"], rot=(0, 0, 0), segments=20, minor_segments=6), "chest")
        for sx in (-1, 1):
            tag(add_box(f"CollarFlap{sx}", (sx * 0.045, -0.095, 1.443),
                        (0.070, 0.018, 0.058), m["shirt_dark"],
                        rot=(0.18, 0, sx * 0.22)), "chest")
        tag(add_box("Placket", (0, -0.117, 1.205), (0.020, 0.014, 0.455), m["shirt_cream"]), "chest")
        for i, z in enumerate((1.02, 1.10, 1.19, 1.28, 1.37, 1.43)):
            tag(add_uv_sphere(f"ShirtButton{i}", (0, -0.128, z), (0.009, 0.006, 0.009),
                              m["shirt_cream"] if i % 2 else m["shirt_dark"], segments=8, rings=4), "chest")
        tag(add_box("ChestPocket", (0.110, -0.121, 1.325), (0.075, 0.012, 0.080),
                    m["shirt_dark"], rot=(0, 0, -0.10)), "chest")
        tag(add_box("PocketTop", (0.110, -0.127, 1.365), (0.078, 0.013, 0.014),
                    m["shirt_cream"], rot=(0, 0, -0.10)), "chest")
    else:
        # purple yoke over the shoulders + gold crest/collar + belt + buckle
        loft("Yoke", [(1.285, 0.211, 0.128), (1.36, 0.226, 0.133), (1.43, 0.240, 0.136),
                      (1.468, 0.207, 0.118)], m["yoke"], "chest", sides=20)
        tag(add_ring_torus("GoldCollar", (0, -0.004, 1.478), 0.073, 0.017,
                           m["gold"], segments=20, minor_segments=6), "chest")
        # gold crest with blue jewel at the centre chest
        tag(add_uv_sphere("CrestGold", (0, -0.129, 1.333), (0.048, 0.019, 0.058),
                          m["gold"], segments=14, rings=8), "chest")
        tag(add_uv_sphere("CrestJewel", (0, -0.148, 1.333), (0.024, 0.012, 0.031),
                          m["jewel"], segments=12, rings=8), "chest")
        for sx in (-1, 1):
            tag(add_cyl(f"CrestChain{sx}", (sx * 0.060, -0.120, 1.438),
                        (sx * 0.025, -0.133, 1.362), 0.010, m["gold"], sides=6), "chest")
        # belt band and buckle
        loft("Belt", [(1.026, 0.172, 0.109), (1.085, 0.176, 0.113)],
             m["yoke"], "pelvis", sides=20)
        tag(add_box("Buckle", (0, -0.119, 1.056), (0.090, 0.030, 0.075), m["gold"]), "pelvis")
        tag(add_uv_sphere("BuckleJewel", (0, -0.139, 1.056), (0.025, 0.012, 0.031),
                          m["jewel"], segments=12, rings=8), "pelvis")
        # a lighter trim at the hem of the tunic
        tag(add_ring_torus("TunicHem", (0, 0, 0.968), 0.176, 0.012,
                           m["gold"], rot=(0, 0, 0), segments=24, minor_segments=5), "chest")

    # --- arms
    for side, sgn in (("L", 1), ("R", -1)):
        sh = Vector(pose[f"shoulder{side}"])
        el = Vector(pose[f"elbow{side}"])
        wr = Vector(pose[f"wrist{side}"])
        hc = Vector(pose[f"hand{side}"])
        # upper arm
        if is_jay:
            r0, r1 = 0.064, 0.050
            mat_u = m["shirt"]
        else:
            r0, r1 = 0.082, 0.066
            mat_u = m["sleeve"]
        tag(add_tube(f"UpperArm{side}", [sh, sh.lerp(el, 0.45), el], [r0, (r0 + r1) * 0.5, r1],
                     mat_u, sides=12, wobble=0.02), f"upper_arm.{side}")
        if not is_jay:
            # puff sleeve lobe and magenta slit line
            mid = sh.lerp(el, 0.45)
            tag(add_uv_sphere(f"Puff{side}", mid, (0.095, 0.088, 0.105), m["sleeve"],
                              segments=16, rings=10), f"upper_arm.{side}")
            tag(add_tube(f"PuffSlit{side}", [sh.lerp(el, 0.22) + Vector((sgn * 0.060, 0.035, 0.015)),
                                               sh.lerp(el, 0.68) + Vector((sgn * 0.045, 0.060, -0.02))],
                         [0.013, 0.009], m["slit"], sides=6), f"upper_arm.{side}")
        # forearm
        if is_jay:
            mat_f = m["shirt"]
            fr0, fr1 = 0.049, 0.038
        else:
            mat_f = m["slit"]
            fr0, fr1 = 0.050, 0.040
        tag(add_tube(f"Forearm{side}", [el, el.lerp(wr, 0.55), wr], [fr0, (fr0 + fr1) * 0.5, fr1],
                     mat_f, sides=12), f"forearm.{side}")
        # cuff band
        d = (wr - el).normalized()
        cuff_mat = m["cuff"] if is_jay else m["yoke"]
        tag(add_tube(f"Cuff{side}", [wr - d * 0.075, wr + d * 0.005], [fr1 + 0.007, fr1 + 0.008],
                     cuff_mat, sides=12), f"forearm.{side}")
        # hand
        tag(add_uv_sphere(f"Hand{side}", hc, (0.043, 0.038, 0.052), skin,
                          segments=16, rings=10), f"hand.{side}")
        # thumb
        tag(add_uv_sphere(f"Thumb{side}", hc + Vector((-sgn * 0.025, -0.025, 0.012)),
                          (0.019, 0.024, 0.028), skin, segments=10, rings=6), f"hand.{side}")

    # --- legs
    for side, sgn in (("L", 1), ("R", -1)):
        x = sgn * 0.096
        hip = Vector((x, 0, 0.93))
        knee = Vector((x * 1.02, -0.005, 0.53))
        ankle = Vector((x * 1.03, 0.010, 0.108))
        toe = Vector((x * 1.03, -0.15, 0.035))
        tag(add_tube(f"Thigh{side}", [hip, hip.lerp(knee, 0.5), knee], [0.100, 0.089, 0.078],
                     pants, sides=12, wobble=0.015), f"thigh.{side}")
        tag(add_uv_sphere(f"Knee{side}", knee, (0.078, 0.078, 0.075), pants,
                          segments=14, rings=8), f"shin.{side}")
        tag(add_tube(f"Shin{side}", [knee, knee.lerp(ankle, 0.5), ankle],
                     [0.076, 0.065, 0.052], pants, sides=12), f"shin.{side}")
        if is_jay:
            # rolled denim cuff
            tag(add_tube(f"JeansCuff{side}", [(x * 1.03, 0.004, 0.175), (x * 1.03, 0.006, 0.255)],
                         [0.066, 0.064], m["cuff"], sides=12), f"shin.{side}")
        else:
            # purple side seam
            tag(add_cyl(f"SideSeam{side}", (x + sgn * 0.092, 0.0, 0.18),
                        (x + sgn * 0.102, 0.0, 0.94), 0.008, m["yoke"], sides=5), f"thigh.{side}")
        # shoe: a rounded body + sole + toe cap
        tag(add_uv_sphere(f"Shoe{side}", (x * 1.03, -0.060, 0.058), (0.080, 0.155, 0.064),
                          m["shoe"], segments=18, rings=10), f"foot.{side}")
        tag(add_box(f"Sole{side}", (x * 1.03, -0.062, 0.023), (0.160, 0.308, 0.032),
                    m["sole"]), f"foot.{side}")
        if is_jay:
            tag(add_uv_sphere(f"ToeCap{side}", (x * 1.03, -0.170, 0.050),
                              (0.074, 0.063, 0.050), m["sole"], segments=14, rings=8), f"foot.{side}")
            tag(add_box(f"Lace{side}", (x * 1.03, -0.070, 0.111), (0.045, 0.110, 0.014),
                        m["sole"], rot=(0.15, 0, 0)), f"foot.{side}")
        else:
            tag(add_box(f"ShoeTrim{side}", (x * 1.03, -0.145, 0.080), (0.090, 0.035, 0.020),
                        m["gold"]), f"foot.{side}")

    # --- collar bones are not modelled; torso already covers the shoulder seam.


def build_jay_props(m, pose):
    # six-string axe-guitar across the body; a stylised double-cut electric shape
    B = Vector((0.015, -0.252, 1.075))
    u = Vector((0.70, 0.0, 0.714)).normalized()      # neck direction
    n = Vector((0, 1, 0))
    ang = math.atan2(u.x, u.z)
    # body lobes
    tag(add_uv_sphere("GuitarBodyLower", B, (0.155, 0.040, 0.195), m["guitar"],
                      segments=20, rings=12, rot=(0, ang, 0)), "chest")
    tag(add_uv_sphere("GuitarBodyUpper", B + u * 0.155, (0.115, 0.037, 0.135), m["guitar"],
                      segments=18, rings=10, rot=(0, ang, 0)), "chest")
    # contrasting pickguard plate, slightly forward
    tag(add_uv_sphere("GuitarPickguard", B + u * 0.035 + Vector((0, -0.025, 0.01)),
                      (0.095, 0.022, 0.135), m["guitar_light"], segments=16, rings=8,
                      rot=(0, ang, 0)), "chest")
    # axe blade / horns on the body (two dark wedges)
    for side in (-1, 1):
        w = Vector((-u.z, 0, u.x)) * side
        p = B + w * 0.12 - u * 0.05
        tag(add_cone_between(f"GuitarHorn{side}", p, p + w * 0.13 + u * 0.03, 0.05, 0.005,
                             m["guitar_red"], sides=5), "chest")
    # neck
    p0 = B + u * 0.235
    p1 = B + u * 0.610
    tag(add_box_between("GuitarNeck", p0 + Vector((0, -0.006, 0)), p1 + Vector((0, -0.006, 0)),
                        0.058, 0.035, m["guitar_neck"], up=(0, 1, 0)), "chest")
    # fret board line and bridge
    for i in range(5):
        p = p0.lerp(p1, (i + 0.5) / 5) + Vector((0, -0.027, 0))
        tag(add_box(f"Fret{i}", p, (0.012, 0.012, 0.058), m["metal"], rot=(0, -ang, 0)), "chest")
    # headstock
    tag(add_box("GuitarHeadstock", B + u * 0.685 + Vector((0, -0.004, 0)),
                (0.135, 0.038, 0.135), m["guitar"], rot=(0, -ang, 0)), "chest")
    for i in range(3):
        off = Vector((-u.z, 0, u.x)) * (0.032 * (i - 1))
        tag(add_uv_sphere(f"Tuner{i}", B + u * 0.70 + off + Vector((0, -0.030, 0)),
                          (0.018, 0.014, 0.018), m["metal"], segments=8, rings=6), "chest")
    # bridge and strings
    bridge = B - u * 0.065 + Vector((0, -0.035, 0))
    tag(add_box("GuitarBridge", bridge, (0.085, 0.025, 0.035), m["metal"], rot=(0, -ang, 0)), "chest")
    for i in range(4):
        off = Vector((-u.z, 0, u.x)) * (0.013 * (i - 1.5))
        tag(add_cyl(f"String{i}", bridge + off, p1 + off + Vector((0, -0.025, 0)), 0.0032,
                    m["metal"], sides=4), "chest")
    # shoulder strap, a brown band from the guitar over the right shoulder
    tag(add_cyl("GuitarStrapA", (B + u * 0.14 + Vector((-0.08, 0.00, 0.12))),
                (-0.16, -0.03, 1.42), 0.025, m["guitar_neck"], sides=5), "chest")
    tag(add_cyl("GuitarStrapB", (-0.16, -0.03, 1.42), (-0.02, 0.10, 1.43),
                0.025, m["guitar_neck"], sides=5), "chest")


def build_sunghoon_props(m, pose):
    # royal scepter in the left hand: gold shaft, blue crystal, gold ring
    x, y = pose["handL"][0], pose["handL"][1] - 0.005
    top_z, bot_z = 1.615, 0.56
    tag(add_cyl("ScepterShaft", (x, y, bot_z), (x, y, top_z), 0.020, m["gold"], sides=8), "chest")
    tag(add_cyl("ScepterGrip", (x, y, 0.96), (x, y, 1.10), 0.028, m["yoke"], sides=8), "chest")
    for z in (0.66, 1.28, 1.48):
        tag(add_ring_torus(f"ScepterBand{z}", (x, y, z), 0.031, 0.012, m["gold"],
                           segments=16, minor_segments=5), "chest")
    tag(add_ring_torus("ScepterCrown", (x, y, top_z + 0.07), 0.078, 0.021, m["gold"],
                       segments=20, minor_segments=6), "chest")
    tag(add_uv_sphere("ScepterJewel", (x, y, top_z + 0.075), (0.050, 0.050, 0.060),
                      m["jewel"], segments=16, rings=10), "chest")
    for i in range(4):
        a = i * math.pi * 0.5 + math.pi * 0.25
        p = Vector((x + math.cos(a) * 0.085, y, top_z + 0.07 + math.sin(a) * 0.085))
        q = Vector((x + math.cos(a) * 0.125, y, top_z + 0.07 + math.sin(a) * 0.125))
        tag(add_cone_between(f"ScepterSpike{i}", p, q, 0.023, 0.003, m["gold"], sides=5), "chest")
    # tilted gold crown on the head: band + spikes + blue jewels
    cz = 1.775
    tag(add_ring_torus("CrownBand", (0, 0.006, cz), 0.103, 0.020, m["gold"],
                       segments=24, minor_segments=6), "head")
    for i in range(6):
        a = i * math.tau / 6 + 0.2
        p = Vector((math.cos(a) * 0.095, 0.006 + math.sin(a) * 0.095, cz + 0.012))
        q = Vector((math.cos(a) * 0.098, 0.006 + math.sin(a) * 0.098, cz + 0.105))
        tag(add_cone_between(f"CrownSpike{i}", p, q, 0.024, 0.003, m["gold"], sides=5), "head")
        tag(add_uv_sphere(f"CrownJewel{i}", p + Vector((0, -0.014, 0.028)),
                          (0.013, 0.012, 0.016), m["jewel"], segments=8, rings=6), "head")
    tag(add_uv_sphere("CrownGemFront", (0.0, -0.101, cz + 0.012),
                      (0.024, 0.015, 0.026), m["jewel"], segments=12, rings=8), "head")


# ---------------------------------------------------------------------------
# armature definitions
# ---------------------------------------------------------------------------
def make_bones(pose):
    Lsh, Lel, Lwr, Lha = (Vector(pose[k]) for k in ("shoulderL", "elbowL", "wristL", "handL"))
    Rsh, Rel, Rwr, Rha = (Vector(pose[k]) for k in ("shoulderR", "elbowR", "wristR", "handR"))
    b = {
        "root": ((0, 0, 0), (0, 0, 0.12), None),
        "pelvis": ((0, 0, 0.92), (0, 0, 1.03), "root"),
        "spine": ((0, 0, 1.03), (0, 0, 1.24), "pelvis"),
        "chest": ((0, 0, 1.24), (0, 0, 1.45), "spine"),
        "neck": ((0, 0, 1.45), (0, 0, 1.55), "chest"),
        "head": ((0, 0, 1.55), (0, 0, 1.78), "neck"),
    }
    for side, sh, el, wr, ha in (("L", Lsh, Lel, Lwr, Lha), ("R", Rsh, Rel, Rwr, Rha)):
        b[f"upper_arm.{side}"] = (sh, el, "chest")
        b[f"forearm.{side}"] = (el, wr, f"upper_arm.{side}")
        d = (ha - wr).normalized() if (ha - wr).length > 1e-5 else Vector((0, 0, 1))
        b[f"hand.{side}"] = (wr, wr + d * 0.10, f"forearm.{side}")
    for side, sx in (("L", 1), ("R", -1)):
        x = sx * 0.096
        b[f"thigh.{side}"] = ((x, 0, 0.93), (x * 1.02, -0.005, 0.53), "pelvis")
        b[f"shin.{side}"] = ((x * 1.02, -0.005, 0.53), (x * 1.03, 0.01, 0.108), f"thigh.{side}")
        b[f"foot.{side}"] = ((x * 1.03, 0.01, 0.108), (x * 1.03, -0.15, 0.035), f"shin.{side}")
    return b


def pose_vectors_for(is_jay):
    if is_jay:
        # Jay: left hand on guitar neck (+X), right hand over the strings
        p = {
            "shoulderL": (0.235, 0.0, 1.410),
            "elbowL": (0.315, -0.070, 1.215),
            "wristL": (0.420, -0.200, 1.350),
            "handL": (0.437, -0.225, 1.370),
            "shoulderR": (-0.235, 0.0, 1.410),
            "elbowR": (-0.330, -0.075, 1.225),
            "wristR": (-0.175, -0.245, 1.150),
            "handR": (-0.135, -0.270, 1.135),
        }
    else:
        # Sunghoon: left hand holding the scepter, right arm relaxed at his side
        p = {
            "shoulderL": (0.235, 0.0, 1.410),
            "elbowL": (0.335, -0.030, 1.215),
            "wristL": (0.385, -0.155, 1.155),
            "handL": (0.393, -0.176, 1.140),
            "shoulderR": (-0.235, 0.0, 1.410),
            "elbowR": (-0.285, -0.010, 1.185),
            "wristR": (-0.285, -0.045, 0.985),
            "handR": (-0.285, -0.060, 0.940),
        }
    return p


def build_character(is_jay):
    reset_scene()
    name = "Jay" if is_jay else "Sunghoon"
    m = make_char_materials(is_jay)
    pose = pose_vectors_for(is_jay)
    build_face(m, is_jay)
    build_body(m, is_jay, pose)
    if is_jay:
        build_jay_props(m, pose)
    else:
        build_sunghoon_props(m, pose)

    bones = make_bones(pose)
    arm = create_armature(name, bones)
    meshes = join_by_bone(name)
    attach_to_bones(arm, meshes)

    # clips: Jay strums, Sunghoon idles. Small loops on top of the rest pose.
    bpy.context.scene.render.fps = 24
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 96
    frames = [1, 13, 25, 37, 49, 61, 73, 85, 96]

    if is_jay:
        def guitar(arm_, f):
            t = (f - 1) / 95.0
            w = 2 * math.pi * t
            arm_.pose.bones["upper_arm.R"].rotation_euler[0] = 0.055 * math.sin(w * 3)
            arm_.pose.bones["forearm.R"].rotation_euler[2] = 0.105 * math.sin(w * 3 + 0.7)
            arm_.pose.bones["hand.R"].rotation_euler[2] = 0.08 * math.sin(w * 3 + 1.2)
            arm_.pose.bones["chest"].rotation_euler[2] = 0.020 * math.sin(w * 2)
            arm_.pose.bones["head"].rotation_euler[0] = 0.035 * math.sin(w * 2 + 0.4)
            arm_.pose.bones["spine"].rotation_euler[0] = 0.018 * math.sin(w * 2 + 0.2)
        make_action(arm, "Guitar", guitar, frames)
    else:
        def idle(arm_, f):
            t = (f - 1) / 95.0
            w = 2 * math.pi * t
            arm_.pose.bones["chest"].rotation_euler[0] = 0.022 * math.sin(w)
            arm_.pose.bones["head"].rotation_euler[1] = 0.045 * math.sin(w + 0.4)
            arm_.pose.bones["head"].rotation_euler[0] = 0.020 * math.sin(w * 2)
            arm_.pose.bones["upper_arm.R"].rotation_euler[0] = 0.030 * math.sin(w + 0.2)
            arm_.pose.bones["forearm.R"].rotation_euler[2] = 0.020 * math.sin(w + 0.5)
            arm_.pose.bones["spine"].rotation_euler[0] = 0.010 * math.sin(w)
        make_action(arm, "Idle", idle, frames)

    action_reset(arm)
    arm.animation_data.action = None
    bpy.context.scene.frame_set(1)

    # Report
    print_stats(name.lower())
    print("BONES", len(arm.data.bones), "ACTIONS", [a.name for a in bpy.data.actions])
    out = MODELS_DIR / (name.lower() + ".glb")
    export_glb(out, animations=True)
    print("WROTE", out, out.stat().st_size)


def main():
    build_character(True)
    build_character(False)


if __name__ == "__main__":
    main()
