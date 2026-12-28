"""Тесты настройки логирования (модуль tasktracker.logger)."""

import contextlib
import io
import logging
import re
import sys
import tempfile
import unittest
from pathlib import Path

# чтобы тесты запускались сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tasktracker.logger import LOGGER_NAME, setup_logging  # noqa: E402

LOG_LINE = re.compile(
    r"^\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\] "
    r"\[(DEBUG|INFO|WARNING|ERROR)\] .+")


def close_handlers():
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


class TestSetupLogging(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.log = Path(self._tmp.name) / "logs" / "app.log"
        self.addCleanup(self._tmp.cleanup)
        self.addCleanup(close_handlers)

    def console_level(self, logger):
        levels = [h.level for h in logger.handlers
                  if not isinstance(h, logging.FileHandler)]
        return levels[0]

    def test_creates_log_file_and_parent_folders(self):
        logger = setup_logging(self.log)
        logger.info("привет")
        self.assertTrue(self.log.exists())
        self.assertIn("привет", self.log.read_text(encoding="utf-8"))

    def test_console_level_info_without_verbose(self):
        logger = setup_logging(self.log, verbose=False)
        self.assertEqual(self.console_level(logger), logging.INFO)

    def test_console_level_debug_with_verbose(self):
        logger = setup_logging(self.log, verbose=True)
        self.assertEqual(self.console_level(logger), logging.DEBUG)

    def test_file_receives_debug_even_without_verbose(self):
        setup_logging(self.log, verbose=False).debug("отладка")
        self.assertIn("отладка", self.log.read_text(encoding="utf-8"))

    def test_all_four_levels_are_written_in_format(self):
        logger = setup_logging(self.log)
        logger.debug("d")
        logger.info("i")
        logger.warning("w")
        logger.error("e")
        lines = self.log.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 4)
        for line, level in zip(lines, ("DEBUG", "INFO", "WARNING", "ERROR")):
            self.assertRegex(line, LOG_LINE)
            self.assertIn(f"[{level}]", line)

    def test_log_file_is_appended_not_overwritten(self):
        setup_logging(self.log).info("первая")
        setup_logging(self.log).info("вторая")
        text = self.log.read_text(encoding="utf-8")
        self.assertIn("первая", text)
        self.assertIn("вторая", text)

    def test_repeated_setup_does_not_duplicate_handlers(self):
        setup_logging(self.log)
        logger = setup_logging(self.log)
        self.assertEqual(len(logger.handlers), 2)

    def test_unavailable_log_file_falls_back_to_console(self):
        blocker = Path(self._tmp.name) / "file.txt"
        blocker.write_text("x", encoding="utf-8")
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            logger = setup_logging(blocker / "app.log")
        self.assertEqual(len(logger.handlers), 1)
        self.assertIn("[WARNING] журнал недоступен", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
