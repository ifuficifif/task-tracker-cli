"""Общие фикстуры для всех тестов."""

import json
import logging

import pytest

import main as cli


@pytest.fixture
def sample_tasks():
    """Свежий список из 5 задач для каждого теста (изменения не протекают)."""
    return [
        {"n": "1", "priority": 3, "status": "open", "days_left": 3},
        {"n": "2", "priority": 1, "status": "done", "days_left": 5},
        {"n": "3", "priority": 5, "status": "fail", "days_left": 13},
        {"n": "4", "priority": 3, "status": "fail", "days_left": 14},
        {"n": "5", "priority": 7, "status": "open", "days_left": 1},
    ]


@pytest.fixture
def tasks_file(tmp_path, sample_tasks):
    """JSON-файл с sample_tasks во временной папке."""
    path = tmp_path / "input.json"
    path.write_text(json.dumps(sample_tasks), encoding="utf-8")
    return path


@pytest.fixture
def isolated_log(tmp_path, monkeypatch):
    """Направляет журнал CLI в tmp_path, чтобы тесты не писали в data/app.log."""
    log_path = tmp_path / "logs" / "app.log"
    monkeypatch.setattr(cli, "LOG_PATH", log_path)
    yield log_path
    # снимаем обработчики, чтобы закрыть файл и не влиять на другие тесты
    logger = logging.getLogger("tasktracker")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()
