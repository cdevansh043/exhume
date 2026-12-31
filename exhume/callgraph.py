from __future__ import annotations

from dataclasses import dataclass, field
import tree_sitter_c as tsc
from tree_sitter import Language, Parser

parser = Parser(Language(tsc.language()))

@dataclass
class FunctionInfo:
    name: str
    file: str = ""
    is_static: bool = False
    calls: set[str] = field(default_factory=set)
    refs: set[str] = field(default_factory=set)
    complexity: int = 1
    start_line: int = 0
    end_line: int = 0

def walk(node):
    stack = [node]
    while stack:
        current = stack.pop()
        yield current
        stack.extend(reversed(current.children))

def _is_forward_declaration(node) -> bool:
    curr = node
    saw_func_declarator = False
    while curr.parent is not None:
        parent = curr.parent
        if parent.child_by_field_name("declarator") == curr:
            if parent.type == "function_declarator":
                saw_func_declarator = True
            elif parent.type == "declaration" and saw_func_declarator:
                return True
            curr = parent
        else:
            break
    return False

DECISION_NODES = {
    "if_statement",
    "for_statement",
    "while_statement",
    "do_statement",
    "conditional_expression",
}

def cyclomatic_complexity(body) -> int:
    if body is None:
        return 1

    complexity = 1
    for node in walk(body):
        if node.type in DECISION_NODES:
            complexity += 1
        elif node.type == "case_statement":
            if node.child_by_field_name("value") is not None:
                complexity += 1
        elif node.type == "binary_expression":
            op = node.child_by_field_name("operator")
            if op is not None and op.text in (b"&&", b"||"):
                complexity += 1

    return complexity

def extract_call_graph(
    source: bytes, file: str = ""
) -> tuple[list[FunctionInfo], set[str]]:
    tree = parser.parse(source)
    functions: list[FunctionInfo] = []
    func_node_map: dict[int, FunctionInfo] = {}
    ignored_node_ids: set[int] = set()

    # Pass 1: Collect every defined function as a FunctionInfo entry
    for node in walk(tree.root_node):
        if node.type == "function_definition":
            is_static = any(
                child.type == "storage_class_specifier" and child.text == b"static"
                for child in node.children
            )
            decl = node.child_by_field_name("declarator")
            while decl is not None and decl.type != "identifier":
                decl = decl.child_by_field_name("declarator")

            if decl is None:
                continue

            ignored_node_ids.add(decl.id)
            func_name = decl.text.decode()
            calls: set[str] = set()

            body = node.child_by_field_name("body")
            complexity = cyclomatic_complexity(body)
            start_line = node.start_point.row + 1
            end_line = node.end_point.row + 1

            if body is not None:
                for subnode in walk(body):
                    if subnode.type == "call_expression":
                        callee = subnode.child_by_field_name("function")
                        if callee is not None and callee.type == "identifier":
                            calls.add(callee.text.decode())
                            ignored_node_ids.add(callee.id)

            info = FunctionInfo(
                name=func_name,
                file=file,
                is_static=is_static,
                calls=calls,
                complexity=complexity,
                start_line=start_line,
                end_line=end_line,
            )
            functions.append(info)
            func_node_map[node.id] = info

    # Pass 2: Find remaining identifiers matching defined functions
    defined_names = {fn.name for fn in functions}
    referenced_globally: set[str] = set()

    for node in walk(tree.root_node):
        if node.type == "identifier" and node.id not in ignored_node_ids:
            if _is_forward_declaration(node):
                continue

            ident_name = node.text.decode()
            if ident_name not in defined_names:
                continue

            enclosing_info: FunctionInfo | None = None
            curr = node.parent
            while curr is not None:
                if curr.type == "function_definition":
                    enclosing_info = func_node_map.get(curr.id)
                    break
                curr = curr.parent

            if enclosing_info is not None:
                enclosing_info.refs.add(ident_name)
            else:
                referenced_globally.add(ident_name)

    return functions, referenced_globally
