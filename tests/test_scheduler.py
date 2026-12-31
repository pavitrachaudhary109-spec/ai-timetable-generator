"""Unit tests for AI Timetable Generator."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from timetable_gen import Course, Faculty, Room, export_csv, export_markdown, generate_timetable
from timetable_gen.cli import main
from timetable_gen.scheduler import validate_conflicts


class TestTimetableScheduler(unittest.TestCase):
    def setUp(self) -> None:
        self.rooms = [
            Room("Room-101", "lecture", 60),
            Room("Lab-A", "lab", 40),
        ]
        self.faculty = {
            "Prof. Mehta": Faculty("Prof. Mehta", frozenset({("Mon", "09:00-10:00")})),
        }
        self.courses = [
            Course("IT101", "Python", "Prof. Mehta", 3, "lecture", "BSc-IT-1", 40),
            Course("IT102", "Python Lab", "Prof. Mehta", 2, "lab", "BSc-IT-1", 38),
            Course("IT103", "Web Dev", "Prof. Patel", 2, "lecture", "BSc-IT-1", 40),
        ]

    def test_generates_complete_clash_free_schedule(self) -> None:
        res = generate_timetable(self.courses, self.rooms, faculty_map=self.faculty)
        self.assertTrue(res.is_complete)
        self.assertEqual(len(res.entries), 7)
        self.assertEqual(validate_conflicts(res.entries), [])

    def test_respects_faculty_unavailability(self) -> None:
        res = generate_timetable(self.courses, self.rooms, faculty_map=self.faculty)
        for entry in res.entries:
            if entry.faculty == "Prof. Mehta":
                self.assertNotEqual((entry.day, entry.slot), ("Mon", "09:00-10:00"))

    def test_assigns_matching_room_type(self) -> None:
        res = generate_timetable(self.courses, self.rooms, faculty_map=self.faculty)
        for entry in res.entries:
            if entry.course_code == "IT102":
                self.assertEqual(entry.room, "Lab-A")
            else:
                self.assertEqual(entry.room, "Room-101")

    def test_reports_unscheduled_when_capacity_insufficient(self) -> None:
        tiny_rooms = [Room("Room-S", "lecture", 20)]
        courses = [Course("IT201", "AI", "Prof. Rao", 1, "lecture", "BSc-IT-2", 50)]
        res = generate_timetable(courses, tiny_rooms)
        self.assertFalse(res.is_complete)
        self.assertEqual(len(res.unscheduled), 1)

    def test_exporters_produce_expected_headers(self) -> None:
        res = generate_timetable(self.courses, self.rooms, faculty_map=self.faculty)
        csv_text = export_csv(res)
        md_text = export_markdown(res)
        self.assertIn("Day,Slot,Student Group,Course Code,Course Name,Faculty,Room", csv_text)
        self.assertIn("## Timetable — BSc-IT-1", md_text)

    def test_cli_writes_json_file(self) -> None:
        cfg_path = Path(__file__).resolve().parent.parent / "examples" / "sample_schedule.json"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.json"
            code = main([str(cfg_path), "--format", "json", "-o", str(out)])
            self.assertEqual(code, 0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertTrue(payload["complete"])
            self.assertEqual(len(payload["entries"]), 13)


if __name__ == "__main__":
    unittest.main()
