"""Дымовые тесты класса TaskPipeline."""

import contextlib
import io
import sys
import unittest
from pathlib import Path

# чтобы тесты запускались сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tasktracker.factories import (  # noqa: E402
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)
from tasktracker.pipeline import TaskPipeline  # noqa: E402

TASKS = [
    {"n": "1", "priority": 3, "status": "open", "days_left": 3},
    {"n": "2", "priority": 1, "status": "done", "days_left": 5},
    {"n": "3", "priority": 5, "status": "fail", "days_left": 13},
    {"n": "4", "priority": 3, "status": "fail", "days_left": 14},
    {"n": "5", "priority": 7, "status": "open", "days_left": 1},
]


def make_filters():
    return [
        create_priority_filter(2),
        create_status_filter("fail"),
        create_deadline_filter(13),
    ]


class TestTaskPipeline(unittest.TestCase):
    def test_len_and_iter(self):
        pipe = TaskPipeline(make_filters())
        self.assertEqual(len(pipe), 3)
        self.assertEqual([f.__name__ for f in pipe],
                         ["pfilter", "sfilter", "dfilter"])

    def test_process_result(self):
        pipe = TaskPipeline(make_filters())
        with contextlib.redirect_stdout(io.StringIO()):
            result = pipe.process(TASKS)
        self.assertEqual([t["n"] for t in result], ["3"])

    def test_process_logs_each_step(self):
        pipe = TaskPipeline(make_filters())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            pipe.process(TASKS)
        out = buf.getvalue()
        for name in ("pfilter", "sfilter", "dfilter"):
            self.assertIn(f"фильтр: {name}", out)

    def test_empty_pipeline_returns_input(self):
        pipe = TaskPipeline([])
        self.assertEqual(len(pipe), 0)
        self.assertEqual(pipe.process(TASKS), TASKS)

    def test_process_quiet_mode_prints_nothing(self):
        pipe = TaskPipeline(make_filters())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            result = pipe.process(TASKS, verbose=False)
        self.assertEqual(buf.getvalue(), "")
        self.assertEqual([t["n"] for t in result], ["3"])


if __name__ == "__main__":
    unittest.main()
