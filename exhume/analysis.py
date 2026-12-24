import networkx as nx
from exhume.callgraph import FunctionInfo

def build_graph(
    call_dict: dict[str, FunctionInfo],
    referenced_globally: set[str] | None = None,
) -> nx.DiGraph:
    g = nx.DiGraph(referenced_globally=referenced_globally or set())

    for caller, info in call_dict.items():
        g.add_node(caller, defined=True, is_static=info.is_static)

    for caller, info in call_dict.items():
        for callee in info.calls:
            if callee not in g:
                g.add_node(callee, defined=False, is_static=False)
            g.add_edge(caller, callee, kind="call")

        for ref in info.refs:
            if ref not in g:
                g.add_node(ref, defined=False, is_static=False)
            # Only add kind="ref" if not already called directly by the same caller
            if not g.has_edge(caller, ref):
                g.add_edge(caller, ref, kind="ref")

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
