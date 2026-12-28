"""Автотесты исправленного скрипта debug/closure_2_fixed.py (по одному на баг)."""

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "debug"))

import closure_2_fixed as fx  # noqa: E402


def make_tasks():
    return [
        {"title": "A", "priority": 5, "status": "open ", "days_left": 3},
        {"title": "B", "priority": 7, "status": "open", "days_left": 1},
        {"title": "C", "priority": 3, "status": "done", "days_left": 5},
        {"title": "D", "priority": 5, "status": "open", "days_left": 3},
        {"title": "E", "priority": 9, "status": "open", "days_left": 7},
        {"title": "F", "priority": 4, "status": "open"},
    ]


def titles(tasks):
    return [t["title"] for t in tasks]


class TestClosure2Fixed(unittest.TestCase):
    def test_bug1_priority_is_at_least(self):
        result = fx.create_priority_filter(6)(make_tasks())
        self.assertEqual(titles(result), ["B", "E"])

    def test_bug2_status_ignores_spaces(self):
        result = fx.create_status_filter("open")(make_tasks())
        self.assertEqual(titles(result), ["A", "B", "D", "E", "F"])

    def test_bug3_missing_deadline_does_not_crash(self):
        result = fx.create_deadline_filter(3)(make_tasks())
        self.assertEqual(titles(result), ["A", "B", "D"])

    def test_bug4_pipeline_runs_left_to_right(self):
        order = []

        def first(tasks):
            order.append("first")
            return tasks

        def second(tasks):
            order.append("second")
            return tasks

        fx.create_pipeline([first, second])(make_tasks())
        self.assertEqual(order, ["first", "second"])

    def test_bug5_board_copies_list(self):
        source = make_tasks()
        board = fx.TaskBoard(source)
        source.append({"title": "X", "priority": 1, "status": "open"})
        self.assertEqual(len(board), 6)

    def test_bug6_history_is_recorded(self):
        board = fx.TaskBoard(make_tasks())
        board(fx.create_priority_filter(5))
        board(fx.create_status_filter("open"))
        self.assertEqual(board.history(),
                         ["priority_filter(>=5)", "status_filter('open')"])

    def test_bug7_process_applies_all_filters_and_returns(self):
        pipe = fx.TaskPipeline([fx.create_priority_filter(5),
                                fx.create_status_filter("open")])
        with contextlib.redirect_stdout(io.StringIO()):
            result = pipe.process(make_tasks())
        self.assertEqual(titles(result), ["A", "B", "D", "E"])

    def test_bug7_empty_pipeline_returns_copy(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = fx.TaskPipeline([]).process(make_tasks())
        self.assertEqual(len(result), 6)

    def test_combined_pipeline(self):
        pipe = fx.create_pipeline([fx.create_priority_filter(5),
                                   fx.create_status_filter("open")])
        self.assertEqual(titles(pipe(make_tasks())), ["A", "B", "D", "E"])


if __name__ == "__main__":
    unittest.main()
