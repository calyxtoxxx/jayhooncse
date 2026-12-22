#!/usr/bin/env python3
"""Regression tests for validate_flow_runtime.py (read-only w.r.t. the runtime).

Each test copies the installed jay.glb into a temp directory, mutates the copy
and checks that the validator reports the expected contract code.

Run:  python test_validate_flow_runtime.py
"""
from __future__ import annotations

import copy
import json
import shutil
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_flow_runtime as vfr  # noqa: E402

RUNTIME = HERE.parent / "runtime"
MANIFEST = HERE / "flow_runtime_manifest.json"
# Stable reference fixtures: the procedural baseline GLBs.  (The installed
# runtime assets are intentionally NOT used as fixtures — they may be replaced
# by approved Flow candidates at any time.)
BASELINE_JAY = HERE.parent / "model/out/jay.glb"
BASELINE_SUN = HERE.parent / "model/out/sunghoon.glb"


def repack(js: dict, binc: bytes) -> bytes:
    jb = json.dumps(js, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    bb = binc + b"\x00" * ((4 - len(binc) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    out = struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<II", len(jb), 0x4E4F534A) + jb
    out += struct.pack("<II", len(bb), 0x004E4942) + bb
    return out


def load_base():
    js, binc, _ = vfr.load_glb(BASELINE_JAY)
    return copy.deepcopy(js), bytearray(binc)


class Fixture:
    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="vfr_test_"))
        self.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.contract = vfr.load_runtime_contract(RUNTIME)

    def run(self, js, binc, name="cand_jay.glb", profile="full", character="jay"):
        p = self.tmp / name
        p.write_bytes(repack(js, bytes(binc)))
        rep = vfr.validate_candidate(p, character, self.manifest, self.contract, profile)
        return rep, rep.finalize()

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def codes(out, severity=None):
    items = out["errors"] + out["warnings"] + out["infos"]
    return {i["code"] for i in items if severity is None or i["code"] in {e["code"] for e in out[severity if severity != "info" else "infos"]}}


def main() -> int:
    fx = Fixture()
    failures = []
    passed = []

    def check(name, cond, detail=""):
        (passed if cond else failures).append(name)
        print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

    try:
        # 0. Reference baselines pass the full contract.
        for cid, path in (("jay", BASELINE_JAY), ("sunghoon", BASELINE_SUN)):
            rep = vfr.validate_candidate(path, cid, fx.manifest, fx.contract, "full")
            out = rep.finalize()
            check(f"baseline {cid} passes full profile", out["ok"], json.dumps(out["errors"]))
        check("manifest snapshot matches live runtime", vfr.check_manifest_sync(fx.manifest, fx.contract) == [], str(vfr.check_manifest_sync(fx.manifest, fx.contract)))

        # 1. Missing Idle clip.
        js, binc = load_base()
        for a in js["animations"]:
            if a["name"] == "Idle":
                a["name"] = "JazzHands"
        _, out = fx.run(js, binc)
        check("renamed Idle -> ANIM_REQUIRED_MISSING", not out["ok"] and any(e["code"] == "ANIM_REQUIRED_MISSING" and "'Idle'" in e["message"] for e in out["errors"]), str(out["errors"]))

        # 2. Mixamo-prefixed bone name is not in the runtime alias table.
        js, binc = load_base()
        for nd in js["nodes"]:
            if nd.get("name") == "upper_arm.L":
                nd["name"] = "mixamorig:LeftArm"
        rep, out = fx.run(js, binc)
        check("mixamorig bone rename -> BONE_ROLES_MISSING (upperArmL)", any(e["code"] == "BONE_ROLES_MISSING" and "upperArmL" in e["message"] for e in out["errors"]), str(out["errors"]))

        # 2b. Renaming with an accepted character prefix and separators still resolves.
        js, binc = load_base()
        for nd in js["nodes"]:
            if nd.get("name") == "upper_arm.L":
                nd["name"] = "Jay_LeftArm"
        rep, out = fx.run(js, binc)
        check("Jay_LeftArm resolves to upperArmL via alias + prefix strip", out["ok"] and rep.finalize()["metrics"]["bones"]["resolved"].get("upperArmL") == "Jay_LeftArm", str(out["errors"]))

        # 3. Missing extras.targetNames.
        js, binc = load_base()
        for m in js["meshes"]:
            if (m.get("extras") or {}).get("targetNames"):
                m["extras"].pop("targetNames")
        _, out = fx.run(js, binc)
        check("missing morph targetNames -> MORPH_NO_TARGET_NAMES", any(e["code"] == "MORPH_NO_TARGET_NAMES" for e in out["errors"]), str(out["errors"]))

        # 4. Morph targets on only some primitives of the face mesh.
        js, binc = load_base()
        for m in js["meshes"]:
            if (m.get("extras") or {}).get("targetNames"):
                for prim in m["primitives"][1:]:
                    prim.pop("targets", None)
                break
        _, out = fx.run(js, binc)
        check("partial-primitive morph targets -> MORPH_PRIMITIVE_MISMATCH", any(e["code"] == "MORPH_PRIMITIVE_MISMATCH" for e in out["errors"]), str(out["errors"]))

        # 5. Missing required viseme channel (rename viseme_O).
        js, binc = load_base()
        for m in js["meshes"]:
            names = (m.get("extras") or {}).get("targetNames")
            if names and "viseme_O" in names:
                names[names.index("viseme_O")] = "viseme_OH"
        _, out = fx.run(js, binc)
        check("viseme_O missing -> MORPH_VISEMES_MISSING + MORPH_CORE_MISSING", any(e["code"] == "MORPH_VISEMES_MISSING" for e in out["errors"]) and any(e["code"] == "MORPH_CORE_MISSING" for e in out["errors"]), str(out["errors"]))

        # 6. External image reference.
        js, binc = load_base()
        js["images"][0].pop("bufferView", None)
        js["images"][0]["uri"] = "textures/skin_normal.jpg"
        _, out = fx.run(js, binc)
        check("external image -> IMG_EXTERNAL", any(e["code"] == "IMG_EXTERNAL" for e in out["errors"]), str(out["errors"]))

        # 7. Draco required but no decoder wired.
        js, binc = load_base()
        js["extensionsRequired"] = ["KHR_draco_mesh_compression"]
        js["extensionsUsed"] = list(set(js.get("extensionsUsed", [])) | {"KHR_draco_mesh_compression"})
        _, out = fx.run(js, binc)
        check("Draco required -> EXT_UNSUPPORTED", any(e["code"] == "EXT_UNSUPPORTED" for e in out["errors"]), str(out["errors"]))

        # 8. Duplicate canonical clip + unmapped clip.
        js, binc = load_base()
        dup = copy.deepcopy(next(a for a in js["animations"] if a["name"] == "Idle"))
        dup["name"] = "Armature|Idle_01"
        js["animations"].append(dup)
        un = copy.deepcopy(dup)
        un["name"] = "Regal"
        js["animations"].append(un)
        _, out = fx.run(js, binc)
        check("duplicate canonical + unmapped -> ANIM_DUPLICATE_CANONICAL / ANIM_UNMAPPED_CLIPS", any(w["code"] == "ANIM_DUPLICATE_CANONICAL" for w in out["warnings"]) and any(w["code"] == "ANIM_UNMAPPED_CLIPS" for w in out["warnings"]), str(out["warnings"]))

        # 9. Root motion in Walk.
        js, binc = load_base()
        nodes = js["nodes"]
        root = next(i for i, nd in enumerate(nodes) if nd.get("name") == "root")
        walk = next(a for a in js["animations"] if a["name"] == "Walk")
        hit = None
        for ch in walk["channels"]:
            if ch["target"]["node"] == root and ch["target"]["path"] == "translation":
                hit = walk["samplers"][ch["sampler"]]
        check("Walk has root translation sampler", hit is not None)
        acc = js["accessors"][hit["output"]]
        bv = js["bufferViews"][acc["bufferView"]]
        start = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        n = acc["count"]
        for k in range(n):
            x = struct.unpack_from("<f", binc, start + k * 12)[0]
            struct.pack_into("<f", binc, start + k * 12, x + 0.2 * k / max(1, n - 1))
        _, out = fx.run(js, binc)
        check("root translation drift -> ANIM_ROOT_MOTION", any(w["code"] == "ANIM_ROOT_MOTION" and "Walk" in w["message"] for w in out["warnings"]), str(out["errors"]) + str(out["warnings"]))

        # 10. Partial clip (drop every 'scale' channel of one clip).
        js, binc = load_base()
        wave = next(a for a in js["animations"] if a["name"] == "Wave")
        wave["channels"] = [ch for ch in wave["channels"] if ch["target"]["path"] != "scale"]
        _, out = fx.run(js, binc)
        check("partial TRS tracks -> ANIM_PARTIAL_TRACKS", any(w["code"] == "ANIM_PARTIAL_TRACKS" and "Wave" in w["message"] for w in out["warnings"]), str(out["warnings"]))

        # 11. Extra skin influence set.
        js, binc = load_base()
        for m in js["meshes"]:
            for prim in m["primitives"]:
                a = prim["attributes"]
                if "JOINTS_0" in a:
                    a["JOINTS_1"] = a["JOINTS_0"]
                    a["WEIGHTS_1"] = a["WEIGHTS_0"]
                    break
            else:
                continue
            break
        _, out = fx.run(js, binc)
        check("JOINTS_1 present -> SKIN_EXTRA_INFLUENCES", any(e["code"] == "SKIN_EXTRA_INFLUENCES" for e in out["errors"]), str(out["errors"]))

        # 12. Prop bone removed from skin.joints.
        js, binc = load_base()
        for skin in js["skins"]:
            skin["joints"] = [j for j in skin["joints"] if js["nodes"][j].get("name") != "prop_guitar"]
        _, out = fx.run(js, binc)
        check("prop bone dropped from joints -> PROP_BONE_NOT_JOINT", any(e["code"] == "PROP_BONE_NOT_JOINT" for e in out["errors"]), str(out["errors"]))

        # 13. Non-identity armature transform is flagged.
        js, binc = load_base()
        arm = next(nd for nd in js["nodes"] if nd.get("name") == "Jay_Armature")
        arm["scale"] = [1.0, 1.0, 1.0]
        arm["translation"] = [0.25, 0.0, 0.0]
        _, out = fx.run(js, binc)
        check("off-origin armature -> RIG_ARMATURE_TRANSFORM + SCALE_NOT_CENTRED", any(w["code"] == "RIG_ARMATURE_TRANSFORM" for w in out["warnings"]) and any(w["code"] == "SCALE_NOT_CENTRED" for w in out["warnings"]), str(out["warnings"]))

        # 14. Preflight downgrades contract failures but not structural ones.
        js, binc = load_base()
        js["animations"] = []
        _, out = fx.run(js, binc, profile="preflight")
        check("preflight: missing clips/skins downgraded, still ok", out["ok"] and any("ANIM_REQUIRED_MISSING" in w["code"] for w in out["warnings"]), str(out["errors"]))
        js, binc = load_base()
        js["images"][0].pop("bufferView", None)
        js["images"][0]["uri"] = "x.jpg"
        _, out = fx.run(js, binc, profile="preflight")
        check("preflight: external image still an error", not out["ok"] and any(e["code"] == "IMG_EXTERNAL" for e in out["errors"]), str(out["errors"]))

        # 15. Flow mesh-only source passes preflight, fails full.
        flow = HERE.parent / "reconstruction/work/flow_base/sunghoon_flow_r384_d80k.glb"
        if flow.exists():
            rep = vfr.validate_candidate(flow, "sunghoon", fx.manifest, fx.contract, "preflight")
            o1 = rep.finalize()
            rep2 = vfr.validate_candidate(flow, "sunghoon", fx.manifest, fx.contract, "full")
            o2 = rep2.finalize()
            check("unrigged Flow base: preflight PASS / full FAIL", o1["ok"] and not o2["ok"], f"preflight={o1['errorCount']} full={o2['errorCount']}")

        # 16. CLI contract snapshot does not drift after --refresh-manifest.
        tmp_manifest = fx.tmp / "manifest.json"
        shutil.copy2(MANIFEST, tmp_manifest)
        rc = vfr.main(["--manifest", str(tmp_manifest), "--refresh-manifest"])
        check("--refresh-manifest exits 0", rc == 0)
        check("refreshed manifest still in sync", vfr.check_manifest_sync(json.loads(tmp_manifest.read_text(encoding="utf-8")), fx.contract) == [])
    finally:
        fx.close()

    print(f"\n{len(passed)} passed, {len(failures)} failed")
    if failures:
        print("FAILED:", failures)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
