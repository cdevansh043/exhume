from pathlib import Path
from exhume.callgraph import FunctionInfo, extract_call_graph

def test_sample_call_graph():
    sample_path = Path(__file__).parent / "fixtures" / "sample.c"
    functions, globally_ref = extract_call_graph(sample_path.read_bytes())

    assert globally_ref == set()
    assert functions == [
        FunctionInfo(
            name="square", is_static=False, calls=set(), refs=set(),
            complexity=1, start_line=3, end_line=3,
        ),
        FunctionInfo(
            name="fact", is_static=False, calls={"fact"}, refs=set(),
            complexity=2, start_line=5, end_line=8,
        ),
        FunctionInfo(
            name="make", is_static=False, calls=set(), refs=set(),
            complexity=1, start_line=10, end_line=10,
        ),
        FunctionInfo(
            name="main", is_static=False, calls={"printf", "square", "fact"}, refs=set(),
            complexity=1, start_line=12, end_line=15,
        ),
    ]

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
    by_name = {fn.name: fn for fn in functions}

    assert globally_ref == {"my_alloc"}
    assert by_name["run_sort"].refs == {"compare"}
    assert by_name["unused_fn"].is_static is True

def test_cyclomatic_complexity():
    code = b"""
    int check(int n, int flag) {
        if (n > 0 && flag) {
            for (int i = 0; i < n; i++) {
                switch (i) {
                    case 1: return 1;
                    default: break;
                }
            }
        }
        return 0;
    }
    """
    functions, _ = extract_call_graph(code)
    assert functions[0].complexity == 5
