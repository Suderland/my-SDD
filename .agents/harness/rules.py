"""Read project-owned business rules. Feature Specs own the links."""
import re
from common import HarnessError, digest, within, read_json
from validator import check_receipt, feature_state

DOCUMENT = ".agents/specs/BUSINESS_RULES.md"
ID = r"BR-[A-Z][A-Z0-9-]*-[0-9]{3,}"


def catalog(root):
    path = within(root, DOCUMENT, must_exist=False)
    if not path.exists():
        return {}
    if path.stat().st_size > 8_000_000:
        raise HarnessError("Split large business rules document")
    parts = re.split(r"^##[ \t]+", path.read_text(encoding="utf8"), flags=re.M)
    result = {}
    for part in parts[1:]:
        title, _, body = part.partition("\n")
        key = title.split(" ", 1)[0]
        lines = body.strip().splitlines()
        if not re.fullmatch(ID, key) or key in result or len(lines) < 4:
            raise HarnessError(f"Invalid or duplicate rule: {key}")
        rev, status, risk = lines[:3]
        if (not re.fullmatch(r"Revision: [1-9][0-9]*", rev)
                or status not in ("Status: approved", "Status: draft")
                or risk not in ("Risk: low", "Risk: medium", "Risk: high", "Risk: critical")
                or not any(line.strip() for line in lines[3:])):
            raise HarnessError(f"Invalid metadata or empty rule: {key}")
        text = "## " + part.rstrip() + "\n"
        result[key] = dict(revision=int(rev.split()[1]), status=status.split()[1],
                           risk=risk.split()[1], sha256=digest(text.encode()), text=text)
    if not result:
        raise HarnessError("No business rules found")
    return result


def links(folder, requirements):
    result = {}
    current = None
    for line in within(folder, "SPEC.md").read_text(encoding="utf8").splitlines():
        if line.startswith(("# ", "## ")):
            current = line.lstrip("# ").strip()
        if line.strip().startswith("Business-Rules:"):
            keys = line.split(":", 1)[1].split()
            if (current not in requirements or current in result or not keys
                    or len(keys) != len(set(keys)) or any(not re.fullmatch(ID, k) for k in keys)):
                raise HarnessError(f"Invalid Business-Rules in {folder.name}/{current}")
            result[current] = keys
    return result


def select_rules(root, feature, rid=None, *, rules=None, mapping=None):
    if mapping is None:
        folder, _, state = feature_state(root, feature)
        mapping = links(folder, state["requirements"])
    keys = mapping.get(rid, []) if rid else [key for group in mapping.values() for key in group]
    if not keys:
        return {}
    if rules is None:
        rules = catalog(root)
    for key in keys:
        if key not in rules or rules[key]["status"] != "approved":
            raise HarnessError(f"Missing or draft business rule: {key}")
    return {k: rules[k] for k in sorted(set(keys))}


def fingerprints(selected):
    return {k: {field: row[field] for field in ("revision", "sha256", "risk")}
            for k, row in selected.items()}


def report(root, action, rule=None):
    rules = catalog(root)
    if action == "impact" and rule not in rules:
        raise HarnessError("Supply a known rule with --rule")
    bound = {k: [] for k in rules}
    stale, unlinked = [], []
    features = within(root, ".agents/specs/features", must_exist=False)
    for path in sorted(features.glob("*/STATE.json")):
        folder, _, state = feature_state(root, path.parent.name)
        reqs = state["requirements"]
        mapping = links(folder, reqs)
        for rid, info in reqs.items():
            label = folder.name + "/" + rid
            selected = select_rules(root, folder.name, rid, rules=rules, mapping=mapping)
            if not selected:
                unlinked.append(label)
            current = fingerprints(selected)
            verified = info.get("status") == "verified"
            fresh = False
            if verified and action in ("coverage", "stale"):
                refs = [s[8:] for s in info.get("evidence", []) if s.startswith("harness:")]
                receipts = [check_receipt(folder, ref, rid) for ref in refs]
                fresh = bool(refs) and all(r.get("business_rules", {}) == current for r in receipts)
                if fresh and selected:
                    try:
                        recorded = evidence(folder, rid, selected)
                        fresh = all(r.get("verification_report_sha256") == recorded for r in receipts)
                    except (HarnessError, ValueError, OSError):
                        fresh = False
                if not fresh and (selected or refs):
                    stale.append(label)
            for key in selected:
                bound[key].append(dict(requirement=label, status=info["status"], current_receipt=fresh))
    if action == "impact":
        return {"rule": rule, "sha256": rules[rule]["sha256"], "affected": [item["requirement"] for item in bound[rule]]}
    if action == "stale":
        return {"passed": not stale, "stale": stale}
    if action == "coverage":
        return {"rules": bound, "unlinked_requirements": unlinked,
                "without_current_receipt": [k for k, rows in bound.items()
                                            if not rows or not all(x["current_receipt"] for x in rows)]}
    return {"passed": True, "rules": len(rules), "links": sum(map(len, bound.values()))}


def evidence(folder, rid, selected):
    """Reports are declarations, not identity proofs. Bind them to rule content."""
    if not selected:
        return None
    data = read_json(within(folder, f"verification/{rid}.json"))
    if not isinstance(data, dict) or set(data) != set(selected):
        raise HarnessError("Supply exactly one verification record per linked rule")
    for key, row in selected.items():
        entry = data[key]
        fields = ["expected", "observed", "interface", "command", "boundary"]
        if row["risk"] in ("high", "critical"):
            fields.extend(["implementer", "reviewer", "independent_check"])
        if row["risk"] == "critical":
            fields.append("human_approval")
        if (not isinstance(entry, dict) or entry.get("verdict") != "PASS"
                or entry.get("sha256") != row["sha256"]
                or any(not isinstance(entry.get(f), str) or not entry[f].strip() for f in fields)):
            raise HarnessError(f"Missing, failed or outdated verification: {key}")
        if "reviewer" in fields and entry["implementer"].strip().casefold() == entry["reviewer"].strip().casefold():
            raise HarnessError("Independent reviewer required")
    from common import canonical
    return digest(canonical(data))
