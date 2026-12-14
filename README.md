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
├── .gitignore
├── data/
│   └── input.json               # пример входных данных
├── examples/
│   └── demo_usage.sh            # примеры запуска
├── src/
│   └── tasktracker/
│       ├── __init__.py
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

# режим process с подробным выводом промежуточных результатов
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
| `-v`, `--verbose` | флаг | выключен | подробный вывод шагов |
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
`[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение` (уровни INFO, WARNING, ERROR).

## 9. Как запустить тесты

```bash
python -m unittest discover tests -v
```

Тестов 30, внешних библиотек не требуется.

## 10. Автор, группа

Герасимов Вадим, группа ИТ-1.
