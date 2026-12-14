"""Дымовые тесты класса TaskBoard."""

import sys
import unittest
from pathlib import Path

# чтобы тесты запускались сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tasktracker.analyzers import TaskBoard  # noqa: E402
from tasktracker.factories import (  # noqa: E402
    create_deadline_filter,
    create_priority_filter,
)


def make_tasks():
    return [
        {"n": "1", "priority": 3, "status": "open", "days_left": 3},
        {"n": "2", "priority": 1, "status": "done", "days_left": 5},
        {"n": "3", "priority": 5, "status": "fail", "days_left": 13},
        {"n": "4", "priority": 3, "status": "fail", "days_left": 13},
        {"n": "5", "priority": 7, "status": "open", "days_left": 1},
    ]


class TestTaskBoard(unittest.TestCase):
    def test_len(self):
        self.assertEqual(len(TaskBoard(make_tasks())), 5)

    def test_call_mutates_board_and_writes_history(self):
        board = TaskBoard(make_tasks())
        board(create_priority_filter(5))
        board(create_deadline_filter(4))
        self.assertEqual(len(board), 1)
        self.assertEqual(board.history(), ["pfilter", "dfilter"])

    def test_str_shows_first_three_tasks(self):
        text = str(TaskBoard(make_tasks()))
        self.assertEqual(len(text.splitlines()), 3)
        self.assertIn("'n': '1'", text)
        self.assertNotIn("'n': '4'", text)

    def test_empty_board(self):
        board = TaskBoard([])
        self.assertEqual(len(board), 0)
        self.assertEqual(str(board), "")
        self.assertEqual(board.history(), [])

    def test_summary(self):
        info = TaskBoard(make_tasks()).summary()
        self.assertEqual(info["count"], 5)
        self.assertEqual(info["statuses"], {"open": 2, "done": 1, "fail": 2})
        self.assertEqual((info["priority_min"], info["priority_max"]), (1, 7))
        self.assertEqual(info["priority_avg"], 3.8)
        self.assertEqual((info["days_left_min"], info["days_left_max"]),
                         (1, 13))

    def test_summary_empty_board(self):
        info = TaskBoard([]).summary()
        self.assertEqual(info["count"], 0)
        self.assertIsNone(info["priority_avg"])
        self.assertIsNone(info["days_left_max"])


if __name__ == "__main__":
    unittest.main()
