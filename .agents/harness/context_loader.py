"""Progressive disclosure with versioned context manifests."""
from __future__ import annotations

import math
import json
import re
from risk import controls, declared, normalized
from catalog import expand, skills as inventory
from pathlib import Path

from common import HarnessError, canonical, digest, read_json, state_dir, valid_id, within, write_json
from telemetry import emit
from efficiency import target
from reuse import snippet


SPECIALTIES = (
    ("backend", r"apis?|endpoints?|backend|workers?|servicos?|services?|microservices?|microsservicos?", "backend-development"),
    ("backend", r"openapi|api contract|contrato (?:da |de )?api", "api-design"),
    ("backend", r"database|banco de dados|sql|postgresql|migracoes|migrations?|migracao", "database-design"),
    ("frontend", r"ui|ux|frontend|telas?|screens?|componentes?|components?|react|css|formularios?", "frontend-development"),
    ("frontend", r"wcag|acessibilidade|accessibility|aria", "accessibility"),
    ("data", r"etl|elt|pipelines?|analytics|ingestao|ingestion|dataset|dados|data warehouse", "data-engineering"),
    ("automation", r"n8n|automacao|automacoes|automation|workflows?|webhooks?|integracoes|integrations?", "workflow-automation"),
    ("llm_native", r"rag|retrieval|embeddings?", "rag-engineering"),
    ("llm_native", r"agentes?|agents?|agentic|agentico", "agent-orchestration"),
)


def profile_route(root, task, phase, stage, kind):
    lock = within(root, ".my-sdd.json", must_exist=False)
    state = read_json(lock) if lock.exists() else {}
    profiles = state.get("profiles", [])
    if (not profiles or phase not in ("planning", "implementation", "full")
            or kind == "documentation" or stage not in (None, "plan")):
        return profiles, []
    text = normalized(task)
    packs = state.get("packs", {})
    return profiles, [skill for key, pattern, skill in SPECIALTIES
                      if packs.get(key) and re.search(r"\b(?:" + pattern + r")\b", text)]


def classify(task):
    text = normalized(task)
    signals = {
        "security_change": ("security", "auth", "permission", "seguranca", "autorizacao", "autenticacao"),
        "bugfix": ("bug", "fix", "erro", "corrigir", "defeito"),
        "refactoring": ("refactor", "refator"),
        "llm_native": ("llm", "rag", "agentic", "agentico"),
        "new_feature": ("feature", "implement", "adicionar", "criar", "nova"),
        "documentation": ("documentation", "docs", "documentacao"),
    }
    # Acronyms such as RAG must not match ordinary words like "filtragem".
    found = [kind for kind, words in signals.items()
             if any((re.search(r"\b" + word + r"s?\b", text) if kind == "llm_native" else word in text)
                    for word in words)]
    return next((k for k in found if k != "security_change"), found[0] if found else "general")


PHASES = {
    "discovery": ([], []),
    "requirements": (["SPEC.md"], ["requirements-discovery", "spec-lifecycle"]),
    "planning": (["SPEC.md", "PLAN.md"], ["architecture", "software-design", "spec-lifecycle"]),
    "implementation": (["SPEC.md", "TASKS.md", "STATE.json"], ["testing", "debugging", "software-design", "code-quality"]),
    "verification": (["SPEC.md", "TASKS.md", "STATE.json"], ["testing", "verification"]),
    "full": (["SPEC.md", "PLAN.md", "TASKS.md", "STATE.json"], []),
}


def excerpt(rel, content, rid, ids):
    if rel.endswith("/STATE.json"):
        state = json.loads(content)
        state["requirements"] = {rid: state["requirements"][rid]}
        return json.dumps(state, ensure_ascii=False)
    # Only prune explicitly delimited sibling requirements. Keep common text.
    if re.search(r"^ *(?:```|~~~)", content, re.M):
        return content
    parts = re.split(r"(?=^#{1,2} )", content, flags=re.M)
    if not any(p.split("\n")[0].strip() == "## " + rid for p in parts):
        return content
    return "".join(p for p in parts if p.split("\n")[0].strip() not in {"## " + k for k in ids if k != rid})



def scoped_controls(folder, requirement, ids, risks):
    spec_path = within(folder, "SPEC.md")
    if spec_path.stat().st_size > 8_000_000:
        raise HarnessError("Split large SPEC.md before classification")
    scope = excerpt("SPEC.md", spec_path.read_text(encoding="utf8"), requirement, ids)
    # Technical identifiers such as REQ-AUTH-001 are not task descriptions.
    scope = re.sub(r"[A-Za-z0-9_-]+", lambda match: " " if match[0] in ids else match[0], scope)
    return controls(scope, risks)


def discovery_mode(task, mode, uncertainty, route):
    """The caller assesses open decisions after inspecting project evidence."""
    levels = {"none": "direct", "focused": "clarify", "broad": "grill-me"}
    if mode != "auto":
        if mode not in levels.values():
            raise HarnessError("Unknown discovery mode")
        return mode
    prefix = re.match(r"^/(direct|clarify|grill-me)(?=\s|$)", task.strip(), re.I)
    if prefix:
        return prefix[1].lower()
    if uncertainty is not None:
        if uncertainty not in levels:
            raise HarnessError("Unknown uncertainty level")
        return levels[uncertainty]
    return "clarify" if "requirements-discovery" in route else "direct"


