"""Progressive disclosure with versioned context manifests."""
from __future__ import annotations

import math
from pathlib import Path

from common import HarnessError, canonical, digest, read_json, state_dir, valid_id, within, write_json
from telemetry import emit


def classify(task):
    text = task.lower()
    signals = {
        "security_change": ("security", "auth", "permission", "segurança", "autorização"),
        "bugfix": ("bug", "fix", "erro", "corrigir", "defeito"),
        "refactoring": ("refactor", "refator"),
        "llm_native": ("llm", "rag", "agentic", "agêntico"),
        "new_feature": ("feature", "implement", "adicionar", "criar", "nova"),
        "documentation": ("documentation", "docs", "documentação"),
    }
    found = [kind for kind, words in signals.items() if any(word in text for word in words)]
    return found[0] if len(found) == 1 else "general"


def select(root, config, *, kind=None, task="", feature=None, specs=(), skills=(), references=(), budget=None):
    settings = config["context"]
    kind = kind or classify(task)
    if kind not in settings["routing"]:
        raise HarnessError(f"Unknown task kind: {kind}")
    limit = settings["budget_tokens"] if budget is None else budget
    if type(limit) is not int or limit <= 0 or limit > settings["budget_tokens"]:
        raise HarnessError("Context budget must be positive and within project maximum")
    paths = ["AGENTS.md"]
    index = within(root, ".agents/specs/INDEX.md", must_exist=False)
    if index.exists():
        paths.append(".agents/specs/INDEX.md")
    if feature:
        fid = valid_id(feature)
        prefix = f".agents/specs/features/{fid}"
        for name in ("SPEC.md", "PLAN.md", "TASKS.md", "STATE.json"):
            rel = f"{prefix}/{name}"
            if within(root, rel, must_exist=False).exists():
                paths.append(rel)
        if f"{prefix}/SPEC.md" not in paths:
            raise HarnessError(f"No feature SPEC.md for {fid}")
    for spec in specs:
        path = Path(spec)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in {".md", ".json", ".yaml"}:
            raise HarnessError("Explicit Specs must be relative document paths inside .agents/specs")
        paths.append(f".agents/specs/{path.as_posix()}")
    selected = list(dict.fromkeys([*settings["routing"][kind], *skills]))
    for skill in selected:
        paths.append(f".agents/skills/{valid_id(skill)}/SKILL.md")
    for ref in references:
        skill, sep, filename = ref.partition(":")
        path = Path(filename)
        if not sep or skill not in selected or path.is_absolute() or ".." in path.parts or not path.parts or path.parts[0] not in {"references", "assets"} or path.suffix.lower() not in {".md", ".json", ".yaml", ".txt"}:
            raise HarnessError("References must use selected-skill:references/file.md (or assets/...)")
        paths.append(f".agents/skills/{skill}/{path.as_posix()}")
    documents, contents = [], []
    total = 0
    for rel in dict.fromkeys(paths):
        path = within(root, rel)
        if not path.is_file():
            raise HarnessError(f"Expected context file: {rel}")
        # Refuse huge files before loading; budget is an estimate, not a tokenizer.
        if path.stat().st_size > limit * settings["bytes_per_token_estimate"]:
            raise HarnessError(f"Context budget exceeded by {rel}; narrow scope or adjust budget")
        raw = path.read_bytes()
        try:
            content = raw.decode("utf-8")
        except UnicodeError as exc:
            raise HarnessError(f"Context file is not UTF-8: {rel}") from exc
        tokens = math.ceil((len(raw) + len(rel.encode()) + 32) / settings["bytes_per_token_estimate"])
        total += tokens
        documents.append({"path": rel, "sha256": digest(raw), "estimated_tokens": tokens})
        contents.append({"path": rel, "content": content})
    if total > limit:
        raise HarnessError(f"Context estimate {total} exceeds budget {limit}; narrow scope or adjust budget")
    manifest = {"kind": kind, "feature": feature, "skills": selected, "documents": documents,
                "budget_tokens": limit, "estimated_tokens": total, "token_estimate": "UTF-8 bytes/3 approximate"}
    manifest["id"] = digest(canonical(manifest))
    cache = within(root, f'.agents/.harness-state/context-cache/{manifest["id"]}.json', must_exist=False)
    hit = cache.exists()
    if hit and read_json(cache) != manifest:
        raise HarnessError("Context cache manifest differs from current content")
    if not hit:
        write_json(cache, manifest)
    emit(root, "context_selected", context_id=manifest["id"], kind=kind, estimated_tokens=total,
         document_count=len(documents), cache_hit=hit)
    return manifest, contents, hit
