"""Session receipts and metadata-only estimates for emitted context."""
import json
from collections import Counter
from common import read_json, valid_id, within, write_json
from telemetry import emit

TARGETS = {"text": 1000, "small": 2000, "refactor": 3000, "endpoint": 4000,
           "feature": 6000, "architecture": 10000, "critical": 16000}


def target(kind, risks, complexity, limit):
    if complexity == "auto":
        complexity = {"documentation": "text", "bugfix": "small", "refactoring": "refactor",
                      "security_change": "critical"}.get(kind, "feature")
        if set(risks) & {"payment-security", "authentication", "deployment-security", "data-protection"}:
            complexity = "critical"
        elif "api-security" in risks and complexity == "feature":
            complexity = "endpoint"
    return min(TARGETS[complexity], limit)


def session_path(root, session):
    return within(root, f".agents/.harness-state/sessions/{valid_id(session)}.json", must_exist=False)


def known(root, session):
    if session is None:
        return []
    path = session_path(root, session)
    return read_json(path)["hashes"] if path.exists() else []


def record(root, session, manifest, prior):
    docs = manifest["documents"]
    if session:
        # Never promote manual --known hints or manifest-only previews to emitted receipts.
        hashes = set(prior) | {d["sha256"] for d in docs if not d.get("reused")}
        write_json(session_path(root, session), {"hashes": sorted(hashes)})
    emit(root, "context_emitted", session=session, requirement=manifest["requirement"],
         feature=manifest["feature"], phase=manifest["phase"], context_id=manifest["id"],
         sent=manifest["estimated_tokens"], baseline=manifest["unreused_tokens"])


def totals(sent, baseline):
    return dict(estimated_tokens=sent, unreused_tokens=baseline, saved_tokens=baseline-sent,
                saved_pct=round(100*(baseline-sent)/baseline, 1) if baseline else 0)


def metrics(root, args, cfg):
    if args.action == "reset":
        session_path(root, args.session).unlink(missing_ok=True)
        return {"reset": args.session}
    if args.action == "benchmark":
        from context_loader import select
        seen, phases = set(), {}
        sent = baseline = 0
        for phase in ("planning", "implementation", "verification"):
            m, _, _ = select(root, cfg, phase=phase, task=args.task, kind=args.kind,
                             feature=args.feature, requirement=args.requirement, known=seen)
            seen.update(d["sha256"] for d in m["documents"])
            sent += m["estimated_tokens"]
            baseline += m["unreused_tokens"]
            phases[phase] = totals(m["estimated_tokens"], m["unreused_tokens"])
        return dict(phases=phases, **totals(sent, baseline))
    path = within(root, ".agents/.harness-state/events.jsonl", must_exist=False)
    sent = baseline = calls = 0
    missing = 0
    costs = Counter()
    if path.exists():
        with path.open(encoding="utf8") as stream:
            for line in stream:
                e = json.loads(line)
                if e.get("event") != "context_emitted" or any(
                        getattr(args, k) and e.get(k) != getattr(args, k)
                        for k in ("feature", "requirement", "session")):
                    continue
                calls += 1
                sent += e["sent"]
                baseline += e["baseline"]
                if args.action == "hotspots":
                    cache = within(root, f'.agents/.harness-state/context-cache/{valid_id(e["context_id"])}.json', must_exist=False)
                    if not cache.exists():
                        missing += 1
                        continue
                    for doc in read_json(cache)["documents"]:
                        costs[doc["path"]] += doc["estimated_tokens"]
    result = dict(calls=calls, **totals(sent, baseline))
    if args.action == "hotspots":
        result["missing_manifests"] = missing
        result["documents"] = dict(costs.most_common(20))
    return result
