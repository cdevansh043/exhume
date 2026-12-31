from __future__ import annotations

import argparse
from exhume.exporter import write_export
from exhume.hotspots import DEFAULT_EXCLUDES

def main() -> None:
    parser = argparse.ArgumentParser(prog="exhume", description="Static C codebase analyzer")
    subparsers = parser.add_subparsers(dest="command", required=True)

    export_parser = subparsers.add_parser("export", help="Export call graph and hotspots to JSON")
    export_parser.add_argument("path", help="Path to the C repository")
    export_parser.add_argument("--out", default="project.json", help="Output JSON path")
    export_parser.add_argument(
        "--exclude",
        nargs="*",
        default=list(DEFAULT_EXCLUDES),
        help="Directory or file names to exclude (default: tests, fuzzing, build, etc.)",
    )

    args = parser.parse_args()
    if args.command == "export":
        out = write_export(args.path, args.out, exclude=args.exclude)
        print(f"Exported analysis to {out}")

if __name__ == "__main__":
    main()
