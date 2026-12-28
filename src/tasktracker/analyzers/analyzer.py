"""Класс-анализатор TaskBoard: доска задач с историей применённых фильтров."""

import logging
from typing import Any

from ..factories import Task, TaskFilter

logger = logging.getLogger(__name__)


class TaskBoard:
    """Доска задач: хранит задачи и применяет к ним фильтры.

    Ведёт себя как список задач благодаря магическим методам.
    """

    def __init__(self, _tasks: list[Task]) -> None:
        self._tasks = _tasks
        self._history: list[str] = []

    def __len__(self) -> int:
        """Количество задач на доске."""
        return len(self._tasks)

    def __str__(self) -> str:
        """Первые три задачи, каждая с новой строки."""
        taskz = []
        for x in self._tasks[:3]:
            taskz.append(str(x))
        return "\n".join(taskz)

    def __call__(self, filter_func: TaskFilter) -> list[Task]:
        """Применяет фильтр к доске, мутирует её и пишет имя в историю."""
        self._tasks = filter_func(self._tasks)
        self._history.append(filter_func.__name__)
        logger.debug("[%s] осталось: %d", filter_func.__name__,
                     len(self._tasks))
        return self._tasks

    def history(self) -> list[str]:
        """Возвращает список имён применённых фильтров."""
        return self._history

    def summary(self) -> dict[str, Any]:
        """Сводная статистика по задачам на доске.

        Возвращает количество, число задач по статусам, диапазон и
        средний приоритет, диапазон оставшихся дней.
        """
        tasks = self._tasks
        statuses: dict[str, int] = {}
        for task in tasks:
            statuses[task["status"]] = statuses.get(task["status"], 0) + 1
        priorities = [task["priority"] for task in tasks]
        days = [task["days_left"] for task in tasks]
        average = None
        if priorities:
            average = round(sum(priorities) / len(priorities), 2)
        return {
            "count": len(tasks),
            "statuses": statuses,
            "priority_min": min(priorities, default=None),
            "priority_max": max(priorities, default=None),
            "priority_avg": average,
            "days_left_min": min(days, default=None),
            "days_left_max": max(days, default=None),
        }
