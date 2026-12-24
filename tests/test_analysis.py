from exhume.callgraph import FunctionInfo, extract_call_graph
from exhume.analysis import build_graph, fan_in_fan_out, find_cycles, unreferenced

def test_analysis_on_handmade_graph():
    call_dict = {
        "a": FunctionInfo(name="a", is_static=True, calls={"b", "leaf"}, refs=set()),
        "b": FunctionInfo(name="b", is_static=True, calls={"a"}, refs=set()),
        "leaf": FunctionInfo(name="leaf", is_static=True, calls={"printf"}, refs=set()),
        "dead_helper": FunctionInfo(name="dead_helper", is_static=True, calls=set(), refs=set()),
        "public_entry": FunctionInfo(name="public_entry", is_static=False, calls={"a"}, refs=set()),
    }

    g = build_graph(call_dict)

    assert g.nodes["a"]["defined"] is True
    assert g.nodes["printf"]["defined"] is False

    self_loops, mutual = find_cycles(g)
    assert self_loops == []
    assert mutual == [{"a", "b"}]

    degrees = fan_in_fan_out(g)
    assert degrees["leaf"] == (1, 0)
    assert degrees["a"] == (2, 2)

    dead, public_api = unreferenced(g)
    assert dead == ["dead_helper"]
    assert public_api == ["public_entry"]

def test_struct_and_callback_not_dead():
    code = b"""
    static void *my_alloc(unsigned long n) { return 0; }
    static int compare(const void *a, const void *b) { return 0; }
    static void truly_dead(void) { }

    struct Hooks { void *(*alloc)(unsigned long); };
    struct Hooks global_hooks = { my_alloc };

    void run_sort(void *arr) {
        qsort(arr, 10, 4, compare);
    }
    """
    functions, globally_ref = extract_call_graph(code)
    g = build_graph(functions, globally_ref)

    assert g.edges["run_sort", "compare"]["kind"] == "ref"
    assert fan_in_fan_out(g)["compare"] == (1, 0)

    dead, public_api = unreferenced(g)
    assert dead == ["truly_dead"]
    assert "my_alloc" not in dead
    assert "compare" not in dead
    assert public_api == ["run_sort"]



def test_forward_declared_unused_static_is_dead():
    code = b"""
    static void unused_fwd(void);
    static void unused_fwd(void) { }

    int main(void) {
        return 0;
    }
    """
    functions, globally_ref = extract_call_graph(code)
    g = build_graph(functions, globally_ref)

    dead, public_api = unreferenced(g)
    assert "unused_fwd" not in globally_ref
    assert dead == ["unused_fwd"]
