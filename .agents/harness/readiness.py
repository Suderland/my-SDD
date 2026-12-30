"""Optional product lifecycle. Inspect project files without executing project code."""
import re
from common import HarnessError, operation_lock, read_json, valid_id, within, write_json
from catalog import generate
from rules import catalog, links
from validator import feature_state

BASE = ".agents/specs/"
POLICY = BASE + "READINESS.json"
STAGES = {
    "start-project": "product-discovery", "product-discovery": "product-discovery",
    "business-rules": "business-rules", "design-engineering": "design-engineering",
    "prototype": "design-engineering", "spec": "spec-lifecycle",
    "plan": "spec-lifecycle", "verify": "verification", "resume": "spec-lifecycle",
}


def prefixes(task):
    stage = mode = None
    for token in task.lower().split():
        if not token.startswith("/"):
            break
        name = token[1:]
        if name in STAGES:
            if stage:
                raise HarnessError("Use one stage prefix")
            stage = name
        elif name in ("direct", "clarify", "grill-me"):
            if mode:
                raise HarnessError("Use one interview prefix")
            mode = name
        else:
            break
    return stage, mode


def policy(root):
    path = within(root, POLICY, must_exist=False)
    if not path.exists():
        return {"ui": False, "enforce": False}
    data = read_json(path)
    if set(data) != {"ui", "enforce"} or any(type(v) is not bool for v in data.values()):
        raise HarnessError("READINESS.json requires ui and enforce booleans")
    return data


def start(root, ui=False, enforce=False):
    files = {"PRODUCT.md": "product-discovery/assets/PRODUCT.template.md",
             "METRICS.md": "product-discovery/assets/METRICS.template.md",
             "BUSINESS_RULES.md": "spec-lifecycle/assets/BUSINESS_RULES.template.md"}
    with operation_lock(root):
        settings = policy(root)
        settings["ui"] |= ui
        settings["enforce"] |= enforce
        if settings["ui"]:
            for dest, source in [("UX.md", "UX.template.md"), ("ASSETS.md", "ASSETS.template.md"), ("visual.json", "visual.template.json"), ("journeys/J-001.md", "JOURNEY.template.md"),
                                 ("prototypes/index.html", "prototype.html"), ("prototypes/tokens.css", "tokens.template.css")]:
                files["ux/" + dest] = "design-engineering/assets/" + source
        pending = {}
        for dest, source in files.items():
            src = within(root, ".agents/skills/" + source, must_exist=False)
            if not src.is_file():
                raise HarnessError(f"Missing {source}. UI requires --frontend")
            path = within(root, BASE + dest, must_exist=False)
            if path.exists() and not path.is_file():
                raise HarnessError(f"Expected file: {dest}")
            if not path.exists():
                pending[path] = src.read_bytes()
        for path, content in pending.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(content)
        if not (root / POLICY).exists() or settings != policy(root):
            write_json(root / POLICY, settings)
        generate(root)
        return {"created": [p.relative_to(root).as_posix() for p in pending], "policy": settings}


def read(root, name):
    p = within(root, BASE + name, must_exist=False)
    if not p.is_file():
        return ""
    if p.stat().st_size > 8_000_000:
        raise HarnessError(f"Split large document: {name}")
    return p.read_text(encoding="utf8")


def sections(text):
    parts = re.split(r"^##[ \t]+([^\n]+)\n?", text, flags=re.M)
    result = {}
    for title, body in zip(parts[1::2], parts[2::2]):
        key = title.strip()
        if key in result:
            raise HarnessError(f"Duplicate section {key}")
        result[key] = body
    return parts[0], result


def field(text, name):
    values = re.findall("^" + re.escape(name) + r":[ \t]*(.*)$", text, re.M)
    if len(values) != 1:
        return ""
    value = values[0].strip()
    return "" if re.search(r"<[^>]+>|\b(todo|tbd|pending|draft)\b", value, re.I) else value


def check_fields(text, names, label, errors):
    for key in names.split():
        if not field(text, key):
            errors.append(f"{label}: {key}")
    if "Blockers" in names and field(text, "Blockers") not in ("", "none"):
        errors.append(f"{label}: unresolved blockers")


