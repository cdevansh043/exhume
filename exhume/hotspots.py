from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from exhume.callgraph import FunctionInfo, extract_call_graph
from exhume.git_history import file_churn

DEFAULT_EXCLUDES: tuple[str, ...] = (
    "tests",
    "test",
    "fuzzing",
    "build",
    ".git",
    "vendor",
    "third_party",
    "examples",
    "test.c",
    "test_utils.c",
)

@dataclass
class FileHotspot:
    file: str
    churn: int
    max_complexity: int
    raw_score: int
    combined_rank: int

def _is_excluded(rel_path: Path, exclude_set: set[str]) -> bool:
    return any(part in exclude_set for part in rel_path.parts)

def analyze_directory(
    root: Path | str,
    exclude: list[str] | tuple[str, ...] | None = DEFAULT_EXCLUDES,
) -> tuple[list[FunctionInfo], dict[str, set[str]]]:
    root_path = Path(root)
    exclude_set = set(exclude) if exclude is not None else set()
    all_functions: list[FunctionInfo] = []
    global_refs_by_file: dict[str, set[str]] = {}

    for c_file in sorted(root_path.rglob("*.c")):
        rel_path = c_file.relative_to(root_path)
        if _is_excluded(rel_path, exclude_set):
            continue

        rel_str = str(rel_path)
        funcs, globally_ref = extract_call_graph(c_file.read_bytes(), file=rel_str)
        all_functions.extend(funcs)
        if globally_ref:
            global_refs_by_file[rel_str] = globally_ref

    return all_functions, global_refs_by_file

def compute_hotspots(
    repo: Path | str,
    max_files: int = 25,
    exclude: list[str] | tuple[str, ...] | None = DEFAULT_EXCLUDES,
) -> list[FileHotspot]:
    churn_counts = file_churn(repo, max_files=max_files)
    all_functions, _ = analyze_directory(repo, exclude=exclude)

    max_comp_by_file: dict[str, int] = {}
    for fn in all_functions:
        if fn.complexity > max_comp_by_file.get(fn.file, 0):
            max_comp_by_file[fn.file] = fn.complexity

    files = sorted(max_comp_by_file.keys())
    churn_sorted = sorted(files, key=lambda f: churn_counts.get(f, 0), reverse=True)
    comp_sorted = sorted(files, key=lambda f: max_comp_by_file[f], reverse=True)

    churn_rank = {f: idx + 1 for idx, f in enumerate(churn_sorted)}
    comp_rank = {f: idx + 1 for idx, f in enumerate(comp_sorted)}

    hotspots = [
        FileHotspot(
            file=f,
            churn=churn_counts.get(f, 0),
            max_complexity=max_comp_by_file[f],
            raw_score=churn_counts.get(f, 0) * max_comp_by_file[f],
            combined_rank=churn_rank[f] + comp_rank[f],
        )
        for f in files
    ]

    return sorted(hotspots, key=lambda h: h.raw_score, reverse=True)
