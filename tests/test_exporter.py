import json
import subprocess
from pathlib import Path
from exhume.exporter import write_export

def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

def test_export_project_json_and_excludes(tmp_path: Path):
    repo = tmp_path / "demo"
    repo.mkdir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "Test")

    # Main library file
    (repo / "lib.c").write_text(
        "static int dead_fn(void) { return 0; }\n"
        "static int helper(int x) { return x > 0 ? x : 0; }\n"
        "int api_entry(int x) { return helper(x); }\n"
    )

    # Excluded tests directory calling api_entry (must NOT turn api_entry into 'live')
    tests_dir = repo / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_lib.c").write_text(
        "int api_entry(int x);\n"
        "int main(void) { return api_entry(1); }\n"
    )

    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "init")

    out_file = tmp_path / "project.json"
    write_export(repo, out_file)

    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert set(data.keys()) == {"meta", "functions", "edges", "cycles", "hotspots"}
    assert data["meta"]["project"] == "demo"
    assert data["meta"]["files"] == 1
    assert data["meta"]["functions"] == 3
    assert "tests" in data["meta"]["excluded"]

    by_name = {f["name"]: f for f in data["functions"]}
    assert set(by_name.keys()) == {"dead_fn", "helper", "api_entry"}
    assert by_name["dead_fn"]["status"] == "dead"
    assert by_name["api_entry"]["status"] == "public_api"
    assert by_name["api_entry"]["fan_in"] == 0
    assert by_name["helper"]["status"] == "live"
    assert by_name["helper"]["fan_in"] == 1

    assert data["edges"] == [
        {"source": "lib.c:api_entry", "target": "lib.c:helper", "kind": "call"}
    ]
    assert data["hotspots"] == [
        {"file": "lib.c", "churn": 1, "max_complexity": 2, "score": 2}
    ]
