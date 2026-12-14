# Отчёт по Л.Р.№ 10

Репозиторий: https://github.com/ifuficifif/task-tracker-cli

## Вариант и предметная область

Л.Р.№ 8, вариант 2 (Closure_2): задачи (Task Tracker).

## Обоснование формата входных данных

JSON: задача - словарь с полями разных типов, и JSON без сторонних
библиотек превращается в `list[dict]`.

## Таблица аргументов CLI

| Аргумент | Тип | По умолчанию | Описание |
|---|---|---|---|
| `-i`, `--input` | str | обязательный | путь к входному JSON-файлу |
| `-o`, `--output` | str | `data/output.json` | путь к выходному файлу |
| `-m`, `--mode` | `process` / `analyze` / `stats` | `process` | режим работы |
| `-v`, `--verbose` | флаг | выключен | подробный вывод шагов |
| `--min-priority` | int | не задан | приоритет не ниже N |
| `--status` | str | не задан | задачи с заданным статусом |
| `--days-left` | int | не задан | до дедлайна не более N дней |

## История коммитов

```
* ca72c38 (HEAD -> main) docs: add README with usage examples and argument reference
*   b689b59 chore: merge feature/cli into main
|\
| * 992e32b (feature/cli) test: add CLI tests for exit codes and log
| * 541e83e chore: add sample input data and usage examples
| * 2dd5240 feat: add CLI with argparse, error handling and logging
|/
*   8ec41b6 chore: merge feature/refactoring into main
|\
| * 596ba04 (feature/refactoring) test: add smoke tests for factories, decorators, analyzers and pipeline
| * 627534c refactor: split LR8 code into modular package
|/
* a5c8681 chore: initialize project with gitignore and license

```

## Результат тестов

```
$ python -m unittest discover tests -v
test_call_mutates_board_and_writes_history (test_analyzers.TestTaskBoard.test_call_mutates_board_and_writes_history) ... ok
test_empty_board (test_analyzers.TestTaskBoard.test_empty_board) ... ok
test_len (test_analyzers.TestTaskBoard.test_len) ... ok
test_str_shows_first_three_tasks (test_analyzers.TestTaskBoard.test_str_shows_first_three_tasks) ... ok
test_summary (test_analyzers.TestTaskBoard.test_summary) ... ok
test_summary_empty_board (test_analyzers.TestTaskBoard.test_summary_empty_board) ... ok
test_broken_json_gives_code_3 (test_cli.TestCli.test_broken_json_gives_code_3) ... ok
test_empty_file_warns_and_continues (test_cli.TestCli.test_empty_file_warns_and_continues) ... ok
test_input_is_directory (test_cli.TestCli.test_input_is_directory) ... ok
test_log_has_enough_formatted_records (test_cli.TestCli.test_log_has_enough_formatted_records) ... ok
test_missing_input_file (test_cli.TestCli.test_missing_input_file) ... ok
test_output_directory_is_created (test_cli.TestCli.test_output_directory_is_created) ... ok
test_stats_mode_prints_summary (test_cli.TestCli.test_stats_mode_prints_summary) ... ok
test_success_exit_code_and_output_file (test_cli.TestCli.test_success_exit_code_and_output_file) ... ok
test_wrong_structure_gives_code_3 (test_cli.TestCli.test_wrong_structure_gives_code_3) ... ok
test_count_calls (test_decorators.TestDecorators.test_count_calls) ... ok
test_log_calls_prints_and_returns (test_decorators.TestDecorators.test_log_calls_prints_and_returns) ... ok
test_retry_ignores_other_exception_types (test_decorators.TestDecorators.test_retry_ignores_other_exception_types) ... ok
test_retry_raises_last_exception (test_decorators.TestDecorators.test_retry_raises_last_exception) ... ok
test_retry_succeeds_after_failures (test_decorators.TestDecorators.test_retry_succeeds_after_failures) ... ok
test_deadline_filter (test_factories.TestFactories.test_deadline_filter) ... ok
test_empty_input (test_factories.TestFactories.test_empty_input) ... ok
test_pipeline_applies_filters_in_order (test_factories.TestFactories.test_pipeline_applies_filters_in_order) ... ok
test_priority_filter (test_factories.TestFactories.test_priority_filter) ... ok
test_status_filter (test_factories.TestFactories.test_status_filter) ... ok
test_empty_pipeline_returns_input (test_pipeline.TestTaskPipeline.test_empty_pipeline_returns_input) ... ok
test_len_and_iter (test_pipeline.TestTaskPipeline.test_len_and_iter) ... ok
test_process_logs_each_step (test_pipeline.TestTaskPipeline.test_process_logs_each_step) ... ok
test_process_quiet_mode_prints_nothing (test_pipeline.TestTaskPipeline.test_process_quiet_mode_prints_nothing) ... ok
test_process_result (test_pipeline.TestTaskPipeline.test_process_result) ... ok

----------------------------------------------------------------------
Ran 30 tests in 0.346s

OK
```

## Проверка негативных сценариев (шаг 3.4)

```
$ python main.py -i data/input.json -o data/output.json
Предупреждение: фильтры не заданы - возвращаю исходные данные
Результат сохранён: data/output.json (10 задач)
$ echo $?
0

$ python main.py -i missing.json
Ошибка: файл не найден: missing.json
$ echo $?
1

$ python main.py -i data/
Ошибка: указана папка, а не файл: data
$ echo $?
1

$ echo "" > data/empty.json
$ python main.py -i data/empty.json
Предупреждение: во входном файле нет задач: data/empty.json - продолжаю с пустыми данными
Предупреждение: фильтры не заданы - возвращаю исходные данные
Результат сохранён: data/output.json (0 задач)
$ echo $?
0

$ echo "{ битый json" > data/broken.json
$ python main.py -i data/broken.json
Ошибка: неверный формат файла data/broken.json: некорректный JSON: Expecting property name enclosed in double quotes (строка 1, столбец 3)
$ echo $?
3

$ python main.py -i data/input.json -o /root/out.json
Предупреждение: фильтры не заданы - возвращаю исходные данные
Ошибка: нет прав на запись: /root/out.json
$ echo $?
2
```

Сценарий «нет прав на запись» запускался от обычного пользователя
(от имени администратора запись в `/root` разрешена).

## Пример data/app.log

```
[2026-12-14 16:37:18] [INFO] Запуск tasktracker 1.0.0
[2026-12-14 16:37:18] [INFO] Аргументы: input=data/input.json, output=data/output.json, mode=process, verbose=False, min_priority=4, status=open, days_left=5
[2026-12-14 16:37:18] [INFO] Режим работы: process
[2026-12-14 16:37:18] [INFO] Загружен файл: data/input.json (637 символов, задач: 10)
[2026-12-14 16:37:18] [INFO] Применён фильтр pfilter: было 10, осталось 6
[2026-12-14 16:37:18] [INFO] Применён фильтр sfilter: было 6, осталось 3
[2026-12-14 16:37:18] [INFO] Применён фильтр dfilter: было 3, осталось 2
[2026-12-14 16:37:18] [INFO] Результат сохранён: data/output.json (2 задач)
[2026-12-14 16:37:18] [INFO] Завершено успешно
```
