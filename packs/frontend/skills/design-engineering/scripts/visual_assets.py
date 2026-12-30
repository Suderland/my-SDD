"""Validate a normalized Figma handoff or prepare an approved image generation queue."""
import argparse
import json
import re
from pathlib import Path


def tokens(data):
    values = data["tokens"]
    if not isinstance(values, dict) or not values:
        raise ValueError("Expected a nonempty token map")
    css = {}
    for name, value in values.items():
        if not re.fullmatch("[a-z][a-z0-9.-]*", name):
            raise ValueError("Use lowercase CSS token names")
        prop = "--" + name.replace(".", "-")
        color = r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?"
        dimension = r"[0-9]+(?:\.[0-9]+)?(?:px|rem|em|%)?"
        if prop in css or not re.fullmatch(f"{color}|{dimension}", value):
            raise ValueError(f"Conflicting or unsupported token {name}")
        css[prop] = value
    print(":root {")
    for prop, value in sorted(css.items()):
        print(f"  {prop}: {value};")
    print("}")


def queue(data):
    items = data["assets"]
    if not isinstance(items, list):
        raise ValueError("Expected an assets list")
    jobs = {}
    for item in items:
        key = item["id"]
        if not re.fullmatch(r"AST-[0-9]{3,}", key) or key in jobs:
            raise ValueError("Invalid or duplicate asset ID")
        if item.get("approved") is not True:
            raise ValueError(f"Review generation brief first: {key}")
        if any(not isinstance(item.get(k), str) or not item[k].strip() or "<" in item[k]
               for k in ("brief", "alt", "rights", "size")):
            raise ValueError(f"Incomplete brief: {key}")
        if not re.fullmatch(r"[1-9]\d{1,3}x[1-9]\d{1,3}", item["size"]):
            raise ValueError("Use width x height in pixels without spaces")
        jobs[key] = dict(prompt=item["brief"], size=item["size"], alt=item["alt"],
                         rights=item["rights"], filename=key + ".png")
    print(json.dumps(jobs, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["tokens", "queue"])
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.manifest.read_text(encoding="utf8"))
        (tokens if args.action == "tokens" else queue)(data)
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(str(error))
