"""Minimal opt-in runtime boundary: typed, bounded, approved tool execution.

The caller owns model/API integration, authorization, sandboxing, persistent
checkpoints, tenant isolation, output validation and any real deadlines.
The model may propose Steps; it may not define tools or permissions.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping


class RuntimeRejected(Exception):
    pass


@dataclass(frozen=True)
class Tool:
    name: str
    arguments: Mapping[str, type]
    execute: Callable[..., Any]
    effect: str = "read"  # read | write | external
    result_type: type | None = None


@dataclass(frozen=True)
class Step:
    tool: str
    arguments: Mapping[str, Any]


class RuntimeHarness:
    def __init__(self, tools, *, allowed, approve=None, trace=None, max_steps=8,
                 max_read_attempts=1):
        tools = list(tools)
        if len({t.name for t in tools}) != len(tools):
            raise ValueError("Duplicate tool name")
        if type(max_steps) is not int or max_steps <= 0 or type(max_read_attempts) is not int or max_read_attempts <= 0:
            raise ValueError("Budgets must be positive integers")
        if any(t.effect not in {"read", "write", "external"} for t in tools):
            raise ValueError("Unknown tool effect")
        self.tools = {t.name: t for t in tools}
        self.allowed = frozenset(allowed)
        self.approve = approve
        self.trace = trace or (lambda event: None)
        self.max_steps = max_steps
        self.max_read_attempts = max_read_attempts

    def _validate(self, step):
        if step.tool not in self.allowed or step.tool not in self.tools:
            raise RuntimeRejected("Tool not authorized")
        tool = self.tools[step.tool]
        if set(step.arguments) != set(tool.arguments) or any(type(step.arguments[k]) is not typ for k, typ in tool.arguments.items()):
            raise RuntimeRejected("Tool argument contract mismatch")
        return tool

    def execute(self, plan):
        """Validate the entire bounded plan before invoking any callable."""
        from itertools import islice
        plan = list(islice(iter(plan), self.max_steps + 1))
        if len(plan) > self.max_steps:
            raise RuntimeRejected("Plan exceeds step budget")
        steps = [(self._validate(s), s) for s in plan]
        results = []
        for tool, step in steps:
            # Treat approvals as external, trusted policy callbacks.
            if tool.effect != "read" and (self.approve is None or self.approve(step) is not True):
                self.trace({"tool": tool.name, "status": "denied"})
                raise RuntimeRejected("Side effect not approved")
            attempts = self.max_read_attempts if tool.effect == "read" else 1
            for attempt in range(1, attempts + 1):
                try:
                    value = tool.execute(**step.arguments)
                    if tool.result_type is not None and type(value) is not tool.result_type:
                        raise RuntimeRejected("Tool result contract mismatch")
                except Exception:
                    self.trace({"tool": tool.name, "status": "failed", "attempt": attempt})
                    if attempt == attempts:
                        # Do not expose raw exception/output to an untrusted model.
                        raise RuntimeRejected("Tool failed; replan or fall back safely") from None
                else:
                    self.trace({"tool": tool.name, "status": "passed", "attempt": attempt})
                    results.append(value)
                    break
        return results
