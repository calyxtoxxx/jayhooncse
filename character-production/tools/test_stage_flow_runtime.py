#!/usr/bin/env python3
"""Isolated end-to-end tests for stage_flow_runtime.py.

Builds a throwaway copy of the runtime source + baseline GLBs in a temp dir and
runs stage / verify / rollback against that copy only.  The real
character-production/runtime and runtime_backups are never touched.

Run:  python test_stage_flow_runtime.py
"""
from __future__ import annotations

import json
import shutil
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage_flow_runtime as sfr  # noqa: E402
import validate_flow_runtime as vfr  # noqa: E402

REAL_RUNTIME = HERE.parent / "runtime"
MANIFEST = HERE / "flow_runtime_manifest.json"


def repack(js: dict, binc: bytes) -> bytes:
    jb = json.dumps(js, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    jb += b" " * ((4 - len(jb) % 4) % 4)
    bb = binc + b"\x00" * ((4 - len(binc) % 4) % 4)
    total = 12 + 8 + len(jb) + 8 + len(bb)
    return struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(bb), 0x004E4942) + bb


def sha(path: Path) -> str:
    return vfr.sha256_file(path)


class Env:
    def __init__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="stage_test_"))
        self.runtime = self.tmp / "runtime"
        self.backups = self.tmp / "runtime_backups"
        # mirror the files the validator/runtime contract reads
        shutil.copytree(REAL_RUNTIME / "js", self.runtime / "js")
        (self.runtime / "assets" / "models").mkdir(parents=True)
        # Use the stable procedural reference GLBs, not whatever happens to be
        # installed in the live runtime at test time.
        for fn in ("jay.glb", "sunghoon.glb"):
            shutil.copy2(HERE.parent / "model" / "out" / fn, self.runtime / "assets" / "models" / fn)
        (self.runtime / "vendor" / "three").mkdir(parents=True)
        for fn in ("three.core.min.js", "three.module.min.js"):
            shutil.copy2(REAL_RUNTIME / "vendor" / "three" / fn, self.runtime / "vendor" / "three" / fn)
        shutil.copy2(REAL_RUNTIME / "index.html", self.runtime / "index.html")
        shutil.copy2(REAL_RUNTIME / "serve.py", self.runtime / "serve.py")
        self.base = {cid: sha(self.runtime / "assets/models" / f"{cid}.glb") for cid in ("jay", "sunghoon")}
        self.cand = {}
        for cid in ("jay", "sunghoon"):
            js, binc, _ = vfr.load_glb(self.runtime / "assets/models" / f"{cid}.glb")
            js["asset"]["generator"] = "candidate-test-only"
            p = self.tmp / f"candidate_{cid}.glb"
            p.write_bytes(repack(js, binc))
            self.cand[cid] = p
        self.invalid = self.tmp / "invalid_jay.glb"
        js, binc, _ = vfr.load_glb(self.runtime / "assets/models" / "jay.glb")
        for a in js["animations"]:
            if a["name"] == "Idle":
                a["name"] = "JazzHands"
        self.invalid.write_bytes(repack(js, binc))

    def run(self, *argv) -> int:
        return sfr.main(["--runtime-dir", str(self.runtime), "--backup-root", str(self.backups), "--manifest", str(MANIFEST), *argv])

    def installed(self, cid: str) -> str:
        return sha(self.runtime / "assets/models" / f"{cid}.glb")

    def close(self):
        shutil.rmtree(self.tmp, ignore_errors=True)


