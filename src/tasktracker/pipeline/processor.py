"""Класс-конвейер TaskPipeline: последовательное применение фильтров."""

import logging
from collections.abc import Iterator

from ..factories import Task, TaskFilter

logger = logging.getLogger(__name__)


class TaskPipeline:
    """Конвейер, применяющий список фильтров к задачам по очереди."""

    def __init__(self, filters: list[TaskFilter]) -> None:
        self.filters = list(filters)

    def __len__(self) -> int:
        """Количество фильтров в конвейере."""
        return len(self.filters)

    def __iter__(self) -> Iterator[TaskFilter]:
        """Итерация по фильтрам конвейера."""
        return iter(self.filters)

    def process(self, tasks: list[Task]) -> list[Task]:
        """Применяет все фильтры последовательно и возвращает результат.

        Каждый шаг пишется в журнал на уровне DEBUG: имя фильтра и
        сколько задач осталось. В консоли это видно только с флагом -v.
        """
        logger.debug("Конвейер: %d фильтров, задач на входе: %d",
                     len(self.filters), len(tasks))
        for x in self.filters:
            tasks = x(tasks)
            logger.debug("[%s] осталось: %d", x.__name__, len(tasks))
        return tasks
