from pathlib import Path
from exhume.callgraph import FunctionInfo, extract_call_graph

def test_sample_call_graph():
    sample_path = Path(__file__).parent / "fixtures" / "sample.c"
    functions, globally_ref = extract_call_graph(sample_path.read_bytes())

    assert globally_ref == set()
    assert functions == {
        "square": FunctionInfo(name="square", is_static=False, calls=set(), refs=set()),
        "fact": FunctionInfo(name="fact", is_static=False, calls={"fact"}, refs=set()),
        "main": FunctionInfo(
            name="main", is_static=False, calls={"printf", "square", "fact"}, refs=set()
        ),
        "make": FunctionInfo(name="make", is_static=False, calls=set(), refs=set()),
    }

def test_struct_and_callback_references():
    code = b"""
    static void *my_alloc(unsigned long n) { return 0; }
    static int compare(const void *a, const void *b) { return 0; }
    static void unused_fn(void) { }

    struct Hooks { void *(*alloc)(unsigned long); };
    struct Hooks global_hooks = { my_alloc };

    void run_sort(void *arr) {
        qsort(arr, 10, 4, compare);
    }
    """
    functions, globally_ref = extract_call_graph(code)

    assert globally_ref == {"my_alloc"}
    assert functions["run_sort"].refs == {"compare"}
    assert functions["unused_fn"].is_static is True