def main() -> int:
    env = Env()
    passed, failed = [], []

    def check(name, cond, detail=""):
        (passed if cond else failed).append(name)
        print(("PASS " if cond else "FAIL ") + name + (f" — {detail}" if detail and not cond else ""))

    try:
        initial_backups = sorted(p.name for p in env.backups.glob("models-*")) if env.backups.exists() else []
        check("fresh env has no backups", initial_backups == [])

        # usage / approval / dry-run gates
        rc = env.run("stage", "--jay", str(env.cand["jay"]), "--dry-run")
        check("stage without --approve refused (rc=2), nothing changed", rc == 2 and env.installed("jay") == env.base["jay"] and not env.backups.exists())

        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("stage", "--jay", str(env.cand["jay"]), "--approve", "jay", "--dry-run")
        check("stage --dry-run passes validation and writes nothing", rc == 0 and env.installed("jay") == env.base["jay"] and not env.backups.exists(), buf.getvalue()[-500:])

        rc = env.run("stage", "--jay", str(env.invalid), "--approve", "jay")
        check("invalid candidate refused (rc=1), nothing changed", rc == 1 and env.installed("jay") == env.base["jay"] and not env.backups.exists(), f"rc={rc} backups={list(env.backups.glob('*')) if env.backups.exists() else []}")

        # successful single-character stage
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("stage", "--jay", str(env.cand["jay"]), "--approve", "jay", "--quiet")
        state = json.loads((env.backups / "active.json").read_text(encoding="utf-8"))
        bdir = Path(state["backupDir"])
        check("stage --jay succeeds", rc == 0 and env.installed("jay") == sha(env.cand["jay"]), buf.getvalue()[-800:])
        check("untouched character model stays baseline", env.installed("sunghoon") == env.base["sunghoon"])
        check("backup dir created outside runtime with both originals", bdir.is_dir() and not bdir.is_relative_to(env.runtime) and (bdir / "jay.glb").exists() and (bdir / "sunghoon.glb").exists())
        check("backup holds original jay hash", sha(bdir / "jay.glb") == env.base["jay"])
        bmeta = json.loads((bdir / "backup.json").read_text(encoding="utf-8"))
        check("backup metadata records both models + candidate", bmeta["models"]["jay"]["sha256"] == env.base["jay"] and bmeta["models"]["sunghoon"]["sha256"] == env.base["sunghoon"] and bmeta["candidates"]["jay"]["validationOk"] is True)

        # staging identical candidate again refused
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("stage", "--jay", str(env.cand["jay"]), "--approve", "jay")
        check("byte-identical re-stage refused", rc == 1 and env.installed("jay") == sha(env.cand["jay"]))

        # verify installed
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("verify", "--quiet")
        check("verify passes on staged runtime copy", rc == 0, buf.getvalue()[-600:])

        # rollback dry run
        rc = env.run("rollback", "--dry-run")
        check("rollback --dry-run changes nothing", rc == 0 and env.installed("jay") == sha(env.cand["jay"]))

        # real rollback
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("rollback")
        state = json.loads((env.backups / "active.json").read_text(encoding="utf-8"))
        check("rollback restores baseline jay", rc == 0 and env.installed("jay") == env.base["jay"] and env.installed("sunghoon") == env.base["sunghoon"], buf.getvalue()[-800:])
        check("rollback records state and keeps a pre-rollback safety backup", bool(state.get("rolledBackAt")) and state.get("rollbackOf") == str(bdir) and (Path(state["backupDir"]) / "jay.glb").exists() and sha(Path(state["backupDir"]) / "jay.glb") == sha(env.cand["jay"]))

        # stage both, then rollback both
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("stage", "--jay", str(env.cand["jay"]), "--sunghoon", str(env.cand["sunghoon"]), "--approve", "all", "--quiet")
        check("stage both with --approve all succeeds", rc == 0 and env.installed("jay") == sha(env.cand["jay"]) and env.installed("sunghoon") == sha(env.cand["sunghoon"]), buf.getvalue()[-800:])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("rollback")
        check("rollback both restores both baselines", rc == 0 and env.installed("jay") == env.base["jay"] and env.installed("sunghoon") == env.base["sunghoon"], buf.getvalue()[-800:])

        # corrupt backup must abort without changing installed models
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("stage", "--jay", str(env.cand["jay"]), "--approve", "jay", "--quiet")
        state = json.loads((env.backups / "active.json").read_text(encoding="utf-8"))
        bdir2 = Path(state["backupDir"])
        data = bytearray((bdir2 / "jay.glb").read_bytes())
        data[-1] ^= 0xFF
        (bdir2 / "jay.glb").write_bytes(bytes(data))
        before = env.installed("jay")
        rc = env.run("rollback")
        check("corrupt backup aborts rollback and leaves models unchanged", rc == 1 and env.installed("jay") == before, f"rc={rc}")

        # restore from the last known-good backup
        good = sorted(p for p in env.backups.glob("models-*-stage") if sha(p / "jay.glb") == env.base["jay"])[-1]
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = env.run("rollback", "--backup", str(good))
        check("rollback --backup <good dir> restores baseline even after a corrupt newer backup", rc == 0 and env.installed("jay") == env.base["jay"], buf.getvalue()[-600:])
    finally:
        env.close()

    print(f"\n{len(passed)} passed, {len(failed)} failed")
    if failed:
        print("FAILED:", failed)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
