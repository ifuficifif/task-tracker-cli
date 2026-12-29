"""Тесты класса TaskPipeline."""

import pytest

from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)
from tasktracker.pipeline import TaskPipeline


@pytest.fixture
def pipeline():
    return TaskPipeline([
        create_priority_filter(2),
        create_status_filter("fail"),
        create_deadline_filter(13),
    ])


def test_process_applies_filters_sequentially(pipeline, sample_tasks):
    result = pipeline.process(sample_tasks)
    assert [t["n"] for t in result] == ["3"]


def test_len_returns_number_of_filters(pipeline):
    assert len(pipeline) == 3


def test_iter_yields_filters_in_order(pipeline):
    assert [f.__name__ for f in pipeline] == ["pfilter", "sfilter", "dfilter"]
