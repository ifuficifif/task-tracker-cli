"""Декораторы для функций обработки задач."""

import functools
from typing import Any, Callable


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Выводит в консоль имя функции, аргументы и результат каждого вызова."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        print(f"функция:{func.__name__},аргументы:{args, kwargs}",
              f"результат:{result}")
        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы функции, счётчик доступен как атрибут call_count."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


Decorator = Callable[[Callable[..., Any]], Callable[..., Any]]


def retry(times: int = 3,
          exceptions: tuple[type[BaseException], ...] = (Exception,)
          ) -> Decorator:
    """Повторяет вызов до times раз при исключениях типов exceptions.

    По умолчанию повторяет при любом Exception, как в ЛР 8. Если все
    попытки неудачны, пробрасывает последнее исключение.
    """

    def decorater(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            error = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    error = e
            raise error

        return wrapper

    return decorater
