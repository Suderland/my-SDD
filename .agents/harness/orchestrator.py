"""Controlled lifecycle and project-approved command execution."""
from __future__ import annotations

import subprocess
import sys
import time
import uuid

from common import HarnessError, canonical, digest, now, operation_lock, read_json, valid_id, write_json
from context_loader import select
from telemetry import emit
from review import review, verify_binding
from catalog import generate
from validator import check_receipt, feature_state, gate_tools, snapshot, transition_allowed


def run_tool(root, config, name, *, trusted=False, approved=False):
    valid_id(name)
    if not trusted:
        raise HarnessError("Tool execution requires --trust-project-tools after reviewing HARNESS.json")
    tool = config["tools"].get(name)
    if not tool:
        raise HarnessError("Tool is not registered")
    if tool.get("effect", "check") != "check" and not approved:
        raise HarnessError("Write/external tool requires explicit --approved")
    start = time.monotonic()
    rc, status = None, "failed"
    try:
        result = subprocess.run(tool["argv"], cwd=root, shell=False, check=False,
                                timeout=tool.get("timeout_seconds", 120),
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        rc = result.returncode
        status = "passed" if rc == 0 else "failed"
    except subprocess.TimeoutExpired:
        status = "timeout"
    except OSError:
        status = "unavailable"
    record = {"tool": name, "category": tool["category"], "status": status,
              "returncode": rc, "elapsed_ms": round((time.monotonic() - start) * 1000)}
    emit(root, "tool_finished", **record)
    return record


def regenerate_index(root):
    from planning import CONFIG, sync
    if (root / CONFIG).exists():
        sync(root)
    # Existing deterministic generator remains the single source of index semantics.
    script = root / ".agents/skills/spec-lifecycle/scripts/spec_status.py"
    try:
        result = subprocess.run([sys.executable, str(script), str(root)], cwd=root,
                                timeout=30, check=False, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        if result.returncode:
            raise HarnessError("Cannot refresh feature index")
        generate(root)
        return True
    except (OSError, subprocess.TimeoutExpired):
        raise HarnessError("Could not run index generator")


def advance(root, config, feature, requirement, new, *, kind=None, task="", approved=False, reason=None, skills=(), specs=(), references=(), control=(), mode="auto", uncertainty=None):
    if new == "verified":
        raise HarnessError("Use verify; direct verified transitions are forbidden")
    with operation_lock(root):
        from planning import CONFIG, load_plan
        if (root / CONFIG).exists():
            load_plan(root)
        folder, state_path, state, info = feature_state(root, feature, requirement)
        old = info.get("status")
        if not transition_allowed(config["workflows"], old, new):
            raise HarnessError(f"Disallowed transition: {old} -> {new}")
        if new in {"blocked", "deferred", "cancelled"} and (not isinstance(reason, str) or not reason.strip()):
            raise HarnessError("Side-state transitions need --reason")
        if new in ("in_progress", "implemented"):
            from readiness import enforce
            enforce(root, config, feature, requirement)
        if new == "in_progress":
            manifest, _, _ = select(root, config, kind=kind, task=task, feature=feature,
                                    skills=skills, specs=specs, references=references,
                                    control=control, requirement=requirement, mode=mode, uncertainty=uncertainty)
            if (manifest["controls"] or manifest["kind"] in config["policies"]["approval_kinds"]) and not approved:
                raise HarnessError("Risky workflow requires explicit --approved")
            info["workflow"] = {"discovery_mode": manifest["discovery_mode"], "scoped_risk": True, "controls": manifest["controls"], "kind": manifest["kind"], "context_id": manifest["id"], "approval_declared": approved}
            info["evidence"] = []
        elif new == "implemented" and not info.get("workflow"):
            raise HarnessError("Start the requirement through the harness before implementation")
        info["status"] = new
        info["blocked_by"] = reason if new in {"blocked", "deferred", "cancelled"} else None
        state["updated_at"] = now()
        write_json(state_path, state)
        emit(root, "transition", feature=feature, requirement=requirement, previous=old, status=new)
        return {"feature": feature, "requirement": requirement, "status": new, "index_updated": regenerate_index(root)}


def verify(root, config, feature, requirement, *, trusted=False, recheck=False):
    if not trusted:
        raise HarnessError("Verification requires --trust-project-tools")
    with operation_lock(root):
        from planning import CONFIG, load_plan
        if (root / CONFIG).exists():
            load_plan(root)
        folder, state_path, state, info = feature_state(root, feature, requirement)
        from readiness import enforce
        enforce(root, config, feature, requirement)
        from rules import evidence as rule_evidence, fingerprints, select_rules
        selected_rules = select_rules(root, feature, requirement)
        if recheck:
            if info.get("status") != "verified" or not info.get("evidence"):
                raise HarnessError("Recheck requires previously verified evidence")
            for ref in info["evidence"]:
                previous = check_receipt(folder, ref.removeprefix("harness:"), requirement)
                verify_binding(folder, requirement, info, previous, config)
                if previous.get("business_rules", {}) != fingerprints(selected_rules):
                    raise HarnessError("Changed rules require reopening the requirement")
        elif info.get("status") != "implemented" or not info.get("workflow"):
            raise HarnessError("Requirement must be implemented via the harness before verification")
        if not transition_allowed(config["workflows"], "implemented", "verified"):
            raise HarnessError("Workflow forbids verification")
        workflow = info["workflow"]
        if workflow.get("kind") in config["policies"]["approval_kinds"] and workflow.get("approval_declared") is not True:
            raise HarnessError("Required approval declaration missing")
        selected, required, waived, acceptance = gate_tools(config, state, requirement)
        security = review(folder, requirement, workflow, config)
        if security:
            if "security" in waived:
                raise HarnessError("Cannot waive the security gate")
            required = sorted(set(required) | {"security"})
            selected = sorted(set(selected) | set(security["tools"]))
        generate(root)  # Include new review files in the index before taking the snapshot.
        state_hash = digest(state_path.read_bytes())
        before = snapshot(root, config)
        report_hash = rule_evidence(folder, requirement, selected_rules)
        checks = [run_tool(root, config, name, trusted=True) for name in selected]
        after = snapshot(root, config)
        passed = all(c["status"] == "passed" for c in checks) and before == after and state_hash == digest(state_path.read_bytes())
        receipt = {"version": 2, "security": security, "id": uuid.uuid4().hex, "feature": feature, "requirement": requirement,
                   "timestamp": now(), "passed": passed, "snapshot_before": before, "snapshot_after": after,
                   "state_unchanged": state_hash == digest(state_path.read_bytes()),
                   "context_id": workflow.get("context_id"), "policy_sha256": digest(canonical(config)),
                   "required_categories": required, "waivers": waived, "acceptance_tools": acceptance, "checks": checks}
        if selected_rules:
            receipt["business_rules"] = fingerprints(selected_rules)
            receipt["verification_report_sha256"] = report_hash
        receipt["receipt_sha256"] = digest(canonical(receipt))
        from common import within
        rel = f'evidence/{receipt["id"]}.json'
        path = within(folder, rel, must_exist=False)
        write_json(path, receipt)
        emit(root, "verification_finished", feature=feature, requirement=requirement, receipt_id=receipt["id"], passed=passed)
        if passed:
            info["status"] = "verified"
            info["evidence"] = [f"harness:{rel}"]
            state["updated_at"] = now()
            write_json(state_path, state)
        return {"passed": passed, "receipt": rel, "checks": checks, "snapshot_unchanged": before == after,
                "index_updated": regenerate_index(root) if passed else None}


def audit(root, config, *, strict=False, fresh=False):
    from common import within
    features = within(root, ".agents/specs/features", must_exist=False)
    errors, warnings, verified = [], [], 0
    current = snapshot(root, config) if fresh else None
    if features.exists():
        for folder in sorted(features.iterdir()):
            if not folder.is_dir() or not (folder / "STATE.json").exists():
                continue
            try:
                _, _, state = feature_state(root, folder.name, strict=False)
                for rid, info in state["requirements"].items():
                    if not isinstance(info, dict) or info.get("status") not in config["workflows"]:
                        errors.append(f"{folder.name}/{rid}: invalid status")
                        continue
                    if info["status"] != "verified":
                        continue
                    verified += 1
                    evidence = info.get("evidence")
                    if not isinstance(evidence, list) or not evidence:
                        errors.append(f"{folder.name}/{rid}: missing evidence")
                        continue
                    refs = [x.removeprefix("harness:") for x in evidence if isinstance(x, str) and x.startswith("harness:")]
                    if not refs:
                        (errors if strict or info.get("workflow") else warnings).append(f"{folder.name}/{rid}: legacy evidence, not harness verified")
                        continue
                    for ref in refs:
                        receipt = check_receipt(folder, ref, rid)
                        verify_binding(folder, rid, info, receipt, config)
                        if receipt.get("snapshot_before") != receipt.get("snapshot_after") or receipt.get("state_unchanged") is not True:
                            raise HarnessError("Receipt shows source/state drift")
                        if current:
                            from rules import evidence as rule_evidence, fingerprints, select_rules
                            linked = select_rules(root, folder.name, rid)
                            if (receipt.get("business_rules", {}) != fingerprints(linked)
                                    or receipt.get("verification_report_sha256") != rule_evidence(folder, rid, linked)):
                                errors.append(f"{folder.name}/{rid}: outdated rule verification")
                        if current and receipt.get("snapshot_after") != current:
                            errors.append(f"{folder.name}/{rid}: historical snapshot differs from current source")
            except (HarnessError, OSError, ValueError, TypeError, KeyError) as exc:
                errors.append(f"{folder.name}: {exc}")
    emit(root, "audit_finished", verified=verified, error_count=len(errors), warning_count=len(warnings))
    return {"passed": not errors, "verified": verified, "errors": errors, "warnings": warnings}
