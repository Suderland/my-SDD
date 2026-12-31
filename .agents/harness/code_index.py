"""Incremental local symbol index. Edges are name candidates resolved at query time."""
from collections import Counter
from contextlib import closing
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import sys
from urllib.parse import urlsplit
from urllib.request import url2pathname

from code_symbols import extract, parser_for
from common import HarnessError, digest, read_json, within
from reuse import eligible, SKIP, MAX_BYTES

DB = ".agents/.harness-state/code-index.sqlite"
LANG = {".py": "python", ".ts": "typescript", ".tsx": "tsx",
        **dict.fromkeys((".js", ".jsx", ".mjs", ".cjs"), "javascript")}
SCHEMA = """
PRAGMA foreign_keys=ON;
PRAGMA trusted_schema=OFF;
CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, hash TEXT, test INTEGER);
CREATE TABLE IF NOT EXISTS symbols(
 id INTEGER PRIMARY KEY, path TEXT REFERENCES files ON DELETE CASCADE,
 name TEXT, leaf TEXT, kind TEXT, start INTEGER, end INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS calls(
 caller INTEGER REFERENCES symbols ON DELETE CASCADE, target TEXT, PRIMARY KEY(caller,target));
CREATE TABLE IF NOT EXISTS bindings(
 target TEXT, symbol INTEGER REFERENCES symbols ON DELETE CASCADE, PRIMARY KEY(target,symbol));
CREATE INDEX IF NOT EXISTS by_symbol ON bindings(symbol);
CREATE TABLE IF NOT EXISTS requirements(
 symbol INTEGER REFERENCES symbols ON DELETE CASCADE, req TEXT, PRIMARY KEY(symbol,req));
CREATE INDEX IF NOT EXISTS by_path ON symbols(path);
CREATE INDEX IF NOT EXISTS by_leaf ON symbols(leaf);
CREATE INDEX IF NOT EXISTS by_body ON symbols(body);
CREATE INDEX IF NOT EXISTS by_target ON calls(target);
"""
TEST = re.compile(r"(^|/)(__tests__|tests?|specs?)/|(^|/)test_|[._](test|spec)\.", re.I)
REQ = re.compile(r"\bREQ-[A-Za-z0-9_-]{1,90}\b")


def sources(root, skipped):
    for folder, dirs, files in os.walk(root, onerror=lambda exc: skipped.update(["directory"])):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP)
        for name in sorted(files):
            path = Path(folder) / name
            rel = path.relative_to(root)
            if not eligible(rel):
                continue
            lang = LANG.get(path.suffix.lower())
            if not lang:
                skipped["unsupported"] += 1
                continue
            try:
                if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                    skipped["excluded"] += 1
                    continue
                with within(root, rel).open("rb") as f:
                    raw = f.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    skipped["excluded"] += 1
                    continue
            except (OSError, HarnessError):
                skipped["unreadable"] += 1
                continue
            yield rel.as_posix(), lang, raw


def bindings(path, row):
    names = {row.name, row.name.split(".")[-1]}
    if path.endswith(".py"):
        parts = PurePosixPath(path).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        for start in range(len(parts)):
            names.add(".".join((*parts[start:], row.name)))
    return names


def absolute_target(path, target):
    if not target.startswith("."):
        return target
    tail = target.lstrip(".")
    level = len(target) - len(tail)
    return ".".join((*PurePosixPath(path).parts[:-level], tail))


