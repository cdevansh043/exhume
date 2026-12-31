import subprocess
from pathlib import Path
from exhume.git_history import file_churn

def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

def test_file_churn(tmp_path: Path):
    _git(tmp_path, "init")
    _git(tmp_path, "config", "user.email", "test@example.com")
    _git(tmp_path, "config", "user.name", "Test User")

    # Commit 1: touches main.c and main.h
    (tmp_path / "main.c").write_text("int main() { return 0; }\n")
    (tmp_path / "main.h").write_text("int main();\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "initial")

    # Commit 2: touches main.c again + README.txt (should ignore .txt)
    (tmp_path / "main.c").write_text("int main() { return 1; }\n")
    (tmp_path / "README.txt").write_text("ignore me\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-m", "update main")

    churn = file_churn(tmp_path)
    assert churn == {"main.c": 2, "main.h": 1}
