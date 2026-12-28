"""Декораторы для функций обработки задач."""

import functools
import logging
from typing import Any, Callable

logger = logging.getLogger(__name__)


def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Пишет в журнал (DEBUG) имя функции, аргументы и результат вызова."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            result = func(*args, **kwargs)
        except Exception as error:
            logger.debug("функция: %s завершилась ошибкой: %r",
                         func.__name__, error)
            raise
        logger.debug("функция: %s, аргументы: %s, результат: %s",
                     func.__name__, (args, kwargs), result)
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

    По умолчанию повторяет при любом Exception, как в ЛР 8. Каждая
    неудачная попытка пишется в журнал (WARNING). Если все попытки
    неудачны, пробрасывает последнее исключение.
    """

    def decorater(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    error = e
                    logger.warning("функция: %s, попытка %d из %d "
                                   "не удалась: %r",
                                   func.__name__, attempt, times, e)
            raise error

        return wrapper

    return decorater
