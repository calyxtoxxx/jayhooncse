"""Parse sunghoon.glb (JSON + binary header) and sunghoon.blend for contract validation."""
from pathlib import Path
import json, struct, sys

OUT = Path(__file__).resolve().parent.parent / "out"
p = OUT / "sunghoon.glb"
data = p.read_bytes()
magic, version, length = struct.unpack_from("<4sII", data, 0)
assert magic == b"glTF" and version == 2
off = 12
chunks = []
while off < length:
    clen, ctype = struct.unpack_from("<II", data, off)
    chunks.append((ctype, data[off + 8: off + 8 + clen]))
    off += 8 + clen
j = json.loads(chunks[0][1].decode("utf-8").rstrip("\x00 "))
binbuf = chunks[1][1]

REQUIRED_MORPHS = ["blink", "happy", "sad", "angry", "surprised", "smile", "frown", "jawOpen", "mouthWide",
                   "mouthRound", "mouthPucker", "mouthSmile", "eyebrowsUp", "eyebrowsDown", "eyesLeft", "eyesRight",
                   "viseme_AA", "viseme_E", "viseme_I", "viseme_O", "viseme_U", "viseme_rest"]
OPTIONAL_MORPHS = ["lookUp", "lookDown"]
REQUIRED_BONES = ["root", "pelvis", "spine", "chest", "neck", "head",
                  "clavicle.L", "clavicle.R", "upper_arm.L", "upper_arm.R", "forearm.L", "forearm.R", "hand.L", "hand.R",
                  "thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R", "toe.L", "toe.R"]
REQUIRED_ACTIONS = ["Idle", "Talk", "Regal"]
nodes = j.get("nodes", [])
node_names = [n.get("name", "") for n in nodes]
skins = j.get("skins", [])
joint_names = sorted({node_names[i] for s in skins for i in s.get("joints", [])})
morphs = {}
for m in j.get("meshes", []):
    for prim in m.get("primitives", []):
        t = prim.get("targets")
        if t:
            names = prim.get("extras", {}).get("targetNames") or m.get("extras", {}).get("targetNames")
            morphs[m.get("name", "?")] = {"count": len(t), "names": names}
morph_names = []
for m in morphs.values():
    if m["names"]:
        morph_names = m["names"]
accessors = j.get("accessors", [])
tri = 0
for m in j.get("meshes", []):
    for prim in m.get("primitives", []):
        if "indices" in prim:
            tri += accessors[prim["indices"]]["count"] // 3
        else:
            tri += accessors[prim["attributes"]["POSITION"]]["count"] // 3
anim_names = [a.get("name") for a in j.get("animations", [])]
images = j.get("images", [])
materials = j.get("materials", [])
mat_tex = {m.get("name"): list(m.get("pbrMetallicRoughness", {}).keys()) + (["normalTexture"] if "normalTexture" in m else []) for m in materials}
# verify morph target position ranges are small (sane face deltas)
bad_deltas = []
for mi, m in enumerate(j.get("meshes", [])):
    for prim in m.get("primitives", []):
        for ti, t in enumerate(prim.get("targets", [])):
            if "POSITION" in t:
                a = accessors[t["POSITION"]]
                mx = a.get("max", [0, 0, 0]); mn = a.get("min", [0, 0, 0])
                if max(abs(x) for x in mx + mn) > 0.08:
                    bad_deltas.append((m.get("name"), ti, mx, mn))
report = {
    "file": str(p), "bytes": len(data), "MB": round(len(data) / 1048576, 2),
    "glTF_version": j["asset"]["version"], "generator": j["asset"].get("generator"),
    "scenes": len(j.get("scenes", [])), "nodes": len(nodes), "meshes": len(j.get("meshes", [])),
    "primitives": sum(len(m.get("primitives", [])) for m in j.get("meshes", [])),
    "triangles": tri, "skins": len(skins), "joints_per_skin": [len(s["joints"]) for s in skins],
    "unique_joint_names": len(joint_names), "materials": len(materials), "images": len(images),
    "image_mime": sorted({im.get("mimeType", "?") for im in images}),
    "animations": anim_names, "morph_meshes": morphs,
    "missing_required_morphs": [x for x in REQUIRED_MORPHS if x not in morph_names],
    "missing_optional_morphs": [x for x in OPTIONAL_MORPHS if x not in morph_names],
    "missing_required_bones": [b for b in REQUIRED_BONES if b not in joint_names],
    "missing_required_actions": [a for a in REQUIRED_ACTIONS if a not in anim_names],
    "prop_bones_present": {b: (b in joint_names) for b in ("prop_scepter", "prop_crown")},
    "finger_bones": sorted([b for b in joint_names if any(b.startswith(k) for k in ("thumb", "index", "middle", "ring", "pinky"))]),
    "mat_pbr_maps": mat_tex,
    "suspicious_morph_deltas": bad_deltas,
    "embedded_buffers": [b.get("uri") is None for b in j.get("buffers", [])],
    "external_uris": [x.get("uri") for x in j.get("buffers", []) + images if x.get("uri")],
}
print(json.dumps(report, indent=2))
(OUT / "glb_validation.json").write_text(json.dumps(report, indent=2))
assert not report["missing_required_morphs"], report["missing_required_morphs"]
assert not report["missing_required_bones"], report["missing_required_bones"]
assert not report["missing_required_actions"], report["missing_required_actions"]
assert not report["external_uris"], report["external_uris"]
assert not bad_deltas, bad_deltas[:2]
print("VALIDATION_OK")
