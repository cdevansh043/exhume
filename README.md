# exhume

Static analysis for C codebases. exhume extracts a call graph with tree-sitter, finds dead code and mutual recursion with NetworkX, ranks files by git churn and cyclomatic complexity, and exports everything to one JSON file. A React + Cytoscape.js viewer then lets you explore the result.

## What it does

- **Call-graph extraction.** Parses `.c` files with tree-sitter and records function definitions, direct calls, and references to functions in global initializers (for example callback tables in structs).
- **Graph analysis (NetworkX).**
  - Strongly connected components of size 2 or more (mutual recursion).
  - Fan-in and fan-out per function.
  - Status per function: `dead` (no references, not externally visible), `public_api` (non-static, no internal callers) or `live`.
- **Hotspots.** For each file, `score = churn × max cyclomatic complexity`, where churn comes from the git history of the analyzed repository.
- **JSON export CLI.** `python3 -m exhume export <path> --out project.json`.
- **Interactive viewer.** React + TypeScript + Vite, with Cytoscape.js (built-in `cose` layout). Tabs for Graph, Hotspots and Dead Code, plus search, a file filter, and a side panel listing callers and callees.

Viewer colors: live = blue-grey, public API = green, dead = red. Functions that belong to a cycle get an orange outline. Node size grows with fan-in.

## Quickstart

### 1. Python CLI

Requires Python 3.10+ (developed on 3.12).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install tree-sitter tree-sitter-c networkx pytest

# Analyze a C repository (it must be a git checkout for churn data)
git clone https://github.com/DaveGamble/cJSON.git
python3 -m exhume export cJSON --out project.json
```

Options:

| Flag | Meaning |
| --- | --- |
| `--out PATH` | Output file. Default `project.json`. |
| `--exclude NAME ...` | Directory or file names to skip. Defaults: `tests`, `test`, `fuzzing`, `build`, `.git`, `vendor`, `third_party`, `examples`, `test.c`, `test_utils.c`. |

Run the tests with `python3 -m pytest -v` (inside the virtual environment).

### 2. Viewer

Requires Node.js 18+.

```bash
cd frontend
npm install
npm run dev
```

The viewer loads `/project.json` from `frontend/public/`. That file is committed and contains the cJSON dataset, so a fresh clone works immediately. To view another project, write the export there:

```bash
python3 -m exhume export <path-to-repo> --out frontend/public/project.json
```

Other scripts: `npm run build` (type-checks, then builds to `frontend/dist/`) and `npx tsc --noEmit`.

The repo-root `/project.json` is git-ignored. Only `frontend/public/project.json` is tracked.

## Findings on cJSON

Analysis of [cJSON](https://github.com/DaveGamble/cJSON), excluding tests and examples:

- **Scope:** 2 core files (`cJSON.c`, `cJSON_Utils.c`) and 154 functions.
- **Status:** 96 live, 58 public API, 0 dead.
- **Mutual recursion:** three strongly connected components.
  - `parse_value` / `parse_array` / `parse_object`
  - `print_value` / `print_array` / `print_object`
  - `generate_merge_patch` / `cJSONUtils_GenerateMergePatch`
- **Hotspots:**

  | File | Churn | Max complexity | Score |
  | --- | --- | --- | --- |
  | `cJSON.c` | 445 | 33 | 14685 |
  | `cJSON_Utils.c` | 146 | 37 | 5402 |

Zero dead functions is expected for a library: its public functions are exposed to callers outside the analyzed code, so exhume labels them `public_api` instead of `dead`.

## JSON schema

`project.json` has five top-level keys: `meta` (project, files, functions, excluded), `functions` (id, name, file, is_static, complexity, start_line, end_line, fan_in, fan_out, status), `edges` (source, target, kind), `cycles` (lists of function ids) and `hotspots` (file, churn, max_complexity, score). The TypeScript types are in `frontend/src/types.ts`.

## Limitations

- **Static analysis only.** Nothing is compiled or run.
- **Indirect calls are mostly invisible.** Calls through function pointers, or through pointers stored in struct fields, are not resolved. The only indirect references captured are function names that appear in global initializers. A function reached only through other function-pointer assignments can be wrongly reported as dead or public API.
- **Preprocessor macros are not expanded.** Calls hidden inside macros, and code removed by `#if` branches, can be missed or misread.
- **Name-based resolution.** Calls are matched by name, with static functions disambiguated per file. Same-named non-static functions in different files can be conflated.
- **Excludes are by name.** `test.c` and similar files are dropped by file or directory name, not by content, so a differently named test file would be included.
- **Hotspots need git history.** Churn is read from the analyzed repository's git log. A shallow clone or a non-git directory gives low or zero churn.
- **Complexity** is a cyclomatic estimate from the syntax tree, not a compiler-grade measure.
- **Viewer.** It reads one static `project.json` and does not watch for changes. The production bundle is about 600 kB because Cytoscape is included. The frontend has no automated tests.
