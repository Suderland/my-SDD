"""Bounded, local symbol discovery. No imports or execution of target code."""
import ast
import os
import re
from pathlib import Path
from common import HarnessError, digest, within
from validator import EXCLUDED_DIRS

EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".java", ".cs", ".go",
              ".rs", ".rb", ".php", ".kt", ".scala", ".sql", ".swift", ".cpp", ".c", ".h"}
SKIP = EXCLUDED_DIRS | {"vendor", "target"}
MAX_BYTES = 512_000


def eligible(path):
    return path.suffix.lower() in EXTENSIONS and not any(
        part.startswith(".") or part in SKIP for part in path.parts)


def snippet(root, spec):
    name, _, bounds = spec.rpartition(":")
    match = re.fullmatch(r"([1-9][0-9]*)-([1-9][0-9]*)", bounds)
    if not match or not eligible(Path(name)):
        raise HarnessError("Expected a project source file and range, e.g. src/orders.py:10-25")
    start, end = map(int, match.groups())
    path = within(root, name)
    if not path.is_file() or path.stat().st_size > MAX_BYTES or not 1 <= end - start + 1 <= 200:
        raise HarnessError("Expected 1–200 lines in a source file up to 512000 bytes")
    lines = path.read_text(encoding="utf8").splitlines(keepends=True)
    if end > len(lines):
        raise HarnessError("Source range exceeds file length")
    return "".join(lines[start-1:end])


def python_methods(text):
    try:
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield node
    except (SyntaxError, ValueError, RecursionError):
        return


def search(root, symbol, same_body=False):
    if not re.fullmatch(r"_*[A-Za-z][A-Za-z0-9_]{0,95}", symbol):
        raise HarnessError("Expected an identifier")
    key = symbol.lower().replace("_", "")
    hits, skipped, scanned = [], 0, 0
    targets, candidates = set(), []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
        for name in sorted(files):
            path = Path(folder) / name
            rel = path.relative_to(root)
            if not eligible(rel):
                continue
            if scanned >= 3000 or len(hits) >= 50:
                return dict(matches=hits, truncated=True, skipped=skipped, scanned=scanned)
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                    skipped += 1
                    continue
                scanned += 1
                text = within(root, rel).read_text(encoding="utf8")
            except (UnicodeError, OSError, HarnessError):
                skipped += 1
                continue
            has_name = key in text.lower().replace("_", "")
            definitions = {}
            if path.suffix == ".py" and (has_name or same_body):
                for node in python_methods(text):
                    matches = node.name.lower().replace("_", "") == key
                    if matches:
                        definitions[node.lineno] = node.end_lineno
                    if same_body:
                        try:
                            fingerprint = digest(ast.dump(ast.Module(body=node.body, type_ignores=[])).encode())
                        except RecursionError:
                            skipped += 1
                            continue
                        if matches:
                            targets.add(fingerprint)
                        else:
                            candidates.append((fingerprint, rel.as_posix(), node.lineno, node.end_lineno))
            if not has_name:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                if not any(token.lower().replace("_", "") == key for token in re.findall(r"\w+", line)):
                    continue
                if len(hits) == 50:
                    return dict(matches=hits, truncated=True, skipped=skipped, scanned=scanned)
                hits.append(dict(path=rel.as_posix(), line=number, end=definitions.get(number, number),
                                 kind="definition" if number in definitions else "candidate"))
    for fingerprint, path, line, end in candidates:
        if fingerprint in targets:
            if len(hits) >= 50:
                return dict(matches=hits, truncated=True, skipped=skipped, scanned=scanned)
            hits.append(dict(path=path, line=line, end=end, kind="same-body"))
    return dict(matches=hits, truncated=False, skipped=skipped, scanned=scanned)
