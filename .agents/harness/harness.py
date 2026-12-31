#!/usr/bin/env python3
"""Development harness CLI; independent of any language-model provider."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import HarnessError, operation_lock
import efficiency
from config import load
from context_loader import select, PHASES
from catalog import generate
from orchestrator import advance, audit, run_tool, verify


def context_args(parser):
    parser.add_argument("--kind")
    parser.add_argument("--mode", choices=("auto", "direct", "clarify", "grill-me"), default="auto")
    parser.add_argument("--uncertainty", choices=("none", "focused", "broad"),
                        help="Remaining decisions after inspecting Specs and code")
    parser.add_argument("--control", action="append", default=[])
    parser.add_argument("--task", default="", help="Local classification hint; not persisted")
    parser.add_argument("--skill", action="append", default=[])
    parser.add_argument("--spec", action="append", default=[])
    parser.add_argument("--reference", action="append", default=[])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    context = commands.add_parser("context")
    begin = commands.add_parser("start", help="Seed missing product documents")
    begin.add_argument("--ui", action="store_true")
    begin.add_argument("--enforce", action="store_true")
    ready = commands.add_parser("readiness")
    ready.add_argument("stage", nargs="?", choices=["all", "product", "rules", "ux", "spec"], default="all")
    resume = commands.add_parser("resume")
    for sub in (ready, resume):
        sub.add_argument("--feature")
        sub.add_argument("--requirement")
    commands.add_parser("impact").add_argument("id")
    rules = commands.add_parser("rules")
    rules.add_argument("action", choices=["validate", "impact", "coverage", "stale"])
    rules.add_argument("--rule")
    index = commands.add_parser("index")
    index.add_argument("--check", action="store_true")
    context_args(context)
    context.add_argument("--phase", choices=PHASES, default="full")
    context.add_argument("--requirement")
    context.add_argument("--known", action="append", default=[])
    context.add_argument("--session", help="Unique ID of a confirmed live context")
    context.add_argument("--whole-skills", action="store_true")
    context.add_argument("--symbol", help="Include one complete and unambiguous indexed definition")
    context.add_argument("--source", action="append", default=[], metavar="PATH:START-END")
    context.add_argument("--complexity", choices=["auto", *efficiency.TARGETS], default="auto")
    code = commands.add_parser("code-index", help="Refresh local symbol metadata and optionally inspect a symbol")
    code.add_argument("symbol", nargs="?")
    code.add_argument("--limit", type=int, default=5)
    code.add_argument("--lsp-refs", action="store_true", help="Read textDocument/references result from stdin")
    reuse = commands.add_parser("reuse")
    reuse.add_argument("symbol")
    reuse.add_argument("--same-body", action="store_true", help="Also compare Python method bodies via AST")
    tokens = commands.add_parser("tokens").add_subparsers(dest="action", required=True)
    tokens.add_parser("reset").add_argument("--session", required=True)
    for name in ("benchmark", "report", "hotspots"):
        sub = tokens.add_parser(name)
        sub.add_argument("--feature")
        sub.add_argument("--requirement")
        if name == "benchmark":
            sub.add_argument("--task", default="Implementar funcionalidade")
            sub.add_argument("--kind")
        else:
            sub.add_argument("--session")
    context.add_argument("--feature")
    context.add_argument("--budget", type=int)
    context.add_argument("--emit", action="store_true", help="Include selected document content in stdout")
    transition = commands.add_parser("transition")
    transition.add_argument("feature")
    transition.add_argument("requirement")
    transition.add_argument("status", choices=["in_progress", "implemented", "blocked", "deferred", "cancelled"])
    transition.add_argument("--reason")
    transition.add_argument("--approved", action="store_true", help="Declare external human approval; not identity verification")
    context_args(transition)
    gate = commands.add_parser("verify")
    gate.add_argument("--recheck", action="store_true")
    gate.add_argument("feature")
    gate.add_argument("requirement")
    tool = commands.add_parser("tool")
    tool.add_argument("name")
    tool.add_argument("--approved", action="store_true")
    for sub in (gate, tool):
        sub.add_argument("--trust-project-tools", action="store_true")
    report = commands.add_parser("audit")
    report.add_argument("--strict", action="store_true")
    report.add_argument("--fresh", action="store_true")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        config = load(root)
        import readiness
        if args.command == "start":
            result = readiness.start(root, args.ui, args.enforce)
        elif args.command == "readiness":
            result = readiness.report(root, config, args.stage, args.feature, args.requirement)
        elif args.command == "impact":
            result = readiness.report(root, config, impact=args.id)
        elif args.command == "resume":
            result = readiness.resume(root, config, args.feature, args.requirement)
        elif args.command == "rules":
            from rules import report
            result = report(root, args.action, args.rule)
        elif args.command == "index":
            result = generate(root, args.check)
        elif args.command == "code-index":
            from code_index import inspect_code
            with operation_lock(root):
                result = inspect_code(root, args.symbol, args.limit, args.lsp_refs)
        elif args.command == "reuse":
            from reuse import search
            result = search(root, args.symbol, args.same_body)
        elif args.command == "tokens":
            with operation_lock(root):
                result = efficiency.metrics(root, args, config)
        elif args.command == "context":
            with operation_lock(root):
                if args.symbol is not None:
                    from code_index import resolve_source
                    args.source.append(resolve_source(root, args.symbol))
                prior = efficiency.known(root, args.session)
                manifest, documents, hit = select(
                    root, config, kind=args.kind, task=args.task, feature=args.feature, specs=args.spec,
                    skills=args.skill, references=args.reference, budget=args.budget, mode=args.mode,
                    uncertainty=args.uncertainty, control=args.control, phase=args.phase,
                    requirement=args.requirement, known=[*prior, *args.known], sources=args.source,
                    complexity=args.complexity, whole_skills=args.whole_skills)
                result = {"manifest": manifest, "cache_hit": hit}
                if args.emit:
                    result["documents"] = documents
                    print(json.dumps(result, ensure_ascii=False), flush=True)
                    efficiency.record(root, args.session, manifest, prior)
                    return 0
        elif args.command == "transition":
            result = advance(root, config, args.feature, args.requirement, args.status, kind=args.kind,
                             task=args.task, approved=args.approved, reason=args.reason, skills=args.skill,
                             specs=args.spec, references=args.reference, mode=args.mode, uncertainty=args.uncertainty, control=args.control)
        elif args.command == "verify":
            result = verify(root, config, args.feature, args.requirement, trusted=args.trust_project_tools, recheck=args.recheck)
        elif args.command == "tool":
            result = run_tool(root, config, args.name, trusted=args.trust_project_tools, approved=args.approved)
        else:
            result = audit(root, config, strict=args.strict, fresh=args.fresh)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 1 if result.get("passed") is False or result.get("status") in {"failed", "timeout", "unavailable"} else 0
    except (HarnessError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Harness error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
