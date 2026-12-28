"""Дымовые тесты декораторов."""

import logging
import sys
import unittest
from pathlib import Path

# чтобы тесты запускались сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tasktracker.decorators import count_calls, log_calls, retry  # noqa: E402


class TestDecorators(unittest.TestCase):
    def test_log_calls_logs_debug_and_returns(self):
        @log_calls
        def add(a, b):
            return a + b

        with self.assertLogs("tasktracker.decorators.tools",
                             level=logging.DEBUG) as cm:
            result = add(3, 5)
        self.assertEqual(result, 8)
        self.assertEqual(cm.records[0].levelname, "DEBUG")
        text = cm.output[0]
        self.assertIn("add", text)
        self.assertIn("результат: 8", text)

    def test_log_calls_logs_error_and_reraises(self):
        @log_calls
        def boom():
            raise ValueError("плохо")

        with self.assertLogs("tasktracker.decorators.tools",
                             level=logging.DEBUG) as cm:
            with self.assertRaises(ValueError):
                boom()
        self.assertIn("завершилась ошибкой", cm.output[0])

    def test_count_calls(self):
        @count_calls
        def greet(name):
            return f"Привет, {name}!"

        @count_calls
        def other():
            return None

        greet("Мир")
        greet("Python")
        other()
        self.assertEqual(greet.call_count, 2)
        self.assertEqual(other.call_count, 1)

    def test_retry_succeeds_after_failures(self):
        attempts = []

        @retry(times=3)
        def unstable():
            attempts.append(1)
            if len(attempts) < 3:
                raise ValueError("ещё нет")
            return "Успех!"

        self.assertEqual(unstable(), "Успех!")
        self.assertEqual(len(attempts), 3)

    def test_retry_raises_last_exception(self):
        attempts = []

        @retry(times=3)
        def broken():
            attempts.append(1)
            raise ValueError(f"ошибка {len(attempts)}")

        with self.assertRaises(ValueError) as ctx:
            broken()
        self.assertEqual(str(ctx.exception), "ошибка 3")

    def test_retry_ignores_other_exception_types(self):
        attempts = []

        @retry(times=3, exceptions=(ValueError,))
        def wrong_type():
            attempts.append(1)
            raise TypeError("не тот тип")

        with self.assertRaises(TypeError):
            wrong_type()
        self.assertEqual(len(attempts), 1)


if __name__ == "__main__":
    unittest.main()
