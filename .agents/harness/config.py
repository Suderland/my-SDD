"""Read immutable defaults and explicit project-owned overrides."""
from __future__ import annotations

from pathlib import Path
from common import HarnessError, read_json, valid_id, within

HERE = Path(__file__).resolve().parent
CATEGORIES = {"unit", "e2e", "mutation", "integration", "contract", "security", "lint", "build", "acceptance", "performance", "resilience", "accessibility", "migration", "regression"}


def object_value(value, name):
    if not isinstance(value, dict):
        raise HarnessError(f"{name} must be an object")
    return value


def strings(value, name, *, nonempty=False):
    if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value) or (nonempty and not value):
        raise HarnessError(f"{name} must be a list of non-empty strings")
    return value


def positive(value, name):
    if type(value) is not int or value <= 0:
        raise HarnessError(f"{name} must be a positive integer")
    return value


def load(root):
    context = read_json(HERE / "CONTEXT.yaml")
    policies = read_json(HERE / "POLICIES.yaml")
    workflows = read_json(HERE / "WORKFLOWS.yaml")
    tools = read_json(HERE / "TOOLS.yaml")
    override_path = within(root, ".agents/specs/HARNESS.json", must_exist=False)
    override = read_json(override_path) if override_path.exists() else {}
    if set(override) - {"security", "context", "tools", "acceptance", "source_paths", "additional_required_categories"}:
        raise HarnessError("Unknown HARNESS.json configuration field")
    custom = object_value(override.get("context", {}), "context")
    if set(custom) - {"budget_tokens", "routing"}:
        raise HarnessError("Unknown context override")
    if "budget_tokens" in custom:
        context["budget_tokens"] = positive(custom["budget_tokens"], "budget_tokens")
    for kind, skills in object_value(custom.get("routing", {}), "routing").items():
        strings(skills, f"routing.{kind}", nonempty=True)
        context["routing"][kind] = skills
    for key in ("tools", "acceptance", "source_paths"):
        if key in override:
            tools[key] = override[key]
    extra = strings(override.get("additional_required_categories", []), "additional_required_categories")
    if set(extra) - CATEGORIES:
        raise HarnessError("Unknown required test category")
    policies["required_categories"] = sorted(set(policies["required_categories"] + extra))
    registry = object_value(tools["tools"], "tools")
    for name, tool in registry.items():
        valid_id(name)
        object_value(tool, f"tools.{name}")
        if set(tool) - {"argv", "category", "timeout_seconds", "effect"}:
            raise HarnessError(f"Unknown tool field: {name}")
        strings(tool.get("argv"), f"{name}.argv", nonempty=True)
        if tool.get("category") not in CATEGORIES:
            raise HarnessError(f"Unknown tool category: {name}")
        if tool.get("effect", "check") not in {"check", "write", "external"}:
            raise HarnessError(f"Unknown tool effect: {name}")
        timeout = positive(tool.get("timeout_seconds", 120), f"{name}.timeout_seconds")
        if timeout > policies["max_timeout_seconds"]:
            raise HarnessError(f"Tool timeout exceeds policy: {name}")
    for rid, names in object_value(tools["acceptance"], "acceptance").items():
        valid_id(rid)
        strings(names, f"acceptance.{rid}", nonempty=True)
        if not set(names) <= set(registry):
            raise HarnessError(f"Unknown acceptance tool for {rid}")
    strings(tools["source_paths"], "source_paths", nonempty=True)
    for value in tools["source_paths"]:
        within(root, value)
    from risk import controls
    security = object_value(override.get("security", {}), "security")
    if set(security) - {"requirements", "exceptions"}:
        raise HarnessError("Unknown security option")
    for key in ("requirements", "exceptions"):
        for rid, group in object_value(security.setdefault(key, {}), key).items():
            valid_id(rid)
            controls(extra=strings(group, key, nonempty=True))
    return {"security": security, "context": context, "policies": policies, "workflows": workflows, **tools}
