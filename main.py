"""CLI-утилита для фильтрации и анализа задач (Task Tracker).

Точка входа: разбирает аргументы, читает файл, собирает конвейер из
фабрик пакета tasktracker, вызывает его классы и сохраняет результат.

Коды выхода: 0 - успех, 1 - ошибка чтения входного файла,
2 - ошибка записи, 3 - неверный формат входных данных.
"""

import argparse
import functools
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# чтобы утилита запускалась сразу после git clone, без установки пакета
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from tasktracker import (  # noqa: E402
    TaskBoard,
    TaskPipeline,
    __version__,
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)
from tasktracker.factories import Task, TaskFilter  # noqa: E402

DEFAULT_OUTPUT = "data/output.json"
LOG_PATH = Path(__file__).resolve().parent / "data" / "app.log"

EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3

# обязательные поля задачи и допустимые типы их значений
REQUIRED_FIELDS = {
    "priority": (int, float),
    "status": (str,),
    "days_left": (int, float),
}

EPILOG = """примеры:
  python main.py -i data/input.json --mode process --min-priority 3
  python main.py -i data/input.json -m process --status open --days-left 5 -v
  python main.py -i data/input.json -m analyze --min-priority 2 --status open
  python main.py -i data/input.json -m stats

коды выхода: 0 - успех, 1 - ошибка чтения файла, 2 - ошибка записи,
3 - неверный формат данных
"""

_log_state = {"warned": False}


class DataFormatError(ValueError):
    """Входной файл имеет неверный формат или структуру."""


def write_log(level: str, message: str) -> None:
    """Дописывает строку в журнал: [YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение.

    Если журнал недоступен для записи, утилита продолжает работу и один
    раз сообщает об этом в stderr.
    """
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as file:
            file.write(f"[{stamp}] [{level}] {message}\n")
    except OSError as error:
        if not _log_state["warned"]:
            _log_state["warned"] = True
            print(f"Предупреждение: журнал недоступен: {error}",
                  file=sys.stderr)


def warn(message: str) -> None:
    """Выводит предупреждение в stderr и пишет его в журнал."""
    print(f"Предупреждение: {message}", file=sys.stderr)
    write_log("WARNING", message)


def fail(message: str, code: int) -> int:
    """Сообщает об ошибке (stderr и журнал) и возвращает код выхода."""
    print(f"Ошибка: {message}", file=sys.stderr)
    write_log("ERROR", message)
    write_log("INFO", f"Завершено с кодом {code}")
    return code


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Фильтрация и анализ списка задач из JSON-файла.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-i", "--input", type=str, required=True,
        help="путь к входному JSON-файлу со списком задач",
    )
    parser.add_argument(
        "-o", "--output", type=str, default=DEFAULT_OUTPUT,
        help="путь к выходному файлу (по умолчанию: %(default)s)",
    )
    parser.add_argument(
        "-m", "--mode", type=str, choices=list(MODES), default="process",
        help="режим работы: process - применить фильтры и сохранить, "
             "analyze - применить фильтры через TaskBoard и показать "
             "историю, stats - сводная статистика (по умолчанию: "
             "%(default)s)",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="подробный вывод: промежуточные результаты каждого фильтра",
    )
    parser.add_argument(
        "--min-priority", type=int, default=None,
        help="оставить задачи с приоритетом не ниже заданного "
             "(например, 3)",
    )
    parser.add_argument(
        "--status", type=str, default=None,
        help="оставить задачи с заданным статусом (open, done, fail)",
    )
    parser.add_argument(
        "--days-left", type=int, default=None,
        help="оставить задачи, до дедлайна которых не более N дней",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}",
    )
    return parser.parse_args(argv)


def validate_tasks(raw: Any) -> list[Task]:
    """Проверяет структуру данных: список задач с нужными полями."""
    if not isinstance(raw, list):
        raise DataFormatError("ожидался список задач (JSON-массив)")
    for number, task in enumerate(raw, start=1):
        if not isinstance(task, dict):
            raise DataFormatError(f"задача №{number} не является объектом")
        for field, types in REQUIRED_FIELDS.items():
            if field not in task:
                raise DataFormatError(
                    f"в задаче №{number} нет поля '{field}'")
            value = task[field]
            if isinstance(value, bool) or not isinstance(value, types):
                raise DataFormatError(
                    f"в задаче №{number} поле '{field}' имеет неверный тип")
    return raw


def load_data(path: Path) -> tuple[list[Task], int]:
    """Читает список задач из JSON-файла.

    Возвращает задачи и размер файла в символах. Пустой файл даёт пустой
    список. Ошибки файловой системы пробрасываются, ошибки формата
    приходят как DataFormatError.
    """
    if not path.exists():
        raise FileNotFoundError(path)
    if path.is_dir():
        raise IsADirectoryError(path)
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise DataFormatError(
            f"файл не в кодировке UTF-8 ({error.reason})") from error
    if not text.strip():
        return [], len(text)
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as error:
        raise DataFormatError(
            f"некорректный JSON: {error.msg} "
            f"(строка {error.lineno}, столбец {error.colno})") from error
    return validate_tasks(raw), len(text)


