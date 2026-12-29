"""Тесты декораторов log_calls, count_calls, retry."""

import logging

import pytest

from tasktracker.decorators import count_calls, log_calls, retry


def test_log_calls_returns_result_and_logs_call(caplog):
    @log_calls
    def add(a, b):
        return a + b

    with caplog.at_level(logging.DEBUG, logger="tasktracker"):
        assert add(3, 5) == 8
    assert "add" in caplog.text
    assert "результат: 8" in caplog.text


def test_count_calls_counts_each_call():
    @count_calls
    def work():
        return 1

    work()
    work()
    assert work.call_count == 2


def test_count_calls_is_independent_for_different_functions():
    @count_calls
    def first():
        pass

    @count_calls
    def second():
        pass

    first()
    first()
    second()
    assert (first.call_count, second.call_count) == (2, 1)


def test_retry_succeeds_after_several_failures():
    attempts = []

    @retry(times=3)
    def flaky():
        attempts.append(1)
        if len(attempts) < 3:
            raise RuntimeError("ещё нет")
        return "ok"

    assert flaky() == "ok"
    assert len(attempts) == 3


def test_retry_raises_last_error_after_all_attempts_fail():
    attempts = []

    @retry(times=2)
    def always_fails():
        attempts.append(1)
        raise OSError(f"сбой {len(attempts)}")

    with pytest.raises(OSError, match="сбой 2"):
        always_fails()
    assert len(attempts) == 2


@pytest.mark.parametrize("decorator", [log_calls, count_calls, retry(times=2)])
def test_decorators_preserve_function_metadata(decorator):
    def original(x):
        """Документация функции."""
        return x

    wrapped = decorator(original)
    assert wrapped.__name__ == "original"
    assert wrapped.__doc__ == "Документация функции."
