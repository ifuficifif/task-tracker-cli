# Отчёт о покрытии кода (ЛР 12)

Проект: task-tracker-cli (вариант Closure_2, пакет `tasktracker`). Инструменты: pytest 9.1.1,
coverage 7.18.1, Python 3.13.

## Команды

```bash
pip install -r requirements.txt
pytest tests/ -v
coverage run -m pytest tests/ -v
coverage report
coverage html          # откройте htmlcov/index.html
```

Настройки coverage лежат в `pyproject.toml`: измеряется весь проект (`main.py` и
`src/tasktracker`), без самих тестов, `debug/` и `profiling.py`.

## Результат: покрытие 84% (требовалось >= 70%)

```text
Name                                        Stmts   Miss  Cover   Missing
-------------------------------------------------------------------------
main.py                                       142     43    70%   122, 144, 147-148, 151, 174, 176, 185-186, 193-206, 212-219, 244-254, 260, 269-273, 283
src/tasktracker/__init__.py                     6      0   100%
src/tasktracker/analyzers/__init__.py           2      0   100%
src/tasktracker/analyzers/analyzer.py          33      0   100%
src/tasktracker/decorators/__init__.py          2      0   100%
src/tasktracker/decorators/tools.py            37      3    92%   17-20
src/tasktracker/factories/__init__.py           2      0   100%
src/tasktracker/factories/transformers.py      21      0   100%
src/tasktracker/logger.py                      28      0   100%
src/tasktracker/pipeline/__init__.py            2      0   100%
src/tasktracker/pipeline/processor.py          17      0   100%
-------------------------------------------------------------------------
TOTAL                                         292     46    84%
```

`pytest tests/ -v`: **64 passed** (из них 36 - новые pytest-тесты ЛР 12, остальные - тесты
ЛР 10-11 на unittest, pytest запускает их сам). Тесты проходят и в обратном порядке файлов,
и по одному файлу, то есть от порядка запуска не зависят.
Скриншот HTML-отчёта: `docs/coverage_html.png`.

## Анализ: какие модули покрыты хуже всего и почему

| Модуль | Покрытие | Комментарий |
|---|---|---|
| `main.py` | 70% | Больше всего непокрытых строк (43). Не выполнены в тестах: режимы `analyze` и `stats` (строки 193-219), ветки ошибок чтения и записи (`PermissionError`, `OSError`, строки 244-273) и `sys.exit(main())` (строка 283). Эти сценарии проверяют subprocess-тесты в `tests/test_cli.py`, но coverage дочерние процессы не измеряет, поэтому в отчёте их нет. |
| `decorators/tools.py` | 92% | Не выполнены строки 17-20 - ветка `log_calls`, где декорируемая функция бросает исключение (запись в журнал и повторный `raise`). |
| остальные модули `src/tasktracker` | 100% | Фабрики, `TaskBoard`, `TaskPipeline` и `logger.py` выполняются полностью. |

Чтобы поднять покрытие `main.py`, достаточно добавить тесты режимов `analyze` и `stats`
и ошибок записи через `monkeypatch` и `capsys` (в рамках требований ЛР они не нужны).

## Что проверяют тесты

| Файл | Тестов (с параметрами) | Что покрывает |
|---|---|---|
| `test_factories.py` | 10 | три фабрики, граничное значение, пустой вход, независимость двух фильтров, порядок в `create_pipeline` |
| `test_decorators.py` | 8 | `log_calls`, `count_calls` (счётчик и независимость), `retry` (успех после сбоев, проброс исключения), метаданные `functools.wraps` |
| `test_analyzers.py` | 4 | `__len__`, `__call__` с историей, `__str__`, `summary()` |
| `test_pipeline.py` | 3 | `process()`, `__len__`, `__iter__` |
| `test_edge_cases.py` | 11 | пустые данные, один элемент, никто не проходит, отсутствующее поле, нет файла, битый JSON, неверная структура, коды выхода CLI |
| `test_logger.py`, `test_cli.py`, `test_closure_2_fixed.py` | 28 | тесты ЛР 10-11 (unittest) |

Фикстуры (`tests/conftest.py`): `sample_tasks`, `tasks_file`, `isolated_log` (журнал CLI уходит
во временную папку, а не в `data/app.log`) и встроенные `tmp_path`, `caplog`, `monkeypatch`.
Параметризация (`@pytest.mark.parametrize`) используется в `test_factories.py`,
`test_decorators.py` и `test_edge_cases.py`.

## Приложение: вывод `pytest tests/ -v`

