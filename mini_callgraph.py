import ast, sys

with open(sys.argv[1]) as f:
    tree = ast.parse(f.read())

for func in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
    calls = [c.func.id for c in ast.walk(func) 
                if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)]
    print(func.name, "->", calls)