def select(root, config, *, kind=None, task="", feature=None, specs=(), skills=(), references=(), budget=None,
           phase="full", requirement=None, control=(), known=(), mode="auto", uncertainty=None,
           sources=(), complexity="auto", whole_skills=False):
    settings = config["context"]
    from readiness import STAGES, prefixes, sections, field, read
    pony = re.match(r"^/ponytail(?=\s|$)(?:\s+(lite|full|ultra|off)(?=\s|$))?", task.strip(), re.I)
    level = (pony[1] or "full").lower() if pony else None
    if pony:
        task = task.strip()[pony.end():].lstrip()
    stage, prefix_mode = prefixes(task)
    if mode == "auto" and prefix_mode:
        mode = prefix_mode
    kind = kind or classify(task)
    if kind not in settings["routing"]:
        raise HarnessError(f"Unknown task kind: {kind}")
    limit = settings["budget_tokens"] if budget is None else budget
    if type(limit) is not int or limit <= 0 or limit > settings["budget_tokens"]:
        raise HarnessError("Context budget must be positive and within project maximum")
    docs, phase_skills = PHASES[phase]
    risks = controls(task, [*control, *declared(root, feature, requirement, config)],
                     kind == "security_change" or "security" in [*settings["routing"][kind], *skills])
    paths = ["AGENTS.md"]
    if phase == "discovery" and (root / ".agents/INDEX.md").exists():
        paths.append(".agents/INDEX.md")
    index = within(root, ".agents/specs/INDEX.md", must_exist=False)
    if index.exists():
        paths.append(".agents/specs/INDEX.md")
    if requirement and (root / ".agents/specs/roadmap.json").exists():
        paths.append("REQUIREMENTS.md")
    if feature:
        fid = valid_id(feature)
        prefix = f".agents/specs/features/{fid}"
        if requirement:
            ids = read_json(within(root, f"{prefix}/STATE.json"))["requirements"]
            risks = scoped_controls(within(root, prefix), requirement, ids, risks)
        for name in docs:
            rel = f"{prefix}/{name}"
            if within(root, rel, must_exist=False).exists():
                paths.append(rel)
        if not within(root, f"{prefix}/SPEC.md").is_file():
            raise HarnessError(f"No feature SPEC.md for {fid}")
    from rules import DOCUMENT, fingerprints, select_rules
    linked = {}
    if feature and (requirement or (root / prefix / "STATE.json").exists()):
        linked = select_rules(root, fid, requirement)
        if linked:
            paths.append(DOCUMENT)
    product = ".agents/specs/PRODUCT.md"
    scoped_product = None
    if stage in ("start-project", "product-discovery", "business-rules", "design-engineering", "prototype"):
        if within(root, product, must_exist=False).is_file():
            paths.append(product)
    if stage in ("design-engineering", "prototype"):
        if within(root, ".agents/specs/ux/UX.md", must_exist=False).is_file():
            paths.append(".agents/specs/ux/UX.md")
    if feature and requirement and (root / ".agents/specs/READINESS.json").is_file():
        _, blocks = sections(read(root, f"features/{fid}/SPEC.md"))
        block = blocks.get(requirement, "")
        objective = field(block, "Objective")
        if objective and "PRODUCT.md" not in specs:
            header, goals = sections(read(root, "PRODUCT.md"))
            if objective not in goals:
                raise HarnessError("Missing linked product objective")
            paths.append(product)
            scoped_product = header + "## " + objective + "\n" + goals[objective]
        for j in field(block, "Journey").split():
            paths.append(f".agents/specs/ux/journeys/{valid_id(j)}.md")
    for spec in specs:
        path = Path(spec)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in {".md", ".json", ".yaml"}:
            raise HarnessError("Explicit Specs must be relative document paths inside .agents/specs")
        paths.append(f".agents/specs/{path.as_posix()}")
    profiles, extra = profile_route(root, task, phase, stage, kind)
    route = [*settings["routing"][kind], *extra]
    if phase != "full":
        core = {"requirements-discovery", "spec-lifecycle", "architecture", "testing", "verification",
                "debugging", "software-design", "code-quality"}
        route = [k for k in route if k in phase_skills or (phase != "discovery" and k not in core)]
    if stage:
        route = [*route, STAGES[stage]]
        if stage in ("start-project", "product-discovery", "business-rules", "design-engineering"):
            route.append("requirements-discovery")
    chosen = discovery_mode(task, mode, uncertainty, [*route, *skills])
    if chosen == "direct":
        route = [s for s in route if s != "requirements-discovery"]
    elif "requirements-discovery" not in route:
        route = [*route, "requirements-discovery"]
    requested = [*route, *skills]
    if level in ("full", "ultra"):
        requested.append("ponytail")
        if phase in ("full", "planning", "implementation") and stage in (None, "plan"):
            requested.extend(["architecture", "software-design", "testing"])
    entries = inventory(root)
    expanded = expand(entries, requested)
    for stack in expanded:
        if stack.endswith("-security"):
            risks = controls(stack.removesuffix("-security"), risks)
    if "security" in expanded and not risks:
        risks = controls(sensitive=True)
    if risks:
        if (root / ".agents/specs/SECURITY.md").exists():
            paths.append(".agents/specs/SECURITY.md")
        requested.append("security")
        references = [*references, *(f"security:references/{key}.md" for key in risks)]
    selected = expand(entries, requested)
    for skill in selected:
        paths.append(f".agents/skills/{valid_id(skill)}/SKILL.md")
    if "testing" in selected:
        for name, applies in (("new-behavior", "new_feature"), ("bug-fix", "bugfix")):
            if (whole_skills or phase != "implementation" or kind not in ("bugfix", "new_feature")
                    or kind == applies or "testing" in skills):
                paths.append(f".agents/skills/testing/references/{name}.md")
    for ref in references:
        skill, sep, filename = ref.partition(":")
        path = Path(filename)
        if not sep or skill not in selected or path.is_absolute() or ".." in path.parts or not path.parts or path.parts[0] not in {"references", "assets"} or path.suffix.lower() not in {".md", ".json", ".yaml", ".txt"}:
            raise HarnessError("References must use selected-skill:references/file.md (or assets/...)")
        paths.append(f".agents/skills/{skill}/{path.as_posix()}")
    documents, contents = [], []
    if any(not re.fullmatch("[a-f0-9]{64}", h) for h in known):
        raise HarnessError("Expected confirmed SHA-256 hashes")
    seen = set(known)
    total = baseline = 0

    def include(rel, content):
        nonlocal total, baseline
        raw = content.encode("utf8")
        sha = digest(raw)
        cost = math.ceil((len(raw) + len(rel.encode()) + 32) / settings["bytes_per_token_estimate"])
        baseline += cost
        reused = sha in seen
        documents.append(dict(path=rel, sha256=sha, estimated_tokens=0 if reused else cost,
                              **({"reused": True} if reused else {})))
        if not reused:
            seen.add(sha)
            total += cost
            contents.append({"path": rel, "content": content})

    for rel in dict.fromkeys(paths):
        path = within(root, rel)
        if not path.is_file():
            raise HarnessError(f"Expected context file: {rel}")
        # Refuse huge files before loading; budget is an estimate, not a tokenizer.
        if path.stat().st_size > (8_000_000 if requirement or known else limit * settings["bytes_per_token_estimate"]):
            raise HarnessError(f"Context budget exceeded by {rel}; narrow scope or adjust budget")
        raw = path.read_bytes()
        try:
            content = raw.decode("utf-8")
        except UnicodeError as exc:
            raise HarnessError(f"Context file is not UTF-8: {rel}") from exc
        if rel == product and scoped_product is not None:
            content = scoped_product
        if rel == DOCUMENT and linked and "BUSINESS_RULES.md" not in specs:
            content = "\n".join(row["text"] for row in linked.values())
        if rel == "REQUIREMENTS.md":
            plan = read_json(within(root, ".agents/specs/roadmap.json"))
            refs = [valid_id(row["ref"]) for row in plan["items"] if row["id"] == requirement]
            chunks = re.split(r"^### ([A-Za-z0-9_-]+)[ \t]*$", content, flags=re.M)
            if len(refs) != 1 or chunks[1::2].count(refs[0]) != 1:
                raise HarnessError("Missing or ambiguous requirement link")
            section = chunks[2::2][chunks[1::2].index(refs[0])]
            if requirement not in re.findall(r"[A-Za-z0-9_-]+", section):
                raise HarnessError("Requirement link mismatch")
            content = "### " + refs[0] + section
        if requirement and rel.startswith(prefix + "/") and rel.rsplit("/", 1)[1] in docs:
            content = excerpt(rel, content, requirement, ids)
        include(rel, content)
    if len(sources) > 12:
        raise HarnessError("Select at most 12 source excerpts")
    for spec in dict.fromkeys(sources):
        include(spec, snippet(root, spec))
    if total > limit:
        raise HarnessError(f"Context estimate {total} exceeds budget {limit}; narrow scope or adjust budget")
    manifest = {"discovery_mode": chosen, "phase": phase, "requirement": requirement, "controls": risks, "kind": kind, "feature": feature, "skills": selected, "documents": documents,
                "budget_tokens": limit, "estimated_tokens": total, "token_estimate": "UTF-8 bytes/3 approximate"}
    preferred = target(kind, risks, complexity, limit)
    manifest.update(unreused_tokens=baseline, target_tokens=preferred, over_target=total > preferred)
    if level:
        manifest["ponytail"] = level
    if linked:
        manifest["business_rules"] = fingerprints(linked)
    if stage:
        manifest["stage"] = stage
    if profiles:
        manifest["profiles"] = profiles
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
