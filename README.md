# task-tracker-cli

## 1. Название и описание

**task-tracker-cli** - консольная утилита для фильтрации и анализа списка
задач из JSON-файла. Фильтры (по приоритету, статусу и сроку) собираются в
конвейер, результат сохраняется в файл, а работа записывается в журнал.

Репозиторий: https://github.com/ifuficifif/task-tracker-cli

## 2. Вариант Л.Р.№ 8 и предметная область

Вариант 2 (Closure_2): **задачи (Task Tracker)**. Из Л.Р.№ 8 перенесены
четыре части: фабрики замыканий-фильтров, декораторы (`log_calls`,
`count_calls`, `retry`), класс `TaskBoard` и класс `TaskPipeline`.

## 3. Обоснование формата входных данных

Выбран JSON, потому что задача - это словарь с полями разных типов
(`priority`, `status`, `days_left`), а JSON напрямую превращается в
`list[dict]` стандартной библиотекой без внешних зависимостей.

## 4. Структура проекта

```
task-tracker-cli/
├── main.py                      # точка входа: argparse, чтение и запись файлов
├── pyproject.toml
├── requirements.txt
├── LICENSE
├── README.md
├── REPORT.md                    # отчёт ЛР 10
├── REPORT_DEBUGGING.md          # отчёт по отладке (ЛР 11)
├── REPORT_PROFILING.md          # отчёт по профилированию (ЛР 11)
├── REPORT_COVERAGE.md           # отчёт о покрытии кода (ЛР 12)
├── docs/coverage_html.png       # скриншот HTML-отчёта coverage
├── profiling.py                 # cProfile + timeit
├── .gitignore
├── data/
│   └── input.json               # пример входных данных
├── debug/
│   ├── closure_2_buggy.py       # исходный скрипт с 7 багами
│   ├── closure_2_fixed.py       # исправленная версия
│   └── sessions/                # командные файлы и протоколы pdb
├── examples/
│   └── demo_usage.sh            # примеры запуска
├── src/
│   └── tasktracker/
│       ├── __init__.py
│       ├── logger.py            # setup_logging(log_file, verbose)
│       ├── factories/           # фабрики-фильтры (задание 1)
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/          # декораторы (задание 2)
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/           # класс TaskBoard (задание 3)
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/            # класс TaskPipeline (задание 4)
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    ├── test_pipeline.py
    ├── conftest.py              # общие фикстуры
    ├── test_edge_cases.py
    ├── test_logger.py
    ├── test_closure_2_fixed.py
    └── test_cli.py
```

При запуске создаются `data/output.json` (результат) и `data/app.log`
(журнал). Они исключены из репозитория через `.gitignore`.

## 5. Установка и требования к Python

Нужен **Python 3.9 или новее**. Внешних библиотек нет, используется только
стандартная библиотека.

```bash
git clone https://github.com/ifuficifif/task-tracker-cli.git
cd task-tracker-cli
```

Установка не обязательна: `python main.py` и тесты запускаются сразу после
клонирования. Если нужно импортировать пакет из любого места
(`from tasktracker.factories import ...`), выполните `pip install -e .`
или запускайте с `PYTHONPATH=src`.

## 6. Примеры запуска

Все команды выполняются из корня проекта.

```bash
# справка по всем аргументам
python main.py --help

# режим process: фильтры по приоритету и статусу
python main.py -i data/input.json --mode process --min-priority 4 --status open

# режим process с подробным выводом (DEBUG: шаги каждого фильтра)
python main.py -i data/input.json -m process --min-priority 4 --status open --days-left 5 -v

# режим analyze: история применённых фильтров и размер доски
python main.py -i data/input.json -m analyze --min-priority 2 --status open

# режим stats: сводная статистика по задачам
python main.py -i data/input.json -m stats

# свой путь результата
python main.py -i data/input.json -o data/output.open.json --status open
```

Результат режимов `process` и `analyze` сохраняется в файл, указанный в
`--output` (по умолчанию `data/output.json`). Режим `stats` только выводит
статистику. Если ни один фильтр не задан, выводится предупреждение и
данные сохраняются без изменений.

## 7. Формат входного файла

