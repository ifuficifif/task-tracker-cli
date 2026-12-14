"""Дымовые тесты фабрик фильтров."""

import sys
import unittest
from pathlib import Path

# чтобы тесты запускались сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tasktracker.factories import (  # noqa: E402
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)

TASKS = [
    {"n": "1", "priority": 3, "status": "open", "days_left": 3},
    {"n": "2", "priority": 1, "status": "done", "days_left": 5},
    {"n": "3", "priority": 5, "status": "fail", "days_left": 13},
    {"n": "4", "priority": 3, "status": "fail", "days_left": 14},
    {"n": "5", "priority": 7, "status": "open", "days_left": 1},
]


class TestFactories(unittest.TestCase):
    def test_priority_filter(self):
        result = create_priority_filter(5)(TASKS)
        self.assertEqual([t["n"] for t in result], ["3", "5"])

    def test_status_filter(self):
        result = create_status_filter("fail")(TASKS)
        self.assertEqual([t["n"] for t in result], ["3", "4"])

    def test_deadline_filter(self):
        result = create_deadline_filter(5)(TASKS)
        self.assertEqual([t["n"] for t in result], ["1", "2", "5"])

    def test_pipeline_applies_filters_in_order(self):
        line = create_pipeline([
            create_priority_filter(2),
            create_status_filter("fail"),
            create_deadline_filter(13),
        ])
        self.assertEqual([t["n"] for t in line(TASKS)], ["3"])

    def test_empty_input(self):
        self.assertEqual(create_priority_filter(10)([]), [])
        self.assertEqual(create_pipeline([])([]), [])


if __name__ == "__main__":
    unittest.main()
