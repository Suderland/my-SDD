"""Validate scoped declarations and bind them to executable security checks."""
from datetime import datetime, timezone, date
from common import HarnessError, canonical, digest, read_json, valid_id, within
from risk import controls


def require(condition, message):
    if not condition:
        raise HarnessError(message)


def review(folder, requirement, workflow, config):
    policy = config["security"]
    risks = controls(extra=[*policy["requirements"].get(requirement, []), *workflow.get("controls", [])],
                     sensitive=workflow.get("kind") == "security_change")
    if workflow.get("scoped_risk"):
        from context_loader import scoped_controls
        ids = read_json(within(folder, "STATE.json"))["requirements"]
        risks = scoped_controls(folder, requirement, ids, risks)
    if not risks:
        return None
    require(workflow.get("approval_declared") is True, "Security approval required. Restart in_progress with approval")
    report = read_json(within(folder, f"security/{valid_id(requirement)}.json"))
    require(set(report) == {"requirement", "controls"} and report["requirement"] == requirement,
            "Expected a report for this requirement")
    rows = report["controls"]
    require(isinstance(rows, dict) and sorted(rows) == risks, "Report must cover exactly the applicable controls")
    tools = set()
    for name, row in rows.items():
        require(isinstance(row, dict), "Invalid control record")
        status = row.get("status")
        require(status in ("PASS", "NOT_APPLICABLE", "RISK_ACCEPTED"), f"Unresolved control: {name}")
        fields = {"status", "tool"}
        if status == "RISK_ACCEPTED":
            fields.update(["reason", "approved_by", "expires"])
            require(name in policy["exceptions"].get(requirement, []), "Exception not authorized by project")
            require(isinstance(row.get("expires"), str) and
                    date.fromisoformat(row["expires"]) > datetime.now(timezone.utc).date(),
                    "Expired or missing risk acceptance")
        if status == "NOT_APPLICABLE":
            fields.update(["reason", "approved_by"])
            require(name not in policy["requirements"].get(requirement, []), "Required control cannot be waived")
        require(set(row) == fields and all(isinstance(v, str) and v.strip() for v in row.values()),
                f"Missing or unexpected fields for {name}")
        tool = valid_id(row["tool"])
        registered = config["tools"].get(tool, {})
        require(registered.get("category") == "security" and registered.get("effect", "check") == "check",
                "Each control needs a registered security check")
        tools.add(tool)
    return {"controls": risks, "report_sha256": digest(canonical(report)), "tools": sorted(tools)}


def verify_binding(folder, rid, info, receipt, config):
    bound = receipt.get("security")
    workflow = info.get("workflow", {})
    if not bound and not workflow.get("controls") and rid not in config["security"]["requirements"]:
        if workflow.get("scoped_risk") and review(folder, rid, workflow, config):
            raise HarnessError("Missing security evidence for current scope")
        if workflow.get("kind") != "security_change" or receipt.get("version") == 1:
            return
    expected = review(folder, rid, workflow, config)
    require(expected and expected == bound and receipt.get("context_id") == workflow.get("context_id"),
            "Security review changed or missing")
    executed = {x["tool"] for x in receipt["checks"] if x["category"] == "security"}
    require("security" in receipt["required_categories"] and set(expected["tools"]) <= executed,
            "Missing executed security checks")
