"""Тесты граничных случаев, логирования и CLI-интерфейса main.py."""

import json
import logging

import pytest

import main as cli_main
from financecli.analyzers import FinanceTracker
from financecli.factories import (
    create_amount_filter,
    create_category_filter,
    create_date_range_filter,
)
from financecli.logger import setup_logging
from financecli.pipeline import FinancePipeline


def test_empty_inputs_for_factories_tracker_and_pipeline():
    assert create_category_filter("продукты")([]) == []
    assert create_amount_filter(100.0)([]) == []
    assert create_date_range_filter("2026-01-01", "2026-12-31")([]) == []

    tracker = FinanceTracker([])
    assert len(tracker) == 0
    assert tracker.balance() == 0.0
    assert tracker.average_expense() == 0.0
    assert "нет транзакций" in str(tracker)
    assert "транзакции отсутствуют" in tracker.format_stats()

    pipeline = FinancePipeline([])
    assert len(pipeline) == 0
    assert "пустой конвейер" in str(pipeline)
    assert pipeline.process([]) == []


def test_average_expense_without_expenses_avoids_zero_division():
    income_only = [
        {"amount": 50000.0, "category": "зарплата", "date": "2026-11-05", "type": "income"}
    ]
    tracker = FinanceTracker(income_only)
    assert tracker.total_expense() == 0.0
    assert tracker.average_expense() == 0.0
    assert "Расходы по категориям: отсутствуют" in tracker.format_stats()


def test_missing_keys_in_transactions_do_not_crash_filters():
    partial = [{"amount": 100.0}]
    assert create_category_filter("продукты")(partial) == []
    assert create_date_range_filter("2026-01-01", "2026-12-31")(partial) == []


def test_from_json_and_from_csv_error_cases(tmp_path):
    with pytest.raises(FileNotFoundError):
        FinanceTracker.from_json(tmp_path / "missing.json")

    with pytest.raises(IsADirectoryError):
        FinanceTracker.from_file(tmp_path)

    unsupported = tmp_path / "notes.txt"
    unsupported.write_text("hello", encoding="utf-8")
    with pytest.raises(ValueError, match="Неподдерживаемый формат"):
        FinanceTracker.from_file(unsupported)

    empty_json = tmp_path / "empty.json"
    empty_json.write_text("   ", encoding="utf-8")
    assert len(FinanceTracker.from_json(empty_json)) == 0

    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    assert len(FinanceTracker.from_csv(empty_csv)) == 0

    bad_structure = tmp_path / "dict.json"
    bad_structure.write_text('{"amount": 100}', encoding="utf-8")
    with pytest.raises(ValueError, match="JSON-массив"):
        FinanceTracker.from_json(bad_structure)

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("amount,category\n100,еда\n", encoding="utf-8")
    with pytest.raises(ValueError, match="обязательные столбцы"):
        FinanceTracker.from_csv(bad_csv)

    bad_record = tmp_path / "bad_rec.json"
    bad_record.write_text(
        json.dumps([{"amount": -50, "category": "еда", "date": "2026-11-01", "type": "expense"}]),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="отрицательной"):
        FinanceTracker.from_json(bad_record)

    bad_type = tmp_path / "bad_type.json"
    bad_type.write_text(
        json.dumps([{"amount": 50, "category": "еда", "date": "2026-11-01", "type": "gift"}]),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="некорректный тип"):
        FinanceTracker.from_json(bad_type)


def test_setup_logging_writes_to_file_in_append_mode(tmp_path):
    log_path = tmp_path / "logs" / "app.log"
    log = setup_logging(log_path, verbose=True)
    log.debug("Первое отладочное сообщение")
    log.info("Информационное сообщение")

    # Повторная инициализация не должна перезаписывать файл (mode="a")
    log = setup_logging(log_path, verbose=False)
    log.warning("Предупреждение после перезапуска")

    for handler in list(log.handlers):
        handler.flush()
        handler.close()
        log.removeHandler(handler)

    content = log_path.read_text(encoding="utf-8")
    assert "Первое отладочное сообщение" in content
    assert "Предупреждение после перезапуска" in content


def test_cli_main_modes_and_exit_codes(tmp_path, monkeypatch, sample_transactions):
    monkeypatch.setattr(cli_main, "LOG_PATH", tmp_path / "app.log")

    in_file = tmp_path / "transactions.json"
    out_file = tmp_path / "output.json"
    in_file.write_text(
        json.dumps(sample_transactions, ensure_ascii=False),
        encoding="utf-8",
    )

    assert cli_main.main(["-i", str(in_file), "-o", str(out_file), "--mode", "process", "--category", "продукты"]) == 0
    saved = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(saved) == 2

    assert cli_main.main(["-i", str(in_file), "-o", str(out_file), "--mode", "analyze", "--min-amount", "3000"]) == 0
    assert cli_main.main(["-i", str(in_file), "--mode", "stats", "--start", "2026-11-01", "--end", "2026-11-30"]) == 0

    # Ошибки: отсутствующий файл -> код 1, битый JSON -> код 3, неверные даты -> код 3
    assert cli_main.main(["-i", str(tmp_path / "no_such.json")]) == 1

    broken = tmp_path / "broken.json"
    broken.write_text("{invalid json", encoding="utf-8")
    assert cli_main.main(["-i", str(broken)]) == 3
    assert cli_main.main(["-i", str(in_file), "--start", "2026-12-10", "--end", "2026-11-01"]) == 3

    # Закрываем файловые обработчики после теста
    app_logger = logging.getLogger("financecli")
    for handler in list(app_logger.handlers):
        handler.close()
        app_logger.removeHandler(handler)