def insert_file(db, path, fingerprint, raw, rows):
    db.execute("INSERT INTO files VALUES(?,?,?)", (path, fingerprint, bool(TEST.search(path))))
    # Keep a shared namespace for interoperable JavaScript and TypeScript sources.
    namespace = "py:" if path.endswith(".py") else "js:"
    lines = raw.decode().splitlines()
    for row in rows:
        leaf = row.name.split(".")[-1]
        key = db.execute("INSERT INTO symbols VALUES(NULL,?,?,?,?,?,?,?)",
                         (path, row.name, leaf, row.kind, row.start, row.end, row.fingerprint)).lastrowid
        db.executemany("INSERT INTO bindings VALUES(?,?)", ((namespace + name, key) for name in sorted(bindings(path, row))))
        targets = {namespace + absolute_target(path, name) for name in row.calls}
        db.executemany("INSERT INTO calls VALUES(?,?)", ((key, target) for target in sorted(targets)))
        # Only explicit markers on the declaration or the comment immediately above it.
        marker = lines[row.start-1]
        if row.start > 1 and lines[row.start-2].lstrip().startswith(("#", "//", "/*", "*")):
            marker += " " + lines[row.start-2]
        db.executemany("INSERT INTO requirements VALUES(?,?)", ((key, req) for req in set(REQ.findall(marker))))


def refresh(db, root):
    previous = dict(db.execute("SELECT path,hash FROM files"))
    skipped = Counter()
    parsed = scanned = 0
    truncated = False
    for path, lang, raw in sources(root, skipped):
        if scanned >= 3000:
            truncated = True
            break
        scanned += 1
        if lang != "python":
            try:
                parser_for(lang)
            except (ImportError, AttributeError, TypeError, ValueError):
                skipped["missing_or_incompatible_parser"] += 1
                continue
        fingerprint = digest(b"v3:" + raw)
        if previous.pop(path, None) == fingerprint:
            continue
        db.execute("DELETE FROM files WHERE path=?", (path,))
        try:
            rows = extract(raw, lang)
        except (SyntaxError, UnicodeError, ValueError, RecursionError, OverflowError):
            skipped["parse_error"] += 1
            continue
        insert_file(db, path, fingerprint, raw, rows)
        parsed += 1
    db.executemany("DELETE FROM files WHERE path=?", ((path,) for path in previous))
    return dict(scanned=scanned, parsed=parsed, removed=len(previous), skipped=dict(skipped),
                symbols=db.execute("SELECT COUNT(*) FROM symbols").fetchone()[0], scan_limited=truncated, truncated=truncated)


def location(row):
    return dict(name=row["name"], source=f"{row['path']}:{row['start']}-{min(row['end'],row['start']+199)}")


def spec_links(root, matches):
    ids = {req for item in matches for req in item["requirements"]}
    if not ids:
        return {}
    registry = within(root, ".agents/specs/registry.json", must_exist=False)
    if not registry.is_file():
        return {}
    links = {}
    for name, entry in read_json(registry).get("entries", {}).items():
        if not re.fullmatch(r"features/[A-Za-z0-9_-]+/STATE.json", name):
            continue
        for req in ids.intersection(entry.get("requirements", [])):
            spec = ".agents/specs/" + name.replace("STATE.json", "SPEC.md")
            path = within(root, spec, must_exist=False)
            if path.is_file() and path.stat().st_size <= MAX_BYTES and req in path.read_text(encoding="utf8"):
                links.setdefault(req, []).append(spec)
    return links


