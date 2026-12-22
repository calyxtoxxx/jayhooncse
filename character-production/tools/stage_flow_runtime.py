#!/usr/bin/env python3
"""Staged, reversible installer for approved Flow-derived runtime GLBs.

Scope: ONLY character-production/runtime/assets/models/{jay,sunghoon}.glb.
It never edits runtime JavaScript, Flow production assets or model/out, and it
never starts/stops a server.  Backups live OUTSIDE the served runtime tree
(default: character-production/runtime_backups/) so they are not publicly served.

Commands
--------
    # Dry run: validate candidates and print the plan, touch nothing.
    python stage_flow_runtime.py stage --jay <candidate.glb> --sunghoon <candidate.glb> --approve jay,sunghoon --dry-run

    # Install (both candidates must pass the full validator and be approved).
    python stage_flow_runtime.py stage --jay <candidate.glb> --approve jay

    python stage_flow_runtime.py status
    python stage_flow_runtime.py verify            # validate currently installed models
    python stage_flow_runtime.py list
    python stage_flow_runtime.py rollback          # undo most recent stage using active.json
    python stage_flow_runtime.py rollback --backup <backup dir>

Safety properties
-----------------
* Approval gate: --approve must list every character being staged (or 'all').
* Full-profile validator must report zero errors before anything is written.
* Originals are copied into a timestamped backup folder (with SHA-256) first.
* Installation is atomic per file (same-directory temp file + os.replace) and
  the installed SHA-256 is verified against the approved candidate.
* Any failure during install triggers an automatic restore from the backup.
* Rollback makes a safety backup of the current models before restoring, so a
  rollback is itself reversible.
* No cache clearing is needed: serve.py sends Cache-Control: no-store for every
  response and runtime/.cache only contains TTS JSON.  The UI "Reload models"
  action appends ?v=<timestamp> to the GLB URL; a normal page refresh also works.
* After staging, run the browser QA yourself.  This script never claims visual
  or functional acceptance.

Exit codes: 0 ok, 1 validation/refusal/operation failure, 2 usage/manifest problem.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_flow_runtime as vfr  # noqa: E402

CP_DIR = HERE.parent
DEFAULT_RUNTIME = CP_DIR / "runtime"
DEFAULT_BACKUP_ROOT = CP_DIR / "runtime_backups"
DEFAULT_MANIFEST = HERE / "flow_runtime_manifest.json"
STATE_NAME = "active.json"


# ---------------------------------------------------------------------------
# Filesystem helpers
# ---------------------------------------------------------------------------
def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def unique_dir(parent: Path, name: str) -> Path:
    parent.mkdir(parents=True, exist_ok=True)
    cand = parent / name
    n = 2
    while cand.exists():
        cand = parent / f"{name}-{n}"
        n += 1
    cand.mkdir(parents=False, exist_ok=False)
    return cand


def atomic_copy(src: Path, dest: Path, mode: int | None = None) -> None:
    fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=str(dest.parent))
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as out, src.open("rb") as inp:
            shutil.copyfileobj(inp, out, length=1 << 20)
            out.flush()
            os.fsync(out.fileno())
        if mode is not None:
            os.chmod(tmp, mode)
        os.replace(tmp, dest)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def atomic_write_json(path: Path, obj) -> None:
    data = (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


# ---------------------------------------------------------------------------
# Context + state
# ---------------------------------------------------------------------------
class Ctx:
    def __init__(self, args):
        self.runtime_dir = Path(args.runtime_dir).resolve() if getattr(args, "runtime_dir", None) else DEFAULT_RUNTIME
        self.models_dir = self.runtime_dir / "assets" / "models"
        self.backup_root = Path(args.backup_root).resolve() if getattr(args, "backup_root", None) else DEFAULT_BACKUP_ROOT
        self.manifest_path = Path(args.manifest).resolve() if getattr(args, "manifest", None) else DEFAULT_MANIFEST
        self.state_path = self.backup_root / STATE_NAME
        self.manifest = None
        self.contract = None

    def load(self):
        if not self.manifest_path.exists():
            raise SystemExit(f"[error] manifest missing: {self.manifest_path}")
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.contract = vfr.load_runtime_contract(self.runtime_dir)
        drift = vfr.check_manifest_sync(self.manifest, self.contract)
        if drift:
            print("[error] runtime contract drift; run validate_flow_runtime.py --refresh-manifest and review:")
            for d in drift:
                print("  -", d)
            raise SystemExit(2)

    def load_state(self) -> dict:
        if self.state_path.exists():
            try:
                return json.loads(self.state_path.read_text(encoding="utf-8"))
            except Exception as exc:  # noqa: BLE001
                raise SystemExit(f"[error] state file unreadable: {self.state_path}: {exc}")
        return {"schema": "flow-runtime-stage/1", "history": []}

    def save_state(self, state: dict) -> None:
        state["updatedAt"] = now_iso()
        atomic_write_json(self.state_path, state)


def model_entry(ctx: Ctx, cid: str) -> dict:
    return (ctx.manifest.get("assets") or {})[cid]


def current_model_info(ctx: Ctx, cid: str) -> dict:
    entry = model_entry(ctx, cid)
    path = ctx.models_dir / entry["file"]
    if not path.exists():
        return {"file": entry["file"], "present": False}
    return {"file": entry["file"], "present": True, "bytes": path.stat().st_size, "sha256": sha256_file(path)}


def make_backup(ctx: Ctx, reason: str, extra: dict | None = None) -> tuple[Path, dict]:
    stamp = _dt.datetime.now(_dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    bdir = unique_dir(ctx.backup_root, f"models-{stamp}-{reason}")
    meta = {
        "schema": "flow-runtime-backup/1",
        "createdAt": now_iso(),
        "reason": reason,
        "runtimeDir": str(ctx.runtime_dir),
        "models": {},
        **(extra or {}),
    }
    for cid, entry in (ctx.manifest.get("assets") or {}).items():
        src = ctx.models_dir / entry["file"]
        dst = bdir / entry["file"]
        if src.exists():
            before = sha256_file(src)
            shutil.copy2(src, dst)
            after = sha256_file(dst)
            if before != after:
                raise RuntimeError(f"backup copy hash mismatch for {cid}")
            meta["models"][cid] = {"file": entry["file"], "present": True, "bytes": dst.stat().st_size, "sha256": after}
        else:
            meta["models"][cid] = {"file": entry["file"], "present": False}
    atomic_write_json(bdir / "backup.json", meta)
    return bdir, meta


def restore_backup(ctx: Ctx, bdir: Path, meta: dict) -> list[str]:
    restored = []
    for cid, m in (meta.get("models") or {}).items():
        dest = ctx.models_dir / m["file"]
        src = bdir / m["file"]
        if m.get("present"):
            if not src.exists():
                raise RuntimeError(f"backup file missing: {src}")
            got = sha256_file(src)
            if got != m.get("sha256"):
                raise RuntimeError(f"backup hash mismatch for {cid}: {got} != {m.get('sha256')}")
            mode = dest.stat().st_mode & 0o777 if dest.exists() else None
            atomic_copy(src, dest, mode)
            if sha256_file(dest) != m["sha256"]:
                raise RuntimeError(f"restored file hash mismatch for {cid}")
            restored.append(f"{cid}: restored {m['sha256'][:12]}… ({m['bytes']} bytes)")
        else:
            if dest.exists():
                dest.unlink()
            restored.append(f"{cid}: removed (was absent in backup)")
    return restored


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
def cmd_stage(args) -> int:
    ctx = Ctx(args)
    ctx.load()
    targets: dict[str, Path] = {}
    for cid in ("jay", "sunghoon"):
        p = getattr(args, cid, None)
        if p:
            targets[cid] = Path(p).resolve()
    if not targets:
        print("[usage] stage requires at least one of --jay <glb> / --sunghoon <glb>")
        return 2
    if args.approve is None:
        print("[refused] --approve is required for stage (list the approved characters, comma separated, or 'all').")
        return 2
    approved = {x.strip().lower() for x in str(args.approve).split(",") if x.strip()}
    if "all" in approved:
        approved = set(targets)
    unapproved = sorted(set(targets) - approved)
    if unapproved:
        print(f"[refused] candidates not covered by --approve: {unapproved}; approved={sorted(approved)}")
        return 2

    # 1) validate every candidate before touching anything
    results = {}
    ok_all = True
    for cid, cand in targets.items():
        if not cand.is_file():
            print(f"[error] candidate for {cid} not found: {cand}")
            ok_all = False
            continue
        rep = vfr.validate_candidate(cand, cid, ctx.manifest, ctx.contract, "full")
        out = rep.finalize()
        vfr.print_report(rep, out, verbose=not args.quiet)
        results[cid] = {"candidate": str(cand), "sha256": out["metrics"].get("sha256"), "bytes": out["metrics"].get("bytes"), "validationOk": out["ok"], "errorCount": out["errorCount"], "warningCount": out["warningCount"]}
        if not out["ok"]:
            ok_all = False
    if not ok_all:
        print("[refused] one or more candidates failed full validation; nothing was modified.")
        return 1

    # 2) refuse no-op / self-copy
    for cid, cand in targets.items():
        dest = ctx.models_dir / model_entry(ctx, cid)["file"]
        if dest.exists() and sha256_file(dest) == sha256_file(cand):
            print(f"[refused] candidate for {cid} is byte-identical to the installed model; nothing to stage.")
            return 1

    stamp = now_iso()
    if args.dry_run:
        print("\n[plan] dry run — no files will be written")
        for cid, cand in targets.items():
            entry = model_entry(ctx, cid)
            print(f"  validate {cid}: PASS ({results[cid]['bytes']} bytes, sha256 {results[cid]['sha256']})")
            print(f"  backup   {ctx.models_dir / entry['file']} -> {ctx.backup_root}/models-<timestamp>-stage/{entry['file']}")
            print(f"  install  {cand} -> {ctx.models_dir / entry['file']} (atomic replace, SHA-256 verified)")
        print("  cache: none to clear (Cache-Control: no-store; runtime/.cache is TTS only)")
        print("  state:  " + str(ctx.state_path))
        return 0

    # 3) backup originals
    ctx.backup_root.mkdir(parents=True, exist_ok=True)
    bdir, meta = make_backup(ctx, "stage", {"candidates": results, "approved": sorted(approved)})

    # 4) atomic install with automatic restore on failure
    installed: dict[str, dict] = {}
    modes: dict[str, int | None] = {}
    try:
        for cid, cand in targets.items():
            entry = model_entry(ctx, cid)
            dest = ctx.models_dir / entry["file"]
            ctx.models_dir.mkdir(parents=True, exist_ok=True)
            modes[cid] = dest.stat().st_mode & 0o777 if dest.exists() else None
            atomic_copy(cand, dest, modes[cid])
            got = sha256_file(dest)
            want = results[cid]["sha256"]
            if got != want:
                raise RuntimeError(f"installed hash mismatch for {cid}: {got} != {want}")
            installed[cid] = {"file": entry["file"], "sha256": got, "bytes": dest.stat().st_size, "source": str(cand), "installedAt": stamp}
        # record success
        state = ctx.load_state()
        state["schema"] = "flow-runtime-stage/1"
        state["backupDir"] = str(bdir)
        state["stagedAt"] = stamp
        state["staged"] = {**(state.get("staged") or {}), **installed}
        state["approved"] = sorted(approved)
        state["rolledBackAt"] = None
        state["history"] = (state.get("history") or [])[-19:] + [{"event": "stage", "at": stamp, "backupDir": str(bdir), "installed": {k: v["sha256"] for k, v in installed.items()}, "approved": sorted(approved)}]
        ctx.save_state(state)
    except Exception as exc:  # noqa: BLE001
        print(f"[error] install failed: {exc}; restoring originals from {bdir}")
        try:
            for cid in installed:
                entry = model_entry(ctx, cid)
                dest = ctx.models_dir / entry["file"]
                bsrc = bdir / entry["file"]
                if meta["models"][cid]["present"]:
                    atomic_copy(bsrc, dest, modes.get(cid))
                elif dest.exists():
                    dest.unlink()
            print("[recovery] originals restored")
        except Exception as rexc:  # noqa: BLE001
            print(f"[CRITICAL] automatic restore failed: {rexc}. Restore manually from {bdir}")
        return 1

    print(f"\n[staged] backup: {bdir}")
    for cid, info in installed.items():
        print(f"  {cid}: {info['bytes']} bytes sha256 {info['sha256']} -> {ctx.models_dir / info['file']}")
    print("  state: " + str(ctx.state_path))
    print("  cache: nothing to clear (server sends Cache-Control: no-store; runtime/.cache holds TTS JSON only)")
    print("  next: reload the runtime page in a browser (or click 'Reload models' which appends ?v=<timestamp>) and run QA:")
    print("        node runtime/qa/e2e/smoke.mjs   # then full visual/interaction QA; staging is NOT acceptance")
    print("  undo: python character-production/tools/stage_flow_runtime.py rollback")
    return 0


def cmd_rollback(args) -> int:
    ctx = Ctx(args)
    ctx.load()
    state = ctx.load_state()
    bdir = Path(args.backup).resolve() if args.backup else (Path(state["backupDir"]).resolve() if state.get("backupDir") else None)
    if bdir is None:
        print("[error] no active backup recorded and no --backup given")
        return 2
    meta_path = bdir / "backup.json"
    if not meta_path.exists():
        print(f"[error] backup metadata missing: {meta_path}")
        return 2
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    # verify backup files before making any change
    for cid, m in (meta.get("models") or {}).items():
        if m.get("present"):
            f = bdir / m["file"]
            if not f.exists() or sha256_file(f) != m.get("sha256"):
                print(f"[error] backup for {cid} is missing or corrupt ({f}); rollback aborted, nothing changed")
                return 1
    if args.dry_run:
        print(f"[plan] rollback from {bdir} (dry run, nothing written)")
        for cid, m in (meta.get("models") or {}).items():
            print(f"  {cid}: " + (f"restore {m['sha256'][:12]}… {m['bytes']} bytes" if m.get("present") else "remove (absent in backup)"))
        return 0
    try:
        safety_dir, _safety = make_backup(ctx, "pre-rollback") if not args.no_safety_backup else (None, None)
        restored = restore_backup(ctx, bdir, meta)
    except Exception as exc:  # noqa: BLE001
        print(f"[error] rollback failed: {exc}")
        return 1
    stamp = now_iso()
    state["rolledBackAt"] = stamp
    state["rollbackOf"] = str(bdir)
    if safety_dir is not None:
        state["backupDir"] = str(safety_dir)
    state["staged"] = {}
    state["history"] = (state.get("history") or [])[-19:] + [{"event": "rollback", "at": stamp, "restoredFrom": str(bdir), "safetyBackup": str(safety_dir) if safety_dir else None, "models": {cid: m.get("sha256") for cid, m in (meta.get("models") or {}).items()}}]
    ctx.save_state(state)
    print(f"[rolled back] from {bdir}")
    for line in restored:
        print("  " + line)
    if safety_dir is not None:
        print(f"  safety backup of the previous installed models kept at {safety_dir}")
    print("  reload the runtime page (no server restart needed; responses are Cache-Control: no-store)")
    return 0


def cmd_status(args) -> int:
    ctx = Ctx(args)
    ctx.load()
    state = ctx.load_state()
    print(f"runtime dir : {ctx.runtime_dir}")
    print(f"backup root : {ctx.backup_root}")
    print(f"active backup: {state.get('backupDir')}")
    print(f"stagedAt    : {state.get('stagedAt')}  rolledBackAt: {state.get('rolledBackAt')}")
    for cid, entry in (ctx.manifest.get("assets") or {}).items():
        cur = current_model_info(ctx, cid)
        base = entry.get("baseline") or {}
        tag = "BASELINE" if cur.get("present") and cur.get("sha256") == base.get("sha256") else ("CANDIDATE" if cur.get("present") else "MISSING")
        print(f"  {cid}: {tag} file={entry['file']} bytes={cur.get('bytes')} sha256={cur.get('sha256')}")
        if tag == "CANDIDATE":
            print(f"         baseline sha256={base.get('sha256')} bytes={base.get('bytes')}")
    backups = sorted(p.name for p in ctx.backup_root.glob("models-*") if p.is_dir()) if ctx.backup_root.exists() else []
    print(f"backups ({len(backups)}): " + (", ".join(backups[-8:]) if backups else "none"))
    return 0


def cmd_list(args) -> int:
    ctx = Ctx(args)
    if not ctx.backup_root.exists():
        print("no backups yet")
        return 0
    for p in sorted(ctx.backup_root.glob("models-*")):
        mp = p / "backup.json"
        if not mp.exists():
            print(f"{p.name}: (no backup.json)")
            continue
        meta = json.loads(mp.read_text(encoding="utf-8"))
        models = ", ".join(f"{cid}={'present ' + m['sha256'][:10] if m.get('present') else 'absent'}" for cid, m in (meta.get("models") or {}).items())
        print(f"{p.name}: reason={meta.get('reason')} created={meta.get('createdAt')} {models}")
    return 0


def cmd_verify(args) -> int:
    ctx = Ctx(args)
    ctx.load()
    ok_all = True
    for cid, entry in (ctx.manifest.get("assets") or {}).items():
        path = ctx.models_dir / entry["file"]
        rep = vfr.validate_candidate(path, cid, ctx.manifest, ctx.contract, "full")
        out = rep.finalize()
        vfr.print_report(rep, out, verbose=not args.quiet)
        ok_all = ok_all and out["ok"]
    print("\n[verify] " + ("PASS — installed models satisfy the full static contract (browser/visual QA still required)" if ok_all else "FAIL"))
    return 0 if ok_all else 1


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Staged reversible installer for approved Flow-derived runtime GLBs.")
    ap.add_argument("--runtime-dir", default=None, help="runtime directory (default character-production/runtime)")
    ap.add_argument("--backup-root", default=None, help="backup directory outside runtime/ (default character-production/runtime_backups)")
    ap.add_argument("--manifest", default=None, help="validator manifest path")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("stage", help="validate, back up and atomically install approved candidate GLBs")
    sp.add_argument("--jay", help="candidate GLB for jay")
    sp.add_argument("--sunghoon", help="candidate GLB for sunghoon")
    sp.add_argument("--approve", help="comma-separated approved characters (or 'all'); required")
    sp.add_argument("--dry-run", action="store_true", help="validate and print the plan without writing")
    sp.add_argument("--quiet", action="store_true", help="hide validator info lines")
    sp.set_defaults(func=cmd_stage)

    rp = sub.add_parser("rollback", help="restore models from a backup (default: the backup recorded by the last stage)")
    rp.add_argument("--backup", help="specific backup directory")
    rp.add_argument("--dry-run", action="store_true", help="print what would be restored")
    rp.add_argument("--no-safety-backup", action="store_true", help="skip snapshotting the currently installed models before restoring")
    rp.set_defaults(func=cmd_rollback)

    for name, fn in (("status", cmd_status), ("list", cmd_list)):
        p = sub.add_parser(name, help=f"{name} of staging state / backups")
        p.set_defaults(func=fn)

    vp = sub.add_parser("verify", help="run the full static validator on the currently installed runtime models")
    vp.add_argument("--quiet", action="store_true")
    vp.set_defaults(func=cmd_verify)
    return ap


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
