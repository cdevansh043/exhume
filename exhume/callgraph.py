import tree_sitter_c as tsc 
from tree_sitter import Language, Parser 
from dataclasses import dataclass,field

parser = Parser(Language(tsc.language()))

@dataclass
class FunctionInfo:
    name: str
    is_static: bool = False
    calls: set[str] = field(default_factory=set)
    refs: set[str] = field(default_factory=set)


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



def extract_call_graph(source: bytes) -> dict[str, FunctionInfo]:
    tree = parser.parse(source)
    functions: dict[str,FunctionInfo] = {}
    ignored_node_ids: set[int] = set()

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
            if body is not None:
                for subnode in walk(body):
                    if subnode.type == "call_expression":
                        callee = subnode.child_by_field_name("function")
                        if callee is not None and callee.type == "identifier":
                            calls.add(callee.text.decode())
                            ignored_node_ids.add(callee.id)
            
            
            if func_name not in functions:
                functions[func_name] = FunctionInfo(name= func_name,calls=calls,is_static=is_static)
            else:
                functions[func_name].calls.update(calls)
                functions[func_name].is_static = (functions[func_name].is_static or is_static)

    defined_names = set(functions.keys())
    referenced_globally: set[str] = set()

    for node in walk(tree.root_node):
        if node.type == "identifier" and node.id not in ignored_node_ids:
            if _is_forward_declaration(node):
                continue
                
            ident_name = node.text.decode()
            if ident_name not in defined_names:
                continue

            # Walk up parent pointers to see if this identifier is inside a function body
            enclosing_func: str | None = None
            curr = node.parent
            while curr is not None:
                if curr.type == "function_definition":
                    f_decl = curr.child_by_field_name("declarator")
                    while f_decl is not None and f_decl.type != "identifier":
                        f_decl = f_decl.child_by_field_name("declarator")
                    if f_decl is not None:
                        enclosing_func = f_decl.text.decode()
                    break
                curr = curr.parent

            if enclosing_func is not None and enclosing_func in functions:
                functions[enclosing_func].refs.add(ident_name)
            else:
                referenced_globally.add(ident_name)

    return functions, referenced_globally



if __name__ == "__main__":
    with open("sample.c", "rb") as f:
        source = f.read()
        
    print(extract_call_graph(source))
