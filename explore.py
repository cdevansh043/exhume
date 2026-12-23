import tree_sitter_c as tsc 
from tree_sitter import Language, Parser 

parser = Parser(Language(tsc.language()))


def walk(node):
    yield node
    for child in node.children:
        yield from walk(child)


def extract_call_graph(source: bytes) -> dict[str, set[str]]:
    tree = parser.parse(source)
    graph: dict[str,set[str]] = {}

    for node in walk(tree.root_node):
        if node.type == "function_definition":
            decl = node.child_by_field_name("declarator")
            while decl is not None and decl.type != "identifier":
                decl = decl.child_by_field_name("declarator")

            if decl is None:
                continue

            func_name = decl.text.decode()
            calls: set[str] = set()

            body = node.child_by_field_name("body")
            if body is not None:
                for subnode in walk(body):
                    if subnode.type == "call_expression":
                        callee = subnode.child_by_field_name("function")
                        if callee is not None and callee.type == "identifier":
                            calls.add(callee.text.decode())
            
            graph[func_name] = calls
    return graph


if __name__ == "__main__":
    with open("sample.c", "rb") as f:
        source = f.read()
        
    print(extract_call_graph(source))