```text
tests/test_analyzers.py::test_len_returns_number_of_tasks PASSED
tests/test_analyzers.py::test_call_applies_filter_and_updates_history PASSED
tests/test_analyzers.py::test_str_shows_first_three_tasks_only PASSED
tests/test_analyzers.py::test_summary_counts_statuses_and_priorities PASSED
tests/test_cli.py::TestCli::test_broken_json_gives_code_3 PASSED
tests/test_cli.py::TestCli::test_debug_goes_to_file_even_without_verbose PASSED
tests/test_cli.py::TestCli::test_empty_file_warns_and_continues PASSED
tests/test_cli.py::TestCli::test_input_is_directory PASSED
tests/test_cli.py::TestCli::test_log_has_enough_formatted_records PASSED
tests/test_cli.py::TestCli::test_missing_input_file PASSED
tests/test_cli.py::TestCli::test_output_directory_is_created PASSED
tests/test_cli.py::TestCli::test_stats_mode_prints_summary PASSED
tests/test_cli.py::TestCli::test_success_exit_code_and_output_file PASSED
tests/test_cli.py::TestCli::test_verbose_flag_controls_console_debug PASSED
tests/test_cli.py::TestCli::test_wrong_structure_gives_code_3 PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug1_priority_is_at_least PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug2_status_ignores_spaces PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug3_missing_deadline_does_not_crash PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug4_pipeline_runs_left_to_right PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug5_board_copies_list PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug6_history_is_recorded PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug7_empty_pipeline_returns_copy PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_bug7_process_applies_all_filters_and_returns PASSED
tests/test_closure_2_fixed.py::TestClosure2Fixed::test_combined_pipeline PASSED
tests/test_decorators.py::test_log_calls_returns_result_and_logs_call PASSED
tests/test_decorators.py::test_count_calls_counts_each_call PASSED
tests/test_decorators.py::test_count_calls_is_independent_for_different_functions PASSED
tests/test_decorators.py::test_retry_succeeds_after_several_failures PASSED
tests/test_decorators.py::test_retry_raises_last_error_after_all_attempts_fail PASSED
tests/test_decorators.py::test_decorators_preserve_function_metadata[log_calls] PASSED
tests/test_decorators.py::test_decorators_preserve_function_metadata[count_calls] PASSED
tests/test_decorators.py::test_decorators_preserve_function_metadata[decorater] PASSED
tests/test_edge_cases.py::test_empty_data_gives_empty_result_without_errors PASSED
tests/test_edge_cases.py::test_single_task_passes_on_boundary_value PASSED
tests/test_edge_cases.py::test_no_task_passes_filter_result_is_empty PASSED
tests/test_edge_cases.py::test_filter_raises_key_error_when_field_is_missing PASSED
tests/test_edge_cases.py::test_load_data_raises_file_not_found_for_missing_file PASSED
tests/test_edge_cases.py::test_load_data_raises_format_error_for_broken_json PASSED
tests/test_edge_cases.py::test_validate_tasks_rejects_invalid_structure[raw0] PASSED
tests/test_edge_cases.py::test_validate_tasks_rejects_invalid_structure[raw1] PASSED
tests/test_edge_cases.py::test_validate_tasks_rejects_invalid_structure[raw2] PASSED
tests/test_edge_cases.py::test_cli_returns_1_for_missing_input PASSED
tests/test_edge_cases.py::test_cli_returns_0_and_saves_result PASSED
tests/test_factories.py::test_priority_filter_keeps_tasks_not_below_threshold[1-expected0] PASSED
tests/test_factories.py::test_priority_filter_keeps_tasks_not_below_threshold[3-expected1] PASSED
tests/test_factories.py::test_priority_filter_keeps_tasks_not_below_threshold[8-expected2] PASSED
tests/test_factories.py::test_status_filter_keeps_only_matching_status PASSED
tests/test_factories.py::test_deadline_filter_keeps_tasks_due_within_days PASSED
tests/test_factories.py::test_filter_returns_empty_list_for_empty_input[create_priority_filter-3] PASSED
tests/test_factories.py::test_filter_returns_empty_list_for_empty_input[create_status_filter-open] PASSED
tests/test_factories.py::test_filter_returns_empty_list_for_empty_input[create_deadline_filter-5] PASSED
tests/test_factories.py::test_filters_with_different_parameters_work_independently PASSED
tests/test_factories.py::test_pipeline_applies_filters_in_given_order PASSED
tests/test_logger.py::TestSetupLogging::test_all_four_levels_are_written_in_format PASSED
tests/test_logger.py::TestSetupLogging::test_console_level_debug_with_verbose PASSED
tests/test_logger.py::TestSetupLogging::test_console_level_info_without_verbose PASSED
tests/test_logger.py::TestSetupLogging::test_creates_log_file_and_parent_folders PASSED
tests/test_logger.py::TestSetupLogging::test_file_receives_debug_even_without_verbose PASSED
tests/test_logger.py::TestSetupLogging::test_log_file_is_appended_not_overwritten PASSED
tests/test_logger.py::TestSetupLogging::test_repeated_setup_does_not_duplicate_handlers PASSED
tests/test_logger.py::TestSetupLogging::test_unavailable_log_file_falls_back_to_console PASSED
tests/test_pipeline.py::test_process_applies_filters_sequentially PASSED
tests/test_pipeline.py::test_len_returns_number_of_filters PASSED
tests/test_pipeline.py::test_iter_yields_filters_in_order PASSED
============================== 64 passed in 0.97s ==============================
```
