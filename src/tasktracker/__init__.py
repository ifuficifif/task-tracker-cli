"""tasktracker - пакет для обработки задач (Task Tracker)."""

__version__ = "1.0.0"

from .analyzers import TaskBoard
from .decorators import count_calls, log_calls, retry
from .factories import (
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)
from .pipeline import TaskPipeline

__all__ = [
    "TaskBoard",
    "TaskPipeline",
    "count_calls",
    "create_deadline_filter",
    "create_pipeline",
    "create_priority_filter",
    "create_status_filter",
    "log_calls",
    "retry",
    "__version__",
]
