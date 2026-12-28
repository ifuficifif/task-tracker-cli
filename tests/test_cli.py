"""Дымовые тесты CLI: коды выхода, обработка ошибок и журнал."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAIN = ROOT / "main.py"
LOG = ROOT / "data" / "app.log"
SAMPLE = ROOT / "data" / "input.json"
LOG_LINE = re.compile(
    r"^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] "
    r"\[(DEBUG|INFO|WARNING|ERROR)\] .+")


def run_cli(*args):
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, str(MAIN), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8", cwd=ROOT, env=env)


def log_lines():
    if not LOG.exists():
        return []
    return LOG.read_text(encoding="utf-8").splitlines()


class TestCli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_success_exit_code_and_output_file(self):
        out = self.dir / "out.json"
        result = run_cli("-i", SAMPLE, "-o", out, "--min-priority", "4")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(out.exists())
        self.assertIn("(6 задач)", result.stderr)

    def test_output_directory_is_created(self):
        out = self.dir / "a" / "b" / "out.json"
        result = run_cli("-i", SAMPLE, "-o", out, "--status", "open")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(out.exists())

    def test_missing_input_file(self):
        result = run_cli("-i", self.dir / "missing.json")
        self.assertEqual(result.returncode, 1)
        self.assertIn("не найден", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_input_is_directory(self):
        result = run_cli("-i", self.dir)
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)

    def test_empty_file_warns_and_continues(self):
        empty = self.dir / "empty.json"
        empty.write_text("", encoding="utf-8")
        out = self.dir / "out.json"
        result = run_cli("-i", empty, "-o", out)
        self.assertEqual(result.returncode, 0)
        self.assertIn("[WARNING]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_broken_json_gives_code_3(self):
        broken = self.dir / "broken.json"
        broken.write_text("{ битый json", encoding="utf-8")
        result = run_cli("-i", broken)
        self.assertEqual(result.returncode, 3)
        self.assertNotIn("Traceback", result.stderr)

    def test_wrong_structure_gives_code_3(self):
        wrong = self.dir / "wrong.json"
        wrong.write_text('{"a": 1}', encoding="utf-8")
        result = run_cli("-i", wrong)
        self.assertEqual(result.returncode, 3)

    def test_stats_mode_prints_summary(self):
        result = run_cli("-i", SAMPLE, "-m", "stats")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Количество задач: 10", result.stdout)

    def test_verbose_flag_controls_console_debug(self):
        out = self.dir / "out.json"
        quiet = run_cli("-i", SAMPLE, "-o", out)
        loud = run_cli("-i", SAMPLE, "-o", out, "-v", "--min-priority", "4")
        self.assertNotIn("[DEBUG]", quiet.stderr)
        self.assertIn("[INFO]", quiet.stderr)
        self.assertIn("[DEBUG]", loud.stderr)
        self.assertIn("[pfilter]", loud.stderr)

    def test_debug_goes_to_file_even_without_verbose(self):
        before = len(log_lines())
        run_cli("-i", SAMPLE, "-o", self.dir / "out.json")
        new = "\n".join(log_lines()[before:])
        self.assertIn("[DEBUG]", new)

    def test_log_has_enough_formatted_records(self):
        before = len(log_lines())
        out = self.dir / "out.json"
        run_cli("-i", SAMPLE, "-o", out, "--min-priority", "3")
        new = log_lines()[before:]
        self.assertGreaterEqual(len(new), 6)
        for line in new:
            self.assertRegex(line, LOG_LINE)


if __name__ == "__main__":
    unittest.main()
