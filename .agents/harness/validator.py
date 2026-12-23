"""Feature contracts, snapshots, and durable evidence validation."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from common import HarnessError, canonical, digest, read_json, valid_id, within

EXCLUDED_DIRS = {".git", ".harness-state", ".my-sdd-backups", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "node_modules", ".venv", "venv", "dist", "build", "coverage"}


def excluded(path):
    parts = path.parts
    return (any(part in EXCLUDED_DIRS for part in parts)
            or (parts[:2] == (".agents", "specs") and (path.name in {"INDEX.md", "STATE.json"} or "evidence" in parts))
            or path.name == ".env" or path.name.startswith(".env.") or path.name in {".coverage", ".DS_Store"}
            or path.suffix == ".pyc")


def snapshot(root, config):
    """Hash configured source scope, excluding volatile/generated metadata."""
    files = set()
    limit = config["policies"]["snapshot_max_files"]
    max_bytes = config["policies"]["snapshot_max_bytes"]
    for entry in dict.fromkeys([*config["source_paths"], "AGENTS.md", ".agents/specs", ".agents/harness"]):
        start = within(root, entry)
        if start.is_file():
            files.add(start)
        else:
            for folder, dirs, names in os.walk(start, followlinks=False):
                base = Path(folder)
                dirs[:] = [d for d in dirs if not excluded((base / d).relative_to(root)) and not (base / d).is_symlink()]
                for name in names:
                    file = base / name
                    if not excluded(file.relative_to(root)):
                        if file.is_symlink():
                            raise HarnessError("Snapshot scope contains a symlinked file; narrow source_paths")
                        if file.is_file():
                            files.add(file)
                    if len(files) > limit:
                        raise HarnessError("Snapshot exceeds file limit; narrow source_paths")
    hasher = hashlib.sha256()
    size = 0
    count = 0
    for path in sorted(files):
        rel = path.relative_to(root)
        if excluded(rel) or (rel.as_posix() == "ROADMAP.md" and (root / ".agents/specs/roadmap.json").is_file()):
            continue
        size += path.stat().st_size
        if size > max_bytes:
            raise HarnessError("Snapshot exceeds byte limit; narrow source_paths")
        hasher.update(canonical([rel.as_posix(), digest(path.read_bytes())]))
        count += 1
    if not count:
        raise HarnessError("Snapshot is empty")
    return {"sha256": hasher.hexdigest(), "files": count, "bytes": size}


def feature_state(root, feature, requirement=None, *, strict=True):
    fid = valid_id(feature)
    folder = within(root, f".agents/specs/features/{fid}")
    state_path = within(folder, "STATE.json")
    data = read_json(state_path)
    if data.get("feature") != fid or not isinstance(data.get("requirements"), dict):
        raise HarnessError("Feature state identifier or requirements is invalid")
    if requirement is None:
        return folder, state_path, data
    rid = valid_id(requirement)
    info = data["requirements"].get(rid)
    if not isinstance(info, dict):
        raise HarnessError(f"Unknown requirement: {rid}")
    if strict:
        for name in ("SPEC.md", "PLAN.md", "TASKS.md"):
            path = within(folder, name)
            text = path.read_text(encoding="utf-8")
            if rid not in text:
                raise HarnessError(f"{name} does not reference {rid}")
        tasks = info.get("tasks")
        if not isinstance(tasks, list) or not tasks or any(not isinstance(task, str) or not task.strip() for task in tasks):
            raise HarnessError("Requirement must have linked tasks")
        tasks_text = (folder / "TASKS.md").read_text(encoding="utf-8")
        if any(task not in tasks_text for task in tasks):
            raise HarnessError("Linked task missing from TASKS.md")
    return folder, state_path, data, info


def waivers(state):
    data = state.get("test_waivers", {})
    if not isinstance(data, dict):
        raise HarnessError("test_waivers must be an object")
    result = {}
    for category, waiver in data.items():
        if (not isinstance(waiver, dict) or any(not isinstance(waiver.get(k), str) or not waiver[k].strip()
                                                 for k in ("reason", "approved_by"))):
            raise HarnessError(f"Waiver {category} requires reason and approved_by")
        # Record waiver category only; avoid leaking approval details into telemetry.
        result[category] = digest(canonical(waiver))
    return result


def gate_tools(config, state, requirement):
    waived = waivers(state)
    required = set(config["policies"]["required_categories"])
    if set(waived) - required:
        raise HarnessError("Waiver refers to an unknown/non-required category")
    acceptance = config["acceptance"].get(requirement)
    if not acceptance:
        raise HarnessError(f"Configure explicit acceptance checks for {requirement}")
    registry = config["tools"]
    selected = set(acceptance)
    for category in sorted(required - set(waived)):
        names = [name for name, tool in registry.items() if tool["category"] == category and tool.get("effect", "check") == "check"]
        if not names:
            raise HarnessError(f"No configured check for required category: {category}")
        selected.update(names)
    # All verification commands must be check-only by declared contract.
    if any(registry[n].get("effect", "check") != "check" for n in selected):
        raise HarnessError("Acceptance/gate tools must be declared check-only")
    return sorted(selected), sorted(required), waived, sorted(acceptance)


def transition_allowed(workflows, old, new):
    return new in workflows.get(old, [])


def check_receipt(folder, filename, requirement, config=None):
    path = within(folder, filename)
    if not filename.startswith("evidence/") or path.suffix != ".json":
        raise HarnessError("Invalid harness evidence reference")
    receipt = read_json(path)
    proof = receipt.pop("receipt_sha256", None)
    if proof != digest(canonical(receipt)):
        raise HarnessError("Receipt integrity mismatch")
    if receipt.get("requirement") != requirement or receipt.get("feature") != folder.name or receipt.get("passed") is not True:
        raise HarnessError("Receipt does not prove successful checks for the requirement")
    checks = receipt.get("checks")
    if not isinstance(checks, list) or not checks or any(not isinstance(c, dict) or c.get("status") != "passed" or c.get("returncode") != 0 for c in checks):
        raise HarnessError("Receipt contains missing or failed checks")
    names = {c.get("tool") for c in checks}
    required = set(receipt.get("required_categories", []))
    waived = receipt.get("waivers", {})
    acceptance = set(receipt.get("acceptance_tools", []))
    if not {"unit", "e2e", "mutation"} <= required or not acceptance or not acceptance <= names or not required - set(waived) <= {c.get("category") for c in checks}:
        raise HarnessError("Receipt lacks required categories or acceptance evidence")
    return receipt
