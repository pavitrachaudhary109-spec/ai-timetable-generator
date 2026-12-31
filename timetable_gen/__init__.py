"""AI Timetable Generator — constraint-aware academic schedule builder."""

from .models import Course, Faculty, Room, ScheduleEntry, TimetableResult
from .scheduler import generate_timetable
from .exporters import export_csv, export_markdown

__all__ = [
    "Course",
    "Faculty",
    "Room",
    "ScheduleEntry",
    "TimetableResult",
    "generate_timetable",
    "export_csv",
    "export_markdown",
]
__version__ = "1.0.0"
