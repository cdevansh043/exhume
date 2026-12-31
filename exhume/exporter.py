from __future__ import annotations

import json
from pathlib import Path
from exhume.analysis import (
    _node_key,
    build_graph,
    fan_in_fan_out,
    find_cycles,
    unreferenced,
)
from exhume.hotspots import DEFAULT_EXCLUDES, analyze_directory, compute_hotspots

def export_project(
    repo: Path | str,
    exclude: list[str] | tuple[str, ...] | None = DEFAULT_EXCLUDES,
) -> dict:
    repo_path = Path(repo).resolve()
    exclude_list = list(exclude) if exclude is not None else []
    functions, global_refs = analyze_directory(repo_path, exclude=exclude_list)
    g = build_graph(functions, global_refs)

    degrees = fan_in_fan_out(g)
    dead_keys, public_api_keys = unreferenced(g)
    dead_set = set(dead_keys)
    public_api_set = set(public_api_keys)
    _, mutual_cycles = find_cycles(g)

    key_to_id: dict[str, str] = {}
    unique_files: set[str] = set()
    func_records: list[dict] = []

    for fn in functions:
        unique_files.add(fn.file)
        g_key = _node_key(fn)
        fn_id = f"{fn.file}:{fn.name}" if fn.file else fn.name

        if fn_id in key_to_id.values():
            continue

        key_to_id[g_key] = fn_id
        fan_in, fan_out = degrees.get(g_key, (0, 0))

        if g_key in dead_set:
            status = "dead"
        elif g_key in public_api_set:
            status = "public_api"
        else:
            status = "live"

        func_records.append(
            {
                "id": fn_id,
                "name": fn.name,
                "file": fn.file,
                "is_static": fn.is_static,
                "complexity": fn.complexity,
                "start_line": fn.start_line,
                "end_line": fn.end_line,
                "fan_in": fan_in,
                "fan_out": fan_out,
                "status": status,
            }
        )

    edges: list[dict] = []
    for u, v, data in g.edges(data=True):
        if u in key_to_id and v in key_to_id:
            edges.append(
                {
                    "source": key_to_id[u],
                    "target": key_to_id[v],
                    "kind": data.get("kind", "call"),
                }
            )

    cycles: list[list[str]] = [
        sorted(key_to_id[k] for k in scc if k in key_to_id)
        for scc in mutual_cycles
    ]

    hotspots = [
        {
            "file": h.file,
            "churn": h.churn,
            "max_complexity": h.max_complexity,
            "score": h.raw_score,
        }
        for h in compute_hotspots(repo_path, exclude=exclude_list)
    ]

    return {
        "meta": {
            "project": repo_path.name,
            "files": len(unique_files),
            "functions": len(func_records),
            "excluded": exclude_list,
        },
        "functions": func_records,
        "edges": edges,
        "cycles": cycles,
        "hotspots": hotspots,
    }

def write_export(
    repo: Path | str,
    out_path: Path | str,
    exclude: list[str] | tuple[str, ...] | None = DEFAULT_EXCLUDES,
) -> Path:
    data = export_project(repo, exclude=exclude)
    target = Path(out_path)
    target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return target
