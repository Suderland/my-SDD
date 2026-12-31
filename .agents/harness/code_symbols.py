"""Static metadata only. Target modules are never imported."""
import ast
from dataclasses import dataclass, field
from functools import lru_cache
import re

from common import digest


@dataclass
class Symbol:
    name: str
    kind: str
    start: int
    end: int
    fingerprint: str = ""
    calls: set = field(default_factory=set)


class PythonSymbols(ast.NodeVisitor):
    def __init__(self):
        self.rows = []
        self.scope = []

    def definition(self, node):
        name = ".".join([s.name.split(".")[-1] for s in self.scope] + [node.name])
        kind = "class" if isinstance(node, ast.ClassDef) else "function"
        if kind == "function" and self.scope and self.scope[-1].kind == "class":
            kind = "method"
        row = Symbol(name, kind, min([node.lineno] + [d.lineno for d in node.decorator_list]), node.end_lineno)
        if kind != "class":
            row.fingerprint = digest(ast.dump(ast.Module(body=node.body, type_ignores=[])).encode())
        self.rows.append(row)
        self.scope.append(row)
        self.generic_visit(node)
        self.scope.pop()

    visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = definition

    def visit_Call(self, node):
        if self.scope:
            target = node.func
            if isinstance(target, ast.Name):
                self.scope[-1].calls.add(target.id)
            elif isinstance(target, ast.Attribute):
                self.scope[-1].calls.add(target.attr)
        self.generic_visit(node)


@lru_cache(maxsize=3)
def parser_for(language):
    from tree_sitter import Language, Parser
    if language == "javascript":
        from tree_sitter_javascript import language as grammar
    else:
        import tree_sitter_typescript as ts
        grammar = ts.language_tsx if language == "tsx" else ts.language_typescript
    return Parser(Language(grammar()))


def javascript_symbols(raw, language):
    tree = parser_for(language).parse(raw)
    if tree.root_node.has_error:
        raise SyntaxError("Incomplete JS/TS tree")
    rows = []
    stack = [(tree.root_node, None)]
    while stack:
        node, scope = stack.pop()
        kind = node.type
        label = node.child_by_field_name("name")
        if kind in ("arrow_function", "function_expression") and node.parent.type in (
                "variable_declarator", "public_field_definition", "field_definition"):
            label = node.parent.child_by_field_name("name") or node.parent.child_by_field_name("property")
        if label and kind in ("class_declaration", "abstract_class_declaration", "interface_declaration",
                              "function_declaration", "method_definition", "method_signature",
                              "arrow_function", "function_expression", "generator_function_declaration"):
            name = label.text.decode()
            if name.isidentifier() or re.fullmatch(r"[#$\w]+", name):
                category = "function"
                if "class" in kind or "interface" in kind:
                    category = "interface" if "interface" in kind else "class"
                elif scope and scope.kind in ("interface", "class"):
                    category = "method"
                body = node.child_by_field_name("body")
                start = label.start_point.row if kind in ("arrow_function", "function_expression") else node.start_point.row
                scope = Symbol(f"{scope.name}.{name}" if scope else name, category, start + 1,
                               node.end_point.row + 1, digest(body.text) if body and category in ("method", "function") else "")
                rows.append(scope)
        if kind == "call_expression" and (not scope or scope.kind == "test"):
            callee = node.child_by_field_name("function")
            if callee and callee.text in (b"it", b"test", b"describe"):
                scope = Symbol(f"{callee.text.decode()}_{node.start_point.row+1}", "test",
                               node.start_point.row + 1, node.end_point.row + 1)
                rows.append(scope)
        if scope and kind in ("call_expression", "new_expression"):
            target = node.child_by_field_name("function") or node.child_by_field_name("constructor")
            if target and target.type == "member_expression":
                target = target.child_by_field_name("property")
            if target and target.type in ("identifier", "property_identifier", "private_property_identifier"):
                scope.calls.add(target.text.decode())
        stack.extend((child, scope) for child in reversed(node.named_children))
    return rows


def extract(raw, language):
    text = raw.decode("utf8")
    if language == "python":
        visitor = PythonSymbols()
        visitor.visit(ast.parse(text))
        return visitor.rows
    return javascript_symbols(raw, language)
