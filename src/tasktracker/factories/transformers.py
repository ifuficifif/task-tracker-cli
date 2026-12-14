"""Фабрики замыканий, создающие параметризованные фильтры задач."""

from typing import Any, Callable

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


def create_priority_filter(min_priority: int) -> TaskFilter:
    """Возвращает фильтр задач с приоритетом не ниже min_priority."""

    def pfilter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task["priority"] >= min_priority]

    return pfilter


def create_status_filter(status: str) -> TaskFilter:
    """Возвращает фильтр задач с заданным статусом (open, done, ...)."""

    def sfilter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task["status"] == status]

    return sfilter


def create_deadline_filter(days_left: int) -> TaskFilter:
    """Возвращает фильтр задач, до дедлайна которых не более days_left дней."""

    def dfilter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task["days_left"] <= days_left]

    return dfilter


def create_pipeline(filters: list[TaskFilter]) -> TaskFilter:
    """Возвращает функцию, последовательно применяющую все фильтры."""

    def line(tasks: list[Task]) -> list[Task]:
        for filter_ in filters:
            tasks = filter_(tasks)
        return tasks

    return line
