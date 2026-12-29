"""Граничные случаи и обработка исключений."""

import pytest

import main as cli
from tasktracker.factories import create_priority_filter, create_status_filter


def test_empty_data_gives_empty_result_without_errors():
    assert create_priority_filter(1)([]) == []


def test_single_task_passes_on_boundary_value():
    one = [{"n": "1", "priority": 5, "status": "open", "days_left": 1}]
    assert len(create_priority_filter(5)(one)) == 1


def test_no_task_passes_filter_result_is_empty(sample_tasks):
    assert create_status_filter("archived")(sample_tasks) == []


def test_filter_raises_key_error_when_field_is_missing():
    broken = [{"n": "1", "status": "open", "days_left": 1}]
    with pytest.raises(KeyError, match="priority"):
        create_priority_filter(1)(broken)


def test_load_data_raises_file_not_found_for_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        cli.load_data(tmp_path / "nope.json")


def test_load_data_raises_format_error_for_broken_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{ битый json", encoding="utf-8")
    with pytest.raises(cli.DataFormatError, match="некорректный JSON"):
        cli.load_data(path)


@pytest.mark.parametrize("raw", [
    {"priority": 1},                                         # не список
    [{"priority": 1, "status": "open"}],                     # нет поля
    [{"priority": "5", "status": "open", "days_left": 1}],   # неверный тип
])
def test_validate_tasks_rejects_invalid_structure(raw):
    with pytest.raises(cli.DataFormatError):
        cli.validate_tasks(raw)


def test_cli_returns_1_for_missing_input(tmp_path, isolated_log):
    code = cli.main(["-i", str(tmp_path / "nope.json"),
                     "-o", str(tmp_path / "out.json")])
    assert code == 1


def test_cli_returns_0_and_saves_result(tasks_file, tmp_path, isolated_log):
    out = tmp_path / "out.json"
    code = cli.main(["-i", str(tasks_file), "-o", str(out),
                     "--min-priority", "5"])
    assert code == 0
    assert out.exists()


def test_cli_logs_exit_code_on_error(tmp_path, isolated_log, caplog):
    with caplog.at_level("INFO"):
        cli.main(["-i", str(tmp_path / "nope.json"),
                  "-o", str(tmp_path / "out.json")])
    assert "код завершения: 1" in caplog.text


def test_cli_logs_exit_code_on_success(tasks_file, tmp_path, isolated_log,
                                       caplog):
    with caplog.at_level("INFO"):
        cli.main(["-i", str(tasks_file), "-o", str(tmp_path / "out.json")])
    assert "код завершения: 0" in caplog.text
