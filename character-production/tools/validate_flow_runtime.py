#!/usr/bin/env python3
"""Validate a Flow-derived r384 character GLB against the MIDNIGHT DUET runtime contract.

Dependency-free (Python standard library only).

What it does
------------
* Parses the runtime JavaScript (config.js, animMap rules, character.js bone
  aliases / target height / rig hotfix, morphs.js viseme table, main.js asset
  slugs) and mirrors the runtime's own name-resolution logic.
* Validates a candidate .glb as a *runtime replacement asset*:
    container integrity, embedded images, GLTFLoader compatibility,
    scene/armature/skeleton root, required bone roles, prop bones,
    morph target names per primitive, skinned weights, materials/textures,
    world bounds / scale / orientation heuristics, animation clips
    (canonical name mapping, required set, durations, loop seams, root motion,
    partial clips, quaternion sanity).
* Compares the live runtime contract with flow_runtime_manifest.json and
  reports drift.  Use --refresh-manifest to update hashes + snapshot only.

Usage
-----
    python validate_flow_runtime.py <candidate.glb> [--character jay|sunghoon]
        [--profile full|preflight] [--strict] [--json out.json]
        [--manifest flow_runtime_manifest.json] [--runtime-dir <runtime>]
    python validate_flow_runtime.py --refresh-manifest
    python validate_flow_runtime.py --print-contract

Profiles
--------
full       Candidate must be a complete runtime replacement (default).
preflight  Early check for mesh-only / un-rigged Flow candidates.  Rig,
           clip, morph and skin *contract* failures are downgraded to
           warnings; broken containers, unreadable accessors, external
           images, compressed-extension requirements and malformed geometry
           still fail.

Exit codes: 0 = pass, 1 = validation errors, 2 = usage / manifest problem.
This script never writes to the runtime directory or to any asset.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import math
import re
import struct
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
CP_DIR = TOOLS_DIR.parent
ROOT_DIR = CP_DIR.parent
DEFAULT_RUNTIME = CP_DIR / "runtime"
DEFAULT_MANIFEST = TOOLS_DIR / "flow_runtime_manifest.json"

COMPONENT = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
NORM_DIV = {5120: 127.0, 5121: 255.0, 5122: 32767.0, 5123: 65535.0}

SOFT_PREFIXES = ("RIG_", "BONE_", "PROP_", "ANIM_", "MORPH_", "SKIN_", "ORIENT_", "SCALE_")

# Extensions the bundled three r384 GLTFLoader (no DRACO/KTX2/meshopt decoder wired) can handle.
SUPPORTED_EXT = {
    "KHR_materials_clearcoat", "KHR_materials_emissive_strength", "KHR_materials_specular",
    "KHR_materials_sheen", "KHR_materials_ior", "KHR_materials_transmission",
    "KHR_materials_volume", "KHR_materials_iridescence", "KHR_materials_anisotropy",
    "KHR_materials_dispersion", "KHR_materials_unlit", "KHR_materials_variants",
    "KHR_texture_transform", "KHR_mesh_quantization", "EXT_texture_webp",
    "EXT_mesh_gpu_instancing", "KHR_lights_punctual", "KHR_materials_diffuse_transmission",
}
UNSUPPORTED_EXT = {
    "KHR_draco_mesh_compression": "Draco decoder is not wired into the runtime GLTFLoader",
    "EXT_meshopt_compression": "meshopt decoder is not wired into the runtime GLTFLoader",
    "KHR_texture_basisu": "KTX2Loader is not wired into the runtime GLTFLoader",
    "EXT_texture_avif": "AVIF texture loading is not guaranteed by the bundled GLTFLoader",
    "KHR_materials_pbrSpecularGlossiness": "removed from modern three.js GLTFLoader",
    "KHR_animation_pointer": "not supported by the bundled GLTFLoader",
    "MSFT_texture_dds": "DDS textures are not supported by the bundled GLTFLoader",
}


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Runtime source parsing (mirrors runtime/js/*.js)
# ---------------------------------------------------------------------------
def _extract_block(text: str, start_regex: str) -> str | None:
    """Return the balanced {...} body following a regex match (string aware)."""
    m = re.search(start_regex, text)
    if not m:
        return None
    i = text.find("{", m.end() - 1)
    if i < 0:
        return None
    depth = 0
    quote = None
    esc = False
    for j in range(i, len(text)):
        ch = text[j]
        if quote:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == quote:
                quote = None
        else:
            if ch in "'\"`":
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[i + 1:j]
    return None


def _strings(s: str) -> list[str]:
    return [a or b for a, b in re.findall(r"'([^']*)'|\"([^\"]*)\"", s)]


def _top_level_entries(body: str, indent: int = 2) -> dict[str, str]:
    """Split an object body into top-level `key: {...}` entries by line indent."""
    lines = body.splitlines()
    pat = re.compile(r"^" + " " * indent + r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\{")
    entries: dict[str, str] = {}
    name = None
    buf: list[str] = []
    for line in lines:
        m = pat.match(line)
        if m:
            if name is not None:
                entries[name] = "\n".join(buf)
            name = m.group(1)
            buf = [line]
        elif name is not None:
            buf.append(line)
    if name is not None:
        entries[name] = "\n".join(buf)
    return entries


def norm_js_name(value) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value or "").lower())


def load_runtime_contract(runtime_dir: Path) -> dict:
    js = runtime_dir / "js"

    def read(name: str) -> str:
        return (runtime_dir / name).read_text(encoding="utf-8-sig")

    config = read("js/config.js")
    character_js = read("js/character.js")
    morph_js = read("js/morphs.js")
    anim_js = read("js/animMap.js")
    main_js = read("js/main.js")

    # --- characters / model slugs -----------------------------------------
    chars_body = _extract_block(config, r"export\s+const\s+CHARACTERS\s*=\s*\{") or ""
    characters = {}
    for cid, block in _top_level_entries(chars_body).items():
        m_model = re.search(r"\bmodel:\s*'([^']+\.glb)'", block)
        m_short = re.search(r"\bshortName:\s*'([^']+)'", block)
        if m_model:
            characters[cid] = {"id": cid, "model": m_model.group(1), "shortName": m_short.group(1) if m_short else cid.capitalize()}

    m = re.search(r"export\s+const\s+STUDIO\s*=\s*\{([^}]*)\}", config, re.S)
    model_base = None
    if m:
        mm = re.search(r"modelBase:\s*'([^']+)'", m.group(1))
        model_base = mm.group(1) if mm else None

    # --- animation aliases --------------------------------------------------
    anim_body = _extract_block(config, r"export\s+const\s+ANIMATION_ALIASES\s*=\s*\{") or ""
    animation_aliases: dict[str, list[str]] = {}
    for name, lst in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\[([^\]]*)\]", anim_body, re.S):
        animation_aliases[name] = _strings(lst)

    # --- gesture / motion button actions (what the UI actually requests) ----
    def _button_actions(const_name: str) -> list[str]:
        body = _extract_block(config, r"export\s+const\s+" + const_name + r"\s*=\s*\[") or ""
        return re.findall(r"\baction:\s*'([^']+)'", body)

    gesture_buttons = _button_actions("GESTURE_BUTTONS")
    motion_buttons = _button_actions("MOTION_BUTTONS")

    # --- expressions ---------------------------------------------------------
    expr_body = _extract_block(config, r"export\s+const\s+EXPRESSIONS\s*=\s*\{") or ""
    expressions: dict[str, list[str]] = {}
    for name, block in _top_level_entries(expr_body).items():
        mm = re.search(r"morphs:\s*\{([^}]*)\}", block, re.S)
        keys = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*:", mm.group(1)) if mm else []
        expressions[name] = keys

    # --- viseme shapes ---------------------------------------------------------
    vis_body = _extract_block(morph_js, r"export\s+const\s+VISEME_SHAPES\s*=\s*\{") or ""
    viseme_shapes: dict[str, list[str]] = {}
    for name, block in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\{([^}]*)\}", vis_body, re.S):
        viseme_shapes[name] = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*:", block)

    # --- looping motion sets (animMap.js) --------------------------------------
    def _motion_set(const_name: str) -> list[str]:
        mm = re.search(r"export\s+const\s+" + const_name + r"\s*=\s*new\s+Set\(\[([^\]]*)\]\)", anim_js)
        return _strings(mm.group(1)) if mm else []

    looping = _motion_set("LOOPING_MOTIONS")
    one_shots = _motion_set("ONE_SHOT_MOTIONS")

    # --- bones / target height / rig hotfix -------------------------------------
    bone_body = _extract_block(character_js, r"const\s+BONE_ALIASES\s*=\s*\{") or ""
    bone_aliases: dict[str, list[str]] = {}
    for role, lst in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\[([^\]]*)\]", bone_body, re.S):
        bone_aliases[role] = _strings(lst)
    mm = re.search(r"const\s+TARGET_HEIGHT\s*=\s*([0-9.]+)\s*;", character_js)
    target_height = float(mm.group(1)) if mm else None

    safe_mode: dict[str, object] = {"restricted": [], "safeNativeClips": []}
    mm = re.search(r"this\.boneOverlaySafe\s*=\s*([^;]+);", character_js)
    if mm:
        expr = mm.group(1).strip()
        neq = re.search(r"id\s*!==\s*'([^']+)'", expr)
        eq = re.search(r"id\s*===\s*'([^']+)'", expr)
        if neq:
            safe_mode["restricted"] = [neq.group(1)]
        elif eq:
            safe_mode["restricted"] = [c for c in characters if c != eq.group(1)]
    mm = re.search(r"this\.safeNativeClips\s*=\s*new\s+Set\(\[([^\]]*)\]\)", character_js)
    if mm:
        safe_mode["safeNativeClips"] = _strings(mm.group(1))
    mm = re.search(r"this\.allowPoseOverlay\s*=\s*(true|false)\s*;", character_js)
    if mm:
        # When false, update() skips _collectPose and uses whole-avatar
        # _applySafeRootMotion for both characters; native clips + morphs stay.
        safe_mode["poseOverlay"] = (mm.group(1) == "true")
    mm = re.search(r"this\.morph\.expressionGain\s*=\s*([^;]+);", character_js)
    if mm:
        # Runtime softens authored expression weights per character while
        # visemes, jawOpen and blink stay at full strength (mirrored in morphs.js).
        safe_mode["expressionGainRule"] = " ".join(mm.group(1).split())

    # --- THREE revision -----------------------------------------------------------
    three_rev = None
    for fname in ("vendor/three/three.core.min.js", "vendor/three/three.module.min.js"):
        p = runtime_dir / fname
        if p.exists():
            mm = re.search(r"REVISION\s*=\s*['\"]([0-9]+)['\"]", p.read_text(encoding="utf-8-sig", errors="ignore")[:40000])
            if mm:
                three_rev = mm.group(1)
                break

    return {
        "characters": characters,
        "modelBase": model_base,
        "animationAliases": animation_aliases,
        "canonicalClips": list(animation_aliases.keys()),
        "looping": looping,
        "oneShots": one_shots,
        "gestureButtons": gesture_buttons,
        "motionButtons": motion_buttons,
        "expressions": expressions,
        "visemeShapes": viseme_shapes,
        "boneAliases": bone_aliases,
        "targetHeight": target_height,
        "safeMode": safe_mode,
        "threeRevision": three_rev,
    }


def runtime_snapshot(contract: dict) -> dict:
    return {
        "threeRevision": contract["threeRevision"],
        "modelBase": contract["modelBase"],
        "targetHeightMetres": contract["targetHeight"],
        "models": {cid: c["model"] for cid, c in contract["characters"].items()},
        "shortNames": {cid: c["shortName"] for cid, c in contract["characters"].items()},
        "canonicalClips": contract["canonicalClips"],
        "loopingMotions": contract["looping"],
        "oneShotMotions": contract["oneShots"],
        "gestureButtons": contract["gestureButtons"],
        "motionButtons": contract["motionButtons"],
        "boneRoles": list(contract["boneAliases"].keys()),
        "expressions": contract["expressions"],
        "visemeShapes": {k: v for k, v in contract["visemeShapes"].items()},
        "safeMode": contract["safeMode"],
    }


def refresh_manifest(manifest_path: Path, runtime_dir: Path) -> int:
    contract = load_runtime_contract(runtime_dir)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest.setdefault("schema", "flow-runtime-contract/1")
    manifest["generatedAt"] = utc_now()
    rt = manifest.setdefault("runtime", {})
    rt["root"] = str(runtime_dir.resolve().relative_to(ROOT_DIR)).replace("\\", "/") if runtime_dir.resolve().is_relative_to(ROOT_DIR) else str(runtime_dir)
    rt["targetHeightMetres"] = contract["targetHeight"]
    files = {}
    for rel in rt.get("sourceFiles") or []:
        p = runtime_dir / rel
        files[rel] = {"sha256": sha256_file(p), "bytes": p.stat().st_size} if p.exists() else None
    rt["sha256"] = files
    manifest["runtimeSnapshot"] = runtime_snapshot(contract)
    assets = manifest.setdefault("assets", {})
    evidence = {}
    for cid, entry in assets.items():
        p = runtime_dir / entry["path"]
        if p.exists():
            evidence[cid] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
            entry.setdefault("baseline", evidence[cid])
    manifest["baselineEvidence"] = evidence
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[manifest] refreshed {manifest_path} ({len(files)} runtime files, {len(evidence)} installed assets)")
    return 0


# ---------------------------------------------------------------------------
# GLB / accessor helpers
# ---------------------------------------------------------------------------
class GLBError(Exception):
    pass


def load_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20:
        raise GLBError("file too small to be a GLB")
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise GLBError("bad magic (not a binary glTF)")
    if version != 2:
        raise GLBError(f"unsupported GLB version {version} (need 2)")
    if length != len(data):
        raise GLBError(f"GLB header length {length} != actual file length {len(data)}")
    off = 12
    js = None
    binc = None
    chunks = []
    while off + 8 <= length:
        clen, ctype = struct.unpack_from("<II", data, off)
        body = data[off + 8: off + 8 + clen]
        if len(body) != clen:
            raise GLBError("truncated GLB chunk")
        chunks.append((ctype, clen))
        if ctype == 0x4E4F534A and js is None:
            try:
                js = json.loads(body.decode("utf-8-sig"))
            except Exception as exc:  # noqa: BLE001
                raise GLBError(f"JSON chunk unreadable: {exc}") from exc
        elif ctype == 0x004E4942 and binc is None:
            binc = body
        off += 8 + clen
    if off != length:
        raise GLBError("trailing bytes after last GLB chunk")
    if js is None:
        raise GLBError("missing JSON chunk")
    if binc is None:
        raise GLBError("missing BIN chunk")
    return js, binc, {"bytes": len(data), "chunks": len(chunks)}


def read_accessor(js: dict, binc: bytes, idx: int, normalize: bool = False):
    if not isinstance(idx, int) or idx < 0 or idx >= len(js.get("accessors", [])):
        raise GLBError(f"bad accessor index {idx!r}")
    a = js["accessors"][idx]
    ct = a.get("componentType")
    if ct not in COMPONENT:
        raise GLBError(f"accessor {idx}: unsupported componentType {ct}")
    fmt, size = COMPONENT[ct]
    typ = a.get("type")
    if typ not in NCOMP:
        raise GLBError(f"accessor {idx}: unsupported type {typ}")
    n = NCOMP[typ]
    count = int(a.get("count", 0))
    if count < 0:
        raise GLBError(f"accessor {idx}: negative count")
    values = []
    if "bufferView" in a:
        bvi = a["bufferView"]
        if not isinstance(bvi, int) or bvi < 0 or bvi >= len(js.get("bufferViews", [])):
            raise GLBError(f"accessor {idx}: bad bufferView {bvi!r}")
        bv = js["bufferViews"][bvi]
        stride = bv.get("byteStride") or size * n
        start = int(bv.get("byteOffset", 0)) + int(a.get("byteOffset", 0))
        need = (count - 1) * stride + size * n if count else 0
        if start < 0 or start + need > len(binc):
            raise GLBError(f"accessor {idx}: data overruns BIN ({start + need} > {len(binc)})")
        if stride == size * n:
            values = list(struct.iter_unpack("<" + fmt * n, binc[start: start + count * stride]))
        else:
            values = [struct.unpack_from("<" + fmt * n, binc, start + i * stride) for i in range(count)]
    else:
        if count and "sparse" not in a:
            raise GLBError(f"accessor {idx}: no bufferView and not sparse")
        values = [(0,) * n for _ in range(count)]
    if "sparse" in a:
        sp = a["sparse"]
        sn = int(sp.get("count", 0))
        ibv = js["bufferViews"][sp["indices"]["bufferView"]]
        ifmt, isize = COMPONENT[sp["indices"]["componentType"]]
        istart = int(ibv.get("byteOffset", 0)) + int(sp["indices"].get("byteOffset", 0))
        vbv = js["bufferViews"][sp["values"]["bufferView"]]
        vstart = int(vbv.get("byteOffset", 0)) + int(sp["values"].get("byteOffset", 0))
        for k in range(sn):
            target = struct.unpack_from("<" + ifmt, binc, istart + k * isize)[0]
            if target >= len(values):
                raise GLBError(f"accessor {idx}: sparse index out of range")
            values[target] = struct.unpack_from("<" + fmt * n, binc, vstart + k * size * n)
    if normalize and a.get("normalized") and ct in NORM_DIV:
        div = NORM_DIV[ct]
        values = [tuple(v / div for v in t) for t in values]
    return values


# --- tiny column-major 4x4 matrix helpers --------------------------------------
def mat_identity():
    return [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]


def mat_mul(a, b):
    out = [0.0] * 16
    for c in range(4):
        for r in range(4):
            out[c * 4 + r] = sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4))
    return out


def mat_from_trs(t, r, s):
    x, y, z, w = r
    n = x * x + y * y + z * z + w * w
    if n < 1e-12:
        x, y, z, w = 0.0, 0.0, 0.0, 1.0
    else:
        k = 1.0 / math.sqrt(n)
        x, y, z, w = x * k, y * k, z * k, w * k
    rx = [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)]
    ry = [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)]
    rz = [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)]
    sx, sy, sz = s
    return [
        rx[0] * sx, rx[1] * sx, rx[2] * sx, 0.0,
        ry[0] * sy, ry[1] * sy, ry[2] * sy, 0.0,
        rz[0] * sz, rz[1] * sz, rz[2] * sz, 0.0,
        t[0], t[1], t[2], 1.0,
    ]


def mat_apply(m, p):
    x, y, z = p
    return (m[0] * x + m[4] * y + m[8] * z + m[12],
            m[1] * x + m[5] * y + m[9] * z + m[13],
            m[2] * x + m[6] * y + m[10] * z + m[14])


def mat_det3(m):
    return (m[0] * (m[5] * m[10] - m[6] * m[9])
            - m[4] * (m[1] * m[10] - m[2] * m[9])
            + m[8] * (m[1] * m[6] - m[2] * m[5]))


def node_local_matrix(nd: dict):
    if "matrix" in nd and len(nd["matrix"]) == 16:
        return [float(v) for v in nd["matrix"]]
    return mat_from_trs(
        nd.get("translation", [0.0, 0.0, 0.0]),
        nd.get("rotation", [0.0, 0.0, 0.0, 1.0]),
        nd.get("scale", [1.0, 1.0, 1.0]),
    )


def compute_world_matrices(js: dict):
    nodes = js.get("nodes", [])
    parent = {}
    for p, nd in enumerate(nodes):
        for c in nd.get("children", []) or []:
            if isinstance(c, int) and 0 <= c < len(nodes):
                parent.setdefault(c, p)
    world = {}
    visiting = set()

    def get(i):
        if i in world:
            return world[i]
        if i in visiting:
            raise GLBError(f"node cycle at {i}")
        visiting.add(i)
        m = node_local_matrix(nodes[i])
        world[i] = mat_mul(get(parent[i]), m) if i in parent else m
        visiting.discard(i)
        return world[i]

    for i in range(len(nodes)):
        get(i)
    return parent, world


# --- morph / animation name canonicalisation (mirrors runtime JS) -----------------
NORMALIZED_MORPH_ALIASES = {
    "happy": ["happy", "joy", "happiness", "joyful"],
    "sad": ["sad", "sorrow", "sadness"],
    "angry": ["angry", "anger", "rage", "mad"],
    "surprised": ["surprised", "surprise", "shock", "shocked", "astonished"],
    "playful": ["playful", "smirk", "sly", "mischief"],
    "relaxed": ["relaxed", "neutral", "calm", "rest"],
    "smile": ["smile", "smiling"],
    "jawopen": ["jawopen", "mouthopen", "jawdrop", "mouthopening"],
    "blink": ["blink", "eyeblink"],
    "eyeblinkleft": ["eyeblinkleft", "blinkleft", "eyeblinkl", "eyecloseleft", "eyesclosedleft"],
    "eyeblinkright": ["eyeblinkright", "blinkright", "eyeblinkr", "eyecloseright", "eyesclosedright"],
    "eyesleft": ["eyesleft", "eyelookleft", "eyelookinleft", "eyelookoutleft"],
    "eyesright": ["eyesright", "eyelookright", "eyelookinright", "eyelookoutright"],
    "eyesup": ["eyesup", "eyelookup", "eyelookupin", "eyelookupout"],
    "eyesdown": ["eyesdown", "eyelookdown", "eyelookdownin", "eyelookdownout"],
    "cheekSquintLeft": ["cheeksquintleft"],
    "cheekSquintRight": ["cheeksquintright"],
}
_MORPH_ALIAS_INDEX = {}
for _canon, _aliases in NORMALIZED_MORPH_ALIASES.items():
    _MORPH_ALIAS_INDEX.setdefault(_canon.lower(), _canon)
    for _a in _aliases:
        _MORPH_ALIAS_INDEX.setdefault(_a, _canon)


def canonical_morph_key(raw) -> str:
    n = norm_js_name(raw)
    if not n:
        return ""
    if n.startswith("viseme"):
        return n
    if n.startswith(("mouth", "brow", "eye", "cheek", "nose", "tongue")):
        return n
    return _MORPH_ALIAS_INDEX.get(n, n)


_ANIM_PREFIX = re.compile(r"^(armature|rig|mixamo|character|root|skeleton|rigify|metarig)")
_ANIM_SUFFIX = re.compile(r"(action|animation|clip|take|baked|final|loop)$")


def build_alias_index(aliases: dict[str, list[str]]) -> dict[str, str]:
    index: dict[str, str] = {}
    for canonical, values in aliases.items():
        for alias in values:
            key = norm_js_name(alias)
            if key not in index:
                index[key] = canonical
    return index


def canonical_clip_name(raw, aliases: dict[str, list[str]], index: dict[str, str]) -> str | None:
    key = norm_js_name(raw)
    if not key:
        return None
    if key in index:
        return index[key]
    stripped = _ANIM_SUFFIX.sub("", _ANIM_PREFIX.sub("", key))
    if stripped in index:
        return index[stripped]
    best = None
    best_score = 0.0
    for canonical, values in aliases.items():
        for alias in values:
            a = norm_js_name(alias)
            if len(a) < 3 or a not in key:
                continue
            score = len(a) / len(key) + (0.35 if key.startswith(a) else 0.0) + (0.2 if key.endswith(a) else 0.0)
            if score > best_score:
                best, best_score = canonical, score
    return best


def discover_bones(joints: list[int], nodes: list[dict], parent: dict, prefix: str, aliases: dict[str, list[str]]):
    """Mirror Character._discoverBones on a fixed joint list."""
    candidates: dict[str, list[int]] = {}
    norm_prefix = norm_js_name(prefix)
    for j in joints:
        key = norm_js_name(nodes[j].get("name", ""))
        if norm_prefix and key.startswith(norm_prefix):
            key = key[len(norm_prefix):]
        if not key:
            continue
        for role, role_aliases in aliases.items():
            if key in role_aliases:
                candidates.setdefault(role, []).append(j)
    resolved = {}
    ambiguous = {}
    for role, lst in candidates.items():
        # JS sort is stable: shortest name, traversal order on ties.
        lst = sorted(lst, key=lambda n: len(str(nodes[n].get("name", ""))))
        resolved[role] = lst[0]
        if len(lst) > 1:
            ambiguous[role] = [nodes[n].get("name") for n in lst]
    return resolved, ambiguous


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
class Report:
    def __init__(self, candidate: Path, character: str | None, profile: str):
        self.candidate = candidate
        self.character = character
        self.profile = profile
        self.items: list[dict] = []
        self.metrics: dict = {}

    def add(self, sev: str, code: str, message: str, soft: bool | None = None, **details):
        if soft is None:
            soft = code.startswith(SOFT_PREFIXES)
        item = {"severity": sev, "code": code, "message": message, "soft": bool(soft)}
        if details:
            item["details"] = details
        self.items.append(item)

    def error(self, code, message, **kw):
        self.add("error", code, message, **kw)

    def warn(self, code, message, **kw):
        self.add("warning", code, message, **kw)

    def info(self, code, message, **kw):
        self.add("info", code, message, **kw)

    def finalize(self) -> dict:
        if self.profile == "preflight":
            for it in self.items:
                if it["severity"] == "error" and it["soft"]:
                    it["severity"] = "warning"
                    it["message"] = "[preflight: downgraded] " + it["message"]
        errors = [it for it in self.items if it["severity"] == "error"]
        warnings = [it for it in self.items if it["severity"] == "warning"]
        infos = [it for it in self.items if it["severity"] == "info"]
        return {
            "validator": "validate_flow_runtime.py",
            "schema": "flow-runtime-validation/1",
            "candidate": str(self.candidate.resolve()),
            "character": self.character,
            "profile": self.profile,
            "ok": len(errors) == 0,
            "errorCount": len(errors),
            "warningCount": len(warnings),
            "errors": [{"code": e["code"], "message": e["message"]} for e in errors],
            "warnings": [{"code": w["code"], "message": w["message"]} for w in warnings],
            "infos": [{"code": i["code"], "message": i["message"]} for i in infos],
            "metrics": self.metrics,
            "generatedAt": utc_now(),
        }


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------
def validate_candidate(path: Path, character: str, manifest: dict, contract: dict, profile: str = "full") -> Report:
    rep = Report(path, character, profile)
    nodes = meshes = None
    if not path.exists() or not path.is_file():
        rep.error("FILE_MISSING", f"candidate does not exist: {path}")
        return rep
    size = path.stat().st_size
    if size == 0:
        rep.error("FILE_EMPTY", "candidate is empty")
        return rep
    rep.metrics["bytes"] = size
    rep.metrics["sha256"] = sha256_file(path)
    try:
        js, binc, _info = load_glb(path)
    except GLBError as exc:
        rep.error("GLB_CONTAINER", str(exc), soft=False)
        return rep

    rep.metrics["generator"] = (js.get("asset") or {}).get("generator")
    if not isinstance(js, dict) or (js.get("asset") or {}).get("version") != "2.0":
        rep.error("GLB_VERSION", "asset.version must be 2.0", soft=False)
    nodes = js.get("nodes") or []
    meshes = js.get("meshes") or []
    materials = js.get("materials") or []
    skins = js.get("skins") or []
    animations = js.get("animations") or []
    images = js.get("images") or []
    textures = js.get("textures") or []
    accessors = js.get("accessors") or []
    bvs = js.get("bufferViews") or []
    rep.metrics["counts"] = {
        "nodes": len(nodes), "meshes": len(meshes), "materials": len(materials), "skins": len(skins),
        "animations": len(animations), "images": len(images), "textures": len(textures),
        "accessors": len(accessors), "bufferViews": len(bvs),
    }

    # --- buffers / bufferViews / images -----------------------------------------
    buffers = js.get("buffers") or []
    external_buffers = [b.get("uri") for b in buffers if "uri" in b and not str(b.get("uri")).startswith("data:")]
    if external_buffers:
        rep.error("GLB_EXTERNAL_BUFFER", f"external buffer URIs are not allowed (would not be copied by staging): {external_buffers}", soft=False)
    data_uri_buffers = [b for b in buffers if str(b.get("uri", "")).startswith("data:")]
    if data_uri_buffers:
        rep.warn("GLB_DATA_URI_BUFFER", "buffer uses a data: URI; the runtime serves the GLB standalone, prefer the BIN chunk", soft=False)
    if buffers and "byteLength" in buffers[0] and buffers[0]["byteLength"] > len(binc):
        rep.error("GLB_BIN_SHORT", f"buffer[0].byteLength {buffers[0]['byteLength']} > BIN chunk {len(binc)}", soft=False)
    for bi, bv in enumerate(bvs):
        start = int(bv.get("byteOffset", 0))
        end = start + int(bv.get("byteLength", 0))
        if start < 0 or end > len(binc):
            rep.error("GLB_BUFFERVIEW_OVERRUN", f"bufferView {bi} overruns BIN chunk ({end} > {len(binc)})", soft=False)
    embedded_images = 0
    for ii, im in enumerate(images):
        if "uri" in im:
            uri = str(im["uri"])
            if uri.startswith("data:"):
                embedded_images += 1
                rep.warn("IMG_DATA_URI", f"image {ii} uses a data: URI (embedded but bloats the JSON chunk)", soft=False)
            else:
                rep.error("IMG_EXTERNAL", f"image {ii} references external URI {uri!r}; staging copies only the GLB and the runtime server forbids escaping runtime/, so it would 404", soft=False)
            continue
        if "bufferView" not in im:
            rep.error("IMG_BROKEN", f"image {ii} has neither uri nor bufferView", soft=False)
            continue
        embedded_images += 1
        bvi = im["bufferView"]
        if not isinstance(bvi, int) or not (0 <= bvi < len(bvs)):
            rep.error("IMG_BROKEN", f"image {ii} has bad bufferView {bvi!r}", soft=False)
            continue
        bv = bvs[bvi]
        s = int(bv.get("byteOffset", 0))
        blob = binc[s: s + int(bv.get("byteLength", 0))]
        ok = blob[:8] == b"\x89PNG\r\n\x1a\n" or blob[:2] == b"\xff\xd8" or (blob[:4] == b"RIFF" and blob[8:12] == b"WEBP")
        if not ok:
            rep.error("IMG_BROKEN", f"image {ii} embedded bytes are not PNG/JPEG/WebP", soft=False)
        mime = str(im.get("mimeType") or "")
        if "ktx" in mime.lower() or "basis" in mime.lower() or "draco" in mime.lower():
            rep.error("IMG_COMPRESSED", f"image {ii} uses unsupported compressed texture mimeType {mime!r}", soft=False)
    for ti, tex in enumerate(textures):
        src = tex.get("source")
        if src is not None and not (isinstance(src, int) and 0 <= src < len(images)):
            rep.error("TEX_BROKEN", f"texture {ti} has invalid source image {src!r}", soft=False)
        if "extensions" in tex and "KHR_texture_basisu" in tex["extensions"]:
            rep.error("TEX_BASISU", f"texture {ti} uses KTX2/Basis compression (KTX2Loader not wired)", soft=False)
    if not images:
        rep.info("IMG_NONE", "no embedded images (untextured materials) — confirm this is intended for a Flow-derived asset")

    # --- extensions -----------------------------------------------------------
    used_ext = {str(e) for e in js.get("extensionsUsed", []) or []}
    req_ext = {str(e) for e in js.get("extensionsRequired", []) or []}
    for e in sorted(req_ext | used_ext):
        if e in UNSUPPORTED_EXT:
            rep.error("EXT_UNSUPPORTED", f"{e}: {UNSUPPORTED_EXT[e]}", soft=False)
        elif e not in SUPPORTED_EXT:
            rep.warn("EXT_UNKNOWN", f"extension {e!r} is not in the known-supported list; verify the bundled GLTFLoader accepts it", soft=False)
    if "KHR_lights_punctual" in used_ext or js.get("cameras"):
        rep.warn("SCENE_EMBEDDED_CAMERA_LIGHT", "GLB contains cameras/lights; GLTFLoader attaches them to the character group and an embedded light would also illuminate the stage. Export only armature + meshes + animation.", soft=False)

    # --- scene graph / world matrices ---------------------------------------------
    scenes = js.get("scenes") or []
    if not scenes:
        rep.error("RIG_NO_SCENE", "no scene in GLB", soft=True)
        return rep
    scene_idx = js.get("scene", 0)
    if not isinstance(scene_idx, int) or not (0 <= scene_idx < len(scenes)):
        rep.error("GLB_SCENE_INDEX", f"invalid default scene index {scene_idx!r}", soft=False)
        scene_idx = 0
    scene_roots = [r for r in scenes[scene_idx].get("nodes", []) or [] if isinstance(r, int) and 0 <= r < len(nodes)]
    if not scene_roots:
        rep.error("RIG_NO_SCENE_ROOT", "scene has no root nodes", soft=True)
        return rep
    try:
        parent, world = compute_world_matrices(js)
    except GLBError as exc:
        rep.error("RIG_NODE_GRAPH", str(exc), soft=True)
        return rep
    # reachable nodes from default scene
    reachable = set()
    stack = list(scene_roots)
    while stack:
        n = stack.pop()
        if n in reachable or not (0 <= n < len(nodes)):
            continue
        reachable.add(n)
        stack.extend(nodes[n].get("children", []) or [])
    if len(scene_roots) > 1:
        rep.warn("RIG_MULTI_SCENE_ROOTS", f"scene has {len(scene_roots)} top-level nodes ({[nodes[r].get('name') for r in scene_roots]}); runtime moves/scales them together via gltf.scene. Prefer one armature root.")

    # --- skin / armature -----------------------------------------------------------
    if not skins:
        rep.error("RIG_NO_SKIN", "no skin/armature exported (runtime requires skinned mesh + skeleton)", soft=True)
    if len(skins) > 1:
        rep.error("RIG_MULTIPLE_SKINS", f"{len(skins)} skins found; contract expects one armature/skin", soft=True)
    joints: list[int] = []
    if skins:
        skin0 = skins[0]
        joints = [j for j in skin0.get("joints", []) or [] if isinstance(j, int) and 0 <= j < len(nodes)]
        if len(joints) != len(skin0.get("joints", []) or []):
            rep.error("RIG_BAD_JOINTS", "skin.joints contains invalid node indices", soft=True)
        if len(set(joints)) != len(joints):
            rep.error("RIG_DUP_JOINTS", "skin.joints contains duplicate joints", soft=True)
        if "inverseBindMatrices" in skin0:
            try:
                ibm = read_accessor(js, binc, skin0["inverseBindMatrices"])
                if len(ibm) < len(joints):
                    rep.error("RIG_IBM_COUNT", f"inverseBindMatrices count {len(ibm)} < joints {len(joints)}", soft=True)
            except GLBError as exc:
                rep.error("RIG_IBM_UNREADABLE", f"inverseBindMatrices unreadable: {exc}", soft=True)
        else:
            rep.warn("RIG_NO_IBM", "skin has no inverseBindMatrices (identity bind assumed)", soft=True)
        outside = [nodes[j].get("name") for j in joints if j not in reachable]
        if outside:
            rep.error("RIG_JOINTS_UNREACHABLE", f"{len(outside)} joints are not reachable from the scene root (e.g. {outside[:5]}); they will not be animated by AnimationMixer", soft=True)
    joint_set = set(joints)
    top_joints = [j for j in joints if parent.get(j) not in joint_set]
    armature = None
    for r in scene_roots:
        # walk from each joint up to see if r is reached
        def has_ancestor(j, anc):
            cur = j
            while cur in parent:
                cur = parent[cur]
                if cur == anc:
                    return True
            return False
        if joints and all(has_ancestor(j, r) for j in joints):
            armature = r
            break
    if armature is None and top_joints:
        armature = parent.get(top_joints[0])
    if armature is None and len(scene_roots) == 1:
        armature = scene_roots[0]
    arm_name = nodes[armature].get("name") if armature is not None else None
    rep.metrics["rig"] = {
        "armatureNode": arm_name, "sceneRoots": [nodes[r].get("name") for r in scene_roots],
        "skinName": skins[0].get("name") if skins else None,
        "jointCount": len(joints), "topJoints": [nodes[j].get("name") for j in top_joints],
    }
    if armature is not None:
        local = node_local_matrix(nodes[armature])
        ident = mat_identity()
        dev = max(abs(local[i] - ident[i]) for i in range(16))
        det = mat_det3(world[armature])
        rep.metrics["rig"]["armatureLocalDeviationFromIdentity"] = round(dev, 6)
        rep.metrics["rig"]["armatureWorldDet3"] = round(det, 6)
        if dev > 1e-3:
            nd = nodes[armature]
            rep.warn("RIG_ARMATURE_TRANSFORM", f"armature node {arm_name!r} local transform is not identity (dev={dev:.3f}; translation={nd.get('translation')}, rotation={nd.get('rotation')}, scale={nd.get('scale')}, matrix={'matrix' in nd}). Apply transforms before export so runtime auto-normalisation scales mesh, skeleton and clips identically.", soft=True)
        if det < 0:
            rep.error("RIG_MIRRORED", f"armature world transform is mirrored (det={det:.3f}); negative scale flips winding/skinning", soft=True)
    if len(top_joints) == 1:
        root_bone = top_joints[0]
        rep.metrics["rig"]["skeletonRootBone"] = nodes[root_bone].get("name")
        if nodes[root_bone].get("name") != "root":
            rep.warn("RIG_ROOT_BONE_NAME", f"skeleton root joint is named {nodes[root_bone].get('name')!r}; baseline and expected convention is 'root' (runtime does not map it by name, but root-motion checks and reuse of existing animation/material conventions assume it)", soft=True)
    elif len(top_joints) > 1:
        root_bone = top_joints[0]
        rep.warn("RIG_MULTIPLE_TOP_JOINTS", f"{len(top_joints)} top-level joints under armature ({[nodes[j].get('name') for j in top_joints]}); expected one 'root' bone", soft=True)
    else:
        root_bone = None

    # --- skinned meshes & geometry ---------------------------------------------------
    tri_count = 0
    vert_count = 0
    prim_count = 0
    skinned_mesh_nodes = []
    unskinned_mesh_nodes = []
    for ni in sorted(reachable):
        nd = nodes[ni]
        if "mesh" not in nd:
            continue
        if "skin" in nd:
            skinned_mesh_nodes.append(ni)
        else:
            unskinned_mesh_nodes.append(ni)
    rep.metrics["skinnedMeshes"] = [nodes[n].get("name") for n in skinned_mesh_nodes]
    if not skinned_mesh_nodes and skins:
        rep.error("RIG_NO_SKINNED_MESH", "skin exists but no mesh node references it", soft=True)
    if unskinned_mesh_nodes:
        rep.warn("RIG_UNSKINNED_MESH", f"unskinned mesh nodes present alongside the rig: {[nodes[n].get('name') for n in unskinned_mesh_nodes]}. Rigid props may be parented to a bone, but a leftover Flow base mesh would render as a duplicate.", soft=True)

    morph_names_per_mesh = []
    morph_raw_all = []
    mesh_info = []
    prop_usage = {}
    skinned_weight_stats = {"vertices": 0, "badIndex": 0, "unnormalised": 0, "zeroWeight": 0, "extraInfluenceSets": 0}
    missing_normals = 0
    missing_uv = 0
    skinned_prims = 0
    for ni in sorted(reachable):
        nd = nodes[ni]
        if "mesh" not in nd:
            continue
        mi = nd["mesh"]
        if not isinstance(mi, int) or not (0 <= mi < len(meshes)):
            rep.error("GEO_BAD_MESH", f"node {nd.get('name')!r} references invalid mesh {mi!r}", soft=False)
            continue
        mesh = meshes[mi]
        mesh_name = mesh.get("name") or nodes[ni].get("name") or f"mesh{mi}"
        target_names = (mesh.get("extras") or {}).get("targetNames")
        prims = mesh.get("primitives") or []
        mesh_morph_count = 0
        mesh_has_any_targets = False
        mesh_target_mismatch = False
        per_prim_targets = []
        for pi, prim in enumerate(prims):
            prim_count += 1
            attrs = prim.get("attributes") or {}
            if "POSITION" not in attrs:
                rep.error("GEO_NO_POSITION", f"{mesh_name} primitive {pi}: missing POSITION", soft=False)
                continue
            try:
                pos_acc = accessors[attrs["POSITION"]]
                vert_count += int(pos_acc.get("count", 0))
                if "indices" in prim:
                    ia = accessors[prim["indices"]]
                    if ia.get("type") != "SCALAR":
                        rep.error("GEO_BAD_INDICES", f"{mesh_name} primitive {pi}: index accessor is not SCALAR", soft=False)
                    tri_count += int(ia.get("count", 0)) // 3
                else:
                    tri_count += int(pos_acc.get("count", 0)) // 3
            except Exception as exc:  # noqa: BLE001
                rep.error("GEO_BAD_ACCESSOR", f"{mesh_name} primitive {pi}: {exc}", soft=False)
                continue
            if prim.get("mode", 4) != 4:
                rep.warn("GEO_NON_TRIANGLES", f"{mesh_name} primitive {pi}: mode {prim.get('mode')} is not TRIANGLES; skinned strips/fans are unusual")
            if "NORMAL" not in attrs:
                missing_normals += 1
            if "TEXCOORD_0" not in attrs:
                missing_uv += 1
            if "material" in prim:
                if not (isinstance(prim["material"], int) and 0 <= prim["material"] < len(materials)):
                    rep.error("GEO_BAD_MATERIAL", f"{mesh_name} primitive {pi}: invalid material index {prim['material']!r}", soft=False)
            # morph targets
            targets = prim.get("targets") or []
            per_prim_targets.append(len(targets))
            if targets:
                mesh_has_any_targets = True
                mesh_morph_count = max(mesh_morph_count, len(targets))
                for ti, t in enumerate(targets):
                    if not isinstance(t, dict) or "POSITION" not in t:
                        rep.error("MORPH_TARGET_NO_POSITION", f"{mesh_name} primitive {pi} target {ti} has no POSITION displacement", soft=True)
                        continue
                    try:
                        read_accessor(js, binc, t["POSITION"])
                        if "NORMAL" in t:
                            read_accessor(js, binc, t["NORMAL"])
                    except Exception as exc:  # noqa: BLE001
                        rep.error("MORPH_TARGET_UNREADABLE", f"{mesh_name} primitive {pi} target {ti} unreadable: {exc}", soft=True)
            # skinning
            if "skin" in nd and "JOINTS_0" in attrs:
                skinned_prims += 1
                for extra in ("JOINTS_1", "WEIGHTS_1", "JOINTS_2", "WEIGHTS_2"):
                    if extra in attrs:
                        skinned_weight_stats["extraInfluenceSets"] += 1
                try:
                    j0 = read_accessor(js, binc, attrs["JOINTS_0"])
                    w0 = read_accessor(js, binc, attrs["WEIGHTS_0"], normalize=True)
                    if len(j0) != len(w0):
                        rep.error("SKIN_ATTR_COUNT", f"{mesh_name} primitive {pi}: JOINTS_0 count {len(j0)} != WEIGHTS_0 count {len(w0)}", soft=True)
                    njoints = len((skins[nd["skin"]].get("joints") if isinstance(nd.get("skin"), int) and nd["skin"] < len(skins) else joints))
                    bad_i = bad_w = zero_w = 0
                    for jv, wv in zip(j0, w0):
                        if any(int(j) < 0 or int(j) >= njoints for j in jv):
                            bad_i += 1
                        s = sum(wv)
                        if any((not math.isfinite(x)) or x < -1e-4 for x in wv):
                            bad_w += 1
                        elif abs(s - 1.0) > 0.02:
                            bad_w += 1
                        if s <= 1e-6:
                            zero_w += 1
                    if j0:
                        used = {int(j) for jv2 in j0 for j in jv2 if 0 <= int(j) < len(joints)}
                        for u in used:
                            prop_usage.setdefault(joints[u], set()).add(mesh_name)
                    skinned_weight_stats["vertices"] += len(w0)
                    skinned_weight_stats["badIndex"] += bad_i
                    skinned_weight_stats["unnormalised"] += bad_w
                    skinned_weight_stats["zeroWeight"] += zero_w
                except Exception as exc:  # noqa: BLE001
                    rep.error("SKIN_ATTR_UNREADABLE", f"{mesh_name} primitive {pi}: {exc}", soft=True)
            elif "JOINTS_0" in attrs or "WEIGHTS_0" in attrs:
                rep.warn("SKIN_ATTR_ON_UNSKINNED", f"{mesh_name} primitive {pi} has skin attributes but node has no skin")
        if mesh_has_any_targets:
            if not isinstance(target_names, list) or not target_names:
                rep.error("MORPH_NO_TARGET_NAMES", f"mesh {mesh_name!r} has morph targets but no extras.targetNames; GLTFLoader will expose numeric keys ('0','1',...) and MorphController maps nothing", soft=True)
            elif len(target_names) != mesh_morph_count:
                rep.error("MORPH_TARGET_NAME_COUNT", f"mesh {mesh_name!r}: targetNames {len(target_names)} != morph targets {mesh_morph_count}", soft=True)
            else:
                morph_names_per_mesh.append((mesh_name, list(target_names)))
                morph_raw_all.extend(str(x) for x in target_names)
            if any(c != mesh_morph_count for c in per_prim_targets):
                rep.error("MORPH_PRIMITIVE_MISMATCH", f"mesh {mesh_name!r}: primitives carry different morph target counts {per_prim_targets}; every primitive of the face must carry the same targets in the same order or the face tears when morphs are driven", soft=True)
            if mesh.get("weights") is not None and len(mesh["weights"]) != mesh_morph_count:
                rep.warn("MORPH_DEFAULT_WEIGHTS", f"mesh {mesh_name!r}: default weights length {len(mesh['weights'])} != targets {mesh_morph_count}")
        elif target_names:
            rep.warn("MORPH_NAMES_WITHOUT_TARGETS", f"mesh {mesh_name!r} declares extras.targetNames but has no morph targets", soft=True)
        mesh_info.append({"node": nodes[ni].get("name"), "mesh": mesh_name, "primitives": len(prims), "morphTargets": mesh_morph_count, "skinned": "skin" in nd})
    rep.metrics["geometry"] = {
        "triangles": tri_count, "vertices": vert_count, "primitives": prim_count,
        "primitivesWithoutNormals": missing_normals, "primitivesWithoutUv": missing_uv, "skinnedPrimitives": skinned_prims,
    }
    rep.metrics["meshes"] = mesh_info
    if tri_count == 0:
        rep.error("GEO_EMPTY", "model has no triangles", soft=False)
    if missing_normals:
        rep.warn("GEO_NO_NORMALS", f"{missing_normals}/{prim_count} primitives lack NORMAL; lit materials would shade flat/incorrectly", soft=False)
    if missing_uv:
        rep.warn("GEO_NO_UV", f"{missing_uv}/{prim_count} primitives lack TEXCOORD_0; textured Flow materials need UVs", soft=False)
    if skinned_prims and skinned_weight_stats["vertices"]:
        st = skinned_weight_stats
        if st["badIndex"]:
            rep.error("SKIN_BAD_JOINT_INDEX", f"{st['badIndex']} vertices reference joint indices outside skin.joints", soft=True)
        if st["unnormalised"]:
            rep.error("SKIN_UNNORMALISED_WEIGHTS", f"{st['unnormalised']}/{st['vertices']} skinned vertices have weight sums outside 1±0.02 or non-finite/negative weights", soft=True)
        if st["zeroWeight"]:
            rep.warn("SKIN_ZERO_WEIGHTS", f"{st['zeroWeight']} skinned vertices have zero total weight (collapse to origin)", soft=True)
        if st["extraInfluenceSets"]:
            rep.error("SKIN_EXTRA_INFLUENCES", "JOINTS_1/WEIGHTS_1 or higher influence sets present; bundled GLTFLoader reads only 4 influences, so WebGL deformation will differ from Blender. Limit to 4 influences per vertex.", soft=True)

    # --- bone role discovery -------------------------------------------------------------
    short = (contract["characters"].get(character) or {}).get("shortName") or character.capitalize()
    resolved, ambiguous = discover_bones(joints, nodes, parent, short, contract["boneAliases"]) if joints else ({}, {})
    resolved_named = {role: nodes[j].get("name") for role, j in resolved.items()}
    rep.metrics["bones"] = {"resolved": resolved_named, "ambiguous": ambiguous}
    required_roles = list((manifest.get("boneContract") or {}).get("requiredRoles") or contract["boneAliases"].keys())
    optional_roles = list((manifest.get("boneContract") or {}).get("optionalRoles") or [])
    if joints:
        missing_roles = [r for r in required_roles if r not in resolved]
        if missing_roles:
            rep.error("BONE_ROLES_MISSING", f"{character}: procedural overlay cannot find roles {missing_roles}. Resolved: {sorted(resolved_named)}. Bone names must normalize (lowercase, strip non-alphanumerics, optional {short.lower()} prefix) to a runtime alias, e.g. upper_arm.L -> upperarml, thigh.R -> thighr, prop_guitar stays unmapped.", soft=True)
        if "jaw" not in resolved and "jaw" in optional_roles:
            rep.info("BONE_JAW_ABSENT", "no jaw role found (optional; viseme fallback uses jawOpen morph targets / jaw bone if present)")
        if ambiguous:
            rep.warn("BONE_AMBIGUOUS_ROLES", f"multiple bones match roles {ambiguous}; runtime picks the shortest name (stable traversal on ties). Remove duplicate alias matches.", soft=True)
        dup_names = {}
        for j in joints:
            dup_names.setdefault(nodes[j].get("name"), []).append(j)
        dups = {k: len(v) for k, v in dup_names.items() if k is not None and len(v) > 1}
        if dups:
            rep.warn("BONE_DUPLICATE_NAMES", f"duplicate joint names {dups}; Blender/glTF animation tracks and runtime name lookup become ambiguous", soft=True)
        # prop bones
        prop_contract = ((manifest.get("boneContract") or {}).get("propBones") or {}).get(character, {})
        prop_status = {}
        for prop_name, expected_parent in prop_contract.items():
            idxs = [j for j in joints if nodes[j].get("name") == prop_name]
            if not idxs:
                anyn = [i for i, nd in enumerate(nodes) if nd.get("name") == prop_name]
                if anyn:
                    rep.error("PROP_BONE_NOT_JOINT", f"prop bone {prop_name!r} exists as a node but is not in skin.joints; GLTFLoader creates it as a plain Object3D, not a Bone, and skinned prop meshes cannot reference it. Add it to the armature/skin.", soft=True)
                else:
                    rep.error("PROP_BONE_MISSING", f"prop bone {prop_name!r} not found; contract expects it (parent {expected_parent!r}) for {character}'s prop. Runtime never addresses prop bones by name, but skinned props and clips animating them need this joint.", soft=True)
                prop_status[prop_name] = {"present": False}
                continue
            j = idxs[0]
            par_name = nodes[parent[j]].get("name") if j in parent else None
            used_by = sorted(prop_usage.get(j, []))
            prop_status[prop_name] = {"present": True, "jointIndex": joints.index(j), "parent": par_name, "skinnedMeshes": used_by}
            if par_name != expected_parent:
                rep.warn("PROP_BONE_PARENT", f"prop bone {prop_name!r} parent is {par_name!r}, expected {expected_parent!r} (baseline hierarchy)", soft=True)
            if not used_by:
                rep.warn("PROP_BONE_UNUSED", f"prop bone {prop_name!r} has no skinned vertices; either bind its prop mesh or drop it from the contract", soft=True)
        rep.metrics["propBones"] = prop_status
        # which joints does not map / extras
        unmapped_joints = [nodes[j].get("name") for j in joints if j not in set(resolved.values())]
        rep.metrics["bones"]["totalJoints"] = len(joints)
        rep.metrics["bones"]["unmappedJointCount"] = len(unmapped_joints)

    # --- bounds / scale / facing -----------------------------------------------------------
    lo = [float("inf")] * 3
    hi = [float("-inf")] * 3
    used_any_bounds = False
    for ni in sorted(reachable):
        nd = nodes[ni]
        if "mesh" not in nd or not (0 <= nd["mesh"] < len(meshes)):
            continue
        M = world[ni]
        for prim in meshes[nd["mesh"]].get("primitives") or []:
            attrs = prim.get("attributes") or {}
            if "POSITION" not in attrs:
                continue
            acc = accessors[attrs["POSITION"]]
            if "min" in acc and "max" in acc and len(acc["min"]) >= 3:
                mn, mx = acc["min"][:3], acc["max"][:3]
            else:
                pts = read_accessor(js, binc, attrs["POSITION"])
                if not pts:
                    continue
                mn = [min(p[k] for p in pts) for k in range(3)]
                mx = [max(p[k] for p in pts) for k in range(3)]
            for cx in (mn[0], mx[0]):
                for cy in (mn[1], mx[1]):
                    for cz in (mn[2], mx[2]):
                        w = mat_apply(M, (cx, cy, cz))
                        for k in range(3):
                            lo[k] = min(lo[k], w[k])
                            hi[k] = max(hi[k], w[k])
            used_any_bounds = True
    target_h = contract["targetHeight"] or 1.84
    if used_any_bounds and all(math.isfinite(v) for v in lo + hi):
        height = hi[1] - lo[1]
        width = hi[0] - lo[0]
        depth = hi[2] - lo[2]
        auto_scale = target_h / height if height > 0.01 else None
        rep.metrics["bounds"] = {
            "min": [round(v, 4) for v in lo], "max": [round(v, 4) for v in hi],
            "height": round(height, 4), "width": round(width, 4), "depth": round(depth, 4),
            "autoNormaliseScale": round(auto_scale, 5) if auto_scale else None,
            "normalisedCentreXZ": [round((lo[0] + hi[0]) / 2, 4), round((lo[2] + hi[2]) / 2, 4)],
            "normalisedMinY": round(lo[1], 4),
        }
        sc = manifest.get("runtime") or {}
        nominal = sc.get("nominalHeightRangeMetres") or [1.2, 2.6]
        feet_tol = float(sc.get("feetToleranceMetres", 0.03))
        centre_tol = float(sc.get("horizontalCentreToleranceMetres", 0.05))
        if height < 0.05 or not math.isfinite(height):
            rep.error("SCALE_DEGENERATE", f"model height {height:.4f} is degenerate; runtime cannot normalise it", soft=False)
        elif height < nominal[0] or height > nominal[1]:
            rep.warn("SCALE_UNUSUAL_HEIGHT", f"export height {height:.3f} m is outside nominal {nominal[0]}–{nominal[1]} m; runtime will multiply by {auto_scale:.4f} to reach {target_h} m. Confirm mesh, armature and every animation share the same unit system (re-import scale bugs show up as exploded limbs).", soft=True)
        if height >= 0.05:
            if abs(lo[1]) > feet_tol:
                rep.warn("SCALE_FEET_NOT_GROUNDED", f"rest-pose min Y is {lo[1]:.3f} m; runtime re-grounds using rest geometry bounds, so this is tolerated, but export feet at y=0 for predictable grounding (minY tolerance ±{feet_tol} m).", soft=True)
            cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
            if abs(cx) > centre_tol or abs(cz) > centre_tol:
                rep.warn("SCALE_NOT_CENTRED", f"rest-pose horizontal centre ({cx:.3f}, {cz:.3f}) m; runtime centres the bounding box, so off-centre export is re-centred — keep x/z centred at origin to avoid unexpected shifts.", soft=True)
        # facing heuristic: face mesh should sit forward (+Z) of the head joint.
        head_j = resolved.get("head")
        face_nodes = [ni for ni in reachable if "mesh" in nodes[ni] and "face" in (meshes[nodes[ni]["mesh"]].get("name") or nodes[ni].get("name") or "").lower()]
        if head_j is not None and face_nodes:
            hz = world[head_j][14]
            zmin = float("inf")
            zmax = float("-inf")
            for ni in face_nodes:
                M = world[ni]
                for prim in meshes[nodes[ni]["mesh"]].get("primitives") or []:
                    attrs = prim.get("attributes") or {}
                    if "POSITION" not in attrs:
                        continue
                    acc = accessors[attrs["POSITION"]]
                    if "min" in acc and "max" in acc and len(acc["min"]) >= 3:
                        mn, mx = acc["min"][:3], acc["max"][:3]
                    else:
                        pts = read_accessor(js, binc, attrs["POSITION"])
                        mn = [min(p[k] for p in pts) for k in range(3)]
                        mx = [max(p[k] for p in pts) for k in range(3)]
                    for cx in (mn[0], mx[0]):
                        for cy in (mn[1], mx[1]):
                            for cz in (mn[2], mx[2]):
                                z = mat_apply(M, (cx, cy, cz))[2]
                                zmin = min(zmin, z)
                                zmax = max(zmax, z)
            front_extent = zmax - hz
            back_extent = hz - zmin
            rep.metrics["facing"] = {"headJointZ": round(hz, 4), "faceZMin": round(zmin, 4), "faceZMax": round(zmax, 4), "frontExtent": round(front_extent, 4), "backExtent": round(back_extent, 4)}
            if front_extent < 0.02 or back_extent > front_extent + 0.04:
                rep.warn("ORIENT_FACING", f"face geometry extends only {front_extent:.3f} m toward +Z but {back_extent:.3f} m toward -Z of the head joint; the runtime expects the character to face +Z (camera side). Check +Y-up export / front axis — a backwards character will show its back to the stage.", soft=True)
        elif head_j is not None and joints:
            # Single merged mesh (no "*face*" mesh): use vertices whose dominant
            # influence is the head joint as a proxy for "face + skull + hair".
            try:
                head_index = joints.index(head_j)
                hz = world[head_j][14]
                zmin, zmax, cnt = float("inf"), float("-inf"), 0
                for ni in reachable:
                    nd = nodes[ni]
                    if "mesh" not in nd or "skin" not in nd:
                        continue
                    M = world[ni]
                    for prim in meshes[nd["mesh"]].get("primitives") or []:
                        attrs = prim.get("attributes") or {}
                        if "JOINTS_0" not in attrs or "WEIGHTS_0" not in attrs:
                            continue
                        jv_all = read_accessor(js, binc, attrs["JOINTS_0"])
                        wv_all = read_accessor(js, binc, attrs["WEIGHTS_0"], normalize=True)
                        pos_all = read_accessor(js, binc, attrs["POSITION"])
                        for jv, wv, pos in zip(jv_all, wv_all, pos_all):
                            k = max(range(min(4, len(wv))), key=lambda kk: wv[kk])
                            if int(jv[k]) == head_index and wv[k] > 0.5:
                                z = mat_apply(M, pos[:3])[2]
                                zmin = min(zmin, z)
                                zmax = max(zmax, z)
                                cnt += 1
                if cnt:
                    front_extent = zmax - hz
                    back_extent = hz - zmin
                    rep.metrics["facing"] = {"source": "head-weighted vertices", "count": cnt, "headJointZ": round(hz, 4), "zMin": round(zmin, 4), "zMax": round(zmax, 4), "frontExtent": round(front_extent, 4), "backExtent": round(back_extent, 4)}
                    if front_extent < 0.01 or back_extent > front_extent * 1.6 + 0.05:
                        rep.warn("ORIENT_FACING", f"head-weighted geometry extends only {front_extent:.3f} m toward +Z but {back_extent:.3f} m toward -Z of the head joint; character may be facing -Z/backwards (runtime expects +Z). Verify visually.", soft=True)
                else:
                    rep.info("ORIENT_NOT_ASSESSED", "no 'face' mesh and no head-weighted vertices found — facing (+Z) not heuristically checked; verify visually")
            except GLBError as exc:
                rep.info("ORIENT_NOT_ASSESSED", f"facing heuristic unreadable ({exc}); verify visually")
        else:
            rep.info("ORIENT_NOT_ASSESSED", "no mesh with 'face' in its name / no mapped head bone — facing (+Z) not heuristically checked; verify visually")
    else:
        rep.warn("SCALE_NO_BOUNDS", "no POSITION bounds available to compute model height", soft=True)

    # --- materials / textures -----------------------------------------------------------
    mat_rows = []
    referenced_mats = set()
    referenced_images = set()
    for prim in [p for m in meshes for p in (m.get("primitives") or [])]:
        if isinstance(prim.get("material"), int):
            referenced_mats.add(prim["material"])
    for mi, mat in enumerate(materials):
        row = {"name": mat.get("name"), "textures": {}, "alphaMode": mat.get("alphaMode", "OPAQUE"), "doubleSided": bool(mat.get("doubleSided"))}
        pbr = mat.get("pbrMetallicRoughness") or {}
        slots = [
            ("baseColorTexture", pbr.get("baseColorTexture")), ("metallicRoughnessTexture", pbr.get("metallicRoughnessTexture")),
            ("normalTexture", mat.get("normalTexture")), ("occlusionTexture", mat.get("occlusionTexture")),
            ("emissiveTexture", mat.get("emissiveTexture")),
        ]
        for slot, obj in slots:
            if not obj:
                continue
            ti = obj.get("index")
            if not (isinstance(ti, int) and 0 <= ti < len(textures)):
                rep.error("MAT_BAD_TEXTURE", f"material {mat.get('name')!r} {slot} references invalid texture {ti!r}", soft=False)
                continue
            tex = textures[ti]
            src = tex.get("source")
            if isinstance(src, int) and 0 <= src < len(images):
                referenced_images.add(src)
                row["textures"][slot] = images[src].get("name") or f"image{src}"
            else:
                rep.error("MAT_BAD_TEXTURE", f"material {mat.get('name')!r} {slot} -> texture {ti} without valid source image", soft=False)
        if mat.get("alphaMode") not in (None, "OPAQUE", "MASK", "BLEND"):
            rep.warn("MAT_ALPHA_MODE", f"material {mat.get('name')!r} has unusual alphaMode {mat.get('alphaMode')!r}")
        mat_rows.append(row)
    rep.metrics["materials"] = {"count": len(materials), "referenced": len(referenced_mats), "unreferenced": [materials[i].get("name") for i in range(len(materials)) if i not in referenced_mats][:20]}
    rep.metrics["images"] = {"count": len(images), "embedded": embedded_images, "unreferenced": [images[i].get("name") or f"image{i}" for i in range(len(images)) if i not in referenced_images][:20]}
    if materials and not any(r["textures"].get("baseColorTexture") for r in mat_rows if r["name"] in {materials[i].get("name") for i in referenced_mats}):
        rep.info("MAT_NO_BASECOLOR_TEXTURES", "no referenced material uses a baseColorTexture (flat colours only) — expected for a Flow-derived textured asset?")
    if len(images) and embedded_images < len(images):
        pass  # external images already reported

    # --- morph contract ------------------------------------------------------------------
    morph_channels: dict[str, list[str]] = {}
    for mesh_name, names in morph_names_per_mesh:
        for raw in names:
            morph_channels.setdefault(canonical_morph_key(raw), []).append(mesh_name)
    channel_keys = set(morph_channels)
    rep.metrics["morphs"] = {
        "rawTargetsPerMesh": {m: len(n) for m, n in morph_names_per_mesh},
        "channelKeys": sorted(channel_keys),
        "rawNames": sorted(set(morph_raw_all)),
    }
    morph_contract = manifest.get("morphContract") or {}
    missing_core = [k for k in (morph_contract.get("requiredCore") or []) if k not in channel_keys]
    missing_recommended = [k for k in (morph_contract.get("recommended") or []) if k not in channel_keys]
    if not channel_keys:
        rep.error("MORPH_NONE", "no usable facial morph targets found (runtime expressions fall back to bones only)", soft=True)
    elif missing_core:
        rep.error("MORPH_CORE_MISSING", f"missing required viseme/expression channels {missing_core} (keys are lowercase alphanumerics of exported target names)", soft=True)
    if missing_recommended:
        rep.warn("MORPH_RECOMMENDED_MISSING", f"missing baseline/recommended channels {missing_recommended}; expression config silently skips missing keys, and existing full e2e checks read some of them", soft=True)
    # per-expression resolution against runtime weights (mkey.toLowerCase() is what computeTargets raises)
    expr_resolution = {}
    for ename, keys in (contract.get("expressions") or {}).items():
        found = [k for k in keys if k.lower() in channel_keys]
        unresolved = [k for k in keys if k.lower() not in channel_keys]
        expr_resolution[ename] = {"resolved": len(found), "of": len(keys), "unresolved": unresolved}
    rep.metrics["morphs"]["expressionResolution"] = expr_resolution
    # Coarse legacy shapes and ARKit-style extras are BOTH driven by config.js
    # EXPRESSIONS and MorphController adds them (max per channel).  Baseline
    # GLBs only expose the coarse set; Flow rigs that also export the ARKit set
    # get both applied at once, which is known to overdrive/tear the face.
    legacy_keys = {str(k).lower() for k in (morph_contract.get("recommended") or [])}
    if legacy_keys:
        overdrive = {}
        for ename, keys in (contract.get("expressions") or {}).items():
            if ename == "neutral":
                continue
            found = [k for k in keys if k.lower() in channel_keys]
            coarse = [k for k in found if k.lower() in legacy_keys]
            extra = [k for k in found if k.lower() not in legacy_keys]
            if coarse and extra:
                overdrive[ename] = {"coarse": coarse, "extra": extra}
        rep.metrics["morphs"]["overdriveRisk"] = overdrive
        if overdrive:
            detail = "; ".join(f"{e}: coarse {v['coarse']} + extras {v['extra']}" for e, v in overdrive.items())
            rep.warn("MORPH_OVERDRIVE_RISK", f"expressions drive legacy coarse shapes AND non-baseline (ARKit-style) targets together; runtime adds all matched channels: {detail}. This is observed to overdrive/tear the face on Flow r384 rigs (happy/sad/angry/surprised). Export only the validated baseline morph names, zero/damp the extras, or change EXPRESSIONS to drive one set only — then verify every expression visually.", soft=False)
    for ename in ("happy", "sad", "angry", "surprised", "playful"):
        er = expr_resolution.get(ename)
        if er and er["resolved"] == 0:
            rep.error("MORPH_EXPRESSION_DEAD", f"expression {ename!r} resolves none of its morph weights on this GLB (total {er['of']}); existing e2e 'expression changes real morph weights' would fail", soft=True)
    # viseme shapes / codes
    vis_codes = []
    for code, keys in (contract.get("visemeShapes") or {}).items():
        vis_codes.append((code, [k for k in keys if k in channel_keys]))
    vis_missing = [code for code, keys in vis_codes if code not in ("rest",) and not any(k.startswith("viseme") and k in channel_keys for k in keys) and "jawopen" not in keys]
    rep.metrics["morphs"]["visemeCoverage"] = {code: [k for k in keys if k in channel_keys] for code, keys in vis_codes}
    req_visemes = morph_contract.get("requiredVisemeCodes") or ["AA", "E", "I", "O", "U"]
    missing_vis = [c for c in req_visemes if f"viseme{c.lower()}" not in channel_keys]
    if channel_keys and missing_vis:
        rep.error("MORPH_VISEMES_MISSING", f"missing viseme channels {['viseme' + c.lower() for c in missing_vis]}; runtime lip sync needs AA/E/I/O/U (viseme fallback additionally uses jawopen)", soft=True)
    recommended_vis = [c for c in (morph_contract.get("recommendedVisemeCodes") or []) if f"viseme{c.lower()}" not in channel_keys]
    if channel_keys and recommended_vis:
        rep.info("MORPH_EXTRA_VISEMES_MISSING", f"optional richer visemes not present: {recommended_vis}")

    # --- animations ------------------------------------------------------------------------
    alias_index = build_alias_index(contract["animationAliases"])
    raw_to_canonical = []
    first_by_canonical: dict[str, str] = {}
    duplicate_clips = []
    unmapped = []
    for a in animations:
        raw = a.get("name")
        canon = canonical_clip_name(raw, contract["animationAliases"], alias_index)
        raw_to_canonical.append({"raw": raw, "canonical": canon})
        if canon is None:
            unmapped.append(raw)
        elif canon in first_by_canonical:
            duplicate_clips.append({"raw": raw, "canonical": canon, "kept": first_by_canonical[canon]})
        else:
            first_by_canonical[canon] = raw
    clip_reports = []
    loops = set((manifest.get("clipContract") or {}).get("loopSeamCheck") or contract["looping"])
    loop_warn_rad = float((manifest.get("clipContract") or {}).get("loopSeamWarnRadians", 0.35))
    loop_warn_m = float((manifest.get("clipContract") or {}).get("loopSeamWarnMetres", 0.1))
    inplace_warn_m = float((manifest.get("clipContract") or {}).get("inPlaceWarnMetres", 0.05))
    auto_scale = (rep.metrics.get("bounds") or {}).get("autoNormaliseScale") or 1.0
    duration_min = float((manifest.get("clipContract") or {}).get("minDurationSeconds", 0.2))
    duration_max = float((manifest.get("clipContract") or {}).get("maxDurationSeconds", 30.0))
    joint_set_all = set(joints)
    for ai, a in enumerate(animations):
        raw_name = a.get("name")
        canon = raw_to_canonical[ai]["canonical"] if ai < len(raw_to_canonical) else None
        cr: dict = {"name": raw_name, "canonical": canon, "channels": len(a.get("channels") or []), "samplers": len(a.get("samplers") or [])}
        samplers = a.get("samplers") or []
        channels = a.get("channels") or []
        if not raw_name:
            rep.error("ANIM_UNNAMED", f"animation index {ai} has no name and can never resolve to an action", soft=True)
        if not channels or not samplers:
            rep.error("ANIM_EMPTY", f"animation {raw_name!r} has no channels/samplers", soft=True)
            clip_reports.append(cr)
            continue
        dur = 0.0
        bad = 0
        animated_joints = set()
        targets_non_joint = set()
        targets_prop = set()
        animated_paths = {}
        partial_missing = []
        channels_by_target: dict[tuple, tuple] = {}
        quat_bad = 0
        nan = 0
        for ci, ch in enumerate(channels):
            tgt = ch.get("target") or {}
            ni = tgt.get("node")
            path = tgt.get("path")
            si = ch.get("sampler")
            if not (isinstance(si, int) and 0 <= si < len(samplers)):
                rep.error("ANIM_BAD_SAMPLER", f"animation {raw_name!r} channel {ci} references invalid sampler {si!r}", soft=True)
                bad += 1
                continue
            if not (isinstance(ni, int) and 0 <= ni < len(nodes)) or path not in ("translation", "rotation", "scale", "weights"):
                rep.error("ANIM_BAD_TARGET", f"animation {raw_name!r} channel {ci} has invalid target node {ni!r} / path {path!r}", soft=True)
                bad += 1
                continue
            s = samplers[si]
            interp = s.get("interpolation", "LINEAR")
            try:
                tin = read_accessor(js, binc, s["input"])
                tout = read_accessor(js, binc, s["output"])
            except Exception as exc:  # noqa: BLE001
                rep.error("ANIM_SAMPLER_UNREADABLE", f"animation {raw_name!r} channel {ci}: {exc}", soft=True)
                bad += 1
                continue
            if not tin:
                rep.error("ANIM_EMPTY_SAMPLER", f"animation {raw_name!r} channel {ci} has no keyframes", soft=True)
                bad += 1
                continue
            times = [t[0] for t in tin]
            if any((not math.isfinite(t)) for t in times) or any(times[k] > times[k + 1] + 1e-6 for k in range(len(times) - 1)):
                rep.error("ANIM_BAD_TIMES", f"animation {raw_name!r} channel {ci}: keyframe times not finite/non-decreasing", soft=True)
                bad += 1
            dur = max(dur, times[-1])
            mul = 3 if interp == "CUBICSPLINE" else 1
            comps = NCOMP.get(accessors[s["output"]].get("type", "SCALAR"), 1)
            expected_out = len(tin) * mul
            if path == "weights":
                node_mesh = nodes[ni].get("mesh")
                tcount = len((meshes[node_mesh].get("extras") or {}).get("targetNames") or []) if isinstance(node_mesh, int) and 0 <= node_mesh < len(meshes) else 0
                if len(tout) != expected_out * max(tcount, 1) and len(tout) != expected_out:
                    rep.error("ANIM_WEIGHT_COUNT", f"animation {raw_name!r} weights channel output count {len(tout)} != keys*targets ({expected_out * max(tcount, 1)})", soft=True)
            elif len(tout) != expected_out or comps != {"translation": 3, "rotation": 4, "scale": 3}.get(path):
                rep.error("ANIM_OUTPUT_COUNT", f"animation {raw_name!r} channel {ci} ({path}): output count {len(tout)} / comps {comps} != expected {expected_out} / { {'translation': 3, 'rotation': 4, 'scale': 3}[path] }", soft=True)
            for v in tout:
                if any((not math.isfinite(x)) for x in v):
                    nan += 1
                    break
            if path == "rotation":
                for v in tout:
                    n = math.sqrt(sum(x * x for x in v[:4]))
                    if abs(n - 1.0) > 0.02:
                        quat_bad += 1
                        break
            channels_by_target[(ni, path)] = (tin, tout, interp)
            if ni in joint_set_all:
                animated_joints.add(ni)
                animated_paths.setdefault(ni, set()).add(path)
            elif path != "weights":
                targets_non_joint.add(nodes[ni].get("name"))
            if ni in joint_set_all and nodes[ni].get("name", "").startswith("prop_"):
                targets_prop.add(nodes[ni].get("name"))
        cr["duration"] = round(dur, 4)
        cr["animatedJoints"] = len(animated_joints)
        cr["nonJointTargets"] = sorted(x for x in targets_non_joint if x is not None)
        cr["propBonesAnimated"] = sorted(targets_prop)
        cr["badChannels"] = bad
        if bad:
            rep.error("ANIM_BAD_CHANNELS", f"animation {raw_name!r}: {bad} unreadable/invalid channels", soft=True)
        if nan:
            rep.error("ANIM_NAN", f"animation {raw_name!r}: {nan} channels contain non-finite values", soft=True)
        if quat_bad:
            rep.error("ANIM_QUAT_NOT_NORMALISED", f"animation {raw_name!r}: {quat_bad} rotation channels have |q| outside 1±0.02", soft=True)
        if dur <= 0:
            rep.error("ANIM_ZERO_DURATION", f"animation {raw_name!r} has zero duration", soft=True)
        elif dur < duration_min or dur > duration_max:
            rep.warn("ANIM_DURATION", f"animation {raw_name!r} duration {dur:.3f}s outside expected {duration_min}–{duration_max}s", soft=True)
        # partial clips: every joint should carry all three TRS tracks like the baseline
        if joints:
            missing = []
            for j in joints:
                for path in ("translation", "rotation", "scale"):
                    if (j, path) not in channels_by_target:
                        missing.append(f"{nodes[j].get('name')}:{path}")
            cr["missingJointTracks"] = len(missing)
            if missing:
                rep.warn("ANIM_PARTIAL_TRACKS", f"animation {raw_name!r} omits {len(missing)} joint TRS tracks (e.g. {missing[:6]}). Runtime resets mapped-bone quaternions each frame but not translations/scales, and unmapped bones/props retain the previous clip's pose, so partial clips can leak pose between actions.", soft=True)
        # root motion (in-place contract)
        root_motion = None
        if root_bone is not None:
            for path in ("translation", "rotation", "scale"):
                if (root_bone, path) in channels_by_target:
                    tin, tout, interp = channels_by_target[(root_bone, path)]
                    if path == "translation":
                        vals = tout
                        rng = [max(v[k] for v in vals) - min(v[k] for v in vals) for k in range(3)]
                        net = [vals[-1][k] - vals[0][k] for k in range(3)]
                        rng_m = [r * auto_scale for r in rng]
                        net_m = [abs(n) * auto_scale for n in net]
                        root_motion = {"rangeMetres": [round(v, 5) for v in rng_m], "netMetres": [round(v, 5) for v in net_m]}
                        if max(rng_m[0], rng_m[2]) > inplace_warn_m or max(net_m) > inplace_warn_m:
                            rep.warn("ANIM_ROOT_MOTION", f"animation {raw_name!r}: skeleton root bone translates (range xyz {[round(v, 3) for v in rng_m]} m after auto-scale, net {[round(v, 3) for v in net_m]} m). Runtime drives travel on the actor wrapper; clips must be in-place or the character will slide/double-move.", soft=True)
                    elif path == "scale":
                        vals = tout
                        worst = max(max(abs(v[k] - 1.0) for k in range(3)) for v in vals)
                        if worst > 0.05:
                            rep.warn("ANIM_ROOT_SCALE", f"animation {raw_name!r}: skeleton root scale varies by {worst:.3f} from 1; runtime auto-normalisation multiplies node scale, verify intended squash/stretch", soft=True)
        cr["rootMotion"] = root_motion
        # loop seam
        if canon in loops or (raw_name in loops):
            worst_rot = 0.0
            worst_t = 0.0
            worst_t_name = None
            for (ni, path), (tin, tout, interp) in channels_by_target.items():
                if path == "weights" or not tout:
                    continue
                first, last = tout[0], tout[-1]
                if path == "rotation":
                    d = abs(sum(first[k] * last[k] for k in range(4)))
                    ang = 2 * math.acos(max(-1.0, min(1.0, d)))
                    worst_rot = max(worst_rot, ang)
                else:
                    ds = math.sqrt(sum((first[k] - last[k]) ** 2 for k in range(3))) * (auto_scale if path == "translation" else 1.0)
                    if ds > worst_t:
                        worst_t = ds
                        worst_t_name = nodes[ni].get("name")
            cr["loopSeam"] = {"maxRotationRadians": round(worst_rot, 4), "maxTranslationMetres": round(worst_t, 5)}
            if worst_rot > loop_warn_rad or worst_t > loop_warn_m:
                rep.warn("ANIM_LOOP_SEAM", f"looping clip {raw_name!r}: first/last pose differ by {worst_rot:.3f} rad and {worst_t:.3f} m ({worst_t_name}); expect a pop each time the runtime loops it", soft=True)
        clip_reports.append(cr)
    rep.metrics["clips"] = clip_reports
    rep.metrics["clipMapping"] = raw_to_canonical
    rep.metrics["canonicalClips"] = sorted(first_by_canonical.keys())
    if unmapped:
        rep.warn("ANIM_UNMAPPED_CLIPS", f"raw clips that resolve to no runtime action (loaded but never addressable): {unmapped}")
    if duplicate_clips:
        rep.warn("ANIM_DUPLICATE_CANONICAL", f"several clips resolve to the same canonical action; runtime keeps the first and ignores the rest: {duplicate_clips}")
    clip_contract = manifest.get("clipContract") or {}
    required_clips = (clip_contract.get("required") or {}).get(character)
    if required_clips is None:
        required_clips = ["Idle"]
    recommended_clips = (clip_contract.get("recommended") or {}).get(character) or []
    missing_required = [c for c in required_clips if c not in first_by_canonical]
    missing_recommended = [c for c in recommended_clips if c not in first_by_canonical]
    rep.metrics["requiredClips"] = {"required": required_clips, "present": [c for c in required_clips if c in first_by_canonical], "missing": missing_required, "recommendedMissing": missing_recommended}
    if missing_required:
        rep.error("ANIM_REQUIRED_MISSING", f"{character}: missing required canonical clips {missing_required}. Raw clip names are folded through config.js ANIMATION_ALIASES (normName + optional armature|/mixamo prefix strip + fuzzy containment); prefer exact canonical names 'Idle', 'Walk', 'Run', 'Talk', 'Wave', 'Point', 'Shrug', 'Nod', 'ShakeHead', 'Laugh', 'Surprise', 'Sit'{', Guitar' if character == 'jay' else ''}.", soft=True)
    if missing_recommended:
        rep.warn("ANIM_RECOMMENDED_MISSING", f"{character}: recommended clips missing {missing_recommended} (the runtime then falls back to its procedural pose / root-motion overlay for that action)", soft=False)
    extra = [c for c in first_by_canonical if c not in required_clips and c not in recommended_clips]
    if extra:
        rep.info("ANIM_EXTRA_CLIPS", f"extra canonical clips beyond the required set: {extra}")
    rep.metrics["enabledNativeClips"] = sorted(first_by_canonical.keys())

    # --- runtime-safe-mode restriction note ------------------------------------------------
    safe = contract.get("safeMode") or {}
    if character in (safe.get("restricted") or []):
        rep.metrics["runtimeSafeMode"] = {"restricted": True, "safeNativeClips": safe.get("safeNativeClips"), "quarantined": [c for c in first_by_canonical if c not in (safe.get("safeNativeClips") or [])]}
        rep.warn("RUNTIME_SAFE_MODE", f"runtime/js/character.js currently restricts {character} to boneOverlaySafe=false and native clips {safe.get('safeNativeClips')}. Even a perfect candidate will load with other clips quarantined (Walk/Run/Sit refused; Wave/Point/... fall back to root motion + morphs) until the root agent deliberately lifts the hotfix in character.js/main.js and re-runs visual QA.", soft=False)

    return rep


# ---------------------------------------------------------------------------
# Manifest / contract comparison
# ---------------------------------------------------------------------------
def check_manifest_sync(manifest: dict, contract: dict) -> list[str]:
    problems = []
    snap = manifest.get("runtimeSnapshot") or {}
    if not snap:
        return ["manifest has no runtimeSnapshot; run --refresh-manifest"]
    live = runtime_snapshot(contract)
    for key in ("threeRevision", "modelBase", "targetHeightMetres", "models", "shortNames", "canonicalClips", "loopingMotions", "gestureButtons", "motionButtons", "boneRoles", "expressions", "safeMode"):
        if snap.get(key) != live.get(key):
            problems.append(f"runtimeSnapshot.{key} differs from live runtime source")
    # curated cross-checks
    clip_req = (manifest.get("clipContract") or {}).get("required") or {}
    for cid, clips in clip_req.items():
        bad = [c for c in clips if c not in live["canonicalClips"]]
        if bad:
            problems.append(f"clipContract.required.{cid} names not canonical in runtime: {bad}")
    bone_req = (manifest.get("boneContract") or {}).get("requiredRoles") or []
    bad_roles = [r for r in bone_req if r not in live["boneRoles"]]
    if bad_roles:
        problems.append(f"boneContract.requiredRoles not present in runtime BONE_ALIASES: {bad_roles}")
    for cid, entry in (manifest.get("assets") or {}).items():
        live_model = live["models"].get(cid)
        if live_model != entry.get("file"):
            problems.append(f"assets.{cid}.file {entry.get('file')!r} != runtime model {live_model!r}")
    if live.get("modelBase") != (manifest.get("runtime") or {}).get("modelBase"):
        problems.append("runtime.modelBase differs from runtime source")
    return problems


def infer_character(path: Path, contract: dict) -> str | None:
    name = path.name.lower()
    for cid, entry in contract["characters"].items():
        if re.search(r"(^|[^a-z0-9])" + re.escape(cid) + r"([^a-z0-9]|$)", name):
            return cid
    for cid in contract["characters"]:
        if cid in name:
            return cid
    return None


def print_report(rep: Report, out: dict, verbose: bool = True):
    status = "PASS" if out["ok"] else "FAIL"
    print(f"\n=== {Path(out['candidate']).name} [{out['character'] or '?'} / {out['profile']}] -> {status} ({out['errorCount']} errors, {out['warningCount']} warnings) ===")
    m = out["metrics"]
    if "sha256" in m:
        print(f"  sha256 {m['sha256']}  bytes {m['bytes']}  generator {m.get('generator')!r}")
    if "bounds" in m:
        b = m["bounds"]
        print(f"  bounds: height {b['height']} m, width {b['width']}, depth {b['depth']}, minY {b['normalisedMinY']}, auto-scale x{b['autoNormaliseScale']}")
    if "rig" in m:
        r = m["rig"]
        print(f"  rig: armature {r.get('armatureNode')!r}, skin {r.get('skinName')!r}, {r.get('jointCount')} joints, root {r.get('skeletonRootBone')!r}, top {r.get('topJoints')}")
    if "bones" in m:
        print(f"  bone roles resolved ({len(m['bones'].get('resolved') or {})}): {m['bones'].get('resolved')}")
    if "propBones" in m:
        print(f"  prop bones: {m['propBones']}")
    if "morphs" in m:
        mo = m["morphs"]
        print(f"  morph channels ({len(mo['channelKeys'])}): {mo['channelKeys']}")
        print(f"  expression resolution: " + ", ".join(f"{k}={v['resolved']}/{v['of']}" for k, v in mo["expressionResolution"].items()))
    if "requiredClips" in m:
        rc = m["requiredClips"]
        print(f"  clips present: {m.get('canonicalClips')}")
        print(f"  required missing: {rc['missing']}  recommended missing: {rc['recommendedMissing']}")
        print("  clip table: " + ", ".join(f"{c['name']}->{c['canonical']} {c.get('duration')}s" for c in m.get("clips", [])))
    for it in rep.items:
        if it["severity"] == "info" and not verbose:
            continue
        tag = {"error": "ERROR", "warning": "WARN ", "info": "info "}[it["severity"]]
        print(f"  {tag} [{it['code']}] {it['message']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Validate Flow-derived runtime character GLBs (read-only).")
    ap.add_argument("candidates", nargs="*", help="candidate .glb file(s)")
    ap.add_argument("--character", choices=["jay", "sunghoon"], help="character identity (inferred from filename if omitted)")
    ap.add_argument("--profile", choices=["full", "preflight"], default="full", help="full = runtime replacement contract; preflight = early mesh-only check (rig/clip contract errors downgraded)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors (exit 1 if any warning)")
    ap.add_argument("--json", dest="json_path", help="write the JSON report(s) to this path (a directory path writes one file per candidate)")
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST), help="path to flow_runtime_manifest.json")
    ap.add_argument("--runtime-dir", default=None, help="runtime directory to read requirements from (default: manifest runtime.root or character-production/runtime)")
    ap.add_argument("--refresh-manifest", action="store_true", help="refresh runtime hashes + runtimeSnapshot in the manifest, then exit")
    ap.add_argument("--print-contract", action="store_true", help="print the parsed runtime contract as JSON, then exit")
    ap.add_argument("--quiet", action="store_true", help="hide info lines in text output")
    args = ap.parse_args(argv)

    manifest_path = Path(args.manifest)
    runtime_dir = Path(args.runtime_dir) if args.runtime_dir else None
    if runtime_dir is None:
        try:
            manifest_hint = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
            root_hint = (manifest_hint.get("runtime") or {}).get("root")
            runtime_dir = (ROOT_DIR / root_hint) if root_hint and not Path(root_hint).is_absolute() else (Path(root_hint) if root_hint else DEFAULT_RUNTIME)
        except Exception:  # noqa: BLE001
            runtime_dir = DEFAULT_RUNTIME
    try:
        contract = load_runtime_contract(runtime_dir)
    except Exception as exc:  # noqa: BLE001
        print(f"[manifest] cannot parse runtime contract from {runtime_dir}: {exc}", file=sys.stderr)
        return 2
    if args.refresh_manifest:
        return refresh_manifest(manifest_path, runtime_dir)
    if args.print_contract:
        print(json.dumps(runtime_snapshot(contract), indent=2, ensure_ascii=False))
        return 0
    if not args.candidates:
        ap.error("at least one candidate .glb is required (or use --refresh-manifest / --print-contract)")
    if not manifest_path.exists():
        print(f"[manifest] missing manifest {manifest_path}", file=sys.stderr)
        return 2
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sync_problems = check_manifest_sync(manifest, contract)
    if sync_problems:
        print("[manifest] runtime contract drift detected — refresh with --refresh-manifest and review:")
        for p in sync_problems:
            print("  -", p)
        # Drift invalidates the acceptance contract; fail hard rather than silently validating against stale rules.
        return 2 if not args.candidates else 1 if args.strict else 2

    reports = []
    any_fail = False
    for cand in args.candidates:
        path = Path(cand)
        cid = args.character or infer_character(path, contract)
        if cid is None:
            print(f"[usage] cannot infer character for {path}; pass --character jay|sunghoon", file=sys.stderr)
            return 2
        rep = validate_candidate(path, cid, manifest, contract, args.profile)
        if args.strict:
            for it in rep.items:
                if it["severity"] == "warning":
                    it["severity"] = "error"
        out = rep.finalize()
        reports.append(out)
        print_report(rep, out, verbose=not args.quiet)
        if not out["ok"]:
            any_fail = True
    if args.json_path:
        jp = Path(args.json_path)
        jp.parent.mkdir(parents=True, exist_ok=True)
        if len(reports) == 1 and jp.suffix.lower() != ".json" or jp.is_dir():
            jp.mkdir(parents=True, exist_ok=True)
            for r in reports:
                (jp / (Path(r["candidate"]).stem + ".validation.json")).write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            jp.write_text(json.dumps(reports[0] if len(reports) == 1 else reports, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[report] wrote {jp}")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main())