def lookup(db, symbol, limit, result):
    def bounded(sql, *args):
        rows = db.execute(sql + " LIMIT ?", (*args, limit+1)).fetchall()
        if len(rows) > limit:
            result["truncated"] = True
        return rows[:limit]

    leaf = symbol.split(".")[-1]
    rows = bounded("""SELECT * FROM symbols WHERE leaf=? AND (name=? OR leaf=?)
                      ORDER BY path,start""", leaf, symbol, symbol)
    result["matches"] = []
    ambiguous = db.execute("SELECT COUNT(*) FROM symbols WHERE leaf=?", (leaf,)).fetchone()[0] > 1
    for row in rows:
        item = location(row)
        item.update(kind=row["kind"], partial=row["end"]-row["start"] >= 200,
                    ambiguous=ambiguous, calls=[], similar=[])
        item["requirements"] = [r[0] for r in bounded(
            "SELECT req FROM requirements WHERE symbol=? ORDER BY req", row["id"])]
        for target, count in bounded("""SELECT target, (SELECT count(*) FROM bindings b WHERE b.target=calls.target)
                                        FROM calls WHERE caller=? ORDER BY target""", row["id"]):
            status = "unresolved" if not count else "candidate" if count == 1 else "ambiguous"
            item["calls"].append(dict(name=target.partition(":")[2], status=status))
        for label, test in (("callers", 0), ("tests", 1)):
            item[label] = [location(r) for r in bounded("""
                SELECT DISTINCT s.* FROM bindings b JOIN calls c ON c.target=b.target
                JOIN symbols s ON s.id=c.caller JOIN files f ON f.path=s.path
                WHERE b.symbol=? AND f.test=? ORDER BY s.path,s.start""", row["id"], test)]
        if row["body"]:
            item["similar"] = [location(r) for r in bounded("""
                SELECT * FROM symbols WHERE body=? AND id<>? ORDER BY path,start""", row["body"], row["id"])]
        result["matches"].append(item)


def references(db, root, limit, result):
    """Accept only local, indexed locations from an already running language client."""
    try:
        raw = sys.stdin.buffer.read(512001)
        if len(raw) > MAX_BYTES:
            raise ValueError
        refs = json.loads(raw)
        if not isinstance(refs, list) or len(result["matches"]) != 1:
            raise ValueError
        result["references"] = []
        for ref in refs[:limit]:
            uri = urlsplit(ref["uri"])
            if uri.scheme != "file" or uri.netloc or uri.query or uri.fragment:
                raise ValueError
            path = Path(url2pathname(uri.path)).relative_to(root).as_posix()
            within(root, path)
            line = ref["range"]["start"]["line"]
            if type(line) is not int or line < 0 or not db.execute("SELECT 1 FROM files WHERE path=?", (path,)).fetchone():
                raise ValueError
            result["references"].append(dict(path=path, line=line+1))
        result["truncated"] |= len(refs) > limit
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError) as exc:
        raise HarnessError("Expected a local LSP Location[] and one matching definition") from exc


def inspect_code(root, symbol, limit, lsp_refs):
    if not 1 <= limit <= 20 or (symbol is not None and not re.fullmatch(r"[\w$#]+(?:\.[\w$#]+)*", symbol)):
        raise HarnessError("Use a qualified symbol and a limit of 1 to 20")
    if lsp_refs and not symbol:
        raise HarnessError("LSP references require a symbol")
    path = within(root, DB, must_exist=False)
    ignore = within(root, ".agents/.harness-state/.gitignore", must_exist=False)
    if not ignore.exists():
        with ignore.open("x") as stream:
            stream.write("code-index.sqlite*\n")
    for suffix in ("", "-journal", "-wal", "-shm"):
        candidate = within(root, DB + suffix, must_exist=False)
        if candidate.exists() and (not candidate.is_file() or candidate.stat().st_nlink != 1):
            raise HarnessError("Unsafe index path")
    if not path.exists():
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    try:
        with closing(sqlite3.connect(path)) as db:
            db.row_factory = sqlite3.Row
            db.executescript(SCHEMA)
            with db:
                result = refresh(db, root)
                if symbol:
                    lookup(db, symbol, limit, result)
                    result["specs"] = spec_links(root, result["matches"])
                if lsp_refs:
                    references(db, root, limit, result)
                return result
    except sqlite3.Error as exc:
        raise HarnessError(f"Index error ({exc}). Check the local cache at {DB}") from exc


def resolve_source(root, symbol):
    result = inspect_code(root, symbol, 2, False)
    rows = result["matches"]
    if len(rows) != 1 or rows[0]["partial"] or result["scan_limited"] or any(
            k != "unsupported" for k in result["skipped"]):
        raise HarnessError("Expected a unique complete definition. Inspect code-index and select --source explicitly")
    return rows[0]["source"]
