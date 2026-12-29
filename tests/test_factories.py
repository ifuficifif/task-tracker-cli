"""Тесты фабрик фильтров (create_*_filter, create_pipeline)."""

import pytest

from tasktracker.factories import (
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)


def numbers(tasks):
    return [t["n"] for t in tasks]


@pytest.mark.parametrize("threshold, expected", [
    (1, ["1", "2", "3", "4", "5"]),
    (3, ["1", "3", "4", "5"]),   # граница: priority == 3 проходит
    (8, []),
])
def test_priority_filter_keeps_tasks_not_below_threshold(
        threshold, expected, sample_tasks):
    assert numbers(create_priority_filter(threshold)(sample_tasks)) == expected


def test_status_filter_keeps_only_matching_status(sample_tasks):
    assert numbers(create_status_filter("fail")(sample_tasks)) == ["3", "4"]


def test_deadline_filter_keeps_tasks_due_within_days(sample_tasks):
    result = create_deadline_filter(5)(sample_tasks)   # граница: 5 проходит
    assert numbers(result) == ["1", "2", "5"]


@pytest.mark.parametrize("factory, argument", [
    (create_priority_filter, 3),
    (create_status_filter, "open"),
    (create_deadline_filter, 5),
])
def test_filter_returns_empty_list_for_empty_input(factory, argument):
    assert factory(argument)([]) == []


def test_filters_with_different_parameters_work_independently(sample_tasks):
    low = create_priority_filter(1)
    high = create_priority_filter(7)
    assert len(high(sample_tasks)) == 1
    assert len(low(sample_tasks)) == 5   # первая фабрика не «запомнила» 7


def test_pipeline_applies_filters_in_given_order(sample_tasks):
    order = []

    def spy(name, filter_):
        def wrapper(tasks):
            order.append(name)
            return filter_(tasks)
        return wrapper

    line = create_pipeline([
        spy("priority", create_priority_filter(2)),
        spy("status", create_status_filter("fail")),
        spy("deadline", create_deadline_filter(13)),
    ])
    result = line(sample_tasks)
    assert order == ["priority", "status", "deadline"]
    assert numbers(result) == ["3"]
