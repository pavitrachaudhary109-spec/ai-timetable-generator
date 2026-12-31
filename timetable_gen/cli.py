"""CLI entry point for AI Timetable Generator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Sequence

from .exporters import export_csv, export_markdown
from .models import Course, Faculty, Room
from .scheduler import generate_timetable


def _load_config(path: Path) -> tuple[list[Course], list[Room], dict[str, Faculty], list[str] | None, list[str] | None]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rooms = [Room(**r) for r in data["rooms"]]
    courses = [Course(**c) for c in data["courses"]]
    faculty_map: dict[str, Faculty] = {}
    for item in data.get("faculty", []):
        unavailable = frozenset((pair[0], pair[1]) for pair in item.get("unavailable_slots", []))
        faculty_map[item["name"]] = Faculty(name=item["name"], unavailable_slots=unavailable)
    return courses, rooms, faculty_map, data.get("days"), data.get("slots")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="timetable-gen",
        description="Generate clash-free academic timetables from a JSON configuration.",
    )
    parser.add_argument("config", help="Path to schedule config JSON file.")
    parser.add_argument(
        "--format",
        choices=["markdown", "csv", "json"],
        default="markdown",
        help="Output format (default: markdown).",
    )
    parser.add_argument("-o", "--output", help="Optional output file path.")
    args = parser.parse_args(argv)

    config_path = Path(args.config)
    if not config_path.is_file():
        print(f"Error: config file not found: {config_path}", file=sys.stderr)
        return 1

    courses, rooms, faculty_map, days, slots = _load_config(config_path)
    result = generate_timetable(courses, rooms, faculty_map=faculty_map, days=days, slots=slots)

    if args.format == "csv":
        rendered = export_csv(result)
    elif args.format == "json":
        rendered = json.dumps(result.to_dict(), indent=2) + "\n"
    else:
        rendered = export_markdown(result)

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
        print(f"Wrote timetable ({len(result.entries)} sessions) to {args.output}")
    else:
        print(rendered, end="")

    return 0 if result.is_complete else 2


if __name__ == "__main__":
    sys.exit(main())