JSON-массив задач. У каждой задачи должны быть поля `priority`, `status` и
`days_left`; поле `n` (номер) необязательное.

```json
[
  {"n": "1", "priority": 3, "status": "open", "days_left": 3},
  {"n": "2", "priority": 1, "status": "done", "days_left": 5},
  {"n": "3", "priority": 5, "status": "fail", "days_left": 13}
]
```

| Поле | Тип | Значение |
|---|---|---|
| `priority` | число | приоритет задачи (чем больше, тем важнее) |
| `status` | строка | статус: `open`, `done`, `fail` |
| `days_left` | число | сколько дней осталось до дедлайна |

## 8. Таблица аргументов CLI

| Аргумент | Тип | По умолчанию | Описание |
|---|---|---|---|
| `-i`, `--input` | str | обязательный | путь к входному JSON-файлу |
| `-o`, `--output` | str | `data/output.json` | путь к выходному файлу |
| `-m`, `--mode` | `process` / `analyze` / `stats` | `process` | режим работы |
| `-v`, `--verbose` | флаг | выключен | в консоль выводятся и сообщения уровня DEBUG (шаги фильтров) |
| `--min-priority` | int | не задан | оставить задачи с приоритетом не ниже N |
| `--status` | str | не задан | оставить задачи с заданным статусом |
| `--days-left` | int | не задан | оставить задачи, до дедлайна которых не более N дней |
| `--version` | флаг | - | показать версию |

Коды выхода:

| Код | Значение |
|---|---|
| 0 | успех (в том числе пустой входной файл - с предупреждением) |
| 1 | файл не найден, указана папка или нет прав на чтение |
| 2 | нет прав на запись результата или неверные аргументы командной строки |
| 3 | неверный формат входного файла (битый JSON, неверная структура) |

Журнал работы пишется в `data/app.log` в формате
`[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение` (уровни DEBUG, INFO, WARNING, ERROR), подробности в разделе «Логирование».

## 9. Тестирование

Тесты написаны на pytest (тесты на unittest из ЛР 10-11 pytest запускает сам).

```bash
pip install -r requirements.txt     # pytest и coverage (только для тестов)
pytest tests/ -v                    # все тесты (64)
pytest tests/test_factories.py -v   # только фабрики
```

| Файл | Что проверяет |
|---|---|
| `tests/test_factories.py` | фабрики фильтров, параметризация, граничные значения |
| `tests/test_decorators.py` | `log_calls`, `count_calls`, `retry`, `functools.wraps` |
| `tests/test_analyzers.py` | `TaskBoard`: `__len__`, `__call__`, `__str__`, `summary()` |
| `tests/test_pipeline.py` | `TaskPipeline`: `process()`, `__len__`, `__iter__` |
| `tests/test_edge_cases.py` | пустые данные, нет поля, битый файл, исключения, коды выхода |
| `tests/conftest.py` | общие фикстуры (`sample_tasks`, `tasks_file`, `isolated_log`) |

Тесты независимы: каждый получает свежие данные из фикстур, журнал CLI в тестах пишется
во временную папку.

