# AI Timetable Generator

A **constraint-aware academic timetable generator** written in pure Python. Given courses, rooms (lecture/lab with capacities), student groups, and faculty unavailability rules, it produces balanced, clash-free schedules exported as **Markdown**, **CSV** (opens directly in Excel), or **JSON**.

[![CI](https://github.com/pavitrachaudhary109-spec/ai-timetable-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/pavitrachaudhary109-spec/ai-timetable-generator/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-None_(stdlib)-22C55E?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)

---

## Features

- **Clash avoidance:** Prevents faculty, room, and student-group double-bookings and validates every generated timetable.
- **Constraint-first ordering:** Places sessions with fewer eligible rooms (such as labs) and heavier weekly loads first.
- **Balanced weekly distribution:** Spreads repeated sessions of the same course across distinct days where possible.
- **Faculty unavailability support:** Respects per-instructor blocked day/time slots.
- **Room capacity & type matching:** Matches `lecture` vs `lab` rooms and ensures seat capacity meets enrollment.
- **Multiple export formats:** Markdown tables, Excel-friendly CSV, and structured JSON.
- **Zero external dependencies** — runs anywhere with Python 3.10+.

## Quick Start

```bash
git clone https://github.com/pavitrachaudhary109-spec/ai-timetable-generator.git
cd ai-timetable-generator

# Generate a Markdown timetable from the sample config
python -m timetable_gen examples/sample_schedule.json --format markdown

# Export as Excel-compatible CSV
python -m timetable_gen examples/sample_schedule.json --format csv -o timetable.csv

# Export as JSON
python -m timetable_gen examples/sample_schedule.json --format json -o timetable.json
```

## Sample Output

```markdown
## Timetable — BSc-IT-1

| Slot | Mon | Tue | Wed | Thu | Fri |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 09:00-10:00 | IT102 (Lab-A) | IT102 (Lab-A) | IT101 (Room-101) | IT101 (Room-101) | IT101 (Room-101) |
| 10:00-11:00 | IT103 (Room-101) | IT103 (Room-101) | IT103 (Room-101) | IT104 (Room-101) | IT104 (Room-101) |
| 11:15-12:15 | IT104 (Room-101) | IT105 (Room-101) | IT105 (Room-101) | — | — |
| 12:15-13:15 | — | — | — | — | — |
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — Copyright (c) 2026 [Pavitra Chaudhary](https://github.com/pavitrachaudhary109-spec).
