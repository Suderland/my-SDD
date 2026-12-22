"""Shared, dependency-free harness primitives."""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path


class HarnessError(Exception):
    """A user-actionable fail-closed harness error."""


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(data: bytes):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def read_json(path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HarnessError(f"Cannot read JSON-compatible configuration: {path.name}") from exc
    if not isinstance(value, dict):
        raise HarnessError(f"Expected an object: {path.name}")
    return value


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def within(root: Path, relative: str, *, must_exist=True):
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise HarnessError("Paths must be relative and may not traverse parents")
    candidate = root / path
    try:
        resolved = candidate.resolve(strict=must_exist)
    except (OSError, RuntimeError) as exc:
        raise HarnessError(f"Missing/unusable project path: {relative}") from exc
    if not resolved.is_relative_to(root):
        raise HarnessError("Path escapes project root")
    if candidate.absolute() != resolved:
        raise HarnessError("Symlinked project paths are not permitted")
    return resolved


def valid_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}", value):
        raise HarnessError("Invalid identifier")
    return value


def state_dir(root):
    return within(root, ".agents/.harness-state", must_exist=False)


@contextmanager
def operation_lock(root):
    folder = state_dir(root)
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / "operation.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise HarnessError("An operation is running (or a stale operation.lock exists)") from exc
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(str(os.getpid()))
        yield
    finally:
        lock.unlink(missing_ok=True)