## 9.1. Покрытие кода

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html          # откройте htmlcov/index.html в браузере
```

Результат: **84%** (292 строки, 46 не покрыты). Хуже всего покрыт `main.py` (70%):
режимы `analyze`/`stats` и ветки ошибок проверяют только subprocess-тесты, которые
coverage не видит. Полный вывод и анализ - `REPORT_COVERAGE.md`, скриншот HTML-отчёта -
`docs/coverage_html.png`.

## 10. Логирование

Все диагностические сообщения идут через стандартный модуль `logging`; `print()` в
`src/` не используется (`grep -r "print(" src/` ничего не находит). В `main.py` `print`
остался только для результата работы режимов `analyze` и `stats` - это вывод для пользователя.

Настройка находится в `src/tasktracker/logger.py`: `setup_logging(log_file, verbose)`.

| Куда | Уровень | Примечание |
|---|---|---|
| консоль (stderr) | INFO, а с `-v` DEBUG | |
| файл `data/app.log` | всегда DEBUG | режим дозаписи `"a"`, кодировка UTF-8 |

Формат строки: `[2026-12-26 23:09:54] [INFO] Запуск tasktracker 1.0.0`.
Если файл журнала недоступен, программа предупреждает и продолжает писать только в консоль.

Что и на каком уровне пишется:

- DEBUG - аргументы, режим, шаг каждого фильтра (`[pfilter] осталось: 6`), вызовы
  функций декоратором `@log_calls` (имя, аргументы, результат);
- INFO - запуск, загрузка файла, сохранение результата, завершение с кодом выхода
  (`Завершено успешно, код завершения: 0` или `Завершено с ошибкой, код завершения: N`);
- WARNING - пустой входной файл, не заданы фильтры, неудачная попытка `@retry`;
- ERROR - ошибки чтения, формата и записи (вместе с кодом выхода).

Пример (`python main.py -i data/input.json -m process --min-priority 4 --status open -v`):

```text
[2026-12-26 23:09:54] [INFO] Запуск tasktracker 1.0.0
[2026-12-26 23:09:54] [DEBUG] Режим работы: process
[2026-12-26 23:09:54] [INFO] Загружен файл: data/input.json (637 символов, задач: 10)
[2026-12-26 23:09:54] [DEBUG] Конвейер: 2 фильтров, задач на входе: 10
[2026-12-26 23:09:54] [DEBUG] [pfilter] осталось: 6
[2026-12-26 23:09:54] [DEBUG] [sfilter] осталось: 3
[2026-12-26 23:09:54] [INFO] Результат сохранён: data/output.json (3 задач)
[2026-12-26 23:09:54] [INFO] Завершено успешно, код завершения: 0
```

Без `-v` строки DEBUG в консоль не попадают, но остаются в `data/app.log`.
Файл журнала исключён из репозитория (`.gitignore`).

## 11. Отладка

Отладка выполнялась в IDE (PyCharm / VS Code): запуск скрипта в режиме Debug, точки останова
на строках из столбца «Где», пошаговое выполнение (Step Over - F10 в VS Code и F8 в PyCharm,
Step Into - F11 и F7), просмотр значений в окне Variables и выражений в окне Watch
(Evaluate Expression). `print` для поиска багов не добавлялся.

| № | Баг | Исправление |
|---|---|---|
| 1 | фильтр приоритета сравнивал `<=` вместо `>=` | `>=` |
| 2 | статус `"open "` с пробелом не совпадал с `"open"` | `.strip()` |
| 3 | `KeyError` для задачи без `days_left` | `t.get('days_left', float('inf'))` |
| 4 | фильтры конвейера шли в обратном порядке (`reversed`) | обход слева направо |
| 5 | `TaskBoard` хранил ссылку на внешний список | `list(tasks)` |
| 6 | история операций не пополнялась | `self._history.append(name)` |
| 7 | `return` внутри цикла в `TaskPipeline.process` | `return` после цикла |

Исправленный скрипт: `debug/closure_2_fixed.py`, автотесты: `tests/test_closure_2_fixed.py`.
Повторить любую сессию отладки:

```bash
python -m pdb debug/closure_2_buggy.py < debug/sessions/bug1_priority.cmd
```

Полный разбор (где, как проявился, как найден, как исправлен): `REPORT_DEBUGGING.md`.

## 12. Профилирование

```bash
python profiling.py --size 20000          # cProfile (топ-5) + timeit по трём режимам
python -m cProfile -s cumulative main.py -i data/input.json --mode process
```

Главные выводы (подробности и полный вывод - в `REPORT_PROFILING.md`, Python 3.13):

- на 20 000 задач все режимы укладываются в 21-27 мс (3.13); фильтры и `TaskPipeline`
  занимают около 5% времени;
- самая тяжёлая функция проекта по собственному времени - `validate_tasks`; ускорение
  примерно в 1.8-1.9 раза даёт упрощение цикла проверки;
- загрузка (`json.loads` + проверка) занимает около 15 мс из 21-27 мс, запись
  результата около 7 мс;
- файлы `*.prof` и `*.out` исключены из репозитория.

## 13. Автор, группа

Герасимов Вадим, группа ИТ-1.
