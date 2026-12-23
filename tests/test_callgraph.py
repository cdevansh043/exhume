from pathlib import Path 
from exhume.callgraph import extract_call_graph

def test_sample_call_graph():
    sample_path = Path(__file__).parent / "fixtures" / "sample.c"
    result = extract_call_graph(sample_path.read_bytes())


    assert result == {
        "square": set(),
        "fact": {"fact"},
        "main": {"printf", "square", "fact"},
        "make": set(),
    }