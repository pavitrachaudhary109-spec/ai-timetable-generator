"""Data models for academic timetable generation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class Faculty:
    name: str
    unavailable_slots: frozenset[tuple[str, str]] = frozenset()


@dataclass(frozen=True)
class Room:
    name: str
    room_type: str = "lecture"  # "lecture" or "lab"
    capacity: int = 60


@dataclass(frozen=True)
class Course:
    code: str
    name: str
    faculty: str
    sessions_per_week: int
    room_type: str = "lecture"
    student_group: str = "BSc-IT-1"
    students: int = 40


@dataclass(frozen=True)
class ScheduleEntry:
    day: str
    slot: str
    course_code: str
    course_name: str
    faculty: str
    room: str
    student_group: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


@dataclass(frozen=True)
class TimetableResult:
    days: list[str]
    slots: list[str]
    entries: list[ScheduleEntry] = field(default_factory=list)
    unscheduled: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)

    @property
    def is_complete(self) -> bool:
        return not self.unscheduled and not self.conflicts

    def to_dict(self) -> dict[str, object]:
        return {
            "days": self.days,
            "slots": self.slots,
            "complete": self.is_complete,
            "entries": [e.to_dict() for e in self.entries],
            "unscheduled": self.unscheduled,
            "conflicts": self.conflicts,
        }
