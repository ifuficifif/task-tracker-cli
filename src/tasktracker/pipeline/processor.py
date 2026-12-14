"""Класс-конвейер TaskPipeline: последовательное применение фильтров."""

from collections.abc import Iterator

from ..factories import Task, TaskFilter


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

    def process(self, tasks: list[Task],
                verbose: bool = True) -> list[Task]:
        """Применяет все фильтры последовательно и возвращает результат.

        На каждом шаге выводит имя фильтра и промежуточный результат
        (если verbose=True, по умолчанию как в ЛР 8).
        """
        for x in self.filters:
            tasks = x(tasks)
            if verbose:
                print("\n", "фильтр:", x.__name__)
                print("\n", "промежуточный результат:", tasks)
                print("-" * 60)
        return tasks
