"""Тесты класса TaskBoard."""

import pytest

from tasktracker.analyzers import TaskBoard
from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
)


@pytest.fixture
def board(sample_tasks):
    return TaskBoard(sample_tasks)


def test_len_returns_number_of_tasks(board):
    assert len(board) == 5


def test_call_applies_filter_and_updates_history(board):
    board(create_priority_filter(5))
    board(create_deadline_filter(4))
    assert len(board) == 1
    assert board.history() == ["pfilter", "dfilter"]


def test_str_shows_first_three_tasks_only(board):
    lines = str(board).splitlines()
    assert len(lines) == 3
    assert "'n': '4'" not in str(board)


def test_summary_counts_statuses_and_priorities(board):
    info = board.summary()
    assert info["count"] == 5
    assert info["statuses"] == {"open": 2, "done": 1, "fail": 2}
    assert info["priority_avg"] == 3.8