def save_data(path: Path, data: list[Task]) -> None:
    """Сохраняет список задач в JSON-файл, создавая папки при нужде."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    path.write_text(text, encoding="utf-8")


def with_logging(filter_: TaskFilter) -> TaskFilter:
    """Оборачивает фильтр: после применения пишет в журнал объём данных."""

    @functools.wraps(filter_)
    def wrapper(tasks: list[Task]) -> list[Task]:
        result = filter_(tasks)
        write_log("INFO", f"Применён фильтр {filter_.__name__}: "
                          f"было {len(tasks)}, осталось {len(result)}")
        return result

    return wrapper


def build_filters(args: argparse.Namespace) -> list[TaskFilter]:
    """Собирает фильтры из фабрик по заданным пользователем аргументам."""
    filters: list[TaskFilter] = []
    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))
    if args.status is not None:
        filters.append(create_status_filter(args.status))
    if args.days_left is not None:
        filters.append(create_deadline_filter(args.days_left))
    return [with_logging(filter_) for filter_ in filters]


def mode_process(data: list[Task],
                 args: argparse.Namespace) -> list[Task]:
    """Прогоняет данные через конвейер фильтров (TaskPipeline)."""
    filters = build_filters(args)
    if not filters:
        warn("фильтры не заданы - возвращаю исходные данные")
        return data
    return TaskPipeline(filters).process(data, verbose=args.verbose)


def mode_analyze(data: list[Task],
                 args: argparse.Namespace) -> list[Task]:
    """Применяет фильтры через TaskBoard и показывает историю и размер."""
    filters = build_filters(args)
    board = TaskBoard(data)
    result = data
    if not filters:
        warn("фильтры не заданы - возвращаю исходные данные")
    for filter_ in filters:
        result = board(filter_)
        if args.verbose:
            print(f"после {filter_.__name__}: {len(board)} задач")
    write_log("INFO", f"История операций: {board.history()}")
    print("История операций:", board.history())
    print("Размер доски:", len(board))
    print("Первые задачи:")
    print(board)
    return result


def mode_stats(data: list[Task],
               args: argparse.Namespace) -> None:
    """Выводит сводную статистику по задачам."""
    info = TaskBoard(data).summary()
    write_log("INFO", f"Статистика рассчитана для {info['count']} задач")
    print("Количество задач:", info["count"])
    print("По статусам:", info["statuses"])
    print("Приоритет (мин / макс / средний):",
          info["priority_min"], "/", info["priority_max"], "/",
          info["priority_avg"])
    print("Дней до дедлайна (мин / макс):",
          info["days_left_min"], "/", info["days_left_max"])


MODES = {
    "process": mode_process,
    "analyze": mode_analyze,
    "stats": mode_stats,
}


def main(argv: Optional[list[str]] = None) -> int:
    """Точка входа: связывает все части и возвращает код выхода."""
    args = parse_args(argv)
    write_log("INFO", f"Запуск tasktracker {__version__}")
    write_log("INFO", "Аргументы: " + ", ".join(
        f"{key}={value}" for key, value in vars(args).items()))
    write_log("INFO", f"Режим работы: {args.mode}")

    input_path = Path(args.input)
    try:
        data, size = load_data(input_path)
    except FileNotFoundError:
        return fail(f"файл не найден: {input_path}", EXIT_INPUT_ERROR)
    except IsADirectoryError:
        return fail(f"указана папка, а не файл: {input_path}",
                    EXIT_INPUT_ERROR)
    except PermissionError:
        return fail(f"нет прав на чтение файла: {input_path}",
                    EXIT_INPUT_ERROR)
    except DataFormatError as error:
        return fail(f"неверный формат файла {input_path}: {error}",
                    EXIT_FORMAT_ERROR)
    except OSError as error:
        return fail(f"не удалось прочитать файл {input_path}: {error}",
                    EXIT_INPUT_ERROR)

    write_log("INFO", f"Загружен файл: {input_path} ({size} символов, "
                      f"задач: {len(data)})")
    if args.verbose:
        print(f"Загружено задач: {len(data)} из {input_path}")
    if not data:
        warn(f"во входном файле нет задач: {input_path} - "
             "продолжаю с пустыми данными")

    result = MODES[args.mode](data, args)

    if result is not None:
        output_path = Path(args.output)
        try:
            save_data(output_path, result)
        except PermissionError:
            return fail(f"нет прав на запись: {output_path}",
                        EXIT_WRITE_ERROR)
        except OSError as error:
            return fail(f"не удалось записать файл {output_path}: {error}",
                        EXIT_WRITE_ERROR)
        write_log("INFO", f"Результат сохранён: {output_path} "
                          f"({len(result)} задач)")
        print(f"Результат сохранён: {output_path} ({len(result)} задач)")

    write_log("INFO", "Завершено успешно")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
