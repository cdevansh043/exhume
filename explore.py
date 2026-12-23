import tree_sitter_c as tsc 
from tree_sitter import Language, Parser 

parser = Parser(Language(tsc.language()))

with open("sample.c", "rb") as f:
    tree = parser.parse(f.read())

for child in tree.root_node.children:
    print(child.type, child.start_point)

print("\n--- 'fact' Children ---")
fact_node = tree.root_node.children[2]
for child in fact_node.children:
    print(child.type)
