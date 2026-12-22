#!/usr/bin/env python3
"""Zero-dependency installer/updater for my-SDD."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VERSION = (REPO / "VERSION").read_text(encoding="utf-8").strip()
LOCK = ".my-sdd.json"
PACKS = ("backend", "frontend", "llm_native")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(src, dst):
    return {f"{dst}/{p.relative_to(src).as_posix()}": p for p in sorted(src.rglob("*"))
            if p.is_file() and not p.is_symlink() and "__pycache__" not in p.parts and p.suffix != ".pyc"}


def managed_files(packs):
    files = {"AGENTS.md": REPO / "AGENTS.md"}
    for name in ("skills", "harness"):
        files.update(collect(REPO / ".agents" / name, f".agents/{name}"))
    for pack in PACKS:
        if packs.get(pack):
            files.update(collect(REPO / "packs" / pack.replace("_", "-") / "skills", ".agents/skills"))
    return files


def safe_target(root, relative):
    path = root / relative
    if path.resolve() != path.absolute() or not path.resolve().is_relative_to(root):
        raise SystemExit(f"Refusing symlinked/escaping managed target: {relative}")
    return path


def install(target: Path, backend=False, frontend=False, update=False, llm_native=False, force=False):
    target = target.resolve()
    target.mkdir(parents=True, exist_ok=True)
    lock_path = safe_target(target, LOCK)
    old = read_lock(target) if update else {}
    desired = {"backend": backend, "frontend": frontend, "llm_native": llm_native}
    packs = {key: bool(old.get("packs", {}).get(key) or desired[key]) for key in PACKS}
    files = managed_files(packs)
    hashes = old.get("file_hashes", {})
    legacy = update and not hashes
    conflicts = []
    backups = []
    for rel, source in files.items():
        dest = safe_target(target, rel)
        if dest.exists() and not dest.is_file():
            raise SystemExit(f"Managed target is not a file: {rel}")
        if dest.exists() and sha(dest) != sha(source):
            unchanged = hashes.get(rel) == sha(dest)
            if not unchanged and not (legacy or force):
                conflicts.append(rel)
            elif not unchanged:
                backups.append(rel)
    if conflicts:
        raise SystemExit("Locally edited/unmanaged files would be overwritten: " + ", ".join(conflicts)
                         + ". Review and rerun with --force to back them up first.")
    backup_dir = None
    if backups:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        backup_dir = safe_target(target, f".agents/.my-sdd-backups/{stamp}")
        for rel in backups:
            dest = backup_dir / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target / rel, dest)
    # Never copy or overwrite Specs, including project-owned HARNESS.json.
    safe_target(target, ".agents/specs").mkdir(parents=True, exist_ok=True)
    for rel, source in files.items():
        dest = safe_target(target, rel)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or sha(dest) != sha(source):
            shutil.copy2(source, dest)
    lock = {
        "version": VERSION, "packs": packs,
        "managed": ["AGENTS.md", ".agents/skills/", ".agents/harness/"],
        "preserved": [".agents/specs/", ".agents/.harness-state/"],
        "file_hashes": {rel: sha(src) for rel, src in files.items()},
    }
    lock_path.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
    print(f"{'Updated' if update else 'Initialized'} my-SDD {VERSION} in {target}")
    print(f"Packs: {packs}")
    print(f"Preserved project Specs: {target / '.agents/specs'}")
    if backup_dir:
        print(f"Preserved replaced local/legacy files: {backup_dir}")


def read_lock(target):
    path = target / LOCK
    if not path.exists():
        raise SystemExit(f"{path} not found. Run init first.")
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(prog="my_sdd.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("init", "update"):
        p = sub.add_parser(name)
        p.add_argument("target")
        p.add_argument("--backend", action="store_true")
        p.add_argument("--frontend", action="store_true")
        p.add_argument("--llm-native", action="store_true")
        p.add_argument("--force", action="store_true", help="Back up and replace modified managed files")
    p = sub.add_parser("status")
    p.add_argument("target")
    args = ap.parse_args()
    target = Path(args.target)
    if args.cmd in {"init", "update"}:
        install(target, args.backend, args.frontend, args.cmd == "update", args.llm_native, args.force)
    else:
        lock = read_lock(target)
        print(json.dumps(lock, indent=2))
        specs = target / ".agents" / "specs"
        count = len(list((specs / "features").glob("*/STATE.json"))) if (specs / "features").exists() else 0
        print(f"Feature Specs: {count}")


if __name__ == "__main__":
    main()