def products(root, errors, selected=None):
    header, blocks = sections(read(root, "PRODUCT.md"))
    check_fields(header, "Vision Problem Audience Roles Alternatives Model Appetite MVP Exclusions Risks Approval Blockers",
                 "PRODUCT.md", errors)
    if not field(header, "Approval").startswith("approved by ") or not field(header, "Approval")[12:].strip():
        errors.append("PRODUCT.md: Approval requires approved by <reviewer>")
    if not blocks:
        errors.append("PRODUCT.md: missing objective")
    for key, body in blocks.items():
        if selected is not None and key not in selected:
            continue
        if not re.fullmatch(r"OBJ-\d{3,}", key):
            errors.append(f"Invalid objective ID: {key}")
        check_fields(body, "Outcome Evidence Baseline Target Window Source Experiment", key, errors)
    return blocks


def journeys(root, goals, rules, errors, selected=None):
    check_fields(read(root, "ux/UX.md"), "Navigation Components Responsive Accessibility", "ux/UX.md", errors)
    folder = within(root, BASE + "ux/journeys", must_exist=False)
    rows = {}
    for file in sorted(folder.glob("*.md")):
        key = file.stem
        if selected is not None and key not in selected:
            continue
        text = read(root, "ux/journeys/" + file.name)
        if not re.fullmatch(r"J-\d{3,}", key) or not text.startswith("# " + key + "\n"):
            errors.append(f"Invalid journey: {file.name}")
        check_fields(text, "Actor Steps Screens States Recovery Review Prototype", key, errors)
        if not re.fullmatch("approved by .+", field(text, "Review")):
            errors.append(f"{key}: missing review")
        goal = field(text, "Objective")
        if goal not in goals:
            errors.append(f"{key}: unknown objective")
        keys = field(text, "Business-Rules").split()
        if keys and field(text, "No-Rules"):
            errors.append(f"{key}: conflicting rule exemption")
        if not keys and not field(text, "No-Rules"):
            errors.append(f"{key}: missing rules or justification")
        for rule in keys:
            if rules.get(rule, {}).get("status") != "approved":
                errors.append(f"{key}: unapproved rule {rule}")
        prototype = field(text, "Prototype")
        exempt = prototype.startswith("skip ") and len(prototype.split()) > 1
        if not exempt and not (prototype.startswith("ux/prototypes/") and prototype.endswith(".html")
                               and read(root, prototype).strip()):
            errors.append(f"{key}: missing prototype")
        rows[key] = (goal, set(keys))
    if not rows:
        errors.append("No journey defined")
    return rows


def specs(root, feature=None, rid=None):
    if rid and not feature:
        raise HarnessError("Use --feature with --requirement")
    base = within(root, BASE + "features", must_exist=False)
    ids = [feature] if feature else sorted(p.parent.name for p in base.glob("*/STATE.json"))
    for fid in ids:
        folder, _, state = feature_state(root, fid)
        reqs = state["requirements"]
        _, blocks = sections(read(root, f"features/{fid}/SPEC.md"))
        mapping = links(folder, reqs)
        for key in ([rid] if rid else reqs):
            valid_id(key)
            if key not in reqs:
                raise HarnessError(f"Unknown requirement {key}")
            yield fid, key, blocks.get(key, ""), set(mapping.get(key, [])), reqs[key]


