import subprocess
from pathlib import Path
from exhume.analysis import build_graph, unreferenced
from exhume.hotspots import analyze_directory, compute_hotspots

def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

def test_multifile_static_disambiguation_and_hotspots(tmp_path: Path):
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.email", "test@example.com")
    _git(tmp_path, "config", "user.name", "Test User")

    # a.c defines static helper() and calls it from entry_a()
    (tmp_path / "a.c").write_text(
        "static int helper(int x) { return x > 0 ? x : -x; }\n"
        "int entry_a(int x) { return helper(x); }\n"
    )
    # b.c defines its OWN static helper() that is NEVER called (dead!)
    (tmp_path / "b.c").write_text(
        "static int helper(void) { return 42; }\n"
        "int entry_b(void) { return 0; }\n"
    )

    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "initial commit")

    # Touch a.c a second time so a.c has churn=2, b.c has churn=1
    (tmp_path / "a.c").write_text(
        "static int helper(int x) { return x > 0 ? x : -x; }\n"
        "int entry_a(int x) { return helper(x) + 1; }\n"
    )
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "update a.c")

    # 1. Verify static helper in b.c is caught as dead while a.c:helper is alive
    funcs, global_refs = analyze_directory(tmp_path)
    g = build_graph(funcs, global_refs)
    dead, public_api = unreferenced(g)

    assert dead == ["b.c:helper"]
    assert "a.c:helper" not in dead
    assert public_api == ["entry_a", "entry_b"]

    # 2. Verify hotspot scores (a.c: churn=2, max_comp=2 -> raw=4; b.c: churn=1, max_comp=1 -> raw=1)
    hotspots = compute_hotspots(tmp_path)
    assert hotspots[0].file == "a.c"
    assert hotspots[0].raw_score == 4
    assert hotspots[0].combined_rank == 2  # rank 1 in churn + rank 1 in complexity

    assert hotspots[1].file == "b.c"
    assert hotspots[1].raw_score == 1
    assert hotspots[1].combined_rank == 4  # rank 2 in churn + rank 2 in complexity
