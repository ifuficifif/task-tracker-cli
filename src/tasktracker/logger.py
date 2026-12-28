"""Настройка логирования проекта."""

import logging
from pathlib import Path

LOGGER_NAME = "tasktracker"
LOG_FORMAT = "[%(asctime)s] [%(levelname)s] %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает логирование в консоль и файл.

    Args:
        log_file: путь к файлу лога (дозапись, папки создаются).
        verbose: если True - уровень DEBUG в консоли, иначе INFO.

    Returns:
        Настроенный логгер пакета.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)

    # повторный вызов не должен дублировать обработчики
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    # уровень для консоли
    console_level = logging.DEBUG if verbose else logging.INFO

    # форматтер
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # обработчик для консоли
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # обработчик для файла
    try:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="a",
                                           encoding="utf-8")
    except OSError as error:
        # без журнала утилита продолжает работать, пишет только в консоль
        logger.warning("журнал недоступен, пишу только в консоль: %s", error)
        return logger
    file_handler.setLevel(logging.DEBUG)  # в файл пишем всё
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
