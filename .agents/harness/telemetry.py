"""Metadata-only JSONL telemetry (no request text, prompts or process output)."""
from common import now, state_dir, within


def emit(root, event, **fields):
    import json
    folder = state_dir(root)
    folder.mkdir(parents=True, exist_ok=True)
    # Callers pass controlled identifiers/counts/status only, never stdout or argv.
    with within(root, ".agents/.harness-state/events.jsonl", must_exist=False).open("a", encoding="utf-8") as stream:
        stream.write(json.dumps({"timestamp": now(), "event": event, **fields}, ensure_ascii=False) + "\n")
