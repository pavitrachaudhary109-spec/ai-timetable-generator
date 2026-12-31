"""CSV and Markdown exporters for generated timetables."""

from __future__ import annotations

import csv
import io

from .models import ScheduleEntry, TimetableResult


def export_csv(result: TimetableResult) -> str:
    """Serialize timetable entries as CSV text (opens cleanly in Excel)."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Day", "Slot", "Student Group", "Course Code", "Course Name", "Faculty", "Room"])
    for entry in result.entries:
        writer.writerow([
            entry.day,
            entry.slot,
            entry.student_group,
            entry.course_code,
            entry.course_name,
            entry.faculty,
            entry.room,
        ])
    return buf.getvalue()


def export_markdown(result: TimetableResult) -> str:
    """Render timetable grouped by student group as clean Markdown tables."""
    groups = sorted({e.student_group for e in result.entries})
    sections: list[str] = []

    for group in groups:
        lookup: dict[tuple[str, str], ScheduleEntry] = {
            (e.day, e.slot): e for e in result.entries if e.student_group == group
        }
        sections.append(f"## Timetable — {group}\n")
        header = "| Slot | " + " | ".join(result.days) + " |"
        sep = "| :--- | " + " | ".join(":---" for _ in result.days) + " |"
        lines = [header, sep]
        for slot in result.slots:
            row = [slot]
            for day in result.days:
                entry = lookup.get((day, slot))
                row.append(f"{entry.course_code} ({entry.room})" if entry else "—")
            lines.append("| " + " | ".join(row) + " |")
        sections.append("\n".join(lines) + "\n")

    if result.unscheduled:
        sections.append("### Unscheduled Sessions\n")
        for item in result.unscheduled:
            sections.append(f"- {item}")

    return "\n".join(sections).strip() + "\n"