def report(root, config, stage="all", feature=None, rid=None, impact=None):
    ui = policy(root)["ui"]
    issues = {name: [] for name in ("product", "rules", "ux", "spec")}
    scope = list(specs(root, feature, rid)) if feature or rid else None
    selected = {field(row[2], "Objective") for row in scope} if scope is not None else None
    selected_ui = {j for row in scope for j in field(row[2], "Journey").split()} if scope is not None else None
    if scope and all(field(row[2], "No-UI") for row in scope) and not selected_ui:
        ui = False
    goals = products(root, issues["product"], selected)
    if stage == "product":
        return verdict({"product": issues["product"]}, ui)
    rules = catalog(root)
    active = {k for k, v in rules.items() if v["status"] == "approved"}
    if scope is not None:
        required = {k for row in scope for k in row[3]}
    else:
        required = active
    if not active and not field(read(root, "PRODUCT.md"), "No-Rules"):
        issues["rules"].append("No approved rules or product No-Rules rationale")
    for key in sorted(active & required):
        body = rules[key]["text"]
        check_fields(body, "Exceptions Examples", key, issues["rules"])
        if re.search(r"<[^>]+>", body):
            issues["rules"].append(f"{key}: placeholder")
    paths = journeys(root, goals, rules, issues["ux"], selected_ui) if ui else {}
    if stage == "ux":
        return verdict({"ux": issues["ux"]}, ui)
    affected = []
    count = 0
    states = {}
    for path in within(root, BASE + "features", must_exist=False).glob("*/STATE.json"):
        folder, _, state = feature_state(root, path.parent.name)
        for req, item in state["requirements"].items():
            states[folder.name + "/" + req] = item["status"]
    related = {j for j, (goal, keys) in paths.items() if impact == goal or impact == j or impact in keys}
    for fid, key, text, keys, info in (scope if scope is not None else specs(root)):
        count += 1
        label = f"{fid}/{key}"
        goal = field(text, "Objective")
        js = field(text, "Journey").split()
        if impact and (impact == goal or impact in keys or related.intersection(js)):
            affected.append(label)
        if (js and field(text, "No-UI")) or (keys and field(text, "No-Rules")):
            issues["spec"].append(f"{label}: conflicting exemption")
        if keys - active:
            issues["rules"].append(f"{label}: invalid rules {sorted(keys - active)}")
        if not keys and not field(text, "No-Rules"):
            issues["spec"].append(f"{label}: missing rules or justification")
        if goal not in goals:
            issues["spec"].append(f"{label}: invalid objective")
        if ui and not js and not field(text, "No-UI"):
            issues["spec"].append(f"{label}: missing journey or justification")
        for j in js:
            if j not in paths or paths[j][0] != goal or not paths[j][1] <= keys:
                issues["spec"].append(f"{label}: inconsistent journey {j}")
        check_fields(text, "Scope Exclusions Acceptance Requires Contracts Tests Risks Blockers", label, issues["spec"])
        dependencies = field(text, "Requires")
        if dependencies and dependencies != "none":
            for dep in dependencies.split():
                if states.get(dep) != "verified" or dep == label:
                    issues["spec"].append(f"{label}: unresolved dependency {dep}")
        if not config["acceptance"].get(key):
            issues["spec"].append(f"{label}: configure acceptance")
        try:
            feature_state(root, fid, key)
        except HarnessError as exc:
            issues["spec"].append(f"{label}: {exc}")
    if not count:
        issues["spec"].append("No feature requirement")
    if impact:
        if impact not in set(goals) | set(paths) | set(rules):
            raise HarnessError("Unknown objective, journey or rule")
        return {"id": impact, "journeys": sorted(related), "requirements": affected}
    if stage != "all":
        issues = {stage: issues[stage]}
    return verdict(issues, ui)


def verdict(issues, ui):
    blocked = [k for k, v in issues.items() if v]
    return {"passed": not blocked, "status": "BLOCKED" if blocked else "READY",
            "next_stage": blocked[0] if blocked else "implementation",
            "checks": {k: {"status": "BLOCKED" if errors else "SKIPPED" if k == "ux" and not ui else "READY",
                           "blockers": errors} for k, errors in issues.items()}}


def enforce(root, config, feature, rid):
    if policy(root)["enforce"]:
        result = report(root, config, feature=feature, rid=rid)
        if not result["passed"]:
            raise HarnessError(f"Readiness blocked: {result['checks']}")


def resume(root, config, feature=None, rid=None):
    result = report(root, config, feature=feature, rid=rid)
    work = [{"feature": fid, "requirement": key, "status": info["status"]}
            for fid, key, _, _, info in specs(root, feature, rid)
            if info["status"] not in ("verified", "cancelled")]
    result.pop("passed")
    result["open"] = work
    if result["status"] == "READY":
        states = {item["status"] for item in work}
        result["next_stage"] = ("verify" if "implemented" in states else
                                "implementation" if states & {"in_progress", "not_started"} else
                                "resolve-blockers" if states else "metrics")
    return result
