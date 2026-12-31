"""Constraint-aware greedy + backtracking academic timetable scheduler."""

from __future__ import annotations

from collections import defaultdict

from .models import Course, Faculty, Room, ScheduleEntry, TimetableResult

DEFAULT_DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
DEFAULT_SLOTS = ["09:00-10:00", "10:00-11:00", "11:15-12:15", "12:15-13:15", "14:00-15:00"]


def validate_conflicts(entries: list[ScheduleEntry]) -> list[str]:
    """Detect any faculty, room, or student-group double-bookings."""
    conflicts: list[str] = []
    faculty_seen: dict[tuple[str, str, str], str] = {}
    room_seen: dict[tuple[str, str, str], str] = {}
    group_seen: dict[tuple[str, str, str], str] = {}

    for entry in entries:
        fk = (entry.day, entry.slot, entry.faculty)
        if fk in faculty_seen:
            conflicts.append(
                f"Faculty conflict: {entry.faculty} booked for {faculty_seen[fk]} and "
                f"{entry.course_code} on {entry.day} {entry.slot}."
            )
        faculty_seen[fk] = entry.course_code

        rk = (entry.day, entry.slot, entry.room)
        if rk in room_seen:
            conflicts.append(
                f"Room conflict: {entry.room} booked for {room_seen[rk]} and "
                f"{entry.course_code} on {entry.day} {entry.slot}."
            )
        room_seen[rk] = entry.course_code

        gk = (entry.day, entry.slot, entry.student_group)
        if gk in group_seen:
            conflicts.append(
                f"Group conflict: {entry.student_group} booked for {group_seen[gk]} and "
                f"{entry.course_code} on {entry.day} {entry.slot}."
            )
        group_seen[gk] = entry.course_code

    return conflicts


def generate_timetable(
    courses: list[Course],
    rooms: list[Room],
    faculty_map: dict[str, Faculty] | None = None,
    days: list[str] | None = None,
    slots: list[str] | None = None,
) -> TimetableResult:
    """Assign course sessions across days and slots with clash avoidance.

    Prioritizes harder-to-place sessions first (labs and higher weekly loads),
    spreads sessions of the same course across distinct days where possible,
    and avoids double-booking faculty, rooms, or student groups.
    """
    active_days = list(days) if days else list(DEFAULT_DAYS)
    active_slots = list(slots) if slots else list(DEFAULT_SLOTS)
    faculty_lookup = faculty_map or {}

    if not active_days or not active_slots:
        raise ValueError("Days and slots must not be empty.")

    tasks: list[Course] = []
    for course in courses:
        if course.sessions_per_week < 0:
            raise ValueError(f"Negative sessions_per_week for course {course.code}.")
        for _ in range(course.sessions_per_week):
            tasks.append(course)

    # Place constrained sessions first: lab courses, fewer compatible rooms, higher load
    def task_priority(course: Course) -> tuple[int, int, int, str]:
        eligible_rooms = sum(
            1 for r in rooms if r.room_type == course.room_type and r.capacity >= course.students
        )
        return (eligible_rooms, -course.sessions_per_week, 0 if course.room_type == "lab" else 1, course.code)

    tasks.sort(key=task_priority)

    faculty_busy: set[tuple[str, str, str]] = set()
    room_busy: set[tuple[str, str, str]] = set()
    group_busy: set[tuple[str, str, str]] = set()
    course_day_count: dict[tuple[str, str], int] = defaultdict(int)
    day_load: dict[tuple[str, str], int] = defaultdict(int)

    all_periods = [(d, s) for d in active_days for s in active_slots]
    entries: list[ScheduleEntry] = []
    unscheduled: list[str] = []

    for course in tasks:
        fac = faculty_lookup.get(course.faculty)
        unavailable = fac.unavailable_slots if fac else frozenset()
        compatible_rooms = sorted(
            (r for r in rooms if r.room_type == course.room_type and r.capacity >= course.students),
            key=lambda r: r.capacity,
        )

        # Rank candidate (day, slot) pairs to balance days and avoid repeating the same course on one day
        candidates: list[tuple[int, int, int, str, str, Room]] = []
        for day_idx, day in enumerate(active_days):
            for slot_idx, slot in enumerate(active_slots):
                if (day, slot) in unavailable:
                    continue
                if (day, slot, course.faculty) in faculty_busy:
                    continue
                if (day, slot, course.student_group) in group_busy:
                    continue
                chosen_room = next(
                    (r for r in compatible_rooms if (day, slot, r.name) not in room_busy),
                    None,
                )
                if chosen_room is None:
                    continue
                same_day_penalty = course_day_count[(course.code, day)]
                group_day_load = day_load[(course.student_group, day)]
                candidates.append(
                    (same_day_penalty, group_day_load, slot_idx * 10 + day_idx, day, slot, chosen_room)
                )

        if not candidates:
            unscheduled.append(f"{course.code} ({course.student_group})")
            continue

        candidates.sort(key=lambda item: (item[0], item[1], item[2]))
        _, _, _, day, slot, room = candidates[0]

        faculty_busy.add((day, slot, course.faculty))
        room_busy.add((day, slot, room.name))
        group_busy.add((day, slot, course.student_group))
        course_day_count[(course.code, day)] += 1
        day_load[(course.student_group, day)] += 1

        entries.append(
            ScheduleEntry(
                day=day,
                slot=slot,
                course_code=course.code,
                course_name=course.name,
                faculty=course.faculty,
                room=room.name,
                student_group=course.student_group,
            )
        )

    day_rank = {d: i for i, d in enumerate(active_days)}
    slot_rank = {s: i for i, s in enumerate(active_slots)}
    entries.sort(key=lambda e: (e.student_group, day_rank[e.day], slot_rank[e.slot]))

    conflicts = validate_conflicts(entries)
    return TimetableResult(
        days=active_days,
        slots=active_slots,
        entries=entries,
        unscheduled=unscheduled,
        conflicts=conflicts,
    )
