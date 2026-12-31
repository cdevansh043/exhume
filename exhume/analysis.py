from __future__ import annotations

import networkx as nx
from exhume.callgraph import FunctionInfo

def _node_key(fn: FunctionInfo) -> str:
    if fn.is_static and fn.file:
        return f"{fn.file}:{fn.name}"
    return fn.name

def build_graph(
    functions: list[FunctionInfo],
    referenced_globally: set[str] | dict[str, set[str]] | None = None,
) -> nx.DiGraph:
    g = nx.DiGraph()

    # Track static keys per (file, name) so calls resolve to local static functions first
    static_lookup: dict[tuple[str, str], str] = {}
    resolved_global_refs: set[str] = set()

    for fn in functions:
        key = _node_key(fn)
        if fn.is_static:
            static_lookup[(fn.file, fn.name)] = key

        if key in g:
            # Merge duplicate #ifdef definitions of the same function
            g.nodes[key]["is_static"] = g.nodes[key]["is_static"] or fn.is_static
        else:
            g.add_node(
                key,
                name=fn.name,
                file=fn.file,
                defined=True,
                is_static=fn.is_static,
            )

    if isinstance(referenced_globally, dict):
        for file_path, names in referenced_globally.items():
            for name in names:
                resolved_global_refs.add(static_lookup.get((file_path, name), name))
    elif referenced_globally:
        for name in referenced_globally:
            # If only a single-file set was passed, match any static or global name
            matched = [k for (f, n), k in static_lookup.items() if n == name]
            resolved_global_refs.update(matched if matched else [name])

    g.graph["referenced_globally"] = resolved_global_refs

    for fn in functions:
        caller_key = _node_key(fn)

        for callee in fn.calls:
            callee_key = static_lookup.get((fn.file, callee), callee)
            if callee_key not in g:
                g.add_node(callee_key, name=callee, file="", defined=False, is_static=False)
            g.add_edge(caller_key, callee_key, kind="call")

        for ref in fn.refs:
            ref_key = static_lookup.get((fn.file, ref), ref)
            if ref_key not in g:
                g.add_node(ref_key, name=ref, file="", defined=False, is_static=False)
            if not g.has_edge(caller_key, ref_key):
                g.add_edge(caller_key, ref_key, kind="ref")

    return g

def find_cycles(g: nx.DiGraph) -> tuple[list[str], list[set[str]]]:
    self_loops = sorted(u for u, _ in nx.selfloop_edges(g))
    mutual = [
        scc for scc in nx.strongly_connected_components(g) if len(scc) > 1
    ]
    return self_loops, mutual

def fan_in_fan_out(g: nx.DiGraph) -> dict[str, tuple[int, int]]:
    defined_nodes = [
        node for node, data in g.nodes(data=True) if data.get("defined")
    ]
    internal_g = g.subgraph(defined_nodes)

    return {
        node: (internal_g.in_degree(node), internal_g.out_degree(node))
        for node in defined_nodes
    }

def unreferenced(g: nx.DiGraph) -> tuple[list[str], list[str]]:
    degrees = fan_in_fan_out(g)
    globally_referenced = g.graph.get("referenced_globally", set())
    dead: list[str] = []
    public_api: list[str] = []

    for func, (fan_in, _) in degrees.items():
        if fan_in == 0 and func not in globally_referenced:
            if g.nodes[func].get("is_static"):
                dead.append(func)
            else:
                public_api.append(func)

    return sorted(dead), sorted(public_api)
