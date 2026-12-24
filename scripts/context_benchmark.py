"""Compare the same task with all Core Skills, routing, and phase filtering."""
import json
import math
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / ".agents/harness"))
from config import load
from context_loader import select
from catalog import skills

def main():
    cfg = load(root)
    core = sorted(skills(root))
    # Count exactly the contract, progress index and all Core bodies, no risk extras.
    baseline = ["AGENTS.md", ".agents/specs/INDEX.md", *[f".agents/skills/{k}/SKILL.md" for k in core]]
    total = sum(math.ceil(((root / f).stat().st_size + len(f.encode()) + 32) /
                          cfg["context"]["bytes_per_token_estimate"]) for f in baseline)
    for kind in ("bugfix", "new_feature", "documentation"):
        results = {"all": total}
        for mode, opts in [("routed", {}),
                           ("implementation", dict(phase="implementation"))]:
            manifest, _, _ = select(root, cfg, kind=kind, **opts)
            results[mode] = manifest["estimated_tokens"]
        for key in ("routed", "implementation"):
            results[key + "_saved_pct"] = round(100 * (1 - results[key] / results["all"]), 1)
        print(json.dumps({"kind": kind, **results}))

if __name__ == "__main__":
    main()
